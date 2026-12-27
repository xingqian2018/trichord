import asyncio
import fcntl
import json
from pathlib import Path
from typing import Optional

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
)
from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
from slack_bolt.async_app import AsyncApp

CREDS = json.loads((Path(__file__).parent.parent / "credentials" / "slack.json").read_text())
SYSTEM_PROMPT = (Path(__file__).parent / "slack_gsb_system_prompt.md").read_text()
OWNER_SYSTEM_PROMPT = SYSTEM_PROMPT + "\n" + (Path(__file__).parent / "slack_owner_system_prompt.md").read_text()
REPO_ROOT = Path(__file__).parent.parent

OWNER_USERS = {"U0AT5LD6E9Y", "U09UDMDFPQ8"}
OWNER_MODEL = "claude-opus-5-5"
OWNER_EFFORT = "high"
OWNER_SESSION_NAME = "GiantSeeBassChat"
CLI_PATH = str(Path.home() / ".local" / "bin" / "claude")
PERMISSION_MODE = "auto"

SLACK_ROLLOVER_AT = 3000  # Seal current message and start a fresh one before hitting the limit
MAX_VISIBLE_TOOLS = 3  # How many in-flight tools to render before collapsing the rest

SCHEDULE_ANCHOR_PREFIX = ":robot_face::calendar:"
SCHEDULE_TERMINATE_WORDS = {"terminate", "cancel", "stop"}


app = AsyncApp(token=CREDS["SLACK_BOT_TOKEN"])

BOT_USER_ID: str | None = None

ACTIVE_CLAUDE_SESSION: "dict[str, SlackClaudeSession]" = {}

SESSION_MAPPING_FILE = Path(__file__).parent / "tmp" / "slack_thread_to_claude_session_mapping.json"
SESSION_MAPPING_LOCKFILE = Path(__file__).parent / "tmp" / "slack_thread_to_claude_session_mapping.lock"
session_mapping_lock = asyncio.Lock()


def load_cached_session_id(key: str) -> Optional[str]:
    if not SESSION_MAPPING_FILE.exists():
        return None
    SESSION_MAPPING_LOCKFILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SESSION_MAPPING_LOCKFILE, "a") as lockf:
        fcntl.flock(lockf.fileno(), fcntl.LOCK_SH)
        try:
            data = json.loads(SESSION_MAPPING_FILE.read_text())
        except (json.JSONDecodeError, OSError):
            return None
    return data.get(key)


async def save_cached_session_id(key: str, session_id: str) -> None:
    async with session_mapping_lock:
        SESSION_MAPPING_LOCKFILE.parent.mkdir(parents=True, exist_ok=True)
        with open(SESSION_MAPPING_LOCKFILE, "a") as lockf:
            fcntl.flock(lockf.fileno(), fcntl.LOCK_EX)
            data: dict = {}
            if SESSION_MAPPING_FILE.exists():
                try:
                    data = json.loads(SESSION_MAPPING_FILE.read_text())
                except (json.JSONDecodeError, OSError):
                    data = {}
            if data.get(key) == session_id:
                return
            data[key] = session_id
            tmp = SESSION_MAPPING_FILE.with_suffix(SESSION_MAPPING_FILE.suffix + ".tmp")
            tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
            tmp.replace(SESSION_MAPPING_FILE)


def find_rollover_cut(text: str, soft_limit: int) -> int:
    if len(text) <= soft_limit:
        return len(text)
    head = text[:soft_limit]
    for delim in ('```', '"""'):
        if head.count(delim) % 2 == 1:
            opening = head.rfind(delim)
            if opening > 0:
                return opening
    for boundary in ('\n\n', '\n'):
        idx = head.rfind(boundary)
        if idx > 0:
            return idx + len(boundary)
    min_cut = soft_limit // 2
    for boundary in ('. ', ' '):
        idx = head.rfind(boundary)
        if idx >= min_cut:
            return idx + len(boundary)
    return soft_limit


class SlackClaudeSession:
    def __init__(self, channel: str, thread_ts: str, logger, is_owner: bool = False):
        self.channel = channel
        self.thread_ts = thread_ts
        self.is_owner = is_owner
        self.key = f"{channel}:owner" if is_owner else f"{channel}:{thread_ts}"
        self.run_lock = asyncio.Lock()
        self.logger = logger
        self.lock = asyncio.Lock()

        self.session_id: str | None = load_cached_session_id(self.key)
        self.header_ts: str | None = None
        self.main_ts: str | None = None
        self.response_str: str = ""

        self.pending_tool_tracker: dict[str, ToolUseBlock] = {}

        self.terminated: bool = False
        self.client: ClaudeSDKClient | None = None
        self.run_task: asyncio.Task | None = None

    def render_message(self, msg) -> str:
        if isinstance(msg, AssistantMessage):
            parts = []
            for block in msg.content:
                if isinstance(block, TextBlock):
                    parts.append(block.text)
                elif isinstance(block, ToolUseBlock):
                    self.pending_tool_tracker[block.id] = block
                elif isinstance(block, ThinkingBlock):
                    pass
            return "".join(parts)
        if isinstance(msg, UserMessage):
            content = msg.content
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, ToolResultBlock):
                        self.pending_tool_tracker.pop(block.tool_use_id, None)
                        return ""
        return ""

    async def try_finalize_gear(self, msg) -> None:
        if self.header_ts is None or not isinstance(msg, SystemMessage):
            return
        sid = msg.data.get('session_id')
        model = msg.data.get('model')
        if not sid:
            return
        try:
            await app.client.chat_update(
                channel=self.channel, ts=self.header_ts,
                text=f":gear: `{model or '?'}` / `{sid}`",
            )
        except Exception:
            self.logger.exception("failed to finalize gear header")
        self.header_ts = None

    def create_pending_tool_message(self) -> str:
        tools = list(self.pending_tool_tracker.values())
        if not tools:
            return ""
        hidden = max(0, len(tools) - MAX_VISIBLE_TOOLS)
        visible = tools[:MAX_VISIBLE_TOOLS] if hidden else tools
        lines = [f"\n> :wrench: `{t.name}` {json.dumps(t.input)[:120]}" for t in visible]
        if hidden:
            lines += [f"\n> _… and {hidden} more_"]
        return "\n".join(lines) + "\n"

    async def update_main(self):
        if self.terminated:
            return
        async with self.lock:
            if self.terminated:
                return
            if self.main_ts is None:
                await self.post_fresh_thinking()

            while len(self.response_str) > SLACK_ROLLOVER_AT:
                cut = find_rollover_cut(self.response_str, SLACK_ROLLOVER_AT)
                head = self.response_str[:cut]
                tail = self.response_str[cut:]
                try:
                    await app.client.chat_update(
                        channel=self.channel, ts=self.main_ts, text=head + "\n_(...continued below...)_",
                    )
                except Exception:
                    self.logger.exception("failed to seal main message for rollover")
                self.response_str = tail
                self.main_ts = None
                await self.post_fresh_thinking()

            body = self.response_str
            body += self.create_pending_tool_message()
            if not body:
                return
            try:
                await app.client.chat_update(
                    channel=self.channel, ts=self.main_ts, text=body,
                )
            except Exception:
                self.logger.exception("failed to seal last main message")
        return

    async def post_fresh_thinking(self):
        assert self.main_ts is None
        if self.terminated:
            return
        if self.lock:
            try:
                msg = await app.client.chat_postMessage(
                    channel=self.channel, thread_ts=self.thread_ts,
                    text=":hourglass_flowing_sand: _thinking..._",
                )
                self.main_ts = msg["ts"]
            except Exception:
                self.logger.exception("failed to post fresh thinking placeholder")

    async def terminate(self) -> None:
        self.terminated = True
        async with self.lock:
            self.pending_tool_tracker.clear()
        if self.client is not None:
            try:
                await self.client.interrupt()
            except Exception:
                self.logger.exception("failed to interrupt active claude client")
        if self.run_task is not None and not self.run_task.done():
            self.run_task.cancel()
        try:
            await app.client.chat_postMessage(
                channel=self.channel, thread_ts=self.thread_ts,
                text=":octagonal_sign: _terminated by user — session interrupted, no further messages_",
            )
        except Exception:
            self.logger.exception("failed to post terminate notice")

    async def run(self, text: str, user_id: str, thread_ts: str | None = None) -> None:
        async with self.run_lock:
            if thread_ts is not None:
                self.thread_ts = thread_ts
            await self.run_locked(text, user_id)

    async def run_locked(self, text: str, user_id: str) -> None:
        self.terminated = False
        self.run_task = asyncio.current_task()
        async with self.lock:
            self.main_ts = None
            self.response_str = ""
            self.pending_tool_tracker.clear()

            if self.session_id is None and self.header_ts is None:
                try:
                    header_msg = await app.client.chat_postMessage(
                        channel=self.channel, thread_ts=self.thread_ts,
                        text=":gear: _starting new session..._",
                    )
                    self.header_ts = header_msg['ts']
                except Exception:
                    self.logger.exception("failed to post gear header")

            try:
                msg = await app.client.chat_postMessage(
                    channel=self.channel, thread_ts=self.thread_ts,
                    text=":hourglass_flowing_sand: _thinking..._",
                )
                self.main_ts = msg["ts"]
            except Exception:
                self.logger.exception("failed to post initial placeholder")

        options = ClaudeAgentOptions(
            resume=self.session_id,
            permission_mode=PERMISSION_MODE,
            system_prompt=OWNER_SYSTEM_PROMPT if self.is_owner else SYSTEM_PROMPT,
            cli_path=CLI_PATH,
            **({"model": OWNER_MODEL, "effort": OWNER_EFFORT, "cwd": str(REPO_ROOT),
                "setting_sources": ["user", "project"],
                "extra_args": {"name": OWNER_SESSION_NAME},
                "env": {"CLAUDE_CODE_ENTRYPOINT": "cli"}} if self.is_owner else {}),
        )

        try:
            async with ClaudeSDKClient(options=options) as client:
                self.client = client
                await client.query(f"[UserID: {user_id}] [Channel: {self.channel}] [Thread: {self.thread_ts}] {text}")
                async for msg in client.receive_response():
                    if self.terminated:
                        break
                    if isinstance(msg, SystemMessage):
                        sid = msg.data.get('session_id')
                        if sid and self.session_id is None:
                            self.session_id = sid
                            await save_cached_session_id(self.key, sid)
                    await self.try_finalize_gear(msg)
                    if isinstance(msg, ResultMessage):
                        if not self.terminated:
                            await self.update_main()
                        async with self.lock:
                            self.response_str = ""
                            self.main_ts = None
                        break
                    fragment = self.render_message(msg)
                    if fragment and not self.terminated:
                        async with self.lock:
                            self.response_str += "\n" + fragment
                    if not self.terminated:
                        await self.update_main()
        except asyncio.CancelledError:
            self.logger.info("claude run task cancelled by terminate")
        finally:
            self.client = None
            self.run_task = None


def parse_schedule_anchor(text: str) -> dict | None:
    # format: ":bot::calendar: <@UID> topic | createtime | badge"
    body = text[len(SCHEDULE_ANCHOR_PREFIX):].strip()
    if not body.startswith("<@"):
        return None
    close = body.find(">")
    if close < 0:
        return None
    owner_slack_id = body[2:close]
    rest = body[close + 1:].strip()
    parts = rest.split(" | ", 2)
    if len(parts) < 2:
        return None
    return {"owner_slack_id": owner_slack_id, "topic": parts[0].strip(), "createtime": parts[1].strip()}


@app.event("message")
async def handle_message_events(event, logger):
    channel_type = event.get("channel_type")
    if channel_type not in ("im", "channel", "group"):
        return
    if event.get("subtype") in ("message_changed", "message_deleted", "bot_message"):
        return
    if event.get("bot_id"):
        return

    user = event.get("user")
    if user not in OWNER_USERS:
        return
    text = event.get("text", "")
    channel = event.get("channel")
    thread_ts = event.get("thread_ts") or event.get("ts")
    is_mention = bool(BOT_USER_ID) and f"<@{BOT_USER_ID}>" in text
    is_owner_dm = channel_type == "im"
    key = f"{channel}:owner" if is_owner_dm else f"{channel}:{thread_ts}"

    if channel_type != "im":
        if not event.get("thread_ts") and not is_mention:
            return
        if not is_mention and key not in ACTIVE_CLAUDE_SESSION:
            try:
                resp = await app.client.conversations_replies(
                    channel=channel, ts=thread_ts, limit=1
                )
                parent = (resp.get("messages") or [{}])[0]
                parent_by_bot = parent.get("user") == BOT_USER_ID or bool(parent.get("bot_id"))
                parent_mentions_bot = bool(BOT_USER_ID) and f"<@{BOT_USER_ID}>" in parent.get("text", "")
                if not (parent_by_bot or parent_mentions_bot):
                    return
                if parent.get("text", "").startswith(SCHEDULE_ANCHOR_PREFIX):
                    if text.strip().lower() not in SCHEDULE_TERMINATE_WORDS:
                        return
                    info = parse_schedule_anchor(parent["text"])
                    if info is None:
                        return
                    text = (
                        f"Please cancel the scheduled event with '--owner-slack-id {info['owner_slack_id']}' "
                        f"'--topic {info['topic']}' and '--createtime {info['createtime']}'. "
                        f"Use the cschedule skill to find and cancel it."
                    )
            except Exception:
                logger.exception("failed to fetch thread parent")
                return

    if is_mention:
        text = text.replace(f"<@{BOT_USER_ID}>", " @you ").strip()

    session = ACTIVE_CLAUDE_SESSION.get(key)

    if session is not None and text.strip().lower() == "terminate":
        await session.terminate()
        return

    logger.info(f"msg from user={user} channel={channel}: {text[:30]}")

    if session is None:
        session = SlackClaudeSession(channel, thread_ts, logger, is_owner=is_owner_dm)
        ACTIVE_CLAUDE_SESSION[key] = session

    if session.run_task is not None:
        try:
            await app.client.chat_postMessage(
                channel=channel, thread_ts=thread_ts,
                text=":inbox_tray: _queued — will handle after the current task_",
            )
        except Exception:
            logger.exception("failed to post queued notice")

    await session.run(text, user, thread_ts=thread_ts)


async def main():
    global BOT_USER_ID
    auth = await app.client.auth_test()
    BOT_USER_ID = auth["user_id"]
    handler = AsyncSocketModeHandler(app, CREDS["SLACK_APP_TOKEN"])
    await handler.start_async()


if __name__ == "__main__":
    asyncio.run(main())

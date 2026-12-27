import asyncio
import json
import sys
from pathlib import Path

from slack_bolt.adapter.socket_mode.async_handler import AsyncSocketModeHandler
from slack_bolt.async_app import AsyncApp

CREDS = json.loads((Path(__file__).parent.parent / "credentials" / "slack.json").read_text())
ALLOWED_USERS = {"U09UDMDFPQ8", "U0AT5LD6E9Y"}

app = AsyncApp(token=CREDS["SLACK_BOT_TOKEN"])


def emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


@app.event("message")
async def on_message(event, logger):
    if event.get("channel_type") != "im":
        return
    if event.get("bot_id") or event.get("subtype") not in (None, "file_share"):
        return
    user = event.get("user")
    if user not in ALLOWED_USERS:
        return
    files = [{"name": f.get("name"), "url": f.get("url_private")} for f in event.get("files", [])]
    emit({
        "channel": event["channel"],
        "ts": event["ts"],
        "thread_ts": event.get("thread_ts"),
        "user": user,
        "text": event.get("text", ""),
        "files": files,
    })
    try:
        await app.client.reactions_add(channel=event["channel"], timestamp=event["ts"], name="eyes")
    except Exception:
        logger.exception("failed to add eyes reaction")


async def main():
    handler = AsyncSocketModeHandler(app, CREDS["SLACK_APP_TOKEN"])
    emit({"status": "owner listener connected"})
    await handler.start_async()


if __name__ == "__main__":
    asyncio.run(main())

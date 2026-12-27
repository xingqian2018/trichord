import argparse
import json
import subprocess
import time
from datetime import datetime
from pathlib import Path

PROJECTS = Path.home() / ".claude" / "projects"
CLI_PATH = str(Path.home() / ".local" / "bin" / "claude")
CREDS_PATH = Path(__file__).parent.parent / "credentials" / "slack.json"
BUSY_SECONDS = 120
TAIL_BYTES = 400000
SLACK_LIMIT = 3500


def read_meta(path: Path) -> dict:
    meta = {"id": path.stem, "path": str(path), "mtime": path.stat().st_mtime, "cwd": None, "name": None, "title": None}
    with open(path, "rb") as f:
        for raw in f:
            if b'"cwd"' in raw:
                try:
                    meta["cwd"] = json.loads(raw).get("cwd")
                except json.JSONDecodeError:
                    pass
                if meta["cwd"]:
                    break
        f.seek(max(0, path.stat().st_size - TAIL_BYTES))
        for raw in f.read().splitlines():
            if b'"ai-title"' not in raw and b'"agent-name"' not in raw:
                continue
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if rec.get("type") == "ai-title":
                meta["title"] = rec.get("aiTitle")
            elif rec.get("type") == "agent-name":
                meta["name"] = rec.get("agentName")
    return meta


def find_session(session_id: str) -> Path:
    hits = [p for p in PROJECTS.glob("*/*.jsonl") if p.stem.startswith(session_id)]
    if len(hits) != 1:
        raise SystemExit(f"session prefix {session_id!r} matched {len(hits)} sessions")
    return hits[0]


def cmd_list(args):
    files = sorted(PROJECTS.glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    if args.project:
        files = [p for p in files if args.project in p.parent.name]
    now = time.time()
    for p in files[: args.limit]:
        m = read_meta(p)
        age = now - m["mtime"]
        busy = " BUSY" if age < BUSY_SECONDS else ""
        when = datetime.fromtimestamp(m["mtime"]).strftime("%m-%d %H:%M")
        print(f"{m['id']}  {when}{busy}  [{m['name'] or '-'}] {m['title'] or '-'}  cwd={m['cwd']}")


def post_slack(channel: str, thread_ts: str | None, text: str) -> None:
    from slack_sdk import WebClient
    creds = json.loads(CREDS_PATH.read_text())
    client = WebClient(token=creds["SLACK_BOT_TOKEN"])
    kwargs = {"channel": channel, "text": text[:SLACK_LIMIT]}
    if thread_ts:
        kwargs["thread_ts"] = thread_ts
    client.chat_postMessage(**kwargs)


def cmd_send(args):
    path = find_session(args.session_id)
    meta = read_meta(path)
    if time.time() - meta["mtime"] < BUSY_SECONDS and not args.force and not args.fork:
        raise SystemExit(f"session {meta['id']} was active in the last {BUSY_SECONDS}s; it may be open elsewhere. Use --fork or --force.")
    cmd = [CLI_PATH, "-p", "--resume", meta["id"], "--permission-mode", "auto", "--output-format", "text"]
    if args.fork:
        cmd.append("--fork-session")
    cmd.append(args.message)
    proc = subprocess.run(cmd, cwd=meta["cwd"] or str(Path.home()), capture_output=True, text=True, timeout=args.timeout)
    out = proc.stdout.strip() or proc.stderr.strip() or f"(exit {proc.returncode}, no output)"
    print(out)
    if args.channel:
        label = meta["name"] or meta["title"] or meta["id"][:8]
        post_slack(args.channel, args.thread_ts, f":speech_balloon: *[{label}]* `{meta['id'][:8]}`\n{out}")


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("list")
    pl.add_argument("--limit", type=int, default=20)
    pl.add_argument("--project", default=None)
    pl.set_defaults(func=cmd_list)
    ps = sub.add_parser("send")
    ps.add_argument("session_id")
    ps.add_argument("message")
    ps.add_argument("--fork", action="store_true")
    ps.add_argument("--force", action="store_true")
    ps.add_argument("--timeout", type=int, default=3600)
    ps.add_argument("--channel", default=None)
    ps.add_argument("--thread_ts", default=None)
    ps.set_defaults(func=cmd_send)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

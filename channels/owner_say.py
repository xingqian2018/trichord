import argparse
import json
from pathlib import Path

from slack_sdk import WebClient

CREDS = json.loads((Path(__file__).parent.parent / "credentials" / "slack.json").read_text())
DEFAULT_CHANNEL = "D0AUA9AJD55"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("message")
    parser.add_argument("--channel", default=DEFAULT_CHANNEL)
    parser.add_argument("--thread_ts", default=None)
    args = parser.parse_args()
    client = WebClient(token=CREDS["SLACK_BOT_TOKEN"])
    kwargs = {"channel": args.channel, "text": args.message}
    if args.thread_ts:
        kwargs["thread_ts"] = args.thread_ts
    resp = client.chat_postMessage(**kwargs)
    print(json.dumps({"channel": resp["channel"], "ts": resp["ts"]}))


if __name__ == "__main__":
    main()

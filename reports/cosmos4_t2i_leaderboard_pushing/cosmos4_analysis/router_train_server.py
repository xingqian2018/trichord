"""Refresh endpoint behind the "刷新数据" button of router_health_train_time.html.

POST /refresh syncs new RouterHealthCallback records and rewrites the page (router_train_page.refresh), one refresh
at a time; the page is still served by the static server on its own port, so responses carry CORS headers.

Usage:
    python router_train_server.py --port 9836
"""

import argparse
import json
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from router_train_page import REFRESH_PORT, refresh

LOCK = threading.Lock()


class RefreshHandler(BaseHTTPRequestHandler):
    def reply(self, status: int, body: dict) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:
        self.reply(200, {"ok": True, "busy": LOCK.locked()})

    def do_POST(self) -> None:
        if self.path != "/refresh":
            self.reply(404, {"ok": False, "error": f"unknown path {self.path}"})
            return
        if not LOCK.acquire(blocking=False):
            self.reply(409, {"ok": False, "error": "a refresh is already running"})
            return
        try:
            self.reply(200, {"ok": True, "message": refresh()})
        except Exception as error:
            traceback.print_exc()
            self.reply(500, {"ok": False, "error": f"{type(error).__name__}: {error}"})
        finally:
            LOCK.release()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=REFRESH_PORT)
    args = parser.parse_args()
    ThreadingHTTPServer(("0.0.0.0", args.port), RefreshHandler).serve_forever()


if __name__ == "__main__":
    main()

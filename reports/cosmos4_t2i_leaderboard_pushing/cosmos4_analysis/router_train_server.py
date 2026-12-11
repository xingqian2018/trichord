"""Refresh endpoints behind the "刷新数据" buttons of router_health_train_time.html and forbinean_norm_train_time.html,
and the "update" button of experiment_arms_visual.html.

POST /refresh syncs new RouterHealthCallback records and rewrites the router page (router_train_page.refresh); POST
/refresh_weight_norm does the same for WeightNormCallback records (weight_norm_train_page.refresh); POST /refresh_visual
downloads new train-time / full-gen images and rewrites experiment_arms_visual/manifest.json by running
../experiment_arms_visual_sync.py under the system Python (it needs boto3 and Pillow, not this venv). One refresh runs
at a time; the pages are still served by the static server on its own port, so responses carry CORS headers.

Usage:
    python router_train_server.py --port 9836
"""

import argparse
import json
import subprocess
import threading
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import weight_norm_train_page
from router_train_page import REFRESH_PORT, refresh

VISUAL_SYNC = Path(__file__).resolve().parent.parent / "experiment_arms_visual_sync.py"
SYSTEM_PYTHON = "/usr/bin/python3"


def refresh_visual() -> str:
    result = subprocess.run([SYSTEM_PYTHON, str(VISUAL_SYNC)], capture_output=True, text=True, timeout=1800)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip().splitlines()[-1] if result.stderr.strip() else f"exit {result.returncode}")
    return result.stdout.strip().splitlines()[-1]


LOCK = threading.Lock()
ROUTES = {"/refresh": refresh, "/refresh_weight_norm": weight_norm_train_page.refresh, "/refresh_visual": refresh_visual}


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
        if self.path not in ROUTES:
            self.reply(404, {"ok": False, "error": f"unknown path {self.path}"})
            return
        if not LOCK.acquire(blocking=False):
            self.reply(409, {"ok": False, "error": "a refresh is already running"})
            return
        try:
            self.reply(200, {"ok": True, "message": ROUTES[self.path]()})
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

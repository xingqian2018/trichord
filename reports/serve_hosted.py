"""Serve only the HTML files listed in a manifest, each at /<basename>, plus files under each listed page's own folder
that the page references by relative path (e.g. assets/x.jpg).

    python3 reports/serve_hosted.py 9835 reports/hosted.txt
    -> http://<host>:9835/qimagebench_leaderboard.html

The manifest lists paths relative to the manifest's folder, one per line; it is re-read on every request.
"""
import gzip
import http.server
import mimetypes
import os
import socket
import sys
import time
from email.utils import formatdate, parsedate_to_datetime

PORT, MANIFEST = int(sys.argv[1]), os.path.abspath(sys.argv[2])
BASE = os.path.dirname(MANIFEST)
cache = {}


def pages():
    out = {}
    with open(MANIFEST) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                out[os.path.basename(line)] = os.path.realpath(os.path.join(BASE, line))
    return out


def resolve(rel, referer):
    table = pages()
    if rel in table:
        return table[rel]
    if "/" not in rel:
        return None
    ref = referer.split("?", 1)[0].rsplit("/", 1)[-1]
    dirs = [os.path.dirname(table[ref])] if ref in table else sorted({os.path.dirname(p) for p in table.values()})
    for d in dirs:
        path = os.path.realpath(os.path.join(d, rel))
        if path.startswith(d + os.sep) and os.path.isfile(path):
            return path
    return None


def payload(path):
    st = os.stat(path)
    key = (path, st.st_mtime_ns, st.st_size)
    if key not in cache:
        raw = open(path, "rb").read()
        if len(cache) > 64:
            cache.clear()
        cache[key] = (raw, gzip.compress(raw, 9), st.st_mtime)
    return cache[key]


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_HEAD(self):
        self.do_GET(head=True)

    def notfound(self):
        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self, head=False):
        rel = self.path.split("?", 1)[0].lstrip("/")
        path = resolve(rel, self.headers.get("Referer", "")) if rel else None
        if not path or not os.path.isfile(path):
            return self.notfound()
        raw, gz, mtime = payload(path)
        ims = self.headers.get("If-Modified-Since")
        if ims:
            try:
                if int(mtime) <= parsedate_to_datetime(ims).timestamp():
                    self.send_response(304)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
            except (TypeError, ValueError):
                pass
        ctype = "text/html; charset=utf-8" if path.endswith(".html") else mimetypes.guess_type(path)[0] or "application/octet-stream"
        use_gz = "gzip" in self.headers.get("Accept-Encoding", "") and ctype.startswith(("text/", "application/json", "image/svg"))
        body = gz if use_gz else raw
        t0 = time.time()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Last-Modified", formatdate(mtime, usegmt=True))
        self.send_header("Cache-Control", "no-cache")
        if use_gz:
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Vary", "Accept-Encoding")
        self.end_headers()
        if head:
            return
        self.wfile.write(body)
        self.wfile.flush()
        self.log_message("sent %s %d bytes%s in %.2f s", rel, len(body), " (gzip)" if use_gz else "", time.time() - t0)


class S(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_MAXSEG, 1200)
        super().server_bind()


S(("0.0.0.0", PORT), H).serve_forever()

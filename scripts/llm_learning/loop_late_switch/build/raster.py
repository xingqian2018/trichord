#!/usr/bin/env python3
"""A crude software rasteriser for the figure specs: PNG previews for looking at
the layout when no browser is at hand. It mirrors chart.render(): the same
scales, the same marks. Text is drawn with a 3x5 block font (upper case), at the
width the real text is expected to take. Check tool only; the page does not use it.

usage: raster.py <outdir> [name ...]     (writes <outdir>/<name>.<lang>.png, new files)
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import chart  # noqa: E402
import figs_all  # noqa: E402
import pdata  # noqa: E402

S = 2  # pixels per viewBox unit

COL = {
    "surface": (255, 255, 255), "ink": (25, 25, 25), "ink2": (102, 102, 102), "grid": (231, 231, 231),
    "axis": (194, 194, 194), "zero": (120, 120, 120), "c1": (37, 125, 224), "c2": (244, 114, 48),
    "c3": (0, 184, 148), "ref": (150, 150, 150), "sw": (120, 120, 120),
}

FONT = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001",
    "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001111",
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110", "E": "111100110100111",
    "F": "111100110100100", "G": "011100101101011", "H": "101101111101101", "I": "111010010010111", "J": "001001001101010",
    "K": "101101110101101", "L": "100100100100111", "M": "101111111101101", "N": "110101101101101", "O": "010101101101010",
    "P": "110101110100100", "Q": "010101101111011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010",
    "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101", "Y": "101101010010010",
    "Z": "111001010100111", "+": "000010111010000", "-": "000000111000000", "−": "000000111000000", ".": "000000000000010",
    ",": "000000000010100", "%": "101001010100101", "(": "001010010010001", ")": "100010010010100", "/": "001001010100100",
    ":": "000010000010000", "=": "000111000111000", "×": "000101010101000", ";": "000010000010100",
}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = int(w * S), int(h * S)
        self.px = bytearray([255]) * (self.w * self.h * 3)

    def put(self, x, y, c, a=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if a >= 1.0:
                self.px[i:i + 3] = bytes(c)
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - a) + c[k] * a)

    def disc(self, cx, cy, r, c, a=1.0):
        r2 = r * r
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.put(x, y, c, a)

    def ring(self, cx, cy, r, c, t=2):
        for y in range(int(cy - r - t), int(cy + r + t) + 1):
            for x in range(int(cx - r - t), int(cx + r + t) + 1):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if abs(d - r) <= t / 2.0:
                    self.put(x, y, c)

    def line(self, x0, y0, x1, y1, c, t=1.0, dash=None):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        r = max(t / 2.0, 0.5)
        for i in range(n + 1):
            f = i / float(n)
            if dash:
                period = (dash[0] + dash[1]) * S
                dist = f * ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
                if dist % period > dash[0] * S:
                    continue
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            if r <= 0.75:
                self.put(int(x), int(y), c)
            else:
                self.disc(x, y, r, c)

    def rect(self, x0, y0, x1, y1, c, a=1.0, outline=False):
        x0, x1 = sorted((int(x0), int(x1)))
        y0, y1 = sorted((int(y0), int(y1)))
        if outline:
            for x in range(x0, x1 + 1):
                self.put(x, y0, c)
                self.put(x, y1, c)
            for y in range(y0, y1 + 1):
                self.put(x0, y, c)
                self.put(x1, y, c)
            return
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c, a)

    def poly(self, pts, c, a):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % len(pts)]
                if (ya <= y < yb) or (yb <= y < ya):
                    xs.append(xa + (y - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.put(x, y, c, a)

    def text(self, x0, ybase, s, size, c):
        """Draw s so that it takes the estimated width of the real text; baseline at ybase."""
        w = chart._tw(s, size) * S
        n = max(len(s), 1)
        cw = w / n
        gh = size * 0.62 * S  # glyph height
        px = max(1, int(min(cw * 0.8 / 3.0, gh / 5.0)))
        for i, ch in enumerate(s):
            g = FONT.get(ch.upper())
            gx = x0 + i * cw
            gy = ybase - 5 * px
            if g is None:
                if ch.strip():
                    self.rect(gx, gy + px, gx + 3 * px - 1, gy + 5 * px - 1, c, a=0.45)
                continue
            for r in range(5):
                for q in range(3):
                    if g[r * 3 + q] == "1":
                        self.rect(gx + q * px, gy + r * px, gx + (q + 1) * px - 1, gy + (r + 1) * px - 1, c)

    def png(self):
        raw = bytearray()
        row = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * row:(y + 1) * row]

        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))


def _col(cls, prefix):
    for part in cls.split():
        if part.startswith(prefix):
            return COL.get(part[len(prefix):], COL["ink2"])
    return None


def draw(spec, lang):
    cv = Canvas(spec["w"], spec["h"])
    for P in spec["panels"]:
        def X(v):
            return chart.sx(P, v) * S

        def Y(v):
            return chart.sy(P, v) * S
        for it in P["items"]:
            k = it["k"]
            if k == "line":
                pts = [(X(a), Y(b)) for a, b in it["p"]]
                dash = [float(v) for v in it["d"].split()] if it.get("d") else None
                for i in range(len(pts) - 1):
                    cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], COL[it["c"]], it.get("w", 2) * S, dash)
                if it.get("ar"):
                    cv.disc(pts[-1][0], pts[-1][1], 3 * S, COL[it["c"]])
            elif k == "dots":
                for a, b in it["p"]:
                    if it.get("h"):
                        cv.disc(X(a), Y(b), it["r"] * S, COL["surface"])
                        cv.ring(X(a), Y(b), (it["r"] - 1) * S, COL[it["c"]], 2 * S)
                    else:
                        cv.disc(X(a), Y(b), (it["r"] + 2) * S, COL["surface"])
                        cv.disc(X(a), Y(b), it["r"] * S, COL[it["c"]])
            elif k == "rect":
                cls = it["c"]
                if "bx" in cls.split():
                    cv.rect(X(it["x"]), Y(it["y"]), X(it["x2"]), Y(it["y2"]), COL["axis"], outline=True)
                else:
                    a = 0.22 if "soft" in cls.split() else it.get("o", 1.0)
                    cv.rect(X(it["x"]), Y(it["y"]), X(it["x2"]), Y(it["y2"]), _col(cls, "f-") or COL["grid"], a)
            elif k == "hl":
                y = Y(it["y"])
                cv.line(P["x0"] * S, y, (P["x0"] + P["pw"]) * S, y, COL.get(it["c"], COL["grid"]), 1)
            elif k == "vl":
                x = X(it["x"])
                cv.line(x, P["y0"] * S, x, (P["y0"] + P["ph"]) * S, COL.get(it["c"], COL["grid"]), 1)
            elif k == "seg":
                dash = [float(v) for v in it["d"].split()] if it.get("d") else None
                cv.line(X(it["x1"]), Y(it["y1"]), X(it["x2"]), Y(it["y2"]), COL[it["c"]], it.get("w", 1.5) * S, dash)
                if it.get("ar"):
                    cv.disc(X(it["x2"]), Y(it["y2"]), 2.5 * S, COL[it["c"]])
            elif k == "area":
                up = [(X(x), Y(hi)) for x, lo, hi in it["p"]]
                dn = [(X(x), Y(lo)) for x, lo, hi in reversed(it["p"])]
                cv.poly(up + dn, COL[it["c"]], it["o"])
            elif k == "circ":
                cls = it["c"]
                if "node" in cls.split():
                    cv.disc(X(it["x"]), Y(it["y"]), it["r"] * S, COL["surface"])
                    cv.ring(X(it["x"]), Y(it["y"]), it["r"] * S, _col(cls, "g-") or COL["ink2"], 1.5 * S)
                elif " h " in " " + cls + " ":
                    cv.ring(X(it["x"]), Y(it["y"]), it["r"] * S, _col(cls, "s-") or COL["ink2"], 2 * S)
                else:
                    cv.disc(X(it["x"]), Y(it["y"]), it["r"] * S, _col(cls, "f-") or COL["ink2"])
    for (x0, y0, x1, y1, s) in chart.text_boxes(spec, lang):
        size = (y1 - y0) / 1.05
        cv.text(x0 * S, (y0 + size * 0.8) * S, s, size, COL["ink"])
    return cv.png()


def main():
    outdir = sys.argv[1]
    names = sys.argv[2:]
    os.makedirs(outdir, exist_ok=True)
    F = figs_all.all_figs(pdata.build())
    for name, spec in F.items():
        if names and name not in names:
            continue
        for lang in ("en",):
            path = os.path.join(outdir, "%s.%s.png" % (name, lang))
            n = 1
            while os.path.exists(path):  # never overwrite: a new file each time
                n += 1
                path = os.path.join(outdir, "%s.%s.v%d.png" % (name, lang, n))
            with open(path, "wb") as f:
                f.write(draw(spec, lang))
            print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

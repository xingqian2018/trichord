#!/usr/bin/env python3
"""A very small chart layer.

A figure is a *spec*: plain JSON made of panels (a pixel rectangle with a linear
x- and y-domain) that hold primitive marks in data coordinates. The same spec is
(1) rendered to static SVG here, as the fallback that is in the page before any
script runs, and (2) inlined in the page as JSON and drawn again by the page's
own small script (render() in page.js mirrors render() below, mark by mark),
which also adds the hover read-out.

Mark kinds: line, dots, rect, hl, vl, seg, text, area, circ.
Text is either a string or {"en": .., "zh": ..}; both are emitted and CSS shows one.
"""
import html

CJK_RANGES = ((0x2E80, 0x9FFF), (0xF900, 0xFAFF), (0xFF00, 0xFFEF), (0x3000, 0x303F))


def esc(s):
    return html.escape(str(s), quote=True)


def num(v):
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def T(en, zh=None):
    return {"en": en, "zh": en if zh is None else zh}


class Panel:
    def __init__(self, x0, y0, pw, ph, xd, yd):
        self.d = {"x0": x0, "y0": y0, "pw": pw, "ph": ph, "xd": list(xd), "yd": list(yd), "items": []}
        self.items = self.d["items"]

    # --- primitives ---------------------------------------------------
    def line(self, pts, c, w=None, d=None, o=None, ar=False):
        it = {"k": "line", "p": [[float(a), float(b)] for a, b in pts], "c": c}
        if w is not None:
            it["w"] = w
        if d:
            it["d"] = d
        if o is not None:
            it["o"] = o
        if ar:
            it["ar"] = 1
        self.items.append(it)

    def dots(self, pts, c, r=4.5, hollow=False):
        it = {"k": "dots", "p": [[float(a), float(b)] for a, b in pts], "c": c, "r": r}
        if hollow:
            it["h"] = 1
        self.items.append(it)

    def rect(self, x, y, x2, y2, c, rx=None, o=None):
        it = {"k": "rect", "x": x, "y": y, "x2": x2, "y2": y2, "c": c}
        if rx is not None:
            it["rx"] = rx
        if o is not None:
            it["o"] = o
        self.items.append(it)

    def hl(self, y, c="grid"):
        self.items.append({"k": "hl", "y": y, "c": c})

    def vl(self, x, c="grid"):
        self.items.append({"k": "vl", "x": x, "c": c})

    def seg(self, x1, y1, x2, y2, c, w=None, d=None, ar=False, o=None):
        it = {"k": "seg", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "c": c}
        if w is not None:
            it["w"] = w
        if d:
            it["d"] = d
        if o is not None:
            it["o"] = o
        if ar:
            it["ar"] = 1
        self.items.append(it)

    def whisker(self, x, y, half, cap, c="ink"):
        """A capped horizontal whisker x - half .. x + half at height y (cap in y units)."""
        self.seg(x - half, y, x + half, y, c, w=1)
        self.seg(x - half, y - cap, x - half, y + cap, c, w=1)
        self.seg(x + half, y - cap, x + half, y + cap, c, w=1)

    def text(self, x, y, s, a="s", dx=0, dy=0, c=""):
        it = {"k": "text", "x": x, "y": y, "s": s, "a": a}
        if dx:
            it["dx"] = dx
        if dy:
            it["dy"] = dy
        if c:
            it["c"] = c
        self.items.append(it)

    def area(self, pts, c, o=0.14):
        self.items.append({"k": "area", "p": [[float(a), float(b), float(d)] for a, b, d in pts], "c": c, "o": o})

    def circ(self, x, y, r, c):
        self.items.append({"k": "circ", "x": x, "y": y, "r": r, "c": c})

    # --- composed helpers (emit primitives only) -----------------------
    def frame(self):
        self.hl(self.d["yd"][0], "axis")

    def xticks(self, ticks, sub=None, grid=True):
        """ticks: list of (value, label). sub: optional second line of labels."""
        y = self.d["yd"][0]
        for i, (v, lab) in enumerate(ticks):
            if grid:
                self.vl(v, "grid")
            self.text(v, y, lab, a="m", dy=16, c="tk")
            if sub is not None and sub[i]:
                self.text(v, y, sub[i], a="m", dy=30, c="tk sm")

    def yticks(self, ticks, grid=True, right=False):
        x = self.d["xd"][1] if right else self.d["xd"][0]
        for v, lab in ticks:
            if grid:
                self.hl(v, "grid")
            self.text(x, v, lab, a="s" if right else "e", dx=6 if right else -6, dy=4, c="tk")

    def title(self, s, dy=-10, c="lab b"):
        self.text(self.d["xd"][0], self.d["yd"][1], s, a="s", dy=dy, c=c)

    def xtitle(self, s, dy=34):
        mid = (self.d["xd"][0] + self.d["xd"][1]) / 2.0
        self.text(mid, self.d["yd"][0], s, a="m", dy=dy, c="tk")


def pixel_panel(w, h):
    return Panel(0, 0, w, h, [0, w], [h, 0])


def make_spec(w, h, panels, hover=None, label=""):
    return {"w": w, "h": h, "al": label, "panels": [p.d for p in panels], "hover": hover or []}


# ---------------------------------------------------------------------------
# rendering (mirrored by render() in page.js)
# ---------------------------------------------------------------------------

def sx(P, v):
    return P["x0"] + (v - P["xd"][0]) / (P["xd"][1] - P["xd"][0]) * P["pw"]


def sy(P, v):
    return P["y0"] + P["ph"] - (v - P["yd"][0]) / (P["yd"][1] - P["yd"][0]) * P["ph"]


def _style(it):
    a = ""
    if "w" in it:
        a += ' stroke-width="%s"' % num(it["w"])
    if "d" in it:
        a += ' stroke-dasharray="%s"' % esc(it["d"])
    if "o" in it:
        a += ' opacity="%s"' % num(it["o"])
    if it.get("ar"):
        a += ' marker-end="url(#ar-%s)"' % esc(it["c"])
    return a


ANCH = {"s": "start", "m": "middle", "e": "end"}


def mark(P, it):
    k = it["k"]
    if k == "line":
        pts = " ".join("%s,%s" % (num(sx(P, x)), num(sy(P, y))) for x, y in it["p"])
        return '<polyline class="ln s-%s" points="%s"%s/>' % (esc(it["c"]), pts, _style(it))
    if k == "dots":
        # filled: the surface ring is painted outside the radius; hollow: the 2px stroke is centred on r - 1
        cls = ("dot h s-%s" if it.get("h") else "dot f-%s") % esc(it["c"])
        r = it["r"] - (1 if it.get("h") else 0)
        return "".join('<circle class="%s" cx="%s" cy="%s" r="%s"/>' % (cls, num(sx(P, x)), num(sy(P, y)), num(r))
                       for x, y in it["p"])
    if k == "rect":
        xa, xb = sx(P, it["x"]), sx(P, it["x2"])
        ya, yb = sy(P, it["y"]), sy(P, it["y2"])
        a = ""
        if "rx" in it:
            a += ' rx="%s"' % num(it["rx"])
        if "o" in it:
            a += ' opacity="%s"' % num(it["o"])
        return '<rect class="%s" x="%s" y="%s" width="%s" height="%s"%s/>' % (
            esc(it["c"]), num(min(xa, xb)), num(min(ya, yb)), num(abs(xb - xa)), num(abs(yb - ya)), a)
    if k == "hl":
        y = num(sy(P, it["y"]))
        return '<line class="%s" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (esc(it["c"]), num(P["x0"]), y, num(P["x0"] + P["pw"]), y)
    if k == "vl":
        x = num(sx(P, it["x"]))
        return '<line class="%s" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (esc(it["c"]), x, num(P["y0"]), x, num(P["y0"] + P["ph"]))
    if k == "seg":
        return '<line class="sg s-%s" x1="%s" y1="%s" x2="%s" y2="%s"%s/>' % (
            esc(it["c"]), num(sx(P, it["x1"])), num(sy(P, it["y1"])), num(sx(P, it["x2"])), num(sy(P, it["y2"])), _style(it))
    if k == "text":
        x = num(sx(P, it["x"]) + it.get("dx", 0))
        y = num(sy(P, it["y"]) + it.get("dy", 0))
        cls = "t " + it.get("c", "")
        anchor = ANCH[it.get("a", "s")]
        s = it["s"]
        if isinstance(s, dict):
            return "".join('<text class="%s %s" x="%s" y="%s" text-anchor="%s">%s</text>' % (esc(cls.strip()), lang, x, y, anchor, esc(s[lang]))
                           for lang in ("en", "zh"))
        return '<text class="%s" x="%s" y="%s" text-anchor="%s">%s</text>' % (esc(cls.strip()), x, y, anchor, esc(s))
    if k == "area":
        up = ["%s,%s" % (num(sx(P, x)), num(sy(P, hi))) for x, lo, hi in it["p"]]
        dn = ["%s,%s" % (num(sx(P, x)), num(sy(P, lo))) for x, lo, hi in reversed(it["p"])]
        return '<polygon class="ar f-%s" points="%s" opacity="%s"/>' % (esc(it["c"]), " ".join(up + dn), num(it["o"]))
    if k == "circ":
        return '<circle class="%s" cx="%s" cy="%s" r="%s"/>' % (esc(it["c"]), num(sx(P, it["x"])), num(sy(P, it["y"])), num(it["r"]))
    raise ValueError("unknown mark kind %r" % k)


def render(spec):
    out = ['<svg class="chart" viewBox="0 0 %s %s" role="img" aria-label="%s">' % (num(spec["w"]), num(spec["h"]), esc(spec.get("al", "")))]
    for P in spec["panels"]:
        for it in P["items"]:
            out.append(mark(P, it))
    out.append('<g class="hv"></g></svg>')
    return "".join(out)


# ---------------------------------------------------------------------------
# layout checks (run at build time; they cannot replace looking at the page)
# ---------------------------------------------------------------------------

def _tw(s, size):
    w = 0.0
    for ch in s:
        o = ord(ch)
        if any(lo <= o <= hi for lo, hi in CJK_RANGES):
            w += size
        elif ch in "il.,:;'|!()[] ":
            w += size * 0.3
        elif ch in "mwMW%":
            w += size * 0.85
        elif ch.isupper() or ch.isdigit():
            w += size * 0.62
        else:
            w += size * 0.52
    return w


def _size(cls):
    c = cls.split()
    if "sm" in c:
        return 11.0
    if "xs" in c:
        return 10.0
    if "ti" in c:
        return 13.0
    return 12.0


def text_boxes(spec, lang):
    boxes = []
    for P in spec["panels"]:
        for it in P["items"]:
            if it["k"] != "text":
                continue
            s = it["s"][lang] if isinstance(it["s"], dict) else it["s"]
            size = _size(it.get("c", ""))
            w = _tw(s, size)
            x = sx(P, it["x"]) + it.get("dx", 0)
            y = sy(P, it["y"]) + it.get("dy", 0)
            a = it.get("a", "s")
            x0 = x if a == "s" else (x - w / 2 if a == "m" else x - w)
            boxes.append((x0, y - size * 0.8, x0 + w, y + size * 0.25, s))
    return boxes


def layout_report(name, spec):
    """Return a list of human-readable problems: text outside the viewBox, overlapping labels."""
    out = []
    for lang in ("en", "zh"):
        bx = text_boxes(spec, lang)
        for (x0, y0, x1, y1, s) in bx:
            if x0 < -1 or y0 < -1 or x1 > spec["w"] + 1 or y1 > spec["h"] + 1:
                out.append("%s [%s] text outside the box: %r (%.0f..%.0f, %.0f..%.0f) of %sx%s" % (name, lang, s, x0, x1, y0, y1, spec["w"], spec["h"]))
        for i in range(len(bx)):
            for j in range(i + 1, len(bx)):
                a, b = bx[i], bx[j]
                if a[4] == b[4] and abs(a[0] - b[0]) < 0.5 and abs(a[1] - b[1]) < 0.5:
                    continue
                ox = min(a[2], b[2]) - max(a[0], b[0])
                oy = min(a[3], b[3]) - max(a[1], b[1])
                if ox > 1.5 and oy > 1.5:
                    out.append("%s [%s] labels overlap: %r and %r" % (name, lang, a[4], b[4]))
    return out

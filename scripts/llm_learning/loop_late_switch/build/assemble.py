#!/usr/bin/env python3
"""Assemble the single-file page.

Reads:  build/src/*.html (the text, both languages), build/src/page.css, build/src/page.js,
        vendor/ (KaTeX 0.16.11: script, stylesheet, auto-render, woff2 fonts),
        data/*.json through pdata.py (read only).
Writes: ../index.html (the page) and build/page_data.json (what is inlined, for inspection).

Everything the page needs is inlined: fonts as data URIs, the data as JSON, the
scripts and styles as text. The page makes no request when it is opened.
"""
import base64
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import chart  # noqa: E402
import figs_all  # noqa: E402
import pdata  # noqa: E402

ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "src")
VENDOR = os.path.join(ROOT, "vendor")
OUT = os.path.join(ROOT, "index.html")

TITLE = {"en": "Looping a Trained Transformer: What Does a Late Switch Buy?",
         "zh": "给训练好的 Transformer 加 loop：晚切换能换来什么？"}


def read(path, binary=False):
    with open(path, "rb" if binary else "r", **({} if binary else {"encoding": "utf-8"})) as f:
        return f.read()


def katex_css():
    css = read(os.path.join(VENDOR, "katex.min.css"))

    def repl(m):
        name = m.group(1)
        b = read(os.path.join(VENDOR, "fonts", name + ".woff2"), binary=True)
        return 'src:url(data:font/woff2;base64,%s) format("woff2")' % base64.b64encode(b).decode("ascii")

    css2, n = re.subn(r'src:url\(fonts/([A-Za-z0-9_\-]+)\.woff2\) format\("woff2"\),url\(fonts/[A-Za-z0-9_\-]+\.woff\) format\("woff"\),'
                      r'url\(fonts/[A-Za-z0-9_\-]+\.ttf\) format\("truetype"\)', repl, css)
    if n != 20 or "url(fonts/" in css2:
        raise SystemExit("KaTeX stylesheet: expected 20 font faces, replaced %d" % n)
    return css2


def cell(c):
    if isinstance(c, dict):
        if c["en"] == c["zh"]:
            return html.escape(c["en"])
        return '<span class="en">%s</span><span class="zh">%s</span>' % (html.escape(c["en"]), html.escape(c["zh"]))
    return html.escape(str(c))


NUMERIC = re.compile(r"^[+−×\-]?\s?[\d.,]+(?:e[\-−]?\d+)?( %)?$")


def table_html(head, body, cls=""):
    out = ['<table%s><thead><tr>' % (' class="%s"' % cls if cls else "")]
    for h in head:
        out.append("<th>%s</th>" % cell(h))
    out.append("</tr></thead><tbody>")
    for row in body:
        out.append("<tr>")
        for c in row:
            num = isinstance(c, str) and NUMERIC.match(c) is not None
            out.append('<td%s>%s</td>' % (' class="n"' if num else "", cell(c)))
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


MARKERS = "".join(
    '<marker id="ar-%s" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="%d" markerHeight="%d" orient="auto">'
    '<path d="M0,0 L10,5 L0,10 z" class="f-%s"/></marker>' % (c, s, s, c)
    for c, s in (("c1", 8), ("c2", 8), ("c3", 8), ("ink", 7), ("ref", 5)))


def build():
    D = pdata.build()
    F = figs_all.all_figs(D)
    TB = figs_all.all_tables(D)

    labels = {}
    for i, pr in enumerate(D["readers"]["f84x3"]["profiles"]):
        s = pr["s"]
        labels["profile.%d" % i] = {
            "en": "+%d steps: step %s (%.2f %% of the run)" % (pr["tau"], "{:,}".format(s), 100.0 * s / 97330),
            "zh": "+%d 步：step %s（训练的 %.2f %%）" % (pr["tau"], "{:,}".format(s), 100.0 * s / 97330),
        }
    meta = {"title": TITLE, "labels": labels}

    parts = sorted(f for f in os.listdir(SRC) if re.match(r"^\d\d_.*\.html$", f))
    body = "\n".join(read(os.path.join(SRC, f)) for f in parts)

    # the slider of the per-layer figure: one position per readout profile of the running arm
    n_prof = len(D["readers"]["f84x3"]["profiles"])
    body = body.replace("[[profile:max]]", str(n_prof - 1))
    body = body.replace("[[profile:specs]]", ",".join("profile.%d" % i for i in range(n_prof)))
    body = body.replace("profile.LAST", "profile.%d" % (n_prof - 1))

    used_figs, used_tables = set(), set()

    def fig_repl(m):
        fid, spec = m.group(1), m.group(2)
        if spec not in F:
            raise SystemExit("unknown figure spec %r" % spec)
        used_figs.add(spec)
        return '<div class="figbox" id="fig-%s" data-spec="%s"><div class="figscroll">%s</div></div>' % (fid, spec, chart.render(F[spec]))

    def tv_repl(m):
        name = m.group(1)
        en = m.group(2) or "Table view"
        zh = m.group(3) or "表格视图"
        used_tables.add(name)
        head, rows = TB[name]
        return ('<details class="tv"><summary><span class="en">%s (Click to expand)</span><span class="zh">%s（点击展开）</span></summary>'
                '<div class="tablewrap">%s</div></details>') % (html.escape(en), html.escape(zh), table_html(head, rows))

    def table_repl(m):
        name = m.group(1)
        used_tables.add(name)
        head, rows = TB[name]
        return '<div class="tablewrap%s">%s</div>' % (" wide" if m.group(2) else "", table_html(head, rows))

    def label_repl(m):
        lab = labels[m.group(1)]
        return '<span class="en">%s</span><span class="zh">%s</span>' % (html.escape(lab["en"]), html.escape(lab["zh"]))

    body = re.sub(r"\[\[fig:([a-z0-9]+):([a-z0-9.]+)\]\]", fig_repl, body)
    body = re.sub(r"\[\[tv:([a-z0-9_]+)(?:\|([^|\]]*)\|([^|\]]*))?\]\]", tv_repl, body)
    body = re.sub(r"\[\[table:([a-z0-9_]+)(:wide)?\]\]", table_repl, body)
    body = re.sub(r"\[\[label:([a-z0-9.]+)\]\]", label_repl, body)
    left = re.findall(r"\[\[[a-z]+:[^\]]*\]\]", body)
    if left:
        raise SystemExit("unresolved placeholders: %r" % left[:5])

    data_json = json.dumps({"specs": F, "meta": meta}, ensure_ascii=False, separators=(",", ":"))
    data_json = data_json.replace("</", "<\\/").replace("<!--", "<\\!--")

    kjs = read(os.path.join(VENDOR, "katex.min.js"))
    ajs = read(os.path.join(VENDOR, "auto-render.min.js"))
    pjs = read(os.path.join(SRC, "page.js"))
    for name, js in (("katex.min.js", kjs), ("auto-render.min.js", ajs), ("page.js", pjs)):
        if "</script" in js.lower():
            raise SystemExit("%s holds a closing script tag" % name)
    kcss = katex_css()
    pcss = read(os.path.join(SRC, "page.css"))
    if "</style" in (kcss + pcss).lower():
        raise SystemExit("a stylesheet holds a closing style tag")

    page = [
        "<!DOCTYPE html>",
        '<html lang="en" data-lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; img-src data:\">",
        '<meta name="referrer" content="no-referrer">',
        '<meta name="robots" content="noindex, nofollow">',
        "<title>%s</title>" % html.escape(TITLE["en"]),
        '<script>try{if(window.localStorage.getItem("loop-page-lang")==="zh"){document.documentElement.setAttribute("data-lang","zh");}}catch(e){}</script>',
        "<style>%s</style>" % kcss,
        "<style>%s</style>" % pcss,
        "</head>",
        "<body>",
        '<svg aria-hidden="true" focusable="false" style="position:absolute;width:0;height:0;overflow:hidden"><defs>%s</defs></svg>' % MARKERS,
        '<div class="page pagewrap">',
        '<div class="langsw" role="group" aria-label="Language"><button type="button" data-lang="en" class="on" aria-pressed="true">English</button>'
        '<button type="button" data-lang="zh" aria-pressed="false">中文</button></div>',
        body,
        "</div>",
        '<script type="application/json" id="page-data">%s</script>' % data_json,
        "<script>%s</script>" % kjs,
        "<script>%s</script>" % ajs,
        "<script>%s</script>" % pjs,
        "</body>",
        "</html>",
        "",
    ]
    out = "\n".join(page)
    with open(os.path.join(HERE, "page_data.json"), "w", encoding="utf-8") as f:
        json.dump({"specs": F, "meta": meta}, f, ensure_ascii=False, indent=0)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    os.chmod(OUT, 0o600)
    unused = sorted(set(F) - used_figs)
    print("wrote %s: %d bytes; figures placed %d (specs inlined %d); tables %d" % (OUT, len(out.encode("utf-8")), len(used_figs), len(F), len(used_tables)))
    print("specs not placed as the default view (reached through a control):", ", ".join(unused))
    print("tables not used:", ", ".join(sorted(set(TB) - used_tables)) or "none")
    return 0


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(build())

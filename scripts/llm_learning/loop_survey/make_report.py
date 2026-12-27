import html
import json
import math
import os
import re
import sys

from markdown_it import MarkdownIt

import diagrams
from svgkit import hit, textwidth, tip, wrap

HERE = os.path.dirname(os.path.abspath(__file__))
TRICHORD = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SOURCE = os.path.join(HERE, "LOOP_SURVEY.md")
TRAINING = os.path.join(HERE, "training.md")
KV = os.path.join(HERE, "kv.md")
PAGE_CSS = os.path.join(HERE, "..", "loop_late_switch", "build", "src", "page.css")
OUT = os.path.join(TRICHORD, "reports", "llm_learning", "2026-11-24_loop_survey.html")
TITLE = "Looped Transformer 调研"

SANS = ('system-ui,-apple-system,"Segoe UI","Helvetica Neue",Arial,"PingFang SC","Hiragino Sans GB",'
        '"Microsoft YaHei","Noto Sans CJK SC",sans-serif')

EXTRA_CSS = (
    ".page{max-width:1344px}"
    "main > p, .panel > p, .panel > ul, .panel > ol, .panel > h4, .panel > pre, .panel > figure,"
    ".subpanel > p, .subpanel > ul, .subpanel > ol, .subpanel > h4, .subpanel > pre, .subpanel > figure,"
    "header.top > *{max-width:1000px}"
    ".panel > .tablewrap.wide, .subpanel > .tablewrap.wide{max-width:1300px;clear:both}"
    "main li{margin:4px 0}"
    "header.top > p.related{margin:6px 0 0;font-size:15px}"
    "#panel-s2-8 > h4, #panel-s2-9 > h4{font-size:19px;margin-top:36px}#panel-s2-8 > h4:first-child, #panel-s2-9 > h4:first-child{margin-top:8px}"
    ".subpanel > p.verdict{background:#eaf1fb;border-left:4px solid #4f7cc0;padding:7px 14px;border-radius:0 6px 6px 0}"
    "@media (prefers-color-scheme: dark){.subpanel > p.verdict{background:#1f2a3a;border-left-color:#8ea3c2}}"
    ":root{--seg-bg:#f2f2f2;--seg-line:#e1e1e1;--seg-on:#ffffff;--seg-ring:#9db3d4}"
    "@media (prefers-color-scheme: dark){:root{--seg-bg:#1d1d1d;--seg-line:#2f2f2f;--seg-on:#2b2b2b;--seg-ring:#8ea3c2}}"
    ".tabs, .subtabs{position:sticky;z-index:5;background:var(--bg)}"
    ".tabs{top:0;margin:20px 0 0;padding:8px 0 6px}"
    ".subtabs{top:var(--tabh,54px);z-index:4;padding:4px 0 8px}"
    ".seg{display:inline-flex;flex-wrap:wrap;gap:4px;padding:4px;background:var(--seg-bg);"
    "border:1px solid var(--seg-line);border-radius:11px}"
    ".seg button{font:inherit;font-family:" + SANS + ";font-size:14.5px;line-height:1.4;color:var(--ink2);"
    "background:transparent;border:1px solid transparent;border-radius:8px;margin:0;padding:6px 16px;cursor:pointer}"
    ".subtabs .seg button{font-size:13.5px;padding:5px 13px}"
    ".seg button:hover{color:var(--ink)}"
    ".seg button.on{color:var(--ink);background:var(--seg-on);border-color:var(--seg-ring);font-weight:600}"
    ".seg button:focus-visible{outline:2px solid var(--link);outline-offset:1px}"
    ".panel, .subpanel{display:none}"
    ".panel.on, .subpanel.on{display:block}"
    ".panel > :first-child, .subpanel > :first-child{margin-top:18px}"
    ".panel > .subtabs:first-child{margin-top:0}"
    "pre{background:var(--soft);border-radius:8px;padding:12px 16px;overflow-x:auto;font-size:14.5px;line-height:1.55}"
    "pre code{font-size:1em}"
    "p code, li code, td code{background:var(--soft);padding:1px 5px;border-radius:4px}"
    "figure{margin:18px 0 26px}"
    "figure img{display:block;width:100%;height:auto;border:1px solid var(--rule);border-radius:6px;background:#fff}"
    ".subpanel > figure figcaption{max-width:1000px}"
    ".subpanel > figure.gain.wide, .subpanel > figure.gain.wide figcaption{max-width:1300px}"
    ".subpanel > figure.gain{margin:8px auto 10px}"
    ".subpanel > p.meta{font-size:14.5px;line-height:1.6;color:var(--ink2);margin:2px 0 6px}"
    ".subpanel > p.src{font-size:13.5px;line-height:1.55;color:var(--ink3);margin:2px 0 30px}"
    "svg.chart .hit{fill:var(--ink3);fill-opacity:0;outline:none}"
    "svg.chart .hit:hover, svg.chart .hit:focus{fill-opacity:.09}"
    "svg.chart .bar, svg.chart .t{pointer-events:none}"
    "svg.chart .t.mu{fill:var(--ink3);font-size:11px}"
    ".tip .tn{margin-top:5px;color:var(--ink2)}"
    "svg.chart .t.seglab{fill:#111;font-weight:600}"
    ".rm{color:var(--ink3);font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.8em}"
)

TAB_JS = (
    "(function(){"
    "var bar=document.querySelector('.tabs');"
    "function pin(){document.documentElement.style.setProperty('--tabh',bar.offsetHeight+'px');}"
    "function activate(b){[].forEach.call(b.parentNode.children,function(x){var on=x===b;"
    "x.classList.toggle('on',on);x.setAttribute('aria-selected',on?'true':'false');"
    "document.getElementById(x.getAttribute('aria-controls')).classList.toggle('on',on);});}"
    "function open(id){var p=document.getElementById('panel-'+id);"
    "if(!p&&/^[\\w-]+$/.test(id))p=document.querySelector('[data-alias~=\"'+id+'\"]');if(!p)return null;"
    "var top=p.closest('.panel');activate(document.getElementById('tab-'+top.id.slice(6)));"
    "if(p!==top)activate(document.getElementById('tab-'+p.id.slice(6)));return p;}"
    "function lift(p){var h=bar.offsetHeight;"
    "if(p.classList.contains('subpanel'))h+=p.parentNode.querySelector('.subtabs').offsetHeight;"
    "var y=p.getBoundingClientRect().top+window.scrollY-h;if(window.scrollY>y)window.scrollTo(0,y);}"
    "function follow(){var id=decodeURIComponent(location.hash.slice(1));if(id)open(id);}"
    "[].forEach.call(document.querySelectorAll('[role=tab]'),function(b){b.addEventListener('click',function(){"
    "var p=open(b.id.slice(4));var s=p.querySelector('.subpanel.on');"
    "history.replaceState(null,'','#'+(s||p).id.slice(6));lift(p);});});"
    "window.addEventListener('resize',pin);window.addEventListener('hashchange',follow);pin();follow();"
    "})();"
)

SHORT = {"s2-2": "从头还是中途", "s2-3": "循环层/轮", "s2-5": "架构详解"}

MERGE = {"s2-4", "s2-6"}

RENAME = {"s2-5": "架构详解"}

PAPERS = (
    ("ELR 30B-A3B", "ELR 30B-A3B（论文）"),
    ("ELR 4B", "ELR 4B（论文）"),
    ("Dory1.0-4B", "Dory1.0-4B（论文）"),
    ("UpLoop（蚂蚁）", "UpLoop（论文，蚂蚁）"),
    ("Closing the Loop", "Closing the Loop（论文）"),
    ("SMELT", "SMELT（论文）"),
    ("Foil", "Foil（论文）"),
    ("ELR", "ELR（论文）"),
    ("ELR，75 % 处打开并加零初始化的轮数调制", "ELR（论文），75 % 处打开并加零初始化的轮数调制"),
    ("UpLoop（上交）", "UpLoop（论文，上交）"),
    ("ELR 4B、30B-A3B", "ELR 4B、30B-A3B（论文）"),
    ("Done Right I", "Done Right I（论文）"),
    ("LatentLoop", "LatentLoop（论文）"),
    ("ELR 4B（十项平均）", "ELR 4B（论文，十项平均）"),
    ("Dory（12 项平均）", "Dory（论文，12 项平均）"),
    ("UpLoop（蚂蚁，20 项平均，每加一轮的增量）", "UpLoop（论文，蚂蚁，20 项平均，每加一轮的增量）"),
    ("Scaling Laws LoopMoE（相对 1 轮）‡", "Scaling Laws LoopMoE（论文，相对 1 轮）‡"),
    ("Closing the Loop（改造）", "Closing the Loop（论文，改造）"),
    ("LoopRes（改造，11-25 补）", "LoopRes（论文，改造，11-25 补）"),
    ("Shared Memory（IBM / Cornell）", "Shared Memory（论文，IBM / Cornell）"),
    ("FAIR（PLT）", "FAIR（论文，PLT）"),
    ("KV Replay", "KV Replay（论文）"),
    ("BeNice", "BeNice（论文）"),
    ("Dory、ELR", "Dory、ELR（论文）"),
    ("UpLoop（蚂蚁），推理时直接换", "UpLoop（论文，蚂蚁），推理时直接换"),
)

PAPER_LINK = re.compile(
    r'(<tr>\n<td>\d+</td>\n<td><a target="_blank" rel="noopener noreferrer" '
    r'href="https://(?:arxiv\.org|aclanthology\.org)/[^"]*">[^<]*</a>)(（)?')


def mark_papers(body):
    for cell, marked in PAPERS:
        old = "<tr>\n<td>%s</td>" % cell
        if old not in body:
            raise SystemExit("table cell not found: %s" % cell)
        body = body.replace(old, "<tr>\n<td>%s</td>" % marked)
    return PAPER_LINK.sub(lambda m: m.group(1) + ("（论文，" if m.group(2) else "（论文）"), body)

LAYERS = (
    ("GLM-5.4", "78 层", (26, 28, 24), ("26", "28", "24"), "L1–26 / L27–54 / L55–78"),
    ("ELR 4B、30B-A3B", "52 层", (14, 24, 14), ("14", "24", "14"), ""),
    ("Done Right I", "28 层", (8, 12, 8), ("8", "12", "8"), ""),
    ("Inkling 2 Mini", "24 层", (6, 12, 6), ("6", "12", "6"), ""),
    ("SMELT", "10–30 层", (1, 2, 1), ("¼", "½", "¼"), "中间一半"),
    ("LatentLoop", "12–20 层", (1, 2, 1), ("¼", "½", "¼"), "1/4、1/2、1/4"),
    ("Dory1.0-4B", "72 层", (16, 40, 16), ("16", "40", "16"), ""),
)

SCORES = os.path.join(HERE, "scores.json")

COST_CAPTION = (
    "每个 token 多执行的层数，约等于每步训练和推理算力的增加：（轮数 − 1）× 循环块层数 ÷ 总层数，轮数与下面各模型的分数对应。"
    "只按层的执行次数估，不含 embedding 和随长度增长的 attention 部分。SMELT 的对照按每 token 训练 FLOPs 对齐（循环版更窄），"
    "这里用论文给的 FLOPs 差。鼠标移到柱上可看层数和训练总算力。"
)

CHART_JS = (
    "(function(){"
    "[].forEach.call(document.querySelectorAll('.figbox'),function(box){"
    "var tip=box.querySelector('.tip');if(!tip)return;"
    "function show(h,x,y){tip.innerHTML=h.getAttribute('data-tip');tip.style.display='block';"
    "var left=Math.max(0,Math.min(x+14,box.clientWidth-tip.offsetWidth));"
    "var top=y-tip.offsetHeight-12;if(top<0)top=y+16;tip.style.left=left+'px';tip.style.top=top+'px';}"
    "function hide(){tip.style.display='none';}"
    "[].forEach.call(box.querySelectorAll('.hit'),function(h){"
    "h.addEventListener('mousemove',function(e){var r=box.getBoundingClientRect();show(h,e.clientX-r.left,e.clientY-r.top);});"
    "h.addEventListener('mouseleave',hide);h.addEventListener('blur',hide);"
    "h.addEventListener('focus',function(){var r=box.getBoundingClientRect(),b=h.getBoundingClientRect();"
    "show(h,b.left-r.left+b.width/2,b.top-r.top+40);});"
    "});});"
    "})();"
)


def number(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


def signed(v, digits=1):
    return (("%+." + str(digits) + "f") % v).replace("-", "−")




def ticks(lo, hi):
    pad = 0.1 * (hi - lo)
    lo, hi = (lo - pad if lo < 0 else lo), (hi + pad if hi > 0 else hi)
    for step in (1, 2, 5, 10, 20, 25, 50, 100, 200, 500):
        low, high = step * math.floor(lo / step), step * math.ceil(hi / step)
        if (high - low) / step <= 6:
            return step, low, high
    raise SystemExit("values out of range for the chart scale")


def column(x, w, zero, end):
    r = min(4.0, abs(zero - end))
    if end <= zero:
        return "M%.1f %.1f V%.1f A%.1f %.1f 0 0 1 %.1f %.1f H%.1f A%.1f %.1f 0 0 1 %.1f %.1f V%.1f Z" % (
            x, zero, end + r, r, r, x + r, end, x + w - r, r, r, x + w, end + r, zero)
    return "M%.1f %.1f V%.1f A%.1f %.1f 0 0 0 %.1f %.1f H%.1f A%.1f %.1f 0 0 0 %.1f %.1f V%.1f Z" % (
        x, zero, end - r, r, r, x + r, end, x + w - r, r, r, x + w, end - r, zero)






def grid(out, step, low, high, ypos, left, right):
    for v in range(int(low), int(high) + 1, step):
        y = ypos(v)
        out.append('<line class="%s" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % ("axis" if v == 0 else "grid", left, right, y, y))
        out.append('<text class="t tk" x="%d" y="%.1f" text-anchor="end">%s %%</text>' % (left - 10, y + 4, str(v).replace("-", "−")))




def bar_chart(bars, title, width, show_title):
    height, left, right, top, bottom = 330, 58, 8, 40 if show_title else 26, 62
    values = [b[0] for b in bars]
    step, low, high = ticks(min([0] + values), max([0] + values))
    plot = height - top - bottom
    floor = top + plot
    band = (width - left - right) / len(bars)

    def ypos(v):
        return top + plot * (high - v) / (high - low)

    zero = ypos(0)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="柱状图：%s">' % (width, height, html.escape(title))]
    if show_title:
        out.append('<text class="t lab b" x="0" y="16">%s</text>' % html.escape(title))
    grid(out, step, low, high, ypos, left, width - right)
    for i, (value, label, lines, content) in enumerate(bars):
        cx = left + band * (i + 0.5)
        out.append(hit(left + band * i + 3, top - 24, band - 6, height - top + 18, "%s：%s" % (lines[0][1], label), content))
        end = ypos(value)
        out.append('<path class="bar f-c1" d="%s"/>' % column(cx - 12, 24, zero, end))
        out.append('<text class="t lab b" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (cx, end - 8 if value >= 0 else end + 17, label))
        for j, (cls, text) in enumerate(lines):
            out.append('<text class="%s" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (cls, cx, floor + 22 + 17 * j, html.escape(text)))
    out.append("</svg>")
    return "".join(out)


def pair_chart(chart):
    rows = chart["rows"]
    width = 1000 if len(rows) <= 12 else 1300
    left, right, plot = 58, 8, 230
    title = chart.get("title", "")
    top = 86 if title else 68
    band = (width - left - right) / len(rows)
    longest = max(textwidth(r["name"]) for r in rows)
    turn = longest > band - 8
    bottom = int(longest * 0.58 + 30) if turn else 40
    height = top + plot + bottom
    peak = max(max(r["base"], r["loop"]) for r in rows)
    step, low, high = ticks(0, peak)
    if peak <= 100 < high:
        step, low, high = 20, 0, 100

    def ypos(v):
        return top + plot * (high - v) / (high - low)

    zero = ypos(0)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="分组柱状图：%s对%s的逐项分数">' % (
        width, height, html.escape(chart["base"]), html.escape(chart["loop"]))]
    y = 16
    if title:
        out.append('<text class="t lab b" x="0" y="16">%s</text>' % html.escape(title))
        y = 38
    x = 0
    for cls, label in (("f-ref", chart["base"]), ("f-c1", chart["loop"])):
        out.append('<rect class="%s" x="%.1f" y="%d" width="12" height="12" rx="3"/>' % (cls, x, y - 10))
        out.append('<text class="t lab" x="%.1f" y="%d">%s</text>' % (x + 18, y, html.escape(label)))
        x += 18 + textwidth(label) + 22
    grid(out, step, low, high, ypos, left, width - right)
    bw = min(22.0, (band - 12) / 2)
    extras = chart.get("extra_labels", [])
    for i, r in enumerate(rows):
        cx = left + band * (i + 0.5)
        diff = r["loop"] - r["base"]
        rel = signed(100 * (r["loop"] / r["base"] - 1)) + " %" if r["base"] else "—"
        pairs = [(chart["base"], number(r["base"])), (chart["loop"], number(r["loop"])), ("差", "%s 分（%s）" % (signed(diff, 2), rel))]
        pairs += [(k, number(v)) for k, v in zip(extras, r.get("extra", []))]
        out.append(hit(left + band * i + 2, top - 8, band - 4, height - top + 4, "%s：%s %s，%s %s" % (
            r["name"], chart["base"], number(r["base"]), chart["loop"], number(r["loop"])), tip(r["name"], pairs, r.get("note", ""))))
        out.append('<path class="bar f-ref" d="%s"/>' % column(cx - bw - 1, bw, zero, ypos(r["base"])))
        out.append('<path class="bar f-c1" d="%s"/>' % column(cx + 1, bw, zero, ypos(r["loop"])))
        peak = ypos(max(r["base"], r["loop"]))
        share = (signed(100 * (r["loop"] / r["base"] - 1), 0 if abs(r["loop"] / r["base"] - 1) >= 1 else 1) + " %") if r["base"] else "—"
        out.append('<text class="t lab b" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (cx, peak - 22, ("%+.2f" % diff).rstrip("0").rstrip(".").replace("-", "−")))
        out.append('<text class="t sm" x="%.1f" y="%.1f" text-anchor="middle">(%s)</text>' % (cx, peak - 8, share))
        if turn:
            out.append('<text class="t lab" transform="translate(%.1f %.1f) rotate(-35)" text-anchor="end">%s</text>' % (
                cx + 4, zero + 14, html.escape(r["name"])))
        else:
            out.append('<text class="t lab" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (cx, zero + 20, html.escape(r["name"])))
    out.append("</svg>")
    return wrap("".join(out), width)


def layer_chart():
    width, left, right, top, row, thick = 1000, 200, 64, 62, 42, 26
    span = width - left - right
    height = top + row * len(LAYERS) + 8
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="横向分段条：各模型的前段、循环块、后段占总深度的比例">' % (width, height)]
    x = 0
    for cls, label in (("f-c1", "不循环（前段、后段）"), ("f-c2", "循环块")):
        out.append('<rect class="%s" x="%.1f" y="6" width="12" height="12" rx="3"/>' % (cls, x))
        out.append('<text class="t lab" x="%.1f" y="16">%s</text>' % (x + 18, html.escape(label)))
        x += 18 + textwidth(label) + 22
    for v in range(0, 101, 25):
        gx = left + span * v / 100
        out.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (gx, gx, top - 8, height - 6))
        out.append('<text class="t tk" x="%.1f" y="%d" text-anchor="middle">%d %%</text>' % (gx, top - 14, v))
    out.append('<text class="t" x="%d" y="%d" text-anchor="end">深度</text>' % (left - 12, top - 14))
    for i, (name, total, parts, labels, note) in enumerate(LAYERS):
        y = top + row * i + (row - thick) / 2
        whole = float(sum(parts))
        share = 100 * parts[1] / whole
        pairs = [("总层数", total), ("前段 / 循环块 / 后段", " / ".join(labels)), ("循环块占比", "%.0f %%" % share)]
        out.append(hit(4, top + row * i + 1, width - 8, row - 2, "%s：循环块占 %.0f %%" % (name, share), tip(name, pairs, note)))
        out.append('<text class="t lab b" x="%d" y="%.1f" text-anchor="end">%s</text>' % (left - 12, y + 12, html.escape(name)))
        out.append('<text class="t sm" x="%d" y="%.1f" text-anchor="end">%s</text>' % (left - 12, y + 26, html.escape(total)))
        start = 0
        for j, (count, label) in enumerate(zip(parts, labels)):
            x0 = left + span * start / whole + (1 if j else 0)
            x1 = left + span * (start + count) / whole - (1 if j < 2 else 0)
            out.append('<rect class="bar %s" x="%.1f" y="%.1f" width="%.1f" height="%d" rx="4"/>' % (
                "f-c2" if j == 1 else "f-c1", x0, y, x1 - x0, thick))
            if x1 - x0 > textwidth(label) + 10:
                out.append('<text class="t seglab" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % ((x0 + x1) / 2, y + 17.5, label))
            start += count
        out.append('<text class="t lab b" x="%d" y="%.1f">%.0f %%</text>' % (width - right + 12, y + 17.5, share))
    out.append("</svg>")
    return wrap("".join(out), width, "按总深度归一化：条的长度都是 100 %，橙色是循环块的位置和占比，段内数字是层数（SMELT、LatentLoop 原文只给了比例）。")


def evidence():
    with open(SCORES, encoding="utf-8") as f:
        models = json.load(f)["models"]
    costs = []
    for m in models:
        c = m["compute"]
        if "value" in c:
            value, sub, pairs = c["value"], c["sub"], [("增加", signed(c["value"]) + " %")]
        else:
            layers, block, rounds = c["layers"], c["block"], c["rounds"]
            value = 100.0 * (rounds - 1) * block / layers
            sub = "%d 层 × %d 轮" % (block, rounds)
            pairs = [("循环块", "%d / %d 层" % (block, layers)), ("轮数", str(rounds)),
                     ("层执行次数", "%d → %d" % (layers, layers + (rounds - 1) * block)), ("增加", "+%.0f %%" % value)]
        label = ("+%.0f %%" if value >= 10 else "+%.1f %%") % value
        costs.append((value, label, (("t lab", c["name"]), ("t sm", c["size"]), ("t mu", sub)),
                      tip("%s %s" % (c["name"], c["size"]), pairs, c["note"])))
    out = ["<h4>每个 token 的算力增加</h4>\n", wrap(bar_chart(costs, "每个 token 的算力增加", 1300, False), 1300, COST_CAPTION)]
    for m in models:
        out.append("<h4>%s</h4>\n" % html.escape(m["title"]))
        out.append('<p class="meta">%s</p>\n' % html.escape(m["meta"]))
        for chart in m["charts"]:
            out.append(pair_chart(chart))
        if "length" in m:
            bars = [(v, signed(v) + " %", (("t lab", name),), tip(name, [("平均输出长度", "%s（%s %%）" % (tokens, signed(v)))]))
                    for name, v, tokens in m["length"]["rows"]]
            out.append(wrap(bar_chart(bars, m["length"]["title"], 1000, True), 1000))
        if "text" in m:
            out.append("<p>%s</p>\n" % html.escape(m["text"]))
        if "caption" in m:
            out.append('<p class="src">%s</p>\n' % html.escape(m["caption"]))
    return "".join(out)


def read(path, mode="r"):
    with open(path, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
        return f.read()


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit("expected exactly one occurrence of %r" % old[:80])
    return text.replace(old, new)


def number_id(text):
    m = re.match(r"(\d+)(?:\.(\d+))?\.?\s", text)
    if not m:
        return None
    return "s" + m.group(1) + ("-" + m.group(2) if m.group(2) else "")


def headings(body):
    def repl(m):
        level, text = m.group(1), m.group(2)
        hid = number_id(html.unescape(re.sub(r"<[^>]+>", "", text)))
        if hid is None:
            return m.group(0)
        return '<h%s id="%s">%s</h%s>' % (level, hid, text, level)

    return re.sub(r"<h([23])>(.*?)</h\1>", repl, body)


def button(bid, label, on):
    return '<button type="button" role="tab" id="tab-%s" aria-controls="panel-%s" aria-selected="%s"%s>%s</button>' % (
        bid, bid, "true" if on else "false", ' class="on"' if on else "", label)


def subtabs(content):
    parts = re.split(r'(?=<h3 id="s\d+-\d+">)', content)
    if len(parts) == 1:
        return content
    groups = []
    for part in parts[1:]:
        m = re.match(r'<h3 id="(s\d+-\d+)">(.*?)</h3>\n?', part)
        bid, title = m.group(1), re.sub(r"^\d+\.\d+\s*", "", m.group(2))
        title = RENAME.get(bid, title)
        if bid in MERGE:
            groups[-1][2].append((bid, title, part[m.end():]))
        else:
            groups.append([bid, SHORT.get(bid, title), [(bid, title, part[m.end():])]])
    buttons, panels = [], []
    for i, (bid, label, pieces) in enumerate(groups):
        on = i == 0
        buttons.append(button(bid, label, on))
        if len(pieces) == 1:
            inner = pieces[0][2]
        else:
            inner = "".join("<h4>%s</h4>\n%s" % (title, text) for _, title, text in pieces)
        alias = " ".join(pid for pid, _, _ in pieces[1:])
        panels.append('<div class="subpanel%s" role="tabpanel" id="panel-%s" aria-labelledby="tab-%s"%s>\n%s</div>\n' % (
            " on" if on else "", bid, bid, ' data-alias="%s"' % alias if alias else "", inner))
    return parts[0] + '<nav class="subtabs"><div class="seg" role="tablist">%s</div></nav>\n' % "".join(buttons) + "".join(panels)


def tabs(body):
    sections = re.split(r'(?=<h2 id="s\d+">)', body)[1:]
    if not sections:
        raise SystemExit("no numbered sections found")
    buttons, panels = [], []
    for i, section in enumerate(sections):
        m = re.match(r'<h2 id="(s\d+)">(.*?)</h2>\n?', section)
        sid, on = m.group(1), i == 0
        label = re.sub(r"^\d+\.\s*", "", re.split("[：，]", m.group(2), maxsplit=1)[0])
        buttons.append(button(sid, label, on))
        panels.append('<section class="panel%s" role="tabpanel" id="panel-%s" aria-labelledby="tab-%s">\n%s</section>\n' % (
            " on" if on else "", sid, sid, subtabs(section[m.end():])))
    return '<nav class="tabs"><div class="seg" role="tablist">%s</div></nav>\n' % "".join(buttons) + "".join(panels)


def verdict(text):
    for label in ("结论：", "要点："):
        text = text.replace("<p><strong>%s" % label, '<p class="verdict"><strong>%s' % label)
    return text


def main():
    lines = read(SOURCE).split("\n")
    if not lines[0].startswith("# "):
        raise SystemExit("the survey does not start with a title line")
    title = TITLE
    first = next(i for i, line in enumerate(lines) if line.startswith("## "))
    body_md = "\n".join(lines[first:])

    md = MarkdownIt("commonmark", {"html": False, "breaks": True}).enable("table")
    body = md.render(body_md)
    body = body.replace("<table>", '<div class="tablewrap wide"><table>').replace("</table>", "</table></div>")
    body = body.replace('<a href="http', '<a target="_blank" rel="noopener noreferrer" href="http')
    body = replace_once(body, "<p>反面证据：", "<h4>反面证据</h4>\n<p>")
    body = replace_once(body, "<h4>反面证据</h4>", evidence() + "<h4>反面证据</h4>")
    at = body.index("</table></div>\n", body.index("<h3>2.3 循环哪些层</h3>")) + len("</table></div>\n")
    body = body[:at] + layer_chart() + body[at:]
    body = replace_once(body, "<h3>2.6 ", diagrams.figures() + "<h3>2.6 ")
    body = mark_papers(body)
    body = replace_once(body, "<p>来自 <code>production/ultra_461b_phase1.sh</code>（megatron-lm <code>ultra-prod</code>）。</p>\n", "")
    body = replace_once(body, "17 项平均 50.98 / 55.01", "17 项平均 50.97 / 55.51（已按原文更正）")
    sparse = re.search(r"<li>(稀疏是循环有效的前提：[^<]*)</li>\n", body)
    if not sparse:
        raise SystemExit("2.7 sparsity bullet not found")
    body = replace_once(body, "中途改造。</strong>", "中途改造。</strong> " + sparse.group(1))
    start = body.index("<h3>2.7 MoE 的路由</h3>")
    end = body.index("<h3>", start + 1)
    if body[start:end].count("<li>") != 3:
        raise SystemExit("2.7 no longer has the three bullets this build drops")
    body = body[:start] + body[end:]
    body = replace_once(body, "<td>每轮重新路由</td>\n<td>2.7</td>", "<td>每轮重新路由</td>\n<td>2.8</td>")
    start = body.index("<h3>2.8 训练怎么做</h3>\n") + len("<h3>2.8 训练怎么做</h3>\n")
    end = body.index("<h3>", start)
    if body[start:end].count("<tr>") != 6:
        raise SystemExit("2.8 is no longer the five-row table this build rewrites")
    body = body[:start] + verdict(md.render(read(TRAINING))) + body[end:]
    start = body.index("<h3>2.9 KV 怎么处理</h3>\n") + len("<h3>2.9 KV 怎么处理</h3>\n")
    end = body.index("<h3>", start)
    rest, hits = re.subn(r"<tr>\n<td>GLM-5.4</td>\n.*?</tr>\n", "", body[start:end], flags=re.S)
    if hits != 1:
        raise SystemExit("2.9 GLM-5.4 row not found")
    body = body[:start] + verdict(md.render(read(KV))) + rest + body[end:]
    start = body.index("<h3>2.11 GLM-5.4 的做法")
    body = body[:start] + body[body.index("<h2>", start):]
    body = replace_once(body, "<td>2.5、2.11</td>", "<td>2.5</td>")
    body = replace_once(body, "（GLM-5.4 的做法，见 2.11）", "（GLM-5.4 的做法，见 2.5）")
    start = body.index("<h2>4. 验证阶梯与工程清单</h2>")
    body = body[:start] + body[body.index("<h2>5. ", start):]
    body = tabs(headings(body))
    body = body.replace("[removed]", '<span class="rm">[removed]</span>')

    page = "\n".join([
        "<!DOCTYPE html>",
        '<html lang="zh-Hans" data-lang="zh">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:\">",
        '<meta name="referrer" content="no-referrer">',
        '<meta name="robots" content="noindex, nofollow">',
        "<title>%s</title>" % html.escape(title),
        "<style>%s</style>" % read(PAGE_CSS),
        "<style>%s</style>" % (EXTRA_CSS + diagrams.CSS),
        "<noscript><style>.panel, .subpanel{display:block}.tabs, .subtabs{display:none}</style></noscript>",
        "</head>",
        "<body>",
        '<div class="page pagewrap">',
        '<header class="top">',
        "<h1>%s</h1>" % html.escape(title),
        '<p class="related">相关：<a href="2026-12-02_loop_late_switch.html">C4 Loop 设计</a></p>',
        "</header>",
        "<main>",
        body,
        "</main>",
        "</div>",
        "<script>%s</script>" % TAB_JS,
        "<script>%s</script>" % CHART_JS,
        "</body>",
        "</html>",
        "",
    ])
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(page)
    os.chmod(OUT, 0o644)
    print("wrote %s: %d bytes" % (OUT, len(page.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

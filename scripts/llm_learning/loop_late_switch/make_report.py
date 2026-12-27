import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "build"))

import assemble

TRICHORD = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(TRICHORD, "reports", "llm_learning", "2026-12-02_loop_late_switch")

NOTE = (
    "<!-- Port of Runlong Liao's page \"Looping a Trained Transformer: What Does a Late Switch Buy?\" "
    "(working draft, 2026-12-02), made for Qiang Liu. Built by scripts/llm_learning/loop_late_switch/make_report.py "
    "from a copy of the original build on gb300 "
    "(/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/lp/report/qliu_page), "
    "first served at oci-jhb-slurm-2-vscode-01:8462/loop-8a27170953/ and shared in Slack group DM C0C69FMCN80 "
    "on 2026-12-02. Content, data, figures and formulas are those of the original; each file shows one language, "
    "the language switch is removed, and a style block widens the layout (text 1000px, wide figures 1300px). -->\n"
)
DOCTYPE = "<!DOCTYPE html>\n"
HEAD_EN = '<html lang="en" data-lang="en">'
HEAD_ZH = '<html lang="zh-Hans" data-lang="zh">'
LANG_MEMORY = (
    '<script>try{if(window.localStorage.getItem("loop-page-lang")==="zh")'
    '{document.documentElement.setAttribute("data-lang","zh");}}catch(e){}</script>\n'
)
LANG_SWITCH = (
    '<div class="langsw" role="group" aria-label="Language">'
    '<button type="button" data-lang="en" class="on" aria-pressed="true">English</button>'
    '<button type="button" data-lang="zh" aria-pressed="false">中文</button></div>\n'
)
HEAD_END = "</head>\n"
WIDE_CSS = (
    "<style>"
    ".page{max-width:1344px}"
    "main > p, main > ul, main > ol, main > h2, main > h3, main > h4, main > .callout, main > .eq, main > details,"
    "main > .tablewrap, main > .toc, main > .steps, header.top > *{max-width:1000px}"
    "figure{max-width:1000px}"
    "figure.wide{max-width:1300px}"
    "figcaption{max-width:1000px}"
    "main > .tablewrap.wide{max-width:1300px}"
    ".foot{max-width:1000px}"
    ".sn{width:284px}"
    "@media (max-width:1380px){ .sn{float:none;width:auto;max-width:1000px;margin:10px 0;border-top:0;"
    "border-left:2px solid var(--rule);padding:0 0 0 12px} }"
    "</style>\n"
)
TITLE_EN = "<title>%s</title>" % html.escape(assemble.TITLE["en"])


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit("expected exactly one occurrence of %r" % old[:80])
    return text.replace(old, new)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(path, 0o644)
    print("wrote %s: %d bytes" % (path, len(text.encode("utf-8"))))


TAB_CSS = (
    "<style>"
    ".tabs{position:sticky;top:0;z-index:5;background:var(--bg);margin:20px 0 0;padding:8px 0 6px}"
    ".tbar{display:inline-flex;flex-wrap:wrap;gap:4px;padding:4px;background:var(--soft);"
    "border:1px solid var(--rule);border-radius:11px}"
    ".tbar button{font:inherit;font-family:system-ui,-apple-system,\"Segoe UI\",\"Helvetica Neue\",Arial,\"PingFang SC\",\"Hiragino Sans GB\",\"Microsoft YaHei\",\"Noto Sans CJK SC\",sans-serif;font-size:14.5px;line-height:1.4;color:var(--ink2);background:transparent;"
    "border:1px solid transparent;border-radius:8px;margin:0;padding:6px 14px;cursor:pointer}"
    ".tbar button:hover{color:var(--ink)}"
    ".tbar button.on{color:var(--ink);background:var(--bg);border-color:#9db3d4;font-weight:600}"
    ".tbar button:focus-visible{outline:2px solid var(--link);outline-offset:1px}"
    ".panel{display:none}.panel.on{display:block}"
    ".panel > :first-child{margin-top:18px}"
    "</style>\n"
    "<noscript><style>.panel{display:block}.tabs{display:none}</style></noscript>\n"
)
TAB_JS = (
    "<script>(function(){"
    "var bar=document.querySelector('.tabs');"
    "function activate(b){[].forEach.call(b.parentNode.children,function(x){var on=x===b;"
    "x.classList.toggle('on',on);x.setAttribute('aria-selected',on?'true':'false');"
    "document.getElementById(x.getAttribute('aria-controls')).classList.toggle('on',on);});}"
    "function reveal(id){var el=id&&document.getElementById(id);if(!el)return null;"
    "var p=el.closest('.panel');if(p)activate(document.getElementById('tab-'+p.id.slice(6)));return el;}"
    "function go(el){window.scrollTo(0,el.getBoundingClientRect().top+window.scrollY-bar.offsetHeight-8);}"
    "function follow(){var el=reveal(decodeURIComponent(location.hash.slice(1)));if(el)go(el);}"
    "[].forEach.call(bar.querySelectorAll('[role=tab]'),function(b){b.addEventListener('click',function(){"
    "activate(b);history.replaceState(null,'','#'+b.id.slice(4));"
    "var y=bar.getBoundingClientRect().top+window.scrollY;if(window.scrollY>y)window.scrollTo(0,y);});});"
    "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^=\"#\"]');"
    "if(!a)return;var id=decodeURIComponent(a.getAttribute('href').slice(1));var el=reveal(id);if(!el)return;"
    "e.preventDefault();history.pushState(null,'','#'+id);go(el);});"
    "window.addEventListener('hashchange',follow);follow();"
    "})();</script>\n"
)


def widen(css):
    def repl(m):
        parts = m.group(1).split(",")
        extra = [x.replace("main >", "main > .panel >") for x in parts if "main >" in x]
        return ",".join(parts + extra) + "{"
    return re.sub(r"([^{}<>]*main >[^{}<]*)\{", repl, css)


def tabify(page):
    toc = re.search(r'<nav class="toc".*?</nav>\n', page, flags=re.S)
    labels = dict(re.findall(r'<li><a href="#([\w-]+)">(.*?)</a></li>', toc.group(0)))
    page = page.replace(toc.group(0), "")
    start = page.index("<main>\n") + len("<main>\n")
    end = page.index("</main>")
    parts = re.split(r'(?=<h2 id="[\w-]+">)', page[start:end])
    lead, sections = parts[0], parts[1:]
    buttons, panels = [], []
    for i, section in enumerate(sections):
        sid = re.match(r'<h2 id="([\w-]+)">', section).group(1)
        on = i == 0
        section = re.sub(r'(<span class="(?:en|zh)">)\d+\.\s*', r"\1", section, count=2)
        buttons.append('<button type="button" role="tab" id="tab-%s" aria-controls="panel-%s" aria-selected="%s"%s>%s</button>' % (
            sid, sid, "true" if on else "false", ' class="on"' if on else "", labels[sid]))
        panels.append('<section class="panel%s" role="tabpanel" id="panel-%s" aria-labelledby="tab-%s">\n%s%s</section>\n' % (
            " on" if on else "", sid, sid, lead if on else "", section))
    nav = '<nav class="tabs"><div class="tbar" role="tablist">%s</div></nav>\n' % "".join(buttons)
    head, rest = page.split("</head>", 1)
    page = widen(head) + TAB_CSS + "</head>" + rest
    start = page.index("<main>\n") + len("<main>\n")
    end = page.index("</main>")
    page = page[:start] + nav + "".join(panels) + page[end:]
    return replace_once(page, "</body>", TAB_JS + "</body>")


def main():
    assemble.build()
    with open(assemble.OUT, encoding="utf-8") as f:
        page = f.read()
    page = replace_once(page, DOCTYPE, DOCTYPE + NOTE)
    page = replace_once(page, LANG_MEMORY, "")
    page = replace_once(page, LANG_SWITCH, "")
    page = replace_once(page, HEAD_END, WIDE_CSS + HEAD_END)
    page, hits = re.subn(r'<p class="(?:status|lede) (?:en|zh)">.*?</p>\n', "", page)
    if hits != 4:
        raise SystemExit("expected the status and lede lines in both languages")
    page = tabify(page)
    page, hits = re.subn(r'<h2 id="overview">.*?</h2>\n', "", page)
    if hits != 1:
        raise SystemExit("overview heading not found")
    write(OUT + "_en.html", page)
    zh = replace_once(page, HEAD_EN, HEAD_ZH)
    zh = replace_once(zh, TITLE_EN, "<title>C4 Loop 设计</title>")
    zh = replace_once(zh, '<h1 class="zh">%s</h1>' % assemble.TITLE["zh"], '<h1 class="zh">C4 Loop 设计</h1>')
    write(OUT + ".html", zh)
    return 0


if __name__ == "__main__":
    sys.exit(main())

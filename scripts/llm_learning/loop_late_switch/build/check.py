#!/usr/bin/env python3
"""Checks of the assembled page. Reads ../index.html (and the data files, for the
number audit); prints a report and also writes it to build/check_log.txt.

 1. the HTML parses and every tag is closed in order
 2. the inline JSON parses; every figure / control / anchor reference resolves
 3. formulas: delimiters, braces, \\left/\\right and environments balance
 4. no http(s) URL except XML namespace identifiers inside the KaTeX library
 5. no private string (paths, user names, job ids, node or tool names, the teacher's name)
 6. option names (--loop-...) only inside the recipe table
 7. English and Chinese blocks alternate and hold the same numbers and formulas
 8. every "step N" is followed by its share of the run
 9. the page's own script: brackets and quotes balance; every identifier is declared
10. numbers of the English text that are found in no data file (a list to read by hand)
"""
import json
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, "index.html")

VOID = {"meta", "br", "hr", "img", "input", "link", "source", "wbr", "col", "area", "base", "embed", "track"}
OUT = []
FAIL = [0]


def say(s=""):
    OUT.append(s)


def bad(s):
    FAIL[0] += 1
    say("  FAIL: " + s)


class P(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.ids = {}
        self.hrefs = []
        self.scripts = []      # (attrs, text)
        self.styles = []
        self.cur_raw = None
        self.blocks = []       # (lang, text, where) of the outermost language-classed elements
        self.lang_depth = None
        self.lang_cur = None
        self.text_all = []     # visible text outside script / style
        self.recipe_depth = None
        self.text_recipe = []
        self.text_nonrecipe = []
        self.figs = []         # (id, data-spec)
        self.ctl = []          # (kind, attrs)
        self.in_svg = 0
        self.text_nosvg_en = []
        self.tags = []

    def _start(self, tag, attrs, selfclose):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == "script" and a.get("src"):
            self.scripts.append((a, ""))
        if "id" in a:
            if a["id"] in self.ids:
                self.errors.append("duplicate id %s" % a["id"])
            self.ids[a["id"]] = tag
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        cls = (a.get("class") or "").split()
        if "figbox" in cls:
            self.figs.append((a.get("id"), a.get("data-spec")))
        if tag == "button" and a.get("data-spec"):
            self.ctl.append(("button", a))
        if tag == "div" and "seg" in cls and a.get("data-fig"):
            self.ctl.append(("seg", a))
        if tag == "input" and "stepper" in cls:
            self.ctl.append(("slider", a))
        if tag in VOID or selfclose:
            return
        self.stack.append(tag)
        depth = len(self.stack)
        if tag == "svg":
            self.in_svg += 1
        if tag in ("script", "style"):
            self.cur_raw = [a, []]
        if a.get("id") == "recipe":
            self.recipe_depth = "pending"
        if self.lang_depth is None and ("en" in cls or "zh" in cls):
            self.lang_depth = depth
            self.lang_cur = ["en" if "en" in cls else "zh", [], "%s.%s line %d" % (tag, ".".join(cls), self.getpos()[0])]

    def handle_starttag(self, tag, attrs):
        self._start(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self._start(tag, attrs, True)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append("line %d: </%s> closes <%s>" % (self.getpos()[0], tag, self.stack[-1] if self.stack else "nothing"))
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
            else:
                return
        if self.lang_depth is not None and len(self.stack) == self.lang_depth:
            self.blocks.append((self.lang_cur[0], "".join(self.lang_cur[1]), self.lang_cur[2]))
            self.lang_depth = None
            self.lang_cur = None
        if tag == "svg":
            self.in_svg -= 1
        if tag in ("script", "style") and self.cur_raw is not None:
            (self.scripts if tag == "script" else self.styles).append((self.cur_raw[0], "".join(self.cur_raw[1])))
            self.cur_raw = None
        self.stack.pop()

    def handle_data(self, data):
        if self.cur_raw is not None:
            self.cur_raw[1].append(data)
            return
        self.text_all.append(data)
        if self.lang_cur is not None:
            self.lang_cur[1].append(data)
            if self.lang_cur[0] == "en" and not self.in_svg:
                self.text_nosvg_en.append(data)


NUM = re.compile(r"(?<![A-Za-z_])[+-]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?")


def numbers(s):
    s = s.replace("\u2212", "-").replace("\u2013", " ")
    out = []
    for m in NUM.finditer(s):
        t = m.group(0).rstrip(",").lstrip("+")
        out.append(t)
    return sorted(out)


def formulas(s):
    f = re.findall(r"\\\((.*?)\\\)", s, flags=re.S) + re.findall(r"\$\$(.*?)\$\$", s, flags=re.S)
    return sorted(x.strip() for x in f)


def strip_math(s):
    s = re.sub(r"\\\((.*?)\\\)", " ", s, flags=re.S)
    return re.sub(r"\$\$(.*?)\$\$", " ", s, flags=re.S)


def check_formula(f, where):
    depth = 0
    for ch in f:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                break
    if depth != 0:
        bad("unbalanced braces in formula (%s): %s" % (where, f[:80]))
    if len(re.findall(r"\\left\b", f)) != len(re.findall(r"\\right\b", f)):
        bad("\\left / \\right do not match (%s): %s" % (where, f[:80]))
    b = re.findall(r"\\begin\{(\w+)\}", f)
    e = re.findall(r"\\end\{(\w+)\}", f)
    if sorted(b) != sorted(e):
        bad("environments do not match (%s): %s" % (where, f[:80]))
    if re.search(r"[\u2E80-\u9FFF]", f):
        bad("CJK text inside a formula (%s): %s" % (where, f[:80]))


# --------------------------- a small lint for the page's own script ----------------------

JS_KEYWORDS = set("var function return if else for while do break continue new typeof null true false undefined try catch throw this in of "
                  "switch case default delete void instanceof finally".split())
JS_GLOBALS = set("document window JSON Math String parseInt Number Array Object isNaN".split())


def js_lint(src):
    """Balance of brackets and quotes; then every bare identifier must be declared somewhere in the file."""
    notes = []
    i, n = 0, len(src)
    stack = []
    toks = []  # (kind, text)
    prev_sig = ""
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2)
            if j < 0:
                notes.append("unterminated comment")
                break
            i = j + 2
            continue
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                if j < n and src[j] == "\n":
                    notes.append("newline inside a string near offset %d" % i)
                    break
                j += 1
            if j >= n:
                notes.append("unterminated string at offset %d" % i)
                break
            toks.append(("str", src[i:j + 1]))
            prev_sig = "str"
            i = j + 1
            continue
        if c == "/" and prev_sig in ("", "(", ",", "=", ":", "[", "!", "&", "|", "?", "{", "}", ";", "return"):
            j = i + 1
            while j < n and src[j] != "/":
                if src[j] == "\\":
                    j += 1
                j += 1
            j += 1
            while j < n and src[j].isalpha():
                j += 1
            toks.append(("re", src[i:j]))
            prev_sig = "re"
            i = j
            continue
        if c.isalpha() or c in "_$":
            j = i
            while j < n and (src[j].isalnum() or src[j] in "_$"):
                j += 1
            toks.append(("id", src[i:j]))
            prev_sig = src[i:j] if src[i:j] == "return" else "id"
            i = j
            continue
        if c.isdigit():
            j = i
            while j < n and (src[j].isalnum() or src[j] == "."):
                j += 1
            toks.append(("num", src[i:j]))
            prev_sig = "num"
            i = j
            continue
        if c in "([{":
            stack.append((c, i))
        elif c in ")]}":
            want = {")": "(", "]": "[", "}": "{"}[c]
            if not stack or stack[-1][0] != want:
                notes.append("bracket %s at offset %d does not match" % (c, i))
                break
            stack.pop()
        toks.append(("p", c))
        prev_sig = c
        i += 1
    if stack:
        notes.append("unclosed bracket %s at offset %d" % stack[-1])
    # declared names: var x, function f(a, b), catch (e)
    declared = set()
    for k, (kind, t) in enumerate(toks):
        if kind == "id" and t == "var":
            j = k + 1
            depth = 0
            expect = True
            while j < len(toks):
                kk, tt = toks[j]
                if kk == "p" and tt in "([{":
                    depth += 1
                elif kk == "p" and tt in ")]}":
                    depth -= 1
                    if depth < 0:
                        break
                elif kk == "p" and tt == ";" and depth == 0:
                    break
                elif kk == "p" and tt == "," and depth == 0:
                    expect = True
                elif kk == "id" and expect and depth == 0:
                    if tt == "in":
                        break
                    declared.add(tt)
                    expect = False
                j += 1
        if kind == "id" and t in ("function", "catch"):
            j = k + 1
            if j < len(toks) and toks[j][0] == "id":
                declared.add(toks[j][1])
                j += 1
            if j < len(toks) and toks[j] == ("p", "("):
                j += 1
                while j < len(toks) and toks[j] != ("p", ")"):
                    if toks[j][0] == "id":
                        declared.add(toks[j][1])
                    j += 1
    props = {}
    for k, (kind, t) in enumerate(toks):
        if kind != "id" or t in JS_KEYWORDS:
            continue
        prev = toks[k - 1] if k else ("", "")
        nxt = toks[k + 1] if k + 1 < len(toks) else ("", "")
        if prev == ("p", "."):
            props[t] = props.get(t, 0) + 1
            continue
        if nxt == ("p", ":") and prev in (("p", "{"), ("p", ",")):
            continue  # object key
        if t not in declared and t not in JS_GLOBALS:
            notes.append("identifier not declared: %s" % t)
    return notes, props, len(toks)


def derived_check(en):
    """The numbers of the text that are computed from the data (not copied from a log line) are computed again,
    independently of the figure code where that is possible, and each must be found in the English text.
    A refresh of the running arm without a matching change of the text fails here."""
    sys.path.insert(0, HERE)
    import pdata  # noqa: E402
    D = pdata.build()
    a = D["arms"]["f84x3"]["rows"]
    by = dict((r["tau"], r) for r in a)
    last = a[-1]
    want = []

    def need(label, s):
        want.append((label, s))

    tau = last["tau"]
    need("last row of the running arm: steps after the switch", "%d steps" % tau)
    need("its step", "step {:,}".format(last["s"]))
    need("its share of the run", "%.2f %%" % (100.0 * last["s"] / 97330))
    need("its dCE", "%.4f" % last["d_ce"])
    need("its CE", "%.5f" % last["ce_arm"])
    need("the run's CE at that step", "%.5f" % last["ce_run"])
    need("its d Training loss", "%.4f" % last["d_tr"])
    need("its dKL", "%.4f" % last["d_kl"])
    need("share of the run used", "%.2f %%" % (100.0 * tau / 97330))
    need("share of the remaining steps used", "%.1f %%" % (100.0 * tau / (97330 - 82000)))
    for t in range(200, tau, 100):
        if t + 100 in by:
            need("fall of dCE between +%d and +%d" % (t, t + 100), "%.4f" % (by[t]["d_ce"] - by[t + 100]["d_ce"]))
    g = last["g"]
    need("readout weights at the last row", "%.4f" % g[0]["m"])
    need("gate of pass 2 at the last row", "%.4f" % g[1]["m"])
    need("gate of pass 3 at the last row", "%.4f" % g[2]["m"])
    need("attention distance of pass 2", "%.4f" % g[1]["drift"])
    need("attention distance of pass 3", "%.4f" % g[2]["drift"])
    need("disjoint share, pass 2 against pass 1", "%.4f" % g[1]["disj"])
    need("disjoint share, pass 3 against pass 2", "%.4f" % g[2]["disj"])
    for t in (10, 200, tau):
        gg = by[t]["g"]
        p2, p3 = gg[1]["m"] * gg[1]["upd"], gg[2]["m"] * gg[2]["upd"]
        need("gate x size of the change, pass 2 at +%d" % t, "%.2f" % p2)
        need("gate x size of the change, pass 3 at +%d" % t, "%.2f" % p3)
        if t != tau:
            need("their sum at +%d" % t, "%.2f" % (p2 + p3))
    # the clock: summed step by step here (pdata uses the closed form)
    def lr59(s):
        return 7.9e-3 - 7.821e-3 * s / 97330

    def lr24(s):
        return 8.466e-3 * (1.0 - 0.99 * s / 36606)

    t84_total = sum(lr59(s) for s in range(82001, 97331))
    t84_used = sum(lr59(s) for s in range(82001, 82001 + tau))
    t24_total = sum(lr24(s) for s in range(27001, 36607))
    need("clock from the switch at 84.25 % to the end of the run", "%.2f" % t84_total)
    need("clock used by the last row", "%.2f" % t84_used)
    need("its share", "%.1f %%" % (100.0 * t84_used / t84_total))
    need("clock of the 24-layer row from its switch to the end of its run", "%.2f" % t24_total)
    if abs(t24_total - D["clock"]["l24_total"]) > 1e-6 or abs(t84_total - D["clock"]["f84_total"]) > 1e-6 or abs(t84_used - last["T"]) > 1e-6:
        bad("the clock of the figure code and the step-by-step sum differ")
    worst = max(abs(lr24(r["s"]) - r["lr"]) / r["lr"] for r in D["ladder24"]["series"]["x3r"]["rows"])
    say("  24-layer schedule formula against the logged learning rates: largest relative difference %.1e" % worst)
    if worst > 2e-6:
        bad("the 24-layer schedule formula does not match the logged learning rates")
    der = D["derived"]
    need("zero crossing of the 3-pass arm at 84.25 %, clock", "%.2f" % der["f84x3"]["zero_T"])
    need("zero crossing of the 3-pass arm at 14.38 %, clock", "%.2f" % der["f14x3"]["zero_T"])
    need("pass-2 gate lowest at 84.25 %, clock", "%.3f" % der["f84x3"]["turn2"][2])
    need("pass-2 gate lowest at 14.38 %, clock", "%.3f" % der["f14x3"]["turn2"][2])
    # the cost ratios against the plain model's seconds
    cr = D["cost"]["smoke_16_nodes_at_step_14001"]["rows"]

    def secs(frag):
        r = [x for x in cr if x["configuration"].startswith(frag)]
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", r[0]["seconds_per_step"].split(" (")[0])]
        return min(nums), max(nums)

    plain = secs("no range")[0]
    for label, frag in (("2 passes over 48 layers", "layers 1-48 (48 of 48) x 2 passes, attention parameters per pass"),
                        ("3 passes over 48 layers", "layers 1-48 (48 of 48) x 3 passes, attention parameters per pass, activation checkpoint per attention call")):
        lo, hi = secs(frag)
        need("step-time ratio, " + label, "%.2f to %.2f" % (lo / plain, hi / plain))
    missing = 0
    for label, s in want:
        if s.lstrip("-") not in en:
            missing += 1
            bad("derived number not found in the text: %s = %s" % (label, s))
    say("  derived numbers searched: %d; not found: %d" % (len(want), missing))


def main():
    html_text = open(PAGE, encoding="utf-8").read()
    size = len(html_text.encode("utf-8"))
    say("page: %s (%d bytes)" % (PAGE, size))

    # 1 ------------------------------------------------------------------
    say("[1] HTML structure")
    p = P()
    p.feed(html_text)
    p.close()
    if p.stack:
        bad("tags left open: %r" % p.stack[-5:])
    for e in p.errors[:20]:
        bad(e)
    say("  elements with an id: %d; scripts: %d; style blocks: %d; language blocks: %d" % (len(p.ids), len(p.scripts), len(p.styles), len(p.blocks)))

    # 2 ------------------------------------------------------------------
    say("[2] inline JSON and references")
    data = None
    for a, text in p.scripts:
        if a.get("id") == "page-data":
            try:
                data = json.loads(text)
            except Exception as e:  # noqa
                bad("inline JSON does not parse: %s" % e)
    if data is None:
        bad("no inline JSON found")
        specs = {}
    else:
        specs = data["specs"]
        say("  inline JSON parses: %d figure specs, %d bytes" % (len(specs), len(json.dumps(data, ensure_ascii=False))))
    for fid, spec in p.figs:
        if spec not in specs:
            bad("figure %s names an unknown spec %s" % (fid, spec))
    for kind, a in p.ctl:
        if kind == "button" and a["data-spec"] not in specs:
            bad("button names an unknown spec %s" % a["data-spec"])
        if kind == "seg" and a["data-fig"] not in p.ids:
            bad("control names an unknown figure %s" % a["data-fig"])
        if kind == "slider":
            if a["data-fig"] not in p.ids or a["data-out"] not in p.ids:
                bad("slider names an unknown element")
            for s in a["data-specs"].split(","):
                if s not in specs:
                    bad("slider names an unknown spec %s" % s)
                if data and s not in data["meta"]["labels"]:
                    bad("slider spec %s has no label" % s)
    for h in p.hrefs:
        if not h.startswith("#"):
            bad("link leaves the page: %s" % h)
        elif h[1:] not in p.ids:
            bad("anchor %s does not exist" % h)
    say("  figures: %d; controls: %d; in-page links: %d" % (len(p.figs), len(p.ctl), len(p.hrefs)))
    visible = "".join(p.text_all)
    figs_cited = sorted(set(int(x) for x in re.findall(r"Figure (\d+)", visible)))
    figs_zh = sorted(set(int(x) for x in re.findall(r"\u56fe (\d+)", visible)))
    say("  figures cited in the English text: %s; in the Chinese text: %s" % (figs_cited, figs_zh))
    for k in figs_cited + figs_zh:
        if "F%d" % k not in p.ids:
            bad("Figure %d is cited and does not exist" % k)

    # 3 ------------------------------------------------------------------
    say("[3] formulas")
    n_dd = visible.count("$$")
    if n_dd % 2:
        bad("odd number of $$ delimiters (%d)" % n_dd)
    if visible.count("\\(") != visible.count("\\)"):
        bad("\\( and \\) do not match: %d against %d" % (visible.count("\\("), visible.count("\\)")))
    disp = re.findall(r"\$\$(.*?)\$\$", visible, flags=re.S)
    inl = re.findall(r"\\\((.*?)\\\)", visible, flags=re.S)
    for f in disp:
        check_formula(f, "display")
    for f in inl:
        check_formula(f, "inline")
        if "\n" in f:
            bad("inline formula spans lines: %s" % f[:60])
    leftover = re.sub(r"\$\$(.*?)\$\$", "", visible, flags=re.S)
    if "$" in leftover:
        bad("a single $ is left in the text")
    tags = sorted(int(x) for x in re.findall(r"\\tag\{(\d+)\}", visible))
    say("  display formulas: %d; inline formulas: %d; numbered: %s" % (len(disp), len(inl), tags))
    if tags != list(range(1, len(tags) + 1)):
        bad("equation numbers are not 1..n in order of use: %s" % tags)
    cited = sorted(set(int(x) for x in re.findall(r"Eq\. \((\d+)\)", visible)))
    for k in cited:
        if k not in tags:
            bad("Eq. (%d) is cited and not defined" % k)
    say("  equations cited: %s" % cited)
    # every control sequence used must be known to the inlined KaTeX library
    ksrc = ""
    for a, text in p.scripts:
        if len(text) > 100000 and "katex" in text[:3000].lower():
            ksrc = text
    cmds = {}
    for f in disp + inl:
        for m in re.finditer(r"\\([A-Za-z]+)", f):
            cmds[m.group(1)] = cmds.get(m.group(1), 0) + 1
        for m in re.finditer(r"\\begin\{(\w+)\}", f):
            cmds["env:" + m.group(1)] = 1
    unknown = []
    for c in sorted(cmds):
        if c in ("begin", "end"):
            continue
        if c.startswith("env:"):
            ok = ('"%s"' % c[4:]) in ksrc
        else:
            ok = re.search(r"\\\\" + c + r"(?![A-Za-z])", ksrc) is not None
        if not ok:
            unknown.append(c)
    say("  control sequences used: %d kinds (%s)" % (len(cmds), " ".join(sorted(cmds))))
    if not ksrc:
        bad("the KaTeX library was not found in the page")
    for c in unknown:
        bad("control sequence \\%s is not in the KaTeX library" % c)
    say("  control sequences not known to the inlined KaTeX library: %s" % (unknown or "none"))

    # 4 ------------------------------------------------------------------
    say("[4] URLs")
    urls = {}
    for m in re.finditer(r"https?://[^\s\"'<>)\\]+", html_text):
        urls[m.group(0)] = urls.get(m.group(0), 0) + 1
    allowed = {"http://www.w3.org/2000/svg", "http://www.w3.org/1998/Math/MathML"}
    for u, c in sorted(urls.items()):
        say("  %3d x %s  (%s)" % (c, u, "XML namespace identifier inside the KaTeX library, not a request" if u in allowed else "NOT ALLOWED"))
        if u not in allowed:
            bad("URL in the page: %s" % u)
    css_all = "".join(t for a, t in p.styles)
    n_url = len(re.findall(r"url\((?!data:)", css_all))
    n_data = len(re.findall(r"url\(data:font/woff2;base64,", css_all))
    say("  stylesheets: url(...) that is not a data URI: %d; fonts inlined as data URIs: %d; @import: %d" % (n_url, n_data, css_all.count("@import")))
    if n_url or css_all.count("@import"):
        bad("a stylesheet reaches outside the page")
    loaders = sorted(t for t in p.tags if t in ("link", "img", "iframe", "object", "embed", "audio", "video", "source", "base", "form"))
    say("  elements that could load something (link, img, iframe, object, embed, audio, video, source, base, form): %s" % (loaders or "none"))
    if loaders:
        bad("the page holds %r" % loaders)
    ext_scripts = [a for a, t in p.scripts if a.get("src")]
    if ext_scripts:
        bad("a script with a src attribute")
    own_js = "".join(t for a, t in p.scripts if "render(spec)" in t or "loop-page-lang" in t)
    for pat in ("fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "EventSource", "importScripts", "new Image", ".src", "location.href", "window.open"):
        if pat in own_js:
            bad("the page's own script uses %s" % pat)
    say("  the page's own script uses no network interface; scripts with a src attribute: %d" % len(ext_scripts))
    say("  note: the KaTeX library holds code for \\includegraphics and \\href; the page allows only \\htmlClass (trust function) and its Content-Security-Policy is default-src 'none'")
    if "default-src 'none'" not in html_text[:3000]:
        bad("the Content-Security-Policy meta is missing")

    # 5 ------------------------------------------------------------------
    say("[5] private strings (data URIs and the KaTeX script removed before the search)")
    scan = re.sub(r"data:font/woff2;base64,[A-Za-z0-9+/=]+", "", html_text)
    for a, text in p.scripts:
        if "katex" in text[:3000].lower() and len(text) > 100000:
            scan = scan.replace(text, "")
    words = ["/scratch", "/home/", "xingqianx", "boxiangw", "runlong", "nelata", "nvl72", "slurm", "sbatch", "srun", "squeue", "WATCH", "wandb",
             "megatron", "nvidia", "lepton", "cosmos", ".claude", "fork85", "fork59", "f85_", "f59_", "sdl16t", "zw3ph", "zw1p", "lustre", "gb300",
             "mimo", "kimi", "qwen", "nemotron", "gitlab", "runbook", "rack", "oci-", "hero", "qos", "preempt", "MR !", "tc_full", "pack plan"]
    for w in words:
        c = len(re.findall(re.escape(w), scan, flags=re.I))
        if c:
            i = scan.lower().find(w.lower())
            bad("private string %r occurs %d time(s): ...%s..." % (w, c, scan[max(0, i - 40):i + 40].replace("\n", " ")))
    jobs = re.findall(r"job[^A-Za-z]{0,12}\d{6}", scan, flags=re.I)
    if jobs:
        bad("job-id-like numbers: %r" % jobs[:3])
    say("  searched for %d strings and for job ids" % len(words))

    # 6 ------------------------------------------------------------------
    say("[6] option names")
    i0 = html_text.find('id="recipe"')
    i1 = html_text.find('id="notation"')
    q = P()
    q.feed(html_text[:i0] + ">" + html_text[i1 - 4:])
    outside = "".join(q.text_all)
    for a, text in p.scripts:
        if a.get("id") == "page-data":
            outside += text
    c_in = len(re.findall(r"--loop-", html_text[i0:i1]))
    c_out = len(re.findall(r"--loop-|loop_|--[a-z]+-[a-z]+", outside))
    say("  option names inside the recipe table: %d; in the text and the inline data outside it: %d" % (c_in, c_out))
    if c_out:
        m = re.search(r"--loop-|loop_|--[a-z]+-[a-z]+", outside)
        bad("an option name outside the recipe table: ...%s..." % outside[max(0, m.start() - 40):m.start() + 40])

    # 7 ------------------------------------------------------------------
    say("[7] English and Chinese blocks")
    blocks = p.blocks
    pairs = 0
    k = 0
    while k < len(blocks):
        lang, text, where = blocks[k]
        if lang != "en" or k + 1 >= len(blocks) or blocks[k + 1][0] != "zh":
            bad("blocks do not alternate at %s (%s): %s" % (where, lang, text[:60]))
            k += 1
            continue
        zh = blocks[k + 1][1]
        if formulas(text) != formulas(zh):
            bad("formulas differ at %s: %r against %r" % (where, formulas(text)[:4], formulas(zh)[:4]))
        ne, nz = numbers(strip_math(text)), numbers(strip_math(zh))
        if ne != nz:
            only_e = [x for x in ne if x not in nz or ne.count(x) != nz.count(x)]
            only_z = [x for x in nz if x not in ne or ne.count(x) != nz.count(x)]
            bad("numbers differ at %s: English %s | Chinese %s | %s" % (where, sorted(set(only_e)), sorted(set(only_z)), text[:50]))
        if not re.search(r"[\u4e00-\u9fff]", zh) and re.search(r"[A-Za-z]{4,}", text) and text.strip() != zh.strip():
            say("  note: a Chinese block without Chinese characters at %s: %s" % (where, zh[:50]))
        pairs += 1
        k += 2
    say("  pairs compared: %d" % pairs)
    en_all = " ".join(t for l, t, w in blocks if l == "en")
    zh_all = " ".join(t for l, t, w in blocks if l == "zh")
    say("  English: %d words; Chinese: %d characters" % (len(re.findall(r"[A-Za-z]+", strip_math(en_all))), len(re.findall(r"[\u4e00-\u9fff]", zh_all))))
    loop_bad = re.findall(r"\d\s*(?:\u8f6e|\u904d) ?loop|\d \u8f6e", zh_all)
    if loop_bad:
        bad("loop counts not written as 'N \u6b21 loop': %r" % loop_bad[:3])

    # 8 ------------------------------------------------------------------
    say("[8] step numbers and their share of the run")
    n_step = 0
    for m in re.finditer(r"\bstep (\d{1,3}(?:,\d{3})+)", visible):
        n_step += 1
        after = visible[m.end():m.end() + 28]
        if not re.match(r"\s*[\(\uff08=,\uff0c]?\s*[^)\uff09]{0,18}\d+(?:\.\d+)? %", after):
            bad("step without a share of the run: ...%s..." % visible[max(0, m.start() - 30):m.end() + 30].replace("\n", " "))
    say("  'step N' occurrences: %d" % n_step)

    # 9 ------------------------------------------------------------------
    say("[9] the page's own script")
    own = [t for a, t in p.scripts if "render(spec)" in t]
    if len(own) != 1:
        bad("the page script was not found")
    else:
        notes, props, ntok = js_lint(own[0])
        for x in notes:
            bad("script: " + x)
        say("  tokens: %d; brackets and quotes balance: %s" % (ntok, "yes" if not notes else "see above"))
        say("  property names used: " + ", ".join("%s" % k for k in sorted(props)))
    head_script = [t for a, t in p.scripts if "loop-page-lang" in t and len(t) < 400]
    say("  head script (language from storage): %d" % len(head_script))

    # 10 -----------------------------------------------------------------
    say("[10] numbers of the English text that are in no data file (read by hand against the fact sheet)")
    corpus = ""
    for d in ("data", "facts", os.path.join("build", "data_fresh")):  # data_fresh: the running arm, refreshed by refresh_fork.py
        dd = os.path.join(ROOT, d)
        if not os.path.isdir(dd):
            continue
        for f in sorted(os.listdir(dd)):
            fp = os.path.join(dd, f)
            if os.path.isfile(fp) and (f.endswith(".json") or f.endswith(".txt")):
                corpus += open(fp, encoding="utf-8", errors="replace").read()
    corpus_n = set(numbers(corpus))
    corpus_plain = corpus.replace(",", "")
    en_text = strip_math(" ".join(p.text_nosvg_en))
    miss = {}
    for t in numbers(en_text):
        if len(t.lstrip("-")) < 3:
            continue
        core = t.lstrip("-")
        if t in corpus_n or core in corpus_n or core.replace(",", "") in corpus_plain:
            continue
        miss[core] = miss.get(core, 0) + 1
    say("  " + (", ".join("%s" % k for k in sorted(miss)) or "none"))

    # 11 -----------------------------------------------------------------
    say("[11] numbers that the text derives from the data, computed again here and searched in the English text")
    derived_check(" ".join(p.text_nosvg_en).replace("−", "-"))

    say("")
    say("FAILURES: %d" % FAIL[0])
    report = "\n".join(OUT) + "\n"
    with open(os.path.join(HERE, "check_log.txt"), "w", encoding="utf-8") as f:
        f.write(report)
    sys.stdout.write(report)
    return 1 if FAIL[0] else 0


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(main())

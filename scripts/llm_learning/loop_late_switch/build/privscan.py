#!/usr/bin/env python3
"""A second, wider search of the assembled page for strings that must not reach an outside reader, and for anything
that could make a request. The KaTeX library and the inlined fonts are removed first. Prints every hit with context;
writes nothing. usage: privscan.py [page]"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "index.html")

PATTERNS = [
    r"/scratch", r"/home/", r"~/", r"\.py\b", r"\.json\b", r"\.log\b", r"\.tsv\b", r"\.md\b", r"\.txt\b", r"\.sh\b",
    r"xingqian", r"boxiang", r"runlong", r"nelata", r"qiang", r"\bliu\b",
    r"slurm", r"sbatch", r"\bsrun\b", r"squeue", r"sacct", r"scontrol", r"\bqos\b", r"preempt", r"wckey", r"partition",
    r"nvl72", r"gb300", r"\boci\b", r"oci-", r"cosmos", r"nvidia", r"lustre", r"\brack", r"\bnodes?\b", r"login node",
    r"megatron", r"fork85", r"fork59", r"f85_", r"f59_", r"WATCH", r"runbook", r"\bq[0-3]\b", r"sdl16", r"zw3", r"zw1p", r"f3zw", r"l1_48",
    r"mimo", r"kimi", r"qwen", r"nemotron", r"glm-?\d", r"deepseek", r"wandb", r"lepton", r"gitlab", r"github", r"MR !", r"tc_full", r"pack plan",
    r"\bsession\b", r"\bagent\b", r"workflow", r"subagent", r"claude", r"anthropic", r"fact sheet", r"review(er)?\b",
    r"\bjob\b", r"job[^A-Za-z]{0,12}\d{5,6}", r"\b1[23]\d{4}\b", r"\b\d\d:\d\d\b", r"\b1[12]-[0-3]\d\b", r"20\d\d-\d\d-\d\d",
    r"--[a-z]+-[a-z]", r"loop_[a-z]", r"https?://", r"\bwww\.", r"fetch\(", r"XMLHttpRequest", r"sendBeacon", r"WebSocket", r"EventSource",
    r"<link\b", r"<img\b", r"<iframe\b", r"<form\b", r"<object\b", r"<embed\b", r"\bsrc=", r"@import", r"url\((?!data:)",
]
ALLOWED = {
    r"--[a-z]+-[a-z]": "option names inside the recipe table (span.op) only",
    r"20\d\d-\d\d-\d\d": "the date of the draft in the status line",
    r"glm-?\d": "a public model named in the related-work table",
    r"https?://": "XML namespace identifiers",
    r"\bnodes?\b": "CSS class 'node' of the schematic",
}


def main():
    text = open(PAGE, encoding="utf-8").read()
    text = re.sub(r"data:font/woff2;base64,[A-Za-z0-9+/=]+", "", text)
    # drop the two KaTeX scripts (the long ones that name katex near their start) and the KaTeX stylesheet
    parts = re.split(r"(<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>)", text, flags=re.S)
    kept = []
    dropped = 0
    for p in parts:
        if (p.startswith("<script") and len(p) > 3000 and ("katex" in p[:4000].lower() or "renderMathInElement" in p[:6000]) and "render(spec)" not in p) \
                or (p.startswith("<style") and ".katex" in p[:3000] and "@font-face" in p[:3000]):
            dropped += 1
            continue
        kept.append(p)
    scan = "".join(kept)
    print("page %s: %d characters searched after removing %d library blocks and the fonts" % (PAGE, len(scan), dropped))
    hits = 0
    for pat in PATTERNS:
        found = list(re.finditer(pat, scan, flags=re.I))
        if not found:
            continue
        note = ALLOWED.get(pat)
        seen = {}
        for m in found:
            ctx = scan[max(0, m.start() - 46):m.end() + 46].replace("\n", " ")
            seen.setdefault(m.group(0).lower(), ctx)
        print("%-22s %4d hit(s)%s" % (pat, len(found), "  [expected: %s]" % note if note else ""))
        for k, ctx in list(seen.items())[:6]:
            print("      %-18s ...%s..." % (k, ctx))
        if not note:
            hits += len(found)
    print("hits outside the expected ones:", hits)
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Print the English (or Chinese) prose of the assembled page between two heading ids, to proof-read it. Writes nothing.
usage: dump_en.py <from id> <to id> [en|zh]"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(os.path.dirname(HERE), "index.html")


class P(HTMLParser):
    def __init__(self, lang):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.lang = lang
        self.other = "zh" if lang == "en" else "en"
        self.skip = 0          # depth inside an element of the other language, a script, a style or an svg
        self.stack = []
        self.out = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        bad = tag in ("script", "style", "svg") or self.other in cls
        if tag in ("meta", "br", "hr", "input", "img", "link"):
            return
        self.stack.append((tag, bad))
        if bad:
            self.skip += 1
        if not self.skip and tag in ("p", "li", "h2", "h3", "tr", "figcaption", "div", "summary"):
            self.out.append("\n")
        if not self.skip and tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        while self.stack:
            t, bad = self.stack.pop()
            if bad:
                self.skip -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def main():
    a, b = sys.argv[1], sys.argv[2]
    lang = sys.argv[3] if len(sys.argv) > 3 else "en"
    text = open(PAGE, encoding="utf-8").read()
    i = text.find('id="%s"' % a)
    j = text.find('id="%s"' % b) if b != "END" else text.find('<script type="application/json"')
    i = text.rfind("<", 0, i)
    j = text.rfind("<", 0, j)
    p = P(lang)
    p.feed(text[i:j])
    s = "".join(p.out)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    sys.stdout.write(s.strip() + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

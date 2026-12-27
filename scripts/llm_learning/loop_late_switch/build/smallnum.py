#!/usr/bin/env python3
"""List the small counts (1..9 written as digits) in the English prose of build/src/*.html, with context,
so that counts of things can be written as words (and the Chinese twin with Chinese numerals).
Not listed: digits inside formulas, numbers with more digits, pass indices and configuration names
("pass 2", "x 3 passes", "K = 1", "layers 5-13"), figure / section / equation numbers. Prints only."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")

SKIP_BEFORE = re.compile(r"(?:pass|passes|Figure|Figures|Section|Sections|Eq\.|Remark|Example|Definition|Algorithm|Layer|layer|layers|step|K =|M =|×|/|of|to|and|,|-|–|\()\s*$")
SKIP_AFTER = re.compile(r"^\s*(?:pass\b|passes\b|%|/|\)|,|-|–|\.\d|×|of \d)")


def en_segments(text):
    out = []
    for m in re.finditer(r'<(p|div|h1|h2|h3|li|span)\b[^>]*class="[^"]*\ben\b[^"]*"[^>]*>(.*?)</\1>', text, flags=re.S):
        out.append(m.group(2))
    return out


def main():
    total = 0
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".html"):
            continue
        text = open(os.path.join(SRC, name), encoding="utf-8").read()
        for seg in en_segments(text):
            plain = re.sub(r"\\\((.*?)\\\)", " MATH ", seg, flags=re.S)
            plain = re.sub(r"\$\$(.*?)\$\$", " MATH ", plain, flags=re.S)
            plain = re.sub(r"<[^>]+>", "", plain)
            for m in re.finditer(r"(?<![\w.,\-−+])([1-9])(?![\w.,])", plain):
                before = plain[max(0, m.start() - 34):m.start()]
                after = plain[m.end():m.end() + 30]
                if SKIP_BEFORE.search(before) or SKIP_AFTER.match(after):
                    continue
                total += 1
                print("%-18s ...%s[%s]%s..." % (name, before.replace("\n", " "), m.group(1), after.replace("\n", " ")))
    print("listed:", total)
    return 0


if __name__ == "__main__":
    sys.exit(main())

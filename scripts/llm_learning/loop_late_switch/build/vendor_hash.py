#!/usr/bin/env python3
"""Hash the downloaded KaTeX files (sha256, and sha384 in the SRI form) and list
every URL-like string inside them. Reads vendor/, prints to stdout. Writes nothing."""
import base64
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(os.path.dirname(HERE), "vendor")


def main():
    names = ["katex.min.js", "katex.min.css", "auto-render.min.js"]
    fonts = sorted(os.listdir(os.path.join(VENDOR, "fonts")))
    names += ["fonts/" + f for f in fonts]
    print("# KaTeX 0.16.11 from cdn.jsdelivr.net/npm/katex@0.16.11/dist (sha256, bytes, name)")
    for n in names:
        b = open(os.path.join(VENDOR, n), "rb").read()
        print(hashlib.sha256(b).hexdigest(), len(b), n)
    print("# sha384 in SRI form")
    for n in names[:3]:
        b = open(os.path.join(VENDOR, n), "rb").read()
        print(n, "sha384-" + base64.b64encode(hashlib.sha384(b).digest()).decode())
    print("# URL-like strings inside the three text files")
    for n in names[:3]:
        t = open(os.path.join(VENDOR, n), encoding="utf-8").read()
        found = {}
        for m in re.finditer(r"https?://[^\"' )\\]*", t):
            found[m.group(0)] = found.get(m.group(0), 0) + 1
        for k in sorted(found):
            print(n, found[k], k)
        v = re.findall(r'version:"([0-9.]+)"', t)
        if v:
            print(n, "version strings:", sorted(set(v)))
    b = open(os.path.join(VENDOR, "fonts", fonts[0]), "rb").read()
    print("# first font magic:", b[:4])
    return 0


if __name__ == "__main__":
    sys.exit(main())

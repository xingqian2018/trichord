#!/usr/bin/env python3
"""Print the generated tables as text (English), to read them by hand. Writes nothing.
usage: tables_dump.py [name ...]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import figs_all  # noqa: E402
import pdata  # noqa: E402


def en(c):
    return c["en"] if isinstance(c, dict) else str(c)


def main():
    TB = figs_all.all_tables(pdata.build())
    names = sys.argv[1:] or list(TB)
    for n in names:
        head, body = TB[n]
        print("==", n)
        print(" | ".join(en(h) for h in head))
        for r in body:
            print(" | ".join(en(c) for c in r))
    return 0


if __name__ == "__main__":
    sys.exit(main())

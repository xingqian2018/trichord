#!/usr/bin/env python3
"""Print numbers that the text quotes, straight from the data files (a reading aid; writes nothing)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pdata  # noqa: E402


def main():
    D = pdata.build()
    pr = D["readers"]["f84x3"]["profiles"]
    for p in pr:
        bl = p["by_layer"]
        print("profile +%d" % p["tau"])
        for t in range(3):
            v = bl[t]
            lo = min(range(48), key=lambda j: v[j])
            hi = max(range(48), key=lambda j: v[j])
            print("  pass %d: layer1 %.3f | layers 2-48 min %.3f (layer %d) max %.3f (layer %d) | layers 2-16 %.3f..%.3f | layers 14-21 %.3f..%.3f | layers 40-48 %.3f..%.3f" % (
                t + 1, v[0], min(v[1:]), 2 + min(range(47), key=lambda j: v[1 + j]), max(v[1:]), 2 + max(range(47), key=lambda j: v[1 + j]),
                min(v[1:16]), max(v[1:16]), min(v[13:21]), max(v[13:21]), min(v[39:]), max(v[39:])))
    a = D["arms"]["f84x3"]["rows"]
    print("f84x3 gates by row (tau, p1, p2, p3):")
    for r in a:
        print("  +%d  %.4f %.4f %.4f  upd %.2f %.2f %.2f  T %.4f  d_ce %+.4f" % (r["tau"], r["g"][0]["m"], r["g"][1]["m"], r["g"][2]["m"],
                                                                                 r["g"][0]["upd"], r["g"][1]["upd"], r["g"][2]["upd"], r["T"], r["d_ce"]))
    rd = D["readers"]["f84x3"]["rows"]
    for r in rd:
        if r["tau"] in (10, 400):
            for t, p in enumerate(r["p"]):
                print("readers +%d pass %d: readout %s prev %s cur %s own %s" % (r["tau"], t + 1, p["readout"], p["prev"], p["cur"], p["own"]))
    L = D["ladder24"]["series"]["x3r"]["rows"]
    for r in L:
        if r["tau"] in (30, 50, 100, 200, 230, 240, 500, 1000, 9600):
            print("l24 x3r +%d T %.4f d_ce %+.4f gates %s" % (r["tau"], r["T"], r["d_ce"], [round(x["m"], 4) for x in r["g"]]))
    for k in ("f14x2", "f14x3", "f84x2"):
        rows = D["arms"][k]["rows"]
        print(k, "gates:", [(r["tau"], [round(x["m"], 4) for x in r["g"]]) for r in rows])
    print("clock:", D["clock"])
    print("share used: T %.4f / %.4f = %.4f ; steps 400/15330 = %.4f" % (a[-1]["T"], D["clock"]["f84_total"], a[-1]["T"] / D["clock"]["f84_total"], 400 / 15330.0))
    for s in (82001, 14001, 82010, 82400, 82120, 14010, 14280, 14090, 83000, 97000, 82310, 82190, 82100, 82200, 82300, 14000, 82000, 58000):
        print("step %d = %.2f %%" % (s, 100.0 * s / 97330))
    for s, tot in ((27000, 36606), (27030, 36606), (36600, 36606), (27500, 36606), (28000, 36606)):
        print("ladder step %d = %.2f %%" % (s, 100.0 * s / tot))
    return 0


if __name__ == "__main__":
    sys.exit(main())

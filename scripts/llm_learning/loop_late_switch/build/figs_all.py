#!/usr/bin/env python3
"""All figure specs and table data of the page, by name.

Run as a script: builds everything, renders each spec to SVG, checks that the
SVG is well-formed XML, and prints the layout report (text outside the box,
overlapping labels). Writes nothing.
"""
import os
import sys
import xml.dom.minidom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # the build folder itself (scripts run with -I)

import chart  # noqa: E402
import figs_a
import figs_b
import pdata


def all_figs(D):
    F = {}
    for K in (1, 2, 3):
        F["schem.%d" % K] = figs_a.fig_schematic(K)
    F["join"] = figs_a.fig_join()
    F["late"] = figs_a.fig_ladder_late(D)
    F["along"] = figs_a.fig_along(D)
    F["which"] = figs_a.fig_which(D)
    F["plane"] = figs_a.fig_plane(D)
    for m in ("ce", "tr", "kl"):
        F["fork84.%s" % m] = figs_b.fig_fork84(D, m)
    F["three"] = figs_b.fig_three(D)
    F["gates84"] = figs_b.fig_gates84(D)
    F["gates3"] = figs_b.fig_gates3(D)
    for i in range(len(D["readers"]["f84x3"]["profiles"])):
        F["profile.%d" % i] = figs_b.fig_profile(D, i)
    F["clock"] = figs_b.fig_clock(D)
    F["cost"] = figs_b.fig_cost(D)
    return F


def all_tables(D):
    return {
        "late": figs_a.table_ladder_late(D),
        "switch_time": figs_a.table_switch_time(D),
        "which": figs_a.table_which(D),
        "plane": figs_a.table_plane(D),
        "parts": figs_a.table_parts(D),
        "fork84": figs_b.table_fork84(D),
        "fork14": figs_b.table_fork14(D),
        "ladder_window": figs_b.table_ladder_window(D),
        "profile": figs_b.table_profile(D),
        "clock": figs_b.table_clock(D),
        "cost": figs_b.table_cost(D),
    }


def main():
    D = pdata.build()
    F = all_figs(D)
    problems = 0
    for name, spec in F.items():
        svg = chart.render(spec)
        try:
            xml.dom.minidom.parseString(svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
        except Exception as e:  # noqa
            print("NOT WELL-FORMED:", name, e)
            problems += 1
        rep = chart.layout_report(name, spec)
        n_items = sum(len(p["items"]) for p in spec["panels"])
        n_hover = sum(len(h["rows"]) for h in spec["hover"])
        print("%-12s %4dx%-4d items %4d hover rows %4d svg %6d bytes  layout notes %d" % (name, spec["w"], spec["h"], n_items, n_hover, len(svg), len(rep)))
        for line in rep:
            print("   ", line)
        problems += len(rep)
    Tb = all_tables(D)
    for name, (head, body) in Tb.items():
        bad = [r for r in body if len(r) != len(head)]
        print("table %-14s cols %2d rows %3d ragged %d" % (name, len(head), len(body), len(bad)))
        problems += len(bad)
    print("problems:", problems)
    return 0


if __name__ == "__main__":
    sys.exit(main())

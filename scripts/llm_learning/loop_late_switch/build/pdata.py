#!/usr/bin/env python3
"""Read the fact gatherer's data files (read only) and return the cleaned subset
the page needs: numbers only, no paths, no arm code names, no option strings.

Run as a script: prints a digest of the derived numbers (zero crossings, turn of
the gates, the learning-rate clock) so they can be compared with the fact sheet.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

FRESH = os.path.join(HERE, "data_fresh")  # written by refresh_fork.py: the running arm, to its last logged row

TOTAL_59B = 97330
LR0_59B = 7.9e-3
LR_SLOPE_59B = 7.821e-3  # lr(s) = LR0 - LR_SLOPE * s / TOTAL

TOTAL_L24 = 36606
LR0_L24 = 8.466e-3       # lr(s) = LR0 * (1 - 0.99 * s / TOTAL): equal to the logged learning rates to 4e-7 (relative)


def load(name):
    """A file of build/data_fresh (the refreshed running arm) wins over the gatherer's file of the same name."""
    path = os.path.join(FRESH, name)
    if not os.path.exists(path):
        path = os.path.join(DATA, name)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def lr59(s):
    return LR0_59B - LR_SLOPE_59B * s / TOTAL_59B


def lr24(s):
    return LR0_L24 * (1.0 - 0.99 * s / TOTAL_L24)


def clock24(s0, tau):
    """Sum of the 24-layer model's learning rate over the steps s0+1 .. s0+tau (the schedule is linear: closed form).

    The first build summed 'the row's learning rate times the steps since the row before', which is too low
    where the rows are 500 steps apart (10.89 in place of 11.38 to the end of the run)."""
    return tau * (lr24(s0 + 1) + lr24(s0 + tau)) / 2.0


def clock59(s0, tau):
    """Sum of the learning rate over the steps s0+1 .. s0+tau (closed form)."""
    n = tau
    first = lr59(s0 + 1)
    last = lr59(s0 + tau)
    return n * (first + last) / 2.0


FREEZE_84 = 82500  # the page quotes the running arm up to this step (+500); later rows are left out so that text and figures agree


def arm(name):
    d = load(name)
    s0 = d["run"]["switch_step"]
    rows = []
    for r in d["rows"]:
        if s0 == 82000 and r["step"] > FREEZE_84:
            continue
        tau = r["steps_after_switch"]
        g = []
        for p in r["gates"]:
            g.append({
                "m": p["gate_mean"], "lo": p["gate_min"], "hi": p["gate_max"],
                "upd": p.get("update"),
                "drift": p.get("attn_drift_mean"),
                "disj": p.get("disjoint_with_previous_pass"),
            })
        rows.append({
            "s": r["step"], "tau": tau, "pct": r["share_of_run_pct"],
            "ce_arm": r["ce_arm"], "ce_run": r["ce_run"],
            "d_ce": r["d_ce"], "d_tr": r["d_training_loss"], "d_kl": r["d_kl"],
            "lr": r["learning_rate"], "T": clock59(s0, tau), "g": g,
        })
    return {
        "K": d["configuration"]["passes"], "s0": s0,
        "pct0": d["run"]["switch_share_pct"], "total": d["run"]["total_steps"],
        "left_out": d.get("rows_left_out", []),
        "mem_mb": d.get("memory", {}).get("max_allocated_mb"),
        "rows": rows,
    }


LADDER_KEYS = [
    ("x3r", "x 3 passes, recipe"),
    ("x2r", "x 2 passes, recipe"),
    ("x3h", "x 3 passes, one set of attention parameters, readout start 1 / 0.1 / 0.1"),
    ("x3s", "x 3 passes, one set of attention parameters, readout start 0.33 each"),
    ("twin", "x 1 pass"),
]


def ladder24():
    d = load("ladder24_switch74_window.json")
    rung = d["rung"]
    s0 = rung["switch_step"]
    total = rung["total_steps"]
    out = {"s0": s0, "total": total, "pct0": rung["switch_share_pct"],
           "lr_peak": rung["peak_learning_rate"], "lr_first_row": rung["learning_rate_at_27010"],
           "series": {}}
    for key, frag in LADDER_KEYS:
        ser = [s for s in d["series"] if frag in s["row"]]
        if len(ser) != 1:
            raise SystemExit("ladder series not unique: %s -> %d" % (key, len(ser)))
        ser = ser[0]
        rows = []
        for r in ser["rows"]:
            tau = r["steps_after_switch"]
            if abs(lr24(r["step"]) - r["learning_rate"]) > 2e-6 * r["learning_rate"]:
                raise SystemExit("24-layer schedule formula is off at step %d" % r["step"])
            rows.append({
                "s": r["step"], "tau": tau, "pct": r["share_of_run_pct"],
                "d_ce": r["d_ce"], "lr": r["learning_rate"], "T": clock24(s0, tau),
                "g": [{"m": p["gate_mean"], "lo": p["gate_min"], "hi": p["gate_max"]} for p in r["gates"]],
            })
        out["series"][key] = {"rows": rows, "means": ser["d_ce_means_over_steps_after_switch"]}
    out["T_total"] = clock24(s0, total - s0)
    return out


NAME_RE = re.compile(r"layers (\d+)-(\d+) \((\d+) of (\d+)\) x (\d) pass")


def variant_key(v):
    if v.startswith("recipe:"):
        return "recipe_zero" if "ZERO optimizer moments" in v else "recipe"
    if v.startswith("standard start"):
        return "standard"
    if v.startswith("one-pass twin"):
        return "twin"
    return "other"


def start_pct(start):
    if start == "from scratch":
        return 0.0
    m = re.search(r"\(([\d.]+) %\)", start)
    return float(m.group(1))


def ladder_rows():
    d = load("ladder_key_rows.json")
    rows = []
    for r in d["rows"]:
        m = NAME_RE.search(r["name"])
        a, b, n, N, K = [int(x) for x in m.groups()]
        st = r["state"]
        rows.append({
            "grp": r["group"][0], "N": N, "a": a, "b": b, "n": n, "K": K,
            "vk": variant_key(r["variant"]), "variant": r["variant"],
            "sw": start_pct(r["start"]), "scratch": r["start"] == "from scratch",
            "final": st == "final", "state": st,
            "read_step": r["reading_step"], "read_pct": r["reading_share_pct"],
            "g": r["gain"], "net": r["net_of_twin"],
            "phi": r["factor"], "frun": r["factor_over_run"],
            "st": r["step_time_x_plain"], "mem": r["memory_x_plain"],
        })
    return {"rows": rows, "rungs": {str(v["layers"]): v for v in d["rungs"].values()}}


def gain_along():
    d = load("ladder_gain_along_run.json")
    out = {}
    for q, v in d["rungs"].items():
        rows = []
        for r in v["rows"]:
            m = NAME_RE.search(r["name"])
            a, b, n, N, K = [int(x) for x in m.groups()]
            untrained = "untrained parameters" in r["start"]
            rows.append({
                "N": N, "a": a, "b": b, "n": n, "K": K,
                "sw": start_pct(r["start"]), "scratch": r["start"] == "from scratch",
                "over_untrained": untrained,
                "pts": [[p["share_of_run_pct"], p["gain"], p["step"]] for p in r["points"]],
            })
        out[str(rows[0]["N"])] = rows
    return out


def profiles():
    d = load("fork_reader_weights.json")
    out = {}
    for key, short in [("fork84_layers1-48_x3_attention-per-pass", "f84x3"),
                       ("fork84_layers1-48_x2_attention-shared", "f84x2"),
                       ("fork14_layers1-48_x2_attention-shared", "f14x2"),
                       ("fork14_layers1-48_x3_attention-per-pass", "f14x3")]:
        a = d["arms"][key]
        rows = []
        for r in a["rows"]:
            ps = []
            for p in r["passes"]:
                def mm(x):
                    return None if x is None else [x["mean"], x["min"], x["max"]]
                ps.append({"readout": mm(p["readout"]), "prev": mm(p["read_of_previous_pass"]),
                           "cur": mm(p["read_of_this_pass_finished_layers"]),
                           "own": mm(p["read_of_own_attention_output"])})
            rows.append({"s": r["step"], "tau": r["step"] - a["switch_step"], "p": ps})
        if a["switch_step"] == 82000:
            rows = [r for r in rows if r["s"] <= FREEZE_84]
        out[short] = {
            "s0": a["switch_step"], "rows": rows,
            "profiles": [{"s": p["step"], "tau": p["step"] - a["switch_step"], "by_layer": p["readout_by_layer"]}
                         for p in a["readout_profiles"] if not (a["switch_step"] == 82000 and p["step"] > FREEZE_84)],
        }
    return out


def run59():
    d = load("run59b_reference.json")
    return {
        "model": d["model"],
        "at_switch": d["at_the_switch"],
        "last": d["last_15_75_percent"],
        "val": {int(k): v for k, v in d["validation_in_run"].items()},
        "blocks": d["blocks_of_1000_steps"],
    }


def cost():
    d = load("cost.json")
    d.pop("source", None)
    return d


def zero_crossing(rows, xkey):
    """First sign change of d_ce from + to -, linear interpolation in xkey."""
    for i in range(1, len(rows)):
        y0, y1 = rows[i - 1]["d_ce"], rows[i]["d_ce"]
        if y0 > 0 >= y1:
            f = y0 / (y0 - y1)
            return rows[i - 1][xkey] + f * (rows[i][xkey] - rows[i - 1][xkey])
    return None


def gate_turn(rows, p):
    """Logged row at which the mean readout weight of pass p (1-based) is lowest."""
    best = None
    for r in rows:
        if len(r["g"]) < p:
            return None
        v = r["g"][p - 1]["m"]
        if best is None or v < best[0]:
            best = (v, r["tau"], r["T"])
    return best


def build():
    D = {
        "arms": {
            "f84x3": arm("fork84_layers1-48_x3_attention-per-pass.json"),
            "f84x2": arm("fork84_layers1-48_x2_attention-shared.json"),
            "f14x2": arm("fork14_layers1-48_x2_attention-shared.json"),
            "f14x3": arm("fork14_layers1-48_x3_attention-per-pass.json"),
        },
        "ladder24": ladder24(),
        "ladder": ladder_rows(),
        "along": gain_along(),
        "readers": profiles(),
        "run": run59(),
        "cost": cost(),
    }
    # derived: zero crossings and the turn of the later-pass gates, in steps and in clock units
    der = {}
    for k, a in D["arms"].items():
        rows = a["rows"]
        der[k] = {
            "zero_tau": zero_crossing(rows, "tau"), "zero_T": zero_crossing(rows, "T"),
            "turn2": gate_turn(rows, 2), "turn3": gate_turn(rows, 3),
            "last_tau": rows[-1]["tau"], "last_T": rows[-1]["T"], "last_d": rows[-1]["d_ce"],
            "lr_first": rows[0]["lr"],
        }
    for k, s in D["ladder24"]["series"].items():
        rows = [r for r in s["rows"] if r["tau"] <= 1000]
        der["l24" + k] = {
            "zero_tau": zero_crossing(rows, "tau"), "zero_T": zero_crossing(rows, "T"),
            "turn2": gate_turn(rows, 2), "turn3": gate_turn(rows, 3),
            "last_tau": s["rows"][-1]["tau"], "last_T": s["rows"][-1]["T"], "last_d": s["rows"][-1]["d_ce"],
            "lr_first": rows[0]["lr"],
        }
    D["derived"] = der
    D["clock"] = {
        "f84_total": clock59(82000, TOTAL_59B - 82000),
        "f14_total": clock59(14000, TOTAL_59B - 14000),
        "l24_total": D["ladder24"]["T_total"],
        "l24_last_row": D["ladder24"]["series"]["x3r"]["rows"][-1]["T"],
    }
    D["facts84"] = facts84(D["arms"]["f84x3"])
    return D


def facts84(a):
    """Numbers of the running arm that the text quotes, computed from its rows (printed by main, read by assemble)."""
    rows = a["rows"]
    by = dict((r["tau"], r) for r in rows)
    out = {"last_tau": rows[-1]["tau"], "last_s": rows[-1]["s"], "last_d": rows[-1]["d_ce"], "rows": len(rows)}
    # gain of each block of 100 steps: -(d_ce at the end - d_ce at the start), for the blocks that are complete
    blocks = []
    t = 200
    while t + 100 in by:
        blocks.append([t, t + 100, -(by[t + 100]["d_ce"] - by[t]["d_ce"])])
        t += 100
    out["per100"] = blocks
    # a rough size of the term of a later pass in the readout: mean readout weight times the size of the pass's change
    prod = {}
    for tau in (10, 100, 200, 300, 400, 500):
        if tau in by:
            g = by[tau]["g"]
            prod[tau] = [g[i]["m"] * g[i]["upd"] for i in range(len(g))]
    out["gate_x_update"] = prod
    out["upd"] = dict((tau, [p["upd"] for p in by[tau]["g"]]) for tau in (10, 190, 200, 390, 400, 490, 500) if tau in by)
    return out


def main():
    D = build()
    print("== derived (zero crossing of d_ce, turn of the gates) ==")
    for k, v in D["derived"].items():
        print(k, json.dumps(v))
    print("== clock totals ==", json.dumps(D["clock"]))
    a = D["arms"]["f84x3"]["rows"]
    print("f84x3 T at +100/+200/+300/+400:", [round(r["T"], 4) for r in a if r["tau"] in (100, 200, 300, 400)])
    for k in ("f14x2", "f14x3", "f84x2"):
        print(k, "T by row:", [(r["tau"], round(r["T"], 3), round(r["d_ce"], 4)) for r in D["arms"][k]["rows"]])
    print("f84x3 T by row:", [(r["tau"], round(r["T"], 3), round(r["d_ce"], 4)) for r in a])
    l = D["ladder24"]["series"]["x3r"]["rows"]
    print("l24 x3r:", [(r["tau"], round(r["T"], 3), round(r["d_ce"], 4), [round(x["m"], 4) for x in r["g"]]) for r in l[:30]])
    print("l24 lr check: first", l[0]["lr"], "last", l[-1]["lr"], "pct0", D["ladder24"]["pct0"])
    # check of the 59B schedule formula against the logged learning rates
    worst = 0.0
    for k, arm_ in D["arms"].items():
        for r in arm_["rows"]:
            worst = max(worst, abs(lr59(r["s"]) - r["lr"]) / r["lr"])
    print("largest relative difference schedule formula vs logged LR (59B arms): %.2e" % worst)
    print("== the running arm ==", json.dumps(D["facts84"]))
    r500 = [r for r in a if r["tau"] in (400, 490, 500)]
    for r in r500 + [a[-1]]:
        print("  +%d step %d: d_ce %+.4f d_tr %+.4f d_kl %+.4f ce %.5f / %.5f lr %.6e T %.4f gates %s drift %s disj %s" % (
            r["tau"], r["s"], r["d_ce"], r["d_tr"], r["d_kl"], r["ce_arm"], r["ce_run"], r["lr"], r["T"],
            ["%.4f" % g["m"] for g in r["g"]], [g["drift"] for g in r["g"]], [g["disj"] for g in r["g"]]))
    for k in ("f14x2", "f14x3", "f84x3"):
        rows = D["arms"][k]["rows"]
        near = min(rows, key=lambda r: abs(r["T"] - 0.6))
        print("  %s nearest to T = 0.6: +%d, T %.3f, d_ce %+.4f" % (k, near["tau"], near["T"], near["d_ce"]))
    pr = D["readers"]["f84x3"]
    print("  readout profiles at:", [p["tau"] for p in pr["profiles"]])
    last = pr["rows"][-1]
    for q in pr["rows"]:
        if q["tau"] in (400, 500):
            print("  readers at +%d: prev %s own %s" % (q["tau"], [p["prev"] and round(p["prev"][0], 3) for p in q["p"]], [p["own"] and round(p["own"][0], 3) for p in q["p"]]))
    for p in pr["profiles"]:
        if p["tau"] in (400, 500):
            bl = p["by_layer"]
            print("  profile +%d: pass 1 lowest layers %s; pass 2 min %.3f max %.3f (layer 1 %.3f); pass 3 layers 2-16 %.3f..%.3f, 2-48 %.3f..%.3f, layer 1 %.3f, last 4 %s" % (
                p["tau"], sorted(range(1, 49), key=lambda j: bl[0][j - 1])[:8], min(bl[1]), max(bl[1]), bl[1][0],
                min(bl[2][1:16]), max(bl[2][1:16]), min(bl[2][1:]), max(bl[2][1:]), bl[2][0], ["%.3f" % v for v in bl[2][-4:]]))
            print("     pass 1 by layer:", " ".join("%.2f" % v for v in bl[0]))
            print("     pass 2 by layer:", " ".join("%.2f" % v for v in bl[1]))
            print("     pass 3 by layer:", " ".join("%.3f" % v for v in bl[2]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

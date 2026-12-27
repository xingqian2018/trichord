#!/usr/bin/env python3
"""Figure specs, part B: the 59B forks, the gates, the learning-rate clock, the cost."""
import re

from chart import Panel, T, make_spec, pixel_panel
from figs_a import DASH, MINUS, TIMES, cfg, ng, pc, sg, st

TOTAL = 97330


def share(s, total=TOTAL):
    return 100.0 * s / total


def step_lab(s, total=TOTAL):
    return "%s (%s)" % (st(s), pc(share(s, total)))


def xmax84(D):
    """Right end of the step axis of the figures of the fork at 84.25 %: the last row of the running arm, rounded up to 100."""
    last = D["arms"]["f84x3"]["rows"][-1]["tau"]
    return max(400, int(-(-last // 100) * 100))


def split_runs(rows, key):
    """Split a series where a logged row is missing (gap larger than 10 steps)."""
    runs, cur = [], []
    for r in rows:
        if cur and r["tau"] - cur[-1]["tau"] > 10:
            runs.append(cur)
            cur = []
        cur.append(r)
    if cur:
        runs.append(cur)
    return [[[r["tau"], r[key]] for r in run] for run in runs]


# ---------------------------------------------------------------------------
# the fork at 84.25 %: difference to the run against steps after the switch
# ---------------------------------------------------------------------------

METRICS = {
    "ce": ("d_ce", T("ΔCE = CE of the arm − CE of the run at the same step (nats, 10-step means); below zero: the arm is better",
                     "ΔCE = 分支的 CE − 原训练在同一步的 CE（nats，10 步均值）；低于零：分支更好"), "ΔCE"),
    "tr": ("d_tr", T("Δ Training loss (0.75 × KL + 0.25 × CE), arm − run at the same step (nats, 10-step means)",
                     "Δ Training loss（0.75 × KL + 0.25 × CE），分支 − 原训练，同一步（nats，10 步均值）"), "ΔTrain"),
    "kl": ("d_kl", T("ΔKL to the teacher, arm − run at the same step (nats, 10-step means)",
                     "ΔKL（相对 teacher），分支 − 原训练，同一步（nats，10 步均值）"), "ΔKL"),
}

LEG3 = T("layers 1-48 (48 of 48) × 3 passes, attention parameters per pass (the recipe; running)",
         "layers 1-48 (48 of 48) × 3 次 loop，每次 loop 各一套 attention 参数（recipe；仍在训练）")
LEG2 = T("layers 1-48 (48 of 48) × 2 passes, one set of attention parameters (stopped at +120)",
         "layers 1-48 (48 of 48) × 2 次 loop，共用一套 attention 参数（+120 步时停止）")


def fig_fork84(D, metric):
    key, ytitle, short = METRICS[metric]
    a3 = D["arms"]["f84x3"]["rows"]
    a2 = D["arms"]["f84x2"]["rows"]
    W, H = 700, 384
    xmax = xmax84(D)
    ylo = -0.008  # one y-scale for the three metrics (CE, Training loss, KL), wide enough for the lowest row
    lowest = min(min(r[k] for r in a3) for k in ("d_ce", "d_tr", "d_kl"))
    while lowest < ylo + 0.0008:
        ylo -= 0.002
    p = Panel(62, 78, 590, 240, [0, xmax + 10], [ylo, 0.006])
    px = pixel_panel(W, H)
    px.seg(14, 20, 46, 20, "c3", w=2)
    px.text(52, 24, LEG3, c="tk")
    px.seg(14, 37, 46, 37, "c2", w=2, d=DASH)
    px.text(52, 41, LEG2, c="tk")
    px.text(12, 64, ytitle, c="lab sm")
    v = ylo
    while v < 0.0061:
        vv = round(v, 3)
        p.hl(vv, "zero" if vv == 0 else "grid")
        p.text(0, vv, sg(vv, 3) if vv else "0", a="e", dx=-6, dy=4, c="tk")
        v += 0.002
    for v in range(0, xmax + 1, 100):
        p.vl(v, "grid")
        p.text(v, ylo, "+%d" % v if v else T("switch", "切换"), a="m", dy=16, c="tk")
        p.text(v, ylo, step_lab(82000 + v), a="m", dy=30, c="tk sm")
    p.text((xmax + 10) / 2.0, ylo, T("steps after the switch (second line: step and its share of the 97,330-step run)",
                                     "切换之后的步数（第二行：step 及其在 97,330 步训练中的进度）"), a="m", dy=48, c="tk sm")
    for run in split_runs(a3, key):
        p.line(run, "c3", w=2)
    for run in split_runs(a2, key):
        p.line(run, "c2", w=2, d=DASH)
    p.dots([[a3[0]["tau"], a3[0][key]], [a3[-1]["tau"], a3[-1][key]]], "c3", r=4.5)
    p.dots([[a2[0]["tau"], a2[0][key]], [a2[-1]["tau"], a2[-1][key]]], "c2", r=4.5, hollow=True)
    p.text(a3[0]["tau"], a3[0][key], sg(a3[0][key]), dx=9, dy=-3, c="lab sm")
    p.text(a3[-1]["tau"], a3[-1][key], sg(a3[-1][key]), dx=9, dy=4, c="lab sm")
    p.text(a2[-1]["tau"], a2[-1][key], sg(a2[-1][key]), dx=-4, dy=19, c="lab sm")
    # zero crossing of the three-pass arm
    z = None
    for i in range(1, len(a3)):
        if a3[i - 1][key] > 0 >= a3[i][key]:
            f = a3[i - 1][key] / (a3[i - 1][key] - a3[i][key])
            z = a3[i - 1]["tau"] + f * (a3[i]["tau"] - a3[i - 1]["tau"])
            break
    if z is not None:
        zr = int(round(z / 10.0) * 10)
        p.seg(z, 0.0, z, 0.0016, "ink", w=1)
        p.text(z, 0.0016, T("crosses zero at about +%d" % zr, "约在 +%d 步处过零" % zr), dx=4, dy=-3, c="lab sm")
    # hover rows
    by2 = dict((r["tau"], r) for r in a2)
    rows = []
    for r in a3:
        v = [["c3", T(short + ", 3 passes", short + "，3 次 loop"), sg(r[key])]]
        if r["tau"] in by2:
            v.append(["c2", T(short + ", 2 passes", short + "，2 次 loop"), sg(by2[r["tau"]][key])])
        if metric == "ce":
            v.append(["ref", T("CE of the run", "原训练的 CE"), "%.4f" % r["ce_run"]])
            v.append(["c3", T("CE of the 3-pass arm", "3 次 loop 分支的 CE"), "%.4f" % r["ce_arm"]])
        rows.append({"x": r["tau"], "t": T("+%d steps: step %s" % (r["tau"], step_lab(r["s"])), "+%d 步：step %s" % (r["tau"], step_lab(r["s"]))),
                     "v": v, "pts": [[r[key], "c3"]] + ([[by2[r["tau"]][key], "c2"]] if r["tau"] in by2 else [])})
    return make_spec(W, H, [p, px], [{"p": 0, "m": "x", "rows": rows}], "59B fork at 84.25 percent: difference to the run after the switch")


def table_fork84(D):
    a3 = D["arms"]["f84x3"]["rows"]
    by2 = dict((r["tau"], r) for r in D["arms"]["f84x2"]["rows"])
    head = [T("steps after the switch", "切换后步数"), T("step (share of the run)", "step（训练进度）"),
            T("ΔCE, 3 passes", "ΔCE，3 次 loop"), T("Δ Training loss, 3 passes", "Δ Training loss，3 次 loop"), T("ΔKL, 3 passes", "ΔKL，3 次 loop"),
            T("mean readout weight of pass 1 / 2 / 3", "第 1 / 2 / 3 次 loop 的平均 readout 权重"),
            T("attention distance from pass 1, pass 2 / 3", "attention 与第 1 次的距离，第 2 / 3 次"),
            T("ΔCE, 2 passes", "ΔCE，2 次 loop"), T("readout weight of pass 1 / 2, 2 passes", "第 1 / 2 次的 readout 权重，2 次 loop")]
    body = []
    for r in a3:
        g = r["g"]
        q = by2.get(r["tau"])
        body.append(["+%d" % r["tau"], step_lab(r["s"]), sg(r["d_ce"]), sg(r["d_tr"]), sg(r["d_kl"]),
                     "%.4f / %.4f / %.4f" % (g[0]["m"], g[1]["m"], g[2]["m"]),
                     "%.4f / %.4f" % (g[1]["drift"], g[2]["drift"]),
                     sg(q["d_ce"]) if q else "—",
                     ("%.4f / %.4f" % (q["g"][0]["m"], q["g"][1]["m"])) if q else "—"])
    return head, body


def table_fork14(D):
    a2 = D["arms"]["f14x2"]["rows"]
    by3 = dict((r["tau"], r) for r in D["arms"]["f14x3"]["rows"])
    head = [T("steps after the switch", "切换后步数"), T("step (share of the run)", "step（训练进度）"),
            T("ΔCE, 2 passes, one set of attention parameters", "ΔCE，2 次 loop，共用一套 attention 参数"),
            T("Δ Training loss, 2 passes", "Δ Training loss，2 次 loop"), T("ΔKL, 2 passes", "ΔKL，2 次 loop"),
            T("readout weight of pass 1 / 2", "第 1 / 2 次的 readout 权重"),
            T("ΔCE, 3 passes, recipe", "ΔCE，3 次 loop，recipe"), T("readout weight of pass 1 / 2 / 3", "第 1 / 2 / 3 次的 readout 权重")]
    body = []
    for r in a2:
        q = by3.get(r["tau"])
        body.append(["+%d" % r["tau"], step_lab(r["s"]), sg(r["d_ce"]), sg(r["d_tr"]), sg(r["d_kl"]),
                     "%.4f / %.4f" % (r["g"][0]["m"], r["g"][1]["m"]),
                     sg(q["d_ce"]) if q else "—",
                     ("%.4f / %.4f / %.4f" % (q["g"][0]["m"], q["g"][1]["m"], q["g"][2]["m"])) if q else "—"])
    return head, body


# ---------------------------------------------------------------------------
# three settings on a common axis of steps after the switch
# ---------------------------------------------------------------------------

def _three_panels(titles, subs, subs2, yd, yticks, yfmt, first_only=True):
    x0s = [58, 360, 662]
    ps = []
    for i in range(3):
        p = Panel(x0s[i], 106, 244, 216, [0, 500], yd)
        for v in yticks:
            p.hl(v, "zero" if v == 0 else "grid")
            if i == 0 or not first_only:
                p.text(0, v, yfmt(v), a="e", dx=-6, dy=4, c="tk")
        for v in (0, 100, 200, 300, 400, 500):
            p.vl(v, "grid")
            p.text(v, yd[0], "+%d" % v if v else "0", a="m", dy=16, c="tk")
        p.text(0, yd[1], titles[i], dy=-40, c="lab b")
        p.text(0, yd[1], subs[i], dy=-25, c="tk sm")
        p.text(0, yd[1], subs2[i], dy=-11, c="tk sm")
        ps.append(p)
    return ps


PANEL_TITLES = [T("(a) 24-layer model, switch at 73.8 %", "(a) 24 层模型，73.8 % 处切换"),
                T("(b) 59B model, switch at 14.38 %", "(b) 59B 模型，14.38 % 处切换"),
                T("(c) 59B model, switch at 84.25 %", "(c) 59B 模型，84.25 % 处切换")]
PANEL_SUBS = [T("layers 1-24 (24 of 24); CE only; LR 2.28e-3", "layers 1-24 (24 of 24)；只有 CE；LR 2.28e-3"),
              T("layers 1-48 (48 of 48); distilled; LR 6.77e-3", "layers 1-48 (48 of 48)；蒸馏；LR 6.77e-3"),
              T("layers 1-48 (48 of 48); distilled; LR 1.31e-3", "layers 1-48 (48 of 48)；蒸馏；LR 1.31e-3")]
PANEL_SUBS2 = [T("100 steps = 0.27 % of its run", "100 步 = 该训练的 0.27 %"),
               T("100 steps = 0.10 % of its run", "100 步 = 该训练的 0.10 %"),
               T("100 steps = 0.10 % of its run", "100 步 = 该训练的 0.10 %")]


def _legend_k(px, y, with_twin=True):
    px.seg(14, y, 40, y, "c3", w=2)
    px.text(46, y + 4, T("3 passes", "3 次 loop"), c="tk")
    px.seg(112, y, 138, y, "c2", w=2)
    px.text(144, y + 4, T("2 passes", "2 次 loop"), c="tk")
    x = 210
    if with_twin:
        px.seg(x, y, x + 26, y, "c1", w=1.5)
        px.text(x + 32, y + 4, T("1 pass (one-pass twin)", "1 次 loop（one-pass twin）"), c="tk")
        x += 180
    px.seg(x, y, x + 26, y, "ink", w=2)
    px.text(x + 32, y + 4, T("solid: attention parameters per pass", "实线：每次 loop 各一套 attention 参数"), c="tk")
    x += 256
    px.seg(x, y, x + 26, y, "ink", w=2, d=DASH)
    px.text(x + 32, y + 4, T("dashed: one set of attention parameters", "虚线：共用一套 attention 参数"), c="tk")


def fig_three(D):
    W, H = 930, 366
    L = D["ladder24"]["series"]
    A = D["arms"]
    ps = _three_panels(PANEL_TITLES, PANEL_SUBS, PANEL_SUBS2, [-0.032, 0.016], (-0.03, -0.02, -0.01, 0.0, 0.01), lambda v: sg(v, 2) if v else "0")
    hover = []

    def lim(rows):
        return [r for r in rows if r["tau"] <= 500]

    # (a) ladder
    la = [("x3r", "c3", None, 2, T("3 passes, recipe", "3 次 loop，recipe")),
          ("x2r", "c2", None, 2, T("2 passes, recipe", "2 次 loop，recipe")),
          ("twin", "c1", None, 1.5, T("1 pass (twin)", "1 次 loop（twin）"))]
    xs = {}
    for key, c, d, w, lab in la:
        rows = lim(L[key]["rows"])
        ps[0].line([[r["tau"], r["d_ce"]] for r in rows], c, w=w, d=d)
        e = rows[-1]
        ps[0].text(e["tau"], e["d_ce"], sg(e["d_ce"]), dx=5, dy=4, c="lab sm")
        for r in rows:
            xs.setdefault(r["tau"], []).append([c, lab, sg(r["d_ce"]), r])
    hover.append({"p": 0, "m": "x", "rows": [
        {"x": x, "t": T("+%d steps: step %s" % (x, step_lab(27000 + x, 36606)), "+%d 步：step %s" % (x, step_lab(27000 + x, 36606))),
         "v": [q[:3] for q in xs[x]], "pts": [[q[3]["d_ce"], q[0]] for q in xs[x]]} for x in sorted(xs)]})

    # (b), (c) the 59B forks
    for pi, (k2, k3, s0) in ((1, ("f14x2", "f14x3", 14000)), (2, ("f84x2", "f84x3", 82000))):
        p = ps[pi]
        xs = {}
        for key, c, d, lab in ((k3, "c3", None, T("3 passes, attention per pass", "3 次 loop，每次各一套 attention")),
                               (k2, "c2", DASH, T("2 passes, one set of attention", "2 次 loop，共用一套 attention"))):
            rows = lim(A[key]["rows"])
            for run in split_runs(rows, "d_ce"):
                p.line(run, c, w=2, d=d)
            e = rows[-1]
            p.dots([[e["tau"], e["d_ce"]]], c, r=4.5, hollow=bool(d))
            for r in rows:
                xs.setdefault(r["tau"], []).append([c, lab, sg(r["d_ce"]), r])
        e3, e2 = lim(A[k3]["rows"])[-1], lim(A[k2]["rows"])[-1]
        if pi == 1:
            p.text(e3["tau"], e3["d_ce"], T("%s at +%d (stopped)" % (sg(e3["d_ce"]), e3["tau"]), "+%d 步时 %s（已停）" % (e3["tau"], sg(e3["d_ce"]))), dx=8, dy=-4, c="lab sm")
            p.text(e2["tau"], e2["d_ce"], T("%s at +%d (stopped)" % (sg(e2["d_ce"]), e2["tau"]), "+%d 步时 %s（已停）" % (e2["tau"], sg(e2["d_ce"]))), dx=8, dy=4, c="lab sm")
        else:
            p.text(e3["tau"], e3["d_ce"], T("%s at +%d (running)" % (sg(e3["d_ce"]), e3["tau"]), "+%d 步时 %s（仍在训练）" % (e3["tau"], sg(e3["d_ce"]))), a="e", dx=6, dy=18, c="lab sm")
            p.text(e2["tau"], e2["d_ce"], T("%s at +%d (stopped)" % (sg(e2["d_ce"]), e2["tau"]), "+%d 步时 %s（已停）" % (e2["tau"], sg(e2["d_ce"]))), dx=2, dy=-9, c="lab sm")
        hover.append({"p": pi, "m": "x", "rows": [
            {"x": x, "t": T("+%d steps: step %s" % (x, step_lab(s0 + x)), "+%d 步：step %s" % (x, step_lab(s0 + x))),
             "v": [q[:3] for q in xs[x]], "pts": [[q[3]["d_ce"], q[0]] for q in xs[x]]} for x in sorted(xs)]})
    px = pixel_panel(W, H)
    _legend_k(px, 20)
    px.text(465, 356, T("steps after the switch; y: ΔCE on the training stream (nats) against the reference at the same step; below zero = better; one y-scale for all three",
                        "切换之后的步数；纵轴：训练数据流上的 ΔCE（nats），相对同一步的参照；低于零为更好；三格共用一个纵轴"),
            a="m", c="tk sm")
    return make_spec(W, H, ps + [px], hover, "The first 500 steps after the switch in three settings")


def table_ladder_window(D):
    L = D["ladder24"]["series"]
    names = [("x3r", T("layers 1-24 (24 of 24) × 3 passes, recipe", "layers 1-24 (24 of 24) × 3 次 loop，recipe")),
             ("x2r", T("layers 1-24 (24 of 24) × 2 passes, recipe", "layers 1-24 (24 of 24) × 2 次 loop，recipe")),
             ("x3h", T("× 3 passes, one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 16 × LR",
                       "× 3 次 loop，共用一套 attention 参数，readout 初值 1 / 0.1 / 0.1，标量 16 × LR")),
             ("x3s", T("× 3 passes, standard start (readout 0.33 each)", "× 3 次 loop，standard start（readout 各 0.33）")),
             ("twin", T("layers 1-24 (24 of 24) × 1 pass (one-pass twin)", "layers 1-24 (24 of 24) × 1 次 loop（one-pass twin）"))]
    wins = ["+10..+10", "+20..+50", "+60..+100", "+110..+200", "+210..+300", "+310..+500", "+510..+1000"]
    head = [T("row (24-layer model, switch at step 27,000 = 73.76 %)", "行（24 层模型，在 step 27,000 = 73.76 % 处切换）")]
    for w in wins:
        a, b = ["+" + st(int(x)) for x in w.split("..")]
        head.append(T(a if a == b else "%s to %s" % (a, b), a if a == b else "%s 至 %s" % (a, b)))
    head.append(T("end of the run (+9,600)", "训练末尾（+9,600）"))
    body = []
    for k, nm in names:
        m = L[k]["means"]
        body.append([nm] + [sg(m[w]) for w in wins] + [sg(L[k]["rows"][-1]["d_ce"])])
    return head, body


# ---------------------------------------------------------------------------
# the gates
# ---------------------------------------------------------------------------

def fig_gates84(D):
    a3 = D["arms"]["f84x3"]["rows"]
    a2 = D["arms"]["f84x2"]["rows"]
    W, H = 930, 340
    xmax = xmax84(D)
    # y-domains wide enough for the bands (smallest to largest layer) of every drawn row
    lo1 = min(r["g"][0]["lo"] for r in a3)
    y1 = 0.1 * int(lo1 * 10 - 1e-9)                    # the tick at or below the smallest readout weight of pass 1
    hi2 = max(max(r["g"][1]["hi"], r["g"][2]["hi"]) for r in a3)
    y2 = 0.05 * int(-(-(hi2 + 0.005) // 0.05))
    hi3 = max(max(r["g"][1]["drift"], r["g"][2]["drift"]) for r in a3)
    y3 = 0.05 * int(-(-(hi3 + 0.01) // 0.05))
    yds = [[y1 - 0.04, 1.06], [0.0, y2], [0.0, y3]]
    ticks = [tuple(round(y1 + 0.1 * i, 1) for i in range(int(round((1.0 - y1) / 0.1)) + 1)),
             tuple(round(0.05 * i, 2) for i in range(int(round(y2 / 0.05)) + 1)),
             tuple(round(0.05 * i, 2) for i in range(int(round(y3 / 0.05)) + 1))]
    titles = [T("(a) readout weight of pass 1", "(a) 第 1 次 loop 的 readout 权重"),
              T("(b) readout weights of pass 2 and 3", "(b) 第 2、3 次 loop 的 readout 权重"),
              T("(c) attention: distance from pass 1's", "(c) attention：与第 1 次的距离")]
    subs = [T("mean of 48 layers; band: min to max; start 1", "48 层均值；色带：最小到最大；初值 1"),
            T("mean of 48 layers; band: min to max; start 0.1", "48 层均值；色带：最小到最大；初值 0.1"),
            T("‖Wₜ − W₁‖ / ‖W₁‖, mean of layers; 0 at the switch", "‖Wₜ − W₁‖ / ‖W₁‖，各层均值；切换时为 0")]
    x0s = [58, 354, 650]
    ps = []
    for i in range(3):
        p = Panel(x0s[i], 92, 250, 200, [0, xmax + 10], yds[i])
        for v in ticks[i]:
            p.hl(v, "grid")
            p.text(0, v, ("%.2f" % v) if i else ("%.1f" % v), a="e", dx=-6, dy=4, c="tk")
        for v in range(0, xmax + 1, 100):
            p.vl(v, "grid")
            p.text(v, yds[i][0], "+%d" % v if v else "0", a="m", dy=16, c="tk")
        p.hl(yds[i][0], "axis")
        p.text(0, yds[i][1], titles[i], dy=-26, c="lab b")
        p.text(0, yds[i][1], subs[i], dy=-11, c="tk sm")
        ps.append(p)
    pa, pb, pc_ = ps
    # (a)
    pa.hl(1.0, "zero")
    for run in [a3]:  # the gate curves are drawn through the one missing row
        pa.area([[r["tau"], r["g"][0]["lo"], r["g"][0]["hi"]] for r in run], "c1")
        pa.line([[r["tau"], r["g"][0]["m"]] for r in run], "c1", w=2)
    pa.line([[r["tau"], r["g"][0]["m"]] for r in a2], "c1", w=2, d=DASH)
    e = a3[-1]
    pa.dots([[e["tau"], e["g"][0]["m"]]], "c1", r=4.5)
    pa.text(e["tau"], e["g"][0]["m"], "%.4f" % e["g"][0]["m"], a="e", dx=-8, dy=18, c="lab sm")
    # (b)
    pb.hl(0.1, "zero")
    for run in [a3]:
        pb.area([[r["tau"], r["g"][1]["lo"], r["g"][1]["hi"]] for r in run], "c2")
        pb.area([[r["tau"], r["g"][2]["lo"], r["g"][2]["hi"]] for r in run], "c3")
        pb.line([[r["tau"], r["g"][1]["m"]] for r in run], "c2", w=2)
        pb.line([[r["tau"], r["g"][2]["m"]] for r in run], "c3", w=2)
    pb.line([[r["tau"], r["g"][1]["m"]] for r in a2], "c2", w=2, d=DASH)
    pb.dots([[e["tau"], e["g"][1]["m"]]], "c2", r=4.5)
    pb.dots([[e["tau"], e["g"][2]["m"]]], "c3", r=4.5)
    pb.text(e["tau"], e["g"][1]["m"], T("pass 2: %.4f" % e["g"][1]["m"], "第 2 次：%.4f" % e["g"][1]["m"]), a="e", dx=-8, dy=-8, c="lab sm")
    pb.text(e["tau"], e["g"][2]["m"], T("pass 3: %.4f" % e["g"][2]["m"], "第 3 次：%.4f" % e["g"][2]["m"]), a="e", dx=-8, dy=15, c="lab sm")
    pb.text(0, 0.1, T("start 0.1", "初值 0.1"), dx=5, dy=-5, c="tk sm")
    # (c)
    for run in [a3]:
        pc_.line([[r["tau"], r["g"][1]["drift"]] for r in run], "c2", w=2)
        pc_.line([[r["tau"], r["g"][2]["drift"]] for r in run], "c3", w=2)
    pc_.dots([[e["tau"], e["g"][1]["drift"]]], "c2", r=4.5)
    pc_.dots([[e["tau"], e["g"][2]["drift"]]], "c3", r=4.5)
    pc_.text(e["tau"], e["g"][2]["drift"], T("pass 3: %.4f" % e["g"][2]["drift"], "第 3 次：%.4f" % e["g"][2]["drift"]), a="e", dx=-8, dy=-11, c="lab sm")
    pc_.text(e["tau"], e["g"][1]["drift"], T("pass 2: %.4f" % e["g"][1]["drift"], "第 2 次：%.4f" % e["g"][1]["drift"]), a="e", dx=4, dy=36, c="lab sm")
    # hover
    by2 = dict((r["tau"], r) for r in a2)
    hv = [[], [], []]
    for r in a3:
        t = T("+%d steps: step %s" % (r["tau"], step_lab(r["s"])), "+%d 步：step %s" % (r["tau"], step_lab(r["s"])))
        g = r["g"]
        va = [["c1", T("pass 1, mean (smallest .. largest layer)", "第 1 次，均值（最小 .. 最大）"), "%.4f (%.3f .. %.3f)" % (g[0]["m"], g[0]["lo"], g[0]["hi"])]]
        vb = [["c2", T("pass 2, mean (smallest .. largest layer)", "第 2 次，均值（最小 .. 最大）"), "%.4f (%.3f .. %.3f)" % (g[1]["m"], g[1]["lo"], g[1]["hi"])],
              ["c3", T("pass 3, mean (smallest .. largest layer)", "第 3 次，均值（最小 .. 最大）"), "%.4f (%.3f .. %.3f)" % (g[2]["m"], g[2]["lo"], g[2]["hi"])]]
        pa_pts = [[g[0]["m"], "c1"]]
        pb_pts = [[g[1]["m"], "c2"], [g[2]["m"], "c3"]]
        if r["tau"] in by2:
            q = by2[r["tau"]]["g"]
            va.append(["c1", T("pass 1 of the 2-pass arm", "2 次 loop 分支的第 1 次"), "%.4f" % q[0]["m"]])
            vb.append(["c2", T("pass 2 of the 2-pass arm", "2 次 loop 分支的第 2 次"), "%.4f" % q[1]["m"]])
        hv[0].append({"x": r["tau"], "t": t, "v": va, "pts": pa_pts})
        hv[1].append({"x": r["tau"], "t": t, "v": vb, "pts": pb_pts})
        hv[2].append({"x": r["tau"], "t": t, "v": [["c2", T("pass 2", "第 2 次"), "%.4f" % g[1]["drift"]], ["c3", T("pass 3", "第 3 次"), "%.4f" % g[2]["drift"]]],
                      "pts": [[g[1]["drift"], "c2"], [g[2]["drift"], "c3"]]})
    px = pixel_panel(W, H)
    px.seg(14, 20, 40, 20, "c1", w=2)
    px.text(46, 24, T("pass 1", "第 1 次 loop"), c="tk")
    px.seg(104, 20, 130, 20, "c2", w=2)
    px.text(136, 24, T("pass 2", "第 2 次 loop"), c="tk")
    px.seg(194, 20, 220, 20, "c3", w=2)
    px.text(226, 24, T("pass 3", "第 3 次 loop"), c="tk")
    px.seg(300, 20, 326, 20, "ink", w=2)
    px.text(332, 24, T("solid: the 3-pass arm", "实线：3 次 loop 分支"), c="tk")
    px.seg(500, 20, 526, 20, "ink", w=2, d=DASH)
    px.text(532, 24, T("dashed: the 2-pass arm (one set of attention parameters), to +120", "虚线：2 次 loop 分支（共用一套 attention 参数），至 +120 步"), c="tk")
    px.text(465, 330, T("steps after the switch at step 82,000 (84.25 % of the run); each panel has its own y-scale",
                        "在 step 82,000（训练的 84.25 %）切换之后的步数；每格各有自己的纵轴"), a="m", c="tk sm")
    hover = [{"p": i, "m": "x", "rows": hv[i]} for i in range(3)]
    return make_spec(W, H, ps + [px], hover, "59B fork at 84.25 percent: readout weights and per-pass attention after the switch")


def _runs(rows):
    runs, cur = [], []
    for r in rows:
        if cur and r["tau"] - cur[-1]["tau"] > 10:
            runs.append(cur)
            cur = []
        cur.append(r)
    if cur:
        runs.append(cur)
    return runs


def fig_gates3(D):
    W, H = 930, 366
    L = D["ladder24"]["series"]
    A = D["arms"]
    ps = _three_panels(PANEL_TITLES, PANEL_SUBS, PANEL_SUBS2, [0.0, 0.42], (0.0, 0.1, 0.2, 0.3, 0.4), lambda v: "%.1f" % v if v else "0")
    hover = []
    for p in ps:
        p.hl(0.1, "zero")
    # (a)
    rows = [r for r in L["x3r"]["rows"] if r["tau"] <= 500]
    ps[0].line([[r["tau"], r["g"][1]["m"]] for r in rows], "c2", w=2)
    ps[0].line([[r["tau"], r["g"][2]["m"]] for r in rows], "c3", w=2)
    e = rows[-1]
    ps[0].text(e["tau"], e["g"][2]["m"], "%.3f" % e["g"][2]["m"], dx=5, dy=1, c="lab sm")
    ps[0].text(e["tau"], e["g"][1]["m"], "%.3f" % e["g"][1]["m"], dx=5, dy=9, c="lab sm")
    hover.append({"p": 0, "m": "x", "rows": [
        {"x": r["tau"], "t": T("+%d steps: step %s" % (r["tau"], step_lab(r["s"], 36606)), "+%d 步：step %s" % (r["tau"], step_lab(r["s"], 36606))),
         "v": [["c2", T("pass 2", "第 2 次"), "%.4f" % r["g"][1]["m"]], ["c3", T("pass 3", "第 3 次"), "%.4f" % r["g"][2]["m"]],
               ["c1", T("pass 1", "第 1 次"), "%.4f" % r["g"][0]["m"]]],
         "pts": [[r["g"][1]["m"], "c2"], [r["g"][2]["m"], "c3"]]} for r in rows]})
    # (b), (c)
    for pi, (k2, k3, s0) in ((1, ("f14x2", "f14x3", 14000)), (2, ("f84x2", "f84x3", 82000))):
        p = ps[pi]
        r3, r2 = [r for r in A[k3]["rows"] if r["tau"] <= 500], [r for r in A[k2]["rows"] if r["tau"] <= 500]
        for run in [r3]:  # drawn through the one missing row, as in the figure of the gates before
            p.line([[r["tau"], r["g"][1]["m"]] for r in run], "c2", w=2)
            p.line([[r["tau"], r["g"][2]["m"]] for r in run], "c3", w=2)
        p.line([[r["tau"], r["g"][1]["m"]] for r in r2], "c2", w=2, d=DASH)
        e3, e2 = r3[-1], r2[-1]
        p.dots([[e3["tau"], e3["g"][1]["m"]]], "c2", r=4)
        p.dots([[e3["tau"], e3["g"][2]["m"]]], "c3", r=4)
        p.dots([[e2["tau"], e2["g"][1]["m"]]], "c2", r=4, hollow=True)
        if pi == 1:
            p.text(e2["tau"], e2["g"][1]["m"], T("2-pass arm: %.3f at +%d" % (e2["g"][1]["m"], e2["tau"]), "2 次 loop 分支：+%d 步时 %.3f" % (e2["tau"], e2["g"][1]["m"])),
                   a="e", dx=30, dy=-10, c="lab sm")
            p.text(e3["tau"], e3["g"][2]["m"], T("3-pass arm, to +%d" % e3["tau"], "3 次 loop 分支，至 +%d" % e3["tau"]), dx=8, dy=12, c="lab sm")
        else:
            p.text(e3["tau"], e3["g"][1]["m"], T("pass 2: %.3f" % e3["g"][1]["m"], "第 2 次：%.3f" % e3["g"][1]["m"]), a="e", dx=6, dy=-9, c="lab sm")
            p.text(e3["tau"], e3["g"][2]["m"], T("pass 3: %.3f" % e3["g"][2]["m"], "第 3 次：%.3f" % e3["g"][2]["m"]), a="e", dx=6, dy=17, c="lab sm")
        by2 = dict((r["tau"], r) for r in r2)
        by3 = dict((r["tau"], r) for r in r3)
        rows_h = []
        for x in sorted(set(by2) | set(by3)):
            v, pts = [], []
            if x in by3:
                g = by3[x]["g"]
                v.append(["c2", T("pass 2, 3-pass arm", "第 2 次，3 次 loop 分支"), "%.4f" % g[1]["m"]])
                v.append(["c3", T("pass 3, 3-pass arm", "第 3 次，3 次 loop 分支"), "%.4f" % g[2]["m"]])
                pts += [[g[1]["m"], "c2"], [g[2]["m"], "c3"]]
            if x in by2:
                g = by2[x]["g"]
                v.append(["c2", T("pass 2, 2-pass arm", "第 2 次，2 次 loop 分支"), "%.4f" % g[1]["m"]])
                pts.append([g[1]["m"], "c2"])
            rows_h.append({"x": x, "t": T("+%d steps: step %s" % (x, step_lab(s0 + x)), "+%d 步：step %s" % (x, step_lab(s0 + x))), "v": v, "pts": pts})
        hover.append({"p": pi, "m": "x", "rows": rows_h})
    px = pixel_panel(W, H)
    px.seg(14, 20, 40, 20, "c2", w=2)
    px.text(46, 24, T("pass 2", "第 2 次 loop"), c="tk")
    px.seg(104, 20, 130, 20, "c3", w=2)
    px.text(136, 24, T("pass 3", "第 3 次 loop"), c="tk")
    px.seg(210, 20, 236, 20, "ink", w=2)
    px.text(242, 24, T("solid: 3-pass row, attention parameters per pass", "实线：3 次 loop，每次各一套 attention 参数"), c="tk")
    px.seg(560, 20, 586, 20, "ink", w=2, d=DASH)
    px.text(592, 24, T("dashed: 2-pass arm, one set of attention parameters", "虚线：2 次 loop，共用一套 attention 参数"), c="tk")
    px.text(465, 356, T("steps after the switch; y: mean readout weight of the later passes (start 0.1, the grey line); one y-scale for all three",
                        "切换之后的步数；纵轴：后几次 loop 的平均 readout 权重（初值 0.1，灰线）；三格共用一个纵轴"),
            a="m", c="tk sm")
    return make_spec(W, H, ps + [px], hover, "Readout weights of the later passes in three settings")


def fig_profile(D, idx):
    allp = D["readers"]["f84x3"]["profiles"]
    pr = allp[idx]
    W, H = 700, 392
    # one pair of y-domains for all positions of the slider
    lo1 = min(min(q["by_layer"][0]) for q in allp)
    t_lo = 0.1 * int((lo1 - 0.02) * 10 - 1e-9)
    hi2 = max(max(max(q["by_layer"][1]), max(q["by_layer"][2])) for q in allp)
    b_hi = 0.05 * int(-(-(hi2 + 0.005) // 0.05))
    pt = Panel(62, 62, 596, 110, [0.5, 48.5], [t_lo, 1.1])
    pb = Panel(62, 206, 596, 140, [0.5, 48.5], [0.0, b_hi])
    for i in range(int(round((1.1 - t_lo) / 0.1)) + 1):
        v = round(t_lo + 0.1 * i, 1)
        pt.hl(v, "zero" if v == 1.0 else "grid")
        pt.text(0.5, v, "%.1f" % v, a="e", dx=-6, dy=4, c="tk")
    for i in range(int(round(b_hi / 0.05)) + 1):
        v = round(0.05 * i, 2)
        pb.hl(v, "zero" if v == 0.1 else "grid")
        pb.text(0.5, v, "%.2f" % v, a="e", dx=-6, dy=4, c="tk")
    for v in (1, 8, 16, 24, 32, 40, 48):
        pt.vl(v, "grid")
        pb.vl(v, "grid")
        pb.text(v, 0.0, str(v), a="m", dy=16, c="tk")
    pb.text(24.5, 0.0, T("layer j of the range (1 = first layer of the model, 48 = last)", "范围内的 layer j（1 = 模型第一层，48 = 最后一层）"), a="m", dy=34, c="tk sm")
    pt.text(0.5, 1.1, T("pass 1: readout weight ρ of each layer (start 1)", "第 1 次 loop：各层的 readout 权重 ρ（初值 1）"), dy=-9, c="lab b")
    pb.text(0.5, b_hi, T("pass 2 and pass 3: readout weight ρ of each layer (start 0.1)", "第 2、3 次 loop：各层的 readout 权重 ρ（初值 0.1）"), dy=-9, c="lab b")
    bl = pr["by_layer"]
    pt.line([[j + 1, v] for j, v in enumerate(bl[0])], "c1", w=2)
    pb.line([[j + 1, v] for j, v in enumerate(bl[1])], "c2", w=2)
    pb.line([[j + 1, v] for j, v in enumerate(bl[2])], "c3", w=2)
    px = pixel_panel(W, H)
    px.seg(500, 193, 526, 193, "c2", w=2)
    px.text(532, 197, T("pass 2", "第 2 次"), c="tk")
    px.seg(586, 193, 612, 193, "c3", w=2)
    px.text(618, 197, T("pass 3", "第 3 次"), c="tk")
    px.seg(586, 49, 612, 49, "c1", w=2)
    px.text(618, 53, T("pass 1", "第 1 次"), c="tk")
    px.text(62, 24, T("+%d steps after the switch: step %s of the run" % (pr["tau"], step_lab(pr["s"])),
                      "切换后 +%d 步：step %s" % (pr["tau"], step_lab(pr["s"]))), c="lab b")
    rows_t, rows_b = [], []
    for j in range(48):
        t = T("layer %d" % (j + 1), "layer %d" % (j + 1))
        rows_t.append({"x": j + 1, "t": t, "v": [["c1", T("pass 1", "第 1 次"), "%.3f" % bl[0][j]]], "pts": [[bl[0][j], "c1"]]})
        rows_b.append({"x": j + 1, "t": t, "v": [["c2", T("pass 2", "第 2 次"), "%.3f" % bl[1][j]], ["c3", T("pass 3", "第 3 次"), "%.3f" % bl[2][j]]],
                       "pts": [[bl[1][j], "c2"], [bl[2][j], "c3"]]})
    return make_spec(W, H, [pt, pb, px], [{"p": 0, "m": "x", "rows": rows_t}, {"p": 1, "m": "x", "rows": rows_b}],
                     "59B fork at 84.25 percent: readout weight by layer")


def table_profile(D):
    prs = D["readers"]["f84x3"]["profiles"]
    head = [T("layer", "layer")]
    for pr in prs:
        head.append(T("+%d: pass 1 / 2 / 3" % pr["tau"], "+%d：第 1 / 2 / 3 次" % pr["tau"]))
    body = []
    for j in range(48):
        body.append([str(j + 1)] + ["%.3f / %.3f / %.3f" % (pr["by_layer"][0][j], pr["by_layer"][1][j], pr["by_layer"][2][j]) for pr in prs])
    return head, body


# ---------------------------------------------------------------------------
# the learning-rate clock
# ---------------------------------------------------------------------------

def fig_clock(D):
    A = D["arms"]
    W, H = 700, 372
    yd = [-0.019, 0.015]
    xa = max(410, max(a["rows"][-1]["tau"] for a in A.values()) + 10)
    # panel (b) holds every point of panel (a): its right end is the largest summed learning rate of any arm
    tmax = max(a["rows"][-1]["T"] for a in A.values())
    xb = 0.5 * int(-(-(tmax + 0.02) // 0.5))
    pa = Panel(62, 92, 270, 216, [0, xa], yd)
    pb = Panel(400, 92, 270, 216, [0.0, xb], yd)
    for i, p in enumerate((pa, pb)):
        for v in (-0.016, -0.012, -0.008, -0.004, 0.0, 0.004, 0.008, 0.012):
            p.hl(v, "zero" if v == 0 else "grid")
            if i == 0:
                p.text(0, v, sg(v, 3) if v else "0", a="e", dx=-6, dy=4, c="tk")
    for v in range(0, int(xa), 100):
        pa.vl(v, "grid")
        pa.text(v, yd[0], "+%d" % v if v else "0", a="m", dy=16, c="tk")
    for i in range(int(round(xb / 0.5)) + 1):
        v = 0.5 * i
        pb.vl(v, "grid")
        pb.text(v, yd[0], "%.1f" % v if v else "0", a="m", dy=16, c="tk")
    pa.text(xa / 2.0, yd[0], T("steps after the switch", "切换之后的步数"), a="m", dy=34, c="tk sm")
    pb.text(xb / 2.0, yd[0], T("learning rate summed over the steps after the switch, Σ η", "切换之后各步学习率之和 Σ η"), a="m", dy=34, c="tk sm")
    pa.text(0, yd[1], T("(a) the clock is the step count", "(a) 以步数为时钟"), dy=-26, c="lab b")
    pa.text(0, yd[1], T("ΔCE against the run (nats); below zero = better", "相对原训练的 ΔCE（nats）；低于零为更好"), dy=-11, c="tk sm")
    pb.text(0, yd[1], T("(b) the clock is the summed learning rate", "(b) 以累计学习率为时钟"), dy=-26, c="lab b")
    pb.text(0, yd[1], T("every point of (a), re-plotted", "(a) 中的每个点，换了横轴"), dy=-11, c="tk sm")
    ser = [("f84x3", "c3", None, 2.4, False), ("f84x2", "c2", DASH, 2.4, False), ("f14x3", "c3", None, 1.3, True), ("f14x2", "c2", DASH, 1.3, True)]
    hv_a, hv_b = {}, []
    names = {"f84x3": T("84.25 %, 3 passes", "84.25 %，3 次 loop"), "f84x2": T("84.25 %, 2 passes", "84.25 %，2 次 loop"),
             "f14x3": T("14.38 %, 3 passes", "14.38 %，3 次 loop"), "f14x2": T("14.38 %, 2 passes", "14.38 %，2 次 loop")}
    for key, c, d, w, early in ser:
        rows = A[key]["rows"]
        for run in _runs(rows):
            pa.line([[r["tau"], r["d_ce"]] for r in run], c, w=w, d=d)
            if len(run) > 1:
                pb.line([[r["T"], r["d_ce"]] for r in run], c, w=w, d=d)
        if early:
            pa.dots([[r["tau"], r["d_ce"]] for r in rows], c, r=2.6, hollow=True)
            pb.dots([[r["T"], r["d_ce"]] for r in rows], c, r=2.6, hollow=True)
        for r in rows:
            hv_a.setdefault(r["tau"], []).append([c, names[key], sg(r["d_ce"]), r["d_ce"]])
            hv_b.append({"x": r["T"], "y": r["d_ce"],
                         "t": T("switch at %s: +%d steps, Σ η = %.3f" % (names[key]["en"], r["tau"], r["T"]), "切换于 %s：+%d 步，Σ η = %.3f" % (names[key]["zh"], r["tau"], r["T"])),
                         "v": [[c, "ΔCE", sg(r["d_ce"])], ["ref", T("learning rate at this step", "这一步的学习率"), "%.3e" % r["lr"]]]})
    # direct labels
    e = A["f84x3"]["rows"][-1]
    pa.text(e["tau"], e["d_ce"], T("84 %, 3 passes", "84 %，3 次"), a="e", dx=4, dy=17, c="lab sm")
    pb.text(e["T"], e["d_ce"], T("84 %, 3 passes", "84 %，3 次"), dx=9, dy=1, c="lab sm")
    e = A["f84x2"]["rows"][-1]
    pa.text(e["tau"], e["d_ce"], T("84 %, 2 passes", "84 %，2 次"), dx=6, dy=-8, c="lab sm")
    pb.text(e["T"], e["d_ce"], T("84 %, 2 passes", "84 %，2 次"), dx=7, dy=-7, c="lab sm")
    e = A["f14x3"]["rows"][-1]
    pa.text(e["tau"], e["d_ce"], T("14 %, 3 passes", "14 %，3 次"), dx=8, dy=-2, c="lab sm")
    pb.text(e["T"], e["d_ce"], T("14 %, 3 passes", "14 %，3 次"), dx=8, dy=-5, c="lab sm")
    e = A["f14x2"]["rows"][-1]
    pa.text(e["tau"], e["d_ce"], T("14 %, 2 passes", "14 %，2 次"), dx=8, dy=4, c="lab sm")
    pb.text(e["T"], e["d_ce"], T("14 %, 2 passes", "14 %，2 次"), a="e", dx=6, dy=16, c="lab sm")
    px = pixel_panel(W, H)
    px.seg(14, 20, 40, 20, "c3", w=2.4)
    px.text(46, 24, T("3 passes, attention parameters per pass", "3 次 loop，每次各一套 attention 参数"), c="tk")
    px.seg(300, 20, 326, 20, "c2", w=2.4, d=DASH)
    px.text(332, 24, T("2 passes, one set of attention parameters", "2 次 loop，共用一套 attention 参数"), c="tk")
    px.seg(14, 38, 40, 38, "ink", w=2.4)
    px.text(46, 42, T("thick: 59B, switch at 84.25 % (LR 1.31e-3)", "粗线：59B，在 84.25 % 处切换（LR 1.31e-3）"), c="tk")
    px.seg(300, 38, 326, 38, "ink", w=1.3)
    px.circ(313, 38, 2, "dot h s-ink")
    px.text(332, 42, T("thin with rings: 59B, switch at 14.38 % (LR 6.77e-3)", "细线加圆圈：59B，在 14.38 % 处切换（LR 6.77e-3）"), c="tk")
    rows_a = [{"x": x, "t": T("+%d steps after the switch" % x, "切换后 +%d 步" % x), "v": [q[:3] for q in hv_a[x]], "pts": [[q[3], q[0]] for q in hv_a[x]]} for x in sorted(hv_a)]
    return make_spec(W, H, [pa, pb, px], [{"p": 0, "m": "x", "rows": rows_a}, {"p": 1, "m": "pt", "rows": hv_b}],
                     "The same transient against steps and against the summed learning rate")


def table_clock(D):
    der = D["derived"]
    rows = [
        ("l24x3r", T("24-layer model, switch at 73.8 %: layers 1-24 (24 of 24) × 3 passes, recipe", "24 层模型，73.8 % 处切换：layers 1-24 (24 of 24) × 3 次 loop，recipe")),
        ("l24x2r", T("24-layer model, switch at 73.8 %: layers 1-24 (24 of 24) × 2 passes, recipe", "24 层模型，73.8 % 处切换：layers 1-24 (24 of 24) × 2 次 loop，recipe")),
        ("f14x3", T("59B, switch at 14.38 %: layers 1-48 (48 of 48) × 3 passes, recipe", "59B，14.38 % 处切换：layers 1-48 (48 of 48) × 3 次 loop，recipe")),
        ("f14x2", T("59B, switch at 14.38 %: layers 1-48 (48 of 48) × 2 passes, one set of attention parameters", "59B，14.38 % 处切换：layers 1-48 (48 of 48) × 2 次 loop，共用一套 attention 参数")),
        ("f84x3", T("59B, switch at 84.25 %: layers 1-48 (48 of 48) × 3 passes, recipe", "59B，84.25 % 处切换：layers 1-48 (48 of 48) × 3 次 loop，recipe")),
        ("f84x2", T("59B, switch at 84.25 %: layers 1-48 (48 of 48) × 2 passes, one set of attention parameters", "59B，84.25 % 处切换：layers 1-48 (48 of 48) × 2 次 loop，共用一套 attention 参数")),
    ]
    head = [T("row", "行"), T("LR at the first logged row", "第一个记录行的 LR"),
            T("ΔCE crosses zero: steps", "ΔCE 过零：步数"), T("ΔCE crosses zero: Σ η", "ΔCE 过零：Σ η"),
            T("pass-2 readout weight lowest: steps", "第 2 次的 readout 权重最低：步数"), T("pass-2 readout weight lowest: Σ η", "第 2 次的 readout 权重最低：Σ η"),
            T("last logged row used here", "这里用到的最后一行")]
    body = []
    for k, nm in rows:
        d = der[k]
        if d["zero_tau"] is None:
            z1 = T("not by +%d" % d["last_tau"], "+%d 步时尚未过零" % d["last_tau"])
            z2 = T("not by %.3f" % d["last_T"], "%.3f 时尚未过零" % d["last_T"])
        else:
            z1 = "+%d" % int(round(d["zero_tau"]))
            z2 = "%.3f" % d["zero_T"]
        t2 = d["turn2"]
        last = "+%s: %s" % (st(d["last_tau"]) if k.startswith("f") else "1,000", sg(d["last_d"]) if k.startswith("f") else "")
        if k.startswith("l24"):
            r1000 = [r for r in D["ladder24"]["series"][k[3:]]["rows"] if r["tau"] == 1000][0]
            last = "+1,000 (Σ η = %.3f): %s" % (r1000["T"], sg(r1000["d_ce"]))
        else:
            last = "+%d (Σ η = %.3f): %s" % (d["last_tau"], d["last_T"], sg(d["last_d"]))
        body.append([nm, "%.3e" % d["lr_first"], z1, z2, "+%d (%.4f)" % (t2[1], t2[0]), "%.3f" % t2[2], last])
    return head, body


# ---------------------------------------------------------------------------
# cost
# ---------------------------------------------------------------------------

def _secs(s):
    """'112.7 (median ...)' -> (112.7, 112.7); '283.0 / 275.3' -> (275.3, 283.0); '274.5-284.6' -> range."""
    if s is None:
        return None
    head = s.split(" (")[0]
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", head)]
    return (min(nums), max(nums))


COST_ROWS = [
    # (fragment of the configuration string, layers text, K, attention, checkpoint)
    ("no range (plain model)", None, 0, "-", "-"),
    ("layers 13-36 (24 of 48) x 1 pass", (13, 36, 24, 48, 1), 1, "one", "none"),
    ("layers 1-48 (48 of 48) x 2 passes, attention parameters per pass, no activation checkpoint", (1, 48, 48, 48, 2), 2, "per", "none"),
    ("layers 1-48 (48 of 48) x 2 passes, one set of attention parameters, no activation checkpoint", (1, 48, 48, 48, 2), 2, "one", "none"),
    ("layers 13-36 (24 of 48) x 3 passes, attention parameters per pass, no activation checkpoint", (13, 36, 24, 48, 3), 3, "per", "none"),
    ("layers 13-36 (24 of 48) x 3 passes, attention parameters per pass, activation checkpoint per attention call", (13, 36, 24, 48, 3), 3, "per", "attn"),
    ("layers 1-48 (48 of 48) x 3 passes, attention parameters per pass, activation checkpoint per attention call", (1, 48, 48, 48, 3), 3, "per", "attn"),
    ("layers 1-48 (48 of 48) x 3 passes, one set of attention parameters, activation checkpoint per attention call", (1, 48, 48, 48, 3), 3, "one", "attn"),
    ("layers 9-40 (32 of 48) x 3 passes, attention parameters per pass, no activation checkpoint", (9, 40, 32, 48, 3), 3, "per", "none"),
    ("layers 1-48 (48 of 48) x 3 passes, no activation checkpoint", (1, 48, 48, 48, 3), 3, "per", "none"),
    ("layers 1-48 (48 of 48) x 3 passes, attention parameters per pass, activation checkpoint per layer execution", (1, 48, 48, 48, 3), 3, "per", "layer"),
]

ATT = {"-": T("—", "—"), "one": T("one set", "共用一套"), "per": T("per pass", "每次各一套")}
CKP = {"-": T("—", "—"), "none": T("none", "无"), "attn": T("per attention call", "每次 attention 调用"),
       "layer": T("per layer execution", "每次 layer 执行")}


def cost_rows(D):
    src = D["cost"]["smoke_16_nodes_at_step_14001"]["rows"]
    out = []
    for frag, lay, K, att, ck in COST_ROWS:
        f = [r for r in src if r["configuration"].startswith(frag)]
        if len(f) != 1:
            raise SystemExit("cost row not unique: %r (%d)" % (frag, len(f)))
        r = f[0]
        name = T("plain model (no looped range)", "plain model（没有 loop）") if lay is None else cfg(*lay)
        out.append({"name": name, "K": K, "att": att, "ck": ck, "fits": r.get("fits", True), "secs": _secs(r["seconds_per_step"]),
                    "x_recorded": r["step_time_x_plain"], "mem": r["max_allocated_mb"], "phi": r["factor"]})
    # The ratio to the plain model is computed here from the seconds that are shown, against the plain model's
    # median of 112.7 s. (The ratios recorded with the measurements, 2.42 / 2.08 / 2.33 / 4.05, were taken against
    # a plain step of 114 s and do not agree with the seconds beside them.)
    plain = out[0]["secs"][0]
    for q in out:
        q["x"] = None if q["secs"] is None else (q["secs"][0] / plain, q["secs"][1] / plain)
    return out


def ratio_text(x):
    lo, hi = x
    if "%.2f" % lo == "%.2f" % hi:
        return TIMES + " %.2f" % lo
    return TIMES + " %.2f–%.2f" % (lo, hi)


def fig_cost(D):
    rs = cost_rows(D)
    W = 930
    rh = 25
    top, bot = 66, 40
    n = len(rs)
    H = top + rh * n + bot
    pt = Panel(446, top, 160, rh * n, [0, 480], [n, 0])
    pm = Panel(766, top, 110, rh * n, [0, 260], [n, 0])
    px = pixel_panel(W, H)
    hover_t = []
    for v in (0, 120, 240, 360, 480):
        pt.vl(v, "axis" if v == 0 else "grid")
        pt.text(v, n, str(v), a="m", dy=16, c="tk")
    for v in (0, 100, 200):
        pm.vl(v, "axis" if v == 0 else "grid")
        pm.text(v, n, str(v), a="m", dy=16, c="tk")
    pt.text(240, n, T("seconds per step", "每步秒数"), a="m", dy=32, c="tk sm")
    pm.text(120, n, T("peak memory per GPU, thousand MB", "每块 GPU 的峰值显存，千 MB"), a="m", dy=32, c="tk sm")
    px.text(12, 54, T("looped configuration", "loop 配置"), c="lab b")
    px.text(232, 54, T("attention", "attention"), c="lab b")
    px.text(318, 54, T("activation checkpoint", "activation checkpoint"), c="lab b")
    px.text(446, 54, T("(a) step time and its ratio to plain", "(a) 每步时间及其与 plain 之比"), c="lab b")
    px.text(766, 54, T("(b) memory", "(b) 显存"), c="lab b")
    col = {0: "ref", 1: "c1", 2: "c2", 3: "c3"}
    for i, r in enumerate(rs):
        yc = i + 0.5
        yy = top + rh * i + 17
        c = col[r["K"]]
        px.text(12, yy, r["name"], c="lab")
        px.text(232, yy, ATT[r["att"]], c="tk")
        px.text(318, yy, CKP[r["ck"]], c="tk")
        if i:
            px.seg(12, top + rh * i, 918, top + rh * i, "grid", w=1)
        if not r["fits"]:
            px.text(452, yy, T("does not fit in GPU memory", "显存放不下"), c="tk")
            hover_t.append({"x": 120, "y": yc, "t": r["name"], "v": [["ref", T("attention parameters", "attention 参数"), ATT[r["att"]]],
                                                                        ["ref", T("activation checkpoint", "activation checkpoint"), CKP[r["ck"]]],
                                                                        ["ref", T("result", "结果"), T("does not fit in GPU memory", "显存放不下")]]})
            continue
        lo, hi = r["secs"]
        pt.rect(0, yc - 0.22, lo, yc + 0.22, "bar f-" + c, rx=3)
        if hi > lo:
            pt.seg(lo, yc, hi, yc, c, w=2)
        slab = ("%.1f" % lo) if hi == lo else "%.0f–%.0f" % (lo, hi)
        if i:
            slab += " s · " + ratio_text(r["x"]).replace(" ", "")
        else:
            slab += " s"
        pt.text(hi, yc, slab, dx=7, dy=4, c="lab sm")
        pm.rect(0, yc - 0.22, r["mem"] / 1000.0, yc + 0.22, "bar f-" + c, rx=3)
        pm.text(r["mem"] / 1000.0, yc, st(r["mem"]), dx=7, dy=4, c="lab sm")
        v = [[c, T("seconds per step", "每步秒数"), ("%.1f" % lo) if hi == lo else "%.1f–%.1f" % (lo, hi)]]
        if i:
            v.append(["ref", T("step time / plain model (112.7 s)", "每步时间 / plain model（112.7 s）"), ratio_text(r["x"])])
        v.append([c, T("peak memory per GPU", "每块 GPU 的峰值显存"), st(r["mem"]) + " MB"])
        v.append(["ref", T("forward-equivalents φ", "前向当量 φ"), "%.2f" % r["phi"]])
        v.append(["ref", T("attention parameters", "attention 参数"), ATT[r["att"]]])
        v.append(["ref", T("activation checkpoint", "activation checkpoint"), CKP[r["ck"]]])
        hover_t.append({"x": hi / 2.0, "y": yc, "t": r["name"], "v": v})
    px.rect(14, 14, 27, 25, "bar f-ref", rx=2)
    px.text(34, 24, T("plain model", "plain model"), c="tk")
    px.rect(128, 14, 141, 25, "bar f-c1", rx=2)
    px.text(148, 24, T("1 pass (twin)", "1 次 loop（twin）"), c="tk")
    px.rect(250, 14, 263, 25, "bar f-c2", rx=2)
    px.text(270, 24, T("2 passes", "2 次 loop"), c="tk")
    px.rect(346, 14, 359, 25, "bar f-c3", rx=2)
    px.text(366, 24, T("3 passes", "3 次 loop"), c="tk")
    px.text(446, 24, T("59B model, one step of 1,024 sequences on 64 GPUs", "59B 模型，64 块 GPU 上 1,024 条序列的一步"), c="tk sm")
    # one read-out per row, wherever the pointer is on that row
    return make_spec(W, H, [pt, pm, px], [{"p": 0, "m": "y", "lp": 440, "rp": 312, "rows": hover_t}],
                     "Cost at 59B: step time and memory per looped configuration")


def table_cost(D):
    rs = cost_rows(D)
    head = [T("looped configuration", "loop 配置"), T("attention parameters", "attention 参数"), T("activation checkpoint", "activation checkpoint"),
            T("φ", "φ"), T("seconds per step", "每步秒数"), T("step time / plain (112.7 s)", "每步时间 / plain（112.7 s）"),
            T("peak memory per GPU (MB)", "每块 GPU 峰值显存（MB）")]
    body = []
    for r in rs:
        if r["fits"]:
            lo, hi = r["secs"]
            s = ("%.1f" % lo) if hi == lo else "%.1f–%.1f" % (lo, hi)
            body.append([r["name"], ATT[r["att"]], CKP[r["ck"]], "%.2f" % r["phi"], s, ratio_text(r["x"]), st(r["mem"])])
        else:
            body.append([r["name"], ATT[r["att"]], CKP[r["ck"]], "%.2f" % r["phi"], T("does not fit", "放不下"), "—", "—"])
    return head, body

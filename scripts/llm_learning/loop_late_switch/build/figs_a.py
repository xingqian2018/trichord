#!/usr/bin/env python3
"""Figure specs, part A: the schematic of the looped range, the two ways of
joining passes (a toy picture), and the ladder figures.

Colour = how many passes / which pass, on the whole page:
  c1 = one pass / pass 1, c2 = two passes / pass 2, c3 = three passes / pass 3,
  ref = the plain model / reference.
Line style: solid = attention parameters per pass (the recipe),
            dashed = one set of attention parameters.
Dots: filled = recipe, hollow = standard start.
"""
from chart import Panel, T, make_spec, pixel_panel

MINUS = "−"
TIMES = "×"
DASH = "6 4"


def sg(v, nd=4):
    return ("%+.*f" % (nd, v)).replace("-", MINUS)


def ng(v, nd=4):
    return ("%.*f" % (nd, v)).replace("-", MINUS)


def st(n):
    return "{:,}".format(int(round(n)))


def pc(v, nd=2):
    return "%.*f %%" % (nd, v)


def cfg(a, b, n, N, K):
    """Name of a looped configuration by numbers, in both languages."""
    en = "layers %d-%d (%d of %d) %s %d pass%s" % (a, b, n, N, TIMES, K, "" if K == 1 else "es")
    zh = "layers %d-%d (%d of %d) %s %d 次 loop" % (a, b, n, N, TIMES, K)
    return T(en, zh)


def cfg_short(a, b, n, N, K):
    en = "layers %d-%d (%d of %d) %s %d" % (a, b, n, N, TIMES, K)
    return T(en, en)


# ---------------------------------------------------------------------------
# Figure 1: the looped range
# ---------------------------------------------------------------------------

def fig_schematic(K):
    rows_y = [104, 254, 404]
    W = 1150
    sy = rows_y[(K - 1) // 2] if K != 2 else (rows_y[0] + rows_y[1]) // 2
    H = max(rows_y[K - 1] + 110, sy + 160)
    p = pixel_panel(W, H)
    cols = [(360, T("layer a")), (510, T("layers a+1 … b−1")), (660, T("layer b"))]
    bw, bh = 120, 56
    cpass = ["c1", "c2", "c3"]
    sub = "₁₂₃"
    hover = []
    R = 26
    xd, xg, xo, xs = 758, 851, 950, 1050

    def op(x, y, w, h, lines, c="node"):
        p.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, c, rx=3)
        for i, (s, cl, dy) in enumerate(lines):
            p.text(x, y, s, a="m", dy=dy, c=cl)

    p.seg(300, 40, 720, 40, "ink", w=1)
    p.seg(300, 40, 300, 47, "ink", w=1)
    p.seg(720, 40, 720, 47, "ink", w=1)
    p.text(510, 30, T("the looped range: layers a … b (n of the model's N layers), the same layers called again in every pass",
                      "loop 的范围：layers a … b（模型 N 层中的 n 层），每次 loop 调用的是同一组 layers"),
           a="m", c="lab")
    for cx, lab in cols:
        p.text(cx, 64, lab, a="m", c="tk")
    p.text(xs + 95, 30, T("circle = a value, box = an operation", "圆圈 = 值，方框 = 运算"), a="e", c="tk sm")

    p.text(14, 92, T("layers", "layers"), c="tk")
    p.text(14, 107, T("1 … a−1", "1 … a−1"), c="tk")
    p.text(14, 122, T("(once)", "（一次）"), c="tk sm")
    p.seg(84, rows_y[0], 122, rows_y[0], "ink", w=1.4, ar=True)
    p.circ(150, rows_y[0], R, "node")
    p.text(150, rows_y[0], "x₀", a="m", dy=4, c="lab b")
    if K > 1:
        p.seg(150, rows_y[0] + R, 150, rows_y[K - 1], "ink", w=1.4)
        p.text(142, rows_y[0] + 62, T("x₀, weight 1", "x₀，权重 1"), a="e", c="tk sm")

    for t in range(K):
        y = rows_y[t]
        c = cpass[t]
        if t == 0:
            p.seg(150 + R, y, 298, y, "ink", w=1.4, ar=True)
            p.text(184, y - 9, T("pass 1", "第 1 次"), c="lab b")
        else:
            p.seg(150, y, 187, y, "ink", w=1.4, ar=True)
            op(200, y, 24, 24, [("+", "lab b", 5)])
            p.seg(212, y, 224, y, "ink", w=1.4, ar=True)
            p.circ(252, y, R, "node")
            p.text(252, y, "x₀+r%sΔ%s" % (sub[t], sub[t - 1]), a="m", dy=4, c="lab sm")
            p.seg(252 + R, y, 298, y, "ink", w=1.4, ar=True)
            p.text(142, y + 5, T("pass %d" % (t + 1), "第 %d 次" % (t + 1)), a="e", c="lab b")
            hover.append({"x": 252, "y": y,
                          "t": T("input of pass %d" % (t + 1), "第 %d 次 loop 的输入" % (t + 1)),
                          "v": [["ref", T("x₀ + r%s·Δ%s" % (sub[t], sub[t - 1]), "x₀ + r%s·Δ%s" % (sub[t], sub[t - 1])), T("", "")]]})
        p.seg(420, y, 448, y, "ink", w=1.4, ar=True)
        p.seg(570, y, 598, y, "ink", w=1.4, ar=True)
        p.seg(720, y, xd - R, y, "ink", w=1.4, ar=True)
        for ci, (cx, lab) in enumerate(cols):
            x0 = cx - bw / 2
            p.rect(x0, y - bh / 2, x0 + bw, y, "f-%s soft" % c)
            p.rect(x0, y, x0 + bw, y + bh / 2, "f-ref soft")
            p.rect(x0, y - bh / 2, x0 + bw, y + bh / 2, "bx", rx=5)
            p.seg(x0, y, x0 + bw, y, "ink", w=0.8)
            p.text(cx, y - 9, "attention", a="m", c="lab sm")
            p.text(cx, y + 18, "MLP / MoE", a="m", c="lab sm")
        p.circ(xd, y, R, "node")
        p.text(xd, y, "Δ" + sub[t], a="m", dy=5, c="lab b")
        hover.append({"x": xd, "y": y,
                      "t": T("Δ%s: the change of pass %d" % (sub[t], t + 1), "Δ%s：第 %d 次 loop 的改变量" % (sub[t], t + 1)),
                      "v": [[c, T("the changes of all n layers, added up", "全部 n 层的改变量之和"), T("Σⱼ d%s,ⱼ" % sub[t], "Σⱼ d%s,ⱼ" % sub[t])]]})
        start = "1" if t == 0 else "0.1"
        p.seg(xd + R, y, xg - 34, y, "ink", w=1.4, ar=True)
        op(xg, y, 64, 32, [("× ρ" + sub[t], "lab b", 5)])
        p.text(xg, y + 32, "ρ%s = %s·exp(w%s)" % (sub[t], start, sub[t]), a="m", c="tk sm")
        p.text(xg, y + 47, T("w%s learned, starts at 0" % sub[t], "w%s 可学习，初值 0" % sub[t]), a="m", c="tk sm")
        hover.append({"x": xg, "y": y,
                      "t": T("readout weight of pass %d" % (t + 1), "第 %d 次 loop 的 readout 权重" % (t + 1)),
                      "v": [[c, T("ρ%s = %s·exp(w%s); w%s: one scalar per layer, its own for pass %d" % (sub[t], start, sub[t], sub[t], t + 1), "ρ%s = %s·exp(w%s)；w%s 每层一个标量，第 %d 次 loop 独有" % (sub[t], start, sub[t], sub[t], t + 1)), T("start " + start, "初值 " + start)]]})
        p.seg(xg + 32, y, xo - R, y, "ink", w=1.4, ar=True)
        p.circ(xo, y, R, "node")
        p.text(xo, y, "ρ%sΔ%s" % (sub[t], sub[t]), a="m", dy=5, c="lab b")
        dy = sy - y
        if dy == 0:
            p.seg(xo + R, y, xs - 20, sy, "ink", w=1.4, ar=True)
        else:
            sg = 1 if dy > 0 else -1
            p.seg(xo + 18, y + 18 * sg, xs - 14, sy - 16 * sg, "ink", w=1.4, ar=True)
        if t + 1 < K:
            yn = rows_y[t + 1]
            yr = y + 72
            xc = xd - 74
            p.seg(xd, y + R, xd, yr - 14, c, w=1.6, ar=True)
            op(xd, yr, 52, 28, [("× r" + sub[t + 1], "lab b", 5)])
            p.text(xd + 34, yr - 3, "r%s = 0.5·exp(v%s)" % (sub[t + 1], sub[t + 1]), c="tk sm")
            p.text(xd + 34, yr + 12, T("v%s learned, starts at 0" % sub[t + 1], "v%s 可学习，初值 0" % sub[t + 1]), c="tk sm")
            p.seg(xd - 26, yr, xc + R, yr, c, w=1.6, ar=True)
            p.circ(xc, yr, R, "node")
            p.text(xc, yr, "r%sΔ%s" % (sub[t + 1], sub[t]), a="m", dy=5, c="lab b")
            p.line([[xc - R, yr], [200, yr], [200, yn - 14]], c, w=1.6, ar=True)
            p.text(440, yr - 6, T("r%sΔ%s, read by pass %d" % (sub[t + 1], sub[t], t + 2), "r%sΔ%s，送给第 %d 次 loop 读入" % (sub[t + 1], sub[t], t + 2)), a="m", c="tk sm")
            hover.append({"x": xd, "y": yr,
                          "t": T("what pass %d reads of pass %d" % (t + 2, t + 1), "第 %d 次 loop 读第 %d 次的权重" % (t + 2, t + 1)),
                          "v": [[c, T("r%s = 0.5·exp(v%s); v%s: one scalar per reader and source layer, its own for pass %d" % (sub[t + 1], sub[t + 1], sub[t + 1], t + 2), "r%s = 0.5·exp(v%s)；v%s 每个读入点对每个来源层一个标量，第 %d 次 loop 独有" % (sub[t + 1], sub[t + 1], sub[t + 1], t + 2)), T("start 0.5", "初值 0.5")]]})

    op(xs, sy, 40, 32, [("Σ", "lab b", 5)])
    p.seg(xs, sy + 16, xs, sy + 40, "ink", w=1.4, ar=True)
    p.circ(xs, sy + 40 + R, R, "node")
    p.text(xs, sy + 40 + R, "y", a="m", dy=5, c="lab b")
    p.text(xs, sy + 108, T("then layers", "然后 layers"), a="m", c="tk")
    p.text(xs, sy + 123, T("b+1 … N", "b+1 … N"), a="m", c="tk")
    p.text(xs, sy + 138, T("(once)", "（一次）"), a="m", c="tk sm")
    p.text(xs + 95, 58, "y = x₀ + " + " + ".join("ρ%sΔ%s" % (sub[t], sub[t]) for t in range(K)), a="e", c="lab")

    ly = rows_y[K - 1] + 74
    for i, c in enumerate(cpass[:K]):
        p.rect(14 + i * 18, ly - 10, 14 + i * 18 + 13, ly + 1, "f-%s soft" % c, rx=2)
    xs = 14 + K * 18 + 4
    if K == 1:
        p.text(xs, ly, T("attention parameters (one pass: the one-pass twin; at its start values it computes the plain model)",
                         "attention 参数（1 次 loop：即 one-pass twin；在初值处它算出的就是 plain model）"), c="tk")
    else:
        p.text(xs, ly, T("attention parameters: one set per pass (the later sets start as exact copies of pass 1's)",
                         "attention 参数：每次 loop 各一套（后面几套在切换时是第 1 次的逐位拷贝）"), c="tk")
    p.rect(14, ly + 8, 27, ly + 19, "f-ref soft", rx=2)
    p.text(36, ly + 18, T("MLP / MoE with its router, and the norms outside the attention: one set, shared by all passes",
                          "MLP / MoE 及其 router、attention 之外的 norm：只有一套，各次 loop 共用"), c="tk")

    spec = make_spec(W, H, [p], [],
                     "Schematic of the looped range with %d pass%s" % (K, "" if K == 1 else "es"))
    return spec


# ---------------------------------------------------------------------------
# Figure 2: two ways to join passes (a toy field in two dimensions)
# ---------------------------------------------------------------------------

def _V(x):
    # a toy field: a rotation with a slight pull to the origin
    return (-0.8 * x[1] - 0.2 * x[0], 0.8 * x[0] - 0.2 * x[1])


def _add(a, b, s=1.0):
    return (a[0] + s * b[0], a[1] + s * b[1])


def fig_join():
    W, H = 700, 372
    top = 70
    # (a) 120 px per unit; (b) drawn at a larger scale (197 px per unit)
    pa = Panel(24, top, 300, 260, [-1.3, 1.2], [-0.45, 1.7167])
    pb = Panel(380, top, 296, 260, [0.0, 1.5], [-0.12, 1.1976])
    x0 = (1.0, 0.0)
    for gx in (-1.0, -0.5, 0.0, 0.5, 1.0):
        for gy in (0.0, 0.5, 1.0, 1.5):
            v = _V((gx, gy))
            pa.seg(gx, gy, gx + 0.16 * v[0], gy + 0.16 * v[1], "ref", w=1, ar=True, o=0.55)
    for gx in (0.15, 0.45, 0.75, 1.05, 1.35):
        for gy in (0.0, 0.3, 0.6, 0.9):
            v = _V((gx, gy))
            pb.seg(gx, gy, gx + 0.1 * v[0], gy + 0.1 * v[1], "ref", w=1, ar=True, o=0.55)
    # (a) chained
    pts = [x0]
    for t in range(3):
        pts.append(_add(pts[-1], _V(pts[-1])))
    for t in range(3):
        pa.line([pts[t], pts[t + 1]], "c%d" % (t + 1), w=2, ar=True)
    pa.dots([pts[0]], "ink", r=4)
    pa.dots([pts[3]], "ink", r=4)
    pa.text(pts[0][0], pts[0][1], "x₀", dx=8, dy=15, c="lab b")
    pa.text(pts[1][0], pts[1][1], T("after pass 1", "第 1 次之后"), dx=9, dy=-2, c="tk sm")
    pa.text(pts[2][0], pts[2][1], T("after pass 2", "第 2 次之后"), dx=6, dy=-9, c="tk sm")
    pa.text(pts[3][0], pts[3][1], T("y, after pass 3", "y，第 3 次之后"), dx=-6, dy=19, c="tk sm")
    pa.text(-1.3, 1.7167, T("(a) chained write: a pass starts where the last ended", "(a) chained write：每次从上一次的终点出发"), dy=-12, c="lab b")
    # (b) the read structure at its start values
    d1 = _V(x0)
    m2 = _add(x0, d1, 0.5)
    d2 = _V(m2)
    m3 = _add(x0, d2, 0.5)
    d3 = _V(m3)
    yp = _add(x0, d1)
    y2 = _add(yp, d2, 0.1)
    y3 = _add(y2, d3, 0.1)
    pb.line([x0, yp], "c1", w=2, ar=True)
    pb.line([x0, m3], "ref", w=1, d="2 3")
    pb.line([m2, _add(m2, d2)], "c2", w=1.4, ar=True)
    pb.line([m3, _add(m3, d3)], "c3", w=1.4, ar=True)
    pb.dots([m2], "c2", r=3.5, hollow=True)
    pb.dots([m3], "c3", r=3.5, hollow=True)
    pb.line([yp, y2], "c2", w=4)
    pb.line([y2, y3], "c3", w=4)
    pb.dots([x0], "ink", r=4)
    pb.dots([y3], "ink", r=4)
    pb.text(x0[0], x0[1], "x₀", dx=8, dy=15, c="lab b")
    pb.text(m2[0], m2[1], "x₀ + ½Δ₁", dx=9, dy=4, c="tk sm")
    pb.text(m3[0], m3[1], "x₀ + ½Δ₂", dx=-9, dy=14, a="e", c="tk sm")
    pb.text(yp[0], yp[1], "x₀ + Δ₁", dx=10, dy=-1, c="tk sm")
    pb.text(yp[0], yp[1], T("= the plain output", "= plain model 的输出"), dx=10, dy=12, c="tk sm")
    pb.text(y3[0], y3[1], "y = x₀ + Δ₁ + 0.1Δ₂ + 0.1Δ₃", dx=40, dy=-15, a="m", c="lab sm")
    pb.text(_add(m2, d2)[0], _add(m2, d2)[1], "Δ₂", dx=-6, dy=-1, a="e", c="tk sm")
    pb.text(_add(m3, d3)[0], _add(m3, d3)[1], "Δ₃", dx=-7, dy=5, a="e", c="tk sm")
    pb.text(0.0, 1.1976, T("(b) the read structure at its start values", "(b) 初值处的 read 结构"), dy=-12, c="lab b")
    px = pixel_panel(W, H)
    px.text(24, 22, T("Schematic: a toy field in two dimensions, not model data. Grey arrows: the field x ↦ V(x).",
                      "示意图：二维玩具向量场，不是模型数据。灰色箭头：场 x ↦ V(x)。"), c="tk")
    px.text(24, 38, T("(b) is drawn at a larger scale than (a).", "(b) 的比例尺比 (a) 大。"), c="tk sm")
    ly = 352
    px.seg(24, ly, 50, ly, "c1", w=2)
    px.text(56, ly + 4, T("pass 1", "第 1 次 loop"), c="tk")
    px.seg(130, ly, 156, ly, "c2", w=2)
    px.text(162, ly + 4, T("pass 2", "第 2 次 loop"), c="tk")
    px.seg(236, ly, 262, ly, "c3", w=2)
    px.text(268, ly + 4, T("pass 3", "第 3 次 loop"), c="tk")
    px.text(676, ly + 4, T("thick segments in (b): the two later changes at weight 0.1", "(b) 中的短粗线段：后两次的改变量，以权重 0.1 读出"), a="e", c="tk sm")
    return make_spec(W, H, [pa, pb, px], [], "Two ways to join passes, drawn on a toy field")


# ---------------------------------------------------------------------------
# ladder helpers
# ---------------------------------------------------------------------------

KC = {1: "c1", 2: "c2", 3: "c3"}


def _find(rows, **kw):
    out = []
    for r in rows:
        if all(r[k] == v for k, v in kw.items()):
            out.append(r)
    return out


def _one(rows, **kw):
    f = _find(rows, **kw)
    if len(f) != 1:
        raise SystemExit("expected one ladder row for %r, found %d" % (kw, len(f)))
    return f[0]


def late_switch_rows(D):
    """Group A: the recipe switched on near 75 %, with the standard start and the twin."""
    rows = D["ladder"]["rows"]
    A = [r for r in rows if r["grp"] == "A"]
    order = [(18, 1, 18, 3), (18, 4, 15, 3), (18, 5, 13, 3), (18, 1, 18, 2),
             (24, 1, 24, 3), (24, 5, 20, 3), (24, 7, 18, 3), (24, 1, 24, 2),
             (30, 8, 22, 3), (30, 1, 30, 2)]
    out = []
    for N, a, b, K in order:
        rec = _one(A, N=N, a=a, b=b, K=K, vk="recipe")
        std = _one(A, N=N, a=a, b=b, K=K, vk="standard")
        twin = _one(A, N=N, a=a, b=b, K=1, vk="twin")
        out.append({"N": N, "a": a, "b": b, "n": rec["n"], "K": K, "rec": rec, "std": std, "twin": twin})
    return out


def fig_ladder_late(D):
    rs = late_switch_rows(D)
    W = 700
    rh = 24
    # rows with group headers
    lay = []
    lastN = None
    for r in rs:
        if r["N"] != lastN:
            lay.append(("h", r["N"]))
            lastN = r["N"]
        lay.append(("r", r))
    top, bot = 62, 44
    H = top + rh * len(lay) + bot
    xd = [-0.056, 0.002]
    p = Panel(262, top, 396, rh * len(lay), xd, [len(lay), 0])
    px = pixel_panel(W, H)
    hover = []
    for v in (-0.05, -0.04, -0.03, -0.02, -0.01, 0.0):
        p.vl(v, "zero" if v == 0 else "grid")
        p.text(v, len(lay), ng(v, 2) if v else "0", a="m", dy=16, c="tk")
    p.text((xd[0] + xd[1]) / 2, len(lay), T("gain g at the end of the run (nats); left = better",
                                             "训练末尾的 gain g（nats）；越靠左越好"),
           a="m", dy=34, c="tk sm")
    for i, (kind, r) in enumerate(lay):
        yc = i + 0.5
        if kind == "h":
            sw = {18: "75.8 %", 24: "73.8 %", 30: "75.0 %"}[r]
            px.text(12, top + rh * i + 17, T("%d-layer model, loop switched on at %s of the run" % (r, sw),
                                              "%d 层模型，在训练的 %s 处打开 loop" % (r, sw)), c="lab b")
            continue
        c = KC[r["K"]]
        px.text(20, top + rh * i + 16, cfg(r["a"], r["b"], r["n"], r["N"], r["K"]), c="lab")
        p.hl(i + 1, "grid")
        for g in (r["twin"]["g"], r["std"]["g"], r["rec"]["g"]):
            p.whisker(g, yc, 0.001, 0.2)
        p.dots([[r["twin"]["g"], yc]], "c1", r=4.5)
        p.dots([[r["std"]["g"], yc]], c, r=4.5, hollow=True)
        p.dots([[r["rec"]["g"], yc]], c, r=4.5)
        p.text(r["rec"]["g"], yc, ng(r["rec"]["g"]), a="e", dx=-10, dy=4, c="lab sm")
        name = cfg(r["a"], r["b"], r["n"], r["N"], r["K"])
        for key, lab, cc in (("rec", T("recipe", "recipe"), c), ("std", T("standard start", "standard start"), c),
                             ("twin", T("one-pass twin of the same layers", "同一组 layers 的 one-pass twin"), "c1")):
            q = r[key]
            v = [[cc, T("gain g", "gain g"), ng(q["g"])]]
            if q["net"] is not None:
                v.append(["ref", T("net of the twin", "扣除 twin 之后"), ng(q["net"])])
            v.append(["ref", T("forward-equivalents φ", "前向当量 φ"), "%.2f" % q["phi"]])
            v.append(["ref", T("step time / plain", "每步时间 / plain"), TIMES + " %.2f" % q["st"]])
            v.append(["ref", T("memory / plain", "显存 / plain"), TIMES + " %.2f" % q["mem"]])
            hover.append({"x": q["g"], "y": yc, "t": T(name["en"] + ", " + lab["en"], name["zh"] + "，" + lab["zh"]), "v": v})
    # legend
    px.circ(18, 20, 4.5, "dot f-c3")
    px.text(28, 24, T("3 passes", "3 次 loop"), c="tk")
    px.circ(96, 20, 4.5, "dot f-c2")
    px.text(106, 24, T("2 passes", "2 次 loop"), c="tk")
    px.circ(174, 20, 4.5, "dot f-c1")
    px.text(184, 24, T("1 pass: the one-pass twin (the read structure without a loop)", "1 次 loop：one-pass twin（只有 read 结构，没有 loop）"), c="tk")
    px.circ(18, 40, 4.5, "dot f-ink")
    px.text(28, 44, T("filled: the recipe", "实心：recipe"), c="tk")
    px.circ(140, 40, 3.5, "dot h s-ink")
    px.text(150, 44, T("hollow: the standard start", "空心：standard start"), c="tk")
    px.whisker(326, 40, 7, 4)
    px.text(340, 44, T("whisker: ±0.001, the noise band of a difference", "短横线：±0.001，差值的噪声范围"), c="tk")
    return make_spec(W, H, [p, px], [{"p": 0, "m": "pt", "rows": hover}], "Ladder: gains of a loop switched on near 75 percent of the run")


def table_ladder_late(D):
    rs = late_switch_rows(D)
    head = [T("model", "模型"), T("looped configuration", "loop 配置"), T("g, recipe", "g，recipe"), T("net of twin", "扣除 twin"),
            T("g, standard start", "g，standard start"), T("g, one-pass twin", "g，one-pass twin"),
            T("φ", "φ"), T("step time / plain", "每步时间 / plain"), T("memory / plain", "显存 / plain")]
    body = []
    for r in rs:
        body.append([T("%d layers" % r["N"], "%d 层" % r["N"]), cfg(r["a"], r["b"], r["n"], r["N"], r["K"]),
                     ng(r["rec"]["g"]), ng(r["rec"]["net"]), ng(r["std"]["g"]), ng(r["twin"]["g"]),
                     "%.2f" % r["rec"]["phi"], TIMES + " %.2f" % r["rec"]["st"], TIMES + " %.2f" % r["rec"]["mem"]])
    return head, body


# ---------------------------------------------------------------------------
# ladder: gain along the run for the switch-time series
# ---------------------------------------------------------------------------

def along_series(D):
    """Per rung: the three-pass rows by start (from scratch, ~25, ~50, ~75 %) and their twins."""
    out = {}
    key_rows = D["ladder"]["rows"]
    for N, (a, b) in (("18", (1, 18)), ("24", (1, 24)), ("30", (8, 22))):
        rows = [r for r in D["along"][N] if r["a"] == a and r["b"] == b]
        ser = []
        for r in rows:
            if r["over_untrained"]:
                continue  # standard-start rows switched over another base row: in the tables, not drawn
            if r["K"] == 3:
                # recipe or standard? the along file has both at the same start: keep the one whose end gain matches the recipe row
                kr = [k for k in key_rows if k["N"] == int(N) and k["a"] == a and k["b"] == b and k["K"] == 3
                      and abs(k["sw"] - r["sw"]) < 0.01 and abs(k["g"] - r["pts"][-1][1]) < 1e-9
                      and k["vk"] in ("recipe", "standard")]
                if len(set(k["vk"] for k in kr)) != 1:
                    raise SystemExit("along: cannot identify row %s %s" % (N, r["sw"]))
                vk = kr[0]["vk"]
                if r["scratch"]:
                    kind = "scratch"
                elif vk == "recipe":
                    kind = "recipe"
                else:
                    continue  # standard start switched late: table only
                ser.append({"kind": kind, "K": 3, "sw": r["sw"], "pts": r["pts"], "final": kr[0]["final"], "state": kr[0]["state"]})
            elif r["K"] == 1:
                ser.append({"kind": "twin", "K": 1, "sw": r["sw"], "pts": r["pts"], "final": True, "state": ""})
        out[N] = {"a": a, "b": b, "n": b - a + 1, "ser": ser}
    return out


def fig_along(D):
    S = along_series(D)
    W, H = 930, 358
    px = pixel_panel(W, H)
    panels = []
    hover = []
    x0s = [50, 344, 638]
    for pi, N in enumerate(("18", "24", "30")):
        info = S[N]
        p = Panel(x0s[pi], 86, 232, 216, [0, 100], [-0.11, 0.01])
        for v in (-0.10, -0.08, -0.06, -0.04, -0.02, 0.0):
            p.hl(v, "zero" if v == 0 else "grid")
            if pi == 0:
                p.text(0, v, ng(v, 2) if v else "0", a="e", dx=-6, dy=4, c="tk")
        for v in (0, 25, 50, 75, 100):
            p.vl(v, "grid")
            p.text(v, -0.11, "%d %%" % v, a="m", dy=16, c="tk")
        name = cfg(info["a"], info["b"], info["n"], int(N), 3)
        p.text(0, 0.01, T("%s-layer model: %s" % (N, name["en"]), "%s 层模型：%s" % (N, name["zh"])), dy=-26, c="lab b")
        p.text(0, 0.01, T("and its one-pass twins", "及其 one-pass twin"), dy=-11, c="tk sm")
        xs = {}
        for s in info["ser"]:
            pts = [[q[0], q[1]] for q in s["pts"]]
            if s["kind"] == "twin":
                p.line(pts, "c1", w=1.5)
            elif s["kind"] == "scratch":
                p.line(pts, "c3", w=2, d=DASH)
            else:
                p.line(pts, "c3", w=2)
                p.dots([pts[-1]], "c3", r=4.5, hollow=not s["final"])
                # the switch time, written in the free strip above the zero line
                p.text(s["sw"], 0.01, pc(s["sw"], 1), a="m", dy=12, c="lab sm")
                if s["final"]:
                    p.text(pts[-1][0], pts[-1][1], ng(pts[-1][1]), dx=7, dy=4, c="lab sm")
                elif pts[-1][0] > 80:
                    p.text(pts[-1][0], pts[-1][1], T(ng(pts[-1][1]) + ", stopped", ng(pts[-1][1]) + "，已停"), dx=6, dy=17, a="e", c="lab sm")
                else:
                    p.text(pts[-1][0], pts[-1][1], T(ng(pts[-1][1]) + ", stopped", ng(pts[-1][1]) + "，已停"), dx=-8, dy=18, c="lab sm")
            for q in s["pts"]:
                xs.setdefault(q[0], []).append((s, q))
        rows = []
        for x in sorted(xs):
            v = []
            step = xs[x][0][1][2]
            for s, q in xs[x]:
                if s["kind"] == "twin":
                    lab = T("1 pass (twin), " + ("from scratch" if s["sw"] == 0 else "on at " + pc(s["sw"], 1)),
                            "1 次 loop（twin），" + ("从头训练" if s["sw"] == 0 else pc(s["sw"], 1) + " 处打开"))
                    v.append(["c1", lab, ng(q[1])])
                elif s["kind"] == "scratch":
                    v.append(["c3", T("3 passes from scratch (standard start)", "3 次 loop 从头训练（standard start）"), ng(q[1])])
                else:
                    v.append(["c3", T("3 passes, recipe, on at " + pc(s["sw"], 1), "3 次 loop，recipe，" + pc(s["sw"], 1) + " 处打开"), ng(q[1])])
            rows.append({"x": x, "t": T("step %s (%s of the run)" % (st(step), pc(x, 1)), "step %s（训练的 %s）" % (st(step), pc(x, 1))), "v": v})
        hover.append({"p": pi, "m": "x", "rows": rows})
        panels.append(p)
    px.seg(14, 20, 40, 20, "c3", w=2)
    px.text(46, 24, T("3 passes, recipe, switched on at the share of the run written at the top of each panel (hollow end: stopped early)",
                      "3 次 loop，recipe，在每格顶部标注的训练进度处打开（空心终点：提前停止）"), c="tk")
    px.seg(14, 38, 40, 38, "c3", w=2, d=DASH)
    px.text(46, 42, T("3 passes from scratch (standard start, one set of attention parameters)",
                      "3 次 loop 从头训练（standard start，共用一套 attention 参数）"), c="tk")
    px.seg(520, 38, 546, 38, "c1", w=1.5)
    px.text(552, 42, T("1 pass: the one-pass twin of each start", "1 次 loop：各起点对应的 one-pass twin"), c="tk")
    px.text(465, 346, T("share of the run (%); y: gain g (nats) = validation CE minus the plain model at equal steps, mean of three readings; below zero = better",
                        "训练进度（%）；纵轴：gain g（nats）= validation CE 减去同步数的 plain model，三次读数的均值；低于零为更好"),
            a="m", c="tk sm")
    return make_spec(W, H, panels + [px], hover, "Ladder: gain along the run for loops switched on at different times")


def table_switch_time(D):
    """Compact table: gain at the end by switch time (three-pass rows of group B)."""
    rows = [r for r in D["ladder"]["rows"] if r["grp"] == "B"]
    head = [T("model", "模型"), T("looped configuration", "loop 配置"), T("loop switched on", "打开 loop 的时刻"),
            T("variant", "变体"), T("g", "g"), T("g, one-pass twin", "g，one-pass twin"), T("net of twin", "扣除 twin"),
            T("reading at", "读数位置"), T("compute over the run", "整段训练的计算量")]
    body = []
    for r in rows:
        if r["K"] != 3:
            continue
        tw = [t for t in rows if t["K"] == 1 and t["N"] == r["N"] and t["a"] == r["a"] and t["b"] == r["b"] and abs(t["sw"] - r["sw"]) < 0.01]
        twg = ng(tw[0]["g"]) if tw else "—"
        if tw and not tw[0]["final"]:
            twg = T(twg + " (stopped)", twg + "（已停）")
        when = T("from scratch", "从头训练") if r["scratch"] else T("at " + pc(r["sw"], 1), pc(r["sw"], 1) + " 处")
        var = {"recipe": T("recipe", "recipe"), "standard": T("standard start", "standard start")}[r["vk"]]
        note = T("%s of the run%s" % (pc(r["read_pct"], 1), "" if r["final"] else " (stopped, not final)"),
                 "训练的 %s%s" % (pc(r["read_pct"], 1), "" if r["final"] else "（已停，非终值）"))
        body.append([T("%d layers" % r["N"], "%d 层" % r["N"]), cfg(r["a"], r["b"], r["n"], r["N"], r["K"]), when, var, ng(r["g"]), twg,
                     ng(r["net"]) if r["net"] is not None else "—", note, TIMES + " %.2f" % r["frun"]])
    return head, body


# ---------------------------------------------------------------------------
# ladder: gain against the compute of the whole run
# ---------------------------------------------------------------------------

def plane_rows(D):
    """Final recipe rows (and the standard loop from scratch) of the 18- and 24-layer models: compute over the run, gain."""
    out = {}
    for N in (18, 24):
        seen = set()
        pts = []
        for r in D["ladder"]["rows"]:
            if r["N"] != N or not r["final"] or r["grp"] not in ("A", "B"):
                continue
            if r["vk"] == "recipe" or (r["vk"] == "standard" and r["scratch"]):
                key = (r["a"], r["b"], r["K"], r["sw"], r["vk"])
                if key in seen:
                    continue
                seen.add(key)
                pts.append(r)
        pts.sort(key=lambda r: (r["frun"], r["g"]))
        out[N] = pts
    return out


def fig_plane(D):
    R = plane_rows(D)
    W, H = 700, 394
    px = pixel_panel(W, H)
    panels, hover = [], []
    for pi, N in enumerate((18, 24)):
        p = Panel(58 + pi * 330, 114, 272, 216, [0.9, 3.15], [-0.092, 0.006])
        for v in (-0.08, -0.06, -0.04, -0.02, 0.0):
            p.hl(v, "zero" if v == 0 else "grid")
            if pi == 0:
                p.text(0.9, v, ng(v, 2) if v else "0", a="e", dx=-6, dy=4, c="tk")
        for v in (1.0, 1.5, 2.0, 2.5, 3.0):
            p.vl(v, "grid")
            p.text(v, -0.092, "%.1f" % v, a="m", dy=16, c="tk")
        p.text(2.025, -0.092, T("forwards per step, averaged over the whole run", "整段训练平均每步的前向次数"), a="m", dy=34, c="tk sm")
        p.text(0.9, 0.006, T("(%s) %d-layer model" % ("ab"[pi], N), "(%s) %d 层模型" % ("ab"[pi], N)), dy=-26, c="lab b")
        p.text(0.9, 0.006, T("gain g at the end of the run (nats)", "训练末尾的 gain g（nats）"), dy=-11, c="tk sm")
        p.dots([[1.0, 0.0]], "ref", r=4.5)
        p.text(1.0, 0.0, T("plain", "plain"), dx=8, dy=-7, c="lab sm")
        rows = R[N]
        full = [r for r in rows if r["n"] == N and r["K"] == 3 and r["vk"] == "recipe"]
        full.sort(key=lambda r: r["frun"])
        p.line([[1.0, 0.0]] + [[r["frun"], r["g"]] for r in full], "c3", w=1.4)
        for r in rows:
            c = KC[r["K"]]
            big = r["n"] == N and r["K"] == 3
            if r["vk"] == "standard":
                p.dots([[r["frun"], r["g"]]], c, r=4.5, hollow=True)
                p.text(r["frun"], r["g"], T("from scratch", "从头训练"), a="e", dx=6, dy=-11, c="lab sm")
            else:
                p.dots([[r["frun"], r["g"]]], c, r=4.5 if big else 3.2)
                if big:
                    p.text(r["frun"], r["g"], pc(r["sw"], 1), a="e", dx=-9, dy=13, c="lab sm")
            name = cfg(r["a"], r["b"], r["n"], r["N"], r["K"])
            when = T("from scratch, standard start", "从头训练，standard start") if r["scratch"] else T("recipe, switched on at " + pc(r["sw"], 1), "recipe，" + pc(r["sw"], 1) + " 处打开")
            hover.append({"x": r["frun"], "y": r["g"], "t": T(name["en"] + ", " + when["en"], name["zh"] + "，" + when["zh"]),
                          "v": [[c, "gain g", ng(r["g"])],
                                ["ref", T("net of the twin", "扣除 twin 之后"), ng(r["net"]) if r["net"] is not None else "—"],
                                ["ref", T("forwards per step over the run", "整段训练平均每步前向次数"), "%.2f" % r["frun"]],
                                ["ref", T("forwards per step after the switch, φ", "切换后每步前向次数 φ"), "%.2f" % r["phi"]]],
                          "_p": pi})
        panels.append(p)
    hv = [{"p": pi, "m": "pt", "rows": [dict((k, v) for k, v in h.items() if k != "_p") for h in hover if h["_p"] == pi]} for pi in (0, 1)]
    px.circ(18, 20, 4.5, "dot f-c3")
    px.text(28, 24, T("layers 1-18 (18 of 18) in (a), layers 1-24 (24 of 24) in (b), × 3 passes, recipe; label: share of the run at the switch",
                      "(a) 中 layers 1-18 (18 of 18)，(b) 中 layers 1-24 (24 of 24)，× 3 次 loop，recipe；标注：切换时的训练进度"), c="tk")
    px.circ(18, 38, 3.2, "dot f-c3")
    px.circ(30, 38, 3.2, "dot f-c2")
    px.text(40, 42, T("a smaller range × 3 passes, or the same range × 2 passes; recipe, switched on near 75 % (named in the table view)",
                      "较小的范围 × 3 次 loop，或同一范围 × 2 次 loop；recipe，约 75 % 处打开（具体配置见表格视图）"), c="tk")
    px.circ(18, 56, 3.5, "dot h s-c3")
    px.text(28, 60, T("the same range × 3 passes from scratch, standard start", "同一范围 × 3 次 loop 从头训练，standard start"), c="tk")
    return make_spec(W, H, panels + [px], hv, "Ladder: gain against the compute of the whole run")


def table_plane(D):
    R = plane_rows(D)
    head = [T("model", "模型"), T("looped configuration", "loop 配置"), T("loop switched on", "打开 loop 的时刻"), T("variant", "变体"),
            T("forwards per step over the run", "整段训练平均每步前向次数"), T("φ after the switch", "切换后的 φ"), T("g", "g"), T("net of twin", "扣除 twin")]
    body = []
    for N in (18, 24):
        for r in R[N]:
            when = T("from scratch", "从头训练") if r["scratch"] else T("at " + pc(r["sw"], 1), pc(r["sw"], 1) + " 处")
            var = {"recipe": T("recipe", "recipe"), "standard": T("standard start", "standard start")}[r["vk"]]
            body.append([T("%d layers" % N, "%d 层" % N), cfg(r["a"], r["b"], r["n"], r["N"], r["K"]), when, var, "%.2f" % r["frun"], "%.2f" % r["phi"],
                         ng(r["g"]), ng(r["net"]) if r["net"] is not None else "—"])
    return head, body


# ---------------------------------------------------------------------------
# ladder: which layers
# ---------------------------------------------------------------------------

def which_rows(D):
    rows = [r for r in D["ladder"]["rows"] if r["grp"] == "C"]
    order = [(7, 12, 3), (1, 9, 3), (5, 13, 3), (10, 18, 3), (4, 15, 3), (1, 18, 3), (5, 13, 2), (4, 15, 2), (1, 18, 2)]
    out = []
    for a, b, K in order:
        r = _one(rows, a=a, b=b, K=K, vk="standard")
        tw = _one(rows, a=a, b=b, K=1, vk="twin")
        out.append((r, tw))
    return out


def fig_which(D):
    rs = which_rows(D)
    W = 700
    rh = 24
    top, bot = 62, 42
    n = len(rs)
    H = top + rh * n + bot
    pl = Panel(232, top, 198, rh * n, [0.5, 18.5], [n, 0])
    pr = Panel(486, top, 190, rh * n, [-0.044, 0.002], [n, 0])
    px = pixel_panel(W, H)
    hover = []
    for v in (1, 6, 12, 18):
        pl.text(v, n, str(v), a="m", dy=16, c="tk")
    pl.text(9.5, n, T("layer", "layer"), a="m", dy=32, c="tk sm")
    for v in (-0.04, -0.03, -0.02, -0.01, 0.0):
        pr.vl(v, "zero" if v == 0 else "grid")
        pr.text(v, n, ng(v, 2) if v else "0", a="m", dy=16, c="tk")
    pr.text(-0.021, n, T("gain g (nats); left = better", "gain g（nats）；越靠左越好"), a="m", dy=32, c="tk sm")
    for i, (r, tw) in enumerate(rs):
        yc = i + 0.5
        c = KC[r["K"]]
        px.text(12, top + rh * i + 16, cfg(r["a"], r["b"], r["n"], r["N"], r["K"]), c="lab")
        pl.rect(0.5, yc - 0.12, 18.5, yc + 0.12, "f-ref soft", rx=3)
        pl.rect(r["a"] - 0.5, yc - 0.2, r["b"] + 0.5, yc + 0.2, "f-" + c, rx=4)
        pr.hl(i + 1, "grid")
        for g in (tw["g"], r["g"]):
            pr.whisker(g, yc, 0.001, 0.2)
        pr.dots([[tw["g"], yc]], "c1", r=4.5)
        pr.dots([[r["g"], yc]], c, r=4.5, hollow=True)
        pr.text(r["g"], yc, ng(r["g"]), a="e", dx=-10, dy=4, c="lab sm")
        name = cfg(r["a"], r["b"], r["n"], r["N"], r["K"])
        hover.append({"x": r["g"], "y": yc, "t": T(name["en"] + ", standard start", name["zh"] + "，standard start"),
                      "v": [[c, "gain g", ng(r["g"])], ["ref", T("net of the twin", "扣除 twin 之后"), ng(r["net"]) if r["net"] is not None else "—"],
                            ["ref", T("forward-equivalents φ", "前向当量 φ"), "%.2f" % r["phi"]],
                            ["ref", T("step time / plain", "每步时间 / plain"), TIMES + " %.2f" % r["st"]]]})
        hover.append({"x": tw["g"], "y": yc, "t": T("one-pass twin of layers %d-%d" % (r["a"], r["b"]), "layers %d-%d 的 one-pass twin" % (r["a"], r["b"])),
                      "v": [["c1", "gain g", ng(tw["g"])]]})
    px.text(232, 50, T("which layers are looped", "哪些 layers 参与 loop"), c="lab b")
    px.text(486, 50, T("gain at the end of the run", "训练末尾的 gain"), c="lab b")
    px.circ(18, 20, 3.5, "dot h s-c3")
    px.text(28, 24, T("3 passes, standard start", "3 次 loop，standard start"), c="tk")
    px.circ(180, 20, 3.5, "dot h s-c2")
    px.text(190, 24, T("2 passes, standard start", "2 次 loop，standard start"), c="tk")
    px.circ(342, 20, 4.5, "dot f-c1")
    px.text(352, 24, T("the one-pass twin of the same layers", "同一组 layers 的 one-pass twin"), c="tk")
    px.whisker(580, 20, 7, 4)
    px.text(594, 24, T("whisker: ±0.001", "短横线：±0.001"), c="tk")
    return make_spec(W, H, [pl, pr, px], [{"p": 1, "m": "pt", "rows": hover}], "Ladder, 18-layer model: which layers are looped")


def table_which(D):
    rs = which_rows(D)
    head = [T("looped configuration", "loop 配置"), T("g, standard start", "g，standard start"), T("g, one-pass twin", "g，one-pass twin"),
            T("net of twin", "扣除 twin"), T("φ", "φ"), T("step time / plain", "每步时间 / plain")]
    body = []
    for r, tw in rs:
        body.append([cfg(r["a"], r["b"], r["n"], r["N"], r["K"]), ng(r["g"]), ng(tw["g"]), ng(r["net"]) if r["net"] is not None else "—",
                     "%.2f" % r["phi"], TIMES + " %.2f" % r["st"]])
    return head, body


# ---------------------------------------------------------------------------
# ladder: the parts of the recipe (a table with ticks)
# ---------------------------------------------------------------------------

def table_parts(D):
    rows = [r for r in D["ladder"]["rows"] if r["grp"] == "D" and r["K"] == 3]

    def get(N, frag, exact=None):
        f = [r for r in rows if r["N"] == N and (r["variant"] == exact if exact else r["variant"].startswith(frag))]
        if len(f) != 1:
            return None
        return f[0]

    Y, NO = "✓", "–"
    lines = [
        # (attention per pass, half-open start, scalar LR multiple, variant prefix)
        (NO, NO, "1", "standard start: one set of attention parameters, readout start 0.33 each, scalars at 1 x LR"),
        (NO, Y, "1", "one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 1 x LR"),
        (NO, NO, "16", "one set of attention parameters, readout start 0.33 each, scalars at 16 x LR"),
        (NO, Y, "16", "one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 16 x LR"),
        (Y, NO, "1", "attention parameters per pass, readout start 0.33 each, scalars at 1 x LR"),
        (Y, Y, "4", "attention parameters per pass, readout start 1 / 0.1 / 0.1, scalars at 4 x LR"),
        (Y, Y, "16", "recipe: attention parameters per pass, readout start 1 / 0.1 / 0.1, scalars at 16 x LR"),
    ]
    head = [T("attention parameters per pass", "每次 loop 各一套 attention 参数"),
            T("readout start 1 / 0.1 / 0.1 (else 0.33 each)", "readout 初值 1 / 0.1 / 0.1（否则各 0.33）"),
            T("LR multiple of the trained scalars", "标量权重的 LR 倍数"),
            T("g, 18 layers: layers 1-18 (18 of 18) × 3", "g，18 层：layers 1-18 (18 of 18) × 3"),
            T("g, 24 layers: layers 1-24 (24 of 24) × 3", "g，24 层：layers 1-24 (24 of 24) × 3"),
            T("g, 30 layers: layers 8-22 (15 of 30) × 3", "g，30 层：layers 8-22 (15 of 30) × 3")]
    body = []
    for a, h, m, frag in lines:
        cells = [a, h, TIMES + " " + m]
        for N in (18, 24, 30):
            f = [r for r in rows if r["N"] == N and (r["variant"] == frag or r["variant"].startswith(frag + " (switched on over"))]
            cells.append(ng(f[0]["g"]) if len(f) == 1 else "—")
        body.append(cells)
    return head, body

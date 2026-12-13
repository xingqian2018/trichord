#!/usr/bin/env python3
"""reports_xx/prod_forecast_fit.py - the extrapolation of overall_tsqw (val_loss) behind gen_prod_progress.FORECAST (the hollow
circles at the right edge of the val_loss main chart; user 2026-11-25: "我们现在训练的 overall_tsqw外推，大概训练完到多少, phase1 phase2").

    python3 prod_forecast_fit.py            reads the points from prod_data/zh.html (the data part of prod_progress.html, 12-04) and prints the fits

Model: loss(step) = Linf + A * tau^(-b) + c * LR(step), tau = the learning rate summed from step 0 to this step; the LR falls
linearly from its peak to 1 % of it over the whole run, so the last term fades out (that is why the second half of a run still
gains a lot). Plain Python, no numpy: for a fixed b the model is linear, b is scanned.
  59B  : the first 59B run (same model, all 97,330 steps of its schedule, phase switch at 58,000) and the new 59B's points are
         fitted together ("derisk + new 59B", bias term in tau). A step term for the first run's phase 2: its val_loss rose by
         0.014 at the switch. The page shows the middle of "no jump" and "the same jump".
  461B : no finished twin; c is taken from the 59B fit (per unit LR), x 0.5 / 1 / 1.5 for the range; c = 0 = the LR decay
         brings nothing (the upper end of the range).
The page's numbers are NOT updated by this script: read its output and edit FORECAST by hand.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = {}
for m in re.finditer(r'<script type="application/json" class="isodata" data-run="(\w+)">(.*?)</script>', open(os.path.join(HERE, "prod_data", "zh.html"), encoding="utf-8").read(), re.S):
    d = json.loads(m.group(2).replace("<\\/", "</"))
    for w in ("8k", "32k"):
        P[f"{m.group(1)}_{w}"] = d["pts"][w]["loss"]["00_overall_tsqw"]
        if m.group(1) == "59b":
            P[f"derisk_{w}"] = d["refs"][0]["curve"][w]["loss"]["00_overall_tsqw"]
RUN = {"derisk": dict(T=97330, lr=7.9e-3, p1=58000), "59b": dict(T=745058, lr=3.93e-3, p1=448000), "461b": dict(T=745058, lr=2.8e-3, p1=448000)}
def eta(run, s): r = RUN[run]; return r["lr"] * (1 - 0.99 * s / r["T"])
def tau(run, s): r = RUN[run]; return r["lr"] * (s - 0.99 * s * s / (2 * r["T"]))
def row(run, s, b, mode, ph2, c_fixed=None):
    x = tau(run, s) if mode == "tau" else s / 1000.0
    cols = [1.0, x ** (-b)]
    if c_fixed is None: cols.append(eta(run, s) * 100)            # LR in units of 1e-2 keeps the system well scaled
    if ph2: cols.append(1.0 if (run == "derisk" and s > RUN[run]["p1"]) else 0.0)
    return cols
def lstsq(X, y):
    n = len(X[0]); A = [[sum(r[i] * r[j] for r in X) for j in range(n)] + [sum(r[i] * v for r, v in zip(X, y))] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i])); A[i], A[p] = A[p], A[i]
        for k in range(n):
            if k != i:
                f = A[k][i] / A[i][i]
                A[k] = [a - f * b for a, b in zip(A[k], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]
def fit(sets, mode, ph2=True, c_fixed=None, b_fixed=None):
    best = None
    for k in range(5, 201):
        b = k / 100 if b_fixed is None else b_fixed
        X = [row(r, p[0], b, mode, ph2, c_fixed) for r, pts in sets for p in pts]
        y = [p[1] - (c_fixed * eta(r, p[0]) * 100 if c_fixed is not None else 0) for r, pts in sets for p in pts]
        try: coef = lstsq(X, y)
        except ZeroDivisionError: continue
        sse = sum((v - sum(a * c for a, c in zip(x, coef))) ** 2 for x, v in zip(X, y))
        if best is None or sse < best[0]: best = (sse, b, coef)
        if b_fixed is not None: break
    return best
def pred(run, s, b, coef, mode, c_fixed=None):
    x = row(run, s, b, mode, False, c_fixed)
    return sum(a * c for a, c in zip(x, coef)) + (c_fixed * eta(run, s) * 100 if c_fixed is not None else 0)
OUT = {}
for w in ("32k", "8k"):
    print(f"==================== window {w}")
    der, new, big = P[f"derisk_{w}"], P[f"59b_{w}"], P[f"461b_{w}"]
    for mode in ("tau", "steps"):
        for label, sets in (("derisk + new 59B", [("derisk", der), ("59b", new)]), ("derisk only", [("derisk", der)])):
            sse, b, coef = fit(sets, mode)
            n = sum(len(p) for _, p in sets); rms = (sse / n) ** 0.5
            rn = [p[1] - pred("59b", p[0], b, coef, mode) for p in new]
            c = coef[2]
            print(f"[{mode:5}] {label:17} b={b:.2f} Linf={coef[0]:.4f} A={coef[1]:.3f} c={c:.3f} per 1e-2 LR (LR term: derisk at start {c*0.79:.3f}, new 59B at 35k {c*eta('59b',35000)*100:.3f}) phase-2 jump={coef[3]:+.4f} | rms {rms:.4f} | new 59B points: mean err {sum(rn)/len(rn):+.4f}, max |err| {max(abs(x) for x in rn):.4f}")
            a, e = pred("59b", 448000, b, coef, mode), pred("59b", 745058, b, coef, mode)
            print(f"         new 59B: step 448,000 -> {a:.4f} ; step 745,058 -> {e:.4f} (with the same jump as the derisk: {e + coef[3]:.4f}) | derisk end fitted {pred('derisk', 97330, b, coef, mode)+coef[3]:.4f}, measured {der[-1][1]:.4f}")
            OUT[(w, mode, label)] = (b, coef)
    for cut in (40000, 58000):
        sub = [p for p in der if p[0] <= cut]
        sse, b, coef = fit([("derisk", sub), ("59b", new)], "tau", ph2=False)
        print(f"   hold-out (tau): derisk up to step {cut:,} + new 59B -> derisk at 58,000: {pred('derisk', 58000, b, coef, 'tau'):.4f} (measured {dict(map(tuple, der))[58000]:.4f}); at 97,330: {pred('derisk', 97330, b, coef, 'tau'):.4f} (measured {der[-1][1]:.4f}, which includes the phase-2 jump) | b={b:.2f} c={coef[2]:.3f}")
    # 461B: its own points; the LR term cannot be read from 8 % of the schedule, so c is borrowed from the 59B fit (per unit LR), x 0.5 / 1 / 1.5
    b59, c59 = OUT[(w, "tau", "derisk + new 59B")][0], OUT[(w, "tau", "derisk + new 59B")][1][2]
    for mode in ("tau", "steps"):
        for cs in (0.0, 0.5, 1.0, 1.5):
            for bf in (None, b59):
                sse, b, coef = fit([("461b", big)], mode, ph2=False, c_fixed=c59 * cs, b_fixed=bf)
                rms = (sse / len(big)) ** 0.5
                a, e = pred("461b", 448000, b, coef, mode, c59 * cs), pred("461b", 745058, b, coef, mode, c59 * cs)
                print(f"   461B [{mode:5}] c x{cs:.1f} b={'free' if bf is None else 'as 59B'} {b:.2f} Linf={coef[0]:.4f} rms {rms:.4f} | LR term now {c59*cs*eta('461b',58000)*100:.3f} | step 448,000 -> {a:.4f} ; step 745,058 -> {e:.4f}")

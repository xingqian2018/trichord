#!/usr/bin/env python3
"""reports_xx/prod_forecast_fit_all.py - the extrapolations behind the hollow circles of the val_loss tab of prod_progress.html, for EVERY
chart: both runs (59B, 461B) x both windows (8K, 32K) x both views (val_loss, bpb) x every metric of the main chart and the subset charts
(user 2026-12-02: "外推全部都做，子集也要做"; until then only overall_tsqw val_loss had them, prod_forecast_fit.py, 11-25).

    <python with numpy> prod_forecast_fit_all.py        reads the points from prod_data/zh.html (the data part of prod_progress.html, 12-04), writes prod_forecast.json

Model and choices as prod_forecast_fit.py (11-25): value(step) = Linf + A * tau^(-b) + c * LR(step) (+ a step for the first 59B run's
phase 2 when fitted with it), tau = the learning rate summed up to the step; the LR falls linearly from its peak to 1 % over the run.
  59B : fitted together with the first 59B run (derisk: same model, 97,330 steps, phase switch at 58,000), phase-2 jump term.
        Phase 1 end (448,000): centre = the tau model; range = tau and steps models. End (745,058): centre = middle of "no jump" and
        "the derisk's jump" of the tau model; range = those two of both models.
  461B: its own points, c (the LR coefficient) fitted on them (12-10; until then the 59B's c x 0 / 0.5 / 1 / 1.5, which put the
        phase-1 circle above the current value). Fits on the points from 0 / 100k / 150k / 200k on, b free or the 59B's (tau model).
        Centre = from 100k, b free; range = all of them.
A chart without enough points (or, for 59B, without the derisk curve) is left out. The page reads prod_forecast.json at every build;
it does NOT refit by itself: run this again to refresh (the date is in the hover text).
"""
import datetime as dt
import json
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = {"derisk": dict(T=97330, lr=7.9e-3, p1=58000), "59b": dict(T=745058, lr=3.93e-3, p1=448000), "461b": dict(T=745058, lr=2.8e-3, p1=448000)}
P1, END = 448000, 745058
BS = np.arange(5, 201) / 100.0


def eta(run, s):
    r = RUN[run]
    return r["lr"] * (1 - 0.99 * np.asarray(s, float) / r["T"])


def tau(run, s):
    r = RUN[run]
    s = np.asarray(s, float)
    return r["lr"] * (s - 0.99 * s * s / (2 * r["T"]))


def design(run, s, b, mode, ph2, cfree):
    x = tau(run, s) if mode == "tau" else np.asarray(s, float) / 1000.0
    cols = [np.ones_like(x), x ** (-b)]
    if cfree:
        cols.append(eta(run, s) * 100)
    if ph2:
        cols.append(((run == "derisk") & (np.asarray(s) > RUN[run]["p1"])).astype(float) if run == "derisk" else np.zeros_like(x))
    return np.stack(cols, 1)


def fit(sets, mode, ph2, c_fixed=None, b_fixed=None):
    """-> (sse, b, coef) of the best b (or of b_fixed)."""
    best = None
    for b in ([b_fixed] if b_fixed is not None else BS):
        X = np.concatenate([design(r, [p[0] for p in pts], b, mode, ph2, c_fixed is None) for r, pts in sets])
        y = np.concatenate([np.array([p[1] for p in pts]) - (c_fixed * eta(r, [p[0] for p in pts]) * 100 if c_fixed is not None else 0) for r, pts in sets])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        sse = float(((X @ coef - y) ** 2).sum())
        if best is None or sse < best[0]:
            best = (sse, float(b), coef)
    return best


def pred(run, s, b, coef, mode, c_fixed=None):
    x = design(run, [s], b, mode, False, c_fixed is None)[0]
    return float(x @ coef[:len(x)] + (c_fixed * eta(run, s) * 100 if c_fixed is not None else 0))


def main():
    html = open(os.path.join(HERE, "prod_data", "zh.html"), encoding="utf-8").read()
    data = {m.group(1): json.loads(m.group(2).replace("<\\/", "</"))
            for m in re.finditer(r'<script type="application/json" class="isodata" data-run="(\w+)">(.*?)</script>', html, re.S)}
    out, notes = {}, []
    for w in ("8k", "32k"):
        for sec in ("loss", "bpb"):
            for metric in data["59b"]["pts"][w][sec]:
                new = data["59b"]["pts"][w][sec].get(metric) or []
                big = (data.get("461b") or {}).get("pts", {}).get(w, {}).get(sec, {}).get(metric) or []
                der = ((((data["59b"].get("refs") or [{}])[0].get("curve") or {}).get(w) or {}).get(sec) or {}).get(metric) or []
                if len(new) < 4 or len(der) < 4:
                    notes.append(f"59B {w} {sec} {metric}: too few points ({len(new)} new, {len(der)} derisk)")
                    continue
                sets = [("derisk", der), ("59b", new)]
                ft = fit(sets, "tau", True)
                fs = fit(sets, "steps", True)
                p1t, p1s = pred("59b", P1, ft[1], ft[2], "tau"), pred("59b", P1, fs[1], fs[2], "steps")
                et, es = pred("59b", END, ft[1], ft[2], "tau"), pred("59b", END, fs[1], fs[2], "steps")
                jt, js = float(ft[2][3]), float(fs[2][3])
                ends = [et, et + jt, es, es + js]
                out.setdefault("59b", {}).setdefault(sec, {}).setdefault(metric, {})[w] = [
                    [P1, p1t, min(p1t, p1s), max(p1t, p1s)], [END, et + jt / 2, min(ends), max(ends)]]
                if len(big) < 4:
                    notes.append(f"461B {w} {sec} {metric}: too few points ({len(big)})")
                    continue
                # 12-10 (user: "你的预测很有问题啊!", "phase1还没结束呢！"): the LR coefficient c is fitted on the 461B's OWN points.
                # Until then c was the 59B's x 0 / 0.5 / 1 / 1.5 with centre x 1: the 461B wants ~1.8-2.1 x, every candidate then
                # sat 0.003-0.026 above the latest points and the phase-1 circle (32K overall 1.134) was ABOVE the current value
                # (1.1305 at 396k) although the loss still falls until 448k. b and the tau term are nearly interchangeable with c
                # on this range (b swings 0.05-2.0 between windows) while P1 moves < 0.002, so the fits differ by window:
                # centre = c free on the points from 100k on (past the early bend); range = c free from 0 / 100k / 150k / 200k
                # and c free with the 59B's b, all on the same window rule.
                b59 = ft[1]
                cand = {}
                for lo in (0, 100000, 150000, 200000):
                    sub = [p for p in big if p[0] >= lo]
                    if len(sub) < 8:
                        continue
                    for bf in (None, b59):
                        f = fit([("461b", sub)], "tau", False, b_fixed=bf)
                        cand[(lo, bf is None)] = (pred("461b", P1, f[1], f[2], "tau"), pred("461b", END, f[1], f[2], "tau"))
                if not cand:
                    notes.append(f"461B {w} {sec} {metric}: too few points after 0 - 200k")
                    continue
                mid = cand.get((100000, True)) or next(iter(cand.values()))
                out.setdefault("461b", {}).setdefault(sec, {}).setdefault(metric, {})[w] = [
                    [P1, mid[0], min(v[0] for v in cand.values()), max(v[0] for v in cand.values())],
                    [END, mid[1], min(v[1] for v in cand.values()), max(v[1] for v in cand.values())]]
    res = {"computed": dt.date.today().isoformat(), "points": {k: {w: len(v["pts"][w]["loss"].get("00_overall_tsqw") or []) for w in ("8k", "32k")} for k, v in data.items()},
           "forecast": out, "notes": notes}
    tmp = os.path.join(HERE, "prod_forecast.json.tmp")
    json.dump(res, open(tmp, "w"), indent=1)
    os.replace(tmp, os.path.join(HERE, "prod_forecast.json"))
    for run in ("59b", "461b"):
        for w in ("32k", "8k"):
            v = out.get(run, {}).get("loss", {}).get("00_overall_tsqw", {}).get(w)
            if v:
                print(f"{run} {w} loss overall_tsqw: P1 {v[0][1]:.3f} ({v[0][2]:.3f}-{v[0][3]:.3f}), end {v[1][1]:.3f} ({v[1][2]:.3f}-{v[1][3]:.3f})")
    print("charts:", sum(len(m) for r in out.values() for s in r.values() for m in s.values()), "notes:", notes[:6])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""reports_xx/v2_section.py - the archive's tab "59B v2 val loss" (user 2026-11-23: "59B 5000 测试一次", then "放在报告吧"): the doc-isolated
val loss of the 59B twin on the 461B schedule (runs/ultra59b_muonh_kd_qbk3_v2, "59B v2"), next to the 461B and the first 59B ("59B v1",
the production run of the main page) at the same training steps. All three take 2^25 tokens per step, so equal steps = equal tokens.

Results (the layout of results_xx/<CHANGE>[_W32K]_it<N>.json, all from the same frozen iso-doc code):
  59B v2   results_xx/v2/ULTRA59B_MUONH_KD_QBK3_V2[_W32K]_it<N>.json   every 5,000 steps: this session's watcher (runs/ladder_doc_eval/sbatch/
                                                                       v2_iso_watch.sh); steps 8,000 / 14,000: the 461B eval pipeline
  461B     results_xx/v2/ULTRA461B_MUONH_KD_QBK3[_W32K]_it<N>.json     the 461B eval pipeline (tmp/eval461), every 2,000 steps
  59B v1   results_xx/ULTRA59B_MUONH_KD_QBK3[_W32K]_it<N>.json         our full-suite evals of the production run
results_xx/v2 is filled by runs/ladder_doc_eval/sbatch/v2_publish.sh (copies from the two pipelines' result folders, then rebuilds this tab
when something changed). Rebuild by hand: python3 reports_xx/gen_eval_html.py --only v2

    from v2_section import v2_tab
    v2_tab(lang, esc) -> pane HTML, or "" while 59B v2 has no result
"""
import glob
import json
import os
import re

from prod_isodoc_section import TABLE_COLS, METRICS, _nice
from cosmos_eval_section import BCSS

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results_xx")
V2 = os.path.join(RES, "v2")
TOK = 2 ** 25                                            # tokens per step of all three runs (global batch 1,024 x 32,768)
# (key, Change ID, result dir, colour, dashed). Colours: the two runs being followed = the first two categorical slots (--s1 blue, --s2
# orange; validate_palette.js passes both modes, CVD dE 24.7 light / 26.8 dark); 59B v1 = the report's neutral reference grey, dashed.
RUNS = [("v2", "ULTRA59B_MUONH_KD_QBK3_V2", V2, "--s1", False),
        ("b461", "ULTRA461B_MUONH_KD_QBK3", V2, "--s2", False),
        ("v1", "ULTRA59B_MUONH_KD_QBK3", RES, "--muted", True)]
WINS = [("w8", "8K", ""), ("w32", "32K", "_W32K")]
STATS = [("loss", "val_loss"), ("bpb", "bpb")]
TSQW = "00_overall_tsqw"
CSS = ('<style>section[data-pane="v2"] .nt-d{color:var(--text-secondary);font-size:12px}'
       'section[data-pane="v2"] .v2-ctl{display:flex;gap:14px;flex-wrap:wrap;position:sticky;top:38px;z-index:2;background:var(--page);padding:6px 0}'
       'section[data-pane="v2"] .v2-ctl .rtoggle{margin:0}section[data-pane="v2"] .v2-lead{font-size:14px;margin:4px 0 10px;max-width:980px}'
       'section[data-pane="v2"] .v2-sw{display:inline-block;width:16px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}'
       'section[data-pane="v2"] td.ap{color:var(--text-secondary)}</style>')

TX = {"zh": {
    "tab": "59B v2 val loss",
    "h": "59B v2 val loss：按 461B schedule 训练的 59B",
    "lead": "59B v2（ultra59b_muonh_kd_qbk3_v2）= 结构和 59B v1 相同的 59B（48 层，hidden 2048，512 个 expert 选 16），按 461B 的 schedule 训练：全程 745,058 步（25T token），LR 从 3.93e-3 线性降到 3.93e-5，KD α 0.8。用来和 461B（94 层，hidden 4096，同一 schedule，LR 2.8e-3）在同样的训练步数下对比。三个 run 每步都是 2^25 token，所以同步数 = 同 token 数。59B v1 是主页面的生产 run（全程 97,330 步，LR 7.9e-3，KD α 0.75）。59B v2 每 5,000 步自动测一次 iso-doc，测完本页自动更新。",
    "names": {"v2": "59B v2", "b461": "461B", "v1": "59B v1（生产 run）"},
    "short": {"v2": "59B v2", "b461": "461B", "v1": "59B v1"},
    "t_last": "59B v2 最新测点 · {m}", "t_last_s": "第 {step} 步 · {tok} token",
    "t_461": "同步数下 59B v2 − 461B", "t_461_s": "461B 第 {step} 步：{v}", "t_461_ap": "461B 第 {step} 步（相邻测点线性插值）：≈{v}",
    "t_eq": "相当于 59B v1 的步数", "t_eq_s": "59B v2 用 {step} 步达到 59B v1 约第 {n} 步的数值（步数的 {r} 倍）", "t_eq_v": "≈ 第 {n} 步",
    "none": "-", "t_none_s": "还没有可比的测点",
    "h_curve": "val loss / bpb 随训练步数的变化",
    "curve_note": "上面的按钮切换窗口（8K / 32K）和 val_loss / bpb，整页一起切换；下面一排按钮换指标。横轴是训练步数（每步 2^25 token）。灰色虚线是 59B v1，只画到图的右边界。鼠标移到点上看数值。",
    "xlab": "训练步数", "ylab_loss": "val loss（nats / token）", "ylab_bpb": "bpb（bits / byte）", "step": "第 {s} 步", "no_data": "这个窗口还没有这个指标的结果。",
    "h_cmp": "同步数对照 · overall_tsqw",
    "cmp_note": "每行一个 59B v2 的测点。461B 和 59B v1 取同一步数的数值；那一步没有测点时，用相邻两个测点线性插值（带 ≈，灰色），两端之外不外推（“-”）。Δ = 59B v2 减去对方，负数 = 59B v2 更好。最后一列 = 59B v1 要训练到第几步才达到 59B v2 这一步的数值（插值）。",
    "cmp_head": ["59B v2 测点", "token", "59B v2", "461B", "Δ", "59B v1", "Δ", "相当于 59B v1 的步数"],
    "h_table": "数据表格",
    "table_note": "各 run 已测的 checkpoint，最新的在前；59B v1 只列到图的右边界为止（更后面的见主页面的 59B val loss）。",
    "ckpt": "checkpoint", "tok": "token",
    "notes": "说明",
    "n_method": "测法和 59B val loss 页相同：每篇验证文档单独打分（doc-isolated，packed），115 个子集、9 个集合，8K 和 32K 出自同一次模型加载。三个 run 用的是同一份冻结的评测代码，数值是同一个量。",
    "n_who": "59B v2 的 5,000 步测点由 doc-isolate 会话的监控自动提交（checkpoint 存好就测，1 个节点约 48 分钟）；第 8,000 / 14,000 步和 461B 的全部测点来自 461B 评测流程（tmp/eval461）。",
    "n_sched": "59B v2 和 461B 在第 448,000 步换成 phase-2 数据（59B v1 是第 58,000 步）；461B 每 2,000 步一个测点。",
    "n_interp": "≈ = 相邻两个测点之间的线性插值。loss 曲线是下凸的，插值会略高于真实值，只用来看量级。",
}, "en": {
    "tab": "59B v2 val loss",
    "h": "59B v2 val loss: the 59B trained on the 461B schedule",
    "lead": "59B v2 (ultra59b_muonh_kd_qbk3_v2) = a 59B with the architecture of 59B v1 (48 layers, hidden 2048, 16 of 512 experts) trained on the 461B's schedule: 745,058 steps (25T tokens), LR 3.93e-3 falling linearly to 3.93e-5, KD α 0.8. It is the comparison for the 461B (94 layers, hidden 4096, same schedule, LR 2.8e-3) at equal training steps. All three runs take 2^25 tokens per step, so equal steps = equal tokens. 59B v1 is the production run of the main page (97,330 steps, LR 7.9e-3, KD α 0.75). 59B v2 gets an iso-doc eval every 5,000 steps automatically, and this tab updates when one finishes.",
    "names": {"v2": "59B v2", "b461": "461B", "v1": "59B v1 (production run)"},
    "short": {"v2": "59B v2", "b461": "461B", "v1": "59B v1"},
    "t_last": "59B v2, latest eval · {m}", "t_last_s": "step {step} · {tok} tokens",
    "t_461": "59B v2 − 461B at the same step", "t_461_s": "461B at step {step}: {v}", "t_461_ap": "461B at step {step} (linear between its neighbours): ≈{v}",
    "t_eq": "Equivalent step of 59B v1", "t_eq_s": "59B v2 reaches in {step} steps the value of 59B v1 at about step {n} ({r}× the steps)", "t_eq_v": "≈ step {n}",
    "none": "-", "t_none_s": "no comparable point yet",
    "h_curve": "val loss / bpb by training step",
    "curve_note": "The buttons at the top switch the window (8K / 32K) and val_loss / bpb for the whole tab; the row below picks the metric. x = training step (2^25 tokens per step). The dashed grey line is 59B v1, drawn up to the right edge. Hover a point for its value.",
    "xlab": "training step", "ylab_loss": "val loss (nats / token)", "ylab_bpb": "bpb (bits / byte)", "step": "step {s}", "no_data": "No result for this metric at this window yet.",
    "h_cmp": "At equal steps · overall_tsqw",
    "cmp_note": "One row per evaluated step of 59B v2. The 461B and 59B v1 values are those of the same step; where that step was not evaluated, linear interpolation between the two neighbouring evals (≈, grey), no extrapolation beyond the ends (\"-\"). Δ = 59B v2 minus the other, negative = 59B v2 is better. Last column = the step at which 59B v1 reaches this value (interpolated).",
    "cmp_head": ["59B v2 eval", "tokens", "59B v2", "461B", "Δ", "59B v1", "Δ", "equivalent step of 59B v1"],
    "h_table": "Data table",
    "table_note": "Every evaluated checkpoint of each run, latest first; 59B v1 only up to the chart's right edge (the rest is in 59B val loss on the main page).",
    "ckpt": "checkpoint", "tok": "tokens",
    "notes": "Notes",
    "n_method": "The method of the 59B val loss tab: every validation document scored on its own (doc-isolated, packed), 115 splits in 9 collections, 8K and 32K from one model load. The three runs use the same frozen eval code: the numbers are the same quantity.",
    "n_who": "The 5,000-step points of 59B v2 are submitted by the doc-isolate session's watcher (as soon as the checkpoint is saved; one node, about 48 minutes); steps 8,000 / 14,000 and every 461B point come from the 461B eval pipeline (tmp/eval461).",
    "n_sched": "59B v2 and the 461B switch to phase-2 data at step 448,000 (59B v1: step 58,000); the 461B has an eval every 2,000 steps.",
    "n_interp": "≈ = linear interpolation between two neighbouring evals. The loss curve is convex, so the interpolated value is slightly above the true one: for the order of magnitude only.",
}}


def _load():
    """{run key: {window label: {iteration: metrics}}}"""
    out = {}
    for rk, ch, d, _, _ in RUNS:
        out[rk] = {}
        for _, wl, suf in WINS:
            r = {}
            for p in glob.glob(os.path.join(d, f"{ch}{suf}_it[0-9]*.json")):
                try:
                    r[int(re.search(r"_it(\d+)\.json$", p).group(1))] = json.load(open(p))["metrics"]
                except (OSError, ValueError, KeyError):
                    continue
            out[rk][wl] = dict(sorted(r.items()))
    return out


def _tok(step):
    x = step * TOK
    return f"{x / 1e12:.2f}T" if x >= 1e12 else f"{x / 1e9:.0f}B"


def _at(pts, x):
    """pts = sorted [(step, value)]: (value at step x, exact?) with linear interpolation between neighbours, None outside the ends"""
    for s, v in pts:
        if s == x:
            return v, True
    for (s0, v0), (s1, v1) in zip(pts, pts[1:]):
        if s0 < x < s1:
            return v0 + (v1 - v0) * (x - s0) / (s1 - s0), False
    return None


def _step_of(pts, y):
    """the step at which a falling curve pts reaches the value y (first crossing, linear), None when it never does within its points"""
    for (s0, v0), (s1, v1) in zip(pts, pts[1:]):
        if v0 >= y >= v1 and v0 != v1:
            return s0 + (s1 - s0) * (v0 - y) / (v0 - v1)
    return None


_UID = [0]


def _chart(esc, t, series, xmax, ylab, mname, wl, w=872, h=340):
    """series = [(name, colour var, dashed, [(step, value)])]; a point past xmax only continues its line to the right edge (clipped)."""
    ml, mr, mt, mb = 56, 26, 22, 46
    ys = [v for _, _, _, pts in series for s, v in pts if s <= xmax]
    if not ys:
        return f'<p class="note" style="margin:8px 0">{esc(t["no_data"])}</p>'
    for _, _, _, pts in series:                          # the value a continued line has at the right edge
        e = _at(pts, xmax)
        if e:
            ys.append(e[0])
    lo, hi = min(ys), max(ys)
    pad = (hi - lo) * 0.07 or 0.01
    a, b, st, dec = _nice(lo - pad, hi + pad)
    X = lambda s: ml + s / xmax * (w - ml - mr)
    Y = lambda v: mt + (b - v) / (b - a) * (h - mt - mb)
    tick = next(k for k in (2000, 5000, 10000, 20000, 50000, 100000) if xmax / k <= 12)
    _UID[0] += 1
    cid = f"v2clip{_UID[0]}"
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{esc(mname)} {wl}">'
         f'<clipPath id="{cid}"><rect x="{ml}" y="{mt - 6}" width="{w - ml - mr}" height="{h - mt - mb + 6}"/></clipPath>']
    for i in range(int(round((b - a) / st)) + 1):
        yv = a + i * st
        o.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(yv):.1f}" y2="{Y(yv):.1f}" stroke="var(--grid)" stroke-width="1"/>'
                 f'<text x="{ml - 6}" y="{Y(yv) + 4:.1f}" text-anchor="end">{yv:.{dec}f}</text>')
    for s in range(0, xmax + 1, tick):
        o.append(f'<text x="{X(s):.1f}" y="{h - mb + 16}" text-anchor="middle">{s // 1000}k</text>')
    o.append(f'<line x1="{ml}" x2="{w - mr}" y1="{h - mb}" y2="{h - mb}" stroke="var(--axis)"/>')
    o.append(f'<text x="{(ml + w - mr) / 2:.0f}" y="{h - 8}" text-anchor="middle">{esc(t["xlab"])}</text>')
    o.append(f'<text x="12" y="{(h - mb + mt) / 2:.0f}" transform="rotate(-90 12 {(h - mb + mt) / 2:.0f})" text-anchor="middle">{esc(ylab)}</text>')
    hits = []
    for name, c, dashed, pts in sorted(series, key=lambda x: not x[2]):   # the dashed reference under the two runs
        line = [p for p in pts if p[0] <= xmax] + [p for p in pts if p[0] > xmax][:1]
        if not line:
            continue
        d = " ".join(f"{'M' if j == 0 else 'L'}{X(s):.1f},{Y(v):.1f}" for j, (s, v) in enumerate(line))
        o.append(f'<path d="{d}" fill="none" stroke="var({c})" stroke-width="{1.6 if dashed else 2}" stroke-linejoin="round" clip-path="url(#{cid})"'
                 + (' stroke-dasharray="5 4"' if dashed else "") + "/>")
        seen = [(s, v) for s, v in pts if s <= xmax]
        for s, v in seen:
            o.append(f'<circle cx="{X(s):.1f}" cy="{Y(v):.1f}" r="{3 if dashed else 4}" fill="var({c})" stroke="var(--surface-1)" stroke-width="2"/>')
            tip = f"<b>{esc(name)} · {esc(t['step'].format(s=f'{s:,}'))}</b><br>{esc(mname)} · {wl}: {v:.4f}<br>{_tok(s)} token"
            hits.append(f'<circle class="hit" cx="{X(s):.1f}" cy="{Y(v):.1f}" r="11" data-tip="{esc(tip)}"/>')
        if seen and not dashed:                          # the two runs carry their latest value
            s, v = seen[-1]
            anchor = "end" if X(s) > w - mr - 30 else "middle"
            o.append(f'<text class="lbl" x="{X(s) + (4 if anchor == "end" else 0):.1f}" y="{Y(v) - 10:.1f}" text-anchor="{anchor}">{v:.4f}</text>')
    o.extend(hits)
    o.append("</svg>")
    return "".join(o)


def v2_tab(lang, esc):
    t = TX[lang]
    R = _load()
    if not any(R["v2"][wl] for _, wl, _ in WINS):
        return ""
    steps = [s for rk in ("v2", "b461") for _, wl, _ in WINS for s in R[rk][wl]]   # the x range ends at the later of the two runs followed
    xmax = max(10000, -(-max(steps) // 5000) * 5000)
    pts = lambda rk, wl, key, sec: [(s, m[key][sec]) for s, m in R[rk][wl].items() if isinstance(m.get(key), dict) and m[key].get(sec) is not None]
    sw = lambda c, dashed: ('<i class="v2-sw" style="background:'
                            + (f"repeating-linear-gradient(90deg,var({c}) 0 4px,transparent 4px 7px)" if dashed else f"var({c})") + '"></i>')
    legend = '<div class="legend" style="flex-wrap:wrap">' + "".join(
        f'<span><i style="background:{"repeating-linear-gradient(90deg,var(" + c + ") 0 4px,transparent 4px 7px)" if dashed else "var(" + c + ")"}"></i>{esc(t["names"][rk])}</span>'
        for rk, _, _, c, dashed in RUNS) + "</div>"
    hid = lambda first: "" if first else " hidden"
    sg = lambda v: f"{v:+.4f}"

    def cmp_cell(e):                                     # (value, exact) or None
        if e is None:
            return "<td>-</td>", None
        return (f"<td>{e[0]:.4f}</td>" if e[1] else f'<td class="ap">≈{e[0]:.4f}</td>'), e[0]

    charts = ""                                          # nested: window > stat > metric (one metric row for all of them)
    body, tiles_all = "", ""                             # window > stat: comparison + data table, and the tiles
    for wi, (wk, wl, _) in enumerate(WINS):
        ch_w, bd_w, tiles_w = "", "", ""
        for si, (sec, sname) in enumerate(STATS):
            ch_s = ""
            for mi, (key, mname) in enumerate(METRICS):
                series = [(t["names"][rk], c, dashed, pts(rk, wl, key, sec)) for rk, _, _, c, dashed in RUNS]
                ch_s += (f'<div data-metric="{key}"{hid(mi == 0)}><div style="max-width:960px;margin:0 auto">'
                         + _chart(esc, t, series, xmax, t["ylab_" + sec], mname, wl) + "</div></div>")
            ch_w += f'<div data-ref="{sec}"{hid(si == 0)}>{ch_s}</div>'
            # ---- tiles: the latest 59B v2 point, against the 461B at that step, and the step of 59B v1 with the same value
            p2, p4, p1 = pts("v2", wl, TSQW, sec), pts("b461", wl, TSQW, sec), pts("v1", wl, TSQW, sec)
            tiles = ""
            if p2:
                s, v = p2[-1]
                tiles += (f'<div class="tile"><div class="k">{esc(t["t_last"].format(m=f"overall_tsqw · {wl} · {sname}"))}</div><div class="v">{v:.4f}</div>'
                          f'<div class="s">{esc(t["t_last_s"].format(step=f"{s:,}", tok=_tok(s)))}</div></div>')
                e = _at(p4, s)
                tiles += (f'<div class="tile"><div class="k">{esc(t["t_461"])}</div><div class="v">{sg(v - e[0]) if e else t["none"]}</div><div class="s">'
                          + esc((t["t_461_s" if e[1] else "t_461_ap"].format(step=f"{s:,}", v=f"{e[0]:.4f}")) if e else t["t_none_s"]) + "</div></div>")
                n = _step_of(p1, v)
                tiles += (f'<div class="tile"><div class="k">{esc(t["t_eq"])}</div><div class="v">{esc(t["t_eq_v"].format(n=f"{round(n, -2):,.0f}")) if n else t["none"]}</div><div class="s">'
                          + esc(t["t_eq_s"].format(step=f"{s:,}", n=f"{round(n, -2):,.0f}", r=f"{n / s:.1f}") if n else t["t_none_s"]) + "</div></div>")
            # ---- comparison at equal steps
            crow = ""
            for s, v in reversed(p2):
                c4, v4 = cmp_cell(_at(p4, s))
                c1, v1 = cmp_cell(_at(p1, s))
                n = _step_of(p1, v)
                crow += (f'<tr><td class="l">{esc(t["step"].format(s=f"{s:,}"))}</td><td class="l nt-d">{_tok(s)}</td><td>{v:.4f}</td>{c4}'
                         + (f'<td class="b-d">{sg(v - v4)}</td>' if v4 is not None else "<td>-</td>") + c1
                         + (f'<td class="b-d">{sg(v - v1)}</td>' if v1 is not None else "<td>-</td>")
                         + (f'<td class="ap">≈{round(n, -2):,.0f}</td>' if n else "<td>-</td>") + "</tr>")
            chead = "".join(f'<th class="l">{esc(x)}</th>' if j < 2 else f"<th>{esc(x)}</th>" for j, x in enumerate(t["cmp_head"]))
            cmp_tab = f'<div style="overflow-x:auto"><table class="b-tab" style="display:table;width:100%"><thead><tr>{chead}</tr></thead><tbody>{crow}</tbody></table></div>'
            # ---- every checkpoint, all collections
            dhead = f'<th class="l">{esc(t["ckpt"])}</th><th class="l">{esc(t["tok"])}</th>' + "".join(f"<th>{esc(n)}</th>" for _, n in TABLE_COLS)
            drow = ""
            for rk, _, _, c, dashed in RUNS:
                its = [s for s in sorted(R[rk][wl], reverse=True) if rk != "v1" or s <= xmax]
                if not its:
                    continue
                drow += f'<tr class="b-cat"><td class="l" colspan="{2 + len(TABLE_COLS)}">{sw(c, dashed)}{esc(t["names"][rk])}</td></tr>'
                for s in its:
                    m = R[rk][wl][s]
                    drow += (f'<tr><td class="l" style="white-space:nowrap">{esc(t["short"][rk])} · {esc(t["step"].format(s=f"{s:,}"))}</td><td class="l nt-d">{_tok(s)}</td>'
                             + "".join(f"<td>{m[k][sec]:.4f}</td>" if isinstance(m.get(k), dict) and m[k].get(sec) is not None else "<td>-</td>" for k, _ in TABLE_COLS) + "</tr>")
            dat_tab = f'<div style="overflow-x:auto"><table class="b-tab" style="display:table;width:100%"><thead><tr>{dhead}</tr></thead><tbody>{drow}</tbody></table></div>'
            bd_w += (f'<div data-ref="{sec}"{hid(si == 0)}>'
                     f'<h2>{esc(t["h_cmp"])} · {wl} · {esc(sname)}</h2><p class="note">{esc(t["cmp_note"])}</p><div class="card">{cmp_tab}</div>'
                     f'<h2>{esc(t["h_table"])} · {wl} · {esc(sname)}</h2><p class="note">{esc(t["table_note"])}</p><div class="card">{dat_tab}</div></div>')
            tiles_w += f'<div data-ref="{sec}"{hid(si == 0)}><div class="tiles">{tiles}</div></div>'
        charts += f'<div data-win="{wk}"{hid(wi == 0)}>{ch_w}</div>'
        body += f'<div data-win="{wk}"{hid(wi == 0)}>{bd_w}</div>'
        tiles_all += f'<div data-win="{wk}"{hid(wi == 0)}>{tiles_w}</div>'
    wtog = '<div class="rtoggle wtoggle">' + "".join(f'<button class="{"on" if i == 0 else ""}" data-w="{wk}">{wl}</button>' for i, (wk, wl, _) in enumerate(WINS)) + "</div>"
    stog = '<div class="rtoggle">' + "".join(f'<button class="{"on" if i == 0 else ""}" data-r="{sec}">{esc(n)}</button>' for i, (sec, n) in enumerate(STATS)) + "</div>"
    mtog = ('<div class="toggle" style="position:static;margin:0 0 6px;flex-wrap:wrap">'
            + "".join(f'<button data-m="{k}" class="{"on" if j == 0 else ""}">{esc(n)}</button>' for j, (k, n) in enumerate(METRICS)) + "</div>")
    out = (CSS + BCSS + f'<h2 style="margin-top:8px">{esc(t["h"])}</h2><p class="v2-lead">{esc(t["lead"])}</p>'
           f'<div data-sync="1"><div class="v2-ctl">{wtog}{stog}</div>{tiles_all}'
           f'<div class="msec"><h2>{esc(t["h_curve"])}</h2><p class="note">{esc(t["curve_note"])}</p>{mtog}<div class="card">{legend}{charts}</div></div>'
           f'{body}</div>')
    out += (f'<details class="card notes"><summary>{esc(t["notes"])}</summary><ul class="f">'
            + "".join(f"<li>{esc(t[k])}</li>" for k in ("n_method", "n_who", "n_sched", "n_interp")) + "</ul></details>")
    return out


if __name__ == "__main__":                               # a quick look: python3 reports_xx/v2_section.py > x.html
    import html
    print(v2_tab("zh", html.escape))

#!/usr/bin/env python3
"""reports_xx/lc_section.py - the archive's tab "LC Preliminary" (user 2026-11-21: "放到报告上，加一章LC Preliminary", "你可能要挂在不是prod的
哪个页面上"): boxiangw's long-context continuation (LC) of the 59B production run from step 97,330 (32K -> 256K -> 1M).

Three parts, five checkpoints compared throughout (the start point and the four round-2 finals):
  iso-doc  OUR doc-isolated evals (run_doc_eval.sh, packed): results_xx/<CHANGE>[_W32K]_it<N>.json, the start point is the production
           run's step 97,330 (results_xx/ULTRA59B_MUONH_KD_QBK3[_W32K]_it97330.json). The `train` block of an LC result is the production
           run's argv (wrong for LC) and is not used: the setup text is boxiangw's (runs/report_lc/slack_final_report.md, 11-18).
  RULER    boxiangw's RULER NIAH (mean of the 8 needle tasks) by context length   } his runs/report_lc/lc_data.json (11-18), read live;
  down     boxiangw's 22 key downstream metrics                                       } else the copy results_xx/lc/lc_data_boxiangw_20261118.json
The tab says which numbers are ours and which are his. Rebuild with: python3 reports_xx/gen_eval_html.py --only lc

    from lc_section import lc_tab
    lc_tab(lang, esc) -> pane HTML, or "" while the iso-doc results are missing
"""
import json
import os

from prod_isodoc_section import TABLE_COLS
from cosmos_eval_section import BCSS

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results_xx")
BX_DATA = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_data/users/boxiangw/cosmos_ultra_pre/runs/report_lc/lc_data.json"
BX_COPY = os.path.join(RES, "lc", "lc_data_boxiangw_20261118.json")
BASE = ("ULTRA59B_MUONH_KD_QBK3", 97330)
TSQW = "00_overall_tsqw"
WINS = [("8K", ""), ("32K", "_W32K")]
# iso-doc rows: (group, Change ID, iteration, row label key, inter-document masking, training stage key, LC tokens in B)
ROWS = [("r1", "ULTRA59B_LC", 2000, "l_r1a", True, "s_256", "67.1B"),
        ("r1", "ULTRA59B_LC_NOMASK", 2000, "l_r1b", False, "s_256", "67.1B"),
        ("r1", "ULTRA59B_LC_NOMASK_EOD", 500, "l_r1be", False, "s_eod", "83.9B"),
        ("r2", "ULTRA59B_LC_R2", 2000, "l_a256", True, "s_256", "67.1B"),
        ("r2", "ULTRA59B_LC_NOMASK_R2", 2000, "l_b256", False, "s_256", "67.1B"),
        ("r2", "ULTRA59B_LC1M_MASK_R2", 1000, "l_a1m", True, "s_1m", "100.7B"),
        ("r2", "ULTRA59B_LC1M_R2", 1000, "l_b1m", False, "s_1m", "100.7B")]
# the five checkpoints of the comparisons: (key, label key, colour, dashed, iso-doc (Change ID, it), RULER series, boxiangw's stage / arm)
# colours: stage = hue (256K --s1 blue, 1M --s2 orange; validate_palette.js passes both modes: CVD dE 24.7 light / 26.8 dark), arm = line
# style (A solid, B dashed, hollow markers), the start point the report's neutral reference grey
CK = [("base", "k_base", "--muted", False, BASE, "base", None),
      ("a256", "k_a256", "--s1", False, ("ULTRA59B_LC_R2", 2000), "s1_A", ("262k", "A")),
      ("b256", "k_b256", "--s1", True, ("ULTRA59B_LC_NOMASK_R2", 2000), "s1_B", ("262k", "B")),
      ("a1m", "k_a1m", "--s2", False, ("ULTRA59B_LC1M_MASK_R2", 1000), "final_A", ("1M", "A")),
      ("b1m", "k_b1m", "--s2", True, ("ULTRA59B_LC1M_R2", 1000), "final_B", ("1M", "B"))]
# boxiangw's per-metric record: which comparison holds which checkpoint's score ("a" = base -> 1M A, "b" = base -> 1M B, "a_s1" = base ->
# 256K A, "b_own" = 256K B -> 1M B)
DOWN_AT = {"base": ("a", "a"), "a256": ("a_s1", "b"), "b256": ("b_own", "a"), "a1m": ("a", "b"), "b1m": ("b", "b")}
CSS = ('<style>section[data-pane="lc"] .nt-d{color:var(--text-secondary);font-size:12px}'
       'section[data-pane="lc"] td .dl{display:block;font-size:11px;color:var(--muted);font-weight:400}'
       'section[data-pane="lc"] .lc-sw{display:inline-block;width:16px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}'
       'section[data-pane="lc"] .lc-lead{font-size:14px;margin:4px 0 12px;max-width:980px}</style>')

TX = {"zh": {
    "tab": "LC Preliminary",
    "h": "LC Preliminary：59B 长上下文续训（32K → 256K → 1M）",
    "lead": "Boxiang 在 59B 生产 run 第 97,330 步（训练长度 32K）之上做的长上下文续训：先在 256K 长度训练 2,000 步（67.1B token），再在 1M 长度训练 1,000 步（33.6B token），共 100.7B token。只用交叉熵（不用 KD），常数 LR 7.9e-5，每步 2^25 token，数据一半是 phase-2 数据、一半是 Nemotron 长上下文数据。A 组做文档间屏蔽（Boxiang 发布的版本），B 组不屏蔽（对照）。这是初步结果：iso-doc 是我们的评测，RULER 和下游取自 Boxiang 11-18 的报告，没有在我们的流程里复测。",
    "h_concl": "结论",
    "c_long": "长上下文：1M final（A）的 RULER NIAH 在 512K 是 {a512}，1M 是 {a1m}，4K–32K 和起点持平；256K final 超过自己的训练长度就掉下来（A：512K {s512}，1M {s1m}）。起点 97,330 在 128K 只剩 {b128}。",
    "c_short": "短文本 loss：第二轮 4 个 final 的 iso-doc overall_tsqw 比起点高 {lo} 到 {hi}，8K 和 32K 的变化几乎一样；1M final 比 256K final 再高一点。",
    "c_down": "下游：22 项平均从 {b} 升到 {a256}（256K A）和 {a1m}（1M A），升得最多的是数学，其次是综合知识和代码；1M 阶段 MATH-500 从 {m256} 降到 {m1m}（Boxiang：长篇分步解答变少了）。训练数据一半是 phase-2 数据，提升的来源没有拆开。",
    "c_mask": "文档间屏蔽：不屏蔽（B）在 iso-doc 上 {worse} 个集合 × 窗口都比 A 差（8K overall_tsqw 256K 差 {d256}，1M 差 {d1m}）；下游 22 项平均比 A 低 {dd256}（256K）和 {dd1m}（1M），LiveCodeBench 低 {lc256} 和 {lc1m}；256K 的 B 超过 256K 基本失效（512K {b512}，1M {b1m}）。B 只在 1M final 的 1M 长度上略高（{bb1m} 对 {ab1m}）。Boxiang 发布的是 A。",
    "h_ruler": "RULER NIAH 随上下文长度（Boxiang 的评测）",
    "ruler_note": "纵轴 = 8 个 needle 任务的平均分，横轴按长度的对数等距。蓝 = 256K 阶段结束，橙 = 1M 阶段结束，灰 = 起点；实线 = A（文档间屏蔽），虚线 = B（不屏蔽）。起点在 512K 和 1M 没测。鼠标移到某个长度上看各条线的数值。",
    "ylab": "NIAH 平均分", "xlab": "上下文长度", "ctx": "上下文",
    "tl_32": "起点训练长度 32K", "tl_256": "256K 阶段", "tl_1m": "1M 阶段", "nm": "未测",
    "ruler_head": "检查点",
    "h_iso": "iso-doc val loss（我们的评测）",
    "iso_note": "每篇验证文档单独打分，和 59B val loss 页同一套代码、同一批文档；8K / 32K 是评测窗口，不是训练长度。只看文档内部的 loss，测不到长上下文能力。Δ = 减去起点 97,330，正数 = 比起点差。",
    "iso_head": ["检查点", "文档间屏蔽", "LC 训练", "LC token", "8K overall_tsqw", "Δ", "32K overall_tsqw", "Δ"],
    "g_base": "起点", "g_r1": "第一轮（checkpoint 已被删除）", "g_r2": "第二轮（Boxiang 发布的一轮：从头训练 EOD 标签）",
    "yes": "有", "no": "无",
    "s_256": "256K × 2,000 步", "s_eod": "256K × 2,000 步 + 500 步（EOD 标签）", "s_1m": "256K × 2,000 步 + 1M × 1,000 步",
    "l_base": "59B · 第 97,330 步", "l_r1a": "A · 256K · 第 2,000 步", "l_r1b": "B · 256K · 第 2,000 步", "l_r1be": "B + EOD 标签 · 第 500 步",
    "l_a256": "A · 256K final", "l_b256": "B · 256K final", "l_a1m": "A · 1M final", "l_b1m": "B · 1M final",
    "h_full": "各集合明细，{w} 窗口（val loss，小字 = 减去起点）",
    "k_base": "起点 97,330", "k_a256": "A · 256K final", "k_b256": "B · 256K final", "k_a1m": "A · 1M final", "k_b1m": "B · 1M final",
    "h_down": "下游 22 项关键指标（Boxiang 的评测）",
    "down_note": "Boxiang 的下游评测（和他 32K 报告同一套 harness），他选的 22 个关键指标，和 59B downstream 页的指标集不同。LC 列下面的小字 = 减去起点；分类行 = 该类各指标差值的平均。",
    "avg": "22 项平均", "metric": "指标",
    "notes": "说明",
    "n_runs": "运行目录（Boxiang）：第二轮 ultra59b_muonh_kd_qbk3_lc_r2（A，256K）、..._lc_nomask_r2（B，256K）、..._lc1m_mask_r2（A，1M）、..._lc1m_r2（B，1M）；1M 阶段接着同一组的 256K final 训练。A 组每个样本最多屏蔽 768 段文档。",
    "n_r1": "第一轮（..._lc、..._lc_nomask，以及 B 组加 EOD 标签再训 500 步的 ..._lc_nomask_eod）的 checkpoint 已被 Boxiang 删除；A 组加 EOD 标签那一点的测试作业遇到节点 Lustre 故障失败，checkpoint 已删，没法补测。第二轮从一开始就训练 EOD 标签，是发布的那一轮。",
    "n_match": "和 Boxiang 自己的 loss 评测对照（8K，减去起点；括号里是他的数）：{pairs}。",
    "n_eod": "Boxiang 提醒：LC 之后模型结束一篇完整文档的倾向变弱（24 篇测试文档里 8 篇会结束，起点是 15 篇），生成时要显式设置停止条件。",
    "n_src": "RULER 和下游的数据：Boxiang 的 runs/report_lc/lc_data.json（11-18 生成）；页面读他的文件，读不到时用 results_xx/lc 里的副本。",
    "pair": "{k} v3small {v3}（{bv3}）、val_v2 {v2}（{bv2}）",
}, "en": {
    "tab": "LC Preliminary",
    "h": "LC Preliminary: long-context continuation of the 59B run (32K → 256K → 1M)",
    "lead": "Boxiang's long-context continuation on top of step 97,330 of the 59B production run (trained at 32K): 2,000 steps at 256K (67.1B tokens), then 1,000 steps at 1M (33.6B tokens), 100.7B tokens in all. Cross-entropy only (no KD), constant LR 7.9e-5, 2^25 tokens per step, half phase-2 data and half Nemotron long-context data. Arm A masks attention between documents (the version Boxiang released); arm B does not (ablation). Preliminary: the iso-doc numbers are our evals; RULER and downstream come from Boxiang's report of 11-18 and were not re-run in our pipeline.",
    "h_concl": "Findings",
    "c_long": "Long context: the 1M final (A) scores {a512} on RULER NIAH at 512K and {a1m} at 1M and holds the start point's level at 4K–32K; the 256K final falls off beyond its own training length (A: {s512} at 512K, {s1m} at 1M). The start point 97,330 is down to {b128} at 128K.",
    "c_short": "Short-text loss: the four round-2 finals are {lo} to {hi} above the start point on iso-doc overall_tsqw, with nearly the same change at 8K and 32K; the 1M finals a little more than the 256K finals.",
    "c_down": "Downstream: the 22-metric average goes from {b} to {a256} (256K A) and {a1m} (1M A), most of all in math, then general knowledge and code; in the 1M stage MATH-500 falls from {m256} to {m1m} (Boxiang: fewer long worked solutions). Half of the training data is phase-2 data; where the gain comes from was not separated.",
    "c_mask": "Document masking: without it (B), {worse} collection × window cells of iso-doc are worse than A (8K overall_tsqw: {d256} at 256K, {d1m} at 1M); the 22-metric average is {dd256} (256K) and {dd1m} (1M) below A, LiveCodeBench {lc256} and {lc1m} below; the 256K B breaks down beyond 256K ({b512} at 512K, {b1m} at 1M). B is ahead only at 1M length for the 1M final ({bb1m} vs {ab1m}). Boxiang released A.",
    "h_ruler": "RULER NIAH by context length (Boxiang's eval)",
    "ruler_note": "y = mean of the 8 needle tasks; x = context length on a log scale. Blue = end of the 256K stage, orange = end of the 1M stage, grey = start point; solid = A (document masking), dashed = B (no masking). The start point was not measured at 512K and 1M. Hover a length for every line's value.",
    "ylab": "NIAH mean score", "xlab": "context length", "ctx": "context",
    "tl_32": "start point trained at 32K", "tl_256": "256K stage", "tl_1m": "1M stage", "nm": "not measured",
    "ruler_head": "checkpoint",
    "h_iso": "iso-doc val loss (our eval)",
    "iso_note": "Every validation document scored on its own, the code and documents of the 59B val loss tab; 8K / 32K are eval windows, not training lengths. Loss inside a document only: it cannot see long-context ability. Δ = minus the start point 97,330, positive = worse than the start point.",
    "iso_head": ["checkpoint", "doc masking", "LC training", "LC tokens", "8K overall_tsqw", "Δ", "32K overall_tsqw", "Δ"],
    "g_base": "start point", "g_r1": "round 1 (checkpoints deleted)", "g_r2": "round 2 (released by Boxiang; trains the EOD label from the start)",
    "yes": "yes", "no": "no",
    "s_256": "256K × 2,000 steps", "s_eod": "256K × 2,000 steps + 500 steps (EOD label)", "s_1m": "256K × 2,000 steps + 1M × 1,000 steps",
    "l_base": "59B · step 97,330", "l_r1a": "A · 256K · step 2,000", "l_r1b": "B · 256K · step 2,000", "l_r1be": "B + EOD label · step 500",
    "l_a256": "A · 256K final", "l_b256": "B · 256K final", "l_a1m": "A · 1M final", "l_b1m": "B · 1M final",
    "h_full": "Per collection, {w} window (val loss; small = minus the start point)",
    "k_base": "start 97,330", "k_a256": "A · 256K final", "k_b256": "B · 256K final", "k_a1m": "A · 1M final", "k_b1m": "B · 1M final",
    "h_down": "Downstream, 22 key metrics (Boxiang's eval)",
    "down_note": "Boxiang's downstream evals (the harness of his 32K report), his 22 key metrics; not the metric set of the 59B downstream tab. Small numbers under the LC columns = minus the start point; category rows = the mean of that category's differences.",
    "avg": "Average of 22", "metric": "metric",
    "notes": "Notes",
    "n_runs": "Run directories (Boxiang's): round 2 ultra59b_muonh_kd_qbk3_lc_r2 (A, 256K), ..._lc_nomask_r2 (B, 256K), ..._lc1m_mask_r2 (A, 1M), ..._lc1m_r2 (B, 1M); the 1M stage continues from the same arm's 256K final. Arm A masks up to 768 documents per sample.",
    "n_r1": "Boxiang deleted the round-1 checkpoints (..._lc, ..._lc_nomask, and ..._lc_nomask_eod, 500 more steps of B with the EOD label); the test of the A + EOD-label point failed on a node Lustre fault and cannot be redone. Round 2 trains the EOD label from the start and is the released round.",
    "n_match": "Against Boxiang's own loss evals (8K, minus the start point; his numbers in brackets): {pairs}.",
    "n_eod": "Boxiang's caveat: after LC the model ends a finished document less readily (8 of 24 test documents, 15 at the start point); set an explicit stop when generating.",
    "n_src": "RULER and downstream data: Boxiang's runs/report_lc/lc_data.json (generated 11-18); the page reads his file, or the copy in results_xx/lc when it cannot.",
    "pair": "{k} v3small {v3} ({bv3}), val_v2 {v2} ({bv2})",
}}


def _iso(change, it, suf):
    p = os.path.join(RES, f"{change}{suf}_it{it}.json")
    if not os.path.exists(p):
        return None
    return {k: v.get("loss") for k, v in json.load(open(p))["metrics"].items() if isinstance(v, dict)}


def _bx():
    for p in (BX_DATA, BX_COPY):
        try:
            return json.load(open(p))
        except (OSError, ValueError):
            continue
    return None


def _len_lab(n):
    return f"{n // 1048576}M" if n >= 1048576 else f"{n // 1024}K"


def _ruler_chart(esc, t, lens, series, w=872, h=330):
    """series = [(name, colour var, dashed, {length: score or None})]; x = log2 length, equally spaced; one hover band per length."""
    ml, mr, mt, mb = 50, 22, 28, 46
    n = len(lens)
    X = lambda i: ml + i * (w - ml - mr) / (n - 1)
    Y = lambda v: mt + (100 - v) / 100 * (h - mt - mb)
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{esc(t["h_ruler"])}">']
    for yv in range(0, 101, 20):
        o.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(yv):.1f}" y2="{Y(yv):.1f}" stroke="var(--grid)" stroke-width="1"/>'
                 f'<text x="{ml - 6}" y="{Y(yv) + 4:.1f}" text-anchor="end">{yv}</text>')
    for i, L in enumerate(lens):
        o.append(f'<text x="{X(i):.1f}" y="{h - mb + 16}" text-anchor="middle">{_len_lab(L)}</text>')
    o.append(f'<line x1="{ml}" x2="{w - mr}" y1="{h - mb}" y2="{h - mb}" stroke="var(--axis)"/>')
    o.append(f'<text x="{(ml + w - mr) / 2:.0f}" y="{h - 6}" text-anchor="middle">{esc(t["xlab"])}</text>')
    o.append(f'<text x="12" y="{(h - mb + mt) / 2:.0f}" transform="rotate(-90 12 {(h - mb + mt) / 2:.0f})" text-anchor="middle">{esc(t["ylab"])}</text>')
    for L, key, anchor in ((32768, "tl_32", "middle"), (262144, "tl_256", "middle"), (1048576, "tl_1m", "end")):
        if L in lens:
            x = X(lens.index(L))
            o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{mt - 4}" y2="{h - mb}" stroke="var(--muted)" stroke-dasharray="2 3"/>'
                     f'<text x="{x + (4 if anchor == "end" else 0):.1f}" y="{mt - 10}" text-anchor="{anchor}" style="fill:var(--muted);font-size:10.5px">{esc(t[key])}</text>')
    # B (dashed) under A, the start point under both
    for name, c, dashed, vals in sorted(series, key=lambda s: (s[1] != "--muted", not s[2])):
        pts = [(X(i), Y(vals[L])) for i, L in enumerate(lens) if vals.get(L) is not None]
        if not pts:
            continue
        d = " ".join(f"{'M' if j == 0 else 'L'}{x:.1f},{y:.1f}" for j, (x, y) in enumerate(pts))
        o.append(f'<path d="{d}" fill="none" stroke="var({c})" stroke-width="2" stroke-linejoin="round"{" stroke-dasharray=" + chr(34) + "6 4" + chr(34) if dashed else ""}/>')
        for x, y in pts:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="var({"--surface-1" if dashed else c})" stroke="var({c if dashed else "--surface-1"})" stroke-width="2"/>')
    for i, L in enumerate(lens):
        a = X(i) - (X(i) - X(i - 1)) / 2 if i else ml
        b = X(i) + (X(i + 1) - X(i)) / 2 if i + 1 < n else w - mr
        tip = f"<b>{esc(t['ctx'])} {_len_lab(L)}</b>" + "".join(
            f'<br><span style="color:var({c})">●</span> {esc(name)}: ' + (f"{vals[L]:.1f}" if vals.get(L) is not None else esc(t["nm"]))
            for name, c, _, vals in series)
        o.append(f'<rect class="hit" x="{a:.1f}" y="{mt}" width="{b - a:.1f}" height="{h - mt - mb}" data-tip="{esc(tip)}"/>')
    o.append("</svg>")
    return "".join(o)


def lc_tab(lang, esc):
    t = TX[lang]
    iso = {}
    for ch, it in [BASE] + [(r[1], r[2]) for r in ROWS]:
        for wl, suf in WINS:
            iso[(ch, wl)] = _iso(ch, it, suf)
    if not iso[(BASE[0], "8K")]:
        return ""
    base = {wl: iso[(BASE[0], wl)] for wl, _ in WINS}
    sgn = lambda v: f"{v:+.4f}"
    dcell = lambda v, q: f"<td>{sgn(v - q)}</td>" if v is not None and q is not None else "<td>-</td>"
    vcell = lambda v: f"<td>{v:.4f}</td>" if v is not None else "<td>-</td>"
    sw = lambda c, dashed: (f'<i class="lc-sw" style="background:'
                            + (f"repeating-linear-gradient(90deg,var({c}) 0 4px,transparent 4px 7px)" if dashed else f"var({c})") + '"></i>')
    # ---- iso-doc: the compact table (overall_tsqw at both windows) and the per-collection tables (folded)
    head = "".join(f'<th class="l">{esc(x)}</th>' if j < 4 else f"<th>{esc(x)}</th>" for j, x in enumerate(t["iso_head"]))
    rows, grp = "", None
    allrows = [("base", BASE[0], BASE[1], "l_base", None, None, None)] + ROWS
    for g, ch, it, lab, mask, stage, tok in allrows:
        if g != grp:
            rows += f'<tr class="b-cat"><td class="l" colspan="{len(t["iso_head"])}">{esc(t["g_" + g])}</td></tr>'
            grp = g
        cells = ""
        for wl, _ in WINS:
            r = iso[(ch, wl)] or {}
            v, q = r.get(TSQW), base[wl].get(TSQW) if base[wl] else None
            cells += vcell(v) + (dcell(v, q) if g != "base" else "<td></td>")
        rows += (f'<tr><td class="l" style="white-space:nowrap">{esc(t[lab])}</td>'
                 f'<td class="l nt-d">{esc("" if mask is None else t["yes" if mask else "no"])}</td>'
                 f'<td class="l nt-d">{esc(t[stage]) if stage else ""}</td><td class="l nt-d">{tok or ""}</td>{cells}</tr>')
    iso_html = (f'<div class="card"><div style="overflow-x:auto"><table class="b-tab" style="display:table;width:100%">'
                f'<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div></div>')
    for wl, _ in WINS:
        fh = f'<th class="l">{esc(t["ruler_head"])}</th>' + "".join(f"<th>{esc(n)}</th>" for _, n in TABLE_COLS)
        fr, grp = "", None
        for g, ch, it, lab, *_ in allrows:
            if g != grp:
                fr += f'<tr class="b-cat"><td class="l" colspan="{1 + len(TABLE_COLS)}">{esc(t["g_" + g])}</td></tr>'
                grp = g
            r = iso[(ch, wl)] or {}
            cs = ""
            for k, _ in TABLE_COLS:
                v, q = r.get(k), (base[wl] or {}).get(k)
                cs += ("<td>-</td>" if v is None else
                       f"<td>{v:.4f}" + (f'<span class="dl">{sgn(v - q)}</span>' if g != "base" and q is not None else "") + "</td>")
            fr += f'<tr><td class="l" style="white-space:nowrap">{esc(t[lab])}</td>{cs}</tr>'
        iso_html += (f'<details class="fold"><summary><h2 style="font-size:15px">{esc(t["h_full"].format(w=wl))}</h2></summary>'
                     f'<div class="card"><div style="overflow-x:auto"><table class="b-tab" style="display:table;width:100%">'
                     f'<thead><tr>{fh}</tr></thead><tbody>{fr}</tbody></table></div></div></details>')
    # B vs A: collection x window cells where B is worse, per stage
    worse = tot = 0
    for (ka, kb) in (("ULTRA59B_LC_R2", "ULTRA59B_LC_NOMASK_R2"), ("ULTRA59B_LC1M_MASK_R2", "ULTRA59B_LC1M_R2")):
        for wl, _ in WINS:
            ra, rb = iso[(ka, wl)] or {}, iso[(kb, wl)] or {}
            for k, _ in TABLE_COLS:
                if ra.get(k) is not None and rb.get(k) is not None:
                    tot += 1
                    worse += rb[k] > ra[k]
    tsq = lambda ch, wl: (iso[(ch, wl)] or {}).get(TSQW)
    r2d = [tsq(c, wl) - base[wl][TSQW] for c in ("ULTRA59B_LC_R2", "ULTRA59B_LC_NOMASK_R2", "ULTRA59B_LC1M_MASK_R2", "ULTRA59B_LC1M_R2")
           for wl, _ in WINS if tsq(c, wl) is not None and base[wl]]
    bx = _bx()
    out = CSS + BCSS + f'<h2 style="margin-top:8px">{esc(t["h"])}</h2><p class="lc-lead">{esc(t["lead"])}</p>'
    concl, ruler_html, down_html, match = [], "", "", ""
    if r2d:
        concl.append(t["c_short"].format(lo=sgn(min(r2d)), hi=sgn(max(r2d))))
    if bx:
        # ---- RULER
        rl = bx["ruler"]
        lens = [int(x) for x in rl["lengths"]]
        nia = {k: {L: (rl["series"].get(s, {}).get(str(L)) or {}).get("niah") for L in lens} for k, _, _, _, _, s, _ in CK}
        series = [(t[lk], c, dashed, nia[k]) for k, lk, c, dashed, _, _, _ in CK]
        legend = '<div class="legend" style="flex-wrap:wrap">' + "".join(
            f'<span><i style="background:{"repeating-linear-gradient(90deg,var(" + c + ") 0 4px,transparent 4px 7px)" if dashed else "var(" + c + ")"}"></i>{esc(n)}</span>'
            for n, c, dashed, _ in series) + "</div>"
        rh = f'<th class="l">{esc(t["ruler_head"])}</th>' + "".join(f"<th>{_len_lab(L)}</th>" for L in lens)
        rr = "".join(f'<tr><td class="l" style="white-space:nowrap">{sw(c, dashed)}{esc(n)}</td>'
                     + "".join(f"<td>{v[L]:.1f}</td>" if v.get(L) is not None else "<td>-</td>" for L in lens) + "</tr>"
                     for n, c, dashed, v in series)
        ruler_html = (f'<h2>{esc(t["h_ruler"])}</h2><p class="note">{esc(t["ruler_note"])}</p><div class="card">{legend}'
                      f'<div style="max-width:960px;margin:0 auto">{_ruler_chart(esc, t, lens, series)}</div>'
                      f'<div style="overflow-x:auto;margin-top:8px"><table class="b-tab" style="display:table;width:100%"><thead><tr>{rh}</tr></thead>'
                      f'<tbody>{rr}</tbody></table></div></div>')
        g = lambda k, L: nia[k].get(L)
        f1 = lambda v: "-" if v is None else f"{v:.1f}"
        concl.insert(0, t["c_long"].format(a512=f1(g("a1m", 524288)), a1m=f1(g("a1m", 1048576)), s512=f1(g("a256", 524288)),
                                           s1m=f1(g("a256", 1048576)), b128=f1(g("base", 131072))))
        # ---- downstream
        ms = bx["down"]["metrics"]
        val = lambda m, k: (m.get(DOWN_AT[k][0]) or {}).get(DOWN_AT[k][1])
        keys = [k for k, *_ in CK]
        avg = {k: (sum(val(m, k) for m in ms) / len(ms)) if all(val(m, k) is not None for m in ms) else None for k in keys}
        dh = f'<th class="l">{esc(t["metric"])}</th>' + "".join(f'<th style="white-space:nowrap">{sw(c, dashed)}{esc(t[lk])}</th>' for _, lk, c, dashed, *_ in CK)

        def drow(lab, vs, nd, cls=""):
            cs = ""
            for k in keys:
                v, q = vs.get(k), vs.get("base")
                if v is None:
                    cs += "<td>-</td>"
                elif k == "base":
                    cs += f"<td>{v:.{nd}f}</td>"
                else:
                    cs += f"<td>{v:.{nd}f}" + (f'<span class="dl">{v - q:+.{nd + 1 if nd == 1 and cls == "avg" else nd}f}</span>' if q is not None else "") + "</td>"
            return f'<tr{" style=" + chr(34) + "font-weight:600" + chr(34) if cls else ""}><td class="l">{esc(lab)}</td>{cs}</tr>'
        drows = drow(t["avg"], avg, 1, "avg")
        cat_key = "cat_zh" if lang == "zh" else "cat_en"
        lab_key = "label_zh" if lang == "zh" else "label_en"
        for cat in dict.fromkeys(m[cat_key] for m in ms):
            cm = [m for m in ms if m[cat_key] == cat]
            cd = ""
            for k in keys:
                if k == "base":
                    cd += "<td></td>"
                    continue
                ds = [val(m, k) - val(m, "base") for m in cm if val(m, k) is not None and val(m, "base") is not None]
                cd += f"<td>{sum(ds) / len(ds):+.2f}</td>" if ds else "<td>-</td>"
            drows += f'<tr class="b-cat"><td class="l">{esc(cat)} · {len(cm)}</td>{cd}</tr>'
            for m in cm:
                drows += drow(m[lab_key], {k: val(m, k) for k in keys}, 1)
        down_html = (f'<h2>{esc(t["h_down"])}</h2><p class="note">{esc(t["down_note"])}</p><div class="card"><div style="overflow-x:auto">'
                     f'<table class="b-tab" style="display:table;width:100%"><thead><tr>{dh}</tr></thead><tbody>{drows}</tbody></table></div></div>')
        by = {m["alias"]: m for m in ms}
        mv = lambda a, k: val(by[a], k) if a in by else None
        f2 = lambda v: "-" if v is None else f"{v:.1f}"
        dd = lambda a, b: "-" if a is None or b is None else f"{a - b:.1f}"
        concl.append(t["c_down"].format(b=f2(avg["base"]), a256=f2(avg["a256"]), a1m=f2(avg["a1m"]),
                                        m256=f2(mv("math_500_sampled", "a256")), m1m=f2(mv("math_500_sampled", "a1m"))))
        concl.append(t["c_mask"].format(
            worse=f"{worse} / {tot}",
            d256=sgn(tsq("ULTRA59B_LC_NOMASK_R2", "8K") - tsq("ULTRA59B_LC_R2", "8K")),
            d1m=sgn(tsq("ULTRA59B_LC1M_R2", "8K") - tsq("ULTRA59B_LC1M_MASK_R2", "8K")),
            dd256=dd(avg["a256"], avg["b256"]), dd1m=dd(avg["a1m"], avg["b1m"]),
            lc256=dd(mv("lcb_codegen", "a256"), mv("lcb_codegen", "b256")), lc1m=dd(mv("lcb_codegen", "a1m"), mv("lcb_codegen", "b1m")),
            b512=f1(g("b256", 524288)), b1m=f1(g("b256", 1048576)), bb1m=f1(g("b1m", 1048576)), ab1m=f1(g("a1m", 1048576))))
        # ---- our 8K deltas against boxiangw's own loss evals (pooled val_v2 / v3small) at the four finals
        stop = {(s["stage"], s["arm"], s["step"]): s for s in bx.get("stop", [])}
        pairs = []
        for k, lk, _, _, (ch, it), _, st in CK:
            s = stop.get((st[0], st[1], it)) if st else None
            r = iso[(ch, "8K")]
            if s and r and base["8K"]:
                pairs.append(t["pair"].format(k=t[lk], v3=sgn(r["04_v3small_tw"] - base["8K"]["04_v3small_tw"]), bv3=sgn(s["v3small"]),
                                              v2=sgn(r["01_val_v2_overall_tw"] - base["8K"]["01_val_v2_overall_tw"]), bv2=sgn(s["val_v2"])))
        if pairs:
            match = t["n_match"].format(pairs=("；" if lang == "zh" else "; ").join(pairs))
    out += f'<h2>{esc(t["h_concl"])}</h2><div class="card"><ul class="f">' + "".join(f"<li>{esc(c)}</li>" for c in concl) + "</ul></div>"
    out += ruler_html
    out += f'<h2>{esc(t["h_iso"])}</h2><p class="note">{esc(t["iso_note"])}</p>' + iso_html
    out += down_html
    notes = [t["n_runs"], t["n_r1"]] + ([match] if match else []) + [t["n_eod"], t["n_src"]]
    out += (f'<details class="card notes"><summary>{esc(t["notes"])}</summary><ul class="f">'
            + "".join(f"<li>{esc(n)}</li>" for n in notes) + "</ul></details>")
    return out


if __name__ == "__main__":                               # a quick look: python3 reports_xx/lc_section.py > /tmp/x.html
    import html
    print(lc_tab("zh", html.escape))

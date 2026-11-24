#!/usr/bin/env python3
"""reports_xx/prod_downstream_charts.py - the "downstream 测试" sub-tab of prod_progress.html (gen_prod_progress.py), modelled on the
"各任务随训练步数的变化" block of the eval report's 59B downstream tab (cosmos_eval_section.ce_steps; user 11-23: "downstream的分数表格能否仿造
qwen3_scaling_ladder_eval.html", "就是 4 个 chart 一排").

    downstream_tab(key, short, cks, lang, total) -> HTML of the sub-tab, or "" when no checkpoint of the run has a downstream result
        key   = the run's tab key ("461b" / "59b"), short = its short name ("461B"), cks = [(step string, checkpoint dict)] of the export
        (tmp/prod461_watch/evals_export.json, runs.<run>.checkpoints), lang = "zh" / "en", total = the run's total steps

Layout, as in the report: one button per task category (PROD_TABS: 6 categories, 36 tasks in the report's order, plus the export's
tasks outside those 36 - GAOKAO-Bench, see EXTRA_TASKS), under it a grid of
small charts 4 per row (the headline score of one task against the training step, one point per evaluated checkpoint, newer points
darker; the ticked baselines as dashed lines; the title carries the latest score, no delta), then "实验列表" (tick boxes: which baselines the charts draw), then the numbers (task x checkpoint, plus the Base column).

Everything read-only. Run scores come from the export (in %, its stderr for the headline metric); a task with validity "invalid" or
>= 20 % empty answers has no score ("-"). Baselines come from the report's own results (cosmos_eval_section._load(): results_xx/
cosmos_eval), with the report's list, names, colours and default tick (gen_eval_html.DOWN_BASE / DOWN_BASE_ON, PROD_FAM), plus our
59B derisk = the last checkpoint of the first 59B run (step 97,330), ticked by default. A baseline task with >= 20 % empty answers has
no score, as in the report. The charts are drawn by the page (the inline script below), so they follow the tick boxes; the selections
(category, ticks) are shared by both runs and kept in sessionStorage.
"""
import html
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "QWEN3_30B_A3B_BASE"                       # the gap in each chart's title is against this one (as in the report)
D59_RUN = "ULTRA59B_MUONH_KD_QBK3"                # the first 59B run: its checkpoints are <D59_RUN>_iter<step> in the report's results
D59 = ("ULTRA59B_MUONH_KD_QBK3_iter0097330", {"zh": "59B derisk（step 97,330）", "en": "59B derisk (step 97,330)"}, "--c3", "58.8B-A3.8B")
TEACHER = ("MIMO_V25_PRO_BASE", {"zh": "MiMo-V2.5-Pro-Base（KD teacher）", "en": "MiMo-V2.5-Pro-Base (KD teacher)"})
TTL = 1800                                        # the baselines' results rarely change: read again every 30 min
# Tasks of the export outside the report's 36 (PROD_TABS): alias -> (category of PROD_TABS, title, variant). GAOKAO-Bench came first for a
# few reference models only (user 11-23: "GAOKAO 至少要放在页面上，虽然我们还没有测试过我们自己的checkpoint"), and from 11-24 the 461B checkpoints
# are evaluated on it by jobs of their own. They are ordinary tasks of the page (extra_tasks below): the chart has the checkpoints'
# points, the table their scores; a run none of whose checkpoints has a score on one gets the ticked baselines' lines only and
# "checkpoint 还没测" in the chart's title. A task of the export that is neither in PROD_TABS nor listed here is shown as well (last
# category, under its own name). 11-24 bug, do not repeat: the first version showed only tasks NO checkpoint had, so GAOKAO dropped
# off the page the moment the first checkpoint score arrived (user: "我为什么没看到gaokao bench在页面上").
EXTRA_TASKS = {"gaokao_bench_objective": ("zh", "GAOKAO-Bench", ""), "gaokao_bench_updates_objective": ("zh", "GAOKAO-Bench", "2023-24")}
EXTRA_METRIC = {"score_rate,official-extract": ("得分率", "score rate"), "score_rate,strict": ("得分率（严格抽取）", "score rate (strict extract)"),
                "answered,strict": ("作答率（严格抽取）", "answered (strict extract)"),
                "score_rate_2023,official-extract": ("2023 年得分率", "score rate 2023"), "score_rate_2024,official-extract": ("2024 年得分率", "score rate 2024")}
_CACHE = {"t": 0.0, "v": None}

T = {"zh": {"h": "各任务随训练步数的变化", "list": "实验列表", "table": "数据表", "head": ("显示", "颜色", "模型", "大小"),
            "task": "任务", "metric": "指标", "colon": "：", "comma": "，",
            "at": "step {s}（{p} %）", "untested": "checkpoint 还没测"},
      "en": {"h": "Each task over training steps", "list": "Experiment list", "table": "Data table", "head": ("Show", "Colour", "Model", "Size"),
             "task": "Task", "metric": "Metric", "colon": ": ", "comma": ", ",
             "at": "step {s} ({p} %)", "untested": "checkpoints not evaluated yet"}}


def _e(s):
    return html.escape(str(s), quote=True)


def _modules():
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import cosmos_eval_section as C
    import gen_eval_html as G
    return C, G


def baselines():
    """[{"code", "name": {"zh", "en"}, "light", "dark", "on", "size", "vals": {"alias|metric": (score %, stderr % or None)}}], cached TTL s."""
    if _CACHE["v"] is not None and time.time() - _CACHE["t"] < TTL:
        return _CACHE["v"]
    C, G = _modules()
    res, css = C._load(), G.CSS + C.PROD_FAM_CSS

    def colour(var):                              # the report's value of a colour variable: the first one is light mode, the second dark
        hexes = re.findall(r"(?<![\w-])" + re.escape(var) + r":(#[0-9a-fA-F]{3,8})", css)
        return (hexes[0], hexes[1] if len(hexes) > 1 else hexes[0]) if hexes else ("#898781", "#898781")
    entries = [(D59[0], D59[1], D59[2], True, D59[3])]
    for code, name, col in G.DOWN_BASE:
        entries.append((code, {"zh": name, "en": name}, C.PROD_FAM.get(code, col), code in G.DOWN_BASE_ON,
                        G.REF_SIZE.get(code) or G.DOWN_SIZE.get(code, "")))
    # the KD teacher is labelled as such and goes last (user 11-23: "MiMo-V2.5-Pro-Base 也要标注teacher，而且放在表格最后"), as in the val_loss list
    entries = ([e for e in entries if e[0] != TEACHER[0]]
               + [(e[0], TEACHER[1], *e[2:]) for e in entries if e[0] == TEACHER[0]])
    def scores(r):
        """{"alias|metric": (score %, stderr % or None)} of one collected result; a task with >= 20 % empty answers has no score."""
        vals = {}
        for ts in r.get("groups", {}).values():
            for t in ts:
                e = t.get("empty_frac")
                if isinstance(e, (int, float)) and e >= C.EMPTY_FLAG:
                    continue
                for m in t.get("metrics", []):
                    if isinstance(m.get("value"), (int, float)):
                        se = m.get("stderr")
                        vals[f'{m["alias"]}|{m["metric"]}'] = (m["value"] * 100, se * 100 if isinstance(se, (int, float)) else None)
        return vals
    out = []
    for code, name, col, on, size in entries:
        r = res.get(code)
        if not r:
            continue                              # no result collected yet: not listed (as in the report)
        light, dark = colour(col)
        out.append({"code": code, "name": name, "light": light, "dark": dark, "on": on, "size": size, "vals": scores(r)})
        if code == D59[0]:
            # 59B derisk along its training (user 11-23: "downstream 也加上 derisk 曲线"): every evaluated checkpoint of that run,
            # {"alias|metric": [[step, score %]]}; the page draws only the ones near the current run's progress (second tick box, off by default)
            curve = {}
            for c2, r2 in res.items():
                m2 = re.match(re.escape(D59_RUN) + r"_iter(\d+)$", c2)
                if m2:
                    for k, (v, _) in scores(r2).items():
                        curve.setdefault(k, []).append([int(m2.group(1)), round(v, 4)])
            out[-1]["curve"] = {k: sorted(v) for k, v in curve.items()}
            out[-1]["cname"] = {"zh": "59B derisk 曲线", "en": "59B derisk curve"}
    # every score of every task, in the report's order: {task: [(alias, metric)]} from the Base model's complete result (36 tasks, 66 scores)
    order = {}
    for ts in (res.get(BASE) or {}).get("groups", {}).values():
        for t in ts:
            order[t["task"]] = [(m["alias"], m["metric"]) for m in t.get("metrics", [])]
    _CACHE.update(t=time.time(), v=out, order=order)
    return out


def extra_tasks(ex):
    """The export's tasks outside the report's 36 (see EXTRA_TASKS): every task name that a reference model or a checkpoint of any run
    has and PROD_TABS does not list. [{"alias", "metrics": [metric, ...] (headline first), "vals": {baseline code: {metric: score %}}}],
    the EXTRA_TASKS ones first in that order; the same list for every run, so the tasks are in the same order in every box (the Live
    curve relies on it). A reference's record with validity "invalid" gives no score. The checkpoints' scores are not here: downstream_tab
    reads them from the checkpoint records like any other task's."""
    C, _ = _modules()
    known = {a for _, _, _, keys in C.PROD_TABS for a, _ in keys}
    out = {}

    def see(t):
        alias = t.get("task")
        if not alias or alias in known:
            return None
        e = out.setdefault(alias, {"alias": alias, "metrics": [], "vals": {}})
        pre = alias + ":"
        ms = [k[len(pre):] for k in (t.get("report_metrics") or {}) if k.startswith(pre)]
        for m in ([t["metric"]] if t.get("metric") in ms else []) + ms:
            if m not in e["metrics"]:
                e["metrics"].append(m)
        return e, pre, ms
    for r in (ex.get("references") or {}).values():
        for t in ((r.get("downstream") or {}).get("tasks") or []):
            got = see(t)
            if got and t.get("validity") != "invalid":
                e, pre, ms = got
                e["vals"][r.get("name")] = {m: t["report_metrics"][pre + m] for m in ms if isinstance(t["report_metrics"][pre + m], (int, float))}
    for r in (ex.get("runs") or {}).values():
        for c in (r.get("checkpoints") or {}).values():
            for t in ((c.get("downstream") or {}).get("tasks") or []):
                see(t)
    first = list(EXTRA_TASKS)
    return sorted((e for e in out.values() if e["metrics"]),
                  key=lambda e: (first.index(e["alias"]) if e["alias"] in first else len(first), e["alias"]))


def n_base():
    """How many scores the report's 36 tasks carry (66: some report 2 - 3 metrics)."""
    baselines()
    return sum(len(v) for v in (_CACHE.get("order") or {}).values()) or 66


def n_expected(c, base, extra):
    """How many scores one checkpoint's downstream evaluation has when complete (c = the checkpoint's dict of the export): the 66 of the
    36 tasks, plus the scores of the extra tasks this checkpoint is evaluated on - it has a record of the task, or (GAOKAO, which runs
    as a job of its own) the export lists a GAOKAO job for it. 461B from 11-24: 73; a 59B checkpoint without a GAOKAO job: 66."""
    d = c.get("downstream") or {}
    have = {t.get("task") for t in d.get("tasks") or []}
    gk = bool(c.get("gaokao") or d.get("gaokao_run"))
    return base + sum(len(e["metrics"]) for e in extra or [] if e["alias"] in have or (gk and e["alias"].startswith("gaokao")))


def _run_score(t, alias, metric):
    """(score %, stderr % or None) of one export task record, or (None, None): no score, or withdrawn."""
    if not t:
        return None, None
    C, _ = _modules()
    e = t.get("empty")
    rate = metric.split(",")[0] in C.RATES               # a rate (no answer / not attempted), not a score: never withdrawn, as in the report
    if not rate and (t.get("validity") == "invalid" or (isinstance(e, (int, float)) and e >= 100 * C.EMPTY_FLAG)):
        return None, None
    v = (t.get("report_metrics") or {}).get(f"{alias}:{metric}")
    if v is None and t.get("metric") == metric:
        v = t.get("value")
    if not isinstance(v, (int, float)):
        return None, None
    se = t.get("stderr") if t.get("metric") == metric and isinstance(t.get("stderr"), (int, float)) else None
    return float(v), se


def downstream_tab(key, short, cks, lang, total, derisk=True, live=None, extra=None):
    """live = (the other run's tab key, its row name, its model size) or None: the row "<other run> Live" under 59B derisk in the list
    (user 11-23: "在59B derisk 下面 挂多一个 461B/59B Live 只有右面的一个checkbox，default off"); ticked, the other run's own checkpoints
    inside the chart's x range are drawn in bright green. Its points are the other run's box data on the same page, nothing is copied.
    extra = extra_tasks(export): the tasks outside the report's 36 (EXTRA_TASKS)."""
    C, _ = _modules()
    tx = T[lang]
    ds = [(int(st), c["downstream"]) for st, c in cks if c.get("downstream")]
    if not ds:
        return ""
    extra = extra or []
    refs = [r for r in baselines() if derisk or r["code"] != D59[0]]      # derisk=False: the public page, without the 59B derisk reference
    order = _CACHE.get("order") or {}
    n_scores = sum(len(v) for v in order.values()) or 66      # 36 tasks carry 66 scores (some report 2 - 3 metrics); the counts are in scores
    tot = {int(st): n_expected(c, n_scores, extra) for st, c in cks}      # per checkpoint: 66, or 73 when it is evaluated on GAOKAO too
    base = next((r for r in refs if r["code"] == BASE), None)
    bname = {tn: (b[1], (vz if lang == "zh" else ve)) for b in C.BENCH for tn, vz, ve in b[4]}
    # the table shows 1 + 5 checkpoint columns: the latest 5 that have a score, and before them ONE column with a dropdown that picks any
    # earlier checkpoint (default: the earliest). Every earlier checkpoint's cells are in the page (td[data-st], hidden but the picked one).
    def n_done(d):
        return sum(len(t.get("report_metrics") or {}) for t in d.get("tasks") or [])
    scored = [(st, d) for st, d in ds if n_done(d)]
    latest, past = scored[-5:], scored[:-5]
    past0 = past[0][0] if past else None
    ncol = 2 + (1 if past else 0) + len(latest) + 1
    tasks, cats, grids, rows = [], [], [], []

    def rec_of(d, alias):
        return next((t for t in d.get("tasks") or [] if t.get("task") == alias), None)

    def emit(cells, alias, metric, title, sub, tmetrics, refv, refc, basev, note=False):
        """One task: its chart cell (the headline metric against the training step) and its table rows (every metric of the task).
        tmetrics = [(alias2, metric2, label)], the headline first; refv(r) = baseline r's headline score % or None; refc(r) = its curve
        [[step, score]] or None; basev(alias2, metric2) = the Base column's score % or None; note = say so in the title when no
        checkpoint of this run has a score."""
        pts = []
        for st, d in ds:
            v = _run_score(rec_of(d, alias), alias, metric)[0]
            if v is not None:
                pts.append([st, round(v, 4)])
        # the title carries the latest score only: no Δ anywhere on this page (user 11-23: "全程不要delta")
        head = f' <b style="margin-left:4px">{pts[-1][1]:.1f}</b>' if pts else ""
        if note and not pts:
            sub = f'{sub}{tx["comma"]}{tx["untested"]}'
        rv = [refv(r) for r in refs]
        i = len(tasks)
        tasks.append({"pts": pts, "r": [round(x, 4) if isinstance(x, (int, float)) else None for x in rv], "c": [refc(r) for r in refs]})
        cells.append(f'<div class="tk-cell"><div class="tk-t">{_e(title)} <span>{_e(sub)}</span>{head}</div><div class="dsvg" data-i="{i}"></div></div>')
        # the table lists every score of the task (user 11-23: "我们downstream不是66个分数吗？为什么36?"): the headline metric first,
        # then the task's other metrics (name cell empty)
        rec = {st: rec_of(d, alias) for st, d in scored}
        for j, (a2, m2, lab) in enumerate(tmetrics):
            def cell(st, attr=""):
                v = _run_score(rec[st], a2, m2)[0]
                return f"<td{attr}>{v:.1f}</td>" if v is not None else f"<td{attr}>-</td>"
            bv2 = basev(a2, m2)
            rows.append(f'<tr{"" if j == 0 else " class=dsub"}><td class="l">{_e(title) if j == 0 else ""}</td><td class="l">{_e(lab)}</td>'
                        + "".join(cell(st, f' data-st="{st}"' + ("" if st == past0 else " hidden")) for st, _ in past)
                        + "".join(cell(st) for st, _ in latest)
                        + (f"<td>{bv2:.1f}</td>" if isinstance(bv2, (int, float)) else "<td>-</td>") + "</tr>")

    def mlab(m):
        return EXTRA_METRIC.get(m, (m, m))[0 if lang == "zh" else 1]
    for ckey, nz, ne, keys in C.PROD_TABS:
        cats.append((ckey, nz if lang == "zh" else ne))
        cells = []
        rows.append(f'<tr class="dcat"><td class="l" colspan="{ncol}">{_e(nz if lang == "zh" else ne)}</td></tr>')
        for alias, metric in keys:
            disp, var = bname.get(alias, (alias, ""))
            emit(cells, alias, metric, disp + (f" {var}" if var else ""), C._mname(alias, metric, lang),
                 [(a2, m2, C._mname(a2, m2, lang) + ("" if a2 == alias else f" · {a2}"))
                  for a2, m2 in [(alias, metric)] + [am for am in order.get(alias, []) if am != (alias, metric)]],
                 lambda r, k=f"{alias}|{metric}": (r["vals"].get(k) or (None,))[0],
                 lambda r, k=f"{alias}|{metric}": (r.get("curve") or {}).get(k),
                 lambda a2, m2: (base["vals"].get(f"{a2}|{m2}") or (None,))[0] if base else None)
        for e in extra:
            cat, etitle, evar = EXTRA_TASKS.get(e["alias"], (C.PROD_TABS[-1][0], e["alias"], ""))
            if cat != ckey:
                continue
            emit(cells, e["alias"], e["metrics"][0], etitle + (f" {evar}" if evar else ""), mlab(e["metrics"][0]),
                 [(e["alias"], m2, mlab(m2)) for m2 in e["metrics"]],
                 lambda r, e=e: (e["vals"].get(r["code"]) or {}).get(e["metrics"][0]),
                 lambda r: None,
                 lambda a2, m2, e=e: (e["vals"].get(BASE) or {}).get(m2), note=True)
        grids.append(f'<div class="tk-grid dsgrid" data-cat="{ckey}">{"".join(cells)}</div>')
    last = max((p[0] for t in tasks for p in t["pts"]), default=max(st for st, _ in ds))
    xmax = max(10000, math.ceil(last * 1.06 / 5000) * 5000)
    data = {"short": short, "total": total, "xmax": xmax, "last": last, "at": tx["at"], "colon": tx["colon"],
            "live": ({"run": live[0], "name": live[1]} if live else None),
            "refs": [{"code": r["code"], "name": r["name"][lang], "on": r["on"], "cname": (r.get("cname") or {}).get(lang)} for r in refs], "tasks": tasks}
    css_vars = (":root{" + "".join(f"--dsr{i}:{r['light']};" for i, r in enumerate(refs)) + "}@media (prefers-color-scheme:dark){:root{"
                + "".join(f"--dsr{i}:{r['dark']};" for i, r in enumerate(refs)) + "}}")
    sq = '<i class="sq" style="background:var({})"></i>'
    # 实验列表分成左右两张表（用户 11-23："这个表格挂两列吧，就是分成左右两个表格"），和 val_loss 测试一样；.cols2 的样式在主页面的 CSS 里
    lrows = ([f'<tr><td class="l"><input type="checkbox" checked disabled></td><td class="l">{sq.format("--fg")}</td><td class="l">{_e(short)}</td><td class="l"></td></tr>']
            + [f'<tr><td class="l"><input type="checkbox" class="dcb" value="{_e(r["code"])}"{" checked" if r["on"] else ""}>'
               + (f' <input type="checkbox" class="dccb" value="{_e(r["code"])}">' if r.get("curve") else "") + '</td>'
               f'<td class="l">{sq.format(f"--dsr{i}")}</td><td class="l">{_e(r["name"][lang])}</td><td class="l">{_e(r["size"] or "-")}</td></tr>'
               for i, r in enumerate(refs)])
    if live:      # under the 59B derisk row; only the right-hand tick box (an invisible one keeps it aligned with the row above)
        at = 1 + next((i + 1 for i, r in enumerate(refs) if r["code"] == D59[0]), 0)
        lrows.insert(at, '<tr><td class="l"><input type="checkbox" disabled style="visibility:hidden"> <input type="checkbox" class="dccb" value="live"></td>'
                         f'<td class="l">{sq.format("--live")}</td><td class="l">{_e(live[1])}</td><td class="l">{_e(live[2] or "-")}</td></tr>')
    head = "".join(f'<th class="l">{x}</th>' for x in tx["head"])
    half = (len(lrows) + 1) // 2
    lst = (f'<h3>{tx["list"]}</h3><div class="card"><div class="cols2">'
           + "".join(f'<div class="scroll"><table class="full"><thead><tr>{head}</tr></thead><tbody>{"".join(part)}</tbody></table></div>'
                     for part in (lrows[:half], lrows[half:]) if part)
           + "</div></div>")
    thead = (f'<th class="l">{tx["task"]}</th><th class="l">{tx["metric"]}</th>'
             + ('<th><select class="dpast">' + "".join(f'<option value="{st}"{" selected" if st == past0 else ""}>step {st:,} · {n_done(d)}/{tot.get(st, n_scores)}</option>'
                                                       for st, d in past) + "</select></th>" if past else "")
             + "".join(f'<th>step {st:,}<br><span class="muted small">{n_done(d)}/{tot.get(st, n_scores)}</span></th>' for st, d in latest)
             + f"<th>{_e(base['name'][lang]) if base else 'Qwen3-30B-A3B-Base'}</th>")
    table = (f'<h3>{tx["table"]}</h3><div class="card"><div class="scroll"><table class="full"><thead><tr>{thead}</tr></thead>'
             f'<tbody>{"".join(rows)}</tbody></table></div></div>')
    btns = "".join(f'<button class="dsw" data-x="{k}">{_e(n)}</button>' for k, n in cats)
    return (f"<style>{CSS}{css_vars}</style>"
            f'<div class="dsbox" data-run="{key}"><h3>{tx["h"]}</h3><div class="dtog">{btns}</div>'
            f'<div class="card"><div class="tk-leg dsleg"></div>{"".join(grids)}</div>{lst}{table}'
            f'<script type="application/json" class="dsdata">{json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")}</script></div>'
            f"<script>{JS}</script>")


CSS = """
.dtog { display:flex; flex-wrap:wrap; gap:6px; margin:0 0 8px; }
.dsw { font:inherit; padding:4px 12px; border-radius:999px; border:1px solid var(--border); background:var(--surface); color:var(--fg2); cursor:pointer; }
.dsw.on { background:var(--fg); color:var(--surface); } .dsw:focus-visible { outline:2px solid var(--blue); outline-offset:1px; }
.tk-grid { display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:14px 18px; margin:10px 0 4px; }
@media (max-width:900px) { .tk-grid { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
@media (max-width:560px) { .tk-grid { grid-template-columns:1fr; } }
.tk-cell .tk-t { font-size:12.5px; font-weight:600; line-height:1.3; } .tk-cell .tk-t span { font-weight:400; color:var(--fg2); }
.tk-leg { display:flex; flex-wrap:wrap; gap:4px 18px; font-size:12.5px; color:var(--fg2); margin:0 0 2px; }
.tk-leg span { display:inline-flex; align-items:center; gap:6px; white-space:nowrap; }
.dsvg svg { display:block; } .dsvg svg text { font-variant-numeric:tabular-nums; }
tr.dcat td { font-weight:600; color:var(--fg); padding-top:12px; } tr.dsub td { color:var(--fg2); }
.dpast { font:inherit; font-size:12px; font-weight:600; padding:2px 4px; border:1px solid var(--border); border-radius:6px; background:var(--surface); color:var(--fg); }
"""

JS = r"""
(function () {
  // shared by every run's box: the category shown and the ticked baselines (kept in sessionStorage)
  var S = window.__ds;
  if (!S) {
    S = window.__ds = {cat: null, on: null, boxes: [], past: {}, con: {}};
    // con: the second tick box of a baseline that has a curve (59B derisk): draw its checkpoints near the current run's progress; off by default
    try { S.con = JSON.parse(sessionStorage.getItem('dcrefs')) || {}; } catch (e) { S.con = {}; }
    // the other run's points near the current progress = those inside the chart's own x range, which already runs a little past the
    // run's latest step (user 11-23: "我们不是有个range吗.... 就是图本身并不是exactly fit"); the range is not widened for the curve
    S.near = function (cpts, last, xmax) {
      return {pts: cpts.filter(function (p) { return p[0] <= xmax; }), xmax: xmax};
    };
    try { S.past = JSON.parse(sessionStorage.getItem('dpast')) || {}; } catch (e) { S.past = {}; }
    try { S.cat = sessionStorage.getItem('dcat'); } catch (e) {}
    try { S.saved = JSON.parse(sessionStorage.getItem('drefs')) || {}; } catch (e) { S.saved = {}; }
    S.esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
    // one small chart, as the report's _mini: pts = [[step, score]], refs = [{v, col}] (dashed); y range holds the points and the lines
    // curves = [{name, col, pts}]: another run's nearby checkpoints, a thin line with small dots; xmax = the x range of this box's charts
    S.mini = function (pts, refs, D, xmax, curves) {
      var w = 300, h = 178, ml = 30, mr = 14, mt = 10, mb = 22, o = [], i, x;
      var vals = pts.map(function (p) { return p[1]; }).concat(refs.map(function (r) { return r.v; }));
      curves.forEach(function (c) { c.pts.forEach(function (p) { vals.push(p[1]); }); });
      var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals), pad = Math.max((hi - lo) * 0.12, 0.6);
      var l2 = lo - pad, h2 = hi + pad, span = Math.max(h2 - l2, 1e-9), st = 50;
      [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50].some(function (c) { if (span / c <= 3) { st = c; return true; } return false; });
      var a = Math.floor(l2 / st + 1e-9) * st, k = Math.max(Math.ceil((h2 - a) / st - 1e-9), 1), y0 = a, y1 = a + st * k, dec = st < 1 ? 1 : 0;
      function X(v) { return ml + v / xmax * (w - ml - mr); }
      function Y(v) { return mt + (y1 - v) / (y1 - y0) * (h - mt - mb); }
      o.push('<svg viewBox="0 0 ' + w + ' ' + h + '" width="100%" role="img">');
      for (i = 0; i <= k; i++) {
        var yv = y0 + st * i;
        o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(yv).toFixed(1) + '" y2="' + Y(yv).toFixed(1) + '" stroke="var(--grid)" stroke-width="1"/>'
               + '<text x="' + (ml - 5) + '" y="' + (Y(yv) + 3.5).toFixed(1) + '" text-anchor="end" style="fill:var(--muted);font-size:10px">' + yv.toFixed(dec) + '</text>');
      }
      var tick = [1000, 2000, 5000, 10000, 20000, 50000, 100000].filter(function (c) { return xmax / c <= 5; })[0];
      for (x = 0; x <= xmax; x += tick) {
        o.push('<text x="' + X(x).toFixed(1) + '" y="' + (h - mb + 14) + '" text-anchor="middle" style="fill:var(--muted);font-size:10px">' + (x ? x / 1000 + 'k' : '0') + '</text>');
      }
      o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + (h - mb) + '" y2="' + (h - mb) + '" stroke="var(--axis)"/>');
      refs.forEach(function (r) {
        o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(r.v).toFixed(1) + '" y2="' + Y(r.v).toFixed(1) + '" stroke="var(' + r.col + ')" stroke-width="1.6" stroke-dasharray="5 4"><title>'
               + S.esc(r.name) + D.colon + r.v.toFixed(1) + '</title></line>');
      });
      curves.forEach(function (c) {
        if (c.pts.length > 1) {
          o.push('<path d="' + c.pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
                 + '" fill="none" stroke="var(' + c.col + ')" stroke-width="1.6" stroke-linejoin="round"/>');
        }
        c.pts.forEach(function (p) {
          o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="3.2" fill="var(' + c.col + ')" stroke="var(--surface)" stroke-width="1.5"><title>'
                 + S.esc(c.name) + ' · step ' + p[0].toLocaleString('en-US') + D.colon + p[1].toFixed(1) + '</title></circle>');
        });
      });
      if (pts.length > 1) {
        o.push('<path d="' + pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
               + '" fill="none" stroke="var(--muted)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>');
      }
      pts.forEach(function (p, j) {                 // newer checkpoints darker (closer to the text colour), as in the report
        var pc = pts.length > 1 ? 30 + 70 * j / (pts.length - 1) : 100;
        o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="4.5" style="fill:color-mix(in oklab, var(--fg) ' + pc.toFixed(0)
               + '%, var(--surface))" stroke="var(--surface)" stroke-width="2"><title>' + S.esc(D.at.replace('{s}', p[0].toLocaleString('en-US')).replace('{p}', (100 * p[0] / D.total).toFixed(2)))
               + D.colon + p[1].toFixed(1) + '</title></circle>');
      });
      if (pts.length) {
        var lp = pts[pts.length - 1], left = X(lp[0]) > w - mr - 34;
        o.push('<text x="' + (X(lp[0]) + (left ? -8 : 8)).toFixed(1) + '" y="' + (Y(lp[1]) + (left ? -8 : 4)).toFixed(1) + '" text-anchor="' + (left ? 'end' : 'start')
               + '" style="fill:var(--fg);font-size:11.5px;font-weight:600">' + lp[1].toFixed(1) + '</text>');
      } else {              // a task no checkpoint has been evaluated on: each baseline line carries its own number
        refs.forEach(function (r) {
          o.push('<text x="' + (w - mr - 2) + '" y="' + (Y(r.v) - 4).toFixed(1) + '" text-anchor="end" style="fill:var(' + r.col + ');font-size:10.5px;font-weight:600">' + r.v.toFixed(1) + '</text>');
        });
      }
      o.push('</svg>');
      return o.join('');
    };
    S.drawBox = function (box) {
      var D = box._d;
      box.querySelectorAll('.dsgrid').forEach(function (g) { g.hidden = g.dataset.cat !== S.cat; });
      box.querySelectorAll('.dsw').forEach(function (b) { b.classList.toggle('on', b.dataset.x === S.cat); });
      box.querySelectorAll('.dcb').forEach(function (c) { c.checked = !!S.on[c.value]; });
      box.querySelectorAll('.dccb').forEach(function (c) { c.checked = !!S.con[c.value]; });
      var leg = '<span><svg width="30" height="10"><line x1="1" x2="29" y1="5" y2="5" stroke="var(--muted)" stroke-width="2"/><circle cx="15" cy="5" r="4" fill="var(--fg)" stroke="var(--surface)" stroke-width="2"/></svg>'
                + S.esc(D.short) + '</span>';
      D.refs.forEach(function (r, i) {
        if (S.on[r.code]) leg += '<span><svg width="30" height="10"><line x1="1" x2="29" y1="5" y2="5" stroke="var(--dsr' + i + ')" stroke-width="1.6" stroke-dasharray="5 4"/></svg>' + S.esc(r.name) + '</span>';
      });
      D.refs.forEach(function (r, i) {
        if (S.con[r.code] && r.cname) leg += '<span><svg width="30" height="10"><line x1="1" x2="29" y1="5" y2="5" stroke="var(--dsr' + i + ')" stroke-width="1.6"/><circle cx="15" cy="5" r="3.2" fill="var(--dsr'
                                            + i + ')" stroke="var(--surface)" stroke-width="1.5"/></svg>' + S.esc(r.cname) + '</span>';
      });
      // "<other run> Live" ticked: the other run's box on this page gives its checkpoints (the tasks are in the same order in every box)
      var LB = D.live && S.con.live ? S.boxes.filter(function (b) { return b.dataset.run === D.live.run; })[0] : null, LD = LB ? LB._d : null;
      if (LD) leg += '<span><svg width="30" height="10"><line x1="1" x2="29" y1="5" y2="5" stroke="var(--live)" stroke-width="1.6"/><circle cx="15" cy="5" r="3.2" fill="var(--live)" stroke="var(--surface)" stroke-width="1.5"/></svg>'
                     + S.esc(D.live.name) + '</span>';
      box.querySelector('.dsleg').innerHTML = leg;
      // the ticked curves' nearby points per task; every chart of the box shares one x range
      var xmax = D.xmax, near = D.tasks.map(function (t, j) {
        var cs = [], lt = LD && LD.tasks[j] ? LD.tasks[j].pts : [];
        if (lt.length) {
          var n2 = S.near(lt, D.last, D.xmax);
          if (n2.pts.length) cs.push({name: D.live.name, col: '--live', pts: n2.pts});
        }
        D.refs.forEach(function (r, i) {
          if (!S.con[r.code] || !t.c || !t.c[i] || !t.c[i].length) return;
          var n = S.near(t.c[i], D.last, D.xmax);
          if (n.pts.length) { cs.push({name: r.cname || r.name, col: '--dsr' + i, pts: n.pts}); xmax = Math.max(xmax, n.xmax); }
        });
        return cs;
      });
      box.querySelectorAll('.dsvg').forEach(function (cell) {
        var j = Number(cell.dataset.i), t = D.tasks[j];
        if (!t) { cell.innerHTML = ''; return; }
        var refs = [];
        D.refs.forEach(function (r, i) { if (S.on[r.code] && typeof t.r[i] === 'number') refs.push({v: t.r[i], col: '--dsr' + i, name: r.name}); });
        if (!t.pts.length && !refs.length) { cell.innerHTML = ''; return; }        // nothing to draw: no checkpoint score and no ticked baseline has one
        cell.innerHTML = S.mini(t.pts, refs, D, xmax, near[j] || []);
      });
    };
    S.draw = function () { S.boxes.forEach(S.drawBox); };
    // the Live tick box exists in the val_loss list too and is one switch: the page's main script calls this, and is called from here
    S.setLive = function (v) { S.con.live = !!v; try { sessionStorage.setItem('dcrefs', JSON.stringify(S.con)); } catch (e) {} S.draw(); };
  }
  document.querySelectorAll('.dsbox').forEach(function (box) {
    if (box.dataset.init) return;
    box.dataset.init = '1';
    try { box._d = JSON.parse(box.querySelector('.dsdata').textContent); } catch (e) { return; }
    if (!S.on) {
      S.on = {};
      box._d.refs.forEach(function (r) { S.on[r.code] = (r.code in S.saved) ? !!S.saved[r.code] : r.on; });
    }
    if (!S.cat) { var b0 = box.querySelectorAll('.dsw')[0]; S.cat = b0 ? b0.dataset.x : null; }   // default: the first category
    box.querySelectorAll('.dsw').forEach(function (b) {
      b.onclick = function () { S.cat = b.dataset.x; try { sessionStorage.setItem('dcat', S.cat); } catch (e) {} S.draw(); };
    });
    box.querySelectorAll('.dcb').forEach(function (c) {
      c.onchange = function () { S.on[c.value] = c.checked; try { sessionStorage.setItem('drefs', JSON.stringify(S.on)); } catch (e) {} S.draw(); };
    });
    box.querySelectorAll('.dccb').forEach(function (c) {
      c.onchange = function () {
        S.con[c.value] = c.checked; try { sessionStorage.setItem('dcrefs', JSON.stringify(S.con)); } catch (e) {} S.draw();
        if (c.value === 'live' && window.__isoLive) window.__isoLive(c.checked);
      };
    });
    // the table's dropdown column: which earlier checkpoint it shows (per run; remembered)
    box.querySelectorAll('.dpast').forEach(function (sl) {
      var saved = S.past[box.dataset.run];
      if (saved && Array.prototype.some.call(sl.options || [], function (o) { return o.value === saved; })) sl.value = saved;
      function apply() { box.querySelectorAll('td[data-st]').forEach(function (td) { td.hidden = td.dataset.st !== sl.value; }); }
      sl.onchange = function () { S.past[box.dataset.run] = sl.value; try { sessionStorage.setItem('dpast', JSON.stringify(S.past)); } catch (e) {} apply(); };
      apply();
    });
    S.boxes.push(box);
  });
  S.draw();
})();
"""

#!/usr/bin/env python3
"""reports_xx/prod_downstream_charts.py - the "downstream 测试" sub-tab of prod_progress.html (gen_prod_progress.py), modelled on the
"各任务随训练步数的变化" block of the eval report's 59B downstream tab (cosmos_eval_section.ce_steps; user 11-23: "downstream的分数表格能否仿造
qwen3_scaling_ladder_eval.html", "就是 4 个 chart 一排"; 11-24: "downstream val_loss，变成每列三张图" = 3 per row now).

    downstream_tab(key, short, cks, lang, total) -> HTML of the sub-tab, or "" when no checkpoint of the run has a downstream result
        key   = the run's tab key ("461b" / "59b"), short = its short name ("461B"), cks = [(step string, checkpoint dict)] of the export
        (tmp/prod461_watch/evals_export.json, runs.<run>.checkpoints), lang = "zh" / "en", total = the run's total steps

Layout, as in the report: one button per task category (PROD_TABS: 6 categories, 36 tasks in the report's order, plus the export's
tasks outside those 36 - GAOKAO-Bench, see EXTRA_TASKS), under it a grid of
small charts 3 per row (4 until 11-24; the headline score of one task against the training step, one point per evaluated checkpoint, newer points
darker; the ticked baselines as dashed lines; the title carries the latest score, no delta), then "实验列表" (tick boxes: which baselines the charts draw), then the numbers (task x checkpoint, plus one baseline column whose header is a
dropdown of the baselines, default the Base model).

Everything read-only. Run scores come from the export (in %, its stderr for the headline metric). Baselines come from the report's
own results (cosmos_eval_section._load(): results_xx/cosmos_eval), with the report's list, names, colours and default tick
(gen_eval_html.DOWN_BASE / DOWN_BASE_ON, PROD_FAM), plus our 59B derisk = the last checkpoint of the first 59B run (step 97,330),
ticked by default. EVERY score that was computed is shown, a checkpoint's and a baseline's (SHOW ALL below, user 11-25); "-" only
where no score exists. The charts are drawn by the page (the inline script below), so they follow the tick boxes; the selections
(category, ticks) are shared by both runs and kept in sessionStorage.
"""
import glob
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
TEACHER = ("MIMO_V25_PRO_BASE", {"zh": "MiMo-V2.5-Pro-Base", "en": "MiMo-V2.5-Pro-Base"})      # 12-17 user: no "(KD teacher)" after the name, on any page
TTL = 1800                                        # the baselines' results rarely change: read again every 30 min
# Baselines of THIS page, whatever the report's lists (gen_eval_html.DOWN_BASE, prod_isodoc_section.REFS) say about them: (code, name,
# (colour in light mode, in dark mode), the code they are listed after, in this order). Unticked by default like every baseline
# but the Base model. Only this page: the report's own tabs are not touched. Used by BOTH sub-tabs - downstream (baselines()
# below) and val_loss (gen_prod_progress.baselines) - so a model has one name, one colour and one place on the page; each sub-tab
# lists a model once it has that kind of result.
#   Qwen3-235B (2504): user 11-25 "另外qwen3-235B的分数，我们要作为baseline +到里面" (downstream: all 66 scores in results_xx/cosmos_eval,
#   GAOKAO in the export), then to the Downstream测试 session "qwen3-235B分数没有进入val loss".
#   The other four 235B models: user 11-25 to that session, on "5 个 235B 版本的 val loss 都测过": "放进去". Their val_loss results
#   exist (Qwen3 tokenizer: per-token loss compares directly); their downstream runs were queued that day (jobs 109316-109319) and
#   show up in the downstream sub-tab by themselves once collected into results_xx/cosmos_eval.
# Names as the report's 外部参考 (gen_eval_html.REF_MODELS). Colours: one family = one hue, as the report does it - ochre, the hue
# furthest from every baseline colour in use (the 2504's is the palette's --s5), stepped in lightness; to a colour-blind eye ochre
# is close to the Qwen3.8 oranges, the legend and the line's hover text name the line.
_AFTER = "QWEN3_30B_A3B_THINKING_2507"
PAGE_BASE = [("QWEN3_235B_A22B", "Qwen3-235B-A22B (2504)", ("#c49a00", "#d4ab1e"), _AFTER),
             ("QWEN3_235B_A22B_INSTRUCT_2507", "Qwen3-235B-A22B-Instruct-2507", ("#9f7c00", "#b8941a"), _AFTER),
             ("QWEN3_235B_A22B_THINKING_2507", "Qwen3-235B-A22B-Thinking-2507", ("#7a5f00", "#9a7b12"), _AFTER),
             ("QWEN3_VL_235B_A22B_INSTRUCT", "Qwen3-VL-235B-A22B-Instruct", ("#d8ad1c", "#ecd06a"), _AFTER),
             ("QWEN3_VL_235B_A22B_THINKING", "Qwen3-VL-235B-A22B-Thinking", ("#5c4700", "#7f650e"), _AFTER),
             # 12-02 (user: "mimi 是n3，我们应该只是放了lighting的分数，如果有super分数也放"): Nemotron-3.5-Super-VL-Base = "Mimi M VL"
             # (the export's name), under Mimi S. It has a val_loss result only (its own tokenizer: bpb only); no downstream run yet.
             ("NEMOTRON35_SUPER_VL_120B_BASE", "Mimi M VL", ("#8f3f78", "#d993c4"), "NEMOTRON35_LIGHTNING_30B_BASE")]
# Baselines whose downstream scores this page takes from the export (evals_export.json, the 统一测试 session's) because the report's
# collected results (results_xx/cosmos_eval) do not have them: (export reference name, code = that name, display name, colours, after).
# 12-02 (user: "momo 是nemotron 4 - super", "加到mimi s下面"): Nemotron-4-Super 423B-A25B pretraining checkpoint = "Momo M" in the export,
# 39 tasks / 76 scores incl. GAOKAO (its GAOKAO joins by the export's name, which is why the code is that name). The export's scores of
# Mimi S equal the collected ones to the last digit (checked 12-02), so the two sources agree.
EXPORT_FILE = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/tmp/prod461_watch/evals_export.json"
# The export's reference name -> the page's code where the page takes the baseline from the report's results under another code
# (12-10, user "mimi momo 是不是都测试了 ... 分数要放在report里"): Mimi S is "MIMI_S" in the export but NEMOTRON35_LIGHTNING_30B_BASE on the
# page, so its zero-shot AIME of the export (and the GAOKAO rows gen_prod_progress.add_ref_gaokao_disk adds) never reached the charts.
EXPORT_ALIAS = {"MIMI_S": "NEMOTRON35_LIGHTNING_30B_BASE"}


def _code(r):
    """The page's code of an export reference record."""
    return EXPORT_ALIAS.get(r.get("name"), r.get("name"))
EXPORT_BASE = [  # 12-25 (user: "Mimi麻烦表格上连起来 / Mimi 后面才是 Momo"; "这个Momo是不是pretrain的 (N4-Super)"): all Mimi rows together
               # (S, M VL, L pretrain, L release), then Momo; Momo M is the Nemotron-4-Super pretraining checkpoint -> "Momo M (pretrain)".
               # 12-03 (user: "都加上，放在 Momo M 下面"): Nemotron-3-Ultra 550B-A55B, both entries of the export. The pretraining checkpoint
               # (iteration 740,000, 8K context) has downstream (76) + iso-doc; the release has iso-doc only. Codes = the export's names.
               ("Mimi L (pretrain)", "MIMI_L", "Mimi L (pretrain)", ("#4f1a40", "#f2cfe7"), "NEMOTRON35_SUPER_VL_120B_BASE"),
               ("Mimi L (release)", "MIMI_L_RELEASE", "Mimi L (release)", ("#b0558f", "#c470a8"), "MIMI_L"),
               ("Momo M", "MOMO_M", "Momo M (pretrain)", ("#6e2a5b", "#e6b3d6"), "MIMI_L"),
               # 12-11 (user: "Inkling 2 Mini Base 这个模型测试下，全量和iso", then "好了把分数加到页面上"): thinkingmachines/Inkling-2-Mini-Base,
               # 26.4B total, 5.4B active (3 passes of its looped layers). Not in the export: its record is read from disk (DISK_REFS).
               # 12-26 (user 12-25 "Momo还有几个checkpoint，比如midtrain的" / "还有SFT的，还有RL的"; "GLM5.4 测完了把分数挂到看板上"): disk records
               # (DISK_REFS), right after Momo M (pretrain) in training order; GLM-5.4 (post-trained, no base release) after Mistral-Large-4.
               ("NEMOTRON4_SUPER_MID_1M_ITER2000", "NEMOTRON4_SUPER_MID_1M_ITER2000", "Momo M (midtrain)", ("#7b4ea3", "#b99ad8"), "MOMO_M"),
               ("NEMOTRON4_SUPER_SFT_V11_STEP50000", "NEMOTRON4_SUPER_SFT_V11_STEP50000", "Momo M (SFT)", ("#a0459b", "#d796d2"), "NEMOTRON4_SUPER_MID_1M_ITER2000"),
               ("NEMOTRON4_SUPER_VISION_RL_V18DSS_STEP50", "NEMOTRON4_SUPER_VISION_RL_V18DSS_STEP50", "Momo M (RL)", ("#c2417a", "#ea9cbd"), "NEMOTRON4_SUPER_SFT_V11_STEP50000"),
               ("Inkling 2 Mini Base", "INKLING2_MINI_BASE", "Inkling 2 Mini Base", ("#2f7d6d", "#6fc7b4"), "NEMOTRON4_SUPER_VISION_RL_V18DSS_STEP50"),
               # 12-25 (user: "把 Hy4-base 和 Hy4-flash-base 都加上（包括val loss）"): Tencent Hy4 base models, after Hy3-preview-Base.
               # Export records HY4_BASE (downstream + iso) and HY4_FLASH_BASE (iso only: its downstream is read from disk, see merge_disk_refs).
               ("HY4_BASE", "HY4_BASE", "Hy4-base", ("#a0522d", "#e3a27a"), "HY3_PREVIEW_BASE"),
               ("HY4_FLASH_BASE", "HY4_FLASH_BASE", "Hy4-flash-base", ("#c8792f", "#f0c08a"), "HY4_BASE"),
               # 12-25 (user: "Kimi-K3 / Kimi-K3.1-Pro / Mistral-Large-4 / Ling-3.1-flash-base 这个加下"): export records, downstream 41 + iso
               # (Ling: iso + AgenticPPL + ANPI only, no downstream), after the Hy4 rows.
               ("LING31_FLASH_BASE", "LING31_FLASH_BASE", "Ling-3.1-flash-base", ("#5a6fb0", "#9fb0e6"), "HY4_FLASH_BASE"),
               ("KIMI_K3", "KIMI_K3", "Kimi-K3 (MXFP4)", ("#2b5f8a", "#7fb2dc"), "LING31_FLASH_BASE"),
               ("KIMI_K31_PRO", "KIMI_K31_PRO", "Kimi-K3.1-Pro (MXFP4)", ("#1f7a8c", "#74c6d4"), "KIMI_K3"),
               ("MISTRAL_LARGE4", "MISTRAL_LARGE4", "Mistral-Large-4 (FP8)", ("#b8860b", "#e8c463"), "KIMI_K31_PRO"),
               ("GLM54", "GLM54", "GLM-5.4 (MXFP8)", ("#3a7d44", "#8fcf98"), "MISTRAL_LARGE4")]
# References that only this page has, read from their result directories (export name -> run directory name, model size, vocab): the 36
# tasks from _runs/<dir>/<dir>/results_*.json, GAOKAO via gen_prod_progress.REF_GAOKAO_DISK, zero-shot AIME from _runs/AIMEZ0_<dir>, iso-doc
# from runs/cosmos_eval_doc_isolate/baseline/<dir>/summary.json. Built like an export reference record; the export's own record wins.
DISK_REFS = {"Inkling 2 Mini Base": ("INKLING2_MINI_BASE", "26.4B-A5.4B", 201024),
             # 12-25: the export has these two, but HY4_FLASH_BASE without downstream; the disk record fills what the export lacks
             "HY4_BASE": ("HY4_BASE", "770B-A49B", None), "HY4_FLASH_BASE": ("HY4_FLASH_BASE", "219B-A12B", None),
             # 12-26: Momo M post-pretraining checkpoints + GLM-5.4 (jobs 194102-04 / 194108-10, 199670 / 199675)
             "NEMOTRON4_SUPER_MID_1M_ITER2000": ("NEMOTRON4_SUPER_MID_1M_ITER2000", "420B-A25B", None),
             "NEMOTRON4_SUPER_SFT_V11_STEP50000": ("NEMOTRON4_SUPER_SFT_V11_STEP50000", "420B-A25B", None),
             "NEMOTRON4_SUPER_VISION_RL_V18DSS_STEP50": ("NEMOTRON4_SUPER_VISION_RL_V18DSS_STEP50", "420B-A25B", None),
             "GLM54": ("GLM54", "754B-A40B", None)}
_DS_RUNS = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_downstream/_runs"
_ISO_BASE = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_doc_isolate/baseline"
_DISK = {"t": 0.0, "v": None}


def merge_disk_refs(refs):
    """refs (the export's references) + DISK_REFS: a record the export lacks comes from disk; a record the export has without
    downstream tasks gets the disk's downstream (12-25: HY4_FLASH_BASE); iso-doc and everything else stay the export's."""
    out = dict(refs)
    for k, rec in disk_refs().items():
        have = out.get(k)
        if not isinstance(have, dict):
            out[k] = rec
        elif not ((have.get("downstream") or {}).get("tasks")) and (rec.get("downstream") or {}).get("tasks"):
            out[k] = {**have, "downstream": rec["downstream"]}
    return out


def disk_refs():
    """{export name: reference record} of DISK_REFS, in the export's form (downstream.tasks with report_metrics in %, iso_doc.windows);
    which scores a task has = the ones the export's records carry for it (any reference's), so the page shows the same metrics. Cached TTL s."""
    if _DISK["v"] is not None and time.time() - _DISK["t"] < TTL:
        return _DISK["v"]
    try:
        ex_refs = (json.load(open(EXPORT_FILE)) or {}).get("references") or {}
    except (OSError, ValueError):
        ex_refs = {}
    tmpl = {}                                   # task -> (group, headline metric, [metric, ...] of its report_metrics, keys "alias:metric")
    for r in ex_refs.values():
        for t in (r.get("downstream") or {}).get("tasks") or []:
            a = t.get("task")
            if a and a not in tmpl and t.get("report_metrics") and not a.startswith("gaokao") and not a.endswith("_z0"):
                tmpl[a] = (t.get("group"), t.get("metric"), list(t["report_metrics"]))
    out = {}
    for ename, (d, size, vocab) in DISK_REFS.items():
        best = {}
        for fp in sorted(glob.glob(f"{_DS_RUNS}/{d}/{d}/results_*.json")):          # time stamp in the name: newer ones win
            try:
                best.update((json.load(open(fp)) or {}).get("results") or {})
            except (OSError, ValueError, AttributeError):
                pass
        try:
            gh = json.load(open(f"{_DS_RUNS}/{d}/gen_health.json")) or {}
        except (OSError, ValueError):
            gh = {}
        tasks = []
        for a, (grp, head, keys) in tmpl.items():
            rm = {}
            for k in keys:
                al, m = k.split(":", 1)
                v = (best.get(al) or {}).get(m)
                if isinstance(v, (int, float)):
                    rm[k] = 100.0 * v
            if not rm:
                continue
            r0 = best.get(a) or {}
            se = r0.get(head.replace(",", "_stderr,", 1)) if head else None
            e = (gh.get(a) or {}).get("empty")
            tasks.append({"task": a, "group": grp, "metric": head, "value": rm.get(f"{a}:{head}"), "report_metrics": rm,
                          "stderr": 100.0 * se if isinstance(se, (int, float)) else None,
                          "empty": 100.0 * e if isinstance(e, (int, float)) else None, "source_dir": d, "source": "raw run directory, read by the page"})
        z0 = {}
        for fp in sorted(glob.glob(f"{_DS_RUNS}/AIMEZ0_{d}/AIMEZ0_{d}/results_*.json")):
            try:
                res = (json.load(open(fp)) or {}).get("results") or {}
            except (OSError, ValueError, AttributeError):
                continue
            for a in ("aime24_z0", "aime25_z0"):
                v = (res.get(a) or {}).get(Z0_STRICT)
                if isinstance(v, (int, float)):
                    z0[a] = 100.0 * v
        for a, v in z0.items():
            tasks.append({"task": a, "metric": Z0_STRICT, "strict": v, "value": v, "report_metrics": {f"{a}:{Z0_STRICT}": v}})
        try:
            sw = (json.load(open(f"{_ISO_BASE}/{d}/summary.json")) or {}).get("windows") or {}
        except (OSError, ValueError):
            sw = {}
        iso = {wk: {"metrics": {k: x["loss"] for k, x in (w.get("metrics") or {}).items() if isinstance((x or {}).get("loss"), (int, float))},
                    "metrics_bpb": {k: x["bpb"] for k, x in (w.get("metrics") or {}).items() if isinstance((x or {}).get("bpb"), (int, float))},
                    "eval_job": w.get("eval_job"), "evaluated_at": w.get("evaluated_at")} for wk, w in sw.items()}
        if tasks or iso:
            out[ename] = {"name": d, "display_name": ename,         # name = the page code (as the export names Momo M "MOMO_M")
                          "post_trained": False, "model_size": size, "vocab_size": vocab,
                          "own_tokenizer": True, "kind": "reference", "downstream": {"dir": d, "source": "disk", "tasks": tasks},
                          "iso_doc": {"state": "done" if len(iso) == 2 else "partial", "source": f"{_ISO_BASE}/{d}/summary.json", "windows": iso}}
    _DISK.update(t=time.time(), v=out)
    return out
# Tasks of the export outside the report's 36 (PROD_TABS): alias -> (category of PROD_TABS, title, variant). GAOKAO-Bench came first for a
# few reference models only (user 11-23: "GAOKAO 至少要放在页面上，虽然我们还没有测试过我们自己的checkpoint"), and from 11-24 the 461B checkpoints
# are evaluated on it by jobs of their own. They are ordinary tasks of the page (extra_tasks below): the chart has the checkpoints'
# points, the table their scores; a run none of whose checkpoints has a score on one gets the ticked baselines' lines only and
# "checkpoint 还没测" in the chart's title. A task of the export that is neither in PROD_TABS nor listed here is shown as well (last
# category, under its own name). 11-24 bug, do not repeat: the first version showed only tasks NO checkpoint had, so GAOKAO dropped
# off the page the moment the first checkpoint score arrived (user: "我为什么没看到gaokao bench在页面上").
# The variant is one string for both languages or (zh, en). gaokao_bench_subjective (the 1,030 subjective questions, graded by a judge
# model) entered the export on 2026-11-24 for the 461B checkpoints and three references.
EXTRA_TASKS = {"gaokao_bench_objective": ("zh", "GAOKAO-Bench", ""), "gaokao_bench_updates_objective": ("zh", "GAOKAO-Bench", "2023-24"),
               "gaokao_bench_subjective": ("zh", "GAOKAO-Bench", ("主观题", "subjective")),
               "aime24_z0": ("math", "AIME 2024", ("zero-shot", "zero-shot")), "aime25_z0": ("math", "AIME 2025", ("zero-shot", "zero-shot"))}
# 2026-12-05, user (via the AIME chat, lm-evaluation-harness-0a): "AIME 不再测 4-shot（pass@1/pass@32 那版），只测 zeroshot" -> the report's
# aime24 / aime25 (4-shot) are not shown and not counted; aime24_z0 / aime25_z0 are, headline strict@1 (an answer read from a box AND
# right; user's pick), pass@1 and pass@32 beside it. The export keeps strict@1 as the task record's "strict" (0.3 re-score records of
# the AIME chat for the references and the 461B), not in report_metrics: _z0_strict copies it there.
HIDE_TASKS = {"aime24", "aime25", "hmmt_sampled"}      # hmmt_sampled: 12-06 user "hmmt去掉，chart和表格也都去掉吧" (data kept, ignored)
Z0_STRICT = "strict@1[32],math_verify"
Z0_ORDER = (Z0_STRICT,)      # 12-06 user: "pass@1 和 pass@32 这两个分是错的，就不用展示了，也不用删除老的分数，simple ignore them" -> strict@1 only


def n_scores_of(t):
    """How many scores of one export task record the page counts: none for the hidden 4-shot AIME, strict@1 only for zero-shot AIME."""
    a = t.get("task") or ""
    if a in HIDE_TASKS:
        return 0
    rm = t.get("report_metrics") or {}
    if a.endswith("_z0"):
        return int(f"{a}:{Z0_STRICT}" in rm or isinstance(t.get("strict"), (int, float)))
    return len(rm)
# 新指标 (same message: "AgenticPPL，作为其中一个 downstream ... ANPI-whitebox，也作为 downstream（这两先暂时列到 report，新指标 的分类）"):
# not tasks of the harness but the export's agentic_ppl / anpi_bpb blocks (references and checkpoints). Pseudo task records are made
# from them (_new_recs), so they go through the same chart / table code. metric -> (zh, en, decimals, lower is better, full colour at)
# 12-11 (user "agentic PPL只有一个分数"): ppl only (value = -log2 ppl, the same number in another form, not shown)
NEW_TASKS = [("agentic_ppl", "AgenticPPL", ("ppl",)), ("anpi_bpb", "ANPI white-box", ("full_doc_bpb", "whitebox_auc_spaced", "gold_span_bpb_spaced")),
             # 12-25 (user "Code BPB 2026-10 / Code BPB 2026-07 这个分数放在 新指标里面"): C++ / Python mean, doc-isolated, 8K and 32K window;
             # from the iso_doc windows (code_bpb = 2026-07 decon, unch2610.code_mean = 2026-10 raw), see _new_recs
             ("code_bpb_2610", "Code BPB 2026-10", ("c10_32k", "c10_8k")), ("code_bpb_2607", "Code BPB 2026-07", ("c07_32k", "c07_8k"))]   # 32K first = the default view (user 12-25 "Code BPB defalt 看 32k")
PUBLIC_HIDE_REF = re.compile(r"(Mimi|Momo)\b")     # baselines the public page leaves out (user 12-17)
AGPPL_FOOT = ("注：Mimi L (pretrain) 和 Momo M (pretrain) 只有 8K 上下文，超过 8K 的 agent 记录用 8K 滑动窗口（步长 1,024）算，"
              "分数和截断算法相同；其他模型都在 16K 内整条算，没有截断。",
              "Note: Mimi L (pretrain) and Momo M (pretrain) have an 8K context; agent trajectories longer than 8K are scored in sliding 8K windows "
              "(stride 1,024), which gives the same score as cutting them; every other model scores each trajectory whole within 16K.")
NEW_METRIC = {"ppl": ("ppl（2^−分数，越低越好）", "ppl (2^-score, lower is better)", 3, True, 0.1),
              "value": ("AgenticPPL 分数（越高越好）", "AgenticPPL score (higher is better)", 3, False, 0.1),
              "full_doc_bpb": ("BPB（越低越好）", "BPB (lower is better)", 4, True, 0.02),
              "whitebox_auc_spaced": ("white-box AUC（越高越好，0.5 = 瞎猜）", "white-box AUC (higher is better, 0.5 = chance)", 3, False, 0.05),
              "gold_span_bpb_spaced": ("正确续写的 BPB（越低越好）", "BPB of the true continuation (lower is better)", 4, True, 0.05),
              "c10_8k": ("BPB，8K 窗口（C++ / Python 均值，越低越好）", "BPB, 8K window (mean of C++ / Python, lower is better)", 4, True, 0.03),
              "c10_32k": ("BPB，32K 窗口（C++ / Python 均值，越低越好）", "BPB, 32K window (mean of C++ / Python, lower is better)", 4, True, 0.03),
              "c07_8k": ("BPB，8K 窗口（C++ / Python 均值，越低越好）", "BPB, 8K window (mean of C++ / Python, lower is better)", 4, True, 0.03),
              "c07_32k": ("BPB，32K 窗口（C++ / Python 均值，越低越好）", "BPB, 32K window (mean of C++ / Python, lower is better)", 4, True, 0.03)}
EXTRA_METRIC = {"score_rate,official-extract": ("得分率", "score rate"), "score_rate,strict": ("得分率（严格抽取）", "score rate (strict extract)"),
                "answered,strict": ("作答率（严格抽取）", "answered (strict extract)"),
                "score_rate,judge": ("得分率（裁判模型打分）", "score rate (judge model)"), "judged,judge": ("已判分比例", "judged"),
                "answered,judge": ("作答率", "answered"),
                "score_rate_2023,official-extract": ("2023 年得分率", "score rate 2023"), "score_rate_2024,official-extract": ("2024 年得分率", "score rate 2024"),
                Z0_STRICT: ("strict@1（从框里读出且答对）", "strict@1 (read from a box and right)"),
                "pass@1[32],math_verify": ("pass@1", "pass@1"), "pass@32[32],math_verify": ("pass@32", "pass@32")}


def _z0_strict(ex):
    """Copy every zero-shot AIME record's "strict" into its report_metrics (alias:strict@1[32],math_verify), once; idempotent."""
    for grp in [(ex.get("references") or {}).values()] + [c for r in (ex.get("runs") or {}).values() for c in [(r.get("checkpoints") or {}).values()]]:
        for x in grp:
            for t in ((x.get("downstream") or {}).get("tasks") or []):
                a = t.get("task") or ""
                if a.endswith("_z0") and isinstance(t.get("strict"), (int, float)):
                    t.setdefault("report_metrics", {}).setdefault(f"{a}:{Z0_STRICT}", float(t["strict"]))


def _new_recs(x):
    """Pseudo task records of the 新指标 from one export entry (a reference or a checkpoint): AgenticPPL (ppl = 2^-score, and the score)
    and ANPI white-box (full-document BPB, white-box AUC, BPB of the true continuation; the _spaced keys)."""
    out = []
    h = (x.get("agentic_ppl") or {}).get("headline") or {}
    if isinstance(h.get("value"), (int, float)):
        ppl = h["ppl"] if isinstance(h.get("ppl"), (int, float)) else 2 ** (-h["value"])
        out.append({"task": "agentic_ppl", "report_metrics": {"agentic_ppl:ppl": float(ppl), "agentic_ppl:value": float(h["value"])}})
    h = (x.get("anpi_bpb") or {}).get("headline") or {}
    rm = {f"anpi_bpb:{k}": float(h[k]) for k in ("full_doc_bpb", "whitebox_auc_spaced", "gold_span_bpb_spaced") if isinstance(h.get(k), (int, float))}
    if rm:
        out.append({"task": "anpi_bpb", "report_metrics": rm})
    w = (x.get("iso_doc") or {}).get("windows") or {}
    for task, tag, get in (("code_bpb_2610", "c10", lambda b: (b.get("unch2610") or {}).get("code_mean")),
                           ("code_bpb_2607", "c07", lambda b: (b.get("code_bpb") or {}).get("mean"))):
        rm = {f"{task}:{tag}_{win}": float(v) for win in ("8k", "32k") for v in [get(w.get(win) or {})] if isinstance(v, (int, float))}
        if rm:
            out.append({"task": task, "report_metrics": rm})
    return out


def new_ref_vals(ex):
    """{reference code: {"task|metric": value}} of the 新指标."""
    out = {_code(r): {f'{t["task"]}|{k.split(":", 1)[1]}': v for t in _new_recs(r) for k, v in t["report_metrics"].items()}
           for r in (ex.get("references") or {}).values()}
    # the 59B derisk is not in the export: its result files (job 140814, 12-06, same layout as the references') are read directly;
    # the folder name is the model (results_name inside says AIMEZ0_..., the job's run name)
    if not out.get(D59[0]):
        x = {}
        for key, sub in (("agentic_ppl", "_agppl"), ("anpi_bpb", "_anpi")):
            try:
                x[key] = json.load(open(os.path.join(DS_ROOT, sub, D59[0], "result.json")))
            except (OSError, ValueError):
                pass
        v = {f'{t["task"]}|{k.split(":", 1)[1]}': val for t in _new_recs(x) for k, val in t["report_metrics"].items()}
        if v:
            out[D59[0]] = v
    return out


DS_ROOT = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_downstream"
_CACHE = {"t": 0.0, "v": None}
DELTA_FULL = 10                                   # the table: a difference of this many points to the baseline gives the full green / red
# SHOW ALL (user 2026-11-25, said in the Downstream测试 session, which passed it on: "分数就是分数，显示要显示，结果是不是代表模型，由我决定"):
# every score that was computed is on this page - whatever the share of empty answers or of answers no answer can be read from, and
# whatever the export's validity says (rows with a manual "audit" mark included). "-" is only for a score that does not exist (not
# run, not finished, task failed). Until that day a score was withdrawn at >= 20 % empty answers (the report's rule of 11-06) or
# with validity "invalid" of the export (which adds >= 20 % answers without an extracted answer): GPQA-Diamond greedy had lost 5 of
# 21 points of the 461B and 6 of 8 of the 59B that way (the model repeats itself up to the token limit under greedy decoding).
# The two shares stay on the page as FACTS, in hover texts ONLY: a score whose task has >= NOTE_EMPTY % empty answers or >= NOTE_NA %
# answers without an extracted answer says so in the hover text of the number (table cell, chart title), of the point and of the
# dashed line. Nothing is VISIBLE next to the score: for an hour (11-25 00:40 - 01:0x) such a score carried a "*" and the table
# had a sentence explaining it; the user asked "你大星号做什么？" and both were taken out. No mark, no word like "invalid", no
# greying, no striking out, no explaining sentence: whether the number says something about the model is the user's call. Do not
# bring a withdrawal rule or a mark back without the user saying so.
NOTE_EMPTY, NOTE_NA = 5, 10                       # in %: the export's "flag" thresholds (the report marks empty answers from 5 % too)

# The name of each baseline next to its dashed line (user 11-24: "当 ---- 横线 被选中显示的时候，请再附近legend一下这个baseline模型的名字"), a JS
# function. Used ONLY by the val_loss main chart of gen_prod_progress.py (page_js takes it from here): the names were in the small
# charts too for an hour, then the user had them taken out again (11-24 19:0x: "你还是把legend在小图里面给删除了") - do not put names
# back into the small charts (this module's, or the val_loss ones); their baselines are named by the legend above the charts and by
# the line's hover text. refLabels(lines, box, fs, avoid, esc) -> SVG text:
#   lines = [{name, col (a CSS variable), y (px of the line), side ('l' / 'r': the end of the line to start from)}]
#   box = {x0, x1, y0, y1} the plot area; fs = font size in px; avoid = [{x0, x1, y0, y1, soft}] areas already taken (soft: the
#   points drawn; hard: the label of the latest value); esc = the HTML escape of the calling script.
# A name sits just above its line at the preferred end, in the line's colour with a halo in the background colour. When that place is
# taken it goes below the line, then further along the line in steps of 24 px, then to the other end; when nothing next to the line
# is free it moves away from the line 2 px at a time (up to about two rows: two lines that almost coincide get their names stacked,
# the colours say which is which). At each distance a place clear of everything is looked for first, then one that only crosses
# points (the caller draws the names UNDER the curves and points, so a point is never hidden). A name never covers another name, a
# value label or ANOTHER baseline's line (a name on a line reads as that line's name). A name longer than the plot is cut with "…".
# With many baselines ticked whose lines lie close together, the names that find no place are left out (the legend above the charts
# and the line's hover text still name them): a pile of names on top of each other names nothing.
REF_LABELS_JS = r"""function (lines, box, fs, avoid, esc) {
    var placed = (avoid || []).slice(), out = [], th = fs + 1;
    lines.forEach(function (l) { placed.push({x0: box.x0, x1: box.x1, y0: l.y - 1.5, y1: l.y + 1.5}); });
    function tw(s) { var n = 0, i; for (i = 0; i < s.length; i++) n += s.charCodeAt(i) > 0x2e7f ? fs : fs * 0.6; return n; }
    function free(b, hard) { return placed.every(function (p) { return (hard && p.soft) || b.x1 <= p.x0 || b.x0 >= p.x1 || b.y1 <= p.y0 || b.y0 >= p.y1; }); }
    lines.slice().sort(function (a, b) { return a.y - b.y; }).forEach(function (l) {
      var name = String(l.name), cut = name, maxw = box.x1 - box.x0 - 8;
      while (cut.length > 3 && tw(cut === name ? cut : cut + '…') > maxw) cut = cut.slice(0, -1);
      if (cut !== name) name = cut + '…';
      var wd = tw(name), right = l.side === 'r', n = Math.max(0, Math.floor((maxw - wd) / 24)), xs = [], best = null, hard, off, i, up, b;
      for (i = 0; i <= n; i++) xs.push(right ? box.x1 - 4 - wd - 24 * i : box.x0 + 4 + 24 * i);
      xs.push(right ? box.x0 + 4 : box.x1 - 4 - wd);
      function at(x, up, off) {
        return up ? {x0: x - 1, x1: x + wd + 1, y0: l.y - 3 - th - off, y1: l.y - 2 - off, up: 1} : {x0: x - 1, x1: x + wd + 1, y0: l.y + 2 + off, y1: l.y + 3 + th + off, up: 0};
      }
      for (off = 0; off <= 2 * th + 4 && !best; off += 2) {
        for (hard = 0; hard <= 1 && !best; hard++) {
          for (i = 0; i < xs.length && !best; i++) {
            for (up = 1; up >= 0 && !best; up--) {
              b = at(xs[i], up, off);
              if (b.y0 >= box.y0 - 6 && b.y1 <= box.y1 - 1 && free(b, hard)) best = b;
            }
          }
        }
      }
      if (!best) return;
      placed.push(best);
      out.push('<text class="reflab" x="' + (best.x0 + 1).toFixed(1) + '" y="' + (best.up ? best.y1 - 2 : best.y0 - 1 + fs).toFixed(1) + '" style="fill:var(' + l.col + ');font-size:' + fs
               + 'px;font-weight:600;paint-order:stroke;stroke:var(--surface);stroke-width:3px;stroke-linejoin:round">' + esc(name) + '</text>');
    });
    return out.join('');
  }"""

T = {"zh": {"h": "各任务随训练步数的变化", "list": "实验列表", "table": "数据表", "head": ("显示", "颜色", "模型", "大小"),
            "task": "任务", "metric": "指标", "colon": "：", "comma": "，",
            "at": "step {s}（{p} %）", "untested": "checkpoint 还没测",
            "empty": "{p}% 的回答是空的", "na": "{p}% 的回答读不出答案"},
      "en": {"h": "Each task over training steps", "list": "Experiment list", "table": "Data table", "head": ("Show", "Colour", "Model", "Size"),
             "task": "Task", "metric": "Metric", "colon": ": ", "comma": ", ",
             "at": "step {s} ({p} %)", "untested": "checkpoints not evaluated yet",
             "empty": "{p}% of the answers are empty", "na": "no answer can be read from {p}% of the answers"}}


def _e(s):
    return html.escape(str(s), quote=True)


def _pct(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def _note(empty, na, tx):
    """The hover text of a score whose task has many empty answers (empty, in %) or many answers no answer can be read from (na, in
    %), or "" - the facts only, see SHOW ALL."""
    out = []
    if isinstance(empty, (int, float)) and empty >= NOTE_EMPTY:
        out.append(tx["empty"].format(p=_pct(empty)))
    if isinstance(na, (int, float)) and na >= NOTE_NA:
        out.append(tx["na"].format(p=_pct(na)))
    return tx["comma"].join(out)


def _modules():
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import cosmos_eval_section as C
    import gen_eval_html as G
    return C, G


def baselines():
    """[{"code", "name": {"zh", "en"}, "light", "dark", "on", "size", "vals": {"alias|metric": (score %, stderr % or None)},
    "empty": {task: empty answers %, only from NOTE_EMPTY on}}], cached TTL s. The 59B derisk entry also has "curve" and "cempty"
    ({step: {task: empty answers %}}, the same for its curve's checkpoints)."""
    if _CACHE["v"] is not None and time.time() - _CACHE["t"] < TTL:
        return _CACHE["v"]
    C, G = _modules()
    res, css = C._load(), G.CSS + C.PROD_FAM_CSS

    def colour(var):                              # the report's value of a colour variable: the first one is light mode, the second dark
        if isinstance(var, tuple):                # PAGE_BASE gives the two colours themselves
            return var
        hexes = re.findall(r"(?<![\w-])" + re.escape(var) + r":(#[0-9a-fA-F]{3,8})", css)
        return (hexes[0], hexes[1] if len(hexes) > 1 else hexes[0]) if hexes else ("#898781", "#898781")
    entries = [(D59[0], D59[1], D59[2], True, D59[3])]
    page = {e[0] for e in PAGE_BASE}
    for code, name, col in G.DOWN_BASE:
        if code in page:                          # this page's own definition goes (name, colour, place)
            continue
        entries.append((code, {"zh": name, "en": name}, C.PROD_FAM.get(code, col), code in G.DOWN_BASE_ON,
                        G.REF_SIZE.get(code) or G.DOWN_SIZE.get(code, "")))
    at = {}                                       # after which code -> where the next one of PAGE_BASE goes (they keep their order)
    for code, name, col, after in PAGE_BASE:
        i = at.get(after)
        if i is None:
            i = next((k + 1 for k, e in enumerate(entries) if e[0] == after), len(entries))
        entries.insert(i, (code, {"zh": name, "en": name}, col, False, G.REF_SIZE.get(code) or G.DOWN_SIZE.get(code, "")))
        at[after] = i + 1
    exp_vals = {}
    try:
        _refs = (json.load(open(EXPORT_FILE)) or {}).get("references") or {}
    except (OSError, ValueError):
        _refs = {}
    _refs = merge_disk_refs(_refs)               # DISK_REFS: only what the export has no record / no downstream of its own
    for ename, code, name, col, after in EXPORT_BASE:
        rec = _refs.get(ename) or {}
        vals, emp = {}, {}
        for t in (rec.get("downstream") or {}).get("tasks") or []:
            for k, v in (t.get("report_metrics") or {}).items():
                if isinstance(v, (int, float)) and ":" in k:
                    a, m = k.split(":", 1)
                    se = t.get("stderr") if m == t.get("metric") else None
                    vals[f"{a}|{m}"] = (float(v), float(se) if isinstance(se, (int, float)) else None)
            if isinstance(t.get("empty"), (int, float)) and t["empty"] >= NOTE_EMPTY:
                emp[t.get("task")] = round(float(t["empty"]), 2)
        if not vals and not _new_recs(rec):       # 12-25: a reference with only AgenticPPL / ANPI (Ling-3.1-flash-base) is listed too
            continue
        exp_vals[code] = (vals, emp)
        i = next((k + 1 for k, e in enumerate(entries) if e[0] == after), len(entries))
        while i < len(entries) and entries[i][0] in exp_vals:      # several after the same one keep their order
            i += 1
        entries.insert(i, (code, {"zh": name, "en": name}, col, False, rec.get("model_size") or ""))
    # the KD teacher is labelled as such and goes last (user 11-23: "MiMo-V2.5-Pro-Base 也要标注teacher，而且放在表格最后"), as in the val_loss list
    entries = ([e for e in entries if e[0] != TEACHER[0]]
               + [(e[0], TEACHER[1], *e[2:]) for e in entries if e[0] == TEACHER[0]])
    def scores(r):
        """{"alias|metric": (score %, stderr % or None)} of one collected result: every score it has (SHOW ALL)."""
        vals = {}
        for ts in r.get("groups", {}).values():
            for t in ts:
                for m in t.get("metrics", []):
                    if isinstance(m.get("value"), (int, float)):
                        se = m.get("stderr")
                        vals[f'{m["alias"]}|{m["metric"]}'] = (m["value"] * 100, se * 100 if isinstance(se, (int, float)) else None)
        return vals

    def empties(r):
        """{task: empty answers %} of one collected result, the tasks from NOTE_EMPTY % on."""
        return {t["task"]: round(t["empty_frac"] * 100, 2) for ts in r.get("groups", {}).values() for t in ts
                if isinstance(t.get("empty_frac"), (int, float)) and t["empty_frac"] * 100 >= NOTE_EMPTY}
    out = []
    for code, name, col, on, size in entries:
        if code in exp_vals:                      # EXPORT_BASE: the scores are the export's
            light, dark = colour(col)
            out.append({"code": code, "name": name, "light": light, "dark": dark, "on": on, "size": size,
                        "vals": exp_vals[code][0], "empty": exp_vals[code][1]})
            continue
        r = res.get(code)
        if not r:
            continue                              # no result collected yet: not listed (as in the report)
        light, dark = colour(col)
        out.append({"code": code, "name": name, "light": light, "dark": dark, "on": on, "size": size, "vals": scores(r), "empty": empties(r)})
        if code == D59[0]:
            # 59B derisk along its training (user 11-23: "downstream 也加上 derisk 曲线"): every evaluated checkpoint of that run,
            # {"alias|metric": [[step, score %]]}; the page draws only the ones near the current run's progress (second tick box, off by default)
            curve, cempty = {}, {}
            for c2, r2 in res.items():
                m2 = re.match(re.escape(D59_RUN) + r"_iter(\d+)$", c2)
                if m2:
                    for k, (v, _) in scores(r2).items():
                        curve.setdefault(k, []).append([int(m2.group(1)), round(v, 4)])
                    cempty[int(m2.group(1))] = empties(r2)
            out[-1]["curve"] = {k: sorted(v) for k, v in curve.items()}
            out[-1]["cempty"] = cempty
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
    has and PROD_TABS does not list. [{"alias", "metrics": [metric, ...] (headline first), "vals": {baseline code: {metric: score %}},
    "facts": {baseline code: (empty answers %, answers without an extracted answer %)}}], the EXTRA_TASKS ones first in that order; the
    same list for every run, so the tasks are in the same order in every box (the Live curve relies on it). Every reference record
    gives its scores, whatever its validity (SHOW ALL). The checkpoints' scores are not here: downstream_tab reads them from the
    checkpoint records like any other task's."""
    C, _ = _modules()
    _z0_strict(ex)
    known = {a for _, _, _, keys in C.PROD_TABS for a, _ in keys}
    out = {}

    def see(t):
        alias = t.get("task")
        if not alias or alias in known:
            return None
        e = out.setdefault(alias, {"alias": alias, "metrics": [], "vals": {}, "facts": {}})
        pre = alias + ":"
        ms = [k[len(pre):] for k in (t.get("report_metrics") or {}) if k.startswith(pre)]
        for m in ([t["metric"]] if t.get("metric") in ms else []) + ms:
            if m not in e["metrics"]:
                e["metrics"].append(m)
        return e, pre, ms
    for r in (ex.get("references") or {}).values():
        for t in ((r.get("downstream") or {}).get("tasks") or []):
            got = see(t)
            if got:
                e, pre, ms = got
                e["vals"][_code(r)] = {m: t["report_metrics"][pre + m] for m in ms if isinstance(t["report_metrics"][pre + m], (int, float))}
                e["facts"][_code(r)] = (t.get("empty"), t.get("no_answer"))
    for r in (ex.get("runs") or {}).values():
        for c in (r.get("checkpoints") or {}).values():
            for t in ((c.get("downstream") or {}).get("tasks") or []):
                see(t)
    # the 59B derisk baseline (not a reference of the export): the extra tasks of the first 59B run's last checkpoint (12-07: its
    # zero-shot AIME, read from the result files by gen_prod_progress.add_z0_disk)
    dc = ((((ex.get("runs") or {}).get("59B_first") or {}).get("checkpoints") or {}).get(str(int(D59[0].rsplit("_iter", 1)[1]))) or {})
    for t in ((dc.get("downstream") or {}).get("tasks") or []):
        got = see(t)
        if got:
            e, pre, ms = got
            e["vals"][D59[0]] = {m: t["report_metrics"][pre + m] for m in ms if isinstance(t["report_metrics"][pre + m], (int, float))}
    for e in out.values():                        # zero-shot AIME: strict@1 is the headline (user 12-05), then pass@1, pass@32
        if e["alias"].endswith("_z0"):
            e["metrics"] = [m for m in Z0_ORDER if m in e["metrics"]]
    first = list(EXTRA_TASKS)
    return sorted((e for e in out.values() if e["metrics"]),
                  key=lambda e: (first.index(e["alias"]) if e["alias"] in first else len(first), e["alias"]))


def n_base():
    """How many scores the report's 36 tasks carry (66: some report 2 - 3 metrics)."""
    baselines()
    return sum(len(v) for k, v in (_CACHE.get("order") or {}).items() if k not in HIDE_TASKS) or 62


# A checkpoint's key of the export (or of gen_prod_progress.load_export's overlay) that says a job of its own runs these extra tasks
# for it, so their scores are expected before the first record exists
JOB_TASKS = {"gaokao": ("gaokao_bench_objective", "gaokao_bench_updates_objective"), "gaokao_subjective": ("gaokao_bench_subjective",)}


# 12-26 user "改成 79或80，AgenticPPL ANPI Code BPB 2026-10（8k/32k） 都算": the denominator also counts these 新指标 scores,
# AgenticPPL 1 (ppl), ANPI 1 (full-document BPB, its 3 metrics come from one run), Code BPB 2026-10 2 (8K + 32K): 76 + 4 = 80.
# Code BPB 2026-07 is not counted (it comes with the iso-doc run, no job of its own).
NEW_COUNTED = {"agentic_ppl": ("ppl",), "anpi_bpb": ("full_doc_bpb",), "code_bpb_2610": ("c10_8k", "c10_32k")}
N_NEW = sum(len(v) for v in NEW_COUNTED.values())


def n_new(recs):
    """How many of the counted 新指标 scores (NEW_COUNTED) the pseudo records recs (_new_recs) carry."""
    have = {k for t in recs or [] for k in (t.get("report_metrics") or {})}
    return sum(f"{a}:{m}" in have for a, ms in NEW_COUNTED.items() for m in ms)


def new_missing(recs):
    """The counted 新指标 scores recs lacks, as "task:metric" strings."""
    have = {k for t in recs or [] for k in (t.get("report_metrics") or {})}
    return [f"{a}:{m}" for a, ms in NEW_COUNTED.items() for m in ms if f"{a}:{m}" not in have]


def n_expected(c, base, extra, full=False):
    """How many scores one checkpoint's downstream evaluation has when complete (c = the checkpoint's dict of the export): the 66 of the
    36 tasks, plus the scores of the extra tasks this checkpoint is evaluated on - it has a record of the task, or a job of its own
    is listed for it (JOB_TASKS: GAOKAO runs as a separate job). A checkpoint with a GAOKAO job: 73; one without: 66.
    full=True (the checkpoint is still on disk): every task counts, 66 + 7 + 3 = 76 (user 11-26: "所以到底全部测完，是多少，66 73 还是 76",
    then "有些checkpoint已经删除了，就测了66分母就是66 / 其他的要补齐76"): only a deleted checkpoint keeps the count of what it was tested on."""
    if full:
        return base + sum(len(e["metrics"]) for e in extra or []) + N_NEW
    have = {t.get("task") for t in (c.get("downstream") or {}).get("tasks") or []}
    for k, names in JOB_TASKS.items():
        if c.get(k) and not str((c.get(k) or {}).get("state") or "").startswith("not planned"):      # a pack the export marks "not planned" is not expected
            have.update(names)
    return base + sum(len(e["metrics"]) for e in extra or [] if e["alias"] in have) + n_new(_new_recs(c))


def ref_facts(ex):
    """{baseline code: {task: (answers without an extracted answer %, {"alias:metric": score %})}}: what the export counted for the
    reference models and for the checkpoints of the first 59B run (= the 59B derisk baseline and its curve; the report's results,
    where the baselines' scores of the 36 tasks come from, carry the share of empty answers but not this one). The scores are there
    so that the share is only attached to a baseline number the export has too (a row the export re-tested or rescored may differ
    from the report's, and then its share says nothing about the report's number)."""
    out = {}

    def add(code, tasks):
        for t in tasks or []:
            if isinstance(t.get("no_answer"), (int, float)):
                out.setdefault(code, {})[t.get("task")] = (t["no_answer"], t.get("report_metrics") or {})
    for r in (ex.get("references") or {}).values():
        add(_code(r), (r.get("downstream") or {}).get("tasks"))
    for st, c in (((ex.get("runs") or {}).get("59B_first") or {}).get("checkpoints") or {}).items():
        add(f"{D59_RUN}_iter{int(st):07d}", (c.get("downstream") or {}).get("tasks"))
    return out


def _run_score(t, alias, metric):
    """(score %, stderr % or None) of one export task record, or (None, None) when the record has no such score. Every score there
    is, whatever the record's validity or its share of empty answers (SHOW ALL)."""
    if not t:
        return None, None
    v = (t.get("report_metrics") or {}).get(f"{alias}:{metric}")
    if v is None and t.get("metric") == metric:
        v = t.get("value")
    if not isinstance(v, (int, float)):
        return None, None
    se = t.get("stderr") if t.get("metric") == metric and isinstance(t.get("stderr"), (int, float)) else None
    return float(v), se


def downstream_tab(key, short, cks, lang, total, derisk=True, live=None, extra=None, facts=None, on_disk=None, ex=None):
    """live = (the other run's tab key, its row name, its model size) or None: the row "<other run> Live" under 59B derisk in the list
    (user 11-23: "在59B derisk 下面 挂多一个 461B/59B Live 只有右面的一个checkbox，default off"); ticked, the other run's own checkpoints
    inside the chart's x range are drawn in bright green. Its points are the other run's box data on the same page, nothing is copied.
    extra = extra_tasks(export): the tasks outside the report's 36 (EXTRA_TASKS). facts = ref_facts(export): the baselines' shares of
    answers without an extracted answer (for the hover texts, see SHOW ALL)."""
    C, _ = _modules()
    tx = T[lang]
    facts = facts or {}

    def rate(m):                                  # a rate (no answer / not attempted), not a score: it is the share itself, no hover note
        return m.split(",")[0] in C.RATES

    def run_note(t, m):
        """The hover text of a checkpoint's score from its export record t (metric m), or ""."""
        return "" if not t or rate(m) else _note(t.get("empty"), t.get("no_answer"), tx)

    def ref_note(code, task, a2, m2, v, empty):
        """The same for a baseline's score v of the report's results (task's metric a2 / m2; empty = the task's empty answers % there):
        the export's share of answers without an extracted answer is attached when the export has the same number."""
        if rate(m2) or not isinstance(v, (int, float)):
            return ""
        na, rm = (facts.get(code) or {}).get(task) or (None, {})
        x = rm.get(f"{a2}:{m2}")
        return _note(empty, na if isinstance(x, (int, float)) and abs(x - v) < 0.06 else None, tx)
    ds = []
    for st, c in cks:                             # a checkpoint with downstream scores or a 新指标 (the 461B has AgenticPPL at steps without downstream)
        nr = _new_recs(c)
        if c.get("downstream") or nr:
            ds.append((int(st), dict(c.get("downstream") or {}, _new=nr)))
    if not ds:
        return ""
    nref = new_ref_vals(ex) if ex else {}
    extra = extra or []
    refs = [r for r in baselines() if derisk or (r["code"] != D59[0] and not PUBLIC_HIDE_REF.match(r["name"]["en"]))]   # derisk=False: the public page, without the 59B derisk reference and Mimi / Momo (user 12-17)
    order = _CACHE.get("order") or {}
    n_scores = sum(len(v) for k, v in order.items() if k not in HIDE_TASKS) or 62      # the 36 tasks' 66 scores less the 4-shot AIME (12-05)
    tot = {int(st): n_expected(c, n_scores, extra, full=bool(on_disk and on_disk(int(st)))) for st, c in cks}   # 76; a deleted checkpoint: what it was tested on
    base = next((r for r in refs if r["code"] == BASE), None)
    # the table's last column is ONE baseline, picked from a dropdown in its header (user 11-24: "表格的最后一列，搞个dropdown，让我们可以换
    # baseline"); default the Base model. Every baseline's cell is in the page (td[data-b] = its index in refs, hidden but the picked one).
    # The dropdown has its own class (.dbase), NOT .dpast: the first version carried both, the earlier-checkpoint dropdown's script
    # then treated it as one of its own and hid every cell of the earlier-checkpoint column (user: "分数不见了")
    bdef = next((i for i, r in enumerate(refs) if r["code"] == BASE), 0)
    bname = {tn: (b[1], (vz if lang == "zh" else ve)) for b in C.BENCH for tn, vz, ve in b[4]}
    # the table shows 1 + 5 checkpoint columns: the latest 5 that have a score, and before them ONE column with a dropdown that picks any
    # earlier checkpoint; it opens on the NEWEST of those, the one that just fell out of the five (user 11-24: "第一列dropdown放最新的
    # 没有进入列的"; the same message asked for 3 columns, an hour later: "还是中间挂5列吧"). Every earlier checkpoint's cells are in the
    # page (td[data-st], hidden but the picked one).
    def n_done(d):
        return sum(n_scores_of(t) for t in d.get("tasks") or []) + n_new(d.get("_new"))
    scored = [(st, d) for st, d in ds if n_done(d)]
    latest, past = scored[-5:], scored[:-5]
    past0 = past[-1][0] if past else None
    ncol = 2 + (1 if past else 0) + len(latest) + 1
    tasks, cats, grids, rows = [], [], [], []

    def rec_of(d, alias):
        return next((t for t in (d.get("tasks") or []) + (d.get("_new") or []) if t.get("task") == alias), None)

    def emit(cells, alias, metric, title, sub, tmetrics, refv, refc, basev, basen, note=False, mfmt=None):
        """One task: its chart cell (the headline metric against the training step) and its table rows (every metric of the task).
        tmetrics = [(alias2, metric2, label)], the headline first; refv(r) = baseline r's headline score % or None; refc(r) = its curve
        [[step, score]] or [[step, score, hover note]] or None; basev(r, alias2, metric2) = baseline r's score % or None (the table's last
        column); basen(r, alias2, metric2, score) = that score's hover note or ""; note = say so in the title when no checkpoint of this
        run has a score. A point is [step, score] or [step, score, hover note] (SHOW ALL: the shares of empty answers / answers without
        an extracted answer). mfmt(metric) = (decimals, lower is better, full colour at) for the 新指标; default (1, a rate, the page's)."""
        def fmt(m):
            return mfmt(m) if mfmt else (1, m.split(",")[0] in C.RATES, None)
        hd = fmt(metric)[0]
        pts = []
        for st, d in ds:
            t = rec_of(d, alias)
            v = _run_score(t, alias, metric)[0]
            if v is not None:
                nt = run_note(t, metric)
                pts.append([st, round(v, 4)] + ([nt] if nt else []))
        # the title carries the latest score only: no Δ anywhere on this page (user 11-23: "全程不要delta")
        head = ""
        if pts:
            tip = f' title="{_e(pts[-1][2])}"' if len(pts[-1]) > 2 else ""
            head = f' <b style="margin-left:4px"{tip}>{pts[-1][1]:.{hd}f}</b>'
        if note and not pts:
            sub = f'{sub}{tx["comma"]}{tx["untested"]}'
        rv = [refv(r) for r in refs]
        rn = [basen(r, alias, metric, v) or None for r, v in zip(refs, rv)]
        i = len(tasks)
        tasks.append({"pts": [p[:1] + [round(p[1], max(4, hd + 1))] + p[2:] for p in pts],
                      "r": [round(x, max(4, hd + 1)) if isinstance(x, (int, float)) else None for x in rv], "c": [refc(r) for r in refs]})
        if hd != 1:
            tasks[-1]["d"] = hd                   # decimals of this chart's numbers (the 新指标)
        if any(rn):
            tasks[-1]["n"] = rn                   # the baselines' hover notes (the dashed lines), only for a task that has one
        cells.append(f'<div class="tk-cell"><div class="tk-t">{_e(title)} <span>{_e(sub)}</span>{head}</div><div class="dsvg" data-i="{i}"></div></div>')
        # the table has every score of the task (user 11-23: "我们downstream不是66个分数吗？为什么36?"), but shows ONE metric per task: the
        # metric cell is a dropdown of the task's metrics (default the headline) and only the picked metric's row is visible (user
        # 11-24: "指标也变成dropdown吧，这样一个benchmark可以看一个分数，不用看全部"). tr[data-t] = the task, tr[data-m] = which metric.
        rec = {st: rec_of(d, alias) for st, d in scored}
        for j, (a2, m2, lab) in enumerate(tmetrics):
            md, mlo, mfull = fmt(m2)
            # a checkpoint's cell carries its value (td.dv, data-v): the page writes the difference to the baseline picked in the last
            # column behind the score and colours the cell (user 11-24: "前面的行，跟着baseline选择，后面(写出delta)，然后好的satruate to
            # 绿色，差的saturete to 红色"). data-lo on the row: a rate where lower is better (no answer, not attempted).
            # a cell's title = the shares of empty answers / answers without an extracted answer (hover only, nothing visible)
            def cell(st, attr=""):
                v = _run_score(rec[st], a2, m2)[0]
                if v is None:
                    return f"<td{attr}>-</td>"
                nt = run_note(rec[st], m2)
                return f'<td{attr} class="dv" data-v="{v:.{md + 3}f}"' + (f' title="{_e(nt)}"' if nt else "") + f">{v:.{md}f}</td>"

            def bcell(i, r):
                v = basev(r, a2, m2)
                if not isinstance(v, (int, float)):
                    return f'<td data-b="{i}"{"" if i == bdef else " hidden"}>-</td>'
                nt = basen(r, a2, m2, v)
                return f'<td data-b="{i}"{"" if i == bdef else " hidden"} data-v="{v:.{md + 3}f}"' + (f' title="{_e(nt)}"' if nt else "") + f">{v:.{md}f}</td>"
            lo = (' data-lo="1"' if mlo else "") + (f' data-dec="{md}"' if md != 1 else "") + (f' data-full="{mfull:g}"' if mfull else "")
            mcell = (_e(lab) if len(tmetrics) == 1 else
                     '<select class="dmet">' + "".join(f'<option value="{k}"{" selected" if k == j else ""}>{_e(l2)}</option>'
                                                       for k, (_, _, l2) in enumerate(tmetrics)) + "</select>")
            rows.append(f'<tr data-t="{_e(alias)}" data-m="{j}"{"" if j == 0 else " hidden"}{lo}><td class="l">{_e(title)}</td><td class="l">{mcell}</td>'
                        + "".join(cell(st, f' data-st="{st}"' + ("" if st == past0 else " hidden")) for st, _ in past)
                        + "".join(cell(st) for st, _ in latest)
                        + ("".join(bcell(i, r) for i, r in enumerate(refs)) or "<td>-</td>") + "</tr>")

    def mlab(m):
        return EXTRA_METRIC.get(m, (m, m))[0 if lang == "zh" else 1]
    for ckey, nz, ne, keys in C.PROD_TABS:
        cats.append((ckey, nz if lang == "zh" else ne))
        cells = []
        rows.append(f'<tr class="dcat"><td class="l" colspan="{ncol}">{_e(nz if lang == "zh" else ne)}</td></tr>')
        for alias, metric in keys:
            if alias in HIDE_TASKS:                # 4-shot AIME: off the page from 12-05 (zero-shot instead, an extra task of "math")
                continue
            disp, var = bname.get(alias, (alias, ""))
            emit(cells, alias, metric, disp + (f" {var}" if var else ""), C._mname(alias, metric, lang),
                 [(a2, m2, C._mname(a2, m2, lang) + ("" if a2 == alias else f" · {a2}"))
                  for a2, m2 in [(alias, metric)] + [am for am in order.get(alias, []) if am != (alias, metric)]],
                 lambda r, k=f"{alias}|{metric}": (r["vals"].get(k) or (None,))[0],
                 lambda r, k=f"{alias}|{metric}", alias=alias, metric=metric: [
                     [s2, v2] + ([n2] if n2 else []) for s2, v2 in (r.get("curve") or {}).get(k) or []
                     for n2 in [ref_note(f"{D59_RUN}_iter{s2:07d}", alias, alias, metric, v2, ((r.get("cempty") or {}).get(s2) or {}).get(alias))]] or None,
                 lambda r, a2, m2: (r["vals"].get(f"{a2}|{m2}") or (None,))[0],
                 lambda r, a2, m2, v, alias=alias: ref_note(r["code"], alias, a2, m2, v, (r.get("empty") or {}).get(alias)))
        for e in extra:
            cat, etitle, evar = EXTRA_TASKS.get(e["alias"], (C.PROD_TABS[-1][0], e["alias"], ""))
            if cat != ckey:
                continue
            evar = evar if isinstance(evar, str) else evar[0 if lang == "zh" else 1]
            emit(cells, e["alias"], e["metrics"][0], etitle + (f" {evar}" if evar else ""), mlab(e["metrics"][0]),
                 [(e["alias"], m2, mlab(m2)) for m2 in e["metrics"]],
                 lambda r, e=e: (e["vals"].get(r["code"]) or {}).get(e["metrics"][0]),
                 lambda r: None,
                 lambda r, a2, m2, e=e: (e["vals"].get(r["code"]) or {}).get(m2),
                 lambda r, a2, m2, v, e=e: "" if rate(m2) else _note(*(e["facts"].get(r["code"]) or (None, None)), tx), note=True)
        grids.append(f'<div class="tk-grid dsgrid" data-cat="{ckey}">{"".join(cells)}</div>')
    # 新指标 (12-05): AgenticPPL and ANPI white-box, the last category
    cats.append(("new", "新指标" if lang == "zh" else "New metrics"))
    cells = []
    rows.append(f'<tr class="dcat"><td class="l" colspan="{ncol}">{_e("新指标" if lang == "zh" else "New metrics")}</td></tr>')
    li = 0 if lang == "zh" else 1
    for nalias, ntitle, nms in NEW_TASKS:
        emit(cells, nalias, nms[0], ntitle, NEW_METRIC[nms[0]][li], [(nalias, m2, NEW_METRIC[m2][li]) for m2 in nms],
             lambda r, k=f"{nalias}|{nms[0]}": (nref.get(r["code"]) or {}).get(k),
             lambda r: None,
             lambda r, a2, m2: (nref.get(r["code"]) or {}).get(f"{a2}|{m2}"),
             lambda r, a2, m2, v: "", note=True,
             mfmt=lambda m: NEW_METRIC[m][2:5])
        if derisk and nalias == "agentic_ppl" and cells and cells[-1].endswith("</div>"):      # the footnote (user 12-11 "搞个注脚就好了"); it names Mimi / Momo: not on the public page
            cells[-1] = cells[-1][:-6] + f'<div class="tk-foot" style="font-size:11px;opacity:.7;margin-top:4px;line-height:1.4">{_e(AGPPL_FOOT[li])}</div></div>'
    grids.append(f'<div class="tk-grid dsgrid" data-cat="new">{"".join(cells)}</div>')
    last = max((p[0] for t in tasks for p in t["pts"]), default=max(st for st, _ in ds))
    xmax = max(10000, math.ceil(last * 1.06 / 5000) * 5000)
    data = {"short": short, "total": total, "xmax": xmax, "last": last, "at": tx["at"], "colon": tx["colon"], "comma": tx["comma"],
            "live": ({"run": live[0], "name": live[1]} if live else None), "full": DELTA_FULL,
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
    q = (len(lrows) + 3) // 4      # 12-04 user: "实验列表 变4列，字体变小" -> four tables side by side (.cols4, smaller type; CSS in the main page)
    lst = (f'<h3>{tx["list"]}</h3><div class="card"><div class="cols4">'
           + "".join(f'<div class="scroll"><table class="full"><thead><tr>{head}</tr></thead><tbody>{"".join(lrows[k * q:(k + 1) * q])}</tbody></table></div>'
                     for k in range(4) if lrows[k * q:(k + 1) * q])
           + "</div></div>")
    thead = (f'<th class="l">{tx["task"]}</th><th class="l">{tx["metric"]}</th>'
             + ('<th><select class="dpast">' + "".join(f'<option value="{st}"{" selected" if st == past0 else ""}>step {st:,} · {n_done(d)}/{tot.get(st, n_scores)}</option>'
                                                       for st, d in past) + "</select></th>" if past else "")
             + "".join(f'<th>step {st:,}<br><span class="muted small">{n_done(d)}/{tot.get(st, n_scores)}</span></th>' for st, d in latest)
             + ('<th><select class="dbase">' + "".join(f'<option value="{i}"{" selected" if i == bdef else ""}>{_e(r["name"][lang])}</option>'
                                                             for i, r in enumerate(refs)) + "</select></th>" if refs else "<th>-</th>"))
    # no sentence above the table: the one that explained the brackets and the colours (and, for an hour, the "*") was deleted on the
    # user's word (11-25: "删除，废话"). Do not put an explaining line back.
    # the number columns share the width evenly: the dropdown column, the checkpoints and the baseline column (user 11-24: "后面
    # baseline这列能否和前面宽度平均下"; the baseline column had taken the width of the longest name in its dropdown). Fixed layout:
    # the two name columns get 12 % and 13 % (user 11-24: "可以吧前面表头压缩些"; 15 % and 17 % before), the rest is split.
    ndata = (1 if past else 0) + len(latest) + 1
    cols = '<colgroup><col style="width:12%"><col style="width:13%">' + f'<col style="width:{75 / ndata:.2f}%">' * ndata + "</colgroup>"
    table = (f'<h3>{tx["table"]}</h3><div class="card"><div class="scroll"><table class="full dtab">{cols}<thead><tr>{thead}</tr></thead>'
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
.tk-grid { display:grid; grid-template-columns:repeat(3, minmax(0, 1fr)); gap:14px 18px; margin:10px 0 4px; }
@media (max-width:900px) { .tk-grid { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
@media (max-width:560px) { .tk-grid { grid-template-columns:1fr; } }
.tk-cell .tk-t { font-size:12.5px; font-weight:600; line-height:1.3; } .tk-cell .tk-t span { font-weight:400; color:var(--fg2); }
.tk-leg { display:flex; flex-wrap:wrap; gap:4px 18px; font-size:12.5px; color:var(--fg2); margin:0 0 2px; }
.tk-leg span { display:inline-flex; align-items:center; gap:6px; white-space:nowrap; }
.dsvg svg { display:block; } .dsvg svg text { font-variant-numeric:tabular-nums; }
tr.dcat td { font-weight:600; color:var(--fg); padding-top:12px; }
.dtab { table-layout:fixed; min-width:1040px; } .dtab th, .dtab td { overflow:hidden; text-overflow:ellipsis; } .dtab td.l { white-space:normal; }
.dtab select { width:100%; min-width:0; }
.dv { white-space:nowrap; } .dv .dd { font-size:11px; color:var(--fg2); }
.dpast, .dbase, .dmet { font:inherit; font-size:12px; font-weight:600; padding:2px 4px; border:1px solid var(--border); border-radius:6px; background:var(--surface); color:var(--fg); }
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
    // the metric shown for each task: one choice for every run's table ({task: index of the metric}); a task nobody touched shows the
    // page's default, its headline metric. A remembered index that the task no longer has falls back to the default too.
    try { S.met = JSON.parse(sessionStorage.getItem('dmet')) || {}; } catch (e) { S.met = {}; }
    S.applyMet = function () {
      S.boxes.forEach(function (box) {
        var rows = box.querySelectorAll('tr[data-t]'), have = {};
        rows.forEach(function (r) { have[r.dataset.t + '|' + r.dataset.m] = 1; });
        rows.forEach(function (r) {
          var want = S.met[r.dataset.t];
          if (want === undefined || !have[r.dataset.t + '|' + want]) want = '0';
          r.hidden = r.dataset.m !== String(want);
        });
      });
    };
    // the baseline of the table's last column: one choice for every run's table, kept by the baseline's code
    try { S.base = sessionStorage.getItem('dbase') || null; } catch (e) { S.base = null; }
    S.applyBase = function () {
      S.boxes.forEach(function (box) {
        var sl = box.querySelector('.dbase'), i = -1;
        if (!sl) return;
        box._d.refs.forEach(function (r, k) { if (r.code === S.base) i = k; });
        if (i < 0) i = Number(sl.value); else sl.value = String(i);
        box.querySelectorAll('td[data-b]').forEach(function (td) {
          td.hidden = td.dataset.b !== String(i);
          if (!td.hidden) S.delta(td, box._d.full || 10);
        });
      });
    };
    // one row of the table: behind every checkpoint's score the difference to the baseline cell that is shown (bc), and the cell's
    // colour - green where the checkpoint is better, red where it is worse, full at `full` points (a rate where lower is better
    // counts the other way: tr[data-lo]). A row without a baseline number, or a cell without a score, keeps its plain text.
    S.delta = function (bc, full) {
      var row = bc.parentNode;
      if (!row || !row.querySelectorAll) return;
      var b = bc.dataset.v === undefined ? NaN : Number(bc.dataset.v), lo = row.dataset && row.dataset.lo === '1';
      var nd = row.dataset && row.dataset.dec ? Number(row.dataset.dec) : 1;      // 新指标: their own decimals and colour scale
      if (row.dataset && row.dataset.full) full = Number(row.dataset.full);
      row.querySelectorAll('td.dv').forEach(function (c) {
        var v = Number(c.dataset.v), d = v - b;
        if (!isFinite(b) || !isFinite(v)) { c.innerHTML = isFinite(v) ? v.toFixed(nd) : '-'; c.style.background = ''; return; }
        var shown = Number(d.toFixed(nd)), good = lo ? shown < 0 : shown > 0, a = Math.min(Math.abs(shown) / full, 1);
        c.innerHTML = v.toFixed(nd) + ' <span class="dd">(' + (shown > 0 ? '+' : shown < 0 ? '\u2212' : '') + Math.abs(shown).toFixed(nd) + ')</span>';
        c.style.background = shown === 0 ? '' : 'rgba(' + (good ? '12,163,12,' : '208,59,59,') + (0.08 + 0.52 * a).toFixed(3) + ')';
      });
    };
    try { S.cat = sessionStorage.getItem('dcat'); } catch (e) {}
    try { S.saved = JSON.parse(sessionStorage.getItem('drefs')) || {}; } catch (e) { S.saved = {}; }
    S.esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
    // one small chart, as the report's _mini: pts = [[step, score]], refs = [{v, col}] (dashed); y range holds the points and the lines
    // curves = [{name, col, pts}]: another run's nearby checkpoints, a thin line with small dots; xmax = the x range of this box's charts
    S.mini = function (pts, refs, D, xmax, curves, vd) {
      vd = vd || 1;                                  // decimals of the numbers (the 新指标 have 3 - 4)
      // canvas 400 x 190 (300 x 178 while the grid had 4 per row): with 3 per row a chart is a third wider on screen, and on the old
      // canvas everything, the axis numbers included, was scaled up with it (user 11-24: "坐标轴数字都太大了"). On the wider canvas
      // text and lines are as large on screen as they were with 4 per row.
      // The latest value's number always sits to the RIGHT of the last point; the right margin is as wide as the number needs. (Until
      // 11-25 it moved to the upper left of the point when the right side was too narrow, on top of the earlier points of the same
      // curve - it then read as another point's number; found on the val_loss small charts, user: "2.1073 分的位置是不是放错了".)
      var lab = pts.length ? pts[pts.length - 1][1].toFixed(vd) : '';
      var w = 400, h = 190, ml = 30, mr = Math.max(14, Math.ceil(lab.length * 6.9) + 12), mt = 10, mb = 22, o = [], i, x;
      var vals = pts.map(function (p) { return p[1]; }).concat(refs.map(function (r) { return r.v; }));
      curves.forEach(function (c) { c.pts.forEach(function (p) { vals.push(p[1]); }); });
      var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals), pad = Math.max((hi - lo) * 0.12, 0.6 * Math.pow(10, 1 - vd));
      var l2 = lo - pad, h2 = hi + pad, span = Math.max(h2 - l2, 1e-9), st = 50;
      [0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50].some(function (c) { if (span / c <= 3) { st = c; return true; } return false; });
      var a = Math.floor(l2 / st + 1e-9) * st, k = Math.max(Math.ceil((h2 - a) / st - 1e-9), 1), y0 = a, y1 = a + st * k, dec = 0;
      while (dec < 4 && Math.abs(Number(st.toFixed(dec)) - st) > 1e-9) dec++;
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
      // baselines whose lines land within 2.5 px of each other share the line: their dashes take turns (12-06: GSM8K NeMo, derisk
      // 89.01 and Qwen3-30B-A3B Base 88.93 - the later line covered the derisk one, user: "GSM8k chart上面我看不到绿线")
      var grp = refs.map(function (r, j) {
        var near = refs.filter(function (q) { return Math.abs(Y(q.v) - Y(r.v)) < 2.5; });
        return [near.length, near.indexOf(r)];
      });
      refs.forEach(function (r, j) {
        var n = grp[j][0], da = n > 1 ? '5 ' + (6 * n - 5) + '" stroke-dashoffset="' + (-6 * grp[j][1]) : '5 4';
        o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(r.v).toFixed(1) + '" y2="' + Y(r.v).toFixed(1) + '" stroke="var(' + r.col + ')" stroke-width="1.1" stroke-dasharray="' + da + '"><title>'
               + S.esc(r.name) + D.colon + r.v.toFixed(vd) + (r.note ? D.comma + S.esc(r.note) : '') + '</title></line>');
      });
      curves.forEach(function (c) {
        if (c.pts.length > 1) {
          o.push('<path d="' + c.pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
                 + '" fill="none" stroke="var(' + c.col + ')" stroke-width="1.1" stroke-linejoin="round"/>');
        }
        c.pts.forEach(function (p) {
          o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="1.6" fill="var(' + c.col + ')" stroke="var(--surface)" stroke-width="0.6"><title>'
                 + S.esc(c.name) + ' · step ' + p[0].toLocaleString('en-US') + D.colon + p[1].toFixed(vd) + (p[2] ? D.comma + S.esc(p[2]) : '') + '</title></circle>');
        });
      });
      if (pts.length > 1) {
        o.push('<path d="' + pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
               + '" fill="none" stroke="var(--muted)" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/>');
      }
      pts.forEach(function (p, j) {                 // newer checkpoints darker (closer to the text colour), as in the report
        var pc = pts.length > 1 ? 30 + 70 * j / (pts.length - 1) : 100;
        o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="2" style="fill:color-mix(in oklab, var(--fg) ' + pc.toFixed(0)
               + '%, var(--surface))" stroke="var(--surface)" stroke-width="1.3"><title>' + S.esc(D.at.replace('{s}', p[0].toLocaleString('en-US')).replace('{p}', (100 * p[0] / D.total).toFixed(2)))
               + D.colon + p[1].toFixed(vd) + (p[2] ? D.comma + S.esc(p[2]) : '') + '</title></circle>');
      });
      // every ticked baseline is named at the right end of its line, with its score (user 12-10: "这些baseline dash line分数，在右侧放个
      // 模型名字和分数"; font halved the same day: "这个新加的legard字体弄小一半", 10 -> 5 px, then "字体 x1.5" -> 7.5 px,
      // with thinner lines and smaller dots: "线搞细一点，点搞小一点"); a trailing "(...)" of the name stays in the legend and the hover text. Lines less than 9 px apart form a group
      // whose labels are stacked in the lines' order just above the group (below it where the latest score's number, a point or the
      // chart's top is in the way); a label never has another group's line between itself and its own line.
      var occ = [], dots = [], xr = w - mr - 2;
      pts.forEach(function (p) { dots.push([X(p[0]) - 3, Y(p[1]) - 3, X(p[0]) + 3, Y(p[1]) + 3]); });
      curves.forEach(function (c) { c.pts.forEach(function (p) { dots.push([X(p[0]) - 2.2, Y(p[1]) - 2.2, X(p[0]) + 2.2, Y(p[1]) + 2.2]); }); });
      if (pts.length) {
        var lp = pts[pts.length - 1];
        o.push('<text x="' + (X(lp[0]) + 8).toFixed(1) + '" y="' + (Y(lp[1]) + 4).toFixed(1) + '" text-anchor="start"'
               + ' style="fill:var(--fg);font-size:11.5px;font-weight:600;paint-order:stroke;stroke:var(--surface);stroke-width:3px;stroke-linejoin:round">' + lab + '</text>');
        occ.push([X(lp[0]) + 6, Y(lp[1]) - 5, X(lp[0]) + 10 + lab.length * 6.9, Y(lp[1]) + 6]);
      }
      function hit(b, list) { return list.some(function (q) { return b[0] < q[2] && q[0] < b[2] && b[1] < q[3] && q[1] < b[3]; }); }
      function box(y, tw) { return [xr - tw - 1, y - 6, xr + 1, y + 1.5]; }
      var rs = refs.slice().sort(function (p, q) { return q.v - p.v; }), lines = rs.map(function (r) { return Y(r.v); }), cl = [];
      rs.forEach(function (r) { var g = cl[cl.length - 1]; if (g && Y(r.v) - Y(g[g.length - 1].v) < 9) g.push(r); else cl.push([r]); });
      cl.forEach(function (g) {
        var n = g.length, yt = Y(g[0].v), yb = Y(g[n - 1].v);
        var ts = g.map(function (r) { return [String(r.name).replace(/\s*[（(][^（）()]*[）)]\s*$/, ''), r.v.toFixed(vd)].join(' '); });
        var tws = ts.map(function (t) { var s = 0; for (var c = 0; c < t.length; c++) s += t.charCodeAt(c) > 0x2e80 ? 7.5 : 4.4; return s; });
        var up = g.map(function (r, i) { return yt - 3 - 8.5 * (n - 1 - i); }), dn = g.map(function (r, i) { return yb + 8.5 + 8.5 * i; });
        function ok(ys, avoid) {
          var lo = Math.min.apply(null, ys) - 6, hi = Math.max.apply(null, ys) + 1.5;
          if (lo < mt - 4 || hi > h - mb - 1) return false;
          if (lines.some(function (y) { return y > Math.min(lo, yt) && y < Math.max(hi, yb) && (y < yt - 0.01 || y > yb + 0.01); })) return false;
          return !ys.some(function (y, i) { return hit(box(y, tws[i]), avoid); });
        }
        var ys = [[up, occ.concat(dots)], [dn, occ.concat(dots)], [up, occ], [dn, occ]].filter(function (c) { return ok(c[0], c[1]); }).map(function (c) { return c[0]; })[0] || up;
        g.forEach(function (r, i) {
          occ.push(box(ys[i], tws[i]));
          o.push('<text x="' + xr + '" y="' + ys[i].toFixed(1) + '" text-anchor="end" style="fill:var(' + r.col + ');font-size:7.5px;font-weight:600;paint-order:stroke;stroke:var(--surface);stroke-width:2.2px;stroke-linejoin:round"><title>'
                 + S.esc(r.name) + D.colon + r.v.toFixed(vd) + (r.note ? D.comma + S.esc(r.note) : '') + '</title>' + S.esc(ts[i]) + '</text>');
        });
      });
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
        D.refs.forEach(function (r, i) { if (S.on[r.code] && typeof t.r[i] === 'number') refs.push({v: t.r[i], col: '--dsr' + i, name: r.name, note: t.n ? t.n[i] : null}); });
        if (!t.pts.length && !refs.length) { cell.innerHTML = ''; return; }        // nothing to draw: no checkpoint score and no ticked baseline has one
        cell.innerHTML = S.mini(t.pts, refs, D, xmax, near[j] || [], t.d);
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
    box.querySelectorAll('.dbase').forEach(function (sl) {
      sl.onchange = function () {
        var r = box._d.refs[Number(sl.value)];
        S.base = r ? r.code : null;
        try { sessionStorage.setItem('dbase', S.base || ''); } catch (e) {}
        S.applyBase();
      };
    });
    box.querySelectorAll('.dmet').forEach(function (sl) {
      sl.onchange = function () {
        var row = sl.parentNode.parentNode, pick = sl.value;
        sl.value = row.dataset.m;                    // this row's own dropdown goes back to its own metric: the row is about to be hidden
        S.met[row.dataset.t] = pick;
        try { sessionStorage.setItem('dmet', JSON.stringify(S.met)); } catch (e) {}
        S.applyMet();
      };
    });
    S.boxes.push(box);
  });
  S.applyMet();
  S.applyBase();
  S.draw();
})();
"""

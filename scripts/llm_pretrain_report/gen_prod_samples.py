#!/usr/bin/env python3
"""reports_xx/gen_prod_samples.py - the sample files behind the "downstream 测试样本" sub-tab of prod_progress.html
(prod_samples_tab.py draws the tab; gen_prod_progress.py embeds prod_samples/index.json).

User 2026-11-24 19:5x: "另外downstream测试样本，准备一个新的tab ... 几个dropdown，让我们选择哪个benchmark哪个题，然后回答是什么 ... 最上面是两个
dropdown，一个是我们的模型列表，一个是baseline模型列表，两列的形式，展示我们和baseline回答的区别".

What it writes, all under reports_xx/prod_samples/ (a real directory: the report server refuses a link that leaves reports_xx):
    index.json                the tasks (benchmark files) in the page's order and, per model, which of them it has
    q/<task>.json             the questions of one task: {"pre": the few-shot text every prompt starts with, "docs": [{"id", "q": the rest
                              of the prompt, "t": the reference answer, "h": prompt hash}]}; from the newest of our checkpoints
    m/<model>/<task>.json     one model's answers: {"docs": {id: {"h", "r": [answer texts, at most MAXR], "n": answers in all, "f": what
                              the task's filter extracted, "m": {metric: value}, "pts": {metric: [points earned, possible]}, "fin": finish
                              reason, "tok": tokens}}}. Which metric says right / wrong is the page's choice (index.json gives each task
                              "p" = the name of the page's headline metric of the task; prod_samples_tab.py's primary())
Only the first N documents of a task are kept (N = 100): the page picks a question from a dropdown, the full files are 47 MB
compressed per checkpoint. A text longer than CAP characters is cut (the cut is marked).

Where the answers come from (read only):
    our checkpoints   runs/cosmos_eval_downstream/_runs/<RUN>_iter<7 digits>/generations/<task>.jsonl.gz (cosmos_eval/export_generations.py:
                      doc_id, prompt_hash, prompt, target, generations[{text, finish_reason, tokens, scored}], filtered, metrics), plus
                      the GAOKAO runs of the same checkpoint (_runs/GAOKAO_<name>, _runs/GAOKAOSUBJ_<name>)
    baselines         runs/cosmos_eval_downstream/baseline/<CODE>/breakdowns/<task>/samples_<subtask>.jsonl (lm-eval's samples files of the
                      numbers of record: doc_id, resps, filtered_resps, target, prompt_hash, the metrics as top-level keys; the prompt text
                      is not in them, so the question shown is ours and the hash says whether the baseline saw the same prompt), plus its
                      GAOKAO runs (_runs/GAOKAO2_*<CODE>, _runs/GAOKAOSUBJ_*<CODE>); 59B derisk = ours_prod/<its name>
The baseline list, names and order are the page's (prod_downstream_charts.baselines()).

Incremental: a (model, task) whose source file has the same path, size and modification time as last time is skipped
(prod_samples/.state.json). Run it under a time limit: a read from a Lustre target that hangs would block it for ever
(2026-11-24: reads of some files on this cluster did not return for 50 minutes).

    python3 reports_xx/gen_prod_samples.py            one pass
    tmux new -d -s prod_samples 'cd <repo>; while :; do timeout 1500 python3 reports_xx/gen_prod_samples.py; sleep 600; done'
"""
import glob
import gzip
import itertools
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "prod_samples")
D = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_downstream"
N, MAXR, CAP, PRE_CAP, FCAP = 100, 3, 12000, 40000, 2000
VER = 6                                                  # format of the files; a new number rebuilds everything
# tab key of the page -> (results name of the run, short name)
RUNS = {"461b": ("ULTRA461B_MUONH_KD_QBK3", "461B"), "59b": ("ULTRA59B_MUONH_KD_QBK3_V2", "59B")}
NOT_METRICS = {"doc_id", "doc", "target", "arguments", "resps", "filtered_resps", "doc_hash", "prompt_hash", "target_hash", "filter",
               "record", "example_ids"}
SAMPLES_RX = re.compile(r"samples_(.+?)(?:_\d{4}-\d{2}-\d{2}T[\d\-\.]+)?\.jsonl$")


def log(*a):
    print(time.strftime("%F %T"), *a, flush=True)


def cut(s, cap=CAP):
    s = "" if s is None else str(s)
    return s if len(s) <= cap else s[:cap] + f"\n…[cut: {len(s):,} characters in all]"


def filt(f):
    """What the task's filter extracted, per answer: short strings (a code task's entry is the whole program, or a list of them)."""
    f = f if isinstance(f, list) else [f]
    return [cut(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False), FCAP) for x in f[:MAXR]]


def metrics_of(d):
    """({metric: number}, {metric: [points earned, points possible]}) of one document's metrics. A true / false becomes 1 / 0
    (gpqa_diamond_cot_n_shot, supergpqa: exact_match is a boolean); [earned, possible] becomes earned / possible and is also kept as
    points (GAOKAO: score_rate = [0.0, 5.0]); anything else that is not a finite number is left out (simpleqa_verified's
    judge_accuracy is the judge's input, not a score). 11-24: the first version kept only plain numbers, so a GAOKAO answer showed
    nothing but "answered 1" and a looping answer looked right (user: "我们理论上很多都是错的")."""
    out, pts = {}, {}
    for k, v in (d or {}).items():
        if isinstance(v, bool):
            out[k] = 1.0 if v else 0.0
        elif isinstance(v, (int, float)):
            if math.isfinite(v):
                out[k] = v
        elif (isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in v)
              and v[1] > 0):
            out[k], pts[k] = v[0] / v[1], [v[0], v[1]]
    return out, pts


def read_ours(path):
    """The first N documents of a generations/<task>.jsonl.gz -> [{"id", "h", "prompt", "t", "r", "n", "f", "m", "fin", "tok"}]."""
    out = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in itertools.islice(f, N):
            d = json.loads(line)
            gens = d.get("generations") or []
            texts = [(g.get("scored") if g.get("scored") is not None else g.get("text")) or "" for g in gens]
            m, pts = metrics_of(d.get("metrics"))
            out.append({"id": d["doc_id"], "h": d.get("prompt_hash"), "prompt": d.get("prompt") or "", "t": d.get("target"),
                        "r": [cut(t) for t in texts[:MAXR]], "n": len(texts), "f": filt(d.get("filtered") or []), "m": m, "pts": pts,
                        "fin": (gens[0].get("finish_reason") if gens else None), "tok": (gens[0].get("tokens") if gens else None)})
    return out


def read_lmeval(path):
    """The first N documents of an lm-eval samples file -> the same records ("prompt" is "" when the file does not carry it)."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in itertools.islice(f, N):
            d = json.loads(line)
            resps = d.get("resps") or []
            texts = [t for t in (resps[0] if resps and isinstance(resps[0], list) else resps) if isinstance(t, str)]
            a = (d.get("arguments") or {})
            g0 = a.get("gen_args_0") if isinstance(a, dict) else None
            prompt = (g0.get("arg_0") if isinstance(g0, dict) else None) or ""
            fr = d.get("filtered_resps") or []
            m, pts = metrics_of({k: v for k, v in d.items() if k not in NOT_METRICS})
            out.append({"id": d["doc_id"], "h": d.get("prompt_hash"), "prompt": prompt if isinstance(prompt, str) else "", "t": d.get("target"),
                        "r": [cut(t) for t in texts[:MAXR]], "n": len(texts), "f": filt(fr), "m": m, "pts": pts, "fin": None, "tok": None})
    return out


def our_sources(name, step):
    """{task: path of generations/<task>.jsonl.gz} of one checkpoint: its own run and its GAOKAO runs."""
    out = {}
    for pre in ("", "GAOKAO_", "GAOKAOSUBJ_"):
        for p in sorted(glob.glob(f"{D}/_runs/{pre}{name}_iter{step:07d}/generations/*.jsonl.gz")):
            out[os.path.basename(p)[:-len(".jsonl.gz")]] = p
    return out


def base_sources(code):
    """{task: path of an lm-eval samples file} of one baseline: the breakdowns of its results home, then its GAOKAO runs (newest file)."""
    out = {}
    home = next((h for h in (f"{D}/baseline/{code}", f"{D}/ours_prod/{code}") if os.path.isdir(h + "/breakdowns")), None)
    if home:
        for p in sorted(glob.glob(f"{home}/breakdowns/*/samples_*.jsonl")):
            m = SAMPLES_RX.search(os.path.basename(p))
            if m:
                out[m.group(1)] = p
    for run in sorted(glob.glob(f"{D}/_runs/GAOKAO2_*{code}") + glob.glob(f"{D}/_runs/GAOKAOSUBJ_*{code}")):
        for p in sorted(glob.glob(f"{run}/*/samples_*.jsonl"), key=os.path.getmtime):
            m = SAMPLES_RX.search(os.path.basename(p))
            if m:
                out[m.group(1)] = p                    # a later file of the same task replaces an earlier one
    return out


def sig(path):
    st = os.stat(path)
    return [path, st.st_size, st.st_mtime_ns]


def write_json(path, obj):
    """Writes obj as compact JSON when the file's content would change; returns whether it wrote."""
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)      # NaN is not JSON: the page could not read the file
    try:
        if open(path, encoding="utf-8").read() == s:
            return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(s)
    os.replace(tmp, path)
    return True


def split_examples(text):
    """(the worked examples in front, the question itself) of a prompt whose few-shot examples differ from question to question
    (GAOKAO, TriviaQA, PopQA, Natural Questions, LiveCodeBench): every example and the question open with the same words - a line's
    text up to its colon when that comes within 20 characters ("Question:", "Q:"), else the whole line ("请你做一道数学选择题",
    "### Question") - so the question starts at the last line that opens with them. The first line is tried, then the second (Natural
    Questions opens with one line of instruction). ("", text) when neither opens a later line."""
    lines = [l for l in text.split("\n") if l.strip()][:2]
    for first in lines:
        m = re.match(r"[^:：]{1,20}[:：]", first)
        mark = m.group(0) if m else first
        at = [0] if text.startswith(mark) else []
        at += [x.start() + 1 for x in re.finditer("\n" + re.escape(mark), text)]
        if len(at) > 1:
            return text[:at[-1]], text[at[-1]:]
    return "", text


def questions(recs):
    """{"pre", "docs"} of a task from our records. "pre" = the text every prompt starts with (cut back to a line start), stored once: the
    few-shot examples of a task whose examples are fixed. Per document: "q" the question itself, "x" the examples in front of it when
    they differ from question to question (split_examples), "t" the reference answer, "h" the prompt hash."""
    prompts = [r["prompt"] for r in recs]
    pre = os.path.commonprefix(prompts) if len(prompts) > 1 else ""
    pre = pre[:pre.rfind("\n") + 1] if "\n" in pre else ""
    if len(pre) < 200:
        pre = ""
    # the split is a property of the task: it is used only when nearly every question splits. In a task with fixed examples a few
    # questions repeat their own first words further down (a HumanEval prompt with two functions, a problem in several parts).
    parts = [split_examples(r["prompt"][len(pre):]) for r in recs]
    if sum(1 for x, _ in parts if x) < 0.9 * len(parts):
        parts = [("", r["prompt"][len(pre):]) for r in recs]
    docs = [{"id": r["id"], "q": cut(q), **({"x": cut(x)} if x else {}), "t": cut(r["t"], 4000), "h": r["h"]} for r, (x, q) in zip(recs, parts)]
    return {"pre": cut(pre, PRE_CAP), "docs": docs}


# GAOKAO-Bench in the page's three-step choice: its three tasks are the subsets of one set (task -> (zh, en))
SUBSET = {"gaokao_bench_objective": ("客观题", "objective"), "gaokao_bench_updates_objective": ("客观题 2023-24", "objective 2023-24"),
          "gaokao_bench_subjective": ("主观题", "subjective")}


def task_labels(stems):
    """[{"s": task file name, "t": {"zh", "en"} label, "c": category key, "cn": {"zh", "en"}, "b", "u", "e"}] in the page's order
    (PROD_TABS, then the GAOKAO tasks in their category, then anything else by name). A file is a sub-task of the page task whose
    breakdown folder of the Base model's results home holds it (agieval_en_cot -> agieval_lsat_ar_cot, …); its label = the page's
    name of the task + what the file name adds to the task's.
    The page picks a benchmark in three steps (user 11-25: "Benchmark 你要拆分成3个，set名字，子集，和测试方法"), so every file also says
    its three parts: "b" the set's name (the page's name of the benchmark), "u" {"zh", "en"} the subset ("" when the set has
    none), "e" {"zh", "en"} the test method. Subset = what the file name adds to the task's (MMLU-Pro's subjects, AGIEval's
    parts, Minerva's fields); for GAOKAO-Bench the three tasks are the subsets (SUBSET). Method = the page's variant of the task
    where it has one (greedy / 采样, NeMo 提示 / Wei 提示), else how the task is decoded: 采样 when its headline metric is over 32
    samples (pass@1[32]), greedy otherwise - the same as the "mode" of the export's rows (checked 11-25 for all 39 tasks). No two
    files have the same three parts (a clash gets the file name as its subset)."""
    sys.path.insert(0, HERE) if HERE not in sys.path else None
    import cosmos_eval_section as C
    import prod_downstream_charts as pdc
    parent = {}
    for p in glob.glob(f"{D}/baseline/{pdc.BASE}/breakdowns/*/samples_*.jsonl"):
        m = SAMPLES_RX.search(os.path.basename(p))
        if m:
            parent[m.group(1)] = os.path.basename(os.path.dirname(p))
    bname = {tn: (b[1], vz, ve) for b in C.BENCH for tn, vz, ve in b[4]}
    order, catname, headline = {}, {}, {}
    for ci, (ckey, nz, ne, keys) in enumerate(C.PROD_TABS):
        catname[ckey] = {"zh": nz, "en": ne}
        for ti, (alias, metric) in enumerate(keys):
            order[alias] = (ci, ti, ckey)
            headline[alias] = metric.split(",")[0]       # "pass@1[32],math_verify" -> "pass@1[32]": the per-document key of the same metric
    for alias, (ckey, title, var) in pdc.EXTRA_TASKS.items():
        ci = next(i for i, t in enumerate(C.PROD_TABS) if t[0] == ckey)
        order[alias] = (ci, 900 + list(pdc.EXTRA_TASKS).index(alias), ckey)
        bname[alias] = (title, var if isinstance(var, str) else var[0], var if isinstance(var, str) else var[1])

    def extra(stem, task):                           # what the file name adds to the task's name, in whole "_" words
        if stem == task:
            return ""
        a, b = stem.split("_"), task.split("_")
        i = 0
        while i < min(len(a), len(b)) and a[i] == b[i]:
            i += 1
        j = 0
        while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]:
            j += 1
        return "_".join(a[i:len(a) - j]) or stem
    out, seen = [], set()
    for stem in stems:
        task = stem if stem in order else parent.get(stem, stem)
        ci, ti, ckey = order.get(task, (99, 0, "other"))
        title, vz, ve = bname.get(task, (task, "", ""))
        x = extra(stem, task)
        lab = {lg: title + (f" {v}" if v else "") + (f" · {x}" if x else "") for lg, v in (("zh", vz), ("en", ve))}
        mode = {"zh": "采样", "en": "sampled"} if "[32]" in (headline.get(task) or "") else {"zh": "greedy", "en": "greedy"}
        if task in pdc.EXTRA_TASKS:                  # GAOKAO-Bench: the page's variant names a part of the set, not a method
            sz, se = SUBSET.get(task) or (vz, ve)
            sub, meth = {"zh": sz + (f" · {x}" if x else ""), "en": se + (f" · {x}" if x else "")}, mode
        else:
            sub, meth = {"zh": x, "en": x}, ({"zh": vz, "en": ve} if vz else mode)
        if (title, sub["zh"], meth["zh"]) in seen:   # never two files behind one choice
            sub = {"zh": stem, "en": stem}
        seen.add((title, sub["zh"], meth["zh"]))
        out.append(((ci, ti, stem), {"s": stem, "t": lab, "c": ckey, "cn": catname.get(ckey, {"zh": "其他", "en": "Other"}), "p": headline.get(task),
                                     "b": title, "u": sub, "e": meth}))
    return [t for _, t in sorted(out, key=lambda x: x[0])]


def main():
    sys.path.insert(0, HERE) if HERE not in sys.path else None
    import prod_downstream_charts as pdc
    os.makedirs(OUT, exist_ok=True)
    try:
        state = json.load(open(f"{OUT}/.state.json"))
    except (OSError, ValueError):
        state = {}
    if state.get("_ver") != VER:
        state = {"_ver": VER}
        for p in glob.glob(f"{OUT}/q/*.json"):          # the question files are rebuilt with everything else
            os.remove(p)
    models = []                                         # (kind, run key, model key, label, step, {task: source path}, reader)
    for key, (name, short) in RUNS.items():
        steps = sorted({int(m.group(1)) for p in glob.glob(f"{D}/_runs/{name}_iter*/generations") for m in [re.search(r"_iter(\d+)/generations$", p)] if m})
        for step in reversed(steps):                    # newest first: the questions come from the newest checkpoint
            models.append(("ours", key, f"{key}_{step:07d}", f"{short} · step {step:,}", step, our_sources(name, step), read_ours))
    for b in pdc.baselines():
        models.append(("base", None, b["code"], b["name"], None, base_sources(b["code"]), read_lmeval))
    done, t0, index_models, qhave = 0, time.time(), [], {os.path.basename(p)[:-5] for p in glob.glob(f"{OUT}/q/*.json")}
    for kind, run, mkey, label, step, srcs, reader in models:
        have = []
        for stem, path in sorted(srcs.items()):
            if kind == "base" and stem not in qhave:      # a task none of our checkpoints has generated text for (the multiple-choice tasks)
                continue
            out = f"{OUT}/m/{mkey}/{stem}.json"
            try:
                s = sig(path)
            except OSError:
                continue
            skey = f"{mkey}/{stem}"
            if state.get(skey) == s and os.path.exists(out) and (kind != "ours" or stem in qhave):
                have.append(stem)
                continue
            try:
                recs = reader(path)
            except (OSError, ValueError, KeyError, EOFError) as e:
                log(f"cannot read {path}: {type(e).__name__}: {e}")
                continue
            if not recs:
                continue
            if kind == "ours" and stem not in qhave:      # the questions of the task, once, from the newest checkpoint that has it
                write_json(f"{OUT}/q/{stem}.json", questions(recs))
                qhave.add(stem)
            write_json(out, {"docs": {str(r["id"]): {k: r[k] for k in ("h", "r", "n", "f", "m", "pts", "fin", "tok") if r[k] not in (None, [], {})} for r in recs}})
            state[skey] = s
            have.append(stem)
            done += 1
        if have:
            index_models.append({"kind": kind, "run": run, "k": mkey, "n": label, "step": step, "s": have})
        tmp = f"{OUT}/.state.json.{os.getpid()}.tmp"       # after every model: a pass that is cut short keeps what it did
        json.dump(state, open(tmp, "w"))
        os.replace(tmp, f"{OUT}/.state.json")
    # files of an earlier pass that no longer belong: a model's file of a task without questions (only *.json right under m/<model>/)
    for p in glob.glob(f"{OUT}/m/*/*.json"):
        if os.path.basename(p)[:-5] not in qhave:
            os.remove(p)
            state.pop(f"{os.path.basename(os.path.dirname(p))}/{os.path.basename(p)[:-5]}", None)
    tmp = f"{OUT}/.state.json.{os.getpid()}.tmp"
    json.dump(state, open(tmp, "w"))
    os.replace(tmp, f"{OUT}/.state.json")
    tasks = task_labels(sorted(qhave))
    wrote = write_json(f"{OUT}/index.json", {"n": N, "maxr": MAXR, "tasks": tasks, "models": index_models})
    log(f"{done} (model, task) files written in {time.time() - t0:.0f} s; {len(index_models)} models, {len(tasks)} tasks; index {'updated' if wrote else 'unchanged'}")


if __name__ == "__main__":
    main()

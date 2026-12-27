#!/usr/bin/env python3
"""build_data.py: the chart data of the page, as JSON files in ../data (one file per figure, each with a "source" field).

Reads only (training logs through grep with fixed patterns, never a *.env.log; the reference tables of the fork tools; the
saved outputs of the ladder tools in facts/raw). Writes only into ../data and prints a self-check. Run with python3 -I -B.

Files written:
  fork84_layers1-48_x3_attention-per-pass.json   the fork at step 82,000 (84.25 %), layers 1-48 (48 of 48) x 3 passes, recipe
  fork84_layers1-48_x2_attention-shared.json     the fork at step 82,000, layers 1-48 x 2 passes, one set of attention parameters
  fork14_layers1-48_x2_attention-shared.json     the fork at step 14,000 (14.38 %), layers 1-48 x 2 passes, one set (stopped)
  fork14_layers1-48_x3_attention-per-pass.json   the fork at step 14,000, layers 1-48 x 3 passes, recipe (stopped after 90 steps)
  run59b_reference.json                          the 59B run itself over its last 15.75 %: CE, Training loss, KL, LR, validation
  ladder24_switch74_window.json                  24-layer rung, rows switched on at step 27,000 (73.8 %): the first 1,000 steps
  ladder_gain_along_run.json                     validation gain against the plain row at equal steps along the run (at_step.py)
  ladder_rows_all.json                           every ladder row with a result (table.py --tsv, today), named by numbers
"""
import datetime
import json
import os
import re
import subprocess
import sys

U = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
RAW = os.path.join(HERE, "raw")
TOTAL = 97330
BAD = re.compile(r"key|secret|passw", re.I)
ITER = re.compile(r"\] iteration\s+(\d+)/\s*(\d+) \|(.*)")
LOOP = re.compile(r"\[loop\] iteration (\d+) \| (pass 1: beta.*)$")
MEM = re.compile(r"\[mem world-max\] \(after (\d+) iterations\): max allocated (\d+) MB.*?max reserved (\d+) MB")
VAL = re.compile(r"validation loss at iteration (\d+) \| lm loss value: ([0-9.E+-]+)")
P_BETA = re.compile(r"beta ([0-9.]+) \(min ([0-9.]+), max ([0-9.]+)\), update ([0-9.]+)")
P_DRIFT = re.compile(r"attn drift ([0-9.eE+-]+) \(max ([0-9.eE+-]+)\)")
P_DISJ = re.compile(r"disjoint ([0-9.]+)")
P_MAXVIO = re.compile(r", MaxVio ([0-9.]+) \(max ([0-9.]+)\)")
KEYS = ("lm loss", "kd train loss", "kd loss", "learning rate", "grad norm", "elapsed time per iteration (ms)")
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def logs_of(folder):
    names = [n for n in sorted(os.listdir(folder)) if n.endswith(".log") and not n.endswith(".env.log")]
    return [os.path.join(folder, n) for n in names]


def grep(path, pattern):
    out = subprocess.run(["grep", "-a", "-E", pattern, path], capture_output=True, text=True, errors="replace").stdout
    return [line for line in out.splitlines() if not BAD.search(line)]


def passes_of(text):
    """the per-pass pieces of a [loop] line -> list of dicts (pass 1 first)."""
    out = []
    for piece in re.split(r" \| (?=pass \d+: )", text):
        m = re.match(r"pass (\d+): ", piece)
        if not m:
            continue
        b = P_BETA.search(piece)
        if not b:
            continue
        d = dict(pass_no=int(m.group(1)), gate_mean=float(b.group(1)), gate_min=float(b.group(2)),
                 gate_max=float(b.group(3)), update=float(b.group(4)))
        x = P_DRIFT.search(piece)
        if x:
            d["attn_drift_mean"], d["attn_drift_max"] = float(x.group(1)), float(x.group(2))
        x = P_DISJ.search(piece)
        if x:
            d["disjoint_with_previous_pass"] = float(x.group(1))
        x = P_MAXVIO.search(piece)
        if x:
            d["maxvio_this_rank_mean"], d["maxvio_this_rank_max"] = float(x.group(1)), float(x.group(2))
        out.append(d)
    return out


def scan(paths, kd=True):
    """merged rows of several logs (a later log wins): iters {step: dict}, loop {step: [passes]}, vals, mems."""
    iters, loops, vals, mems, totals = {}, {}, {}, [], set()
    for p in paths:
        for line in grep(p, r"\] iteration +[0-9]+/|\[loop\] iteration [0-9]+ \| pass 1: beta|validation loss at iteration|\[mem world-max\]"):
            m = ITER.search(line)
            if m:
                fields = {}
                for part in m.group(3).split("|"):
                    k, sep, v = part.partition(":")
                    if sep:
                        fields[k.strip()] = v.strip()
                try:
                    row = dict(lm=float(fields["lm loss"]), lr=float(fields["learning rate"]),
                               ms=float(fields["elapsed time per iteration (ms)"]), gn=float(fields["grad norm"]))
                    if kd:
                        row["train"] = float(fields["kd train loss"])
                        row["kl"] = float(fields["kd loss"])
                except (KeyError, ValueError):
                    continue
                iters[int(m.group(1))] = row
                totals.add(int(m.group(2)))
                continue
            m = LOOP.search(line)
            if m:
                ps = passes_of(m.group(2))
                if ps:
                    loops[int(m.group(1))] = ps
                continue
            m = VAL.search(line)
            if m:
                vals[int(m.group(1))] = float(m.group(2))
                continue
            m = MEM.search(line)
            if m:
                mems.append((int(m.group(2)), int(m.group(3)), int(m.group(1))))
    return iters, loops, vals, mems, totals


def read_ref(folder):
    fi, fv = os.path.join(folder, "first_run_iters.tsv"), os.path.join(folder, "first_run_val.tsv")
    iters, vals = {}, {}
    for line in open(fi).read().splitlines()[1:]:
        c = line.split("\t")
        iters[int(c[0])] = dict(lm=float(c[1]), train=float(c[2]), kl=float(c[3]), lr=float(c[4]), gn=float(c[5]), ms=float(c[6]))
    for line in open(fv).read().splitlines()[1:]:
        c = line.split("\t")
        vals[int(c[0])] = float(c[1])
    return iters, vals, fi, fv


def write(name, obj):
    path = os.path.join(DATA, name)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.chmod(path, 0o600)
    print(f"wrote {name}: {os.path.getsize(path):,} bytes")


def fork(fork_dir, arm, seed_step, out_name, config, segments, new_rule, check_file):
    ref_i, ref_v, fi, fv = read_ref(os.path.join(fork_dir, "ref"))
    log_dir = os.path.join(fork_dir, "runs", arm, "logs")
    paths = logs_of(log_dir)
    arm_i, arm_l, arm_v, arm_m, _ = scan(paths)
    allrows = sorted(arm_i)
    extra = [s for s in allrows if s % 10]
    if new_rule:      # f85_compare.py: a row after a start elsewhere inside a block of 10 holds fewer than 10 steps
        partial = {10 * (s // 10) + 10 for s in extra if s % 10 != 1}
        started = {10 * (s // 10) + 10 for s in extra}
        steps = [s for s in allrows if s in ref_i and s > seed_step and s % 10 == 0 and s not in partial]
    else:             # f59_compare.py: every logged row that the first run also has
        partial = set()
        started = {10 * (s // 10) + 10 for s in extra}
        steps = [s for s in allrows if s in ref_i]
    rows = []
    for s in steps:
        a, r = arm_i[s], ref_i[s]
        seg = next((g for g in segments if g["first_step"] <= s <= g["last_step"]), None)
        rows.append(dict(
            step=s, share_of_run_pct=round(100.0 * s / TOTAL, 3), steps_after_switch=s - seed_step,
            ce_arm=a["lm"], ce_run=r["lm"], d_ce=round(a["lm"] - r["lm"], 7),
            training_loss_arm=a["train"], training_loss_run=r["train"], d_training_loss=round(a["train"] - r["train"], 7),
            kl_arm=a["kl"], kl_run=r["kl"], d_kl=round(a["kl"] - r["kl"], 7),
            learning_rate=a["lr"], grad_norm_arm=a["gn"], grad_norm_run=r["gn"],
            seconds_per_step_logged=round(a["ms"] / 1000.0, 2), row_holds_a_start_up=s in started,
            nodes=seg["nodes"] if seg else None,
            gates=arm_l.get(s),
        ))
    # self-check against the compare tool's printed table (saved in facts/raw)
    bad = n = 0
    if check_file and os.path.exists(check_file):
        for line in open(check_file).read().splitlines():
            m = re.match(r"\s*(\d{5})\s+[0-9.]+%\s+([0-9.]+)\s+([0-9.]+)\s+([+-][0-9.]+)\s+([+-][0-9.]+)\s+([+-][0-9.]+)", line)
            if not m:
                continue
            s = int(m.group(1))
            mine = next((x for x in rows if x["step"] == s), None)
            n += 1
            if mine is None or f"{mine['d_ce']:+.4f}" != m.group(4) or f"{mine['d_training_loss']:+.4f}" != m.group(5) \
                    or f"{mine['d_kl']:+.4f}" != m.group(6):
                bad += 1
                print(f"  CHECK {out_name}: step {s} differs from the compare tool: {m.group(4)} {m.group(5)} {m.group(6)} vs {mine}")
    later = [x["step"] for x in rows]
    print(f"{out_name}: {len(rows)} rows ({later[0]} .. {later[-1]}); rows of the compare tool checked: {n}, different: {bad}; "
          f"rows newer than the compare snapshot: {len(rows) - n}")
    mem = None
    if arm_m:
        alloc, resv, at = max(arm_m)
        mem = dict(max_allocated_mb=alloc, max_reserved_mb=max(m[1] for m in arm_m), after_step=at, lines=len(arm_m))
    clean = sorted(x["seconds_per_step_logged"] for x in rows if not x["row_holds_a_start_up"])
    obj = dict(
        source=dict(
            written=NOW, tool="facts/build_data.py (same pairing rule as the fork's compare tool)",
            arm_logs=paths, reference_table=fi, reference_validation=fv,
            compare_tool_output_checked=check_file,
            run_folder=os.path.join(fork_dir, "runs", arm),
        ),
        what=config["what"],
        configuration=config["configuration"],
        run=dict(total_steps=TOTAL, switch_step=seed_step, switch_share_pct=round(100.0 * seed_step / TOTAL, 2),
                 loss="Training loss = 0.75 x KL + 0.25 x CE (distillation from cached teacher logits); the CE column is the cross-entropy term",
                 pairing="a logged row is the mean of the 10 steps that end at its step; the fork reads the same data in the same order as the run, so arm - run at the same step is a paired difference",
                 gate_columns="gate_mean / gate_min / gate_max = mean, smallest and largest readout weight rho of the pass over its 48 layers (start: 1 for pass 1, 0.1 for the later passes); update = ||sum of the pass's layer changes|| / ||x_0||; attn_drift = ||W_t - W_1|| / ||W_1|| over the attention matrices (mean, max over layers and matrices); disjoint = share of (token, router) pairs whose expert sets in this pass and the pass before share no expert. Gate numbers are from the LAST forward of the logging rank at that step (one micro-batch), not a 10-step mean",
                 single_row_scatter="a single 10-step row of the run scatters by about +-0.002 around its trend (the fork tool's note)"),
        segments=segments,
        rows_left_out=sorted(s for s in partial if s in arm_i),
        state=config["state"],
        seconds_per_step_rows_without_a_start=dict(
            median=clean[len(clean) // 2] if clean else None, smallest=clean[0] if clean else None,
            largest=clean[-1] if clean else None, rows=len(clean)),
        memory=mem,
        in_run_validation=dict(arm={str(k): v for k, v in sorted(arm_v.items())},
                               run={str(k): v for k, v in sorted(ref_v.items()) if seed_step - 2000 <= k <= seed_step + 3000},
                               note="CE on the in-run validation set, 8 iterations; one reading scatters by about 0.01"),
        rows=rows,
    )
    write(out_name, obj)
    return obj


def reference():
    ref_i, ref_v, fi, fv = read_ref(f"{U}/lp/fork85/ref")
    ref14_i, ref14_v, fi14, fv14 = read_ref(f"{U}/lp/fork59/ref")
    steps = sorted(ref_i)

    def block(lo, hi):      # mean over the rows lo < step <= hi
        rows = [s for s in steps if lo < s <= hi]
        return dict(first_row=rows[0], last_row=rows[-1], rows=len(rows),
                    ce=round(sum(ref_i[s]["lm"] for s in rows) / len(rows), 6),
                    training_loss=round(sum(ref_i[s]["train"] for s in rows) / len(rows), 6),
                    kl=round(sum(ref_i[s]["kl"] for s in rows) / len(rows), 6),
                    learning_rate_last_row=ref_i[rows[-1]]["lr"])

    blocks = [dict(block(e - 1000, e), block_end=e, share_pct=round(100.0 * e / TOTAL, 2)) for e in range(81000, 97001, 1000)]
    tail = dict(block(97000, 97330), block_end=97330, share_pct=100.0)
    first100, last100 = block(81900, 82000), block(97230, 97330)
    first1000, last1000 = block(81000, 82000), block(96330, 97330)
    obj = dict(
        source=dict(written=NOW, tool="facts/build_data.py", reference_table=fi, reference_validation=fv,
                    reference_table_14pct=fi14, reference_validation_14pct=fv14,
                    built_by="lp/fork85/scripts/f85_compare.py and lp/fork59/scripts/f59_compare.py from the run's own training logs",
                    other="document-isolated gain 0.037 and the evaluation steps: runbook lp/WATCH.md, note of 12-01 10:17 (investigator A); model shape and schedule: lp/fork59/FACTS.json"),
        what="the first 59B run itself (48 layers, mixture of experts, distillation), the reference of both forks",
        model=dict(layers=48, dense_layers="layer 1", moe_layers="layers 2-48 (47 routers)", hidden=2048, heads=32,
                   experts_per_layer=512, experts_per_token=16, parameters_billion=58.81,
                   tokens_per_step=33554432, sequences_per_step=1024, sequence_length=32768, total_steps=TOTAL,
                   total_tokens_trillion=3.27,
                   learning_rate="7.9e-3 at step 0, linear to 7.9e-5 at step 97,330, no warm-up: lr(s) = 7.9e-3 - 7.821e-3 x s / 97,330",
                   loss="Training loss = 0.75 x KL + 0.25 x CE; KL against cached teacher logits (top 64 + tail bucket)",
                   phases="phase 1 = steps 0 - 58,000 (59.6 %), phase 2 from step 58,000 (another data plan)"),
        at_the_switch=dict(
            step_82000=dict(share_pct=84.25, row=ref_i[82000], validation_ce=ref_v.get(82000)),
            step_82010=dict(share_pct=84.26, row=ref_i[82010]),
            step_14010=dict(share_pct=14.39, row=ref14_i[14010]),
            validation_14000=ref14_v.get(14000),
            lr_ratio_14010_over_82010=round(ref14_i[14010]["lr"] / ref_i[82010]["lr"], 3),
            lr_82010_over_peak=round(ref_i[82010]["lr"] / 7.9e-3, 4), lr_14010_over_peak=round(ref14_i[14010]["lr"] / 7.9e-3, 4)),
        last_15_75_percent=dict(
            steps="82,000 -> 97,330 (15,330 steps = 15.75 % of the run)",
            ce_single_rows=dict(step_82000=ref_i[82000]["lm"], step_97330=ref_i[97330]["lm"],
                                fall=round(ref_i[82000]["lm"] - ref_i[97330]["lm"], 6)),
            ce_means_of_100_steps=dict(steps_81910_82000=first100["ce"], steps_97240_97330=last100["ce"],
                                       fall=round(first100["ce"] - last100["ce"], 6)),
            ce_means_of_1000_steps=dict(steps_81010_82000=first1000["ce"], steps_96340_97330=last1000["ce"],
                                        fall=round(first1000["ce"] - last1000["ce"], 6)),
            training_loss_means_of_1000_steps=dict(first=first1000["training_loss"], last=last1000["training_loss"],
                                                   fall=round(first1000["training_loss"] - last1000["training_loss"], 6)),
            kl_means_of_1000_steps=dict(first=first1000["kl"], last=last1000["kl"], fall=round(first1000["kl"] - last1000["kl"], 6)),
            validation_in_run=dict(step_82000=ref_v[82000], step_97000=ref_v[97000], fall=round(ref_v[82000] - ref_v[97000], 6),
                                   note="8 iterations per reading; single readings scatter by up to about 0.009-0.01"),
            validation_document_isolated_fall=dict(value=0.037, note="from the runbook (not recomputed here)"),
            learning_rate=dict(step_82000=ref_i[82000]["lr"], step_97330=ref_i[97330]["lr"]),
            seconds_per_step=dict(value=3.39, note="256 nodes, the run's own layout (from the runbook)")),
        validation_in_run={str(k): v for k, v in sorted(ref_v.items())},
        blocks_of_1000_steps=blocks + [tail],
        rows_every_10_steps_82000_82600=[dict(step=s, ce=ref_i[s]["lm"], training_loss=ref_i[s]["train"], kl=ref_i[s]["kl"],
                                              learning_rate=ref_i[s]["lr"]) for s in steps if 82000 <= s <= 82600],
        rows_every_100_steps_80000_97330=[dict(step=s, ce=ref_i[s]["lm"], training_loss=ref_i[s]["train"], kl=ref_i[s]["kl"],
                                               learning_rate=ref_i[s]["lr"]) for s in steps if s % 100 == 0 or s == 97330],
    )
    write("run59b_reference.json", obj)
    return obj


def ladder_window():
    runs = f"{U}/lp/ladder/runs"
    rd = lambda arm: f"{runs}/prod_lr_fit_lr1x-q2-tpp200_b64s_{arm}_a6sq-s1_qbk3"
    names = {
        "f3zw3sdl16t": "layers 1-24 (24 of 24) x 3 passes, recipe (attention parameters per pass, readout start 1 / 0.1 / 0.1, scalars at 16 x LR)",
        "f3zw2sdl16t": "layers 1-24 (24 of 24) x 2 passes, recipe (attention parameters per pass, readout start 1 / 0.1, scalars at 16 x LR)",
        "f3zw3sdl16": "layers 1-24 (24 of 24) x 3 passes, one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 16 x LR",
        "f3zw3ph": "layers 1-24 (24 of 24) x 3 passes, one set of attention parameters, readout start 0.33 each, scalars at 1 x LR",
        "f3zw1p": "layers 1-24 (24 of 24) x 1 pass: the one-pass twin (the read structure alone, no loop)",
    }
    total, switch = 36606, 27000
    r0_paths = [p for p in sorted(os.listdir(os.path.join(rd("r0"), "logs", "phase1"))) if p.endswith(".log") and not p.endswith(".env.log")]
    r0_paths = [os.path.join(rd("r0"), "logs", "phase1", p) for p in r0_paths]
    r0_i, _, r0_v, _, _ = scan(sorted(r0_paths, key=os.path.getmtime), kd=False)
    series, srcs = [], dict(r0=r0_paths)
    for arm, name in names.items():
        folder = os.path.join(rd(arm), "logs", "phase1")
        paths = sorted([os.path.join(folder, p) for p in os.listdir(folder) if p.endswith(".log") and not p.endswith(".env.log")],
                       key=os.path.getmtime)
        srcs[arm] = paths
        it, lp, vv, _, _ = scan(paths, kd=False)
        rows = []
        for s in sorted(it):
            if s % 10 or s <= switch or s not in r0_i:
                continue
            if s <= switch + 1000 or s % 500 == 0 or s == max(it):
                rows.append(dict(step=s, share_of_run_pct=round(100.0 * s / total, 3), steps_after_switch=s - switch,
                                 ce_row=it[s]["lm"], ce_plain=r0_i[s]["lm"], d_ce=round(it[s]["lm"] - r0_i[s]["lm"], 7),
                                 learning_rate=it[s]["lr"], gates=lp.get(s)))

        def mean(lo, hi):
            xs = [it[s]["lm"] - r0_i[s]["lm"] for s in range(switch + lo, switch + hi + 1, 10) if s in it and s in r0_i]
            return round(sum(xs) / len(xs), 5) if xs else None
        windows = {f"+{lo}..+{hi}": mean(lo, hi) for lo, hi in ((10, 10), (20, 50), (60, 100), (110, 200), (210, 300), (310, 500), (510, 1000))}
        series.append(dict(row=name, d_ce_means_over_steps_after_switch=windows, rows=rows))
        print(f"ladder window {arm}: {len(rows)} rows; means {windows}")
    obj = dict(
        source=dict(written=NOW, tool="facts/build_data.py (training logs of the ladder rows, lm loss minus the plain row r0 at equal steps)",
                    logs=srcs, arms=list(names), runbook_note="lp/WATCH.md, 12-01 13:20, 'LADDER REFERENCE'"),
        what="24-layer rung (hidden 1024, CE only, 36,606 steps): rows switched on at step 27,000 (73.8 %) over the plain row, the first 1,000 steps after the switch (every logged row) and every 500th step afterwards",
        rung=dict(layers=24, hidden=1024, total_steps=total, switch_step=switch, switch_share_pct=round(100.0 * switch / total, 2),
                  loss="CE only (no distillation)", peak_learning_rate=8.466e-3,
                  learning_rate_at_27010=r0_i[27010]["lr"] if 27010 in r0_i else None,
                  pairing="a logged row is the mean of the 10 steps ending at its step; row and plain row read the same data in the same order"),
        series=series,
    )
    write("ladder24_switch74_window.json", obj)
    return obj


def gain_along_run():
    stack = f"{U}/lp/stack"
    plan = {
        "q1": (300, ["zw3ph", "zw1p", "f1zw3sdl16t", "f1zw1p", "s1zw3ph", "fzw3sdl16t", "fzw3ph", "fzw1p", "f3zw3sdl16t",
                     "s3zw3ph", "f3zw2sdl16t", "f3zw1p"]),
        "q2": (750, ["zw3ph", "zw1p", "f1zw3sdl16t", "f1zw1p", "fzw3sdl16t", "fzw3ph", "fzw1p", "f3zw3sdl16t", "f3zw3ph",
                     "f3zw2sdl16t", "f3zw1p"]),
        "q3": (750, ["fyw3sdl16t", "fyw1p", "f3yw3sdl16t", "f3yw3ph", "f3yw1p", "f3zw2sdl16t", "f3zw2ph", "f3zw1p"]),
    }
    desc = rows_by_arm()
    out = {}
    for rung, (every, arms) in plan.items():
        res = subprocess.run([sys.executable, "-I", "-B", os.path.join(stack, "at_step.py"), rung, *arms, "--every", str(every)],
                             capture_output=True, text=True, cwd=RAW)
        text = res.stdout
        with open(os.open(os.path.join(RAW, f"at_step_{rung}.txt"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            f.write(text + res.stderr)
        series = {a: [] for a in arms}
        for line in text.splitlines():
            m = re.match(r"\s*([\d,]+) \(\s*([\d.]+) %\)  ", line)
            if not m:
                continue
            step, share = int(m.group(1).replace(",", "")), float(m.group(2))
            rest = line[m.end():]
            for i, a in enumerate(arms):
                cell = rest[i * 10:i * 10 + 9].strip()
                if cell:
                    series[a].append(dict(step=step, share_of_run_pct=share, gain=float(cell)))
        out[rung] = dict(validation_every_steps=every,
                         rows=[dict(arm=a, name=desc.get((rung, a), {}).get("name"), start=desc.get((rung, a), {}).get("start"),
                                    points=series[a]) for a in arms])
        print(f"at_step {rung}: " + ", ".join(f"{a} {len(series[a])}" for a in arms))
    obj = dict(
        source=dict(written=NOW, tool="lp/stack/at_step.py <rung> <arms> --every <validation interval> (output saved in facts/raw/at_step_<rung>.txt)"),
        what="validation CE of a row minus the plain row r0 of its rung at the same step, mean over the three validation readings ending at the step; negative = better",
        reading_rules="band of a mean-of-three difference between two runs of the same model: 0.001 at 80-100 % of a run, 0.003 at 50-80 %, 0.004 at 16-50 %, 0.009 at 10-16 %, 0.012 below 10 % (12-layer rung; 18- and 24-layer rungs 0.002-0.003 before 80 %); no ranking from readings below 40-50 % of a run",
        rungs=out,
    )
    write("ladder_gain_along_run.json", obj)
    return obj


_ROWS = None


def rows_by_arm():
    global _ROWS
    if _ROWS is None:
        _ROWS = {}
        for rung in ("q0", "q1", "q2", "q3"):
            path = os.path.join(RAW, f"table_{rung}.tsv")
            lines = open(path).read().splitlines()
            head = lines[0].split("\t")
            for line in lines[1:]:
                c = line.split("\t")
                if len(c) < len(head) or not c[1]:
                    continue
                r = dict(zip(head, c))
                if r["rung"] != rung:
                    continue
                n, big = r["looped_layers"], r["layers"]
                k = r["passes"]
                if r["layer_start"]:
                    name = f"layers {r['layer_start']}-{r['layer_end']} ({n} of {big}) x {k} pass" + ("" if k == "1" else "es")
                else:
                    name = f"no range ({big} layers, plain model)"
                start = ("from scratch" if r["start"] == "scratch"
                         else f"switched on at step {int(r['switch_step']):,} ({r['switch_share']} %) over {'the plain row' if r['seed_arm'] == 'r0' else 'a row that carries the untrained parameters'}")
                r["name"], r["start_words"] = name, start
                _ROWS[(rung, r["arm"])] = dict(name=name, start=start, raw=r)
    return _ROWS


def ladder_all():
    rungs = {"q0": dict(layers=12, hidden=512, steps=4915, nodes=8), "q1": dict(layers=18, hidden=768, steps=15824, nodes=16),
             "q2": dict(layers=24, hidden=1024, steps=36606, nodes=16), "q3": dict(layers=30, hidden=1280, steps=35219, nodes=32)}
    rows = []
    num = lambda v: (float(v) if v not in ("", "-", None) else None)
    for (rung, arm), d in rows_by_arm().items():
        r = d["raw"]
        if r["state"].startswith("no training"):
            continue
        rows.append(dict(
            rung=rung, rung_layers=rungs[rung]["layers"], arm=arm, name=d["name"], write=r["write"], extras=r["extras"],
            start=d["start"], switch_step=int(r["switch_step"]) if r["switch_step"] else None,
            switch_share_pct=num(r["switch_share"]), state=r["state"],
            reading_step=int(r["reading_step"]) if r["reading_step"] else None, reading_share_pct=num(r["reading_share"]),
            readings=int(r["readings"]) if r["readings"] else None, gain=num(r["gain"]),
            one_pass_twin=r["twin"] or None, twin_mark=r["twin_mark"] or None, net_of_twin=num(r["net"]),
            factor=num(r["factor"]), factor_over_run=num(r["run_factor"]),
            seconds_per_step=num(r["step_s"]), step_time_x_plain=num(r["step_x_r0"]), step_lines=int(r["step_lines"]) if r["step_lines"] else None,
            memory_gb=num(r["mem_gb"]), memory_x_plain=num(r["mem_x_r0"]), flags=r["flags"], options=r["options"]))
    obj = dict(
        source=dict(written=NOW, tool="lp/stack/table.py <rung> --tsv --no-squeue (run 2026-12-01 about 22:02; outputs in facts/raw/table_q*.tsv)"),
        what="every row of the ladder with a result. gain = validation CE of the row minus the plain row r0 of its rung at equal steps, mean of the three validation readings ending at reading_step (negative = better); net_of_twin = row minus its one-pass twin on the same readings; factor = 1 + (K - 1) n / N forward-equivalents of a step; step_time_x_plain and memory_x_plain = measured ratios to the plain row",
        rungs=rungs,
        legend=dict(arm="the plan's internal token of the row (a label only)",
                    twin_mark="~ the same one-pass model under another option; ? a one-pass row of another gate type (an approximation); < the twin has not reached the readings; = a chained row without a gate (its one pass is the plain model)",
                    flags="early = reading below 50 % of the run (not a ranking); time n=k = step time from k < 200 logged iterations",
                    noise="band of a difference between two runs of the same model: 0.001 at the end of a run; a from-scratch repeat of a 12-layer row ended 0.0006 away, two launches of an 18-layer switch row 0.0002"),
        rows=rows,
    )
    write("ladder_rows_all.json", obj)
    return obj


def main():
    os.makedirs(DATA, mode=0o700, exist_ok=True)
    f85, f59 = f"{U}/lp/fork85", f"{U}/lp/fork59"
    recipe3 = "--loop-layer-start 1 --loop-layer-end 48 --loop-num-passes 3 --loop-gate-type scalar --loop-gate-init 1,0.1,0.1 --loop-write res --loop-res-blocks 48 --loop-res-level sublayer --loop-read-init 0.5 --loop-switch-on-new-params --loop-scalar-lr-mult 16 --loop-untie-attention --loop-recompute attn"
    tied2 = "--loop-layer-start 1 --loop-layer-end 48 --loop-num-passes 2 --loop-gate-type scalar --loop-gate-init 1,0.1 --loop-write res --loop-res-blocks 48 --loop-res-level sublayer --loop-read-init 0.5 --loop-switch-on-new-params --loop-scalar-lr-mult 16"
    fork(f85, "l1_48x3a", 82000, "fork84_layers1-48_x3_attention-per-pass.json",
         dict(what="fork of the 59B run at step 82,000 (84.25 %): layers 1-48 (48 of 48) x 3 passes, the recipe, against the run at equal steps",
              configuration=dict(layers="1-48 (48 of 48)", passes=3, attention_parameters="one set per pass (copies of the trained ones at the switch)",
                                 readout_start="1, 0.1, 0.1", previous_pass_read_start=0.5, scalar_lr_multiple=16,
                                 activation_checkpoint="per attention call", factor=3.0, options=recipe3),
              state="RUNNING when this file was written (the series grows; one row per 10 steps)"),
         [dict(first_step=82001, last_step=82100, nodes=64, layout="16 rack groups of 4 nodes, rack-local expert exchange"),
          dict(first_step=82101, last_step=82305, nodes=128, layout="scattered nodes, all-to-all expert exchange"),
          dict(first_step=82306, last_step=82400, nodes=64, layout="scattered nodes, all-to-all expert exchange (rows to 82,400 kept; the restart is from the checkpoint at 82,400)"),
          dict(first_step=82401, last_step=97330, nodes=128, layout="scattered nodes, all-to-all expert exchange")],
         True, os.path.join(RAW, "f85_l1_48x3a.txt"))
    fork(f85, "l1_48x2t", 82000, "fork84_layers1-48_x2_attention-shared.json",
         dict(what="fork of the 59B run at step 82,000 (84.25 %): layers 1-48 (48 of 48) x 2 passes with ONE set of attention parameters, against the run at equal steps",
              configuration=dict(layers="1-48 (48 of 48)", passes=2, attention_parameters="one set for both passes",
                                 readout_start="1, 0.1", previous_pass_read_start=0.5, scalar_lr_multiple=16,
                                 activation_checkpoint="none inside the range", factor=2.0, options=tied2),
              state="STOPPED after 120 steps (checkpoint at 82,100 kept): its nodes went to the three-pass arm"),
         [dict(first_step=82001, last_step=82120, nodes=64, layout="scattered nodes, all-to-all expert exchange")],
         True, os.path.join(RAW, "f85_l1_48x2t.txt"))
    fork(f59, "l1_48x2t", 14000, "fork14_layers1-48_x2_attention-shared.json",
         dict(what="fork of the 59B run at step 14,000 (14.38 %): layers 1-48 (48 of 48) x 2 passes with ONE set of attention parameters, against the run at equal steps",
              configuration=dict(layers="1-48 (48 of 48)", passes=2, attention_parameters="one set for both passes",
                                 readout_start="1, 0.1", previous_pass_read_start=0.5, scalar_lr_multiple=16,
                                 activation_checkpoint="none inside the range", factor=2.0, options=tied2),
              state="STOPPED after 280 steps (the wanted experiment is the late switch; checkpoint at 14,250 kept)"),
         [dict(first_step=14001, last_step=14280, nodes=128, layout="scattered nodes, all-to-all expert exchange")],
         False, os.path.join(RAW, "f59_l1_48x2t.txt"))
    fork(f59, "l1_48x3a", 14000, "fork14_layers1-48_x3_attention-per-pass.json",
         dict(what="fork of the 59B run at step 14,000 (14.38 %): layers 1-48 (48 of 48) x 3 passes, the recipe, against the run at equal steps",
              configuration=dict(layers="1-48 (48 of 48)", passes=3, attention_parameters="one set per pass (copies of the trained ones at the switch)",
                                 readout_start="1, 0.1, 0.1", previous_pass_read_start=0.5, scalar_lr_multiple=16,
                                 activation_checkpoint="per attention call", factor=3.0, options=recipe3),
              state="STOPPED after 90 steps (the wanted experiment is the late switch; no checkpoint)"),
         [dict(first_step=14001, last_step=14090, nodes=128, layout="scattered nodes, all-to-all expert exchange")],
         False, None)
    reference()
    ladder_window()
    ladder_all()
    gain_along_run()


if __name__ == "__main__":
    main()

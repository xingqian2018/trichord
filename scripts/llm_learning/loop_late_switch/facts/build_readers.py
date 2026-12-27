#!/usr/bin/env python3
"""build_readers.py: the trained weights of the range's readers over time, from the "[loop] iteration N | readers i/n | res ..."
lines of the fork arms' training logs (never a *.env.log). Writes ../data/fork_reader_weights.json.

A reader label is "<pass>.<layer><a|m>" (a = the attention's read, m = the MLP / MoE's read; pass and layer counted from 1
inside the range) or "out" (the readout of the range). The weights of a reader stand in the order of its sources:
    the layers of the previous pass (48; only for pass 2 and 3; start 0.5) | the finished layers of this pass (layer - 1;
    start 1) | for "m": the layer's own update sum, i.e. its attention output (start 1)
and for "out": pass 1's 48 layers, pass 2's, pass 3's (start 1, 0.1, 0.1).
A long reader goes on in the next piece as "res <label>+<K>: ..." (K weights printed already).
Run with python3 -I -B."""
import datetime
import json
import os
import re
import subprocess

U = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
BAD = re.compile(r"key|secret|passw", re.I)
START = re.compile(r"\[loop\] iteration (\d+) \| readers (\d+)/(\d+) \| (.*)$")
RES = re.compile(r"res ([^\s+:]+)(?:\+(\d+))?: ((?:[0-9.e+\-]|nan|inf| )+?)(?= \||$)")
N = 48


def logs_of(folder):
    names = [n for n in sorted(os.listdir(folder)) if n.endswith(".log") and not n.endswith(".env.log")]
    return [os.path.join(folder, n) for n in names]


def records(paths):
    """{iteration: {label: [weights]}}; a later log replaces an earlier log's iteration; inside one log a line
    "readers 1/n" starts the iteration afresh."""
    out = {}
    for path in paths:
        text = subprocess.run(["grep", "-a", "-E", r"\[loop\] iteration [0-9]+ \| readers [0-9]+/[0-9]+ \| ", path],
                              capture_output=True, text=True, errors="replace").stdout
        seen = {}
        for line in text.splitlines():
            if BAD.search(line):
                continue
            m = START.search(line)
            if not m:
                continue
            it, i = int(m.group(1)), int(m.group(2))
            if i == 1:
                seen[it] = {}
            rec = seen.setdefault(it, {})
            for label, offset, numbers in RES.findall(m.group(4)):
                values = [float(v) for v in numbers.split()]
                have = rec.setdefault(label, [])
                if offset and int(offset) != len(have):
                    raise SystemExit(f"{path}: iteration {it}, reader {label}: piece +{offset} after {len(have)} weights")
                have.extend(values)
        out.update(seen)
    return out


def stats(xs):
    return dict(mean=round(sum(xs) / len(xs), 5), min=min(xs), max=max(xs), n=len(xs)) if xs else None


def arm(folder, passes, keep_steps):
    paths = logs_of(os.path.join(folder, "logs"))
    recs = records(paths)
    rows, profiles, problems = [], [], []
    for it in sorted(recs):
        rec = recs[it]
        out = rec.get("out")
        if out is None or len(out) != passes * N:
            problems.append((it, "out", None if out is None else len(out)))
            continue
        per_pass = []
        for t in range(1, passes + 1):
            prev, same, own = [], [], []
            complete = True
            for j in range(1, N + 1):
                for sub in ("a", "m"):
                    if t == 1 and j == 1 and sub == "a":
                        continue      # the very first attention reads x_0 alone: no reader
                    w = rec.get(f"{t}.{j}{sub}")
                    want = (N if t > 1 else 0) + (j - 1) + (1 if sub == "m" else 0)
                    if w is None or len(w) != want:
                        complete = False
                        problems.append((it, f"{t}.{j}{sub}", None if w is None else len(w)))
                        continue
                    k = N if t > 1 else 0
                    prev.extend(w[:k])
                    same.extend(w[k:k + j - 1])
                    if sub == "m":
                        own.append(w[-1])
            per_pass.append(dict(pass_no=t, readout=stats(out[(t - 1) * N:t * N]),
                                 read_of_previous_pass=stats(prev) if complete else None,
                                 read_of_this_pass_finished_layers=stats(same) if complete else None,
                                 read_of_own_attention_output=stats(own) if complete else None))
        rows.append(dict(step=it, passes=per_pass))
        if it in keep_steps:
            profiles.append(dict(step=it, readout_by_layer=[out[(t - 1) * N:t * N] for t in range(1, passes + 1)]))
    last = max(recs) if recs else None
    if last is not None and last not in keep_steps and recs[last].get("out") and len(recs[last]["out"]) == passes * N:
        out = recs[last]["out"]
        profiles.append(dict(step=last, readout_by_layer=[out[(t - 1) * N:t * N] for t in range(1, passes + 1)]))
    return paths, rows, profiles, problems


def main():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    arms = [
        ("fork84_layers1-48_x3_attention-per-pass", f"{U}/lp/fork85/runs/l1_48x3a", 3, 82000, {82010, 82100, 82200, 82300, 82400}),
        ("fork84_layers1-48_x2_attention-shared", f"{U}/lp/fork85/runs/l1_48x2t", 2, 82000, {82010, 82060, 82120}),
        ("fork14_layers1-48_x2_attention-shared", f"{U}/lp/fork59/runs/l1_48x2t", 2, 14000, {14010, 14100, 14200, 14280}),
        ("fork14_layers1-48_x3_attention-per-pass", f"{U}/lp/fork59/runs/l1_48x3a", 3, 14000, {14010, 14050, 14090}),
    ]
    obj = dict(
        source=dict(written=now, tool="facts/build_readers.py", logs={}),
        what="the trained weights r = c * exp(w) of the range's readers in the 59B forks, from the last forward of the logging rank at each logged step",
        start_values=dict(readout="1 for pass 1, 0.1 for pass 2 and pass 3", read_of_previous_pass=0.5,
                          read_of_this_pass_finished_layers=1, read_of_own_attention_output=1),
        printed_precision="a weight is printed with three significant digits",
        arms={},
    )
    for name, folder, passes, switch, keep in arms:
        paths, rows, profiles, problems = arm(folder, passes, keep)
        obj["source"]["logs"][name] = paths
        obj["arms"][name] = dict(passes=passes, switch_step=switch, layers_in_range=N, rows=rows, readout_profiles=profiles,
                                 steps_with_an_incomplete_record=sorted({p[0] for p in problems}))
        print(f"{name}: {len(rows)} steps, profiles at {[p['step'] for p in profiles]}, incomplete records at "
              f"{sorted({p[0] for p in problems})[:8]}")
        if rows:
            r = rows[-1]
            print("   last:", r["step"], [(p["pass_no"], p["readout"]["mean"], p["read_of_previous_pass"] and p["read_of_previous_pass"]["mean"],
                                           p["read_of_this_pass_finished_layers"] and p["read_of_this_pass_finished_layers"]["mean"],
                                           p["read_of_own_attention_output"] and p["read_of_own_attention_output"]["mean"]) for p in r["passes"]])
    path = os.path.join(DATA, "fork_reader_weights.json")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"wrote fork_reader_weights.json: {os.path.getsize(path):,} bytes")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Refresh the series of the RUNNING arm (fork at step 82,000, layers 1-48 (48 of 48) x 3 passes, recipe).

The fact gatherer's files in ../data are read only for the page builder, and they stop at step 82,400.
This script runs the gatherer's own functions (facts/build_data.py fork(), facts/build_readers.py arm())
with their output folder pointed at build/data_fresh, so that nothing outside build/ is written:

  build/data_fresh/fork84_layers1-48_x3_attention-per-pass.json   the paired rows of the running arm, to the last logged row
  build/data_fresh/fork_reader_weights.json                       the other three arms as in ../data, the running arm refreshed
  build/data_fresh/refresh_log.txt                                what was read and the self-check against the compare tool's table

pdata.py reads a file from build/data_fresh when it exists there and from ../data otherwise.
Training logs are read through grep with fixed patterns (the gatherer's code; *.env.log is never opened; lines that
match key|secret|passw are dropped). Run with: python3 -I -B build/refresh_fork.py [compare-tool output to check against]
"""
import importlib.util
import io
import json
import os
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FACTS = os.path.join(ROOT, "facts")
DATA = os.path.join(ROOT, "data")
FRESH = os.path.join(HERE, "data_fresh")
ARM_FILE = "fork84_layers1-48_x3_attention-per-pass.json"
ARM_KEY = "fork84_layers1-48_x3_attention-per-pass"
SWITCH = 82000


def module(name):
    spec = importlib.util.spec_from_file_location("gatherer_" + name, os.path.join(FACTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    os.umask(0o077)
    sys.dont_write_bytecode = True
    os.makedirs(FRESH, mode=0o700, exist_ok=True)
    check_file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "review", "tool_f85_x3a.txt")
    log = io.StringIO()

    bd = module("build_data")
    bd.DATA = FRESH
    old = json.load(open(os.path.join(DATA, ARM_FILE), encoding="utf-8"))
    cfg = dict(what=old["what"], configuration=old["configuration"], state=old["state"])
    with redirect_stdout(log):
        obj = bd.fork(bd.U + "/lp/fork85", "l1_48x3a", SWITCH, ARM_FILE, cfg, old["segments"], True, check_file)
    rows = obj["rows"]
    # the rows that the gatherer's file already holds must not have changed
    by_step = dict((r["step"], r) for r in rows)
    changed = [r["step"] for r in old["rows"] if r["step"] not in by_step
               or any(by_step[r["step"]][k] != r[k] for k in ("d_ce", "d_training_loss", "d_kl", "ce_arm", "ce_run"))]
    log.write("rows of the gatherer's file: %d; found again unchanged: %d; changed or missing: %s\n"
              % (len(old["rows"]), len(old["rows"]) - len(changed), changed or "none"))
    log.write("rows now: %d (%d .. %d); rows left out (fewer than 10 steps): %s\n"
              % (len(rows), rows[0]["step"], rows[-1]["step"], obj["rows_left_out"]))
    log.write("in-run validation readings of the arm: %s\n" % (obj["in_run_validation"]["arm"] or "none"))

    br = module("build_readers")
    last100 = (rows[-1]["step"] // 100) * 100
    keep = {SWITCH + 10} | set(range(SWITCH + 100, last100 + 1, 100))
    paths, rrows, profiles, problems = br.arm(bd.U + "/lp/fork85/runs/l1_48x3a", 3, keep)
    readers = json.load(open(os.path.join(DATA, "fork_reader_weights.json"), encoding="utf-8"))
    a = readers["arms"][ARM_KEY]
    old_r = dict((r["step"], r) for r in a["rows"])
    new_r = dict((r["step"], r) for r in rrows)
    diff = [s for s in old_r if s not in new_r or new_r[s] != old_r[s]]
    log.write("reader records: %d steps (%d .. %d); the gatherer's %d steps found again unchanged: %s\n"
              % (len(rrows), rrows[0]["step"], rrows[-1]["step"], len(old_r), "yes" if not diff else "NO: %s" % diff[:6]))
    a["rows"] = rrows
    a["readout_profiles"] = [p for p in profiles if p["step"] in keep]
    a["steps_with_an_incomplete_record"] = sorted({p[0] for p in problems})
    readers["source"]["refreshed_arm"] = ARM_KEY
    log.write("readout profiles kept at steps: %s; incomplete records: %s\n"
              % ([p["step"] for p in a["readout_profiles"]], a["steps_with_an_incomplete_record"][:8] or "none"))
    path = os.path.join(FRESH, "fork_reader_weights.json")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(readers, f, indent=1, ensure_ascii=False)
        f.write("\n")

    text = log.getvalue()
    fd = os.open(os.path.join(FRESH, "refresh_log.txt"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(text)
    sys.stdout.write(text)
    tail = rows[-12:]
    for r in tail:
        g = r["gates"] or []
        print("%d  +%d  d_ce %+.4f  d_train %+.4f  d_kl %+.4f  lr %.6e  gates %s  update %s" % (
            r["step"], r["steps_after_switch"], r["d_ce"], r["d_training_loss"], r["d_kl"], r["learning_rate"],
            " ".join("%.4f" % p["gate_mean"] for p in g), " ".join("%.3f" % p["update"] for p in g)))
    return 1 if (changed or diff) else 0


if __name__ == "__main__":
    sys.exit(main())

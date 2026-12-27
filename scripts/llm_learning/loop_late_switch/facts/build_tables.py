#!/usr/bin/env python3
"""build_tables.py: the ladder rows that matter, grouped by question, from ../data/ladder_rows_all.json (which holds
today's output of lp/stack/table.py). Writes ../data/ladder_key_rows.json. Every number is copied from the table; the
script adds only the grouping and the wording of a row (its range and passes in numbers, what it switches on).
Run with python3 -I -B after build_data.py."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

RECIPE3 = "recipe: attention parameters per pass, readout start 1 / 0.1 / 0.1, scalars at 16 x LR"
RECIPE2 = "recipe: attention parameters per pass, readout start 1 / 0.1, scalars at 16 x LR"
STD3 = "standard start: one set of attention parameters, readout start 0.33 each, scalars at 1 x LR"
STD2 = "standard start: one set of attention parameters, readout start 0.5 each, scalars at 1 x LR"
TWIN = "one-pass twin: the same read structure, ONE pass (no loop), reader weights trained from 1"
OVER_INACTIVE = " (switched on over a row that carried the untrained reader weights from step 0)"

# (group, rung, arm, variant)
SELECT = [
    # A. the recipe at the late switch, with its controls
    ("A_late_switch", "q1", "f3zw3sdl16t", RECIPE3), ("A_late_switch", "q1", "s3zw3ph", STD3 + OVER_INACTIVE),
    ("A_late_switch", "q1", "f3zw1p", TWIN),
    ("A_late_switch", "q1", "f3zw2sdl16t", RECIPE2), ("A_late_switch", "q1", "f3zw2ph", STD2),
    ("A_late_switch", "q1", "f3ww3sdl16t", RECIPE3), ("A_late_switch", "q1", "f3ww3ph", STD3), ("A_late_switch", "q1", "f3ww1p", TWIN),
    ("A_late_switch", "q1", "f3yw3sdl16t", RECIPE3), ("A_late_switch", "q1", "f3yw3ph", STD3), ("A_late_switch", "q1", "f3yw1p", TWIN),
    ("A_late_switch", "q2", "f3zw3sdl16t", RECIPE3), ("A_late_switch", "q2", "f3zw3ph", STD3), ("A_late_switch", "q2", "f3zw1p", TWIN),
    ("A_late_switch", "q2", "f3zw2sdl16t", RECIPE2), ("A_late_switch", "q2", "f3zw2ph", STD2),
    ("A_late_switch", "q2", "f3ww3sdl16t", RECIPE3), ("A_late_switch", "q2", "f3ww3ph", STD3), ("A_late_switch", "q2", "f3ww1p", TWIN),
    ("A_late_switch", "q2", "f3yw3sdl16t", RECIPE3), ("A_late_switch", "q2", "f3yw3ph", STD3), ("A_late_switch", "q2", "f3yw1p", TWIN),
    ("A_late_switch", "q3", "f3yw3sdl16t", RECIPE3), ("A_late_switch", "q3", "f3yw3ph", STD3), ("A_late_switch", "q3", "f3yw1p", TWIN),
    ("A_late_switch", "q3", "f3zw2sdl16t", RECIPE2), ("A_late_switch", "q3", "f3zw2ph", STD2), ("A_late_switch", "q3", "f3zw1p", TWIN),
    # B. when the loop is switched on
    ("B_switch_time", "q1", "zw3ph", STD3), ("B_switch_time", "q1", "zw1p", TWIN),
    ("B_switch_time", "q1", "f1zw3sdl16t", RECIPE3), ("B_switch_time", "q1", "s1zw3ph", STD3 + OVER_INACTIVE), ("B_switch_time", "q1", "f1zw1p", TWIN),
    ("B_switch_time", "q1", "fzw3sdl16t", RECIPE3), ("B_switch_time", "q1", "fzw3ph", STD3), ("B_switch_time", "q1", "fzw1p", TWIN),
    ("B_switch_time", "q1", "f3zw3sdl16t", RECIPE3), ("B_switch_time", "q1", "s3zw3ph", STD3 + OVER_INACTIVE), ("B_switch_time", "q1", "f3zw1p", TWIN),
    ("B_switch_time", "q2", "zw3ph", STD3), ("B_switch_time", "q2", "zw1p", TWIN),
    ("B_switch_time", "q2", "f1zw3sdl16t", RECIPE3), ("B_switch_time", "q2", "f1zw1p", TWIN),
    ("B_switch_time", "q2", "fzw3sdl16t", RECIPE3), ("B_switch_time", "q2", "fzw3ph", STD3), ("B_switch_time", "q2", "fzw1p", TWIN),
    ("B_switch_time", "q2", "f3zw3sdl16t", RECIPE3), ("B_switch_time", "q2", "f3zw3ph", STD3), ("B_switch_time", "q2", "f3zw1p", TWIN),
    ("B_switch_time", "q3", "fyw3sdl16t", RECIPE3), ("B_switch_time", "q3", "fyw1p", TWIN),
    ("B_switch_time", "q3", "f3yw3sdl16t", RECIPE3), ("B_switch_time", "q3", "f3yw1p", TWIN),
    # C. which layers (18-layer rung, switch at 75.8 %, standard start, 3 passes) and their one-pass twins
    ("C_which_layers", "q1", "f3xw3ph", STD3), ("C_which_layers", "q1", "f3xw1p", TWIN),
    ("C_which_layers", "q1", "f3ew3ph", STD3), ("C_which_layers", "q1", "f3ew1p", TWIN),
    ("C_which_layers", "q1", "f3yw3ph", STD3), ("C_which_layers", "q1", "f3yw1p", TWIN),
    ("C_which_layers", "q1", "f3lw3ph", STD3), ("C_which_layers", "q1", "f3lw1p", TWIN),
    ("C_which_layers", "q1", "f3ww3ph", STD3), ("C_which_layers", "q1", "f3ww1p", TWIN),
    ("C_which_layers", "q1", "s3zw3ph", STD3 + OVER_INACTIVE), ("C_which_layers", "q1", "f3zw1p", TWIN),
    ("C_which_layers", "q1", "f3yw2ph", STD2), ("C_which_layers", "q1", "f3ww2ph", STD2), ("C_which_layers", "q1", "f3zw2ph", STD2),
    # D. the parts of the recipe one by one (18-layer rung, layers 1-18 x 3, switch at 75.8 %)
    ("D_recipe_parts", "q1", "s3zw3ph", STD3 + OVER_INACTIVE),
    ("D_recipe_parts", "q1", "f3zw3sd", "one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 1 x LR"),
    ("D_recipe_parts", "q1", "f3zw3phl16", "one set of attention parameters, readout start 0.33 each, scalars at 16 x LR"),
    ("D_recipe_parts", "q1", "f3zw3sdl16", "one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 16 x LR"),
    ("D_recipe_parts", "q1", "f3zw3pht", "attention parameters per pass, readout start 0.33 each, scalars at 1 x LR"),
    ("D_recipe_parts", "q1", "f3zw3sdl4t", "attention parameters per pass, readout start 1 / 0.1 / 0.1, scalars at 4 x LR"),
    ("D_recipe_parts", "q1", "f3zw3sdl16t", RECIPE3),
    ("D_recipe_parts", "q1", "f3zw3sdl16tz", RECIPE3 + "; the per-pass attention copies start with ZERO optimizer moments"),
    ("D_recipe_parts", "q1", "f3zw3sa", "one set of attention parameters, a no-op start: readout 0.02 / 0.02 / 1, previous-pass read 0.02, scalars at 1 x LR"),
    ("D_recipe_parts", "q1", "f3zw3phw", "one set of attention parameters, standard start, pass 3 also reads pass 1 (read window 2)"),
    ("D_recipe_parts", "q1", "f3zw32h", "one set of attention parameters, standard start, 2 read blocks of 9 layers instead of one per layer"),
    ("D_recipe_parts", "q1", "f3zw3phx", "one set of attention parameters, standard start, reads summed in fp32"),
    ("D_recipe_parts", "q1", "f3zw3pc", "one set of attention parameters, standard start, content term in the reader weights"),
    ("D_recipe_parts", "q1", "f3zw3frn", "one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 16 x LR, content term at 100 x LR, reads summed in fp32"),
    ("D_recipe_parts", "q1", "f3zw3fr", "attention parameters per pass, readout start 1 / 0.1 / 0.1, scalars at 16 x LR, content term at 100 x LR, reads summed in fp32"),
    ("D_recipe_parts", "q1", "s3zk3qh", "another way to join the passes: anchored write with scalar gates (keep 0.33 each, read 0.5)" + OVER_INACTIVE),
    ("D_recipe_parts", "q1", "f3zw1p", TWIN),
    ("D_recipe_parts", "q2", "f3zw3ph", STD3),
    ("D_recipe_parts", "q2", "f3zw3sdl16", "one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 16 x LR"),
    ("D_recipe_parts", "q2", "f3zw3pht", "attention parameters per pass, readout start 0.33 each, scalars at 1 x LR"),
    ("D_recipe_parts", "q2", "f3zw3sdl4t", "attention parameters per pass, readout start 1 / 0.1 / 0.1, scalars at 4 x LR"),
    ("D_recipe_parts", "q2", "f3zw3sdl16t", RECIPE3),
    ("D_recipe_parts", "q2", "f3zk3qh", "another way to join the passes: anchored write with scalar gates (keep 0.33 each, read 0.5)"),
    ("D_recipe_parts", "q2", "f3zw1p", TWIN),
    ("D_recipe_parts", "q3", "f3yw3ph", STD3),
    ("D_recipe_parts", "q3", "f3yw3sdl16", "one set of attention parameters, readout start 1 / 0.1 / 0.1, scalars at 16 x LR"),
    ("D_recipe_parts", "q3", "f3yw3pht", "attention parameters per pass, readout start 0.33 each, scalars at 1 x LR"),
    ("D_recipe_parts", "q3", "f3yw3sdl16t", RECIPE3),
    ("D_recipe_parts", "q3", "f3yw1p", TWIN),
    # E. from scratch: how the passes are joined (18-layer rung, layers 5-13 (9 of 18))
    ("E_from_scratch_joins", "q1", "yn", "chained passes, no gate"),
    ("E_from_scratch_joins", "q1", "ytb", "chained passes, one gate per token and pass, start 0.5"),
    ("E_from_scratch_joins", "q1", "y3t", "chained passes, one gate per token and pass, start 0.33"),
    ("E_from_scratch_joins", "q1", "yk3qf", "anchored write, scalar gates (keep 0.33 each, read 0.98)"),
    ("E_from_scratch_joins", "q1", "yv3ph", "reads per block of one layer (not per sub-layer), trained scalar weights"),
    ("E_from_scratch_joins", "q1", "yw3ph", STD3 + " (reads per sub-layer)"),
    ("E_from_scratch_joins", "q1", "yt1h", "ONE pass with a token gate from 0.5 (control)"),
    ("E_from_scratch_joins", "q1", "yw1p", TWIN),
]

GROUPS = {
    "A_late_switch": "The recipe switched on at about 75 % of the run (the planned point for production), with the standard start and the one-pass twin of the same range",
    "B_switch_time": "The same range switched on at about 25 % / 50 % / 75 % of the run, and from scratch",
    "C_which_layers": "Which layers are looped (18-layer rung, switch at 75.8 %, standard start), each with its one-pass twin",
    "D_recipe_parts": "The parts of the recipe one at a time, and what was tried and not kept",
    "E_from_scratch_joins": "From scratch on layers 5-13 (9 of 18): the ways of joining the passes",
}


def main():
    allrows = json.load(open(os.path.join(DATA, "ladder_rows_all.json")))
    by = {(r["rung"], r["arm"]): r for r in allrows["rows"]}
    out, missing = [], []
    for group, rung, arm, variant in SELECT:
        r = by.get((rung, arm))
        if r is None:
            missing.append((rung, arm))
            continue
        out.append(dict(
            group=group, rung=rung, rung_layers=r["rung_layers"], arm=arm, name=r["name"], variant=variant, start=r["start"],
            switch_share_pct=r["switch_share_pct"], state=r["state"], reading_step=r["reading_step"],
            reading_share_pct=r["reading_share_pct"], gain=r["gain"], one_pass_twin=r["one_pass_twin"],
            net_of_twin=r["net_of_twin"], factor=r["factor"], factor_over_run=r["factor_over_run"],
            seconds_per_step=r["seconds_per_step"], step_time_x_plain=r["step_time_x_plain"], memory_gb=r["memory_gb"],
            memory_x_plain=r["memory_x_plain"], flags=r["flags"], write_and_extras=(r["write"] + "; " + r["extras"]).strip("; ")))
    obj = dict(
        source=dict(written=allrows["source"]["written"], tool=allrows["source"]["tool"],
                    selection="facts/build_tables.py (grouping and wording only; numbers copied from data/ladder_rows_all.json)"),
        what="the ladder rows that matter, grouped by question. Small models trained with CE only; every gain is validation CE of the row minus the plain model of the same rung at equal steps (mean of three readings; negative = better)",
        rungs=dict(q0=dict(layers=12, hidden=512, steps=4915, role="screen only, not for conclusions"),
                   q1=dict(layers=18, hidden=768, steps=15824, final_reading="step 15,600 (98.6 %)", plain_seconds_per_step=1.23, plain_memory_gb=75.0),
                   q2=dict(layers=24, hidden=1024, steps=36606, final_reading="step 36,000 (98.3 %)", plain_seconds_per_step=1.38, plain_memory_gb=107.0),
                   q3=dict(layers=30, hidden=1280, steps=35219, final_reading="step 34,500 (98.0 %)", plain_seconds_per_step=2.136, plain_memory_gb=146.5)),
        reading_rules=dict(
            band_at_the_end="0.001: the difference between two runs of the same model, mean of three validation readings, at 80-100 % of a run",
            band_earlier="12-layer rung: 0.003 at 50-80 % of a run, 0.004 at 16-50 %, 0.009 at 10-16 %, 0.012 below 10 %; 18- and 24-layer rungs: 0.002-0.003 before 80 %",
            repeats="a from-scratch repeat of a 12-layer row ended 0.0006 away; two launches of the same 18-layer switch row ended 0.0002 apart",
            no_early_ranking="a row below about 40-50 % of its run is not ranked (leads between finished rows moved by up to 0.011 from 16 % of the run)",
            twin="a looped row's gain = the read structure + the loop: the one-pass twin (same layers, same read structure, same start, one pass) is the control; net_of_twin = row - twin on the same readings",
            screen="the 12-layer rung is a screen; conclusions need the 18- and 24-layer rungs",
            evaluation="the document-isolated evaluation of final checkpoints agrees with the in-run validation within 0.001-0.002 on the 18- to 30-layer rungs (up to 0.0025 on the 12-layer rung): from the overview of 11-30"),
        groups=GROUPS,
        rows=out,
        missing=missing,
    )
    path = os.path.join(DATA, "ladder_key_rows.json")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"wrote ladder_key_rows.json: {len(out)} rows, missing {missing}")
    for r in out:
        print(f"{r['group'][:1]} {r['rung']} {r['arm']:13s} {r['name']:36s} sw {str(r['switch_share_pct']):>5s} {r['state'][:14]:14s} "
              f"gain {r['gain']} net {r['net_of_twin']} f {r['factor']} t x{r['step_time_x_plain']} m x{r['memory_x_plain']} | {r['variant'][:60]}")


if __name__ == "__main__":
    main()

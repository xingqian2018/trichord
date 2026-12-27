#!/usr/bin/env python3
"""Write the format dpl.pack_plan_32k/2 metadata of a format /1 pack plan into a new directory, with the row files and the
snapshot as symlinks to the /1 plan (nothing is re-packed). The /2 layout is the one of the 461B phase-1 plan's _version2
(2026-11-21 13:37): manifest.json (format, created_at, blend, params W / n_rows / rows_per_shard, shards name / row_lo /
row_hi), manifest_details.json (everything else), prefixes.json {root: {id: dir}, prefix: {id: {key, tk: {idx, path},
tc: {path, unit_lo, parts}}}} with paths "<$id>/rest", prefixes_stats.json; no teacher_units.json.

usage: plan_v1_to_v2.py <format /1 plan> <new directory> [--history-only-check <reference /2 plan>]
With --history-only-check the files are written to <new directory> and compared with the reference /2 plan: every file
must be byte-identical except manifest_details.json's history."""
import json, os, re, sys, datetime

SRC, OUT = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")
REF = sys.argv[4].rstrip("/") if len(sys.argv) > 4 and sys.argv[3] == "--history-only-check" else None

m1 = json.load(open(f"{SRC}/manifest.json"))
pre1 = json.load(open(f"{SRC}/prefixes.json"))
tu = json.load(open(f"{SRC}/teacher_units.json"))
assert m1["format"] == "dpl.pack_plan_32k/1", m1["format"]
units = tu["units"]
cache_root = m1["inputs"]["cache_root"]


def dumps4(o):
    return json.dumps(o, indent=4)


def dumps_prefixes(o):
    s = json.dumps(o, indent=4)
    return re.sub(r"\[\n\s+(-?\d+(?:,\n\s+-?\d+)*)\n\s*\]",
                  lambda m: "[" + ", ".join(x.strip() for x in m.group(1).split(",")) + "]", s)


# prefixes.json: roots in order of first use (tk.idx, tk.path, tc.path of prefix 0, then 1, ...)
roots = {}


def rel(path, depth):
    r, rest = path, []
    for _ in range(depth):
        r, tail = os.path.split(r)
        rest.insert(0, tail)
    if r not in roots:
        roots[r] = str(len(roots))
    return f"<${roots[r]}>/" + "/".join(rest)


# units of each cache directory: consecutive range of the teacher-pass plan
first, parts = {}, {}
for u, name in enumerate(units):
    d, sep, rest = name.partition("/parts/")
    if d not in first:
        first[d] = u
        parts[d] = None if not sep else []
    if sep:
        lo, hi = map(int, rest.split("-"))
        b = parts[d]
        if not b:
            b.append(lo)
        assert b[-1] == lo and u == first[d] + len(b) - 1, f"{name}: not the next part"
        b.append(hi)
    else:
        assert u == first[d], f"{name}: a whole-directory unit after parts"

table, stats = {}, {}
stat_keys = ["key", "weight", "weight_blend", "avail_docs", "avail_blocks", "avail_tokens", "excluded_blocks", "draws_to_t_max",
             "passes_to_t_max", "blocks_placed", "tokens_placed", "epochs_over_available", "share_placed"]
for j, p in enumerate(pre1):
    assert p["id"] == j
    d = p["cache_dir_key"]
    table[str(j)] = {"key": p["key"], "tk": {"idx": rel(p["index_idx"], 2), "path": rel(p["path"] + ".bin", 2)},
                     "tc": {"path": rel(os.path.join(cache_root, d), 1), "unit_lo": first[d], "parts": parts[d]}}
    stats[str(j)] = {k: p[k] for k in stat_keys}
prefixes = {"root": {i: r for r, i in roots.items()}, "prefix": table}

manifest = {"format": "dpl.pack_plan_32k/2", "created_at": m1["created_at"], "blend": m1["inputs"]["blend"],
            "params": {k: m1["params"][k] for k in ("W", "n_rows", "rows_per_shard")},
            "shards": [{"name": s["name"], "row_lo": s["row_lo"], "row_hi": s["row_hi"]} for s in m1["shards"]]}
shard_keys = ["name", "rows", "blocks", "tokens", "pad_tokens", "pad_fraction", "full_block_rows", "blocks_per_row_max", "pad_max",
              "rows_pad_gt_1024", "rows_pad_gt_half", "blocks_bytes", "nblocks_bytes", "blocks_sha256", "nblocks_sha256"]
today = datetime.date.today().isoformat()
details = {
    "note": "everything about the plan the dataloader does not read; manifest.json holds what it reads",
    "history": [f"{m1['created_at'][:10]} written as dpl.pack_plan_32k/1 by the code below",
                f"{today} converted to dpl.pack_plan_32k/2 into a separate directory (xingqianx): the /2 layout of the 461B "
                f"phase-1 plan's _version2 (prefixes.json {{root, prefix}} with tk / tc, no teacher_units.json, statistics in "
                f"prefixes_stats.json and here); rows_*.npy and snapshot/ are symlinks to the /1 plan {os.path.basename(SRC)}"],
    "files": {
        "prefixes.json": "{root: {id: directory}, prefix: {prefix id: {key, tk: {idx, path}, tc: {path, unit_lo, parts}}}}: a path "
                         "'<$id>/rest' is root[id]/rest; tk.path = the token file (.bin), tk.idx = the index the plan's documents "
                         "come from, tc.path = the prefix's teacher-cache directory, tc.unit_lo / tc.parts = its teacher units: unit "
                         "u (a block's tc_unit) is tc.path/parts/b[j]-b[j+1], j = u - unit_lo (parts null: tc.path itself)",
        "prefixes_stats.json": "{prefix id: {key, weight, weight_blend, avail_*, draws/passes, *_placed, ...}}",
        "rows_<lo>-<hi>.nblocks.npy": "uint16[rows]: blocks of each row",
        "rows_<lo>-<hi>.blocks.npy": "block_dtype[blocks]: the blocks of the shard's rows, in row order",
        "manifest_details.json": "everything else about the plan: history, file descriptions, the generator's code, inputs, "
                                 "parameters, format notes, statistics, shard sizes and sha256",
        "snapshot/": "the teacher-cache snapshot the plan was packed against",
        "manifest.json": "what the dataloader reads: format, created_at, blend, params (W, n_rows, rows_per_shard), shards (name, "
                         "row_lo, row_hi)"},
    "mode": m1["mode"], "code": m1["code"], "inputs": m1["inputs"],
    "params": {k: v for k, v in m1["params"].items() if k not in ("W", "n_rows", "rows_per_shard")},
    "training": m1["training"],
    "teacher": {"units": m1["teacher"]["units"],
                "rows_of_block": "[tc_row, tc_row + len - (flags & 1)) of every row file in prefixes[prefix].tc_path / "
                                 "tc_parts[tc_unit - tc_unit_lo]"},
    "row_rule": m1["row_rule"], "block_dtype": m1["block_dtype"],
    "read": {"tokens": "int32 tokens [tok, tok + len) of prefix[prefix].tk.path",
             "teacher": "rows [tc_row, tc_row + len - (flags & 1)) of every row file in teacher unit tc_unit: "
                        "prefix[prefix].tc.path/parts/b[j]-b[j+1], j = tc_unit - tc.unit_lo",
             "doc": "number in prefix[prefix].tk.idx; cache_doc: the teacher cache's own document number (doc_idx in its "
                    "parts/*/docs.idx; the unfiltered numbering of ultra_v3_phase1_full_nofilter_view)"},
    "flags": m1["flags"], "stats": m1["stats"],
    "shards": [{k: s[k] for k in shard_keys} for s in m1["shards"]],
    "teacher_units_removed": {"roots": tu["roots"], "note": tu["note"]}}

os.makedirs(OUT, exist_ok=False)
for name, text in (("manifest.json", dumps4(manifest)), ("manifest_details.json", dumps4(details)),
                   ("prefixes.json", dumps_prefixes(prefixes)), ("prefixes_stats.json", dumps4(stats))):
    with open(f"{OUT}/{name}", "w") as f:
        f.write(text)
if REF:
    bad = []
    for name in ("manifest.json", "manifest_details.json", "prefixes.json", "prefixes_stats.json"):
        a, b = open(f"{OUT}/{name}").read(), open(f"{REF}/{name}").read()
        if name == "manifest_details.json":
            ja, jb = json.loads(a), json.loads(b)
            ja.pop("history"); jb.pop("history")
            same = ja == jb and list(json.loads(a)) == list(json.loads(b)) and \
                   a.replace(dumps4(json.loads(a)["history"]), "") == a.replace(dumps4(json.loads(a)["history"]), "")
            same = same and dumps4({**json.loads(a), "history": None}) == dumps4({**json.loads(b), "history": None})
        else:
            same = a == b
        print(f"{name}: {'identical' if same else 'DIFFERENT'}" + (" (history excluded)" if name == "manifest_details.json" else ""))
        bad += [] if same else [name]
    print("RESULT:", "reproduces the reference" if not bad else f"differs in {bad}")
    sys.exit(1 if bad else 0)
# rows and snapshot: symlinks to the /1 plan
n = 0
for f in sorted(os.listdir(SRC)):
    if f.startswith("rows_") and f.endswith(".npy"):
        os.symlink(f"{SRC}/{f}", f"{OUT}/{f}")
        n += 1
os.makedirs(f"{OUT}/snapshot")
for f in sorted(os.listdir(f"{SRC}/snapshot")):
    os.symlink(f"{SRC}/snapshot/{f}", f"{OUT}/snapshot/{f}")
print(f"wrote {OUT}: 4 JSON files, {n} row symlinks, snapshot symlinks")

# llm_packplan: offline 32K pack plan code, format `dpl.pack_plan_32k/2`

Kept here so the format /2 version is not lost. The production code in Dense-Pretraining-LMs (branch `xxdev`, commit
`792db5a`) writes format `/1`, the format the 461B production plans use. This folder holds the same code with the
format /2 writer, as of 2026-11-21.

## What is in here

| file | what |
|---|---|
| `dpl/data/pack_plan_32k_par.py` | parallel packer, **writes /2**; verify reads /1 and /2 |
| `dpl/data/pack_plan_32k.py` | plan format constants, `PackPlan` reader (reads /1 and /2), sequential planner (writes /1) |
| `dpl/data/pack_plan_32k_prepack.py` | tc_full snapshot (`snapshot`) + sequential prepack build (writes /1); unchanged from 792db5a |
| `dpl/data/pack_plan_32k_core.cpp`, `pack_plan_32k_par_core.cpp` | C++ cores (built on first use with g++); unchanged from 792db5a |
| `dpl/__init__.py`, `dpl/data/__init__.py` | package files from 792db5a |
| `tests/` | `test_pack_plan_32k_par.py` (the /2 version, incl. `test_format_2_layout`), the other two from 792db5a |
| `tools/plan_v1_to_v2.py` | converts a /1 plan's metadata to /2 in a new directory, rows + snapshot as symlinks (no re-pack) |
| `format2_on_792db5a.patch` | the same /2 change as one patch: `git apply` it in Dense-Pretraining-LMs at 792db5a |

## The /2 layout (461B phase-1 plan's `_version2`, 2026-11-21 13:37)

- `manifest.json`: only what the dataloader reads: `format`, `created_at`, `blend`, `params` (`W`, `n_rows`,
  `rows_per_shard`), `shards` (`name`, `row_lo`, `row_hi`).
- `manifest_details.json`: everything else (history, files, mode, code, inputs, params, training, teacher, row_rule,
  block_dtype, read, flags, stats, shards with sizes and sha256).
- `prefixes.json`: `{"root": {id: dir}, "prefix": {id: {key, tk: {idx, path}, tc: {path, unit_lo, parts}}}}`, paths
  written `<$id>/rest`; `tk.path` = the token file (.bin), `tk.idx` = the document index, `tc.path` = the prefix's
  teacher-cache directory, unit u = `tc.path/parts/b[j]-b[j+1]` with j = u - `unit_lo` (`parts` null: `tc.path`
  itself). JSON with indent 4, integer lists on one line.
- `prefixes_stats.json`: per-prefix statistics. No `teacher_units.json`. Row shards unchanged from /1.

## Checks it has passed

- 35 of the 36 tests pass from this folder (`PYTHONPATH=<this folder> pytest tests`). The one that does not,
  `test_pack_plan_32k.py::test_permutation_and_prefix_key`, compares `cache_prefix_key` with
  `dpl.distill.cache.prefix_key` of the teacher-cache producer, which is not in this folder: run it inside
  Dense-Pretraining-LMs, where it passes.
- 2026-11-21: re-packing the 461B phase-1 plan with this code (job 93144) gave the hand-converted /2 plan byte for byte
  (459 row-file sha256, prefixes.json, prefixes_stats.json identical; manifests differ only in run fields).
- 2026-12-10: `tools/plan_v1_to_v2.py` reproduces the 461B phase-1 `_version2` JSON files byte for byte (history
  excepted); it wrote the 461B phase-2 `_version2`.

## Plans in /2 today

- `cosmos3_llm_datasets/pretrain/pack_plan/prepack_tcfull_snap1120_1421_rtf500_461b_p1_dedup_15p033T_W32768_first_fit_B8W_s1_version2`
  (real copies of the rows)
- `cosmos3_llm_datasets/pretrain/pack_plan/prepack_tcfull_snap1120_1421_rtf500_461b_p2_papers_9p968T_W32768_first_fit_B8W_s1_version2`
  (rows are symlinks to the /1 plan without suffix)

The /2 reader is not in ultra-prod: it was work in Xingqian's local megatron-lm tree.

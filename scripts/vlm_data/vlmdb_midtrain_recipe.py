from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

INVENTORY = "/lustre/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_reasoner_datasets/lance/datasets_inventory_20261130/"
STAGES = [
    ("sc", "Short context", "pre_exp031_101_sc_cosmos4_ultra_short_context_muonh_lr1e3_wu100_linear001_tower1e4", "16K"),
    ("lc", "Long context", "pre_exp031_101_lc_cosmos4_ultra_long_context_256k_from031_101_sc_lr5e4", "256K"),
]


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sc_manifest", required=True)
    parser.add_argument("--lc_manifest", required=True)
    parser.add_argument("--sc_sheet", required=True)
    parser.add_argument("--lc_sheet", required=True)
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--output_json", required=True)
    return parser.parse_args()


def norm(name: str) -> str:
    s = name.lower().replace("-", "_")
    s = re.sub(r"_(0825|0611|0908)$", "", s)
    s = re.sub(r"^(document_+|ocr_+|chart_+|screen_ui_+)?valley_stage(1p5|2)_+", "", s)
    return re.sub(r"_+", "_", s).strip("_")


def load_sheet(path: str) -> dict:
    values = json.load(open(path))["values"]
    header, rows = values[0], {}
    for r in values[1:]:
        if len(r) > 1 and any(x for x in r[1:]):
            rows[r[0]] = dict(zip(header, r))
    return rows


def matcher(names: set[str]):
    by_norm = defaultdict(list)
    for n in names:
        by_norm[norm(n)].append(n)

    def match(key: str, meta: dict) -> str:
        found = re.search(r"dataset_name = '([^']+)'", meta.get("combined_filter", ""))
        cands = ([found.group(1)] if found else []) + [key.split("__", 1)[-1], key]
        for c in cands:
            if c in names:
                return c
        for c in cands:
            hit = by_norm.get(norm(c), [])
            if len(hit) == 1:
                return hit[0]
        return ""

    return match


def stage(manifest_path: str, sheet_path: str, sid: str, label: str, exp: str, ctx: str, match) -> dict:
    m = json.load(open(manifest_path))
    sheet = load_sheet(sheet_path)
    group_of = {k: g for g, ks in m["stream_groups"].items() for k in ks}
    streams = []
    for key, s in m["streams"].items():
        meta = s["metadata"]
        found = re.search(r"dataset_name = '([^']+)'", meta.get("combined_filter", ""))
        row = sheet.get(key.split("__", 1)[-1]) or (sheet.get(found.group(1)) if found else None) or {}
        streams.append([key, group_of.get(key, ""), row.get("Collection") or key.split("__", 1)[0], row.get("Media type") or "",
                        int(meta["num_rows"]), s["weight"], match(key, meta)])
    return {"id": sid, "label": label, "recipe": m["recipe_name"], "exp": exp, "ctx": ctx, "created": m.get("created_at", ""),
            "manifest": INVENTORY + Path(manifest_path).name, "streams": streams}


def main() -> None:
    args = parse_arguments()
    names = set(json.load(open(args.stats_json))["dataset_to_fragments"])
    match = matcher(names)
    out = {"stages": [stage(getattr(args, f"{sid}_manifest"), getattr(args, f"{sid}_sheet"), sid, label, exp, ctx, match)
                      for sid, label, exp, ctx in STAGES]}
    Path(args.output_json).write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    for st in out["stages"]:
        tot = sum(r[4] * r[5] for r in st["streams"])
        hit = sum(r[4] * r[5] for r in st["streams"] if r[6])
        print(st["recipe"], len(st["streams"]), f"draws {tot / 1e6:.1f}M matched {hit / 1e6:.1f}M")


if __name__ == "__main__":
    main()

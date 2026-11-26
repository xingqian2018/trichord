import argparse
import bisect
import json
import math
import time
from collections import defaultdict
from itertools import pairwise

import lance
import numpy as np
import pyarrow.compute as pc
from cosmos_data.gcs_utils import setup_gcs_auth
from cosmos_sila.core.utils import LANCE_STORAGE_OPTIONS

MIDTRAIN_SOURCE_DATASETS = [
    "commoncatalog-cc-by",
    "megalith-10m-original",
    "megascenes",
    "commoncatalog-cc-by-sa",
    "multiaspect-4k-1m",
    "photo-concept-bucket",
    "Fine-T2I-curated",
    "4KLSDB",
    "Aesthetic-Train-V2",
    "LSDIR",
    "human_sft",
    "pexels_residual_trustedK1_v2",
    "hq-50k",
    "unsplash_lite",
    "uhd-iqa",
    "flickr2k",
]
MIDTRAIN_FRAGMENT_IDS = "37045,37159,37168-37171,40561-40985"

AR_TARGETS = [
    ("9:16", 9 / 16),
    ("2:3", 2 / 3),
    ("3:4", 3 / 4),
    ("1:1", 1.0),
    ("4:3", 4 / 3),
    ("3:2", 3 / 2),
    ("16:9", 16 / 9),
]
AR_TALL_LIMIT = 0.5
AR_WIDE_LIMIT = 2.0
FLOAT_EPS = 1e-9
AR_LOG_TARGETS = np.log(np.array([t for _, t in AR_TARGETS]))
AR_LOG_EDGES = (AR_LOG_TARGETS[:-1] + AR_LOG_TARGETS[1:]) / 2
AR_TALL_CODE = len(AR_TARGETS)
AR_WIDE_CODE = AR_TALL_CODE + 1
AR_NONE_CODE = AR_TALL_CODE + 2
AR_LABELS = [name for name, _ in AR_TARGETS] + ["<=1:2", ">=2:1", "ar_none"]

RES_TIERS = [
    ("256p", 256 * 256),
    ("480p", 854 * 480),
    ("720p", 1280 * 720),
    ("768p", 1024 * 1024),
    ("1080p", 1920 * 1080),
    ("1440p", 2560 * 1440),
    ("1536p", 2048 * 2048),
    ("2160p", 3840 * 2160),
]
RES_CANVAS_ALIGN = 16


def aligned_canvas(area, t):
    width = math.floor(math.sqrt(area * t) / RES_CANVAS_ALIGN + FLOAT_EPS) * RES_CANVAS_ALIGN
    height = math.floor(math.sqrt(area / t) / RES_CANVAS_ALIGN + FLOAT_EPS) * RES_CANVAS_ALIGN
    return width, height


RES_LOWER_BOUNDS = [min(w * h for w, h in (aligned_canvas(area, t) for _, t in AR_TARGETS)) for _, area in RES_TIERS]
assert all(a < b for a, b in pairwise(RES_LOWER_BOUNDS)), RES_LOWER_BOUNDS
RES_THRESHOLDS = np.array(RES_LOWER_BOUNDS, dtype=np.float64)
RES_NONE_CODE = len(RES_TIERS) + 1
RES_LABELS = ["lt_256p"] + [name for name, _ in RES_TIERS] + ["res_none"]


def ar_res_codes(width, height):
    w = pc.fill_null(width, 0).to_numpy(zero_copy_only=False).astype(np.float64)
    h = pc.fill_null(height, 0).to_numpy(zero_copy_only=False).astype(np.float64)
    valid = (w > 0) & (h > 0)
    w = np.where(valid, w, 1.0)
    h = np.where(valid, h, 1.0)
    log_r = np.log(w / h)
    bin_idx = np.searchsorted(AR_LOG_EDGES, log_r, side="right")
    tall = log_r <= math.log(AR_TALL_LIMIT)
    wide = log_r >= math.log(AR_WIDE_LIMIT)
    ar_code = np.where(tall, AR_TALL_CODE, bin_idx)
    ar_code = np.where(wide, AR_WIDE_CODE, ar_code)
    ar_code = np.where(valid, ar_code, AR_NONE_CODE)
    res_code = np.searchsorted(RES_THRESHOLDS, w * h, side="right")
    res_code = np.where(valid, res_code, RES_NONE_CODE)
    return ar_code.astype(np.int8), res_code.astype(np.int8)


def parse_fragment_ids(spec):
    ids = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            ids.update(range(int(a), int(b) + 1))
        elif part:
            ids.add(int(part))
    return ids


def size_definition():
    return {
        "aspect_ratio": {
            "targets": {name: round(t, 6) for name, t in AR_TARGETS},
            "range_edges": [round(float(e), 6) for e in np.exp(AR_LOG_EDGES)],
            "tall_limit": AR_TALL_LIMIT,
            "wide_limit": AR_WIDE_LIMIT,
            "rule": "r = w/h goes to the target whose log-midpoint range contains it; r <= tall_limit is '<=1:2', r >= wide_limit is '>=2:1'",
        },
        "resolution": {
            "tiers": dict(RES_TIERS),
            "canvas_align": RES_CANVAS_ALIGN,
            "ranges": {
                name: [low, high]
                for name, low, high in zip(RES_LABELS[:-1], [0, *RES_LOWER_BOUNDS], [*RES_LOWER_BOUNDS, None], strict=True)
            },
            "range_rule": "[low, high): low inclusive, high exclusive; high=None is unbounded",
            "measure": "raw pixel area w * h",
        },
    }


SCORE_COLUMN = "filter_real_image_qjudge_v0"
SCORE_VALUES = (0, 60, 100)
OVERALL = "Overall"
FLAG_PATHS = [("Quality", "Orientation", "upright_orientation")]
HIST_EDGES = [40, 45] + [49.5 + i for i in range(12)] + [65, 70.5]
HIST_BINS = len(HIST_EDGES) + 1


def hist_labels():
    labels = ["<40", "40-45", "45-49.5"]
    labels += [str(50 + i) for i in range(11)]
    labels += ["60.5-65", "65-70.5", ">=70.5"]
    return labels


SCENARIOS = [("all", None), ("min_768p", "768p"), ("min_1536p", "1536p")]


def mean_of(values):
    return sum(values) / len(values) if values else None


def flatten(tree):
    nodes = {}
    flags = {}
    l1_values = []
    for l1, l2s in tree.items():
        l2_means = []
        for l2, l3s in l2s.items():
            scores = []
            for l3, value in l3s.items():
                if isinstance(value, bool):
                    flags[f"{l1}/{l2}/{l3}"] = value
                elif value is None and (l1, l2, l3) in FLAG_PATHS:
                    flags[f"{l1}/{l2}/{l3}"] = None
                elif isinstance(value, (int, float)):
                    nodes[f"{l1}/{l2}/{l3}"] = float(value)
                    scores.append(float(value))
            l2_mean = mean_of(scores)
            if l2_mean is not None:
                nodes[f"{l1}/{l2}"] = l2_mean
                l2_means.append(l2_mean)
        l1_mean = mean_of(l2_means)
        if l1_mean is not None:
            nodes[l1] = l1_mean
            l1_values.append(l1_mean)
    overall = mean_of(l1_values)
    if overall is not None:
        nodes[OVERALL] = overall
    for path in FLAG_PATHS:
        key = "/".join(path)
        if key not in flags:
            flags[key] = None
    return nodes, flags


class Accumulator:
    def __init__(self, ar_labels):
        self.ar_labels = ar_labels
        self.images = defaultdict(int)
        self.nodes = defaultdict(lambda: np.zeros(5, dtype=np.float64))
        self.flags = defaultdict(lambda: np.zeros(3, dtype=np.int64))
        self.hists = defaultdict(lambda: np.zeros(HIST_BINS, dtype=np.int64))

    def add(self, scenario, ar_code, nodes, flags):
        for group in (self.ar_labels[ar_code], "all_ar"):
            self.images[(scenario, group)] += 1
            for path, value in nodes.items():
                stat = self.nodes[(scenario, group, path)]
                stat[0] += 1
                stat[1] += value
                if value == 0:
                    stat[2] += 1
                elif value == 60:
                    stat[3] += 1
                elif value == 100:
                    stat[4] += 1
                if path.count("/") < 2:
                    self.hists[(scenario, group, path)][bisect.bisect_right(HIST_EDGES, value)] += 1
            for path, value in flags.items():
                self.flags[(scenario, group, path)][2 if value is None else (0 if value else 1)] += 1

    def result(self):
        out = {}
        for (scenario, group), count in self.images.items():
            out.setdefault(scenario, {}).setdefault(group, {"images": count, "nodes": {}, "flags": {}})
        for (scenario, group, path), stat in self.nodes.items():
            n, total, c0, c60, c100 = stat
            out[scenario][group]["nodes"][path] = {
                "n": int(n),
                "mean": total / n,
                "fail": int(c0),
                "pass": int(c60),
                "excel": int(c100),
            }
        for (scenario, group, path), stat in self.hists.items():
            out[scenario][group]["nodes"][path]["hist"] = [int(x) for x in stat]
        for (scenario, group, path), stat in self.flags.items():
            out[scenario][group]["flags"][path] = {"true": int(stat[0]), "false": int(stat[1]), "null": int(stat[2])}
        return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_lancedb_path", default="gs://nv-00-10206-lancedb/prod/image/image_meta_table_full.lance")
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--fragment_id", default=None)
    parser.add_argument("--max_rows", type=int, default=0)
    parser.add_argument("--version", type=int, default=None)
    args = parser.parse_args()

    setup_gcs_auth()
    dataset = lance.dataset(args.input_lancedb_path, version=args.version, storage_options=LANCE_STORAGE_OPTIONS)
    fragment_ids = sorted(parse_fragment_ids(args.fragment_id or MIDTRAIN_FRAGMENT_IDS))
    existing = {f.fragment_id for f in dataset.get_fragments()}
    fragment_ids = [i for i in fragment_ids if i in existing]
    fragments = [dataset.get_fragment(i) for i in fragment_ids]
    quoted = ", ".join("'" + n + "'" for n in MIDTRAIN_SOURCE_DATASETS)
    scanner = dataset.scanner(
        columns=["source_dataset", "width", "height", SCORE_COLUMN],
        filter=f"{SCORE_COLUMN} IS NOT NULL AND source_dataset IN ({quoted})",
        fragments=fragments,
        batch_size=16384,
        batch_readahead=32,
    )

    res_labels = RES_LABELS
    thresholds = {name: (None if tier is None else res_labels.index(tier)) for name, tier in SCENARIOS}
    acc = Accumulator(AR_LABELS)
    per_source = defaultdict(int)
    rows = 0
    unparsed = 0
    start = time.time()
    for batch in scanner.to_batches():
        ar_codes, res_codes = ar_res_codes(batch.column("width"), batch.column("height"))
        sources = batch.column("source_dataset").to_pylist()
        raw = batch.column(SCORE_COLUMN).to_pylist()
        for i, text in enumerate(raw):
            try:
                nodes, flags = flatten(json.loads(text))
            except (json.JSONDecodeError, AttributeError):
                unparsed += 1
                continue
            per_source[sources[i]] += 1
            ar_code = int(ar_codes[i])
            res_code = int(res_codes[i])
            for name, low in thresholds.items():
                if low is None or (res_code >= low and res_code != RES_NONE_CODE):
                    acc.add(name, ar_code, nodes, flags)
        rows += batch.num_rows
        if rows % (16384 * 20) < 16384:
            print(f"rows={rows} unparsed={unparsed} elapsed={time.time() - start:.0f}s", flush=True)
        if args.max_rows and rows >= args.max_rows:
            break

    output = {
        "table": args.input_lancedb_path,
        "table_version": dataset.version,
        "column": SCORE_COLUMN,
        "rows_scored": rows,
        "unparsed": unparsed,
        "per_source": dict(per_source),
        "scenarios": {name: None if tier is None else f"res tier >= {tier}" for name, tier in SCENARIOS},
        "ar_labels": AR_LABELS,
        "hist_labels": hist_labels(),
        "hist_edges": HIST_EDGES,
        "flag_null_rule": "null upright_orientation is counted as true",
        "bucket_definition": size_definition(),
        "result": acc.result(),
    }
    with open(args.output_json, "w") as f:
        json.dump(output, f, ensure_ascii=False)
    print(f"done rows={rows} unparsed={unparsed} elapsed={time.time() - start:.0f}s -> {args.output_json}")


if __name__ == "__main__":
    main()

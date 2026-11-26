import argparse
import json
import sys
import time
from pathlib import Path

import lance
import numpy as np
from cosmos_data.gcs_utils import setup_gcs_auth
from cosmos_sila.core.utils import LANCE_STORAGE_OPTIONS

sys.path.insert(0, str(Path(__file__).resolve().parent))

from qjudge_filter_stats import (
    AR_LABELS,
    HIST_EDGES,
    HIST_BINS,
    MIDTRAIN_FRAGMENT_IDS,
    MIDTRAIN_SOURCE_DATASETS,
    OVERALL,
    RES_LABELS,
    RES_NONE_CODE,
    SCENARIOS,
    SCORE_COLUMN,
    ar_res_codes,
    hist_labels,
    parse_fragment_ids,
)

GROUPS = [
    ("Quality", "Realism", ["Physical Logic", "Material Texture"]),
    ("Quality", "Detail", ["Noise", "Edge Clarity", "Naturalness"]),
    ("Quality", "Resolution", ["Resolution"]),
    ("Aesthetics", "Composition", ["Composition"]),
    ("Aesthetics", "Color Harmony", ["Color Harmony"]),
    ("Aesthetics", "Lighting", ["Lighting & Atmosphere"]),
    ("Aesthetics", "Anatomical Portraiture", ["Anatomical Fidelity"]),
    ("Creative Generation", "Feature Matching", ["Feature Matching"]),
    ("Creative Generation", "Text Rendering", ["Text Accuracy", "Text Layout"]),
    ("Creative Generation", "Design Applications", ["Graphic Design", "Product Design", "Spatial Design", "Game Design"]),
]
L1_NAMES = ["Quality", "Aesthetics", "Creative Generation"]
ITEMS = [f"{l1}/{l2}/{l3}" for l1, l2, l3s in GROUPS for l3 in l3s]
ITEM_INDEX = {p: i for i, p in enumerate(ITEMS)}
THRESHOLDS = [60.5, 65.0, 70.5]
FINE_PER_POINT = 10
FINE_BINS = 100 * FINE_PER_POINT + 1


def parse_block(texts, unknown):
    block = np.full((len(texts), len(ITEMS)), np.nan, dtype=np.float32)
    keep = np.ones(len(texts), dtype=bool)
    bad = 0
    for i, text in enumerate(texts):
        try:
            tree = json.loads(text)
            for l1, l2s in tree.items():
                for l2, l3s in l2s.items():
                    for l3, value in l3s.items():
                        if isinstance(value, bool) or not isinstance(value, (int, float)):
                            continue
                        path = f"{l1}/{l2}/{l3}"
                        j = ITEM_INDEX.get(path)
                        if j is None:
                            unknown[path] = unknown.get(path, 0) + 1
                        else:
                            block[i, j] = value
        except (json.JSONDecodeError, AttributeError):
            bad += 1
            keep[i] = False
    return block, keep, bad


def scan(args):
    setup_gcs_auth()
    dataset = lance.dataset(args.input_lancedb_path, version=args.version, storage_options=LANCE_STORAGE_OPTIONS)
    existing = {f.fragment_id for f in dataset.get_fragments()}
    fragment_ids = sorted(i for i in parse_fragment_ids(args.fragment_id or MIDTRAIN_FRAGMENT_IDS) if i in existing)
    quoted = ", ".join("'" + n + "'" for n in MIDTRAIN_SOURCE_DATASETS)
    scanner = dataset.scanner(
        columns=["width", "height", SCORE_COLUMN],
        filter=f"{SCORE_COLUMN} IS NOT NULL AND source_dataset IN ({quoted})",
        fragments=[dataset.get_fragment(i) for i in fragment_ids],
        batch_size=16384,
        batch_readahead=32,
    )
    blocks, ars, ress = [], [], []
    rows = 0
    unparsed = 0
    unknown = {}
    start = time.time()
    for batch in scanner.to_batches():
        ar_codes, res_codes = ar_res_codes(batch.column("width"), batch.column("height"))
        texts = batch.column(SCORE_COLUMN).to_pylist()
        block, keep, bad = parse_block(texts, unknown)
        unparsed += bad
        blocks.append(block[keep])
        ars.append(ar_codes[keep])
        ress.append(res_codes[keep])
        rows += batch.num_rows
        if rows % (16384 * 40) < 16384:
            print(f"rows={rows} unparsed={unparsed} elapsed={time.time() - start:.0f}s", flush=True)
        if args.max_rows and rows >= args.max_rows:
            break
    print(f"scan done rows={rows} unparsed={unparsed} elapsed={time.time() - start:.0f}s", flush=True)
    return dataset.version, rows, unparsed, unknown, np.concatenate(blocks), np.concatenate(ars), np.concatenate(ress)


def group_arrays(x, mu):
    out = []
    for l1, l2, l3s in GROUPS:
        cols = [ITEM_INDEX[f"{l1}/{l2}/{l3}"] for l3 in l3s]
        xg = x[:, cols].astype(np.float64)
        mask = ~np.isnan(xg)
        n = mask.sum(axis=1)
        d = np.where(mask, xg - mu[cols], 0.0)
        out.append({
            "l1": l1,
            "path": f"{l1}/{l2}",
            "size": len(cols),
            "m": float(mu[cols].mean()),
            "n": n,
            "s": d.sum(axis=1),
            "ss": (d * d).sum(axis=1),
            "raw_sum": np.where(mask, xg, 0.0).sum(axis=1),
        })
    return out


def variance_components(groups):
    per_group = {}
    ssw = dfw = 0.0
    ssb = 0.0
    inv_n = 0.0
    m_total = 0
    for g in groups:
        if g["size"] < 2:
            continue
        sel = g["n"] >= 2
        n = g["n"][sel].astype(np.float64)
        s = g["s"][sel]
        ss = g["ss"][sel]
        if not len(n):
            continue
        dbar = s / n
        g_ssw = float((ss - s * s / n).sum())
        g_dfw = float((n - 1).sum())
        g_ssb = float(((dbar - dbar.mean()) ** 2).sum())
        g_inv = float((1 / n).sum())
        g_m = int(len(n))
        sigma2 = g_ssw / g_dfw
        tau2 = g_ssb / g_m - sigma2 * g_inv / g_m
        per_group[g["path"]] = {
            "pairs": g_m,
            "sigma2": sigma2,
            "s2": g_ssb / g_m,
            "mean_inv_n": g_inv / g_m,
            "tau2": tau2,
            "k": sigma2 / tau2 if tau2 > 0 else None,
        }
        ssw += g_ssw
        dfw += g_dfw
        ssb += g_ssb
        inv_n += g_inv
        m_total += g_m
    sigma2 = ssw / dfw
    s2 = ssb / m_total
    tau2 = s2 - sigma2 * inv_n / m_total
    k = sigma2 / tau2 if tau2 > 0 else float("inf")
    pooled = {"pairs": m_total, "sigma2": sigma2, "s2": s2, "mean_inv_n": inv_n / m_total, "tau2": tau2, "k": k}
    return pooled, per_group


def scores(groups, k):
    raw, eb = {}, {}
    for g in groups:
        n = g["n"]
        with np.errstate(invalid="ignore", divide="ignore"):
            raw[g["path"]] = np.where(n > 0, g["raw_sum"] / np.maximum(n, 1), np.nan)
        eb[g["path"]] = g["m"] + g["s"] / (n + k)
    for l1 in L1_NAMES:
        paths = [g["path"] for g in groups if g["l1"] == l1]
        stack = np.vstack([raw[p] for p in paths])
        cnt = (~np.isnan(stack)).sum(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            raw[l1] = np.where(cnt > 0, np.nansum(stack, axis=0) / np.maximum(cnt, 1), np.nan)
        eb[l1] = np.vstack([eb[p] for p in paths]).mean(axis=0)
    stack = np.vstack([raw[l1] for l1 in L1_NAMES])
    cnt = (~np.isnan(stack)).sum(axis=0)
    raw[OVERALL] = np.where(cnt > 0, np.nansum(stack, axis=0) / np.maximum(cnt, 1), np.nan)
    eb[OVERALL] = np.vstack([eb[l1] for l1 in L1_NAMES]).mean(axis=0)
    return raw, eb


def aggregate(metrics, ar, res):
    n_ar = len(AR_LABELS)
    edges = np.array(HIST_EDGES)
    result = {}
    for name, tier in SCENARIOS:
        if tier is None:
            sel = np.ones(len(ar), dtype=bool)
        else:
            low = RES_LABELS.index(tier)
            sel = (res >= low) & (res != RES_NONE_CODE)
        a = ar[sel].astype(np.int64)
        images = np.bincount(a, minlength=n_ar)
        block = {}
        for code, label in enumerate(AR_LABELS):
            if images[code]:
                block[label] = {"images": int(images[code]), "nodes": {}}
        block["all_ar"] = {"images": int(sel.sum()), "nodes": {}}
        for path, values in metrics.items():
            v = values[sel]
            ok = ~np.isnan(v)
            av = a[ok]
            vv = v[ok]
            bins = np.searchsorted(edges, vv, side="right")
            fine_bins = np.clip((vv * FINE_PER_POINT).astype(np.int64), 0, FINE_BINS - 1)
            fine = np.bincount(av * FINE_BINS + fine_bins, minlength=n_ar * FINE_BINS).reshape(n_ar, FINE_BINS)
            cnt = np.bincount(av, minlength=n_ar)
            tot = np.bincount(av, weights=vv, minlength=n_ar)
            hist = np.bincount(av * HIST_BINS + bins, minlength=n_ar * HIST_BINS).reshape(n_ar, HIST_BINS)
            for code, label in enumerate(AR_LABELS):
                if cnt[code]:
                    block[label]["nodes"][path] = {"n": int(cnt[code]), "mean": float(tot[code] / cnt[code]), "hist": [int(c) for c in hist[code]], "fine": [int(c) for c in fine[code]]}
            if len(vv):
                block["all_ar"]["nodes"][path] = {"n": int(len(vv)), "mean": float(vv.mean()), "hist": [int(c) for c in hist.sum(axis=0)], "fine": [int(c) for c in fine.sum(axis=0)]}
        result[name] = block
    return result


def compare(raw, eb, ar):
    out = {}
    groups = [("all_ar", np.ones(len(ar), dtype=bool))] + [(label, ar == code) for code, label in enumerate(AR_LABELS)]
    for label, sel in groups:
        r = raw[OVERALL][sel]
        e = eb[OVERALL][sel]
        if not len(r):
            continue
        rows = {}
        for t in THRESHOLDS:
            rb = r >= t
            ebb = e >= t
            rows[str(t)] = {"raw": int(rb.sum()), "eb": int(ebb.sum()), "both": int((rb & ebb).sum()), "raw_only": int((rb & ~ebb).sum()), "eb_only": int((~rb & ebb).sum())}
            top = int(rb.sum())
            if top:
                cutoff = float(np.sort(e)[-top])
                eb_top = e >= cutoff
                rows[str(t)]["same_count"] = {"n": top, "eb_cutoff": cutoff, "eb_n": int(eb_top.sum()), "overlap": int((rb & eb_top).sum())}
        ok = ~np.isnan(r)
        out[label] = {
            "images": int(len(r)),
            "thresholds": rows,
            "mean_abs_change": float(np.abs(e[ok] - r[ok]).mean()),
            "pearson": float(np.corrcoef(r[ok], e[ok])[0, 1]),
        }
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_lancedb_path", default="gs://nv-00-10206-lancedb/prod/image/image_meta_table_full.lance")
    parser.add_argument("--version", type=int, default=None)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--fragment_id", default=None)
    parser.add_argument("--max_rows", type=int, default=0)
    args = parser.parse_args()

    version, rows, unparsed, unknown, x, ar, res = scan(args)
    start = time.time()
    mask = ~np.isnan(x)
    count = mask.sum(axis=0)
    mu = np.where(mask, x, 0).sum(axis=0, dtype=np.float64) / np.maximum(count, 1)
    groups = group_arrays(x, mu)
    pooled, per_group = variance_components(groups)
    k = pooled["k"]
    raw, eb = scores(groups, k)
    n_dist = {g["path"]: {str(v): int(c) for v, c in zip(*np.unique(g["n"], return_counts=True))} for g in groups}
    output = {
        "table": args.input_lancedb_path,
        "table_version": version,
        "column": SCORE_COLUMN,
        "method": "empirical Bayes shrinkage per L2 group: L2 = m_g + sum(x_ij - mu_j) / (n_ig + k), k = sigma2 / tau2 pooled over groups with >= 2 items, (image, group) pairs with n_ig >= 2",
        "rows_scored": rows,
        "images": int(len(ar)),
        "unparsed": unparsed,
        "unknown_items": unknown,
        "items": {p: {"n": int(c), "mu": float(m)} for p, c, m in zip(ITEMS, count, mu)},
        "group_avg": {g["path"]: g["m"] for g in groups},
        "n_distribution": n_dist,
        "estimate": {"pooled": pooled, "per_group": per_group},
        "ar_labels": AR_LABELS,
        "hist_labels": hist_labels(),
        "hist_edges": HIST_EDGES,
        "fine_bin_width": 1 / FINE_PER_POINT,
        "compare": compare(raw, eb, ar),
        "result_raw": aggregate(raw, ar, res),
        "result": aggregate(eb, ar, res),
    }
    with open(args.output_json, "w") as f:
        json.dump(output, f, ensure_ascii=False)
    print(f"k={k:.4f} sigma2={pooled['sigma2']:.3f} tau2={pooled['tau2']:.3f} post elapsed={time.time() - start:.0f}s -> {args.output_json}")


if __name__ == "__main__":
    main()

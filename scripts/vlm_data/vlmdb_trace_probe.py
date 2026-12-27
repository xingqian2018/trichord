from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import lance

from vlmdb_fragment_stats import CONV_TABLE, storage_options

PATTERNS = {
    "think_tag": re.compile(r"</?think(ing)?>", re.I),
    "reasoning_content": re.compile(r'"reasoning_content"\s*:\s*"[^"]'),
    "thinking_field": re.compile(r'"thinking"\s*:\s*"[^"]'),
    "tool_call_tag": re.compile(r"</?tool_?call>|<function=|<\|tool", re.I),
    "tool_calls_field": re.compile(r'"tool_calls"\s*:\s*\[\s*\{'),
    "tool_role": re.compile(r'"role"\s*:\s*"(tool|function|ipython)"'),
    "tool_use": re.compile(r'"type"\s*:\s*"(tool_use|tool_result|function_call)"'),
}
MEDIA_REF = re.compile(r'"type"\s*:\s*"(image|video|image_url|video_url)"')


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--conv_table", default=CONV_TABLE)
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--rows_per_fragment", type=int, default=6)
    parser.add_argument("--workers", type=int, default=64)
    return parser.parse_args()


def has_media(text: str, files: str | None) -> bool:
    return bool(files and files.strip() not in ("[]", "null", "")) or bool(MEDIA_REF.search(text))


def read_rows(ds: "lance.LanceDataset", fid: int, name: str, limit: int) -> list[tuple[str, bool]]:
    for attempt in range(4):
        try:
            table = ds.get_fragment(fid).to_table(columns=["conv_text", "media_files"], filter=f"dataset_name = '{name}'", limit=limit)
            texts = [t or "" for t in table.column("conv_text").to_pylist()]
            return [(t, has_media(t, f)) for t, f in zip(texts, table.column("media_files").to_pylist())]
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 + 3 * attempt)
    return []


def probe(ds: "lance.LanceDataset", name: str, info: dict, limit: int) -> dict:
    hit: Counter = Counter()
    examples: dict[str, str] = {}
    n = 0
    nomedia = 0
    try:
        for fid in sorted({info["min_fragment_id"], info["max_fragment_id"]}):
            for text, media in read_rows(ds, fid, name, limit):
                n += 1
                nomedia += not media
                for key, pat in PATTERNS.items():
                    m = pat.search(text)
                    if m:
                        hit[key] += 1
                        examples.setdefault(key, text[max(0, m.start() - 80): m.end() + 80])
    except Exception as e:
        return {"err": str(e)[:200]}
    return {"n": n, "nomedia": nomedia, "hit": dict(hit), "ex": examples}


def main() -> None:
    args = parse_arguments()
    datasets = json.load(open(args.stats_json))["dataset_to_fragments"]
    ds = lance.dataset(args.conv_table, storage_options=storage_options(args.aws_profile))
    names = list(datasets)
    out: dict[str, dict] = {}
    t0 = time.time()
    with ThreadPoolExecutor(args.workers) as pool:
        for i, (name, r) in enumerate(zip(names, pool.map(lambda x: probe(ds, x, datasets[x], args.rows_per_fragment), names))):
            out[name] = r
            if i % 500 == 0:
                print(f"{i}/{len(names)} {time.time() - t0:.0f}s", flush=True)
    json.dump(out, open(args.output_json, "w"), ensure_ascii=False)
    hits = sum(1 for r in out.values() if r.get("hit"))
    errs = sum(1 for r in out.values() if "err" in r)
    print(f"done {len(out)} datasets, {hits} with markers, {errs} errors, {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()

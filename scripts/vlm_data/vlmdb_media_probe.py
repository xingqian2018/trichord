from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor

import lance

from vlmdb_fragment_stats import CONV_TABLE, storage_options
from vlmdb_version_dups import fragment_ids


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--conv_table", default=CONV_TABLE)
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--rows_per_fragment", type=int, default=50)
    parser.add_argument("--workers", type=int, default=64)
    return parser.parse_args()


def count_media(text: str | None) -> tuple[int, int]:
    try:
        files = json.loads(text or "[]") or []
    except json.JSONDecodeError:
        return 0, 0
    kinds = [str(f.get("mime_type") or "").split("/")[0] for f in files if isinstance(f, dict)]
    return kinds.count("image"), kinds.count("video")


def classify(rows: list[tuple[int, int]]) -> str:
    if not rows:
        return ""
    img = sum(1 for i, _ in rows if i)
    vid = sum(1 for _, v in rows if v)
    if vid and img:
        return "image + video"
    if vid:
        return "video"
    if not img:
        return "无 media"
    return "multi-image" if sum(1 for i, _ in rows if i > 1) >= 0.5 * len(rows) else "image"


def main() -> None:
    args = parse_arguments()
    stats = json.load(open(args.stats_json))
    conv = lance.dataset(args.conv_table, storage_options=storage_options(args.aws_profile))
    names = list(stats["dataset_to_fragments"])

    def read(name: str, fid: int) -> list[str | None]:
        for attempt in range(4):
            try:
                return conv.get_fragment(fid).to_table(columns=["media_files"], filter=f"dataset_name = '{name}'", limit=args.rows_per_fragment).column("media_files").to_pylist()
            except Exception:
                time.sleep(2 + 3 * attempt)
        return []

    def probe(name: str) -> tuple[str, dict]:
        fids = fragment_ids(stats["dataset_to_fragments"][name]["fragment_ids"])
        rows = [count_media(t) for fid in sorted({fids[0], fids[-1]}) for t in read(name, fid)]
        return name, {"n": len(rows), "img": sum(i for i, _ in rows), "vid": sum(v for _, v in rows),
                      "multi": sum(1 for i, _ in rows if i > 1), "cls": classify(rows)}

    with ThreadPoolExecutor(args.workers) as ex:
        out = dict(ex.map(probe, names))
    json.dump(out, open(args.output_json, "w"), ensure_ascii=False, separators=(",", ":"))
    print("probed", len(out), "empty", sum(1 for v in out.values() if not v["n"]))


if __name__ == "__main__":
    main()

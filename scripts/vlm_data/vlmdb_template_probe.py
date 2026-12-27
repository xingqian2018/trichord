from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import lance

from build_vlmdb_status_report import TYPE_OF
from vlmdb_fragment_stats import CONV_TABLE, storage_options
from vlmdb_version_dups import fragment_ids

SKIP_TYPES = {"Interleave"}
THINK = re.compile(r"<think(ing)?>.*?</think(ing)?>", re.S | re.I)
FMT = re.compile(r"json|bbox|point_2d|\"point\"|0\s*-\s*1000|0 to 1000|\\boxed|option|letter|\(a\)|\na[.:)]|choices|yes or no|answer with"
                 r"|respond with|in the form|output (the|in|only|a)|format|mm:ss|timestamp|coordinates|\[x", re.I)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--midtrain_json", required=True)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--conv_table", default=CONV_TABLE)
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--rows_per_fragment", type=int, default=12)
    parser.add_argument("--pool_rows_per_fragment", type=int, default=100)
    parser.add_argument("--workers", type=int, default=64)
    parser.add_argument("--existing_json")
    return parser.parse_args()


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    return " ".join(x.get("text") or "" for x in content or [] if isinstance(x, dict) and x.get("type") == "text")


def first_turn(raw: str) -> tuple[str, str]:
    try:
        conv = json.loads(raw)
    except Exception:
        return "", ""
    conv = conv[0] if conv and isinstance(conv[0], list) else conv
    user = ""
    for m in conv if isinstance(conv, list) else []:
        if not isinstance(m, dict):
            continue
        if m.get("role") == "user" and not user:
            user = text_of(m.get("content"))
        elif m.get("role") == "assistant" and user:
            return user, THINK.sub("", text_of(m.get("content"))).strip()
    return user, ""


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"\d+(\.\d+)?", "#", text.lower())).strip()


def grams(text: str) -> set[str]:
    words = norm(text).split()
    return {" ".join(words[i:i + 4]) for i in range(len(words) - 3)}


def recurring(texts: list[str]) -> float:
    sets = [grams(t) for t in texts]
    cnt = Counter(g for s in sets for g in s)
    thr = max(3, 0.125 * len(texts))
    return sum(sum(1 for g in s if cnt[g] >= thr) / len(s) for s in sets if s) / len(texts)


def metrics(texts: list[str]) -> dict:
    n = len(texts)
    top = Counter(norm(t) for t in texts).most_common(1)[0][1]
    return {"distinct": round(len({norm(t) for t in texts}) / n, 3), "top": round(top / n, 3), "rec": round(recurring(texts), 3),
            "fmt": round(sum(1 for t in texts if FMT.search(t)) / n, 3), "len": round(sum(len(t) for t in texts) / n)}


def pool(texts: list[str]) -> dict:
    cnt = Counter(norm(t) for t in texts)
    return {"n": len(texts), "kinds": len(cnt), "dup": round(sum(c for c in cnt.values() if c > 1) / len(texts), 3),
            "top": [[t[:200], c] for t, c in cnt.most_common(3) if c > 1]}


def main() -> None:
    args = parse_arguments()
    stats = json.load(open(args.stats_json))
    meta = {r["dataset_name"]: r for r in stats["datasets_meta"]}
    stages = json.load(open(args.midtrain_json))["stages"]
    atomic = {s[6] for st in stages if st["id"] == "sc" for s in st["streams"] if s[1] == "Atomic" and s[6]}
    names = sorted(n for n in stats["dataset_to_fragments"]
                   if n in atomic or TYPE_OF.get((meta.get(n) or {}).get("conv_type"), "其他") not in SKIP_TYPES)
    old = json.load(open(args.existing_json))["probe"] if args.existing_json else {}
    names = [n for n in names if n not in old]
    print("to probe", len(names), "existing", len(old))
    conv = lance.dataset(args.conv_table, storage_options=storage_options(args.aws_profile))

    def read(name: str, fid: int, n: int) -> list[str]:
        for attempt in range(4):
            try:
                return conv.get_fragment(fid).to_table(columns=["conv_text"], filter=f"dataset_name = '{name}'", limit=n).column("conv_text").to_pylist()
            except Exception:
                time.sleep(2 + 3 * attempt)
        return []

    def probe(name: str) -> tuple[str, dict | None]:
        fids = fragment_ids(stats["dataset_to_fragments"][name]["fragment_ids"])
        k, m = args.rows_per_fragment, args.pool_rows_per_fragment
        head = [first_turn(t) for t in read(name, fids[0], m)]
        tail = [first_turn(t) for t in read(name, fids[-1], m)] if len(fids) > 1 else []
        pairs = head[:k] + tail[:k] if tail else head[:2 * k]
        users = [u for u, _ in pairs if u]
        answers = [a for _, a in pairs if a]
        if not users:
            return name, None
        return name, {"n": len(users), "u": metrics(users), "a": metrics(answers) if answers else None,
                      "pool": pool([u for u, _ in head + tail if u]), "ux": [u[:300] for u in users[:2]], "ax": [a[:500] for a in answers[:2]]}

    with ThreadPoolExecutor(args.workers) as ex:
        out = old | dict(ex.map(probe, names))
    json.dump({"atomic": sorted(atomic), "probe": out}, open(args.output_json, "w"), ensure_ascii=False, separators=(",", ":"))
    print("probed", len(out), "empty", sum(1 for v in out.values() if v is None))


if __name__ == "__main__":
    main()

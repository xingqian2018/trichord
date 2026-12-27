from __future__ import annotations

import argparse
import json
import math
import os
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("AWS_RESPONSE_CHECKSUM_VALIDATION", "when_required")
os.environ.setdefault("AWS_REQUEST_CHECKSUM_CALCULATION", "when_required")

import lance
from tokenizers import Tokenizer

from vlmdb_fragment_stats import CONV_TABLE, storage_options
from vlmdb_version_dups import fragment_ids

FACTOR = 32
PLACEHOLDERS = {"image": "<|vision_start|><|image_pad|><|vision_end|>", "video": "<|vision_start|><|video_pad|><|vision_end|>",
                "audio": "<audio_start><audio_pad><audio_end>"}
PAD_NAMES = {"image": "<|image_pad|>", "video": "<|video_pad|>", "audio": "<audio_pad>"}
PARTS = ("text", "image", "video", "video_ts", "audio")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--selection_json", required=True)
    parser.add_argument("--audio_json", required=True)
    parser.add_argument("--tokenizer_dir", required=True)
    parser.add_argument("--output_json", required=True)
    parser.add_argument("--conv_table", default=CONV_TABLE)
    parser.add_argument("--aws_profile", default="gcs")
    parser.add_argument("--fragments", type=int, default=4)
    parser.add_argument("--rows_per_fragment", type=int, default=24)
    parser.add_argument("--workers", type=int, default=48)
    parser.add_argument("--budget_image_tokens", type=int, default=8192)
    parser.add_argument("--budget_video_tokens", type=int, default=8192)
    parser.add_argument("--budget_min_video_tokens", type=int, default=16)
    parser.add_argument("--image_min_pixels", type=int, default=1024)
    parser.add_argument("--peritem_image_max_pixels", type=int, default=12845056)
    parser.add_argument("--peritem_video_max_pixels", type=int, default=128450560)
    parser.add_argument("--fps", type=float, default=4.0)
    parser.add_argument("--audio_tokens_per_sec", type=float, default=12.5)
    parser.add_argument("--max_tokens", type=int, default=16000)
    parser.add_argument("--limit", type=int, default=0)
    return parser.parse_args()


def smart_resize(height: int, width: int, min_pixels: int, max_pixels: int) -> tuple[int, int]:
    h_bar = max(FACTOR, round(height / FACTOR) * FACTOR)
    w_bar = max(FACTOR, round(width / FACTOR) * FACTOR)
    if h_bar * w_bar > max_pixels:
        beta = math.sqrt(height * width / max_pixels)
        h_bar = max(FACTOR, math.floor(height / beta / FACTOR) * FACTOR)
        w_bar = max(FACTOR, math.floor(width / beta / FACTOR) * FACTOR)
    elif h_bar * w_bar < min_pixels:
        beta = math.sqrt(min_pixels / (height * width))
        h_bar = math.ceil(height * beta / FACTOR) * FACTOR
        w_bar = math.ceil(width * beta / FACTOR) * FACTOR
    return h_bar, w_bar


def grid_tokens(height: int, width: int, min_pixels: int, max_pixels: int) -> int:
    h_bar, w_bar = smart_resize(height, width, min_pixels, max_pixels)
    return h_bar * w_bar // (FACTOR * FACTOR)


def floor2(x: float) -> int:
    return int(math.floor(x / 2) * 2)


def frame_count(duration: float, fps: float, target_fps: float, min_frames: int, max_frames: int) -> int:
    total = max(2, int(round(duration * fps)))
    bounded = min(min(max(duration * target_fps, min_frames), floor2(max_frames)), total)
    return max(2, floor2(bounded))


def pair_times(duration: float, fps: float, nframes: int) -> list[float]:
    total = max(2, int(round(duration * fps)))
    idx = [round(i * (total - 1) / (nframes - 1)) for i in range(nframes)]
    ts = [i / fps for i in idx]
    return [(ts[i] + ts[i + 1]) / 2 for i in range(0, nframes - 1, 2)]


def text_of(items: list) -> str:
    return "".join(x.get("text") or "" for x in items if isinstance(x, dict) and "text" in x and x.get("type", "text") == "text")


def items_of(content) -> list:
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [x for x in content or [] if isinstance(x, dict)]


def kind_of(item: dict) -> str | None:
    t = item.get("type")
    if t == "image" or "image" in item or "image_url" in item:
        return "image"
    if t == "video" or "video" in item:
        return "video"
    if t == "audio" or "audio" in item or "audio_url" in item:
        return "audio"
    return None


def media_name(item: dict, kind: str) -> str:
    v = item.get(kind) or item.get(kind + "_url") or ""
    return v if isinstance(v, str) else ""


def render(messages: list) -> tuple[str, list[tuple[str, str]], str]:
    out, media, think = [], [], []
    for i, m in enumerate(messages):
        if not isinstance(m, dict):
            continue
        role = m.get("role") or "user"
        items = items_of(m.get("content"))
        marks = []
        for x in items:
            k = kind_of(x)
            if k:
                media.append((k, media_name(x, k)))
                marks.append(PLACEHOLDERS[k])
        if role == "system" and i == 0:
            out.append("<|im_start|>system\n" + text_of(items) + "<|im_end|>\n")
        elif role == "assistant":
            content = text_of(items).strip("\n")
            embedded = ""
            if content.startswith("<think>") and "</think>" in content:
                head, content = content.split("</think>", 1)
                embedded = head[7:].strip("\n")
                content = content.lstrip("\n")
            reasoning = m.get("reasoning_content") or ""
            if not isinstance(reasoning, str):
                reasoning = "".join(p if isinstance(p, str) else (p.get("text") or "") for p in reasoning if isinstance(p, (str, dict)))
            reasoning = reasoning.strip("\n")
            if not reasoning.strip():
                reasoning = embedded
            if reasoning:
                think.append(reasoning)
            out.append("<|im_start|>assistant\n<think>\n" + reasoning + "\n</think>\n\n" + "".join(marks) + content + "<|im_end|>\n")
        elif role == "tool":
            body = "".join(PLACEHOLDERS[kind_of(x)] if kind_of(x) else (x.get("text") or "") for x in items)
            out.append("<|im_start|>user\n<tool_response>\n" + body + "\n</tool_response><|im_end|>\n")
        else:
            body = "".join(PLACEHOLDERS[kind_of(x)] if kind_of(x) else (x.get("text") or "") for x in items)
            out.append("<|im_start|>" + role + "\n" + body + "<|im_end|>\n")
    return "".join(out), media, "\n".join(think)


class Counter2:
    def __init__(self, tokenizer: Tokenizer, args: argparse.Namespace):
        self.tok = tokenizer
        self.args = args
        self.ids = {k: tokenizer.token_to_id(v) for k, v in PAD_NAMES.items()}
        self.ts_cache: dict[str, int] = {}

    def ts_tokens(self, t: float) -> int:
        s = f"<{t:.1f} seconds>"
        if s not in self.ts_cache:
            self.ts_cache[s] = len(self.tok.encode(s, add_special_tokens=False).ids)
        return self.ts_cache[s]

    def video_budget(self, vids: list[dict]) -> list[tuple[int, int, int]]:
        a = self.args
        total = sum(v["dur"] for v in vids)
        out = []
        for v in vids:
            if len(vids) == 1:
                budget = a.budget_video_tokens
            elif total:
                budget = max(a.budget_min_video_tokens, round(a.budget_video_tokens * v["dur"] / total))
            else:
                budget = max(a.budget_min_video_tokens, a.budget_video_tokens // len(vids))
            max_pixels = budget * FACTOR * FACTOR * 2
            min_pixels = a.budget_min_video_tokens * FACTOR * FACTOR * 2
            max_frames = max(max_pixels // (a.image_min_pixels) // 2, 2)
            n = frame_count(v["dur"], v["fps"], a.fps, 4, max_frames)
            per_frame = max_pixels // n
            floor = min_pixels if per_frame >= min_pixels else FACTOR * FACTOR
            out.append((n, grid_tokens(v["h"], v["w"], floor, per_frame), self.ts_sum(v, n)))
        return out

    def video_peritem(self, vids: list[dict]) -> list[tuple[int, int, int]]:
        a = self.args
        out = []
        for v in vids:
            n = frame_count(v["dur"], v["fps"], a.fps, 2, 10 ** 9)
            per_frame = a.peritem_video_max_pixels // n
            out.append((n, grid_tokens(v["h"], v["w"], min(FACTOR * FACTOR, per_frame), per_frame), self.ts_sum(v, n)))
        return out

    def ts_sum(self, v: dict, n: int) -> int:
        return sum(self.ts_tokens(t) for t in pair_times(v["dur"], v["fps"], n))

    def row(self, raw_conv: str | None, raw_media: str | None, audio_share: float) -> dict | None:
        try:
            convs = json.loads(raw_conv or "")
        except Exception:
            return None
        if convs and isinstance(convs, list) and convs and all(isinstance(c, dict) for c in convs):
            convs = [convs]
        try:
            files = json.loads(raw_media or "[]") or []
        except Exception:
            files = []
        by_name = {}
        for f in files:
            if isinstance(f, dict) and f.get("relative_path"):
                by_name.setdefault(f["relative_path"].rsplit("/", 1)[-1], f)
        text_ids, media, think_tokens = [], [], 0
        for c in convs if isinstance(convs, list) else []:
            if not isinstance(c, list):
                continue
            s, m, think = render(c)
            text_ids.extend(self.tok.encode(s, add_special_tokens=False).ids)
            media.extend(m)
            if think:
                think_tokens += len(self.tok.encode(think, add_special_tokens=False).ids)
        if not text_ids:
            return None
        pads = Counter(i for i in text_ids if i in self.ids.values())
        text = len(text_ids) - sum(pads.values())
        imgs, vids, auds, missing = [], [], [], 0
        order = {"image": 0, "video": 0, "audio": 0}
        typed = defaultdict(list)
        for f in files:
            if isinstance(f, dict):
                mt = (f.get("mime_type") or "").split("/")[0]
                typed[mt].append(f)
        for k, name in media:
            f = by_name.get(name.rsplit("/", 1)[-1]) if name else None
            if f is None and order[k] < len(typed[k]):
                f = typed[k][order[k]]
            order[k] += 1
            w, h = (f or {}).get("width"), (f or {}).get("height")
            if k == "image":
                if w and h:
                    imgs.append((h, w))
                else:
                    missing += 1
            elif k == "video":
                dur, fps = (f or {}).get("duration_sec"), (f or {}).get("fps")
                if w and h and dur and fps:
                    vids.append({"h": h, "w": w, "dur": float(dur), "fps": float(fps)})
                else:
                    missing += 1
            else:
                dur = (f or {}).get("duration_sec")
                auds.append(float(dur) if dur else 0.0)
        a = self.args
        audio = sum(round(d * a.audio_tokens_per_sec) for d in auds)
        res = {"think": think_tokens, "missing": missing, "nimg": len(imgs), "nvid": len(vids)}
        n_img = max(1, len(imgs))
        img_a = sum(grid_tokens(h, w, a.image_min_pixels, a.budget_image_tokens * FACTOR * FACTOR // n_img) for h, w in imgs)
        img_b = sum(grid_tokens(h, w, a.image_min_pixels, a.peritem_image_max_pixels) for h, w in imgs)
        for key, img, vlist in (("A", img_a, self.video_budget(vids)), ("B", img_b, self.video_peritem(vids))):
            video = sum(n // 2 * g for n, g, _ in vlist)
            vts = sum(ts + 2 * (n // 2) - 2 for n, _, ts in vlist)
            res[key] = {"text": text, "image": img, "video": video, "video_ts": vts, "audio": audio}
            res[key + "_total"] = text + img + video + vts + audio
        res["soundtrack"] = audio_share * sum(round(v["dur"] * a.audio_tokens_per_sec) + 2 for v in vids)
        res["vsec"] = sum(v["dur"] for v in vids)
        return res


def main() -> None:
    args = parse_arguments()
    stats = json.load(open(args.stats_json))
    sel = json.load(open(args.selection_json))
    audio = json.load(open(args.audio_json))
    tok = Tokenizer.from_file(os.path.join(args.tokenizer_dir, "tokenizer.json"))
    counter = Counter2(tok, args)
    print({k: tok.token_to_id(v) for k, v in PAD_NAMES.items()},
          {s: tok.token_to_id(s) for s in ("<|vision_start|>", "<|vision_end|>", "<audio_start>", "<audio_end>", "<think>", "</think>", "<|im_start|>", "<|im_end|>")})
    conv = lance.dataset(args.conv_table, storage_options=storage_options(args.aws_profile))
    names = sorted(sel)
    if args.limit:
        names = names[:args.limit]

    def share(name: str) -> float:
        res = (audio.get(name) or {}).get("res") or {}
        tot = sum(res.values())
        return res.get("audio", 0) / tot if tot else 0.0

    def read(name: str, fid: int) -> list[dict]:
        for attempt in range(4):
            try:
                return conv.get_fragment(fid).to_table(columns=["conv_text", "media_files"], filter=f"dataset_name = '{name}'",
                                                       limit=args.rows_per_fragment).to_pylist()
            except Exception:
                time.sleep(2 + 3 * attempt)
        return []

    def probe(name: str) -> tuple[str, dict]:
        fids = fragment_ids(stats["dataset_to_fragments"][name]["fragment_ids"])
        k = min(args.fragments, len(fids))
        picks = sorted({fids[round(i * (len(fids) - 1) / max(1, k - 1))] for i in range(k)})
        rows = [r for fid in picks for r in read(name, fid)]
        sh = share(name)
        out = [x for x in (counter.row(r["conv_text"], r["media_files"], sh) for r in rows) if x]
        info = dict(sel[name])
        info["n"] = len(out)
        info["audio_share"] = round(sh, 3)
        if out:
            n = len(out)
            for key in ("A", "B"):
                info[key] = {p: sum(x[key][p] for x in out) / n for p in PARTS}
                info[key + "_over"] = sum(1 for x in out if x[key + "_total"] > args.max_tokens) / n
                info[key + "_max"] = max(x[key + "_total"] for x in out)
            for f in ("think", "missing", "nimg", "nvid", "soundtrack", "vsec"):
                info[f] = sum(x[f] for x in out) / n
        return name, info

    t0 = time.time()
    out = {}
    with ThreadPoolExecutor(args.workers) as ex:
        for i, (name, info) in enumerate(ex.map(probe, names)):
            out[name] = info
            if (i + 1) % 50 == 0:
                print(i + 1, "/", len(names), round(time.time() - t0), "s", flush=True)
    json.dump({"args": vars(args), "datasets": out}, open(args.output_json, "w"), ensure_ascii=False, separators=(",", ":"))
    print("done", len(out), "empty", sum(1 for v in out.values() if not v["n"]), round(time.time() - t0), "s")


if __name__ == "__main__":
    main()

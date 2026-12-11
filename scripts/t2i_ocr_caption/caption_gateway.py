# -----------------------------------------------------------------------------
# Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES.
# All rights reserved.
#
# This codebase constitutes NVIDIA proprietary technology and is strictly
# confidential. Any unauthorized reproduction, distribution, or disclosure
# of this code, in whole or in part, outside NVIDIA is strictly prohibited
# without prior written consent.
#
# For inquiries regarding the use of this code in other NVIDIA proprietary
# projects, please contact Cosmos Lab at cosmoslab@exchange.nvidia.com.
# -----------------------------------------------------------------------------
"""Caption images through the NVIDIA inference gateway with the SILA caption v2 prompts.

Usage:
    python scripts/t2i_ocr_caption/caption_gateway.py \
        --input /path/to/images_dir_or_list.jsonl \
        --output /path/to/captions.jsonl \
        --model gemini-3.1-pro@nvidiak \
        --prompt dense

--input is a directory (scanned recursively for images), a .txt with one image path/url per line,
or a .jsonl whose rows carry "image" (path/url) and optionally "id". Rows already present in
--output with a caption are skipped, so re-running resumes.

--input can also be a Lance table (path ending in .lance, local / s3:// / gs://); --id_column,
--image_column and --html_column pick its columns and --sample draws a random subset.

Prompts whose name contains "html_poster" (e.g. caption_sp_for_html_poster_v0) need "caption_html"
per row (the HTML the poster was rendered from); it is attached to the user message and all quoted
text is taken from it. The output field "column" records the prompt name, which is also the target
Lance column name.
"""

import argparse
import io
import json
import re
import sys
from pathlib import Path
from typing import Any, Optional

from loguru import logger
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils.gateway import GATEWAY_CONFIG, UnifiedGatewayVLM  # noqa: E402
from utils.image_io import read_url_bytes  # noqa: E402

PROMPT_DIR = Path(__file__).resolve().parent / "prompts"
PROMPT_DIRS = [PROMPT_DIR, Path(__file__).resolve().parents[1] / "t2i_caption" / "prompts"]
PROMPTS = {p.stem: p for d in PROMPT_DIRS for p in sorted(d.glob("*.md"))}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}
USER_TEXT = "Caption this image."
MAX_IMAGE_BYTES = 3_500_000

TAGGED_RESPONSE = re.compile(
    r"\A\s*<image_breakdown>(?P<breakdown>.*?)</image_breakdown>\s*<caption>(?P<caption>.*?)</caption>\s*\Z",
    flags=re.IGNORECASE | re.DOTALL,
)
THINK_BLOCK = re.compile(r"<think>.*?</think>", flags=re.IGNORECASE | re.DOTALL)
XML_TAG = re.compile(r"</?(?:caption|image_breakdown|think)\b[^>]*>", flags=re.IGNORECASE)
CAPTION_BLOCK = re.compile(r"<caption>(.*?)</caption>", flags=re.IGNORECASE | re.DOTALL)
HTML_USER_TEXT = "Caption this image.\n\nattached original HTML:\n```HTML\n{html}\n```"


def is_html_prompt(prompt_name: str) -> bool:
    return "html_poster" in prompt_name


def load_lance_items(args: argparse.Namespace, wanted_ids: Optional[set[str]] = None) -> list[dict[str, str]]:
    import random

    import lance

    storage_options = None
    if args.input.startswith(("s3://", "gs://")):
        cred = json.loads((Path(__file__).resolve().parents[2] / "credentials" / "gcs.secret").read_text())
        storage_options = {
            "aws_access_key_id": cred["aws_access_key_id"],
            "aws_secret_access_key": cred["aws_secret_access_key"],
            "aws_endpoint": cred["endpoint_url"],
            "aws_region": cred["region_name"],
        }
    uri = "s3://" + args.input[len("gs://"):] if args.input.startswith("gs://") else args.input
    dataset = lance.dataset(uri, storage_options=storage_options)
    columns = [args.id_column, args.image_column] + ([args.html_column] if args.html_column else [])
    if wanted_ids is not None:
        quoted = ", ".join("'" + i.replace("'", "''") + "'" for i in sorted(wanted_ids))
        rows = dataset.to_table(columns=columns, filter=f"{args.id_column} IN ({quoted})").to_pylist()
    else:
        num_rows = dataset.count_rows()
        indices = list(range(num_rows))
        if 0 < args.sample < num_rows:
            indices = sorted(random.Random(args.seed).sample(indices, args.sample))
        rows = dataset.take(indices, columns=columns).to_pylist()
    items = []
    for row in rows:
        item = {"id": str(row[args.id_column]), "image": row[args.image_column]}
        if args.html_column and row.get(args.html_column):
            item["caption_html"] = row[args.html_column]
        items.append(item)
    return items


def load_items(input_path: str) -> list[dict[str, str]]:
    path = Path(input_path)
    if path.is_dir():
        files = sorted(p for p in path.rglob("*") if p.suffix.lower() in IMAGE_SUFFIXES)
        return [{"id": str(p.relative_to(path)), "image": str(p)} for p in files]
    items = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if path.suffix == ".jsonl":
                row = json.loads(line)
                item = {"id": str(row.get("id", row["image"])), "image": row["image"]}
                if row.get("caption_html"):
                    item["caption_html"] = row["caption_html"]
                items.append(item)
            else:
                items.append({"id": line, "image": line})
    ids = [item["id"] for item in items]
    if len(set(ids)) != len(ids):
        raise ValueError(f"duplicate ids in {input_path}")
    return items


def load_done_ids(output_path: Path) -> set[str]:
    if not output_path.exists():
        return set()
    done = set()
    with open(output_path) as f:
        for line in f:
            line = line.strip()
            if line:
                row = json.loads(line)
                if row.get("caption"):
                    done.add(row["id"])
    return done


def prepare_image(image_bytes: bytes, max_long_side: int) -> bytes:
    image = Image.open(io.BytesIO(image_bytes))
    image.load()
    fits = max_long_side <= 0 or max(image.size) <= max_long_side
    if fits and len(image_bytes) <= MAX_IMAGE_BYTES:
        return image_bytes
    try:
        image = ImageOps.exif_transpose(image)
    except Exception:
        pass
    scale = 1.0 if fits else max_long_side / max(image.size)
    resized = image.convert("RGB").resize(
        (max(1, round(image.width * scale)), max(1, round(image.height * scale))),
        Image.Resampling.LANCZOS,
    )
    for quality in (95, 90, 85, 75, 65):
        buf = io.BytesIO()
        resized.save(buf, format="JPEG", quality=quality)
        if buf.tell() <= MAX_IMAGE_BYTES:
            break
    return buf.getvalue()


def parse_response(content: Optional[str], prompt_name: str) -> tuple[Optional[str], Optional[str]]:
    if not content:
        return None, None
    text = THINK_BLOCK.sub("", content).strip()
    if prompt_name == "dense":
        match = TAGGED_RESPONSE.match(text)
        if match is None:
            return None, None
        breakdown, caption = match.group("breakdown").strip(), match.group("caption").strip()
    elif prompt_name.startswith(("k19", "caption_")) or is_html_prompt(prompt_name):
        matches = CAPTION_BLOCK.findall(text)
        breakdown, caption = None, matches[-1].strip() if matches else text
    else:
        breakdown, caption = None, text
    caption = " ".join(caption.split())
    if not caption or XML_TAG.search(caption):
        return None, None
    return caption, breakdown


def build_request(gateway: UnifiedGatewayVLM, item: dict[str, str], args: argparse.Namespace, system_prompt: str) -> tuple[Optional[dict[str, Any]], Optional[str]]:
    if is_html_prompt(args.prompt) and not item.get("caption_html"):
        return None, "missing caption_html"
    try:
        image_bytes = prepare_image(read_url_bytes(item["image"]), args.max_long_side)
    except Exception as exc:
        return None, f"image load failed: {type(exc).__name__}: {exc}"
    request = gateway.build_request(
        model_name=args.model,
        system_prompt=system_prompt,
        content_prompt=HTML_USER_TEXT.format(html=item["caption_html"]) if is_html_prompt(args.prompt) else USER_TEXT,
        image_bytes=image_bytes,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
    )
    if args.reasoning_effort:
        request["reasoning_effort"] = args.reasoning_effort
    return request, None


async def call_gateway(gateway: UnifiedGatewayVLM, request: dict[str, Any], args: argparse.Namespace) -> tuple[Optional[dict[str, Any]], Optional[str]]:
    import asyncio

    client, resolved = gateway.resolve_client(request)
    last_error = None
    for attempt in range(args.num_max_retry):
        try:
            return await asyncio.wait_for(gateway.query_core(client, resolved), timeout=args.timeout), None
        except asyncio.TimeoutError:
            last_error = f"timeout after {args.timeout}s"
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
        if attempt + 1 < args.num_max_retry:
            await asyncio.sleep(min(30, 2 ** attempt))
    return None, last_error


async def caption_one(gateway: UnifiedGatewayVLM, item: dict[str, str], args: argparse.Namespace, system_prompt: str, io_pool: Any, call_slots: Any) -> dict[str, Any]:
    import asyncio

    base = {k: v for k, v in item.items() if k != "caption_html"}
    request, load_error = await asyncio.get_running_loop().run_in_executor(io_pool, build_request, gateway, item, args, system_prompt)
    if request is None:
        return {**base, "caption": None, "breakdown": None, "finish_reason": None, "error": load_error, "column": args.prompt}
    caption, breakdown, finish_reason, error = None, None, None, None
    for attempt in range(args.parse_attempts):
        async with call_slots:
            response, call_error = await call_gateway(gateway, request, args)
        finish_reason = response.get("finish_reason") if response else None
        caption, breakdown = parse_response(response.get("content") if response else None, args.prompt)
        if caption is not None:
            error = None
            break
        error = call_error or f"unparseable response (finish_reason={finish_reason})"
        if response is None:
            break
    return {**base, "caption": caption, "breakdown": breakdown, "finish_reason": finish_reason, "error": error, "column": args.prompt}


async def caption_stream(gateway: UnifiedGatewayVLM, todo: list[dict[str, str]], args: argparse.Namespace, system_prompt: str, output_path: Path) -> tuple[int, bool]:
    import asyncio
    import time
    from collections import deque
    from concurrent.futures import ThreadPoolExecutor

    call_slots = asyncio.Semaphore(args.num_concurrency)
    in_flight = asyncio.Semaphore(args.num_concurrency * 2)
    buffer: list[dict[str, Any]] = []
    counts = {"done": 0, "ok": 0}
    recent: deque = deque(maxlen=args.error_window)
    state = {"abort": False}
    started = time.time()

    def flush() -> None:
        if not buffer:
            return
        with open(output_path, "a") as f:
            for row in buffer:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        buffer.clear()

    async def run(item: dict[str, str]) -> None:
        try:
            row = await caption_one(gateway, item, args, system_prompt, io_pool, call_slots)
        except Exception as exc:
            row = {**{k: v for k, v in item.items() if k != "caption_html"}, "caption": None, "breakdown": None, "finish_reason": None, "error": f"{type(exc).__name__}: {exc}", "column": args.prompt}
        finally:
            in_flight.release()
        buffer.append(row)
        counts["done"] += 1
        counts["ok"] += row["caption"] is not None
        recent.append(row["caption"] is None)
        if not state["abort"] and len(recent) == args.error_window and sum(recent) / len(recent) > args.max_error_rate:
            state["abort"] = True
            logger.error(f"error rate {sum(recent) / len(recent):.2%} over the last {len(recent)} rows exceeds {args.max_error_rate:.0%}, stopping")
        if len(buffer) >= args.chunk_size:
            flush()
        if counts["done"] % args.log_every == 0:
            rate = counts["done"] / max(1e-6, time.time() - started)
            eta_h = (len(todo) - counts["done"]) / max(1e-6, rate) / 3600
            logger.info(f"{counts['done']}/{len(todo)} processed, {counts['ok']} captioned, {rate:.2f}/s, eta {eta_h:.1f}h")

    with ThreadPoolExecutor(max_workers=args.num_io_workers) as io_pool:
        tasks = set()
        for item in todo:
            await in_flight.acquire()
            if state["abort"]:
                in_flight.release()
                break
            task = asyncio.ensure_future(run(item))
            tasks.add(task)
            task.add_done_callback(tasks.discard)
        while tasks:
            await asyncio.gather(*list(tasks))
    flush()
    return counts["ok"], state["abort"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--model", default="gemini-3.1-pro@nvidiak")
    parser.add_argument("--prompt", choices=sorted(PROMPTS), default="dense")
    parser.add_argument("--max_long_side", type=int, default=2048)
    parser.add_argument("--max_tokens", type=int, default=32768)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--reasoning_effort", choices=["low", "medium", "high", "max"], default=None)
    parser.add_argument("--num_concurrency", type=int, default=64)
    parser.add_argument("--num_max_retry", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--parse_attempts", type=int, default=2)
    parser.add_argument("--chunk_size", type=int, default=256)
    parser.add_argument("--log_every", type=int, default=1024)
    parser.add_argument("--max_error_rate", type=float, default=0.3)
    parser.add_argument("--error_window", type=int, default=1024)
    parser.add_argument("--num_io_workers", type=int, default=32)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max_todo", type=int, default=0)
    parser.add_argument("--sample", type=int, default=0)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--id_column", default="uuid")
    parser.add_argument("--image_column", default="image_s3_range")
    parser.add_argument("--html_column", default="caption_original_html")
    args = parser.parse_args()

    items = load_lance_items(args) if args.input.rstrip("/").endswith(".lance") else load_items(args.input)
    if args.limit > 0:
        items = items[: args.limit]
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    done = load_done_ids(output_path)
    todo = [item for item in items if item["id"] not in done]
    logger.info(f"{len(items)} images, {len(done)} already captioned, {len(todo)} to caption with {args.model} / {args.prompt}")
    if not todo:
        return
    more_left = 0 < args.max_todo < len(todo)
    if more_left:
        todo = todo[: args.max_todo]

    system_prompt = PROMPTS[args.prompt].read_text(encoding="utf-8").strip()
    gateway = UnifiedGatewayVLM(GATEWAY_CONFIG, num_concurrency=args.num_concurrency, num_max_retry=args.num_max_retry, timeout=args.timeout)
    import asyncio

    try:
        num_ok, aborted = asyncio.run(caption_stream(gateway, todo, args, system_prompt, output_path))
    finally:
        gateway.close()
    if aborted:
        logger.error(f"aborted: {num_ok}/{len(todo)} captioned -> {output_path}")
        sys.exit(3)
    logger.info(f"done: {num_ok}/{len(todo)} captioned -> {output_path}")
    if more_left:
        sys.exit(10)


if __name__ == "__main__":
    main()

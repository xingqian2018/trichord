r"""
t2i nano-banana-2.1: taxonomy/t2i_arena_v0.yaml -> Opus-5.5 writes cosmos4 dense-caption prompts -> gemini-nano-banana-2.1 at 2K.
Same sampling as run_t2i_generation.py (a topic drawn by taxonomy weight), but no agent loop: one LLM call writes
--group_size distinct prompts for the sampled topic (prompt/t2i_generation_dense_cosmos4_v0.md), each with an aspect ratio
drawn uniformly from the 7 buckets of utils/aspect_ratio, then each prompt is rendered once (Gemini aspect_ratio +
image_size 2K, sizes as utils/aspect_ratio SIZE_2K). Each image is one run dir named like run_t2i_generation.py:

    <output>/<YYYYmmdd_HHMMSS>_<8 hex>/setting.json
    <output>/<YYYYmmdd_HHMMSS>_<8 hex>/derived/image.webp
    <output>/<YYYYmmdd_HHMMSS>_<8 hex>/derived/meta.json = {taxonomy, prompt, aspect_ratio, orientation, width, height,
                                                           prompt_model, prompt_version, image_model, image_size}

Every process keeps --num_concurrency topics in flight and stops after --max_samples_per_process images
(0 or less loops until stopped); a rerun samples afresh and adds to the same output.

Run CMD (same as: env HOST_JOB=<jobid> bash script/run_t2i_generation_nb2p1_v0.sh on gb300b, srun --overlap into a
running job, 1 node x 4 processes x 25000 images = 100k):

python3 script/run_t2i_generation_nb2p1_v0.py \
    --output s3://nv-00-10206-vfm/debug/xingqianx/t2i_data/t2i_nb2p1_dense_v0 \
    --prompt_model opus-5.5@nvidia --image_model nano-banana-2.1@nvidia \
    --num_concurrency 32 --max_samples_per_process 25000
"""

import argparse
import asyncio
import io
import json
import os
import random
import re
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Awaitable, Callable, Optional
from urllib.parse import urlparse

from loguru import logger
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from taxonomy.helper import Taxonomy  # noqa: E402
from utils.aspect_ratio import ASPECT_RATIOS, SIZE_2K, ratio_value  # noqa: E402
from utils.gateway import GATEWAY_CONFIG, UnifiedGatewayImageGenerator, UnifiedGatewayLLM, resolve_model_string  # noqa: E402
from utils.image_io import S3_CREDENTIAL_FILE, encode_image  # noqa: E402

RANK = int(os.environ.get("SLURM_PROCID", 0))
WORLD_SIZE = int(os.environ.get("SLURM_NTASKS", 1))
PIPELINE = "model_playground/script/run_t2i_generation_nb2p1_v0.py"
PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompt"
DEFAULT_PROMPT = "t2i_generation_dense_cosmos4_v0"
CAPTION_BLOCK = re.compile(r'<caption\s+id\s*=\s*"?(\d+)"?\s*>(.*?)</caption>', flags=re.IGNORECASE | re.DOTALL)
THINK_BLOCK = re.compile(r"<think>.*?</think>", flags=re.IGNORECASE | re.DOTALL)
XML_TAG = re.compile(r"</?[a-z_]+\b[^>]*>", flags=re.IGNORECASE)


def new_run_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]


def orientation(aspect_ratio: str) -> str:
    value = ratio_value(aspect_ratio)
    if value > 1.05:
        return "wide"
    if value < 0.95:
        return "vertical"
    return "square"


def sampling_pool(taxonomy: Taxonomy, exclude: list[str]) -> tuple[list[str], list[float]]:
    weights = taxonomy.weights if taxonomy.weighted else [1.0] * len(taxonomy.topics)
    keep = [(t, w) for t, w in zip(taxonomy.topics, weights) if t.split(taxonomy.sep)[0] not in exclude]
    if not keep:
        raise SystemExit(f"--exclude_taxonomy {exclude} removes every topic of {taxonomy.path.name}")
    return [t for t, _ in keep], [w for _, w in keep]


def no_retry(exc: Exception) -> bool:
    status = getattr(exc, "status_code", None)
    return status is not None and 400 <= status < 500 and status not in (408, 409, 429)


async def call_with_retry(call: Callable[[], Awaitable[Any]], timeout: float, num_max_retry: int) -> tuple[Optional[Any], Optional[str]]:
    last_error = None
    for attempt in range(num_max_retry):
        try:
            return await asyncio.wait_for(call(), timeout=timeout), None
        except asyncio.TimeoutError:
            last_error = f"timeout after {timeout}s"
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if no_retry(exc):
                break
        if attempt + 1 < num_max_retry:
            await asyncio.sleep(min(60, 2 ** (attempt + 2)))
    return None, last_error


class Store:
    def __init__(self, root: str):
        self.local = urlparse(root).scheme != "s3"
        self.client = None
        if not self.local:
            import boto3
            from botocore.config import Config

            cred = json.loads(S3_CREDENTIAL_FILE.read_text())
            self.client = boto3.client(
                "s3", endpoint_url=cred["endpoint_url"], region_name=cred["region_name"],
                aws_access_key_id=cred["aws_access_key_id"], aws_secret_access_key=cred["aws_secret_access_key"],
                config=Config(s3={"addressing_style": "path"}, request_checksum_calculation="when_required", max_pool_connections=64),
            )

    def put(self, url: str, data: bytes) -> None:
        if self.local:
            Path(url).parent.mkdir(parents=True, exist_ok=True)
            Path(url).write_bytes(data)
            return
        parsed = urlparse(url)
        self.client.put_object(Bucket=parsed.netloc, Key=parsed.path.lstrip("/"), Body=data)


def dumps(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, indent=4).encode("utf-8")


def user_message(topic: str, items: list[dict[str, Any]]) -> str:
    slots = "\n".join(f"{n}. aspect ratio {item['aspect_ratio']}, orientation \"{item['orientation']}\"" for n, item in enumerate(items, 1))
    noun = "caption" if len(items) == 1 else f"{len(items)} captions, one per slot, each a clearly different image"
    return f"Topic: {topic}\n\nSlots:\n{slots}\n\nWrite {noun}."


def parse_captions(content: Optional[str], items: list[dict[str, Any]]) -> dict[int, str]:
    if not content:
        return {}
    found = {}
    for number, body in CAPTION_BLOCK.findall(THINK_BLOCK.sub("", content)):
        index = int(number) - 1
        if not 0 <= index < len(items) or index in found:
            continue
        caption = " ".join(body.split())
        if XML_TAG.search(caption) or not caption.startswith(f"The image is a {items[index]['orientation']} "):
            continue
        found[index] = caption
    return found


async def write_prompts(llm: UnifiedGatewayLLM, topic: str, items: list[dict[str, Any]], args: argparse.Namespace, system_prompt: str) -> tuple[list[tuple[dict[str, Any], str]], Optional[str]]:
    pending = list(items)
    done: list[tuple[dict[str, Any], str]] = []
    error = None
    for _ in range(args.parse_attempts):
        if not pending:
            break
        request = llm.build_request(model_name=args.prompt_model, system_prompt=system_prompt, content_prompt=user_message(topic, pending),
                                    temperature=args.temperature, max_tokens=args.max_tokens)
        client, resolved = llm.resolve_client(request)
        response, error = await call_with_retry(lambda: llm.query_core(client, resolved), args.timeout, args.num_max_retry)
        if response is None:
            break
        found = parse_captions(response.get("content"), pending)
        done.extend((pending[i], caption) for i, caption in sorted(found.items()))
        pending = [item for i, item in enumerate(pending) if i not in found]
        error = None if not pending else f"{len(pending)} slot(s) missing or invalid (finish_reason={response.get('finish_reason')})"
    return done, error


async def render(gen: UnifiedGatewayImageGenerator, prompt: str, aspect_ratio: str, args: argparse.Namespace) -> tuple[Optional[bytes], Optional[str]]:
    request = {"model": resolve_model_string(args.image_model), "prompt": prompt, "n": 1,
               "extra_body": {"aspect_ratio": aspect_ratio, "image_size": args.image_size}}
    client, resolved = gen.resolve_client(request)
    result, error = await call_with_retry(lambda: gen.query_core(client, resolved), args.timeout, args.num_max_retry)
    if result and result.get("images"):
        return result["images"][0], None
    return None, error or "no image returned"


def save_sample(store: Store, args: argparse.Namespace, topic: str, item: dict[str, Any], prompt: str, data: bytes) -> str:
    with Image.open(io.BytesIO(data)) as image:
        width, height = image.size
    run_id = new_run_id()
    root = f"{args.output.rstrip('/')}/{run_id}"
    meta = {"taxonomy": topic, "prompt": prompt, "aspect_ratio": item["aspect_ratio"], "orientation": item["orientation"],
            "width": width, "height": height, "prompt_model": args.prompt_model, "prompt_version": args.prompt,
            "image_model": args.image_model, "image_size": args.image_size}
    setting = {"pipeline": PIPELINE, "taxonomy": args.taxonomy, "exclude_taxonomy": args.exclude_taxonomy, "group_size": args.group_size,
               "prompt_model": args.prompt_model, "prompt_version": args.prompt, "temperature": args.temperature,
               "image_model": args.image_model, "image_size": args.image_size, "aspect_ratio": item["aspect_ratio"],
               "bucket_size": list(SIZE_2K[item["aspect_ratio"]]), "image_format": "webp", "image_quality": args.image_quality, "webp_method": args.webp_method}
    store.put(f"{root}/derived/image.webp", encode_image(data, "webp", args.image_quality, args.webp_method))
    store.put(f"{root}/setting.json", dumps(setting))
    store.put(f"{root}/derived/meta.json", dumps(meta))
    return run_id


async def run_topic(topic: str, size: int, ctx: dict[str, Any], args: argparse.Namespace) -> int:
    loop = asyncio.get_running_loop()
    stats = ctx["stats"]
    ratios = [random.choice(ASPECT_RATIOS) for _ in range(size)]
    items = [{"aspect_ratio": r, "orientation": orientation(r)} for r in ratios]
    readable = " > ".join(topic.split(ctx["sep"]))
    done, error = await write_prompts(ctx["llm"], readable, items, args, ctx["system_prompt"])
    stats["prompt_failed"] += size - len(done)
    if len(done) < size:
        logger.warning(f"rank {RANK} {size - len(done)}/{size} prompts failed | {readable}: {error}")
    generated = 0
    for item, prompt in done:
        data, image_error = await render(ctx["gen"], prompt, item["aspect_ratio"], args)
        if data is None:
            stats["image_failed"] += 1
            logger.warning(f"rank {RANK} image failed {item['aspect_ratio']} | {readable}: {image_error}")
            continue
        try:
            await loop.run_in_executor(ctx["io_pool"], save_sample, ctx["store"], args, topic, item, prompt, data)
            stats["generated"] += 1
            generated += 1
        except Exception as exc:
            stats["image_failed"] += 1
            logger.warning(f"rank {RANK} save failed: {type(exc).__name__}: {exc}")
    return generated


async def run_all(topics: list[str], weights: list[float], sep: str, args: argparse.Namespace) -> dict[str, int]:
    ctx = {
        "sep": sep, "system_prompt": (PROMPT_DIR / f"{args.prompt}.md").read_text(encoding="utf-8").strip(),
        "llm": UnifiedGatewayLLM(GATEWAY_CONFIG), "gen": UnifiedGatewayImageGenerator(GATEWAY_CONFIG),
        "store": Store(args.output), "io_pool": ThreadPoolExecutor(max_workers=args.num_io_workers),
        "stats": {"topics": 0, "generated": 0, "prompt_failed": 0, "image_failed": 0},
    }
    stats = ctx["stats"]
    limit = args.max_samples_per_process if args.max_samples_per_process > 0 else None
    slots = asyncio.Semaphore(args.num_concurrency)
    state = {"in_flight": 0, "fail_streak": 0}
    started = time.time()

    async def one(topic: str, size: int) -> None:
        generated = 0
        try:
            generated = await run_topic(topic, size, ctx, args)
        except Exception as exc:
            logger.warning(f"rank {RANK} topic crashed: {type(exc).__name__}: {exc} | {topic}")
        finally:
            state["in_flight"] -= size
            state["fail_streak"] = 0 if generated else state["fail_streak"] + 1
            slots.release()
        stats["topics"] += 1
        if stats["topics"] % args.log_every == 0:
            rate = stats["generated"] / max(1e-6, time.time() - started) * 3600
            logger.bind(progress=True).info(f"rank {RANK}/{WORLD_SIZE} {stats} of {limit or 'inf'} | {rate:.0f} images/h")

    tasks = set()
    try:
        while True:
            await slots.acquire()
            if state["fail_streak"] >= args.max_fail_streak:
                slots.release()
                logger.error(f"rank {RANK} stopping: {state['fail_streak']} topics in a row produced no image (budget, gateway down?) {stats}")
                break
            remaining = None if limit is None else limit - stats["generated"] - state["in_flight"]
            if remaining is not None and remaining <= 0:
                slots.release()
                if not tasks:
                    break
                await asyncio.wait(list(tasks), return_when=asyncio.FIRST_COMPLETED)
                continue
            size = args.group_size if remaining is None else min(args.group_size, remaining)
            topic = random.choices(topics, weights=weights)[0]
            state["in_flight"] += size
            task = asyncio.ensure_future(one(topic, size))
            tasks.add(task)
            task.add_done_callback(tasks.discard)
    finally:
        if tasks:
            await asyncio.gather(*list(tasks), return_exceptions=True)
        ctx["io_pool"].shutdown()
        ctx["llm"].close()
        ctx["gen"].close()
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", required=True)
    parser.add_argument("--taxonomy", default="t2i_arena_v0")
    parser.add_argument("--exclude_taxonomy", nargs="*", default=[])
    parser.add_argument("--group_size", type=int, default=2, help="prompts (and images) per sampled topic, written in one LLM call")
    parser.add_argument("--prompt_model", default="opus-5.5@nvidia")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, choices=sorted(p.stem for p in PROMPT_DIR.glob("t2i_generation_dense_*.md")))
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--max_tokens", type=int, default=16384)
    parser.add_argument("--parse_attempts", type=int, default=2)
    parser.add_argument("--image_model", default="nano-banana-2.1@nvidia")
    parser.add_argument("--image_size", default="2K")
    parser.add_argument("--image_quality", type=int, default=85)
    parser.add_argument("--webp_method", type=int, default=5)
    parser.add_argument("--num_concurrency", type=int, default=32, help="topics in flight per process")
    parser.add_argument("--num_max_retry", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--num_io_workers", type=int, default=32)
    parser.add_argument("--log_every", type=int, default=20)
    parser.add_argument("--max_fail_streak", type=int, default=200, help="stop after this many topics in a row produce no image")
    parser.add_argument("--max_samples_per_process", type=int, default=0, help="images generated per process; 0 or less loops until stopped")
    args = parser.parse_args()

    if RANK != 0:
        logger.remove()
        logger.add(sys.stderr, filter=lambda record: record["extra"].get("progress", False) or record["level"].name in ("WARNING", "ERROR"))
    taxonomy = Taxonomy(args.taxonomy)
    topics, weights = sampling_pool(taxonomy, args.exclude_taxonomy)
    logger.bind(progress=True).info(f"rank {RANK}/{WORLD_SIZE}: {len(topics)}/{len(taxonomy)} topics of {taxonomy.path.name}, "
                                    f"{args.max_samples_per_process if args.max_samples_per_process > 0 else 'inf'} images -> {args.output}")
    stats = asyncio.run(run_all(topics, weights, taxonomy.sep, args))
    logger.bind(progress=True).info(f"rank {RANK}/{WORLD_SIZE} finished: {stats}")


if __name__ == "__main__":
    main()

r"""
DataComp-12B alt-text upsampling: each row of an input jsonl ({uuid, image_s3_range, alt_text, alt_text_language, ...},
exported from gs://nv-00-10206-vfm/lancedb/image/regular/datacomp_12b_fixed_alttext.lance) goes through
tool/upsample_alttext.py in two stages, both kimi at reasoning max. Stage 1 (prompt/alttext_relevance_v2.md) judges whether the alt text refers to the image; unrelated rows get
skip_flag=true, skip_reason=irrelevant and no recaption. There is no language filter. Related rows get a light conversion of the alt text into
English by stage 2 (prompt/alttext_recaption_v1.md) that keeps all its information, enriched with what the image shows. meta also keeps relevance_evidence.
Each sample is <output>/<uuid>/ with setting.json, tool/upsample_alttext/stage/{relevance,recaption}/ (chat + media) and
derived/meta.json = {uuid, alt_text, alt_text_language, skip_flag, skip_reason (none / irrelevant, or image_too_small set by the script), alt_text_recaption, model_name, ...}. A uuid whose
meta.json exists is skipped, so a relaunch resumes. Images with a short side below 64 are skipped
(skip_reason image_too_small); short sides 64-256 are upscaled to 256 and short sides above 720 are scaled down to 720, aspect kept. Rank r of n takes rows r, r + n, ...; each rank runs --num_threads samples at once.

Legal: Kimi output only. Use the result as a conditioning caption for generator training (no loss on the caption text).

Local pilot:
cd ~/Project/trichord/scripts/model_playground
python3 script/run_alttext_upsampling_v1.py --rows ~/tmp/datacomp12b_alttext/upsampling/pilot50.jsonl \
    --output s3://nv-00-10206-vfm/debug/xingqianx/t2i_data/alttext_upsampling_v1_pilot --num_threads 16
"""

import argparse
import io
import json
import os
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from loguru import logger  # noqa: E402
from PIL import Image  # noqa: E402

from tool.upsample_alttext import DEFAULT_MODEL_NAME, DEFAULT_REASONING_EFFORT, PROMPT_VERSION, upsample_alttext  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from utils.image_io import S3_CREDENTIAL_FILE, put, read_url_bytes  # noqa: E402

RANK = int(os.environ.get("SLURM_PROCID", 0))
WORLD_SIZE = int(os.environ.get("SLURM_NTASKS", 1))
PROGRESS_EVERY = 20
MAX_SHORT_SIDE = 720
UPSCALE_SHORT_SIDE = 256
MIN_IMAGE_SIDE = 64
KEPT_ROW_KEYS = ("alt_text_language", "alt_clip_b32_similarity_score", "alt_clip_l14_similarity_score", "width", "height", "image_s3_range")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rows", required=True, help="jsonl of {uuid, image_s3_range, alt_text, alt_text_language, ...}")
    parser.add_argument("--output", required=True)
    parser.add_argument("--model", default=DEFAULT_MODEL_NAME)
    parser.add_argument("--reasoning_effort", default=DEFAULT_REASONING_EFFORT)
    parser.add_argument("--num_threads", type=int, default=8)
    parser.add_argument("--max_samples_per_process", type=int, default=0, help="0 or less runs every row of this rank")
    return parser.parse_args()


def make_exists(output: str):
    if urlparse(output).scheme != "s3":
        return lambda url: Path(url).is_file()
    import boto3
    from botocore.config import Config

    cred = json.loads(S3_CREDENTIAL_FILE.read_text())
    client = boto3.client("s3", endpoint_url=cred["endpoint_url"], region_name=cred["region_name"],
                          aws_access_key_id=cred["aws_access_key_id"], aws_secret_access_key=cred["aws_secret_access_key"],
                          config=Config(s3={"addressing_style": "path"}))

    def exists(url: str) -> bool:
        parsed = urlparse(url)
        try:
            client.head_object(Bucket=parsed.netloc, Key=parsed.path.lstrip("/"))
            return True
        except client.exceptions.ClientError:
            return False

    return exists


def my_rows(path: str, limit: int):
    count = 0
    with open(path) as f:
        for index, line in enumerate(f):
            if index % WORLD_SIZE != RANK or not line.strip():
                continue
            if 0 < limit <= count:
                return
            count += 1
            yield json.loads(line)


def image_to_jpeg_bytes(url: str) -> bytes | None:
    image = Image.open(io.BytesIO(read_url_bytes(url)))
    image.seek(0)
    image = image.convert("RGB")
    if min(image.size) < MIN_IMAGE_SIDE:
        return None
    short_side = min(image.size)
    scale = MAX_SHORT_SIDE / short_side if short_side > MAX_SHORT_SIDE else max(1.0, UPSCALE_SHORT_SIDE / short_side)
    if scale != 1:
        image = image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))), Image.LANCZOS)
    buf = io.BytesIO()
    image.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def process(row: dict, root: str, args: argparse.Namespace) -> dict:
    import base64

    base = {"uuid": row["uuid"], "alt_text": row["alt_text"], **{k: row.get(k) for k in KEPT_ROW_KEYS},
            "model_name": args.model, "reasoning_effort": args.reasoning_effort, "prompt_version": PROMPT_VERSION}
    jpeg = image_to_jpeg_bytes(row["image_s3_range"])
    if jpeg is None:
        meta = {**base, "skip_flag": True, "skip_reason": "image_too_small", "alt_text_recaption": ""}
        put(json.dumps(meta, ensure_ascii=False, indent=4).encode("utf-8"), os.path.join(root, "derived", "meta.json"))
        return meta
    data_url = "data:image/jpeg;base64," + base64.b64encode(jpeg).decode("utf-8")
    tool = upsample_alttext(model_name=args.model, reasoning_effort=args.reasoning_effort)
    try:
        result_text = tool.run({"alt_text": row["alt_text"], "image_url": data_url}, tool_call_id="upsample")
        if tool.output is None:
            raise RuntimeError(result_text)
        tool.save_history(os.path.join(root, "tool", tool.function_name))
    finally:
        tool.close()
    meta = {**base, **tool.output}
    put(json.dumps(tool.setting(), ensure_ascii=False, indent=4).encode("utf-8"), os.path.join(root, "setting.json"))
    put(json.dumps(meta, ensure_ascii=False, indent=4).encode("utf-8"), os.path.join(root, "derived", "meta.json"))
    return meta


def main() -> None:
    args = parse_args()
    if RANK != 0:
        logger.remove()
        logger.add(sys.stderr, filter=lambda record: record["extra"].get("progress", False))
    exists = make_exists(args.output)
    counts = {"sample": 0, "recaptioned": 0, "irrelevant": 0, "image_too_small": 0, "failed": 0, "done_before": 0}
    lock = threading.Lock()

    def one(row: dict) -> None:
        root = os.path.join(args.output, row["uuid"])
        if exists(os.path.join(root, "derived", "meta.json")):
            with lock:
                counts["done_before"] += 1
            return
        started = time.time()
        try:
            meta = process(row, root, args)
            key = meta["skip_reason"] if meta["skip_flag"] else "recaptioned"
            logger.info(f"rank {RANK}/{WORLD_SIZE} {key} in {time.time() - started:.1f}s | {row['uuid']}")
        except Exception as e:
            key = "failed"
            logger.warning(f"rank {RANK}/{WORLD_SIZE} uuid {row['uuid']} failed: {type(e).__name__}: {e}\n{traceback.format_exc()}")
        with lock:
            counts[key] += 1
            counts["sample"] += 1
            if counts["sample"] % PROGRESS_EVERY == 0:
                logger.bind(progress=True).info(f"rank {RANK}/{WORLD_SIZE} progress {counts}")

    with ThreadPoolExecutor(max_workers=args.num_threads) as pool:
        list(pool.map(one, my_rows(args.rows, args.max_samples_per_process)))
    logger.bind(progress=True).info(f"rank {RANK}/{WORLD_SIZE} finished {counts}")


if __name__ == "__main__":
    main()

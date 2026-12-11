"""Download the train-time and full-gen QImageBench images behind experiment_arms_visual.html.

Train-time images come from every cosmos4 run's EveryNEvalQIB/<benchmark>/iter_*/ directory and are named
{pid}_0_cfg{X}[_noema].png. Full-gen images are the same prompt ids picked out of the 1500-prompt end-of-run and
offline generations under FULL_GEN_ROOT, whose arm, iteration, cfg and EMA mode are read from each folder's config.json.
Every image is stored at its original size as WebP (quality 85, method 5) under experiment_arms_visual/img/, already
downloaded files are skipped, and manifest.json is rewritten at the end. The last stdout line is a one-line summary.

    /usr/bin/python3 experiment_arms_visual_sync.py
"""

import io
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import boto3
from botocore.config import Config
from PIL import Image

CREDENTIAL_PATH = Path.home() / "Project/trichord/credentials/gcs.secret"
TRAIN_BUCKET = "nv-00-10206-checkpoint-experiments"
TRAIN_ROOT = "cosmos3_generator/cosmos4_470bm235b_t2ionly/"
EVAL_DIR = "EveryNEvalQIB"
FULL_GEN_BUCKET = "nv-00-10206-vfm"
FULL_GEN_ROOT = "debug/xingqianx/evaluation_results/qimagebench/c4dense_qk19_sq/"
FULL_GEN_WIDTH = 1024
ARM_PREFIX = "cosmos4_470bm235b_t2ionly_"
START_CHECKPOINTS = {
    "470bm235b_v1p7_midtrain/checkpoints/iter_000348032": "start_v1p7_348k",
    "470bm235b_v1p8_midtrain/checkpoints/iter_000382208": "start_v1p8_382k",
}
EXTERNAL_ROOT = "debug/xingqianx/evaluation_results/qimagebench/every_n_external/"
EXTERNAL_STARTS = {
    "start_gpt_oracle": f"{EXTERNAL_ROOT}gpt_oracle/{EVAL_DIR}/",
    "start_nogpt_oracle": f"{EXTERNAL_ROOT}nogpt_oracle/{EVAL_DIR}/",
}
OUT_DIR = Path(__file__).resolve().parent / "experiment_arms_visual"
IMAGE_DIR = OUT_DIR / "img"
WEBP_QUALITY = 85
WEBP_METHOD = 5
WORKERS = 32

TRAIN_KEY = re.compile(
    rf"^{TRAIN_ROOT}{ARM_PREFIX}(?P<arm>[^/]+)/{EVAL_DIR}/(?P<bench>[^/]+)/iter_(?P<iter>\d+)/"
    r"(?P<pid>(?:cosmos500|arena1000)_\d+)_0_cfg(?P<cfg>\d+(?:p\d+)?)(?P<noema>_noema)?\.png$"
)
EXTERNAL_KEY = re.compile(
    r"/iter_(?P<iter>\d+)/(?P<pid>(?:cosmos500|arena1000)_\d+)_0_cfg(?P<cfg>\d+(?:p\d+)?)(?P<noema>_noema)?\.png$"
)
FULL_GEN_IMAGE = re.compile(r"^(?P<pid>(?:cosmos500|arena1000)_\d+)_0\.png$")
CHECKPOINT_ARM = re.compile(rf"{ARM_PREFIX}(exp\d{{3}}_\d{{3}})/checkpoints/iter_(\d+)")


def client():
    with open(CREDENTIAL_PATH) as f:
        cred = json.load(f)
    return boto3.client(
        "s3",
        aws_access_key_id=cred["aws_access_key_id"],
        aws_secret_access_key=cred["aws_secret_access_key"],
        endpoint_url=cred["endpoint_url"],
        region_name=cred.get("region_name", ""),
        config=Config(s3={"addressing_style": "path"}, max_pool_connections=WORKERS * 2),
    )


S3 = client()


def list_objects(bucket: str, prefix: str, delimiter: str | None = None) -> tuple[list[dict], list[str]]:
    paginator = S3.get_paginator("list_objects_v2")
    kwargs = {"Bucket": bucket, "Prefix": prefix}
    if delimiter:
        kwargs["Delimiter"] = delimiter
    objects, prefixes = [], []
    for page in paginator.paginate(**kwargs):
        objects += page.get("Contents", [])
        prefixes += [item["Prefix"] for item in page.get("CommonPrefixes", [])]
    return objects, prefixes


def read_json(bucket: str, key: str) -> dict | None:
    try:
        return json.loads(S3.get_object(Bucket=bucket, Key=key)["Body"].read())
    except S3.exceptions.NoSuchKey:
        return None


def cfg_label(guidance: float) -> str:
    return f"{guidance:g}".replace(".", "p")


def local_name(item: dict) -> str:
    return f"{item['arm']}/{item['source']}_{item['iter']:06d}/{item['pid']}_cfg{item['cfg']}{'' if item['ema'] else '_noema'}.webp"


def train_time_items() -> tuple[list[dict], dict[str, set[int]], list[str]]:
    objects, _ = list_objects(TRAIN_BUCKET, TRAIN_ROOT)
    keys = {obj["Key"] for obj in objects}
    items, completed, config_keys = [], {}, []
    for key in sorted(keys):
        match = TRAIN_KEY.match(key)
        if not match:
            continue
        directory = key.rsplit("/", 1)[0]
        iteration = int(match["iter"])
        items.append({
            "arm": match["arm"],
            "iter": iteration,
            "cfg": match["cfg"],
            "ema": match["noema"] is None,
            "source": "train",
            "pid": match["pid"],
            "bucket": TRAIN_BUCKET,
            "key": key,
        })
        if f"{directory}/completed.txt" in keys:
            completed.setdefault(match["arm"], set()).add(iteration)
        if f"{directory}/config.json" in keys:
            config_keys.append(f"{directory}/config.json")
    return items, completed, config_keys


def full_gen_arm(config: dict) -> tuple[str, int] | None:
    checkpoint = str(config.get("checkpoint_path") or "")
    for marker, arm in START_CHECKPOINTS.items():
        if marker in checkpoint:
            return arm, 0
    match = CHECKPOINT_ARM.search(checkpoint)
    if match:
        return match[1], int(match[2])
    name = str(config.get("experiment_name", ""))
    if name.startswith(ARM_PREFIX) and "iteration" in config:
        return name.removeprefix(ARM_PREFIX), int(config["iteration"])
    return None


def folder_items(arm: str, iteration: int, folder: str, config: dict, prompt_ids: set[str]) -> list[dict]:
    return [
        {
            "arm": arm,
            "iter": iteration,
            "cfg": cfg_label(float(config["guidance"])),
            "ema": bool(config.get("use_ema", True)),
            "source": "full",
            "pid": pid,
            "bucket": FULL_GEN_BUCKET,
            "key": f"{folder}{pid}_0.png",
            "folder": folder.rstrip("/").rsplit("/", 1)[-1],
        }
        for pid in sorted(prompt_ids)
    ]


def full_gen_items(prompt_ids: set[str]) -> list[dict]:
    _, folders = list_objects(FULL_GEN_BUCKET, FULL_GEN_ROOT, "/")
    configs = list(ThreadPoolExecutor(WORKERS).map(lambda folder: (folder, read_json(FULL_GEN_BUCKET, f"{folder}config.json")), folders))
    items, seen = [], set()
    for folder, config in sorted(configs):
        if not config or config.get("width") != FULL_GEN_WIDTH:
            continue
        arm_iter = full_gen_arm(config)
        if arm_iter is None:
            continue
        arm, iteration = arm_iter
        variant = (arm, iteration, cfg_label(float(config["guidance"])), bool(config.get("use_ema", True)))
        if variant in seen:
            continue
        seen.add(variant)
        items += folder_items(arm, iteration, folder, config, prompt_ids)
    return items


def external_start_items() -> list[dict]:
    items = []
    for arm, prefix in EXTERNAL_STARTS.items():
        objects, _ = list_objects(FULL_GEN_BUCKET, prefix)
        for key in sorted(obj["Key"] for obj in objects):
            match = EXTERNAL_KEY.search(key)
            if match:
                items.append({
                    "arm": arm,
                    "iter": int(match["iter"]),
                    "cfg": match["cfg"],
                    "ema": match["noema"] is None,
                    "source": "train",
                    "pid": match["pid"],
                    "bucket": FULL_GEN_BUCKET,
                    "key": key,
                })
    return items


def fetch(item: dict) -> str:
    path = IMAGE_DIR / local_name(item)
    if path.exists():
        return "cached"
    try:
        body = S3.get_object(Bucket=item["bucket"], Key=item["key"])["Body"].read()
    except S3.exceptions.NoSuchKey:
        return "missing"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    Image.open(io.BytesIO(body)).convert("RGB").save(tmp, "WEBP", quality=WEBP_QUALITY, method=WEBP_METHOD)
    os.replace(tmp, path)
    return "downloaded"


def load_prompts(config_keys: list[str], prompt_ids: set[str]) -> dict[str, str]:
    for key in config_keys:
        config = read_json(TRAIN_BUCKET, key)
        if config and config.get("prompt_paths"):
            break
    else:
        return {}
    prompts = {}
    for uri in config["prompt_paths"]:
        bucket, _, key = uri.removeprefix("s3://").partition("/")
        for entry in read_json(bucket, key)["benchmark"]:
            if entry["id"] in prompt_ids:
                prompts[entry["id"]] = entry.get("prompt_upsampled") or entry["prompt"]
    return prompts


def sync() -> str:
    train_items, completed, config_keys = train_time_items()
    prompt_ids = {item["pid"] for item in train_items}
    items = train_items + external_start_items() + full_gen_items(prompt_ids)
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(fetch, items))
    kept = [item for item, result in zip(items, results) if result != "missing"]
    manifest = {
        "updated": datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M %Z"),
        "prompts": load_prompts(config_keys, prompt_ids),
        "completed": {arm: sorted(iterations) for arm, iterations in sorted(completed.items())},
        "images": [
            {
                "arm": item["arm"],
                "iter": item["iter"],
                "cfg": item["cfg"],
                "ema": item["ema"],
                "source": item["source"],
                "pid": item["pid"],
                "path": local_name(item),
                **({"folder": item["folder"]} if "folder" in item else {}),
            }
            for item in kept
        ],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = OUT_DIR / "manifest.json.tmp"
    tmp.write_text(json.dumps(manifest, ensure_ascii=False))
    os.replace(tmp, OUT_DIR / "manifest.json")
    counts = {status: results.count(status) for status in ("downloaded", "cached", "missing")}
    return (
        f"{counts['downloaded']} new images, {counts['cached']} cached, {counts['missing']} missing; "
        f"{len(kept)} images across {len({item['arm'] for item in kept})} arms; updated {manifest['updated']}"
    )


if __name__ == "__main__":
    print(sync())
    sys.stdout.flush()

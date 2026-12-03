from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import boto3
from botocore.config import Config

GCS_CREDENTIAL_PATH = os.path.expanduser("~/Project/trichord/credentials/gcs.secret")
LOCAL_IMAGE_ROOT = Path.home() / "cache" / "qimagebench_images"
BUCKET = "nv-00-10206-vfm"
BASELINE_PREFIX = "debug/xingqianx/evaluation_results/qimagebench_baseline/default"
RUNS = [
    "gpt_image_2p5_sunburst_quality_low",
    "nano_banana_2p1",
    "minimax_h3_image_pe",
    "qwen_image_2p1_pe",
    "ideogram4_nf4",
    "flux3_klein_base",
    "fibo2_dev",
    "ming_image_0p2_design_pe",
]
IMAGE_SUFFIXES = (".png", ".webp", ".jpg", ".jpeg")


def make_client():
    with open(GCS_CREDENTIAL_PATH) as f:
        cred = json.load(f)
    return boto3.client(
        "s3",
        aws_access_key_id=cred["aws_access_key_id"],
        aws_secret_access_key=cred["aws_secret_access_key"],
        endpoint_url=cred["endpoint_url"],
        region_name=cred.get("region_name", ""),
        config=Config(s3={"addressing_style": "path"}, max_pool_connections=32),
    )


def list_images(client, run: str) -> list[tuple[str, int]]:
    objects = []
    for page in client.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=f"{BASELINE_PREFIX}/{run}/", Delimiter="/"):
        objects += [(obj["Key"], obj["Size"]) for obj in page.get("Contents", []) if obj["Key"].lower().endswith(IMAGE_SUFFIXES)]
    return objects


def download(client, key: str, size: int) -> int:
    target = LOCAL_IMAGE_ROOT / BUCKET / key
    if target.exists() and target.stat().st_size == size:
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    client.download_file(BUCKET, key, str(partial))
    partial.rename(target)
    return size


def main() -> None:
    runs = sys.argv[1:] or RUNS
    client = make_client()
    for run in runs:
        objects = list_images(client, run)
        start = time.time()
        with ThreadPoolExecutor(32) as pool:
            fetched = sum(pool.map(lambda item: download(client, *item), objects))
        print(f"{run}: {len(objects)} images, downloaded {fetched / 1e9:.2f} GB in {time.time() - start:.0f}s", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()

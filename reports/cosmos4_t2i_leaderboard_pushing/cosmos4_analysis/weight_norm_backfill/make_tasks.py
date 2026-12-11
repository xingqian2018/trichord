"""Build the byte-range task list for dcp_weight_norm.py from a DCP checkpoint's model/.metadata (needs torch).

Usage:
    python make_tasks.py --checkpoint s3://bucket/.../checkpoints/iter_000001000 --out tasks.json
"""

import argparse
import io
import json
import pickle
from collections import defaultdict

import boto3
from botocore.config import Config

TARGET_TASK_BYTES = 256 << 20


def gcs_client():
    return boto3.Session(profile_name="gcs").client(
        "s3",
        endpoint_url="https://storage.googleapis.com",
        config=Config(
            s3={"addressing_style": "path"},
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )


def split_s3(path: str) -> tuple[str, str]:
    bucket, _, prefix = path.replace("s3://", "").rstrip("/").partition("/")
    return bucket, prefix


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    bucket, prefix = split_s3(args.checkpoint)
    body = gcs_client().get_object(Bucket=bucket, Key=f"{prefix}/model/.metadata")["Body"].read()
    metadata = pickle.load(io.BytesIO(body))
    by_file: dict[str, list[dict]] = defaultdict(list)
    for index, info in metadata.storage_data.items():
        if not index.fqn.startswith("net.") or index.fqn.endswith("expert_bias"):
            continue
        tensor_meta = metadata.state_dict_metadata[index.fqn]
        chunk = tensor_meta.chunks[index.index]
        by_file[info.relative_path].append(
            {
                "fqn": index.fqn.removeprefix("net."),
                "offsets": list(chunk.offsets),
                "sizes": list(chunk.sizes),
                "full": list(tensor_meta.size),
                "file": info.relative_path,
                "offset": info.offset,
                "length": info.length,
            }
        )
    tasks: list[dict] = []
    for path in sorted(by_file):
        current: list[dict] = []
        current_bytes = 0
        for item in sorted(by_file[path], key=lambda it: it["offset"]):
            if current and current_bytes + item["length"] > TARGET_TASK_BYTES:
                tasks.append({"task_id": len(tasks), "items": current})
                current, current_bytes = [], 0
            current.append(item)
            current_bytes += item["length"]
        if current:
            tasks.append({"task_id": len(tasks), "items": current})
    with open(args.out, "w") as f:
        json.dump({"model_dir": f"s3://{bucket}/{prefix}/model", "tasks": tasks}, f)
    total = sum(it["length"] for t in tasks for it in t["items"])
    print(f"{len(tasks)} tasks, {sum(len(t['items']) for t in tasks)} items, {total / 1e9:.1f} GB -> {args.out}")


if __name__ == "__main__":
    main()

"""Combine dcp_weight_norm.py partial npz files into a WeightNormCallback-format record and optionally upload it.

The record matches projects/cosmos3/cosmos3/callbacks/weight_norm_callback.py: per-layer head/expert/router norms,
gains, other_norm, plus ``hyperball`` from the checkpoint's optim state when any hyperball radius is saved.

Usage:
    python build_record.py --checkpoint s3://.../checkpoints/iter_000001000 --parts_dir parts --out iter_000001000.pt \
        [--upload]
"""

import argparse
import glob
import io
import os
import pickle
import re
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import boto3
import numpy as np
import torch
from botocore.config import Config

HEAD_DIM = 128
HYPERBALL_KEYS = (
    "hyperball_radius",
    "hyperball_radius_start",
    "hyperball_radius_target",
    "hyperball_radius_ramp_step",
)
HYPERBALL_FQN = re.compile(r"^state\.net\.(.+)\.(hyperball_radius(?:_start|_target|_ramp_step)?)$")


def gcs_client():
    return boto3.Session(profile_name="gcs").client(
        "s3",
        endpoint_url="https://storage.googleapis.com",
        config=Config(
            s3={"addressing_style": "path"},
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
            max_pool_connections=64,
        ),
    )


def split_s3(path: str) -> tuple[str, str]:
    bucket, _, prefix = path.replace("s3://", "").rstrip("/").partition("/")
    return bucket, prefix


def sum_parts(parts_dir: str) -> dict[str, np.ndarray]:
    files = sorted(glob.glob(os.path.join(parts_dir, "part_*.npz")))
    if not files:
        raise FileNotFoundError(f"no part_*.npz in {parts_dir}")
    total: dict[str, np.ndarray] = {}
    for path in files:
        with np.load(path) as part:
            for key in part.files:
                total[key] = total[key] + part[key] if key in total else part[key].astype(np.float64)
    return total


def head_norm(row_sumsq: np.ndarray) -> torch.Tensor:
    layers = row_sumsq.shape[0]
    return torch.from_numpy(np.sqrt(row_sumsq.reshape(layers, -1, HEAD_DIM).sum(axis=-1))).float()


def norms_record(total: dict[str, np.ndarray]) -> dict:
    layers = total["q_rows"].shape[0]
    expert = np.stack([total["expert_gate"], total["expert_up"], total["expert_down"]], axis=-1)
    if "shared_gate" in total:
        shared = np.sqrt(np.stack([total["shared_gate"], total["shared_up"], total["shared_down"]], axis=-1))
    else:
        shared = np.full((layers, 3), np.nan)
    return {
        "q_head_norm": head_norm(total["q_rows"]),
        "k_head_norm": head_norm(total["k_rows"]),
        "v_head_norm": head_norm(total["v_rows"]),
        "o_head_norm": head_norm(total["o_cols"]),
        "q_norm_weight": torch.from_numpy(total["q_norm_weight"]).float(),
        "k_norm_weight": torch.from_numpy(total["k_norm_weight"]).float(),
        "input_layernorm_weight": torch.from_numpy(total["input_layernorm_weight"]).float(),
        "post_attention_layernorm_weight": torch.from_numpy(total["post_attention_layernorm_weight"]).float(),
        "router_row_norm": torch.from_numpy(np.sqrt(total["router_rows"])).float(),
        "expert_norm": torch.from_numpy(np.sqrt(expert)).float(),
        "shared_expert_norm": torch.from_numpy(shared).float(),
        "other_norm": {
            key.removeprefix("other::"): torch.tensor(float(np.sqrt(value))).float()
            for key, value in sorted(total.items())
            if key.startswith("other::")
        },
    }


def byte_spans(items: list[tuple], max_gap: int) -> list[list[tuple]]:
    spans: list[list[tuple]] = []
    for item in sorted(items, key=lambda it: it[1].offset):
        if spans:
            last = spans[-1][-1][1]
            if item[1].offset - (last.offset + last.length) <= max_gap:
                spans[-1].append(item)
                continue
        spans.append([item])
    return spans


def fetch_span(client, bucket: str, key: str, span: list[tuple]) -> list[tuple]:
    lo = span[0][1].offset
    hi = max(info.offset + info.length for _, info in span)
    body = client.get_object(Bucket=bucket, Key=key, Range=f"bytes={lo}-{hi - 1}")["Body"].read()
    if len(body) != hi - lo:
        raise RuntimeError(f"short read {key} [{lo},{hi}): {len(body)}")
    return [
        (index, torch.load(io.BytesIO(body[info.offset - lo : info.offset - lo + info.length]), weights_only=True))
        for index, info in span
    ]


def hyperball_record(client, bucket: str, prefix: str) -> dict[str, dict[str, torch.Tensor]]:
    body = client.get_object(Bucket=bucket, Key=f"{prefix}/optim/.metadata")["Body"].read()
    metadata = pickle.load(io.BytesIO(body))
    by_file: dict[str, list[tuple]] = defaultdict(list)
    for index, info in metadata.storage_data.items():
        if HYPERBALL_FQN.match(index.fqn):
            by_file[info.relative_path].append((index, info))
    jobs = [(f"{prefix}/optim/{path}", span) for path, items in by_file.items() for span in byte_spans(items, 1 << 20)]
    out: dict[str, dict[str, torch.Tensor]] = {}
    with ThreadPoolExecutor(32) as pool:
        for pieces in pool.map(lambda job: fetch_span(client, bucket, job[0], job[1]), jobs):
            for index, piece in pieces:
                param, key = HYPERBALL_FQN.match(index.fqn).groups()
                tensor_meta = metadata.state_dict_metadata[index.fqn]
                full = out.setdefault(param, {}).setdefault(
                    key, torch.zeros(tuple(tensor_meta.size), dtype=torch.float32)
                )
                region = tuple(slice(o, o + s) for o, s in zip(index.offset, piece.shape))
                full[region] = piece.float()
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--parts_dir", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--upload", action="store_true")
    args = parser.parse_args()

    bucket, prefix = split_s3(args.checkpoint)
    iteration = int(re.search(r"iter_(\d+)", prefix).group(1))
    record = norms_record(sum_parts(args.parts_dir))
    record["iteration"] = iteration
    hyperball = hyperball_record(gcs_client(), bucket, prefix)
    if hyperball:
        record["hyperball"] = hyperball
    torch.save(record, args.out)
    print(f"iter {iteration}: {len(record['other_norm'])} other params, {len(hyperball)} hyperball params -> {args.out}")
    if args.upload:
        run_dir = prefix.split("/checkpoints/")[0]
        dest = f"gcs:{bucket}/{run_dir}/weight_norm/iter_{iteration:09d}.pt"
        subprocess.run(["/usr/bin/python3", os.path.expanduser("~/Project/bashrc/s3_omni.py"), "ul", args.out, dest], check=True)


if __name__ == "__main__":
    main()

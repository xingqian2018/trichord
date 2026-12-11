"""Build the training-time router-health page from the RouterHealthCallback records of running jobs.

Each job writes ``router_health/iter_{iteration:09d}.pt`` every 100 iterations (``expert_weight_frobenius_norm`` only
every 1000). Records from before the callback gained ``unbiased_topk_agreement`` / ``cold_expert`` (the old format) are
skipped and remembered as ``iter_*.old_format``. New records are downloaded with ~/Project/bashrc/s3_omni.py, reduced to the arrays the page shows and
cached as ``router_train_cache/<job>/iter_*.npz``; the raw .pt is deleted afterwards. The page is the same template
as the inference page with training iterations on the step axis.

Usage:
    python router_train_page.py                     # sync new records, then write the page
    python router_train_page.py --skip_sync         # rebuild from the cache only
"""

import argparse
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
import torch

from arm_settings import load_arm_settings
from router_vio_page import ROUTER_KEYS, build_run, dead_channel_counts, router_weight_stats, write_pages

HERE = Path(__file__).parent
CACHE = HERE / "router_train_cache"
OUTPUT = HERE / "router_health_train_time.html"
S3_OMNI = Path.home() / "Project/bashrc/s3_omni.py"
S3_PYTHON = "/usr/bin/python3"
PREFIXES = (
    "gcs:nv-00-10206-checkpoint/cosmos3_generator/cosmos4_470bm235b_t2ionly",
    "gcs:nv-00-10206-checkpoint-experiments/cosmos3_generator/cosmos4_470bm235b_t2ionly",
)
JOBS = (
    "cosmos4_470bm235b_t2ionly_exp000_000",
    "cosmos4_470bm235b_t2ionly_exp000_001",
    "cosmos4_470bm235b_t2ionly_exp000_002",
    *(f"cosmos4_470bm235b_t2ionly_exp001_{arm:03d}" for arm in range(7)),
    "cosmos4_470bm235b_t2ionly_exp002_000",
    "cosmos4_470bm235b_t2ionly_exp002_001",
    "cosmos4_470bm235b_t2ionly_exp002_002",
    "cosmos4_470bm235b_t2ionly_exp002_003",
    "cosmos4_470bm235b_t2ionly_exp002_004",
    "cosmos4_470bm235b_t2ionly_exp002_005",
    "cosmos4_470bm235b_t2ionly_exp002_006",
    "cosmos4_470bm235b_t2ionly_exp003_000",
    "cosmos4_470bm235b_t2ionly_exp003_001",
    "cosmos4_470bm235b_t2ionly_exp003_002",
    "cosmos4_470bm235b_t2ionly_exp000_003",
    "cosmos4_470bm235b_t2ionly_exp000_004",
    "cosmos4_470bm235b_t2ionly_exp000_005",
    "cosmos4_470bm235b_t2ionly_exp004_000",
    "cosmos4_470bm235b_t2ionly_exp004_001",
    "cosmos4_470bm235b_t2ionly_exp004_002",
)
DEFAULT_GROUP = "exp001"
RECORD = re.compile(r"^iter_(\d{9})\.pt$")
CURRENT_KEYS = ("tokens", "unbiased_topk_agreement", "sigmoid_grad_ratio", "cold_expert", "bias")
REFRESH_PORT = 9836
TRAIN_AXIS = {
    "zh": {
        "word": "iter",
        "cell": "iter",
        "unit": " 个记录点",
        "note": "iter = 训练迭代；每个记录点是到该 iter 为止最近 100 个训练 iter 的累计（训练网络 net，非 EMA）。",
    },
    "en": {
        "word": "iter",
        "cell": "iter",
        "unit": " records",
        "note": "iter = training iteration; each record accumulates the 100 training iterations up to it (training net, not EMA). ",
    },
}


def remote_records(job: str) -> dict[str, str]:
    sources: dict[str, str] = {}
    for prefix in PREFIXES:
        listing = subprocess.run(
            [S3_PYTHON, str(S3_OMNI), "ls", f"{prefix}/{job}/router_health/"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        for line in listing.splitlines():
            name = line.strip()
            if RECORD.match(name):
                sources.setdefault(name, prefix)
    return dict(sorted(sources.items()))


def reduce_record(path: Path) -> dict[str, np.ndarray] | None:
    record = torch.load(path, weights_only=True, map_location="cpu")
    if any(key not in record for key in CURRENT_KEYS):
        return None
    reduced = {
        "tokens": record["tokens"].numpy(),
        "unbiased_topk_agreement": record["unbiased_topk_agreement"].numpy(),
        "sigmoid_grad_ratio": record["sigmoid_grad_ratio"].numpy(),
        "cold_expert": record["cold_expert"].numpy(),
        "bias": record["bias"].numpy(),
    }
    norms = record.get("expert_weight_frobenius_norm")
    if norms is not None:
        num_layers, num_experts = reduced["tokens"].shape
        reduced["dead_channels"] = dead_channel_counts(norms.numpy(), num_layers, num_experts)
        reduced["channels"] = np.asarray(norms.shape[2])
    if all(key in record for key in ROUTER_KEYS):
        reduced.update({key: record[key].numpy() for key in ROUTER_KEYS})
    return reduced


def fetch(job: str, name: str, prefix: str) -> str:
    target = CACHE / job / name.replace(".pt", ".npz")
    with tempfile.TemporaryDirectory(dir=CACHE) as incoming:
        subprocess.run(
            [S3_PYTHON, str(S3_OMNI), "dl", f"{prefix}/{job}/router_health/{name}", f"{incoming}/"],
            check=True,
            capture_output=True,
            text=True,
        )
        reduced = reduce_record(Path(incoming) / name)
        if reduced is None:
            target.with_suffix(".old_format").touch()
            return f"{name} (old callback format, skipped)"
        staged = Path(incoming) / "reduced.npz"
        np.savez(staged, **reduced)
        shutil.move(staged, target)
    return name


def sync(jobs: tuple[str, ...], workers: int) -> int:
    pending = []
    for job in jobs:
        (CACHE / job).mkdir(parents=True, exist_ok=True)
        cached = {path.with_suffix(".pt").name for path in (CACHE / job).glob("iter_*") if path.suffix in (".npz", ".old_format")}
        pending += [(job, name, prefix) for name, prefix in remote_records(job).items() if name not in cached]
    with ThreadPoolExecutor(workers) as pool:
        for (job, _, _), name in zip(pending, pool.map(lambda item: fetch(*item), pending)):
            print(f"cached {job}/{name}", flush=True)
    return len(pending)


def load_job(job: str) -> tuple[dict, list[int]]:
    files = sorted((CACHE / job).glob("iter_*.npz"))
    if not files:
        raise FileNotFoundError(f"no cached records for {job} in {CACHE / job}")
    steps, records = [], []
    for path in files:
        steps.append(int(RECORD.match(path.name.replace(".npz", ".pt")).group(1)))
        records.append(dict(np.load(path)))
    tokens = np.stack([record["tokens"] for record in records])
    if tokens.min() < 0 or tokens.max() >= 2**32:
        raise ValueError(f"{job}: tokens out of uint32 range")
    data = {
        "tokens_train": tokens,
        "unbiased_topk_agreement_train": np.stack([record["unbiased_topk_agreement"] for record in records]),
        "sigmoid_grad_ratio_train": np.stack([record["sigmoid_grad_ratio"] for record in records]),
        "cold_expert_train": np.stack([record["cold_expert"] for record in records]),
        "bias": records[-1]["bias"],
        "bias_series": np.stack([record["bias"] for record in records]),
        "bias_steps": steps,
    }
    dead = [(step, record) for step, record in zip(steps, records) if "dead_channels" in record]
    if dead:
        data["dead_series"] = np.stack([record["dead_channels"] for _, record in dead])
        data["dead_steps"] = [step for step, _ in dead]
        data["channels"] = int(dead[-1][1]["channels"])
    router = [(step, record) for step, record in zip(steps, records) if all(key in record for key in ROUTER_KEYS)]
    if router:
        data["router_stats"] = router_weight_stats(
            *(np.stack([record[key] for _, record in router]) for key in ROUTER_KEYS)
        )
        data["router_steps"] = [step for step, _ in router]
    return data, steps


def build(jobs: tuple[str, ...]) -> str:
    waiting = [job for job in jobs if not any((CACHE / job).glob("iter_*.npz"))]
    if waiting:
        print(f"no records yet, shown as pending: {', '.join(waiting)}", flush=True)
    jobs = tuple(job for job in jobs if job not in waiting)
    runs, layers_experts, blocks = [], set(), []
    for index, job in enumerate(jobs):
        data, steps = load_job(job)
        run, shape, block = build_run(data, job.removeprefix("cosmos4_470bm235b_t2ionly_"), index, steps)
        runs.append(run)
        layers_experts.add(shape)
        blocks.append(block)
    updated = datetime.now().strftime("%Y-%m-%d %H:%M")
    latest = " · ".join(f"{run['label']} @ iter {run['steps'][-1]}" for run in runs)
    arm_titles, group_titles = load_arm_settings()
    write_pages(
        runs,
        blocks,
        layers_experts,
        OUTPUT,
        {"zh": "生成塔路由健康度，训练中监控", "en": "Generation-tower router health, training time"},
        f"cosmos4_470bm235b_t2ionly · router_health every 100 iters · {latest} · updated {updated}",
        TRAIN_AXIS,
        refresh_port=REFRESH_PORT,
        line_means=True,
        windows=[1000],
        mean_tab=True,
        record_select=True,
        pending=[job.removeprefix("cosmos4_470bm235b_t2ionly_") for job in waiting],
        default_group=DEFAULT_GROUP,
        run_titles=arm_titles,
        group_titles=group_titles,
    )
    return latest


def refresh(jobs: tuple[str, ...] = JOBS, workers: int = 4, skip_sync: bool = False) -> str:
    fetched = 0 if skip_sync else sync(jobs, workers)
    latest = build(jobs)
    return f"{fetched} new records; {latest}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--job", action="append", help="job name; defaults to the exp000_000-002, exp001_000-006 and exp002_000 runs")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--skip_sync", action="store_true")
    args = parser.parse_args()
    print(refresh(tuple(args.job) if args.job else JOBS, args.workers, args.skip_sync))


if __name__ == "__main__":
    main()

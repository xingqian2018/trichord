"""Build the training-time Frobenius-norm page from the ``weight_norm/iter_*.pt`` records of running jobs.

Records come from WeightNormCallback (every 100 iterations) or from weight_norm_backfill/ (1000-multiple checkpoints).
New records are downloaded with ~/Project/bashrc/s3_omni.py, reduced to the arrays the page shows and cached as
``weight_norm_train_cache/<job>/iter_*.json``. The page shows every record of each job, with the same charts as
forbinean_norm.html; every arm can overlay v1p8 iter 382208 and v1p7 iter 372864 (taken from forbinean_norm.html). Hyperball radii stay in the cache for sanity checks but are not drawn.
The page embeds only the per-layer norms; per-head and per-expert norms go to ``forbinean_norm_train_data/<arm>.json``,
which the page fetches when a view needs them.

Usage:
    python weight_norm_train_page.py                # sync new records, then write the page
    python weight_norm_train_page.py --skip_sync    # rebuild from the cache only
"""

import argparse
import json
import math
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import torch
import wandb

from arm_settings import load_arm_settings

HERE = Path(__file__).parent
CACHE = HERE / "weight_norm_train_cache"
TEMPLATE = HERE / "weight_norm_train_template.html"
OUTPUT = HERE / "forbinean_norm_train_time.html"
DETAIL_DIR = HERE / "forbinean_norm_train_data"
DETAIL_FIELDS = ("experts", "heads")
SNAPSHOT_PAGE = HERE / "forbinean_norm.html"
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
REFERENCE_CHECKPOINTS = ("v1p8_382208", "v1p7_372864", "qwen3vl235b")
WANDB_PROJECT = "cosmos-lab/cosmos3_generator"
LOSS_KEY = "train/loss"
RECORD = re.compile(r"^iter_(\d{9})\.pt$")
REFRESH_PORT = 9836
LAYER_PREFIX = "language_model.model.layers."
HYPERBALL_PARAMS = {
    "q": "self_attn.q_proj_moe_gen.weight",
    "k": "self_attn.k_proj_moe_gen.weight",
    "v": "self_attn.v_proj_moe_gen.weight",
    "o": "self_attn.o_proj_moe_gen.weight",
    "shared_gate_up": "mlp_moe_gen.shared_expert.gate_up_proj.weight",
    "shared_down": "mlp_moe_gen.shared_expert.down_proj.weight",
    "experts_gate_up": "mlp_moe_gen.experts.gate_up_proj",
    "experts_down": "mlp_moe_gen.experts.down_proj",
}


def rounded(value):
    if isinstance(value, list):
        return [rounded(v) for v in value]
    if value is None or not math.isfinite(value):
        return None
    return float(f"{value:.5g}")


def remote_records(job: str) -> dict[str, str]:
    sources: dict[str, str] = {}
    for prefix in PREFIXES:
        listing = subprocess.run(
            [S3_PYTHON, str(S3_OMNI), "ls", f"{prefix}/{job}/weight_norm/"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        for line in listing.splitlines():
            name = line.strip()
            if RECORD.match(name):
                sources.setdefault(name, prefix)
    return dict(sorted(sources.items()))


def hyperball_lines(hyperball: dict, num_layers: int) -> dict:
    lines: dict[str, dict] = {}
    for kind, suffix in HYPERBALL_PARAMS.items():
        per_layer = [hyperball.get(f"{LAYER_PREFIX}{layer}.{suffix}") for layer in range(num_layers)]
        if any(entry is None or "hyperball_radius" not in entry for entry in per_layer):
            continue
        for field, key in (("radius", "hyperball_radius"), ("target", "hyperball_radius_target")):
            if any(key not in entry for entry in per_layer):
                continue
            stacked = torch.stack([entry[key].float() for entry in per_layer])
            if kind == "shared_gate_up":
                lines.setdefault("shared_gate", {})[field] = stacked[:, 0].tolist()
                lines.setdefault("shared_up", {})[field] = stacked[:, 1].tolist()
            elif kind == "experts_gate_up":
                lines.setdefault("experts_gate", {})[field] = stacked[..., 0].tolist()
                lines.setdefault("experts_up", {})[field] = stacked[..., 1].tolist()
            elif kind == "shared_down":
                lines.setdefault("shared_down", {})[field] = stacked.reshape(num_layers).tolist()
            else:
                lines.setdefault(kind, {})[field] = stacked.reshape(num_layers, -1).squeeze(-1).tolist()
    if lines:
        step = next(iter(hyperball.values())).get("hyperball_radius_ramp_step")
        lines["ramp_step"] = None if step is None else float(step)
    return lines


def reduce_record(path: Path) -> dict:
    record = torch.load(path, weights_only=False, map_location="cpu")
    whole = lambda t: t.double().square().sum(dim=-1).sqrt()
    vec = lambda t: t.double().norm(dim=-1)
    expert = record["expert_norm"].double()
    num_layers = expert.shape[0]
    columns = {
        "q_proj": whole(record["q_head_norm"]),
        "k_proj": whole(record["k_head_norm"]),
        "v_proj": whole(record["v_head_norm"]),
        "o_proj": whole(record["o_head_norm"]),
        "router": whole(record["router_row_norm"]),
        "shared_gate": record["shared_expert_norm"][:, 0].double(),
        "shared_up": record["shared_expert_norm"][:, 1].double(),
        "shared_down": record["shared_expert_norm"][:, 2].double(),
        "experts_gate": whole(expert[..., 0]),
        "experts_up": whole(expert[..., 1]),
        "experts_down": whole(expert[..., 2]),
        "q_norm": vec(record["q_norm_weight"]),
        "k_norm": vec(record["k_norm_weight"]),
        "input_ln": vec(record["input_layernorm_weight"]),
        "post_attn_ln": vec(record["post_attention_layernorm_weight"]),
    }
    final = record["other_norm"].get("language_model.model.norm_moe_gen.weight")
    return {
        "layers": [{key: {"net": rounded(float(col[layer]))} for key, col in columns.items()} for layer in range(num_layers)],
        "experts": {
            name: {"net": rounded(expert[..., index].tolist())}
            for index, name in enumerate(("experts_gate", "experts_up", "experts_down"))
        },
        "heads": {
            "num_heads": int(record["q_head_norm"].shape[1]),
            "proj": {kind: {"net": rounded(record[f"{kind}_head_norm"].double().tolist())} for kind in "qkvo"},
        },
        "final_norm": {"net": None if final is None else rounded(float(final))},
        "hb": {
            key: ({f: rounded(v) for f, v in value.items()} if isinstance(value, dict) else value)
            for key, value in hyperball_lines(record.get("hyperball", {}), num_layers).items()
        },
    }


def fetch(job: str, name: str, prefix: str) -> str:
    target = CACHE / job / name.replace(".pt", ".json")
    with tempfile.TemporaryDirectory(dir=CACHE) as incoming:
        subprocess.run(
            [S3_PYTHON, str(S3_OMNI), "dl", f"{prefix}/{job}/weight_norm/{name}", f"{incoming}/"],
            check=True,
            capture_output=True,
            text=True,
        )
        reduced = reduce_record(Path(incoming) / name)
        reduced["source"] = f"{prefix}/{job}/weight_norm/{name}".replace("gcs:", "s3://")
        staged = Path(incoming) / "reduced.json"
        staged.write_text(json.dumps(reduced, separators=(",", ":")))
        staged.replace(target)
    return name


def wandb_run_id(job: str) -> str | None:
    cached = CACHE / job / "wandb_id.txt"
    if cached.exists():
        return cached.read_text().strip()
    for prefix in PREFIXES:
        with tempfile.TemporaryDirectory(dir=CACHE) as incoming:
            subprocess.run(
                [S3_PYTHON, str(S3_OMNI), "dl", f"{prefix}/{job}/wandb_id.txt", f"{incoming}/"],
                capture_output=True,
                text=True,
            )
            path = Path(incoming) / "wandb_id.txt"
            if path.exists() and path.read_text().strip():
                cached.write_text(path.read_text().strip())
                return cached.read_text()
    return None


def sync_loss(job: str) -> str:
    run_id = wandb_run_id(job)
    if run_id is None:
        return f"{job}: no wandb_id.txt"
    path = CACHE / job / "loss.json"
    cached = json.loads(path.read_text()) if path.exists() else {}
    by_step = dict(zip(cached.get("step", []), cached.get("loss", []))) if cached.get("run") == run_id else {}
    start = max(by_step) + 1 if by_step else 0
    run = wandb.Api(timeout=60).run(f"{WANDB_PROJECT}/{run_id}")
    try:
        rows = list(run.scan_history(keys=[LOSS_KEY], page_size=10000, min_step=start))
    except wandb.errors.CommError:
        raise
    except Exception as error:
        print(f"{job}: scan_history failed ({error}); using sampled history", flush=True)
        rows = run.history(keys=[LOSS_KEY], samples=100000, pandas=False)
    new = {
        int(row["_step"]): rounded(float(row[LOSS_KEY]))
        for row in rows
        if row.get(LOSS_KEY) is not None and int(row["_step"]) >= start
    }
    if not new and path.exists():
        return f"{job}: no new loss points ({len(by_step)} cached)"
    by_step.update(new)
    steps = sorted(by_step)
    payload = {"run": run_id, "step": steps, "loss": [by_step[s] for s in steps]}
    path.write_text(json.dumps(payload, separators=(",", ":")))
    return f"{job}: {len(new)} new loss points ({len(steps)} total)"


def sync(jobs: tuple[str, ...], workers: int) -> int:
    pending = []
    for job in jobs:
        (CACHE / job).mkdir(parents=True, exist_ok=True)
        cached = {path.with_suffix(".pt").name for path in (CACHE / job).glob("iter_*.json")}
        pending += [(job, name, prefix) for name, prefix in remote_records(job).items() if name not in cached]
    with ThreadPoolExecutor(workers) as pool:
        for (job, _, _), name in zip(pending, pool.map(lambda item: fetch(*item), pending)):
            print(f"cached {job}/{name}", flush=True)
        for message in pool.map(sync_loss, jobs):
            print(message, flush=True)
    return len(pending)


def load_losses(jobs: tuple[str, ...]) -> dict[str, dict]:
    losses = {}
    for job in jobs:
        path = CACHE / job / "loss.json"
        if path.exists():
            losses[job.removeprefix("cosmos4_470bm235b_t2ionly_")] = json.loads(path.read_text())
    return losses


def snapshot_data() -> dict:
    for line in SNAPSHOT_PAGE.read_text().splitlines():
        if line.startswith("const D = "):
            return json.loads(line.removeprefix("const D = ").rstrip(";"))
    raise ValueError(f"no data line in {SNAPSHOT_PAGE}")


def write_detail(arm: str, detail: dict[str, dict]) -> None:
    DETAIL_DIR.mkdir(exist_ok=True)
    path = DETAIL_DIR / f"{arm}.json"
    text = json.dumps(detail, separators=(",", ":"))
    if path.exists() and path.read_text() == text:
        return
    staged = path.with_suffix(".json.tmp")
    staged.write_text(text)
    staged.replace(path)


def build(jobs: tuple[str, ...]) -> str:
    snapshot = snapshot_data()
    first = snapshot["ckpts"][snapshot["order"][0]]
    shapes = first["shapes"]
    num_heads = first["heads"]["num_heads"] if first.get("heads") else None
    ckpts: dict[str, dict] = {}
    runs: list[dict] = []
    losses = load_losses(jobs)
    for job in jobs:
        paths = sorted((CACHE / job).glob("iter_*.json"))
        arm = job.removeprefix("cosmos4_470bm235b_t2ionly_")
        if not paths:
            started = arm in losses
            key = f"{arm}:none"
            ckpts[key] = {
                "label": "暂无范数记录" if started else "未开始",
                "pending": True,
                "note": "",
                "pending_text": "这个 arm 还没有范数记录，loss tab 可以先看。"
                if started
                else "这个 arm 还没开始训练，没有 loss 也没有范数记录。",
            }
            runs.append({"arm": arm, "keys": [key]})
            print(f"no weight_norm records yet, {'loss only' if started else 'not started'}: {job}", flush=True)
            continue
        steps = {int(RECORD.match(p.with_suffix(".pt").name).group(1)): p for p in paths}
        keys = []
        detail: dict[str, dict] = {}
        for step in sorted(steps):
            entry = json.loads(steps[step].read_text())
            entry.pop("hb", None)
            key = f"{arm}:{step}"
            detail[key] = {field: entry.pop(field) for field in DETAIL_FIELDS if field in entry}
            entry.update(
                label=f"iter {step}",
                checkpoint=entry.pop("source"),
                note="",
                detail=bool(detail[key]),
            )
            ckpts[key] = entry
            keys.append(key)
        write_detail(arm, detail)
        runs.append({"arm": arm, "keys": keys, "detail": f"{DETAIL_DIR.name}/{arm}.json"})
    refs = [key for key in REFERENCE_CHECKPOINTS if key in snapshot["ckpts"]]
    for key in refs:
        ckpts[key] = snapshot["ckpts"][key]
    order = [key for run in runs for key in run["keys"] if not ckpts[key].get("pending")]
    if not order:
        raise RuntimeError("no weight_norm records for any job")
    updated = datetime.now().strftime("%Y-%m-%d %H:%M")
    arm_titles, group_titles = load_arm_settings()
    data = {
        "arm_titles": arm_titles,
        "group_titles": group_titles,
        "order": order,
        "runs": runs,
        "refs": refs,
        "ckpts": ckpts,
        "shapes": shapes,
        "num_heads": num_heads,
        "loss": losses,
        "wandb_project": WANDB_PROJECT,
        "updated": updated,
        "refresh_port": REFRESH_PORT,
        "default_group": DEFAULT_GROUP,
    }
    html = TEMPLATE.read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    OUTPUT.write_text(html)
    latest = " · ".join(f"{run['arm']} @ {run['keys'][-1].split(':')[1]}" for run in runs if run["keys"][-1] in order)
    print(f"wrote {OUTPUT} ({OUTPUT.stat().st_size / 1e6:.1f} MB): {latest}", flush=True)
    return latest


def refresh(jobs: tuple[str, ...] = JOBS, workers: int = 4, skip_sync: bool = False) -> str:
    CACHE.mkdir(exist_ok=True)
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

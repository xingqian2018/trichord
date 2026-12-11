"""Build the router perturbation probe page from router_perturbation_probe.py outputs.

Every variant's routing file is downloaded once, compared token by token with its probe's base generation and reduced
to the top-8 overlap and the top-1 agreement per (CFG branch, step, layer). The reductions are cached as
router_perturbation_cache/<run>/<probe>/<variant>.npz and the raw routing file is deleted. The bases of different
probes (different prompt and seed) are also compared pairwise, token position by token position, as the control where
prompt and noise both differ; each probe's control_both.npz averages its pairs. Sidecars and image thumbnails are
cached next to the reductions.

Usage:
    OMP_NUM_THREADS=8 python router_perturbation_page.py --run c3p5_ultra_v1p8mid_iter382208 --label "v1p8 midtrain iter382208"
"""

import argparse
import base64
import gzip
import io
import json
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
from PIL import Image

HERE = Path(__file__).parent
CACHE = HERE / "router_perturbation_cache"
TEMPLATE = HERE / "router_perturbation_template.html"
OUTPUT = HERE / "router_perturbation_probe.html"
ROOT = "gcs:nv-00-10206-vfm/debug/xingqianx/evaluation_results/router_perturbation_probe/c3p5dense_k19_sq"
S3_OMNI = Path.home() / "Project/bashrc/s3_omni.py"
S3_PYTHON = "/usr/bin/python3"
THUMB_SIZE = 224
LAYER_BOUNDS = (0, 10, 30, 60)
TEXTS = {
    "zh": {
        "title": "生成塔路由扰动测试",
        "subtitle": "{label} · {probes} 个 prompt × {variants} 个变体 · {height}×{width} · cfg {guidance} · {steps} 步 · EMA {ema} · 生成于 {date}",
        "metric": "指标",
        "metric_names": {"overlap": "top-8 重合率", "top1": "top-1 一致率"},
        "branch_names": {"conditional": "cond", "unconditional": "uncond"},
        "window_names": {"all": "全部", "skip0": "去掉第 0 步", "early": "前 20%", "middle": "中间 60%", "late": "后 20%"},
        "layer_sel": "层",
        "layer_modes": {"avg": "平均", "range": "层范围", "single": "逐层"},
        "step_sel": "步",
        "step_modes": {"avg": "平均", "range": "步范围", "single": "逐步"},
        "desc_all_layers": "全部层平均",
        "desc_layers": "层 {a}–{b} 平均",
        "desc_layer": "层 {l}",
        "desc_all_steps": "全部步平均",
        "desc_steps": "步 {a}–{b} 平均",
        "desc_step": "步 {t}",
        "run": "checkpoint",
        "cond": {
            "repeat": "原样重跑",
            "prompt_drop": "prompt 删 {pct}% 的词",
            "noise": "噪声 slerp t={t}（余弦 {cos}）",
            "control_noise": "对照：完全换 noise",
            "control_prompt": "对照：完全换 prompt",
            "control_both": "对照：prompt 和 noise 都换",
        },
        "random": "随机路由 {value}",
        "h_layer": "随层变化",
        "h_legend": "图例",
        "n_legend": "下面所有图都用这套线型。点击任意一行可隐藏或显示该条件，逐个 prompt 的表格也会跟着变。",
        "col_show": "显示",
        "col_line": "线型",
        "col_role": "作用",
        "roles": {
            "repeat": "上限：输入完全不变，只有数值误差",
            "perturb": "扰动",
            "control_noise": "下限：同一 prompt，换一个完全无关的 noise",
            "control_prompt": "下限：同一 noise，换一个完全无关的 prompt",
            "control_both": "下限：另一个 prompt 的 base，两者都不同",
        },
        "n_layer": "横轴是层，每个点按上方的步选择取值；阴影或竖线标出当前的层选择。点击某一层切到「逐层」。",
        "h_step": "随步变化",
        "n_step": "横轴是步（0 = 噪声最大），每个点按上方的层选择取值；阴影或竖线标出当前的步选择。点击某一步切到「逐步」。",
        "h_probes": "图例",
        "thumb_names": {
            "base": "base",
            "repeat": "原样重跑",
            "prompt_drop_0": "删词 #0",
            "control_noise": "完全换 noise",
            "control_prompt": "完全换 prompt",
            "noise": "slerp t={t} #0",
        },
        "control_prompt_id": "对照 prompt：{id}",
        "layer": "层",
        "step": "步",
        "group": "层段",
        "all_layers": "全部层",
        "condition": "条件",
        "count": "样本数",
    },
    "en": {
        "title": "Generation-tower router perturbation probe",
        "subtitle": "{label} · {probes} prompts × {variants} variants · {height}×{width} · cfg {guidance} · {steps} steps · EMA {ema} · built {date}",
        "metric": "Metric",
        "metric_names": {"overlap": "top-8 overlap", "top1": "top-1 agreement"},
        "branch_names": {"conditional": "cond", "unconditional": "uncond"},
        "window_names": {"all": "all", "skip0": "without step 0", "early": "first 20%", "middle": "middle 60%", "late": "last 20%"},
        "layer_sel": "Layers",
        "layer_modes": {"avg": "average", "range": "layer range", "single": "per layer"},
        "step_sel": "Steps",
        "step_modes": {"avg": "average", "range": "step range", "single": "per step"},
        "desc_all_layers": "mean of all layers",
        "desc_layers": "mean of layers {a}–{b}",
        "desc_layer": "layer {l}",
        "desc_all_steps": "mean of all steps",
        "desc_steps": "mean of steps {a}–{b}",
        "desc_step": "step {t}",
        "run": "Checkpoint",
        "cond": {
            "repeat": "repeat",
            "prompt_drop": "prompt, {pct}% of words dropped",
            "noise": "noise slerp t={t} (cosine {cos})",
            "control_noise": "control: unrelated noise",
            "control_prompt": "control: unrelated prompt",
            "control_both": "control: unrelated prompt and noise",
        },
        "random": "random routing {value}",
        "h_layer": "Across layers",
        "h_legend": "Legend",
        "n_legend": "All charts below use these line styles. Click a row to hide or show that condition; the per-prompt tables follow.",
        "col_show": "Show",
        "col_line": "Line",
        "col_role": "Role",
        "roles": {
            "repeat": "ceiling: identical inputs, numerical noise only",
            "perturb": "perturbation",
            "control_noise": "floor: same prompt, unrelated noise",
            "control_prompt": "floor: same noise, unrelated prompt",
            "control_both": "floor: another prompt's base, both differ",
        },
        "n_layer": "Layers on the x axis; every point follows the step selection above. Shading or a vertical line marks the current layer selection. Click a layer to switch to \"per layer\".",
        "h_step": "Across steps",
        "n_step": "Sampler steps on the x axis (0 = noisiest); every point follows the layer selection above. Shading or a vertical line marks the current step selection. Click a step to switch to \"per step\".",
        "h_probes": "Examples",
        "thumb_names": {
            "base": "base",
            "repeat": "repeat",
            "prompt_drop_0": "word drop #0",
            "control_noise": "unrelated noise",
            "control_prompt": "unrelated prompt",
            "noise": "slerp t={t} #0",
        },
        "control_prompt_id": "control prompt: {id}",
        "layer": "layer",
        "step": "step",
        "group": "Layers",
        "all_layers": "all layers",
        "condition": "Condition",
        "count": "samples",
    },
}


def fetch(root: str, relative: str, directory: Path) -> Path:
    target = directory / Path(relative).name
    if root.startswith("gcs:"):
        subprocess.run(
            [S3_PYTHON, str(S3_OMNI), "dl", f"{root}/{relative}", f"{directory}/"],
            check=True,
            capture_output=True,
            text=True,
        )
    else:
        shutil.copyfile(Path(root) / relative, target)
    if not target.exists():
        raise FileNotFoundError(f"{root}/{relative} did not arrive at {target}")
    return target


def load_routing(path: Path) -> tuple[torch.Tensor, torch.Tensor | None]:
    payload = torch.load(io.BytesIO(gzip.decompress(path.read_bytes())), weights_only=True)
    return payload["expert_indices"], payload.get("token_mask")


def common_mask(first: torch.Tensor | None, second: torch.Tensor | None) -> torch.Tensor | None:
    if first is None:
        return second
    if second is None:
        return first
    return first & second


def compare(base: torch.Tensor, other: torch.Tensor, mask: torch.Tensor | None) -> tuple[np.ndarray, np.ndarray]:
    if base.shape != other.shape:
        raise ValueError(f"routing shapes differ: {tuple(base.shape)} vs {tuple(other.shape)}")
    num_branches, num_steps, num_layers, num_tokens, top_k = base.shape
    weight = torch.ones(num_branches, num_steps, num_layers, num_tokens) if mask is None else mask.float()
    overlap = np.empty((num_branches, num_steps, num_layers), np.float32)
    top1 = np.empty_like(overlap)
    for step in range(num_steps):
        first = base[:, step].long()  # [B,L,N,K]
        second = other[:, step].long()  # [B,L,N,K]
        step_weight = weight[:, step]  # [B,L,N]
        hits = (first.unsqueeze(-1) == second.unsqueeze(-2)).any(-1).sum(-1).float() / top_k  # [B,L,N]
        same_top1 = (first[..., 0] == second[..., 0]).float()  # [B,L,N]
        total = step_weight.sum(-1)  # [B,L]
        overlap[:, step] = ((hits * step_weight).sum(-1) / total).numpy()
        top1[:, step] = ((same_top1 * step_weight).sum(-1) / total).numpy()
    return overlap, top1


def thumbnail(png: Path, target: Path) -> None:
    with Image.open(png) as image:
        image = image.convert("RGB")
        image.thumbnail((THUMB_SIZE, THUMB_SIZE))
        image.save(target, format="JPEG", quality=82)


def reduce_probe(root: str, run: str, probe: str, variants: list[dict], thumbs: list[str], workers: int) -> None:
    directory = CACHE / run / probe
    directory.mkdir(parents=True, exist_ok=True)
    names = [variant["name"] for variant in variants if variant["name"] != "base"]
    pending = [name for name in names if not (directory / f"{name}.npz").exists()]
    missing_meta = [variant["name"] for variant in variants if not (directory / f"{variant['name']}.json").exists()]
    missing_thumbs = [name for name in thumbs if not (directory / f"{name}.jpg").exists()]
    if not (pending or missing_meta or missing_thumbs):
        return
    with tempfile.TemporaryDirectory(dir=CACHE) as incoming, ThreadPoolExecutor(workers) as pool:
        incoming_dir = Path(incoming)
        for name in missing_meta:
            shutil.move(fetch(root, f"{run}/{probe}/{name}.json", incoming_dir), directory / f"{name}.json")
        for name in missing_thumbs:
            png = fetch(root, f"{run}/{probe}/{name}.png", incoming_dir)
            thumbnail(png, directory / f"{name}.jpg")
            png.unlink()
        if not pending:
            return
        downloads = {name: pool.submit(fetch, root, f"{run}/{probe}/{name}.pt.gz", incoming_dir) for name in pending}
        base, base_mask = load_routing(fetch(root, f"{run}/{probe}/base.pt.gz", incoming_dir))
        for name in pending:
            path = downloads[name].result()
            other, other_mask = load_routing(path)
            path.unlink()
            overlap, top1 = compare(base, other, common_mask(base_mask, other_mask))
            np.savez(directory / f"{name}.npz", overlap=overlap, top1=top1)
            print(f"cached {run}/{probe}/{name}", flush=True)


def reduce_cross_base(root: str, run: str, probes: list[str]) -> None:
    targets = [CACHE / run / probe / "control_both.npz" for probe in probes]
    if all(target.exists() for target in targets):
        return
    with tempfile.TemporaryDirectory(dir=CACHE) as incoming:
        bases = []
        for probe in probes:
            directory = Path(incoming) / probe
            directory.mkdir()
            path = fetch(root, f"{run}/{probe}/base.pt.gz", directory)
            bases.append(load_routing(path))
            path.unlink()
    pairs: dict[int, list[tuple[np.ndarray, np.ndarray]]] = {index: [] for index in range(len(probes))}
    for first in range(len(probes)):
        for second in range(first + 1, len(probes)):
            (indices_a, mask_a), (indices_b, mask_b) = bases[first], bases[second]
            result = compare(indices_a, indices_b, common_mask(mask_a, mask_b))
            pairs[first].append(result)
            pairs[second].append(result)
            print(f"cached {run} base pair {probes[first]} / {probes[second]}", flush=True)
    for index, target in enumerate(targets):
        overlap = np.mean([item[0] for item in pairs[index]], axis=0)
        top1 = np.mean([item[1] for item in pairs[index]], axis=0)
        np.savez(target, overlap=overlap, top1=top1)


def condition_key(variant: dict) -> str:
    return f"noise_t{variant['slerp_t']:g}" if variant["group"] == "noise_slerp" else variant["group"]


def windows_for(num_steps: int) -> list[tuple[str, int, int]]:
    fifth = max(1, num_steps // 5)
    return [
        ("all", 0, num_steps),
        ("skip0", 1, num_steps),
        ("early", 0, fifth),
        ("middle", fifth, num_steps - fifth),
        ("late", num_steps - fifth, num_steps),
    ]


def rounded(array: np.ndarray) -> list:
    return np.round(array.astype(np.float64), 4).tolist()


def build_run(root: str, run: str, label: str, workers: int) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as incoming:
        manifest = json.loads(fetch(root, f"{run}/manifest.json", Path(incoming)).read_text())
    variants = manifest["variants"]
    probes = list(dict.fromkeys(variant["probe"] for variant in variants))
    thumbs = ["base", "repeat", "prompt_drop_0", *(f"noise_t{t:g}_0" for t in manifest["slerp_t"])]
    thumbs += ["control_noise", "control_prompt"]
    for probe in probes:
        reduce_probe(root, run, probe, [v for v in variants if v["probe"] == probe], thumbs, workers)
    if len(probes) < 2:
        raise ValueError("the cross-base control needs at least two probes")
    reduce_cross_base(root, run, probes)

    noise_keys = [f"noise_t{t:g}" for t in sorted(manifest["slerp_t"])]
    keys = ["repeat", "prompt_drop", *noise_keys, "control_noise", "control_prompt", "control_both"]
    per_probe: dict[str, dict[str, dict[str, np.ndarray]]] = {}
    sidecars: dict[str, dict] = {}
    for probe in probes:
        directory = CACHE / run / probe
        groups: dict[str, list[dict[str, np.ndarray]]] = {key: [] for key in keys}
        for variant in (v for v in variants if v["probe"] == probe):
            sidecars[f"{probe}/{variant['name']}"] = json.loads((directory / f"{variant['name']}.json").read_text())
            if variant["name"] != "base":
                groups[condition_key(variant)].append(dict(np.load(directory / f"{variant['name']}.npz")))
        groups["control_both"].append(dict(np.load(directory / "control_both.npz")))
        per_probe[probe] = {
            key: {metric: np.mean([item[metric] for item in items], axis=0) for metric in ("overlap", "top1")}
            for key, items in groups.items()
        }

    first = sidecars[f"{probes[0]}/base"]
    num_branches, num_steps, num_layers = per_probe[probes[0]]["repeat"]["overlap"].shape
    windows = windows_for(num_steps)
    cosines = {
        key: float(np.mean([s["noise_cosine"] for s in sidecars.values() if condition_key(s) == key]))
        for key in noise_keys
    }
    counts = {key: sum(1 for v in variants if v["name"] != "base" and condition_key(v) == key) for key in keys}
    counts["control_both"] = len(probes) * (len(probes) - 1) // 2
    words = [len(v["prompt"].split()) for v in variants if v["name"] == "base"]
    dropped = [len(v["dropped_words"]) for v in variants if v["group"] == "prompt_drop"]
    mean = {
        metric: {
            key: rounded(np.mean([per_probe[p][key][metric] for p in probes], axis=0))
            for key in keys
        }
        for metric in ("overlap", "top1")
    }
    probe_rows = []
    for probe in probes:
        base = next(v for v in variants if v["probe"] == probe and v["name"] == "base")
        control = next(v for v in variants if v["probe"] == probe and v["name"] == "control_prompt")
        thumb_data = {}
        for name in thumbs:
            encoded = base64.b64encode((CACHE / run / probe / f"{name}.jpg").read_bytes()).decode()
            thumb_data[name] = f"data:image/jpeg;base64,{encoded}"
        probe_rows.append(
            {
                "id": probe,
                "prompt": base["prompt"],
                "control_prompt_id": control["prompt_id"],
                "thumbs": thumb_data,
                "grid": {metric: {key: rounded(per_probe[probe][key][metric]) for key in keys} for metric in ("overlap", "top1")},
            }
        )
    return {
        "run": run,
        "label": label,
        "root": f"{root}/{run}",
        "settings": {k: manifest[k] for k in manifest if k != "variants"},
        "variants_per_probe": len(variants) // len(probes),
        "num_branches": num_branches,
        "num_steps": num_steps,
        "num_layers": num_layers,
        "num_tokens": first["num_tokens"],
        "top_k": first["top_k"],
        "num_experts": first["num_experts"],
        "branches": first["branches"],
        "has_token_mask": any(s["has_token_mask"] for s in sidecars.values()),
        "keys": keys,
        "noise_keys": noise_keys,
        "noise_t": {f"noise_t{t:g}": t for t in manifest["slerp_t"]},
        "noise_cosine": cosines,
        "counts": counts,
        "drop_percent": round(100 * float(np.mean(dropped)) / float(np.mean(words)), 1),
        "windows": [[name, start, stop] for name, start, stop in windows],
        "layer_groups": [[start, stop] for start, stop in zip(LAYER_BOUNDS, [*LAYER_BOUNDS[1:], num_layers]) if start < num_layers],
        "thumbs": thumbs,
        "mean": mean,
        "probes": probe_rows,
    }


def write_pages(runs: list[dict], output: Path) -> None:
    template = TEMPLATE.read_text()
    data = json.dumps({"runs": runs, "date": datetime.now().strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False, separators=(",", ":"))
    for lang, path in (("zh", output), ("en", output.with_name(f"{output.stem}_en{output.suffix}"))):
        text = TEXTS[lang]
        page = (
            template.replace("__LANG__", "zh-CN" if lang == "zh" else "en")
            .replace("__TITLE__", text["title"])
            .replace("__TEXT__", json.dumps(text, ensure_ascii=False))
            .replace("__DATA__", data)
        )
        path.write_text(page)
        print(f"wrote {path} ({len(page) / 1e6:.2f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="append", required=True, help="run directory under --root")
    parser.add_argument("--label", action="append", help="display label per --run, in the same order")
    parser.add_argument("--root", default=ROOT, help="gcs: prefix or local directory holding the run directories")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    labels = args.label or args.run
    if len(labels) != len(args.run):
        parser.error("give one --label per --run")
    write_pages([build_run(args.root, run, label, args.workers) for run, label in zip(args.run, labels)], args.output)


if __name__ == "__main__":
    main()

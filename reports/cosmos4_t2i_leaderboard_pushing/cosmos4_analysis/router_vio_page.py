"""Build the router-health page from one or more vio.pt written by inference_qimagebench_i4.py --compute_vio.

Reads tokens_conditional / tokens_unconditional (unconditional is absent when CFG is off).
Each --vio is one checkpoint, paired in order with a --label; the page switches between them.
Writes the Chinese page to --output and the English page next to it with an _en suffix; the English page
translates router_vio_template.html line by line from router_vio_template_en.txt and fails on any missing line.

Usage:
    python router_vio_page.py --vio a/vio.pt --label "midtrain iter348032" \
        --vio b/vio.pt --label "poster20 iter20000" --output router_health_qib_inference_time.html \
        --title "..." --title_en "..." --subtitle "..." --num_images 1500
"""

import argparse
import base64
import gzip
import json
import re
from pathlib import Path

import numpy as np
import torch

TEMPLATE = Path(__file__).with_name("router_vio_template.html")
TEMPLATE_EN = Path(__file__).with_name("router_vio_template_en.txt")
BRANCHES = ("conditional", "unconditional", "train")
CJK = re.compile(r"[　-〿一-鿿＀-￯]")
SAMPLING_AXIS = {
    "zh": {"word": "step", "cell": "步", "unit": " 步", "note": "step 0 = 采样第一步（噪声最大）。"},
    "en": {"word": "step", "cell": "step", "unit": " steps", "note": "Step 0 = the first sampling step (noisiest). "},
}
DEAD_SEGMENT_FRACTION = 0.05
DEAD_MIN_SEGMENTS = 2
BIAS_QUANTILES = (0.0228, 1 - 0.0228, 0.1587, 1 - 0.1587)
BIAS_CLIP_TOLERANCE = 1e-3
ROUTER_KEYS = ("router_row_norm", "router_singular_values", "router_common_share", "router_cos_over_half")


def load_line_translations() -> dict[str, str]:
    translations: dict[str, str] = {}
    source = None
    for number, line in enumerate(TEMPLATE_EN.read_text().split("\n"), 1):
        if line.startswith("zh: "):
            source = line[4:]
        elif line.startswith("en: "):
            if source is None:
                raise ValueError(f"{TEMPLATE_EN.name}:{number} en: line without a preceding zh: line")
            translations[source] = line[4:]
            source = None
        elif line.strip():
            raise ValueError(f"{TEMPLATE_EN.name}:{number} expected zh: / en: / blank, got {line!r}")
    return translations


def english_template(template: str) -> str:
    translations = load_line_translations()
    lines = template.split("\n")
    used = set()
    for index, line in enumerate(lines):
        if line in translations:
            lines[index] = translations[line]
            used.add(line)
        elif CJK.search(line):
            raise ValueError(f"{TEMPLATE.name}:{index + 1} has no English line in {TEMPLATE_EN.name}: {line.strip()}")
    stale = [line.strip() for line in translations if line not in used]
    if stale:
        raise ValueError(f"{TEMPLATE_EN.name} has lines no longer in {TEMPLATE.name}: {stale}")
    return "\n".join(lines)


def load_branch_tokens(data: dict) -> dict[str, np.ndarray]:
    branches = {name: np.asarray(data[f"tokens_{name}"]) for name in BRANCHES if f"tokens_{name}" in data}
    if not branches:
        raise ValueError(f"no tokens_* key in vio.pt, got {sorted(data)}")
    return branches


def load_router_health(path: str) -> dict[str, np.ndarray]:
    if not path.endswith(".pt"):
        raise ValueError(f"--vio must be a vio.pt written by --compute_vio, got {path}")
    return {key: value.numpy() for key, value in torch.load(path, weights_only=True).items()}


def encode_array(array: np.ndarray, dtype: str) -> dict:
    return {
        "dtype": dtype,
        "shape": list(array.shape),
        "b64": base64.b64encode(gzip.compress(np.ascontiguousarray(array).astype(dtype).tobytes(), 6)).decode(),
    }


def extra_arrays(data: dict, branches: list[str], shape: tuple[int, int, int]) -> dict[str, dict]:
    num_steps, num_layers, _ = shape
    extra: dict[str, dict] = {}
    for name in branches:
        agreement = data.get(f"unbiased_topk_agreement_{name}")
        if agreement is not None:
            if agreement.shape != (num_steps, num_layers):
                raise ValueError(f"unbiased_topk_agreement_{name} shape {agreement.shape}")
            extra[f"agreement_{name}"] = encode_array(np.nan_to_num(agreement, nan=0.0), "<f4")
        grad_ratio = data.get(f"sigmoid_grad_ratio_{name}")
        if grad_ratio is not None:
            if grad_ratio.shape[:2] != (num_steps, num_layers) or grad_ratio.ndim != 3:
                raise ValueError(f"sigmoid_grad_ratio_{name} shape {grad_ratio.shape}")
            extra[f"grad_ratio_{name}"] = encode_array(np.nan_to_num(grad_ratio, nan=0.0), "<f4")
        cold_expert = data.get(f"cold_expert_{name}")
        if cold_expert is not None:
            if cold_expert.shape != (num_steps, num_layers, shape[2]):
                raise ValueError(f"cold_expert_{name} shape {cold_expert.shape}")
            extra[f"cold_expert_{name}"] = encode_array(cold_expert, "<u4")
    return extra


def dead_channel_counts(norms: np.ndarray, num_layers: int, num_experts: int) -> np.ndarray:
    if norms.ndim != 4 or norms.shape[:2] != (num_layers, num_experts + 1) or norms.shape[3] != 3:
        raise ValueError(f"expert_weight_frobenius_norm shape {norms.shape}, expected [L, E+1, I, 3]")
    median = np.median(norms, axis=2, keepdims=True)
    near_zero = norms < DEAD_SEGMENT_FRACTION * median
    return (near_zero.sum(axis=-1) >= DEAD_MIN_SEGMENTS).sum(axis=-1)


def bias_quantile_bars(series: np.ndarray) -> np.ndarray:
    series = series.astype(np.float64)
    quantiles = np.quantile(series, BIAS_QUANTILES, axis=-1)
    bars = np.concatenate([quantiles, series.mean(-1)[None], series.min(-1)[None], series.max(-1)[None]])
    return bars.transpose(1, 0, 2)


def bias_clip_counts(series: np.ndarray) -> np.ndarray:
    edge = np.abs(series).max(axis=(1, 2))
    edge = np.where(edge > 0, edge, 1.0)
    bound = (edge * (1 - BIAS_CLIP_TOLERANCE))[:, None, None]
    return np.stack([edge, (series <= -bound).sum(axis=(1, 2)), (series >= bound).sum(axis=(1, 2))], axis=1)


def router_weight_stats(
    row_norm: np.ndarray, singular_values: np.ndarray, common_share: np.ndarray, cos_over_half: np.ndarray
) -> np.ndarray:
    row_norm = row_norm.astype(np.float64)
    energy = singular_values.astype(np.float64) ** 2
    share = energy / np.maximum(energy.sum(axis=-1, keepdims=True), np.finfo(np.float64).tiny)
    entropy = -np.sum(share * np.log(np.where(share > 0, share, 1.0)), axis=-1)
    return np.stack(
        [
            row_norm.max(axis=-1),
            row_norm.min(axis=-1),
            row_norm.std(axis=-1) / row_norm.mean(axis=-1),
            common_share.astype(np.float64),
            np.exp(entropy) / row_norm.shape[-1],
            cos_over_half.astype(np.float64),
        ],
        axis=1,
    )


def build_run(
    data: dict, label: str, index: int, steps: list[int] | None = None
) -> tuple[dict, tuple[int, int], str]:
    branch_tokens = load_branch_tokens(data)
    bias = np.asarray(data["bias"], dtype=np.float32)
    shapes = {tokens.shape for tokens in branch_tokens.values()}
    if len(shapes) != 1:
        raise ValueError(f"{label}: branch token shapes differ: {shapes}")
    shape = shapes.pop()
    num_steps, num_layers, num_experts = shape
    if bias.shape != (num_layers, num_experts):
        raise ValueError(f"{label}: bias shape {bias.shape} does not match tokens {shape}")
    steps = list(range(num_steps)) if steps is None else [int(step) for step in steps]
    if len(steps) != num_steps:
        raise ValueError(f"{label}: {len(steps)} step values for {num_steps} steps")
    stacked = np.stack(list(branch_tokens.values()))
    if stacked.min() < 0 or stacked.sum(0).max() >= 2**32:
        raise ValueError(f"{label}: tokens out of uint32 range")

    extra = extra_arrays(data, list(branch_tokens), shape)
    run = {"label": label, "branches": list(branch_tokens), "steps": steps}
    if "dead_series" in data:
        series, dead_steps = np.asarray(data["dead_series"]), [int(step) for step in data["dead_steps"]]
        run["channels"] = int(data["channels"])
    elif "expert_weight_frobenius_norm" in data:
        norms = data["expert_weight_frobenius_norm"]
        series, dead_steps = dead_channel_counts(norms, num_layers, num_experts)[None], [steps[-1]]
        run["channels"] = int(norms.shape[2])
    else:
        series = None
    if series is not None:
        if series.shape[1:] != (num_layers, num_experts + 1) or len(series) != len(dead_steps):
            raise ValueError(f"{label}: dead channel series shape {series.shape} for {len(dead_steps)} steps")
        extra["dead_channels"] = encode_array(series[-1], "<u4")
        extra["dead_series"] = encode_array(series, "<u4")
        run["dead_steps"] = dead_steps
    if "bias_series" in data:
        bias_series = np.asarray(data["bias_series"], dtype=np.float32)
        bias_steps = [int(step) for step in data["bias_steps"]]
        if bias_series.shape[1:] != (num_layers, num_experts) or len(bias_series) != len(bias_steps):
            raise ValueError(f"{label}: bias series shape {bias_series.shape} for {len(bias_steps)} steps")
        extra["bias_bars"] = encode_array(bias_quantile_bars(bias_series), "<f4")
        extra["bias_clip"] = encode_array(bias_clip_counts(bias_series), "<f4")
        run["bias_steps"] = bias_steps
    if "router_stats" in data:
        router_stats, router_steps = np.asarray(data["router_stats"]), [int(step) for step in data["router_steps"]]
    elif all(key in data for key in ROUTER_KEYS):
        router_stats = router_weight_stats(*(np.asarray(data[key])[None] for key in ROUTER_KEYS))
        router_steps = [steps[-1]]
    else:
        router_stats = None
    if router_stats is not None:
        if router_stats.shape[1:] != (6, num_layers) or len(router_stats) != len(router_steps):
            raise ValueError(f"{label}: router stats shape {router_stats.shape} for {len(router_steps)} steps")
        extra["router_stats"] = encode_array(router_stats, "<f4")
        run["router_steps"] = router_steps
    run["extra"] = sorted(extra)
    tokens_b64 = base64.b64encode(gzip.compress(stacked.astype("<u4").tobytes(), 9)).decode()
    bias_b64 = base64.b64encode(bias.astype("<f4").tobytes()).decode()
    blocks = (
        f'<script type="text/plain" id="tokens-b64-{index}">{tokens_b64}</script>\n'
        f'<script type="text/plain" id="bias-b64-{index}">{bias_b64}</script>\n'
        f'<script type="application/json" id="extra-json-{index}">{json.dumps(extra)}</script>'
    )
    return run, (num_layers, num_experts), blocks


def write_pages(
    runs: list[dict],
    blocks: list[str],
    layers_experts: set[tuple[int, int]],
    output: Path,
    titles: dict[str, str],
    subtitle: str,
    axis: dict[str, dict[str, str]],
    num_images: int | None = None,
    refresh_port: int | None = None,
    line_means: bool = False,
    windows: list[int] | None = None,
    mean_tab: bool = False,
    record_select: bool = False,
    pending: list[str] | None = None,
    default_group: str | None = None,
    run_titles: dict[str, str] | None = None,
    group_titles: dict[str, str] | None = None,
) -> None:
    if len(layers_experts) != 1:
        raise ValueError(f"runs have different [L,E]: {layers_experts}")
    num_layers, num_experts = next(iter(layers_experts))
    template = TEMPLATE.read_text()
    pages = {
        "zh": (output, template),
        "en": (output.with_name(f"{output.stem}_en{output.suffix}"), english_template(template)),
    }
    for language, (path, page_template) in pages.items():
        meta = {
            "title": titles[language],
            "subtitle": subtitle,
            "L": int(num_layers),
            "E": int(num_experts),
            "num_images": num_images,
            "axis": axis[language],
            "refresh_port": refresh_port,
            "line_means": line_means,
            "windows": windows,
            "mean_tab": mean_tab,
            "record_select": record_select,
            "runs": runs,
            "pending": pending or [],
            "default_group": default_group,
            "run_titles": run_titles or {},
            "group_titles": group_titles or {},
        }
        html = (
            page_template.replace("__TITLE__", titles[language])
            .replace("__META__", json.dumps(meta, ensure_ascii=False))
            .replace("__DATA__", "\n".join(blocks))
        )
        path.write_text(html)
        print(f"wrote {path} ({len(html) / 1e6:.1f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vio", action="append", required=True)
    parser.add_argument("--label", action="append", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--title_en", required=True)
    parser.add_argument("--subtitle", default="")
    parser.add_argument("--num_images", type=int, required=True)
    args = parser.parse_args()
    if len(args.vio) != len(args.label):
        raise ValueError(f"got {len(args.vio)} --vio but {len(args.label)} --label")

    runs, layers_experts, blocks = [], set(), []
    for index, (path, label) in enumerate(zip(args.vio, args.label)):
        run, shape, block = build_run(load_router_health(path), label, index)
        runs.append(run)
        layers_experts.add(shape)
        blocks.append(block)
    write_pages(
        runs,
        blocks,
        layers_experts,
        Path(args.output),
        {"zh": args.title, "en": args.title_en},
        args.subtitle,
        SAMPLING_AXIS,
        num_images=args.num_images,
    )


if __name__ == "__main__":
    main()

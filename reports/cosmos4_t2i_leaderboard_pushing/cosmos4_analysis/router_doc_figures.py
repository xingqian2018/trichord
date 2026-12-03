"""Static PNG figures for the inference-time router-health Google Doc, one per Conclusion bullet.

Usage:
    python router_doc_figures.py --midtrain a/vio.pt --poster20 b/vio.pt --output_dir router_doc_figures
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

BRANCHES = ("conditional", "unconditional")
BIAS_CLIP = 0.05
WARN_VIO = 4.0
BLUE = "#2166ac"
ORANGE = "#e67814"
RED = "#d62728"


def load(path: str) -> dict[str, np.ndarray]:
    data = torch.load(path, weights_only=True, map_location="cpu")
    tokens = {name: data[f"tokens_{name}"].numpy().astype(np.float64) for name in BRANCHES}
    total = sum(tokens.values())
    grad = sum(np.nan_to_num(data[f"sigmoid_grad_ratio_{name}"].numpy()) * tokens[name] for name in BRANCHES)
    return {"tokens": total, "grad": grad, "bias": data["bias"].numpy()}


def max_vio_by_layer(tokens: np.ndarray) -> np.ndarray:
    vio = tokens / (tokens.sum(-1, keepdims=True) / tokens.shape[-1]) - 1
    return vio.max(-1).mean(0)


def damping_by_layer(run: dict[str, np.ndarray]) -> np.ndarray:
    return run["grad"].sum((0, 2)) / run["tokens"].sum((0, 2))


def style(ax: plt.Axes) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)


def figure_max_vio(runs: dict[str, dict], output: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=200)
    for (label, run), color in zip(runs.items(), (BLUE, ORANGE)):
        values = max_vio_by_layer(run["tokens"])
        ax.plot(values, color=color, lw=1.6, label=f"{label} (mean {values.mean():.2f})")
    ax.axhline(WARN_VIO, color=RED, ls="--", lw=1, label=f"warning line (vio = {WARN_VIO:g})")
    ax.set_xlabel("MoE layer")
    ax.set_ylabel("MaxVio, mean over 50 steps")
    ax.set_title("Busiest-expert load per layer (CFG branches combined)")
    ax.set_xlim(0, len(values) - 1)
    ax.set_ylim(0, None)
    ax.legend(frameon=False)
    style(ax)
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)


def figure_bias_clip(runs: dict[str, dict], output: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=200)
    layers = np.arange(next(iter(runs.values()))["bias"].shape[0])
    width = 0.42
    for offset, ((label, run), color) in zip((-width / 2, width / 2), zip(runs.items(), (BLUE, ORANGE))):
        counts = (run["bias"] <= -BIAS_CLIP * (1 - 1e-3)).sum(1)
        ax.bar(layers + offset, counts, width, color=color, label=f"{label} ({counts.sum()} experts)")
    ax.set_xlabel("MoE layer")
    ax.set_ylabel(f"experts with bias at −{BIAS_CLIP:g}")
    ax.set_title(f"Experts whose balancing bias is pinned at the lower clip (−{BIAS_CLIP:g})")
    ax.set_xlim(-1, len(layers))
    ax.legend(frameon=False, loc="upper left")
    style(ax)
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)


def figure_layer(runs: dict[str, dict], layer: int, output: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=200, sharey=True)
    for ax, (label, run), color in zip(axes, runs.items(), (BLUE, ORANGE)):
        per_expert = run["tokens"][:, layer].sum(0)
        share = np.sort(per_expert / per_expert.sum())[::-1] * 100
        unused = int((per_expert == 0).sum())
        ax.bar(np.arange(len(share)), share, width=1.0, color=color)
        ax.axhline(100 / len(share), color="gray", ls=":", lw=1, label=f"uniform ({100 / len(share):.2f}%)")
        ax.set_yscale("log")
        ax.set_xlabel("expert, sorted by load")
        ax.set_title(f"{label}: {len(share) - unused} used, {unused} receive no token")
        ax.set_xlim(-1, len(share))
        ax.legend(frameon=False)
        style(ax)
    axes[0].set_ylabel("share of dispatched slots (%)")
    fig.suptitle(f"Layer {layer}: token share per expert over 1,500 prompts × 50 steps")
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)


def figure_damping(runs: dict[str, dict], output: Path) -> None:
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=200)
    ax.axvspan(-0.5, 9.5, color="gray", alpha=0.12, label="layers 0–9")
    for (label, run), color in zip(runs.items(), (BLUE, ORANGE)):
        ax.plot(damping_by_layer(run), color=color, lw=1.6, label=label)
    ax.axhline(0.25, color=RED, ls="--", lw=1, label="maximum 0.25 (s = 0.5)")
    ax.set_xlabel("MoE layer")
    ax.set_ylabel("mean s(1 − s) on dispatched slots")
    ax.set_title("Router gradient damping factor per layer")
    ax.set_xlim(-0.5, len(damping_by_layer(next(iter(runs.values())))) - 0.5)
    ax.legend(frameon=False, loc="lower left")
    style(ax)
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--midtrain", required=True)
    parser.add_argument("--poster20", required=True)
    parser.add_argument("--output_dir", default=str(Path(__file__).with_name("router_doc_figures")))
    args = parser.parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    runs = {"midtrain iter348032": load(args.midtrain), "poster20 iter20000": load(args.poster20)}
    figure_max_vio(runs, output_dir / "1_maxvio_per_layer.png")
    figure_bias_clip(runs, output_dir / "2_bias_lower_clip_per_layer.png")
    figure_layer(runs, 6, output_dir / "3_layer6_expert_load.png")
    figure_damping(runs, output_dir / "4_gradient_damping_per_layer.png")
    for path in sorted(output_dir.glob("*.png")):
        print(path)


if __name__ == "__main__":
    main()

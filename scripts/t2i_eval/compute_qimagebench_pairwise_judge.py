# -----------------------------------------------------------------------------
# Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES.
# All rights reserved.
#
# This codebase constitutes NVIDIA proprietary technology and is strictly
# confidential. Any unauthorized reproduction, distribution, or disclosure
# of this code, in whole or in part, outside NVIDIA is strictly prohibited
# without prior written consent.
#
# For inquiries regarding the use of this code in other NVIDIA proprietary
# projects, please contact Cosmos Lab at cosmoslab@exchange.nvidia.com.
# -----------------------------------------------------------------------------

import argparse
import base64
import io
import json
import math
import sys
from pathlib import Path
from typing import Any

from loguru import logger
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compute_qimagebench_free_judge import category_aspects  # noqa: E402
from projects.cosmos3.cosmos3.evaluation.text_to_image.compute_qimagebench_metric import (  # noqa: E402
    BENCHMARK_CHOICE,
    load_benchmark_rows,
)
from projects.cosmos3.cosmos3.evaluation.text_to_image.compute_unigenbench_metric import make_image_name
from projects.cosmos3.cosmos3.evaluation.text_to_image.utils import (
    GATEWAY_CONFIG,
    UnifiedGatewayVLM,
    resolve_model_string,
)
from projects.cosmos3.cosmos3.reward_service.image.qimagebench_protocol import (
    extract_json_from_response,
    prepare_judge_image,
    requested_level1_dims,
)

SYSTEM_PROMPT = "You are an expert judge of text-to-image generation quality."

USER_PROMPT_TEMPLATE = """\
# Text Prompt Used to Generate Both Images
{prompt}

# Task
Image A and Image B were generated from the same prompt. Using your own judgment, decide which image is better for each category below and overall. The listed aspects are guidance on what each category covers, not a strict rubric. Answer "tie" only when the two images are genuinely equivalent on that category.

# Categories
{categories}

# Output Format
Respond with a valid JSON object only (no markdown code blocks), with exactly these keys:
{{
{output_keys}
}}"""

VERDICTS = ("A", "B", "tie")


def image_data_url(image_path: Path) -> str:
    judge_image = prepare_judge_image(Image.open(image_path))
    buffer = io.BytesIO()
    judge_image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def build_pairwise_request(
    model_name: str, prompt: str, level1_dims: list[str], url_a: str, url_b: str
) -> dict[str, Any]:
    categories = "\n".join(f"- {d}: {', '.join(category_aspects(d))}" for d in level1_dims)
    keys = [*level1_dims, "Overall"]
    output_keys = ",\n".join(f'  "{k}": {{"winner": "A" | "B" | "tie", "reason": "<one sentence>"}}' for k in keys)
    user_text = USER_PROMPT_TEMPLATE.format(prompt=prompt, categories=categories, output_keys=output_keys)
    return {
        "model": resolve_model_string(model_name),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "# Image A"},
                    {"type": "image_url", "image_url": {"url": url_a}},
                    {"type": "text", "text": "# Image B"},
                    {"type": "image_url", "image_url": {"url": url_b}},
                    {"type": "text", "text": user_text},
                ],
            },
        ],
        "temperature": 0.0,
        "max_tokens": 32768,
        "stream": True,
    }


def parse_pairwise_output(output_text: str, keys: list[str]) -> dict[str, str] | None:
    parsed = extract_json_from_response(output_text) if output_text else None
    if not isinstance(parsed, dict):
        return None
    verdicts = {}
    for key in keys:
        entry = parsed.get(key)
        winner = entry.get("winner") if isinstance(entry, dict) else entry
        if not isinstance(winner, str):
            return None
        winner = winner.strip()
        winner = "tie" if winner.lower() == "tie" else winner.upper()
        if winner not in VERDICTS:
            return None
        verdicts[key] = winner
    return verdicts


def to_points(verdict: str, candidate_slot: str) -> float:
    if verdict == "tie":
        return 0.5
    return 1.0 if verdict == candidate_slot else 0.0


def summarize(points: list[float]) -> dict[str, float]:
    n = len(points)
    mean = sum(points) / n
    var = sum((p - mean) ** 2 for p in points) / (n - 1) if n > 1 else 0.0
    return {
        "n": n,
        "candidate_score": mean,
        "se": math.sqrt(var / n),
        "candidate_win": sum(p == 1.0 for p in points) / n,
        "baseline_win": sum(p == 0.0 for p in points) / n,
        "tie_or_split": sum(0.0 < p < 1.0 for p in points) / n,
    }


def main() -> None:
    args = parse_arguments()
    baseline_folder = Path(args.baseline_folder).expanduser().resolve()
    candidate_folder = Path(args.candidate_folder).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    benchmark_rows = load_benchmark_rows(
        BENCHMARK_CHOICE[args.benchmark_name],
        {"backend": "s3", "path_mapping": None, "s3_credential_path": args.benchmark_cred},
    )
    samples = []
    for row in benchmark_rows:
        name = make_image_name(row["index"], 0, args.extension)
        if (baseline_folder / name).exists() and (candidate_folder / name).exists():
            samples.append(
                {
                    "name": name,
                    "blend": row["blend"],
                    "prompt": row["prompt"],
                    "level1_dims": requested_level1_dims(row["dims"]),
                }
            )
    logger.info(f"Paired samples: {len(samples)}/{len(benchmark_rows)}")

    vlm = UnifiedGatewayVLM(
        gateway_configs={"nvidia": GATEWAY_CONFIG["nvidia"]},
        num_concurrency=args.num_concurrency,
        timeout=args.timeout,
    )
    verdicts: dict[str, dict[str, dict[str, str] | None]] = {s["name"]: {"cand_as_A": None, "cand_as_B": None} for s in samples}
    raw_outputs: dict[str, dict[str, str]] = {s["name"]: {} for s in samples}
    for attempt in range(args.max_retry):
        todo = [(s, order) for s in samples for order in ("cand_as_A", "cand_as_B") if verdicts[s["name"]][order] is None]
        if not todo:
            break
        for start in range(0, len(todo), args.batch_size):
            chunk = todo[start : start + args.batch_size]
            requests = []
            for s, order in chunk:
                url_c = image_data_url(candidate_folder / s["name"])
                url_b = image_data_url(baseline_folder / s["name"])
                url_a, url_second = (url_c, url_b) if order == "cand_as_A" else (url_b, url_c)
                requests.append(build_pairwise_request(args.judge_model, s["prompt"], s["level1_dims"], url_a, url_second))
            responses = vlm.query(
                requests,
                pbar_desc=f"{args.judge_model} pairwise (attempt {attempt + 1}, from {start}/{len(todo)})",
            )
            for (s, order), response in zip(chunk, responses):
                raw_outputs[s["name"]][order] = response
                verdicts[s["name"]][order] = parse_pairwise_output(response, [*s["level1_dims"], "Overall"])
    vlm.close()

    per_image = {}
    for s in samples:
        v = verdicts[s["name"]]
        if v["cand_as_A"] is None or v["cand_as_B"] is None:
            continue
        per_image[s["name"]] = {
            "blend": s["blend"],
            "points": {
                key: (to_points(v["cand_as_A"][key], "A") + to_points(v["cand_as_B"][key], "B")) / 2
                for key in [*s["level1_dims"], "Overall"]
            },
            "verdicts": v,
            "judge_outputs": raw_outputs[s["name"]],
        }

    summary: dict[str, Any] = {}
    for scope in ["all", *dict.fromkeys(s["blend"] for s in samples)]:
        rows = [r for r in per_image.values() if scope == "all" or r["blend"] == scope]
        keys = dict.fromkeys(k for r in rows for k in r["points"])
        summary[scope] = {k: summarize([r["points"][k] for r in rows if k in r["points"]]) for k in keys}

    position_a = [
        to_points(v["cand_as_A"]["Overall"], "A") for v in (r["verdicts"] for r in per_image.values())
    ] + [to_points(v["cand_as_B"]["Overall"], "A") for v in (r["verdicts"] for r in per_image.values())]
    result = {
        "judge_model": args.judge_model,
        "judge_protocol": "pairwise_both_orders",
        "baseline_folder": str(baseline_folder),
        "candidate_folder": str(candidate_folder),
        "paired_count": f"{len(per_image)}/{len(samples)}",
        "first_position_score": sum(position_a) / len(position_a) if position_a else None,
        "summary": summary,
        "breakdown": per_image,
    }
    output_path.write_text(json.dumps(result, indent=4, ensure_ascii=False), encoding="utf-8")
    overall = summary["all"]["Overall"]
    logger.info(
        f"{args.judge_model}: candidate score {overall['candidate_score']:.3f} ± {overall['se']:.3f} "
        f"(win {overall['candidate_win']:.1%}, lose {overall['baseline_win']:.1%}, tie/split {overall['tie_or_split']:.1%}) "
        f"over {overall['n']} pairs -> {output_path}"
    )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="QImageBench pairwise A/B judging of two image folders, both orders")
    parser.add_argument("--baseline_folder", type=str, required=True)
    parser.add_argument("--candidate_folder", type=str, required=True)
    parser.add_argument("--judge_model", type=str, required=True)
    parser.add_argument("--output", type=str, required=True)
    parser.add_argument("--benchmark_name", type=str, default="default", choices=list(BENCHMARK_CHOICE.keys()))
    parser.add_argument("--benchmark_cred", type=str, default="credentials/gcs.secret")
    parser.add_argument("--extension", type=str, default="png")
    parser.add_argument("--num_concurrency", type=int, default=32)
    parser.add_argument("--batch_size", type=int, default=100)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--max_retry", type=int, default=3)
    return parser.parse_args()


if __name__ == "__main__":
    main()

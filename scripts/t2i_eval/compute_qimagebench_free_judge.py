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
import re
from pathlib import Path
from typing import Any

from loguru import logger
from PIL import Image

from projects.cosmos3.cosmos3.evaluation.text_to_image.compute_qimagebench_metric import (
    BENCHMARK_CHOICE,
    compute_subset_scores,
    load_benchmark_rows,
    merge_bench_scores,
    print_stats_from_json,
    scoring_manifest_sha256,
)
from projects.cosmos3.cosmos3.evaluation.text_to_image.compute_unigenbench_metric import make_image_name
from projects.cosmos3.cosmos3.evaluation.text_to_image.utils import (
    GATEWAY_CONFIG,
    UnifiedGatewayVLM,
    resolve_model_string,
)
from projects.cosmos3.cosmos3.reward_service.image.qimagebench_protocol import (
    DIM_TO_CHECKLIST,
    extract_json_from_response,
    prepare_judge_image,
    requested_level1_dims,
)

SYSTEM_PROMPT = "You are an expert judge of text-to-image generation quality."

USER_PROMPT_TEMPLATE = """\
# Text Prompt Used to Generate the Image
{prompt}

# Task
Rate the generated image on each category below from 0 to 100 using your own judgment. The listed aspects are guidance on what each category covers, not a strict rubric. Use the full range of the scale.

# Categories
{categories}

# Output Format
Respond with a valid JSON object only (no markdown code blocks), with exactly these keys:
{{
{output_keys}
}}"""


def category_aspects(level1_dim: str) -> list[str]:
    return re.findall(r"^## (.+)$", DIM_TO_CHECKLIST[level1_dim], flags=re.MULTILINE)


def build_free_judge_request(model_name: str, prompt: str, level1_dims: list[str], image_bytes: bytes) -> dict[str, Any]:
    judge_image = prepare_judge_image(Image.open(io.BytesIO(image_bytes)))
    buffer = io.BytesIO()
    judge_image.save(buffer, format="PNG")
    image_url = "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")
    categories = "\n".join(f"- {d}: {', '.join(category_aspects(d))}" for d in level1_dims)
    output_keys = ",\n".join(f'  "{d}": {{"score": <0-100>, "reason": "<one sentence>"}}' for d in level1_dims)
    user_text = USER_PROMPT_TEMPLATE.format(prompt=prompt, categories=categories, output_keys=output_keys)
    return {
        "model": resolve_model_string(model_name),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": image_url}},
                    {"type": "text", "text": user_text},
                ],
            },
        ],
        "temperature": 0.0,
        "max_tokens": 32768,
        "stream": True,
    }


def parse_free_judge_output(output_text: str, level1_dims: list[str]) -> dict[str, Any]:
    parsed = extract_json_from_response(output_text) if output_text else None
    level1: dict[str, float] = {}
    reasons: dict[str, str] = {}
    parse_failures = []
    for level1_dim in level1_dims:
        entry = parsed.get(level1_dim) if isinstance(parsed, dict) else None
        raw = entry.get("score") if isinstance(entry, dict) else entry
        try:
            score = float(raw)
        except (TypeError, ValueError):
            parse_failures.append(level1_dim)
            continue
        if not 0.0 <= score <= 100.0:
            parse_failures.append(level1_dim)
            continue
        level1[level1_dim] = score
        if isinstance(entry, dict) and isinstance(entry.get("reason"), str):
            reasons[level1_dim] = entry["reason"]
    failed = bool(parse_failures) or not level1
    return {
        "status": "failed" if failed else "ok",
        "score": None if failed else sum(level1.values()) / len(level1),
        "level1": level1,
        "level2": {},
        "reasons": reasons,
        "parse_failures": parse_failures,
        "judge_output": output_text,
    }


def main() -> None:
    args = parse_arguments()
    input_folder = Path(args.input_folder).expanduser().resolve()
    result_path = input_folder / f"qimagebench_result_{args.signature}.json"
    if result_path.exists() and not args.force_rescore:
        logger.info(f"Found existing results at {result_path}, skipping scoring")
        print_stats_from_json(json.loads(result_path.read_text()), args.input_folder, str(result_path))
        return

    benchmark_path = BENCHMARK_CHOICE[args.benchmark_name]
    benchmark_rows = load_benchmark_rows(
        benchmark_path, {"backend": "s3", "path_mapping": None, "s3_credential_path": args.benchmark_cred}
    )
    image_names = {row["index"]: make_image_name(row["index"], 0, args.extension) for row in benchmark_rows}
    samples = []
    for row in benchmark_rows:
        image_path = input_folder / image_names[row["index"]]
        if image_path.exists():
            samples.append(
                {
                    "name": image_names[row["index"]],
                    "image_path": image_path,
                    "prompt": row["prompt"],
                    "level1_dims": requested_level1_dims(row["dims"]),
                }
            )
    logger.info(f"Total samples: {len(samples)}/{len(benchmark_rows)}")

    vlm = UnifiedGatewayVLM(
        gateway_configs={"nvidia": GATEWAY_CONFIG["nvidia"]},
        num_concurrency=args.num_concurrency,
        timeout=args.timeout,
    )
    image_results: dict[str, dict[str, Any]] = {}
    todo = samples
    for attempt in range(args.max_retry):
        if not todo:
            break
        responses = []
        for start in range(0, len(todo), args.batch_size):
            requests = [
                build_free_judge_request(args.judge_model, s["prompt"], s["level1_dims"], s["image_path"].read_bytes())
                for s in todo[start : start + args.batch_size]
            ]
            responses.extend(
                vlm.query(
                    requests,
                    pbar_desc=f"{args.judge_model} free judging (attempt {attempt + 1}, from {start}/{len(todo)})",
                )
            )
        retry = []
        for s, response in zip(todo, responses):
            result = parse_free_judge_output(response, s["level1_dims"])
            if s["name"] not in image_results or image_results[s["name"]]["status"] == "failed":
                image_results[s["name"]] = result
            if result["status"] == "failed":
                retry.append(s)
        todo = retry
    vlm.close()

    image_results = {k: image_results[k] for k in sorted(image_results)}
    subsets = compute_subset_scores(image_results, benchmark_rows, image_names)
    blend_benches = [subsets[blend] for blend in dict.fromkeys(row["blend"] for row in benchmark_rows)]
    score_final = {
        "bench": merge_bench_scores(blend_benches),
        "subsets": subsets,
        "judge_model": args.judge_model,
        "judge_protocol": "free_0_100",
        "benchmark_name": args.benchmark_name,
        "scoring_prompt_uri": benchmark_path,
        "scoring_prompt_sha256": scoring_manifest_sha256(benchmark_rows),
        "success_count": f"{len(image_results)}/{len(benchmark_rows)}",
        "failed_status_count": sum(1 for r in image_results.values() if r["status"] == "failed"),
        "breakdown": image_results,
    }
    result_path.write_text(json.dumps(score_final, indent=4, ensure_ascii=False), encoding="utf-8")
    print_stats_from_json(score_final, args.input_folder, str(result_path))


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="QImageBench with an LLM judge scoring each L1 category freely 0-100")
    parser.add_argument("--input_folder", type=str, required=True)
    parser.add_argument("--judge_model", type=str, required=True)
    parser.add_argument("--signature", type=str, required=True)
    parser.add_argument("--benchmark_name", type=str, default="default", choices=list(BENCHMARK_CHOICE.keys()))
    parser.add_argument("--benchmark_cred", type=str, default="credentials/gcs.secret")
    parser.add_argument("--extension", type=str, default="png")
    parser.add_argument("--num_concurrency", type=int, default=32)
    parser.add_argument("--batch_size", type=int, default=200)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--max_retry", type=int, default=3)
    parser.add_argument("--force_rescore", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    main()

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

"""Pairwise (A-B) QImageBench win rate with the Q-Judger and the official checklists.

Judge stage (one process per GPU, vLLM container):
    CUDA_VISIBLE_DEVICES=0 python compute_qimage_winrate.py judge \
        --manifest arena1000.json cosmos500.json --stride 5 \
        --image_dir_a <ours> --image_dir_b <baseline> --output_dir <out> --shard_index 0 --num_shards 4

Report stage (any python):
    python compute_qimage_winrate.py report --manifest ... --stride 5 --output_dir <out> \
        --abs_result_a <ours>/qimagebench_result.json --abs_result_b <baseline>/qimagebench_result.json

Modes (--mode, shared by both stages):
    itemized: per L1 dimension, the judge picks A/B/tie/N/A for every checklist item; items are
              averaged L3 -> L2 -> L1 -> total exactly like the absolute score.
    holistic: one call per pair; the checklists of the row's dimensions are given only as
              considerations and the judge returns a single overall A/B/tie.

Every pair is judged twice (per L1 dimension in itemized mode), once with each image in position A,
so the position bias can be measured and averaged out.
"""

import argparse
import json
import math
from pathlib import Path
from typing import Any, Optional

from PIL import Image

from projects.cosmos3.cosmos3.reward_service.image.qimagebench_protocol import (
    CHECKLIST_L3_TO_L2,
    DIM_TO_CHECKLIST,
    JUDGE_CHAT_TEMPLATE_KWARGS,
    JUDGE_SAMPLING_PARAMS,
    LEVEL1_DIMS,
    L3_RENAME,
    extract_json_from_response,
    prepare_judge_image,
    requested_level1_dims,
)

PAIRWISE_SYSTEM_PROMPT = (
    "You are an expert evaluator for text-to-image (T2I) generation quality. "
    "Given two images (Image A and Image B) generated from the same text prompt, you compare them "
    "on specific quality criteria using a structured checklist."
)

PAIRWISE_USER_PROMPT_TEMPLATE = """\
# Text Prompt Used to Generate the Images
{prompt}

# Image A
<image>

# Image B
<image>

# Evaluation Dimension
{level1_dim}

# Comparison Rules
- **A**: Image A is better on this criterion.
- **B**: Image B is better on this criterion.
- **tie**: Both images are equally good or equally flawed on this criterion.
- **N/A**: This criterion does not apply to this prompt.

# Evaluation Checklist
{format_checklist}

# Output Format
Respond with a valid JSON object only (no markdown code blocks):
{{
  "{{level2_dim}}": {{
    "{{level3_dim}}": {{"winner": "A"|"B"|"tie"}},
    "{{level3_dim}}": {{"winner": "N/A"}}
  }}
}}"""

HOLISTIC_SYSTEM_PROMPT = (
    "You are an expert evaluator for text-to-image (T2I) generation quality. "
    "Given two images (Image A and Image B) generated from the same text prompt, you decide which "
    "image is better overall."
)

HOLISTIC_USER_PROMPT_TEMPLATE = """\
# Text Prompt Used to Generate the Images
{prompt}

# Image A
<image>

# Image B
<image>

# What to Consider
Judge the two images as a whole. The checklists below describe what matters for this prompt. \
Use them as considerations when forming one overall judgment; do not score them item by item.

{considerations}

# Decision Rules
- **A**: Image A is better overall.
- **B**: Image B is better overall.
- **tie**: Neither image is better overall.

# Output Format
Respond with a valid JSON object only (no markdown code blocks):
{{"winner": "A"|"B"|"tie"}}"""

HOLISTIC_DIM = "Holistic"
IMAGE_PLACEHOLDER = "<image>"
PAIRWISE_MAX_TOKENS = 8192
PAIRWISE_MAX_MODEL_LEN = 16384
ORDERS = (("a", "b"), ("b", "a"))
WINNER_VALUE = {"A": 1.0, "B": -1.0, "TIE": 0.0}


def load_rows(manifest_paths: list[Path], stride: int) -> list[dict[str, Any]]:
    rows = []
    for path in manifest_paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        entries = data["benchmark"] if isinstance(data, dict) else data
        blend = path.stem
        rows.extend(
            {"id": str(entry["id"]), "prompt": entry["prompt"], "dims": entry["dims"], "blend": blend}
            for entry in entries
        )
    return rows[::stride]


def find_image(image_dir: Path, row_id: str) -> Path:
    for extension in ("png", "webp", "jpg", "jpeg"):
        path = image_dir / f"{row_id}_0.{extension}"
        if path.exists():
            return path
    raise FileNotFoundError(f"No image for {row_id} under {image_dir}")


def two_image_messages(
    system_prompt: str, user_text: str, image_first: Image.Image, image_second: Image.Image
) -> list[dict[str, Any]]:
    text_before, text_between, text_after = user_text.split(IMAGE_PLACEHOLDER)
    return [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": text_before},
                {"type": "image_pil", "image_pil": image_first},
                {"type": "text", "text": text_between},
                {"type": "image_pil", "image_pil": image_second},
                {"type": "text", "text": text_after},
            ],
        },
    ]


def build_pairwise_messages(
    prompt: str, level1_dim: str, image_first: Image.Image, image_second: Image.Image
) -> list[dict[str, Any]]:
    user_text = PAIRWISE_USER_PROMPT_TEMPLATE.format(
        prompt=prompt, level1_dim=level1_dim, format_checklist=DIM_TO_CHECKLIST[level1_dim]
    )
    return two_image_messages(PAIRWISE_SYSTEM_PROMPT, user_text, image_first, image_second)


def build_holistic_messages(
    prompt: str, level1_dims: list[str], image_first: Image.Image, image_second: Image.Image
) -> list[dict[str, Any]]:
    considerations = "\n\n".join(f"[{dim}]\n{DIM_TO_CHECKLIST[dim]}" for dim in level1_dims)
    user_text = HOLISTIC_USER_PROMPT_TEMPLATE.format(prompt=prompt, considerations=considerations)
    return two_image_messages(HOLISTIC_SYSTEM_PROMPT, user_text, image_first, image_second)


def parse_holistic_output(output_text: str) -> Optional[dict[str, dict[str, Optional[float]]]]:
    raw = extract_json_from_response(output_text)
    if not isinstance(raw, dict):
        return None
    value = WINNER_VALUE.get(str(raw.get("winner")).strip().upper())
    if value is None:
        return None
    return {HOLISTIC_DIM: {HOLISTIC_DIM: value}}


def parse_pairwise_output(output_text: str, level1_dim: str) -> Optional[dict[str, dict[str, Optional[float]]]]:
    raw = extract_json_from_response(output_text)
    if not isinstance(raw, dict) or not raw:
        return None
    mapping = CHECKLIST_L3_TO_L2.get(level1_dim, {})
    rename = L3_RENAME.get(level1_dim, {})
    first_value = next(iter(raw.values()))
    flat_items = raw.items() if isinstance(first_value, dict) and "winner" in first_value else [
        item for l3_dict in raw.values() if isinstance(l3_dict, dict) for item in l3_dict.items()
    ]
    result: dict[str, dict[str, Optional[float]]] = {}
    for l3_name, winner_obj in flat_items:
        l3_name = rename.get(l3_name, l3_name)
        winner = winner_obj.get("winner") if isinstance(winner_obj, dict) else winner_obj
        value = WINNER_VALUE.get(str(winner).strip().upper()) if winner is not None else None
        result.setdefault(mapping.get(l3_name, l3_name), {})[l3_name] = value
    return result


def mean_non_none(values: list[Optional[float]]) -> Optional[float]:
    valid = [v for v in values if v is not None]
    return sum(valid) / len(valid) if valid else None


def level1_preference(parsed: dict[str, dict[str, Optional[float]]]) -> Optional[float]:
    return mean_non_none([mean_non_none(list(l3.values())) for l3 in parsed.values()])


def run_judge(args: argparse.Namespace) -> None:
    from vllm import LLM, SamplingParams

    rows = load_rows(args.manifest, args.stride)[args.shard_index :: args.num_shards]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    out_path = args.output_dir / f"{args.mode}_shard{args.shard_index:02d}.jsonl"
    done = set()
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record["parsed"] is not None:
                done.add((record["id"], record["first"], record["dim"]))

    tasks = []
    for row in rows:
        images = {
            "a": prepare_judge_image(Image.open(find_image(args.image_dir_a, row["id"]))),
            "b": prepare_judge_image(Image.open(find_image(args.image_dir_b, row["id"]))),
        }
        level1_dims = requested_level1_dims(row["dims"])
        for first, second in ORDERS:
            if args.mode == "holistic":
                if (row["id"], first, HOLISTIC_DIM) not in done:
                    messages = build_holistic_messages(row["prompt"], level1_dims, images[first], images[second])
                    tasks.append(({"id": row["id"], "first": first, "dim": HOLISTIC_DIM}, messages))
                continue
            for level1_dim in level1_dims:
                if (row["id"], first, level1_dim) in done:
                    continue
                messages = build_pairwise_messages(row["prompt"], level1_dim, images[first], images[second])
                tasks.append(({"id": row["id"], "first": first, "dim": level1_dim}, messages))
    print(f"[shard {args.shard_index}/{args.num_shards}] rows={len(rows)} todo_requests={len(tasks)}", flush=True)
    if not tasks:
        return

    llm = LLM(
        model=str(args.model),
        max_model_len=PAIRWISE_MAX_MODEL_LEN,
        gpu_memory_utilization=0.9,
        limit_mm_per_prompt={"image": 2},
        seed=JUDGE_SAMPLING_PARAMS["seed"],
    )
    sampling = SamplingParams(**{**JUDGE_SAMPLING_PARAMS, "max_tokens": PAIRWISE_MAX_TOKENS})
    for start in range(0, len(tasks), args.batch_size):
        chunk = tasks[start : start + args.batch_size]
        outputs = llm.chat(
            [messages for _, messages in chunk],
            sampling_params=sampling,
            chat_template_kwargs=JUDGE_CHAT_TEMPLATE_KWARGS,
            use_tqdm=True,
        )
        with out_path.open("a", encoding="utf-8") as handle:
            for (meta, _), output in zip(chunk, outputs):
                text = output.outputs[0].text
                record = {
                    **meta,
                    "parsed": (
                        parse_holistic_output(text)
                        if args.mode == "holistic"
                        else parse_pairwise_output(text, meta["dim"])
                    ),
                    "finish_reason": output.outputs[0].finish_reason,
                    "output": text,
                }
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(f"[shard {args.shard_index}] wrote {min(start + args.batch_size, len(tasks))}/{len(tasks)}", flush=True)


def sign(value: Optional[float]) -> Optional[int]:
    if value is None:
        return None
    return 0 if abs(value) < 1e-9 else (1 if value > 0 else -1)


def tally(signs: list[int]) -> str:
    n = len(signs)
    if n == 0:
        return "n=0"
    win, tie, loss = signs.count(1), signs.count(0), signs.count(-1)
    decided = win + loss
    p_value = math.erfc(abs(win - loss) / math.sqrt(decided) / math.sqrt(2)) if decided else 1.0
    return (
        f"n={n:4d}  win={win:4d} tie={tie:4d} loss={loss:4d}  "
        f"winrate={(win + 0.5 * tie) / n * 100:5.1f}%  p(sign)={p_value:.1e}"
    )


def load_absolute(path: Optional[Path]) -> dict[str, dict[str, Any]]:
    if path is None:
        return {}
    breakdown = json.loads(path.read_text(encoding="utf-8"))["breakdown"]
    return {name.rsplit("_", 1)[0]: value for name, value in breakdown.items() if value.get("status") == "ok"}


def run_report(args: argparse.Namespace) -> None:
    rows = load_rows(args.manifest, args.stride)
    blend_of = {row["id"]: row["blend"] for row in rows}
    records: dict[tuple[str, str, str], dict[str, Any]] = {}
    total_lines = truncated = unparsed = 0
    for path in sorted(args.output_dir.glob(f"{args.mode}_shard*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            total_lines += 1
            truncated += record["finish_reason"] == "length"
            if record["parsed"] is None:
                unparsed += 1
                continue
            records[(record["id"], record["first"], record["dim"])] = record

    pref: dict[tuple[str, str, str], Optional[float]] = {}
    for (row_id, first, dim), record in records.items():
        value = level1_preference(record["parsed"])
        pref[(row_id, first, dim)] = None if value is None else (value if first == "a" else -value)

    abs_a, abs_b = load_absolute(args.abs_result_a), load_absolute(args.abs_result_b)
    print(f"requests={total_lines} unparsed={unparsed} truncated={truncated} prompts={len(rows)}")
    print(f"mode={args.mode}  perspective: A={args.name_a}  vs  B={args.name_b}  (win = {args.name_a} better)\n")
    judged_dims = (*LEVEL1_DIMS, HOLISTIC_DIM)

    for subset in ["overall", *dict.fromkeys(blend_of.values())]:
        ids = [row["id"] for row in rows if subset == "overall" or row["blend"] == subset]
        print(f"===== {subset} =====")
        for dim in ["TOTAL", *LEVEL1_DIMS]:
            pair_signs, pos_agree, pos_total, abs_signs, agree = [], 0, 0, [], 0
            first_a_wins = []
            for row_id in ids:
                dims = (
                    [d for d in judged_dims if (row_id, "a", d) in pref or (row_id, "b", d) in pref]
                    if dim == "TOTAL"
                    else [dim]
                )
                per_order = {}
                for first in ("a", "b"):
                    values = [pref.get((row_id, first, d)) for d in dims]
                    if dims and all((row_id, first, d) in pref for d in dims):
                        per_order[first] = mean_non_none(values)
                if len(per_order) < 2 or None in per_order.values():
                    continue
                s_a, s_b = sign(per_order["a"]), sign(per_order["b"])
                pos_total += 1
                pos_agree += s_a == s_b
                first_a_wins.extend([s_a, -s_b])
                pair_sign = sign((per_order["a"] + per_order["b"]) / 2)
                pair_signs.append(pair_sign)
                if row_id in abs_a and row_id in abs_b:
                    if dim == "TOTAL":
                        abs_diff = abs_a[row_id]["score"] - abs_b[row_id]["score"]
                    else:
                        va, vb = abs_a[row_id]["level1"].get(dim), abs_b[row_id]["level1"].get(dim)
                        abs_diff = None if va is None or vb is None else va - vb
                    abs_sign = sign(abs_diff)
                    if abs_sign is not None:
                        abs_signs.append(abs_sign)
                        agree += abs_sign == pair_sign
            if not pair_signs:
                continue
            print(f"  {dim:<20} pairwise  {tally(pair_signs)}")
            if abs_signs:
                print(f"  {'':<20} absolute  {tally(abs_signs)}   sign agreement={agree / len(abs_signs) * 100:5.1f}%")
            first_wins = [s for s in first_a_wins if s != 0]
            first_rate = sum(s > 0 for s in first_wins) / len(first_wins) * 100 if first_wins else float("nan")
            print(
                f"  {'':<20} position  consistent={pos_agree / pos_total * 100:5.1f}%  "
                f"first-shown image wins={first_rate:5.1f}% of decided single-order calls"
            )
        print()


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pairwise QImageBench win rate with the Q-Judger")
    parser.add_argument("stage", choices=["judge", "report"])
    parser.add_argument("--mode", choices=["itemized", "holistic"], default="itemized")
    parser.add_argument("--manifest", type=Path, nargs="+", required=True)
    parser.add_argument("--stride", type=int, default=5)
    parser.add_argument("--output_dir", type=Path, required=True)
    parser.add_argument("--image_dir_a", type=Path)
    parser.add_argument("--image_dir_b", type=Path)
    parser.add_argument("--name_a", type=str, default="A")
    parser.add_argument("--name_b", type=str, default="B")
    parser.add_argument("--model", type=Path)
    parser.add_argument("--shard_index", type=int, default=0)
    parser.add_argument("--num_shards", type=int, default=1)
    parser.add_argument("--batch_size", type=int, default=128)
    parser.add_argument("--abs_result_a", type=Path)
    parser.add_argument("--abs_result_b", type=Path)
    args = parser.parse_args()
    if args.stage == "judge" and (args.image_dir_a is None or args.image_dir_b is None or args.model is None):
        parser.error("judge needs --image_dir_a, --image_dir_b and --model")
    return args


def main() -> None:
    args = parse_arguments()
    if args.stage == "judge":
        run_judge(args)
    else:
        run_report(args)


if __name__ == "__main__":
    main()

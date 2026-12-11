r"""
Posters v3zh = posters v3 in Simplified Chinese (tool/poster_generation_v3zh.py):
- system prompt prompt/poster_generation_v3zh.md: all copy in idiomatic Simplified Chinese (Latin letters only for brands,
  units and numbers), Chinese display and text fonts from Google Fonts (Ma Shan Zheng, Zhi Mang Xing, Liu Jian Mao Cao,
  Long Cang, ZCOOL KuaiLe, ZCOOL QingKe HuangYou, ZCOOL XiaoWei, Noto Sans SC, Noto Serif SC; Chinese system fonts are
  not installed and fall back to WenQuanYi Zen Hei), explicit line breaks with no lone character on a line, larger
  minimum text sizes than v3 (headline 8%, body 3.2%, anything 2.5% of the shorter canvas side), no text or characters
  inside the Cosmos3 images;
- critic prompt prompt/poster_visual_critic_v3zh.md: small text, wrong or garbled characters, stray English, bad line
  breaks and Chinese display type are checked;
- the topic message asks for Simplified Chinese; tools, 2K renders, seven aspect ratios and Cosmos3-Super-Text2Image
  images (c3_serve) as v3.
The render node needs internet access to fonts.googleapis.com / fonts.gstatic.com.
Launch with C3_ENDPOINTS=$(cat $RUN/c3_serve/broker_url)/v1 and no C3_SERVED_NAME, then
    python3 script/run_poster_generation_v3zh.py --model kimi-k3@k3slurm --prompt_preset poster_generation_v3zh \
        --output s3://nv-00-10206-vfm/debug/xingqianx/agentic_data/poster_generation_v3zh_kimik3_cosmos3upsampled_kimik3 \
        --aspect_ratio random --reasoning_effort random --max_samples_per_process 625
"""

import os
import random
import sys
import time
import traceback
import uuid
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gateway_kimik3_fallback  # noqa: E402

gateway_kimik3_fallback.install()

from loguru import logger  # noqa: E402
from run_poster_generation import MODEL_DEFAULT, PROGRESS_EVERY, PROMPT_DIR, RANDOM, RANK, WORLD_SIZE, parse_args  # noqa: E402
from taxonomy.helper import Taxonomy  # noqa: E402
from tool.poster_generation_v3zh import TOPIC_MESSAGE_TEMPLATE_ZH, poster_generation_v3zh  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from utils.gateway import random_reasoning_effort  # noqa: E402


def main() -> None:
    aspect_ratios = list(poster_generation_v3zh.aspect_ratio_to_size)
    args = parse_args(aspect_ratios)
    if RANK != 0:
        logger.remove()
        logger.add(sys.stderr, filter=lambda record: record["extra"].get("progress", False))
    system_prompt = (PROMPT_DIR / f"{args.prompt_preset}.md").read_text().strip()
    taxonomy = Taxonomy()
    total = args.max_samples_per_process if args.max_samples_per_process > 0 else "inf"

    sample = 0
    generated = 0
    while args.max_samples_per_process <= 0 or sample < args.max_samples_per_process:
        topic = taxonomy.random_get_one_topic()
        aspect_ratio = random.choice(aspect_ratios) if args.aspect_ratio == RANDOM else args.aspect_ratio
        if args.reasoning_effort == MODEL_DEFAULT:
            reasoning_effort = None
        elif args.reasoning_effort == RANDOM:
            reasoning_effort = random_reasoning_effort(args.model)
        else:
            reasoning_effort = args.reasoning_effort

        run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
        agent = poster_generation_v3zh(model_name=args.model, system_prompt=system_prompt, reasoning_effort=reasoning_effort)

        started = time.time()
        try:
            agent.run({"prompt": TOPIC_MESSAGE_TEMPLATE_ZH.format(topic=topic), "aspect_ratio": aspect_ratio})
            agent.save_history(os.path.join(args.output, run_id))
            logger.info(f"rank {RANK}/{WORLD_SIZE} sample {sample} done in {time.time() - started:.1f}s | {aspect_ratio} | {topic}")
            generated += 1
        except Exception as e:
            logger.warning(f"rank {RANK}/{WORLD_SIZE} sample {sample} run {run_id} failed: {type(e).__name__}: {e}\n{traceback.format_exc()}")
            time.sleep(1)
        agent.close()
        del agent
        sample += 1
        if sample % PROGRESS_EVERY == 0:
            logger.bind(progress=True).info(f"rank {RANK}/{WORLD_SIZE} generated {generated}/{total} ({sample - generated} failed)")


if __name__ == "__main__":
    main()

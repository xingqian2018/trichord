import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tool.agent import Agent  # noqa: E402
from tool.poster_generation_v1p2 import K3SLURM_MODEL_NAME  # noqa: E402
from tool.poster_generation_v1p3 import CRITIC_NUM_MAX_RETRY, CRITIC_TIMEOUT  # noqa: E402
from tool.poster_generation_v3 import poster_generation_v3, poster_visual_critic_v3  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from utils.aspect_ratio import ASPECT_RATIOS  # noqa: E402

PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompt"
CRITIC_SYSTEM_PROMPT_V3ZH = (PROMPT_DIR / "poster_visual_critic_v3zh.md").read_text().strip()
TOPIC_MESSAGE_TEMPLATE_ZH = "Please generate a poster with the following topic. All text on the poster must be in Simplified Chinese.\n{topic}"


class poster_visual_critic_v3zh(poster_visual_critic_v3):
    """v3 critic (schema name poster_visual_critic, Slurm-hosted Kimi-K3) with a review prompt for Chinese posters: wrong
    or garbled characters, line breaks, stray English and Chinese display type (prompt/poster_visual_critic_v3zh.md)."""

    def __init__(self, model_name: str = K3SLURM_MODEL_NAME, **kwargs: Any):
        Agent.__init__(
            self,
            model_name,
            CRITIC_SYSTEM_PROMPT_V3ZH,
            temperature=0.0,
            num_max_retry=CRITIC_NUM_MAX_RETRY,
            timeout=CRITIC_TIMEOUT,
            **kwargs,
        )


class poster_generation_v3zh(poster_generation_v3):
    """Posters v3 in Simplified Chinese: same tools, renders, aspect ratios and Cosmos3 images as v3, with a system prompt
    for Chinese copy, Chinese Google Fonts and line breaks (prompt/poster_generation_v3zh.md) and the Chinese critic."""

    tool_registry_classes = [
        cls if cls is not poster_visual_critic_v3 else poster_visual_critic_v3zh for cls in poster_generation_v3.tool_registry_classes
    ]
    schema = {**poster_generation_v3.schema, "function": {**poster_generation_v3.schema["function"]}}
    schema["function"]["parameters"] = {**schema["function"]["parameters"], "properties": {**schema["function"]["parameters"]["properties"]}}
    schema["function"]["parameters"]["properties"]["prompt"] = {
        **schema["function"]["parameters"]["properties"]["prompt"],
        "description": "The brief: subject, audience, tone, required text, and the target aspect ratio ("
        + ", ".join(ASPECT_RATIOS)
        + "); all poster text is written in Simplified Chinese",
    }

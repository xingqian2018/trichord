import html
import json
import os.path as osp
import re
import sys
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tool.agent import Agent  # noqa: E402
from tool.tool import Tool, ToolCallError  # noqa: E402

DEFAULT_MODEL_NAME = "kimi-k3.1-pro@nvidia"
DEFAULT_REASONING_EFFORT = "max"
PROMPT_VERSION = "alttext_upsampling_v2"
PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompt"
RELEVANCE_SYSTEM_PROMPT = (PROMPT_DIR / "alttext_relevance_v2.md").read_text().strip()
RECAPTION_SYSTEM_PROMPT = (PROMPT_DIR / "alttext_recaption_v1.md").read_text().strip()
MAX_TOKENS = 32768
MAX_STEPS = 4
MIN_ADDED_CHARS = 12
TEMPLATE_OPENERS = (
    "the image shows", "the image depicts", "the image features", "this image shows", "this image depicts", "this image features",
    "the photo shows", "this photo shows", "the photo features", "the picture shows", "this picture shows", "in this image",
    "in this picture", "in this photo", "in the image", "the image is", "this is an image", "an image of", "a photo of", "pictured here",
)
HEDGE_PHRASES = ("associated with", "related to", "linked to", "connected to", "appears to be", "possibly", "presumably")
JOINER_DASHES = ("\u2014", "\u2013")
GLOSS_PATTERN = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af][\u201d\"\u300d]?\s*\([^)]*[A-Za-z][^)]*\)|\([^)]*[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af][^)]*\)")
MIN_ENGLISH_WORD_RETENTION = 0.4
WORD_PATTERN = re.compile(r"[a-z0-9]+")
NUMBER_PATTERN = re.compile(r"\d+")
CJK_PATTERN = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af]")
LATIN_PATTERN = re.compile(r"[A-Za-z]")


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def script_family(text: str) -> Optional[str]:
    cjk = len(CJK_PATTERN.findall(text))
    latin = len(LATIN_PATTERN.findall(text))
    if cjk + latin == 0:
        return None
    return "cjk" if cjk >= latin else "latin"


def nudge_message(function_name: str) -> str:
    return f"You replied with text. Call {function_name} now through a function call; do not write the call as text."


def alt_text_message(alt_text: str) -> str:
    return "Alt text (between the markers):\n<<<ALT\n" + alt_text + "\nALT>>>"


class submit_relevance(Tool):
    schema = {
        "type": "function",
        "function": {
            "name": "submit_relevance",
            "description": "Submit whether the alt text refers to what the image shows.",
            "parameters": {
                "type": "object",
                "properties": {
                    "relevant": {"type": "boolean", "description": "true when a substantive part of the alt text refers to what the image shows"},
                    "evidence": {"type": "string", "description": "One short English sentence: the matching alt-text element and what it matches in the image, or why nothing matches"},
                },
                "required": ["relevant", "evidence"],
            },
        },
    }
    allow_parallel_calls = False

    def __init__(self):
        super().__init__()
        self.output: Optional[dict[str, Any]] = None

    def run_core(self, args: dict[str, Any]) -> str:
        relevant = args.get("relevant")
        if isinstance(relevant, str) and relevant.lower() in ("true", "false"):
            relevant = relevant.lower() == "true"
        evidence = args.get("evidence")
        found = []
        if not isinstance(relevant, bool):
            found.append("relevant must be a boolean")
        if not isinstance(evidence, str) or not evidence.strip():
            found.append("evidence must be a non-empty sentence")
        if found:
            raise ToolCallError("submit_relevance rejected the submission: " + "; ".join(found) + ". Fix it and call submit_relevance again.")
        self.output = {"relevant": relevant, "evidence": normalize_space(evidence)}
        return "submit_relevance accepted the submission"


class submit_recaption(Tool):
    schema = {
        "type": "function",
        "function": {
            "name": "submit_recaption",
            "description": "Submit the recaptioned alt text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "alt_text_recaption": {"type": "string", "description": "The alt text lightly converted to English with all its information kept, enriched with what the image shows"},
                },
                "required": ["alt_text_recaption"],
            },
        },
    }
    allow_parallel_calls = False

    def __init__(self):
        super().__init__()
        self.original: str = ""
        self.output: Optional[dict[str, Any]] = None

    def problems(self, recaption: Any) -> list[str]:
        if not isinstance(recaption, str) or not recaption.strip():
            return ["alt_text_recaption must be a non-empty string"]
        found = []
        original = normalize_space(html.unescape(self.original))
        recaption = normalize_space(html.unescape(recaption))
        if len(recaption) < len(original) + MIN_ADDED_CHARS:
            found.append("alt_text_recaption barely adds anything; enrich it with what the image shows")
        missing_numbers = sorted(set(NUMBER_PATTERN.findall(original)) - set(NUMBER_PATTERN.findall(recaption)))
        if missing_numbers:
            found.append(f"alt_text_recaption dropped numbers from the alt text: {missing_numbers}; keep every model number, size, price and date")
        if script_family(original) == "latin":
            original_words = WORD_PATTERN.findall(original.lower())
            recaption_words = set(WORD_PATTERN.findall(recaption.lower()))
            if original_words:
                kept = sum(word in recaption_words for word in original_words) / len(original_words)
                if kept < MIN_ENGLISH_WORD_RETENTION:
                    found.append(f"alt_text_recaption keeps only {kept:.0%} of the alt text's words; this is a light conversion, so keep its wording, names and keywords and build on them")
        if script_family(recaption) == "cjk":
            found.append("the main body of alt_text_recaption must be English; only names and quoted image text may stay in their own script")
        dashes = [d for d in JOINER_DASHES if d in recaption and d not in original]
        if dashes:
            found.append("do not use em or en dashes to glue the alt text to a description; rewrite it as one coherent passage with the alt text's information woven into the sentences")
        glosses = [g.group(0) for g in GLOSS_PATTERN.finditer(recaption) if g.group(0) not in original]
        if glosses:
            found.append(f"do not add translations, pinyin or romanization in parentheses ({glosses[:3]}); keep non-English text as is, embedded in the English sentence")
        lowered = recaption.lower()
        opener = next((p for p in TEMPLATE_OPENERS if lowered.startswith(p) or f". {p}" in lowered or f", {p}" in lowered), None)
        if opener:
            found.append(f"alt_text_recaption uses the stock caption phrase {opener!r}; write in the alt text's own voice instead")
        original_lowered = original.lower()
        hedges = [p for p in HEDGE_PHRASES if re.search(rf"\b{p}\b", lowered) and p not in original_lowered]
        if hedges:
            found.append(f"do not hedge with {hedges}; the alt text belongs to the image, so state its information plainly as part of the scene")
        return found

    def run_core(self, args: dict[str, Any]) -> str:
        recaption = args.get("alt_text_recaption", "")
        found = self.problems(recaption)
        if found:
            raise ToolCallError("submit_recaption rejected the submission: " + "; ".join(found) + ". Fix it and call submit_recaption again.")
        self.output = {"alt_text_recaption": recaption.strip()}
        return "submit_recaption accepted the submission"


class submit_agent(Agent):
    submit_class: type[Tool] = Tool

    def __init__(self, model_name: str, system_prompt: str, **kwargs: Any):
        super().__init__(model_name, system_prompt, tool_registry=[type(self).submit_class], max_tokens=MAX_TOKENS, **kwargs)

    def submit_tool(self) -> Tool:
        return self.tool_instances[type(self).submit_class.schema["function"]["name"]]

    def build_request(self) -> dict[str, Any]:
        return {**super().build_request(), "tool_choice": "required"}

    def prepare(self, alt_text: str) -> None:
        pass

    def run_core(self, args: dict[str, Any]) -> str:
        self.prepare(args["alt_text"])
        self.add_user_message(alt_text_message(args["alt_text"]), image_urls=[args["image_url"]])
        function_name = type(self).submit_class.schema["function"]["name"]
        for _ in range(MAX_STEPS):
            finish_reason = self.step()
            if finish_reason == "tool_calls":
                self.execute_tool_calls()
            else:
                self.add_user_message(nudge_message(function_name))
            if self.submit_tool().output is not None:
                return json.dumps(self.submit_tool().output, ensure_ascii=False)
        raise RuntimeError(f"{self.model_name} gave no valid {function_name} within {MAX_STEPS} steps")


class alttext_relevance_judge(submit_agent):
    submit_class = submit_relevance

    def __init__(self, model_name: str = DEFAULT_MODEL_NAME, system_prompt: str = RELEVANCE_SYSTEM_PROMPT, **kwargs: Any):
        super().__init__(model_name, system_prompt, **kwargs)


class alttext_recaptioner(submit_agent):
    submit_class = submit_recaption

    def __init__(self, model_name: str = DEFAULT_MODEL_NAME, system_prompt: str = RECAPTION_SYSTEM_PROMPT, **kwargs: Any):
        super().__init__(model_name, system_prompt, **kwargs)

    def prepare(self, alt_text: str) -> None:
        self.submit_tool().original = alt_text


class upsample_alttext(Tool):
    schema = {
        "type": "function",
        "function": {
            "name": "upsample_alttext",
            "description": (
                "Stage 1 checks whether a web alt text refers to its image; if it does, stage 2 lightly converts it to English and enriches it with "
                "what the image shows, keeping all its information. Returns {skip_flag, skip_reason, alt_text_recaption, relevance_evidence}."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "alt_text": {"type": "string", "description": "The original alt text"},
                    "image_url": {"type": "string", "description": "The image: s3r range, s3/http url, local path or data url"},
                },
                "required": ["alt_text", "image_url"],
            },
        },
    }
    allow_parallel_calls = False

    def __init__(self, model_name: str = DEFAULT_MODEL_NAME, reasoning_effort: Optional[str] = DEFAULT_REASONING_EFFORT):
        super().__init__()
        self.model_name = model_name
        self.reasoning_effort = reasoning_effort
        self.agents: list[tuple[str, submit_agent]] = []
        self.output: Optional[dict[str, Any]] = None

    def close(self) -> None:
        for _, agent in self.agents:
            agent.close()
        super().close()

    def run_agent(self, agent_class: type[submit_agent], name: str, alt_text: str, image_url: str) -> dict[str, Any]:
        agent = agent_class(model_name=self.model_name, reasoning_effort=self.reasoning_effort)
        self.agents.append((name, agent))
        agent.run({"alt_text": alt_text, "image_url": image_url})
        if agent.submit_tool().output is None:
            raise RuntimeError(agent.result_text or f"{name} gave no submission")
        return agent.submit_tool().output

    def upsample(self, alt_text: str, image_url: str) -> dict[str, Any]:
        verdict = self.run_agent(alttext_relevance_judge, "relevance", alt_text, image_url)
        if not verdict["relevant"]:
            return {"skip_flag": True, "skip_reason": "irrelevant", "alt_text_recaption": "", "relevance_evidence": verdict["evidence"]}
        recaption = self.run_agent(alttext_recaptioner, "recaption", alt_text, image_url)
        return {"skip_flag": False, "skip_reason": "none", "alt_text_recaption": recaption["alt_text_recaption"], "relevance_evidence": verdict["evidence"]}

    def run_core(self, args: dict[str, Any]) -> str:
        alt_text = args.get("alt_text") or ""
        image_url = args.get("image_url") or ""
        if not alt_text.strip() or not image_url:
            raise ToolCallError("upsample_alttext needs both alt_text and image_url")
        result = self.upsample(alt_text, image_url)
        self.output = {"alt_text": alt_text, **result}
        return json.dumps(result, ensure_ascii=False)

    def setting(self) -> dict[str, Any]:
        return {**super().setting(), "upsampler_model": self.model_name, "reasoning_effort": self.reasoning_effort, "prompt_version": PROMPT_VERSION}

    def save_history_core(self, root: str) -> None:
        super().save_history_core(root)
        for name, agent in self.agents:
            agent.save_history(osp.join(root, "stage", name))

from __future__ import annotations

import ast
import json
import os
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import boto3
import pandas as pd
import streamlit as st
from botocore.config import Config

# cd /home/xingqianx/Project/trichord && streamlit run scripts/visualizer/qimagebench_s3_viewer.py --server.port 8503

RUN_ROOTS = [
    "s3://nv-00-10206-vfm/debug/xingqianx/evaluation_results/qimagebench_baseline",
    "s3://nv-00-10206-vfm/debug/xingqianx/evaluation_results/qimagebench",
]
LEADERBOARD = [
    ("gpt_image_2p5_sunburst_quality_low", "GPT-image-2.5 sunburst, quality low", "gold"),
    ("nano_banana_2p1", "Nano Banana 2.1", "silver"),
    ("minimax_h3_image_pe", "MiniMax-H3-Image", "silver"),
    ("ming_image_0p2_design_pe", "Ming-Image-0.2-Design", "bronze"),
    ("qwen_image_2p1_pe", "Qwen-Image 2.1", "bronze"),
    ("ideogram4_nf4", "Ideogram 4 nf4", "bronze"),
    ("flux3_klein_base", "FLUX.3 klein-base", "bronze"),
    ("fibo2_dev", "Fibo 2.0 dev", "bronze"),
    ("exp009_sft0_uhq_iter31k", "cosmos3-super-text2image 1:1", "cosmos3"),
    ("exp009c_x9c_iter100", "cosmos3-x9c", "cosmos3"),
    ("c3p5dense_k19_sq/c3p5_ultra_v3p5pre_iter384000", "cosmos3p5-ultra pretrain iter384k", "cosmos3p5"),
    ("c3p5dense_k19_sq/c3p5_ultra_v1p6mid_iter343040_preasoner", "cosmos3p5-ultra midtrain iter343k_preasoner", "cosmos3p5"),
    ("c3p5dense_k19_sq/c3p5_ultra_v1p7mid_iter352000_preasoner", "cosmos3p5-ultra midtrain v1p7 iter352k_preasoner", "cosmos3p5"),
    ("c3p5dense_k19_sq/c3p5_ultra_v1p7mid_iter348032_preasoner", "cosmos3p5-ultra midtrain v1p7 iter348k_preasoner", "cosmos3p5"),
    ("c3p5dense_k19_sq/c3p5_ultra_v1p7mid_iter348032_r1029", "cosmos3p5-ultra midtrain v1p7 iter348k", "cosmos3p5"),
    ("c3p5dense_k19_sq/c3p5_ultra_v1p7_348k_poster20_iter8000", "cosmos3p5-ultra v1p7 348k + poster20 iter8k", "cosmos3p5"),
    ("c3p5dense_k19_sq/c3p5_ultra_v1p7_348k_poster20_iter10000", "cosmos3p5-ultra v1p7 348k + poster20 iter10k", "cosmos3p5"),
    ("c4dense_qk19_sq/c3p5_ultra_v1p7_348k_poster20_iter20000", "cosmos3p5-ultra v1p7 348k + poster20 iter20k", "cosmos3p5"),
    ("c4dense_qk19_sq/c3p5_ultra_v1p7_348k_poster20_20k_uhq1m75_iter30000", "cosmos3p5-ultra poster20 20k + uhq1m75 iter30k", "cosmos3p5"),
    ("c4dense_qk19_sq/c3p5_ultra_v1p7_348k_poster20_uhq1m40_iter10000", "cosmos3p5-ultra v1p7 348k + poster20_uhq1m40 iter10k", "cosmos3p5"),
]
MODEL_SIZES = {"minimax_h3_image_pe": "33.1B", "qwen_image_2p1_pe": "7B", "ming_image_0p2_design_pe": "6B", "ideogram4_nf4": "18.6B", "flux3_klein_base": "5.6B", "fibo2_dev": "8.1B", "exp009_sft0_uhq_iter31k": "64B", "exp009c_x9c_iter100": "64B"}
SIZE_BY_GROUP = {"c3p5dense_k19_sq": "470B-A29B", "c4dense_qk19_sq": "470B-A29B"}
API_MODELS = {"gpt_image_2p5_sunburst_quality_low", "nano_banana_2p1"}
CAPTION_MODES = {"exp009_sft0_uhq_iter31k": "c3json", "exp009c_x9c_iter100": "c3json"} | {key: "–" if key in API_MODELS else "PE" for key, _, tier in LEADERBOARD if tier in ("gold", "silver", "bronze")}
CAPTION_MODE_BY_GROUP = {"c3p5dense_k19_sq": "k19", "c4dense_qk19_sq": "qk19"}
LOCAL_IMAGE_ROOT = Path.home() / "cache" / "qimagebench_images"
DISPLAY_NAMES = {key: label for key, label, _ in LEADERBOARD}
RUN_ORDER = {key: index for index, (key, _, _) in enumerate(LEADERBOARD)}
RUN_TIERS = {key: tier for key, _, tier in LEADERBOARD if tier}
TIER_COLORS = {"gold": "rgba(255, 196, 0, 0.16)", "silver": "rgba(150, 160, 175, 0.16)", "bronze": "rgba(205, 127, 50, 0.13)", "cosmos3": "rgba(120, 210, 120, 0.10)", "cosmos3p5": "rgba(40, 160, 70, 0.16)"}
MEDAL_TIERS = ["gold", "silver", "bronze"]
HIDDEN_RUNS = {"ming_image_0p2_design_pe_smoke", "exp009_sft0_uhq_iter31k_16x9", "exp009_sft0_uhq_iter31k_mix7", "exp009_sft0_uhq_iter31k_mix7_resizeto1x1", "c4dense_qk19_sq/c3p5_ultra_v1p7mid_iter348032_r1029", "c4dense_qk19_sq/c3p5_ultra_v1p7_348k_poster20_iter10000"}
HIDDEN_MARKERS = ("_vio", "c4_470b_exp")
ALL_SUBSETS = ["cosmos500", "arena1000"]
PROMPT_ROOT = "s3://nv-00-10206-vfm/debug/xingqianx/evaluation/qimagebench"
PROMPT_SETS = {"cosmos500": f"{PROMPT_ROOT}/cosmos500.json", "arena1000": f"{PROMPT_ROOT}/arena1000.json"}
PARTITIONS = ["all", "cosmos", "arena", "arena_noocr", "arena_ocr"]
SUBSETS = {"cosmos": "cosmos500", "arena": "arena1000", "arena_noocr": "arena1000_noocr", "arena_ocr": "arena1000_ocr"}
LEVEL1 = ["Quality", "Aesthetics", "Alignment", "Real-world Fidelity", "Creative Generation"]
RESULT_FILE = "qimagebench_result.json"
GCS_CREDENTIAL_PATH = os.path.expanduser("~/Project/trichord/credentials/gcs.secret")
IMAGE_PATTERN = re.compile(r"^((cosmos500|arena1000)_\d+)_0\.(png|webp|jpg|jpeg)$")
IMAGES_PER_PAGE = 50
JUDGE_ITEM = re.compile(r"\*\*(.+?)\*\*:\s*(.*?)\s*→\s*Score:\s*(\S+)")
RAW_ICONS = {"0": "❌", "1": "✅", "2": "🌟"}
URL_EXPIRES = 3600
NAME_SORT = "__leaderboard_order__"
CURRENT_SET = "current_set"
HEADER_LABEL = '<div style="text-align:center;font-weight:600;font-size:14px">{}</div>'
GRID_CSS = """<style>
""" + "".join(f'[class*="st-key-tier{tier}_"] {{ background: {color}; border-radius: 4px; }}\n' for tier, color in TIER_COLORS.items()) + """[class*="st-key-grid_"] p { margin: 0 !important; line-height: 1.3; }
[class*="st-key-tier"] p { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
[class*="st-key-grid_"] [data-testid="stMarkdownContainer"] { margin: 0 !important; }
[class*="st-key-grid_"] [data-testid="stColumn"] { margin: 0 !important; }
[class*="st-key-grid_"] [data-testid="stHorizontalBlock"] { align-items: stretch !important; }
[class*="st-key-grid_"] [data-testid="stColumn"] { display: flex !important; flex-direction: column; justify-content: center; }
[class*="st-key-grid_"] [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { gap: 0 !important; justify-content: center; }
[class*="st-key-grid_"] [data-testid="stColumn"]:not(:nth-child(2)) > [data-testid="stVerticalBlock"] { align-items: center; }
[class*="st-key-grid_"] [data-testid="stColumn"]:not(:nth-child(2)) [data-testid="stElementContainer"],
[class*="st-key-grid_"] [data-testid="stColumn"]:not(:nth-child(2)) [data-testid="stMarkdown"],
[class*="st-key-grid_"] [data-testid="stColumn"]:not(:nth-child(2)) [data-testid="stMarkdownContainer"],
[class*="st-key-grid_"] [data-testid="stColumn"]:not(:nth-child(2)) [data-testid="stButton"] { width: 100% !important; text-align: center !important; display: flex; justify-content: center; }
[class*="st-key-grid_"] [data-testid="stColumn"]:not(:nth-child(2)) p { text-align: center !important; width: 100%; }
[class*="st-key-grid_"] button { min-height: 0; padding: 0; line-height: 1.3; }
[class*="st-key-grid_"] [data-testid="stColumn"]:nth-child(2) button { justify-content: flex-start; text-align: left; }
[class*="st-key-grid_"] [data-testid="stColumn"]:nth-child(2) button p { text-align: left !important; }
[class*="st-key-grid_"] [data-testid="stHorizontalBlock"] { border-bottom: 1px solid rgba(128, 128, 128, 0.15); padding: 1px 0; }
[class*="st-key-head_"] { padding-bottom: 6px; margin-bottom: 4px; border-bottom: 2px solid rgba(128, 128, 128, 0.5); }
[class*="st-key-head_"] [data-testid="stHorizontalBlock"] { border-bottom: none; }
</style>"""

st.set_page_config(page_title="QImageBench S3 Viewer", page_icon="🖼️", layout="wide")


def split_uri(uri: str) -> tuple[str, str]:
    bucket, _, key = uri.removeprefix("s3://").partition("/")
    return bucket, key


@st.cache_resource
def gcs():
    with open(GCS_CREDENTIAL_PATH) as f:
        cred = json.load(f)
    return boto3.client(
        "s3",
        aws_access_key_id=cred["aws_access_key_id"],
        aws_secret_access_key=cred["aws_secret_access_key"],
        endpoint_url=cred["endpoint_url"],
        region_name=cred.get("region_name", ""),
        config=Config(s3={"addressing_style": "path"}),
    )


def read_json(uri: str):
    bucket, key = split_uri(uri)
    return json.loads(gcs().get_object(Bucket=bucket, Key=key)["Body"].read())


def run_key(run: str) -> str:
    parent, name = run.rsplit("/", 2)[-2:]
    return f"{parent}/{name}" if f"{parent}/{name}" in DISPLAY_NAMES else name


def run_label(run: str) -> str:
    key = run_key(run)
    return DISPLAY_NAMES.get(key, key)


def tier_rank(run: str, total: float) -> tuple:
    tier = RUN_TIERS.get(run_key(run))
    if tier in MEDAL_TIERS:
        return MEDAL_TIERS.index(tier), -total if pd.notna(total) else float("inf"), run_label(run)
    return len(MEDAL_TIERS), *run_rank(run)


def caption_mode(run: str) -> str:
    key = run_key(run)
    return CAPTION_MODES.get(key) or CAPTION_MODE_BY_GROUP.get(run.rsplit("/", 2)[-2], "")


def run_rank(run: str) -> tuple[int, str]:
    return RUN_ORDER.get(run_key(run), len(RUN_ORDER)), run_label(run)


def run_group(run: str) -> str:
    root = next(root for root in RUN_ROOTS if run.startswith(f"{root}/"))
    parts = [root.rsplit("/", 1)[-1], *run[len(root) + 1:].split("/")[:-1]]
    return "/".join(parts)


def is_hidden(path: str) -> bool:
    parent, name = path.rsplit("/", 2)[-2:]
    return name in HIDDEN_RUNS or f"{parent}/{name}" in HIDDEN_RUNS or any(marker in name for marker in HIDDEN_MARKERS)


def child_prefixes(bucket: str, key: str) -> tuple[list[str], bool]:
    response = gcs().list_objects_v2(Bucket=bucket, Prefix=key, Delimiter="/", MaxKeys=100)
    has_images = any(IMAGE_PATTERN.match(obj["Key"][len(key):]) for obj in response.get("Contents", []))
    return [p["Prefix"] for p in response.get("CommonPrefixes", [])], has_images


@st.cache_resource(show_spinner="Listing runs...")
def list_runs() -> list[str]:
    runs = []
    for root in RUN_ROOTS:
        bucket, key = split_uri(f"{root}/")
        for child in child_prefixes(bucket, key)[0]:
            grandchildren, has_images = child_prefixes(bucket, child)
            runs += [f"s3://{bucket}/{p.rstrip('/')}" for p in ([child] if has_images else grandchildren) if not is_hidden(p.rstrip("/"))]
    return sorted(runs, key=run_rank)


def fetch_run(run: str) -> dict:
    bucket, key = split_uri(f"{run}/")
    images, names = {}, set()
    for page in gcs().get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=key, Delimiter="/"):
        for obj in page.get("Contents", []):
            name = obj["Key"][len(key):]
            match = IMAGE_PATTERN.match(name)
            if match:
                images[match.group(1)] = f"s3://{bucket}/{obj['Key']}"
            names.add(name)
    config = read_json(f"{run}/config.json") if "config.json" in names else {}
    result = read_json(f"{run}/{RESULT_FILE}") if RESULT_FILE in names else None
    if result:
        result["breakdown"] = {name.rsplit("_", 1)[0]: entry for name, entry in result.get("breakdown", {}).items()}
    return {"images": images, "config": config, "result": result}


@st.cache_resource(show_spinner="Loading all runs...")
def load_all_runs(runs: tuple[str, ...]) -> dict[str, dict]:
    with ThreadPoolExecutor(16) as pool:
        return dict(zip(runs, pool.map(fetch_run, runs)))


@st.cache_resource(show_spinner="Loading prompt sets...")
def load_prompts() -> dict[str, dict]:
    prompts = {}
    for uri in PROMPT_SETS.values():
        for entry in read_json(uri)["benchmark"]:
            prompts[entry["id"]] = entry
    return prompts


@st.cache_resource(show_spinner="Loading generation prompts...")
def load_generation_prompts(uris: tuple[str, ...]) -> dict[str, str]:
    prompts = {}
    for uri in uris:
        for entry in read_json(uri)["benchmark"]:
            prompts[entry["id"]] = entry.get("prompt_upsampled") or entry["prompt"]
    return prompts


def reload_all() -> None:
    list_runs.clear()
    load_all_runs.clear()


def partition_ids(prompts: dict[str, dict]) -> dict[str, list[str]]:
    arena = sorted(pid for pid in prompts if pid.startswith("arena1000"))
    return {
        "all": sorted(pid for pid in prompts if pid.startswith("cosmos500")) + arena,
        "cosmos": sorted(pid for pid in prompts if pid.startswith("cosmos500")),
        "arena": arena,
        "arena_noocr": [pid for pid in arena if str(prompts[pid].get("ocr")) == "False"],
        "arena_ocr": [pid for pid in arena if str(prompts[pid].get("ocr")) == "True"],
    }


def mean_or_none(values: list) -> float | None:
    return None if not values or any(v is None for v in values) else sum(values) / len(values)


def partition_stats(result: dict | None, partition: str) -> dict | None:
    subsets = (result or {}).get("subsets", {})
    if partition != "all":
        stats = subsets.get(SUBSETS[partition])
        return stats if stats and stats.get("total") is not None else None
    parts = [subsets.get(name) for name in ALL_SUBSETS]
    if any(not part or part.get("total") is None for part in parts):
        return None
    return {
        "total": mean_or_none([part["total"] for part in parts]),
        "level1": {name: mean_or_none([part["level1"].get(name) for part in parts]) for name in LEVEL1},
        "level2": {name: {sub: mean_or_none([part["level2"].get(name, {}).get(sub) for part in parts]) for sub in parts[0]["level2"].get(name, {})} for name in LEVEL1},
        "num_images_with_total": sum(part["num_images_with_total"] for part in parts),
    }


def parse_list(value) -> list:
    try:
        return ast.literal_eval(value) if isinstance(value, str) else list(value or [])
    except (ValueError, SyntaxError):
        return [value]


def score_table(runs: list[str], loaded: dict[str, dict], ids: list[str], partition: str) -> pd.DataFrame:
    table = {}
    for run in runs:
        result = loaded[run]["result"]
        stats = partition_stats(result, partition)
        overall = partition_stats(result, "all")
        column = {"total": overall["total"] if overall else float("nan"), CURRENT_SET: stats["total"] if stats else float("nan")}
        column["scored"] = f"{stats['num_images_with_total']}/{sum(pid in result['breakdown'] for pid in ids)}" if stats else "–"
        table[run_label(run)] = column
    return pd.DataFrame.from_dict(table, orient="index")


def image_entry(loaded: dict[str, dict], run: str, prompt_id: str) -> dict | None:
    result = loaded[run]["result"]
    return result["breakdown"].get(prompt_id) if result else None


def format_value(value) -> str:
    return value if isinstance(value, str) else "–" if pd.isna(value) else f"{value:.2f}"


def level1_table(runs: list[str], loaded: dict[str, dict], partition: str) -> pd.DataFrame:
    table = {}
    for run in runs:
        stats = partition_stats(loaded[run]["result"], partition)
        if stats:
            table[run_label(run)] = {"total": stats["total"]} | {name: stats["level1"].get(name) for name in LEVEL1}
    frame = pd.DataFrame.from_dict(table, orient="index")
    by_label = {run_label(run): run for run in runs}
    return frame.loc[sorted(frame.index, key=lambda label: tier_rank(by_label[label], frame.at[label, "total"]))]


def level2_table(runs: list[str], loaded: dict[str, dict], partition: str) -> pd.DataFrame:
    table = {}
    for run in runs:
        stats = partition_stats(loaded[run]["result"], partition)
        if stats:
            table[run_label(run)] = {"total": stats["total"]} | {f"{name}/{sub}": value for name in LEVEL1 for sub, value in stats["level2"].get(name, {}).items()}
    frame = pd.DataFrame.from_dict(table, orient="index")
    by_label = {run_label(run): run for run in runs}
    return frame.loc[sorted(frame.index, key=lambda label: tier_rank(by_label[label], frame.at[label, "total"]))]


def tier_styler(frame: pd.DataFrame, runs: list[str]):
    by_label = {run_label(run): run for run in runs}
    colors = {label: TIER_COLORS.get(RUN_TIERS.get(run_key(by_label[label])), "") for label in frame.index}
    return frame.style.apply(lambda row: [f"background-color: {colors[row.name]}" if colors[row.name] else ""] * len(row), axis=1).format(precision=2)


def judge_reasons(output: str) -> dict[str, tuple[str, str]]:
    return {match.group(1).strip(): (match.group(2).strip(), match.group(3)) for match in JUDGE_ITEM.finditer(output.split("</think>")[0])}


def number(value, digits: int) -> str:
    return "N/A" if value is None else f"{value:.{digits}f}"


def show_breakdown(entry: dict, show_na: bool) -> None:
    for name, value in entry.get("level1", {}).items():
        reasons = judge_reasons(entry.get("judge_outputs", {}).get(name, ""))
        lines = [f"**{name} {number(value, 1)}**"]
        for sub, items in entry.get("level3", {}).get(name, {}).items():
            lines.append(f"- *{sub}* {number(entry['level2'][name].get(sub), 0)}")
            for item, score in items.items():
                if score is None and not show_na:
                    continue
                reason, raw = reasons.get(item, ("", "N/A" if score is None else ""))
                icon = RAW_ICONS.get(raw, "➖")
                lines.append(f"    - {icon} **{item}** {number(score, 0)} — {reason}")
        st.markdown("\n".join(lines))


def show_judge_outputs(entry: dict) -> None:
    outputs = entry.get("judge_outputs", {})
    for tab, name in zip(st.tabs(list(outputs)), outputs):
        with tab:
            st.markdown(outputs[name].split("</think>")[0].replace("<think>", "").strip())


def toggle_run(key: str, run: str) -> None:
    runs = st.session_state[key]
    st.session_state[key] = [r for r in runs if r != run] if run in runs else [*runs, run]


def run_grid(runs: list[str], table: pd.DataFrame, key: str) -> None:
    st.html(GRID_CSS)
    grid = st.container(key=f"grid_{key}", gap=None)
    widths = [0.35, 4, 1.1, 1] + [1] * len(table.columns)
    header = grid.container(key=f"head_{key}").columns(widths, vertical_alignment="bottom")
    header[2].html(HEADER_LABEL.format("size"))
    header[3].html(HEADER_LABEL.format("caption"))
    sort_key = f"sort_{key}"
    st.session_state.setdefault(sort_key, NAME_SORT)
    header[1].button(f"**model**{' ▼' if st.session_state[sort_key] == NAME_SORT else ''}", key=f"sortby_{key}_{NAME_SORT}", type="tertiary", on_click=st.session_state.__setitem__, args=(sort_key, NAME_SORT))
    for cell, name in zip(header[4:], table.columns):
        arrow = " ▼" if st.session_state[sort_key] == name else ""
        cell.button(f"**{name}**{arrow}", key=f"sortby_{key}_{name}", type="tertiary", on_click=st.session_state.__setitem__, args=(sort_key, name))
    by_label = {run_label(run): run for run in runs}
    if st.session_state[sort_key] == NAME_SORT:
        ranked = sorted(table.index, key=lambda label: tier_rank(by_label[label], table.at[label, CURRENT_SET]))
    else:
        order = pd.to_numeric(table[st.session_state[sort_key]].astype(str).str.split("/").str[0], errors="coerce")
        ranked = order.sort_values(ascending=False, na_position="last", kind="stable").index
    for index, run in enumerate(by_label[label] for label in ranked):
        tier = RUN_TIERS.get(run_key(run), "none")
        row = grid.container(key=f"tier{tier}_{key}_{index}").columns(widths, vertical_alignment="center")
        picked = run in st.session_state[key]
        row[0].checkbox(run_label(run), value=picked, key=f"check_{key}_{run}_{picked}", on_change=toggle_run, args=(key, run), label_visibility="collapsed")
        row[1].button(run_label(run), key=f"pick_{key}_{run}", type="tertiary", on_click=toggle_run, args=(key, run))
        row[2].markdown(MODEL_SIZES.get(run_key(run)) or SIZE_BY_GROUP.get(run.rsplit("/", 2)[-2], "–"))
        row[3].markdown(caption_mode(run))
        for cell, name in zip(row[4:], table.columns):
            cell.markdown(format_value(table.at[run_label(run), name]))


def local_image(uri: str) -> Path:
    bucket, key = split_uri(uri)
    return LOCAL_IMAGE_ROOT / bucket / key


def image_source(uri: str):
    path = local_image(uri)
    return str(path) if path.exists() else image_url(uri)


def image_url(uri: str) -> str:
    bucket, key = split_uri(uri)
    return gcs().generate_presigned_url("get_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=URL_EXPIRES)


all_runs = list_runs()
loaded = load_all_runs(tuple(all_runs))
prompts = load_prompts()
partitions = partition_ids(prompts)
runs_key = "runs_qimagebench"
st.session_state.setdefault(runs_key, [])

with st.sidebar:
    partition = st.segmented_control("Partition", PARTITIONS, default="all", required=True)
    st.header("Runs")
    selected_runs = st.multiselect("Result folders", all_runs, format_func=lambda run: f"{run_group(run)}/{run_label(run)}", key=runs_key)

    st.header("Filter")
    ids = partitions[partition]
    top_categories = sorted({parse_list(prompts[pid].get("taxonomy"))[0] for pid in ids if parse_list(prompts[pid].get("taxonomy"))})
    category = st.selectbox("Taxonomy (top level)", ["any"] + top_categories)
    forms = sorted({prompts[pid].get("prompt_form", "") for pid in ids})
    form = st.selectbox("Prompt form", ["any"] + forms)
    jump = st.text_input("Jump to prompt id (e.g. arena1000_0042)", "").strip()
    scored_runs = [run for run in selected_runs if loaded[run]["result"]]
    order_options = ["prompt id", "score spread across selected runs ↓", *[f"score ↑ in {run_label(run)}" for run in scored_runs]]
    order = st.selectbox("Order prompts by", order_options, key=f"order_{partition}")

    st.header("Layout")
    show_meta = st.checkbox("Show prompt metadata", True)
    show_score_details = st.checkbox("Show score breakdown", True)
    show_na = st.checkbox("Include N/A items in breakdown", False)
    show_judge = st.checkbox("Show raw judge outputs", False)
    show_generation_prompt = st.checkbox("Show generation prompt per run", False)
    st.button("Reload runs from S3", on_click=reload_all)

st.title(f"🖼️ QImageBench S3 Viewer · {partition}")
st.caption(f"prompt sets: {PROMPT_ROOT} · image roots: {', '.join(RUN_ROOTS)}")

run_grid(all_runs, score_table(all_runs, loaded, ids, partition), runs_key)
with st.expander(f"Level-1 breakdown · {partition}"):
    st.dataframe(tier_styler(level1_table(all_runs, loaded, partition), all_runs), column_config={"_index": st.column_config.TextColumn("run", pinned=True)}, height="content")
with st.expander(f"Level-2 breakdown · {partition}"):
    st.dataframe(tier_styler(level2_table(all_runs, loaded, partition), all_runs), column_config={"_index": st.column_config.TextColumn("run", pinned=True)}, height="content")
if not selected_runs:
    st.info("Click a run name above (or pick in the sidebar) to compare images.")
    st.stop()

if jump:
    prompt_ids = [pid for pid in ids if pid == jump]
else:
    prompt_ids = [
        pid for pid in ids
        if (category == "any" or (parse_list(prompts[pid].get("taxonomy")) or [None])[0] == category)
        and (form == "any" or prompts[pid].get("prompt_form") == form)
    ]


def prompt_score(run: str, prompt_id: str) -> float:
    entry = image_entry(loaded, run, prompt_id)
    return entry["score"] if entry and entry.get("score") is not None else float("nan")


if order.startswith("score spread"):
    def spread(prompt_id: str) -> float:
        scores = [score for score in (prompt_score(run, prompt_id) for run in scored_runs) if not pd.isna(score)]
        return max(scores) - min(scores) if len(scores) > 1 else -1
    prompt_ids.sort(key=spread, reverse=True)
elif order.startswith("score ↑"):
    target = next(run for run in scored_runs if order == f"score ↑ in {run_label(run)}")
    prompt_ids.sort(key=lambda pid: (pd.isna(prompt_score(target, pid)), prompt_score(target, pid)))

pages = max(1, (len(prompt_ids) + IMAGES_PER_PAGE - 1) // IMAGES_PER_PAGE)
top = st.columns([3, 1])
top[0].markdown(f"**{len(prompt_ids):,}** prompts · {pages} pages")
page = top[1].selectbox("Jump to page", range(1, pages + 1), format_func=lambda p: f"{p} / {pages}", key=f"page_{partition}")
batch = prompt_ids[(page - 1) * IMAGES_PER_PAGE: page * IMAGES_PER_PAGE]
if not batch:
    st.info("No prompts match.")
    st.stop()

generation_prompts = {run: load_generation_prompts(tuple(loaded[run]["config"].get("prompts_csv") or PROMPT_SETS.values())) for run in selected_runs} if show_generation_prompt else {}

for prompt_id in batch:
    prompt_entry = prompts[prompt_id]
    st.divider()
    st.markdown(f"### {prompt_id}")
    st.markdown(f"**Prompt:** {prompt_entry['prompt']}")
    if show_meta:
        meta = [
            f"taxonomy: {' › '.join(map(str, parse_list(prompt_entry.get('taxonomy'))))}",
            f"dims: {prompt_entry.get('dims', '-')}",
            f"form: {prompt_entry.get('prompt_form', '-')}",
            f"writer: {prompt_entry.get('writer_model', '-')}",
        ]
        if "ocr" in prompt_entry:
            meta.append(f"ocr: {prompt_entry['ocr']}")
        st.caption(" · ".join(meta))
    columns = st.columns(len(selected_runs))
    for column, run in zip(columns, selected_runs):
        with column:
            entry = image_entry(loaded, run, prompt_id)
            score = f" · {entry['score']:.1f}" if entry and entry.get("score") is not None else f" · {entry['status']}" if entry else " · -"
            st.markdown(f"**{run_label(run)}**{score}")
            uri = loaded[run]["images"].get(prompt_id)
            if uri:
                st.image(image_source(uri), width="stretch")
            else:
                st.info("missing")
            if show_generation_prompt:
                generation_prompt = generation_prompts[run].get(prompt_id)
                if generation_prompt and generation_prompt != prompt_entry["prompt"]:
                    with st.expander("generation prompt"):
                        st.write(generation_prompt)
            if entry and show_score_details:
                with st.expander("score breakdown"):
                    show_breakdown(entry, show_na)
            if entry and show_judge:
                with st.expander("judge outputs"):
                    show_judge_outputs(entry)

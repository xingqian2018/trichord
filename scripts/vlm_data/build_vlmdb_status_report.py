from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from status_en import DATA_PAIRS, TEMPLATE_PAIRS

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = Path(__file__).resolve().parent / "status_template.html"
GS_PATH = "gs://nv-00-10206-vlm/vlm-db/v1.1/conversations.lance"
TYPE_GROUPS = {
    "Caption": ["Image Captioning", "Video Captioning", "Video Caption"],
    "VQA": ["Visual QA", "Video QA", "vqa", "Visual Instruction Tuning"],
    "Grounding": ["2D Grounding", "3D Grounding", "Grounding", "Referring Expression Grounding"],
    "OCR": ["OCR", "OCRBench Task Fit Relabel"],
    "Interleave": ["Interleave Pretrain", "interleave_pretrain"],
    "视觉推理": ["Image Reasoning", "Video Reasoning"],
    "Agentic": ["Capability Trajectory", "Function Call"],
    "纯文本": ["Text Instruction Tuning", "Text Reasoning", "Text QA", "Text Instruct", "Code", "Math", "Safety"],
    "生成": ["multi_reference_image_generation"],
}
TYPE_OF = {ct: g for g, cts in TYPE_GROUPS.items() for ct in cts}
GEN_COLLECTIONS = {
    "cosmos_upsampler_sft": "Prompt upsampling（Cosmos 生成模型）",
    "image_editing_prompt_upsampling": "Prompt upsampling（图像编辑）",
    "open_loop_image_prompt_upsampler": "Prompt upsampling（T2I）",
    "closed_loop_image_prompt_upsampler": "Prompt upsampling（T2I）",
    "t2i_user_upsample_only_kimi_k3": "Prompt upsampling（T2I）",
    "t2i_user_iterative_kimi_k3": "Prompt upsampling（T2I）",
    "multiview_prompt_upsampling_20261201": "Prompt upsampling（多视角）",
    "multi_reference_native_upsample": "Prompt upsampling（多参考图）",
    "video_upsampling": "Prompt upsampling（视频）",
    "multi_reference_image_generation": "多参考图生成",
    "agenttraj_kimi_image_editing": "图像编辑 agent",
    "cosmos3_vfm": "VFM caption",
    "cosmos3_vfm_video_captioning": "VFM caption",
    "autohue_human_v1": "生成视频评测（PBench / HUE）",
}
GEN_NAME_PATTERNS = [
    (re.compile(r"hue_human", re.I), "生成视频评测（PBench / HUE）"),
    (re.compile(r"videophy|physical_plausibility", re.I), "生成视频物理合理性评判"),
    (re.compile(r"video_critic", re.I), "生成视频瑕疵评判"),
]
ROBOT, AV, CITY, AOI, D3 = "机器人 / 具身", "自动驾驶", "智慧城市 / 仓储监控", "工业质检（AOI）", "3D 感知（深度 / 3D 框 / 3D 轨迹）"
SPEC_COLLECTIONS = {
    "robotics_2d": ROBOT, "visual_critic": ROBOT, "cosmos3_nav": ROBOT, "cosmos35_av": AV, "cosmos35_aoi": AOI,
    "cosmos3_3d_grounding": D3, "metric_depth_training": D3, "metric_depth_training_legacy_depth_only": D3, "cosmos3_track3d": D3,
}
SPEC_COLLECTION_PATTERNS = [(re.compile(r"^avp_|^cosmos_reason2_(natural_terms|av11)"), AV)]
SPEC_NAME_PATTERNS = [
    (re.compile(r"robo(?!flow)|agibot|(?<!an)droid|bridge_?v2|libero|behavior_?1k|mimicgen|language_table|bimanual|molmoact|lerobot|aloha|franka"
                r"|open_?x_?emb|gr00t|groot|embodied|manipulat|2nav", re.I), ROBOT),
    (re.compile(r"(^|_)av(_|\d|p_)|nexar|drivesim|dashcam|nuscenes|waymo|lingo_?qa|driving|alpamayo|carla|bdd100k|ego_?vehicle", re.I), AV),
    (re.compile(r"(^|_)metropolis_(its|warehouse)|cctv|surveillance", re.I), CITY),
    (re.compile(r"(^|_)aoi(_|$)|pcb|defect", re.I), AOI),
]
TRACE_LABELS = {
    "think_tag": "thinking", "reasoning_content": "thinking", "thinking_field": "thinking",
    "tool_call_tag": "tool call", "tool_calls_field": "tool call", "tool_role": "tool call", "tool_use": "tool call",
}
BENCH_COLLECTIONS = {
    "perceptionbench_1217": "PerceptionBench",
    "erqa": "ERQA",
    "cosmos_reason_erqa_factory": "ERQA",
    "cosmos35_erqa": "ERQA",
    "cosmos35_mmsi_v3": "MMSI-Bench",
    "mmsivsi_v1_extension": "MMSI / VSI-Bench",
    "cosmos35_vsi_video": "VSI-Bench",
    "cosmos35_multiview_spatial": "VSI-Bench",
    "autohue_human_v1": "PBench",
    "cosmos35_spatial_qa": "MMSI / VSI-Bench",
    "cosmos35_camera_motion": "ViewSpatial / All-Angles",
}
BENCH_CONV_TYPES = {"OCRBench Task Fit Relabel": "OCRBench"}
BENCH_NAME_PATTERNS = [
    (re.compile(r"allangles|all_angles|viewspatial", re.I), "All-Angles / ViewSpatial"),
    (re.compile(r"itscollision", re.I), "ITScollision（内部）"),
    (re.compile(r"tailgating", re.I), "Tailgating（内部）"),
    (re.compile(r"warehouse_spatial_ai", re.I), "WarehouseSpatialAI（内部）"),
    (re.compile(r"metropolis_2d-astro", re.I), "Astro2D（内部）"),
    (re.compile(r"erqa", re.I), "ERQA"),
    (re.compile(r"mmsi", re.I), "MMSI-Bench"),
    (re.compile(r"vsi", re.I), "VSI-Bench"),
    (re.compile(r"perception_?test", re.I), "PerceptionTest"),
    (re.compile(r"^av_special-av_collision", re.I), "AV Special Collision（内部，同源训练集）"),
    (re.compile(r"^av_special-av_stop_behavior", re.I), "AV Special Stop Behavior（内部，同源训练集）"),
    (re.compile(r"robospatial", re.I), "RoboSpatial-Home（同源训练集）"),
    (re.compile(r"robopoint", re.I), "Where2Place（同源训练集）"),
    (re.compile(r"pbench|bench", re.I), "其他 benchmark"),
    (re.compile(r"contam|val\d+$", re.I), "benchmark 验证/污染检查"),
]
SAME_PROMPT = "问题原文和 benchmark 一样（只少了 benchmark 的 system prompt）"
REFSPATIAL = ["pointing_inhouse_v1_refspatial_droid", "pointing_inhouse_v1_refspatial_homerobot", "pointing_inhouse_v1_refspatial_arkit", "refspatial_ca1m_v1",
              "refspatial_oim_v1", "refspatial_sim_v2", "RefSpatial_OIM_human", "refspatial_2d_choice_20260212_rinsed_v5", "refspatial_2d_reasoning_20260212_rinsed_v5"]
SAME_SOURCE = [
    (["av_special-av_collision_20260126"], ["benchmark_avspecialcollisionbench"], SAME_PROMPT, "exclude"),
    (["av_special-av_stop_behavior_20260126"], ["benchmark_avspecialstopbehaviorbench"], SAME_PROMPT, "exclude"),
    (["robospatial_llava_qa_20260212", "robospatial_llava_qa_bbox_20260212", "robospatial_llava_qa_point_20260212", "pointing_inhouse_v1_robospatial_arkit"],
     ["benchmark_robospatialhome"], "RoboSpatial 官方训练集，问题模板和 RoboSpatial-Home 相同", "exclude"),
    (["robopoint_region_ref_20260212_rinsed_v8", "robopoint_object_ref_20260212_rinsed_v8"], ["benchmark_where2place"], "RoboPoint 训练集，Where2Place 和它出自同一篇论文", "exclude"),
    (REFSPATIAL, ["benchmark_refspatial"], "RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据", "pending"),
    (["language_table_20250902", "clevrer_20250923", "intphys_20250829", "inflevel_lab_20250829", "star_20250923"], ["benchmark_mvpbench"],
     "MVPBench 的来源数据集（source_url 在 cosmos_reason2/mvpbench/ 下），问题是原数据集自带的 QA，和 MVPBench 题型不同", "keep"),
    (["metropolis_its_20251119"], ["benchmark_metropolisvqa_realworld", "benchmark_metropolistemporal_10fps"], "同是交通监控领域，题型不同（计数 vs 选择题 / 时间定位）", "keep"),
    (["metropolis_warehouse_20251119"], ["benchmark_warehousenearmiss"], "仓储视频 caption，和 near-miss 判断任务不同", "keep"),
    (["tl_agibot_fisheye_20250630"], ["benchmark_temporallocalization"], "机器人视频 caption，和事件时间定位任务不同", "keep"),
]
VERDICT_ZH = {"exclude": "排除（同源训练集）", "pending": "待定，暂未排除", "keep": "不算 benchmark 数据"}
EMPTY_THINK = re.compile(r"<think>(\s|\\n)*</think>")
FOCUS_OWNERS = {"ypang": "Yatian Pang", "haotzhang": "Haotian Zhang"}
TEMPLATE_CLASSES = ("固定 prompt", "模板（含近义改写）", "有限模板池")
TEMPLATE_TYPES = ("VQA", "Grounding", "OCR", "视觉推理", "Agentic", "纯文本", "生成", "其他")
PROMPT_CLASSES = ["固定 prompt", "模板（含近义改写）", "有限模板池", "自由内容 + 固定输出格式", "自由问题", "未抽到"]
POOL_DUP = 0.3
POOL_MIN = 20
POOL_SHOW = 0.15
CAPTION_REC = 0.5
CAPTION_DISTINCT = 0.5
CAPTION_TOP = 0.25
CAPTION_NOTES = {"shot2story_134k": "全量扫描：90,862 / 127,813 条（71%）回答是占位文本 “Placeholder for visual caption.”"}


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--trace_json", default=None)
    parser.add_argument("--dup_json", default=None)
    parser.add_argument("--overlap_json", default=None)
    parser.add_argument("--midtrain_json", default=None)
    parser.add_argument("--template_json", default=None)
    parser.add_argument("--media_json", default=None)
    parser.add_argument("--audio_json", default=None)
    parser.add_argument("--token_json", default=None)
    parser.add_argument("--stamp", required=True)
    parser.add_argument("--output_dir", default=str(REPO_ROOT / "reports/vlmdata"))
    return parser.parse_args()


CJK = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]+")


def translate(text: str, pairs: list[tuple[str, str]], strict: bool) -> str:
    for zh, en in sorted(pairs, key=lambda x: -len(x[0])) if not strict else pairs:
        if strict and zh not in text:
            raise KeyError(zh)
        text = text.replace(zh, en)
    return text


def fmt(n) -> str:
    return "—" if n is None else f"{n:,}"


def bench_reason(name: str, col: str, ctype: str) -> tuple[str, str]:
    if col in BENCH_COLLECTIONS:
        return BENCH_COLLECTIONS[col], f"data_collection = {col}"
    if ctype in BENCH_CONV_TYPES:
        return BENCH_CONV_TYPES[ctype], f"conv_type = {ctype}"
    for pat, label in BENCH_NAME_PATTERNS:
        if pat.search(name):
            return label, f"数据集名匹配 /{pat.pattern}/"
    return "", ""


def same_source(rows: list[dict], overlap: list[dict] | None) -> list[dict]:
    hit = {(o["dataset"], o["benchmark"]): o for o in overlap or []}
    by = {r["name"]: r for r in rows}
    out = []
    for names, benches, basis, verdict in SAME_SOURCE:
        for n in names:
            r = by[n]
            if (verdict == "exclude") != bool(r["bench"]):
                raise ValueError(f"{n}: verdict {verdict} but bench label {r['bench']!r}")
            ov = [hit.get((n, b)) for b in benches]
            out.append({"name": n, "bench": [b.removeprefix("benchmark_") for b in benches], "basis": basis, "verdict": verdict,
                        "sha": "、".join(f"{o['sha256_match']}/{o['bench_media']}" for o in ov if o) or "—",
                        "shan": sum(o["sha256_match"] for o in ov if o), "rows": r["rows"]})
    return out


def gen_reason(name: str, col: str) -> str:
    if col in GEN_COLLECTIONS:
        return GEN_COLLECTIONS[col]
    for pat, label in GEN_NAME_PATTERNS:
        if pat.search(name):
            return label
    return ""


def spec_reason(name: str, col: str) -> str:
    if col in SPEC_COLLECTIONS:
        return SPEC_COLLECTIONS[col]
    for pat, label in SPEC_COLLECTION_PATTERNS:
        if pat.search(col):
            return label
    for pat, label in SPEC_NAME_PATTERNS:
        if pat.search(name):
            return label
    return ""


def trace_reason(probe: dict | None) -> tuple[str, str]:
    if not probe or not probe.get("n"):
        return "", ""
    hits = probe.get("hit", {})
    labels = {k: TRACE_LABELS[k] for k in hits}
    if set(hits) & {"think_tag", "reasoning_content", "thinking_field"} == {"think_tag"} and EMPTY_THINK.search(probe.get("ex", {}).get("think_tag", "")):
        labels["think_tag"] = "空 think"
    kinds = sorted(set(labels.values()), key=["thinking", "空 think", "tool call"].index)
    if not kinds:
        return "", ""
    return " + ".join(kinds), f"{max(hits.values())}/{probe['n']}"


def text_only(probe: dict | None) -> str:
    return "text only" if probe and probe.get("n") and probe.get("nomedia") == probe["n"] else ""


def prompt_class(probe: dict | None) -> str:
    if not probe:
        return "未抽到"
    u = probe["u"]
    if u["distinct"] <= 0.2:
        return "固定 prompt"
    if u["rec"] >= 0.5:
        return "模板（含近义改写）"
    pl = probe.get("pool") or {}
    if pl.get("n", 0) >= POOL_MIN and pl["dup"] >= POOL_DUP:
        return "有限模板池"
    if u["fmt"] >= 0.8:
        return "自由内容 + 固定输出格式"
    return "自由问题"


def caption_template(probe: dict | None, group: str) -> str:
    a = (probe or {}).get("a")
    if group != "Caption" or not a:
        return ""
    if a["distinct"] <= CAPTION_DISTINCT or a["top"] >= CAPTION_TOP:
        return "回答大量重复"
    return "回答套模板" if a["rec"] >= CAPTION_REC else ""


def dup_reason(info: dict | None) -> str:
    if not info:
        return ""
    return {"dup": "旧版本", "failed": "quality_failed"}.get(info["status"], "")


def media_class(m: dict | None, a: dict | None) -> str:
    cls = (m or {}).get("cls") or "未抽到"
    if cls != "video" or not a:
        return cls
    au, si = a["res"].get("audio", 0), a["res"].get("silent", 0)
    if not au + si:
        return "video 音轨未知"
    return "video + audio" if not si else "video only" if not au else "video 部分有声"


def collect(stats: dict, trace: dict | None = None, dups: dict | None = None, tmpl: dict | None = None, media: dict | None = None,
            audio: dict | None = None) -> dict:
    trace = trace or {}
    media = media or {}
    audio = audio or {}
    dups = dups or {}
    tmpl = tmpl or {}
    atomic = set(tmpl.get("atomic", []))
    probes = tmpl.get("probe", {})
    meta = {r["dataset_name"]: r for r in stats["datasets_meta"]}
    rows = []
    for name, m in stats["dataset_to_fragments"].items():
        d = meta.get(name, {})
        rows.append({
            "name": name,
            "col": d.get("data_collection") or "（datasets 表中无记录）",
            "media": d.get("media_type") or "未标注",
            "mt": media_class(media.get(name), audio.get(name)),
            "ctype": d.get("conv_type") or "未标注",
            "type": TYPE_OF.get(d.get("conv_type"), "其他"),
            "owner": d.get("ingested_by") or "未知",
            "bench": bench_reason(name, d.get("data_collection") or "", d.get("conv_type") or "")[0],
            "benchw": bench_reason(name, d.get("data_collection") or "", d.get("conv_type") or "")[1],
            "gen": gen_reason(name, d.get("data_collection") or ""),
            "spec": spec_reason(name, d.get("data_collection") or ""),
            "agent": trace_reason(trace.get(name))[0],
            "agentr": trace_reason(trace.get(name))[1],
            "text": text_only(trace.get(name)),
            "dup": dup_reason(dups.get(name)),
            "atom": prompt_class(probes.get(name)) if name in atomic else "",
            "tc": prompt_class(probes.get(name)) if name in probes else "",
            "capt": caption_template(probes.get(name), TYPE_OF.get(d.get("conv_type"), "其他")),
            "fam": (dups.get(name) or {}).get("family", ""),
            "famst": (dups.get(name) or {}).get("status", ""),
            "dupk": (dups.get(name) or {}).get("kept", ""),
            "dupov": (dups.get(name) or {}).get("overlap", 0),
            "status": d.get("ingestion_status") or "无记录",
            "rows": m["num_rows"],
            "meta": d.get("num_conversations"),
            "nf": m["num_fragments"],
            "ids": m["fragment_ids"],
            "lo": m["min_fragment_id"],
            "hi": m["max_fragment_id"],
            "nseg": m["num_segments"],
        })
    for r in rows:
        r["tool"] = r["agent"] if "tool call" in r["agent"] else ""
        r["think"] = r["agent"] if r["agent"] and not r["tool"] else ""
        r["tmpl"] = r["tc"] if r["type"] in TEMPLATE_TYPES and r["tc"] in TEMPLATE_CLASSES else f"Caption {r['capt']}" if r["capt"] else ""
    rows.sort(key=lambda r: (r["lo"], r["name"]))
    acc = defaultdict(lambda: {"ds": 0, "rows": 0, "nf": 0, "lo": 10 ** 9, "hi": -1, "media": Counter()})
    for r in rows:
        c = acc[r["col"]]
        c["ds"] += 1
        c["rows"] += r["rows"]
        c["nf"] += r["nf"]
        c["lo"] = min(c["lo"], r["lo"])
        c["hi"] = max(c["hi"], r["hi"])
        c["media"][r["media"]] += 1
    cols = sorted(
        ({"col": k, "ds": v["ds"], "rows": v["rows"], "nf": v["nf"], "lo": v["lo"], "hi": v["hi"],
          "media": "、".join(f"{m} {n}" for m, n in v["media"].most_common())} for k, v in acc.items()),
        key=lambda x: -x["rows"],
    )
    media_ds, media_rows = Counter(), Counter()
    for r in rows:
        media_ds[r["media"]] += 1
        media_rows[r["media"]] += r["rows"]
    mism = sorted((r for r in rows if r["meta"] is not None and r["meta"] != r["rows"]), key=lambda r: -abs(r["rows"] - r["meta"]))
    nometa = [{"name": n, "col": m["data_collection"], "status": m["ingestion_status"], "media": m["media_type"], "bench": m["data_collection"] == "benchmarks"}
              for n, m in sorted(meta.items()) if n not in stats["dataset_to_fragments"]]
    overlaps = [{"f": int(f), "ds": ds} for f, ds in stats["multi_dataset_fragments"].items()]
    total = stats["num_rows"]
    summary = {"total": total, "nds": len(rows), "ncol": len(cols), "nfr": stats["num_fragments"], "latest": stats["latest_fragment_id"],
               "version": stats["table_version"], "noncontig": sum(1 for r in rows if r["nseg"] > 1),
               "nometa": len(nometa), "overlap": len(overlaps), "mism": len(mism), "at": stats["generated_at"]}
    tacc = defaultdict(lambda: {"ds": 0, "rows": 0, "media": Counter(), "owners": Counter(), "ctypes": Counter()})
    for r in rows:
        t = tacc[r["type"]]
        t["ds"] += 1
        t["rows"] += r["rows"]
        t["media"][r["media"]] += r["rows"]
        t["owners"][r["owner"]] += r["rows"]
        t["ctypes"][r["ctype"]] += r["rows"]
    order = list(TYPE_GROUPS) + ["其他"]
    types = [{"type": k, "ds": tacc[k]["ds"], "rows": tacc[k]["rows"], "media": dict(tacc[k]["media"]),
              "owners": tacc[k]["owners"].most_common(4), "ctypes": tacc[k]["ctypes"].most_common()} for k in order if k in tacc]
    focus = []
    for u, label in FOCUS_OWNERS.items():
        g = defaultdict(lambda: {"ds": 0, "rows": 0})
        for r in rows:
            if r["owner"] == u:
                k = (r["type"], r["ctype"], r["col"], r["media"])
                g[k]["ds"] += 1
                g[k]["rows"] += r["rows"]
        focus.append({"owner": u, "label": label, "groups": sorted(([*k, v["ds"], v["rows"]] for k, v in g.items()), key=lambda x: (order.index(x[0]) if x[0] in order else 99, -x[5]))})
    caps = [{"name": r["name"], "col": r["col"], "ctype": r["ctype"], "rows": r["rows"], "capt": r["capt"], "a": probes[r["name"]]["a"],
             "ux": probes[r["name"]]["ux"][:1], "ax": probes[r["name"]]["ax"][:1], "note": CAPTION_NOTES.get(r["name"], "")}
            for r in rows if r["type"] == "Caption" and (probes.get(r["name"]) or {}).get("a")]
    caps.sort(key=lambda x: (not x["capt"], -x["a"]["rec"], -x["rows"]))
    pools = [{"name": r["name"], "col": r["col"], "type": r["type"], "rows": r["rows"], "tc": r["tc"],
              "pool": {**probes[r["name"]]["pool"], "top": [[t[:160], c] for t, c in probes[r["name"]]["pool"]["top"]]}}
             for r in rows if r["type"] in TEMPLATE_TYPES and r["tc"] not in TEMPLATE_CLASSES[:2]
             and (probes.get(r["name"]) or {}).get("pool", {}).get("n", 0) >= POOL_MIN and probes[r["name"]]["pool"]["dup"] >= POOL_SHOW]
    pools.sort(key=lambda x: (x["tc"] != "有限模板池", -x["rows"]))
    return {"S": summary, "T": types, "F": focus, "R": rows, "C": cols, "M": [[m, media_ds[m], n] for m, n in media_rows.most_common()],
            "O": overlaps, "N": nometa, "X": [{"name": r["name"], "rows": r["rows"], "meta": r["meta"]} for r in mism], "CT": caps, "PT": pools,
            "TH": {"rec": CAPTION_REC, "distinct": CAPTION_DISTINCT, "top": CAPTION_TOP, "pool": POOL_DUP, "show": POOL_SHOW}}


def media_parts(rows: list[dict]) -> str:
    c = Counter()
    for r in rows:
        c[r["mt"]] += r["rows"]
    return "、".join(f"{k} {fmt(v)}" for k, v in c.most_common())


def type_parts(rows: list[dict]) -> str:
    c = Counter()
    for r in rows:
        c[r["type"]] += r["rows"]
    return "、".join(f"{k} {fmt(v)}" for k, v in c.most_common())


def attach_tokens(rows: list[dict], path: str) -> None:
    tk = json.load(open(path))["datasets"]
    for r in rows:
        t = tk.get(r["name"])
        if not t or not t.get("n"):
            continue
        a, n = t["A"], r["rows"]
        r["tk"] = [round(a["text"] * n), round(a["image"] * n), round(a["video"] * n), round(a["video_ts"] * n)]
        r["tkb"] = round(sum(t["B"].values()) * n)
        r["th"] = round(t["think"] * n)
        r["tko"] = round(t["A_over"] * n)
        r["snd"] = round(t["soundtrack"] * n)


def big(n: float) -> str:
    return f"{n / 1e9:.1f}B" if n >= 1e9 else f"{n / 1e6:.1f}M"


def token_md(keep: list[dict], opt: list[dict]) -> list[str]:
    md = ["", "## Token 数量预估", "",
          "按 C4 Super 当前训练设置估算（`pre_exp030_000`）：tokenizer 和 chat template（`qwen3_vl_with_empty_thinking`）与训练一致，Qwen 词表 + 视觉 token + 新增的 `<audio_start>` / `<audio_pad>` / `<audio_end>`；"
          "图像 32×32 像素 = 1 token；视频 4 fps 抽帧、每 2 帧 1 组，每组带一个时间戳；每条 conversation 的图像、视频各最多 8,192 token；视频音轨不转 audio token（`extract_audio_from_video=False`）。"
          "每个数据集抽最多 8 个 fragment × 64 条，平均每条 token 数 × 条数。媒体尺寸取自 media_files 元数据。脚本：`scripts/vlm_data/vlmdb_token_count.py`。", "",
          "| 集合 | conversation | token 总数 | 文本（含 chat 模板） | 图像 | 视频 | 视频时间戳和分隔 | 平均每条 | 超过 16K | thinking | per_item 不封顶 | 打开音轨另加 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, rows in (("PretrainVLM 子集", keep), ("PretrainVLM 可选", opt)):
        c = sum(r["rows"] for r in rows)
        parts = [sum(r.get("tk", [0, 0, 0, 0])[i] for r in rows) for i in range(4)]
        t = sum(parts)
        md.append(f"| {label} | {fmt(c)} | {big(t)} | {big(parts[0])} | {big(parts[1])} | {big(parts[2])} | {big(parts[3])} | {fmt(round(t / c))} | "
                  f"{100 * sum(r.get('tko', 0) for r in rows) / c:.2f}% | {big(sum(r.get('th', 0) for r in rows))} | {big(sum(r.get('tkb', 0) for r in rows))} | {big(sum(r.get('snd', 0) for r in rows))} |")
    for label, rows in (("PretrainVLM 子集", keep), ("PretrainVLM 可选", opt)):
        t = sum(sum(r.get("tk", [])) for r in rows)
        for key, head in (("col", "data_collection"), ("type", "数据类型"), ("mt", "媒体类型")):
            g = defaultdict(lambda: [0, 0, 0])
            for r in rows:
                g[r[key]][0] += 1
                g[r[key]][1] += r["rows"]
                g[r[key]][2] += sum(r.get("tk", []))
            md += ["", f"**{label} · 按{head}**", "", f"| {head} | 数据集数 | conversation | token | 占比 | 平均每条 |", "|---|---|---|---|---|---|"]
            md += [f"| {k} | {v[0]} | {fmt(v[1])} | {big(v[2])} | {100 * v[2] / t:.1f}% | {fmt(round(v[2] / v[1]))} |" for k, v in sorted(g.items(), key=lambda x: -x[1][2])]
    return md


def write_md(p: dict, stats: dict, date: str, path: Path) -> None:
    s = p["S"]
    md = [
        f"# VLMDB 数据统计（{date}）", "",
        f"主表：`{stats['conv_table']}`（GCS：`{GS_PATH}`），version {s['version']}，扫描时间 {s['at']}", "",
        f"元数据表：`{stats['datasets_table']}`（data_collection、media_type、ingestion_status 取自这里）", "",
        f"**全表扫描。** 共 {fmt(s['nfr'])} 个 fragment（ID 0–{fmt(s['latest'])}），{fmt(s['total'])} 条 conversation，"
        f"{s['nds']} 个 dataset_name，归属 {s['ncol']} 个 data_collection。逐 fragment 读取 dataset_name 列做 value_counts，再按数据集汇总行数和 fragment ID 范围。", "",
        "## 概览", "", "| 指标 | 数值 |", "|---|---|",
        f"| conversation 总数 | {fmt(s['total'])} |",
        f"| 数据集（dataset_name） | {s['nds']} |",
        f"| data_collection | {s['ncol']} |",
        f"| fragment 数 | {fmt(s['nfr'])}（ID 0–{fmt(s['latest'])}） |",
        f"| fragment 范围不连续的数据集 | {s['noncontig']} |",
        f"| datasets 表登记但主表没有数据的数据集 | {s['nometa']} |",
        "",
        "## 按数据类型", "", "按 conv_type 归并成的大类，最后一列是包含的 conv_type。", "",
        "| 数据类型 | 数据集数 | conversation 数 | 占比 | image | video | 其他 media | 包含的 conv_type |", "|---|---|---|---|---|---|---|---|",
    ]
    for t in p["T"]:
        img, vid = t["media"].get("image", 0), t["media"].get("video", 0)
        md.append(f"| {t['type']} | {t['ds']} | {fmt(t['rows'])} | {100 * t['rows'] / s['total']:.1f}% | {fmt(img)} | {fmt(vid)} | {fmt(t['rows'] - img - vid)} | {'、'.join(c for c, _ in t['ctypes'])} |")
    pvl = p["R"]
    excl = [("gen", "生成相关能力（Gen）"), ("spec", "专项能力"), ("tmpl", "模板数据"), ("think", "thinking trace"), ("tool", "agentic trace"), ("text", "text only"), ("bench", "面向 benchmark"), ("dup", "重复版本")]
    keep = [r for r in pvl if not any(r[k] for k, _ in excl)]
    parts = "；".join(f"{label} {sum(1 for r in pvl if r[k])} 个数据集，{fmt(sum(r['rows'] for r in pvl if r[k]))} 条" for k, label in excl)
    bench = [r for r in pvl if r["bench"]]
    md += ["", "## PretrainVLM 子集", "",
           f"全库 {len(pvl)} 个数据集，排除{'、'.join(l for _, l in excl)} {len(excl)} 类数据（可重叠）：{len(keep)} 个数据集，{fmt(sum(r['rows'] for r in keep))} 条。{parts}。按数据类型：{type_parts(keep)}。按媒体类型：{media_parts(keep)}。", "",
           "| data_collection | 数据集数 | conversation 数 |", "|---|---|---|"]
    kc = defaultdict(lambda: [0, 0])
    for r in keep:
        kc[r["col"]][0] += 1
        kc[r["col"]][1] += r["rows"]
    md += [f"| {k} | {v[0]} | {fmt(v[1])} |" for k, v in sorted(kc.items(), key=lambda x: -x[1][1])]
    opt = [r for r in pvl if r["think"] and not any(r[k] for k, _ in excl if k != "think")]
    oc = defaultdict(lambda: [0, 0])
    for r in opt:
        oc[r["col"]][0] += 1
        oc[r["col"]][1] += r["rows"]
    md += ["", "## PretrainVLM 可选", "",
           f"其他规则都符合、只因为 thinking trace 被暂时排除的数据集；去掉 thinking 等少量 reformat 后可能可以加回：{len(opt)} 个数据集，{fmt(sum(r['rows'] for r in opt))} 条。按数据类型：{type_parts(opt)}。按媒体类型：{media_parts(opt)}。", "",
           "| data_collection | 数据集数 | conversation 数 |", "|---|---|---|"]
    md += [f"| {k} | {v[0]} | {fmt(v[1])} |" for k, v in sorted(oc.items(), key=lambda x: -x[1][1])]
    if p.get("TK"):
        md += token_md(keep, opt)
    gc = defaultdict(lambda: [0, 0, Counter()])
    for r in p["R"]:
        if r["gen"]:
            gc[(r["gen"], r["col"])][0] += 1
            gc[(r["gen"], r["col"])][1] += r["rows"]
            gc[(r["gen"], r["col"])][2][r["type"]] += r["rows"]
    md += ["", "### 已排除：生成相关能力（Gen）数据", "", "全库所有 Gen 相关 collection。", "",
           "| 生成能力类别 | data_collection | 数据集数 | conversation 数 | 按数据类型 |", "|---|---|---|---|---|"]
    md += [f"| {k[0]} | {k[1]} | {v[0]} | {fmt(v[1])} | {'、'.join(f'{t} {fmt(n)}' for t, n in v[2].most_common())} |" for k, v in sorted(gc.items(), key=lambda x: -x[1][1])]
    sc = defaultdict(lambda: [0, 0, 0, Counter()])
    for r in p["R"]:
        if r["spec"]:
            x = sc[(r["spec"], r["col"])]
            x[0] += 1
            x[1] += r["rows"]
            x[3][r["type"]] += r["rows"]
    md += ["", "### 已排除：专项能力", "", "面向特定领域的专项能力数据（机器人 / 具身、自动驾驶、智慧城市 / 仓储监控、工业质检、3D 感知），不属于通用 PretrainVLM。按 data_collection 和数据集名规则判定。", "",
           "| 专项能力类别 | data_collection | 数据集数 | conversation 数 | 按数据类型 |", "|---|---|---|---|---|"]
    md += [f"| {k[0]} | {k[1]} | {v[0]} | {fmt(v[1])} | {'、'.join(f'{t} {fmt(n)}' for t, n in v[3].most_common())} |" for k, v in sorted(sc.items(), key=lambda x: -x[1][1])]
    tc = defaultdict(lambda: [0, 0, 0, Counter()])
    for r in p["R"]:
        if r["tmpl"]:
            x = tc[(r["tmpl"], r["col"])]
            x[0] += 1
            x[1] += r["rows"]
            x[3][r["type"]] += r["rows"]
    md += ["", "### 已排除：模板数据", "", "问题或回答套固定模板生成的数据。除 Caption 和 Interleave 外的数据集按问题判断：每个数据集抽首尾 fragment 各 12 条第一轮 user 问题，"
           "「固定 prompt」（几乎每条都一样）或「模板（含近义改写）」（4-gram 大量重复）排除；再抽首尾 fragment 各 100 条看问题池，"
           f"≥ {p['TH']['pool']:.0%} 的样本落在重复出现的问题上算「有限模板池」（从几十到几百条指令里随机选），也排除。「自由内容 + 固定输出格式」和「自由问题」保留。"
           "Caption 的问题本来就是固定指令，按回答判断，见下方核验记录。", "",
           "| 模板类别 | data_collection | 数据集数 | conversation 数 | 按数据类型 |", "|---|---|---|---|---|"]
    md += [f"| {k[0]} | {k[1]} | {v[0]} | {fmt(v[1])} | {'、'.join(f'{t} {fmt(n)}' for t, n in v[3].most_common())} |" for k, v in sorted(tc.items(), key=lambda x: -x[1][1])]
    if p.get("CT"):
        th = p["TH"]
        md += ["", "#### Caption 模板核验记录", "",
               f"全库 Caption 类数据集逐个抽首尾 fragment 各 12 条第一轮回答：去重后占比 ≤ {th['distinct']} 或同一条回答占 ≥ {th['top']:.0%} 算「回答大量重复」；"
               f"回答里 4-gram 在至少 1/8 样本中重复出现的比例 ≥ {th['rec']} 算「回答套模板」。", "",
               "| dataset_name | data_collection | 4-gram 重复率 | 去重占比 | 最多重复 | 结论 | 说明 | conversation 数 |", "|---|---|---|---|---|---|---|---|"]
        md += [f"| {c['name']} | {c['col']} | {c['a']['rec']:.2f} | {c['a']['distinct']:.2f} | {c['a']['top']:.2f} | {c['capt'] or '保留'} | {c['note']} | {fmt(c['rows'])} |" for c in p["CT"]]
    if p.get("PT"):
        th = p["TH"]
        md += ["", "#### Prompt 模板池核验记录", "",
               f"按问题判断的数据集中没有被「固定 prompt」「模板（含近义改写）」命中、但抽样 200 条问题里重复率 ≥ {th['show']:.0%} 的数据集。"
               f"重复率 = 落在出现 ≥ 2 次的问题上的样本占比（数字归一化后比较）；≥ {th['pool']:.0%} 排除。", "",
               "| dataset_name | data_collection | 类型 | 抽样数 | 不同问题数 | 重复率 | 结论 | 最常见问题 | conversation 数 |", "|---|---|---|---|---|---|---|---|---|"]
        md += [f"| {c['name']} | {c['col']} | {c['type']} | {c['pool']['n']} | {c['pool']['kinds']} | {c['pool']['dup']:.2f} | {'排除' if c['tc'] == '有限模板池' else '保留'} | "
               f"{(c['pool']['top'][0][0][:80].replace('|', '/').replace(chr(10), ' ') + ' ×' + str(c['pool']['top'][0][1])) if c['pool']['top'] else ''} | {fmt(c['rows'])} |" for c in p["PT"]]
    atom = [r for r in p["R"] if r["atom"]]
    if atom:
        md += ["", "### Atomic 说明", "",
               f"Cosmos4 Ultra midtrain SC 配方的 Atomic 组（LC 整组 replay），对上 VLMDB {len(atom)} 个数据集、{fmt(sum(r['rows'] for r in atom))} 条。"
               "只是说明这组数据包含什么，不作为排除依据。prompt 模板类型：每个数据集抽首尾 fragment 各 12 条第一轮 user 问题判断。"]
        ag = defaultdict(lambda: [0, 0, Counter()])
        for r in atom:
            x = ag[r["col"]]
            x[0] += 1
            x[1] += r["rows"]
            x[2][r["atom"]] += r["rows"]
        md += ["", "| data_collection | 数据集数 | conversation 数 | prompt 模板类型（按条数） |", "|---|---|---|---|"]
        md += [f"| {k} | {v[0]} | {fmt(v[1])} | {'、'.join(f'{c} {100 * n / v[1]:.0f}%' for c, n in v[2].most_common())} |" for k, v in sorted(ag.items(), key=lambda x: -x[1][1])]
    for key, title, desc in [("think", "暂时排除：Thinking trace", "出现 thinking（`<think>` / `reasoning_content`，包括空 think）、但没有 tool call 的数据集，暂时整个排除。"),
                             ("tool", "已排除：Agentic trace", "出现 tool call 的数据集整个排除，不管有没有 thinking。")]:
        ac = defaultdict(lambda: [0, 0, 0, Counter()])
        for r in p["R"]:
            if r[key]:
                x = ac[r["col"]]
                x[0] += 1
                x[1] += r["rows"]
                x[3][r["agent"]] += 1
        md += ["", f"### {title}", "", f"{desc}每个数据集抽样首尾 fragment 各 6 条 conv_text 判断。", "",
               "| data_collection | 标记 | 数据集数 | conversation 数 |", "|---|---|---|---|"]
        md += [f"| {k} | {'、'.join(f'{t} {n}' for t, n in v[3].most_common())} | {v[0]} | {fmt(v[1])} |" for k, v in sorted(ac.items(), key=lambda x: -x[1][1])]
    tc = defaultdict(lambda: [0, 0, 0])
    for r in p["R"]:
        if r["text"]:
            tc[r["col"]][0] += 1
            tc[r["col"]][1] += r["rows"]
    md += ["", "### 已排除：Text only", "", "抽样的 conversation 里没有任何图片或视频（media_files 为空、conv_text 无 image / video 引用）的数据集。", "",
           "| data_collection | 数据集数 | conversation 数 |", "|---|---|---|"]
    md += [f"| {k} | {v[0]} | {fmt(v[1])} |" for k, v in sorted(tc.items(), key=lambda x: -x[1][1])]
    bc = defaultdict(lambda: [0, 0, ""])
    for r in bench:
        bc[(r["bench"], r["col"])][0] += 1
        bc[(r["bench"], r["col"])][1] += r["rows"]
        bc[(r["bench"], r["col"])][2] = bc[(r["bench"], r["col"])][2] or r["benchw"]
    md += ["", "### 已排除：面向 benchmark 造的数据", "", "| 针对的 benchmark | data_collection | 判定依据 | 数据集数 | conversation 数 |", "|---|---|---|---|---|"]
    md += [f"| {k[0]} | {k[1]} | `{v[2]}` | {v[0]} | {fmt(v[1])} |" for k, v in sorted(bc.items(), key=lambda x: -x[1][1])]
    if p.get("V"):
        md += ["", "#### 同源核验记录", "", "和内部 / 公开 benchmark 疑似同源的数据集逐个核验：比较问题模板、数据来源，并用媒体文件 sha256 和 benchmarks.lance 的 media_key 比对（size + 分辨率 + 时长相同的候选全部读出字节计算 sha256）。结论为「排除」的数据集，同名系列的其他版本按同一条名字规则一并标记。", "",
               "| dataset_name | 对比的 benchmark | 依据 | 与 benchmark 字节相同的媒体 | 结论 | conversation 数 |", "|---|---|---|---|---|---|"]
        md += [f"| {v['name']} | {'、'.join(v['bench'])} | {v['basis']} | {v['sha']} | {VERDICT_ZH[v['verdict']]} | {fmt(v['rows'])} |" for v in p["V"]]
    fam = defaultdict(list)
    for r in p["R"]:
        if r["fam"]:
            fam[(r["col"], r["fam"])].append(r)
    md += ["", "### 已排除：重复版本", "", "同一 collection 内去掉版本后缀后同名的数据集归为一个家族，只保留最新版本；旧版本抽样 2,000 条，至少一半 media_key 出现在保留版本里才算重复；quality_failed 一律排除。", "",
           "| 数据集家族 | data_collection | 保留的版本 | 排除的版本数 | 排除的条数 |", "|---|---|---|---|---|"]
    famrows = [(k, v, [r for r in v if r["dup"]]) for k, v in fam.items()]
    famrows = [(k, v, d) for k, v, d in famrows if d]
    famrows.sort(key=lambda x: -sum(r["rows"] for r in x[2]))
    md += [f"| {k[1]} | {k[0]} | {next(r['name'] for r in v if r['famst'] == 'kept')} | {len(d)} | {fmt(sum(r['rows'] for r in d))} |" for k, v, d in famrows]
    dq = sorted((r for r in p["R"] if r["famst"] == "distinct"), key=lambda r: -r["rows"])
    if dq:
        md += ["", "名字像版本、但 media_key 重合不到一半（未排除）：", "", "| dataset_name | 保留版本 | media_key 重合 | conversation 数 |", "|---|---|---|---|"]
        md += [f"| {r['name']} | {r['dupk']} | {100 * r['dupov']:.0f}% | {fmt(r['rows'])} |" for r in dq]
    md += ["", "## 按 media_type", "", "| media_type | 数据集数 | conversation 数 | 占比 |", "|---|---|---|---|"]
    md += [f"| {m} | {d} | {fmt(n)} | {100 * n / s['total']:.1f}% |" for m, d, n in p["M"]]
    md += ["", "## 按 data_collection（按 conversation 数降序）", "",
           "| data_collection | 数据集数 | conversation 数 | fragment 数 | fragment 范围 | media_type |", "|---|---|---|---|---|---|"]
    md += [f"| {c['col']} | {c['ds']} | {fmt(c['rows'])} | {fmt(c['nf'])} | {c['lo']}–{c['hi']} | {c['media']} |" for c in p["C"]]
    md += ["", "## 数据集 → fragment 范围（按最早的 fragment ID 排序）", "",
           "| dataset_name | 数据类型 | 生成相关能力（Gen） | 专项能力 | Midtrain Atomic | 模板数据 | Thinking / agentic trace | Text only | 面向 benchmark | 重复版本 | conv_type | data_collection | media_type | ingested_by | conversation 数 | fragment 数 | fragment_ids | 连续 |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['name']} | {r['type']} | {r['gen'] or ''} | {r['spec'] or ''} | {r['atom'] or ''} | {r['tmpl'] or ''} | {r['agent'] or ''} | {r['text'] or ''} | {r['bench'] or ''} | {r['dup'] or ''} | {r['ctype']} | {r['col']} | {r['media']} | {r['owner']} | {fmt(r['rows'])} | {fmt(r['nf'])} | {r['ids']} | {'是' if r['nseg'] == 1 else '否'} |" for r in p["R"]]
    lost = [x for x in p["N"] if not x["bench"]]
    kept = [x for x in p["N"] if x["bench"]]
    md += ["", "## 数据丢失：datasets 表登记但主表没有数据", "", f"datasets.lance 有登记、conversations 表里没有任何行，ingestion 没完成或报错，不进入任何统计：{len(lost)} 个数据集。", ""]
    md += ["| dataset_name | data_collection | ingestion_status |", "|---|---|---|"] + [f"| {x['name']} | {x['col']} | {x['status']} |" for x in lost]
    md += ["", f"另有 {len(kept)} 个 data_collection = benchmarks 的数据集同样不在 conversations 表，但 ingestion 已完成、数据在 benchmarks.lance，不算丢失。"]
    md += ["", "## 说明", "",
           "- conversation 数是逐 fragment 实际读出的行数（已扣除 deletion），不是 datasets 表登记的 num_conversations。",
           "- fragment ID 不连续：被删除或 compaction 合并的 fragment 不再出现，所以 fragment 总数小于最大 ID + 1。",
           "- 生成：`scripts/vlm_data/vlmdb_fragment_stats.py`（扫描，支持 `--resume_json` 增量，只重扫新增或有变动的 fragment）+ `scripts/vlm_data/vlmdb_trace_probe.py`（抽样检测 thinking / tool call / text only）+ `scripts/vlm_data/vlmdb_version_dups.py`（版本家族 + media_key 重复验证）+ `scripts/vlm_data/vlmdb_bench_overlap.py`（疑似同源数据集和 benchmark 的媒体 sha256 比对）+ `scripts/vlm_data/vlmdb_midtrain_recipe.py`（midtrain SC / LC 配方）+ `scripts/vlm_data/vlmdb_template_probe.py`（抽样判断 prompt / 回答的模板程度）+ `scripts/vlm_data/vlmdb_media_probe.py`（抽样 media_files 判断媒体类型）+ `scripts/vlm_data/vlmdb_audio_probe.py`（抽样视频用 ffprobe 查音轨）+ `scripts/vlm_data/build_vlmdb_status_report.py --trace_json --dup_json --overlap_json --midtrain_json --template_json --media_json --audio_json`（出报告）。"]
    path.write_text("\n".join(md) + "\n")


def main() -> None:
    args = parse_arguments()
    stats = json.load(open(args.stats_json))
    date = f"{args.stamp[:4]}-{args.stamp[4:6]}-{args.stamp[6:8]}"
    payload = collect(stats, json.load(open(args.trace_json)) if args.trace_json else None, json.load(open(args.dup_json)) if args.dup_json else None,
                      json.load(open(args.template_json)) if args.template_json else None, json.load(open(args.media_json)) if args.media_json else None,
                      json.load(open(args.audio_json)) if args.audio_json else None)
    payload["V"] = same_source(payload["R"], json.load(open(args.overlap_json)) if args.overlap_json else None)
    payload["MT"] = json.load(open(args.midtrain_json))["stages"] if args.midtrain_json else []
    if args.token_json:
        attach_tokens(payload["R"], args.token_json)
        payload["TK"] = 1
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_md(payload, stats, date, out / f"{args.stamp}_vlmdata_status.md")
    zh_name, en_name = f"{args.stamp}_vlmdata_status.html", f"{args.stamp}_vlmdata_status_en.html"
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    html = TEMPLATE.read_text().replace("__PATH__", stats["conv_table"])
    (out / zh_name).write_text(html.replace("__DATE__", date).replace("__ALT__", en_name).replace("__ALTLABEL__", "English").replace("__DATA__", data))
    en_html = translate(html, TEMPLATE_PAIRS, strict=True).replace("__DATE__", date).replace("__ALT__", zh_name).replace("__ALTLABEL__", "中文")
    en_data = json.loads(translate(json.dumps({k: v for k, v in payload.items() if k not in ("CT", "PT")}, ensure_ascii=False), DATA_PAIRS, strict=False))
    left = sorted(set(CJK.findall(en_html.replace(">中文<", "><") + json.dumps(en_data, ensure_ascii=False))))
    en_data["CT"] = [{**c, "capt": translate(c["capt"], DATA_PAIRS, strict=False), "note": translate(c["note"], DATA_PAIRS, strict=False)} for c in payload["CT"]]
    en_data["PT"] = [{**c, "tc": translate(c["tc"], DATA_PAIRS, strict=False)} for c in payload["PT"]]
    (out / en_name).write_text(en_html.replace("__DATA__", json.dumps(en_data, ensure_ascii=False, separators=(",", ":"))))
    if left:
        print("untranslated:", left[:40])
    print(payload["S"])


if __name__ == "__main__":
    main()

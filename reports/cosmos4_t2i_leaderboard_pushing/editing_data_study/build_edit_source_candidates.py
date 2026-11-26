from html import escape
from pathlib import Path

DATE = "20261126"
OUT = Path(__file__).resolve().parent

CONFIRMED = [
    ("imgedit_singleturn", 1685894, 832, 1.06, 0.00, "imgedit_singleturn_kimi_k3_v18_qwen_image_2p1", "aligned_sources/*.jpg", "ImgEdit 真实源图的对齐副本；Qwen-Image-2.1 只负责生成编辑后的图"),
    ("nhr_edit", 1431022, 880, 1.04, 0.04, "nhr_edit_kimi_k3_v18_qwen_image_2p1", "aligned_sources/*.jpg", "NHR-Edit 真实源图的对齐副本；Qwen-Image-2.1 只负责生成编辑后的图"),
    ("NHR-Edit-part2", 361625, 896, 0.98, 0.08, "nhr_edit", "nhr_edit/media/v0/part2/*.tar", "nhr_edit_import_v0，直接导入的原版"),
    ("NHR-Edit", 358463, 896, 0.98, 0.04, "nhr_edit", "nhr_edit/media/v0/part1/*.tar", "nhr_edit_import_v0，直接导入的原版"),
    ("omniedit", 518262, 832, 1.04, 0.12, "omniedit_kimi_k3_v18_qwen_image_2p1", "aligned_sources/*.jpg", "OmniEdit 真实源图的对齐副本；Qwen-Image-2.1 只负责生成编辑后的图"),
    ("OmniEdit", 259171, 816, 1.00, 0.21, "omniedit", "omniedit/single_prompt_v1/media/*.tar", "omniedit_openimages_import_v1，源图来自 OpenImages"),
    ("HumanEdit", 5751, 1080, 1.17, 0.67, "humanedit", "humanedit/media/*.tar", "humanedit_import_v1，直接导入的原版，量小"),
    ("VINS-120K-nano-consistent", 22199, 3412, 17.47, 1.00, "vins_120k_nano_consistent", "vins_120k_nano_consistent/media/v0/*.tar", "vins_120k_nano_consistent_import_v0，真高分辨率，量小，样本只有 6 张"),
    ("InstructPix2Pix-CLIP-filtered", 313010, 512, 0.26, 0.00, "instructpix2pix_clip_filtered", "instructpix2pix_clip_filtered/media/v0/*.tar", "直接导入的原版，但分辨率只有 512"),
    ("X2Edit/bagel", 99858, 512, 0.26, 0.00, "x2edit", "x2edit/bagel_english_v2/media/*.tar", "x2edit_bagel_english_v2，直接导入的原版，但分辨率只有 512"),
]

UNSURE = [
    ("omni_qwenimage", 921213, 784, 1.02, 0.17, "chronoedit_20260212_omni_qwenimage", "chronoedit_all_data_20260212/omni_qwenimage", "名字里的 qwenimage 可能指源图，也可能指编辑图，表里没有字段能区分"),
    ("anyedit_qwenimage", 1273960, 512, 0.26, 0.33, "chronoedit_20260212_anyedit_qwenimage", "chronoedit_all_data_20260212/anyedit_qwenimage", "同上；另外分辨率只有 512"),
    ("cosmos_high_quality", 415744, 840, 1.38, 0.17, "chronoedit_20260212_cosmos_high_quality", "chronoedit_all_data_20260212/cosmos_high_quality", "可能是视频帧，也可能是 Cosmos 生成的，无法确认"),
    ("laion_lvis", 439232, 1024, 1.05, 0.75, "ultraedit_kimi_k3_v18_qwen_image_2p1", "ultraedit/media/v1 与 model_distillation/.../sources", "UltraEdit 数据；名字像真实数据集，但图是整齐的 1024×1024，不确定是不是真实原图"),
    ("textcaps", 234656, 1024, 1.05, 1.00, "ultraedit_kimi_k3_v18_qwen_image_2p1", "ultraedit/media/v1 与 model_distillation/.../sources", "同上，与 ms_coco 同一批来源"),
    ("vizwiz_caption", 264616, 512, 0.26, 0.25, "ultraedit_kimi_k3_v18_qwen_image_2p1", "ultraedit/media/v1", "同上；另外分辨率只有 512"),
    ("flickr30k", 116744, 512, 0.26, 0.25, "ultraedit_kimi_k3_v18_qwen_image_2p1", "ultraedit/media/v1", "同上；另外分辨率只有 512"),
]

EXCLUDED = [
    ("已在主表 image_meta_table_full", {"coyo_700m": 7612113, "datacomp_1b": 5593771}, "按 source 名字判断，主表已有"),
    ("用户指定不要", {"ms_coco": 4530438}, "与 laion_lvis、textcaps 同属 UltraEdit 来源"),
    ("源图是模型生成的", {"qwenimage_autosdg_character_consistency_v2": 982727, "qwenimage_autosdg_text": 344231, "qwenimage_autosdg_character_consistency_v1": 93576, "qwenimage_autosdg_style": 79122, "wan_sdg": 612976, "wan_fusionx_sdg": 112290}, "名字中的 autosdg、wan_sdg 表示由 Qwen-Image 或 Wan 自动合成源图"),
    ("工业缺陷、仿真等小众图", {"robustad_metalparts": 22000, "robustad_metalparts_defect_inject": 7000, "phone_screen": 23000, "phone_screen_defect_inject": 3000, "mulsen_ad": 27016, "mulsen_ad_defect_inject": 7000, "anomalygen": 18700, "magnetic_tile": 23000, "magnetic_tile_defect_inject": 5000, "gas_pipelines": 22000, "gas_pipelines_defect_inject": 7000, "damsegment": 20000, "damsegment_defect_inject": 6000, "concrete400": 20000, "concrete400_defect_inject": 6000, "weld_quality_inspection": 18000, "weld_quality_inspection_defect_inject": 5000, "TILDA-OBB": 14000, "tilda_obb": 3000, "tilda_obb_defect_inject": 2000, "WFDD": 11000, "wfdd": 3000, "wfdd_defect_inject": 3000, "pcb-aoi": 9318, "digdag_v2": 221064, "dig_dag": 29827, "odp_sim2real": 73324, "odp_v2": 2708}, "电子板、金属件、屏幕、管道、焊缝等垂直领域图"),
    ("其他小众", {"rendering": 78768, "driving_transfer_sdg": 8144, "agibot": 167792, "PA-100K": 2808}, "渲染、驾驶迁移、机器人、行人属性图"),
    ("没有源图", {"highquality_20260515_all": 4177786}, "视频帧对，source_image_uri 为空"),
]

GOOD = "第一档：确认是真实源图"
WAIT = "第二档：无法确认，需要看图"


def fmt(n):
    return f"{n:,}"


def tier_rows(rows):
    return [(s, fmt(n), str(short), f"{mp:.2f}", f"{frac:.0%}", pair, path, note) for s, n, short, mp, frac, pair, path, note in rows]


HEAD = ["source_dataset", "行数", "短边中位数", "面积中位数 (MP)", "短边≥1k 占比", "编辑对数据集", "源图路径", "判断依据"]


def md_table(head, rows):
    lines = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines)


def html_table(head, rows):
    out = ["<table>", "<thead><tr>" + "".join(f"<th>{escape(h)}</th>" for h in head) + "</tr></thead>", "<tbody>"]
    for r in rows:
        out.append("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in r) + "</tr>")
    out += ["</tbody>", "</table>"]
    return "\n".join(out)


def excluded_rows():
    return [(reason, fmt(sum(items.values())), str(len(items)), "、".join(items), note) for reason, items, note in EXCLUDED]


EX_HEAD = ["排除原因", "行数合计", "source 数", "source_dataset", "说明"]
confirmed_total = sum(r[1] for r in CONFIRMED)
unsure_total = sum(r[1] for r in UNSURE)

NOTES = [
    "数据来自 `gs://nv-00-10206-lancedb/prod/image/image_edit_pairs.lance`（版本 7179，共 33,729,919 行），按 `source_dataset` 统计；筛选对象是编辑前的原始源图，不是编辑后的图。",
    "行数是编辑对行数，同一张源图可能出现在多行里，去重后的源图数会更少，这里没有去重。",
    "分辨率是对每个 source 抽样 5–24 张图后读出图片头得到的真实宽高，样本很小，只能看趋势。",
    "`aligned_sources` 是蒸馏流程里存的对齐副本，大小都落在约 1MP，很可能被缩放过，原图分辨率不一定是这个值。",
    "已在主表的判断只按 `source_dataset` 名字比对（主表取 `lancedb_fragid_mapping_20261028` 的 60 个 source），没有比对图片内容。",
    "可视化页面：`scripts/visualizer/edit_source_viewer.py`，用于抽样查看每个 source 的源图。",
]

TITLE = "Editing 表原始源图候选"
SUB = "在 image_edit_pairs 中，主表 image_meta_table_full 里没有、且不是模型生成的原始源图"


def build_md():
    parts = [f"# {TITLE}", "", SUB, "",
             f"去掉已在主表、ms_coco、模型生成源图、工业小众图之后，剩余 {len(CONFIRMED) + len(UNSURE)} 个 source：第一档 {len(CONFIRMED)} 个（{fmt(confirmed_total)} 行），第二档 {len(UNSURE)} 个（{fmt(unsure_total)} 行）。", "",
             f"## {GOOD}", "", md_table(HEAD, tier_rows(CONFIRMED)), "",
             f"## {WAIT}", "", md_table(HEAD, tier_rows(UNSURE)), "",
             "## 已排除", "", md_table(EX_HEAD, excluded_rows()), "",
             "## 说明", ""]
    parts += [f"- {n}" for n in NOTES]
    return "\n".join(parts) + "\n"


CSS = """:root{--bg:#f4f6f8;--surface:#fcfcfb;--ink:#111418;--ink-2:#4b535d;--rule:#e2e6eb;--head:#eaeef3;--accent:#2a78d6}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#121315;--surface:#1a1a19;--ink:#f0efec;--ink-2:#c3c2b7;--rule:#2d2e30;--head:#232427;--accent:#3987e5}}
:root[data-theme="dark"]{--bg:#121315;--surface:#1a1a19;--ink:#f0efec;--ink-2:#c3c2b7;--rule:#2d2e30;--head:#232427;--accent:#3987e5}
*{box-sizing:border-box}
body{margin:0;padding:24px 16px;background:var(--bg);color:var(--ink);font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif;line-height:1.6}
main{max-width:1280px;margin:0 auto}
h1{font-size:26px;margin:0 0 4px}
h2{font-size:18px;margin:32px 0 10px;padding-left:10px;border-left:4px solid var(--accent)}
p.sub{color:var(--ink-2);margin:0 0 16px}
.wrap{overflow-x:auto;background:var(--surface);border:1px solid var(--rule);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:8px 12px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top}
th{background:var(--head);white-space:nowrap}
td:nth-child(2),td:nth-child(3),td:nth-child(4),td:nth-child(5){font-variant-numeric:tabular-nums}
tbody tr:last-child td{border-bottom:none}
code{font-family:ui-monospace,Menlo,monospace;font-size:13px}
ul{color:var(--ink-2);padding-left:20px}
"""


def code_span(text):
    parts = text.split("`")
    return "".join(escape(p) if i % 2 == 0 else f"<code>{escape(p)}</code>" for i, p in enumerate(parts))


def wrapped(table):
    return f'<div class="wrap">{table}</div>'


def build_html():
    notes = "\n".join(f"<li>{code_span(n)}</li>" for n in NOTES)
    summary = f"去掉已在主表、ms_coco、模型生成源图、工业小众图之后，剩余 {len(CONFIRMED) + len(UNSURE)} 个 source：第一档 {len(CONFIRMED)} 个（{fmt(confirmed_total)} 行），第二档 {len(UNSURE)} 个（{fmt(unsure_total)} 行）。"
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<style>
{CSS}</style>
</head>
<body>
<main>
<h1>{TITLE}</h1>
<p class="sub">{SUB}</p>
<p>{summary}</p>
<h2>{GOOD}</h2>
{wrapped(html_table(HEAD, tier_rows(CONFIRMED)))}
<h2>{WAIT}</h2>
{wrapped(html_table(HEAD, tier_rows(UNSURE)))}
<h2>已排除</h2>
{wrapped(html_table(EX_HEAD, excluded_rows()))}
<h2>说明</h2>
<ul>
{notes}
</ul>
</main>
</body>
</html>
"""


(OUT / f"edit_source_candidates_{DATE}.md").write_text(build_md())
(OUT / f"edit_source_candidates_{DATE}.html").write_text(build_html())
print(confirmed_total, unsure_total)

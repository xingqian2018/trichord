import argparse
import bisect
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from qjudge_calibration_doc import CALIB_CSS, CALIB_HEAD, CALIB_JS, DOC, calibration_section

TEXT = {
    "zh": {
        "lang": "zh-CN",
        "title": "Midtrain QJudge 真实图片 filter 统计",
        "eyebrow": "QJUDGE REAL-IMAGE FILTER · MIDTRAIN · 已有数据",
        "lede": "统计 midtrain 数据里已经写入 filter_real_image_qjudge_v0 的图片。先按宽高比分桶，再统计分数；分数为空的单项不进入统计。分数取值 0 (Fail)、60 (Pass)、100 (Excel)。注意：统计和样例图都没有按 upright_orientation 过滤，方向不正（false）的图也在里面；null 当作 true。",
        "kpi_rows": "已打分图片",
        "kpi_ver": "主表版本",
        "kpi_src": "涉及数据集",
        "kpi_upright": "方向不正（upright = false，未过滤）",
        "upright_badge": "方向不正",
        "upright_null": "null（当作 true）",
        "legend_upright": "方向不正",
        "scenario": "分辨率过滤",
        "scenarios": {"all": "不过滤", "min_768p": "只保留 ≥768p 档（约 ≥1024×1024 面积）", "min_1536p": "只保留 ≥1536p 档（约 ≥2048×2048 面积）"},
        "scenario_short": {"all": "全部", "min_768p": "≥768p", "min_1536p": "≥1536p"},
        "ar": "宽高比",
        "all_ar": "全部宽高比",
        "sec_curve": "分数分布曲线",
        "sec_curve_note": "选一个分数（总分、L1 或 L2），看每张图的这项分数落在哪个桶。总分 = 非空 L1 的均值，L1 = 非空 L2 的均值，L2 = 非空 L3 的均值。灰色底的 11 个桶是 49.5–60.5 每 1 分一桶。“累计”表示分数 ≥ 该桶下沿的图片占比，可以直接读某个门槛能留下多少图。",
        "mode": "显示",
        "score": "分数",
        "score_raw": "原始",
        "score_eb": "经验贝叶斯收缩",
        "mode_dist": "分布",
        "mode_cum": "累计 ≥",
        "page_curve": "分布曲线",
        "page_samples": "样例图",
        "sec_samples": "各总分区间的样例图",
        "sec_samples_note": "先选一个宽高比桶，再看这个桶里每个总分区间随机抽的图（每个区间最多 {per} 张，随机种子 {seed}）。区间从高分到低分排列。图下是总分和三个 L1 分（Q = Quality，A = Aesthetics，C = Creative Generation），点图片可放大，并查看来源数据集、原图尺寸、uuid 和表里的图片地址。抽样时主表版本 {ver}。",
        "bin_total": "总分",
        "lab_eb": "贝叶斯",
        "lab_raw": "原始",
        "bin_tab": "分数区间",
        "items_title": "各题得分",
        "empty": "空",
        "bin_count": "这个区间共 {n} 张",
        "lb_copy": "复制",
        "lb_copied": "已复制",
        "lb_hint": "← → 切换同区间图片 · Esc 关闭",
        "x_axis": "分数桶",
        "overall": "总分",
        "kpi_overall": "总分均值",
    },
    "en": {
        "lang": "en",
        "title": "Midtrain QJudge real-image filter stats",
        "eyebrow": "QJUDGE REAL-IMAGE FILTER · MIDTRAIN · DATA SCORED SO FAR",
        "lede": "Statistics over the midtrain images that already have filter_real_image_qjudge_v0. Images are bucketed by aspect ratio first, then scores are aggregated; a null item is skipped. Scores are 0 (Fail), 60 (Pass) or 100 (Excel). Note: neither the statistics nor the samples are filtered by upright_orientation, so not-upright (false) images are included; null counts as true.",
        "kpi_rows": "Scored images",
        "kpi_ver": "Main table version",
        "kpi_src": "Source datasets",
        "kpi_upright": "Not upright (upright = false, not filtered)",
        "upright_badge": "not upright",
        "upright_null": "null (counted as true)",
        "legend_upright": "not upright",
        "scenario": "Resolution filter",
        "scenarios": {"all": "No filter", "min_768p": "Keep ≥768p tier (area ≈ ≥1024×1024)", "min_1536p": "Keep ≥1536p tier (area ≈ ≥2048×2048)"},
        "scenario_short": {"all": "All", "min_768p": "≥768p", "min_1536p": "≥1536p"},
        "ar": "Aspect ratio",
        "all_ar": "All aspect ratios",
        "sec_curve": "Score distribution curves",
        "sec_curve_note": "Pick a score (total, L1 or L2) to see which bin each image's score falls into. Total = mean of non-null L1, L1 = mean of non-null L2, L2 = mean of non-null L3. The 11 shaded bins are 1-point bins from 49.5 to 60.5. 'Cumulative' is the share of images scoring at or above the bin's lower edge, so you can read how many images a threshold keeps.",
        "mode": "Show",
        "score": "Score",
        "score_raw": "Raw",
        "score_eb": "Empirical Bayes shrinkage",
        "mode_dist": "Distribution",
        "mode_cum": "Cumulative ≥",
        "page_curve": "Distribution curve",
        "page_samples": "Sample images",
        "sec_samples": "Sample images per total-score bin",
        "sec_samples_note": "Pick an aspect-ratio bucket, then see random images from each total-score bin inside it (up to {per} per bin, seed {seed}). Bins run from high to low score. Each caption shows the total and the three L1 scores (Q = Quality, A = Aesthetics, C = Creative Generation); click an image to enlarge it and see source dataset, original size, uuid and the table's image paths. Sampled at main table version {ver}.",
        "bin_total": "Total",
        "lab_eb": "Bayes",
        "lab_raw": "Raw",
        "bin_tab": "Score bin",
        "items_title": "Item scores",
        "empty": "empty",
        "bin_count": "{n} images in this bin",
        "lb_copy": "Copy",
        "lb_copied": "Copied",
        "lb_hint": "← → same-bin images · Esc to close",
        "x_axis": "Score bin",
        "overall": "Total score",
        "kpi_overall": "Mean total score",
    },
}

CSS = """
:root{--c1:#2a78d6;--c2:#eb6834;--c3:#1baf7a;--c4:#eda100;--c5:#e87ba4;--c6:#008300;--c7:#6250d6;--bg:#f4f6f8;--surface:#fcfcfb;--ink:#111418;--ink-2:#4b535d;--muted:#78808a;--rule:#e2e6eb;--s1:#2a78d6;--fail:#d6457a;--pass:#d4a017;--excel:#1f9e89;--f-display:"Noto Serif SC","Songti SC",serif;--f-body:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif;--f-mono:"IBM Plex Mono",ui-monospace,Menlo,monospace;--heat:42,120,214}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--c1:#3987e5;--c2:#d95926;--c3:#199e70;--c4:#c98500;--c5:#d55181;--c6:#0ca30c;--c7:#9085e9;--bg:#121315;--surface:#1a1a19;--ink:#f0efec;--ink-2:#c3c2b7;--muted:#8e8d87;--rule:#2d2e30;--s1:#3987e5;--heat:57,135,229;color-scheme:dark}}
:root[data-theme="dark"]{--c1:#3987e5;--c2:#d95926;--c3:#199e70;--c4:#c98500;--c5:#d55181;--c6:#0ca30c;--c7:#9085e9;--bg:#121315;--surface:#1a1a19;--ink:#f0efec;--ink-2:#c3c2b7;--muted:#8e8d87;--rule:#2d2e30;--s1:#3987e5;--heat:57,135,229;color-scheme:dark}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--f-body);font-size:15px;line-height:1.6}
.wrap{max-width:1440px;margin:0 auto;padding:40px max(16px,env(safe-area-inset-right,0px)) 64px max(16px,env(safe-area-inset-left,0px));display:grid;gap:24px}
header{display:grid;gap:10px}
.eyebrow{font-family:var(--f-mono);font-size:12px;letter-spacing:.04em;color:var(--muted)}
h1{font-family:var(--f-display);font-weight:700;font-size:clamp(26px,4vw,38px);line-height:1.2;margin:0}
h2{font-family:var(--f-display);font-weight:600;font-size:20px;margin:0}
.lede,.note{color:var(--ink-2);max-width:78ch;margin:0}
.note{font-size:13.5px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.kpi{background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:14px 16px}
.kpi .label{font-size:13px;color:var(--ink-2)}
.kpi .value{font-family:var(--f-display);font-size:28px;font-weight:700;font-variant-numeric:tabular-nums}
.filters{display:grid;gap:8px}
.filters label{font-size:14px;color:var(--ink-2);display:inline-flex;align-items:center;gap:8px}
select{font:inherit;font-size:14px;color:var(--ink);background:var(--surface);border:1px solid var(--rule);border-radius:8px;padding:6px 10px;max-width:100%}
select:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
section.card{background:var(--surface);border:1px solid var(--rule);border-radius:12px;padding:20px;display:grid;gap:14px;min-width:0}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:13px}
th,td{padding:6px 10px;text-align:right;border-bottom:1px solid var(--rule);white-space:nowrap}
th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:var(--surface)}
th{font-weight:500;color:var(--ink-2);font-size:12.5px}
td.cell small{display:block;font-family:var(--f-mono);font-size:10.5px;opacity:.7}
td.empty{color:var(--muted)}
.group td{font-weight:600;background:var(--bg);text-align:left}
.bars{display:grid;gap:6px}
.bar-row{display:grid;grid-template-columns:minmax(0,22rem) minmax(0,1fr) 22rem;gap:12px;align-items:center;font-size:13px}
.bar-name{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.stack{display:flex;height:16px;border-radius:4px;overflow:hidden;background:var(--rule)}
.stack>div{height:100%}
.bar-val{font-family:var(--f-mono);font-size:12px;text-align:right;color:var(--ink-2)}
.tabs{display:grid;gap:8px}
.tabgroup{display:flex;flex-wrap:wrap;align-items:center;gap:6px}
.tabrow{display:flex;flex-wrap:wrap;gap:6px}
.tg{font-family:var(--f-mono);font-size:11.5px;color:var(--muted);min-width:9rem}
.tab,.seg button{font:inherit;font-size:13px;color:var(--ink-2);background:var(--surface);border:1px solid var(--rule);border-radius:999px;padding:3px 12px;cursor:pointer}
.tab[aria-pressed="true"],.seg button[aria-pressed="true"]{background:var(--s1);border-color:var(--s1);color:#fff}
.tab:focus-visible,.seg button:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
.segs{display:flex;flex-wrap:wrap;gap:10px 24px}
.seg{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--ink-2)}
.chartbox{position:relative}
.chart svg{display:block;width:100%;height:auto}
.chart .grid{stroke:var(--rule);stroke-width:1}
.chart .band{fill:var(--ink);opacity:.035}
.chart .ax{font-family:var(--f-mono);font-size:11px;fill:var(--muted)}
.chart .dl{font-family:var(--f-mono);font-size:11.5px;fill:var(--ink-2)}
.chart .xhair{stroke:var(--ink-2);stroke-width:1;stroke-dasharray:3 3}
.tip{position:absolute;display:none;pointer-events:none;background:var(--surface);border:1px solid var(--rule);border-radius:8px;padding:8px 10px;font-size:12px;box-shadow:0 4px 14px rgba(0,0,0,.12);min-width:190px;z-index:6}
.tip div{display:flex;align-items:center;gap:6px}
.tip span{margin-left:auto;font-family:var(--f-mono);padding-left:12px}
.legend small{font-family:var(--f-mono);color:var(--muted)}
details summary{cursor:pointer;font-size:13px;color:var(--ink-2)}
.pagetabs{display:flex;gap:8px;border-bottom:1px solid var(--rule)}
.pagetabs button{font:inherit;font-size:15px;color:var(--ink-2);background:none;border:0;border-bottom:2px solid transparent;padding:8px 4px;margin-bottom:-1px;cursor:pointer}
.pagetabs button[aria-selected="true"]{color:var(--ink);border-bottom-color:var(--s1);font-weight:600}
.pagetabs button:focus-visible{outline:2px solid var(--s1);outline-offset:2px}
.binblock{display:grid;gap:8px;padding-top:12px;border-top:1px solid var(--rule)}
.binhead{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px}
.binhead b{font-size:15px}
.binhead span{font-family:var(--f-mono);font-size:12px;color:var(--muted)}
.thumbs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
@media(max-width:700px){.thumbs{grid-template-columns:repeat(2,minmax(0,1fr))}}
.thumbs figure{margin:0;display:grid;gap:4px;align-content:start}
.thumbs .frame{position:relative;aspect-ratio:1/1;background:var(--bg);border:1px solid var(--rule);border-radius:6px;display:flex;align-items:center;justify-content:center;overflow:hidden}
.thumbs img{max-width:100%;max-height:100%;display:block;cursor:zoom-in}
.lb{position:fixed;inset:0;z-index:50;background:rgba(10,12,16,.82);display:grid;grid-template-rows:minmax(0,1fr) auto;gap:10px;padding:16px}
.lb .stage{position:relative;display:flex;align-items:center;justify-content:center;min-height:0}
.lb .stage img{max-width:100%;max-height:100%;object-fit:contain;border-radius:4px;box-shadow:0 8px 30px rgba(0,0,0,.5);cursor:zoom-out}
.lb .nav{position:absolute;top:50%;transform:translateY(-50%);background:rgba(255,255,255,.14);color:#fff;border:0;border-radius:999px;width:42px;height:42px;font-size:22px;cursor:pointer}
.lb .nav:hover{background:rgba(255,255,255,.28)}
.lb .prev{left:4px}.lb .next{right:4px}
.lb .close{position:absolute;top:0;right:4px;background:rgba(255,255,255,.14);color:#fff;border:0;border-radius:999px;width:36px;height:36px;font-size:20px;cursor:pointer}
.lb .info{background:var(--surface);color:var(--ink);border-radius:8px;padding:10px 14px;font-size:12.5px;display:grid;gap:4px;max-width:1100px;width:100%;justify-self:center}
.lb .info .meta{font-family:var(--f-mono)}
.lb .info .row{display:flex;gap:8px;align-items:center;min-width:0}
.lb .info .k{color:var(--muted);flex:none;width:12.5em;font-family:var(--f-mono)}
.lb .info code{font-family:var(--f-mono);overflow-wrap:anywhere;flex:1;min-width:0;user-select:all}
.lb .info button{flex:none;font:inherit;font-size:11.5px;border:1px solid var(--rule);background:var(--bg);color:var(--ink);border-radius:6px;padding:2px 8px;cursor:pointer}
.lb .info .hint{color:var(--muted)}
.lb .info .items{display:flex;flex-wrap:wrap;gap:4px 6px;flex:1;min-width:0}
.lb .info .it{font-size:11.5px;border:1px solid var(--rule);border-radius:5px;padding:1px 6px;background:var(--bg)}
.lb .info .it.na{color:var(--muted);border-style:dashed}
.lb .info .it.hi{border-color:var(--excel);color:var(--excel)}
.lb .info .it.lo{border-color:var(--fail);color:var(--fail)}
.badge{position:absolute;top:6px;left:6px;background:var(--fail);color:#fff;font-size:11.5px;font-weight:700;border-radius:4px;padding:1px 6px}
.cap-flag{color:var(--fail);font-weight:700}
.kpi .sub{font-family:var(--f-mono);font-size:12px;color:var(--muted)}
.tab small{font-family:var(--f-mono);font-size:11px;color:var(--muted);margin-left:4px}
.tab[aria-pressed="true"] small{color:inherit;opacity:.85}
.thumbs figcaption{font-family:var(--f-mono);font-size:11.5px;color:var(--ink-2);line-height:1.4}
.thumbs figcaption b{color:var(--ink)}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:var(--ink-2)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.sw{width:12px;height:12px;border-radius:3px;display:inline-block}
ul{margin:0;padding-left:20px;color:var(--ink-2);font-size:13.5px;display:grid;gap:4px}
@media(max-width:700px){.bar-row{grid-template-columns:minmax(0,1fr) 5.5rem}.bar-row .stack{grid-column:1/-1;order:3}}
"""

JS = """
const T = __T__;
const D = __D__;
const E = __E__;
const scenarioSel = { value: "all" };
const arSel = { value: "all_ar" };
const fmt = n => n.toLocaleString("en-US");
const arList = ["all_ar", ...D.ar_labels.filter(a => a !== "ar_none" && D.result.all[a])];
function buildSelTabs(id, sel, items) {
  const box = document.getElementById(id);
  box.innerHTML = items.map(([v, label]) => `<button type="button" class="tab" data-v="${v}" aria-pressed="${v === sel.value}">${label}</button>`).join("");
  box.querySelectorAll("button").forEach(b => b.onclick = () => {
    sel.value = b.dataset.v;
    box.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
    render();
  });
}
buildSelTabs("scenarioTabs", scenarioSel, Object.keys(T.scenarios).map(k => [k, T.scenario_short[k]]));
buildSelTabs("arTabs", arSel, arList.map(a => [a, a === "all_ar" ? T.all_ar : a]));
const L1 = ["Quality", "Aesthetics", "Creative Generation"];
const OV = "Overall";
const nodeKeys = Object.keys(D.result.all.all_ar.nodes);
const L2 = nodeKeys.filter(k => k.split("/").length === 2);

const SERIES_COLORS = ["--c1", "--c2", "--c3", "--c4", "--c5", "--c6", "--c7"];
const state = { metric: OV, mode: "cum", score: E ? "eb" : "raw" };
function cssVar(n) { return getComputedStyle(document.documentElement).getPropertyValue(n).trim(); }
function metricLabel(k) { return k === OV ? T.overall : (k.includes("/") ? k.split("/")[1] : k); }
function buildTabs() {
  const groups = [[T.overall, [OV]], ["L1", L1]];
  let last = "";
  for (const k of L2) {
    const g = k.split("/")[0];
    if (g !== last) { groups.push(["L2 · " + g, []]); last = g; }
    groups[groups.length - 1][1].push(k);
  }
  document.getElementById("metricTabs").innerHTML = groups.map(([name, keys]) => `<div class="tabgroup"><span class="tg">${name}</span>${keys.map(k => `<button type="button" class="tab" data-metric="${k}" aria-pressed="${k === state.metric}">${metricLabel(k)}</button>`).join("")}</div>`).join("");
  document.querySelectorAll("#metricTabs .tab").forEach(b => b.onclick = () => { state.metric = b.dataset.metric; document.querySelectorAll("#metricTabs .tab").forEach(x => x.setAttribute("aria-pressed", x === b)); renderCurve(); });
  for (const [id, key] of [["modeSeg", "mode"], ["scoreSeg", "score"]]) {
    document.querySelectorAll(`#${id} button`).forEach(b => b.setAttribute("aria-pressed", b.dataset.v === state[key]));
    document.querySelectorAll(`#${id} button`).forEach(b => b.onclick = () => { state[key] = b.dataset.v; document.querySelectorAll(`#${id} button`).forEach(x => x.setAttribute("aria-pressed", x === b)); renderCurve(); });
  }
}
function seriesList() {
  const sc = scenarioSel.value, ar = arSel.value;
  const g = (state.score === "eb" && E ? E.result : D.result)[sc][ar];
  const flags = D.result[sc][ar] && D.result[sc][ar].flags;
  return [{ name: `${T.scenario_short[sc]} · ${ar === "all_ar" ? T.all_ar : ar}`, nd: g && g.nodes[state.metric], up: flags && flags["Quality/Orientation/upright_orientation"] }];
}
function curveValues(nd) {
  const total = nd.hist.reduce((a, b) => a + b, 0);
  const pct = nd.hist.map(c => c / total * 100);
  if (state.mode === "dist") return pct;
  const out = [];
  let acc = 0;
  for (let i = pct.length - 1; i >= 0; i--) { acc += pct[i]; out[i] = acc; }
  return out;
}
function smoothPath(p) {
  const n = p.length;
  if (n < 2) return "";
  const d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]));
  m.push(d[0]);
  for (let i = 1; i < n - 1; i++) m.push(d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2);
  m.push(d[n - 2]);
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], h = a * a + b * b;
    if (h > 9) { const t = 3 / Math.sqrt(h); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  let out = `M${p[0][0]},${p[0][1]}`;
  for (let i = 0; i < n - 1; i++) {
    const dx = (p[i + 1][0] - p[i][0]) / 3;
    out += ` C${p[i][0] + dx},${p[i][1] + m[i] * dx} ${p[i + 1][0] - dx},${p[i + 1][1] - m[i + 1] * dx} ${p[i + 1][0]},${p[i + 1][1]}`;
  }
  return out;
}
function renderCurve() {
  const series = seriesList().map((s, i) => ({ ...s, color: cssVar(SERIES_COLORS[i]) })).filter(s => s.nd && s.nd.hist);
  const ebOn = state.score === "eb" && E;
  const labels = ebOn ? E.hist_labels : D.hist_labels;
  const W = 960, H = 380, ml = 52, mr = 70, mt = 16, mb = 46;
  const pw = W - ml - mr, ph = H - mt - mb;
  const vals = series.map(s => curveValues(s.nd));
  const flat = vals.flat();
  const hiRaw = Math.max(...flat, 1);
  const capped = Math.min(hiRaw, 100);
  const step = [1, 2, 5, 10, 20, 25].find(st => capped / st <= 5) || 25;
  const hi = Math.min(Math.ceil(capped / step - 1e-9) * step, 100);
  const y = v => mt + ph - v / hi * ph;
  const x = i => ml + (i + 0.5) * pw / labels.length;
  const ticks = Array.from({ length: Math.round(hi / step) + 1 }, (_, i) => i * step);
  let svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${T.sec_curve}">`;
  for (const t of ticks) svg += `<line x1="${ml}" x2="${W - mr}" y1="${y(t)}" y2="${y(t)}" class="grid"/><text x="${ml - 8}" y="${y(t) + 4}" text-anchor="end" class="ax">${t.toFixed(0)}%</text>`;
  if (!ebOn) svg += `<rect x="${x(3) - pw / labels.length / 2}" y="${mt}" width="${pw / labels.length * 11}" height="${ph}" class="band"/>`;
  labels.forEach((l, i) => { svg += `<text x="${x(i)}" y="${H - mb + 18}" text-anchor="middle" class="ax">${l}</text>`; });
  svg += `<text x="${ml + pw / 2}" y="${H - 6}" text-anchor="middle" class="ax">${T.x_axis}</text>`;
  series.forEach((s, si) => {
    svg += `<path d="${smoothPath(vals[si].map((v, i) => [x(i), y(v)]))}" fill="none" stroke="${s.color}" stroke-width="2"/>`;
    vals[si].forEach((v, i) => { svg += `<circle cx="${x(i)}" cy="${y(v)}" r="3" fill="${s.color}" stroke="var(--surface)" stroke-width="2"/>`; });
    if (series.length > 1) {
      const lastY = y(vals[si][labels.length - 1]);
      svg += `<text x="${W - mr + 8}" y="${lastY + 4 + (si - (series.length - 1) / 2) * 13}" class="dl">${s.name}</text>`;
    }
  });
  svg += `<line id="xhair" x1="0" x2="0" y1="${mt}" y2="${mt + ph}" class="xhair" style="display:none"/>`;
  labels.forEach((l, i) => { svg += `<rect x="${x(i) - pw / labels.length / 2}" y="${mt}" width="${pw / labels.length}" height="${ph}" fill="transparent" data-i="${i}" class="hit"/>`; });
  svg += "</svg>";
  const box = document.getElementById("curve");
  box.innerHTML = svg;
  document.getElementById("curveLegend").innerHTML = series.map(s => `<span><b>${metricLabel(state.metric)}</b> · ${s.name} <small>n=${fmt(s.nd.n)} · mean ${s.nd.mean.toFixed(1)}${state.score === "eb" && E ? ` · k=${E.k.toFixed(2)}` : ""}${s.up ? ` · ${T.legend_upright} ${(s.up.false / (s.up.true + s.up.false + s.up.null) * 100).toFixed(1)}%` : ""}</small></span>`).join("");
  const tip = document.getElementById("tip");
  const xh = box.querySelector("#xhair");
  box.querySelectorAll(".hit").forEach(r => {
    r.onmousemove = ev => {
      const i = +r.dataset.i;
      xh.setAttribute("x1", x(i)); xh.setAttribute("x2", x(i)); xh.style.display = "";
      tip.innerHTML = `<b>${labels[i]}</b>` + series.map((s, si) => `<div><i class="sw" style="background:${s.color}"></i>${s.name}<span>${vals[si][i].toFixed(2)}% · ${fmt(state.mode === "dist" ? s.nd.hist[i] : s.nd.hist.slice(i).reduce((a, b) => a + b, 0))}</span></div>`).join("");
      tip.style.display = "block";
      const rb = box.getBoundingClientRect();
      const left = ev.clientX - rb.left + 14;
      tip.style.left = Math.min(left, rb.width - tip.offsetWidth - 4) + "px";
      tip.style.top = (ev.clientY - rb.top + 14) + "px";
    };
    r.onmouseleave = () => { tip.style.display = "none"; xh.style.display = "none"; };
  });
}
function render() {
  renderCurve();
}
const S0 = __S__;
const SE = __SE__;
const SS = { raw: S0, eb: SE };
const S = SE || S0;
const sampleScore = { value: SE ? "eb" : "raw" };
const sampleAr = { value: "1:1" };
const sampleBin = { value: null };
function cur() { return SS[sampleScore.value]; }
function sc2(v) { return v === null || v === undefined ? "–" : (Math.round(v * 10) / 10).toString(); }
function binOrder() {
  const bins = cur().samples[sampleAr.value] || {};
  return [...cur().hist_labels].reverse().filter(l => bins[l]);
}
function tabRow(id, items, sel, onPick) {
  const box = document.getElementById(id);
  box.innerHTML = items.map(([v, label]) => `<button type="button" class="tab" data-v="${esc(v)}" aria-pressed="${v === sel.value}">${label}</button>`).join("");
  box.querySelectorAll("button").forEach(b => b.onclick = () => {
    sel.value = b.dataset.v;
    box.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b));
    onPick();
  });
}
function buildSampleTabs() {
  if (!S) return;
  if (S0 && SE) tabRow("sampleScoreTabs", [["eb", T.score_eb], ["raw", T.score_raw]], sampleScore, () => buildSampleTabs());
  const arOrder = D.ar_labels.filter(a => cur().samples[a]);
  if (!cur().samples[sampleAr.value]) sampleAr.value = arOrder[0];
  tabRow("sampleArTabs", arOrder.map(a => [a, a]), sampleAr, () => buildSampleTabs());
  const order = binOrder();
  if (!order.includes(sampleBin.value)) sampleBin.value = order[0];
  const bins = cur().samples[sampleAr.value];
  tabRow("sampleBinTabs", order.map(l => [l, `${esc(l)} <small>${fmt(bins[l].count)}</small>`]), sampleBin, () => renderSamples());
  renderSamples();
}
function upText(v) { return v === null || v === undefined ? T.upright_null : String(v); }
function caption(im) {
  if (im.eb_total !== undefined) {
    return `<b>${T.lab_eb} ${sc2(im.eb_total)}</b> · ${T.lab_raw} ${sc2(im.raw_total)}<br>${T.lab_raw} Q ${sc2(im.l1.Quality)} · A ${sc2(im.l1.Aesthetics)} · C ${sc2(im.l1["Creative Generation"])}`;
  }
  return `<b>${T.lab_raw} ${sc2(im.total)}</b><br>Q ${sc2(im.l1.Quality)} · A ${sc2(im.l1.Aesthetics)} · C ${sc2(im.l1["Creative Generation"])}`;
}
function renderSamples() {
  if (!S) return;
  const l = sampleBin.value;
  const b = (cur().samples[sampleAr.value] || {})[l];
  if (!b) { document.getElementById("sampleBins").innerHTML = ""; return; }
  const figs = b.images.map((im, i) => `<figure title="${esc(im.source)} · ${im.width}×${im.height} · ${im.uuid}"><div class="frame">${im.upright === false ? `<span class="badge">${T.upright_badge}</span>` : ""}<img loading="lazy" data-bin="${esc(l)}" data-i="${i}" src="${im.file}" alt="${esc(im.source)} ${im.width}×${im.height}"></div><figcaption>${caption(im)}</figcaption></figure>`).join("");
  const scoreName = sampleScore.value === "eb" ? T.lab_eb : T.lab_raw;
  document.getElementById("sampleBins").innerHTML = `<div class="binblock"><div class="binhead"><b>${scoreName} ${esc(l)}</b><span>${T.bin_count.replace("{n}", fmt(b.count))}</span></div><div class="thumbs">${figs}</div></div>`;
}
const lb = { bin: null, i: 0 };
function esc(v) { return String(v ?? "–").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]); }
function lbRow(k, v) { return `<div class="row"><span class="k">${k}</span><code>${esc(v)}</code>${v ? `<button type="button" data-copy="${esc(v)}">${T.lb_copy}</button>` : ""}</div>`; }
function itemsHtml(im) {
  const names = cur().items;
  if (!im.items || !names) return "";
  const cells = names.map((p, j) => {
    const v = im.items[j];
    const cls = v === null ? "na" : v === 100 ? "hi" : v === 0 ? "lo" : "";
    return `<span class="it ${cls}" title="${esc(p)}">${esc(p.split("/")[2])} <b>${v === null ? T.empty : v}</b></span>`;
  }).join("");
  return `<div class="row"><span class="k">${T.items_title}</span><div class="items">${cells}</div></div>`;
}
function lbShow() {
  const list = cur().samples[sampleAr.value][lb.bin].images;
  lb.i = (lb.i + list.length) % list.length;
  const im = list[lb.i];
  const box = document.getElementById("lb");
  box.querySelector(".stage img").src = im.large || im.file;
  const head = im.eb_total !== undefined
    ? `<b>${T.lab_eb} ${sc2(im.eb_total)}</b> (Q ${sc2(im.eb_l1.Quality)} · A ${sc2(im.eb_l1.Aesthetics)} · C ${sc2(im.eb_l1["Creative Generation"])}) · ${T.lab_raw} ${sc2(im.raw_total)} (Q ${sc2(im.l1.Quality)} · A ${sc2(im.l1.Aesthetics)} · C ${sc2(im.l1["Creative Generation"])})`
    : `<b>${T.lab_raw} ${sc2(im.total)}</b> · Q ${sc2(im.l1.Quality)} · A ${sc2(im.l1.Aesthetics)} · C ${sc2(im.l1["Creative Generation"])}`;
  box.querySelector(".info").innerHTML =
    `<div class="meta">${head} · ${esc(im.source)} · ${im.width}×${im.height} · ${sampleAr.value} · [${esc(lb.bin)}] ${lb.i + 1}/${list.length}</div>` +
    `<div class="row"><span class="k">upright_orientation</span><code class="${im.upright === false ? "cap-flag" : ""}">${esc(upText(im.upright))}</code></div>` +
    itemsHtml(im) + lbRow("uuid", im.uuid) + lbRow("image_s3_range", im.uri) + lbRow("original_data_path", im.original) +
    `<div class="hint">${T.lb_hint}</div>`;
  box.querySelectorAll("[data-copy]").forEach(b => b.onclick = () => {
    navigator.clipboard.writeText(b.dataset.copy).then(() => { b.textContent = T.lb_copied; setTimeout(() => { b.textContent = T.lb_copy; }, 1200); });
  });
  box.hidden = false;
}
function lbClose() { document.getElementById("lb").hidden = true; }
if (S) {
  document.getElementById("sampleBins").addEventListener("click", e => {
    const img = e.target.closest("img[data-bin]");
    if (!img) return;
    lb.bin = img.dataset.bin; lb.i = +img.dataset.i; lbShow();
  });
  const box = document.getElementById("lb");
  box.querySelector(".prev").onclick = () => { lb.i -= 1; lbShow(); };
  box.querySelector(".next").onclick = () => { lb.i += 1; lbShow(); };
  box.querySelector(".close").onclick = lbClose;
  box.querySelector(".stage img").onclick = lbClose;
  box.addEventListener("click", e => { if (e.target === box || e.target.classList.contains("stage")) lbClose(); });
  document.addEventListener("keydown", e => {
    if (box.hidden) return;
    if (e.key === "Escape") lbClose();
    else if (e.key === "ArrowLeft") { lb.i -= 1; lbShow(); }
    else if (e.key === "ArrowRight") { lb.i += 1; lbShow(); }
  });
  buildSampleTabs();
}
function showPage(name) {
  document.querySelectorAll(".pagetabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.page === name));
  document.querySelectorAll("[data-pagebody]").forEach(el => { el.hidden = el.dataset.pagebody !== name; });
  if (name === "samples") renderSamples();
}
document.querySelectorAll(".pagetabs button").forEach(b => b.onclick = () => { history.replaceState(null, "", "#" + b.dataset.page); showPage(b.dataset.page); });
buildTabs();
render();
showPage(location.hash === "#samples" && S ? "samples" : location.hash === "#calib" ? "calib" : "curve");
"""


EB_HIST_EDGES = [50, 52, 54, 55, 56, 57, 57.5, 58.5, 59, 59.5, 60, 60.5, 61, 61.5, 62, 63, 64, 65]


def eb_labels():
    e = EB_HIST_EDGES
    return [f"<{e[0]:g}"] + [f"{a:g}-{b:g}" for a, b in zip(e[:-1], e[1:])] + [f">={e[-1]:g}"]


def eb_rebinned(eb):
    width = eb["fine_bin_width"]
    out = {}
    for scenario, groups in eb["result"].items():
        for group, block in groups.items():
            nodes = {}
            for path, nd in block["nodes"].items():
                hist = [0] * (len(EB_HIST_EDGES) + 1)
                for i, c in enumerate(nd["fine"]):
                    if c:
                        hist[bisect.bisect_right(EB_HIST_EDGES, round(i * width, 6))] += c
                nodes[path] = {"n": nd["n"], "mean": nd["mean"], "hist": hist}
            out.setdefault(scenario, {})[group] = {"images": block["images"], "nodes": nodes}
    return out


def build(lang, data, samples, eb, samples_eb):
    t = TEXT[lang]
    meta = samples_eb or samples
    if meta:
        t = dict(t, sec_samples_note=t["sec_samples_note"].format(per=meta["per_bucket"], seed=meta["seed"], ver=meta["table_version"]))
    all_ar = data["result"]["all"]["all_ar"]["images"]
    up = data["result"]["all"]["all_ar"]["flags"]["Quality/Orientation/upright_orientation"]
    up_false = up["false"]
    up_total = up["true"] + up["false"] + up["null"]
    js = JS.replace("__T__", json.dumps(t, ensure_ascii=False)).replace(
        "__D__", json.dumps({k: data[k] for k in ("result", "ar_labels", "hist_labels")}, ensure_ascii=False)
    ).replace("__S__", json.dumps(samples, ensure_ascii=False) if samples else "null").replace(
        "__SE__", json.dumps(samples_eb, ensure_ascii=False) if samples_eb else "null"
    ).replace(
        "__E__", json.dumps({"result": eb_rebinned(eb), "k": eb["estimate"]["pooled"]["k"], "hist_labels": eb_labels()}) if eb else "null"
    )
    score_seg = (
        f'<div class="seg" id="scoreSeg"><span>{t["score"]}</span><button type="button" data-v="raw" aria-pressed="false">{t["score_raw"]}</button>'
        f'<button type="button" data-v="eb" aria-pressed="true">{t["score_eb"]}</button></div>'
        if eb
        else ""
    )
    sample_tab = f'<button type="button" role="tab" data-page="samples" aria-selected="false">{t["page_samples"]}</button>' if meta else ""
    score_tabs = f'<div class="tabgroup"><span class="tg">{t["score"]}</span><span id="sampleScoreTabs" class="tabrow"></span></div>' if samples and samples_eb else ""
    sample_body = (
        f'<section class="card" data-pagebody="samples" hidden><h2>{t["sec_samples"]}</h2><p class="note">{t["sec_samples_note"]}</p>'
        f'{score_tabs}<div class="tabgroup"><span class="tg">{t["ar"]}</span><span id="sampleArTabs" class="tabrow"></span></div>'
        f'<div class="tabgroup"><span class="tg">{t["bin_tab"]}</span><span id="sampleBinTabs" class="tabrow"></span></div>'
        '<div id="sampleBins" style="display:grid;gap:16px"></div></section>'
        '<div id="lb" class="lb" hidden><div class="stage"><img alt=""><button type="button" class="nav prev">‹</button><button type="button" class="nav next">›</button><button type="button" class="close">×</button></div><div class="info"></div></div>'
        if meta
        else ""
    )
    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title']}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@600;700&display=swap">
{CALIB_HEAD}
<style>{CSS}{CALIB_CSS}</style>
</head>
<body>
<div class="wrap">
<header>
<div class="eyebrow">{t['eyebrow']}</div>
<h1>{t['title']}</h1>
<p class="lede">{t['lede']}</p>
</header>
<div class="kpis">
<div class="kpi"><div class="label">{t['kpi_rows']}</div><div class="value">{all_ar:,}</div></div>
<div class="kpi"><div class="label">{t['kpi_overall']}</div><div class="value">{data['result']['all']['all_ar']['nodes']['Overall']['mean']:.1f}</div></div>
<div class="kpi"><div class="label">{t['kpi_ver']}</div><div class="value">{data['table_version']}</div></div>
<div class="kpi"><div class="label">{t['kpi_src']}</div><div class="value">{len(data['per_source'])}</div></div>
<div class="kpi"><div class="label">{t['kpi_upright']}</div><div class="value">{up_false / max(up_total, 1):.1%}</div><div class="sub">{up_false:,} / {up_total:,}</div></div>
</div>
<div class="pagetabs" role="tablist"><button type="button" role="tab" data-page="curve" aria-selected="true">{t['page_curve']}</button>{sample_tab}<button type="button" role="tab" data-page="calib" aria-selected="false">{DOC[lang]['tab']}</button></div>
<section class="card" data-pagebody="curve"><h2>{t['sec_curve']}</h2><p class="note">{t['sec_curve_note']}</p>
<div class="tabs" id="metricTabs"></div>
<div class="segs">
{score_seg}
<div class="seg" id="modeSeg"><span>{t['mode']}</span><button type="button" data-v="dist" aria-pressed="true">{t['mode_dist']}</button><button type="button" data-v="cum" aria-pressed="false">{t['mode_cum']}</button></div>
</div>
<div class="filters">
<div class="tabgroup"><span class="tg">{t['scenario']}</span><span id="scenarioTabs" class="tabrow"></span></div>
<div class="tabgroup"><span class="tg">{t['ar']}</span><span id="arTabs" class="tabrow"></span></div>
</div>
<div class="legend" id="curveLegend"></div>
<div class="chartbox" id="curveBox"><div class="chart" id="curve"></div><div class="tip" id="tip"></div></div>
</section>
{sample_body}
{calibration_section(lang, data['result']['all']['all_ar']['nodes'], all_ar)}
</div>
<script>{js}{CALIB_JS}</script>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stats_json", required=True)
    parser.add_argument("--output_prefix", required=True)
    parser.add_argument("--samples_json", default=None)
    parser.add_argument("--eb_json", default=None)
    parser.add_argument("--samples_eb_json", default=None)
    args = parser.parse_args()
    data = json.load(open(args.stats_json))
    samples = json.load(open(args.samples_json)) if args.samples_json else None
    eb = json.load(open(args.eb_json)) if args.eb_json else None
    samples_eb = json.load(open(args.samples_eb_json)) if args.samples_eb_json else None
    for lang, suffix in (("zh", ""), ("en", "_en")):
        path = f"{args.output_prefix}{suffix}.html"
        with open(path, "w") as f:
            f.write(build(lang, data, samples, eb, samples_eb))
        print(path)


if __name__ == "__main__":
    main()

import argparse
import html
import json
import subprocess
from pathlib import Path

S3_OMNI = Path.home() / "Project/bashrc/s3_omni.py"
RESULTS = "gcs:nv-00-10206-vfm/debug/xingqianx/evaluation_results"
BASELINE = f"{RESULTS}/qimagebench_baseline/default"
REPORT_DIR = Path.home() / "Project/trichord/reports/cosmos4_t2i_leaderboard_pushing/qimagebench_baseline"
CACHE_DIR = Path.home() / ".cache/qimagebench_winrate"
ORACLE_DIR = f"{RESULTS}/qimagebench/c4dense_qk19_sq"
MANIFEST_DIR = "gcs:nv-00-10206-vfm/debug/xingqianx/evaluation/qimagebench"
MANIFESTS = ["arena1000", "cosmos500"]

MODELS = [
    {"run": "gpt_image_2p5_sunburst_quality_low", "zh": "GPT-image-2.5 sunburst，quality low", "en": "GPT-image-2.5 sunburst, quality low"},
    {"run": "nano_banana_2p1", "zh": "Nano Banana 2.1", "en": "Nano Banana 2.1"},
    {"run": "minimax_h3_image_pe", "zh": "MiniMax-H3-Image，pe", "en": "MiniMax-H3-Image, pe"},
    {"run": "ming_image_0p2_design_pe", "zh": "Ming-Image-0.2-Design，pe", "en": "Ming-Image-0.2-Design, pe"},
    {"run": "qwen_image_2p1_pe", "zh": "Qwen-Image 2.1，pe", "en": "Qwen-Image 2.1, pe"},
    {"run": "ideogram4_nf4", "zh": "Ideogram 4 nf4（9.3B×2）", "en": "Ideogram 4 nf4 (9.3B×2)"},
    {"run": "flux3_klein_base", "zh": "FLUX.3 klein-base（5.6B）", "en": "FLUX.3 klein-base (5.6B)"},
    {"run": "fibo2_dev", "zh": "Fibo 2.0 dev（8.1B）", "en": "Fibo 2.0 dev (8.1B)"},
    {"run": "nemotron_labs_image_30b_a3b_nope", "zh": "Nemotron-Labs-Image-30B-A3B，nope", "en": "Nemotron-Labs-Image-30B-A3B, nope"},
    {
        "run": "exp009_sft0_uhq_iter31k",
        "zh": "cosmos3-super-text2image 1:1",
        "en": "cosmos3-super-text2image 1:1",
        "folder": f"{RESULTS}/qimagebench/c3json_opus4p7/exp009_sft0_uhq_iter31k",
        "cos": True,
    },
    {
        "run": "c3p5_ultra_v1p7_348k_poster20_10k_gptimg100_iter20000_1024",
        "zh": "cosmos4 GPT oracle（cfg 4，1024²）",
        "en": "cosmos4 GPT oracle (cfg 4, 1024²)",
        "folder": f"{ORACLE_DIR}/c3p5_ultra_v1p7_348k_poster20_10k_gptimg100_iter20000_1024",
        "cos": True,
        "c4": True,
    },
    {
        "run": "c3p5_ultra_v1p7_348k_poster20_20k_uhq1m75_iter30000",
        "zh": "cosmos4 noGPT oracle（cfg 4，960²）",
        "en": "cosmos4 noGPT oracle (cfg 4, 960²)",
        "folder": f"{ORACLE_DIR}/c3p5_ultra_v1p7_348k_poster20_20k_uhq1m75_iter30000",
        "cos": True,
        "c4": True,
    },
]
ANCHORS = [
    ("B0", "gpt_image_2p5_sunburst_quality_low"),
    ("B1", "minimax_h3_image_pe"),
    ("B2", "qwen_image_2p1_pe"),
]
SUBSETS = ["arena1000", "cosmos500", "arena1000_ocr", "arena1000_noocr"]
DIMS = ["Quality", "Aesthetics", "Alignment", "Real-world Fidelity", "Creative Generation"]
GREEN = "34,163,58"
RED = "227,73,72"

TEXT = {
    "zh": {
        "lang": "zh-CN",
        "title": "QImageBench 基线 A/B 胜率",
        "anchor_vs": "对 {name}",
        "t1_title": "总胜率与分子集",
        "t1_sub": "按全部 prompt 的胜率从高到低排。胜/平/负按 prompt 计；success 是有效比较数，judge 输出解析失败的 prompt 不算。悬停任一胜率格可看胜/平/负。",
        "t2_title": "分维度胜率",
        "t2_sub": "每个 L1 维度单独一个判决；Real-world Fidelity 和 Creative Generation 只在适用的 prompt 上判，所以参与比较的 prompt 比其他维度少。",
        "model": "模型",
        "run": "run",
        "all": "全部",
        "wtl": "胜/平/负",
        "success": "success",
        "failed": "judge 失败 {failed} 条",
        "subset": {"arena1000": "arena1000", "cosmos500": "cosmos500", "arena1000_ocr": "arena1000 OCR", "arena1000_noocr": "arena1000 非 OCR"},
    },
    "en": {
        "lang": "en",
        "title": "QImageBench baseline A/B win rate",
        "anchor_vs": "vs {name}",
        "t1_title": "Overall and subset win rate",
        "t1_sub": "Sorted by win rate over all prompts. Wins, ties and losses count prompts; success is the number of valid comparisons, leaving out prompts whose judge output failed to parse. Hover over any win-rate cell to see wins/ties/losses.",
        "t2_title": "Win rate by dimension",
        "t2_sub": "Each L1 dimension gets its own verdict. Real-world Fidelity and Creative Generation are judged only on prompts where they apply, so fewer prompts count toward them.",
        "model": "Model",
        "run": "run",
        "all": "All",
        "wtl": "W/T/L",
        "success": "success",
        "failed": "{failed} judge failures",
        "subset": {"arena1000": "arena1000", "cosmos500": "cosmos500", "arena1000_ocr": "arena1000 OCR", "arena1000_noocr": "arena1000 non-OCR"},
    },
}

TEXT_BOTH = {
    "zh": {
        **TEXT["zh"],
        "title": "QImageBench 基线 A/B 胜率（正反双向）",
        "t1_sub": "每个 prompt 正反各判一次：被测模型放图 A 判一次，放图 B 再判一次。两次结论一致才算胜或负，不一致算平局，以抵消 judge 偏向某个位置的影响。success 是两个方向都判成功的 prompt 数。按双向胜率从高到低排；悬停胜率格可看胜/平/负。",
        "t2_sub": "每个 L1 维度单独判，同样要求正反一致才计胜负。Real-world Fidelity 和 Creative Generation 只在适用的 prompt 上判，所以参与比较的 prompt 比其他维度少。",
    },
    "en": {
        **TEXT["en"],
        "title": "QImageBench baseline A/B win rate (both orders)",
        "t1_sub": "Every prompt is judged twice: once with the model under test as Image A and once as Image B. A prompt counts as a win or a loss only when both orders agree; any disagreement counts as a tie, which cancels the judge's preference for one slot. Success is the number of prompts judged successfully in both orders. Sorted by the two-order win rate; hover over a win-rate cell to see W/T/L.",
        "t2_sub": "Each L1 dimension is judged on its own, again counting a win or loss only when both orders agree. Real-world Fidelity and Creative Generation are judged only on prompts where they apply, so fewer prompts count toward them.",
    },
}

CSS = """
:root {
  --bg: #f7f8f9; --surface: #ffffff; --ink: #15191d; --ink-2: #4c545c; --ink-3: #7b838b;
  --rule: #dfe3e7; --noise: #eceff2; --accent: #2a78d6;
  --font-body: "Noto Sans SC", "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #141618; --surface: #1c1f22; --ink: #eef0f2; --ink-2: #b9c0c6; --ink-3: #8a929a;
    --rule: #30353a; --noise: #262a2e; --accent: #3987e5;
  }
}
:root[data-theme="dark"] {
  --bg: #141618; --surface: #1c1f22; --ink: #eef0f2; --ink-2: #b9c0c6; --ink-3: #8a929a;
  --rule: #30353a; --noise: #262a2e; --accent: #3987e5;
}
body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font-body); font-size: 15px; line-height: 1.7; }
.page { max-width: 1600px; margin: 0 auto; padding-block: 40px 64px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: flex; flex-direction: column; gap: 40px; }
header { display: flex; flex-direction: column; gap: 8px; }
h1 { font-size: 30px; line-height: 1.3; margin: 0; font-weight: 700; text-wrap: balance; }
h2 { font-size: 20px; margin: 0; font-weight: 700; text-wrap: balance; }
p { margin: 0; max-width: 76ch; color: var(--ink-2); }
section { display: flex; flex-direction: column; gap: 14px; min-width: 0; }
b { color: var(--ink); font-weight: 600; }
code { font-family: var(--font-mono); font-size: 0.86em; background: var(--noise); padding: 1px 5px; border-radius: 3px; overflow-wrap: anywhere; }
.tabs { display: flex; flex-wrap: wrap; gap: 4px; border-bottom: 1px solid var(--rule); }
.tabs button { font: 600 15px var(--font-body); padding: 9px 16px; margin-bottom: -1px; border: 0; border-bottom: 2px solid transparent; background: none; color: var(--ink-3); cursor: pointer; }
.tabs button:hover { color: var(--ink); }
.tabs button[aria-selected="true"] { color: var(--ink); border-bottom-color: var(--accent); }
.tabs button:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; border-radius: 4px; }
.panel { display: flex; flex-direction: column; gap: 22px; padding-top: 18px; }
.panel[hidden] { display: none; }
.fig { display: flex; flex-direction: column; gap: 8px; min-width: 0; }
.fig-title { font-weight: 600; font-size: 15px; }
.fig-sub { font-size: 13px; color: var(--ink-3); max-width: none; }
.tbl-wrap { overflow-x: auto; background: var(--surface); border: 1px solid var(--rule); border-radius: 6px; }
table { border-collapse: collapse; font-size: 13px; width: 100%; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 7px 12px; border-bottom: 1px solid var(--rule); white-space: nowrap; }
tbody tr:last-child td { border-bottom: 0; }
th { color: var(--ink-3); font-weight: 500; }
td.num, th.num { text-align: right; font-family: var(--font-mono); }
td.run { font-family: var(--font-mono); font-size: 12px; color: var(--ink-3); }
td.wr { font-weight: 600; color: var(--ink); }
td.na { color: var(--ink-3); }
tr.cos td:first-child, tr.cos td.run { background: rgba(120, 210, 120, 0.10); }
tr.cos.c4 td:first-child, tr.cos.c4 td.run { background: rgba(40, 160, 70, 0.16); }
tr.cos td:first-child { font-weight: 600; }
@media (max-width: 560px) { h1 { font-size: 24px; } }
""".replace("RED", RED).replace("GREEN", GREEN)

JS = """
(() => {
  const tabs = [...document.querySelectorAll('.tabs [role="tab"]')];
  const show = (id, push) => {
    tabs.forEach(t => {
      const on = t.dataset.tab === id;
      t.setAttribute("aria-selected", on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById("panel-" + t.dataset.tab).hidden = !on;
    });
    if (push) history.replaceState(null, "", "#" + id);
  };
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => show(t.dataset.tab, true));
    t.addEventListener("keydown", e => {
      const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (!step) return;
      const next = tabs[(i + step + tabs.length) % tabs.length];
      next.focus();
      show(next.dataset.tab, true);
    });
  });
  const hash = location.hash.slice(1);
  show(tabs.some(t => t.dataset.tab === hash) ? hash : tabs[0].dataset.tab, false);
})();
"""


def esc(value: object) -> str:
    return html.escape(str(value))


def run_folder(model: dict) -> str:
    return model.get("folder", f"{BASELINE}/{model['run']}")


def download(src: str, dest: Path) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        subprocess.run(["/usr/bin/python3", str(S3_OMNI), "dl", src, str(dest)], capture_output=True, text=True, check=False)
    return dest.exists()


def fetch(cache_dir: Path, model: dict, anchor_run: str) -> dict | None:
    slim_path = cache_dir / f"{model['run']}__{anchor_run}.json"
    if slim_path.exists():
        slim = json.loads(slim_path.read_text())
        if "verdicts" in slim:
            return slim
    full_path = cache_dir / "full" / slim_path.name
    if not download(f"{run_folder(model)}/qimagebench_compare_{anchor_run}.json", full_path):
        return None
    data = json.loads(full_path.read_text())
    slim = {key: data[key] for key in ("input_folder", "compare_with", "success_count", "failed_status_count", "winrate")}
    slim["verdicts"] = {
        prompt_id: {"ok": value.get("status") == "ok", "level1": value.get("level1", {})}
        for prompt_id, value in data["breakdown"].items()
    }
    slim_path.write_text(json.dumps(slim))
    full_path.unlink()
    return slim


def load_groups(cache_dir: Path) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {"overall": []}
    for blend in MANIFESTS:
        path = cache_dir / "manifests" / f"{blend}.json"
        if not download(f"{MANIFEST_DIR}/{blend}.json", path):
            raise FileNotFoundError(f"cannot download manifest {MANIFEST_DIR}/{blend}.json")
        manifest = json.loads(path.read_text())
        rows = manifest["benchmark"] if isinstance(manifest, dict) else manifest
        ids = [str(row["id"]) for row in rows]
        groups["overall"] += ids
        groups[blend] = ids
        if all(row.get("ocr") is not None for row in rows):
            groups[f"{blend}_ocr"] = [str(row["id"]) for row in rows if row["ocr"]]
            groups[f"{blend}_noocr"] = [str(row["id"]) for row in rows if not row["ocr"]]
    return groups


def total_stat(result: dict | None, subset: str = "overall", dim: str = "TOTAL") -> dict | None:
    if result is None:
        return None
    return result["winrate"].get(subset, {}).get("level1", {}).get(dim)


def sign(value: float) -> int:
    return 0 if abs(value) < 1e-9 else (1 if value > 0 else -1)


def preference(verdict: dict | None, dim: str) -> float | None:
    if verdict is None:
        return None
    level1 = verdict["level1"]
    if dim != "TOTAL":
        return level1.get(dim)
    if not verdict["ok"] or not level1:
        return None
    return sum(level1.values()) / len(level1)


def agreed_stats(forward: dict, reverse: dict, prompt_ids: list[str], dim: str) -> dict | None:
    signs = []
    for prompt_id in prompt_ids:
        as_a = preference(forward["verdicts"].get(prompt_id), dim)
        as_b = preference(reverse["verdicts"].get(prompt_id), dim)
        if as_a is None or as_b is None:
            continue
        sign_a, sign_b = sign(as_a), -sign(as_b)
        signs.append(sign_a if sign_a == sign_b else 0)
    if not signs:
        return None
    win, tie, loss = signs.count(1), signs.count(0), signs.count(-1)
    return {"n": len(signs), "win": win, "tie": tie, "loss": loss, "winrate": 100.0 * (win + 0.5 * tie) / len(signs)}


def both_orders(forward: dict | None, reverse: dict | None, groups: dict[str, list[str]]) -> dict | None:
    if forward is None or reverse is None:
        return None
    winrate = {}
    for subset, prompt_ids in groups.items():
        dims = {}
        for dim in ("TOTAL", *DIMS):
            stats = agreed_stats(forward, reverse, prompt_ids, dim)
            if stats is not None:
                dims[dim] = stats
        winrate[subset] = {"level1": dims}
    total = len(groups["overall"])
    valid = winrate["overall"]["level1"].get("TOTAL", {}).get("n", 0)
    return {
        "success_count": f"{valid}/{total}",
        "failed_status_count": total - valid,
        "winrate": winrate,
    }


def tint(winrate: float) -> str:
    delta = max(-1.0, min(1.0, (winrate - 50.0) / 50.0))
    rgb = GREEN if delta > 0 else RED
    return f"background:rgba({rgb},{abs(delta) * 0.65:.3f})"


def wr_cell(stat: dict | None, t: dict) -> str:
    if stat is None:
        return '<td class="num na">-</td>'
    winrate = stat["winrate"]
    tip = f"{t['wtl']} {stat['win']}/{stat['tie']}/{stat['loss']}"
    return f'<td class="num wr" style="{tint(winrate)}" title="{esc(tip)}">{winrate:.1f}</td>'


def success_cell(result: dict, stat: dict, t: dict) -> str:
    total = result["success_count"].split("/")[1]
    tip = t["failed"].format(failed=result["failed_status_count"])
    return f'<td class="num" title="{esc(tip)}">{stat["n"]}/{total}</td>'


def plain_cell(text: str) -> str:
    return f'<td class="num">{text}</td>'


def na_cells(count: int) -> str:
    return '<td class="num na">-</td>' * count


def name_cells(model: dict, lang: str) -> str:
    return f"<td>{esc(model[lang])}</td><td class=\"run\">{esc(model['run'])}</td>"


def row_class(model: dict) -> str:
    if model.get("c4"):
        return ' class="cos c4"'
    return ' class="cos"' if model.get("cos") else ""


def ordered(models: list[dict], results: dict, label: str) -> list[dict]:
    def key(model: dict) -> tuple[int, float]:
        stat = total_stat(results.get((model["run"], label)))
        return (0, -stat["winrate"]) if stat else (1, 0.0)

    return sorted(models, key=key)


def table_overall(models: list[dict], results: dict, label: str, lang: str, t: dict) -> str:
    head = (
        f"<tr><th>{t['model']}</th><th>{t['run']}</th><th class=\"num\">{t['all']}</th><th class=\"num\">{t['wtl']}</th>"
        f"<th class=\"num\">{t['success']}</th>"
        + "".join(f'<th class="num">{esc(t["subset"][s])}</th>' for s in SUBSETS)
        + "</tr>"
    )
    rows = []
    for model in models:
        result = results.get((model["run"], label))
        stat = total_stat(result)
        cells = name_cells(model, lang)
        if stat is None:
            cells += na_cells(3 + len(SUBSETS))
        else:
            cells += wr_cell(stat, t)
            cells += plain_cell(f"{stat['win']}/{stat['tie']}/{stat['loss']}")
            cells += success_cell(result, stat, t)
            cells += "".join(wr_cell(total_stat(result, subset), t) for subset in SUBSETS)
        rows.append(f"<tr{row_class(model)}>{cells}</tr>")
    return f'<div class="tbl-wrap"><table><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'


def table_dims(models: list[dict], results: dict, label: str, lang: str, t: dict) -> str:
    head = (
        f"<tr><th>{t['model']}</th><th>{t['run']}</th><th class=\"num\">TOTAL</th>"
        + "".join(f'<th class="num">{esc(dim)}</th>' for dim in DIMS)
        + "</tr>"
    )
    rows = []
    for model in models:
        result = results.get((model["run"], label))
        cells = name_cells(model, lang)
        if result is None:
            cells += na_cells(1 + len(DIMS))
        else:
            cells += wr_cell(total_stat(result), t)
            cells += "".join(wr_cell(total_stat(result, "overall", dim), t) for dim in DIMS)
        rows.append(f"<tr{row_class(model)}>{cells}</tr>")
    return f'<div class="tbl-wrap"><table><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'


def render(lang: str, results: dict, text: dict) -> str:
    t = text[lang]
    names = {model["run"]: model[lang] for model in MODELS}
    tab_buttons = []
    panels = []
    for index, (label, anchor_run) in enumerate(ANCHORS):
        models = [model for model in MODELS if model["run"] != anchor_run]
        rows = ordered(models, results, label)
        selected = "true" if index == 0 else "false"
        tab_buttons.append(
            f'<button type="button" role="tab" id="tab-{label}" data-tab="{label}" aria-controls="panel-{label}" aria-selected="{selected}">'
            f"{esc(names[anchor_run])}</button>"
        )
        heading = t["anchor_vs"].format(name=names[anchor_run])
        panels.append(
            f'<div class="panel" role="tabpanel" id="panel-{label}" aria-labelledby="tab-{label}"{"" if index == 0 else " hidden"}>'
            f'<div class="fig"><div class="fig-title">{esc(t["t1_title"])} · {esc(heading)}</div><p class="fig-sub">{t["t1_sub"]}</p>'
            f"{table_overall(rows, results, label, lang, t)}</div>"
            f'<div class="fig"><div class="fig-title">{esc(t["t2_title"])} · {esc(heading)}</div><p class="fig-sub">{t["t2_sub"]}</p>'
            f"{table_dims(rows, results, label, lang, t)}</div></div>"
        )
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(t['title'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;700&family=JetBrains+Mono:wght@400;600&display=swap">
<style>{CSS}</style>
</head>
<body>
<div class="page">
  <header>
    <h1>{esc(t['title'])}</h1>
  </header>
  <section>
    <div class="tabs" role="tablist">{''.join(tab_buttons)}</div>
    {''.join(panels)}
  </section>
</div>
<script>{JS}</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache_dir", type=Path, default=CACHE_DIR)
    parser.add_argument("--out_dir", type=Path, default=REPORT_DIR)
    args = parser.parse_args()
    args.cache_dir.mkdir(parents=True, exist_ok=True)
    by_run = {model["run"]: model for model in MODELS}
    groups = load_groups(args.cache_dir)
    results: dict[tuple[str, str], dict | None] = {}
    combined: dict[tuple[str, str], dict | None] = {}
    for label, anchor_run in ANCHORS:
        for model in MODELS:
            if model["run"] != anchor_run:
                results[(model["run"], label)] = fetch(args.cache_dir, model, anchor_run)
                reverse = fetch(args.cache_dir, by_run[anchor_run], model["run"])
                combined[(model["run"], label)] = both_orders(results[(model["run"], label)], reverse, groups)
    (args.out_dir / "qimagebench_baseline_winrate.html").write_text(render("zh", results, TEXT))
    (args.out_dir / "qimagebench_baseline_winrate_en.html").write_text(render("en", results, TEXT))
    (args.out_dir / "qimagebench_baseline_winrate_improved.html").write_text(render("zh", combined, TEXT_BOTH))
    (args.out_dir / "qimagebench_baseline_winrate_en_improved.html").write_text(render("en", combined, TEXT_BOTH))
    done = sum(1 for value in results.values() if value is not None)
    done_both = sum(1 for value in combined.values() if value is not None)
    print(f"{done}/{len(results)} forward, {done_both}/{len(combined)} both orders -> {args.out_dir}")


if __name__ == "__main__":
    main()

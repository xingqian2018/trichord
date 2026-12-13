"""「代码细分」：val_loss 测试子 tab 里一个默认折叠的表（用户 12-12："咱们的汇报网页上，可能专门针对他这个表格，搞个类似的放，就叫做代码细分，
平常的是fold的，unfold就是个表格"）。照 Runlong 比 MiMo-2.5-Pro-Base / MiMo-2.6-Pro-RL 的那张表：每行一个代码集合，每列一个模型，值是 BPB
（8K 窗口，doc-isolated），越低越好；最后一列是本 run 最新 checkpoint 相对 Qwen3-30B-A3B-Base 的差。

数据（全是已经收好的结果文件，格式相同：metrics + suites.<suite>.splits.<label>.{loss, tokens}）：
  59B v2  runs/cosmos_eval_doc_isolate/_v2/out/ULTRA59B_MUONH_KD_QBK3_V2_it<N>.json
  461B    tmp/eval461/doc_iso_out/ULTRA461B_MUONH_KD_QBK3_it<N>.json
  derisk  runs/cosmos_eval_doc_isolate/ours_prod/ULTRA59B_MUONH_KD_QBK3_iter0097330/breakdowns/8k.json
  参考    runs/cosmos_eval_doc_isolate/baseline/<代号>/breakdowns/8k.json
BPB：codefresh 和 val_v2 Python 用文件里的 metrics（03_codefresh_tw / 01_val_v2_python 的 bpb）；GitHub 各子集 = loss × N / (n_bytes × ln 2)，
N = 套件里的打分 token 数（n_tokens - 2 n_docs）、n_bytes 来自 eval_ppl_decon/suites 的 uncheatable 套件（val_metrics 的定义）。
这样算出的 MiMo-2.5 / 2.6 两列和 Runlong 的表 10 行全部一致（12-12 核对）。
"""
import glob
import json
import math
import os
import re

U = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx"
ISO = f"{U}/runs/cosmos_eval_doc_isolate"
RUN_FILES = {"59b": (f"{ISO}/_v2/out", "ULTRA59B_MUONH_KD_QBK3_V2"), "461b": (f"{U}/tmp/eval461/doc_iso_out", "ULTRA461B_MUONH_KD_QBK3")}
DERISK = (f"{ISO}/ours_prod/ULTRA59B_MUONH_KD_QBK3_iter0097330/breakdowns/8k.json", "59B derisk（step 97,330）", "59B derisk (step 97,330)")
REFS = [("QWEN3_30B_A3B_BASE", "Qwen3-30B-A3B-Base"), ("MIMO_V25_PRO_BASE", "MiMo-V2.5-Pro-Base"), ("MIMO_V26_PRO_RL", "MiMo-V2.6-Pro-RL")]
DELTA_BASE = "QWEN3_30B_A3B_BASE"
# uncheatable 套件里的 (打分 token 数 N = n_tokens - 2 n_docs, n_bytes)：数据集固定，取自 eval_ppl_decon/suites（val_metrics.load_suites）
GH = {"2026_07_github_cpp": (1135517, 4072286), "2026_07_github_python": (1237444, 4951373), "2026_07_github_javascript": (1587613, 5846766),
      "2026_07_github_other": (1637790, 5738409), "2025_12_github_cpp": (1022455, 3590767), "2025_12_github_python": (1106247, 4644414),
      "2025_12_github_javascript": (1078827, 4234469)}
ROWS = [("code", "Code BPB（2026-07 C++ / Python 均值）", "Code BPB (mean of 2026-07 C++ / Python)"),
        ("2026_07_github_cpp", "2026-07 GitHub C++", "2026-07 GitHub C++"),
        ("2026_07_github_python", "2026-07 GitHub Python", "2026-07 GitHub Python"),
        ("2026_07_github_javascript", "2026-07 GitHub JavaScript", "2026-07 GitHub JavaScript"),
        ("2026_07_github_other", "2026-07 GitHub 其他语言", "2026-07 GitHub other languages"),
        ("2025_12_github_cpp", "2025-12 GitHub C++", "2025-12 GitHub C++"),
        ("2025_12_github_python", "2025-12 GitHub Python", "2025-12 GitHub Python"),
        ("2025_12_github_javascript", "2025-12 GitHub JavaScript", "2025-12 GitHub JavaScript"),
        ("codefresh", "codefresh 整体", "codefresh overall"),
        ("val_v2_python", "val_v2 Python", "val_v2 Python")]


def bpb_of(path):
    """{行 key: BPB} of one collected result file (8K), {} when it cannot be read."""
    try:
        d = json.load(open(path))
    except (OSError, ValueError):
        return {}
    out = {}
    m = d.get("metrics") or {}
    for key, mk in (("codefresh", "03_codefresh_tw"), ("val_v2_python", "01_val_v2_python")):
        v = (m.get(mk) or {}).get("bpb")
        if isinstance(v, (int, float)):
            out[key] = v
    sp = (((d.get("suites") or {}).get("uncheatable_decon_qwen3") or {}).get("splits")) or {}
    for lab, (n, b) in GH.items():
        loss = (sp.get(lab) or {}).get("loss")
        if isinstance(loss, (int, float)):
            out[lab] = loss * n / (b * math.log(2))
    if "2026_07_github_cpp" in out and "2026_07_github_python" in out:
        out["code"] = (out["2026_07_github_cpp"] + out["2026_07_github_python"]) / 2
    return out


def run_steps(key, hide=()):
    """[(step, path)] of the run's 8K results, oldest first; steps the page hides (HIDE_CKPTS) are left out."""
    d, prefix = RUN_FILES[key]
    out = []
    for fp in glob.glob(f"{d}/{prefix}_it*.json"):
        m = re.search(rf"/{re.escape(prefix)}_it(\d+)\.json$", fp)
        if m and int(m.group(1)) not in hide:
            out.append((int(m.group(1)), fp))
    return sorted(out)


FULL = 0.03          # a difference of this many BPB to the baseline gives the full green / red
CSS = """
.codebd > summary { cursor:pointer; }
.cbtab { table-layout:fixed; min-width:1040px; } .cbtab th, .cbtab td { overflow:hidden; text-overflow:ellipsis; } .cbtab td.l { white-space:normal; }
.cbtab select { width:100%; min-width:0; font:inherit; font-size:12px; font-weight:600; padding:2px 4px; border:1px solid var(--border); border-radius:6px; background:var(--surface); color:var(--fg); }
.cbtab td.cv { white-space:nowrap; } .cbtab .dd { font-size:11px; color:var(--fg2); }
"""
# the downstream table's page code, for this table (no shared state with it): the earlier-checkpoint dropdown shows one column, the
# baseline dropdown shows one column, and every checkpoint cell gets "(difference)" and green (lower BPB) / red, full at FULL
JS = """
(function () {
  document.querySelectorAll('.codebd').forEach(function (box) {
    if (box._cb) return; box._cb = 1;
    var full = Number(box.dataset.full) || 0.03;
    function paint() {
      var bsl = box.querySelector('.cbbase'), psl = box.querySelector('.cbpast');
      if (psl) box.querySelectorAll('td[data-st]').forEach(function (td) { td.hidden = td.dataset.st !== psl.value; });
      box.querySelectorAll('tbody tr').forEach(function (row) {
        var bc = null;
        row.querySelectorAll('td[data-b]').forEach(function (td) { td.hidden = !bsl || td.dataset.b !== bsl.value; if (!td.hidden) bc = td; });
        var b = bc && bc.dataset.v !== undefined ? Number(bc.dataset.v) : NaN;
        row.querySelectorAll('td.cv').forEach(function (c) {
          var v = Number(c.dataset.v);
          if (!isFinite(b) || !isFinite(v)) { c.innerHTML = v.toFixed(4); c.style.background = ''; return; }
          var d = Number((v - b).toFixed(4)), a = Math.min(Math.abs(d) / full, 1);
          c.innerHTML = v.toFixed(4) + ' <span class="dd">(' + (d > 0 ? '+' : d < 0 ? '\\u2212' : '') + Math.abs(d).toFixed(4) + ')</span>';
          c.style.background = d === 0 ? '' : 'rgba(' + (d < 0 ? '12,163,12,' : '208,59,59,') + (0.08 + 0.52 * a).toFixed(3) + ')';
        });
      });
    }
    box.querySelectorAll('select').forEach(function (sl) { sl.onchange = paint; });
    paint();
  });
})();
"""


def section(key, short, tx, esc, public=False, hide=()):
    """HTML of the folded table for run `key` ("59b" / "461b"), laid out like the downstream table (user 12-12: "这个表格的格式，要仿造
    downstream"): a row per code set; a dropdown column of the earlier checkpoints, the latest 5 checkpoints, and a baseline dropdown as the
    last column (Qwen3-30B-A3B-Base by default); each checkpoint cell shows BPB and its difference to the baseline, green = lower BPB.
    "" when nothing can be read."""
    scored = [(st, v) for st, fp in run_steps(key, set(hide)) for v in [bpb_of(fp)] if v]
    latest, past = scored[-5:], scored[:-5]
    past0 = past[-1][0] if past else None
    refs = [(name, bpb_of(f"{ISO}/baseline/{code}/breakdowns/8k.json")) for code, name in REFS]
    if not public:
        refs.append((tx(DERISK[1], DERISK[2]), bpb_of(DERISK[0])))
    refs = [r for r in refs if r[1]]
    if not scored and not refs:
        return ""
    bdef = 0                                            # REFS[0] = Qwen3-30B-A3B-Base

    def cell(v, rk, attr=""):
        return f'<td{attr} class="cv" data-v="{v[rk]:.6f}">{v[rk]:.4f}</td>' if rk in v else f"<td{attr}>-</td>"
    body = []
    for rk, zh, en in ROWS:
        body.append(f'<tr><td class="l">{tx(zh, en)}</td>'
                    + "".join(cell(v, rk, f' data-st="{st}"' + ("" if st == past0 else " hidden")) for st, v in past)
                    + "".join(cell(v, rk) for st, v in latest)
                    + "".join(f'<td data-b="{i}"{"" if i == bdef else " hidden"}' + (f' data-v="{r[1][rk]:.6f}">{r[1][rk]:.4f}' if rk in r[1] else ">-") + "</td>"
                              for i, r in enumerate(refs))
                    + ("" if refs else "<td>-</td>") + "</tr>")
    head = (f'<th class="l">{tx("集合", "Set")}</th>'
            + ('<th><select class="cbpast">' + "".join(f'<option value="{st}"{" selected" if st == past0 else ""}>step {st:,}</option>' for st, _ in past)
               + "</select></th>" if past else "")
            + "".join(f"<th>step {st:,}</th>" for st, _ in latest)
            + ('<th><select class="cbbase">' + "".join(f'<option value="{i}"{" selected" if i == bdef else ""}>{esc(r[0])}</option>' for i, r in enumerate(refs))
               + "</select></th>" if refs else "<th>-</th>"))
    ndata = (1 if past else 0) + len(latest) + 1
    cols = '<colgroup><col style="width:22%">' + f'<col style="width:{78 / ndata:.2f}%">' * ndata + "</colgroup>"
    note = tx(f"{short}，BPB（8K 窗口，doc-isolated），越低越好，不同 tokenizer 也能直接比。括号里是和最后一列所选 baseline 的差，绿 = BPB 更低。",
              f"{short}, BPB (8K window, doc-isolated), lower is better, comparable across tokenizers. In brackets: the difference to the baseline picked in the last column; green = lower BPB.")
    return (f"<style>{CSS}</style>"
            f'<details class="card codebd" data-full="{FULL}"><summary><b>{tx("代码细分", "Code breakdown")}</b></summary>'
            f'<p class="note">{esc(note)}</p><div class="scroll"><table class="full cbtab">{cols}<thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div></details><script>{JS}</script>')

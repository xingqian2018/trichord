# Looping a Trained Transformer: What Does a Late Switch Buy?

This folder builds Runlong Liao's loop recipe page (working draft, 2026-12-02, made for Qiang Liu). It was copied from gb300:

```
/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/lp/report/qliu_page
```

The page was first served at `oci-jhb-slurm-2-vscode-01:8462/loop-8a27170953/` and shared in the C4 LLM Slack group DM (C0C69FMCN80) on 2026-12-02.

## Rebuild

```
python3 -B make_report.py
```

The script runs `build/assemble.py`, which writes the single-file page `index.html` here (gitignored). It then writes two copies:

- `reports/llm_learning/2026-12-02_loop_late_switch.html`: opens in Chinese; its title and heading are renamed to 「C4 Loop 设计」
- `reports/llm_learning/2026-12-02_loop_late_switch_en.html`: opens in English

Each copy shows one language: the wrapper removes the English / 中文 switch of the original page. The wrapper also adds a style block that widens the layout: text 700 → 1000px, wide figures and tables 930 → 1300px, side notes 214 → 284px. The overview text (names side note, intro, Eq. (1), the page-contents paragraph) and the whole Problem section (2, with Eq. (2) and (3)) are deleted; the Overview tab holds only Figure 1. The iteration section is titled 「loop 核心思想」 in Chinese and has an added subsection 「Runge–Kutta」 (background marked as added) before the Runge–Kutta reading of Eq. (8). The ladder background box at the top of the small-model section is removed. So are the side notes on the two uses of the colours and on the 12-layer screen model. The footer note (single file, inlined KaTeX, how figures are drawn) is removed from `build/src/90_appendix.html`. The wrapper also drops the status line (working draft, 2026-12-02 …) and the lede paragraph under the title, in both languages. The wrapper also turns the page into tabs: the contents list is removed and each numbered section (and the appendix) becomes a tab labelled with its contents-list entry; section numbers are dropped from the section headings; Figure 1 opens the first tab, with its K = 1 / 2 / 3 switch and no hover read-outs (the hover hint line is removed too). In-page links open the tab that holds their target. Figure 1 was redrawn in the copied sources (`build/figs_a.py`, caption in `build/src/10_overview.html`): circles are values and boxes are operations. Each pass ends in a circle Δₜ, then a box × ρₜ (ρₜ = c·eʷ, w learned, starts at 0), then a circle ρₜΔₜ; a box Σ gives the circle y = x₀ + ρ₁Δ₁ + ρ₂Δ₂ + ρ₃Δ₃. All circles are white and of one size (radius 26). Each pass has its own scalars: ρₜ = c·exp(wₜ) and rₜ = 0.5·exp(vₜ), with circles rₜΔₜ₋₁ and x₀+rₜΔₜ₋₁. Under each circle Δₜ hangs a box × r (r = 0.5·eʷ), whose output, the circle rΔₜ, sits to its left; that circle goes to a box + of the next pass, which gives the circle x₀ + rΔₜ that enters layer a. The figure is 1150 wide instead of 930; the caption says every weight is c·eʷ with one trained w per layer starting at 0. The build uses the Python standard library only and runs offline. Before any edit, the `index.html` built here is byte-identical to the original page on gb300.

## Layout

| Path | What it holds |
| --- | --- |
| `build/src/` | the text in both languages (`00_head.html` … `90_appendix.html`), `page.css` and `page.js` |
| `build/assemble.py` | inlines the text, data, figures, KaTeX and fonts into one HTML file |
| `build/chart.py`, `build/figs_*.py`, `build/pdata.py` | figure specs and tables, read from the data |
| `build/check.py`, `build/privscan.py` | the original author's checks of the built page |
| `data/` | the numbers on the page; `build/data_fresh/` overrides `data/` for the running 59B arm (to step 82,500) |
| `facts/` | the scripts that gathered `data/` from the training logs, their notes (`NOTES.txt`) and raw tool outputs |
| `vendor/` | KaTeX 0.16.11 (script, stylesheet, auto-render, fonts) |
| `make_report.py` | the trichord wrapper |

## Refreshing the data

`facts/*.py` and `build/refresh_fork.py` read training logs under the absolute gb300 path above. They only run on gb300. On any other machine, the page is rebuilt from the saved `data/` and `build/data_fresh/`.

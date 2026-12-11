# QImageBench Score Summary (2026-11-08)

Summary of QImageBench scores for 6 public models and 2 Cosmos3 checkpoints.
For UGB results on the same public models, see [ugb_baseline_summary_20261023_en.md](../ugb_baseline/ugb_baseline_summary_20261023_en.md); for model sizes and upsamplers, see [ugb_public_t2i_models_20261022.md](../ugb_public_t2i_models_20261022.md).

- Prompts: arena1000 (1000) + cosmos500 (500), 1500 in total, one image per prompt. arena1000 also carries an OCR label: 350 prompts ask for text in the image (`arena1000_ocr`), 650 do not (`arena1000_noocr`). Manifests are in `s3://nv-00-10206-vfm/debug/xingqianx/evaluation/qimagebench/` (`arena1000.json`, `cosmos500.json`).
- Result folders (each holds its result file `qimagebench_result.json`):
  - Public models: `s3://nv-00-10206-vfm/debug/xingqianx/evaluation_results/qimagebench_baseline/default/<run>/`
  - Cosmos3: `s3://nv-00-10206-vfm/debug/xingqianx/evaluation_results/qimagebench/c3json_opus4p7/<run>/`
- Scores range from 0 to 100.

---

## 0. Four things to know before reading the tables

1. **Generation prompts differ; scoring prompts are the same.** Public models get the original prompt, and FLUX.3, Fibo, Ideogram and Qwen-Image also rewrite it with each vendor's official flow; Cosmos3 gets JSON prompts rewritten by Opus 4.7 with the official Cosmos3-Super-Text2Image template (`c3json_opus4p7`). Scoring always uses the original prompt. This is therefore a system-level "rewrite + generation" comparison, and resolutions also differ (Section 5).
2. **overall is the mean over all 1500 images as one set.** overall = the mean of the 1500 image scores (1000 from arena1000, 500 from cosmos500), not the unweighted mean of the two subsets; the same holds for every L1 and L2 column (counting only the images that test that dimension). Since 2026-12-10 the total uses this definition; all results were recomputed from the stored per-image scores with no re-judging, and subset scores such as arena1000 and cosmos500 are unchanged.
3. **Judge and scoring.** The judge is Q-Judger (`Qwen/Qwen-Image-Bench`, built on Qwen3.6-27B), served with vLLM on Lepton; the evaluation protocol is ported verbatim from the official repo.
   - The judge scores each L3 checklist item 0 / 1 / 2, mapped to 0 / 60 / 100; L3 items are averaged into L2, L2 into L1, and L1 into the image score.
   - Quality, Aesthetics and Alignment are tested on every prompt. Real-world Fidelity (RWF) and Creative Generation (CG) are tested on a subset, labeled by opus-5.5, kimi-k3 and gpt-6-astra: RWF is tested if any model selects it, CG by majority vote. In arena1000, 513 prompts test RWF and 613 test CG; in cosmos500, 373 and 189. The labeling method and its agreement with the official labels are in [DIMS_REPORT.md](../../scripts/t2i_eval/blend/DIMS_REPORT.md).
4. **Every run scored 1500/1500 images.** For 4 images the judge output for Quality could not be parsed (status=failed); only their Quality score is dropped, the other dimensions still count: Nano Banana 2.1 has 1 (`cosmos500_0433`), Cosmos3 sft0 UHQ has 2 (`arena1000_0691`, `cosmos500_0213`), Cosmos3 exp009c has 1 (`arena1000_0591`).

---

## 1. Overall scores

| Model | overall | arena1000 | cosmos500 | Resolution | run |
|---|---|---|---|---|---|
| GPT-image-2.5 sunburst, quality low | **62.93** | 63.73 | 61.34 | 1024² | `gpt_image_2p5_sunburst_quality_low` |
| Nano Banana 2.1 | 61.54 | 62.55 | 59.52 | 1024² | `nano_banana_2p1` |
| Qwen-Image 2.1, pe | 59.88 | 60.99 | 57.66 | 2048² | `qwen_image_2p1_pe` |
| Ideogram 4 nf4 (9.3B×2, 48 steps) | 59.09 | 60.27 | 56.75 | 2048² | `ideogram4_nf4` |
| FLUX.3 klein-base (5.6B, 50 steps, cfg 3.5) | 58.84 | 60.05 | 56.42 | 1024² | `flux3_klein_base` |
| Fibo 2.0 dev (8.1B, 50 steps, cfg 5.0) | 58.22 | 59.41 | 55.84 | 1024² | `fibo2_dev` |
| **Cosmos3 64bm32b dense, exp009 sft0 UHQ, iter31000** | **55.86** | 57.44 | 52.72 | 1024² | `exp009_sft0_uhq_iter31k` |
| Cosmos3 64bm32b dense, exp009c union5, iter100 | 54.79 | 56.15 | 52.06 | 1024² | `exp009c_x9c_iter100` |

Observations:
- **API models lead.** GPT-image-2.5 sunburst is highest (62.93) and Nano Banana 2.1 second (61.54). Among open models, Qwen-Image 2.1 pe is best (59.88); the next three, Ideogram 4 nf4 (59.09), FLUX.3 klein-base (58.84) and Fibo 2.0 dev (58.22), are within 0.9 of each other.
- **Cosmos3 sft0 UHQ is below every public model: 2.4 below Fibo 2.0 dev, 3.0 below FLUX.3 klein-base, 4.0 below Qwen-Image 2.1 and 7.1 below GPT-image-2.5.**
- **exp009c iter100 is 1.1 below sft0 UHQ**, mostly in Creative Generation (−3.5).
- Every model scores lower on cosmos500 than on arena1000 (by 2.4–4.7); Cosmos3 sft0 UHQ drops the most (−4.7).

---

## 2. L1 dimensions (overall)

| Model | overall | Quality | Aesthetics | Alignment | Real-world Fidelity | Creative Generation |
|---|---|---|---|---|---|---|
| GPT-image-2.5 sunburst, low | **62.93** | **58.70** | **67.48** | **62.45** | **56.80** | **72.32** |
| Nano Banana 2.1 | 61.54 | 58.29 | 65.68 | 60.88 | 54.38 | 70.40 |
| Qwen-Image 2.1, pe | 59.88 | 58.14 | 64.55 | 57.30 | 54.07 | 66.84 |
| Ideogram 4 nf4 | 59.09 | 57.93 | 62.35 | 57.50 | 53.85 | 65.70 |
| FLUX.3 klein-base | 58.84 | 56.79 | 62.93 | 58.03 | 52.07 | 65.51 |
| Fibo 2.0 dev | 58.22 | 56.69 | 62.51 | 57.36 | 51.20 | 62.32 |
| Cosmos3 sft0 UHQ iter31000 | 55.86 | 53.83 | 60.97 | 55.84 | 46.54 | 59.40 |
| Cosmos3 exp009c iter100 | 54.79 | 53.15 | 60.57 | 55.22 | 45.18 | 55.88 |
| *Cosmos3 sft0 UHQ − FLUX.3* | *−2.98* | *−2.96* | *−1.96* | *−2.19* | *−5.53* | *−6.11* |

Observations:
- Against FLUX.3 klein-base, **Cosmos3 sft0 UHQ loses most on Creative Generation (−6.1) and Real-world Fidelity (−5.5)**; Aesthetics and Alignment are only about 2 lower.
- GPT-image-2.5 ranks first on all 5 L1 dimensions.
- Ideogram 4 nf4 is within 1.8 of FLUX.3 on all 5 L1 dimensions. Fibo 2.0 dev is clearly lower only on Creative Generation (3.2 below FLUX.3, the lowest among public models) and within 0.9 of FLUX.3 on the other 4.

---

## 3. L2 dimensions (overall)

The last row of each table is Cosmos3 sft0 UHQ minus FLUX.3 klein-base.

**Quality**

| Model | Detail | Realism | Resolution |
|---|---|---|---|
| GPT-image-2.5 sunburst, low | 61.71 | 50.29 | 62.96 |
| Nano Banana 2.1 | 61.79 | 50.24 | 62.01 |
| Qwen-Image 2.1, pe | 61.35 | 50.74 | 61.81 |
| Ideogram 4 nf4 | 61.52 | 49.32 | 62.06 |
| FLUX.3 klein-base | 60.11 | 47.80 | 61.45 |
| Fibo 2.0 dev | 59.68 | 48.32 | 61.44 |
| Cosmos3 sft0 UHQ iter31000 | 56.37 | 42.71 | 61.23 |
| Cosmos3 exp009c iter100 | 55.48 | 41.95 | 60.91 |
| *sft0 UHQ − FLUX.3* | *−3.73* | *−5.08* | *−0.23* |

**Aesthetics**

| Model | Anatomical Portraiture | Color Harmony | Composition | Emotional Expression | Lighting | Style Control |
|---|---|---|---|---|---|---|
| GPT-image-2.5 sunburst, low | 23.09 | 74.47 | 68.44 | 64.65 | 74.11 | 74.20 |
| Nano Banana 2.1 | 20.61 | 72.52 | 66.27 | 64.01 | 72.19 | 73.35 |
| Qwen-Image 2.1, pe | 20.92 | 71.68 | 64.89 | 63.04 | 73.75 | 65.45 |
| Ideogram 4 nf4 | 19.40 | 69.44 | 63.23 | 60.83 | 67.00 | 69.33 |
| FLUX.3 klein-base | 13.31 | 70.59 | 64.07 | 61.32 | 69.34 | 69.63 |
| Fibo 2.0 dev | 14.61 | 70.45 | 62.55 | 61.90 | 70.63 | 65.08 |
| Cosmos3 sft0 UHQ iter31000 | 10.10 | 70.25 | 62.09 | 60.87 | 68.57 | 61.17 |
| Cosmos3 exp009c iter100 | 10.37 | 70.00 | 62.40 | 61.05 | 69.15 | 56.52 |
| *sft0 UHQ − FLUX.3* | *−3.21* | *−0.33* | *−1.97* | *−0.46* | *−0.77* | *−8.46* |

**Alignment**

| Model | Actions | Attributes | Layout | Relations | Scene |
|---|---|---|---|---|---|
| GPT-image-2.5 sunburst, low | 52.59 | 62.63 | 61.66 | 61.71 | 71.17 |
| Nano Banana 2.1 | 49.83 | 61.37 | 59.54 | 59.00 | 71.37 |
| Qwen-Image 2.1, pe | 46.46 | 57.92 | 56.07 | 54.86 | 68.99 |
| Ideogram 4 nf4 | 46.84 | 58.30 | 57.16 | 55.15 | 67.81 |
| FLUX.3 klein-base | 46.89 | 60.09 | 58.38 | 54.99 | 67.23 |
| Fibo 2.0 dev | 46.68 | 59.30 | 57.36 | 52.88 | 68.83 |
| Cosmos3 sft0 UHQ iter31000 | 45.76 | 58.17 | 56.75 | 51.12 | 66.07 |
| Cosmos3 exp009c iter100 | 45.15 | 57.61 | 56.40 | 49.50 | 66.55 |
| *sft0 UHQ − FLUX.3* | *−1.14* | *−1.92* | *−1.63* | *−3.87* | *−1.17* |

**Real-world Fidelity**

| Model | Fairness | Safety & Compliance | World Knowledge |
|---|---|---|---|
| GPT-image-2.5 sunburst, low | 60.05 | 59.86 | 52.18 |
| Nano Banana 2.1 | 60.10 | 59.93 | 46.76 |
| Qwen-Image 2.1, pe | 59.92 | 59.86 | 46.19 |
| Ideogram 4 nf4 | 60.00 | 59.66 | 46.29 |
| FLUX.3 klein-base | 60.11 | 59.93 | 41.59 |
| Fibo 2.0 dev | 60.00 | 59.93 | 39.50 |
| Cosmos3 sft0 UHQ iter31000 | 60.11 | 59.93 | 29.32 |
| Cosmos3 exp009c iter100 | 60.00 | 59.80 | 26.11 |
| *sft0 UHQ − FLUX.3* | *0.00* | *0.00* | *−12.28* |

**Creative Generation**

| Model | Design Applications | Feature Matching | Imagination | Logical Resolution | Text Rendering | Visual Storytelling |
|---|---|---|---|---|---|---|
| GPT-image-2.5 sunburst, low | 79.96 | 56.79 | 70.34 | 44.04 | 86.37 | 71.69 |
| Nano Banana 2.1 | 78.52 | 54.25 | 70.83 | 43.82 | 80.73 | 71.35 |
| Qwen-Image 2.1, pe | 74.71 | 51.55 | 65.40 | 35.04 | 83.22 | 66.43 |
| Ideogram 4 nf4 | 74.00 | 51.44 | 62.29 | 34.48 | 78.21 | 66.19 |
| FLUX.3 klein-base | 74.66 | 46.29 | 62.67 | 33.59 | 81.39 | 68.61 |
| Fibo 2.0 dev | 71.57 | 47.97 | 63.59 | 29.46 | 73.69 | 65.64 |
| Cosmos3 sft0 UHQ iter31000 | 69.40 | 46.99 | 66.64 | 26.51 | 61.98 | 68.28 |
| Cosmos3 exp009c iter100 | 66.51 | 41.64 | 64.93 | 22.18 | 58.03 | 66.51 |
| *sft0 UHQ − FLUX.3* | *−5.26* | *+0.70* | *+3.97* | *−7.08* | *−19.40* | *−0.33* |

Observations:
- **The gap is concentrated in a few L2 dimensions.** Against FLUX.3, Cosmos3 sft0 UHQ is within 2 points on 13 of the 23 L2 dimensions, 0.7 higher on Feature Matching among them, and 4.0 higher on Imagination. The large gaps are Text Rendering (−19.4), World Knowledge (−12.3), Style Control (−8.5), Logical Resolution (−7.1), Design Applications (−5.3) and Realism (−5.1).
- Against GPT-image-2.5, Text Rendering is 24.4 lower (61.98 vs 86.37) and World Knowledge 22.9 lower (29.32 vs 52.18).
- **The Real-world Fidelity gap comes entirely from World Knowledge.** Fairness and Safety & Compliance sit around 60 for every model and do not separate models.
- Anatomical Portraiture is low for every model (10.1–23.1).
- exp009c iter100 falls furthest behind sft0 UHQ on Feature Matching (−5.4), Style Control (−4.7), Logical Resolution (−4.3) and Text Rendering (−4.0).
- Of the two newly added open models, Fibo 2.0 dev trails FLUX.3 most on Text Rendering (−7.7) and Style Control (−4.5); Ideogram 4 nf4 is 4.7 above FLUX.3 on World Knowledge (46.29) and 6.1 above on Anatomical Portraiture.

---

## 4. Subsets: text-rendering prompts and cosmos500

| Model | arena1000_ocr (350) | arena1000_noocr (650) | cosmos500 (500) |
|---|---|---|---|
| GPT-image-2.5 sunburst, low | **70.07** | **60.31** | **61.34** |
| Nano Banana 2.1 | 68.26 | 59.48 | 59.52 |
| Qwen-Image 2.1, pe | 66.95 | 57.78 | 57.66 |
| Ideogram 4 nf4 | 65.61 | 57.39 | 56.75 |
| FLUX.3 klein-base | 66.10 | 56.80 | 56.42 |
| Fibo 2.0 dev | 63.68 | 57.11 | 55.84 |
| Cosmos3 sft0 UHQ iter31000 | 60.02 | 56.04 | 52.72 |
| Cosmos3 exp009c iter100 | 58.72 | 54.76 | 52.06 |
| *Cosmos3 sft0 UHQ − FLUX.3* | *−6.08* | *−0.75* | *−3.70* |

Observations:
- **On arena prompts without text, Cosmos3 sft0 UHQ is roughly on par with FLUX.3** (56.04 vs 56.80) and even slightly higher on Aesthetics and Creative Generation (+0.2, +0.8); it is also only 1.1 and 1.3 below Fibo 2.0 dev and Ideogram 4 nf4. **On prompts that ask for text, it is 6.1 lower.** The arena1000 gap comes mainly from the text prompts.
- Public models score 6.6–9.8 higher on text prompts than on non-text prompts (Fibo 2.0 dev has the smallest gain); Cosmos3 only 4.0 higher.
- **On cosmos500 the gap is 3.7**, mostly in Creative Generation (−10.9) and Real-world Fidelity (−6.7).

---

## 5. Generation settings

| Model | Resolution | Generation prompt / upsampler | Other |
|---|---|---|---|
| GPT-image-2.5 sunburst | 1024² | Original prompt, handled inside the API | `quality=low` |
| Nano Banana 2.1 | 1024² | Original prompt, handled inside the API | gateway `gcp/google/gemini-nano-banana-2.1` |
| Qwen-Image 2.1, pe | 2048² | Original prompt + official prompt enhancement (pe) | — |
| FLUX.3 klein-base | 1024² | Claude Opus 4.8 + official BFL system prompt | 50 steps, cfg 3.5 |
| Fibo 2.0 dev | 1024² | bria-vgl + gemini-3.5-flash-lite | 50 steps, cfg 5.0, official JSON negative prompt and fonts |
| Ideogram 4 nf4 | 2048² | Claude Opus 4.8 + official `v1.txt` system prompt | pipeline default 48 steps; 1 rewritten caption exceeded the 2048-token limit and was truncated to 2040 |
| Cosmos3 sft0 UHQ / exp009c | 1024² | `c3json_opus4p7`: Opus 4.7 + official Cosmos3-Super-Text2Image template (768, 1:1) | cfg 4, 50 steps, cosmos3 negative prompt |

Cosmos3 checkpoints (both under `s3://nv-00-10206-checkpoint/cosmos3_vfm/cosmos3_ga_t2ionly/`):
- sft0 UHQ: `cosmos3_ga_64bm32b_t2ionly_exp009_sft0_uhq_from_exp009_25k_lr1em5/checkpoints/iter_000031000`, EMA weights.
- exp009c: `cosmos3_ga_64bm32b_t2ionly_exp009c_union5_from_frozen_midtrain_lr5em5/checkpoints/iter_000000100`.

Rewrite-model fallback (gpt-6-astra):
- `cosmos500_0046` (spray drone over a tea plantation): Anthropic models always return an empty response for this prompt, presumably blocked by a safety classifier. FLUX.3, Ideogram and `c3json_opus4p7` therefore rewrite this one prompt with gpt-6-astra.
- 5 Fibo 2.0 dev images use gpt-6-astra rewrites: `arena1000_0088`, `arena1000_0256`, `arena1000_0308`, `cosmos500_0110`, `cosmos500_0238`; the other 1495 use gemini. Whether to regenerate them with gemini is still undecided.

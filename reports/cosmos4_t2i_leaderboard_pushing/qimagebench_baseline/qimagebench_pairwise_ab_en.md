# QImageBench: absolute scoring vs pairwise A-B win rates (2026-12-06)

Three ways to compute a win rate with the same judge (Q-Judger, `Qwen/Qwen-Image-Bench`) and the same rubric. The comparison is poster20 iter20k (qk19) vs Qwen-Image 2.1 (pe) on 300 prompts. The version with charts is [qimagebench_pairwise_ab_en.html](qimagebench_pairwise_ab_en.html).

## Findings

| Method | Our win rate | Win / Tie / Loss | n | Per-prompt agreement with absolute |
|---|---|---|---|---|
| Absolute scoring → compare totals | **37.0%** | 107 / 3 / 183 | 293 | — |
| Pairwise, itemized (A/B/tie for every L3 checklist item) | **28.8%** | 84 / 1 / 208 | 293 | 72.0% |
| Pairwise, holistic (checklists only as considerations) | **49.3%** | 106 / 82 / 110 | 298 | 53.4% (near chance) |

1. **The same rubric asked two ways moves the win rate by 20 points.** A pairwise win rate is comparable only to another pairwise win rate from the same question format; it cannot be converted to or from an absolute-score win rate.
2. **Itemized pairwise** keeps the direction of absolute scoring but widens the gap by 8 points. Absolute scoring is coarse (0 / 60 / 100 per item), so single dimensions tie often; pairwise resolves those ties, mostly in Qwen's favor.
3. **Holistic pairwise** amounts to a different weighting. The judge mostly checks prompt alignment and gives little weight to image quality and aesthetics. That is where our gap to Qwen lies, so the holistic result comes out even.

## Setup

- **Images:**
  - Ours: cosmos4-ultra v1p7 348k + poster20 iter20k (qk19), 960².
  - Qwen-Image 2.1 pe: 2048², downscaled to 1024² before judging with the same function used in absolute scoring.
- **Prompts:** every 5th of the 1500 QImageBench prompts, 300 in total (200 arena1000 + 100 cosmos500). Dimensions judged per prompt follow the manifest's `dims`.
- **Judge:** Q-Judger (based on Qwen3.6-27B) on vLLM with exactly the official sampling settings (temperature 0, top_k 1, repetition_penalty 1.05, seed 42, thinking on). Two changes: two images per request, and max_tokens raised from 4096 to 8192.
- **Methods:**
  - **Absolute:** existing results. Each L3 item gets 0 / 1 / 2, averaged up to a total; per-prompt totals are compared.
  - **Pairwise, itemized:** one request per L1 dimension with the official system prompt and checklists; each item becomes a pick of A / B / tie / N/A. A = +1, B = −1, tie = 0, averaged exactly like the absolute score (L3 → L2 → L1 → total); the sign decides.
  - **Pairwise, holistic:** one request per pair. The checklists are included as considerations with an instruction not to score item by item; the judge returns only `{"winner": "A"|"B"|"tie"}`.
- **Position bias:** each pair is judged twice with the order swapped and the results are averaged. If the two orders disagree, the pair is a tie.
- **Win rate:** (wins + 0.5 × ties) / n, from our side.

## By dimension: absolute vs itemized pairwise

| Dimension | n | Absolute win rate | Win / Tie / Loss | Itemized win rate | Win / Tie / Loss | Per-prompt agreement | Order consistency |
|---|---|---|---|---|---|---|---|
| Quality | 284 | 38.6% | 78 / 63 / 143 | **19.5%** | 48 / 15 / 221 | 48.6% | 73.2% |
| Aesthetics | 299 | 40.6% | 66 / 111 / 122 | **28.4%** | 71 / 28 / 200 | 45.8% | 64.5% |
| Alignment | 299 | 49.5% | 128 / 40 / 131 | **57.0%** | 163 / 15 / 121 | 51.8% | 60.9% |
| Real-world Fidelity | 173 | 38.2% | 26 / 80 / 67 | **26.9%** | 32 / 29 / 112 | 46.8% | 69.9% |
| Creative Generation | 163 | 37.7% | 51 / 21 / 91 | **35.9%** | 52 / 13 / 98 | 60.7% | 62.6% |

- Prompts tied under absolute scoring, split by pairwise as ours vs Qwen: Quality 13 vs 46, Aesthetics 29 vs 68, Real-world Fidelity 23 vs 41, Alignment 18 vs 19.
- Alignment flips: roughly even under absolute scoring (49.5%), a small win for us under pairwise (57.0%, p = 0.013).
- On single dimensions the two methods barely agree per prompt (46% to 61%); at the total, agreement recovers to 72%.

## Why holistic pairwise lands at 50/50

- **Raw choices are balanced:**
  - Ours as A: picked ours 152, Qwen 146.
  - Qwen as A: picked Qwen 157, ours 143.
  - The judge never answers tie; all 82 ties come from the two orders disagreeing.
- **Not random:** the two orders agree on 72.5% of pairs, as stable as itemized pairwise (71.7%).
- **Agreement with each itemized dimension** (prompts where both are decided):

  | Dimension | Agreement |
  |---|---|
  | Total | 78.1% |
  | Creative Generation | 84.8% |
  | Alignment | 81.5% |
  | Real-world Fidelity | 79.2% |
  | Aesthetics | 67.7% |
  | Quality | 66.0% |

  Holistic judgments track the "did the image do what the prompt asked" dimensions and track quality and aesthetics least.
- **The reasoning shows the same pattern:** it mostly counts objects and checks text and details from the prompt, with texture mentioned briefly at the end. Example `arena1000_0010`: both orders picked Qwen, but the judge counted 6 pepperoni on our image the first time and 5 the second, so counting itself is unstable.

## Can Q-Judger do pairwise?

- **Technically yes.** Its base model Qwen3.6-27B accepts multiple images; the existing scoring service only limits vLLM to one image per request.
- **It was not trained for comparison.** Per the model card, it is fine-tuned for single-image scoring.
- **In practice it holds up:**
  - Few parse failures: 8 / 2492 itemized, 2 / 600 holistic.
  - Order consistency: 72% at the total, 61% to 73% per dimension.
  - Small position bias: the first-shown image wins 47% to 59% of decided calls, which averaging both orders cancels.

## Limitations

- One model pair and 300 prompts; the 95% interval on a win rate is roughly ±5 points. The main gaps are well beyond that; per-dimension findings are less certain.
- Resolutions differ (960² vs 1024² after downscaling), as in absolute scoring, so the three methods remain comparable.
- The pairwise prompts are ours, not official: checklists unchanged, level descriptions and output format rewritten for comparison.

## Reproduction

- **Script:** `imaginaire4_alt/projects/cosmos3/cosmos3/evaluation/text_to_image/compute_qimage_winrate.py`, with `judge` and `report` stages and `--mode itemized|holistic`. It imports the official checklists, sampling settings and parser and does not modify the existing scoring scripts.
- **Raw judge outputs, report texts and the script version used:** `assets/pairwise_ab_20261206/`.
- **Absolute results:**
  - `evaluation_results/qimagebench/c4dense_qk19_sq/c3p5_ultra_v1p7_348k_poster20_iter20000/qimagebench_result.json`
  - `evaluation_results/qimagebench_baseline/default/qwen_image_2p1_pe/qimagebench_result.json`

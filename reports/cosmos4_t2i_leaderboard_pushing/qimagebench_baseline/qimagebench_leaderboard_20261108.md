# QImageBench 打分汇总（2026-11-08）

汇总 QImageBench 上 6 个公开模型和 2 个 Cosmos3 checkpoint 的打分结果。
同一批公开模型在 UGB 上的结果见 [ugb_baseline_summary_20261023.md](../ugb_baseline/ugb_baseline_summary_20261023.md)，模型规模和 upsampler 见 [ugb_public_t2i_models_20261022.md](../ugb_public_t2i_models_20261022.md)。

- Prompt：arena1000（1000 条）+ cosmos500（500 条），共 1500 条，每条生成 1 张图。arena1000 另有 OCR 标签：350 条要求在图里写字（`arena1000_ocr`），650 条不要求（`arena1000_noocr`）。manifest 在 `s3://nv-00-10206-vfm/debug/xingqianx/evaluation/qimagebench/`（`arena1000.json`、`cosmos500.json`）。
- 结果目录（每组的结果文件是目录下的 `qimagebench_result.json`）：
  - 公开模型：`s3://nv-00-10206-vfm/debug/xingqianx/evaluation_results/qimagebench_baseline/default/<run>/`
  - Cosmos3：`s3://nv-00-10206-vfm/debug/xingqianx/evaluation_results/qimagebench/c3json_opus4p7/<run>/`
- 分数范围 0–100。

---

## 0. 读表前必须知道的四点

1. **生成 prompt 不同，打分 prompt 相同。** 公开模型吃原版 prompt，其中 FLUX.3、Fibo、Ideogram、Qwen-Image 还按各家官方流程改写 prompt；Cosmos3 吃的是 Opus 4.7 按 Cosmos3-Super-Text2Image 官方模板改写的 JSON prompt（`c3json_opus4p7`）。打分时一律用原版 prompt。所以这是"改写 + 生成"的系统级对比，分辨率也不统一（见第 5 节）。
2. **overall 是 1500 张图合成一个集合的平均。** overall = 1500 张图各自分数的平均（arena1000 占 1000 张，cosmos500 占 500 张），不是两个子集的等权平均；L1、L2 各列同理（只计考了该维度的图）。2026-12-10 起总分改用这个口径，所有结果都用已存的逐图打分重新聚合，没有重新打分；arena1000、cosmos500 等子集分数不变。
3. **Judge 与计分。** Judge 是 Q-Judger（`Qwen/Qwen-Image-Bench`，基于 Qwen3.6-27B），用 vLLM 部署在 Lepton，评测协议从官方 repo 原样移植。
   - judge 给每个 L3 检查项打 0 / 1 / 2，映射成 0 / 60 / 100；L3 取平均得 L2，L2 取平均得 L1，L1 取平均得这张图的分数。
   - Quality、Aesthetics、Alignment 每条都考。Real-world Fidelity（RWF）和 Creative Generation（CG）只考一部分 prompt，由 opus-5.5、kimi-k3、gpt-6-astra 三个模型标注：RWF 任一模型选中就考，CG 按多数票。arena1000 中考 RWF、CG 的分别有 513、613 条，cosmos500 中分别有 373、189 条。标注方法和与官方标签的一致性见 [DIMS_REPORT.md](../../scripts/t2i_eval/blend/DIMS_REPORT.md)。
4. **所有组都是 1500/1500 张打了分。** 有 4 张图的 Quality 维度 judge 输出没能解析（status=failed），这几张只有 Quality 不计入，其余维度照常计分：Nano Banana 2.1 1 张（`cosmos500_0433`），Cosmos3 sft0 UHQ 2 张（`arena1000_0691`、`cosmos500_0213`），Cosmos3 exp009c 1 张（`arena1000_0591`）。

---

## 1. 总分

| 模型 | overall | arena1000 | cosmos500 | 分辨率 | run |
|---|---|---|---|---|---|
| GPT-image-2.5 sunburst，quality low | **62.93** | 63.73 | 61.34 | 1024² | `gpt_image_2p5_sunburst_quality_low` |
| Nano Banana 2.1 | 61.54 | 62.55 | 59.52 | 1024² | `nano_banana_2p1` |
| Qwen-Image 2.1，pe | 59.88 | 60.99 | 57.66 | 2048² | `qwen_image_2p1_pe` |
| Ideogram 4 nf4（9.3B×2，48 步） | 59.09 | 60.27 | 56.75 | 2048² | `ideogram4_nf4` |
| FLUX.3 klein-base（5.6B，50 步，cfg 3.5） | 58.84 | 60.05 | 56.42 | 1024² | `flux3_klein_base` |
| Fibo 2.0 dev（8.1B，50 步，cfg 5.0） | 58.22 | 59.41 | 55.84 | 1024² | `fibo2_dev` |
| **Cosmos3 64bm32b dense，exp009 sft0 UHQ，iter31000** | **55.86** | 57.44 | 52.72 | 1024² | `exp009_sft0_uhq_iter31k` |
| Cosmos3 64bm32b dense，exp009c union5，iter100 | 54.79 | 56.15 | 52.06 | 1024² | `exp009c_x9c_iter100` |

观察：
- **API 模型领先。** GPT-image-2.5 sunburst 最高（62.93），Nano Banana 2.1 第二（61.54）。开源模型里 Qwen-Image 2.1 pe 最好（59.88），其后 Ideogram 4 nf4（59.09）、FLUX.3 klein-base（58.84）、Fibo 2.0 dev（58.22）三个相差不到 0.9。
- **Cosmos3 sft0 UHQ 低于所有公开模型：比 Fibo 2.0 dev 低 2.4，比 FLUX.3 klein-base 低 3.0，比 Qwen-Image 2.1 低 4.0，比 GPT-image-2.5 低 7.1。**
- **exp009c iter100 比 sft0 UHQ 低 1.1**，主要低在 Creative Generation（−3.5）。
- 所有模型在 cosmos500 上都比 arena1000 低（2.4–4.7 分），Cosmos3 sft0 UHQ 掉得最多（−4.7）。

---

## 2. L1 维度（overall）

| 模型 | overall | Quality | Aesthetics | Alignment | Real-world Fidelity | Creative Generation |
|---|---|---|---|---|---|---|
| GPT-image-2.5 sunburst，low | **62.93** | **58.70** | **67.48** | **62.45** | **56.80** | **72.32** |
| Nano Banana 2.1 | 61.54 | 58.29 | 65.68 | 60.88 | 54.38 | 70.40 |
| Qwen-Image 2.1，pe | 59.88 | 58.14 | 64.55 | 57.30 | 54.07 | 66.84 |
| Ideogram 4 nf4 | 59.09 | 57.93 | 62.35 | 57.50 | 53.85 | 65.70 |
| FLUX.3 klein-base | 58.84 | 56.79 | 62.93 | 58.03 | 52.07 | 65.51 |
| Fibo 2.0 dev | 58.22 | 56.69 | 62.51 | 57.36 | 51.20 | 62.32 |
| Cosmos3 sft0 UHQ iter31000 | 55.86 | 53.83 | 60.97 | 55.84 | 46.54 | 59.40 |
| Cosmos3 exp009c iter100 | 54.79 | 53.15 | 60.57 | 55.22 | 45.18 | 55.88 |
| *Cosmos3 sft0 UHQ − FLUX.3* | *−2.98* | *−2.96* | *−1.96* | *−2.19* | *−5.53* | *−6.11* |

观察：
- 和 FLUX.3 klein-base 比，**Cosmos3 sft0 UHQ 差得最多的是 Creative Generation（−6.1）和 Real-world Fidelity（−5.5）**；Aesthetics、Alignment 只差约 2。
- GPT-image-2.5 在 5 个 L1 上全部第一。
- Ideogram 4 nf4 的 5 个 L1 和 FLUX.3 相差都不到 1.8。Fibo 2.0 dev 只有 Creative Generation 明显偏低（比 FLUX.3 低 3.2，公开模型里最低），其余 4 个 L1 和 FLUX.3 相差不到 0.9。

---

## 3. L2 维度（overall）

每张表最后一行是 Cosmos3 sft0 UHQ 减 FLUX.3 klein-base。

**Quality**

| 模型 | Detail | Realism | Resolution |
|---|---|---|---|
| GPT-image-2.5 sunburst，low | 61.71 | 50.29 | 62.96 |
| Nano Banana 2.1 | 61.79 | 50.24 | 62.01 |
| Qwen-Image 2.1，pe | 61.35 | 50.74 | 61.81 |
| Ideogram 4 nf4 | 61.52 | 49.32 | 62.06 |
| FLUX.3 klein-base | 60.11 | 47.80 | 61.45 |
| Fibo 2.0 dev | 59.68 | 48.32 | 61.44 |
| Cosmos3 sft0 UHQ iter31000 | 56.37 | 42.71 | 61.23 |
| Cosmos3 exp009c iter100 | 55.48 | 41.95 | 60.91 |
| *sft0 UHQ − FLUX.3* | *−3.73* | *−5.08* | *−0.23* |

**Aesthetics**

| 模型 | Anatomical Portraiture | Color Harmony | Composition | Emotional Expression | Lighting | Style Control |
|---|---|---|---|---|---|---|
| GPT-image-2.5 sunburst，low | 23.09 | 74.47 | 68.44 | 64.65 | 74.11 | 74.20 |
| Nano Banana 2.1 | 20.61 | 72.52 | 66.27 | 64.01 | 72.19 | 73.35 |
| Qwen-Image 2.1，pe | 20.92 | 71.68 | 64.89 | 63.04 | 73.75 | 65.45 |
| Ideogram 4 nf4 | 19.40 | 69.44 | 63.23 | 60.83 | 67.00 | 69.33 |
| FLUX.3 klein-base | 13.31 | 70.59 | 64.07 | 61.32 | 69.34 | 69.63 |
| Fibo 2.0 dev | 14.61 | 70.45 | 62.55 | 61.90 | 70.63 | 65.08 |
| Cosmos3 sft0 UHQ iter31000 | 10.10 | 70.25 | 62.09 | 60.87 | 68.57 | 61.17 |
| Cosmos3 exp009c iter100 | 10.37 | 70.00 | 62.40 | 61.05 | 69.15 | 56.52 |
| *sft0 UHQ − FLUX.3* | *−3.21* | *−0.33* | *−1.97* | *−0.46* | *−0.77* | *−8.46* |

**Alignment**

| 模型 | Actions | Attributes | Layout | Relations | Scene |
|---|---|---|---|---|---|
| GPT-image-2.5 sunburst，low | 52.59 | 62.63 | 61.66 | 61.71 | 71.17 |
| Nano Banana 2.1 | 49.83 | 61.37 | 59.54 | 59.00 | 71.37 |
| Qwen-Image 2.1，pe | 46.46 | 57.92 | 56.07 | 54.86 | 68.99 |
| Ideogram 4 nf4 | 46.84 | 58.30 | 57.16 | 55.15 | 67.81 |
| FLUX.3 klein-base | 46.89 | 60.09 | 58.38 | 54.99 | 67.23 |
| Fibo 2.0 dev | 46.68 | 59.30 | 57.36 | 52.88 | 68.83 |
| Cosmos3 sft0 UHQ iter31000 | 45.76 | 58.17 | 56.75 | 51.12 | 66.07 |
| Cosmos3 exp009c iter100 | 45.15 | 57.61 | 56.40 | 49.50 | 66.55 |
| *sft0 UHQ − FLUX.3* | *−1.14* | *−1.92* | *−1.63* | *−3.87* | *−1.17* |

**Real-world Fidelity**

| 模型 | Fairness | Safety & Compliance | World Knowledge |
|---|---|---|---|
| GPT-image-2.5 sunburst，low | 60.05 | 59.86 | 52.18 |
| Nano Banana 2.1 | 60.10 | 59.93 | 46.76 |
| Qwen-Image 2.1，pe | 59.92 | 59.86 | 46.19 |
| Ideogram 4 nf4 | 60.00 | 59.66 | 46.29 |
| FLUX.3 klein-base | 60.11 | 59.93 | 41.59 |
| Fibo 2.0 dev | 60.00 | 59.93 | 39.50 |
| Cosmos3 sft0 UHQ iter31000 | 60.11 | 59.93 | 29.32 |
| Cosmos3 exp009c iter100 | 60.00 | 59.80 | 26.11 |
| *sft0 UHQ − FLUX.3* | *0.00* | *0.00* | *−12.28* |

**Creative Generation**

| 模型 | Design Applications | Feature Matching | Imagination | Logical Resolution | Text Rendering | Visual Storytelling |
|---|---|---|---|---|---|---|
| GPT-image-2.5 sunburst，low | 79.96 | 56.79 | 70.34 | 44.04 | 86.37 | 71.69 |
| Nano Banana 2.1 | 78.52 | 54.25 | 70.83 | 43.82 | 80.73 | 71.35 |
| Qwen-Image 2.1，pe | 74.71 | 51.55 | 65.40 | 35.04 | 83.22 | 66.43 |
| Ideogram 4 nf4 | 74.00 | 51.44 | 62.29 | 34.48 | 78.21 | 66.19 |
| FLUX.3 klein-base | 74.66 | 46.29 | 62.67 | 33.59 | 81.39 | 68.61 |
| Fibo 2.0 dev | 71.57 | 47.97 | 63.59 | 29.46 | 73.69 | 65.64 |
| Cosmos3 sft0 UHQ iter31000 | 69.40 | 46.99 | 66.64 | 26.51 | 61.98 | 68.28 |
| Cosmos3 exp009c iter100 | 66.51 | 41.64 | 64.93 | 22.18 | 58.03 | 66.51 |
| *sft0 UHQ − FLUX.3* | *−5.26* | *+0.70* | *+3.97* | *−7.08* | *−19.40* | *−0.33* |

观察：
- **差距集中在少数几个 L2。** 和 FLUX.3 比，Cosmos3 sft0 UHQ 在 23 个 L2 中有 13 个差距在 2 分以内，其中 Feature Matching 还高 0.7；Imagination 高 4.0。差距大的是 Text Rendering（−19.4）、World Knowledge（−12.3）、Style Control（−8.5）、Logical Resolution（−7.1）、Design Applications（−5.3）、Realism（−5.1）。
- 和 GPT-image-2.5 比，Text Rendering 差 24.4（61.98 vs 86.37），World Knowledge 差 22.9（29.32 vs 52.18）。
- **Real-world Fidelity 的差距全部来自 World Knowledge。** Fairness 和 Safety & Compliance 所有模型都在 60 左右，区分不出模型。
- Anatomical Portraiture 所有模型都很低（10.1–23.1）。
- exp009c iter100 比 sft0 UHQ 低得最多的是 Feature Matching（−5.4）、Style Control（−4.7）、Logical Resolution（−4.3）、Text Rendering（−4.0）。
- 新加的两个开源模型：Fibo 2.0 dev 和 FLUX.3 差距最大的两项是 Text Rendering（−7.7）和 Style Control（−4.5）；Ideogram 4 nf4 的 World Knowledge（46.29）比 FLUX.3 高 4.7，Anatomical Portraiture 高 6.1。

---

## 4. 子集：要求写字的题与 cosmos500

| 模型 | arena1000_ocr（350） | arena1000_noocr（650） | cosmos500（500） |
|---|---|---|---|
| GPT-image-2.5 sunburst，low | **70.07** | **60.31** | **61.34** |
| Nano Banana 2.1 | 68.26 | 59.48 | 59.52 |
| Qwen-Image 2.1，pe | 66.95 | 57.78 | 57.66 |
| Ideogram 4 nf4 | 65.61 | 57.39 | 56.75 |
| FLUX.3 klein-base | 66.10 | 56.80 | 56.42 |
| Fibo 2.0 dev | 63.68 | 57.11 | 55.84 |
| Cosmos3 sft0 UHQ iter31000 | 60.02 | 56.04 | 52.72 |
| Cosmos3 exp009c iter100 | 58.72 | 54.76 | 52.06 |
| *Cosmos3 sft0 UHQ − FLUX.3* | *−6.08* | *−0.75* | *−3.70* |

观察：
- **不要求写字的 arena 题上，Cosmos3 sft0 UHQ 和 FLUX.3 基本持平**（56.04 vs 56.80），Aesthetics 和 Creative Generation 还略高（+0.2、+0.8）；和 Fibo 2.0 dev、Ideogram 4 nf4 也只差 1.1、1.3。**要求写字的题上差 6.1。** arena1000 上的差距主要来自写字的题。
- 公开模型在写字题上的分数比非写字题高 6.6–9.8（最少的是 Fibo 2.0 dev），Cosmos3 只高 4.0。
- **cosmos500 上差 3.7**，主要差在 Creative Generation（−10.9）和 Real-world Fidelity（−6.7）。

---

## 5. 生成设置

| 模型 | 分辨率 | 生成 prompt / upsampler | 其他 |
|---|---|---|---|
| GPT-image-2.5 sunburst | 1024² | 原版 prompt，API 内部处理 | `quality=low` |
| Nano Banana 2.1 | 1024² | 原版 prompt，API 内部处理 | gateway `gcp/google/gemini-nano-banana-2.1` |
| Qwen-Image 2.1，pe | 2048² | 原版 prompt + 官方 prompt enhancement（pe） | — |
| FLUX.3 klein-base | 1024² | Claude Opus 4.8 + BFL 官方 system prompt | 50 步，cfg 3.5 |
| Fibo 2.0 dev | 1024² | bria-vgl + gemini-3.5-flash-lite | 50 步，cfg 5.0，官方 JSON negative prompt 和字体 |
| Ideogram 4 nf4 | 2048² | Claude Opus 4.8 + 官方 `v1.txt` system prompt | pipeline 默认 48 步；1 条改写结果超过 2048 token 上限，截断到 2040 |
| Cosmos3 sft0 UHQ / exp009c | 1024² | `c3json_opus4p7`：Opus 4.7 + Cosmos3-Super-Text2Image 官方模板（768、1:1） | cfg 4，50 步，cosmos3 negative prompt |

Cosmos3 checkpoint（都在 `s3://nv-00-10206-checkpoint/cosmos3_vfm/cosmos3_ga_t2ionly/` 下）：
- sft0 UHQ：`cosmos3_ga_64bm32b_t2ionly_exp009_sft0_uhq_from_exp009_25k_lr1em5/checkpoints/iter_000031000`，用 EMA 权重。
- exp009c：`cosmos3_ga_64bm32b_t2ionly_exp009c_union5_from_frozen_midtrain_lr5em5/checkpoints/iter_000000100`。

改写模型的替补（gpt-6-astra）：
- `cosmos500_0046`（茶园里的喷洒无人机）：Anthropic 模型对这条 prompt 一直返回空回复，推测是被安全分类器拦了。所以 FLUX.3、Ideogram 和 `c3json_opus4p7` 的这一条都改用 gpt-6-astra 改写。
- Fibo 2.0 dev 有 5 张是 gpt-6-astra 改写的版本：`arena1000_0088`、`arena1000_0256`、`arena1000_0308`、`cosmos500_0110`、`cosmos500_0238`；其余 1495 张用 gemini。要不要换回 gemini 重新生成，还没定。

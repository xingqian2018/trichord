# Qwen3-MoE scaling ladder 评测报告 —— Markdown 镜像（给 agent 读）

_由 `reports_xx/gen_eval_md.py` 生成于 2026-11-24 10:32：正文 = `qwen3_scaling_ladder_eval.html`（中文版，HTML 生成于 2026-11-24 10:32）+ 存档页 `qwen3_scaling_ladder_eval_archive.html` 经 `reports_xx/html_to_md.py` 逐段转换，
附录 = `trichord/dense_pretrain_result/*.json` 的原始数。不要手改：改 `gen_eval_html.py` 后重跑它（它会自动重写本文件）。_

读法：
- 内容和 HTML 一一对应、顺序相同。HTML 的每个页签 = 下面一个 `## 页签：…` 大节，顺序（11-16 起）：59B val loss = 生产 run ULTRA59B_MUONH_KD_QBK3 各 checkpoint 的 doc-isolated val loss（8K / 32K，和 Qwen3-30B-A3B-Base 等参考比）；59B downstream = 同一 run 的全量测评（统一 harness 的 cosmos_ultra_ladder：36 个任务、66 个指标；分数 ×100；先是最新成绩对 Qwen3-30B-A3B-Base 的总表）；之后是存档：外部参考 = 外部模型的 doc-isolated 测试 + 同一套全量测评；doc-isolated = ladder 主评测（逐项叠加的架构变化 + 数据 derisk）；老实验 = doc-isolated 的其余单项实验（优化器、KD 对 CE、尾部估算方式、KD teacher、文档 mask、SWA、router、负熵均衡、第 0 层 dense、Latent MoE、位置编码），和主评测同一套评测；LR 拟合实验；packed = Boxiang 训练时自带的验证，绝对值比 doc-isolated 高约 0.013–0.016，两者的绝对值不能互比）。
- 每张图都换成了数据表，数取自图上的悬停提示：表头是 rung（或横轴上的点），每行是图里的一条线；横轴点多时（LR 扫描、训练步数）行列互换，router 健康曲线均匀抽 12 个点（含首尾）。`·` = 该点没有数据。
- HTML 里靠按钮切换的内容全部展开，每块前面标明是哪个按钮：〔指标：…〕（overall_tsqw / overall_tw / overall_macro / 单个验证集）、〔视图：…〕（窗口、统计量等）、〔窗口：…〕。
- 单位 nats/token（另注 bpb、ppl 的除外）；图里的数大多是“该线 − 0 线”的 Δloss，负数 = 比 0 线好；各节的 0 线写在该节说明里，不同节的 0 线常常不同。
- 默认主指标 overall_tsqw（7 个集合按 √token 加权）；每个 checkpoint 的完整结果（115 个 split、bpb、ppl）在 `trichord/dense_pretrain_result/<Change ID>_<rung>.json`，附录 B 是全部 checkpoint 的 overall_tsqw 索引。

# 59B 生产 run 跟踪 · Qwen3-MoE scaling ladder

前两个页签 = 59B 生产 run（ULTRA59B_MUONH_KD_QBK3）的 val loss 和下游测评（下游每 2k 步一测；val loss 全量约每 4–6k 步，其间补测 val_v2 / v3small）；后面是外部模型和 ladder 研究的存档（doc-isolated 评测：9 个 decon suite，含 private_internal，dpl 指标定义）。数据生成于 2026-11-24 10:32

## 页签：59B downstream

### 最新成绩 vs Qwen3-30B-A3B-Base

最新出齐的 checkpoint

100.0 %

第 97,330 步（100.0 %）：36 / 36 个任务有分（其余为无效分）

超出噪声地领先 / 落后 Qwen3-30B-A3B-Base

19 ▲ · 1 ▼

其余 16 个任务在 ±2σ 内；只看正负号：31 / 36 个高于 Base。各任务取自己最新的 checkpoint（97,330–97,330 步）

平均 Δ vs Qwen3-30B-A3B-Base（36 个任务）

+3.7

知识 / 推理考试 +4.1 · 数学 +2.6 · 代码 +4.4 · 世界知识问答 +10.0 · 中文 -4.7 · 常识 / 阅读 +2.5

### 各任务随训练步数的变化

一个点一个 checkpoint（越新的点颜色越接近文字色、越醒目），虚线 = 实验列表里勾选的 baseline；竖虚线 = 第 58,000 步（59.6 %）换成 phase 2 数据。标题里的数 = 最新一点的分数和它与 Qwen3-30B-A3B-Base 的差。

**〔视图：知识 / 推理考试〕**

**〔视图：数学〕**

**〔视图：代码〕**

**〔视图：世界知识问答〕**

**〔视图：中文〕**

**〔视图：常识 / 阅读〕**

### 实验列表

| 显示 | 颜色 | 模型 | 说明 | 大小 | 已出分 |
|---|---|---|---|---|---|
|   |   | Qwen3-30B-A3B-Base | 外部 baseline：Qwen 官方 base 模型 | 30B-A3B | 66 / 66 |
|   |   | Qwen3-30B-A3B-Instruct-2507 | 外部 baseline：Qwen 官方 Instruct-2507（后训练，非思考模式） | 30B-A3B | 66 / 66 |
|   |   | Qwen3-30B-A3B-Thinking-2507 | 外部 baseline：Qwen 官方 Thinking-2507（后训练的推理模型） | 30B-A3B | 66 / 66 |
|   |   | Qwen3.8-27B | 外部 baseline：Qwen 官方 Qwen3.8-27B（dense，后训练，没有发布 Base） | 27B | 66 / 66 |
|   |   | Qwen3.8-Flash-Next (FP8) | 外部 baseline：Qwen 官方 Qwen3.8-Flash-Next（官方 FP8，后训练；Qwen3.8-Flash 没有开源权重，用它代替） | 125B-A6B | 66 / 66 |
|   |   | Qwen3.8-Max (FP8) | 外部 baseline：Qwen 官方 Qwen3.8-Max（官方 FP8，后训练） | 2.4T-A95B | 66 / 66 |
|   |   | MiMo-V2.5-Pro-Base | 外部参考：59B 的 KD teacher MiMo-V2.5-Pro-Base（Xiaomi 的 base 模型） | 1.02T-A42B | 66 / 66 |
|   |   | Mimi S | 外部 baseline：Mimi S（base 模型） | 30B-A3B | 66 / 66 |
|   |   | DeepSeek-V4-Flash-Base | 外部 baseline：DeepSeek 官方 base 模型 DeepSeek-V4-Flash-Base（官方 FP8 权重） | 284B-A13B | 66 / 66 |
|   |   | ERNIE-5.5-Flash-Base (FP8) | 外部 baseline：Baidu 官方 base 模型 ERNIE-5.5-Flash-Base（官方 FP8 权重） | 280B-A14B | 66 / 66 |
|   |   | Hy3-preview-Base | 外部 baseline：Tencent 官方 base 模型 Hy3-preview-Base | 295B-A21B | 66 / 66 |
|   |   | Flint | 外部参考：Recursive 的 Flint（40B-A2.5B，从头训练的 coding agent 模型，只发布了后训练版本，只能用 SGLang 跑）。和其他外部模型一样用 base 式 few-shot 提示测；它的 35 层滑动窗口只看 513 个 token，few-shot 提示一长（MMLU、LCB、SuperGPQA 等）纯文本续写就变差，短提示的推理题（AIME、HMMT）反而领先。chat 用法下长上下文正常（另测），所以这里的低分是协议不合适，不是运行出错 | 40B-A2.5B | 66 / 66 |
|   |   |   |   |   |   |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 生产 run 的 checkpoint：iter 10,000 / 97,330（10.3 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 生产 run 的 checkpoint：iter 18,000 / 97,330（18.5 %）。评测：xingqianx (harness cfcd736a + 16f7620f) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 生产 run 的 checkpoint：iter 20,000 / 97,330（20.5 %）。评测：boxiangw (harness 66427095 + 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 生产 run 的 checkpoint：iter 24,000 / 97,330（24.7 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 生产 run 的 checkpoint：iter 30,000 / 97,330（30.8 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 生产 run 的 checkpoint：iter 36,000 / 97,330（37.0 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 生产 run 的 checkpoint：iter 38,000 / 97,330（39.0 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 生产 run 的 checkpoint：iter 40,000 / 97,330（41.1 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 生产 run 的 checkpoint：iter 48,000 / 97,330（49.3 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 生产 run 的 checkpoint：iter 50,000 / 97,330（51.4 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 生产 run 的 checkpoint：iter 58,000 / 97,330（59.6 %）。评测：xingqianx (harness 6bf2cd1a); boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 生产 run 的 checkpoint：iter 60,000 / 97,330（61.6 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 生产 run 的 checkpoint：iter 63,500 / 97,330（65.2 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 65 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 生产 run 的 checkpoint：iter 66,000 / 97,330（67.8 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 生产 run 的 checkpoint：iter 68,000 / 97,330（69.9 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 生产 run 的 checkpoint：iter 70,000 / 97,330（71.9 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 生产 run 的 checkpoint：iter 72,000 / 97,330（74.0 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 生产 run 的 checkpoint：iter 74,000 / 97,330（76.0 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 生产 run 的 checkpoint：iter 76,000 / 97,330（78.1 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 生产 run 的 checkpoint：iter 78,000 / 97,330（80.1 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 生产 run 的 checkpoint：iter 80,000 / 97,330（82.2 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 生产 run 的 checkpoint：iter 82,000 / 97,330（84.2 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 生产 run 的 checkpoint：iter 84,000 / 97,330（86.3 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 生产 run 的 checkpoint：iter 86,000 / 97,330（88.4 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 生产 run 的 checkpoint：iter 88,000 / 97,330（90.4 %）。评测：boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 64 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 生产 run 的 checkpoint：iter 90,000 / 97,330（92.5 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 生产 run 的 checkpoint：iter 92,000 / 97,330（94.5 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 生产 run 的 checkpoint：iter 94,000 / 97,330（96.6 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 生产 run 的 checkpoint：iter 96,000 / 97,330（98.6 %）。评测：xingqianx (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |
|   |   | ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 生产 run 的 checkpoint：iter 97,330 / 97,330（100.0 %）。评测：xingqianx (harness 6bf2cd1a); boxiangw (harness 6bf2cd1a) | 58.8B-A3.8B | 66 / 66 |

### 各任务最新成绩 vs Qwen3-30B-A3B-Base（表）

每个任务取 59B 最新已出分的 checkpoint（若不是表里最新的一步，分数旁注明步数）。Δ = 59B − Qwen3-30B-A3B-Base，分数 ×100。▲ / ▼ = 差距超过 2 倍标准误（两边 stderr 合成：2·√(se₁² + se₂²)；lm_eval 没给 stderr 的 SimpleQA / SimpleQA-Verified / FACTS 按二项分布 √(p(1−p)/n) 估），≈ = 在噪声内；悬停 Δ 看这个阈值。条形：向右 = 59B 更高；实色 = 超出噪声，灰色 = 噪声内。“历史最好”是带噪声读数里的最大值，偏高。

| 任务 | 指标 | 59B 最新 | Δ vs Base |   | 历史最好 | Qwen3-30B-A3B-Base | MiMo-V2.5-Pro-Base |
|---|---|---|---|---|---|---|---|
| 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 |
| MMLU-Pro | EM（官方） | 67.8 | +6.1 ▲ |   | 67.8 | 61.7 | - |
| MMLU | acc 总分 | 84.7 | +3.8 ▲ |   | 84.7 | 80.9 | 89.2 |
| MMLU-Redux | acc | 88.1 | +2.8 ▲ |   | 88.1 | 85.4 | 92.4 |
| GPQA-Diamond 采样 | pass@1 | 43.8 | +10.3 ▲ |   | 43.8 | 33.5 | 58.6 |
| GPQA-Diamond greedy | EM | 37.8 | -0.5 ≈ |   | 44.4 第 92,000 步（94.5 %） | 38.3 | 57.7 |
| AGIEval-en | EM 宏平均（官方） | 68.1 | +2.5 ▲ |   | 68.1 | 65.6 | 67.8 |
| SuperGPQA | EM | 38.9 | +3.7 ▲ |   | 38.9 | 35.2 | 7.0 |
| 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 |
| MATH-500 | pass@1 | 61.0 | +2.4 ≈ |   | 61.5 第 88,000 步（90.4 %） | 58.6 | 54.5 |
| Minerva MATH | EM | 68.3 | +5.1 ▲ |   | 68.3 | 63.2 | 63.0 |
| GSM8K NeMo 提示 | EM | 89.0 | +0.1 ≈ |   | 90.3 第 78,000 步（80.1 %） | 88.9 | 88.7 |
| GSM8K Wei 提示 | EM strict | 89.2 | +6.2 ▲ |   | 91.0 第 84,000 步（86.3 %） | 82.9 | 82.9 |
| AIME 2024 | pass@1 | 5.1 | +1.1 ≈ |   | 6.8 第 88,000 步（90.4 %） | 4.0 | 7.7 |
| AIME 2025 | pass@1 | 4.5 | +2.3 ≈ |   | 4.9 第 84,000 步（86.3 %） | 2.2 | 2.3 |
| HMMT Feb 2025 | pass@1 | 1.0 | +0.7 ≈ |   | 1.6 第 70,000 步（71.9 %） | 0.3 | 1.7 |
| 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 |
| LiveCodeBench greedy | pass@1 | 39.2 | +3.1 ≈ |   | 40.2 第 86,000 步（88.4 %） | 36.1 | 45.0 |
| HumanEval | pass@1 | 77.7 | +8.2 ≈ |   | 80.6 第 72,000 步（74.0 %） | 69.5 | 70.2 |
| MBPP | pass@1 | 80.8 | +2.3 ≈ |   | 80.8 | 78.6 | 89.8 |
| LiveCodeBench 采样 | pass@1 | 39.7 | +3.9 ▲ |   | 39.7 | 35.8 | 46.1 |
| 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 |
| TriviaQA | EM | 82.4 | +12.8 ▲ |   | 82.4 | 69.6 | 84.8 |
| Natural Questions | EM | 41.3 | +8.2 ▲ |   | 41.3 第 96,000 步（98.6 %） | 33.1 | 48.2 |
| PopQA | acc（子串，官方） | 42.9 | +14.2 ▲ |   | 42.9 第 96,000 步（98.6 %） | 28.7 | 55.4 |
| SimpleQA | F1 | 12.0 | +5.8 ▲ |   | 12.0 | 6.2 | 27.7 |
| SimpleQA-Verified | 裁判准确率 | 13.4 | +6.6 ▲ |   | 13.9 第 96,000 步（98.6 %） | 6.8 | 28.6 |
| FACTS-parametric | 裁判准确率 | 15.9 | +12.4 ▲ |   | 15.9 | 3.5 | 37.0 |
| 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 |
| Global-MMLU-zh | acc | 78.5 | +1.0 ≈ |   | 79.0 第 90,000 步（92.5 %） | 77.5 | 87.2 |
| INCLUDE-zh | acc | 70.6 | -16.3 ▼ |   | 70.6 | 87.0 | 88.8 |
| MGSM-zh | EM | 84.0 | +1.2 ≈ |   | 86.0 第 92,000 步（94.5 %） | 82.8 | 86.8 |
| 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 |
| HellaSwag | acc_norm | 86.3 | +3.2 ▲ |   | 86.3 | 83.1 | 89.8 |
| WinoGrande | acc | 83.6 | +5.1 ▲ |   | 83.8 第 90,000 步（92.5 %） | 78.5 | 86.0 |
| ARC-Challenge | acc_norm | 95.2 | +1.1 ≈ |   | 95.2 | 94.1 | 97.1 |
| CommonsenseQA | acc | 84.8 | -2.1 ≈ |   | 84.8 | 87.0 | 89.3 |
| PIQA | acc_norm | 85.0 | +3.9 ▲ |   | 85.1 第 88,000 步（90.4 %） | 81.1 | 85.1 |
| RACE-high | acc | 88.7 | -0.6 ≈ |   | 88.9 第 80,000 步（82.2 %） | 89.3 | 88.9 |
| OpenBookQA | acc_norm | 47.8 | +3.0 ≈ |   | 49.0 第 88,000 步（90.4 %） | 44.8 | 50.6 |
| Social IQa | acc | 50.6 | -1.9 ≈ |   | 51.8 第 76,000 步（78.1 %） | 52.5 | 51.2 |
| TruthfulQA | acc | 56.7 | +10.9 ▲ |   | 57.7 第 90,000 步（92.5 %） | 45.8 | 54.8 |

### 全部 benchmark（分类，按重要性排序）

全量测评的全部 36 个任务，每个任务取一个主分数，分 6 类：知识 / 推理考试 7 个、数学 7 个、代码 4 个、世界知识问答 6 个、中文 3 个、常识 / 阅读 9 个；类别和类内的顺序 = 对预训练 base 模型的重要性（题量大、噪声小、对决策有用的在前，已饱和或接近 0 分的在后）。各任务的其它分数（共 30 个指标）在下面的“全量测评结果”里，同样的分类和顺序。

**〔视图：知识 / 推理考试〕**

| 模型 | 大小 | MMLU-Pro<br>EM（官方） | MMLU<br>acc 总分 | MMLU-Redux<br>acc | GPQA-Diamond 采样<br>pass@1 | GPQA-Diamond greedy<br>EM | AGIEval-en<br>EM 宏平均（官方） | SuperGPQA<br>EM |
|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 61.7 | 80.9 | 85.4 | 33.5 | 38.3 | 65.6 | 35.2 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 74.5 | 82.0 | 85.5 | 50.2 | 49.5 | 74.5 | 43.1 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 72.2 | 80.9 | 85.0 | 47.3 | 50.0 | 74.4 | 39.8 |
| Qwen3.8-27B 后训练 | 27B | 66.5 | 82.5 | 85.6 | 52.1 | 54.6 | 60.5 | 24.7 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 71.1 | 86.3 | 88.9 | 62.5 | 66.8 | 66.2 | 37.9 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 79.4 | 89.4 | 92.4 | 56.9 | 50.5 | 75.4 | 54.2 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | - | 89.2 | 92.4 | 58.6 | 57.7 | 67.8 | 7.0 |
| Mimi S | 30B-A3B | 67.1 | 78.8 | 81.4 | 38.2 | 37.2 | 62.2 | 35.5 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 66.1 | 88.7 | 91.5 | 46.1 | 40.3 | 71.1 | 45.1 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 71.3 | 90.8 | 94.7 | 49.1 | 55.1 | 74.9 | 51.1 |
| Hy3-preview-Base | 295B-A21B | 78.2 | 86.9 | 89.9 | 44.6 | 41.8 | 72.1 | 46.1 |
| Flint 后训练 | 40B-A2.5B | 60.4 | 53.1 | 56.5 | 33.5 | 24.0 | - | 29.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 44.3 | 66.3 | 68.8 | 28.3 | 26.0 | 48.7 | 20.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 48.7 | 69.6 | 72.9 | 29.0 | 32.7 | 48.0 | 22.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 46.5 | 69.4 | 72.5 | 28.0 | 22.4 | 50.9 | 22.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 50.1 | 71.7 | 75.9 | 27.9 | 16.8 | 52.0 | 25.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 50.4 | 72.7 | 76.7 | 24.5 | 15.3 | 52.4 | 24.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 51.8 | 74.2 | 77.9 | 32.7 | 26.0 | 55.7 | 26.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 55.5 | 73.7 | 78.1 | 31.0 | 28.6 | 57.2 | 26.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 53.7 | 75.0 | 78.6 | 30.5 | 24.0 | 57.3 | 26.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 54.6 | 76.3 | 80.3 | 33.5 | 27.6 | 58.8 | 27.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 59.1 | 76.9 | 80.2 | 33.5 | 31.6 | 59.1 | 29.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 57.1 | 77.6 | 81.3 | 32.1 | 24.0 | 62.8 | 30.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 61.7 | 78.8 | 82.6 | 34.0 | 31.1 | 64.7 | 31.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 60.0 | 79.2 | 82.8 | 32.2 | 25.5 | 61.2 | 32.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 63.3 | 79.9 | 84.0 | 36.2 | 31.1 | 62.8 | 34.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 61.6 | 79.9 | 83.9 | 35.5 | 30.1 | 61.8 | 33.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 61.9 | 80.8 | 84.5 | 35.9 | 32.1 | 63.3 | 33.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 63.7 | 81.4 | 84.9 | 37.4 | 31.1 | 65.3 | 35.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 63.7 | 81.8 | 84.7 | 38.3 | 36.2 | 62.7 | 34.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 65.5 | 81.6 | 85.4 | 39.3 | 35.7 | 65.6 | 35.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 64.2 | 82.7 | 86.0 | 39.8 | 36.2 | 63.9 | 35.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 64.9 | 83.1 | 86.6 | 39.7 | 38.3 | 64.2 | 36.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 64.2 | 82.7 | 86.2 | 40.2 | 39.8 | 66.1 | 36.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 65.3 | 83.0 | 86.3 | 41.5 | 40.8 | 65.1 | 36.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 66.5 | 83.7 | 86.9 | 41.3 | 41.3 | 67.1 | 37.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 66.9 | 84.0 | 87.7 | 42.4 | 43.4 | 67.3 | 37.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 67.3 | 84.0 | 87.4 | 41.6 | 38.8 | 67.0 | 38.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 67.1 | 84.3 | 87.8 | 43.6 | 44.4 | 67.3 | 38.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 66.9 | 84.5 | 87.5 | 42.7 | 42.3 | 67.3 | 38.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 67.1 | 84.6 | 87.9 | 43.4 | 35.7 | 67.7 | 38.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 67.8 | 84.7 | 88.1 | 43.8 | 37.8 | 68.1 | 38.9 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：数学〕**

| 模型 | 大小 | MATH-500<br>pass@1 | Minerva MATH<br>EM | GSM8K NeMo 提示<br>EM | GSM8K Wei 提示<br>EM strict | AIME 2024<br>pass@1 | AIME 2025<br>pass@1 | HMMT Feb 2025<br>pass@1 |
|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 58.6 | 63.2 | 88.9 | 82.9 | 4.0 | 2.2 | 0.3 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 87.4 | 88.0 | 94.6 | 87.3 | 41.1 | 28.3 | 11.6 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 83.4 | 86.4 | 95.1 | 93.3 | 24.5 | 19.0 | 8.4 |
| Qwen3.8-27B 后训练 | 27B | 84.7 | 86.9 | 95.9 | 95.5 | 46.4 | 37.5 | 23.2 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 87.3 | 92.4 | 96.1 | 79.2 | 54.9 | 44.1 | 23.6 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 83.6 | 86.2 | 89.5 | 88.3 | 32.5 | 23.8 | 21.9 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 54.5 | 63.0 | 88.7 | 82.9 | 7.7 | 2.3 | 1.7 |
| Mimi S | 30B-A3B | 81.3 | 83.6 | 91.4 | 88.1 | 20.3 | 14.3 | 6.2 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 54.9 | 60.6 | 86.7 | 84.2 | 2.4 | 0.9 | 0.4 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 69.5 | 70.9 | 89.8 | 88.1 | 10.0 | 4.6 | 1.0 |
| Hy3-preview-Base | 295B-A21B | 73.6 | 78.6 | 90.2 | 82.4 | 26.9 | 20.7 | 10.5 |
| Flint 后训练 | 40B-A2.5B | 48.9 | 46.8 | 79.8 | 80.9 | 20.5 | 15.2 | 6.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 35.4 | 46.0 | 76.6 | 74.8 | 1.6 | 0.5 | 0.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 39.1 | 48.5 | 81.3 | 77.4 | 1.0 | 0.7 | 0.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 38.5 | 47.2 | 73.6 | 74.9 | 0.6 | 0.4 | 0.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 40.1 | 48.9 | 82.5 | 79.9 | 1.6 | 0.4 | 0.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 40.0 | 50.5 | 85.1 | 82.8 | 0.4 | 0.8 | 0.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 42.7 | 53.1 | 81.3 | 82.5 | 1.6 | 1.1 | 0.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 46.4 | 54.0 | 87.1 | 85.9 | 2.0 | 0.7 | 0.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 45.7 | 54.3 | 84.5 | 84.8 | 1.9 | 1.1 | 0.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 46.5 | 55.1 | 85.1 | 85.2 | 2.8 | 1.5 | 0.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 49.9 | 57.7 | 85.3 | 85.9 | 1.9 | 1.7 | 0.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 47.5 | 56.4 | 87.3 | 86.1 | 2.8 | 2.5 | 0.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 55.0 | 62.1 | 89.4 | 88.6 | 4.0 | 4.5 | 0.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 51.0 | 60.2 | 87.9 | 87.6 | 3.0 | 3.0 | 0.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 56.6 | 63.8 | 90.1 | 90.2 | 5.4 | 3.5 | 0.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 54.1 | 61.3 | 88.9 | 88.0 | 2.9 | 3.4 | 0.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 54.8 | 63.2 | 89.2 | 89.2 | 4.9 | 2.7 | 1.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 57.0 | 64.0 | 88.2 | 89.3 | 4.0 | 2.7 | 0.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 57.4 | 64.2 | 89.2 | 89.2 | 3.6 | 3.7 | 0.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 58.4 | 66.3 | 89.3 | 88.8 | 4.4 | 3.7 | 0.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 57.7 | 65.1 | 90.3 | 90.2 | 4.6 | 3.8 | 0.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 58.7 | 65.1 | 89.2 | 89.4 | 4.3 | 3.5 | 0.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 57.0 | 65.1 | 88.7 | 90.7 | 3.9 | 2.8 | 0.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 61.0 | 66.7 | 90.1 | 91.0 | 5.2 | 4.9 | 0.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 61.4 | 67.5 | 88.9 | 89.5 | 6.0 | 4.6 | 1.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 61.5 | 68.1 | 88.8 | 90.1 | 6.8 | 3.4 | 1.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 58.9 | 67.5 | 89.7 | 90.4 | 4.0 | 4.4 | 0.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 60.1 | 66.8 | 89.5 | 90.2 | 4.9 | 3.2 | 0.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 61.1 | 67.7 | 89.4 | 89.1 | 5.5 | 3.7 | 1.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 60.4 | 67.7 | 88.9 | 89.5 | 5.4 | 3.6 | 0.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 61.0 | 68.3 | 89.0 | 89.2 | 5.1 | 4.5 | 1.0 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：代码〕**

| 模型 | 大小 | LiveCodeBench greedy<br>pass@1 | HumanEval<br>pass@1 | MBPP<br>pass@1 | LiveCodeBench 采样<br>pass@1 |
|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 36.1 | 69.5 | 78.6 | 35.8 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 46.1 | 82.3 | 83.6 | 45.5 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 25.5 | 71.7 | 80.8 | 24.8 |
| Qwen3.8-27B 后训练 | 27B | 40.4 | 79.2 | 63.0 | 41.0 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 40.6 | 86.7 | 85.5 | 37.7 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 51.3 | 83.7 | 86.2 | 51.7 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 45.0 | 70.2 | 89.8 | 46.1 |
| Mimi S | 30B-A3B | 35.3 | 80.5 | 79.3 | 34.4 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 46.5 | 57.4 | 75.7 | 46.6 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 55.5 | 92.3 | 99.1 | 54.6 |
| Hy3-preview-Base | 295B-A21B | 47.5 | 67.0 | 81.7 | 47.6 |
| Flint 后训练 | 40B-A2.5B | 4.4 | 62.1 | 51.8 | 4.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 18.8 | 63.1 | 64.3 | 19.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 23.3 | 61.4 | 67.7 | 22.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 18.5 | 65.1 | 65.5 | 18.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 22.7 | 71.2 | 69.1 | 23.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 23.5 | 66.5 | 70.0 | 23.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 24.4 | 71.1 | 69.0 | 24.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 28.4 | 78.8 | 72.8 | 28.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 27.5 | 72.9 | 72.1 | 27.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 27.5 | 75.2 | 73.8 | 27.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 28.0 | 76.5 | 74.8 | 28.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 29.3 | 71.2 | 74.6 | 29.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 31.2 | 78.4 | 77.1 | 31.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 29.8 | 76.1 | 76.4 | 28.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 34.1 | 78.1 | 76.4 | 33.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 31.0 | 79.5 | 76.6 | 31.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 33.0 | 79.8 | 76.6 | 33.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 32.5 | 80.6 | 79.2 | 32.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 34.4 | 76.1 | 79.2 | 33.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 35.3 | 77.4 | 78.3 | 34.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 34.3 | 75.2 | 78.3 | 35.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 35.5 | 74.5 | 78.7 | 35.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 34.8 | 77.2 | 78.1 | 34.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 38.5 | 76.7 | 78.9 | 38.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 40.2 | 79.1 | 80.2 | 39.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 39.0 | 78.8 | 79.1 | 39.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 38.9 | 75.2 | 79.9 | 38.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 39.2 | 77.0 | 80.7 | 39.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 37.7 | 77.1 | 80.5 | 37.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 38.9 | 76.8 | 80.4 | 38.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 39.2 | 77.7 | 80.8 | 39.7 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：世界知识问答〕**

| 模型 | 大小 | TriviaQA<br>EM | Natural Questions<br>EM | PopQA<br>acc（子串，官方） | SimpleQA<br>F1 | SimpleQA-Verified<br>裁判准确率 | FACTS-parametric<br>裁判准确率 |
|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 69.6 | 33.1 | 28.7 | 6.2 | 6.8 | 3.5 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 68.1 | 28.5 | 30.1 | 16.5 | 18.2 | 3.6 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 68.0 | 28.4 | 28.8 | - | - | - |
| Qwen3.8-27B 后训练 | 27B | - | - | - | - | - | - |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | - | - | - | - | - | - |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 84.4 | - | 54.0 | - | - | - |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 84.8 | 48.2 | 55.4 | 27.7 | 28.6 | 37.0 |
| Mimi S | 30B-A3B | 79.0 | 38.2 | 37.5 | 8.5 | 9.5 | 10.3 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 86.1 | 44.9 | 51.9 | 23.2 | 23.9 | 23.5 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 89.4 | 54.8 | 54.7 | 29.8 | 29.7 | 33.6 |
| Hy3-preview-Base | 295B-A21B | 83.0 | 46.5 | 51.6 | 20.7 | 22.2 | 33.4 |
| Flint 后训练 | 40B-A2.5B | 49.8 | 18.9 | 19.4 | 3.2 | 4.0 | 1.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 61.1 | 24.9 | 22.2 | 3.9 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 64.6 | 24.8 | 23.8 | 4.4 | 4.9 | 2.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 66.3 | 25.3 | 23.9 | 4.6 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 67.0 | 26.9 | 24.0 | 5.0 | 5.9 | 2.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 68.6 | 27.9 | 25.4 | 4.8 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 70.9 | 29.8 | 26.6 | 5.7 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 70.3 | 30.3 | 27.3 | 5.7 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 70.9 | 30.1 | 27.1 | 5.6 | 5.8 | 3.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 72.6 | 32.1 | 29.1 | 6.2 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 73.6 | 31.5 | 30.0 | 6.7 | 7.5 | 4.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 75.5 | 33.4 | 31.2 | 6.9 | 8.6 | 5.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 73.8 | 32.8 | 30.2 | 6.1 | 7.5 | 4.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 75.2 | 33.1 | 31.2 | 6.5 | 7.8 | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 75.4 | 35.2 | 31.4 | 7.1 | 9.5 | 5.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 75.3 | 33.6 | 31.3 | 7.4 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 76.3 | 34.5 | 33.2 | 7.1 | 8.0 | 5.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 77.8 | 35.1 | 33.9 | 7.0 | 7.0 | 6.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 77.5 | 35.8 | 34.8 | 7.5 | 8.5 | 6.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 78.1 | 35.8 | 35.6 | 7.3 | 8.6 | 9.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 78.4 | 36.6 | 35.8 | 8.0 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 79.1 | 36.5 | 37.2 | 8.5 | 10.8 | 8.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 79.1 | 37.8 | 36.7 | 8.7 | 9.4 | 10.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 80.0 | 38.3 | 37.8 | 9.4 | 10.7 | 11.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 80.4 | 38.7 | 39.0 | 9.4 | 11.3 | 11.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 81.2 | 39.6 | 40.0 | 9.6 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 81.3 | 39.9 | 40.8 | 10.2 | 11.4 | 13.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 81.9 | 40.3 | 41.6 | 10.4 | 12.1 | 14.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 81.7 | 40.9 | 42.4 | 11.6 | 12.7 | 14.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 82.4 | 41.3 | 42.9 | 11.8 | 13.9 | 15.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 82.4 | 41.3 | 42.9 | 12.0 | 13.4 | 15.9 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：中文〕**

| 模型 | 大小 | Global-MMLU-zh<br>acc | INCLUDE-zh<br>acc | MGSM-zh<br>EM |
|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 77.5 | 87.0 | 82.8 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 76.8 | 84.2 | 88.8 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 74.8 | 82.4 | 87.6 |
| Qwen3.8-27B 后训练 | 27B | 78.8 | 78.2 | 88.0 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 82.8 | 86.6 | - |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 88.0 | 88.6 | 88.0 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 87.2 | 88.8 | 86.8 |
| Mimi S | 30B-A3B | 74.0 | 62.8 | 81.6 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 87.8 | 89.7 | 86.4 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 88.5 | 88.6 | 90.0 |
| Hy3-preview-Base | 295B-A21B | 85.8 | 89.4 | 87.2 |
| Flint 后训练 | 40B-A2.5B | 53.0 | 38.5 | 72.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 57.2 | 51.4 | 66.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 63.5 | 51.6 | 67.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 65.0 | 53.8 | 63.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 62.3 | 54.3 | 71.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 66.0 | 58.0 | 76.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 68.0 | 59.4 | 72.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 69.8 | 56.1 | 73.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 68.8 | 58.9 | 76.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 69.0 | 59.8 | 77.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 71.0 | 60.9 | 76.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 72.0 | 64.4 | 75.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 72.5 | 60.6 | 79.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 71.8 | 64.0 | 82.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 73.8 | 63.3 | 82.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 73.2 | 65.9 | 82.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 72.8 | 66.1 | 82.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 73.5 | 62.8 | 82.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 74.8 | 62.4 | 81.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 75.2 | 67.0 | 82.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 75.2 | 67.0 | 85.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 77.5 | 67.2 | 82.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 78.0 | 67.3 | 84.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 77.0 | 69.4 | 84.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 76.2 | 67.7 | 84.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 77.5 | 68.8 | 84.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 79.0 | 67.9 | 83.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 76.8 | 69.0 | 86.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 78.0 | 70.3 | 85.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 78.2 | 69.5 | 83.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 78.5 | 70.6 | 84.0 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：常识 / 阅读〕**

| 模型 | 大小 | HellaSwag<br>acc_norm | WinoGrande<br>acc | ARC-Challenge<br>acc_norm | CommonsenseQA<br>acc | PIQA<br>acc_norm | RACE-high<br>acc | OpenBookQA<br>acc_norm | Social IQa<br>acc | TruthfulQA<br>acc |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 83.1 | 78.5 | 94.1 | 87.0 | 81.1 | 89.3 | 44.8 | 52.5 | 45.8 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 79.9 | 74.3 | 95.1 | 86.8 | 80.3 | 91.1 | 44.8 | 54.8 | 61.4 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 78.7 | 74.0 | 95.0 | 86.4 | 81.0 | 89.7 | 42.6 | 50.2 | 55.1 |
| Qwen3.8-27B 后训练 | 27B | 76.0 | 78.8 | 95.8 | 87.9 | 81.7 | 87.7 | 46.4 | 52.7 | 54.1 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 89.0 | 73.7 | 97.4 | 86.9 | 83.7 | 80.9 | 46.2 | 54.5 | 67.5 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 89.8 | 68.5 | 99.6 | 95.9 | 84.9 | 92.0 | 47.0 | 42.8 | 85.8 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 89.8 | 86.0 | 97.1 | 89.3 | 85.1 | 88.9 | 50.6 | 51.2 | 54.8 |
| Mimi S | 30B-A3B | 85.5 | 79.6 | 92.5 | 80.4 | 85.0 | 88.2 | 46.8 | 47.7 | 55.4 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 88.9 | 84.1 | 95.9 | 85.4 | 84.8 | 93.4 | 46.6 | 51.4 | 53.1 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 92.1 | 84.6 | 98.0 | 93.3 | 85.3 | 93.6 | 48.4 | 56.8 | 68.1 |
| Hy3-preview-Base | 295B-A21B | 88.4 | 83.7 | 96.6 | 87.3 | 85.7 | 93.1 | 48.6 | 54.9 | 50.9 |
| Flint 后训练 | 40B-A2.5B | 72.0 | 65.5 | 77.3 | 71.3 | 79.2 | 84.5 | 43.0 | 44.7 | 50.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 79.7 | 74.8 | 83.6 | 73.5 | 82.2 | 82.5 | 46.4 | 50.3 | 48.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 80.6 | 76.9 | 87.4 | 74.9 | 82.5 | 83.6 | 44.6 | 48.8 | 48.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 79.8 | 77.1 | 87.3 | 76.2 | 82.8 | 85.1 | 43.8 | 49.7 | 49.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 81.4 | 77.4 | 88.6 | 77.4 | 81.3 | 84.4 | 47.0 | 49.9 | 48.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 82.0 | 79.6 | 89.1 | 78.5 | 82.4 | 85.4 | 46.2 | 51.7 | 47.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 82.5 | 79.6 | 90.1 | 79.8 | 83.0 | 85.3 | 46.6 | 50.5 | 51.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 82.9 | 78.8 | 91.2 | 79.4 | 82.9 | 85.8 | 47.0 | 51.2 | 49.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 81.9 | 80.7 | 91.2 | 80.1 | 83.1 | 85.4 | 46.8 | 51.1 | 51.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 83.1 | 80.3 | 91.2 | 79.9 | 82.8 | 86.1 | 46.4 | 50.7 | 51.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 84.8 | 80.3 | 91.7 | 81.1 | 83.6 | 86.2 | 48.8 | 50.8 | 52.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 83.8 | 80.7 | 91.6 | 80.6 | 84.1 | 86.7 | 47.8 | 50.1 | 51.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 83.8 | 80.0 | 93.0 | 80.5 | 83.6 | 86.7 | 47.0 | 51.0 | 56.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 83.1 | 80.0 | 94.5 | 80.4 | 83.9 | 86.9 | 46.8 | 49.9 | 56.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 84.4 | 81.8 | 94.0 | 82.1 | 83.6 | 87.7 | 47.4 | 49.8 | 51.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 84.0 | 82.3 | 93.9 | 80.9 | 84.5 | 87.1 | 47.0 | 50.3 | 52.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 84.0 | 81.2 | 93.6 | 83.4 | 84.3 | 87.7 | 46.2 | 49.8 | 56.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 84.3 | 82.1 | 93.6 | 81.7 | 84.6 | 88.0 | 48.6 | 50.8 | 54.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 84.9 | 82.3 | 94.7 | 82.3 | 84.6 | 87.8 | 47.2 | 51.3 | 56.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 84.9 | 81.9 | 94.0 | 83.1 | 84.5 | 87.5 | 46.4 | 51.8 | 56.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 85.0 | 82.7 | 94.2 | 83.9 | 84.2 | 88.1 | 47.4 | 51.0 | 54.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 85.4 | 82.1 | 94.8 | 84.4 | 84.8 | 88.9 | 48.8 | 50.7 | 51.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 85.3 | 82.3 | 94.5 | 83.9 | 84.2 | 88.2 | 48.4 | 51.0 | 52.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 85.5 | 82.1 | 94.5 | 83.4 | 84.7 | 88.3 | 48.4 | 50.8 | 55.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 85.5 | 82.4 | 94.4 | 82.6 | 84.9 | 88.4 | 48.8 | 50.9 | 56.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 85.7 | 83.3 | 94.5 | 82.7 | 85.1 | 88.4 | 49.0 | 50.6 | 55.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 85.7 | 83.8 | 94.7 | 83.5 | 84.7 | 88.6 | 46.2 | 50.3 | 57.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 86.0 | 83.1 | 94.7 | 83.4 | 84.5 | 88.1 | 47.2 | 50.5 | 56.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 86.1 | 83.3 | 95.1 | 83.9 | 85.0 | 88.3 | 48.4 | 50.7 | 56.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 86.2 | 83.7 | 94.9 | 84.7 | 85.0 | 88.2 | 48.0 | 51.0 | 56.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 86.3 | 83.6 | 95.2 | 84.8 | 85.0 | 88.7 | 47.8 | 50.6 | 56.7 |

### 全量测评结果

**〔视图：知识 / 推理考试〕**

知识考试：知识考试多选题，按选项字母的概率打分；综合考试：生成作答（CoT），抽取最终选项 / 答案比对

| 模型 | 大小 | MMLU-Pro<br>EM（官方） | MMLU-Pro<br>EM（未作答算错） | MMLU-Pro<br>未作答率 | MMLU<br>acc 总分 | MMLU<br>acc 总分（并列均分） | MMLU<br>acc STEM | MMLU<br>acc STEM（并列均分） | MMLU-Redux<br>acc | MMLU-Redux<br>acc（并列均分） | GPQA-Diamond greedy<br>EM | GPQA-Diamond 采样<br>pass@1 | GPQA-Diamond 采样<br>多数票 | AGIEval-en<br>EM 宏平均（官方） | AGIEval-en<br>EM 宏平均（无兜底） | AGIEval-en<br>EM（按题数加权） | SuperGPQA<br>EM |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 61.7 | 61.6 | 0.8 | 80.9 | 80.9 | 83.9 | 83.9 | 85.4 | 85.4 | 38.3 | 33.5 | 41.3 | 65.6 | 65.3 | 64.1 | 35.2 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 74.5 | 74.4 | 1.0 | 82.0 | 82.0 | 82.9 | 83.0 | 85.5 | 85.5 | 49.5 | 50.2 | 65.7 | 74.5 | 74.2 | 74.6 | 43.1 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 72.2 | 72.2 | 0.3 | 80.9 | 80.9 | 81.8 | 81.8 | 85.0 | 85.0 | 50.0 | 47.3 | 64.2 | 74.4 | 74.0 | 74.1 | 39.8 |
| Qwen3.8-27B 后训练 | 27B | 66.5 | 64.4 | 17.8 | 82.5 | 82.6 | 81.7 | 81.9 | 85.6 | 85.7 | 54.6 | 52.1 | 74.4 | 60.5 | 57.5 | 56.1 | 24.7 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 71.1 | 69.2 | 18.5 | 86.3 | 86.3 | 86.0 | 85.9 | 88.9 | 88.9 | 66.8 | 62.5 | 82.3 | 66.2 | 64.1 | 66.8 | 37.9 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 79.4 | 79.4 | 0.4 | 89.4 | 89.4 | 91.7 | 91.6 | 92.4 | 92.5 | 50.5 | 56.9 | 70.7 | 75.4 | 75.4 | 73.4 | 54.2 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | - | - | 80.9 | 89.2 | 89.2 | 92.8 | 92.8 | 92.4 | 92.4 | 57.7 | 58.6 | 75.2 | 67.8 | 67.5 | 64.3 | 7.0 |
| Mimi S | 30B-A3B | 67.1 | 67.0 | 0.4 | 78.8 | 78.8 | 76.3 | 76.3 | 81.4 | 81.4 | 37.2 | 38.2 | 49.2 | 62.2 | 61.8 | 61.8 | 35.5 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 66.1 | 66.0 | 1.7 | 88.7 | 88.7 | 90.6 | 90.6 | 91.5 | 91.5 | 40.3 | 46.1 | 58.5 | 71.1 | 71.0 | 68.1 | 45.1 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 71.3 | 70.9 | 3.6 | 90.8 | 90.8 | 95.5 | 95.5 | 94.7 | 94.7 | 55.1 | 49.1 | 65.8 | 74.9 | 74.8 | 71.6 | 51.1 |
| Hy3-preview-Base | 295B-A21B | 78.2 | 78.1 | 0.6 | 86.9 | 86.9 | 87.2 | 87.1 | 89.9 | 89.9 | 41.8 | 44.6 | 53.6 | 72.1 | 72.1 | 69.9 | 46.1 |
| Flint 后训练 | 40B-A2.5B | 60.4 | 60.3 | 1.1 | 53.1 | 53.1 | 52.5 | 52.5 | 56.5 | 56.5 | 24.0 | 33.5 | 47.2 | - | - | - | 29.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 44.3 | 44.1 | 2.1 | 66.3 | 66.4 | 60.5 | 60.7 | 68.8 | 68.9 | 26.0 | 28.3 | 30.4 | 48.7 | 48.2 | 48.4 | 20.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 48.7 | 48.5 | 2.0 | 69.6 | 69.7 | 66.2 | 66.3 | 72.9 | 73.0 | 32.7 | 29.0 | 34.4 | 48.0 | 47.2 | 47.8 | 22.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 46.5 | 46.3 | 1.8 | 69.4 | 69.5 | 67.7 | 67.7 | 72.5 | 72.7 | 22.4 | 28.0 | 31.1 | 50.9 | 50.3 | 50.4 | 22.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 50.1 | 49.7 | 3.5 | 71.7 | 71.7 | 69.9 | 69.9 | 75.9 | 75.8 | 16.8 | 27.9 | 32.6 | 52.0 | 51.5 | 51.8 | 25.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 50.4 | 49.5 | 7.5 | 72.7 | 72.7 | 71.6 | 71.6 | 76.7 | 76.7 | 15.3 | 24.5 | 34.0 | 52.4 | 51.6 | 53.2 | 24.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 51.8 | 51.5 | 2.9 | 74.2 | 74.3 | 73.2 | 73.2 | 77.9 | 78.0 | 26.0 | 32.7 | 40.1 | 55.7 | 55.3 | 55.3 | 26.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 55.5 | 55.2 | 3.0 | 73.7 | 73.7 | 72.6 | 72.7 | 78.1 | 78.0 | 28.6 | 31.0 | 34.4 | 57.2 | 57.0 | 55.5 | 26.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 53.7 | 53.3 | 3.5 | 75.0 | 75.0 | 73.5 | 73.5 | 78.6 | 78.6 | 24.0 | 30.5 | 37.2 | 57.3 | 56.7 | 56.6 | 26.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 54.6 | 54.3 | 3.0 | 76.3 | 76.3 | 75.1 | 75.1 | 80.3 | 80.2 | 27.6 | 33.5 | 41.2 | 58.8 | 58.4 | 57.5 | 27.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 59.1 | 58.9 | 1.9 | 76.9 | 76.9 | 75.1 | 75.3 | 80.2 | 80.2 | 31.6 | 33.5 | 40.8 | 59.1 | 58.9 | 58.6 | 29.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 57.1 | 56.8 | 2.8 | 77.6 | 77.6 | 76.5 | 76.5 | 81.3 | 81.4 | 24.0 | 32.1 | 43.1 | 62.8 | 62.3 | 61.7 | 30.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 61.7 | 61.6 | 1.0 | 78.8 | 78.9 | 78.3 | 78.4 | 82.6 | 82.7 | 31.1 | 34.0 | 38.8 | 64.7 | 64.6 | 63.0 | 31.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 60.0 | 59.8 | 1.7 | 79.2 | 79.2 | 79.8 | 79.8 | 82.8 | 82.8 | 25.5 | 32.2 | 44.1 | 61.2 | 60.8 | 60.6 | 32.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 63.3 | 63.1 | 1.9 | 79.9 | 79.9 | 80.3 | 80.3 | 84.0 | 84.0 | 31.1 | 36.2 | 43.9 | 62.8 | 62.6 | 62.1 | 34.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 61.6 | 61.4 | 1.5 | 79.9 | 80.0 | 80.5 | 80.5 | 83.9 | 83.9 | 30.1 | 35.5 | 48.6 | 61.8 | 61.5 | 61.2 | 33.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 61.9 | 61.7 | 1.5 | 80.8 | 80.7 | 81.0 | 80.9 | 84.5 | 84.4 | 32.1 | 35.9 | 48.1 | 63.3 | 63.1 | 62.1 | 33.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 63.7 | 63.6 | 1.0 | 81.4 | 81.5 | 81.6 | 81.8 | 84.9 | 85.1 | 31.1 | 37.4 | 43.5 | 65.3 | 65.1 | 64.1 | 35.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 63.7 | 63.6 | 1.5 | 81.8 | 81.8 | 81.2 | 81.2 | 84.7 | 84.8 | 36.2 | 38.3 | 49.7 | 62.7 | 62.4 | 62.4 | 34.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 65.5 | 65.4 | 1.0 | 81.6 | 81.6 | 81.8 | 81.7 | 85.4 | 85.4 | 35.7 | 39.3 | 48.2 | 65.6 | 65.2 | 64.6 | 35.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 64.2 | 64.1 | 0.9 | 82.7 | 82.7 | 82.8 | 82.8 | 86.0 | 86.0 | 36.2 | 39.8 | 50.5 | 63.9 | 63.7 | 63.4 | 35.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 64.9 | 64.7 | 1.4 | 83.1 | 83.0 | 82.7 | 82.7 | 86.6 | 86.5 | 38.3 | 39.7 | 52.2 | 64.2 | 64.1 | 63.4 | 36.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 64.2 | 64.0 | 1.6 | 82.7 | 82.7 | 83.4 | 83.3 | 86.2 | 86.1 | 39.8 | 40.2 | 53.8 | 66.1 | 65.9 | 65.1 | 36.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 65.3 | 65.2 | 1.4 | 83.0 | 83.1 | 83.7 | 83.7 | 86.3 | 86.3 | 40.8 | 41.5 | 55.4 | 65.1 | 64.9 | 64.3 | 36.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 66.5 | 66.4 | 1.1 | 83.7 | 83.7 | 83.6 | 83.8 | 86.9 | 87.0 | 41.3 | 41.3 | 51.4 | 67.1 | 66.9 | 65.9 | 37.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 66.9 | 66.8 | 0.9 | 84.0 | 84.0 | 84.6 | 84.5 | 87.7 | 87.7 | 43.4 | 42.4 | 57.9 | 67.3 | 67.0 | 65.7 | 37.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 67.3 | 67.2 | 1.0 | 84.0 | 83.9 | 84.3 | 84.2 | 87.4 | 87.4 | 38.8 | 41.6 | 55.0 | 67.0 | 66.8 | 65.8 | 38.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 67.1 | 67.0 | 1.0 | 84.3 | 84.3 | 84.8 | 84.8 | 87.8 | 87.8 | 44.4 | 43.6 | 56.4 | 67.3 | 67.1 | 65.9 | 38.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 66.9 | 66.8 | 1.1 | 84.5 | 84.5 | 84.7 | 84.7 | 87.5 | 87.5 | 42.3 | 42.7 | 54.5 | 67.3 | 67.0 | 66.3 | 38.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 67.1 | 67.0 | 1.2 | 84.6 | 84.6 | 85.0 | 85.0 | 87.9 | 88.0 | 35.7 | 43.4 | 54.1 | 67.7 | 67.5 | 66.6 | 38.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 67.8 | 67.7 | 1.0 | 84.7 | 84.7 | 85.3 | 85.1 | 88.1 | 88.2 | 37.8 | 43.8 | 56.6 | 68.1 | 68.0 | 66.8 | 38.9 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：数学〕**

生成解答，比对最终答案

| 模型 | 大小 | MATH-500<br>pass@1 | MATH-500<br>pass@32 | Minerva MATH<br>EM | Minerva MATH<br>EM（Hendrycks） | GSM8K NeMo 提示<br>EM | GSM8K Wei 提示<br>EM strict | GSM8K Wei 提示<br>EM flexible | AIME 2024<br>pass@1 | AIME 2024<br>pass@32 | AIME 2025<br>pass@1 | AIME 2025<br>pass@32 | HMMT Feb 2025<br>pass@1 | HMMT Feb 2025<br>pass@32 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 58.6 | 93.8 | 63.2 | 57.8 | 88.9 | 82.9 | 88.8 | 4.0 | 40.0 | 2.2 | 26.7 | 0.3 | 6.7 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 87.4 | 98.8 | 88.0 | 74.9 | 94.6 | 87.3 | 91.2 | 41.1 | 73.3 | 28.3 | 56.7 | 11.6 | 40.0 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 83.4 | 97.2 | 86.4 | 64.8 | 95.1 | 93.3 | 93.4 | 24.5 | 63.3 | 19.0 | 40.0 | 8.4 | 16.7 |
| Qwen3.8-27B 后训练 | 27B | 84.7 | 99.2 | 86.9 | 70.0 | 95.9 | 95.5 | 95.5 | 46.4 | 86.7 | 37.5 | 76.7 | 23.2 | 70.0 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 87.3 | 99.2 | 92.4 | 21.9 | 96.1 | 79.2 | 79.4 | 54.9 | 86.7 | 44.1 | 73.3 | 23.6 | 70.0 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 83.6 | 100.0 | 86.2 | 74.6 | 89.5 | 88.3 | 95.1 | 32.5 | 90.0 | 23.8 | 80.0 | 21.9 | 80.0 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 54.5 | 97.8 | 63.0 | 60.0 | 88.7 | 82.9 | 89.3 | 7.7 | 53.3 | 2.3 | 26.7 | 1.7 | 26.7 |
| Mimi S | 30B-A3B | 81.3 | 98.0 | 83.6 | 79.4 | 91.4 | 88.1 | 88.1 | 20.3 | 56.7 | 14.3 | 46.7 | 6.2 | 23.3 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 54.9 | 95.2 | 60.6 | 56.9 | 86.7 | 84.2 | 84.8 | 2.4 | 33.3 | 0.9 | 20.0 | 0.4 | 13.3 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 69.5 | 97.8 | 70.9 | 64.6 | 89.8 | 88.1 | 90.8 | 10.0 | 60.0 | 4.6 | 46.7 | 1.0 | 16.7 |
| Hy3-preview-Base | 295B-A21B | 73.6 | 98.6 | 78.6 | 68.1 | 90.2 | 82.4 | 86.2 | 26.9 | 73.3 | 20.7 | 66.7 | 10.5 | 50.0 |
| Flint 后训练 | 40B-A2.5B | 48.9 | 97.4 | 46.8 | 40.5 | 79.8 | 80.9 | 78.8 | 20.5 | 73.3 | 15.2 | 63.3 | 6.5 | 36.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 35.4 | 85.6 | 46.0 | 41.9 | 76.6 | 74.8 | 75.3 | 1.6 | 23.3 | 0.5 | 13.3 | 0.1 | 3.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 39.1 | 88.0 | 48.5 | 44.7 | 81.3 | 77.4 | 77.8 | 1.0 | 20.0 | 0.7 | 10.0 | 0.6 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 38.5 | 85.2 | 47.2 | 44.5 | 73.6 | 74.9 | 75.3 | 0.6 | 6.7 | 0.4 | 13.3 | 0.1 | 3.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 40.1 | 87.0 | 48.9 | 45.9 | 82.5 | 79.9 | 80.7 | 1.6 | 26.7 | 0.4 | 10.0 | 0.1 | 3.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 40.0 | 88.8 | 50.5 | 47.2 | 85.1 | 82.8 | 83.4 | 0.4 | 6.7 | 0.8 | 16.7 | 0.3 | 10.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 42.7 | 89.0 | 53.1 | 50.1 | 81.3 | 82.5 | 82.6 | 1.6 | 23.3 | 1.1 | 16.7 | 0.0 | 0.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 46.4 | 90.0 | 54.0 | 49.9 | 87.1 | 85.9 | 86.3 | 2.0 | 20.0 | 0.7 | 10.0 | 0.1 | 3.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 45.7 | 91.2 | 54.3 | 51.3 | 84.5 | 84.8 | 85.0 | 1.9 | 16.7 | 1.1 | 13.3 | 0.4 | 13.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 46.5 | 90.0 | 55.1 | 50.6 | 85.1 | 85.2 | 85.4 | 2.8 | 30.0 | 1.5 | 20.0 | 0.3 | 6.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 49.9 | 90.8 | 57.7 | 54.4 | 85.3 | 85.9 | 86.0 | 1.9 | 16.7 | 1.7 | 16.7 | 0.1 | 3.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 47.5 | 91.0 | 56.4 | 52.3 | 87.3 | 86.1 | 86.4 | 2.8 | 26.7 | 2.5 | 26.7 | 0.2 | 6.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 55.0 | 93.4 | 62.1 | 58.9 | 89.4 | 88.6 | 88.7 | 4.0 | 23.3 | 4.5 | 30.0 | 0.5 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 51.0 | 92.6 | 60.2 | 56.8 | 87.9 | 87.6 | 87.6 | 3.0 | 30.0 | 3.0 | 30.0 | 0.2 | 6.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 56.6 | 94.8 | 63.8 | 60.6 | 90.1 | 90.2 | 90.1 | 5.4 | 43.3 | 3.5 | 36.7 | 0.3 | 6.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 54.1 | 94.4 | 61.3 | 56.8 | 88.9 | 88.0 | 88.1 | 2.9 | 30.0 | 3.4 | 26.7 | 0.7 | 13.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 54.8 | 95.4 | 63.2 | 57.5 | 89.2 | 89.2 | 89.2 | 4.9 | 33.3 | 2.7 | 26.7 | 1.6 | 20.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 57.0 | 95.0 | 64.0 | 59.7 | 88.2 | 89.3 | 89.2 | 4.0 | 26.7 | 2.7 | 23.3 | 0.6 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 57.4 | 94.8 | 64.2 | 59.4 | 89.2 | 89.2 | 89.2 | 3.6 | 30.0 | 3.7 | 26.7 | 0.7 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 58.4 | 95.2 | 66.3 | 61.4 | 89.3 | 88.8 | 88.9 | 4.4 | 36.7 | 3.7 | 33.3 | 0.8 | 13.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 57.7 | 94.4 | 65.1 | 59.9 | 90.3 | 90.2 | 90.1 | 4.6 | 40.0 | 3.8 | 26.7 | 0.5 | 13.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 58.7 | 94.4 | 65.1 | 60.2 | 89.2 | 89.4 | 89.5 | 4.3 | 36.7 | 3.5 | 20.0 | 0.3 | 10.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 57.0 | 94.4 | 65.1 | 61.3 | 88.7 | 90.7 | 90.6 | 3.9 | 30.0 | 2.8 | 23.3 | 0.9 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 61.0 | 96.2 | 66.7 | 60.4 | 90.1 | 91.0 | 91.0 | 5.2 | 36.7 | 4.9 | 30.0 | 0.5 | 10.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 61.4 | 96.4 | 67.5 | 61.8 | 88.9 | 89.5 | 89.5 | 6.0 | 40.0 | 4.6 | 30.0 | 1.0 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 61.5 | 95.8 | 68.1 | 62.6 | 88.8 | 90.1 | 90.0 | 6.8 | 43.3 | 3.4 | 23.3 | 1.0 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 58.9 | 96.4 | 67.5 | 61.2 | 89.7 | 90.4 | 90.3 | 4.0 | 40.0 | 4.4 | 30.0 | 0.9 | 20.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 60.1 | 95.4 | 66.8 | 60.6 | 89.5 | 90.2 | 90.2 | 4.9 | 36.7 | 3.2 | 36.7 | 0.7 | 13.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 61.1 | 96.4 | 67.7 | 60.6 | 89.4 | 89.1 | 89.1 | 5.5 | 43.3 | 3.7 | 33.3 | 1.1 | 16.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 60.4 | 96.2 | 67.7 | 60.8 | 88.9 | 89.5 | 89.5 | 5.4 | 36.7 | 3.6 | 40.0 | 0.6 | 13.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 61.0 | 96.2 | 68.3 | 61.3 | 89.0 | 89.2 | 89.2 | 5.1 | 40.0 | 4.5 | 30.0 | 1.0 | 20.0 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：代码〕**

生成代码并执行打分

| 模型 | 大小 | LiveCodeBench greedy<br>pass@1 | LiveCodeBench 采样<br>pass@1 | LiveCodeBench 采样<br>pass@32 | HumanEval<br>pass@1 | HumanEval<br>pass@32 | MBPP<br>pass@1 | MBPP<br>pass@32 |
|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 36.1 | 35.8 | 51.7 | 69.5 | 86.6 | 78.6 | 94.9 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 46.1 | 45.5 | 59.4 | 82.3 | 90.9 | 83.6 | 91.4 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 25.5 | 24.8 | 33.6 | 71.7 | 87.2 | 80.8 | 92.6 |
| Qwen3.8-27B 后训练 | 27B | 40.4 | 41.0 | 61.8 | 79.2 | 91.5 | 63.0 | 92.2 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 40.6 | 37.7 | 66.2 | 86.7 | 96.3 | 85.5 | 96.5 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 51.3 | 51.7 | 70.0 | 83.7 | 95.1 | 86.2 | 97.3 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 45.0 | 46.1 | 64.5 | 70.2 | 97.6 | 89.8 | 96.9 |
| Mimi S | 30B-A3B | 35.3 | 34.4 | 52.7 | 80.5 | 93.9 | 79.3 | 93.4 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 46.5 | 46.6 | 63.7 | 57.4 | 83.5 | 75.7 | 93.8 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 55.5 | 54.6 | 75.4 | 92.3 | 99.4 | 99.1 | 100.0 |
| Hy3-preview-Base | 295B-A21B | 47.5 | 47.6 | 65.9 | 67.0 | 89.0 | 81.7 | 96.5 |
| Flint 后训练 | 40B-A2.5B | 4.4 | 4.1 | 15.8 | 62.1 | 86.0 | 51.8 | 84.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 18.8 | 19.1 | 32.7 | 63.1 | 81.1 | 64.3 | 87.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 23.3 | 22.9 | 35.8 | 61.4 | 85.4 | 67.7 | 93.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 18.5 | 18.2 | 30.9 | 65.1 | 82.9 | 65.5 | 90.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 22.7 | 23.4 | 37.5 | 71.2 | 87.8 | 69.1 | 93.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 23.5 | 23.0 | 38.6 | 66.5 | 87.8 | 70.0 | 93.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 24.4 | 24.8 | 39.3 | 71.1 | 87.2 | 69.0 | 91.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 28.4 | 28.6 | 42.6 | 78.8 | 90.9 | 72.8 | 91.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 27.5 | 27.5 | 38.4 | 72.9 | 85.4 | 72.1 | 91.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 27.5 | 27.6 | 42.4 | 75.2 | 89.6 | 73.8 | 92.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 28.0 | 28.5 | 44.3 | 76.5 | 89.0 | 74.8 | 93.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 29.3 | 29.8 | 45.4 | 71.2 | 87.2 | 74.6 | 91.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 31.2 | 31.4 | 44.7 | 78.4 | 90.2 | 77.1 | 94.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 29.8 | 28.5 | 42.3 | 76.1 | 87.8 | 76.4 | 93.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 34.1 | 33.7 | 49.8 | 78.1 | 92.1 | 76.4 | 93.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 31.0 | 31.2 | 47.5 | 79.5 | 91.5 | 76.6 | 94.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 33.0 | 33.6 | 50.4 | 79.8 | 92.1 | 76.6 | 94.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 32.5 | 32.1 | 46.9 | 80.6 | 91.5 | 79.2 | 94.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 34.4 | 33.6 | 49.0 | 76.1 | 89.6 | 79.2 | 93.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 35.3 | 34.1 | 50.0 | 77.4 | 89.0 | 78.3 | 93.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 34.3 | 35.3 | 50.8 | 75.2 | 89.0 | 78.3 | 93.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 35.5 | 35.6 | 50.6 | 74.5 | 86.0 | 78.7 | 94.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 34.8 | 34.9 | 50.9 | 77.2 | 92.1 | 78.1 | 93.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 38.5 | 38.4 | 52.8 | 76.7 | 93.3 | 78.9 | 94.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 40.2 | 39.3 | 54.7 | 79.1 | 92.1 | 80.2 | 94.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 39.0 | 39.2 | 53.5 | 78.8 | 92.7 | 79.1 | 94.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 38.9 | 38.9 | 55.5 | 75.2 | 92.7 | 79.9 | 94.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 39.2 | 39.2 | 54.8 | 77.0 | 92.1 | 80.7 | 94.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 37.7 | 37.8 | 54.0 | 77.1 | 92.1 | 80.5 | 94.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 38.9 | 38.8 | 54.5 | 76.8 | 90.9 | 80.4 | 94.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 39.2 | 39.7 | 55.5 | 77.7 | 92.1 | 80.8 | 95.3 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：世界知识问答〕**

事实问答：短答案生成，取回答的第一行比对；知识：LLM 裁判判对错

| 模型 | 大小 | TriviaQA<br>EM | TriviaQA<br>EM（Wiki 子集） | Natural Questions<br>EM | PopQA<br>acc（子串，官方） | PopQA<br>EM | SimpleQA<br>F1 | SimpleQA<br>correct | SimpleQA<br>not_attempted | SimpleQA-Verified<br>裁判准确率 | FACTS-parametric<br>裁判准确率 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 69.6 | 71.9 | 33.1 | 28.7 | 28.3 | 6.2 | 6.1 | 0.1 | 6.8 | 3.5 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 68.1 | 70.9 | 28.5 | 30.1 | 29.0 | 16.5 | 16.5 | 0.1 | 18.2 | 3.6 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 68.0 | 70.7 | 28.4 | 28.8 | 28.3 | - | - | 24.5 | - | - |
| Qwen3.8-27B 后训练 | 27B | - | - | - | - | - | - | - | 100.0 | - | - |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | - | - | - | - | - | - | - | 100.0 | - | - |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 84.4 | 85.9 | - | 54.0 | 53.7 | - | - | 99.6 | - | - |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 84.8 | 86.2 | 48.2 | 55.4 | 55.1 | 27.7 | 27.7 | 0.1 | 28.6 | 37.0 |
| Mimi S | 30B-A3B | 79.0 | 81.4 | 38.2 | 37.5 | 37.0 | 8.5 | 8.5 | 0.1 | 9.5 | 10.3 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 86.1 | 87.5 | 44.9 | 51.9 | 51.5 | 23.2 | 19.9 | 28.7 | 23.9 | 23.5 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 89.4 | 90.6 | 54.8 | 54.7 | 54.5 | 29.8 | 29.7 | 0.4 | 29.7 | 33.6 |
| Hy3-preview-Base | 295B-A21B | 83.0 | 84.6 | 46.5 | 51.6 | 51.2 | 20.7 | 19.8 | 8.9 | 22.2 | 33.4 |
| Flint 后训练 | 40B-A2.5B | 49.8 | 52.5 | 18.9 | 19.4 | 19.0 | 3.2 | 3.1 | 5.6 | 4.0 | 1.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 61.1 | 63.8 | 24.9 | 22.2 | 21.6 | 3.9 | 3.9 | 0.0 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 64.6 | 67.2 | 24.8 | 23.8 | 23.2 | 4.4 | 4.4 | 0.0 | 4.9 | 2.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 66.3 | 68.7 | 25.3 | 23.9 | 23.4 | 4.6 | 4.6 | 0.0 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 67.0 | 69.5 | 26.9 | 24.0 | 23.5 | 5.0 | 5.0 | 0.1 | 5.9 | 2.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 68.6 | 71.2 | 27.9 | 25.4 | 24.9 | 4.8 | 4.8 | 0.1 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 70.9 | 73.3 | 29.8 | 26.6 | 26.1 | 5.7 | 5.7 | 0.1 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 70.3 | 72.9 | 30.3 | 27.3 | 26.9 | 5.7 | 5.7 | 0.0 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 70.9 | 73.3 | 30.1 | 27.1 | 26.3 | 5.6 | 5.6 | 0.2 | 5.8 | 3.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 72.6 | 75.2 | 32.1 | 29.1 | 28.6 | 6.2 | 6.2 | 0.0 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 73.6 | 76.2 | 31.5 | 30.0 | 29.3 | 6.7 | 6.7 | 0.4 | 7.5 | 4.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 75.5 | 77.9 | 33.4 | 31.2 | 30.6 | 6.9 | 6.9 | 0.1 | 8.6 | 5.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 73.8 | 76.4 | 32.8 | 30.2 | 29.7 | 6.1 | 6.1 | 0.3 | 7.5 | 4.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 75.2 | 77.7 | 33.1 | 31.2 | 30.6 | 6.5 | 6.4 | 2.9 | 7.8 | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 75.4 | 78.0 | 35.2 | 31.4 | 31.0 | 7.1 | 7.1 | 0.5 | 9.5 | 5.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 75.3 | 77.5 | 33.6 | 31.3 | 30.8 | 7.4 | 7.4 | 0.6 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 76.3 | 78.7 | 34.5 | 33.2 | 32.5 | 7.1 | 7.1 | 0.8 | 8.0 | 5.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 77.8 | 80.2 | 35.1 | 33.9 | 33.3 | 7.0 | 7.0 | 0.3 | 7.0 | 6.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 77.5 | 79.8 | 35.8 | 34.8 | 34.2 | 7.5 | 7.5 | 0.3 | 8.5 | 6.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 78.1 | 80.6 | 35.8 | 35.6 | 35.1 | 7.3 | 7.3 | 0.1 | 8.6 | 9.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 78.4 | 80.7 | 36.6 | 35.8 | 35.2 | 8.0 | 8.0 | 0.6 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 79.1 | 81.4 | 36.5 | 37.2 | 36.7 | 8.5 | 8.5 | 0.2 | 10.8 | 8.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 79.1 | 81.5 | 37.8 | 36.7 | 36.2 | 8.7 | 8.7 | 0.6 | 9.4 | 10.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 80.0 | 82.6 | 38.3 | 37.8 | 37.4 | 9.4 | 9.4 | 1.3 | 10.7 | 11.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 80.4 | 82.8 | 38.7 | 39.0 | 38.5 | 9.4 | 9.4 | 1.3 | 11.3 | 11.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 81.2 | 83.5 | 39.6 | 40.0 | 39.6 | 9.6 | 9.5 | 1.6 | - | - |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 81.3 | 83.6 | 39.9 | 40.8 | 40.2 | 10.2 | 10.1 | 2.2 | 11.4 | 13.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 81.9 | 84.1 | 40.3 | 41.6 | 41.1 | 10.4 | 10.2 | 3.4 | 12.1 | 14.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 81.7 | 84.2 | 40.9 | 42.4 | 41.9 | 11.6 | 11.4 | 3.2 | 12.7 | 14.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 82.4 | 84.7 | 41.3 | 42.9 | 42.5 | 11.8 | 11.5 | 4.5 | 13.9 | 15.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 82.4 | 85.0 | 41.3 | 42.9 | 42.4 | 12.0 | 11.7 | 3.5 | 13.4 | 15.9 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：中文〕**

知识考试：知识考试多选题，按选项字母的概率打分；综合考试：生成作答（CoT），抽取最终选项 / 答案比对

| 模型 | 大小 | Global-MMLU-zh<br>acc | Global-MMLU-zh<br>acc（并列均分） | INCLUDE-zh<br>acc | INCLUDE-zh<br>acc（并列均分） | MGSM-zh<br>EM |
|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 77.5 | 77.5 | 87.0 | 87.0 | 82.8 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 76.8 | 76.8 | 84.2 | 84.2 | 88.8 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 74.8 | 74.8 | 82.4 | 82.4 | 87.6 |
| Qwen3.8-27B 后训练 | 27B | 78.8 | 78.6 | 78.2 | 78.0 | 88.0 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 82.8 | 82.8 | 86.6 | 86.6 | - |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 88.0 | 88.1 | 88.6 | 88.6 | 88.0 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 87.2 | 87.2 | 88.8 | 88.8 | 86.8 |
| Mimi S | 30B-A3B | 74.0 | 74.0 | 62.8 | 62.8 | 81.6 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 87.8 | 87.8 | 89.7 | 89.7 | 86.4 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 88.5 | 88.5 | 88.6 | 88.6 | 90.0 |
| Hy3-preview-Base | 295B-A21B | 85.8 | 85.8 | 89.4 | 89.4 | 87.2 |
| Flint 后训练 | 40B-A2.5B | 53.0 | 53.0 | 38.5 | 38.5 | 72.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 57.2 | 57.1 | 51.4 | 50.8 | 66.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 63.5 | 63.2 | 51.6 | 51.7 | 67.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 65.0 | 65.1 | 53.8 | 53.4 | 63.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 62.3 | 62.7 | 54.3 | 54.6 | 71.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 66.0 | 65.8 | 58.0 | 57.8 | 76.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 68.0 | 68.1 | 59.4 | 59.4 | 72.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 69.8 | 69.1 | 56.1 | 56.3 | 73.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 68.8 | 68.5 | 58.9 | 59.2 | 76.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 69.0 | 69.8 | 59.8 | 59.9 | 77.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 71.0 | 71.0 | 60.9 | 60.9 | 76.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 72.0 | 72.1 | 64.4 | 64.6 | 75.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 72.5 | 72.2 | 60.6 | 60.4 | 79.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 71.8 | 72.0 | 64.0 | 63.9 | 82.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 73.8 | 73.5 | 63.3 | 63.1 | 82.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 73.2 | 73.1 | 65.9 | 65.7 | 82.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 72.8 | 72.8 | 66.1 | 66.3 | 82.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 73.5 | 73.4 | 62.8 | 62.5 | 82.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 74.8 | 74.9 | 62.4 | 62.9 | 81.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 75.2 | 75.2 | 67.0 | 67.1 | 82.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 75.2 | 75.1 | 67.0 | 66.9 | 85.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 77.5 | 77.9 | 67.2 | 67.1 | 82.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 78.0 | 77.9 | 67.3 | 67.3 | 84.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 77.0 | 77.1 | 69.4 | 69.1 | 84.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 76.2 | 76.0 | 67.7 | 67.6 | 84.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 77.5 | 77.6 | 68.8 | 68.6 | 84.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 79.0 | 78.9 | 67.9 | 67.9 | 83.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 76.8 | 76.9 | 69.0 | 69.0 | 86.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 78.0 | 78.0 | 70.3 | 70.5 | 85.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 78.2 | 78.0 | 69.5 | 69.9 | 83.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 78.5 | 78.4 | 70.6 | 70.2 | 84.0 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：常识 / 阅读〕**

常识推理：英文多选题；阅读理解：读一篇文章，答多选题

| 模型 | 大小 | HellaSwag<br>acc_norm | WinoGrande<br>acc | ARC-Challenge<br>acc_norm | ARC-Challenge<br>acc（并列均分） | CommonsenseQA<br>acc | CommonsenseQA<br>acc（并列均分） | PIQA<br>acc_norm | PIQA<br>acc | RACE-high<br>acc | RACE-high<br>acc（并列均分） | OpenBookQA<br>acc_norm | OpenBookQA<br>acc | Social IQa<br>acc | Social IQa<br>acc_norm | TruthfulQA<br>acc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Base | 30B-A3B | 83.1 | 78.5 | 94.1 | 94.1 | 87.0 | 87.0 | 81.1 | 81.0 | 89.3 | 89.3 | 44.8 | 33.8 | 52.5 | 55.3 | 45.8 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 79.9 | 74.3 | 95.1 | 95.1 | 86.8 | 86.8 | 80.3 | 80.4 | 91.1 | 91.1 | 44.8 | 32.2 | 54.8 | 55.8 | 61.4 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 78.7 | 74.0 | 95.0 | 95.0 | 86.4 | 86.3 | 81.0 | 80.5 | 89.7 | 89.7 | 42.6 | 29.8 | 50.2 | 53.6 | 55.1 |
| Qwen3.8-27B 后训练 | 27B | 76.0 | 78.8 | 95.8 | 95.9 | 87.9 | 88.0 | 81.7 | 80.9 | 87.7 | 87.9 | 46.4 | 33.6 | 52.7 | 55.9 | 54.1 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 89.0 | 73.7 | 97.4 | 97.4 | 86.9 | 86.9 | 83.7 | 82.7 | 80.9 | 80.9 | 46.2 | 35.2 | 54.5 | 54.0 | 67.5 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 89.8 | 68.5 | 99.6 | 99.6 | 95.9 | 95.9 | 84.9 | 83.2 | 92.0 | 92.0 | 47.0 | 37.6 | 42.8 | 44.8 | 85.8 |
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 89.8 | 86.0 | 97.1 | 97.1 | 89.3 | 89.3 | 85.1 | 84.3 | 88.9 | 88.9 | 50.6 | 38.8 | 51.2 | 55.0 | 54.8 |
| Mimi S | 30B-A3B | 85.5 | 79.6 | 92.5 | 92.5 | 80.4 | 80.5 | 85.0 | 83.2 | 88.2 | 88.2 | 46.8 | 37.2 | 47.7 | 48.9 | 55.4 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 88.9 | 84.1 | 95.9 | 95.9 | 85.4 | 85.4 | 84.8 | 83.1 | 93.4 | 93.4 | 46.6 | 37.6 | 51.4 | 54.3 | 53.1 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 92.1 | 84.6 | 98.0 | 98.0 | 93.3 | 93.3 | 85.3 | 83.5 | 93.6 | 93.6 | 48.4 | 36.4 | 56.8 | 63.8 | 68.1 |
| Hy3-preview-Base | 295B-A21B | 88.4 | 83.7 | 96.6 | 96.6 | 87.3 | 87.3 | 85.7 | 84.5 | 93.1 | 93.1 | 48.6 | 37.4 | 54.9 | 59.8 | 50.9 |
| Flint 后训练 | 40B-A2.5B | 72.0 | 65.5 | 77.3 | 77.3 | 71.3 | 71.3 | 79.2 | 77.9 | 84.5 | 84.5 | 43.0 | 32.4 | 44.7 | 47.9 | 50.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 10000 | 58.8B-A3.8B | 79.7 | 74.8 | 83.6 | 83.7 | 73.5 | 73.5 | 82.2 | 81.3 | 82.5 | 82.5 | 46.4 | 35.2 | 50.3 | 54.3 | 48.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 18000 | 58.8B-A3.8B | 80.6 | 76.9 | 87.4 | 87.5 | 74.9 | 74.7 | 82.5 | 81.4 | 83.6 | 83.6 | 44.6 | 35.4 | 48.8 | 52.9 | 48.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 20000 | 58.8B-A3.8B | 79.8 | 77.1 | 87.3 | 87.2 | 76.2 | 76.2 | 82.8 | 81.3 | 85.1 | 85.0 | 43.8 | 34.4 | 49.7 | 54.4 | 49.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 24000 | 58.8B-A3.8B | 81.4 | 77.4 | 88.6 | 88.6 | 77.4 | 77.3 | 81.3 | 80.8 | 84.4 | 84.3 | 47.0 | 36.6 | 49.9 | 54.7 | 48.6 |
| ULTRA59B_MUONH_KD_QBK3 · iter 30000 | 58.8B-A3.8B | 82.0 | 79.6 | 89.1 | 89.1 | 78.5 | 78.4 | 82.4 | 81.6 | 85.4 | 85.4 | 46.2 | 33.6 | 51.7 | 53.7 | 47.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 36000 | 58.8B-A3.8B | 82.5 | 79.6 | 90.1 | 90.2 | 79.8 | 79.8 | 83.0 | 81.6 | 85.3 | 85.3 | 46.6 | 35.8 | 50.5 | 54.6 | 51.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 38000 | 58.8B-A3.8B | 82.9 | 78.8 | 91.2 | 91.3 | 79.4 | 79.5 | 82.9 | 81.8 | 85.8 | 85.8 | 47.0 | 36.0 | 51.2 | 54.6 | 49.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 40000 | 58.8B-A3.8B | 81.9 | 80.7 | 91.2 | 91.2 | 80.1 | 80.2 | 83.1 | 82.1 | 85.4 | 85.3 | 46.8 | 34.8 | 51.1 | 55.5 | 51.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 48000 | 58.8B-A3.8B | 83.1 | 80.3 | 91.2 | 91.1 | 79.9 | 79.9 | 82.8 | 81.6 | 86.1 | 86.3 | 46.4 | 35.4 | 50.7 | 54.2 | 51.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 50000 | 58.8B-A3.8B | 84.8 | 80.3 | 91.7 | 91.7 | 81.1 | 81.1 | 83.6 | 82.1 | 86.2 | 86.3 | 48.8 | 34.2 | 50.8 | 54.6 | 52.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 58000 | 58.8B-A3.8B | 83.8 | 80.7 | 91.6 | 91.6 | 80.6 | 80.7 | 84.1 | 82.4 | 86.7 | 86.7 | 47.8 | 35.0 | 50.1 | 53.4 | 51.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 60000 | 58.8B-A3.8B | 83.8 | 80.0 | 93.0 | 93.1 | 80.5 | 80.4 | 83.6 | 82.7 | 86.7 | 86.8 | 47.0 | 37.2 | 51.0 | 52.8 | 56.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 63500 | 58.8B-A3.8B | 83.1 | 80.0 | 94.5 | 94.4 | 80.4 | 80.5 | 83.9 | 82.2 | 86.9 | 87.0 | 46.8 | 35.0 | 49.9 | 52.6 | 56.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 66000 | 58.8B-A3.8B | 84.4 | 81.8 | 94.0 | 93.9 | 82.1 | 82.4 | 83.6 | 82.6 | 87.7 | 87.6 | 47.4 | 35.2 | 49.8 | 52.6 | 51.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 68000 | 58.8B-A3.8B | 84.0 | 82.3 | 93.9 | 93.9 | 80.9 | 81.0 | 84.5 | 82.6 | 87.1 | 87.2 | 47.0 | 36.0 | 50.3 | 52.0 | 52.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 70000 | 58.8B-A3.8B | 84.0 | 81.2 | 93.6 | 93.6 | 83.4 | 83.3 | 84.3 | 82.4 | 87.7 | 87.7 | 46.2 | 36.2 | 49.8 | 54.0 | 56.5 |
| ULTRA59B_MUONH_KD_QBK3 · iter 72000 | 58.8B-A3.8B | 84.3 | 82.1 | 93.6 | 93.7 | 81.7 | 81.6 | 84.6 | 82.4 | 88.0 | 88.0 | 48.6 | 37.2 | 50.8 | 54.4 | 54.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 74000 | 58.8B-A3.8B | 84.9 | 82.3 | 94.7 | 94.7 | 82.3 | 82.3 | 84.6 | 83.0 | 87.8 | 87.8 | 47.2 | 36.4 | 51.3 | 54.7 | 56.0 |
| ULTRA59B_MUONH_KD_QBK3 · iter 76000 | 58.8B-A3.8B | 84.9 | 81.9 | 94.0 | 94.1 | 83.1 | 83.0 | 84.5 | 82.4 | 87.5 | 87.6 | 46.4 | 37.2 | 51.8 | 54.1 | 56.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 78000 | 58.8B-A3.8B | 85.0 | 82.7 | 94.2 | 94.2 | 83.9 | 83.9 | 84.2 | 82.6 | 88.1 | 88.2 | 47.4 | 37.2 | 51.0 | 54.1 | 54.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 80000 | 58.8B-A3.8B | 85.4 | 82.1 | 94.8 | 94.7 | 84.4 | 84.4 | 84.8 | 83.1 | 88.9 | 89.0 | 48.8 | 38.6 | 50.7 | 54.5 | 51.4 |
| ULTRA59B_MUONH_KD_QBK3 · iter 82000 | 58.8B-A3.8B | 85.3 | 82.3 | 94.5 | 94.5 | 83.9 | 83.8 | 84.2 | 82.9 | 88.2 | 88.2 | 48.4 | 37.8 | 51.0 | 54.1 | 52.1 |
| ULTRA59B_MUONH_KD_QBK3 · iter 84000 | 58.8B-A3.8B | 85.5 | 82.1 | 94.5 | 94.5 | 83.4 | 83.3 | 84.7 | 83.5 | 88.3 | 88.2 | 48.4 | 37.0 | 50.8 | 54.0 | 55.8 |
| ULTRA59B_MUONH_KD_QBK3 · iter 86000 | 58.8B-A3.8B | 85.5 | 82.4 | 94.4 | 94.3 | 82.6 | 82.6 | 84.9 | 83.4 | 88.4 | 88.6 | 48.8 | 36.8 | 50.9 | 54.1 | 56.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 88000 | 58.8B-A3.8B | 85.7 | 83.3 | 94.5 | 94.4 | 82.7 | 82.8 | 85.1 | 83.2 | 88.4 | 88.3 | 49.0 | 38.2 | 50.6 | 54.2 | 55.2 |
| ULTRA59B_MUONH_KD_QBK3 · iter 90000 | 58.8B-A3.8B | 85.7 | 83.8 | 94.7 | 94.6 | 83.5 | 83.3 | 84.7 | 82.9 | 88.6 | 88.6 | 46.2 | 37.4 | 50.3 | 53.4 | 57.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 92000 | 58.8B-A3.8B | 86.0 | 83.1 | 94.7 | 94.6 | 83.4 | 83.5 | 84.5 | 83.2 | 88.1 | 88.2 | 47.2 | 37.0 | 50.5 | 53.9 | 56.3 |
| ULTRA59B_MUONH_KD_QBK3 · iter 94000 | 58.8B-A3.8B | 86.1 | 83.3 | 95.1 | 95.1 | 83.9 | 83.9 | 85.0 | 83.5 | 88.3 | 88.4 | 48.4 | 38.0 | 50.7 | 53.4 | 56.7 |
| ULTRA59B_MUONH_KD_QBK3 · iter 96000 | 58.8B-A3.8B | 86.2 | 83.7 | 94.9 | 94.9 | 84.7 | 84.6 | 85.0 | 83.7 | 88.2 | 88.2 | 48.0 | 38.0 | 51.0 | 54.1 | 56.9 |
| ULTRA59B_MUONH_KD_QBK3 · iter 97330 | 58.8B-A3.8B | 86.3 | 83.6 | 95.2 | 95.2 | 84.8 | 84.8 | 85.0 | 83.3 | 88.7 | 88.7 | 47.8 | 38.0 | 50.6 | 54.0 | 56.7 |

## 页签：59B val loss

**〔窗口：8K〕**

**〔视图：val_loss〕**

训练进度（最新已评测）

100.0 %

第 97,330 步，共 97,330 步

in-loop val（训练日志）

1.0001

第 97,000 步（99.7 %）；最近 5 个读数均值 1.0053（单个读数 σ ≈ 0.006）

overall_tsqw · 8K

1.2467

Δ -0.0321 低于 Qwen3-30B-A3B-Base（1.2788），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0299

val_v2 · 8K

1.0308

Δ -0.0114 低于 Qwen3-30B-A3B-Base（1.0423），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0095

v3small · 8K

2.0223

Δ -0.0997 低于 Qwen3-30B-A3B-Base（2.1220），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0978

**〔视图：bpb〕**

训练进度（最新已评测）

100.0 %

第 97,330 步，共 97,330 步

in-loop val（训练日志）

1.0001

第 97,000 步（99.7 %）；最近 5 个读数均值 1.0053（单个读数 σ ≈ 0.006）

overall_tsqw · 8K · bpb

0.4855

Δ -0.0121 低于 Qwen3-30B-A3B-Base（0.4976），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0113

val_v2 · 8K · bpb

0.4190

Δ -0.0046 低于 Qwen3-30B-A3B-Base（0.4237），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0039

v3small · 8K · bpb

0.7211

Δ -0.0356 低于 Qwen3-30B-A3B-Base（0.7567），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0349

**〔窗口：32K〕**

**〔视图：val_loss〕**

训练进度（最新已评测）

100.0 %

第 97,330 步，共 97,330 步

in-loop val（训练日志）

1.0001

第 97,000 步（99.7 %）；最近 5 个读数均值 1.0053（单个读数 σ ≈ 0.006）

overall_tsqw · 32K

1.2225

Δ -0.0345 低于 Qwen3-30B-A3B-Base（1.2570），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0324

val_v2 · 32K

0.9895

Δ -0.0169 低于 Qwen3-30B-A3B-Base（1.0065），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0151

v3small · 32K

2.0126

Δ -0.1000 低于 Qwen3-30B-A3B-Base（2.1125），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0978

**〔视图：bpb〕**

训练进度（最新已评测）

100.0 %

第 97,330 步，共 97,330 步

in-loop val（训练日志）

1.0001

第 97,000 步（99.7 %）；最近 5 个读数均值 1.0053（单个读数 σ ≈ 0.006）

overall_tsqw · 32K · bpb

0.4759

Δ -0.0131 低于 Qwen3-30B-A3B-Base（0.4890），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0122

val_v2 · 32K · bpb

0.4023

Δ -0.0069 低于 Qwen3-30B-A3B-Base（0.4091），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0061

v3small · 32K · bpb

0.7176

Δ -0.0356 低于 Qwen3-30B-A3B-Base（0.7533），更好

第 97,330 步（100.0 %） · 上一个点（第 96,000 步，98.6 %）Δ -0.0349

### val loss / bpb 随训练步数的变化

### 实验列表

| 显示 | 颜色 | 模型 | 大小 | 可比的指标 |
|---|---|---|---|---|
|   |   | ULTRA59B_MUONH_KD_QBK3 | 58.8B-A3.8B | val_loss、bpb |
|   |   | PROD1_DPSK · q5 | 20.3B-A2.5B | val_loss、bpb |
|   |   | ladder E2X q4（CE） | 24.9B-A1.8B | val_loss、bpb |
|   |   | ladder E2X + KD q3（teacher MiMo-V2.5） | 14.4B-A1.2B | val_loss、bpb |
|   |   | Qwen3-30B-A3B-Base | 30B-A3B | val_loss、bpb |
|   |   | Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | val_loss、bpb |
|   |   | Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | val_loss、bpb |
|   |   | Qwen3.5-397B-A17B | 397B-A17B | bpb |
|   |   | Qwen3.8-27B | 27B | bpb |
|   |   | Qwen3.8-Flash-Next | 125B-A6B | bpb |
|   |   | Qwen3.8-Max | 2.4T-A95B | bpb |
|   |   | Mimi S | 30B-A3B | bpb |
|   |   | DeepSeek-V4-Flash-Base | 284B-A13B | bpb |
|   |   | ERNIE-5.5-Flash-Base | 280B-A14B | bpb |
|   |   | Hy3-preview-Base | 295B-A21B | bpb |
|   |   | MiMo-V2.5-Pro-Base（KD teacher） | 1.02T-A42B | val_loss、bpb |

### 和 Qwen3-30B-A3B-Base 的差距（59B − Base，负数 = 59B 更好）

每格一个验证集合，纵轴各格相同；蓝色虚线 = 0（和 Base 持平）；竖虚线 = 第 58,000 步（59.6 %）换成 phase 2 数据，各集合的 loss 在第 58,000 → 60,000 步（59.6 → 61.6 %）先升一下再继续降。只画第 40,000 步（41.1 %）以后的点：更早的差距大，会把纵轴撑开（早期见上面的曲线）。标题里的数 = 最新一点的差距。

**〔窗口：8K〕**

**〔视图：val_loss〕**

**〔视图：bpb〕**

**〔窗口：32K〕**

**〔视图：val_loss〕**

**〔视图：bpb〕**

### 训练中的 in-loop val（训练日志，每 1,000 步一个读数）

Megatron 训练时每 1,000 步打印的 validation loss（Boxiang 的打包验证集，带上下文，不是上面的 doc-isolated 测法，绝对值不能和上面直接比）。每个读数是验证集的一次随机抽样，单个读数的噪声 σ 约 0.006：灰点 = 单个读数，线 = 同一数据阶段内最近 5 个读数的均值；竖虚线 = 第 58,000 步（59.6 %）换成 phase 2 数据。只画第 40,000 步（41.1 %）以后。

| 横轴 | in-loop val | 最近 5 个均值 |
|---|---|---|
| step 40,000 · 41.1 % | 1.1090 | 1.1154 |
| step 45,000 · 46.2 % | 1.0909 | 1.1012 |
| step 50,000 · 51.4 % | 1.0836 | 1.0908 |
| step 56,000 · 57.5 % | 1.0728 | 1.0810 |
| step 61,000 · 62.7 % | 1.0873 | 1.0801 |
| step 66,000 · 67.8 % | 1.0774 | 1.0854 |
| step 71,000 · 72.9 % | 1.0703 | 1.0729 |
| step 76,000 · 78.1 % | 1.0565 | 1.0597 |
| step 81,000 · 83.2 % | 1.0419 | 1.0488 |
| step 87,000 · 89.4 % | 1.0287 | 1.0335 |
| step 92,000 · 94.5 % | 1.0095 | 1.0193 |
| step 97,000 · 99.7 % | 1.0001 | 1.0053 |

（共 58 个点，均匀取 12 个，含首尾）

### 数据表（最新在上）

**〔窗口：8K〕**

**〔视图：val_loss〕**

| checkpoint | 训练进度 | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B · step 97,330 | 100.0 % | 58.8B-A3.8B | 151,936 | 1.2467 | 1.2181 | 1.3285 | 1.0308 | 1.1885 | 0.7156 | 2.0223 | 1.5534 | 1.4606 | 1.4506 |
| Δ 第 97,330 步 − Qwen3-30B-A3B-Base | 100.0 % |   |   | -0.0321 | -0.0357 | -0.0431 | -0.0114 | -0.0576 | -0.0274 | -0.0997 | -0.0591 | -0.0031 | -0.0018 |
| 59B · step 96,000 | 98.6 % | - | - | 1.2489 | 1.2203 | 1.3306 | 1.0327 | 1.1905 | 0.7179 | 2.0242 | 1.5548 | 1.4632 | 1.4529 |
| 59B · step 90,000 | 92.5 % | - | - | 1.2643 | 1.2356 | 1.3452 | 1.0466 | 1.2046 | 0.7316 | 2.0402 | 1.5657 | 1.4823 | 1.4713 |
| 59B · step 86,000 | 88.4 % | - | - | 1.2761 | 1.2473 | 1.3567 | 1.0570 | 1.2153 | 0.7438 | 2.0528 | 1.5748 | 1.4964 | 1.4842 |
| 59B · step 80,000 | 82.2 % | - | - | 1.2950 | 1.2662 | 1.3751 | 1.0736 | 1.2330 | 0.7607 | 2.0737 | 1.5906 | 1.5193 | 1.5047 |
|   |   |   |   |   |   |   |   |   |   |   |   |   |   |
| 59B · step 76,000 | 78.1 % | - | - | 1.3074 | 1.2785 | 1.3872 | 1.0839 | 1.2442 | 0.7734 | 2.0874 | 1.5997 | 1.5343 | 1.5191 |
| 59B · step 70,000 | 71.9 % | - | - | 1.3258 | 1.2971 | 1.4046 | 1.0992 | 1.2622 | 0.7937 | 2.1053 | 1.6118 | 1.5556 | 1.5386 |
| 59B · step 66,000 | 67.8 % | - | - | 1.3367 | 1.3080 | 1.4152 | 1.1084 | 1.2735 | 0.8078 | 2.1148 | 1.6211 | 1.5657 | 1.5495 |
| 59B · step 60,000 | 61.6 % | - | - | 1.3476 | 1.3195 | 1.4260 | 1.1157 | 1.2851 | 0.8251 | 2.1200 | 1.6325 | 1.5773 | 1.5562 |
| 59B · step 58,000 | 59.6 % | - | - | 1.3333 | 1.3061 | 1.4127 | 1.0978 | 1.2760 | 0.8334 | 2.0912 | 1.6266 | 1.5512 | 1.5284 |
| 59B · step 56,000 | 57.5 % | - | - | 1.3396 | 1.3126 | 1.4187 | 1.1031 | 1.2827 | 0.8389 | 2.0954 | 1.6341 | 1.5582 | 1.5357 |
| 59B · step 50,000 | 51.4 % | - | - | 1.3548 | 1.3275 | 1.4332 | 1.1166 | 1.2960 | 0.8539 | 2.1103 | 1.6456 | 1.5768 | 1.5539 |
| 59B · step 40,000 | 41.1 % | - | - | 1.3808 | 1.3545 | 1.4577 | 1.1377 | 1.3244 | 0.8783 | 2.1364 | 1.6645 | 1.6052 | 1.5800 |
| 59B · step 30,000 | 30.8 % | - | - | 1.4086 | 1.3823 | 1.4850 | 1.1611 | 1.3516 | 0.9079 | 2.1655 | 1.6884 | 1.6355 | 1.6108 |
| 59B · step 24,000 | 24.7 % | - | - | 1.4276 | 1.4021 | 1.5034 | 1.1759 | 1.3724 | 0.9235 | 2.1893 | 1.7027 | 1.6569 | 1.6299 |
| 59B · step 20,000 | 20.5 % | - | - | 1.4450 | 1.4197 | 1.5210 | 1.1880 | 1.3920 | 0.9408 | 2.2120 | 1.7201 | 1.6731 | 1.6479 |
| 59B · step 10,000 | 10.3 % | - | - | 1.4847 | 1.4602 | 1.5584 | 1.2199 | 1.4329 | 0.9787 | 2.2488 | 1.7519 | 1.7179 | 1.6927 |
| PROD1_DPSK · q5 | 参考 | 20.3B-A2.5B | 151,936 | 1.4315 | 1.4067 | 1.5062 | 1.1762 | 1.3810 | 0.9342 | 2.1892 | 1.7021 | 1.6543 | 1.6341 |
| ladder E2X q4（CE） |   | 24.9B-A1.8B | 151,936 | 1.4546 | 1.4308 | 1.5284 | 1.1931 | 1.4082 | 0.9525 | 2.2152 | 1.7239 | 1.6776 | 1.6594 |
| ladder E2X + KD q3（teacher MiMo-V2.5） |   | 14.4B-A1.2B | 151,936 | 1.4751 | 1.4509 | 1.5483 | 1.2137 | 1.4276 | 0.9633 | 2.2405 | 1.7431 | 1.7017 | 1.6864 |
| Qwen3-30B-A3B-Base |   | 30B-A3B | 151,936 | 1.2788 | 1.2537 | 1.3716 | 1.0423 | 1.2460 | 0.7429 | 2.1220 | 1.6125 | 1.4637 | 1.4524 |
| Qwen3-30B-A3B-Instruct-2507 |   | 30B-A3B | 151,936 | 1.3711 | 1.3466 | 1.4720 | 1.1235 | 1.3452 | 0.7996 | 2.2747 | 1.7322 | 1.5568 | 1.5388 |
| Qwen3-30B-A3B-Thinking-2507 |   | 30B-A3B | 151,936 | 1.3672 | 1.3411 | 1.4678 | 1.1216 | 1.3347 | 0.7988 | 2.2724 | 1.7215 | 1.5582 | 1.5402 |
| Qwen3.5-397B-A17B |   | 397B-A17B | 248,320 | 1.1382 | 1.1096 | 1.2354 | 0.9230 | 1.1052 | 0.5979 | 1.9584 | 1.5164 | 1.3114 | 1.2978 |
| Qwen3.8-27B |   | 27B | 248,320 | 1.2678 | 1.2264 | 1.3560 | 1.0928 | 1.1732 | 0.6747 | 2.1556 | 1.5268 | 1.5127 | 1.5114 |
| Qwen3.8-Flash-Next |   | 125B-A6B | 248,320 | 1.2205 | 1.1864 | 1.3134 | 1.0178 | 1.1661 | 0.6108 | 2.1157 | 1.5392 | 1.4311 | 1.4385 |
| Qwen3.8-Max |   | 2.4T-A95B | 248,320 | 1.0936 | 1.0670 | 1.1826 | 0.8930 | 1.0687 | 0.5385 | 1.9082 | 1.4270 | 1.2601 | 1.2696 |
| Mimi S |   | 30B-A3B | 131,072 | 1.2903 | 1.2660 | 1.3613 | 1.0791 | 1.2511 | 0.7734 | 2.0244 | 1.5543 | 1.4855 | 1.4936 |
| DeepSeek-V4-Flash-Base |   | 284B-A13B | 129,280 | 1.1280 | 1.1070 | 1.2113 | 0.9272 | 1.1172 | 0.5386 | 1.9526 | 1.4256 | 1.3066 | 1.2866 |
| ERNIE-5.5-Flash-Base |   | 280B-A14B | 201,216 | 1.1320 | 1.1070 | 1.2275 | 0.9275 | 1.1220 | 0.5615 | 1.9630 | 1.5134 | 1.2773 | 1.2998 |
| Hy3-preview-Base |   | 295B-A21B | 120,832 | 1.1551 | 1.1345 | 1.2364 | 0.9574 | 1.1430 | 0.5672 | 1.9499 | 1.4706 | 1.3301 | 1.3265 |
| MiMo-V2.5-Pro-Base（KD teacher） |   | 1.02T-A42B | 152,576 | 1.0520 | 1.0374 | 1.1438 | 0.8251 | 1.0632 | 0.5086 | 1.8213 | 1.4541 | 1.1903 | 1.1795 |

**〔视图：bpb〕**

| checkpoint | 训练进度 | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B · step 97,330 | 100.0 % | 58.8B-A3.8B | 151,936 | 0.4855 | 0.4786 | 0.4976 | 0.4190 | 0.4615 | 0.2616 | 0.7211 | 0.5214 | 0.6011 | 0.5678 |
| Δ 第 97,330 步 − Qwen3-30B-A3B-Base | 100.0 % |   |   | -0.0121 | -0.0140 | -0.0156 | -0.0046 | -0.0224 | -0.0100 | -0.0356 | -0.0198 | -0.0013 | -0.0007 |
| 59B · step 96,000 | 98.6 % | - | - | 0.4864 | 0.4795 | 0.4984 | 0.4198 | 0.4623 | 0.2624 | 0.7218 | 0.5219 | 0.6021 | 0.5687 |
| 59B · step 90,000 | 92.5 % | - | - | 0.4924 | 0.4855 | 0.5040 | 0.4255 | 0.4678 | 0.2674 | 0.7275 | 0.5256 | 0.6100 | 0.5759 |
| 59B · step 86,000 | 88.4 % | - | - | 0.4970 | 0.4901 | 0.5083 | 0.4297 | 0.4719 | 0.2719 | 0.7320 | 0.5286 | 0.6159 | 0.5810 |
| 59B · step 80,000 | 82.2 % | - | - | 0.5044 | 0.4975 | 0.5153 | 0.4364 | 0.4788 | 0.2781 | 0.7394 | 0.5339 | 0.6252 | 0.5890 |
|   |   |   |   |   |   |   |   |   |   |   |   |   |   |
| 59B · step 76,000 | 78.1 % | - | - | 0.5093 | 0.5023 | 0.5199 | 0.4406 | 0.4831 | 0.2827 | 0.7443 | 0.5370 | 0.6314 | 0.5947 |
| 59B · step 70,000 | 71.9 % | - | - | 0.5164 | 0.5097 | 0.5265 | 0.4468 | 0.4901 | 0.2901 | 0.7507 | 0.5410 | 0.6402 | 0.6023 |
| 59B · step 66,000 | 67.8 % | - | - | 0.5207 | 0.5139 | 0.5305 | 0.4506 | 0.4945 | 0.2953 | 0.7541 | 0.5441 | 0.6443 | 0.6066 |
| 59B · step 60,000 | 61.6 % | - | - | 0.5249 | 0.5185 | 0.5345 | 0.4536 | 0.4990 | 0.3016 | 0.7559 | 0.5480 | 0.6491 | 0.6092 |
| 59B · step 58,000 | 59.6 % | - | - | 0.5192 | 0.5132 | 0.5294 | 0.4463 | 0.4955 | 0.3047 | 0.7457 | 0.5460 | 0.6384 | 0.5983 |
| 59B · step 56,000 | 57.5 % | - | - | 0.5217 | 0.5158 | 0.5317 | 0.4484 | 0.4981 | 0.3067 | 0.7472 | 0.5485 | 0.6413 | 0.6012 |
| 59B · step 50,000 | 51.4 % | - | - | 0.5276 | 0.5216 | 0.5372 | 0.4539 | 0.5032 | 0.3121 | 0.7525 | 0.5524 | 0.6489 | 0.6083 |
| 59B · step 40,000 | 41.1 % | - | - | 0.5377 | 0.5322 | 0.5465 | 0.4625 | 0.5142 | 0.3211 | 0.7618 | 0.5587 | 0.6606 | 0.6185 |
| 59B · step 30,000 | 30.8 % | - | - | 0.5486 | 0.5431 | 0.5568 | 0.4720 | 0.5248 | 0.3319 | 0.7722 | 0.5667 | 0.6731 | 0.6306 |
| 59B · step 24,000 | 24.7 % | - | - | 0.5560 | 0.5509 | 0.5638 | 0.4780 | 0.5329 | 0.3376 | 0.7806 | 0.5715 | 0.6819 | 0.6380 |
| 59B · step 20,000 | 20.5 % | - | - | 0.5627 | 0.5578 | 0.5703 | 0.4829 | 0.5405 | 0.3439 | 0.7888 | 0.5774 | 0.6885 | 0.6451 |
| 59B · step 10,000 | 10.3 % | - | - | 0.5782 | 0.5737 | 0.5845 | 0.4959 | 0.5564 | 0.3577 | 0.8019 | 0.5881 | 0.7070 | 0.6626 |
| PROD1_DPSK · q5 | 参考 | 20.3B-A2.5B | 151,936 | 0.5575 | 0.5527 | 0.5648 | 0.4782 | 0.5363 | 0.3415 | 0.7806 | 0.5713 | 0.6808 | 0.6397 |
| ladder E2X q4（CE） |   | 24.9B-A1.8B | 151,936 | 0.5665 | 0.5622 | 0.5732 | 0.4850 | 0.5468 | 0.3482 | 0.7899 | 0.5787 | 0.6904 | 0.6496 |
| ladder E2X + KD q3（teacher MiMo-V2.5） |   | 14.4B-A1.2B | 151,936 | 0.5745 | 0.5701 | 0.5807 | 0.4934 | 0.5543 | 0.3521 | 0.7989 | 0.5851 | 0.7003 | 0.6602 |
| Qwen3-30B-A3B-Base |   | 30B-A3B | 151,936 | 0.4976 | 0.4926 | 0.5132 | 0.4237 | 0.4838 | 0.2716 | 0.7567 | 0.5413 | 0.6024 | 0.5685 |
| Qwen3-30B-A3B-Instruct-2507 |   | 30B-A3B | 151,936 | 0.5335 | 0.5291 | 0.5508 | 0.4567 | 0.5224 | 0.2923 | 0.8111 | 0.5814 | 0.6407 | 0.6024 |
| Qwen3-30B-A3B-Thinking-2507 |   | 30B-A3B | 151,936 | 0.5320 | 0.5270 | 0.5493 | 0.4559 | 0.5183 | 0.2920 | 0.8103 | 0.5778 | 0.6413 | 0.6029 |
| Qwen3.5-397B-A17B |   | 397B-A17B | 248,320 | 0.4507 | 0.4435 | 0.4727 | 0.3834 | 0.4328 | 0.2353 | 0.7072 | 0.5313 | 0.5460 | 0.5125 |
| Qwen3.8-27B |   | 27B | 248,320 | 0.5030 | 0.4902 | 0.5203 | 0.4539 | 0.4594 | 0.2655 | 0.7784 | 0.5349 | 0.6298 | 0.5969 |
| Qwen3.8-Flash-Next |   | 125B-A6B | 248,320 | 0.4837 | 0.4742 | 0.5031 | 0.4227 | 0.4566 | 0.2404 | 0.7640 | 0.5393 | 0.5959 | 0.5681 |
| Qwen3.8-Max |   | 2.4T-A95B | 248,320 | 0.4331 | 0.4264 | 0.4525 | 0.3709 | 0.4185 | 0.2120 | 0.6890 | 0.5000 | 0.5247 | 0.5014 |
| Mimi S |   | 30B-A3B | 131,072 | 0.5086 | 0.5021 | 0.5210 | 0.4341 | 0.4857 | 0.3006 | 0.7386 | 0.5453 | 0.6217 | 0.5854 |
| DeepSeek-V4-Flash-Base |   | 284B-A13B | 129,280 | 0.4227 | 0.4196 | 0.4421 | 0.3552 | 0.4174 | 0.2067 | 0.6680 | 0.4949 | 0.5102 | 0.4708 |
| ERNIE-5.5-Flash-Base |   | 280B-A14B | 201,216 | 0.4094 | 0.4044 | 0.4317 | 0.3431 | 0.4049 | 0.2021 | 0.6607 | 0.4964 | 0.4831 | 0.4637 |
| Hy3-preview-Base |   | 295B-A21B | 120,832 | 0.4311 | 0.4279 | 0.4483 | 0.3630 | 0.4249 | 0.2126 | 0.6691 | 0.4980 | 0.5222 | 0.4853 |
| MiMo-V2.5-Pro-Base（KD teacher） |   | 1.02T-A42B | 152,576 | 0.4090 | 0.4076 | 0.4269 | 0.3354 | 0.4128 | 0.1859 | 0.6494 | 0.4881 | 0.4899 | 0.4617 |

**〔窗口：32K〕**

**〔视图：val_loss〕**

| checkpoint | 训练进度 | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B · step 97,330 | 100.0 % | 58.8B-A3.8B | 151,936 | 1.2225 | 1.1946 | 1.3115 | 0.9895 | 1.1664 | 0.7156 | 2.0126 | 1.5518 | 1.4331 | 1.3966 |
| Δ 第 97,330 步 − Qwen3-30B-A3B-Base | 100.0 % |   |   | -0.0345 | -0.0373 | -0.0446 | -0.0169 | -0.0580 | -0.0274 | -0.1000 | -0.0592 | -0.0061 | -0.0117 |
| 59B · step 96,000 | 98.6 % | - | - | 1.2246 | 1.1968 | 1.3136 | 0.9914 | 1.1684 | 0.7179 | 2.0148 | 1.5533 | 1.4357 | 1.3989 |
| 59B · step 90,000 | 92.5 % | - | - | 1.2398 | 1.2119 | 1.3279 | 1.0047 | 1.1824 | 0.7316 | 2.0305 | 1.5641 | 1.4544 | 1.4165 |
| 59B · step 86,000 | 88.4 % | - | - | 1.2514 | 1.2233 | 1.3394 | 1.0147 | 1.1928 | 0.7438 | 2.0436 | 1.5732 | 1.4682 | 1.4291 |
| 59B · step 80,000 | 82.2 % | - | - | 1.2698 | 1.2418 | 1.3576 | 1.0307 | 1.2102 | 0.7607 | 2.0646 | 1.5889 | 1.4904 | 1.4490 |
|   |   |   |   |   |   |   |   |   |   |   |   |   |   |
| 59B · step 76,000 | 78.1 % | - | - | 1.2821 | 1.2539 | 1.3695 | 1.0405 | 1.2214 | 0.7734 | 2.0781 | 1.5981 | 1.5052 | 1.4629 |
| 59B · step 70,000 | 71.9 % | - | - | 1.3001 | 1.2722 | 1.3868 | 1.0549 | 1.2391 | 0.7937 | 2.0969 | 1.6101 | 1.5258 | 1.4816 |
| 59B · step 66,000 | 67.8 % | - | - | 1.3107 | 1.2829 | 1.3970 | 1.0641 | 1.2502 | 0.8078 | 2.1050 | 1.6194 | 1.5357 | 1.4921 |
| 59B · step 60,000 | 61.6 % | - | - | 1.3215 | 1.2942 | 1.4078 | 1.0706 | 1.2617 | 0.8251 | 2.1114 | 1.6309 | 1.5471 | 1.4986 |
| 59B · step 58,000 | 59.6 % | - | - | 1.3075 | 1.2811 | 1.3949 | 1.0536 | 1.2525 | 0.8334 | 2.0830 | 1.6250 | 1.5218 | 1.4712 |
| 59B · step 56,000 | 57.5 % | - | - | 1.3136 | 1.2874 | 1.4007 | 1.0584 | 1.2590 | 0.8389 | 2.0867 | 1.6324 | 1.5286 | 1.4781 |
| 59B · step 50,000 | 51.4 % | - | - | 1.3285 | 1.3021 | 1.4150 | 1.0712 | 1.2723 | 0.8539 | 2.1020 | 1.6439 | 1.5468 | 1.4955 |
| 59B · step 40,000 | 41.1 % | - | - | 1.3540 | 1.3285 | 1.4391 | 1.0916 | 1.3002 | 0.8783 | 2.1274 | 1.6628 | 1.5742 | 1.5206 |
| 59B · step 30,000 | 30.8 % | - | - | 1.3815 | 1.3561 | 1.4661 | 1.1145 | 1.3274 | 0.9079 | 2.1565 | 1.6866 | 1.6039 | 1.5509 |
| 59B · step 24,000 | 24.7 % | - | - | 1.4002 | 1.3754 | 1.4843 | 1.1285 | 1.3477 | 0.9235 | 2.1802 | 1.7009 | 1.6249 | 1.5697 |
| 59B · step 20,000 | 20.5 % | - | - | 1.4171 | 1.3927 | 1.5016 | 1.1397 | 1.3672 | 0.9408 | 2.2030 | 1.7183 | 1.6407 | 1.5869 |
| 59B · step 10,000 | 10.3 % | - | - | 1.4566 | 1.4330 | 1.5388 | 1.1718 | 1.4080 | 0.9787 | 2.2393 | 1.7502 | 1.6848 | 1.6311 |
| PROD1_DPSK · q5 | 参考 | 20.3B-A2.5B | 151,936 | 1.4040 | 1.3801 | 1.4871 | 1.1291 | 1.3566 | 0.9342 | 2.1800 | 1.7005 | 1.6223 | 1.5727 |
| ladder E2X q4（CE） |   | 24.9B-A1.8B | 151,936 | 1.4272 | 1.4043 | 1.5094 | 1.1463 | 1.3840 | 0.9525 | 2.2059 | 1.7223 | 1.6454 | 1.5983 |
| ladder E2X + KD q3（teacher MiMo-V2.5） |   | 14.4B-A1.2B | 151,936 | 1.4474 | 1.4242 | 1.5290 | 1.1660 | 1.4034 | 0.9633 | 2.2312 | 1.7414 | 1.6688 | 1.6254 |
| Qwen3-30B-A3B-Base |   | 30B-A3B | 151,936 | 1.2570 | 1.2320 | 1.3561 | 1.0065 | 1.2244 | 0.7429 | 2.1125 | 1.6110 | 1.4392 | 1.4083 |
| Qwen3-30B-A3B-Instruct-2507 |   | 30B-A3B | 151,936 | 1.3467 | 1.3225 | 1.4547 | 1.0829 | 1.3217 | 0.7996 | 2.2643 | 1.7306 | 1.5293 | 1.4880 |
| Qwen3-30B-A3B-Thinking-2507 |   | 30B-A3B | 151,936 | 1.3429 | 1.3171 | 1.4507 | 1.0813 | 1.3111 | 0.7988 | 2.2623 | 1.7199 | 1.5309 | 1.4895 |
| Qwen3.5-397B-A17B |   | 397B-A17B | 248,320 | 1.1175 | 1.0895 | 1.2203 | 0.8892 | 1.0853 | 0.5979 | 1.9486 | 1.5122 | 1.2887 | 1.2537 |
| Qwen3.8-27B |   | 27B | 248,320 | 1.2421 | 1.2023 | 1.3374 | 1.0489 | 1.1515 | 0.6747 | 2.1441 | 1.5223 | 1.4830 | 1.4514 |
| Qwen3.8-Flash-Next |   | 125B-A6B | 248,320 | 1.1967 | 1.1651 | 1.2964 | 0.9736 | 1.1498 | 0.6107 | 2.1089 | 1.5336 | 1.4016 | 1.3792 |
| Qwen3.8-Max |   | 2.4T-A95B | 248,320 | 1.0720 | 1.0456 | 1.1668 | 0.8577 | 1.0468 | 0.5385 | 1.8981 | 1.4228 | 1.2370 | 1.2253 |
| Mimi S |   | 30B-A3B | 131,072 | 1.2674 | 1.2442 | 1.3449 | 1.0393 | 1.2308 | 0.7734 | 2.0158 | 1.5500 | 1.4599 | 1.4428 |
| DeepSeek-V4-Flash-Base |   | 284B-A13B | 129,280 | 1.1065 | 1.0868 | 1.1956 | 0.8897 | 1.0988 | 0.5386 | 1.9439 | 1.4211 | 1.2819 | 1.2392 |
| ERNIE-5.5-Flash-Base |   | 280B-A14B | 201,216 | 1.1121 | 1.0884 | 1.2132 | 0.8915 | 1.1058 | 0.5615 | 1.9539 | 1.5128 | 1.2540 | 1.2552 |
| Hy3-preview-Base |   | 295B-A21B | 120,832 | 1.1350 | 1.1154 | 1.2217 | 0.9211 | 1.1258 | 0.5672 | 1.9417 | 1.4677 | 1.3070 | 1.2847 |
| MiMo-V2.5-Pro-Base（KD teacher） |   | 1.02T-A42B | 152,576 | 1.0317 | 1.0174 | 1.1293 | 0.7911 | 1.0433 | 0.5085 | 1.8116 | 1.4526 | 1.1686 | 1.1365 |

**〔视图：bpb〕**

| checkpoint | 训练进度 | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B · step 97,330 | 100.0 % | 58.8B-A3.8B | 151,936 | 0.4759 | 0.4694 | 0.4908 | 0.4023 | 0.4529 | 0.2616 | 0.7176 | 0.5209 | 0.5898 | 0.5467 |
| Δ 第 97,330 步 − Qwen3-30B-A3B-Base | 100.0 % |   |   | -0.0131 | -0.0147 | -0.0162 | -0.0069 | -0.0225 | -0.0100 | -0.0356 | -0.0199 | -0.0025 | -0.0046 |
| 59B · step 96,000 | 98.6 % | - | - | 0.4767 | 0.4702 | 0.4916 | 0.4030 | 0.4537 | 0.2624 | 0.7184 | 0.5214 | 0.5908 | 0.5476 |
| 59B · step 90,000 | 92.5 % | - | - | 0.4826 | 0.4762 | 0.4971 | 0.4084 | 0.4591 | 0.2674 | 0.7240 | 0.5250 | 0.5985 | 0.5545 |
| 59B · step 86,000 | 88.4 % | - | - | 0.4872 | 0.4807 | 0.5014 | 0.4125 | 0.4632 | 0.2719 | 0.7287 | 0.5281 | 0.6042 | 0.5594 |
| 59B · step 80,000 | 82.2 % | - | - | 0.4944 | 0.4879 | 0.5083 | 0.4190 | 0.4699 | 0.2781 | 0.7362 | 0.5334 | 0.6134 | 0.5672 |
|   |   |   |   |   |   |   |   |   |   |   |   |   |   |
| 59B · step 76,000 | 78.1 % | - | - | 0.4991 | 0.4927 | 0.5128 | 0.4230 | 0.4743 | 0.2827 | 0.7410 | 0.5364 | 0.6195 | 0.5726 |
| 59B · step 70,000 | 71.9 % | - | - | 0.5062 | 0.4999 | 0.5194 | 0.4288 | 0.4812 | 0.2901 | 0.7477 | 0.5405 | 0.6279 | 0.5800 |
| 59B · step 66,000 | 67.8 % | - | - | 0.5103 | 0.5041 | 0.5232 | 0.4326 | 0.4854 | 0.2953 | 0.7506 | 0.5436 | 0.6320 | 0.5841 |
| 59B · step 60,000 | 61.6 % | - | - | 0.5145 | 0.5085 | 0.5273 | 0.4352 | 0.4899 | 0.3016 | 0.7529 | 0.5474 | 0.6367 | 0.5866 |
| 59B · step 58,000 | 59.6 % | - | - | 0.5089 | 0.5034 | 0.5223 | 0.4283 | 0.4864 | 0.3047 | 0.7428 | 0.5454 | 0.6263 | 0.5759 |
| 59B · step 56,000 | 57.5 % | - | - | 0.5113 | 0.5058 | 0.5245 | 0.4302 | 0.4889 | 0.3067 | 0.7441 | 0.5480 | 0.6291 | 0.5786 |
| 59B · step 50,000 | 51.4 % | - | - | 0.5171 | 0.5116 | 0.5299 | 0.4354 | 0.4940 | 0.3121 | 0.7495 | 0.5518 | 0.6366 | 0.5854 |
| 59B · step 40,000 | 41.1 % | - | - | 0.5270 | 0.5220 | 0.5390 | 0.4438 | 0.5049 | 0.3211 | 0.7586 | 0.5582 | 0.6478 | 0.5953 |
| 59B · step 30,000 | 30.8 % | - | - | 0.5378 | 0.5328 | 0.5493 | 0.4531 | 0.5154 | 0.3319 | 0.7690 | 0.5662 | 0.6601 | 0.6071 |
| 59B · step 24,000 | 24.7 % | - | - | 0.5450 | 0.5404 | 0.5561 | 0.4587 | 0.5233 | 0.3376 | 0.7774 | 0.5709 | 0.6687 | 0.6145 |
| 59B · step 20,000 | 20.5 % | - | - | 0.5516 | 0.5472 | 0.5626 | 0.4633 | 0.5309 | 0.3439 | 0.7855 | 0.5768 | 0.6752 | 0.6212 |
| 59B · step 10,000 | 10.3 % | - | - | 0.5670 | 0.5630 | 0.5767 | 0.4763 | 0.5467 | 0.3577 | 0.7985 | 0.5875 | 0.6934 | 0.6385 |
| PROD1_DPSK · q5 | 参考 | 20.3B-A2.5B | 151,936 | 0.5465 | 0.5423 | 0.5572 | 0.4590 | 0.5268 | 0.3415 | 0.7773 | 0.5708 | 0.6676 | 0.6156 |
| ladder E2X q4（CE） |   | 24.9B-A1.8B | 151,936 | 0.5555 | 0.5518 | 0.5656 | 0.4660 | 0.5374 | 0.3482 | 0.7866 | 0.5781 | 0.6772 | 0.6257 |
| ladder E2X + KD q3（teacher MiMo-V2.5） |   | 14.4B-A1.2B | 151,936 | 0.5634 | 0.5596 | 0.5730 | 0.4740 | 0.5449 | 0.3521 | 0.7956 | 0.5845 | 0.6868 | 0.6363 |
| Qwen3-30B-A3B-Base |   | 30B-A3B | 151,936 | 0.4890 | 0.4841 | 0.5071 | 0.4091 | 0.4754 | 0.2716 | 0.7533 | 0.5407 | 0.5923 | 0.5513 |
| Qwen3-30B-A3B-Instruct-2507 |   | 30B-A3B | 151,936 | 0.5238 | 0.5196 | 0.5439 | 0.4402 | 0.5132 | 0.2923 | 0.8074 | 0.5809 | 0.6294 | 0.5825 |
| Qwen3-30B-A3B-Thinking-2507 |   | 30B-A3B | 151,936 | 0.5223 | 0.5175 | 0.5424 | 0.4396 | 0.5091 | 0.2920 | 0.8067 | 0.5773 | 0.6300 | 0.5831 |
| Qwen3.5-397B-A17B |   | 397B-A17B | 248,320 | 0.4424 | 0.4354 | 0.4666 | 0.3693 | 0.4250 | 0.2353 | 0.7036 | 0.5298 | 0.5365 | 0.4951 |
| Qwen3.8-27B |   | 27B | 248,320 | 0.4926 | 0.4805 | 0.5129 | 0.4357 | 0.4510 | 0.2655 | 0.7742 | 0.5334 | 0.6175 | 0.5732 |
| Qwen3.8-Flash-Next |   | 125B-A6B | 248,320 | 0.4741 | 0.4656 | 0.4962 | 0.4044 | 0.4503 | 0.2404 | 0.7615 | 0.5373 | 0.5836 | 0.5447 |
| Qwen3.8-Max |   | 2.4T-A95B | 248,320 | 0.4244 | 0.4179 | 0.4462 | 0.3562 | 0.4100 | 0.2120 | 0.6854 | 0.4985 | 0.5150 | 0.4839 |
| Mimi S |   | 30B-A3B | 131,072 | 0.4994 | 0.4935 | 0.5145 | 0.4181 | 0.4779 | 0.3006 | 0.7355 | 0.5438 | 0.6109 | 0.5654 |
| DeepSeek-V4-Flash-Base |   | 284B-A13B | 129,280 | 0.4146 | 0.4119 | 0.4362 | 0.3408 | 0.4105 | 0.2067 | 0.6650 | 0.4934 | 0.5006 | 0.4534 |
| ERNIE-5.5-Flash-Base |   | 280B-A14B | 201,216 | 0.4021 | 0.3976 | 0.4265 | 0.3298 | 0.3990 | 0.2021 | 0.6576 | 0.4962 | 0.4742 | 0.4478 |
| Hy3-preview-Base |   | 295B-A21B | 120,832 | 0.4235 | 0.4207 | 0.4428 | 0.3492 | 0.4184 | 0.2126 | 0.6663 | 0.4970 | 0.5132 | 0.4700 |
| MiMo-V2.5-Pro-Base（KD teacher） |   | 1.02T-A42B | 152,576 | 0.4010 | 0.3998 | 0.4212 | 0.3216 | 0.4051 | 0.1859 | 0.6460 | 0.4876 | 0.4809 | 0.4449 |

说明：测法、窗口、各窗口已测的步数

- ULTRA59B_MUONH_KD_QBK3（58.8B-A3.8B）各 checkpoint 的 val loss：每篇验证文档单独打分（doc-isolated）。8K 窗口和所有旧结果可比，32K = 这个 run 的训练长度。页顶的按钮切换窗口和 val_loss / bpb，整页一起切换。
- 生产 run ULTRA59B_MUONH_KD_QBK3（58.8B-A3.8B；48 层，hidden 2048，512 个 expert 选 16；KD teacher MiMo-V2.5-Pro-Base，α 0.75；训练长度 32K，共 97,330 步）各 checkpoint 的 doc-isolated val loss。
- 测法和 doc-isolated 页相同：每篇验证文档单独成一个样本，不带别的文档的上下文，打分代码是同一份。窗口分两种：8K 和所有旧结果可比；32K 和这个 run 的训练长度一致。
- 结果来自我们自己的评测：全量 = 115 个子集、7 个集合，8K 和 32K 出自同一次模型加载，分三个部分并行跑，先跑完的集合先显示，还没跑完的显示 “-”。另有我们单独补测的 val_v2 和 v3small（只在 8K，和全量里的同一集合是同一个量），表里标“仅 val_v2 / v3small”，其余列为 “-”。Boxiang 流程的同类结果不显示。
- 第 58,000 步（59.6 %）起训练数据换成 phase 2 的混合（job 67288），所以各集合的 loss 在第 58,000 → 60,000 步（59.6 → 61.6 %）先升（overall_tsqw 约 +0.014）再继续降，不是训练出了问题。
- 8K 窗口：全量 = 第 10,000 步（10.3 %）、第 20,000 步（20.5 %）、第 24,000 步（24.7 %）、第 30,000 步（30.8 %）、第 40,000 步（41.1 %）、第 50,000 步（51.4 %）、第 56,000 步（57.5 %）、第 58,000 步（59.6 %）、第 60,000 步（61.6 %）、第 66,000 步（67.8 %）、第 70,000 步（71.9 %）、第 76,000 步（78.1 %）、第 80,000 步（82.2 %）、第 86,000 步（88.4 %）、第 90,000 步（92.5 %）、第 96,000 步（98.6 %）、第 97,330 步（100.0 %）；只补测 val_v2 / v3small = 第 18,000 步（18.5 %）、第 63,500 步（65.2 %）、第 72,000 步（74.0 %）、第 74,000 步（76.0 %）、第 82,000 步（84.2 %）、第 84,000 步（86.3 %）、第 92,000 步（94.5 %）、第 94,000 步（96.6 %）。
- 32K 窗口：全量 = 第 10,000 步（10.3 %）、第 20,000 步（20.5 %）、第 24,000 步（24.7 %）、第 30,000 步（30.8 %）、第 40,000 步（41.1 %）、第 50,000 步（51.4 %）、第 56,000 步（57.5 %）、第 58,000 步（59.6 %）、第 60,000 步（61.6 %）、第 66,000 步（67.8 %）、第 70,000 步（71.9 %）、第 76,000 步（78.1 %）、第 80,000 步（82.2 %）、第 86,000 步（88.4 %）、第 90,000 步（92.5 %）、第 96,000 步（98.6 %）、第 97,330 步（100.0 %）。
- 有些外部模型用自己的 tokenizer（实验列表里“可比的指标”一列只写 bpb 的那些）：同一段文本切出的 token 数和 Qwen3 的不同，每 token 的 val loss 不能和 prod 直接比。所以它们的虚线只在 bpb 下画；表格里它们的 val loss 是按各自 token 计的数值，和外部参考页相同。

## 页签：外部参考

### Pretrain doc-isolated 测试

**〔窗口：window = 8K〕**

**〔视图：bpb〕**

|   | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 152,576 | 0.4090 | 0.4076 | 0.4269 | 0.3354 | 0.4128 | 0.1859 | 0.6494 | 0.4881 | 0.4899 | 0.4617 |
| MiMo-V2.6-Pro-RL | 1.02T-A42B | 152,576 | 0.4289 | 0.4254 | 0.4468 | 0.3587 | 0.4238 | 0.2033 | 0.6724 | 0.5037 | 0.5191 | 0.4882 |
| Qwen3-30B-A3B-Base | 30B-A3B | 151,936 | 0.4976 | 0.4926 | 0.5132 | 0.4237 | 0.4838 | 0.2716 | 0.7567 | 0.5413 | 0.6024 | 0.5685 |
| Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | 151,936 | 0.5335 | 0.5291 | 0.5508 | 0.4567 | 0.5224 | 0.2923 | 0.8111 | 0.5814 | 0.6407 | 0.6024 |
| Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | 151,936 | 0.5320 | 0.5270 | 0.5493 | 0.4559 | 0.5183 | 0.2920 | 0.8103 | 0.5778 | 0.6413 | 0.6029 |
| Qwen3-VL-30B-A3B-Instruct | 30B-A3B | 151,936 | 0.5242 | 0.5200 | 0.5406 | 0.4479 | 0.5138 | 0.2853 | 0.7947 | 0.5719 | 0.6299 | 0.5939 |
| Qwen3-VL-30B-A3B-Thinking | 30B-A3B | 151,936 | 0.5180 | 0.5125 | 0.5346 | 0.4447 | 0.5025 | 0.2825 | 0.7890 | 0.5624 | 0.6265 | 0.5909 |
| Qwen3-235B-A22B (2504) | 235B-A22B | 151,936 | 0.4940 | 0.4900 | 0.5135 | 0.4114 | 0.4860 | 0.2677 | 0.7652 | 0.5577 | 0.5928 | 0.5543 |
| Qwen3-235B-A22B-Instruct-2507 | 235B-A22B | 151,936 | 0.4692 | 0.4661 | 0.4898 | 0.3853 | 0.4660 | 0.2498 | 0.7396 | 0.5385 | 0.5597 | 0.5227 |
| Qwen3-235B-A22B-Thinking-2507 | 235B-A22B | 151,936 | 0.4649 | 0.4612 | 0.4843 | 0.3849 | 0.4584 | 0.2481 | 0.7297 | 0.5269 | 0.5580 | 0.5218 |
| Qwen3-VL-235B-A22B-Instruct | 235B-A22B | 151,936 | 0.4807 | 0.4781 | 0.4999 | 0.3981 | 0.4785 | 0.2598 | 0.7456 | 0.5459 | 0.5716 | 0.5361 |
| Qwen3-VL-235B-A22B-Thinking | 235B-A22B | 151,936 | 0.4744 | 0.4707 | 0.4930 | 0.3951 | 0.4678 | 0.2554 | 0.7364 | 0.5348 | 0.5685 | 0.5332 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 129,280 | 0.4227 | 0.4196 | 0.4421 | 0.3552 | 0.4174 | 0.2067 | 0.6680 | 0.4949 | 0.5102 | 0.4708 |
| Kimi-K3 | 2.8T-A104B | 163,840 | 0.3690 | 0.3706 | 0.3915 | 0.3008 | 0.3872 | 0.1549 | 0.6074 | 0.4730 | 0.4258 | 0.3936 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 201,216 | 0.4094 | 0.4044 | 0.4317 | 0.3431 | 0.4049 | 0.2021 | 0.6607 | 0.4964 | 0.4831 | 0.4637 |
| Hy3-preview-Base | 295B-A21B | 120,832 | 0.4311 | 0.4279 | 0.4483 | 0.3630 | 0.4249 | 0.2126 | 0.6691 | 0.4980 | 0.5222 | 0.4853 |
| Kimi-K3.1-Pro (MXFP4) | 2.8T-A104B | 163,840 | 0.3677 | 0.3696 | 0.3907 | 0.2992 | 0.3867 | 0.1526 | 0.6084 | 0.4733 | 0.4239 | 0.3904 |
| Nemotron-3-Ultra-Base | 550B-A55B | 131,072 | 0.4319 | 0.4264 | 0.4477 | 0.3593 | 0.4171 | 0.2383 | 0.6566 | 0.4896 | 0.5255 | 0.4954 |
| Nemotron-3.5-Super-VL-Base | 120B-A12B | 131,072 | 0.4602 | 0.4537 | 0.4747 | 0.3889 | 0.4396 | 0.2581 | 0.6893 | 0.5077 | 0.5645 | 0.5312 |
| Mimi S | 30B-A3B | 131,072 | 0.5086 | 0.5021 | 0.5210 | 0.4341 | 0.4857 | 0.3006 | 0.7386 | 0.5453 | 0.6217 | 0.5854 |
| Qwen3.5-397B-A17B | 397B-A17B | 248,320 | 0.4507 | 0.4435 | 0.4727 | 0.3834 | 0.4328 | 0.2353 | 0.7072 | 0.5313 | 0.5460 | 0.5125 |
| Qwen3.8-Flash-Next (FP8) | 125B-A6B | 248,320 | 0.4837 | 0.4742 | 0.5031 | 0.4227 | 0.4566 | 0.2404 | 0.7640 | 0.5393 | 0.5959 | 0.5681 |
| Qwen3.8-27B | 27B | 248,320 | 0.5030 | 0.4902 | 0.5203 | 0.4539 | 0.4594 | 0.2655 | 0.7784 | 0.5349 | 0.6298 | 0.5969 |
| Qwen3.8-Max (FP8) | 2.4T-A95B | 248,320 | 0.4331 | 0.4264 | 0.4525 | 0.3709 | 0.4185 | 0.2120 | 0.6890 | 0.5000 | 0.5247 | 0.5014 |
| Mistral-Large-4 (FP8) | 1T-A52B | 204,800 | 0.4904 | 0.4787 | 0.5172 | 0.4223 | 0.4614 | 0.2386 | 0.8363 | 0.5433 | 0.6010 | 0.5750 |
| Flint（可能不对） | 40B-A2.5B | 150,144 | 0.7811 | 0.7807 | 0.7826 | 0.6872 | 0.7812 | 0.4637 | 1.0556 | 0.7894 | 0.9188 | 0.9009 |
| Ripple-65B-Base-Preview | 65B | 100,352 | 0.4623 | 0.4578 | 0.4761 | 0.3889 | 0.4510 | 0.2626 | 0.6891 | 0.5093 | 0.5558 | 0.5291 |
| 我们最好的: ULTRA59B_MUONH_KD_QBK3 · it97330 | · | · | 0.4855 | 0.4786 | 0.4976 | 0.4190 | 0.4615 | 0.2616 | 0.7211 | 0.5214 | 0.6011 | 0.5678 |

**〔视图：val_loss〕**

|   | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 152,576 | 1.0520 | 1.0374 | 1.1438 | 0.8251 | 1.0632 | 0.5086 | 1.8213 | 1.4541 | 1.1903 | 1.1795 |
| MiMo-V2.6-Pro-RL | 1.02T-A42B | 152,576 | 1.1026 | 1.0827 | 1.1962 | 0.8824 | 1.0913 | 0.5562 | 1.8856 | 1.5005 | 1.2613 | 1.2472 |
| Qwen3-30B-A3B-Base | 30B-A3B | 151,936 | 1.2788 | 1.2537 | 1.3716 | 1.0423 | 1.2460 | 0.7429 | 2.1220 | 1.6125 | 1.4637 | 1.4524 |
| Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | 151,936 | 1.3711 | 1.3466 | 1.4720 | 1.1235 | 1.3452 | 0.7996 | 2.2747 | 1.7322 | 1.5568 | 1.5388 |
| Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | 151,936 | 1.3672 | 1.3411 | 1.4678 | 1.1216 | 1.3347 | 0.7988 | 2.2724 | 1.7215 | 1.5582 | 1.5402 |
| Qwen3-VL-30B-A3B-Instruct | 30B-A3B | 151,936 | 1.3471 | 1.3234 | 1.4447 | 1.1019 | 1.3232 | 0.7806 | 2.2286 | 1.7036 | 1.5306 | 1.5172 |
| Qwen3-VL-30B-A3B-Thinking | 30B-A3B | 151,936 | 1.3311 | 1.3043 | 1.4286 | 1.0939 | 1.2942 | 0.7727 | 2.2127 | 1.6756 | 1.5222 | 1.5095 |
| Qwen3-235B-A22B (2504) | 235B-A22B | 151,936 | 1.2702 | 1.2470 | 1.3740 | 1.0119 | 1.2517 | 0.7325 | 2.1460 | 1.6614 | 1.4405 | 1.4161 |
| Qwen3-235B-A22B-Instruct-2507 | 235B-A22B | 151,936 | 1.2069 | 1.1861 | 1.3116 | 0.9477 | 1.2002 | 0.6834 | 2.0741 | 1.6042 | 1.3600 | 1.3353 |
| Qwen3-235B-A22B-Thinking-2507 | 235B-A22B | 151,936 | 1.1957 | 1.1737 | 1.2963 | 0.9468 | 1.1805 | 0.6788 | 2.0464 | 1.5698 | 1.3558 | 1.3331 |
| Qwen3-VL-235B-A22B-Instruct | 235B-A22B | 151,936 | 1.2365 | 1.2167 | 1.3381 | 0.9793 | 1.2324 | 0.7108 | 2.0909 | 1.6262 | 1.3890 | 1.3696 |
| Qwen3-VL-235B-A22B-Thinking | 235B-A22B | 151,936 | 1.2199 | 1.1980 | 1.3192 | 0.9720 | 1.2047 | 0.6988 | 2.0652 | 1.5934 | 1.3813 | 1.3620 |
| DeepSeek-V4-Flash-Base † | 284B-A13B | 129,280 | 1.1280 | 1.1070 | 1.2113 | 0.9272 | 1.1172 | 0.5386 | 1.9526 | 1.4256 | 1.3066 | 1.2866 |
| Kimi-K3 † | 2.8T-A104B | 163,840 | 0.9942 | 0.9839 | 1.0960 | 0.7897 | 1.0317 | 0.4286 | 1.7893 | 1.4398 | 1.0967 | 1.0690 |
| ERNIE-5.5-Flash-Base (FP8) † | 280B-A14B | 201,216 | 1.1320 | 1.1070 | 1.2275 | 0.9275 | 1.1220 | 0.5615 | 1.9630 | 1.5134 | 1.2773 | 1.2998 |
| Hy3-preview-Base † | 295B-A21B | 120,832 | 1.1551 | 1.1345 | 1.2364 | 0.9574 | 1.1430 | 0.5672 | 1.9499 | 1.4706 | 1.3301 | 1.3265 |
| Kimi-K3.1-Pro (MXFP4) † | 2.8T-A104B | 163,840 | 0.9908 | 0.9811 | 1.0939 | 0.7856 | 1.0306 | 0.4221 | 1.7925 | 1.4406 | 1.0920 | 1.0602 |
| Nemotron-3-Ultra-Base † | 550B-A55B | 131,072 | 1.0966 | 1.0751 | 1.1719 | 0.8932 | 1.0743 | 0.6131 | 1.7996 | 1.3954 | 1.2558 | 1.2642 |
| Nemotron-3.5-Super-VL-Base † | 120B-A12B | 131,072 | 1.1679 | 1.1440 | 1.2414 | 0.9667 | 1.1323 | 0.6641 | 1.8893 | 1.4471 | 1.3489 | 1.3554 |
| Mimi S † | 30B-A3B | 131,072 | 1.2903 | 1.2660 | 1.3613 | 1.0791 | 1.2511 | 0.7734 | 2.0244 | 1.5543 | 1.4855 | 1.4936 |
| Qwen3.5-397B-A17B † | 397B-A17B | 248,320 | 1.1382 | 1.1096 | 1.2354 | 0.9230 | 1.1052 | 0.5979 | 1.9584 | 1.5164 | 1.3114 | 1.2978 |
| Qwen3.8-Flash-Next (FP8) † | 125B-A6B | 248,320 | 1.2205 | 1.1864 | 1.3134 | 1.0178 | 1.1661 | 0.6108 | 2.1157 | 1.5392 | 1.4311 | 1.4385 |
| Qwen3.8-27B † | 27B | 248,320 | 1.2678 | 1.2264 | 1.3560 | 1.0928 | 1.1732 | 0.6747 | 2.1556 | 1.5268 | 1.5127 | 1.5114 |
| Qwen3.8-Max (FP8) † | 2.4T-A95B | 248,320 | 1.0936 | 1.0670 | 1.1826 | 0.8930 | 1.0687 | 0.5385 | 1.9082 | 1.4270 | 1.2601 | 1.2696 |
| Mistral-Large-4 (FP8) † | 1T-A52B | 204,800 | 1.3097 | 1.2632 | 1.4257 | 1.1092 | 1.2240 | 0.6417 | 2.4208 | 1.6148 | 1.5435 | 1.5505 |
| Flint（可能不对） † | 40B-A2.5B | 150,144 | 2.1582 | 2.1305 | 2.2271 | 1.8724 | 2.1410 | 1.2905 | 3.1794 | 2.4390 | 2.4404 | 2.5442 |
| Ripple-65B-Base-Preview † | 65B | 100,352 | 1.2177 | 1.1771 | 1.3110 | 0.9994 | 1.1368 | 0.7267 | 2.0246 | 1.5511 | 1.4276 | 1.4258 |
| 我们最好的: ULTRA59B_MUONH_KD_QBK3 · it97330 | · | · | 1.2467 | 1.2181 | 1.3285 | 1.0308 | 1.1885 | 0.7156 | 2.0223 | 1.5534 | 1.4606 | 1.4506 |

**〔视图：ppl〕**

|   | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 152,576 | 2.863 | 2.822 | 3.139 | 2.282 | 2.896 | 1.663 | 6.180 | 4.281 | 3.288 | 3.253 |
| MiMo-V2.6-Pro-RL | 1.02T-A42B | 152,576 | 3.012 | 2.953 | 3.308 | 2.417 | 2.978 | 1.744 | 6.590 | 4.484 | 3.530 | 3.481 |
| Qwen3-30B-A3B-Base | 30B-A3B | 151,936 | 3.592 | 3.503 | 3.942 | 2.836 | 3.476 | 2.102 | 8.348 | 5.015 | 4.322 | 4.273 |
| Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | 151,936 | 3.940 | 3.844 | 4.358 | 3.076 | 3.839 | 2.225 | 9.725 | 5.653 | 4.744 | 4.659 |
| Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | 151,936 | 3.924 | 3.823 | 4.340 | 3.070 | 3.799 | 2.223 | 9.703 | 5.593 | 4.750 | 4.665 |
| Qwen3-VL-30B-A3B-Instruct | 30B-A3B | 151,936 | 3.846 | 3.756 | 4.241 | 3.010 | 3.755 | 2.183 | 9.287 | 5.494 | 4.621 | 4.559 |
| Qwen3-VL-30B-A3B-Thinking | 30B-A3B | 151,936 | 3.785 | 3.685 | 4.173 | 2.986 | 3.648 | 2.166 | 9.140 | 5.342 | 4.582 | 4.524 |
| Qwen3-235B-A22B (2504) | 235B-A22B | 151,936 | 3.562 | 3.480 | 3.951 | 2.751 | 3.496 | 2.080 | 8.551 | 5.267 | 4.223 | 4.121 |
| Qwen3-235B-A22B-Instruct-2507 | 235B-A22B | 151,936 | 3.343 | 3.274 | 3.712 | 2.580 | 3.321 | 1.981 | 7.957 | 4.974 | 3.896 | 3.801 |
| Qwen3-235B-A22B-Thinking-2507 | 235B-A22B | 151,936 | 3.306 | 3.234 | 3.656 | 2.577 | 3.256 | 1.972 | 7.740 | 4.806 | 3.880 | 3.793 |
| Qwen3-VL-235B-A22B-Instruct | 235B-A22B | 151,936 | 3.444 | 3.376 | 3.812 | 2.663 | 3.429 | 2.036 | 8.092 | 5.085 | 4.011 | 3.934 |
| Qwen3-VL-235B-A22B-Thinking | 235B-A22B | 151,936 | 3.387 | 3.313 | 3.741 | 2.643 | 3.336 | 2.011 | 7.887 | 4.920 | 3.980 | 3.904 |
| DeepSeek-V4-Flash-Base † | 284B-A13B | 129,280 | 3.090 | 3.025 | 3.358 | 2.527 | 3.056 | 1.714 | 7.047 | 4.160 | 3.694 | 3.620 |
| Kimi-K3 † | 2.8T-A104B | 163,840 | 2.703 | 2.675 | 2.992 | 2.203 | 2.806 | 1.535 | 5.986 | 4.220 | 2.994 | 2.912 |
| ERNIE-5.5-Flash-Base (FP8) † | 280B-A14B | 201,216 | 3.102 | 3.025 | 3.413 | 2.528 | 3.071 | 1.753 | 7.121 | 4.542 | 3.587 | 3.669 |
| Hy3-preview-Base † | 295B-A21B | 120,832 | 3.174 | 3.110 | 3.443 | 2.605 | 3.136 | 1.763 | 7.028 | 4.352 | 3.781 | 3.768 |
| Kimi-K3.1-Pro (MXFP4) † | 2.8T-A104B | 163,840 | 2.693 | 2.667 | 2.986 | 2.194 | 2.803 | 1.525 | 6.004 | 4.223 | 2.980 | 2.887 |
| Nemotron-3-Ultra-Base † | 550B-A55B | 131,072 | 2.994 | 2.930 | 3.228 | 2.443 | 2.928 | 1.846 | 6.047 | 4.037 | 3.511 | 3.540 |
| Nemotron-3.5-Super-VL-Base † | 120B-A12B | 131,072 | 3.215 | 3.139 | 3.460 | 2.629 | 3.103 | 1.943 | 6.615 | 4.251 | 3.853 | 3.878 |
| Mimi S † | 30B-A3B | 131,072 | 3.634 | 3.547 | 3.901 | 2.942 | 3.494 | 2.167 | 7.572 | 4.732 | 4.417 | 4.453 |
| Qwen3.5-397B-A17B † | 397B-A17B | 248,320 | 3.121 | 3.033 | 3.440 | 2.517 | 3.020 | 1.818 | 7.088 | 4.556 | 3.711 | 3.661 |
| Qwen3.8-Flash-Next (FP8) † | 125B-A6B | 248,320 | 3.389 | 3.275 | 3.719 | 2.767 | 3.209 | 1.842 | 8.296 | 4.661 | 4.183 | 4.214 |
| Qwen3.8-27B † | 27B | 248,320 | 3.553 | 3.409 | 3.881 | 2.983 | 3.232 | 1.963 | 8.633 | 4.603 | 4.539 | 4.533 |
| Qwen3.8-Max (FP8) † | 2.4T-A95B | 248,320 | 2.985 | 2.907 | 3.263 | 2.442 | 2.911 | 1.714 | 6.741 | 4.166 | 3.526 | 3.559 |
| Mistral-Large-4 (FP8) † | 1T-A52B | 204,800 | 3.705 | 3.537 | 4.161 | 3.032 | 3.401 | 1.900 | 11.255 | 5.027 | 4.681 | 4.714 |
| Flint（可能不对） † | 40B-A2.5B | 150,144 | 8.656 | 8.419 | 9.273 | 6.504 | 8.508 | 3.635 | 24.032 | 11.461 | 11.478 | 12.733 |
| Ripple-65B-Base-Preview † | 65B | 100,352 | 3.379 | 3.245 | 3.710 | 2.717 | 3.117 | 2.068 | 7.573 | 4.717 | 4.169 | 4.161 |
| 我们最好的: ULTRA59B_MUONH_KD_QBK3 · it97330 | · | · | 3.479 | 3.381 | 3.775 | 2.803 | 3.282 | 2.045 | 7.555 | 4.727 | 4.308 | 4.266 |

**〔窗口：window = 32K〕**

**〔视图：bpb〕**

|   | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 152,576 | 0.4010 | 0.3998 | 0.4212 | 0.3216 | 0.4051 | 0.1859 | 0.6460 | 0.4876 | 0.4809 | 0.4449 |
| MiMo-V2.6-Pro-RL | 1.02T-A42B | 152,576 | 0.4203 | 0.4171 | 0.4407 | 0.3439 | 0.4157 | 0.2033 | 0.6688 | 0.5031 | 0.5096 | 0.4703 |
| Qwen3-30B-A3B-Base | 30B-A3B | 151,936 | 0.4890 | 0.4841 | 0.5071 | 0.4091 | 0.4754 | 0.2716 | 0.7533 | 0.5407 | 0.5923 | 0.5513 |
| Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | 151,936 | 0.5238 | 0.5196 | 0.5439 | 0.4402 | 0.5132 | 0.2923 | 0.8074 | 0.5809 | 0.6294 | 0.5825 |
| Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | 151,936 | 0.5223 | 0.5175 | 0.5424 | 0.4396 | 0.5091 | 0.2920 | 0.8067 | 0.5773 | 0.6300 | 0.5831 |
| Qwen3-VL-30B-A3B-Instruct | 30B-A3B | 151,936 | 0.5153 | 0.5113 | 0.5343 | 0.4324 | 0.5056 | 0.2853 | 0.7914 | 0.5713 | 0.6195 | 0.5762 |
| Qwen3-VL-30B-A3B-Thinking | 30B-A3B | 151,936 | 0.5090 | 0.5037 | 0.5282 | 0.4292 | 0.4941 | 0.2825 | 0.7855 | 0.5619 | 0.6160 | 0.5731 |
| Qwen3-235B-A22B (2504) | 235B-A22B | 151,936 | 0.4855 | 0.4815 | 0.5074 | 0.3973 | 0.4776 | 0.2677 | 0.7618 | 0.5572 | 0.5831 | 0.5378 |
| Qwen3-235B-A22B-Instruct-2507 | 235B-A22B | 151,936 | 0.4609 | 0.4578 | 0.4839 | 0.3716 | 0.4576 | 0.2498 | 0.7361 | 0.5380 | 0.5503 | 0.5067 |
| Qwen3-235B-A22B-Thinking-2507 | 235B-A22B | 151,936 | 0.4567 | 0.4530 | 0.4785 | 0.3714 | 0.4501 | 0.2481 | 0.7263 | 0.5264 | 0.5486 | 0.5057 |
| Qwen3-VL-235B-A22B-Instruct | 235B-A22B | 151,936 | 0.4726 | 0.4701 | 0.4942 | 0.3843 | 0.4709 | 0.2598 | 0.7424 | 0.5454 | 0.5621 | 0.5199 |
| Qwen3-VL-235B-A22B-Thinking | 235B-A22B | 151,936 | 0.4662 | 0.4626 | 0.4872 | 0.3814 | 0.4597 | 0.2554 | 0.7331 | 0.5343 | 0.5590 | 0.5170 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 129,280 | 0.4146 | 0.4119 | 0.4362 | 0.3408 | 0.4105 | 0.2067 | 0.6650 | 0.4934 | 0.5006 | 0.4534 |
| Kimi-K3 | 2.8T-A104B | 163,840 | 0.3618 | 0.3636 | 0.3864 | 0.2882 | 0.3803 | 0.1549 | 0.6044 | 0.4728 | 0.4178 | 0.3789 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 201,216 | 0.4021 | 0.3976 | 0.4265 | 0.3298 | 0.3990 | 0.2021 | 0.6576 | 0.4962 | 0.4742 | 0.4478 |
| Hy3-preview-Base | 295B-A21B | 120,832 | 0.4235 | 0.4207 | 0.4428 | 0.3492 | 0.4184 | 0.2126 | 0.6663 | 0.4970 | 0.5132 | 0.4700 |
| Kimi-K3.1-Pro (MXFP4) | 2.8T-A104B | 163,840 | 0.3606 | 0.3626 | 0.3856 | 0.2866 | 0.3800 | 0.1526 | 0.6055 | 0.4731 | 0.4159 | 0.3757 |
| Nemotron-3-Ultra-Base | 550B-A55B | 131,072 | 0.4238 | 0.4187 | 0.4419 | 0.3456 | 0.4098 | 0.2383 | 0.6532 | 0.4882 | 0.5163 | 0.4781 |
| Nemotron-3.5-Super-VL-Base | 120B-A12B | 131,072 | 0.4515 | 0.4455 | 0.4684 | 0.3740 | 0.4320 | 0.2581 | 0.6858 | 0.5063 | 0.5544 | 0.5124 |
| Mimi S | 30B-A3B | 131,072 | 0.4994 | 0.4935 | 0.5145 | 0.4181 | 0.4779 | 0.3006 | 0.7355 | 0.5438 | 0.6109 | 0.5654 |
| Qwen3.5-397B-A17B | 397B-A17B | 248,320 | 0.4424 | 0.4354 | 0.4666 | 0.3693 | 0.4250 | 0.2353 | 0.7036 | 0.5298 | 0.5365 | 0.4951 |
| Qwen3.8-Flash-Next (FP8) | 125B-A6B | 248,320 | 0.4741 | 0.4656 | 0.4962 | 0.4044 | 0.4503 | 0.2404 | 0.7615 | 0.5373 | 0.5836 | 0.5447 |
| Qwen3.8-27B | 27B | 248,320 | 0.4926 | 0.4805 | 0.5129 | 0.4357 | 0.4510 | 0.2655 | 0.7742 | 0.5334 | 0.6175 | 0.5732 |
| Qwen3.8-Max (FP8) | 2.4T-A95B | 248,320 | 0.4244 | 0.4179 | 0.4462 | 0.3562 | 0.4100 | 0.2120 | 0.6854 | 0.4985 | 0.5150 | 0.4839 |
| Mistral-Large-4 (FP8) | 1T-A52B | 204,800 | 0.4808 | 0.4700 | 0.5104 | 0.4050 | 0.4540 | 0.2386 | 0.8329 | 0.5423 | 0.5896 | 0.5522 |
| Flint（可能不对） | 40B-A2.5B | 150,144 | 0.7648 | 0.7663 | 0.7712 | 0.6538 | 0.7702 | 0.4637 | 1.0507 | 0.7894 | 0.8994 | 0.8615 |
| Ripple-65B-Base-Preview | 65B | 100,352 | 0.4564 | 0.4511 | 0.4721 | 0.3804 | 0.4426 | 0.2626 | 0.6869 | 0.5093 | 0.5506 | 0.5215 |
| 我们最好的: ULTRA59B_MUONH_KD_QBK3 · it97330 | · | · | 0.4759 | 0.4694 | 0.4908 | 0.4023 | 0.4529 | 0.2616 | 0.7176 | 0.5209 | 0.5898 | 0.5467 |

**〔视图：val_loss〕**

|   | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 152,576 | 1.0317 | 1.0174 | 1.1293 | 0.7911 | 1.0433 | 0.5085 | 1.8116 | 1.4526 | 1.1686 | 1.1365 |
| MiMo-V2.6-Pro-RL | 1.02T-A42B | 152,576 | 1.0811 | 1.0616 | 1.1809 | 0.8460 | 1.0706 | 0.5562 | 1.8756 | 1.4988 | 1.2382 | 1.2015 |
| Qwen3-30B-A3B-Base | 30B-A3B | 151,936 | 1.2570 | 1.2320 | 1.3561 | 1.0065 | 1.2244 | 0.7429 | 2.1125 | 1.6110 | 1.4392 | 1.4083 |
| Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | 151,936 | 1.3467 | 1.3225 | 1.4547 | 1.0829 | 1.3217 | 0.7996 | 2.2643 | 1.7306 | 1.5293 | 1.4880 |
| Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | 151,936 | 1.3429 | 1.3171 | 1.4507 | 1.0813 | 1.3111 | 0.7988 | 2.2623 | 1.7199 | 1.5309 | 1.4895 |
| Qwen3-VL-30B-A3B-Instruct | 30B-A3B | 151,936 | 1.3249 | 1.3013 | 1.4289 | 1.0637 | 1.3021 | 0.7806 | 2.2195 | 1.7020 | 1.5053 | 1.4719 |
| Qwen3-VL-30B-A3B-Thinking | 30B-A3B | 151,936 | 1.3085 | 1.2818 | 1.4124 | 1.0559 | 1.2724 | 0.7727 | 2.2029 | 1.6740 | 1.4967 | 1.4640 |
| Qwen3-235B-A22B (2504) | 235B-A22B | 151,936 | 1.2489 | 1.2255 | 1.3588 | 0.9774 | 1.2300 | 0.7324 | 2.1363 | 1.6599 | 1.4168 | 1.3740 |
| Qwen3-235B-A22B-Instruct-2507 | 235B-A22B | 151,936 | 1.1860 | 1.1650 | 1.2967 | 0.9142 | 1.1785 | 0.6834 | 2.0645 | 1.6027 | 1.3371 | 1.2943 |
| Qwen3-235B-A22B-Thinking-2507 | 235B-A22B | 151,936 | 1.1750 | 1.1529 | 1.2816 | 0.9136 | 1.1592 | 0.6788 | 2.0368 | 1.5683 | 1.3330 | 1.2919 |
| Qwen3-VL-235B-A22B-Instruct | 235B-A22B | 151,936 | 1.2162 | 1.1965 | 1.3236 | 0.9453 | 1.2127 | 0.7109 | 2.0821 | 1.6247 | 1.3660 | 1.3281 |
| Qwen3-VL-235B-A22B-Thinking | 235B-A22B | 151,936 | 1.1993 | 1.1773 | 1.3045 | 0.9383 | 1.1840 | 0.6988 | 2.0558 | 1.5918 | 1.3584 | 1.3208 |
| DeepSeek-V4-Flash-Base † | 284B-A13B | 129,280 | 1.1065 | 1.0868 | 1.1956 | 0.8897 | 1.0988 | 0.5386 | 1.9439 | 1.4211 | 1.2819 | 1.2392 |
| Kimi-K3 † | 2.8T-A104B | 163,840 | 0.9752 | 0.9653 | 1.0825 | 0.7567 | 1.0135 | 0.4286 | 1.7807 | 1.4393 | 1.0761 | 1.0291 |
| ERNIE-5.5-Flash-Base (FP8) † | 280B-A14B | 201,216 | 1.1121 | 1.0884 | 1.2132 | 0.8915 | 1.1058 | 0.5615 | 1.9539 | 1.5128 | 1.2540 | 1.2552 |
| Hy3-preview-Base † | 295B-A21B | 120,832 | 1.1350 | 1.1154 | 1.2217 | 0.9211 | 1.1258 | 0.5672 | 1.9417 | 1.4677 | 1.3070 | 1.2847 |
| Kimi-K3.1-Pro (MXFP4) † | 2.8T-A104B | 163,840 | 0.9719 | 0.9626 | 1.0804 | 0.7526 | 1.0126 | 0.4221 | 1.7838 | 1.4400 | 1.0714 | 1.0204 |
| Nemotron-3-Ultra-Base † | 550B-A55B | 131,072 | 1.0764 | 1.0557 | 1.1572 | 0.8590 | 1.0557 | 0.6131 | 1.7903 | 1.3916 | 1.2338 | 1.2200 |
| Nemotron-3.5-Super-VL-Base † | 120B-A12B | 131,072 | 1.1462 | 1.1232 | 1.2256 | 0.9296 | 1.1127 | 0.6641 | 1.8795 | 1.4431 | 1.3248 | 1.3075 |
| Mimi S † | 30B-A3B | 131,072 | 1.2674 | 1.2442 | 1.3449 | 1.0393 | 1.2308 | 0.7734 | 2.0158 | 1.5500 | 1.4599 | 1.4428 |
| Qwen3.5-397B-A17B † | 397B-A17B | 248,320 | 1.1175 | 1.0895 | 1.2203 | 0.8892 | 1.0853 | 0.5979 | 1.9486 | 1.5122 | 1.2887 | 1.2537 |
| Qwen3.8-Flash-Next (FP8) † | 125B-A6B | 248,320 | 1.1967 | 1.1651 | 1.2964 | 0.9736 | 1.1498 | 0.6107 | 2.1089 | 1.5336 | 1.4016 | 1.3792 |
| Qwen3.8-27B † | 27B | 248,320 | 1.2421 | 1.2023 | 1.3374 | 1.0489 | 1.1515 | 0.6747 | 2.1441 | 1.5223 | 1.4830 | 1.4514 |
| Qwen3.8-Max (FP8) † | 2.4T-A95B | 248,320 | 1.0720 | 1.0456 | 1.1668 | 0.8577 | 1.0468 | 0.5385 | 1.8981 | 1.4228 | 1.2370 | 1.2253 |
| Mistral-Large-4 (FP8) † | 1T-A52B | 204,800 | 1.2845 | 1.2402 | 1.4078 | 1.0638 | 1.2043 | 0.6417 | 2.4107 | 1.6119 | 1.5143 | 1.4890 |
| Flint（可能不对） † | 40B-A2.5B | 150,144 | 2.1138 | 2.0913 | 2.1959 | 1.7815 | 2.1110 | 1.2905 | 3.1647 | 2.4389 | 2.3889 | 2.4328 |
| Ripple-65B-Base-Preview † | 65B | 100,352 | 1.2028 | 1.1600 | 1.3006 | 0.9775 | 1.1155 | 0.7267 | 2.0183 | 1.5511 | 1.4142 | 1.4055 |
| 我们最好的: ULTRA59B_MUONH_KD_QBK3 · it97330 | · | · | 1.2225 | 1.1946 | 1.3115 | 0.9895 | 1.1664 | 0.7156 | 2.0126 | 1.5518 | 1.4331 | 1.3966 |

**〔视图：ppl〕**

|   | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 152,576 | 2.806 | 2.766 | 3.093 | 2.206 | 2.839 | 1.663 | 6.120 | 4.274 | 3.217 | 3.116 |
| MiMo-V2.6-Pro-RL | 1.02T-A42B | 152,576 | 2.948 | 2.891 | 3.257 | 2.330 | 2.917 | 1.744 | 6.525 | 4.477 | 3.449 | 3.325 |
| Qwen3-30B-A3B-Base | 30B-A3B | 151,936 | 3.515 | 3.428 | 3.881 | 2.736 | 3.402 | 2.102 | 8.269 | 5.008 | 4.217 | 4.089 |
| Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | 151,936 | 3.845 | 3.753 | 4.283 | 2.953 | 3.750 | 2.225 | 9.624 | 5.644 | 4.615 | 4.428 |
| Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | 151,936 | 3.830 | 3.732 | 4.266 | 2.949 | 3.710 | 2.223 | 9.605 | 5.584 | 4.622 | 4.435 |
| Qwen3-VL-30B-A3B-Instruct | 30B-A3B | 151,936 | 3.762 | 3.674 | 4.174 | 2.897 | 3.677 | 2.183 | 9.203 | 5.485 | 4.506 | 4.358 |
| Qwen3-VL-30B-A3B-Thinking | 30B-A3B | 151,936 | 3.701 | 3.603 | 4.106 | 2.875 | 3.569 | 2.166 | 9.051 | 5.333 | 4.467 | 4.323 |
| Qwen3-235B-A22B (2504) | 235B-A22B | 151,936 | 3.487 | 3.406 | 3.892 | 2.657 | 3.421 | 2.080 | 8.468 | 5.259 | 4.124 | 3.951 |
| Qwen3-235B-A22B-Instruct-2507 | 235B-A22B | 151,936 | 3.274 | 3.206 | 3.657 | 2.495 | 3.250 | 1.981 | 7.881 | 4.966 | 3.808 | 3.648 |
| Qwen3-235B-A22B-Thinking-2507 | 235B-A22B | 151,936 | 3.238 | 3.167 | 3.603 | 2.493 | 3.187 | 1.972 | 7.666 | 4.799 | 3.792 | 3.640 |
| Qwen3-VL-235B-A22B-Instruct | 235B-A22B | 151,936 | 3.374 | 3.309 | 3.757 | 2.574 | 3.363 | 2.036 | 8.021 | 5.077 | 3.919 | 3.774 |
| Qwen3-VL-235B-A22B-Thinking | 235B-A22B | 151,936 | 3.318 | 3.246 | 3.686 | 2.556 | 3.267 | 2.011 | 7.813 | 4.913 | 3.890 | 3.747 |
| DeepSeek-V4-Flash-Base † | 284B-A13B | 129,280 | 3.024 | 2.965 | 3.306 | 2.434 | 3.001 | 1.714 | 6.986 | 4.141 | 3.603 | 3.453 |
| Kimi-K3 † | 2.8T-A104B | 163,840 | 2.652 | 2.626 | 2.952 | 2.131 | 2.755 | 1.535 | 5.934 | 4.218 | 2.933 | 2.798 |
| ERNIE-5.5-Flash-Base (FP8) † | 280B-A14B | 201,216 | 3.041 | 2.969 | 3.364 | 2.439 | 3.022 | 1.753 | 7.056 | 4.540 | 3.504 | 3.509 |
| Hy3-preview-Base † | 295B-A21B | 120,832 | 3.111 | 3.051 | 3.393 | 2.512 | 3.083 | 1.763 | 6.971 | 4.339 | 3.695 | 3.614 |
| Kimi-K3.1-Pro (MXFP4) † | 2.8T-A104B | 163,840 | 2.643 | 2.619 | 2.946 | 2.123 | 2.753 | 1.525 | 5.952 | 4.221 | 2.919 | 2.774 |
| Nemotron-3-Ultra-Base † | 550B-A55B | 131,072 | 2.934 | 2.874 | 3.181 | 2.361 | 2.874 | 1.846 | 5.991 | 4.021 | 3.434 | 3.387 |
| Nemotron-3.5-Super-VL-Base † | 120B-A12B | 131,072 | 3.146 | 3.075 | 3.406 | 2.534 | 3.043 | 1.943 | 6.550 | 4.234 | 3.761 | 3.697 |
| Mimi S † | 30B-A3B | 131,072 | 3.552 | 3.470 | 3.838 | 2.827 | 3.424 | 2.167 | 7.507 | 4.712 | 4.305 | 4.232 |
| Qwen3.5-397B-A17B † | 397B-A17B | 248,320 | 3.057 | 2.973 | 3.388 | 2.433 | 2.960 | 1.818 | 7.019 | 4.537 | 3.628 | 3.503 |
| Qwen3.8-Flash-Next (FP8) † | 125B-A6B | 248,320 | 3.309 | 3.206 | 3.656 | 2.647 | 3.158 | 1.842 | 8.239 | 4.635 | 4.062 | 3.972 |
| Qwen3.8-27B † | 27B | 248,320 | 3.463 | 3.328 | 3.809 | 2.855 | 3.163 | 1.963 | 8.534 | 4.583 | 4.406 | 4.269 |
| Qwen3.8-Max (FP8) † | 2.4T-A95B | 248,320 | 2.921 | 2.845 | 3.212 | 2.358 | 2.849 | 1.714 | 6.673 | 4.149 | 3.445 | 3.405 |
| Mistral-Large-4 (FP8) † | 1T-A52B | 204,800 | 3.613 | 3.456 | 4.087 | 2.897 | 3.334 | 1.900 | 11.142 | 5.012 | 4.546 | 4.433 |
| Flint（可能不对） † | 40B-A2.5B | 150,144 | 8.279 | 8.095 | 8.988 | 5.939 | 8.256 | 3.635 | 23.681 | 11.461 | 10.901 | 11.391 |
| Ripple-65B-Base-Preview † | 65B | 100,352 | 3.329 | 3.190 | 3.671 | 2.658 | 3.051 | 2.068 | 7.526 | 4.717 | 4.113 | 4.077 |
| 我们最好的: ULTRA59B_MUONH_KD_QBK3 · it97330 | · | · | 3.396 | 3.302 | 3.712 | 2.690 | 3.210 | 2.045 | 7.482 | 4.720 | 4.192 | 4.042 |

**〔窗口：32K − 8K〕**

|   | model size | vocab size | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 152,576 | -0.0081 | -0.0079 | -0.0057 | -0.0138 | -0.0077 | 0 | -0.0035 | -0.0005 | -0.0089 | -0.0168 |
| MiMo-V2.6-Pro-RL | 1.02T-A42B | 152,576 | -0.0086 | -0.0083 | -0.0061 | -0.0148 | -0.0081 | 0 | -0.0036 | -0.0006 | -0.0095 | -0.0179 |
| Qwen3-30B-A3B-Base | 30B-A3B | 151,936 | -0.0087 | -0.0086 | -0.0062 | -0.0146 | -0.0084 | 0 | -0.0034 | -0.0005 | -0.0101 | -0.0173 |
| Qwen3-30B-A3B-Instruct-2507 | 30B-A3B | 151,936 | -0.0097 | -0.0095 | -0.0069 | -0.0165 | -0.0091 | 0 | -0.0037 | -0.0005 | -0.0113 | -0.0199 |
| Qwen3-30B-A3B-Thinking-2507 | 30B-A3B | 151,936 | -0.0097 | -0.0095 | -0.0068 | -0.0164 | -0.0092 | 0 | -0.0036 | -0.0005 | -0.0112 | -0.0198 |
| Qwen3-VL-30B-A3B-Instruct | 30B-A3B | 151,936 | -0.0089 | -0.0087 | -0.0063 | -0.0155 | -0.0082 | 0 | -0.0032 | -0.0005 | -0.0104 | -0.0177 |
| Qwen3-VL-30B-A3B-Thinking | 30B-A3B | 151,936 | -0.0090 | -0.0088 | -0.0064 | -0.0155 | -0.0085 | 0 | -0.0035 | -0.0005 | -0.0105 | -0.0178 |
| Qwen3-235B-A22B (2504) | 235B-A22B | 151,936 | -0.0085 | -0.0084 | -0.0060 | -0.0140 | -0.0084 | 0 | -0.0034 | -0.0005 | -0.0097 | -0.0165 |
| Qwen3-235B-A22B-Instruct-2507 | 235B-A22B | 151,936 | -0.0083 | -0.0083 | -0.0059 | -0.0136 | -0.0084 | 0 | -0.0034 | -0.0005 | -0.0094 | -0.0160 |
| Qwen3-235B-A22B-Thinking-2507 | 235B-A22B | 151,936 | -0.0082 | -0.0082 | -0.0058 | -0.0135 | -0.0082 | 0 | -0.0034 | -0.0005 | -0.0094 | -0.0161 |
| Qwen3-VL-235B-A22B-Instruct | 235B-A22B | 151,936 | -0.0081 | -0.0079 | -0.0058 | -0.0138 | -0.0076 | 0 | -0.0031 | -0.0005 | -0.0095 | -0.0162 |
| Qwen3-VL-235B-A22B-Thinking | 235B-A22B | 151,936 | -0.0082 | -0.0081 | -0.0058 | -0.0137 | -0.0081 | 0 | -0.0033 | -0.0005 | -0.0094 | -0.0161 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 129,280 | -0.0081 | -0.0077 | -0.0059 | -0.0144 | -0.0069 | 0 | -0.0030 | -0.0016 | -0.0097 | -0.0173 |
| Kimi-K3 | 2.8T-A104B | 163,840 | -0.0072 | -0.0070 | -0.0051 | -0.0126 | -0.0068 | 0 | -0.0029 | -0.0002 | -0.0080 | -0.0147 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 201,216 | -0.0073 | -0.0068 | -0.0052 | -0.0133 | -0.0059 | 0 | -0.0031 | -0.0002 | -0.0088 | -0.0159 |
| Hy3-preview-Base | 295B-A21B | 120,832 | -0.0076 | -0.0072 | -0.0055 | -0.0138 | -0.0064 | 0 | -0.0028 | -0.0010 | -0.0091 | -0.0153 |
| Kimi-K3.1-Pro (MXFP4) | 2.8T-A104B | 163,840 | -0.0071 | -0.0070 | -0.0051 | -0.0126 | -0.0067 | 0 | -0.0030 | -0.0002 | -0.0080 | -0.0147 |
| Nemotron-3-Ultra-Base | 550B-A55B | 131,072 | -0.0081 | -0.0077 | -0.0058 | -0.0137 | -0.0072 | 0 | -0.0034 | -0.0013 | -0.0092 | -0.0173 |
| Nemotron-3.5-Super-VL-Base | 120B-A12B | 131,072 | -0.0087 | -0.0082 | -0.0063 | -0.0149 | -0.0076 | 0 | -0.0036 | -0.0014 | -0.0101 | -0.0188 |
| Mimi S | 30B-A3B | 131,072 | -0.0091 | -0.0086 | -0.0065 | -0.0160 | -0.0079 | 0 | -0.0031 | -0.0015 | -0.0107 | -0.0199 |
| Qwen3.5-397B-A17B | 397B-A17B | 248,320 | -0.0083 | -0.0081 | -0.0060 | -0.0140 | -0.0078 | 0 | -0.0035 | -0.0015 | -0.0095 | -0.0174 |
| Qwen3.8-Flash-Next (FP8) | 125B-A6B | 248,320 | -0.0096 | -0.0085 | -0.0069 | -0.0183 | -0.0064 | 0 | -0.0025 | -0.0020 | -0.0123 | -0.0234 |
| Qwen3.8-27B | 27B | 248,320 | -0.0104 | -0.0096 | -0.0075 | -0.0182 | -0.0085 | 0 | -0.0042 | -0.0016 | -0.0124 | -0.0237 |
| Qwen3.8-Max (FP8) | 2.4T-A95B | 248,320 | -0.0087 | -0.0086 | -0.0063 | -0.0147 | -0.0085 | 0 | -0.0036 | -0.0015 | -0.0096 | -0.0175 |
| Mistral-Large-4 (FP8) | 1T-A52B | 204,800 | -0.0096 | -0.0087 | -0.0068 | -0.0173 | -0.0074 | 0 | -0.0035 | -0.0010 | -0.0114 | -0.0228 |
| Flint（可能不对） | 40B-A2.5B | 150,144 | -0.0163 | -0.0144 | -0.0114 | -0.0334 | -0.0110 | 0 | -0.0049 | 0 | -0.0194 | -0.0394 |
| Ripple-65B-Base-Preview | 65B | 100,352 | -0.0058 | -0.0066 | -0.0040 | -0.0085 | -0.0084 | 0 | -0.0021 | 0 | -0.0052 | -0.0075 |
| 我们最好的: ULTRA59B_MUONH_KD_QBK3 · it97330 | · | · | -0.0097 | -0.0092 | -0.0068 | -0.0168 | -0.0086 | 0 | -0.0035 | -0.0005 | -0.0113 | -0.0211 |

### 全量测评范围

全量测评 = 统一评测 harness lm-evaluation-harness（ultra-prod 分支）的任务清单 `nvbench/cosmos_ultra_ladder.yml`：36 个任务、66 个指标，取代原来 nemo6 的 40 个任务、75 个指标。各任务的 prompt、few-shot、停止符和答案抽取已按 benchmark 官方实现对齐。重点测评 = 其中 19 个任务，每个取一个主分数（下面的树里标了“重点”，主分数加粗）。分数来自 `runs/cosmos_eval_downstream`（11-12 起）；数学五项（MATH-500 / Minerva / AIME 24 / AIME 25 / HMMT）取数学 prompt 修正后的重测；MiMo-V2.5-Pro-Base 取补上文档结束 stop token 后的整套重测。旧协议（nemo6）的分数和这一版不可比，不再放在报告里。

还没有按这份清单测的外部模型（只有旧协议 nemo6 的分数，不在下面的表里）：Kimi-K3、Mistral-Large-4 (FP8)。

我们自己的 checkpoint 用同一份清单测，分数在“prod downstream”页。

**cosmos_ultra_ladder**2 大部分 · 8 类 · 36 任务 · 33 个 benchmark · 66 个指标 · 重点 19 个任务重点greedy采样 ×32执行代码LLM 裁判

#### 非生成类 benchmark 13 任务 · 25 指标

多选题：比较模型给各选项（或选项字母）的对数概率，概率最高的即答案（acc_norm 按长度归一化）。不生成文本，分数不受回答格式和停止符影响。

**常识推理**reasoning · 8 任务 · 13 指标

英文多选题

- CommonsenseQA 7-shot → acc · acc（并列均分）
- ARC-Challenge 25-shot → acc_norm · acc（并列均分）
- HellaSwag 10-shot重点 → **acc_norm**
- OpenBookQA 0-shot重点 → **acc_norm** · acc
- PIQA 0-shot → acc_norm · acc
- WinoGrande 5-shot重点 → **acc**
- Social IQa 0-shot → acc · acc_norm
- TruthfulQA MC2 0-shot重点 → **acc**

**阅读理解**reading · 1 任务 · 2 指标

读一篇文章，答多选题

- RACE-high 全部 3,498 题 0-shot重点 → **acc** · acc（并列均分）

**知识考试**aggregate · 4 任务 · 10 指标

知识考试多选题，按选项字母的概率打分

- MMLU 字母似然 5-shot重点 → **acc 总分** · acc 总分（并列均分） · acc STEM · acc STEM（并列均分）
- MMLU-Redux 字母似然，5,330 道核对无误的题 5-shot → acc · acc（并列均分）
- Global-MMLU-zh 中文 5-shot → acc · acc（并列均分）
- INCLUDE-zh base-44，中文 5-shot → acc · acc（并列均分）

#### 生成类 benchmark 23 任务 · 41 指标

模型生成回答（贪心一次，或每题采样 32 次），再抽取答案比对、执行代码，或由 LLM 裁判判对错。

**代码**code · 4 任务 · 7 指标

生成代码并执行打分

- MBPP sanitized 3-shot重点执行代码采样 ×32 → **pass@1** · pass@32
- HumanEval 0-shot重点执行代码采样 ×32 → **pass@1** · pass@32
- LiveCodeBench release v6
  - greedy · 0-shot重点执行代码greedy → **pass@1**
  - 采样 · 0-shot执行代码采样 ×32 → pass@1 · pass@32

**综合考试**aggregate · 6 任务 · 11 指标

生成作答（CoT），抽取最终选项 / 答案比对

- MMLU-Pro 官方 CoT 提示 5-shot重点greedy → **EM（官方）** · EM（未作答算错） · 未作答率
- AGIEval-en CoT，8 个子集 重点greedy → **EM 宏平均（官方）** · EM 宏平均（无兜底） · EM（按题数加权）
- GPQA-Diamond CoT
  - greedy · 5-shotgreedy → EM
  - 采样 · 5-shot采样 ×32 → pass@1 · 多数票
- SuperGPQA CoT 5-shotgreedy → EM
- MGSM-zh native CoT，中文 8-shot重点greedy → **EM**

**数学**math · 7 任务 · 13 指标

生成解答，比对最终答案

- GSM8K CoT
  - NeMo 提示 · 8-shot重点greedy → **EM**
  - Wei 提示 · 8-shot重点greedy → **EM strict** · EM flexible
- Minerva MATH 4-shot重点greedy → **EM** · EM（Hendrycks）
- MATH-500 4-shot重点采样 ×32 → **pass@1** · pass@32
- AIME 2024 4-shot重点采样 ×32 → **pass@1** · pass@32
- AIME 2025 4-shot重点采样 ×32 → **pass@1** · pass@32
- HMMT Feb 2025 4-shot重点采样 ×32 → **pass@1** · pass@32

**事实问答**reading · 4 任务 · 8 指标

短答案生成，取回答的第一行比对

- TriviaQA 5-shotgreedy → EM · EM（Wiki 子集）
- PopQA 官方协议 15-shotgreedy → acc（子串，官方） · EM
- Natural Questions 5-shotgreedy → EM
- SimpleQA 5-shotgreedy → F1 · correct · not_attempted

**知识**knowledge · 2 任务 · 2 指标

LLM 裁判判对错

- SimpleQA-Verified 25-shotLLM 裁判greedy → 裁判准确率
- FACTS-parametric 25-shotLLM 裁判greedy → 裁判准确率

重点 = 进“全量测评重点”一章的任务，加粗的是它在那一章用的主分数。生成类的跑法：greedy = 贪心解码一次；采样 ×32 = 每题采样 32 次，报 pass@1（32 次的平均）和 pass@32（至少对一次）；GPQA 采样版报 pass@1 和多数票（32 次里出现最多的答案）。执行代码 = 生成的代码跑测试用例。acc（并列均分）= 最高分选项并列时按 1/k 计分。

### 全量测评重点

重点 = 全量测评 36 个任务里的 19 个，每个任务只取一个主分数，分 3 个标签页：知识 / 推理 8 个、数学 8 个、代码 3 个。其余 17 个任务，以及这 19 个任务的其它分数（共 47 个指标），只在“全量测评结果”里。模型行、颜色和曲线的画法两章相同。

**〔视图：知识 / 推理〕**

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 线 | MMLU · acc 总分 | MMLU-Pro · EM（官方） | AGIEval-en · EM 宏平均（官方） | HellaSwag · acc_norm | WinoG · acc | OBQA · acc_norm | TruthfulQA · acc | RACE-h · acc |
|---|---|---|---|---|---|---|---|---|
| ERNIE-5.5-Flash-Base (FP8) | 90.8 | 71.3 | 74.9 | 92.1 | 84.6 | 48.4 | 68.1 | 93.6 |
| Qwen3.8-Max (FP8) | 89.4 | 79.4 | 75.4 | 89.8 | 68.5 | 47.0 | 85.8 | 92.0 |
| MiMo-V2.5-Pro-Base | 89.2 | · | 67.8 | 89.8 | 86.0 | 50.6 | 54.8 | 88.9 |
| DeepSeek-V4-Flash-Base | 88.7 | 66.1 | 71.1 | 88.9 | 84.1 | 46.6 | 53.1 | 93.4 |
| MiMo-V2.6-Pro-RL | 88.7 | · | 69.0 | 89.3 | 83.5 | 50.2 | 54.4 | 90.5 |
| Hy3-preview-Base | 86.9 | 78.2 | 72.1 | 88.4 | 83.7 | 48.6 | 50.9 | 93.1 |
| Qwen3-235B-A22B (2504) | 86.3 | 74.1 | 78.6 | 86.7 | 81.6 | 45.8 | 60.6 | 91.9 |
| Qwen3.8-Flash-Next (FP8) | 86.3 | 71.1 | 66.2 | 89.0 | 73.7 | 46.2 | 67.5 | 80.9 |
| Qwen3.8-27B | 82.5 | 66.5 | 60.5 | 76.0 | 78.8 | 46.4 | 54.1 | 87.7 |
| Qwen3-30B-A3B-Instruct-2507 | 82.0 | 74.5 | 74.5 | 79.9 | 74.3 | 44.8 | 61.4 | 91.1 |
| Qwen3-30B-A3B-Base | 80.9 | 61.7 | 65.6 | 83.1 | 78.5 | 44.8 | 45.8 | 89.3 |
| Qwen3-30B-A3B-Thinking-2507 | 80.9 | 72.2 | 74.4 | 78.7 | 74.0 | 42.6 | 55.1 | 89.7 |
| Mimi S | 78.8 | 67.1 | 62.2 | 85.5 | 79.6 | 46.8 | 55.4 | 88.2 |
| Flint | 53.1 | 60.4 | · | 72.0 | 65.5 | 43.0 | 50.3 | 84.5 |

| 模型 | 大小 | MMLU<br>acc 总分 | MMLU-Pro<br>EM（官方） | AGIEval-en<br>EM 宏平均（官方） | HellaSwag<br>acc_norm | WinoGrande<br>acc | OpenBookQA<br>acc_norm | TruthfulQA<br>acc | RACE-high<br>acc |
|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 89.2 | - | 67.8 | 89.8 | 86.0 | 50.6 | 54.8 | 88.9 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 88.7 | - | 69.0 | 89.3 | 83.5 | 50.2 | 54.4 | 90.5 |
| Qwen3-30B-A3B-Base | 30B-A3B | 80.9 | 61.7 | 65.6 | 83.1 | 78.5 | 44.8 | 45.8 | 89.3 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 82.0 | 74.5 | 74.5 | 79.9 | 74.3 | 44.8 | 61.4 | 91.1 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 80.9 | 72.2 | 74.4 | 78.7 | 74.0 | 42.6 | 55.1 | 89.7 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 86.3 | 74.1 | 78.6 | 86.7 | 81.6 | 45.8 | 60.6 | 91.9 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 88.7 | 66.1 | 71.1 | 88.9 | 84.1 | 46.6 | 53.1 | 93.4 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 90.8 | 71.3 | 74.9 | 92.1 | 84.6 | 48.4 | 68.1 | 93.6 |
| Hy3-preview-Base | 295B-A21B | 86.9 | 78.2 | 72.1 | 88.4 | 83.7 | 48.6 | 50.9 | 93.1 |
| Mimi S | 30B-A3B | 78.8 | 67.1 | 62.2 | 85.5 | 79.6 | 46.8 | 55.4 | 88.2 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 86.3 | 71.1 | 66.2 | 89.0 | 73.7 | 46.2 | 67.5 | 80.9 |
| Qwen3.8-27B 后训练 | 27B | 82.5 | 66.5 | 60.5 | 76.0 | 78.8 | 46.4 | 54.1 | 87.7 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 89.4 | 79.4 | 75.4 | 89.8 | 68.5 | 47.0 | 85.8 | 92.0 |
| Flint 后训练 | 40B-A2.5B | 53.1 | 60.4 | - | 72.0 | 65.5 | 43.0 | 50.3 | 84.5 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：数学〕**

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 线 | GSM8K NeMo 提示 · EM | GSM8K Wei 提示 · EM strict | MATH-500 · pass@1 | Minerva · EM | AIME 24 · pass@1 | AIME 25 · pass@1 | HMMT 25 · pass@1 | MGSM-zh · EM |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-Flash-Next (FP8) | 96.1 | 79.2 | 87.3 | 92.4 | 54.9 | 44.1 | 23.6 | · |
| Qwen3.8-27B | 95.9 | 95.5 | 84.7 | 86.9 | 46.4 | 37.5 | 23.2 | 88.0 |
| Qwen3-30B-A3B-Thinking-2507 | 95.1 | 93.3 | 83.4 | 86.4 | 24.5 | 19.0 | 8.4 | 87.6 |
| Qwen3-30B-A3B-Instruct-2507 | 94.6 | 87.3 | 87.4 | 88.0 | 41.1 | 28.3 | 11.6 | 88.8 |
| Qwen3-235B-A22B (2504) | 94.0 | 86.1 | 84.9 | 84.9 | 32.5 | 23.6 | 9.2 | 91.6 |
| MiMo-V2.6-Pro-RL | 91.5 | 81.8 | 64.0 | 68.3 | 17.9 | 9.6 | 5.4 | 88.0 |
| Mimi S | 91.4 | 88.1 | 81.3 | 83.6 | 20.3 | 14.3 | 6.2 | 81.6 |
| Hy3-preview-Base | 90.2 | 82.4 | 73.6 | 78.6 | 26.9 | 20.7 | 10.5 | 87.2 |
| ERNIE-5.5-Flash-Base (FP8) | 89.8 | 88.1 | 69.5 | 70.9 | 10.0 | 4.6 | 1.0 | 90.0 |
| Qwen3.8-Max (FP8) | 89.5 | 88.3 | 83.6 | 86.2 | 32.5 | 23.8 | 21.9 | 88.0 |
| Qwen3-30B-A3B-Base | 88.9 | 82.9 | 58.6 | 63.2 | 4.0 | 2.2 | 0.3 | 82.8 |
| MiMo-V2.5-Pro-Base | 88.7 | 82.9 | 54.5 | 63.0 | 7.7 | 2.3 | 1.7 | 86.8 |
| DeepSeek-V4-Flash-Base | 86.7 | 84.2 | 54.9 | 60.6 | 2.4 | 0.9 | 0.4 | 86.4 |
| Flint | 79.8 | 80.9 | 48.9 | 46.8 | 20.5 | 15.2 | 6.5 | 72.8 |

| 模型 | 大小 | GSM8K NeMo 提示<br>EM | GSM8K Wei 提示<br>EM strict | MATH-500<br>pass@1 | Minerva MATH<br>EM | AIME 2024<br>pass@1 | AIME 2025<br>pass@1 | HMMT Feb 2025<br>pass@1 | MGSM-zh<br>EM |
|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 88.7 | 82.9 | 54.5 | 63.0 | 7.7 | 2.3 | 1.7 | 86.8 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 91.5 | 81.8 | 64.0 | 68.3 | 17.9 | 9.6 | 5.4 | 88.0 |
| Qwen3-30B-A3B-Base | 30B-A3B | 88.9 | 82.9 | 58.6 | 63.2 | 4.0 | 2.2 | 0.3 | 82.8 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 94.6 | 87.3 | 87.4 | 88.0 | 41.1 | 28.3 | 11.6 | 88.8 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 95.1 | 93.3 | 83.4 | 86.4 | 24.5 | 19.0 | 8.4 | 87.6 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 94.0 | 86.1 | 84.9 | 84.9 | 32.5 | 23.6 | 9.2 | 91.6 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 86.7 | 84.2 | 54.9 | 60.6 | 2.4 | 0.9 | 0.4 | 86.4 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 89.8 | 88.1 | 69.5 | 70.9 | 10.0 | 4.6 | 1.0 | 90.0 |
| Hy3-preview-Base | 295B-A21B | 90.2 | 82.4 | 73.6 | 78.6 | 26.9 | 20.7 | 10.5 | 87.2 |
| Mimi S | 30B-A3B | 91.4 | 88.1 | 81.3 | 83.6 | 20.3 | 14.3 | 6.2 | 81.6 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 96.1 | 79.2 | 87.3 | 92.4 | 54.9 | 44.1 | 23.6 | - |
| Qwen3.8-27B 后训练 | 27B | 95.9 | 95.5 | 84.7 | 86.9 | 46.4 | 37.5 | 23.2 | 88.0 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 89.5 | 88.3 | 83.6 | 86.2 | 32.5 | 23.8 | 21.9 | 88.0 |
| Flint 后训练 | 40B-A2.5B | 79.8 | 80.9 | 48.9 | 46.8 | 20.5 | 15.2 | 6.5 | 72.8 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：代码〕**

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 线 | HumanEval · pass@1 | MBPP · pass@1 | LCB greedy · pass@1 |
|---|---|---|---|
| ERNIE-5.5-Flash-Base (FP8) | 92.3 | 99.1 | 55.5 |
| Qwen3.8-Flash-Next (FP8) | 86.7 | 85.5 | 40.6 |
| Qwen3.8-Max (FP8) | 83.7 | 86.2 | 51.3 |
| Qwen3-30B-A3B-Instruct-2507 | 82.3 | 83.6 | 46.1 |
| MiMo-V2.6-Pro-RL | 80.9 | 84.4 | 49.7 |
| Qwen3-235B-A22B (2504) | 80.6 | 83.9 | 37.8 |
| Mimi S | 80.5 | 79.3 | 35.3 |
| Qwen3.8-27B | 79.2 | 63.0 | 40.4 |
| Qwen3-30B-A3B-Thinking-2507 | 71.7 | 80.8 | 25.5 |
| MiMo-V2.5-Pro-Base | 70.2 | 89.8 | 45.0 |
| Qwen3-30B-A3B-Base | 69.5 | 78.6 | 36.1 |
| Hy3-preview-Base | 67.0 | 81.7 | 47.5 |
| Flint | 62.1 | 51.8 | 4.4 |
| DeepSeek-V4-Flash-Base | 57.4 | 75.7 | 46.5 |

| 模型 | 大小 | HumanEval<br>pass@1 | MBPP<br>pass@1 | LiveCodeBench greedy<br>pass@1 |
|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 70.2 | 89.8 | 45.0 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 80.9 | 84.4 | 49.7 |
| Qwen3-30B-A3B-Base | 30B-A3B | 69.5 | 78.6 | 36.1 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 82.3 | 83.6 | 46.1 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 71.7 | 80.8 | 25.5 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 80.6 | 83.9 | 37.8 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 57.4 | 75.7 | 46.5 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 92.3 | 99.1 | 55.5 |
| Hy3-preview-Base | 295B-A21B | 67.0 | 81.7 | 47.5 |
| Mimi S | 30B-A3B | 80.5 | 79.3 | 35.3 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 86.7 | 85.5 | 40.6 |
| Qwen3.8-27B 后训练 | 27B | 79.2 | 63.0 | 40.4 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 83.7 | 86.2 | 51.3 |
| Flint 后训练 | 40B-A2.5B | 62.1 | 51.8 | 4.4 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

### 全量测评结果

**〔视图：常识推理 · 阅读理解〕**

常识推理：英文多选题；阅读理解：读一篇文章，答多选题

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 横轴 | Qwen3.8-Max (FP8) | ERNIE-5.5-Flash-Base (FP8) | MiMo-V2.5-Pro-Base | MiMo-V2.6-Pro-RL | Qwen3.8-27B | Hy3-preview-Base | Qwen3-30B-A3B-Base | Qwen3.8-Flash-Next (FP8) | Qwen3-30B-A3B-Instruct-2507 | Qwen3-235B-A22B (2504) | Qwen3-30B-A3B-Thinking-2507 | DeepSeek-V4-Flash-Base | Mimi S | Flint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CSQA · acc | 95.9 | 93.3 | 89.3 | 89.2 | 87.9 | 87.3 | 87.0 | 86.9 | 86.8 | 86.8 | 86.4 | 85.4 | 80.4 | 71.3 |
| ARC-C · acc_norm | 99.6 | 98.0 | 97.1 | 96.4 | 95.8 | 96.6 | 94.1 | 97.4 | 95.1 | 96.2 | 95.0 | 95.9 | 92.5 | 77.3 |
| HellaSwag · acc_norm | 89.8 | 92.1 | 89.8 | 89.3 | 76.0 | 88.4 | 83.1 | 89.0 | 79.9 | 86.7 | 78.7 | 88.9 | 85.5 | 72.0 |
| OBQA · acc_norm | 47.0 | 48.4 | 50.6 | 50.2 | 46.4 | 48.6 | 44.8 | 46.2 | 44.8 | 45.8 | 42.6 | 46.6 | 46.8 | 43.0 |
| OBQA · acc | 37.6 | 36.4 | 38.8 | 39.6 | 33.6 | 37.4 | 33.8 | 35.2 | 32.2 | 37.6 | 29.8 | 37.6 | 37.2 | 32.4 |
| PIQA · acc_norm | 84.9 | 85.3 | 85.1 | 85.5 | 81.7 | 85.7 | 81.1 | 83.7 | 80.3 | 83.2 | 81.0 | 84.8 | 85.0 | 79.2 |
| PIQA · acc | 83.2 | 83.5 | 84.3 | 84.2 | 80.9 | 84.5 | 81.0 | 82.7 | 80.4 | 81.9 | 80.5 | 83.1 | 83.2 | 77.9 |
| WinoG · acc | 68.5 | 84.6 | 86.0 | 83.5 | 78.8 | 83.7 | 78.5 | 73.7 | 74.3 | 81.6 | 74.0 | 84.1 | 79.6 | 65.5 |
| SIQA · acc | 42.8 | 56.8 | 51.2 | 52.8 | 52.7 | 54.9 | 52.5 | 54.5 | 54.8 | 55.4 | 50.2 | 51.4 | 47.7 | 44.7 |
| SIQA · acc_norm | 44.8 | 63.8 | 55.0 | 56.6 | 55.9 | 59.8 | 55.3 | 54.0 | 55.8 | 56.6 | 53.6 | 54.3 | 48.9 | 47.9 |
| TruthfulQA · acc | 85.8 | 68.1 | 54.8 | 54.4 | 54.1 | 50.9 | 45.8 | 67.5 | 61.4 | 60.6 | 55.1 | 53.1 | 55.4 | 50.3 |
| RACE-h · acc | 92.0 | 93.6 | 88.9 | 90.5 | 87.7 | 93.1 | 89.3 | 80.9 | 91.1 | 91.9 | 89.7 | 93.4 | 88.2 | 84.5 |

| 模型 | 大小 | CommonsenseQA<br>acc | CommonsenseQA<br>acc（并列均分） | ARC-Challenge<br>acc_norm | ARC-Challenge<br>acc（并列均分） | HellaSwag<br>acc_norm | OpenBookQA<br>acc_norm | OpenBookQA<br>acc | PIQA<br>acc_norm | PIQA<br>acc | WinoGrande<br>acc | Social IQa<br>acc | Social IQa<br>acc_norm | TruthfulQA<br>acc | RACE-high<br>acc | RACE-high<br>acc（并列均分） |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 89.3 | 89.3 | 97.1 | 97.1 | 89.8 | 50.6 | 38.8 | 85.1 | 84.3 | 86.0 | 51.2 | 55.0 | 54.8 | 88.9 | 88.9 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 89.2 | 89.2 | 96.4 | 96.4 | 89.3 | 50.2 | 39.6 | 85.5 | 84.2 | 83.5 | 52.8 | 56.6 | 54.4 | 90.5 | 90.5 |
| Qwen3-30B-A3B-Base | 30B-A3B | 87.0 | 87.0 | 94.1 | 94.1 | 83.1 | 44.8 | 33.8 | 81.1 | 81.0 | 78.5 | 52.5 | 55.3 | 45.8 | 89.3 | 89.3 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 86.8 | 86.8 | 95.1 | 95.1 | 79.9 | 44.8 | 32.2 | 80.3 | 80.4 | 74.3 | 54.8 | 55.8 | 61.4 | 91.1 | 91.1 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 86.4 | 86.3 | 95.0 | 95.0 | 78.7 | 42.6 | 29.8 | 81.0 | 80.5 | 74.0 | 50.2 | 53.6 | 55.1 | 89.7 | 89.7 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 86.8 | 86.8 | 96.2 | 96.2 | 86.7 | 45.8 | 37.6 | 83.2 | 81.9 | 81.6 | 55.4 | 56.6 | 60.6 | 91.9 | 91.9 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 85.4 | 85.4 | 95.9 | 95.9 | 88.9 | 46.6 | 37.6 | 84.8 | 83.1 | 84.1 | 51.4 | 54.3 | 53.1 | 93.4 | 93.4 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 93.3 | 93.3 | 98.0 | 98.0 | 92.1 | 48.4 | 36.4 | 85.3 | 83.5 | 84.6 | 56.8 | 63.8 | 68.1 | 93.6 | 93.6 |
| Hy3-preview-Base | 295B-A21B | 87.3 | 87.3 | 96.6 | 96.6 | 88.4 | 48.6 | 37.4 | 85.7 | 84.5 | 83.7 | 54.9 | 59.8 | 50.9 | 93.1 | 93.1 |
| Mimi S | 30B-A3B | 80.4 | 80.5 | 92.5 | 92.5 | 85.5 | 46.8 | 37.2 | 85.0 | 83.2 | 79.6 | 47.7 | 48.9 | 55.4 | 88.2 | 88.2 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 86.9 | 86.9 | 97.4 | 97.4 | 89.0 | 46.2 | 35.2 | 83.7 | 82.7 | 73.7 | 54.5 | 54.0 | 67.5 | 80.9 | 80.9 |
| Qwen3.8-27B 后训练 | 27B | 87.9 | 88.0 | 95.8 | 95.9 | 76.0 | 46.4 | 33.6 | 81.7 | 80.9 | 78.8 | 52.7 | 55.9 | 54.1 | 87.7 | 87.9 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 95.9 | 95.9 | 99.6 | 99.6 | 89.8 | 47.0 | 37.6 | 84.9 | 83.2 | 68.5 | 42.8 | 44.8 | 85.8 | 92.0 | 92.0 |
| Flint 后训练 | 40B-A2.5B | 71.3 | 71.3 | 77.3 | 77.3 | 72.0 | 43.0 | 32.4 | 79.2 | 77.9 | 65.5 | 44.7 | 47.9 | 50.3 | 84.5 | 84.5 |

**〔视图：知识考试〕**

知识考试多选题，按选项字母的概率打分

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 线 | MMLU · acc 总分 | MMLU · acc STEM | MMLU-Redux · acc | G-MMLU-zh · acc | INCLUDE-zh · acc |
|---|---|---|---|---|---|
| ERNIE-5.5-Flash-Base (FP8) | 90.8 | 95.5 | 94.7 | 88.5 | 88.6 |
| Qwen3.8-Max (FP8) | 89.4 | 91.7 | 92.4 | 88.0 | 88.6 |
| MiMo-V2.5-Pro-Base | 89.2 | 92.8 | 92.4 | 87.2 | 88.8 |
| DeepSeek-V4-Flash-Base | 88.7 | 90.6 | 91.5 | 87.8 | 89.7 |
| MiMo-V2.6-Pro-RL | 88.7 | 91.2 | 92.3 | 85.0 | 88.3 |
| Hy3-preview-Base | 86.9 | 87.2 | 89.9 | 85.8 | 89.4 |
| Qwen3-235B-A22B (2504) | 86.3 | 88.4 | 89.4 | 85.0 | 89.0 |
| Qwen3.8-Flash-Next (FP8) | 86.3 | 86.0 | 88.9 | 82.8 | 86.6 |
| Qwen3.8-27B | 82.5 | 81.7 | 85.6 | 78.8 | 78.2 |
| Qwen3-30B-A3B-Instruct-2507 | 82.0 | 82.9 | 85.5 | 76.8 | 84.2 |
| Qwen3-30B-A3B-Base | 80.9 | 83.9 | 85.4 | 77.5 | 87.0 |
| Qwen3-30B-A3B-Thinking-2507 | 80.9 | 81.8 | 85.0 | 74.8 | 82.4 |
| Mimi S | 78.8 | 76.3 | 81.4 | 74.0 | 62.8 |
| Flint | 53.1 | 52.5 | 56.5 | 53.0 | 38.5 |

| 模型 | 大小 | MMLU<br>acc 总分 | MMLU<br>acc 总分（并列均分） | MMLU<br>acc STEM | MMLU<br>acc STEM（并列均分） | MMLU-Redux<br>acc | MMLU-Redux<br>acc（并列均分） | Global-MMLU-zh<br>acc | Global-MMLU-zh<br>acc（并列均分） | INCLUDE-zh<br>acc | INCLUDE-zh<br>acc（并列均分） |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 89.2 | 89.2 | 92.8 | 92.8 | 92.4 | 92.4 | 87.2 | 87.2 | 88.8 | 88.8 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 88.7 | 88.7 | 91.2 | 91.2 | 92.3 | 92.3 | 85.0 | 85.0 | 88.3 | 88.3 |
| Qwen3-30B-A3B-Base | 30B-A3B | 80.9 | 80.9 | 83.9 | 83.9 | 85.4 | 85.4 | 77.5 | 77.5 | 87.0 | 87.0 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 82.0 | 82.0 | 82.9 | 83.0 | 85.5 | 85.5 | 76.8 | 76.8 | 84.2 | 84.2 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 80.9 | 80.9 | 81.8 | 81.8 | 85.0 | 85.0 | 74.8 | 74.8 | 82.4 | 82.4 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 86.3 | 86.3 | 88.4 | 88.4 | 89.4 | 89.4 | 85.0 | 85.0 | 89.0 | 88.9 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 88.7 | 88.7 | 90.6 | 90.6 | 91.5 | 91.5 | 87.8 | 87.8 | 89.7 | 89.7 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 90.8 | 90.8 | 95.5 | 95.5 | 94.7 | 94.7 | 88.5 | 88.5 | 88.6 | 88.6 |
| Hy3-preview-Base | 295B-A21B | 86.9 | 86.9 | 87.2 | 87.1 | 89.9 | 89.9 | 85.8 | 85.8 | 89.4 | 89.4 |
| Mimi S | 30B-A3B | 78.8 | 78.8 | 76.3 | 76.3 | 81.4 | 81.4 | 74.0 | 74.0 | 62.8 | 62.8 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 86.3 | 86.3 | 86.0 | 85.9 | 88.9 | 88.9 | 82.8 | 82.8 | 86.6 | 86.6 |
| Qwen3.8-27B 后训练 | 27B | 82.5 | 82.6 | 81.7 | 81.9 | 85.6 | 85.7 | 78.8 | 78.6 | 78.2 | 78.0 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 89.4 | 89.4 | 91.7 | 91.6 | 92.4 | 92.5 | 88.0 | 88.1 | 88.6 | 88.6 |
| Flint 后训练 | 40B-A2.5B | 53.1 | 53.1 | 52.5 | 52.5 | 56.5 | 56.5 | 53.0 | 53.0 | 38.5 | 38.5 |

**〔视图：代码〕**

生成代码并执行打分

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 线 | MBPP · pass@1 | MBPP · pass@32 | HumanEval · pass@1 | HumanEval · pass@32 | LCB greedy · pass@1 | LCB 采样 · pass@1 | LCB 采样 · pass@32 |
|---|---|---|---|---|---|---|---|
| ERNIE-5.5-Flash-Base (FP8) | 99.1 | 100.0 | 92.3 | 99.4 | 55.5 | 54.6 | 75.4 |
| MiMo-V2.5-Pro-Base | 89.8 | 96.9 | 70.2 | 97.6 | 45.0 | 46.1 | 64.5 |
| Qwen3.8-Max (FP8) | 86.2 | 97.3 | 83.7 | 95.1 | 51.3 | 51.7 | 70.0 |
| Qwen3.8-Flash-Next (FP8) | 85.5 | 96.5 | 86.7 | 96.3 | 40.6 | 37.7 | 66.2 |
| MiMo-V2.6-Pro-RL | 84.4 | 96.5 | 80.9 | 97.0 | 49.7 | 49.9 | 70.0 |
| Qwen3-235B-A22B (2504) | 83.9 | 94.6 | 80.6 | 92.7 | 37.8 | 36.7 | 56.5 |
| Qwen3-30B-A3B-Instruct-2507 | 83.6 | 91.4 | 82.3 | 90.9 | 46.1 | 45.5 | 59.4 |
| Hy3-preview-Base | 81.7 | 96.5 | 67.0 | 89.0 | 47.5 | 47.6 | 65.9 |
| Qwen3-30B-A3B-Thinking-2507 | 80.8 | 92.6 | 71.7 | 87.2 | 25.5 | 24.8 | 33.6 |
| Mimi S | 79.3 | 93.4 | 80.5 | 93.9 | 35.3 | 34.4 | 52.7 |
| Qwen3-30B-A3B-Base | 78.6 | 94.9 | 69.5 | 86.6 | 36.1 | 35.8 | 51.7 |
| DeepSeek-V4-Flash-Base | 75.7 | 93.8 | 57.4 | 83.5 | 46.5 | 46.6 | 63.7 |
| Qwen3.8-27B | 63.0 | 92.2 | 79.2 | 91.5 | 40.4 | 41.0 | 61.8 |
| Flint | 51.8 | 84.0 | 62.1 | 86.0 | 4.4 | 4.1 | 15.8 |

| 模型 | 大小 | MBPP<br>pass@1 | MBPP<br>pass@32 | HumanEval<br>pass@1 | HumanEval<br>pass@32 | LiveCodeBench greedy<br>pass@1 | LiveCodeBench 采样<br>pass@1 | LiveCodeBench 采样<br>pass@32 |
|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 89.8 | 96.9 | 70.2 | 97.6 | 45.0 | 46.1 | 64.5 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 84.4 | 96.5 | 80.9 | 97.0 | 49.7 | 49.9 | 70.0 |
| Qwen3-30B-A3B-Base | 30B-A3B | 78.6 | 94.9 | 69.5 | 86.6 | 36.1 | 35.8 | 51.7 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 83.6 | 91.4 | 82.3 | 90.9 | 46.1 | 45.5 | 59.4 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 80.8 | 92.6 | 71.7 | 87.2 | 25.5 | 24.8 | 33.6 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 83.9 | 94.6 | 80.6 | 92.7 | 37.8 | 36.7 | 56.5 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 75.7 | 93.8 | 57.4 | 83.5 | 46.5 | 46.6 | 63.7 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 99.1 | 100.0 | 92.3 | 99.4 | 55.5 | 54.6 | 75.4 |
| Hy3-preview-Base | 295B-A21B | 81.7 | 96.5 | 67.0 | 89.0 | 47.5 | 47.6 | 65.9 |
| Mimi S | 30B-A3B | 79.3 | 93.4 | 80.5 | 93.9 | 35.3 | 34.4 | 52.7 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 85.5 | 96.5 | 86.7 | 96.3 | 40.6 | 37.7 | 66.2 |
| Qwen3.8-27B 后训练 | 27B | 63.0 | 92.2 | 79.2 | 91.5 | 40.4 | 41.0 | 61.8 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 86.2 | 97.3 | 83.7 | 95.1 | 51.3 | 51.7 | 70.0 |
| Flint 后训练 | 40B-A2.5B | 51.8 | 84.0 | 62.1 | 86.0 | 4.4 | 4.1 | 15.8 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：综合考试〕**

生成作答（CoT），抽取最终选项 / 答案比对

**MMLU-Pro · AGIEval**

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 线 | MMLU-Pro · EM（官方） | MMLU-Pro · EM（未作答算错） | AGIEval-en · EM 宏平均（官方） | AGIEval-en · EM 宏平均（无兜底） | AGIEval-en · EM（按题数加权） |
|---|---|---|---|---|---|
| Qwen3.8-Max (FP8) | 79.4 | 79.4 | 75.4 | 75.4 | 73.4 |
| Hy3-preview-Base | 78.2 | 78.1 | 72.1 | 72.1 | 69.9 |
| Qwen3-30B-A3B-Instruct-2507 | 74.5 | 74.4 | 74.5 | 74.2 | 74.6 |
| Qwen3-235B-A22B (2504) | 74.1 | 74.0 | 78.6 | 78.3 | 77.8 |
| Qwen3-30B-A3B-Thinking-2507 | 72.2 | 72.2 | 74.4 | 74.0 | 74.1 |
| ERNIE-5.5-Flash-Base (FP8) | 71.3 | 70.9 | 74.9 | 74.8 | 71.6 |
| Qwen3.8-Flash-Next (FP8) | 71.1 | 69.2 | 66.2 | 64.1 | 66.8 |
| Mimi S | 67.1 | 67.0 | 62.2 | 61.8 | 61.8 |
| Qwen3.8-27B | 66.5 | 64.4 | 60.5 | 57.5 | 56.1 |
| DeepSeek-V4-Flash-Base | 66.1 | 66.0 | 71.1 | 71.0 | 68.1 |
| Qwen3-30B-A3B-Base | 61.7 | 61.6 | 65.6 | 65.3 | 64.1 |
| Flint | 60.4 | 60.3 | · | · | · |
| MiMo-V2.6-Pro-RL | · | · | 69.0 | 68.8 | 65.6 |
| MiMo-V2.5-Pro-Base | · | · | 67.8 | 67.5 | 64.3 |

| 模型 | 大小 | MMLU-Pro<br>EM（官方） | MMLU-Pro<br>EM（未作答算错） | MMLU-Pro<br>未作答率 | AGIEval-en<br>EM 宏平均（官方） | AGIEval-en<br>EM 宏平均（无兜底） | AGIEval-en<br>EM（按题数加权） |
|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | - | - | 80.9 | 67.8 | 67.5 | 64.3 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | - | - | 42.8 | 69.0 | 68.8 | 65.6 |
| Qwen3-30B-A3B-Base | 30B-A3B | 61.7 | 61.6 | 0.8 | 65.6 | 65.3 | 64.1 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 74.5 | 74.4 | 1.0 | 74.5 | 74.2 | 74.6 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 72.2 | 72.2 | 0.3 | 74.4 | 74.0 | 74.1 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 74.1 | 74.0 | 0.4 | 78.6 | 78.3 | 77.8 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 66.1 | 66.0 | 1.7 | 71.1 | 71.0 | 68.1 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 71.3 | 70.9 | 3.6 | 74.9 | 74.8 | 71.6 |
| Hy3-preview-Base | 295B-A21B | 78.2 | 78.1 | 0.6 | 72.1 | 72.1 | 69.9 |
| Mimi S | 30B-A3B | 67.1 | 67.0 | 0.4 | 62.2 | 61.8 | 61.8 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 71.1 | 69.2 | 18.5 | 66.2 | 64.1 | 66.8 |
| Qwen3.8-27B 后训练 | 27B | 66.5 | 64.4 | 17.8 | 60.5 | 57.5 | 56.1 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 79.4 | 79.4 | 0.4 | 75.4 | 75.4 | 73.4 |
| Flint 后训练 | 40B-A2.5B | 60.4 | 60.3 | 1.1 | - | - | - |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**GPQA · SuperGPQA · MGSM**

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 线 | GPQA-D greedy · EM | GPQA-D 采样 · pass@1 | GPQA-D 采样 · 多数票 | SuperGPQA · EM | MGSM-zh · EM |
|---|---|---|---|---|---|
| Qwen3.8-Flash-Next (FP8) | 66.8 | 62.5 | 82.3 | 37.9 | · |
| MiMo-V2.6-Pro-RL | 62.8 | 59.0 | 75.1 | 42.2 | 88.0 |
| MiMo-V2.5-Pro-Base | 57.7 | 58.6 | 75.2 | 7.0 | 86.8 |
| Qwen3-235B-A22B (2504) | 56.1 | 56.7 | 66.6 | 45.8 | 91.6 |
| ERNIE-5.5-Flash-Base (FP8) | 55.1 | 49.1 | 65.8 | 51.1 | 90.0 |
| Qwen3.8-27B | 54.6 | 52.1 | 74.4 | 24.7 | 88.0 |
| Qwen3.8-Max (FP8) | 50.5 | 56.9 | 70.7 | 54.2 | 88.0 |
| Qwen3-30B-A3B-Thinking-2507 | 50.0 | 47.3 | 64.2 | 39.8 | 87.6 |
| Qwen3-30B-A3B-Instruct-2507 | 49.5 | 50.2 | 65.7 | 43.1 | 88.8 |
| Hy3-preview-Base | 41.8 | 44.6 | 53.6 | 46.1 | 87.2 |
| DeepSeek-V4-Flash-Base | 40.3 | 46.1 | 58.5 | 45.1 | 86.4 |
| Qwen3-30B-A3B-Base | 38.3 | 33.5 | 41.3 | 35.2 | 82.8 |
| Mimi S | 37.2 | 38.2 | 49.2 | 35.5 | 81.6 |
| Flint | 24.0 | 33.5 | 47.2 | 29.4 | 72.8 |

| 模型 | 大小 | GPQA-Diamond greedy<br>EM | GPQA-Diamond 采样<br>pass@1 | GPQA-Diamond 采样<br>多数票 | SuperGPQA<br>EM | MGSM-zh<br>EM |
|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 57.7 | 58.6 | 75.2 | 7.0 | 86.8 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 62.8 | 59.0 | 75.1 | 42.2 | 88.0 |
| Qwen3-30B-A3B-Base | 30B-A3B | 38.3 | 33.5 | 41.3 | 35.2 | 82.8 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 49.5 | 50.2 | 65.7 | 43.1 | 88.8 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 50.0 | 47.3 | 64.2 | 39.8 | 87.6 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 56.1 | 56.7 | 66.6 | 45.8 | 91.6 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 40.3 | 46.1 | 58.5 | 45.1 | 86.4 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 55.1 | 49.1 | 65.8 | 51.1 | 90.0 |
| Hy3-preview-Base | 295B-A21B | 41.8 | 44.6 | 53.6 | 46.1 | 87.2 |
| Mimi S | 30B-A3B | 37.2 | 38.2 | 49.2 | 35.5 | 81.6 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 66.8 | 62.5 | 82.3 | 37.9 | - |
| Qwen3.8-27B 后训练 | 27B | 54.6 | 52.1 | 74.4 | 24.7 | 88.0 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 50.5 | 56.9 | 70.7 | 54.2 | 88.0 |
| Flint 后训练 | 40B-A2.5B | 24.0 | 33.5 | 47.2 | 29.4 | 72.8 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：数学〕**

生成解答，比对最终答案

蓝色系：Qwen3.8 — Qwen3.8-27B / Qwen3.8-Flash-Next (FP8) / Qwen3.8-Max (FP8)（由浅到深，按模型大小）

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 横轴 | Qwen3.8-Flash-Next (FP8) | Qwen3.8-27B | Qwen3-30B-A3B-Thinking-2507 | Qwen3-30B-A3B-Instruct-2507 | Qwen3-235B-A22B (2504) | MiMo-V2.6-Pro-RL | Mimi S | Hy3-preview-Base | ERNIE-5.5-Flash-Base (FP8) | Qwen3.8-Max (FP8) | Qwen3-30B-A3B-Base | MiMo-V2.5-Pro-Base | DeepSeek-V4-Flash-Base | Flint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GSM8K NeMo 提示 · EM | 96.1 | 95.9 | 95.1 | 94.6 | 94.0 | 91.5 | 91.4 | 90.2 | 89.8 | 89.5 | 88.9 | 88.7 | 86.7 | 79.8 |
| GSM8K Wei 提示 · EM strict | 79.2 | 95.5 | 93.3 | 87.3 | 86.1 | 81.8 | 88.1 | 82.4 | 88.1 | 88.3 | 82.9 | 82.9 | 84.2 | 80.9 |
| GSM8K Wei 提示 · EM flexible | 79.4 | 95.5 | 93.4 | 91.2 | 93.9 | 87.3 | 88.1 | 86.2 | 90.8 | 95.1 | 88.8 | 89.3 | 84.8 | 78.8 |
| Minerva · EM | 92.4 | 86.9 | 86.4 | 88.0 | 84.9 | 68.3 | 83.6 | 78.6 | 70.9 | 86.2 | 63.2 | 63.0 | 60.6 | 46.8 |
| Minerva · EM（Hendrycks） | 21.9 | 70.0 | 64.8 | 74.9 | 74.7 | 63.0 | 79.4 | 68.1 | 64.6 | 74.6 | 57.8 | 60.0 | 56.9 | 40.5 |
| MATH-500 · pass@1 | 87.3 | 84.7 | 83.4 | 87.4 | 84.9 | 64.0 | 81.3 | 73.6 | 69.5 | 83.6 | 58.6 | 54.5 | 54.9 | 48.9 |
| MATH-500 · pass@32 | 99.2 | 99.2 | 97.2 | 98.8 | 99.2 | 98.4 | 98.0 | 98.6 | 97.8 | 100.0 | 93.8 | 97.8 | 95.2 | 97.4 |
| AIME 24 · pass@1 | 54.9 | 46.4 | 24.5 | 41.1 | 32.5 | 17.9 | 20.3 | 26.9 | 10.0 | 32.5 | 4.0 | 7.7 | 2.4 | 20.5 |
| AIME 24 · pass@32 | 86.7 | 86.7 | 63.3 | 73.3 | 70.0 | 73.3 | 56.7 | 73.3 | 60.0 | 90.0 | 40.0 | 53.3 | 33.3 | 73.3 |
| AIME 25 · pass@1 | 44.1 | 37.5 | 19.0 | 28.3 | 23.6 | 9.6 | 14.3 | 20.7 | 4.6 | 23.8 | 2.2 | 2.3 | 0.9 | 15.2 |
| AIME 25 · pass@32 | 73.3 | 76.7 | 40.0 | 56.7 | 63.3 | 63.3 | 46.7 | 66.7 | 46.7 | 80.0 | 26.7 | 26.7 | 20.0 | 63.3 |
| HMMT 25 · pass@1 | 23.6 | 23.2 | 8.4 | 11.6 | 9.2 | 5.4 | 6.2 | 10.5 | 1.0 | 21.9 | 0.3 | 1.7 | 0.4 | 6.5 |
| HMMT 25 · pass@32 | 70.0 | 70.0 | 16.7 | 40.0 | 36.7 | 56.7 | 23.3 | 50.0 | 16.7 | 80.0 | 6.7 | 26.7 | 13.3 | 36.7 |

| 模型 | 大小 | GSM8K NeMo 提示<br>EM | GSM8K Wei 提示<br>EM strict | GSM8K Wei 提示<br>EM flexible | Minerva MATH<br>EM | Minerva MATH<br>EM（Hendrycks） | MATH-500<br>pass@1 | MATH-500<br>pass@32 | AIME 2024<br>pass@1 | AIME 2024<br>pass@32 | AIME 2025<br>pass@1 | AIME 2025<br>pass@32 | HMMT Feb 2025<br>pass@1 | HMMT Feb 2025<br>pass@32 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 88.7 | 82.9 | 89.3 | 63.0 | 60.0 | 54.5 | 97.8 | 7.7 | 53.3 | 2.3 | 26.7 | 1.7 | 26.7 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 91.5 | 81.8 | 87.3 | 68.3 | 63.0 | 64.0 | 98.4 | 17.9 | 73.3 | 9.6 | 63.3 | 5.4 | 56.7 |
| Qwen3-30B-A3B-Base | 30B-A3B | 88.9 | 82.9 | 88.8 | 63.2 | 57.8 | 58.6 | 93.8 | 4.0 | 40.0 | 2.2 | 26.7 | 0.3 | 6.7 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 94.6 | 87.3 | 91.2 | 88.0 | 74.9 | 87.4 | 98.8 | 41.1 | 73.3 | 28.3 | 56.7 | 11.6 | 40.0 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 95.1 | 93.3 | 93.4 | 86.4 | 64.8 | 83.4 | 97.2 | 24.5 | 63.3 | 19.0 | 40.0 | 8.4 | 16.7 |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 94.0 | 86.1 | 93.9 | 84.9 | 74.7 | 84.9 | 99.2 | 32.5 | 70.0 | 23.6 | 63.3 | 9.2 | 36.7 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 86.7 | 84.2 | 84.8 | 60.6 | 56.9 | 54.9 | 95.2 | 2.4 | 33.3 | 0.9 | 20.0 | 0.4 | 13.3 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 89.8 | 88.1 | 90.8 | 70.9 | 64.6 | 69.5 | 97.8 | 10.0 | 60.0 | 4.6 | 46.7 | 1.0 | 16.7 |
| Hy3-preview-Base | 295B-A21B | 90.2 | 82.4 | 86.2 | 78.6 | 68.1 | 73.6 | 98.6 | 26.9 | 73.3 | 20.7 | 66.7 | 10.5 | 50.0 |
| Mimi S | 30B-A3B | 91.4 | 88.1 | 88.1 | 83.6 | 79.4 | 81.3 | 98.0 | 20.3 | 56.7 | 14.3 | 46.7 | 6.2 | 23.3 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | 96.1 | 79.2 | 79.4 | 92.4 | 21.9 | 87.3 | 99.2 | 54.9 | 86.7 | 44.1 | 73.3 | 23.6 | 70.0 |
| Qwen3.8-27B 后训练 | 27B | 95.9 | 95.5 | 95.5 | 86.9 | 70.0 | 84.7 | 99.2 | 46.4 | 86.7 | 37.5 | 76.7 | 23.2 | 70.0 |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 89.5 | 88.3 | 95.1 | 86.2 | 74.6 | 83.6 | 100.0 | 32.5 | 90.0 | 23.8 | 80.0 | 21.9 | 80.0 |
| Flint 后训练 | 40B-A2.5B | 79.8 | 80.9 | 78.8 | 46.8 | 40.5 | 48.9 | 97.4 | 20.5 | 73.3 | 15.2 | 63.3 | 6.5 | 36.7 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。

**〔视图：事实问答 · 知识〕**

事实问答：短答案生成，取回答的第一行比对；知识：LLM 裁判判对错

蓝色系：Qwen3.8 — Qwen3.8-Max (FP8)

橙色系：Qwen3 — Qwen3-30B-A3B-Base / Qwen3-30B-A3B-Instruct-2507 / Qwen3-30B-A3B-Thinking-2507 / Qwen3-235B-A22B (2504)（由浅到深，按模型大小）

青绿色系：MiMo — MiMo-V2.5-Pro-Base / MiMo-V2.6-Pro-RL（由浅到深）

黄色：DeepSeek-V4-Flash-Base

：· — ERNIE-5.5-Flash-Base (FP8) / Hy3-preview-Base / Mimi S / Flint

| 横轴 | ERNIE-5.5-Flash-Base (FP8) | DeepSeek-V4-Flash-Base | MiMo-V2.5-Pro-Base | Qwen3.8-Max (FP8) | MiMo-V2.6-Pro-RL | Hy3-preview-Base | Mimi S | Qwen3-235B-A22B (2504) | Qwen3-30B-A3B-Base | Qwen3-30B-A3B-Instruct-2507 | Qwen3-30B-A3B-Thinking-2507 | Flint |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TriviaQA · EM | 89.4 | 86.1 | 84.8 | 84.4 | 83.2 | 83.0 | 79.0 | 77.0 | 69.6 | 68.1 | 68.0 | 49.8 |
| TriviaQA · EM（Wiki 子集） | 90.6 | 87.5 | 86.2 | 85.9 | 84.4 | 84.6 | 81.4 | 79.0 | 71.9 | 70.9 | 70.7 | 52.5 |
| PopQA · acc（子串，官方） | 54.7 | 51.9 | 55.4 | 54.0 | 51.9 | 51.6 | 37.5 | 36.0 | 28.7 | 30.1 | 28.8 | 19.4 |
| PopQA · EM | 54.5 | 51.5 | 55.1 | 53.7 | 51.6 | 51.2 | 37.0 | 35.5 | 28.3 | 29.0 | 28.3 | 19.0 |
| NQ · EM | 54.8 | 44.9 | 48.2 | · | 46.8 | 46.5 | 38.2 | 34.4 | 33.1 | 28.5 | 28.4 | 18.9 |
| SimpleQA · F1 | 29.8 | 23.2 | 27.7 | · | 20.9 | 20.7 | 8.5 | 8.6 | 6.2 | 16.5 | · | 3.2 |
| SimpleQA · correct | 29.7 | 19.9 | 27.7 | · | 20.6 | 19.8 | 8.5 | 8.5 | 6.1 | 16.5 | · | 3.1 |
| SimpleQA-V · 裁判准确率 | 29.7 | 23.9 | 28.6 | · | 21.4 | 22.2 | 9.5 | 10.6 | 6.8 | 18.2 | · | 4.0 |
| FACTS · 裁判准确率 | 33.6 | 23.5 | 37.0 | · | 26.5 | 33.4 | 10.3 | 5.4 | 3.5 | 3.6 | · | 1.6 |

| 模型 | 大小 | TriviaQA<br>EM | TriviaQA<br>EM（Wiki 子集） | PopQA<br>acc（子串，官方） | PopQA<br>EM | Natural Questions<br>EM | SimpleQA<br>F1 | SimpleQA<br>correct | SimpleQA<br>not_attempted | SimpleQA-Verified<br>裁判准确率 | FACTS-parametric<br>裁判准确率 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MiMo-V2.5-Pro-Base | 1.02T-A42B | 84.8 | 86.2 | 55.4 | 55.1 | 48.2 | 27.7 | 27.7 | 0.1 | 28.6 | 37.0 |
| MiMo-V2.6-Pro-RL 后训练 | 1.02T-A42B | 83.2 | 84.4 | 51.9 | 51.6 | 46.8 | 20.9 | 20.6 | 2.8 | 21.4 | 26.5 |
| Qwen3-30B-A3B-Base | 30B-A3B | 69.6 | 71.9 | 28.7 | 28.3 | 33.1 | 6.2 | 6.1 | 0.1 | 6.8 | 3.5 |
| Qwen3-30B-A3B-Instruct-2507 后训练 | 30B-A3B | 68.1 | 70.9 | 30.1 | 29.0 | 28.5 | 16.5 | 16.5 | 0.1 | 18.2 | 3.6 |
| Qwen3-30B-A3B-Thinking-2507 后训练 | 30B-A3B | 68.0 | 70.7 | 28.8 | 28.3 | 28.4 | - | - | 24.5 | - | - |
| Qwen3-235B-A22B (2504) 后训练 | 235B-A22B | 77.0 | 79.0 | 36.0 | 35.5 | 34.4 | 8.6 | 8.5 | 3.1 | 10.6 | 5.4 |
| DeepSeek-V4-Flash-Base | 284B-A13B | 86.1 | 87.5 | 51.9 | 51.5 | 44.9 | 23.2 | 19.9 | 28.7 | 23.9 | 23.5 |
| ERNIE-5.5-Flash-Base (FP8) | 280B-A14B | 89.4 | 90.6 | 54.7 | 54.5 | 54.8 | 29.8 | 29.7 | 0.4 | 29.7 | 33.6 |
| Hy3-preview-Base | 295B-A21B | 83.0 | 84.6 | 51.6 | 51.2 | 46.5 | 20.7 | 19.8 | 8.9 | 22.2 | 33.4 |
| Mimi S | 30B-A3B | 79.0 | 81.4 | 37.5 | 37.0 | 38.2 | 8.5 | 8.5 | 0.1 | 9.5 | 10.3 |
| Qwen3.8-Flash-Next (FP8) 后训练 | 125B-A6B | - | - | - | - | - | - | - | 100.0 | - | - |
| Qwen3.8-27B 后训练 | 27B | - | - | - | - | - | - | - | 100.0 | - | - |
| Qwen3.8-Max (FP8) 后训练 | 2.4T-A95B | 84.4 | 85.9 | 54.0 | 53.7 | - | - | - | 99.6 | - | - |
| Flint 后训练 | 40B-A2.5B | 49.8 | 52.5 | 19.4 | 19.0 | 18.9 | 3.2 | 3.1 | 5.6 | 4.0 | 1.6 |

- = 没有有效分数（不是 0 分），悬停看原因：该任务有 ≥ 20% 的回答是空的（分数无效，已撤下；悬停看比例和原始分），或者还没出分。带虚线下划线的分数 = 空回答占 5–20%，分数保留，悬停看比例。未作答率 / not_attempted 是比例，不是分数，始终显示。


# Qwen3-MoE scaling ladder · 早期研究存档

ladder 研究的存档：doc-isolated 评测（9 个 decon suite，含 private_internal，dpl 指标定义）、老实验、LR 拟合、packed。59B 生产 run 的 val loss 和下游测评在主页面 qwen3_scaling_ladder_eval.html。数据生成于 2026-11-24 10:32

## 页签：doc-isolated

### 各验证集的 token 数

overall_tw 由这六类按 token 加权，所以 token 多的集合（uncheatable、pile_test）权重大；overall_macro 则六类等权。pile_10k（7.4M token）不进 overall，不画在图里。每个模型评测的 token 完全相同。

| 验证集 | split 数 | token | 占比 |
|---|---|---|---|
| val_v2 | 3 | 26.6M | 11.7% |
| uncheatable | 55 | 114.9M | 50.6% |
| codefresh | 30 | 19.0M | 8.4% |
| v3small | 8 | 2.8M | 1.2% |
| private_internal | 2 | 3.2M | 1.4% |
| pile_test | 16 | 60.4M | 26.6% |
| 合计 | 114 | 226.9M | 100% |

### 架构变化

#### 逐项叠加：每加一项，loss 降多少

全部是 CE、MuonH、650B 数据（corpus_v2）、seed 1，评测用 doc-isolated 8K 窗口。每一行比上一行多加一项：表里每一行列出全部设置，橙色底的格子 = 这一行相对上一行改了的地方；q0–q3 列 = 累计（这一行 − 第一行 OPT_MUONH，负数 = 更好），相邻两行之差就是这一项的效果。图的画法和优化器对比相同：横轴是激活参数（不含 embedding，对数坐标），纵轴是相对 MuonH 老 LR 的 Δloss，一条线一行，颜色和表里每行前的方块相同（每条线 = 叠到这一行为止的累计效果）。

**〔指标：overall_tsqw〕**

| Change ID | LR | Router | 注意力（SWA / 位置编码 / sink） | MoE 层 | Latent MoE | 第 0 层 | 训练长度 / 文档 mask | 训练量 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `OPT_MUONH` | ArchScale 原版：0.016 · (L/8)^−0.5 · (T/10.4B)^−0.32 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | 2.1829 | 1.9094 | 1.7453 | 1.6314 |
| `MUONH_FIT` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0050 | -0.0110 | -0.0173 | -0.0163 |
| `MUONH_FIT_DSV3` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0027 | -0.0134 | -0.0155 | -0.0146 |
| `MUONH_FIT_DSV3_SWS` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0171 | -0.0197 | -0.0237 | -0.0241 |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0356 | -0.0465 | -0.0496 | -0.0490 |
| `PROD1_DPSK` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0375 | -0.0527 | -0.0567 | -0.0560 |
| `PROD1_DPSK_LATENT2` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 256 选 16（expert 在 d 维上，每个半大）+ 1 shared；routed scaling 2.5；总参数同上一行 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0466 | -0.0667 | -0.0759 | -0.0747 |
| `PROD1_DPSK_LATENT2_E2X` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 512 选 16 + 1 shared；routed scaling 2.5；routed 参数 ×2 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0832 | -0.1022 | -0.1024 | -0.0990 |

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_DSV3 | -0.0027 | -0.0134 | -0.0155 | -0.0146 |
| MUONH_FIT | -0.0050 | -0.0110 | -0.0173 | -0.0163 |
| MUONH_FIT_DSV3_SWS | -0.0171 | -0.0197 | -0.0237 | -0.0241 |
| MUONH_FIT_DSV3_SWS_SHARED_RS2P5 | -0.0356 | -0.0465 | -0.0496 | -0.0490 |
| PROD1_DPSK | -0.0375 | -0.0527 | -0.0567 | -0.0560 |
| PROD1_DPSK_LATENT2 | -0.0466 | -0.0667 | -0.0759 | -0.0747 |
| PROD1_DPSK_LATENT2_E2X | -0.0832 | -0.1022 | -0.1024 | -0.0990 |

**〔指标：overall_tw〕**

| Change ID | LR | Router | 注意力（SWA / 位置编码 / sink） | MoE 层 | Latent MoE | 第 0 层 | 训练长度 / 文档 mask | 训练量 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `OPT_MUONH` | ArchScale 原版：0.016 · (L/8)^−0.5 · (T/10.4B)^−0.32 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | 2.1728 | 1.8960 | 1.7285 | 1.6120 |
| `MUONH_FIT` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0047 | -0.0109 | -0.0176 | -0.0171 |
| `MUONH_FIT_DSV3` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0029 | -0.0137 | -0.0157 | -0.0150 |
| `MUONH_FIT_DSV3_SWS` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0167 | -0.0197 | -0.0242 | -0.0247 |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0349 | -0.0468 | -0.0506 | -0.0507 |
| `PROD1_DPSK` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0367 | -0.0537 | -0.0580 | -0.0577 |
| `PROD1_DPSK_LATENT2` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 256 选 16（expert 在 d 维上，每个半大）+ 1 shared；routed scaling 2.5；总参数同上一行 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0463 | -0.0676 | -0.0779 | -0.0771 |
| `PROD1_DPSK_LATENT2_E2X` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 512 选 16 + 1 shared；routed scaling 2.5；routed 参数 ×2 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0829 | -0.1039 | -0.1044 | -0.1017 |

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_DSV3 | -0.0029 | -0.0137 | -0.0157 | -0.0150 |
| MUONH_FIT | -0.0047 | -0.0109 | -0.0176 | -0.0171 |
| MUONH_FIT_DSV3_SWS | -0.0167 | -0.0197 | -0.0242 | -0.0247 |
| MUONH_FIT_DSV3_SWS_SHARED_RS2P5 | -0.0349 | -0.0468 | -0.0506 | -0.0507 |
| PROD1_DPSK | -0.0367 | -0.0537 | -0.0580 | -0.0577 |
| PROD1_DPSK_LATENT2 | -0.0463 | -0.0676 | -0.0779 | -0.0771 |
| PROD1_DPSK_LATENT2_E2X | -0.0829 | -0.1039 | -0.1044 | -0.1017 |

**〔指标：overall_macro〕**

| Change ID | LR | Router | 注意力（SWA / 位置编码 / sink） | MoE 层 | Latent MoE | 第 0 层 | 训练长度 / 文档 mask | 训练量 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `OPT_MUONH` | ArchScale 原版：0.016 · (L/8)^−0.5 · (T/10.4B)^−0.32 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | 2.2383 | 1.9692 | 1.8100 | 1.7002 |
| `MUONH_FIT` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0060 | -0.0109 | -0.0174 | -0.0163 |
| `MUONH_FIT_DSV3` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0029 | -0.0132 | -0.0155 | -0.0146 |
| `MUONH_FIT_DSV3_SWS` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0174 | -0.0200 | -0.0235 | -0.0242 |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0367 | -0.0463 | -0.0490 | -0.0481 |
| `PROD1_DPSK` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0381 | -0.0517 | -0.0558 | -0.0552 |
| `PROD1_DPSK_LATENT2` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 256 选 16（expert 在 d 维上，每个半大）+ 1 shared；routed scaling 2.5；总参数同上一行 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0475 | -0.0658 | -0.0742 | -0.0733 |
| `PROD1_DPSK_LATENT2_E2X` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 512 选 16 + 1 shared；routed scaling 2.5；routed 参数 ×2 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0833 | -0.0995 | -0.0998 | -0.0966 |

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_DSV3 | -0.0029 | -0.0132 | -0.0155 | -0.0146 |
| MUONH_FIT | -0.0060 | -0.0109 | -0.0174 | -0.0163 |
| MUONH_FIT_DSV3_SWS | -0.0174 | -0.0200 | -0.0235 | -0.0242 |
| MUONH_FIT_DSV3_SWS_SHARED_RS2P5 | -0.0367 | -0.0463 | -0.0490 | -0.0481 |
| PROD1_DPSK | -0.0381 | -0.0517 | -0.0558 | -0.0552 |
| PROD1_DPSK_LATENT2 | -0.0475 | -0.0658 | -0.0742 | -0.0733 |
| PROD1_DPSK_LATENT2_E2X | -0.0833 | -0.0995 | -0.0998 | -0.0966 |

**〔指标：val_v2〕**

| Change ID | LR | Router | 注意力（SWA / 位置编码 / sink） | MoE 层 | Latent MoE | 第 0 层 | 训练长度 / 文档 mask | 训练量 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `OPT_MUONH` | ArchScale 原版：0.016 · (L/8)^−0.5 · (T/10.4B)^−0.32 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | 1.7580 | 1.5419 | 1.4141 | 1.3266 |
| `MUONH_FIT` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0031 | -0.0078 | -0.0116 | -0.0100 |
| `MUONH_FIT_DSV3` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0013 | -0.0101 | -0.0111 | -0.0097 |
| `MUONH_FIT_DSV3_SWS` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0146 | -0.0147 | -0.0166 | -0.0157 |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0279 | -0.0345 | -0.0352 | -0.0339 |
| `PROD1_DPSK` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0300 | -0.0394 | -0.0396 | -0.0376 |
| `PROD1_DPSK_LATENT2` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 256 选 16（expert 在 d 维上，每个半大）+ 1 shared；routed scaling 2.5；总参数同上一行 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0367 | -0.0496 | -0.0527 | -0.0515 |
| `PROD1_DPSK_LATENT2_E2X` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 512 选 16 + 1 shared；routed scaling 2.5；routed 参数 ×2 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0685 | -0.0777 | -0.0751 | -0.0713 |

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_DSV3 | -0.0013 | -0.0101 | -0.0111 | -0.0097 |
| MUONH_FIT | -0.0031 | -0.0078 | -0.0116 | -0.0100 |
| MUONH_FIT_DSV3_SWS | -0.0146 | -0.0147 | -0.0166 | -0.0157 |
| MUONH_FIT_DSV3_SWS_SHARED_RS2P5 | -0.0279 | -0.0345 | -0.0352 | -0.0339 |
| PROD1_DPSK | -0.0300 | -0.0394 | -0.0396 | -0.0376 |
| PROD1_DPSK_LATENT2 | -0.0367 | -0.0496 | -0.0527 | -0.0515 |
| PROD1_DPSK_LATENT2_E2X | -0.0685 | -0.0777 | -0.0751 | -0.0713 |

**〔指标：uncheatable〕**

| Change ID | LR | Router | 注意力（SWA / 位置编码 / sink） | MoE 层 | Latent MoE | 第 0 层 | 训练长度 / 文档 mask | 训练量 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `OPT_MUONH` | ArchScale 原版：0.016 · (L/8)^−0.5 · (T/10.4B)^−0.32 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | 2.1961 | 1.9065 | 1.7269 | 1.6025 |
| `MUONH_FIT` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0050 | -0.0113 | -0.0195 | -0.0200 |
| `MUONH_FIT_DSV3` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0033 | -0.0153 | -0.0176 | -0.0169 |
| `MUONH_FIT_DSV3_SWS` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0155 | -0.0202 | -0.0266 | -0.0274 |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0331 | -0.0490 | -0.0554 | -0.0566 |
| `PROD1_DPSK` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0352 | -0.0580 | -0.0630 | -0.0642 |
| `PROD1_DPSK_LATENT2` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 256 选 16（expert 在 d 维上，每个半大）+ 1 shared；routed scaling 2.5；总参数同上一行 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0467 | -0.0722 | -0.0849 | -0.0859 |
| `PROD1_DPSK_LATENT2_E2X` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 512 选 16 + 1 shared；routed scaling 2.5；routed 参数 ×2 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0835 | -0.1103 | -0.1112 | -0.1105 |

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_DSV3 | -0.0033 | -0.0153 | -0.0176 | -0.0169 |
| MUONH_FIT | -0.0050 | -0.0113 | -0.0195 | -0.0200 |
| MUONH_FIT_DSV3_SWS | -0.0155 | -0.0202 | -0.0266 | -0.0274 |
| MUONH_FIT_DSV3_SWS_SHARED_RS2P5 | -0.0331 | -0.0490 | -0.0554 | -0.0566 |
| PROD1_DPSK | -0.0352 | -0.0580 | -0.0630 | -0.0642 |
| PROD1_DPSK_LATENT2 | -0.0467 | -0.0722 | -0.0849 | -0.0859 |
| PROD1_DPSK_LATENT2_E2X | -0.0835 | -0.1103 | -0.1112 | -0.1105 |

**〔指标：codefresh〕**

| Change ID | LR | Router | 注意力（SWA / 位置编码 / sink） | MoE 层 | Latent MoE | 第 0 层 | 训练长度 / 文档 mask | 训练量 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `OPT_MUONH` | ArchScale 原版：0.016 · (L/8)^−0.5 · (T/10.4B)^−0.32 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | 1.7185 | 1.4132 | 1.2432 | 1.1307 |
| `MUONH_FIT` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0078 | -0.0154 | -0.0213 | -0.0200 |
| `MUONH_FIT_DSV3` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | +0.0015 | -0.0134 | -0.0138 | -0.0143 |
| `MUONH_FIT_DSV3_SWS` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0191 | -0.0213 | -0.0254 | -0.0292 |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0468 | -0.0552 | -0.0550 | -0.0510 |
| `PROD1_DPSK` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0464 | -0.0584 | -0.0629 | -0.0631 |
| `PROD1_DPSK_LATENT2` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 256 选 16（expert 在 d 维上，每个半大）+ 1 shared；routed scaling 2.5；总参数同上一行 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0565 | -0.0769 | -0.0838 | -0.0805 |
| `PROD1_DPSK_LATENT2_E2X` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 512 选 16 + 1 shared；routed scaling 2.5；routed 参数 ×2 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0985 | -0.1157 | -0.1133 | -0.1062 |

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_DSV3 | 0.0015 | -0.0134 | -0.0138 | -0.0143 |
| MUONH_FIT | -0.0078 | -0.0154 | -0.0213 | -0.0200 |
| MUONH_FIT_DSV3_SWS | -0.0191 | -0.0213 | -0.0254 | -0.0292 |
| PROD1_DPSK | -0.0464 | -0.0584 | -0.0629 | -0.0631 |
| MUONH_FIT_DSV3_SWS_SHARED_RS2P5 | -0.0468 | -0.0552 | -0.0550 | -0.0510 |
| PROD1_DPSK_LATENT2 | -0.0565 | -0.0769 | -0.0838 | -0.0805 |
| PROD1_DPSK_LATENT2_E2X | -0.0985 | -0.1157 | -0.1133 | -0.1062 |

**〔指标：private_internal〕**

| Change ID | LR | Router | 注意力（SWA / 位置编码 / sink） | MoE 层 | Latent MoE | 第 0 层 | 训练长度 / 文档 mask | 训练量 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `OPT_MUONH` | ArchScale 原版：0.016 · (L/8)^−0.5 · (T/10.4B)^−0.32 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | 2.3556 | 2.1127 | 1.9718 | 1.8766 |
| `MUONH_FIT` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | softmax 打分；负载均衡 aux loss 1e-3 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0085 | -0.0114 | -0.0175 | -0.0166 |
| `MUONH_FIT_DSV3` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 全注意力，RoPE；无 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0036 | -0.0136 | -0.0156 | -0.0152 |
| `MUONH_FIT_DSV3_SWS` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8，无 shared expert | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200（q0 4,577 步） | -0.0148 | -0.0198 | -0.0228 | -0.0233 |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 2048（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | MoE（同其他层） | 8K；文档之间不 mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0315 | -0.0427 | -0.0478 | -0.0463 |
| `PROD1_DPSK` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 128 选 8 + 1 shared（3h/8）；routed scaling 2.5 | 无 | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0347 | -0.0480 | -0.0530 | -0.0534 |
| `PROD1_DPSK_LATENT2` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 256 选 16（expert 在 d 维上，每个半大）+ 1 shared；routed scaling 2.5；总参数同上一行 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0429 | -0.0598 | -0.0698 | -0.0704 |
| `PROD1_DPSK_LATENT2_E2X` | 拟合 fit v2：0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259 | DSV3：sigmoid 打分；expert bias（γ 1e-3）+ seq aux 1e-4 | 5:1：5 层 SWA 窗口 512（RoPE）+ 1 层全注意力（NoPE）；可学习 sink | 512 选 16 + 1 shared；routed scaling 2.5；routed 参数 ×2 | 有：d = h/2（h → d 投影，expert 在 d 上算，RMSNorm 后投回 h；router 和 shared expert 仍在 h 上） | dense SwiGLU（宽 9 × 3h/8），注意力 SWA | 32K（每步仍 2^21 token）；文档间 attention mask | TPP 200 按新的激活参数算（q0 4,915 步，+7.4%） | -0.0724 | -0.0865 | -0.0874 | -0.0876 |

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_DSV3 | -0.0036 | -0.0136 | -0.0156 | -0.0152 |
| MUONH_FIT | -0.0085 | -0.0114 | -0.0175 | -0.0166 |
| MUONH_FIT_DSV3_SWS | -0.0148 | -0.0198 | -0.0228 | -0.0233 |
| MUONH_FIT_DSV3_SWS_SHARED_RS2P5 | -0.0315 | -0.0427 | -0.0478 | -0.0463 |
| PROD1_DPSK | -0.0347 | -0.0480 | -0.0530 | -0.0534 |
| PROD1_DPSK_LATENT2 | -0.0429 | -0.0598 | -0.0698 | -0.0704 |
| PROD1_DPSK_LATENT2_E2X | -0.0724 | -0.0865 | -0.0874 | -0.0876 |

- 顺序跟着现有的单变量实验走：shared expert 只在 SWA + sink 底座上测过，所以 MUONH_FIT_DSV3_SWS_SHARED_RS2P5 排在 MUONH_FIT_DSV3_SWS 后面；NoPE 没有单独的实验（DSV3 底座上的 RoPE 对照没跑）。
- MUONH_FIT_DSV3_SWS 一次加了 SWA 2048、NoPE、sink 三项（只有 q0 的 SWA 无 sink 实验没有放进来）；PROD1_DPSK 一次加了四项（窗口 2048 → 512、第 0 层 dense、32K 训练、文档 mask），没有逐项拆开的实验。
- 从 MUONH_FIT_DSV3_SWS_SHARED_RS2P5 起训练 token 多 7.4%（加了 shared expert 后激活参数变大，TPP 200 按激活参数算），LR 也随之略低；PROD1_DPSK_LATENT2_E2X 总参数 ×2（激活参数不变）。
- 最后三行（PROD1_DPSK、PROD1_DPSK_LATENT2、PROD1_DPSK_LATENT2_E2X）是 32K 训练，这里用 8K 窗口评测，32K 带来的好处测不到。单 seed，单格噪声约 ±0.008。

### E2X 上的 router / 负载均衡（Runlong 的实验）

#### QB 是什么：Quantile Balancing（分位数均衡）

**一句话：**每个 expert 有一个门槛 β_e，token 按「router 打分 − 门槛」排序选 top-k。门槛不是按固定步长慢慢调，而是每个 global batch 直接算出“恰好让每个 expert 收到平均份额 token”的值（一个分位数）。负载均衡全靠这个门槛：不用 aux loss，也不用 DSV3 的 expert bias。Megatron 自带，开关是 `--moe-router-load-balancing-type quantile_balancing`。

##### 和 0 线（E2X：DSV3 expert bias + seq aux）的区别

|   | DSV3 expert bias（0 线） | QB |
|---|---|---|
| 怎么调 | 每个 global batch 数一遍每个 expert 收到的 token：偏多的 bias −γ，偏少的 +γ（γ = 1e-3，固定步长，只看多还是少） | 直接解出“让每个 expert 正好收 T·k/E 个 token”的门槛，一步到位，没有步长 |
| 加在哪 | 加在 sigmoid 之后的分数上 | 从 router 原始 logit 上减（sigmoid 之前） |
| gate 权重 | 两者相同：bias / 门槛只决定“选哪些 expert”，gate 权重仍是被选 expert 的 sigmoid 分数（归一化后 × routed scaling 2.5） | 两者相同：bias / 门槛只决定“选哪些 expert”，gate 权重仍是被选 expert 的 sigmoid 分数（归一化后 × routed scaling 2.5） |
| aux loss | seq aux 1e-4 | 必须关掉 |
| 超参数 | γ、seq aux 系数 | 基本没有（可选 EMA 系数，默认 0 = 不用，我们也没用） |
| 评测 / 推理 | bias 固定 | 门槛存在 checkpoint 里，评测时固定不更新（只用过去 batch 算出的值，不会用到同一 batch 后面的 token） |

##### 算法（每层各自做）

记号：s_te = token t 对 expert e 的 router logit；k = 每个 token 选几个 expert；E = expert 数；T = 一个 micro-batch 的 token 数；C = T·k/E = 每个 expert 的目标 token 数。

- **路由：**每个 token 选 s_te − β_e 最大的 k 个 expert（β 用上一个 global batch 算好的值）。
- **token 的门槛 α_t：**同一排序里第 k+1 名的值，也就是没选上的 expert 里最好的那个。
- **expert 的新门槛：**对每个 expert，在这个 micro-batch 的 T 个 token 上取 s_te − α_t 的第 C+1 大值，作为新的 β_e。按这个门槛，这批 token 里恰好有 C 个会选它。它是一个分位数，所以叫 quantile balancing。
- **每个 global batch 更新一次：**各 micro-batch 算出的 β 先取平均，再在所有 DP rank 之间取平均；减去 E 个 expert 的均值（居中：只有 expert 之间的差影响路由），写回 β。

这是“每个 token 选 k 个、每个 expert 收 C 个”这个分配问题的**对偶坐标下降**（dual coordinate descent）：α 是 token 侧的对偶变量，β 是 expert 侧的对偶变量，每个 global batch 交替更新一次。

##### 放到我们的配置里

E2X：E = 512，k = 16。一个 micro-batch = 1 条 32K 序列（TP / CP = 1，所以 T = 32,768），每个 expert 在这条序列里的目标 C = 32,768 × 16 / 512 = **1,024** 个 token。一个 global batch = 64 条序列（约 2.1M token），β 每个训练 step 更新一次。

##### QBX：全局精确分位数（Kimi K3 的做法）

QB 的 β 是“每条序列各自的分位数”的平均，而平均值不等于整个 batch 的分位数。QBX 把所有 micro-batch、所有 DP rank 的 margin（s − α）按 expert 做直方图并相加，在合并后的直方图上直接读整个 global batch 的第 C+1 大（这里 C = 整个 batch 的 token 数 × k / E）。选 expert 的方法、α、margin 都和 QB 完全相同，只有这一步聚合不同。代码是打了补丁的 Megatron；落在直方图窗口外的 expert 用平均值，并截到窗口边界。

**QBX 的具体设置（现在在跑的 run）：**Megatron 用 `users/xingqianx/share/megatron-lm-80781ab0ab-qbx2`（80781ab0ab + 3 个文件的补丁：router.py、moe_utils.py、finalize_model_grads.py），由环境变量打开：`MOE_QB_EXACT=1`，窗口半宽 `MOE_QB_EXACT_WINDOW=2.0`（logit），`MOE_QB_EXACT_BINS=255`（每格 4/255 ≈ 0.016 logit），`MOE_QB_EXACT_LOG=100`。命令行参数和 QB 完全一样（quantile_balancing，aux loss 0，无 expert bias）。bins 取奇数：每个 token 都有一个 margin 正好等于中心值，偶数 bins 时它落在格子边界上，读数系统性偏高约 0.3 格；11-06 下午把 256 bins 的 run 删掉，按 255 bins 从头重跑。要求 TP = CP = 1；用 full activation recompute 时 router 会算两次（计数翻倍，分位数基本不变）。

##### QBK3：完全按 Kimi K3 原文（11-07 开跑）

QBX 仍是 QB 的形式：门槛从 sigmoid 之前的 logit 上减，直方图窗口 ±2 logit、255 格。QBK3 换成 K3 原文的形式：门槛就是 DSV3 的 expert bias，加在 sigmoid 之后的分数上（routing = top-k(sigmoid(s) + b)，gate 权重不含 b，没有 aux loss）。bias 不再按 ±1e-3 的符号步长更新，而是每个 step 用整个 global batch 的分位数直接算出：直方图范围 [b_min − 1, b_max + 1]，1000 格，TP × DP × CP 上一次 all-reduce，取第 ⌈mk/E⌉ 位并线性插值，居中，下一个 step 生效。补丁 Megatron：`users/xingqianx/share/megatron-lm-80781ab0ab-qbk3`（每个 job 启动时都核对补丁文件的 sha256；BINS = 1000、EMA = 0 写死在 exp 里）。Runlong 让 22 个 agent 做了 review，结论是没有严重问题（`share/megatron_qbk3_tests/REVIEW_REPORT.md`）。已知现象：没有 LR warmup 时，开头几十步 MaxVio 约 11–15（router 漂移，不是估计方法的问题）。所以另开了一条 **QBK3_WU**：同样的 QBK3，加 1% LR warmup。QBK3 跑 q1–q4，QBK3_WU 跑 q1–q2。

##### 这一组实验要回答什么

- **QB / QBX：**能不能把 512 个 expert 的不均衡压下来（0 线训练前中期 MaxVio 约 1.5–2.5，有少量 dead expert；后期 LR 降下来后自己降到 0.4–0.6），同时 loss 不变差甚至更好。干净对照是 **BIASONLY**：同样没有 aux loss，只用 DSV3 bias。
- **其余几条从别的方向处理同一个问题：**bias 步长减小（×0.5、×0.25），以及 router 的优化器（AdamW、每行单独 hyperball）。
- **看哪里：**结论看下面的评测（各线 − 0 线，8K / 32K）。router health 曲线是训练中的早期参考，每小时更新。

##### 限制

- 必须关掉 aux loss；不支持 router fusion，也不支持 group-limited routing；每个 micro-batch 的 token 数 × k 必须能被 E 整除。

0 线 = **PROD1_DPSK_LATENT2_E2X**（latent d = h/2，512 个 routed expert 选 16 + 1 shared；sigmoid router + expert bias（更新率 1e-3）+ seq aux 1e-4；router 用 AdamH）。每条线只改 router 的一处，其余（步数、LR、数据、seed 1）都和 0 线相同。
数值 = 该线 − 0 线（我们的 115 split doc-isolated 评测；每个 checkpoint 加载一次，出 8K / 32K 两个窗口）。这些 run 11-05 / 11-06 才开始训练，没有 q0；每个 checkpoint 训完后自动评测、自动画上。

|   | 名称 | 改动 | 有数据的 rung |
|---|---|---|---|
|   | QB：Quantile Balancing（分位数均衡） | Megatron 自带（`--moe-router-load-balancing-type quantile_balancing`），代替 bias + seq aux：每个 expert 有一个 bias（qb_beta），用对偶坐标下降（dual coordinate descent）更新。每个 micro-batch 里按该 expert 的 routing margin 取分位数，使它正好收 T·k/E 个 token；各 micro-batch、各 DP rank 取平均并居中，每个 global batch 更新一次，用来路由下一个 batch（评测时不更新，只用存下的 bias）。aux loss 和 expert bias 都关掉 | q1 8K, q1 32K, q2 8K, q2 32K, q3 8K, q3 32K |
|   | QBX：全局精确 quantile（Kimi K3 的做法） | 同 QB，只是分位数在整个 global batch 上精确算（各 micro-batch、各 DP rank 的 margin 直方图相加后取第 C+1 大），不是取平均；用打了补丁的 Megatron | q1 8K, q1 32K, q2 8K, q2 32K, q3 8K, q3 32K |
|   | 只用 expert bias（去掉 seq aux） | 去掉 seq aux 1e-4，只靠 expert bias 均衡；是 QB 的干净对照（两者都没有 aux loss） | q1 8K, q1 32K, q2 8K, q2 32K |
|   | bias 更新率 ×0.5 | expert bias 更新率 1e-3 → 5e-4（看 512 个 expert 下 bias 步长是否太大、来回过冲） | q1 8K, q1 32K, q2 8K, q2 32K |
|   | bias 更新率 ×0.25 | expert bias 更新率 1e-3 → 2.5e-4 | q1 8K, q1 32K, q2 8K, q2 32K |
|   | router 用 AdamW（LR ×0.19） | router 从 AdamH（Adam + 每个 router 矩阵一个 hyperball 球面）改成普通 AdamW，router LR ×0.19；看去掉整矩阵的 norm 约束后冷 expert 是否变少 | q1 8K, q1 32K, q2 8K, q2 32K |
|   | router 每行单独 hyperball（pin） | router 权重的每一行（每个 expert）单独做 hyperball：每行投回自己的初始 norm，行与行之间不会互相拿走 norm；针对冷 expert（router 行变短、方向趋同） | q1 8K, q1 32K, q2 8K, q2 32K |
|   | QBK3：完全按 Kimi K3 原文的 quantile balancing | 按 K3 技术报告（2.3.3 节公式 13–14、附录 C / D）和官方 HF gate 实现。路由 = top-k(sigmoid(logit) + expert bias)，gate 权重不含 bias，走的是 Megatron 原本的 expert-bias 路径（和 BIASONLY 一样，没有 seq aux）。不同的是 bias 的更新：不再按 ±1e-3 的固定步长，而是每个 step 用整个 global batch 的分位数直接算出（1000 格直方图，TP × DP × CP 上一次 all-reduce，线性插值，居中，下一个 step 生效）。补丁 Megatron：`megatron-lm-80781ab0ab-qbk3`。 | q1 8K, q1 32K, q2 8K, q2 32K, q3 8K, q3 32K |
|   | QBK3 + 1% LR warmup | QBK3 加 1% 线性 LR warmup（prod 配方本来没有 warmup；K3 / DSV3 都有）。看 warmup 能否去掉 QBK3 开头的瞬态和多出来的冷 expert。注意 warmup 改了所有参数的 LR，所以它和 QBK3 的 loss 差里混有 warmup 本身的效果；负载均衡 / 冷 expert 的读数是干净的。 | q1 8K, q1 32K |

**各线 − PROD1_DPSK_LATENT2_E2X（越负越好；鼠标移到某个 rung 看数值）**

**〔指标：overall_tsqw〕**

**〔视图：8K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0055 | 0.0060 | · |
| bias 更新率 ×0.25 | 0.0019 | -0.0007 | · |
| router 每行单独 hyperball（pin） | 0.0013 | -0.0011 | · |
| bias 更新率 ×0.5 | 0.0007 | -0.0006 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0007 | -0.0029 | -0.0002 |
| QBK3 + 1% LR warmup | 0.0002 | · | · |
| QB：Quantile Balancing（分位数均衡） | 0.0002 | -0.0035 | 0.0003 |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0008 | -0.0035 | -0.0004 |
| 只用 expert bias（去掉 seq aux） | -0.0012 | -0.0035 | · |

**〔视图：32K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0054 | 0.0058 | · |
| bias 更新率 ×0.25 | 0.0019 | -0.0007 | · |
| router 每行单独 hyperball（pin） | 0.0013 | -0.0011 | · |
| bias 更新率 ×0.5 | 0.0007 | -0.0007 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0006 | -0.0031 | -0.0002 |
| QBK3 + 1% LR warmup | 0.0002 | · | · |
| QB：Quantile Balancing（分位数均衡） | 0.0002 | -0.0035 | 0.0003 |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0008 | -0.0036 | -0.0004 |
| 只用 expert bias（去掉 seq aux） | -0.0011 | -0.0036 | · |

**〔指标：overall_tw〕**

**〔视图：8K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0057 | 0.0060 | · |
| bias 更新率 ×0.25 | 0.0023 | -0.0007 | · |
| router 每行单独 hyperball（pin） | 0.0016 | -0.0012 | · |
| bias 更新率 ×0.5 | 0.0012 | -0.0007 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0008 | -0.0030 | -0.0002 |
| QB：Quantile Balancing（分位数均衡） | 0.0006 | -0.0035 | 0.0003 |
| QBK3 + 1% LR warmup | 0.0005 | · | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0005 | -0.0037 | -0.0004 |
| 只用 expert bias（去掉 seq aux） | -0.0010 | -0.0035 | · |

**〔视图：32K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0056 | 0.0058 | · |
| bias 更新率 ×0.25 | 0.0023 | -0.0007 | · |
| router 每行单独 hyperball（pin） | 0.0016 | -0.0012 | · |
| bias 更新率 ×0.5 | 0.0011 | -0.0008 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0008 | -0.0032 | -0.0002 |
| QB：Quantile Balancing（分位数均衡） | 0.0006 | -0.0035 | 0.0003 |
| QBK3 + 1% LR warmup | 0.0005 | · | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0005 | -0.0038 | -0.0004 |
| 只用 expert bias（去掉 seq aux） | -0.0010 | -0.0036 | · |

**〔指标：overall_macro〕**

**〔视图：8K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0050 | 0.0059 | · |
| bias 更新率 ×0.25 | 0.0015 | -0.0009 | · |
| router 每行单独 hyperball（pin） | 0.0009 | -0.0012 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0004 | -0.0029 | 0.0001 |
| bias 更新率 ×0.5 | 0.0003 | -0.0004 | · |
| QB：Quantile Balancing（分位数均衡） | -0.0004 | -0.0036 | 0.0003 |
| QBK3 + 1% LR warmup | -0.0005 | · | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0009 | -0.0033 | -0.0004 |
| 只用 expert bias（去掉 seq aux） | -0.0013 | -0.0038 | · |

**〔视图：32K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0050 | 0.0057 | · |
| bias 更新率 ×0.25 | 0.0015 | -0.0009 | · |
| router 每行单独 hyperball（pin） | 0.0009 | -0.0012 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0003 | -0.0031 | 0.0000 |
| bias 更新率 ×0.5 | 0.0002 | -0.0005 | · |
| QBK3 + 1% LR warmup | -0.0004 | · | · |
| QB：Quantile Balancing（分位数均衡） | -0.0004 | -0.0037 | 0.0003 |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0010 | -0.0033 | -0.0004 |
| 只用 expert bias（去掉 seq aux） | -0.0013 | -0.0038 | · |

**〔指标：val_v2〕**

**〔视图：8K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0037 | 0.0044 | · |
| bias 更新率 ×0.25 | 0.0011 | -0.0004 | · |
| router 每行单独 hyperball（pin） | 0.0009 | -0.0007 | · |
| bias 更新率 ×0.5 | 0.0002 | -0.0001 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | -0.0001 | -0.0018 | -0.0003 |
| QB：Quantile Balancing（分位数均衡） | -0.0002 | -0.0024 | -0.0001 |
| QBK3 + 1% LR warmup | -0.0002 | · | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0010 | -0.0026 | -0.0005 |
| 只用 expert bias（去掉 seq aux） | -0.0010 | -0.0026 | · |

**〔视图：32K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0037 | 0.0043 | · |
| bias 更新率 ×0.25 | 0.0012 | -0.0003 | · |
| router 每行单独 hyperball（pin） | 0.0009 | -0.0004 | · |
| bias 更新率 ×0.5 | 0.0002 | -0.0001 | · |
| QBK3 + 1% LR warmup | -0.0000 | · | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | -0.0001 | -0.0021 | -0.0005 |
| QB：Quantile Balancing（分位数均衡） | -0.0004 | -0.0023 | -0.0003 |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0008 | -0.0025 | -0.0006 |
| 只用 expert bias（去掉 seq aux） | -0.0010 | -0.0025 | · |

**〔指标：uncheatable〕**

**〔视图：8K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0056 | 0.0063 | · |
| bias 更新率 ×0.25 | 0.0026 | -0.0007 | · |
| router 每行单独 hyperball（pin） | 0.0021 | -0.0017 | · |
| bias 更新率 ×0.5 | 0.0017 | -0.0010 | · |
| QB：Quantile Balancing（分位数均衡） | 0.0009 | -0.0036 | 0.0006 |
| QBK3 + 1% LR warmup | 0.0006 | · | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0004 | -0.0032 | -0.0001 |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0002 | -0.0040 | -0.0004 |
| 只用 expert bias（去掉 seq aux） | -0.0006 | -0.0041 | · |

**〔视图：32K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0055 | 0.0061 | · |
| bias 更新率 ×0.25 | 0.0025 | -0.0007 | · |
| router 每行单独 hyperball（pin） | 0.0022 | -0.0017 | · |
| bias 更新率 ×0.5 | 0.0016 | -0.0010 | · |
| QB：Quantile Balancing（分位数均衡） | 0.0009 | -0.0036 | 0.0007 |
| QBK3 + 1% LR warmup | 0.0006 | · | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0005 | -0.0034 | -0.0001 |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0002 | -0.0041 | -0.0003 |
| 只用 expert bias（去掉 seq aux） | -0.0006 | -0.0043 | · |

**〔指标：codefresh〕**

**〔视图：8K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0083 | 0.0080 | · |
| QB：Quantile Balancing（分位数均衡） | 0.0018 | -0.0049 | -0.0005 |
| bias 更新率 ×0.25 | 0.0018 | 0.0001 | · |
| router 每行单独 hyperball（pin） | 0.0013 | -0.0012 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0009 | -0.0045 | -0.0020 |
| QBK3 + 1% LR warmup | 0.0000 | · | · |
| bias 更新率 ×0.5 | -0.0012 | -0.0005 | · |
| 只用 expert bias（去掉 seq aux） | -0.0016 | -0.0055 | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0025 | -0.0051 | -0.0003 |

**〔视图：32K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0083 | 0.0080 | · |
| QB：Quantile Balancing（分位数均衡） | 0.0018 | -0.0049 | -0.0005 |
| bias 更新率 ×0.25 | 0.0018 | 0.0001 | · |
| router 每行单独 hyperball（pin） | 0.0013 | -0.0012 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0009 | -0.0045 | -0.0020 |
| QBK3 + 1% LR warmup | 0.0000 | · | · |
| bias 更新率 ×0.5 | -0.0012 | -0.0005 | · |
| 只用 expert bias（去掉 seq aux） | -0.0016 | -0.0055 | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | -0.0025 | -0.0051 | -0.0003 |

**〔指标：private_internal〕**

**〔视图：8K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0044 | 0.0053 | · |
| bias 更新率 ×0.25 | 0.0021 | -0.0020 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0008 | -0.0036 | 0.0019 |
| bias 更新率 ×0.5 | 0.0005 | -0.0020 | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | 0.0004 | -0.0040 | 0.0004 |
| QB：Quantile Balancing（分位数均衡） | -0.0000 | -0.0037 | 0.0013 |
| router 每行单独 hyperball（pin） | -0.0000 | -0.0019 | · |
| 只用 expert bias（去掉 seq aux） | -0.0005 | -0.0044 | · |
| QBK3 + 1% LR warmup | -0.0008 | · | · |

**〔视图：32K 窗口〕**

| 线 | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|
| router 用 AdamW（LR ×0.19） | 0.0044 | 0.0053 | · |
| bias 更新率 ×0.25 | 0.0021 | -0.0020 | · |
| QBX：全局精确 quantile（Kimi K3 的做法） | 0.0007 | -0.0036 | 0.0019 |
| bias 更新率 ×0.5 | 0.0005 | -0.0019 | · |
| QBK3：完全按 Kimi K3 原文的 quantile balancing | 0.0004 | -0.0040 | 0.0004 |
| router 每行单独 hyperball（pin） | -0.0000 | -0.0019 | · |
| QB：Quantile Balancing（分位数均衡） | -0.0000 | -0.0037 | 0.0014 |
| 只用 expert bias（去掉 seq aux） | -0.0005 | -0.0044 | · |
| QBK3 + 1% LR warmup | -0.0008 | · | · |

#### 训练中的负载均衡（router health，训练日志）

来自训练日志的 router health（每 100 步一行，所有层汇总），训练中的 run 会随报告更新。线的颜色和上面评测图的颜色一一对应，灰色虚线 = 0 线 E2X；鼠标移到图上看名字和数值。dead expert 的百分比按（层数 × 512）算。MaxVio 0 = 完全均衡。

**〔指标：MaxVio（层平均）〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 3.16 | 2.89 | 2.11 | 1.6 | 1.38 | 1.28 | 1.26 | 1.24 | 1.13 | 1.06 |
| q1 · step ~3,375 | 2.85 | 2.94 | 2.31 | 1.84 | 1.43 | 1.68 | 1.53 | 1.25 | 1.4 | 1.31 |
| q1 · step ~4,558 | 2.81 | 2.27 | 1.75 | 1.59 | 1.54 | 1.93 | 1.5 | 1.24 | 1.17 | 1.04 |
| q1 · step ~5,741 | 2.27 | 2.28 | 1.85 | 1.44 | 1.38 | 1.8 | 1.37 | 0.96 | 0.994 | 0.924 |
| q1 · step ~6,925 | 2.26 | 1.96 | 1.73 | 1.5 | 1.41 | 2.42 | 1.38 | 1.11 | 1.01 | 1.02 |
| q1 · step ~8,108 | 2.05 | 1.82 | 1.28 | 1.24 | 1.02 | 2.69 | 0.976 | 0.739 | 0.704 | 0.711 |
| q1 · step ~9,883 | 1.92 | 1.53 | 1.23 | 1.15 | 1.9 | 2.18 | 1 | 1.22 | 1.24 | 1.21 |
| q1 · step ~11,066 | 1.67 | 1.62 | 1.34 | 1.16 | 1.21 | 2.77 | 1.03 | 0.852 | 0.839 | 0.96 |
| q1 · step ~12,250 | 1.61 | 1.47 | 1.16 | 1.12 | 1.32 | 2.3 | 0.894 | 1.03 | 1.16 | 1.09 |
| q1 · step ~13,433 | 1.11 | 0.983 | 0.713 | 0.762 | 1.43 | 1.56 | 0.661 | 0.838 | 0.96 | 0.881 |
| q1 · step ~14,616 | 0.976 | 0.775 | 0.734 | 0.918 | 1.14 | 2.35 | 0.728 | 0.789 | 0.706 | 0.8 |
| q1 · step ~15,800 | 0.5 | 0.504 | 0.599 | 0.652 | 1.46 | 2.08 | 0.488 | 0.772 | 0.729 | 0.718 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 |
| q1 · step ~125 | 5.89 | 1.53 | 1.38 | 11.5 | 6.23 | 7.49 | 6.58 | 5.29 | 1.36 | 1.5 |
| q1 · step ~312 | 2.43 | 1.3 | 1.08 | 2.51 | 2.29 | 3.03 | 3.46 | 2.18 | 0.91 | 0.905 |
| q1 · step ~437 | 2.86 | 1.58 | 0.978 | 2.81 | 2.46 | 2.1 | 2.26 | 1.93 | 0.993 | 0.81 |
| q1 · step ~562 | 2.2 | 1.48 | 1.35 | 2.39 | 2.66 | 2.41 | 2.24 | 2.04 | 1.52 | 1.41 |
| q1 · step ~750 | 1.98 | 1.2 | 0.722 | 2.24 | 2.77 | 3.24 | 1.95 | 1.49 | 0.755 | 0.785 |
| q1 · step ~812 | 2.13 | 1.21 | 0.888 | 1.54 | 3 | 2.58 | 1.78 | 1.3 | 0.807 | 0.805 |
| q1 · step ~1,062 | 2.27 | 1.29 | 0.897 | 1.99 | 2.81 | 3.3 | 1.56 | 1.83 | 0.773 | 0.797 |
| q1 · step ~1,125 | 2.78 | 1.35 | 0.902 | 1.62 | 2.93 | 3.07 | 1.47 | 1.55 | 0.979 | 0.899 |
| q1 · step ~1,250 | 2.58 | 1.48 | 1.08 | 2.28 | 3.03 | 2.9 | 2.03 | 1.63 | 1.05 | 1.06 |
| q1 · step ~1,437 | 1.97 | 1.01 | 0.665 | 1.82 | 2.42 | 2.6 | 1.46 | 1.36 | 0.83 | 0.823 |
| q1 · step ~1,500 | 1.91 | 1.1 | 0.742 | 1.92 | 2.39 | 3.23 | 1.48 | 1.43 | 0.852 | 0.822 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | bias 更新率 ×0.5 | bias 更新率 ×0.25 | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | QBK3 + 1% LR warmup | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 2.76 | 2.57 | 2.02 | 1.8 | 1.65 | 1.6 | 1.26 | 1.22 | 1.2 | 1.18 |
| q1 · step ~1,975 | 2.54 | 3.22 | 1.8 | 1.59 | 2.53 | 1.45 | 1.04 | 1.31 | 1.04 | 1.08 |
| q1 · step ~3,291 | 2.48 | 2.96 | 1.54 | 1.45 | 2.45 | 1.54 | 0.923 | 1.26 | 0.775 | 0.823 |
| q1 · step ~4,608 | 2.59 | 2.58 | 1.63 | 1.33 | 1.66 | 2.08 | 0.722 | 1.34 | 0.75 | 0.666 |
| q1 · step ~5,925 | 2.08 | 2.49 | 1.4 | 1.36 | 1.79 | 3.03 | 0.767 | 1.39 | 0.809 | 0.754 |
| q1 · step ~7,241 | 1.82 | 2.51 | 1.23 | 1.25 | 1.45 | 3.53 | 0.842 | 1.25 | 0.789 | 0.721 |
| q1 · step ~9,216 | 1.61 | 1.98 | 1.14 | 0.958 | 1.44 | 2.29 | 0.772 | 1.13 | 0.856 | 0.903 |
| q1 · step ~10,533 | 1.38 | 1.88 | 1.04 | 0.743 | 0.954 | 2.57 | 0.637 | 1.01 | 0.657 | 0.657 |
| q1 · step ~11,850 | 1.41 | 1.99 | 1.18 | 0.914 | 0.99 | 2.43 | 1.21 | 1.8 | 1.34 | 1.33 |
| q1 · step ~13,166 | 1.19 | 1.51 | 1.04 | 0.843 | 0.861 | 1.93 | 0.969 | 1.54 | 0.956 | 0.986 |
| q1 · step ~14,483 | 0.817 | 0.958 | 0.85 | 0.703 | 0.765 | 1.66 | 0.985 | 1.5 | 0.918 | 0.961 |
| q1 · step ~15,800 | 0.504 | 0.5 | 0.652 | 0.488 | 0.599 | 2.08 | 0.718 | 1.46 | 0.772 | 0.729 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | bias 更新率 ×0.5 | bias 更新率 ×0.25 | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup | QBX：全局精确 quantile（Kimi K3 的做法） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 2.36 | 2.22 | 2.04 | 1.82 | 1.67 | 1.55 | 1.25 | 0.779 | 0.742 | 0.739 |
| q2 · step ~7,812 | 2.23 | 2.53 | 1.97 | 1.51 | 2.48 | 1.68 | 1.34 | 0.885 | 0.87 | 0.923 |
| q2 · step ~10,554 | 1.99 | 2.22 | 1.77 | 1.4 | 3.12 | 1.18 | 1 | 0.629 | 0.718 | 0.729 |
| q2 · step ~13,295 | 2.32 | 2.04 | 1.54 | 1.11 | 3.2 | 1.12 | 1.29 | 0.642 | 0.657 | 0.742 |
| q2 · step ~16,037 | 2 | 1.99 | 2.05 | 1.33 | 2.56 | 1.28 | 1.68 | 1.06 | 1.05 | 1.07 |
| q2 · step ~18,779 | 1.81 | 1.77 | 1.58 | 1.04 | 3.29 | 1.05 | 1.4 | 0.874 | 0.935 | 0.961 |
| q2 · step ~22,891 | 1.61 | 1.68 | 1.3 | 0.978 | 3.11 | 0.974 | 1.47 | 0.938 | 0.882 | 0.877 |
| q2 · step ~25,633 | 1.22 | 1.57 | 1.17 | 0.711 | 2.63 | 0.814 | 1 | 0.639 | 0.646 | 0.708 |
| q2 · step ~28,375 | 1.29 | 1.37 | 1.04 | 0.862 | 2.2 | 0.876 | 2.03 | 1.25 | 1.23 | 1.3 |
| q2 · step ~31,116 | 0.824 | 0.982 | 0.638 | 0.633 | 2.42 | 0.805 | 1.74 | 0.977 | 1.01 | 1.01 |
| q2 · step ~33,858 | 0.591 | 0.871 | 0.531 | 0.554 | 1.82 | 0.625 | 1.83 | 0.97 | 0.747 | 0.989 |
| q2 · step ~36,600 | 0.438 | 0.467 | 0.438 | 0.437 | 2.49 | 0.574 | 1.43 | 0.72 | · | 0.852 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.25 | bias 更新率 ×0.5 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 13.6 | 8.47 | 7.7 | 7.67 | 6.12 | 5.57 | 1.61 | 1.38 | 1.36 | 0.875 |
| q2 · step ~450 | 2.47 | 2.24 | 2.5 | 3 | 2.21 | 2.07 | 1.47 | 0.965 | 0.813 | 0.968 |
| q2 · step ~750 | 1.77 | 3.35 | 2.57 | 1.89 | 1.89 | 1.36 | 1.15 | 0.579 | 0.779 | 0.573 |
| q2 · step ~1,050 | 1.78 | 2.51 | 2.47 | 2.01 | 2 | 1.58 | 1.22 | 0.797 | 0.776 | 0.872 |
| q2 · step ~1,350 | 1.65 | 2.72 | 2.24 | 1.56 | 1.78 | 1.4 | 1.07 | 0.585 | 0.549 | 0.644 |
| q2 · step ~1,650 | 1.59 | 2.72 | 2.46 | 1.62 | 2 | 1.32 | 1.22 | 0.825 | 0.802 | 0.711 |
| q2 · step ~2,100 | 1.45 | 2.43 | 2.24 | 1.36 | 2.19 | 1.43 | 1.41 | 0.923 | 0.786 | 0.964 |
| q2 · step ~2,400 | 1.55 | 2.84 | 2.42 | 1.56 | 1.77 | 1.5 | 1.55 | 1.03 | 1.02 | 0.878 |
| q2 · step ~2,700 | 1.73 | 2.26 | 2.46 | 1.53 | 2.25 | 1.49 | 1.22 | 1.04 | 0.959 | 0.937 |
| q2 · step ~3,000 | 1.48 | 2.47 | 2.5 | 1.54 | 1.89 | 1.45 | 1.13 | 0.9 | 0.765 | 0.859 |
| q2 · step ~3,300 | 1.45 | 2.62 | 2.16 | 1.39 | 2.06 | 1.56 | 1.49 | 0.824 | 0.755 | 0.699 |
| q2 · step ~3,600 | 1.46 | 2.2 | 2.33 | 1.72 | 1.87 | 1.34 | 1.01 | 0.703 | 0.684 | 0.625 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup | QBX：全局精确 quantile（Kimi K3 的做法） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 2.84 | 2.03 | 1.76 | 1.71 | 1.68 | 1.48 | 1.01 | 0.798 | 0.708 | 0.699 |
| q2 · step ~4,575 | 1.94 | 2.33 | 1.56 | 1.76 | 2.07 | 1.34 | 1.55 | 0.994 | 1.04 | 1.06 |
| q2 · step ~7,625 | 2.57 | 2.22 | 1.38 | 2.36 | 1.78 | 1.53 | 1.53 | 0.748 | 0.735 | 0.721 |
| q2 · step ~10,675 | 2.33 | 2.47 | 1.48 | 2.6 | 2.09 | 1.57 | 1.12 | 0.909 | 0.835 | 0.851 |
| q2 · step ~13,725 | 1.97 | 1.96 | 1.19 | 3.24 | 1.9 | 1.36 | 1.09 | 0.769 | 0.691 | 0.673 |
| q2 · step ~16,775 | 1.73 | 1.88 | 0.97 | 3.05 | 1.75 | 1.13 | 1.84 | 1.04 | 0.981 | 1.08 |
| q2 · step ~21,350 | 1.94 | 1.65 | 0.805 | 2.65 | 1.35 | 0.997 | 1.24 | 0.675 | 0.73 | 0.623 |
| q2 · step ~24,400 | 1.86 | 1.58 | 0.949 | 2.73 | 1.43 | 0.912 | 1.69 | 1.14 | 1.14 | 1.06 |
| q2 · step ~27,450 | 1.63 | 1.56 | 1.03 | 2.24 | 1.05 | 0.857 | 2.25 | 1.55 | 1.52 | 1.52 |
| q2 · step ~30,500 | 1.31 | 0.927 | 0.673 | 1.88 | 0.721 | 0.678 | 1.55 | 1.02 | 1.04 | 1 |
| q2 · step ~33,550 | 0.843 | 0.555 | 0.65 | 2.1 | 0.517 | 0.518 | 1.68 | 0.684 | 0.747 | 0.671 |
| q2 · step ~36,600 | 0.467 | 0.438 | 0.574 | 2.49 | 0.438 | 0.437 | 1.43 | 0.72 | · | 0.852 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 2.32 | 1.94 | 1.55 | 1.21 | 0.999 | 0.69 | 0.662 |
| q3 · step ~15,012 | 3.32 | 1.84 | 1.34 | 1.13 | 1.22 | 0.916 | 0.969 |
| q3 · step ~20,287 | 3.92 | 2 | 1.52 | 1.15 | 1.32 | 0.749 | 0.77 |
| q3 · step ~25,562 | 3.95 | 1.73 | 1.41 | 1.09 | 1.38 | 0.955 | 1.05 |
| q3 · step ~30,837 | 4.56 | 1.73 | 1.29 | 1.04 | 1.43 | 0.911 | 0.971 |
| q3 · step ~36,112 | 4.35 | 1.44 | 1.18 | 0.963 | 1.24 | 0.927 | 0.85 |
| q3 · step ~44,025 | 3.29 | 1.22 | 0.977 | 0.939 | 1.73 | 0.909 | 0.936 |
| q3 · step ~49,300 | 3.28 | 0.922 | 0.896 | · | 2.07 | 0.985 | 1.03 |
| q3 · step ~54,575 | · | 0.912 | · | · | 1.41 | 0.885 | 0.864 |
| q3 · step ~59,850 | · | 0.632 | · | · | 1.39 | 0.787 | 0.84 |
| q3 · step ~65,125 | · | 0.652 | · | · | 1.5 | 0.728 | 0.751 |
| q3 · step ~70,400 | · | 0.627 | · | · | 1.39 | 0.725 | 0.704 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 5.37 | 3.56 | 2.2 | 1.96 | 1.36 | 1.26 | 1.23 |
| q3 · step ~875 | 1.42 | 2.04 | 1.78 | 1.3 | 1.09 | 0.798 | 0.765 |
| q3 · step ~1,458 | 1.27 | 1.46 | 1.84 | 1.35 | 0.979 | 0.662 | 0.606 |
| q3 · step ~2,041 | 1.46 | 1.34 | 1.88 | 1.34 | 1.38 | 0.851 | 0.755 |
| q3 · step ~2,625 | 1.73 | 1.47 | 1.75 | 1.52 | 1.3 | 1.16 | 1.1 |
| q3 · step ~3,208 | 1.28 | 1.53 | 1.72 | 1.43 | 1.24 | 0.896 | 0.755 |
| q3 · step ~4,083 | 1.33 | 1.39 | 1.72 | 1.42 | 1.29 | 0.776 | 0.832 |
| q3 · step ~4,666 | 1.31 | 1.44 | 1.79 | 1.48 | 1.07 | 0.717 | 0.639 |
| q3 · step ~5,250 | 1.36 | 1.44 | 1.95 | 1.54 | 1.29 | 0.884 | 0.891 |
| q3 · step ~5,833 | 1.36 | 1.47 | 2.05 | 1.55 | 1.22 | 0.72 | 0.735 |
| q3 · step ~6,416 | 1.33 | 1.68 | 2.11 | 1.51 | 1.08 | 0.901 | 0.867 |
| q3 · step ~7,000 | 1.37 | 1.46 | 1.95 | 1.42 | 1.38 | 1.24 | 1.18 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 1.79 | 1.38 | 1.32 | 1.28 | 1.13 | 0.836 | 0.797 |
| q3 · step ~8,800 | 2.04 | 1.8 | 1.72 | 1.7 | 2.2 | 1.5 | 1.57 |
| q3 · step ~14,666 | 2.06 | 3.17 | 1.45 | 1.49 | 1.13 | 0.688 | 0.723 |
| q3 · step ~20,533 | 1.85 | 3.35 | 1.4 | 1.16 | 1.13 | 0.875 | 0.819 |
| q3 · step ~26,400 | 1.76 | 3.89 | 1.39 | 1.18 | 1.8 | 1.27 | 1.17 |
| q3 · step ~32,266 | 1.65 | 4.24 | 1.41 | 1.26 | 1.29 | 1.43 | 1.25 |
| q3 · step ~41,066 | 1.3 | 4.28 | 0.907 | 0.953 | 1.71 | 0.957 | 0.958 |
| q3 · step ~46,933 | 1.11 | 3.73 | 0.787 | · | 1.57 | 0.853 | 0.926 |
| q3 · step ~52,800 | 0.937 | 3.29 | · | · | 1.9 | 1.03 | 1.05 |
| q3 · step ~58,666 | 0.62 | · | · | · | 1.34 | 0.726 | 0.765 |
| q3 · step ~64,533 | 0.512 | · | · | · | 1.91 | 0.856 | 0.834 |
| q3 · step ~70,400 | 0.627 | · | · | · | 1.39 | 0.725 | 0.704 |

（共 24 个点，均匀取 12 个，含首尾）

每层：一整个训练 step（所有 micro-batch、所有 rank）里分到 token 最多的 expert ÷ 平均值 − 1（DeepSeek-V3 的 MaxVio，0 = 完全均衡）；这里是所有层的平均。

**〔指标：MaxVio（最差层）〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 8.32 | 7.37 | 5.07 | 4.54 | 2.85 | 2.71 | 1.89 | 1.75 | 1.57 | 1.23 |
| q1 · step ~3,375 | 10.3 | 7.62 | 5.18 | 5.86 | 3.19 | 3 | 1.95 | 1.92 | 1.98 | 1.93 |
| q1 · step ~4,558 | 8.81 | 6.2 | 6.91 | 3.03 | 4.25 | 3.52 | 2 | 1.95 | 1.71 | 1.47 |
| q1 · step ~5,741 | 4.62 | 5.41 | 4.97 | 5.28 | 3.01 | 2.65 | 1.68 | 1.39 | 1.29 | 1.67 |
| q1 · step ~6,925 | 4.61 | 4.57 | 6.65 | 5.28 | 4.52 | 2.89 | 1.72 | 1.9 | 1.8 | 1.43 |
| q1 · step ~8,108 | 4.91 | 3.45 | 7.19 | 3.08 | 5.09 | 1.97 | 1.56 | 0.988 | 0.962 | 0.927 |
| q1 · step ~9,883 | 4.82 | 3.15 | 3.39 | 2.44 | 4.56 | 1.83 | 2.46 | 1.65 | 1.6 | 1.79 |
| q1 · step ~11,066 | 3.59 | 4.01 | 4.28 | 2.54 | 5.82 | 1.81 | 2.03 | 1.44 | 1.27 | 1.31 |
| q1 · step ~12,250 | 3.98 | 4.3 | 3.63 | 3.26 | 5.32 | 1.19 | 1.88 | 1.35 | 1.45 | 1.51 |
| q1 · step ~13,433 | 3.71 | 2.58 | 2.51 | 1.1 | 4.25 | 0.892 | 2.04 | 1.09 | 1.28 | 1.17 |
| q1 · step ~14,616 | 1.31 | 1.21 | 1.83 | 1.14 | 5.31 | 1.14 | 1.78 | 1.2 | 1.05 | 1.05 |
| q1 · step ~15,800 | 0.763 | 0.682 | 1.31 | 0.879 | 4.64 | 0.856 | 3.1 | 1.47 | 1.14 | 1.11 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 |
| q1 · step ~125 | 13.1 | 1.95 | 2.16 | 22.7 | 12.9 | 12.5 | 17.2 | 10.3 | 1.99 | 2.11 |
| q1 · step ~312 | 3.73 | 1.82 | 1.45 | 4.32 | 3.77 | 8.19 | 5.82 | 4.07 | 1.17 | 1.3 |
| q1 · step ~437 | 4.02 | 2.05 | 1.19 | 4.64 | 3.87 | 4.44 | 2.99 | 3.96 | 1.4 | 1.15 |
| q1 · step ~562 | 3.61 | 1.95 | 2.08 | 6.51 | 5.9 | 4.79 | 4.83 | 3.24 | 1.98 | 1.82 |
| q1 · step ~750 | 4.02 | 1.54 | 0.856 | 4.88 | 7.96 | 5.51 | 7.45 | 4.48 | 1 | 1.26 |
| q1 · step ~812 | 5.69 | 1.55 | 1.36 | 4.22 | 7.81 | 7 | 3.93 | 2.59 | 1.31 | 1.1 |
| q1 · step ~1,062 | 3.63 | 1.66 | 1.1 | 4.56 | 5.93 | 7.44 | 2.2 | 3.27 | 1.34 | 0.979 |
| q1 · step ~1,125 | 13.7 | 2.08 | 1.44 | 4.69 | 9.22 | 10.1 | 3.37 | 3.53 | 1.54 | 1.1 |
| q1 · step ~1,250 | 7.79 | 1.99 | 1.88 | 4.77 | 6.95 | 6.93 | 7.61 | 3.89 | 1.28 | 1.45 |
| q1 · step ~1,437 | 3.84 | 1.37 | 0.99 | 5.09 | 9.26 | 7.73 | 2.89 | 3.48 | 1.29 | 1.35 |
| q1 · step ~1,500 | 3.63 | 1.63 | 1.01 | 6.56 | 5.89 | 8.96 | 5.67 | 3.2 | 1.47 | 1.3 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | bias 更新率 ×0.5 | bias 更新率 ×0.25 | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3 + 1% LR warmup | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 7.89 | 6.05 | 3.61 | 2.94 | 2.93 | 2.68 | 1.71 | 1.57 | 1.52 | 1.5 |
| q1 · step ~1,975 | 8.49 | 7.67 | 7.38 | 7.42 | 3.46 | 3 | 1.24 | 1.79 | 1.46 | 1.57 |
| q1 · step ~3,291 | 6.68 | 7.8 | 5.13 | 4.97 | 2.89 | 3.46 | 1.61 | 2.22 | 1.15 | 1.07 |
| q1 · step ~4,608 | 5.62 | 4.98 | 7.04 | 3.24 | 3.98 | 2.63 | 1.15 | 2.94 | 0.924 | 1.9 |
| q1 · step ~5,925 | 5.75 | 5.94 | 5.76 | 2.91 | 4.93 | 2.96 | 0.93 | 2.29 | 0.972 | 1.05 |
| q1 · step ~7,241 | 4.62 | 5.85 | 5.86 | 3.06 | 6.75 | 2.86 | 1.49 | 1.84 | 1.39 | 1.27 |
| q1 · step ~9,216 | 3.52 | 3.42 | 4.67 | 3.01 | 6.35 | 2.66 | 0.935 | 1.74 | 1.24 | 1.19 |
| q1 · step ~10,533 | 4.03 | 4.46 | 5.97 | 3.17 | 5.59 | 1.17 | 0.807 | 1.94 | 0.877 | 0.883 |
| q1 · step ~11,850 | 3.76 | 6.14 | 2.85 | 2.15 | 4.59 | 1.34 | 1.62 | 2.61 | 2.14 | 2.22 |
| q1 · step ~13,166 | 2.26 | 2.81 | 3.22 | 1.35 | 3.46 | 1.05 | 1.25 | 2.24 | 1.34 | 1.12 |
| q1 · step ~14,483 | 1.36 | 1.46 | 2.14 | 1.04 | 2.89 | 1.08 | 1.35 | 1.82 | 1.44 | 1.42 |
| q1 · step ~15,800 | 0.682 | 0.763 | 1.31 | 0.879 | 4.64 | 0.856 | 1.11 | 3.1 | 1.14 | 1.47 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | bias 更新率 ×0.5 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup | QBX：全局精确 quantile（Kimi K3 的做法） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 6.43 | 5.33 | 5.24 | 5.09 | 4.09 | 3.62 | 1.75 | 1.31 | 1.12 | 1.09 |
| q2 · step ~7,812 | 3.96 | 5.58 | 3.4 | 4.55 | 4.5 | 4.93 | 2.91 | 1.25 | 1.42 | 1.41 |
| q2 · step ~10,554 | 4.32 | 4.81 | 3.4 | 5.75 | 9.6 | 2.77 | 1.64 | 0.982 | 1.04 | 1.09 |
| q2 · step ~13,295 | 3.03 | 4.34 | 2.25 | 5.96 | 9.66 | 2.74 | 2.42 | 1.1 | 0.954 | 1.75 |
| q2 · step ~16,037 | 8.34 | 6.37 | 2.59 | 5.31 | 5.98 | 2.15 | 2.31 | 1.43 | 1.42 | 1.52 |
| q2 · step ~18,779 | 5.11 | 4.28 | 1.73 | 4.99 | 9.2 | 2.04 | 1.79 | 1.19 | 1.36 | 1.39 |
| q2 · step ~22,891 | 3.15 | 3.51 | 2.06 | 4.49 | 6.9 | 1.47 | 3.42 | 1.91 | 1.89 | 1.52 |
| q2 · step ~25,633 | 3.49 | 3.84 | 1.42 | 2.51 | 6.94 | 1.31 | 1.87 | 1.24 | 1.02 | 1.31 |
| q2 · step ~28,375 | 1.6 | 3.22 | 1.31 | 1.98 | 6.96 | 1.43 | 3.1 | 1.91 | 1.75 | 1.99 |
| q2 · step ~31,116 | 0.85 | 3 | 1.07 | 1.51 | 8.4 | 1.46 | 2.44 | 1.19 | 1.45 | 1.26 |
| q2 · step ~33,858 | 0.769 | 2.09 | 0.726 | 1 | 5.96 | 0.961 | 2.96 | 1.33 | 1.19 | 1.24 |
| q2 · step ~36,600 | 0.807 | 1.11 | 1.09 | 0.827 | 8.37 | 1.22 | 2.53 | 1.08 | · | 2.35 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 27.7 | 24.7 | 21.9 | 19.5 | 17.4 | 16.9 | 2.48 | 2.26 | 1.99 | 1.31 |
| q2 · step ~450 | 5.43 | 3.93 | 3.94 | 6.35 | 3.59 | 4.66 | 2.33 | 1.03 | 1.26 | 1.39 |
| q2 · step ~750 | 4.49 | 4.71 | 6.14 | 6.52 | 5.55 | 3.09 | 1.93 | 1.26 | 0.937 | 0.708 |
| q2 · step ~1,050 | 4.8 | 2.97 | 7.53 | 7.6 | 4.9 | 3 | 1.67 | 1.12 | 0.962 | 1.19 |
| q2 · step ~1,350 | 3.97 | 5.2 | 10.9 | 6.34 | 4.08 | 4.41 | 1.78 | 0.711 | 0.811 | 0.829 |
| q2 · step ~1,650 | 3.95 | 4.39 | 7.64 | 7.39 | 5.81 | 3.12 | 1.78 | 1.17 | 1.16 | 0.922 |
| q2 · step ~2,100 | 3.22 | 3.4 | 5.09 | 5.38 | 6.2 | 2.88 | 3.57 | 1.04 | 1.89 | 1.36 |
| q2 · step ~2,400 | 3.4 | 3.6 | 9.78 | 4.92 | 3.8 | 3.79 | 2.76 | 1.49 | 1.55 | 1.17 |
| q2 · step ~2,700 | 3.35 | 4.57 | 4.33 | 6.5 | 6.32 | 4.04 | 2.04 | 1.39 | 1.5 | 1.33 |
| q2 · step ~3,000 | 3.83 | 4.43 | 6.51 | 9.05 | 4.27 | 4.71 | 1.88 | 1.34 | 1.51 | 1.22 |
| q2 · step ~3,300 | 3.27 | 4.27 | 6.18 | 4.85 | 6.42 | 4.84 | 2.36 | 1.04 | 1.35 | 0.976 |
| q2 · step ~3,600 | 5.03 | 5.08 | 4.04 | 7.45 | 5.66 | 3.67 | 1.7 | 1.28 | 1.22 | 0.883 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | bias 更新率 ×0.25 | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.5 | router 每行单独 hyperball（pin） | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 7.92 | 7.02 | 5.84 | 5.52 | 4.03 | 3.56 | 1.64 | 1.36 | 1.1 | 0.874 |
| q2 · step ~4,575 | 5.78 | 5.86 | 7.21 | 8.9 | 4.04 | 4.41 | 2.32 | 1.55 | 1.55 | 1.72 |
| q2 · step ~7,625 | 7.58 | 6.19 | 3.98 | 6.33 | 3.76 | 4.45 | 2.82 | 1.02 | 1.09 | 1.13 |
| q2 · step ~10,675 | 5.93 | 5.75 | 5.7 | 5.7 | 3.33 | 2.71 | 2.26 | 1.51 | 1.15 | 1.11 |
| q2 · step ~13,725 | 9.22 | 5.16 | 4.74 | 4.72 | 2.59 | 2.34 | 2.13 | 1.36 | 0.958 | 1.21 |
| q2 · step ~16,775 | 6.49 | 4.05 | 7.56 | 3.59 | 2 | 1.65 | 2.73 | 1.52 | 1.79 | 1.33 |
| q2 · step ~21,350 | 9.9 | 3.92 | 3.61 | 5.18 | 2.11 | 1.17 | 1.85 | 1.05 | 0.978 | 1.26 |
| q2 · step ~24,400 | 6.07 | 4.67 | 5.28 | 3.65 | 1.49 | 1.28 | 2.31 | 1.54 | 1.43 | 1.47 |
| q2 · step ~27,450 | 6.85 | 5.28 | 2.21 | 3.93 | 1.24 | 1.39 | 4.03 | 1.95 | 2.07 | 2.24 |
| q2 · step ~30,500 | 5.21 | 3.88 | 1.27 | 1.45 | 0.924 | 1.36 | 2.21 | 1.63 | 1.26 | 1.32 |
| q2 · step ~33,550 | 5.99 | 2.93 | 0.736 | 0.975 | 0.685 | 0.878 | 2.82 | 0.916 | 0.875 | 1.19 |
| q2 · step ~36,600 | 8.37 | 1.11 | 0.807 | 0.827 | 1.09 | 1.22 | 2.53 | 1.08 | 2.35 | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | router 每行单独 hyperball（pin） | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 5.63 | 5.31 | 5.16 | 4.45 | 1.55 | 1.09 | 0.907 |
| q3 · step ~15,012 | 1.99 | 6.37 | 3.44 | 2.07 | 1.93 | 1.12 | 1.68 |
| q3 · step ~20,287 | 3.72 | 9.57 | 5 | 2.5 | 2.3 | 1.26 | 1.15 |
| q3 · step ~25,562 | 4.42 | 10.1 | 3.71 | 1.83 | 2.78 | 1.92 | 2.12 |
| q3 · step ~30,837 | 2.45 | 10.3 | 3.83 | 1.94 | 2.91 | 1.25 | 1.5 |
| q3 · step ~36,112 | 2.08 | 12.1 | 2.86 | 1.8 | 2.09 | 1.35 | 1.16 |
| q3 · step ~44,025 | 2.18 | 8.57 | 3.77 | 1.69 | 2.57 | 1.58 | 1.54 |
| q3 · step ~49,300 | 1.75 | 10.5 | 1.84 | · | 3.05 | 1.44 | 1.52 |
| q3 · step ~54,575 | · | · | 1.87 | · | 2.1 | 1.4 | 1.38 |
| q3 · step ~59,850 | · | · | 0.897 | · | 2.23 | 1.87 | 1.92 |
| q3 · step ~65,125 | · | · | 0.929 | · | 2.51 | 1.41 | 1.36 |
| q3 · step ~70,400 | · | · | 1.16 | · | 3.2 | 1.26 | 1.22 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 24.8 | 15.1 | 8.73 | 6.51 | 1.99 | 1.83 | 1.56 |
| q3 · step ~875 | 6.01 | 3.2 | 2.89 | 3.97 | 2.28 | 1.06 | 1.09 |
| q3 · step ~1,458 | 3.72 | 3.13 | 3.21 | 5.23 | 1.58 | 0.991 | 0.771 |
| q3 · step ~2,041 | 2.61 | 3.25 | 3.31 | 5.39 | 2.58 | 1.37 | 1.11 |
| q3 · step ~2,625 | 4.2 | 4.19 | 3.36 | 3.58 | 1.96 | 1.63 | 1.45 |
| q3 · step ~3,208 | 4.42 | 2.64 | 3.87 | 4.32 | 1.76 | 1.25 | 1.17 |
| q3 · step ~4,083 | 2.68 | 3.21 | 3.65 | 4.29 | 1.96 | 1.08 | 1.34 |
| q3 · step ~4,666 | 3.45 | 3.7 | 3.27 | 3.39 | 1.58 | 2.15 | 0.929 |
| q3 · step ~5,250 | 2.87 | 4.31 | 4.2 | 5.42 | 1.86 | 1.17 | 1.1 |
| q3 · step ~5,833 | 3.12 | 3.06 | 4.39 | 6.22 | 1.6 | 1.17 | 1.17 |
| q3 · step ~6,416 | 4.65 | 2.93 | 3.58 | 6.28 | 1.87 | 1.76 | 1.69 |
| q3 · step ~7,000 | 3.12 | 2.63 | 3.13 | 4.88 | 1.98 | 1.52 | 1.5 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 5.01 | 2.89 | 2.71 | 2.71 | 2.2 | 1.84 | 1.28 |
| q3 · step ~8,800 | 3.5 | 2.95 | 3.64 | 4.3 | 2.75 | 1.96 | 1.89 |
| q3 · step ~14,666 | 5.56 | 3.81 | 9.68 | 2.58 | 1.67 | 0.972 | 1.07 |
| q3 · step ~20,533 | 3.43 | 2.08 | 6.87 | 3.39 | 2.37 | 1.6 | 1.62 |
| q3 · step ~26,400 | 3.35 | 1.81 | 10.7 | 3.35 | 2.54 | 1.81 | 1.77 |
| q3 · step ~32,266 | 4.04 | 2.3 | 11.2 | 2.46 | 1.69 | 2.08 | 1.94 |
| q3 · step ~41,066 | 2.96 | 1.76 | 12.6 | 1.7 | 3.58 | 3 | 2.52 |
| q3 · step ~46,933 | 2.68 | · | 13.3 | 1.38 | 2.93 | 1.71 | 1.87 |
| q3 · step ~52,800 | 2.53 | · | 8.39 | · | 2.91 | 1.72 | 1.61 |
| q3 · step ~58,666 | 1.28 | · | · | · | 2.55 | 1.24 | 1.35 |
| q3 · step ~64,533 | 0.719 | · | · | · | 2.63 | 1.47 | 1.22 |
| q3 · step ~70,400 | 1.16 | · | · | · | 3.2 | 1.26 | 1.22 |

（共 24 个点，均匀取 12 个，含首尾）

同上，取最不均衡的那一层。

**〔指标：dead expert (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 只用 expert bias（去掉 seq aux） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | QBX：全局精确 quantile（Kimi K3 的做法） | router 每行单独 hyperball（pin） | QBK3 + 1% LR warmup | router 用 AdamW（LR ×0.19） | QB：Quantile Balancing（分位数均衡） |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 0.287% | 0.264% | 0.218% | 0.149% | 0.0804% | 0.0804% | 0.046% | 0.046% | 0.0115% | 0% |
| q1 · step ~3,375 | 0.241% | 0.0919% | 0.184% | 0.115% | 0.0689% | 0.0689% | 0.0804% | 0.0574% | 0.0345% | 0% |
| q1 · step ~4,558 | 0.23% | 0.126% | 0.23% | 0.138% | 0.046% | 0.126% | 0.0345% | 0.161% | 0.046% | 0% |
| q1 · step ~5,741 | 0.184% | 0.138% | 0.172% | 0.0345% | 0.0574% | 0% | 0.023% | 0.0115% | 0% | 0% |
| q1 · step ~6,925 | 0.184% | 0.0574% | 0.126% | 0% | 0.023% | 0% | 0.0115% | 0% | 0.0345% | 0% |
| q1 · step ~8,108 | 0.218% | 0.149% | 0.126% | 0% | 0.0345% | 0% | 0% | 0% | 0.0115% | 0% |
| q1 · step ~9,883 | 0.0804% | 0.0115% | 0.0689% | 0.103% | 0% | 0.126% | 0% | 0.138% | 0.0115% | 0% |
| q1 · step ~11,066 | 0.0345% | 0.0345% | 0.046% | 0% | 0% | 0% | 0% | 0% | 0.0115% | 0% |
| q1 · step ~12,250 | 0.023% | 0% | 0.0345% | 0.103% | 0% | 0.0689% | 0% | 0.126% | 0.0115% | 0% |
| q1 · step ~13,433 | 0.0115% | 0% | 0.023% | 0% | 0% | 0% | 0% | 0% | 0.023% | 0% |
| q1 · step ~14,616 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~15,800 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% |
| q1 · step ~125 | 3.33% | 0% | 0.264% | 17.8% | 4.49% | 5.4% | 5.77% | 2.52% | 0.218% | 0.368% |
| q1 · step ~312 | 0.954% | 0% | 0.046% | 1.82% | 0.942% | 1.67% | 1.21% | 0.758% | 0% | 0.023% |
| q1 · step ~437 | 0.793% | 0% | 0% | 3.01% | 0.712% | 0.85% | 0.689% | 0.793% | 0% | 0% |
| q1 · step ~562 | 0.54% | 0% | 0% | 2.47% | 0.747% | 0.701% | 0.31% | 0.586% | 0% | 0% |
| q1 · step ~750 | 0.31% | 0% | 0.103% | 1.14% | 0.597% | 0.896% | 0.0689% | 0.184% | 0.0115% | 0.0115% |
| q1 · step ~812 | 0.172% | 0% | 0.0115% | 0.609% | 0.448% | 0.793% | 0.0919% | 0.0804% | 0% | 0.023% |
| q1 · step ~1,062 | 0.0574% | 0% | 0% | 0.207% | 0.264% | 0.471% | 0.0689% | 0.023% | 0% | 0% |
| q1 · step ~1,125 | 0.138% | 0% | 0.138% | 0.253% | 0.391% | 0.655% | 0.0574% | 0% | 0.161% | 0.115% |
| q1 · step ~1,250 | 0.0804% | 0% | 0% | 0.23% | 0.241% | 0.563% | 0.0919% | 0.0689% | 0.0115% | 0% |
| q1 · step ~1,437 | 0.0919% | 0% | 0% | 0.276% | 0.345% | 0.425% | 0.0574% | 0.0574% | 0.0574% | 0% |
| q1 · step ~1,500 | 0.172% | 0% | 0.023% | 0.195% | 0.322% | 0.517% | 0.0689% | 0.0574% | 0.103% | 0.023% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.25 | bias 更新率 ×0.5 | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 1.76% | 0.816% | 0.724% | 0.31% | 0.287% | 0.126% | 0.0115% | 0% | 0% | 0% |
| q1 · step ~1,975 | 0.264% | 0.276% | 0.253% | 0.0689% | 0.161% | 0.0345% | 0.0345% | 0% | 0% | 0% |
| q1 · step ~3,291 | 0.126% | 0.264% | 0.195% | 0.0345% | 0.0689% | 0.0115% | 0.0689% | 0% | 0% | 0% |
| q1 · step ~4,608 | 0.184% | 0.149% | 0.046% | 0.0574% | 0.0919% | 0.023% | 0.0115% | 0% | 0% | 0% |
| q1 · step ~5,925 | 0.103% | 0.195% | 0.138% | 0.0345% | 0.0804% | 0.0345% | 0.023% | 0% | 0.023% | 0.023% |
| q1 · step ~7,241 | 0.103% | 0.103% | 0.103% | 0% | 0.0345% | 0.023% | 0% | 0% | 0% | 0% |
| q1 · step ~9,216 | 0.0804% | 0.0689% | 0.0689% | 0% | 0.023% | 0.023% | 0% | 0% | 0% | 0% |
| q1 · step ~10,533 | 0.023% | 0.023% | 0.0115% | 0% | 0.0115% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~11,850 | 0.023% | 0.0115% | 0.023% | 0% | 0% | 0.0574% | 0% | 0% | 0% | 0% |
| q1 · step ~13,166 | 0% | 0.0115% | 0% | 0% | 0% | 0.0115% | 0% | 0% | 0% | 0% |
| q1 · step ~14,483 | 0.0115% | 0% | 0% | 0% | 0% | 0.0115% | 0.023% | 0% | 0.0115% | 0.046% |
| q1 · step ~15,800 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 0.178% | 0.0849% | 0.0679% | 0.051% | 0.0255% | 0.0255% | 0% | 0% | 0% | 0% |
| q2 · step ~7,812 | 0.127% | 0.102% | 0.0934% | 0.017% | 0.0934% | 0.0425% | 0% | 0.0255% | 0.0679% | 0.017% |
| q2 · step ~10,554 | 0.127% | 0.161% | 0.0255% | 0.0255% | 0.051% | 0.0255% | 0% | 0% | 0% | 0% |
| q2 · step ~13,295 | 0.11% | 0.119% | 0.00849% | 0.00849% | 0.034% | 0.00849% | 0% | 0.051% | 0.0425% | 0.051% |
| q2 · step ~16,037 | 0.0764% | 0.0679% | 0% | 0% | 0.0255% | 0.0425% | 0% | 0% | 0% | 0% |
| q2 · step ~18,779 | 0.0255% | 0.0425% | 0% | 0% | 0.017% | 0.017% | 0% | 0.034% | 0.034% | 0.0594% |
| q2 · step ~22,891 | 0.051% | 0% | 0% | 0% | 0% | 0.0255% | 0% | 0.017% | 0.00849% | 0.017% |
| q2 · step ~25,633 | 0.00849% | 0.00849% | 0% | 0% | 0% | 0.0679% | 0% | 0.051% | 0.051% | 0.0425% |
| q2 · step ~28,375 | 0% | 0% | 0% | 0% | 0% | 0.11% | 0% | 0.034% | 0.0255% | 0.0255% |
| q2 · step ~31,116 | 0% | 0% | 0% | 0% | 0% | 0.051% | 0% | 0.00849% | 0.00849% | 0% |
| q2 · step ~33,858 | 0% | 0% | 0% | 0% | 0% | 0.0594% | 0% | 0.11% | 0.0849% | 0.0764% |
| q2 · step ~36,600 | 0% | 0% | 0% | 0% | 0% | 0.102% | 0% | 0.17% | 0.17% | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3 + 1% LR warmup | QB：Quantile Balancing（分位数均衡） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 21.1% | 4.67% | 4.39% | 3.75% | 2.67% | 2% | 0.238% | 0.161% | 0.144% | 0% |
| q2 · step ~450 | 2.67% | 0.654% | 0.493% | 0.484% | 0.73% | 0.662% | 0% | 0% | 0% | 0% |
| q2 · step ~750 | 1.28% | 0.289% | 0.535% | 0.331% | 0.187% | 0.127% | 0.034% | 0.034% | 0.051% | 0% |
| q2 · step ~1,050 | 0.221% | 0.17% | 0.459% | 0.212% | 0.102% | 0.0425% | 0% | 0% | 0% | 0% |
| q2 · step ~1,350 | 0.11% | 0.0934% | 0.382% | 0.229% | 0.153% | 0.034% | 0.017% | 0.00849% | 0.0594% | 0% |
| q2 · step ~1,650 | 0.0849% | 0.051% | 0.229% | 0.17% | 0.0679% | 0.034% | 0% | 0% | 0% | 0% |
| q2 · step ~2,100 | 0.161% | 0.0849% | 0.238% | 0.246% | 0.136% | 0.0425% | 0.0764% | 0.0255% | 0.051% | 0% |
| q2 · step ~2,400 | 0.0594% | 0.195% | 0.255% | 0.11% | 0.0679% | 0.0425% | 0% | 0% | 0% | 0% |
| q2 · step ~2,700 | 0.119% | 0.0679% | 0.161% | 0.178% | 0.0594% | 0.00849% | 0.00849% | 0.017% | 0% | 0% |
| q2 · step ~3,000 | 0.127% | 0.0594% | 0.195% | 0.136% | 0.17% | 0.017% | 0% | 0% | 0% | 0% |
| q2 · step ~3,300 | 0.0849% | 0.0255% | 0.204% | 0.11% | 0.0679% | 0.0679% | 0% | 0% | 0% | 0% |
| q2 · step ~3,600 | 0.0934% | 0.017% | 0.161% | 0.127% | 0.0849% | 0.051% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 0.289% | 0.187% | 0.11% | 0.0934% | 0.0849% | 0.0425% | 0.0425% | 0.0255% | 0.017% | 0% |
| q2 · step ~4,575 | 0.136% | 0.0934% | 0.0679% | 0.0679% | 0.0255% | 0.051% | 0.136% | 0.0849% | 0.102% | 0% |
| q2 · step ~7,625 | 0.17% | 0.0764% | 0.127% | 0.0934% | 0.0425% | 0.034% | 0.051% | 0.034% | 0.00849% | 0% |
| q2 · step ~10,675 | 0.161% | 0.0849% | 0.0764% | 0.034% | 0.017% | 0.034% | 0.0255% | 0.051% | 0.017% | 0% |
| q2 · step ~13,725 | 0.0679% | 0.0764% | 0.0425% | 0.017% | 0.0594% | 0.0255% | 0.017% | 0.0255% | 0.017% | 0% |
| q2 · step ~16,775 | 0.119% | 0.0594% | 0.017% | 0% | 0.017% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~21,350 | 0.051% | 0.017% | 0.00849% | 0% | 0.0425% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~24,400 | 0.017% | 0.0255% | 0% | 0% | 0.017% | 0% | 0.00849% | 0.00849% | 0% | 0% |
| q2 · step ~27,450 | 0.017% | 0% | 0% | 0% | 0.017% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~30,500 | 0% | 0% | 0% | 0% | 0.0764% | 0% | 0% | 0.017% | 0.00849% | 0% |
| q2 · step ~33,550 | 0% | 0% | 0% | 0% | 0.034% | 0% | 0% | 0.0764% | 0% | 0% |
| q2 · step ~36,600 | 0% | 0% | 0% | 0% | 0.102% | 0% | 0.17% | · | 0.17% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | QBX：全局精确 quantile（Kimi K3 的做法） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 用 AdamW（LR ×0.19） | QB：Quantile Balancing（分位数均衡） |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 0.0337% | 0.0337% | 0.0202% | 0.0202% | 0.0202% | 0.00673% | 0% |
| q3 · step ~15,012 | 0.0943% | 0.0202% | 0.0741% | 0.0202% | 0.0876% | 0.0202% | 0% |
| q3 · step ~20,287 | 0.0337% | 0% | 0% | 0.00673% | 0% | 0.0135% | 0% |
| q3 · step ~25,562 | 0.0404% | 0.00673% | 0.0471% | 0% | 0.0673% | 0.0808% | 0% |
| q3 · step ~30,837 | 0.0404% | 0.0135% | 0.0876% | 0% | 0.0673% | 0.0404% | 0% |
| q3 · step ~36,112 | 0% | 0% | 0.0135% | 0% | 0.00673% | 0.0404% | 0% |
| q3 · step ~44,025 | 0% | 0% | 0.00673% | 0% | 0.00673% | 0.0539% | 0% |
| q3 · step ~49,300 | 0% | · | 0% | 0% | 0% | 0.0202% | 0% |
| q3 · step ~54,575 | 0% | · | 0.337% | · | 0.323% | · | 0.00673% |
| q3 · step ~59,850 | 0% | · | 0.0202% | · | 0.0202% | · | 0% |
| q3 · step ~65,125 | 0% | · | 0.0943% | · | 0.101% | · | 0% |
| q3 · step ~70,400 | 0% | · | 0.0876% | · | 0.0808% | · | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 4.98% | 1.04% | 0.162% | 0.0876% | 0.0135% | 0% | 0% |
| q3 · step ~875 | 0.99% | 0.0741% | 0.0471% | 0.0337% | 0.0337% | 0% | 0.0673% |
| q3 · step ~1,458 | 0.0808% | 0.0539% | 0.00673% | 0.0606% | 0% | 0% | 0% |
| q3 · step ~2,041 | 0.0404% | 0.0337% | 0.0404% | 0.121% | 0.0808% | 0% | 0.0471% |
| q3 · step ~2,625 | 0.0404% | 0.0135% | 0.0202% | 0.0404% | 0.00673% | 0% | 0% |
| q3 · step ~3,208 | 0.0606% | 0.0337% | 0.0404% | 0.0404% | 0% | 0% | 0% |
| q3 · step ~4,083 | 0.0673% | 0.0269% | 0.0202% | 0.0471% | 0.141% | 0% | 0.195% |
| q3 · step ~4,666 | 0.0606% | 0.0337% | 0.0202% | 0.0471% | 0% | 0% | 0% |
| q3 · step ~5,250 | 0.0471% | 0.0135% | 0.0202% | 0.0741% | 0.0202% | 0% | 0.0202% |
| q3 · step ~5,833 | 0.0471% | 0.0202% | 0.0202% | 0.0673% | 0.108% | 0% | 0.121% |
| q3 · step ~6,416 | 0.0337% | 0.00673% | 0.0202% | 0.0539% | 0.00673% | 0% | 0.0269% |
| q3 · step ~7,000 | 0.0808% | 0.00673% | 0.0135% | 0.0404% | 0% | 0% | 0.00673% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 0.0741% | 0.0606% | 0.0269% | 0.0202% | 0.00673% | 0% | 0% |
| q3 · step ~8,800 | 0.0471% | 0.0539% | 0.0135% | 0.0202% | 0% | 0% | 0.00673% |
| q3 · step ~14,666 | 0.0269% | 0.0471% | 0.00673% | 0.00673% | 0% | 0% | 0% |
| q3 · step ~20,533 | 0.00673% | 0.0673% | 0.0202% | 0.00673% | 0% | 0% | 0% |
| q3 · step ~26,400 | 0.0135% | 0.0269% | 0.0471% | 0% | 0.0269% | 0% | 0.0404% |
| q3 · step ~32,266 | 0% | 0.0337% | 0.0337% | 0% | 0% | 0% | 0% |
| q3 · step ~41,066 | 0.00673% | 0% | 0.121% | 0% | 0% | 0% | 0% |
| q3 · step ~46,933 | · | 0% | 0.0337% | 0% | 0% | 0% | 0.0202% |
| q3 · step ~52,800 | · | 0% | 0.0539% | · | 0.0202% | 0% | 0% |
| q3 · step ~58,666 | · | 0% | · | · | 0.101% | 0% | 0.0404% |
| q3 · step ~64,533 | · | 0% | · | · | 0% | 0% | 0% |
| q3 · step ~70,400 | · | 0% | · | · | 0.0808% | 0% | 0.0876% |

（共 24 个点，均匀取 12 个，含首尾）

分到的 token 不到平均值 10% 的 expert 数，占（层数 × 128）的百分比。

**〔指标：|bias| 最大〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | router 用 AdamW（LR ×0.19） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 0.482 | 0.41 | 0.356 | 0.322 | 0.309 | 0.185 | 0.075 | 0.0725 |
| q1 · step ~3,375 | 0.766 | 0.598 | 0.512 | 0.44 | 0.457 | 0.261 | 0.0747 | 0.075 |
| q1 · step ~4,558 | 1.04 | 0.782 | 0.67 | 0.576 | 0.591 | 0.337 | 0.0771 | 0.0778 |
| q1 · step ~5,741 | 1.31 | 0.95 | 0.818 | 0.722 | 0.726 | 0.41 | 0.0801 | 0.0812 |
| q1 · step ~6,925 | 1.56 | 1.11 | 0.956 | 0.882 | 0.851 | 0.479 | 0.08 | 0.0817 |
| q1 · step ~8,108 | 1.8 | 1.25 | 1.07 | 1.08 | 0.973 | 0.547 | 0.0802 | 0.0817 |
| q1 · step ~9,883 | 2.09 | 1.42 | 1.2 | 1.35 | 1.12 | 0.64 | 0.0804 | 0.0834 |
| q1 · step ~11,066 | 2.27 | 1.52 | 1.26 | 1.54 | 1.22 | 0.693 | 0.0792 | 0.0858 |
| q1 · step ~12,250 | 2.42 | 1.58 | 1.3 | 1.72 | 1.29 | 0.744 | 0.0781 | 0.0823 |
| q1 · step ~13,433 | 2.56 | 1.63 | 1.33 | 1.89 | 1.34 | 0.79 | 0.0781 | 0.0862 |
| q1 · step ~14,616 | 2.68 | 1.68 | 1.38 | 2.05 | 1.37 | 0.822 | 0.0711 | 0.0807 |
| q1 · step ~15,800 | 2.79 | 1.73 | 1.42 | 2.21 | 1.4 | 0.836 | 0.0729 | 0.0798 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | bias 更新率 ×0.5 | bias 更新率 ×0.25 |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0.0952 | 0.0952 | 0.001 | 0.001 | 0.001 | 0.001 | 0.0005 | 0.0003 |
| q1 · step ~125 | 0.509 | 0.492 | 0.1 | 0.1 | 0.1 | 0.1 | 0.05 | 0.025 |
| q1 · step ~312 | 0.217 | 0.34 | 0.266 | 0.298 | 0.246 | 0.256 | 0.149 | 0.075 |
| q1 · step ~437 | 0.147 | 0.201 | 0.22 | 0.29 | 0.224 | 0.206 | 0.178 | 0.0995 |
| q1 · step ~562 | 0.127 | 0.149 | 0.192 | 0.252 | 0.206 | 0.186 | 0.168 | 0.123 |
| q1 · step ~750 | 0.104 | 0.108 | 0.194 | 0.206 | 0.204 | 0.196 | 0.155 | 0.127 |
| q1 · step ~812 | 0.0938 | 0.0978 | 0.206 | 0.21 | 0.212 | 0.202 | 0.155 | 0.123 |
| q1 · step ~1,062 | 0.0846 | 0.0874 | 0.23 | 0.238 | 0.226 | 0.22 | 0.176 | 0.118 |
| q1 · step ~1,125 | 0.083 | 0.0817 | 0.25 | 0.256 | 0.236 | 0.234 | 0.185 | 0.121 |
| q1 · step ~1,250 | 0.0855 | 0.0786 | 0.264 | 0.276 | 0.246 | 0.244 | 0.198 | 0.124 |
| q1 · step ~1,437 | 0.073 | 0.0768 | 0.296 | 0.32 | 0.26 | 0.27 | 0.221 | 0.138 |
| q1 · step ~1,500 | 0.0763 | 0.0726 | 0.31 | 0.342 | 0.268 | 0.284 | 0.233 | 0.148 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.5 | bias 更新率 ×0.25 | QBK3 + 1% LR warmup | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 0.22 | 0.204 | 0.188 | 0.182 | 0.154 | 0.131 | 0.126 | 0.106 |
| q1 · step ~1,975 | 0.434 | 0.302 | 0.334 | 0.376 | 0.283 | 0.173 | 0.0722 | 0.074 |
| q1 · step ~3,291 | 0.742 | 0.428 | 0.498 | 0.582 | 0.443 | 0.258 | 0.075 | 0.0732 |
| q1 · step ~4,608 | 1.07 | 0.586 | 0.684 | 0.796 | 0.606 | 0.341 | 0.0772 | 0.0764 |
| q1 · step ~5,925 | 1.35 | 0.747 | 0.843 | 0.978 | 0.748 | 0.422 | 0.0818 | 0.0802 |
| q1 · step ~7,241 | 1.62 | 0.932 | 0.986 | 1.15 | 0.884 | 0.496 | 0.0834 | 0.0782 |
| q1 · step ~9,216 | 1.99 | 1.26 | 1.16 | 1.37 | 1.07 | 0.605 | 0.0846 | 0.0792 |
| q1 · step ~10,533 | 2.2 | 1.46 | 1.24 | 1.48 | 1.18 | 0.669 | 0.0879 | 0.0818 |
| q1 · step ~11,850 | 2.38 | 1.66 | 1.29 | 1.56 | 1.27 | 0.73 | 0.0888 | 0.0793 |
| q1 · step ~13,166 | 2.53 | 1.85 | 1.33 | 1.62 | 1.33 | 0.781 | 0.0827 | 0.0763 |
| q1 · step ~14,483 | 2.67 | 2.02 | 1.37 | 1.67 | 1.37 | 0.82 | 0.0818 | 0.0765 |
| q1 · step ~15,800 | 2.79 | 2.21 | 1.42 | 1.73 | 1.4 | 0.836 | 0.0798 | 0.0729 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 0.964 | 0.836 | 0.796 | 0.772 | 0.588 | 0.344 | 0.0876 | 0.0804 |
| q2 · step ~7,812 | 1.48 | 1.28 | 1.12 | 1.17 | 0.885 | 0.507 | 0.0937 | 0.0858 |
| q2 · step ~10,554 | 1.95 | 1.63 | 1.75 | 1.53 | 1.16 | 0.667 | 0.0933 | 0.0919 |
| q2 · step ~13,295 | 2.38 | 1.92 | 2.43 | 1.85 | 1.41 | 0.817 | 0.092 | 0.0915 |
| q2 · step ~16,037 | 2.78 | 2.19 | 3.18 | 2.15 | 1.67 | 0.968 | 0.092 | 0.0953 |
| q2 · step ~18,779 | 3.12 | 2.41 | 3.92 | 2.39 | 1.88 | 1.1 | 0.0926 | 0.101 |
| q2 · step ~22,891 | 3.56 | 2.7 | 5 | 2.67 | 2.18 | 1.3 | 0.0977 | 0.102 |
| q2 · step ~25,633 | 3.77 | 2.87 | 5.71 | 2.79 | 2.35 | 1.41 | 0.0951 | 0.0979 |
| q2 · step ~28,375 | 3.91 | 3 | 6.37 | 2.86 | 2.49 | 1.51 | 0.095 | 0.0991 |
| q2 · step ~31,116 | 3.99 | 3.14 | 7.02 | 2.9 | 2.58 | 1.6 | 0.0925 | 0.0983 |
| q2 · step ~33,858 | 4.07 | 3.27 | 7.63 | 2.97 | 2.63 | 1.65 | 0.09 | 0.101 |
| q2 · step ~36,600 | 4.19 | 3.41 | 8.24 | 3.07 | 2.67 | 1.67 | 0.0959 | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | bias 更新率 ×0.5 | bias 更新率 ×0.25 |
|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 0.569 | 0.403 | 0.1 | 0.1 | 0.1 | 0.1 | 0.05 | 0.025 |
| q2 · step ~450 | 0.173 | 0.258 | 0.234 | 0.334 | 0.242 | 0.22 | 0.188 | 0.0995 |
| q2 · step ~750 | 0.115 | 0.131 | 0.208 | 0.246 | 0.264 | 0.204 | 0.16 | 0.14 |
| q2 · step ~1,050 | 0.0984 | 0.0991 | 0.24 | 0.24 | 0.308 | 0.23 | 0.173 | 0.131 |
| q2 · step ~1,350 | 0.0936 | 0.0917 | 0.282 | 0.262 | 0.356 | 0.262 | 0.196 | 0.132 |
| q2 · step ~1,650 | 0.0855 | 0.0868 | 0.334 | 0.296 | 0.396 | 0.284 | 0.225 | 0.137 |
| q2 · step ~2,100 | 0.0838 | 0.0753 | 0.408 | 0.354 | 0.448 | 0.338 | 0.27 | 0.17 |
| q2 · step ~2,400 | 0.0836 | 0.0787 | 0.466 | 0.398 | 0.486 | 0.382 | 0.303 | 0.19 |
| q2 · step ~2,700 | 0.0843 | 0.0748 | 0.522 | 0.444 | 0.524 | 0.425 | 0.336 | 0.208 |
| q2 · step ~3,000 | 0.0842 | 0.077 | 0.584 | 0.492 | 0.558 | 0.466 | 0.368 | 0.225 |
| q2 · step ~3,300 | 0.0852 | 0.0766 | 0.64 | 0.538 | 0.594 | 0.51 | 0.396 | 0.241 |
| q2 · step ~3,600 | 0.0856 | 0.0797 | 0.709 | 0.604 | 0.64 | 0.566 | 0.441 | 0.262 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 0.382 | 0.318 | 0.282 | 0.28 | 0.213 | 0.133 | 0.0882 | 0.0832 |
| q2 · step ~4,575 | 0.74 | 0.874 | 0.752 | 0.702 | 0.538 | 0.317 | 0.0903 | 0.0803 |
| q2 · step ~7,625 | 1.08 | 1.45 | 1.25 | 1.14 | 0.864 | 0.496 | 0.0897 | 0.0856 |
| q2 · step ~10,675 | 1.77 | 1.97 | 1.64 | 1.54 | 1.17 | 0.675 | 0.0935 | 0.089 |
| q2 · step ~13,725 | 2.56 | 2.45 | 1.97 | 1.91 | 1.46 | 0.846 | 0.0922 | 0.0927 |
| q2 · step ~16,775 | 3.37 | 2.88 | 2.25 | 2.21 | 1.72 | 1.01 | 0.0967 | 0.0946 |
| q2 · step ~21,350 | 4.61 | 3.42 | 2.61 | 2.58 | 2.08 | 1.23 | 0.0932 | 0.0993 |
| q2 · step ~24,400 | 5.38 | 3.68 | 2.79 | 2.75 | 2.28 | 1.36 | 0.0914 | 0.101 |
| q2 · step ~27,450 | 6.15 | 3.87 | 2.96 | 2.84 | 2.45 | 1.48 | 0.0921 | 0.0999 |
| q2 · step ~30,500 | 6.86 | 3.97 | 3.1 | 2.89 | 2.56 | 1.58 | 0.0941 | 0.101 |
| q2 · step ~33,550 | 7.56 | 4.06 | 3.26 | 2.96 | 2.62 | 1.64 | 0.0953 | 0.101 |
| q2 · step ~36,600 | 8.24 | 4.19 | 3.41 | 3.07 | 2.67 | 1.67 | 0.0959 | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|
| q3 · step ~9,737 | 1.6 | 1.36 | 1.3 | 1.24 | 0.111 |
| q3 · step ~15,012 | 2.4 | 2 | 1.89 | 2.57 | 0.103 |
| q3 · step ~20,287 | 3.11 | 2.56 | 2.4 | 4.12 | 0.104 |
| q3 · step ~25,562 | 3.74 | 3.05 | 2.9 | 5.85 | 0.102 |
| q3 · step ~30,837 | 4.29 | 3.55 | 3.4 | 7.59 | 0.104 |
| q3 · step ~36,112 | 4.85 | 4.04 | 3.88 | 9.34 | 0.103 |
| q3 · step ~44,025 | 5.62 | 4.62 | 4.46 | 11.9 | 0.11 |
| q3 · step ~49,300 | 6.01 | 4.82 | · | 13.4 | 0.107 |
| q3 · step ~54,575 | 6.34 | · | · | · | 0.104 |
| q3 · step ~59,850 | 6.57 | · | · | · | 0.104 |
| q3 · step ~65,125 | 6.77 | · | · | · | 0.102 |
| q3 · step ~70,400 | 7.03 | · | · | · | 0.102 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|
| q3 · step ~291 | 0.495 | 0.2 | 0.2 | 0.2 | 0.2 |
| q3 · step ~875 | 0.123 | 0.238 | 0.256 | 0.248 | 0.216 |
| q3 · step ~1,458 | 0.103 | 0.306 | 0.282 | 0.318 | 0.264 |
| q3 · step ~2,041 | 0.0944 | 0.384 | 0.346 | 0.39 | 0.322 |
| q3 · step ~2,625 | 0.0954 | 0.46 | 0.416 | 0.46 | 0.388 |
| q3 · step ~3,208 | 0.099 | 0.56 | 0.494 | 0.528 | 0.466 |
| q3 · step ~4,083 | 0.104 | 0.684 | 0.602 | 0.606 | 0.576 |
| q3 · step ~4,666 | 0.102 | 0.78 | 0.68 | 0.662 | 0.658 |
| q3 · step ~5,250 | 0.106 | 0.884 | 0.756 | 0.72 | 0.738 |
| q3 · step ~5,833 | 0.105 | 0.98 | 0.83 | 0.776 | 0.828 |
| q3 · step ~6,416 | 0.106 | 1.08 | 0.906 | 0.832 | 0.906 |
| q3 · step ~7,000 | 0.104 | 1.17 | 0.976 | 0.89 | 0.992 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|
| q3 · step ~2,933 | 0.506 | 0.492 | 0.456 | 0.424 | 0.0953 |
| q3 · step ~8,800 | 1.45 | 1.09 | 1.18 | 1.22 | 0.102 |
| q3 · step ~14,666 | 2.34 | 2.46 | 1.85 | 1.95 | 0.109 |
| q3 · step ~20,533 | 3.15 | 4.21 | 2.42 | 2.59 | 0.101 |
| q3 · step ~26,400 | 3.83 | 6.11 | 2.98 | 3.12 | 0.107 |
| q3 · step ~32,266 | 4.42 | 8.05 | 3.53 | 3.69 | 0.102 |
| q3 · step ~41,066 | 5.34 | 10.9 | 4.3 | 4.42 | 0.107 |
| q3 · step ~46,933 | 5.86 | 12.7 | · | 4.79 | 0.101 |
| q3 · step ~52,800 | 6.24 | 14 | · | · | 0.106 |
| q3 · step ~58,666 | 6.52 | · | · | · | 0.106 |
| q3 · step ~64,533 | 6.75 | · | · | · | 0.104 |
| q3 · step ~70,400 | 7.03 | · | · | · | 0.102 |

（共 24 个点，均匀取 12 个，含首尾）

DSV3 每个 expert 的 bias 在所有层里的最大绝对值；红色虚线 = Boxiang 预设的健康上限 1。注意 top-8 选择只看同一层 bias 之间的差，所有 expert 一起抬高并不改变路由（例如 A 的 q3 第 0 层 bias 在 +11.2 到 +11.7 之间）。softmax 没有 bias。

**〔指标：logit 饱和 (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3 + 1% LR warmup | bias 更新率 ×0.5 | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 84.4% | 52.5% | 46.8% | 46.6% | 45.6% | 42.8% | 41.4% | 41.3% | 40.7% | 39.4% |
| q1 · step ~3,375 | 86.6% | 60.3% | 56.4% | 57.2% | 54.8% | 55.2% | 48.8% | 50.7% | 48.4% | 48.8% |
| q1 · step ~4,558 | 85.4% | 59.7% | 56.8% | 55.9% | 57.2% | 54.8% | 46.6% | 47.2% | 47.9% | 48.7% |
| q1 · step ~5,741 | 90.9% | 70.2% | 68.1% | 67.3% | 67.7% | 67.5% | 61.4% | 61.7% | 62.6% | 61.6% |
| q1 · step ~6,925 | 90.9% | 72.3% | 69.9% | 69.1% | 69.5% | 69.7% | 63.2% | 63.2% | 64.5% | 63.4% |
| q1 · step ~8,108 | 86.6% | 73.4% | 70.8% | 70.5% | 69.8% | 70.3% | 56.4% | 57.1% | 58% | 57.6% |
| q1 · step ~9,883 | 89.5% | 71.6% | 69.9% | 70% | 69.8% | 70.4% | 61.2% | 61.1% | 61.5% | 61.4% |
| q1 · step ~11,066 | 84.9% | 70.6% | 69% | 68.9% | 68.7% | 69.4% | 55.1% | 55.5% | 55.8% | 56.9% |
| q1 · step ~12,250 | 87.5% | 71.9% | 70.9% | 70.1% | 70.3% | 71.2% | 59.5% | 59.6% | 60.4% | 59.8% |
| q1 · step ~13,433 | 82% | 74.7% | 74.1% | 74.2% | 73.5% | 73.8% | 54.4% | 54.5% | 55.4% | 55% |
| q1 · step ~14,616 | 81.8% | 73% | 72.7% | 72.3% | 72.1% | 72.6% | 54.4% | 54.8% | 55% | 55% |
| q1 · step ~15,800 | 82.7% | 74.8% | 74.2% | 74.4% | 74.2% | 74.6% | 57.8% | 58% | 57.9% | 58.9% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~125 | 0.04% | 0.34% | 0.33% | 0.02% | 0.04% | 0.04% | 1.44% | 0.03% | 0.19% | 0.05% |
| q1 · step ~312 | 2.01% | 5.55% | 4.62% | 7.3% | 1.28% | 1.02% | 48.6% | 1.97% | 4.26% | 0.8% |
| q1 · step ~437 | 3.51% | 6.18% | 5.06% | 8.41% | 2.85% | 2.4% | 50% | 3.54% | 5% | 2.41% |
| q1 · step ~562 | 4.41% | 4.27% | 3.99% | 7.47% | 3.37% | 3.53% | 51.2% | 4.18% | 4.43% | 1.93% |
| q1 · step ~750 | 26.5% | 26.6% | 28.1% | 34.9% | 24.6% | 21.7% | 75.9% | 23.1% | 25.4% | 22.1% |
| q1 · step ~812 | 30% | 30.3% | 31.3% | 38.7% | 28.2% | 28.1% | 79.4% | 27.9% | 29.7% | 25.9% |
| q1 · step ~1,062 | 30.1% | 24.2% | 26.8% | 34.3% | 28.4% | 27.1% | 78.7% | 25.6% | 26.5% | 21.7% |
| q1 · step ~1,125 | 40.2% | 39.4% | 35.9% | 46% | 37.5% | 36.9% | 83.4% | 37.1% | 39.6% | 34.8% |
| q1 · step ~1,250 | 33.6% | 32.4% | 32.7% | 45.5% | 33.3% | 32.3% | 80% | 30.2% | 34.1% | 31.6% |
| q1 · step ~1,437 | 46.9% | 45% | 46.6% | 54.1% | 42.8% | 44% | 87.2% | 41.1% | 47.3% | 46% |
| q1 · step ~1,500 | 33% | 32.9% | 33.3% | 44.9% | 34% | 34% | 81.7% | 31.4% | 33.3% | 31.3% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | QBK3 + 1% LR warmup | bias 更新率 ×0.5 | bias 更新率 ×0.25 |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 75.5% | 30.5% | 25.2% | 24.8% | 23% | 22.4% | 21.4% | 19.1% | 18.5% | 16.9% |
| q1 · step ~1,975 | 88.2% | 57.5% | 51.2% | 49.9% | 47.1% | 52% | 48.1% | 47.8% | 47.7% | 49.4% |
| q1 · step ~3,291 | 86.4% | 57% | 51.8% | 48.5% | 46.7% | 53% | 45.7% | 50% | 46% | 44.2% |
| q1 · step ~4,608 | 89.8% | 65.5% | 63.1% | 62% | 55.6% | 63.5% | 55.2% | 61.9% | 56.2% | 56.8% |
| q1 · step ~5,925 | 91.5% | 71.8% | 69.7% | 68.7% | 62.8% | 69.4% | 63.3% | 69.7% | 63.5% | 63% |
| q1 · step ~7,241 | 90.1% | 69.2% | 66.6% | 67.7% | 60.6% | 68.4% | 59.8% | 67.5% | 61% | 62.3% |
| q1 · step ~9,216 | 88.9% | 69.8% | 67.6% | 67.6% | 60.5% | 68.7% | 59.7% | 69% | 59.7% | 61% |
| q1 · step ~10,533 | 88.3% | 70.8% | 69% | 68.7% | 60.2% | 69.2% | 59.5% | 70% | 59.8% | 60.8% |
| q1 · step ~11,850 | 87.4% | 70.5% | 69.1% | 69.1% | 59.3% | 69.5% | 57.9% | 70% | 58.6% | 59.3% |
| q1 · step ~13,166 | 80.4% | 74.9% | 72.8% | 73.3% | 51.8% | 73.3% | 51.2% | 73.9% | 51.3% | 52.1% |
| q1 · step ~14,483 | 76.2% | 73.8% | 73% | 72.3% | 51% | 73.3% | 49.5% | 72.9% | 50% | 50.7% |
| q1 · step ~15,800 | 82.7% | 74.8% | 74.4% | 74.2% | 58.9% | 74.2% | 58% | 74.6% | 57.8% | 57.9% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBK3 + 1% LR warmup | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.5 | bias 更新率 ×0.25 |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 88.3% | 69.9% | 65.7% | 65.1% | 64.4% | 64.2% | 57.5% | 57.3% | 57% | 56.5% |
| q2 · step ~7,812 | 88.4% | 69.2% | 67.6% | 65.5% | 65.1% | 63.5% | 57.6% | 56.6% | 56.4% | 58% |
| q2 · step ~10,554 | 91% | 73.5% | 73.4% | 71.3% | 70.8% | 70.4% | 61.5% | 60.9% | 61.2% | 61.9% |
| q2 · step ~13,295 | 91% | 75% | 75.4% | 72.8% | 72.6% | 72.3% | 61.4% | 62.2% | 62.5% | 62.4% |
| q2 · step ~16,037 | 84.9% | 72% | 72.4% | 69.8% | 69.7% | 69.1% | 53.7% | 52.8% | 53.5% | 52.9% |
| q2 · step ~18,779 | 88.9% | 73.1% | 74.3% | 71.7% | 71.7% | 70.8% | 58.9% | 59% | 59.5% | 59.2% |
| q2 · step ~22,891 | 86.8% | 71.8% | 73.5% | 70.9% | 70.6% | 70% | 56.9% | 56.7% | 57.2% | 56.5% |
| q2 · step ~25,633 | 68.6% | 71.8% | 73% | 70.8% | 71% | 71.3% | 42% | 41.4% | 42.6% | 42% |
| q2 · step ~28,375 | 59.2% | 66% | 69.5% | 65.2% | 62.9% | 64.1% | 33.2% | 33.4% | 34.5% | 34.5% |
| q2 · step ~31,116 | 82.6% | 72.3% | 73.9% | 72% | 72.2% | 71.5% | 54.6% | 54.5% | 55% | 54.9% |
| q2 · step ~33,858 | 75.8% | 68.7% | 73.5% | 69% | 68.7% | 68% | 51.2% | 51.3% | 51.1% | 51.3% |
| q2 · step ~36,600 | 78.6% | 69.8% | · | 70.1% | 70.1% | 69.2% | 51% | 51.2% | 51.5% | 51.1% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.5 | bias 更新率 ×0.25 | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 2.15% | 0.88% | 0.66% | 0.63% | 0.1% | 0.1% | 0.1% | 0.07% | 0.07% | 0% |
| q2 · step ~450 | 46.8% | 11.2% | 10.7% | 10.2% | 9.26% | 6.49% | 5.83% | 16.4% | 7.44% | 2.34% |
| q2 · step ~750 | 72.6% | 35% | 32.4% | 34% | 32.6% | 27.4% | 26.1% | 42.2% | 30.2% | 26.4% |
| q2 · step ~1,050 | 73.4% | 32.2% | 30.8% | 33.5% | 30.5% | 31.5% | 29.1% | 42.7% | 30.5% | 26.9% |
| q2 · step ~1,350 | 70.9% | 30.6% | 27.2% | 29.7% | 25.2% | 25.2% | 24.4% | 41.1% | 24.5% | 24.9% |
| q2 · step ~1,650 | 77.2% | 44.8% | 44.2% | 47.5% | 37.6% | 36.2% | 36.2% | 55.1% | 37.8% | 39.4% |
| q2 · step ~2,100 | 85.5% | 57.3% | 55.7% | 56.9% | 51.7% | 52% | 53.2% | 64.4% | 51.3% | 55.4% |
| q2 · step ~2,400 | 86.5% | 57% | 56.1% | 58.5% | 52% | 53.1% | 51.5% | 63.8% | 51.4% | 55.5% |
| q2 · step ~2,700 | 81.2% | 45.2% | 45.7% | 48.4% | 39.8% | 40.7% | 40% | 55.2% | 40.4% | 44.1% |
| q2 · step ~3,000 | 87.4% | 60.6% | 58.9% | 60.7% | 54% | 53.4% | 53.9% | 65.6% | 53.1% | 59.5% |
| q2 · step ~3,300 | 83.5% | 51.7% | 51.1% | 53.7% | 44.7% | 44.8% | 43.4% | 58.3% | 44.1% | 49.5% |
| q2 · step ~3,600 | 89.5% | 65.5% | 64.8% | 67% | 59.5% | 59.2% | 59.3% | 68.8% | 58.8% | 65% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | bias 更新率 ×0.5 | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 75% | 49.7% | 38.5% | 38.2% | 37.6% | 33% | 32.9% | 32.8% | 31.8% | 31.7% |
| q2 · step ~4,575 | 82.1% | 63.3% | 58.9% | 58.2% | 58.1% | 44.6% | 44% | 44.9% | 45.2% | 57% |
| q2 · step ~7,625 | 91.5% | 73.4% | 70.6% | 69.7% | 70.8% | 60.6% | 61.8% | 60.6% | 61.5% | 73.4% |
| q2 · step ~10,675 | 91.4% | 75.6% | 73% | 72.7% | 72.5% | 63.6% | 63.5% | 62.6% | 62.9% | 75.6% |
| q2 · step ~13,725 | 90.2% | 71.9% | 70.3% | 70.2% | 69.6% | 60.5% | 60.6% | 60.6% | 61% | 73.7% |
| q2 · step ~16,775 | 82.8% | 74.1% | 72.7% | 72.2% | 70.8% | 52.1% | 52.1% | 52.2% | 52.7% | 75.4% |
| q2 · step ~21,350 | 87.2% | 71.5% | 70.2% | 69.6% | 69.2% | 57.2% | 57.7% | 57.5% | 57.6% | 72.9% |
| q2 · step ~24,400 | 77.9% | 71.2% | 70.6% | 70.1% | 70.2% | 45.3% | 46% | 45.6% | 46.2% | 73% |
| q2 · step ~27,450 | 84.6% | 71.3% | 71% | 70.8% | 69.9% | 56.4% | 56.5% | 56% | 56.4% | 73.3% |
| q2 · step ~30,500 | 63.3% | 76.4% | 75.7% | 75.1% | 75.4% | 36.5% | 36.6% | 36.6% | 37% | 78.1% |
| q2 · step ~33,550 | 75.1% | 70.8% | 70.7% | 70.6% | 70% | 50.8% | 51.3% | 51% | 50.5% | 73.5% |
| q2 · step ~36,600 | 78.6% | 69.8% | 70.1% | 70.1% | 69.2% | 51.2% | 51.1% | 51% | 51.5% | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 88.8% | 73.5% | 71.8% | 71.3% | 71.2% | 58.8% | 58.6% |
| q3 · step ~15,012 | 92.1% | 75.7% | 74% | 74.2% | 73.7% | 62% | 61.7% |
| q3 · step ~20,287 | 91.1% | 74.3% | 72.6% | 72.7% | 72.8% | 60.2% | 59.8% |
| q3 · step ~25,562 | 91% | 75.4% | 73.5% | 73.6% | 73.5% | 61.1% | 60.5% |
| q3 · step ~30,837 | 89.5% | 72.6% | 71.1% | 71.4% | 71.6% | 58.1% | 57.5% |
| q3 · step ~36,112 | 86.8% | 75.5% | 74.5% | 74.8% | 74.9% | 57% | 56.4% |
| q3 · step ~44,025 | 69% | 76.9% | 76.5% | 76% | 77.3% | 36.8% | 36.4% |
| q3 · step ~49,300 | 63.6% | · | 77.6% | 76.7% | 78.2% | 33.4% | 27.9% |
| q3 · step ~54,575 | · | · | 73% | 73% | 73.3% | 54.2% | · |
| q3 · step ~59,850 | · | · | 71.9% | 72.2% | 72.3% | 50.8% | · |
| q3 · step ~65,125 | · | · | 73.8% | 73.7% | 73.8% | 36.1% | · |
| q3 · step ~70,400 | · | · | 72.1% | 72.5% | 72% | 46.8% | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 9.93% | 2.47% | 2.35% | 1.81% | 1.2% | 1.01% | 0.93% |
| q3 · step ~875 | 71.8% | 41% | 42.5% | 42.4% | 50.5% | 38% | 37.1% |
| q3 · step ~1,458 | 80% | 54.3% | 55.1% | 55.7% | 61.1% | 47.7% | 48.6% |
| q3 · step ~2,041 | 83% | 58.7% | 59.2% | 59.1% | 65.1% | 51.5% | 52% |
| q3 · step ~2,625 | 74.6% | 49.5% | 49.9% | 49.5% | 56.9% | 37.6% | 38.6% |
| q3 · step ~3,208 | 78.8% | 54.4% | 53.8% | 53.8% | 59.4% | 41.4% | 41.4% |
| q3 · step ~4,083 | 87.6% | 67.1% | 67.5% | 68.5% | 71.2% | 57.5% | 57.8% |
| q3 · step ~4,666 | 86.9% | 65.4% | 66.3% | 65.9% | 69.1% | 54% | 53.9% |
| q3 · step ~5,250 | 85.3% | 73.1% | 74% | 73.9% | 77.1% | 57.5% | 57% |
| q3 · step ~5,833 | 86.7% | 71.5% | 72% | 72.7% | 75.2% | 55.7% | 56.9% |
| q3 · step ~6,416 | 81% | 68.1% | 68.9% | 69.3% | 72% | 47.2% | 47.3% |
| q3 · step ~7,000 | 89.8% | 71.7% | 72% | 71.9% | 74.2% | 59.2% | 59.1% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 84% | 66.2% | 62.4% | 61.5% | 61% | 51.1% | 50.9% |
| q3 · step ~8,800 | 80.9% | 78.5% | 77.3% | 76.1% | 76.2% | 49% | 49.1% |
| q3 · step ~14,666 | 88.2% | 77.8% | 76.3% | 75.3% | 75.8% | 57.9% | 57.4% |
| q3 · step ~20,533 | 87.8% | 72.2% | 70.5% | 70.5% | 70.4% | 54.2% | 53.6% |
| q3 · step ~26,400 | 81% | 77% | 76.1% | 76.1% | 75.5% | 48.7% | 48.5% |
| q3 · step ~32,266 | 86.8% | 71.8% | 71.4% | 71% | 71.3% | 56.8% | 56.3% |
| q3 · step ~41,066 | 81.3% | 74% | 73.8% | 74% | 73.4% | 49.8% | 48.6% |
| q3 · step ~46,933 | 68% | · | 76% | 76.8% | 75.5% | 33.6% | 33.7% |
| q3 · step ~52,800 | 82.8% | · | 72.3% | 72.8% | 72.6% | 55.2% | · |
| q3 · step ~58,666 | · | · | 70.9% | 70.6% | 71.3% | 49.4% | · |
| q3 · step ~64,533 | · | · | 75.5% | 75.6% | 76% | 54.8% | · |
| q3 · step ~70,400 | · | · | 72.1% | 72% | 72.5% | 46.8% | · |

（共 24 个点，均匀取 12 个，含首尾）

router logit |z| > 4 的比例（各层平均；只看 rank 0 的第一个 micro-batch）。包括 z < −4（明确拒绝某个 expert，正常）。

**〔指标：z > +4 (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~3,375 | 0.12% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~4,558 | 0.15% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~5,741 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~6,925 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~8,108 | 0.14% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~9,883 | 0.09% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~11,066 | 0.11% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~12,250 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~13,433 | 0.09% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~14,616 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~15,800 | 0.06% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~125 | 0.04% | 0.19% | 0.18% | 0.02% | 0.04% | 0.04% | 1.22% | 0.03% | 0.11% | 0.05% |
| q1 · step ~312 | 0% | 0% | 0% | 0% | 0% | 0% | 0.01% | 0% | 0% | 0% |
| q1 · step ~437 | 0% | 0% | 0% | 0% | 0% | 0% | 0.02% | 0% | 0% | 0% |
| q1 · step ~562 | 0% | 0% | 0% | 0% | 0% | 0% | 0.04% | 0% | 0% | 0% |
| q1 · step ~750 | 0% | 0% | 0% | 0% | 0% | 0% | 0.02% | 0% | 0% | 0% |
| q1 · step ~812 | 0% | 0% | 0% | 0% | 0% | 0% | 0.02% | 0% | 0% | 0% |
| q1 · step ~1,062 | 0% | 0% | 0% | 0% | 0% | 0% | 0.03% | 0% | 0% | 0% |
| q1 · step ~1,125 | 0% | 0% | 0% | 0% | 0% | 0% | 0.03% | 0% | 0% | 0% |
| q1 · step ~1,250 | 0% | 0% | 0% | 0% | 0% | 0% | 0.05% | 0% | 0% | 0% |
| q1 · step ~1,437 | 0% | 0% | 0% | 0% | 0% | 0% | 0.04% | 0% | 0% | 0% |
| q1 · step ~1,500 | 0% | 0% | 0% | 0% | 0% | 0% | 0.06% | 0% | 0% | 0% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 0.02% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~1,975 | 0.05% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~3,291 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~4,608 | 0.11% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~5,925 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~7,241 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~9,216 | 0.09% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~10,533 | 0.09% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~11,850 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~13,166 | 0.11% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~14,483 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~15,800 | 0.06% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~7,812 | 0.16% | 0% | 0% | 0.01% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~10,554 | 0.16% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~13,295 | 0.16% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~16,037 | 0.18% | 0.01% | 0.01% | 0.01% | 0.01% | 0% | 0% | 0% | 0.01% | 0.01% |
| q2 · step ~18,779 | 0.14% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~22,891 | 0.12% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~25,633 | 0.23% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q2 · step ~28,375 | 0.15% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q2 · step ~31,116 | 0.08% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~33,858 | 0.14% | 0.01% | 0.02% | 0.02% | 0.02% | 0.01% | 0.01% | 0.01% | 0.02% | 0% |
| q2 · step ~36,600 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.5 | bias 更新率 ×0.25 | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 1.75% | 0.36% | 0.34% | 0.24% | 0.1% | 0.1% | 0.1% | 0.07% | 0.06% | 0% |
| q2 · step ~450 | 0.04% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~750 | 0.03% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~1,050 | 0.04% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~1,350 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~1,650 | 0.08% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~2,100 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~2,400 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~2,700 | 0.12% | 0% | 0.01% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~3,000 | 0.08% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~3,300 | 0.11% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~3,600 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 0.06% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~4,575 | 0.16% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~7,625 | 0.17% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~10,675 | 0.16% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~13,725 | 0.16% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~16,775 | 0.18% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0% | 0.01% | 0.01% |
| q2 · step ~21,350 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~24,400 | 0.15% | 0% | 0.01% | 0.01% | 0% | 0% | 0% | 0% | 0.01% | 0.01% |
| q2 · step ~27,450 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~30,500 | 0.18% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0% | 0.01% | 0.01% |
| q2 · step ~33,550 | 0.13% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0% |
| q2 · step ~36,600 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 0.26% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~15,012 | 0.24% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~20,287 | 0.25% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~25,562 | 0.25% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~30,837 | 0.24% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~36,112 | 0.27% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~44,025 | 0.91% | 0.01% | 0.02% | 0.03% | 0.02% | 0.01% | 0.03% |
| q3 · step ~49,300 | 1.01% | 0.01% | 0.03% | 0.03% | · | 0.01% | 0.03% |
| q3 · step ~54,575 | · | 0.01% | 0.01% | 0.01% | · | · | 0.01% |
| q3 · step ~59,850 | · | 0.01% | 0.01% | 0.01% | · | · | 0.01% |
| q3 · step ~65,125 | · | 0.02% | 0.03% | 0.02% | · | · | 0.03% |
| q3 · step ~70,400 | · | 0.01% | 0.01% | 0.01% | · | · | 0.01% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | 只用 expert bias（去掉 seq aux） |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 0.11% | 0.08% | 0.06% | 0.04% | 0.03% | 0.02% | 0.01% |
| q3 · step ~875 | 0.04% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~1,458 | 0.06% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~2,041 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~2,625 | 0.12% | 0.01% | 0.01% | 0.01% | 0.01% | 0% | 0% |
| q3 · step ~3,208 | 0.11% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~4,083 | 0.11% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~4,666 | 0.14% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~5,250 | 0.15% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~5,833 | 0.15% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~6,416 | 0.19% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~7,000 | 0.17% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 0.09% | 0% | 0% | 0% | 0% | 0% | 0% |
| q3 · step ~8,800 | 0.28% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~14,666 | 0.25% | 0.01% | 0.01% | 0.01% | 0.01% | 0% | 0.01% |
| q3 · step ~20,533 | 0.29% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% |
| q3 · step ~26,400 | 0.32% | 0.01% | 0.02% | 0.02% | 0.02% | 0.01% | 0.02% |
| q3 · step ~32,266 | 0.22% | 0.01% | 0.01% | 0.01% | 0.02% | 0.01% | 0.01% |
| q3 · step ~41,066 | 0.32% | 0.01% | 0.02% | 0.02% | 0.02% | 0.01% | 0.02% |
| q3 · step ~46,933 | 0.49% | 0.01% | 0.02% | 0.02% | · | 0.01% | 0.02% |
| q3 · step ~52,800 | 0.17% | 0.01% | 0.01% | 0.01% | · | · | 0.01% |
| q3 · step ~58,666 | · | 0.01% | 0.01% | 0.01% | · | · | 0.01% |
| q3 · step ~64,533 | · | 0.01% | 0.01% | 0.01% | · | · | 0.01% |
| q3 · step ~70,400 | · | 0.01% | 0.01% | 0.01% | · | · | 0.01% |

（共 24 个点，均匀取 12 个，含首尾）

z > +4 的比例：分数被钉在 1，选中的 expert 之间失去区分度（坏）；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔指标：top-8 pinned (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | bias 更新率 ×0.25 | QBK3 + 1% LR warmup | bias 更新率 ×0.5 | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 6.44% | 0.03% | 0.03% | 0.03% | 0.03% | 0.02% | 0.02% | 0.01% | 0.01% | 0% |
| q1 · step ~3,375 | 7.99% | 0.03% | 0.03% | 0.03% | 0.03% | 0.03% | 0.05% | 0.03% | 0.02% | 0.01% |
| q1 · step ~4,558 | 9.37% | 0.07% | 0.09% | 0.07% | 0.13% | 0.07% | 0.07% | 0.06% | 0.08% | 0.01% |
| q1 · step ~5,741 | 6.63% | 0.04% | 0.03% | 0.04% | 0.03% | 0.03% | 0.03% | 0.02% | 0.03% | 0.01% |
| q1 · step ~6,925 | 6.68% | 0.03% | 0.03% | 0.03% | 0.03% | 0.03% | 0.02% | 0.02% | 0.03% | 0.02% |
| q1 · step ~8,108 | 8.82% | 0.21% | 0.16% | 0.1% | 0.21% | 0.12% | 0.14% | 0.14% | 0.12% | 0.05% |
| q1 · step ~9,883 | 5.85% | 0.05% | 0.04% | 0.05% | 0.05% | 0.05% | 0.04% | 0.03% | 0.04% | 0.03% |
| q1 · step ~11,066 | 6.94% | 0.11% | 0.1% | 0.09% | 0.13% | 0.08% | 0.11% | 0.07% | 0.1% | 0.03% |
| q1 · step ~12,250 | 4.22% | 0.04% | 0.04% | 0.04% | 0.04% | 0.03% | 0.03% | 0.02% | 0.03% | 0.02% |
| q1 · step ~13,433 | 5.98% | 0.15% | 0.13% | 0.11% | 0.17% | 0.09% | 0.15% | 0.12% | 0.1% | 0.04% |
| q1 · step ~14,616 | 4.58% | 0.06% | 0.05% | 0.05% | 0.09% | 0.05% | 0.06% | 0.04% | 0.06% | 0.03% |
| q1 · step ~15,800 | 3.85% | 0.04% | 0.03% | 0.04% | 0.05% | 0.02% | 0.04% | 0.05% | 0.03% | 0.02% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~125 | 2.56% | 11.9% | 11.6% | 1.12% | 2.77% | 2.39% | 45.3% | 1.75% | 7.31% | 3.16% |
| q1 · step ~312 | 0.02% | 0% | 0.02% | 0% | 0.02% | 0.01% | 0.83% | 0.01% | 0.04% | 0.15% |
| q1 · step ~437 | 0% | 0% | 0% | 0% | 0% | 0% | 1.09% | 0% | 0% | 0.02% |
| q1 · step ~562 | 0.02% | 0.02% | 0.02% | 0.04% | 0.02% | 0.02% | 2.37% | 0.01% | 0.03% | 0.05% |
| q1 · step ~750 | 0% | 0% | 0% | 0% | 0% | 0% | 1.46% | 0% | 0% | 0% |
| q1 · step ~812 | 0% | 0% | 0% | 0% | 0% | 0% | 1.46% | 0% | 0% | 0% |
| q1 · step ~1,062 | 0% | 0.01% | 0.01% | 0.01% | 0.01% | 0.01% | 2.07% | 0% | 0.01% | 0.01% |
| q1 · step ~1,125 | 0% | 0% | 0% | 0% | 0% | 0% | 1.87% | 0% | 0% | 0% |
| q1 · step ~1,250 | 0% | 0.01% | 0.01% | 0.01% | 0% | 0.01% | 3.36% | 0% | 0.01% | 0% |
| q1 · step ~1,437 | 0% | 0% | 0% | 0% | 0% | 0% | 2.42% | 0% | 0% | 0% |
| q1 · step ~1,500 | 0.01% | 0.01% | 0.02% | 0.01% | 0.01% | 0% | 3.63% | 0% | 0.01% | 0.01% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | bias 更新率 ×0.5 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 1.07% | 0.01% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~1,975 | 3.33% | 0% | 0.01% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~3,291 | 6.4% | 0.03% | 0.02% | 0.05% | 0.02% | 0.03% | 0.02% | 0.01% | 0.04% | 0.02% |
| q1 · step ~4,608 | 7.18% | 0.04% | 0.02% | 0.05% | 0.03% | 0.03% | 0.04% | 0.01% | 0.03% | 0.02% |
| q1 · step ~5,925 | 6.35% | 0.02% | 0.02% | 0.04% | 0.02% | 0.02% | 0.02% | 0.02% | 0.02% | 0.02% |
| q1 · step ~7,241 | 6.6% | 0.06% | 0.07% | 0.08% | 0.06% | 0.1% | 0.08% | 0.03% | 0.08% | 0.06% |
| q1 · step ~9,216 | 6.02% | 0.05% | 0.04% | 0.07% | 0.04% | 0.05% | 0.04% | 0.02% | 0.04% | 0.06% |
| q1 · step ~10,533 | 5.64% | 0.05% | 0.04% | 0.06% | 0.05% | 0.05% | 0.06% | 0.03% | 0.04% | 0.05% |
| q1 · step ~11,850 | 4.7% | 0.04% | 0.03% | 0.05% | 0.03% | 0.04% | 0.05% | 0.02% | 0.04% | 0.05% |
| q1 · step ~13,166 | 6.75% | 0.09% | 0.06% | 0.15% | 0.1% | 0.07% | 0.08% | 0.04% | 0.13% | 0.1% |
| q1 · step ~14,483 | 6.47% | 0.19% | 0.09% | 0.17% | 0.16% | 0.13% | 0.11% | 0.05% | 0.17% | 0.19% |
| q1 · step ~15,800 | 3.85% | 0.02% | 0.05% | 0.04% | 0.03% | 0.03% | 0.04% | 0.02% | 0.04% | 0.05% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QB：Quantile Balancing（分位数均衡） | bias 更新率 ×0.25 | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | QBK3：完全按 Kimi K3 原文的 quantile balancing | bias 更新率 ×0.5 | QBK3 + 1% LR warmup | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 8.43% | 0.15% | 0.13% | 0.11% | 0.11% | 0.11% | 0.1% | 0.1% | 0.09% | 0.07% |
| q2 · step ~7,812 | 10.2% | 0.29% | 0.19% | 0.36% | 0.12% | 0.2% | 0.11% | 0.17% | 0.21% | 0.07% |
| q2 · step ~10,554 | 10.5% | 0.16% | 0.15% | 0.18% | 0.15% | 0.15% | 0.15% | 0.2% | 0.15% | 0.11% |
| q2 · step ~13,295 | 10.5% | 0.16% | 0.15% | 0.13% | 0.12% | 0.13% | 0.14% | 0.21% | 0.15% | 0.12% |
| q2 · step ~16,037 | 11.5% | 0.41% | 0.29% | 0.38% | 0.39% | 0.37% | 0.31% | 0.48% | 0.32% | 0.22% |
| q2 · step ~18,779 | 9% | 0.17% | 0.17% | 0.16% | 0.17% | 0.18% | 0.14% | 0.22% | 0.16% | 0.14% |
| q2 · step ~22,891 | 7.75% | 0.19% | 0.17% | 0.18% | 0.19% | 0.19% | 0.17% | 0.22% | 0.17% | 0.13% |
| q2 · step ~25,633 | 11.5% | 0.61% | 0.44% | 0.68% | 0.58% | 0.56% | 0.46% | 0.68% | 0.47% | 0.36% |
| q2 · step ~28,375 | 9.35% | 0.91% | 0.46% | 0.71% | 0.6% | 0.71% | 0.49% | 0.89% | 0.45% | 0.39% |
| q2 · step ~31,116 | 5.21% | 0.19% | 0.16% | 0.17% | 0.19% | 0.18% | 0.15% | 0.22% | 0.17% | 0.13% |
| q2 · step ~33,858 | 9.23% | 0.97% | 0.78% | 1.13% | 1.05% | 1.13% | 0.78% | 0.24% | 0.7% | 0.68% |
| q2 · step ~36,600 | 4.26% | 0.2% | 0.17% | 0.19% | 0.19% | 0.2% | 0.16% | · | 0.17% | 0.12% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | bias 更新率 ×0.25 | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.5 | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 47.5% | 22.7% | 21.7% | 15.6% | 6.49% | 6.48% | 6.42% | 4.19% | 4.08% | 0.08% |
| q2 · step ~450 | 2.29% | 0.03% | 0.03% | 0.04% | 0.04% | 0.07% | 0.03% | 0.02% | 0.12% | 0.1% |
| q2 · step ~750 | 1.68% | 0% | 0.01% | 0.01% | 0.01% | 0% | 0.01% | 0.01% | 0% | 0.01% |
| q2 · step ~1,050 | 2.5% | 0.02% | 0.04% | 0.02% | 0.04% | 0.03% | 0.02% | 0.04% | 0.01% | 0.03% |
| q2 · step ~1,350 | 4.35% | 0.05% | 0.06% | 0.03% | 0.04% | 0.04% | 0.03% | 0.04% | 0.01% | 0.04% |
| q2 · step ~1,650 | 4.83% | 0.03% | 0.04% | 0.02% | 0.03% | 0.03% | 0.03% | 0.02% | 0.01% | 0.02% |
| q2 · step ~2,100 | 4.22% | 0.01% | 0.02% | 0.01% | 0.03% | 0.01% | 0.02% | 0.02% | 0.01% | 0.01% |
| q2 · step ~2,400 | 4.54% | 0.01% | 0.03% | 0.02% | 0.05% | 0.02% | 0.02% | 0.02% | 0.01% | 0.01% |
| q2 · step ~2,700 | 7.75% | 0.23% | 0.35% | 0.27% | 0.2% | 0.22% | 0.16% | 0.2% | 0.07% | 0.2% |
| q2 · step ~3,000 | 5.39% | 0.03% | 0.06% | 0.05% | 0.06% | 0.04% | 0.05% | 0.04% | 0.02% | 0.02% |
| q2 · step ~3,300 | 6.97% | 0.07% | 0.09% | 0.07% | 0.08% | 0.06% | 0.05% | 0.07% | 0.03% | 0.06% |
| q2 · step ~3,600 | 6.47% | 0.03% | 0.06% | 0.03% | 0.07% | 0.04% | 0.04% | 0.04% | 0.02% | 0.03% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QB：Quantile Balancing（分位数均衡） | bias 更新率 ×0.25 | QBK3 + 1% LR warmup | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | QBX：全局精确 quantile（Kimi K3 的做法） | bias 更新率 ×0.5 | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 3.84% | 0.05% | 0.05% | 0.05% | 0.04% | 0.03% | 0.03% | 0.03% | 0.03% | 0.02% |
| q2 · step ~4,575 | 10.3% | 0.21% | 0.19% | 0.29% | 0.23% | 0.17% | 0.22% | 0.16% | 0.19% | 0.08% |
| q2 · step ~7,625 | 10.9% | 0.14% | 0.13% | 0.12% | 0.13% | 0.11% | 0.12% | 0.11% | 0.13% | 0.1% |
| q2 · step ~10,675 | 10.5% | 0.13% | 0.12% | 0.15% | 0.12% | 0.11% | 0.11% | 0.12% | 0.11% | 0.09% |
| q2 · step ~13,725 | 10.1% | 0.2% | 0.18% | 0.23% | 0.21% | 0.18% | 0.19% | 0.17% | 0.18% | 0.12% |
| q2 · step ~16,775 | 11.6% | 0.63% | 0.4% | 0.62% | 0.52% | 0.39% | 0.58% | 0.4% | 0.53% | 0.28% |
| q2 · step ~21,350 | 8.5% | 0.25% | 0.22% | 0.31% | 0.26% | 0.24% | 0.23% | 0.21% | 0.24% | 0.15% |
| q2 · step ~24,400 | 9.48% | 0.33% | 0.25% | 0.38% | 0.29% | 0.22% | 0.38% | 0.23% | 0.33% | 0.17% |
| q2 · step ~27,450 | 6.31% | 0.2% | 0.17% | 0.23% | 0.19% | 0.17% | 0.2% | 0.17% | 0.21% | 0.14% |
| q2 · step ~30,500 | 8.69% | 0.75% | 0.44% | 0.78% | 0.71% | 0.45% | 0.9% | 0.44% | 0.74% | 0.3% |
| q2 · step ~33,550 | 8.44% | 0.57% | 0.4% | 0.24% | 0.62% | 0.38% | 0.61% | 0.46% | 0.78% | 0.33% |
| q2 · step ~36,600 | 4.26% | 0.2% | 0.17% | · | 0.19% | 0.17% | 0.19% | 0.16% | 0.2% | 0.12% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | router 每行单独 hyperball（pin） | 0 线：PROD1_DPSK_LATENT2_E2X |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 16.7% | 0.9% | 0.83% | 0.8% | 0.7% | 0.67% | 0.62% |
| q3 · step ~15,012 | 15% | 0.51% | 0.48% | 0.47% | 0.52% | 0.36% | 0.4% |
| q3 · step ~20,287 | 15.8% | 0.6% | 0.55% | 0.6% | 0.58% | 0.4% | 0.46% |
| q3 · step ~25,562 | 16.1% | 0.96% | 0.89% | 0.8% | 0.88% | 0.59% | 0.75% |
| q3 · step ~30,837 | 15.2% | 0.66% | 0.64% | 0.66% | 0.69% | 0.46% | 0.54% |
| q3 · step ~36,112 | 15.3% | 0.72% | 0.8% | 0.8% | 0.87% | 0.49% | 0.59% |
| q3 · step ~44,025 | 17.6% | 1.09% | 1.65% | 1.65% | 1.53% | 0.7% | 0.87% |
| q3 · step ~49,300 | 17.4% | · | 1.77% | 1.89% | 1.62% | 0.63% | 0.9% |
| q3 · step ~54,575 | · | · | 0.62% | 0.65% | 0.65% | · | 0.5% |
| q3 · step ~59,850 | · | · | 0.68% | 0.71% | 0.75% | · | 0.56% |
| q3 · step ~65,125 | · | · | 1.7% | 1.58% | 1.87% | · | 1.15% |
| q3 · step ~70,400 | · | · | 0.77% | 0.78% | 0.83% | · | 0.54% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） | 只用 expert bias（去掉 seq aux） |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 6.5% | 4.84% | 3.99% | 2.45% | 2.11% | 1.56% | 0.89% |
| q3 · step ~875 | 2.25% | 0.01% | 0.03% | 0.02% | 0.03% | 0.03% | 0.03% |
| q3 · step ~1,458 | 3.54% | 0.02% | 0.04% | 0.02% | 0.03% | 0.02% | 0.03% |
| q3 · step ~2,041 | 4.41% | 0.03% | 0.07% | 0.03% | 0.04% | 0.02% | 0.05% |
| q3 · step ~2,625 | 7.66% | 0.49% | 0.39% | 0.35% | 0.38% | 0.14% | 0.29% |
| q3 · step ~3,208 | 6.98% | 0.1% | 0.11% | 0.09% | 0.11% | 0.07% | 0.14% |
| q3 · step ~4,083 | 7.36% | 0.12% | 0.14% | 0.11% | 0.1% | 0.06% | 0.14% |
| q3 · step ~4,666 | 9.26% | 0.15% | 0.21% | 0.19% | 0.16% | 0.12% | 0.22% |
| q3 · step ~5,250 | 9.46% | 0.3% | 0.32% | 0.25% | 0.21% | 0.15% | 0.24% |
| q3 · step ~5,833 | 9.85% | 0.18% | 0.26% | 0.19% | 0.18% | 0.12% | 0.24% |
| q3 · step ~6,416 | 12.2% | 0.49% | 0.56% | 0.49% | 0.4% | 0.33% | 0.49% |
| q3 · step ~7,000 | 11.1% | 0.23% | 0.28% | 0.24% | 0.2% | 0.15% | 0.26% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 5.74% | 0.09% | 0.08% | 0.08% | 0.07% | 0.07% | 0.05% |
| q3 · step ~8,800 | 16.4% | 0.56% | 0.4% | 0.63% | 0.54% | 0.57% | 0.34% |
| q3 · step ~14,666 | 15.5% | 0.52% | 0.4% | 0.56% | 0.46% | 0.49% | 0.31% |
| q3 · step ~20,533 | 16.9% | 0.64% | 0.49% | 0.67% | 0.64% | 0.62% | 0.42% |
| q3 · step ~26,400 | 17.9% | 1.09% | 0.79% | 1.14% | 1.01% | 1.17% | 0.67% |
| q3 · step ~32,266 | 13.8% | 1.01% | 0.61% | 0.71% | 0.84% | 0.87% | 0.53% |
| q3 · step ~41,066 | 15.6% | 1.05% | 0.76% | 1.12% | 1.09% | 1.13% | 0.66% |
| q3 · step ~46,933 | 16.6% | · | 0.88% | 1.57% | 1.45% | 1.56% | 0.66% |
| q3 · step ~52,800 | 10.6% | · | 0.52% | 0.68% | 0.66% | 0.65% | · |
| q3 · step ~58,666 | · | · | 0.58% | 0.9% | 0.81% | 0.83% | · |
| q3 · step ~64,533 | · | · | 0.49% | 0.74% | 0.68% | 0.67% | · |
| q3 · step ~70,400 | · | · | 0.54% | 0.83% | 0.78% | 0.77% | · |

（共 24 个点，均匀取 12 个，含首尾）

选中的 8 个 expert 里分数卡在 1 附近的比例；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔指标：最大 |logit|〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.25 | bias 更新率 ×0.5 | QBX：全局精确 quantile（Kimi K3 的做法） | QB：Quantile Balancing（分位数均衡） | QBK3 + 1% LR warmup | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 28.3 | 12.2 | 11.6 | 11.5 | 11.1 | 10.7 | 10.5 | 10.3 | 10.3 | 10 |
| q1 · step ~3,375 | 33.7 | 13.2 | 11.9 | 11.9 | 11.7 | 11.4 | 11.2 | 11.8 | 11.3 | 10.3 |
| q1 · step ~4,558 | 36.4 | 12.6 | 11.2 | 12.4 | 11.7 | 12.4 | 12.4 | 12 | 11.7 | 10.7 |
| q1 · step ~5,741 | 40.3 | 13.5 | 12.8 | 12.7 | 13.1 | 12.2 | 12.7 | 12.7 | 12.2 | 11.2 |
| q1 · step ~6,925 | 41.2 | 12.7 | 12.1 | 12.7 | 12 | 12.5 | 13.1 | 12.6 | 12.2 | 11 |
| q1 · step ~8,108 | 42.5 | 13.9 | 12.4 | 12.9 | 12.3 | 13.6 | 13 | 12.9 | 12.5 | 11.1 |
| q1 · step ~9,883 | 43.5 | 13.4 | 13.4 | 12.9 | 12.6 | 12.8 | 12.6 | 13.1 | 12.3 | 12.1 |
| q1 · step ~11,066 | 39.9 | 13.7 | 12.3 | 13.9 | 13 | 13.5 | 13.8 | 13.8 | 12.8 | 11.6 |
| q1 · step ~12,250 | 40.9 | 13.5 | 13.6 | 13 | 12.7 | 13.5 | 14.1 | 14.1 | 13 | 11.3 |
| q1 · step ~13,433 | 39.1 | 13.2 | 12.5 | 13.2 | 13.2 | 14.4 | 13.7 | 13.4 | 12.9 | 12.6 |
| q1 · step ~14,616 | 37.9 | 13.5 | 12.9 | 13.5 | 12.8 | 12.9 | 13.3 | 13 | 12.5 | 12.1 |
| q1 · step ~15,800 | 37.5 | 13 | 13.9 | 13.4 | 12.4 | 13.1 | 13.7 | 13.4 | 12.9 | 11.3 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 用 AdamW（LR ×0.19） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 |
| q1 · step ~125 | 7.26 | 8.22 | 8.21 | 6.75 | 7.12 | 7.11 | 11.8 | 6.12 | 8.06 | 5.78 |
| q1 · step ~312 | 7.44 | 7.35 | 7.38 | 7.24 | 7.01 | 7.6 | 15.7 | 7.44 | 7.26 | 6.51 |
| q1 · step ~437 | 7.29 | 8.09 | 7.44 | 7.76 | 6.92 | 6.78 | 15.2 | 7.43 | 7.28 | 7.16 |
| q1 · step ~562 | 7.6 | 7.81 | 7.59 | 8.42 | 7.31 | 7.49 | 16.4 | 7.96 | 7.4 | 7.59 |
| q1 · step ~750 | 8.05 | 8.27 | 8.35 | 10.6 | 8.2 | 8.08 | 18 | 7.96 | 8.86 | 8.67 |
| q1 · step ~812 | 8.15 | 9.26 | 9.01 | 11.1 | 8.31 | 8.35 | 17.9 | 7.91 | 8.52 | 9.33 |
| q1 · step ~1,062 | 8.7 | 9.55 | 9.22 | 12.2 | 9.26 | 9.51 | 19.5 | 8.47 | 9.34 | 9.32 |
| q1 · step ~1,125 | 9.65 | 9.41 | 9.9 | 10.9 | 9.21 | 9.29 | 19.8 | 8.56 | 9.45 | 9.26 |
| q1 · step ~1,250 | 9.43 | 9.42 | 9.77 | 11.6 | 9.63 | 9.88 | 19.9 | 8.49 | 10.4 | 9.47 |
| q1 · step ~1,437 | 9.69 | 10.6 | 10.1 | 12.4 | 10.3 | 10.1 | 23.6 | 8.99 | 10 | 10.1 |
| q1 · step ~1,500 | 9.82 | 10.5 | 9.73 | 11.9 | 10.2 | 10.3 | 23.9 | 9.15 | 10.1 | 9.87 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QBK3 + 1% LR warmup | QB：Quantile Balancing（分位数均衡） | bias 更新率 ×0.5 | QBX：全局精确 quantile（Kimi K3 的做法） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.25 |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 16.7 | 9.88 | 8.51 | 8.2 | 8 | 7.92 | 7.91 | 7.76 | 7.67 | 7.47 |
| q1 · step ~1,975 | 27 | 12.5 | 10.3 | 10.4 | 10.1 | 10.7 | 9.38 | 10.9 | 11 | 11.2 |
| q1 · step ~3,291 | 35.8 | 12.8 | 12 | 12 | 11.8 | 12.3 | 10 | 11.7 | 11.6 | 12.1 |
| q1 · step ~4,608 | 36.3 | 13 | 11.8 | 11.9 | 11.8 | 12.4 | 10.8 | 12 | 11.8 | 12.1 |
| q1 · step ~5,925 | 39.9 | 13 | 12.7 | 12 | 12.6 | 12.8 | 11.5 | 12 | 12.5 | 12.1 |
| q1 · step ~7,241 | 41.1 | 12.9 | 13.4 | 12.8 | 12.4 | 12.5 | 11.1 | 12.7 | 12.6 | 12.5 |
| q1 · step ~9,216 | 42 | 13.6 | 13.4 | 13.7 | 13.5 | 14.1 | 11.6 | 13.3 | 12.4 | 13.8 |
| q1 · step ~10,533 | 42.3 | 13.2 | 13.4 | 13 | 13.7 | 14.7 | 11.3 | 12.3 | 13.2 | 13.4 |
| q1 · step ~11,850 | 41.7 | 13.3 | 13.4 | 14.7 | 12.6 | 13.5 | 11.7 | 12.5 | 13.7 | 13.4 |
| q1 · step ~13,166 | 38.7 | 12.6 | 13.1 | 12.5 | 12.5 | 12.6 | 11.4 | 12.6 | 12.3 | 13.6 |
| q1 · step ~14,483 | 36.6 | 13 | 13.2 | 13.3 | 13.6 | 13 | 11.7 | 12.8 | 14.4 | 13.5 |
| q1 · step ~15,800 | 37.5 | 13 | 13.4 | 13.7 | 12.4 | 13.1 | 11.3 | 12.9 | 13.9 | 13.4 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.25 | bias 更新率 ×0.5 | 0 线：PROD1_DPSK_LATENT2_E2X | QBK3 + 1% LR warmup | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 每行单独 hyperball（pin） | QB：Quantile Balancing（分位数均衡） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 39.3 | 14.9 | 14.1 | 13.5 | 13.2 | 12.9 | 12.9 | 12.7 | 12.1 | 12 |
| q2 · step ~7,812 | 46 | 15.1 | 14.6 | 13.8 | 14.3 | 12.7 | 13.7 | 13.8 | 12.6 | 13.7 |
| q2 · step ~10,554 | 48.2 | 15.2 | 14.7 | 14.1 | 14.4 | 14.9 | 14.5 | 14.3 | 13.5 | 14.1 |
| q2 · step ~13,295 | 54.5 | 15.6 | 16.2 | 16 | 14.3 | 13.7 | 14 | 16.6 | 12.9 | 14.8 |
| q2 · step ~16,037 | 54.2 | 17 | 16.1 | 14.5 | 16.9 | 16.2 | 14.9 | 15.7 | 13.4 | 14.9 |
| q2 · step ~18,779 | 56.1 | 17.1 | 14.7 | 15.7 | 15.6 | 15.6 | 18.6 | 16.3 | 15.1 | 15.6 |
| q2 · step ~22,891 | 58.5 | 17.5 | 15.6 | 16.1 | 17.1 | 14.6 | 15.8 | 16.7 | 14.4 | 15.3 |
| q2 · step ~25,633 | 52.2 | 16.9 | 16.9 | 15.8 | 15.8 | 14.5 | 16.3 | 17.6 | 14.2 | 15.2 |
| q2 · step ~28,375 | 49.1 | 15.4 | 14.7 | 15.9 | 15.8 | 14.4 | 15.2 | 17 | 14.2 | 15.3 |
| q2 · step ~31,116 | 59.5 | 17.1 | 16.6 | 16.6 | 16.4 | 15.1 | 15.8 | 18.2 | 14.9 | 15.9 |
| q2 · step ~33,858 | 51.4 | 17.5 | 16.2 | 16.3 | 17.4 | 15.2 | 18.8 | 18.2 | 15.3 | 17.9 |
| q2 · step ~36,600 | 65.2 | 17.6 | 17.1 | 16.6 | 17.1 | · | 15.8 | 16.8 | 16.1 | 16.3 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.25 | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 0 线：PROD1_DPSK_LATENT2_E2X | bias 更新率 ×0.5 | router 每行单独 hyperball（pin） | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 14 | 8.27 | 8.19 | 8.08 | 7.92 | 7.78 | 7.67 | 7.41 | 7.09 | 4.83 |
| q2 · step ~450 | 15.1 | 8.6 | 8.41 | 8.06 | 8.67 | 8.34 | 8.54 | 8.18 | 8.32 | 7.33 |
| q2 · step ~750 | 17.6 | 11.7 | 9.19 | 8.66 | 9.69 | 8.99 | 9.67 | 9.3 | 9.49 | 8.58 |
| q2 · step ~1,050 | 18.9 | 12.1 | 9.66 | 9.13 | 9.72 | 8.91 | 9.96 | 9.39 | 9.49 | 8.97 |
| q2 · step ~1,350 | 20.2 | 12.2 | 9.58 | 9.5 | 9.4 | 9.17 | 9.57 | 9.38 | 9.84 | 9.61 |
| q2 · step ~1,650 | 23.7 | 13.2 | 10.6 | 9.92 | 9.67 | 9.96 | 10.2 | 9.94 | 9.46 | 10.2 |
| q2 · step ~2,100 | 23.9 | 13.8 | 10.3 | 10.4 | 10.1 | 10.3 | 11 | 10.7 | 10 | 10.4 |
| q2 · step ~2,400 | 25.5 | 12.5 | 11 | 10 | 11 | 10.5 | 11.6 | 11.4 | 10.5 | 11.1 |
| q2 · step ~2,700 | 29.1 | 13.7 | 11.8 | 11.5 | 11.2 | 11.4 | 11.4 | 11.5 | 10.3 | 11.1 |
| q2 · step ~3,000 | 31.8 | 14.5 | 12 | 10.8 | 11.4 | 11.6 | 11.5 | 12 | 11.2 | 11.1 |
| q2 · step ~3,300 | 32.8 | 13.4 | 12.8 | 10.9 | 11.8 | 12.7 | 12.5 | 12.4 | 11.1 | 11.5 |
| q2 · step ~3,600 | 36.8 | 12.9 | 13.5 | 11.6 | 11.6 | 12.2 | 12.9 | 13 | 11.4 | 11.5 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.25 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | QBK3 + 1% LR warmup | bias 更新率 ×0.5 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 23.4 | 13.3 | 10.1 | 10.1 | 10.1 | 9.98 | 9.95 | 9.59 | 9.52 | 9.39 |
| q2 · step ~4,575 | 39 | 14 | 13.3 | 12.9 | 12.6 | 12 | 11.5 | 12.9 | 12.1 | 12.3 |
| q2 · step ~7,625 | 44.1 | 14 | 15.9 | 14.2 | 12.9 | 13.7 | 12.3 | 13.8 | 12.8 | 14.2 |
| q2 · step ~10,675 | 49.7 | 16 | 15.1 | 15.4 | 14.2 | 14 | 13.8 | 14.2 | 12.9 | 14.7 |
| q2 · step ~13,725 | 54.7 | 16.9 | 15.1 | 15.9 | 14.9 | 14.5 | 14.2 | 14.4 | 14.2 | 14.9 |
| q2 · step ~16,775 | 54.3 | 18.1 | 16 | 16.3 | 16 | 15 | 15.6 | 15.3 | 13.3 | 15.5 |
| q2 · step ~21,350 | 59.3 | 16.8 | 15 | 16.4 | 15.6 | 16 | 15.6 | 15.3 | 14.8 | 16.8 |
| q2 · step ~24,400 | 57.6 | 15.5 | 15.3 | 15.1 | 15.7 | 18 | 16.1 | 15.2 | 14.3 | 17 |
| q2 · step ~27,450 | 59.1 | 16.9 | 16.2 | 17.2 | 15.6 | 16.7 | 16.3 | 17.2 | 14.7 | 17.6 |
| q2 · step ~30,500 | 52.6 | 16.5 | 17 | 16.5 | 18.1 | 18.1 | 14.7 | 19.1 | 14.7 | 18.4 |
| q2 · step ~33,550 | 48.8 | 16.8 | 17.2 | 17.4 | 17.9 | 17 | 15.2 | 16.8 | 15.2 | 17.3 |
| q2 · step ~36,600 | 65.2 | 17.6 | 17.1 | 17.1 | 16.3 | 15.8 | · | 16.6 | 16.1 | 16.8 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 0 线：PROD1_DPSK_LATENT2_E2X | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 41.3 | 16.6 | 15.9 | 15.2 | 15 | 14.7 | 14 |
| q3 · step ~15,012 | 53.1 | 15.8 | 17 | 15.3 | 20 | 16.7 | 15.7 |
| q3 · step ~20,287 | 55.9 | 19.6 | 18.4 | 16.4 | 18.8 | 18.3 | 18.7 |
| q3 · step ~25,562 | 64.2 | 20 | 19.1 | 18.3 | 22.8 | 19.7 | 18.9 |
| q3 · step ~30,837 | 68.9 | 18.6 | 20.6 | 19.3 | 22.5 | 20.4 | 20.7 |
| q3 · step ~36,112 | 69.3 | 18.9 | 23.3 | 19.7 | 23.3 | 21.7 | 18.7 |
| q3 · step ~44,025 | 70.9 | 21 | 22.8 | 18.5 | 25.4 | 23.6 | 18.1 |
| q3 · step ~49,300 | 75.1 | 22.1 | · | 20.5 | 25.2 | 23.5 | 17.7 |
| q3 · step ~54,575 | · | 19.3 | · | 20.8 | 21.9 | 24 | · |
| q3 · step ~59,850 | · | 20.2 | · | 19.3 | 21.7 | 25.7 | · |
| q3 · step ~65,125 | · | 27.9 | · | 20.3 | 23.2 | 26.7 | · |
| q3 · step ~70,400 | · | 21.6 | · | 19.1 | 28 | 25.5 | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | 只用 expert bias（去掉 seq aux） |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 14.6 | 9.27 | 9.26 | 8.87 | 8.47 | 8.28 | 8.02 |
| q3 · step ~875 | 18 | 11 | 10.3 | 10.5 | 10.6 | 10.8 | 12.5 |
| q3 · step ~1,458 | 20.8 | 11.4 | 10.5 | 10.2 | 10.5 | 11.5 | 14.2 |
| q3 · step ~2,041 | 22.2 | 11.6 | 10.7 | 10.9 | 10.4 | 11.6 | 14.1 |
| q3 · step ~2,625 | 24 | 12 | 11.5 | 11.3 | 11.3 | 10.8 | 14.2 |
| q3 · step ~3,208 | 30 | 12.3 | 11.6 | 11.6 | 11.3 | 11.6 | 12.9 |
| q3 · step ~4,083 | 31.4 | 12.9 | 12.9 | 12 | 11.4 | 12.9 | 13.9 |
| q3 · step ~4,666 | 32 | 12.9 | 13.5 | 12.1 | 11.6 | 13.2 | 13.3 |
| q3 · step ~5,250 | 33.8 | 14.2 | 13.2 | 13 | 12.4 | 13.4 | 15 |
| q3 · step ~5,833 | 36.7 | 13.4 | 12.7 | 13.6 | 13.8 | 13.4 | 13.6 |
| q3 · step ~6,416 | 37.1 | 13.4 | 14 | 15.2 | 12.5 | 13.9 | 15.1 |
| q3 · step ~7,000 | 39.3 | 13.6 | 14.2 | 14.9 | 13.1 | 15 | 15.2 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 只用 expert bias（去掉 seq aux） | QB：Quantile Balancing（分位数均衡） | 0 线：PROD1_DPSK_LATENT2_E2X | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBX：全局精确 quantile（Kimi K3 的做法） | router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 24.1 | 13.8 | 12.4 | 11.9 | 11.8 | 11.7 | 10.6 |
| q3 · step ~8,800 | 49.1 | 14.5 | 15.9 | 14.5 | 15.1 | 16.9 | 13.2 |
| q3 · step ~14,666 | 51.8 | 16.3 | 17 | 17 | 15.1 | 18.8 | 16 |
| q3 · step ~20,533 | 55 | 19.3 | 16.9 | 16.9 | 17 | 20.7 | 16.9 |
| q3 · step ~26,400 | 64 | 20 | 18.7 | 18.6 | 20.9 | 22.5 | 18.8 |
| q3 · step ~32,266 | 68.9 | 23.9 | 22.1 | 20.8 | 20.2 | 18.9 | 18.4 |
| q3 · step ~41,066 | 71.6 | 21.7 | 20.4 | 22.5 | 19.7 | 25.2 | 17.9 |
| q3 · step ~46,933 | 72.5 | · | 19.6 | 23.3 | 20.6 | 25.6 | 16.9 |
| q3 · step ~52,800 | 76.9 | · | 21.5 | 23.6 | 20.5 | 23 | · |
| q3 · step ~58,666 | · | · | 19.1 | 24.2 | 19.5 | 23.6 | · |
| q3 · step ~64,533 | · | · | 20.8 | 27.9 | 20.4 | 27.1 | · |
| q3 · step ~70,400 | · | · | 19.1 | 25.5 | 21.6 | 28 | · |

（共 24 个点，均匀取 12 个，含首尾）

所有层里最大的 |logit|（rank 0 的第一个 micro-batch）。

**〔指标：gate 更新幅度〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | QBK3 + 1% LR warmup | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 用 AdamW（LR ×0.19） |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 0.0099 | 0.0098 | 0.0098 | 0.0098 | 0.0098 | 0.0098 | 0.0098 | 0.0098 | 0.0098 | 0.0058 |
| q1 · step ~3,375 | 0.0091 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.005 |
| q1 · step ~4,558 | 0.0083 | 0.0083 | 0.0082 | 0.0082 | 0.0082 | 0.0083 | 0.0082 | 0.0082 | 0.0082 | 0.0045 |
| q1 · step ~5,741 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0041 |
| q1 · step ~6,925 | 0.0068 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0038 |
| q1 · step ~8,108 | 0.006 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0035 |
| q1 · step ~9,883 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.003 |
| q1 · step ~11,066 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0027 |
| q1 · step ~12,250 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0023 |
| q1 · step ~13,433 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0019 |
| q1 · step ~14,616 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0014 |
| q1 · step ~15,800 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0.0745 | 0.0111 | 0.0111 | 0.0111 | 0.0111 | 0.0111 | 0.0111 | 0.0111 | 0.0111 | 0 |
| q1 · step ~125 | 0.0164 | 0.0112 | 0.0112 | 0.0112 | 0.0112 | 0.0112 | 0.0112 | 0.0111 | 0.0112 | 0.0073 |
| q1 · step ~312 | 0.0115 | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0111 |
| q1 · step ~437 | 0.0103 | 0.0109 | 0.0109 | 0.0109 | 0.0108 | 0.0109 | 0.0109 | 0.0108 | 0.0109 | 0.011 |
| q1 · step ~562 | 0.0093 | 0.0108 | 0.0108 | 0.0108 | 0.0108 | 0.0108 | 0.0108 | 0.0108 | 0.0108 | 0.0109 |
| q1 · step ~750 | 0.0083 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0106 | 0.0107 | 0.0108 |
| q1 · step ~812 | 0.0079 | 0.0106 | 0.0106 | 0.0106 | 0.0106 | 0.0106 | 0.0106 | 0.0106 | 0.0106 | 0.0107 |
| q1 · step ~1,062 | 0.0074 | 0.0105 | 0.0105 | 0.0105 | 0.0105 | 0.0105 | 0.0105 | 0.0104 | 0.0105 | 0.0106 |
| q1 · step ~1,125 | 0.0072 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0105 |
| q1 · step ~1,250 | 0.0069 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0103 | 0.0104 | 0.0105 |
| q1 · step ~1,437 | 0.0066 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0103 |
| q1 · step ~1,500 | 0.0064 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0101 | 0.0102 | 0.0103 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | QBK3 + 1% LR warmup | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 用 AdamW（LR ×0.19） |
|---|---|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 0.0108 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0088 |
| q1 · step ~1,975 | 0.01 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | 0.0059 |
| q1 · step ~3,291 | 0.0092 | 0.0091 | 0.0091 | 0.0091 | 0.0091 | 0.0091 | 0.0091 | 0.0091 | 0.0091 | 0.0051 |
| q1 · step ~4,608 | 0.0083 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0044 |
| q1 · step ~5,925 | 0.0074 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0041 |
| q1 · step ~7,241 | 0.0066 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0037 |
| q1 · step ~9,216 | 0.0053 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0032 |
| q1 · step ~10,533 | 0.0045 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0028 |
| q1 · step ~11,850 | 0.0037 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0024 |
| q1 · step ~13,166 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.002 |
| q1 · step ~14,483 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.0015 |
| q1 · step ~15,800 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup | router 用 AdamW（LR ×0.19） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~5,070 | 0.0077 | 0.0077 | 0.0077 | 0.0077 | 0.0077 | 0.0077 | 0.0077 | 0.0077 | 0.0077 | 0.0047 |
| q2 · step ~7,812 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0041 |
| q2 · step ~10,554 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0037 |
| q2 · step ~13,295 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.006 | 0.0035 |
| q2 · step ~16,037 | 0.0053 | 0.0053 | 0.0053 | 0.0053 | 0.0053 | 0.0053 | 0.0053 | 0.0053 | 0.0054 | 0.0032 |
| q2 · step ~18,779 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0029 |
| q2 · step ~22,891 | 0.0039 | 0.0039 | 0.0039 | 0.0039 | 0.0039 | 0.0039 | 0.0039 | 0.0039 | 0.004 | 0.0026 |
| q2 · step ~25,633 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0023 |
| q2 · step ~28,375 | 0.0028 | 0.0028 | 0.0028 | 0.0028 | 0.0028 | 0.0028 | 0.0029 | 0.0028 | 0.0029 | 0.002 |
| q2 · step ~31,116 | 0.0023 | 0.0023 | 0.0023 | 0.0023 | 0.0023 | 0.0023 | 0.0023 | 0.0023 | 0.0023 | 0.0016 |
| q2 · step ~33,858 | 0.0016 | 0.0016 | 0.0016 | 0.0016 | 0.0016 | 0.0016 | 0.0016 | 0.0016 | 0.002 | 0.0012 |
| q2 · step ~36,600 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | · | 0.0004 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | QBK3 + 1% LR warmup |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~150 | 0.0142 | 0.0087 | 0.0087 | 0.0087 | 0.0087 | 0.0087 | 0.0087 | 0.0087 | 0.0087 | 0.0031 |
| q2 · step ~450 | 0.0099 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0087 |
| q2 · step ~750 | 0.0082 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0087 |
| q2 · step ~1,050 | 0.0074 | 0.0085 | 0.0085 | 0.0085 | 0.0085 | 0.0085 | 0.0085 | 0.0085 | 0.0085 | 0.0086 |
| q2 · step ~1,350 | 0.0067 | 0.0085 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0085 |
| q2 · step ~1,650 | 0.0063 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0085 |
| q2 · step ~2,100 | 0.0059 | 0.0083 | 0.0083 | 0.0083 | 0.0083 | 0.0083 | 0.0083 | 0.0083 | 0.0083 | 0.0084 |
| q2 · step ~2,400 | 0.0057 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0083 |
| q2 · step ~2,700 | 0.0055 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 |
| q2 · step ~3,000 | 0.0053 | 0.0081 | 0.0081 | 0.0081 | 0.0081 | 0.0081 | 0.0081 | 0.0081 | 0.0081 | 0.0082 |
| q2 · step ~3,300 | 0.0053 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.0081 |
| q2 · step ~3,600 | 0.005 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | QBK3 + 1% LR warmup | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | bias 更新率 ×0.5 | bias 更新率 ×0.25 | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 用 AdamW（LR ×0.19） |
|---|---|---|---|---|---|---|---|---|---|---|
| q2 · step ~1,525 | 0.0085 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0065 |
| q2 · step ~4,575 | 0.0078 | 0.0078 | 0.0078 | 0.0078 | 0.0078 | 0.0078 | 0.0078 | 0.0078 | 0.0078 | 0.0047 |
| q2 · step ~7,625 | 0.0072 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0042 |
| q2 · step ~10,675 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0038 |
| q2 · step ~13,725 | 0.0059 | 0.0058 | 0.0058 | 0.0058 | 0.0058 | 0.0058 | 0.0058 | 0.0058 | 0.0058 | 0.0034 |
| q2 · step ~16,775 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0031 |
| q2 · step ~21,350 | 0.0043 | 0.0042 | 0.0042 | 0.0042 | 0.0042 | 0.0042 | 0.0042 | 0.0042 | 0.0042 | 0.0027 |
| q2 · step ~24,400 | 0.0037 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0024 |
| q2 · step ~27,450 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.0021 |
| q2 · step ~30,500 | 0.0024 | 0.0024 | 0.0024 | 0.0024 | 0.0024 | 0.0024 | 0.0024 | 0.0024 | 0.0024 | 0.0017 |
| q2 · step ~33,550 | 0.002 | 0.0017 | 0.0017 | 0.0017 | 0.0017 | 0.0017 | 0.0017 | 0.0017 | 0.0017 | 0.0013 |
| q2 · step ~36,600 | · | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0004 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 用 AdamW（LR ×0.19） |
|---|---|---|---|---|---|---|---|
| q3 · step ~9,737 | 0.0064 | 0.0064 | 0.0064 | 0.0064 | 0.0064 | 0.0064 | 0.0039 |
| q3 · step ~15,012 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0035 |
| q3 · step ~20,287 | 0.0054 | 0.0054 | 0.0054 | 0.0054 | 0.0054 | 0.0054 | 0.0032 |
| q3 · step ~25,562 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.003 |
| q3 · step ~30,837 | 0.0045 | 0.0045 | 0.0045 | 0.0045 | 0.0045 | 0.0045 | 0.0028 |
| q3 · step ~36,112 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0026 |
| q3 · step ~44,025 | 0.0034 | 0.0034 | 0.0034 | 0.0035 | 0.0034 | 0.0034 | 0.0023 |
| q3 · step ~49,300 | 0.003 | 0.003 | 0.003 | · | 0.0031 | 0.003 | 0.0021 |
| q3 · step ~54,575 | 0.0025 | 0.0025 | 0.0025 | · | · | 0.0025 | · |
| q3 · step ~59,850 | 0.002 | 0.002 | 0.002 | · | · | 0.002 | · |
| q3 · step ~65,125 | 0.0014 | 0.0014 | 0.0015 | · | · | 0.0014 | · |
| q3 · step ~70,400 | 0.0005 | 0.0005 | 0.0005 | · | · | 0.0005 | · |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | router 用 AdamW（LR ×0.19） | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing |
|---|---|---|---|---|---|---|---|
| q3 · step ~291 | 0.0125 | 0.0072 | 0.0072 | 0.0072 | 0.0072 | 0.0072 | 0.0072 |
| q3 · step ~875 | 0.0077 | 0.0072 | 0.0072 | 0.0072 | 0.0072 | 0.0072 | 0.0072 |
| q3 · step ~1,458 | 0.0065 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 |
| q3 · step ~2,041 | 0.0059 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.007 | 0.0071 |
| q3 · step ~2,625 | 0.0055 | 0.007 | 0.007 | 0.007 | 0.007 | 0.007 | 0.007 |
| q3 · step ~3,208 | 0.0053 | 0.0069 | 0.0069 | 0.0069 | 0.0069 | 0.0069 | 0.0069 |
| q3 · step ~4,083 | 0.0048 | 0.0069 | 0.0069 | 0.0069 | 0.0069 | 0.0069 | 0.0069 |
| q3 · step ~4,666 | 0.0047 | 0.0068 | 0.0068 | 0.0068 | 0.0068 | 0.0068 | 0.0068 |
| q3 · step ~5,250 | 0.0045 | 0.0068 | 0.0068 | 0.0068 | 0.0068 | 0.0068 | 0.0068 |
| q3 · step ~5,833 | 0.0044 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 |
| q3 · step ~6,416 | 0.0043 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 |
| q3 · step ~7,000 | 0.0042 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | 0 线：PROD1_DPSK_LATENT2_E2X | QB：Quantile Balancing（分位数均衡） | QBX：全局精确 quantile（Kimi K3 的做法） | 只用 expert bias（去掉 seq aux） | router 每行单独 hyperball（pin） | QBK3：完全按 Kimi K3 原文的 quantile balancing | router 用 AdamW（LR ×0.19） |
|---|---|---|---|---|---|---|---|
| q3 · step ~2,933 | 0.007 | 0.007 | 0.007 | 0.007 | 0.007 | 0.007 | 0.0053 |
| q3 · step ~8,800 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.004 |
| q3 · step ~14,666 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0035 |
| q3 · step ~20,533 | 0.0054 | 0.0054 | 0.0054 | 0.0054 | 0.0054 | 0.0054 | 0.0032 |
| q3 · step ~26,400 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.0049 | 0.003 |
| q3 · step ~32,266 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0028 |
| q3 · step ~41,066 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0024 |
| q3 · step ~46,933 | 0.0031 | 0.0031 | 0.0031 | · | 0.0032 | 0.0031 | 0.0022 |
| q3 · step ~52,800 | 0.0027 | 0.0027 | 0.0027 | · | · | 0.0027 | 0.002 |
| q3 · step ~58,666 | 0.0021 | 0.0021 | 0.0021 | · | · | 0.0021 | · |
| q3 · step ~64,533 | 0.0015 | 0.0015 | 0.0015 | · | · | 0.0015 | · |
| q3 · step ~70,400 | 0.0005 | 0.0005 | 0.0005 | · | · | 0.0005 | · |

（共 24 个点，均匀取 12 个，含首尾）

router 权重这一步的变化量 ÷ 权重大小，各层平均（Boxiang 只作参考，不作判据）。

### QBX 变体

Runlong 在 PROD1_DPSK_LATENT2_E2X_QBX（E2X + QBX）上每次只改一处 router 设置的 6 个变体，都只跑了 q1、seed 1（154M 激活参数，15,824 步）。0 线 = QBX q1：router 用 AdamH、LR ×1，β 每个 global batch 直接换成最新的分位数（EMA 0）。QBX 本身是什么见上一章开头的介绍。

#### 评测结果（q1，各行 − QBX，bpb）

Runlong 在 QBX 上只改一处的 6 个变体，都只有 q1、seed 1。每格 = 该行 − QBX q1，单位 bpb，越小越好；大字是 8K 窗口，下面小字是 32K 窗口。最后一行是 E2X 本身（DSV3 bias + seq aux），用来对照 QBX 和 E2X 的差距。

|   | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | private_internal |
|---|---|---|---|---|---|---|---|
| EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换）<br>PROD1_DPSK_LATENT2_E2X_QBX_EMA5 | +0.0001<br>+0.0001 | +0.0002<br>+0.0002 | +0.0000<br>+0.0001 | +0.0000<br>+0.0001 | +0.0005<br>+0.0004 | -0.0003<br>-0.0003 | +0.0002<br>+0.0002 |
| RLR0P5 · router LR ×0.5<br>PROD1_DPSK_LATENT2_E2X_QBX_RLR0P5 | +0.0003<br>+0.0003 | +0.0004<br>+0.0004 | +0.0002<br>+0.0002 | +0.0003<br>+0.0003 | +0.0007<br>+0.0006 | +0.0005<br>+0.0005 | +0.0001<br>+0.0001 |
| RLR2 · router LR ×2<br>PROD1_DPSK_LATENT2_E2X_QBX_RLR2 | -0.0002<br>-0.0001 | -0.0001<br>-0.0001 | -0.0002<br>-0.0002 | +0.0000<br>-0.0000 | +0.0002<br>+0.0002 | -0.0010<br>-0.0010 | -0.0001<br>-0.0001 |
| RTADAMW · router 改用 AdamW，LR ×0.19<br>PROD1_DPSK_LATENT2_E2X_QBX_RTADAMW | +0.0025<br>+0.0025 | +0.0026<br>+0.0025 | +0.0024<br>+0.0024 | +0.0020<br>+0.0020 | +0.0029<br>+0.0029 | +0.0025<br>+0.0025 | +0.0019<br>+0.0019 |
| RTMUONH · router 改用 MuonH<br>PROD1_DPSK_LATENT2_E2X_QBX_RTMUONH | +0.0005<br>+0.0005 | +0.0006<br>+0.0005 | +0.0005<br>+0.0005 | +0.0004<br>+0.0005 | +0.0008<br>+0.0007 | +0.0007<br>+0.0007 | +0.0006<br>+0.0006 |
| RTPIN · router 每行单独 hyperball（pin）<br>PROD1_DPSK_LATENT2_E2X_QBX_RTPIN | +0.0001<br>+0.0001 | +0.0001<br>+0.0002 | +0.0001<br>+0.0001 | +0.0001<br>+0.0001 | +0.0004<br>+0.0004 | -0.0002<br>-0.0002 | +0.0005<br>+0.0005 |
| E2X（不用 QBX，参照）<br>PROD1_DPSK_LATENT2_E2X | -0.0003<br>-0.0003 | -0.0003<br>-0.0003 | -0.0002<br>-0.0001 | +0.0000<br>+0.0000 | -0.0002<br>-0.0002 | -0.0003<br>-0.0003 | -0.0003<br>-0.0002 |
| QBX q1 绝对值<br>QBX（AdamH，router LR ×1，β 每步直接换成最新分位数） | 0.7039<br>0.6918 | 0.7045<br>0.6929 | 0.7021<br>0.6935 | 0.5952<br>0.5738 | 0.6976<br>0.6880 | 0.4746<br>0.4746 | 0.6804<br>0.6798 |

#### 训练中的负载均衡（router health，训练日志）

来自训练日志的 router health（每 100 步一行，所有层汇总）。线的颜色和上面评测表每行前的色块一致：灰色虚线 = 0 线 QBX，粉色虚线 = E2X（不用 QBX）参照；鼠标移到图上看各线的名字和数值。dead expert 的百分比按（层数 × 512）算。MaxVio 0 = 完全均衡。

**〔指标：MaxVio（层平均）〕**

**〔窗口：后 90% step〕**

| 横轴 | E2X（不用 QBX，参照） | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTMUONH · router 改用 MuonH | 0 线：QBX | RTPIN · router 每行单独 hyperball（pin） | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 2.11 | 1.42 | 1.24 | 1.22 | 1.14 | 1.13 | 1.11 | 0.882 |
| q1 · step ~3,375 | 2.31 | 1.23 | 1.35 | 1.4 | 1.32 | 1.4 | 1.32 | 1.23 |
| q1 · step ~4,558 | 1.75 | 1.08 | 1.06 | 1.14 | 1.06 | 1.17 | 1.1 | 0.919 |
| q1 · step ~5,741 | 1.85 | 1.02 | 0.927 | 1.09 | 0.901 | 0.994 | 0.996 | 0.923 |
| q1 · step ~6,925 | 1.73 | 1.27 | 1.03 | 1.07 | 1.07 | 1.01 | 0.989 | 0.985 |
| q1 · step ~8,108 | 1.28 | 0.798 | 0.677 | 0.875 | 0.735 | 0.704 | 0.794 | 0.673 |
| q1 · step ~9,883 | 1.23 | 2.06 | 1.25 | 1.16 | 1.27 | 1.24 | 1.22 | 0.956 |
| q1 · step ~11,066 | 1.34 | 0.887 | 0.885 | 0.844 | 0.844 | 0.839 | 0.877 | 0.961 |
| q1 · step ~12,250 | 1.16 | 1.66 | 1.09 | 1.08 | 1.08 | 1.16 | 1.19 | 1.05 |
| q1 · step ~13,433 | 0.713 | 1.04 | 0.989 | 0.925 | 0.984 | 0.96 | 0.948 | 0.689 |
| q1 · step ~14,616 | 0.734 | 0.715 | 0.718 | 0.775 | 0.706 | 0.706 | 0.746 | 0.752 |
| q1 · step ~15,800 | 0.599 | 0.75 | 0.697 | 0.709 | 0.766 | 0.729 | 0.794 | 0.641 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 | 1.05 |
| q1 · step ~125 | 1.38 | 1.12 | 1.21 | 1.34 | 1.2 | 0.888 | 1.1 | 5.89 |
| q1 · step ~312 | 1.08 | 0.92 | 0.889 | 1.3 | 1.09 | 0.835 | 0.884 | 2.43 |
| q1 · step ~437 | 0.978 | 1.02 | 0.802 | 1.08 | 0.86 | 0.913 | 0.959 | 2.86 |
| q1 · step ~562 | 1.35 | 1.28 | 1.35 | 1.54 | 1.43 | 1.3 | 1.62 | 2.2 |
| q1 · step ~750 | 0.722 | 0.7 | 0.631 | 0.879 | 0.608 | 0.698 | 0.604 | 1.98 |
| q1 · step ~812 | 0.888 | 0.739 | 0.781 | 1.07 | 0.886 | 0.869 | 0.826 | 2.13 |
| q1 · step ~1,062 | 0.897 | 1.08 | 0.761 | 1.02 | 0.762 | 0.769 | 0.901 | 2.27 |
| q1 · step ~1,125 | 0.902 | 0.768 | 0.794 | 1.08 | 0.991 | 0.939 | 0.875 | 2.78 |
| q1 · step ~1,250 | 1.08 | 1.15 | 0.939 | 1.29 | 0.922 | 0.991 | 1.07 | 2.58 |
| q1 · step ~1,437 | 0.665 | 0.781 | 0.602 | 0.88 | 0.627 | 0.794 | 0.591 | 1.97 |
| q1 · step ~1,500 | 0.742 | 0.992 | 0.543 | 0.868 | 0.624 | 0.771 | 0.777 | 1.91 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | E2X（不用 QBX，参照） | RLR2 · router LR ×2 | RTMUONH · router 改用 MuonH | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | 0 线：QBX | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR0P5 · router LR ×0.5 | RTPIN · router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 1.65 | 1.29 | 1.25 | 1.18 | 1.18 | 1.15 | 1.15 | 1.01 |
| q1 · step ~1,975 | 2.53 | 1.28 | 0.916 | 0.977 | 1.08 | 1.1 | 0.98 | 1 |
| q1 · step ~3,291 | 2.45 | 1.05 | 0.778 | 0.797 | 0.823 | 0.985 | 0.786 | 0.732 |
| q1 · step ~4,608 | 1.66 | 0.933 | 0.715 | 0.699 | 0.666 | 1.06 | 0.625 | 0.713 |
| q1 · step ~5,925 | 1.79 | 0.809 | 0.808 | 0.667 | 0.754 | 0.857 | 0.827 | 0.763 |
| q1 · step ~7,241 | 1.45 | 0.826 | 0.813 | 0.683 | 0.721 | 0.928 | 0.722 | 0.774 |
| q1 · step ~9,216 | 1.44 | 0.824 | 0.908 | 0.756 | 0.903 | 0.792 | 0.774 | 0.835 |
| q1 · step ~10,533 | 0.954 | 0.746 | 0.663 | 0.591 | 0.657 | 0.694 | 0.706 | 0.669 |
| q1 · step ~11,850 | 0.99 | 1.28 | 1.37 | 1.14 | 1.33 | 1.39 | 1.27 | 1.24 |
| q1 · step ~13,166 | 0.861 | 0.952 | 1.03 | 0.81 | 0.986 | 0.922 | 0.94 | 0.933 |
| q1 · step ~14,483 | 0.765 | 1 | 0.996 | 0.768 | 0.961 | 0.96 | 0.954 | 0.938 |
| q1 · step ~15,800 | 0.599 | 0.709 | 0.766 | 0.641 | 0.729 | 0.75 | 0.697 | 0.794 |

（共 24 个点，均匀取 12 个，含首尾）

每层：一整个训练 step（所有 micro-batch、所有 rank）里分到 token 最多的 expert ÷ 平均值 − 1（DeepSeek-V3 的 MaxVio，0 = 完全均衡）；这里是所有层的平均。

**〔指标：MaxVio（最差层）〕**

**〔窗口：后 90% step〕**

| 横轴 | E2X（不用 QBX，参照） | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR2 · router LR ×2 | RLR0P5 · router LR ×0.5 | 0 线：QBX | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 4.54 | 2.81 | 1.88 | 1.74 | 1.57 | 1.48 | 1.45 | 1.22 |
| q1 · step ~3,375 | 5.86 | 1.92 | 2.04 | 1.98 | 1.98 | 1.68 | 1.63 | 1.75 |
| q1 · step ~4,558 | 3.03 | 1.85 | 1.84 | 1.31 | 1.71 | 1.52 | 1.68 | 1.28 |
| q1 · step ~5,741 | 5.28 | 1.74 | 1.66 | 1.46 | 1.29 | 1.4 | 1.48 | 1.4 |
| q1 · step ~6,925 | 5.28 | 2.64 | 1.41 | 1.78 | 1.8 | 1.69 | 1.49 | 1.62 |
| q1 · step ~8,108 | 3.08 | 1.58 | 1.19 | 0.846 | 0.962 | 0.965 | 1.06 | 0.965 |
| q1 · step ~9,883 | 2.44 | 3.43 | 1.51 | 2.04 | 1.6 | 1.59 | 1.52 | 1.35 |
| q1 · step ~11,066 | 2.54 | 1.34 | 1.21 | 1.21 | 1.27 | 1.18 | 1.36 | 1.38 |
| q1 · step ~12,250 | 3.26 | 2.55 | 1.29 | 1.59 | 1.45 | 1.58 | 1.78 | 1.33 |
| q1 · step ~13,433 | 1.1 | 1.47 | 1.4 | 1.31 | 1.28 | 1.26 | 1.24 | 1.03 |
| q1 · step ~14,616 | 1.14 | 1.3 | 1.44 | 1.32 | 1.05 | 1 | 1 | 1.27 |
| q1 · step ~15,800 | 0.879 | 1.29 | 1.21 | 1.32 | 1.14 | 1.67 | 1.62 | 1.03 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 | 4.54 |
| q1 · step ~125 | 2.16 | 1.82 | 1.96 | 2.03 | 1.54 | 1.29 | 1.59 | 13.1 |
| q1 · step ~312 | 1.45 | 1.2 | 1.3 | 1.91 | 1.56 | 1.25 | 1.19 | 3.73 |
| q1 · step ~437 | 1.19 | 1.32 | 1.08 | 1.38 | 1.23 | 1.13 | 1.32 | 4.02 |
| q1 · step ~562 | 2.08 | 1.71 | 1.95 | 2.17 | 1.88 | 2.26 | 2.56 | 3.61 |
| q1 · step ~750 | 0.856 | 1.34 | 0.957 | 1.22 | 0.885 | 1.16 | 0.857 | 4.02 |
| q1 · step ~812 | 1.36 | 1.71 | 1.12 | 1.66 | 1.25 | 1.14 | 1.16 | 5.69 |
| q1 · step ~1,062 | 1.1 | 2.06 | 1.06 | 1.85 | 0.985 | 0.982 | 1.1 | 3.63 |
| q1 · step ~1,125 | 1.44 | 1.41 | 1.07 | 1.7 | 1.58 | 1.27 | 1.11 | 13.7 |
| q1 · step ~1,250 | 1.88 | 1.58 | 1.32 | 1.67 | 1.57 | 1.55 | 1.46 | 7.79 |
| q1 · step ~1,437 | 0.99 | 1.36 | 0.827 | 1.3 | 1.04 | 1.08 | 1.03 | 3.84 |
| q1 · step ~1,500 | 1.01 | 1.73 | 0.781 | 1.1 | 0.889 | 1.38 | 1.06 | 3.63 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | E2X（不用 QBX，参照） | RTMUONH · router 改用 MuonH | RLR2 · router LR ×2 | RLR0P5 · router LR ×0.5 | RTADAMW · router 改用 AdamW，LR ×0.19 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RTPIN · router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 2.94 | 1.9 | 1.75 | 1.66 | 1.65 | 1.52 | 1.48 | 1.27 |
| q1 · step ~1,975 | 7.42 | 1.84 | 1.68 | 1.34 | 1.48 | 1.46 | 1.33 | 1.42 |
| q1 · step ~3,291 | 4.97 | 1.11 | 2.52 | 1.1 | 1.45 | 1.15 | 1.13 | 1.15 |
| q1 · step ~4,608 | 3.24 | 1.13 | 1.99 | 0.98 | 2.06 | 0.924 | 0.953 | 0.904 |
| q1 · step ~5,925 | 2.91 | 1.03 | 1.03 | 1.2 | 1.14 | 0.972 | 0.808 | 1.02 |
| q1 · step ~7,241 | 3.06 | 1.68 | 1.56 | 1.7 | 2.82 | 1.39 | 1.04 | 1.49 |
| q1 · step ~9,216 | 3.01 | 1.31 | 1.12 | 1.06 | 1.18 | 1.24 | 0.963 | 1.15 |
| q1 · step ~10,533 | 3.17 | 0.893 | 1.03 | 0.892 | 1.18 | 0.877 | 0.886 | 0.902 |
| q1 · step ~11,850 | 2.15 | 2.05 | 1.79 | 1.87 | 2.06 | 2.14 | 1.93 | 1.9 |
| q1 · step ~13,166 | 1.35 | 1.42 | 1.25 | 1.29 | 1.17 | 1.34 | 0.945 | 1.13 |
| q1 · step ~14,483 | 1.04 | 1.84 | 1.46 | 1.31 | 1.62 | 1.44 | 1.05 | 1.42 |
| q1 · step ~15,800 | 0.879 | 1.67 | 1.21 | 1.32 | 1.29 | 1.14 | 1.03 | 1.62 |

（共 24 个点，均匀取 12 个，含首尾）

同上，取最不均衡的那一层。

**〔指标：dead expert (%)〕**

**〔窗口：后 90% step〕**

| 横轴 | RLR2 · router LR ×2 | 0 线：QBX | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） | RTMUONH · router 改用 MuonH | RLR0P5 · router LR ×0.5 | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RTADAMW · router 改用 AdamW，LR ×0.19 |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 0.138% | 0.0804% | 0.0804% | 0.0804% | 0.046% | 0.023% | 0.0115% | 0.0115% |
| q1 · step ~3,375 | 0.103% | 0.0689% | 0.103% | 0.0689% | 0.0689% | 0.046% | 0.0345% | 0.046% |
| q1 · step ~4,558 | 0.184% | 0.126% | 0.138% | 0.046% | 0.207% | 0.0919% | 0.0345% | 0.0345% |
| q1 · step ~5,741 | 0.0115% | 0% | 0% | 0.0574% | 0.0345% | 0% | 0.0115% | 0% |
| q1 · step ~6,925 | 0% | 0% | 0% | 0.023% | 0% | 0% | 0% | 0% |
| q1 · step ~8,108 | 0% | 0% | 0% | 0.0345% | 0% | 0% | 0% | 0% |
| q1 · step ~9,883 | 0.126% | 0.126% | 0.149% | 0% | 0.115% | 0.103% | 0.023% | 0.0115% |
| q1 · step ~11,066 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~12,250 | 0.0804% | 0.0689% | 0.126% | 0% | 0.115% | 0.0574% | 0.046% | 0% |
| q1 · step ~13,433 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~14,616 | 0.0115% | 0% | 0.0115% | 0% | 0% | 0.0115% | 0% | 0% |
| q1 · step ~15,800 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% | 0.0345% |
| q1 · step ~125 | 0.264% | 0.0574% | 0.023% | 0.425% | 0.0804% | 0.0919% | 0.218% | 3.33% |
| q1 · step ~312 | 0.046% | 0.0115% | 0% | 0.149% | 0% | 0.0345% | 0.0804% | 0.954% |
| q1 · step ~437 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.793% |
| q1 · step ~562 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.54% |
| q1 · step ~750 | 0.103% | 0% | 0.0115% | 0.023% | 0.023% | 0.0345% | 0.0345% | 0.31% |
| q1 · step ~812 | 0.0115% | 0% | 0% | 0.0115% | 0% | 0.0345% | 0% | 0.172% |
| q1 · step ~1,062 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0574% |
| q1 · step ~1,125 | 0.138% | 0.023% | 0.115% | 0.0804% | 0.0919% | 0.172% | 0.161% | 0.138% |
| q1 · step ~1,250 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0804% |
| q1 · step ~1,437 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0919% |
| q1 · step ~1,500 | 0.023% | 0.023% | 0.023% | 0.0115% | 0.0115% | 0.0574% | 0.0574% | 0.172% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | E2X（不用 QBX，参照） | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 0.287% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~1,975 | 0.161% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~3,291 | 0.0689% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~4,608 | 0.0919% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~5,925 | 0.0804% | 0.023% | 0% | 0.0115% | 0.0345% | 0.023% | 0.0689% | 0.0115% |
| q1 · step ~7,241 | 0.0345% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~9,216 | 0.023% | 0% | 0% | 0% | 0% | 0% | 0% | 0.0115% |
| q1 · step ~10,533 | 0.0115% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~11,850 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~13,166 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~14,483 | 0% | 0.0115% | 0% | 0.0345% | 0.0345% | 0% | 0.0574% | 0.0574% |
| q1 · step ~15,800 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

分到的 token 不到平均值 10% 的 expert 数，占（层数 × 128）的百分比。

**〔指标：|bias| 最大〕**

**〔窗口：后 90% step〕**

| 横轴 | E2X（不用 QBX，参照） |
|---|---|
| q1 · step ~2,191 | 0.41 |
| q1 · step ~3,375 | 0.598 |
| q1 · step ~4,558 | 0.782 |
| q1 · step ~5,741 | 0.95 |
| q1 · step ~6,925 | 1.11 |
| q1 · step ~8,108 | 1.25 |
| q1 · step ~9,883 | 1.42 |
| q1 · step ~11,066 | 1.52 |
| q1 · step ~12,250 | 1.58 |
| q1 · step ~13,433 | 1.63 |
| q1 · step ~14,616 | 1.68 |
| q1 · step ~15,800 | 1.73 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | E2X（不用 QBX，参照） |
|---|---|
| q1 · step ~62 | 0.001 |
| q1 · step ~125 | 0.1 |
| q1 · step ~312 | 0.266 |
| q1 · step ~437 | 0.22 |
| q1 · step ~562 | 0.192 |
| q1 · step ~750 | 0.194 |
| q1 · step ~812 | 0.206 |
| q1 · step ~1,062 | 0.23 |
| q1 · step ~1,125 | 0.25 |
| q1 · step ~1,250 | 0.264 |
| q1 · step ~1,437 | 0.296 |
| q1 · step ~1,500 | 0.31 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | E2X（不用 QBX，参照） |
|---|---|
| q1 · step ~658 | 0.182 |
| q1 · step ~1,975 | 0.376 |
| q1 · step ~3,291 | 0.582 |
| q1 · step ~4,608 | 0.796 |
| q1 · step ~5,925 | 0.978 |
| q1 · step ~7,241 | 1.15 |
| q1 · step ~9,216 | 1.37 |
| q1 · step ~10,533 | 1.48 |
| q1 · step ~11,850 | 1.56 |
| q1 · step ~13,166 | 1.62 |
| q1 · step ~14,483 | 1.67 |
| q1 · step ~15,800 | 1.73 |

（共 24 个点，均匀取 12 个，含首尾）

DSV3 每个 expert 的 bias 在所有层里的最大绝对值；红色虚线 = Boxiang 预设的健康上限 1。注意 top-8 选择只看同一层 bias 之间的差，所有 expert 一起抬高并不改变路由（例如 A 的 q3 第 0 层 bias 在 +11.2 到 +11.7 之间）。softmax 没有 bias。

**〔指标：logit 饱和 (%)〕**

**〔窗口：后 90% step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR0P5 · router LR ×0.5 | RTPIN · router 每行单独 hyperball（pin） | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | E2X（不用 QBX，参照） | RLR2 · router LR ×2 | RTMUONH · router 改用 MuonH |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 90.7% | 53.2% | 47.6% | 46.6% | 44.7% | 41.3% | 37.9% | 2.23% |
| q1 · step ~3,375 | 92.1% | 62% | 57.6% | 57.2% | 55.7% | 50.7% | 49% | 12% |
| q1 · step ~4,558 | 93.1% | 63.8% | 57.7% | 55.9% | 55.9% | 47.2% | 49.5% | 20.3% |
| q1 · step ~5,741 | 92.6% | 72.1% | 68.2% | 67.3% | 66.9% | 61.7% | 61.6% | 30.9% |
| q1 · step ~6,925 | 92.7% | 74.1% | 70.3% | 69.1% | 70.5% | 63.2% | 65.2% | 38% |
| q1 · step ~8,108 | 93.5% | 76% | 71.4% | 70.5% | 70.8% | 57.1% | 64.3% | 43.2% |
| q1 · step ~9,883 | 91.7% | 73.3% | 70.8% | 70% | 70.6% | 61.1% | 65.8% | 44.2% |
| q1 · step ~11,066 | 92.1% | 73.8% | 70.7% | 68.9% | 69.7% | 55.5% | 63.6% | 46.8% |
| q1 · step ~12,250 | 90.5% | 73.5% | 71.1% | 70.1% | 70.6% | 59.6% | 66.9% | 47.5% |
| q1 · step ~13,433 | 92.2% | 77.7% | 75.2% | 74.2% | 73.8% | 54.5% | 70% | 54.1% |
| q1 · step ~14,616 | 91.1% | 76% | 73.7% | 72.3% | 72.5% | 54.8% | 68.6% | 53.8% |
| q1 · step ~15,800 | 91.3% | 77.9% | 75.5% | 74.4% | 74.2% | 58% | 71% | 55% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~125 | 0.33% | 0.3% | 0.02% | 8.23% | 14.8% | 0.01% | 0.42% | 0.04% |
| q1 · step ~312 | 4.62% | 6.14% | 0.19% | 13.4% | 56.7% | 0.05% | 3.66% | 2.01% |
| q1 · step ~437 | 5.06% | 5.07% | 0.48% | 7.76% | 58% | 0.01% | 4.43% | 3.51% |
| q1 · step ~562 | 3.99% | 4.01% | 0.93% | 4.87% | 53.4% | 0.01% | 3.53% | 4.41% |
| q1 · step ~750 | 28.1% | 27.6% | 17.6% | 26.5% | 79.8% | 0% | 25.4% | 26.5% |
| q1 · step ~812 | 31.3% | 32.9% | 22.9% | 27.3% | 82.9% | 0% | 30.5% | 30% |
| q1 · step ~1,062 | 26.8% | 26.7% | 24.7% | 23.5% | 82.1% | 0.03% | 28.4% | 30.1% |
| q1 · step ~1,125 | 35.9% | 41% | 37.7% | 32.6% | 85.8% | 0.06% | 38.8% | 40.2% |
| q1 · step ~1,250 | 32.7% | 34.7% | 35.8% | 29.7% | 87% | 0.12% | 35% | 33.6% |
| q1 · step ~1,437 | 46.6% | 46.8% | 47.3% | 42.3% | 89.1% | 0.39% | 46.2% | 46.9% |
| q1 · step ~1,500 | 33.3% | 35.5% | 36% | 31.2% | 88.8% | 0.6% | 34.9% | 33% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR2 · router LR ×2 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） | RLR0P5 · router LR ×0.5 | RTMUONH · router 改用 MuonH |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 79.7% | 26% | 25.2% | 24.2% | 22% | 21.4% | 11.1% | 0% |
| q1 · step ~1,975 | 90.7% | 45.5% | 51.2% | 51.8% | 51.1% | 48.1% | 56.9% | 2.35% |
| q1 · step ~3,291 | 91% | 41.8% | 51.8% | 51.7% | 50.2% | 45.7% | 55.2% | 9.73% |
| q1 · step ~4,608 | 91.8% | 58.1% | 63.1% | 63.3% | 62.2% | 55.2% | 66.9% | 21.5% |
| q1 · step ~5,925 | 92.7% | 64.5% | 69.7% | 69.8% | 69.5% | 63.3% | 73.6% | 34% |
| q1 · step ~7,241 | 91.9% | 61.3% | 66.6% | 68.5% | 68.8% | 59.8% | 71.9% | 37% |
| q1 · step ~9,216 | 91.1% | 63.6% | 67.6% | 68.3% | 69% | 59.7% | 71.9% | 41.9% |
| q1 · step ~10,533 | 91.2% | 64.6% | 69% | 69.3% | 70.2% | 59.5% | 72.8% | 44.4% |
| q1 · step ~11,850 | 90.4% | 65.4% | 69.1% | 69.2% | 69.7% | 57.9% | 72.7% | 46.5% |
| q1 · step ~13,166 | 92.3% | 69.1% | 72.8% | 73.2% | 74.8% | 51.2% | 76.6% | 52.9% |
| q1 · step ~14,483 | 92% | 68.3% | 73% | 72.9% | 74.9% | 49.5% | 76.3% | 53.5% |
| q1 · step ~15,800 | 91.3% | 71% | 74.4% | 74.2% | 75.5% | 58% | 77.9% | 55% |

（共 24 个点，均匀取 12 个，含首尾）

router logit |z| > 4 的比例（各层平均；只看 rank 0 的第一个 micro-batch）。包括 z < −4（明确拒绝某个 expert，正常）。

**〔指标：z > +4 (%)〕**

**〔窗口：后 90% step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~3,375 | 0.15% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~4,558 | 0.19% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~5,741 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~6,925 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~8,108 | 0.18% | 0% | 0% | 0% | 0.01% | 0% | 0% | 0% |
| q1 · step ~9,883 | 0.12% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~11,066 | 0.14% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~12,250 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~13,433 | 0.13% | 0% | 0% | 0% | 0.01% | 0% | 0% | 0% |
| q1 · step ~14,616 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~15,800 | 0.08% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~125 | 0.18% | 0.12% | 0.02% | 0.43% | 1.78% | 0.01% | 0.4% | 0.04% |
| q1 · step ~312 | 0% | 0% | 0% | 0% | 0.01% | 0.05% | 0% | 0% |
| q1 · step ~437 | 0% | 0% | 0% | 0% | 0.02% | 0.01% | 0% | 0% |
| q1 · step ~562 | 0% | 0% | 0% | 0% | 0.05% | 0.01% | 0% | 0% |
| q1 · step ~750 | 0% | 0% | 0% | 0% | 0.02% | 0% | 0% | 0% |
| q1 · step ~812 | 0% | 0% | 0% | 0% | 0.03% | 0% | 0% | 0% |
| q1 · step ~1,062 | 0% | 0% | 0% | 0% | 0.04% | 0% | 0% | 0% |
| q1 · step ~1,125 | 0% | 0% | 0% | 0% | 0.04% | 0% | 0% | 0% |
| q1 · step ~1,250 | 0% | 0% | 0% | 0% | 0.06% | 0% | 0% | 0% |
| q1 · step ~1,437 | 0% | 0% | 0% | 0% | 0.05% | 0% | 0% | 0% |
| q1 · step ~1,500 | 0% | 0% | 0% | 0% | 0.07% | 0% | 0% | 0% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 0.02% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~1,975 | 0.07% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~3,291 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~4,608 | 0.14% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~5,925 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~7,241 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~9,216 | 0.12% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~10,533 | 0.11% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~11,850 | 0.1% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~13,166 | 0.15% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~14,483 | 0.13% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~15,800 | 0.08% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

z > +4 的比例：分数被钉在 1，选中的 expert 之间失去区分度（坏）；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔指标：top-8 pinned (%)〕**

**〔窗口：后 90% step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RLR2 · router LR ×2 | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | 0 线：QBX | E2X（不用 QBX，参照） | RLR0P5 · router LR ×0.5 | RTPIN · router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 8.27% | 0.25% | 0.07% | 0.05% | 0.03% | 0.01% | 0% | 0% |
| q1 · step ~3,375 | 9.9% | 0.1% | 0.13% | 0.04% | 0.03% | 0.03% | 0% | 0.01% |
| q1 · step ~4,558 | 12% | 0.24% | 0.18% | 0.12% | 0.09% | 0.06% | 0.03% | 0.02% |
| q1 · step ~5,741 | 8.34% | 0.08% | 0.17% | 0.04% | 0.03% | 0.02% | 0.01% | 0.02% |
| q1 · step ~6,925 | 8.5% | 0.06% | 0.18% | 0.03% | 0.03% | 0.02% | 0.01% | 0.02% |
| q1 · step ~8,108 | 11.4% | 0.18% | 0.45% | 0.16% | 0.16% | 0.14% | 0.06% | 0.07% |
| q1 · step ~9,883 | 7.74% | 0.09% | 0.18% | 0.04% | 0.04% | 0.03% | 0.01% | 0.03% |
| q1 · step ~11,066 | 8.72% | 0.18% | 0.26% | 0.11% | 0.1% | 0.07% | 0.04% | 0.04% |
| q1 · step ~12,250 | 6.25% | 0.07% | 0.13% | 0.04% | 0.04% | 0.02% | 0.01% | 0.03% |
| q1 · step ~13,433 | 8.64% | 0.17% | 0.37% | 0.17% | 0.13% | 0.12% | 0.05% | 0.05% |
| q1 · step ~14,616 | 6.4% | 0.12% | 0.16% | 0.07% | 0.05% | 0.04% | 0.03% | 0.04% |
| q1 · step ~15,800 | 5.3% | 0.09% | 0.13% | 0.06% | 0.03% | 0.05% | 0.02% | 0.02% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~125 | 11.6% | 7.72% | 1.29% | 26.5% | 70.5% | 0.43% | 24.9% | 2.56% |
| q1 · step ~312 | 0.02% | 0.01% | 0.11% | 0.03% | 0.75% | 3.32% | 0.04% | 0.02% |
| q1 · step ~437 | 0% | 0% | 0.01% | 0.01% | 1.37% | 0.58% | 0% | 0% |
| q1 · step ~562 | 0.02% | 0.03% | 0.01% | 0.07% | 2.9% | 0.39% | 0.01% | 0.02% |
| q1 · step ~750 | 0% | 0% | 0% | 0% | 1.47% | 0.08% | 0% | 0% |
| q1 · step ~812 | 0% | 0% | 0% | 0% | 1.6% | 0.04% | 0% | 0% |
| q1 · step ~1,062 | 0.01% | 0.01% | 0% | 0.02% | 2.55% | 0.05% | 0% | 0% |
| q1 · step ~1,125 | 0% | 0% | 0% | 0.01% | 2.31% | 0.03% | 0% | 0% |
| q1 · step ~1,250 | 0.01% | 0.01% | 0% | 0.02% | 3.63% | 0.04% | 0% | 0% |
| q1 · step ~1,437 | 0% | 0% | 0% | 0% | 3.19% | 0.02% | 0% | 0% |
| q1 · step ~1,500 | 0.02% | 0% | 0% | 0.02% | 4.42% | 0.04% | 0% | 0.01% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 1.05% | 0.3% | 0% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~1,975 | 4.41% | 0.03% | 0% | 0% | 0% | 0.01% | 0% | 0.01% |
| q1 · step ~3,291 | 8.02% | 0.09% | 0.02% | 0.04% | 0.01% | 0.14% | 0.01% | 0.02% |
| q1 · step ~4,608 | 8.76% | 0.11% | 0.03% | 0.03% | 0.01% | 0.13% | 0.01% | 0.02% |
| q1 · step ~5,925 | 8.55% | 0.06% | 0.02% | 0.02% | 0.01% | 0.19% | 0.02% | 0.02% |
| q1 · step ~7,241 | 8.14% | 0.17% | 0.06% | 0.05% | 0.02% | 0.24% | 0.04% | 0.07% |
| q1 · step ~9,216 | 7.68% | 0.1% | 0.04% | 0.05% | 0.01% | 0.21% | 0.02% | 0.04% |
| q1 · step ~10,533 | 7.13% | 0.11% | 0.05% | 0.06% | 0.01% | 0.2% | 0.04% | 0.04% |
| q1 · step ~11,850 | 6.51% | 0.09% | 0.03% | 0.05% | 0.01% | 0.18% | 0.02% | 0.03% |
| q1 · step ~13,166 | 9.68% | 0.13% | 0.1% | 0.14% | 0.03% | 0.25% | 0.07% | 0.06% |
| q1 · step ~14,483 | 8.53% | 0.29% | 0.16% | 0.16% | 0.07% | 0.24% | 0.07% | 0.09% |
| q1 · step ~15,800 | 5.3% | 0.09% | 0.03% | 0.06% | 0.02% | 0.13% | 0.02% | 0.05% |

（共 24 个点，均匀取 12 个，含首尾）

选中的 8 个 expert 里分数卡在 1 附近的比例；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔指标：最大 |logit|〕**

**〔窗口：后 90% step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | E2X（不用 QBX，参照） | RLR0P5 · router LR ×0.5 | 0 线：QBX | RLR2 · router LR ×2 | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 25 | 11.6 | 11.1 | 10.7 | 10.6 | 10.3 | 9.44 | 9.33 |
| q1 · step ~3,375 | 29.2 | 11.9 | 11.8 | 11.4 | 11.7 | 11.8 | 9.17 | 10.6 |
| q1 · step ~4,558 | 31.5 | 11.2 | 12.4 | 12.4 | 11.6 | 10.9 | 9.84 | 11.3 |
| q1 · step ~5,741 | 37.6 | 12.8 | 12.6 | 12.2 | 12.3 | 11.8 | 12.9 | 11.3 |
| q1 · step ~6,925 | 39.1 | 12.1 | 12.7 | 12.5 | 13.7 | 12.7 | 11.4 | 11.7 |
| q1 · step ~8,108 | 37.4 | 12.4 | 12.8 | 13.6 | 12.4 | 12.2 | 11.2 | 12.1 |
| q1 · step ~9,883 | 38.4 | 13.4 | 13.4 | 12.8 | 13.8 | 12.6 | 11.8 | 11.7 |
| q1 · step ~11,066 | 36.5 | 12.3 | 12.9 | 13.5 | 13.7 | 13.5 | 12.7 | 12.3 |
| q1 · step ~12,250 | 35.7 | 13.6 | 13.3 | 13.5 | 13 | 13.7 | 11.3 | 11.8 |
| q1 · step ~13,433 | 36.6 | 12.5 | 14.4 | 14.4 | 13.8 | 12.5 | 12.1 | 12.2 |
| q1 · step ~14,616 | 34.3 | 12.9 | 13.9 | 12.9 | 13.4 | 13.1 | 12.5 | 12 |
| q1 · step ~15,800 | 33.3 | 13.9 | 13.1 | 13.1 | 13.4 | 13.9 | 11.8 | 11.8 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RLR0P5 · router LR ×0.5 | RLR2 · router LR ×2 | RTADAMW · router 改用 AdamW，LR ×0.19 | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 | 3.39 |
| q1 · step ~125 | 8.21 | 7.05 | 7.16 | 9.76 | 12.1 | 5.83 | 9.65 | 7.26 |
| q1 · step ~312 | 7.38 | 8.35 | 6.78 | 9.76 | 13.7 | 7.49 | 6.69 | 7.44 |
| q1 · step ~437 | 7.44 | 7.74 | 6.19 | 8.19 | 14 | 8.25 | 6.79 | 7.29 |
| q1 · step ~562 | 7.59 | 7.74 | 6.54 | 8.09 | 15.6 | 8.33 | 6.91 | 7.6 |
| q1 · step ~750 | 8.35 | 8.57 | 7.55 | 8.44 | 17 | 6.87 | 7.59 | 8.05 |
| q1 · step ~812 | 9.01 | 8.51 | 7.74 | 8.8 | 17.7 | 6.8 | 7.99 | 8.15 |
| q1 · step ~1,062 | 9.22 | 8.46 | 8.43 | 9.29 | 19.7 | 7.46 | 8.24 | 8.7 |
| q1 · step ~1,125 | 9.9 | 10.2 | 8.47 | 9.39 | 20.6 | 7.25 | 8.86 | 9.65 |
| q1 · step ~1,250 | 9.77 | 8.75 | 8.84 | 9.79 | 20.4 | 7.18 | 8.7 | 9.43 |
| q1 · step ~1,437 | 10.1 | 9.16 | 9.23 | 9.83 | 21.6 | 7.88 | 9.4 | 9.69 |
| q1 · step ~1,500 | 9.73 | 10 | 10.3 | 10.2 | 20.9 | 7.4 | 8.68 | 9.82 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR2 · router LR ×2 | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | 0 线：QBX | E2X（不用 QBX，参照） | RTPIN · router 每行单独 hyperball（pin） | RLR0P5 · router LR ×0.5 | RTMUONH · router 改用 MuonH |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 16.2 | 9.96 | 8.43 | 7.92 | 7.67 | 7.62 | 7.38 | 6.85 |
| q1 · step ~1,975 | 24 | 10.8 | 9.52 | 10.7 | 11 | 9.36 | 10.1 | 8.01 |
| q1 · step ~3,291 | 29.3 | 11.2 | 11.4 | 12.3 | 11.6 | 10.2 | 12.8 | 10.1 |
| q1 · step ~4,608 | 38 | 13.2 | 12.2 | 12.4 | 11.8 | 11.6 | 12.3 | 11.4 |
| q1 · step ~5,925 | 38.6 | 12.6 | 11.9 | 12.8 | 12.5 | 11.2 | 12.4 | 11.9 |
| q1 · step ~7,241 | 37.5 | 12.4 | 12.5 | 12.5 | 12.6 | 12 | 12.5 | 14.8 |
| q1 · step ~9,216 | 38.4 | 13.2 | 12.5 | 14.1 | 12.4 | 11.9 | 12.8 | 11.2 |
| q1 · step ~10,533 | 38.3 | 12.9 | 12.6 | 14.7 | 13.2 | 12.3 | 13.2 | 13.8 |
| q1 · step ~11,850 | 38 | 13.2 | 13.3 | 13.5 | 13.7 | 12.1 | 14.7 | 12.1 |
| q1 · step ~13,166 | 35.4 | 12.2 | 12.7 | 12.6 | 12.3 | 12.4 | 12.5 | 10.9 |
| q1 · step ~14,483 | 35.4 | 12.9 | 13.4 | 13 | 14.4 | 12.5 | 13 | 11.8 |
| q1 · step ~15,800 | 33.3 | 13.4 | 13.9 | 13.1 | 13.9 | 11.8 | 13.1 | 11.8 |

（共 24 个点，均匀取 12 个，含首尾）

所有层里最大的 |logit|（rank 0 的第一个 micro-batch）。

**〔指标：gate 更新幅度〕**

**〔窗口：后 90% step〕**

| 横轴 | RLR2 · router LR ×2 | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RTMUONH · router 改用 MuonH | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR0P5 · router LR ×0.5 |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~2,191 | 0.0188 | 0.0098 | 0.0098 | 0.0098 | 0.0098 | 0.0098 | 0.0056 | 0.0053 |
| q1 · step ~3,375 | 0.0173 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.0048 | 0.0049 |
| q1 · step ~4,558 | 0.0158 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0083 | 0.0044 | 0.0046 |
| q1 · step ~5,741 | 0.0142 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.004 | 0.0042 |
| q1 · step ~6,925 | 0.0127 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0036 | 0.0038 |
| q1 · step ~8,108 | 0.0111 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0033 | 0.0035 |
| q1 · step ~9,883 | 0.0088 | 0.0049 | 0.0049 | 0.0048 | 0.0049 | 0.0049 | 0.0029 | 0.003 |
| q1 · step ~11,066 | 0.0073 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0026 | 0.0026 |
| q1 · step ~12,250 | 0.0057 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0034 | 0.0022 | 0.0022 |
| q1 · step ~13,433 | 0.0042 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0027 | 0.0018 | 0.0018 |
| q1 · step ~14,616 | 0.0028 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0019 | 0.0013 | 0.0013 |
| q1 · step ~15,800 | 0.001 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0005 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR2 · router LR ×2 | RTMUONH · router 改用 MuonH | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） | RLR0P5 · router LR ×0.5 |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~62 | 0.0745 | 0.0222 | 0.0112 | 0.0111 | 0.0111 | 0.0111 | 0.0111 | 0.0058 |
| q1 · step ~125 | 0.013 | 0.0215 | 0.0112 | 0.0112 | 0.0111 | 0.0111 | 0.0112 | 0.006 |
| q1 · step ~312 | 0.0108 | 0.021 | 0.0111 | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0059 |
| q1 · step ~437 | 0.0096 | 0.0208 | 0.011 | 0.0109 | 0.0109 | 0.0108 | 0.0109 | 0.0058 |
| q1 · step ~562 | 0.0088 | 0.0207 | 0.0109 | 0.0108 | 0.0108 | 0.0108 | 0.0108 | 0.0058 |
| q1 · step ~750 | 0.008 | 0.0204 | 0.0107 | 0.0107 | 0.0107 | 0.0106 | 0.0107 | 0.0057 |
| q1 · step ~812 | 0.0078 | 0.0203 | 0.0106 | 0.0106 | 0.0106 | 0.0106 | 0.0106 | 0.0057 |
| q1 · step ~1,062 | 0.0072 | 0.0201 | 0.0105 | 0.0105 | 0.0105 | 0.0105 | 0.0105 | 0.0057 |
| q1 · step ~1,125 | 0.0069 | 0.02 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0104 | 0.0056 |
| q1 · step ~1,250 | 0.0067 | 0.0199 | 0.0104 | 0.0104 | 0.0104 | 0.0103 | 0.0104 | 0.0056 |
| q1 · step ~1,437 | 0.0064 | 0.0196 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0055 |
| q1 · step ~1,500 | 0.0062 | 0.0195 | 0.0102 | 0.0102 | 0.0102 | 0.0101 | 0.0102 | 0.0055 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | RLR2 · router LR ×2 | RTMUONH · router 改用 MuonH | 0 线：QBX | EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | RTPIN · router 每行单独 hyperball（pin） | E2X（不用 QBX，参照） | RTADAMW · router 改用 AdamW，LR ×0.19 | RLR0P5 · router LR ×0.5 |
|---|---|---|---|---|---|---|---|---|
| q1 · step ~658 | 0.0206 | 0.0108 | 0.0107 | 0.0107 | 0.0107 | 0.0107 | 0.0084 | 0.0058 |
| q1 · step ~1,975 | 0.0191 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | 0.0057 | 0.0054 |
| q1 · step ~3,291 | 0.0175 | 0.0091 | 0.0091 | 0.0091 | 0.0091 | 0.0091 | 0.005 | 0.005 |
| q1 · step ~4,608 | 0.0157 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0082 | 0.0042 | 0.0045 |
| q1 · step ~5,925 | 0.014 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.004 | 0.0042 |
| q1 · step ~7,241 | 0.0123 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0065 | 0.0036 | 0.0038 |
| q1 · step ~9,216 | 0.0096 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0031 | 0.0032 |
| q1 · step ~10,533 | 0.0079 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0027 | 0.0028 |
| q1 · step ~11,850 | 0.0062 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0023 | 0.0024 |
| q1 · step ~13,166 | 0.0046 | 0.0028 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0019 | 0.0019 |
| q1 · step ~14,483 | 0.003 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.0014 | 0.0014 |
| q1 · step ~15,800 | 0.001 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0007 | 0.0005 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

router 权重这一步的变化量 ÷ 权重大小，各层平均（Boxiang 只作参考，不作判据）。

#### 训练最后一步的 router health（q1，step 15,800）

|   | MaxVio（层平均） | MaxVio（最差层） | dead expert (%) | \|bias\| 最大 | logit 饱和 (%) | z > +4 (%) | top-8 pinned (%) | 最大 \|logit\| | gate 更新幅度 |
|---|---|---|---|---|---|---|---|---|---|
| 0 线：QBX | 0.729 | 1.14 | 0% | · | 74.4% | 0% | 0.03% | 13.1 | 0.0007 |
| EMA5 · β 用 EMA 0.5 平滑（默认 0 = 每步直接替换） | 0.641 | 1.03 | 0% | · | 74.2% | 0% | 0.06% | 13.9 | 0.0007 |
| RLR0P5 · router LR ×0.5 | 0.697 | 1.32 | 0% | · | 77.9% | 0% | 0.02% | 13.1 | 0.0005 |
| RLR2 · router LR ×2 | 0.709 | 1.21 | 0% | · | 71% | 0% | 0.13% | 13.4 | 0.001 |
| RTADAMW · router 改用 AdamW，LR ×0.19 | 0.75 | 1.29 | 0% | · | 91.3% | 0.08% | 5.3% | 33.3 | 0.0005 |
| RTMUONH · router 改用 MuonH | 0.766 | 1.67 | 0% | · | 55% | 0% | 0.09% | 11.8 | 0.0007 |
| RTPIN · router 每行单独 hyperball（pin） | 0.794 | 1.62 | 0% | · | 75.5% | 0% | 0.02% | 11.8 | 0.0007 |
| E2X（不用 QBX，参照） | 0.599 | 0.879 | 0% | 1.73 | 58% | 0% | 0.05% | 13.9 | 0.0007 |

### 数据 derisk round 2

两个 arm 都是 E2X 架构（latent d = h/2，512 个 routed expert 选 16 + 1 shared），在 11-06 的离线 prepack 数据上做 KD：pack plan `prepack_tcfull_snap1106_0731_q3e2x`（147.7B token，几乎不重复），teacher MiMo-V2.5-Pro-Base（tc_full cache），α 0.8、top-64、tail 采样 4 次（S64Y），doc mask。**A** = E2X 原版 router（DSV3 expert bias 1e-3 + seq aux 1e-4，也是 461B 生产默认）；**B** = E2X + QBX（quantile balancing，全局精确分位数；aux 0，无 expert bias；Megatron qbx2，255 bins）。两者命令行只差 router 的 4 个参数，数据和顺序、步数、LR、seed 1 都相同。
0 线和老实验 tab 里“数据 derisk 和 2.5 vs 2.6”一节相同：8K 窗口 = 各线 − **MUONH_FIT**；32K 窗口 = 各线的 32K 窗口分数 − MUONH_FIT（8K 训练，用它的 8K 分数）。实线 = KD 的 A / B，两条实线的距离 = KD 下 QBX 的效果（B − A）；虚线 = 参照（650B 数据上的 CE：E2X 和 PROD1_DPSK）。只有 q1–q3（11-06 16:40 开始训练）；每个 checkpoint 训完后自动评测（同一次加载出 8K / 32K）、自动画上。

| 线 | 数据 | 架构 | loss | Change ID（8K 窗口） |
|---|---|---|---|---|
| A：KD 2.5 · E2X · prepack 数据 | prepack 数据 147.7B token（tc_full 11-06 快照），32K；每个 rung 按顺序读前一段：q1 33.2B、q2 76.8B、q3 147.7B（整份） | PROD1_DPSK + latent MoE（d = h/2），routed expert 512 个选 16 个（= E2X）；router = DSV3 expert bias 1e-3 + seq aux 1e-4；文档 mask | KD，teacher MiMo-2.5-Pro-Base | `PROD1_DPSK_LATENT2_E2X_KD_A0P8_S64Y_MIMO25_PPFULL` |
| B：KD 2.5 · E2X + QBX · prepack 数据 | 同上 | 同上，只把 router 换成 QBX（quantile balancing，全局精确分位数；aux 0，无 expert bias） | KD，teacher MiMo-2.5-Pro-Base | `PROD1_DPSK_LATENT2_E2X_QBX_KD_A0P8_S64Y_MIMO25_PPFULL` |
| C：A 的 q1 · 在 megatron-lm 上重跑 | 同 A（同一个 pack plan、同顺序），只有 q1 | 同 A；代码换成生产的 megatron-lm（分支 xxdev，3B 生产脚本，原生 `--pack-plan`）：LayerWise + Megatron 的 hyperball，梯度归约 bf16 | 同 A | `ULTRA_XXDEV_3B_KD_A0P8_S64Y_MIMO25_PPFULL` |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 650B 数据，32K | PROD1_DPSK + latent MoE（d = h/2），routed expert 512 个选 16 个：每个 token 的计算量和 PROD1_DPSK 基本相同，routed 参数 ×2（不是等参数）；文档 mask | CE | `PROD1_DPSK_LATENT2_E2X` |
| CE · PROD1_DPSK · 650B 数据（参照） | 650B 数据，32K | PROD1_DPSK（E2X 的基础架构：没有 latent MoE，expert 不加倍）；文档 mask | CE | `PROD1_DPSK` |
| 0 线：MUONH_FIT · CE · 650B 数据<br>只在绝对值 tab | 650B 数据，8K | MUONH_FIT：128 选 8 MoE、softmax router、全注意力；MuonH、拟合 LR（前两个 tab 的 0 线） | CE | `MUONH_FIT` |

A、B 都是 α 0.8（KD 0.8 + CE 0.2），tail = S64Y（top-64 + 采样 tail 4 draws，y 精确），MuonH + 拟合 LR，seed 1；数据 = pack plan `prepack_tcfull_snap1106_0731_q3e2x`（4,508,032 条 × 32K = 147.7B token，padding 0.03%；按 q3 的 70,438 步 × 64 条做的），A、B 读同一份、顺序相同；几乎不重复：各数据源被读到的比例中位数 2.8%，99% 分位 18.7%，最多 1.05 遍。32K 窗口的评测 Change ID 在后面加 _W32K。虚线 = 参照：650B 数据上 32K 训练（加文档 mask）的 CE，一条和 A 同架构、同 router（E2X），一条是 PROD1_DPSK 本身，所有 tab 都画（和「数据 derisk 和 2.5 vs 2.6」里同样的线）。

**〔指标：overall_tsqw〕**

**〔视图：8K 窗口 · 绝对值〕**

**8K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据 | 2.1801 | 1.8971 | 1.7280 | 1.6151 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.1454 | 1.8567 | 1.6886 | 1.5754 | 1.4945 | 1.4315 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.0996 | 1.8072 | 1.6429 | 1.5324 | 1.4546 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.7555 | 1.5858 | 1.4744 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.7552 | 1.5871 | 1.4751 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.7545 | · | · | · | · |

**〔视图：32K 窗口 · 绝对值〕**

**32K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据（8K 窗口分数） | 2.1801 | 1.8971 | 1.7280 | 1.6151 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.1124 | 1.8255 | 1.6586 | 1.5465 | 1.4664 | 1.4040 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.0671 | 1.7768 | 1.6138 | 1.5042 | 1.4272 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.7255 | 1.5570 | 1.4468 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.7252 | 1.5584 | 1.4474 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.7245 | · | · | · | · |

**〔视图：8K 窗口 · 差值〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0325 | -0.0417 | -0.0395 | -0.0397 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0782 | -0.0912 | -0.0851 | -0.0827 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1429 | -0.1422 | -0.1407 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1432 | -0.1409 | -0.1400 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1439 | · | · |

**〔视图：32K 窗口 · 差值〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0655 | -0.0729 | -0.0695 | -0.0686 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1108 | -0.1216 | -0.1143 | -0.1109 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1729 | -0.1711 | -0.1683 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1733 | -0.1696 | -0.1677 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1740 | · | · |

**〔指标：overall_tw〕**

**〔视图：8K 窗口 · 绝对值〕**

**8K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据 | 2.1700 | 1.8835 | 1.7109 | 1.5949 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.1361 | 1.8423 | 1.6704 | 1.5542 | 1.4714 | 1.4067 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.0899 | 1.7921 | 1.6241 | 1.5103 | 1.4308 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.7388 | 1.5645 | 1.4503 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.7382 | 1.5659 | 1.4509 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.7377 | · | · | · | · |

**〔视图：32K 窗口 · 绝对值〕**

**32K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据（8K 窗口分数） | 2.1700 | 1.8835 | 1.7109 | 1.5949 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.1041 | 1.8122 | 1.6415 | 1.5263 | 1.4442 | 1.3801 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.0584 | 1.7627 | 1.5959 | 1.4831 | 1.4043 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.7098 | 1.5366 | 1.4236 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.7092 | 1.5381 | 1.4242 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.7087 | · | · | · | · |

**〔视图：8K 窗口 · 差值〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0320 | -0.0427 | -0.0404 | -0.0406 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0782 | -0.0930 | -0.0868 | -0.0846 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1462 | -0.1464 | -0.1445 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1468 | -0.1449 | -0.1440 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1474 | · | · |

**〔视图：32K 窗口 · 差值〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0640 | -0.0729 | -0.0694 | -0.0686 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1097 | -0.1224 | -0.1149 | -0.1118 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1752 | -0.1742 | -0.1713 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1759 | -0.1727 | -0.1707 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1764 | · | · |

**〔指标：overall_macro〕**

**〔视图：8K 窗口 · 绝对值〕**

**8K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据 | 2.2352 | 1.9572 | 1.7927 | 1.6839 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.2002 | 1.9176 | 1.7542 | 1.6450 | 1.5669 | 1.5062 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.1550 | 1.8697 | 1.7103 | 1.6036 | 1.5284 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.8194 | 1.6555 | 1.5477 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.8192 | 1.6568 | 1.5483 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.8183 | · | · | · | · |

**〔视图：32K 窗口 · 绝对值〕**

**32K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据（8K 窗口分数） | 2.2352 | 1.9572 | 1.7927 | 1.6839 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.1769 | 1.8956 | 1.7332 | 1.6248 | 1.5473 | 1.4871 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.1320 | 1.8483 | 1.6899 | 1.5839 | 1.5094 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.7982 | 1.6353 | 1.5284 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.7981 | 1.6367 | 1.5290 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.7973 | · | · | · | · |

**〔视图：8K 窗口 · 差值〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0321 | -0.0408 | -0.0384 | -0.0389 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0773 | -0.0886 | -0.0824 | -0.0803 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1390 | -0.1372 | -0.1362 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1391 | -0.1358 | -0.1356 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1400 | · | · |

**〔视图：32K 窗口 · 差值〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0554 | -0.0628 | -0.0595 | -0.0591 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1003 | -0.1100 | -0.1028 | -0.1000 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1601 | -0.1573 | -0.1555 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1602 | -0.1560 | -0.1549 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1611 | · | · |

**〔指标：val_v2〕**

**〔视图：8K 窗口 · 绝对值〕**

**8K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据 | 1.7570 | 1.5329 | 1.4026 | 1.3166 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 1.7279 | 1.5025 | 1.3745 | 1.2890 | 1.2254 | 1.1762 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 1.6895 | 1.4642 | 1.3390 | 1.2553 | 1.1931 | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.4264 | 1.2990 | 1.2137 | · | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.4261 | 1.2978 | 1.2124 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.4256 | · | · | · | · |

**〔视图：32K 窗口 · 绝对值〕**

**32K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据（8K 窗口分数） | 1.7570 | 1.5329 | 1.4026 | 1.3166 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 1.6705 | 1.4483 | 1.3228 | 1.2390 | 1.1772 | 1.1291 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 1.6329 | 1.4116 | 1.2887 | 1.2068 | 1.1463 | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.3745 | 1.2494 | 1.1660 | · | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.3743 | 1.2483 | 1.1649 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.3737 | · | · | · | · |

**〔视图：8K 窗口 · 差值〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0270 | -0.0316 | -0.0280 | -0.0276 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0654 | -0.0699 | -0.0636 | -0.0612 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1077 | -0.1036 | -0.1028 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1081 | -0.1048 | -0.1042 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1085 | · | · |

**〔视图：32K 窗口 · 差值〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0844 | -0.0858 | -0.0797 | -0.0775 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1220 | -0.1225 | -0.1138 | -0.1097 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1596 | -0.1532 | -0.1506 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1599 | -0.1543 | -0.1517 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1604 | · | · |

**〔指标：uncheatable〕**

**〔视图：8K 窗口 · 绝对值〕**

**8K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据 | 2.1934 | 1.8923 | 1.7075 | 1.5825 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.1609 | 1.8485 | 1.6640 | 1.5383 | 1.4504 | 1.3810 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.1126 | 1.7962 | 1.6157 | 1.4920 | 1.4082 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.7384 | 1.5496 | 1.4270 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.7370 | · | · | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.7370 | 1.5514 | 1.4276 | · | · |

**〔视图：32K 窗口 · 绝对值〕**

**32K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据（8K 窗口分数） | 2.1934 | 1.8923 | 1.7075 | 1.5825 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.1348 | 1.8232 | 1.6387 | 1.5134 | 1.4256 | 1.3566 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.0868 | 1.7713 | 1.5910 | 1.4674 | 1.3840 | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.7135 | 1.5248 | 1.4027 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.7122 | · | · | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.7121 | 1.5267 | 1.4034 | · | · |

**〔视图：8K 窗口 · 差值〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0302 | -0.0466 | -0.0435 | -0.0442 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0785 | -0.0990 | -0.0918 | -0.0905 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1568 | -0.1578 | -0.1555 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1581 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1581 | -0.1560 | -0.1549 |

**〔视图：32K 窗口 · 差值〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0564 | -0.0719 | -0.0687 | -0.0691 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1043 | -0.1238 | -0.1165 | -0.1150 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1816 | -0.1826 | -0.1798 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1830 | · | · |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1831 | -0.1807 | -0.1791 |

**〔指标：codefresh〕**

**〔视图：8K 窗口 · 绝对值〕**

**8K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据 | 1.7151 | 1.3969 | 1.2219 | 1.1107 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 1.6721 | 1.3548 | 1.1803 | 1.0676 | 0.9919 | 0.9342 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 1.6200 | 1.2975 | 1.1298 | 1.0245 | 0.9525 | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.2433 | 1.0725 | 0.9633 | · | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.2423 | 1.0706 | 0.9614 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.2414 | · | · | · | · |

**〔视图：32K 窗口 · 绝对值〕**

**32K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据（8K 窗口分数） | 1.7151 | 1.3969 | 1.2219 | 1.1107 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 1.6721 | 1.3548 | 1.1803 | 1.0676 | 0.9919 | 0.9342 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 1.6200 | 1.2975 | 1.1298 | 1.0245 | 0.9525 | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.2433 | 1.0725 | 0.9633 | · | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.2423 | 1.0706 | 0.9614 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.2414 | · | · | · | · |

**〔视图：8K 窗口 · 差值〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0386 | -0.0429 | -0.0416 | -0.0431 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0907 | -0.1002 | -0.0920 | -0.0861 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1545 | -0.1494 | -0.1473 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1554 | -0.1513 | -0.1493 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1563 | · | · |

**〔视图：32K 窗口 · 差值〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0386 | -0.0429 | -0.0416 | -0.0431 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0907 | -0.1002 | -0.0920 | -0.0861 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1545 | -0.1494 | -0.1473 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1554 | -0.1513 | -0.1493 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1563 | · | · |

**〔指标：private_internal〕**

**〔视图：8K 窗口 · 绝对值〕**

**8K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据 | 2.3515 | 2.1000 | 1.9543 | 1.8600 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.3209 | 2.0647 | 1.9188 | 1.8232 | 1.7554 | 1.7021 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.2833 | 2.0262 | 1.8844 | 1.7891 | 1.7239 | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.9843 | 1.8384 | 1.7431 | · | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.9841 | 1.8386 | 1.7432 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.9825 | · | · | · | · |

**〔视图：32K 窗口 · 绝对值〕**

**32K 窗口：val_loss 绝对值（log-log）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B | q5 · 1.84B |
|---|---|---|---|---|---|---|
| 0 线：MUONH_FIT · CE · 650B 数据（8K 窗口分数） | 2.3515 | 2.1000 | 1.9543 | 1.8600 | · | · |
| CE · PROD1_DPSK · 650B 数据（参照） | 2.3191 | 2.0629 | 1.9170 | 1.8215 | 1.7537 | 1.7005 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 2.2814 | 2.0244 | 1.8827 | 1.7874 | 1.7223 | · |
| A：KD 2.5 · E2X · prepack 数据 | · | 1.9826 | 1.8367 | 1.7414 | · | · |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | 1.9823 | 1.8368 | 1.7415 | · | · |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | 1.9807 | · | · | · | · |

**〔视图：8K 窗口 · 差值〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0262 | -0.0366 | -0.0355 | -0.0368 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0639 | -0.0752 | -0.0699 | -0.0710 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1170 | -0.1159 | -0.1169 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1173 | -0.1158 | -0.1169 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1188 | · | · |

**〔视图：32K 窗口 · 差值〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0280 | -0.0384 | -0.0373 | -0.0385 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0657 | -0.0769 | -0.0716 | -0.0727 |
| A：KD 2.5 · E2X · prepack 数据 | · | -0.1188 | -0.1177 | -0.1186 |
| B：KD 2.5 · E2X + QBX · prepack 数据 | · | -0.1190 | -0.1175 | -0.1186 |
| C：A 的 q1 · 在 megatron-lm 上重跑 | · | -0.1206 | · | · |

#### C：A 的 q1 在 megatron-lm 上重跑（pack plan 迁移的 derisk）

把 A 的 q1（同一个 pack plan、同样的 KD 设定、seed 1）放到生产代码 megatron-lm 上重跑：分支 xxdev，原生 `--pack-plan` dataloader，3B 生产脚本，8 节点，job 56389 → 56500，15,824 步，11-10 03:49 跑完。和 A 的差别只是生产代码自己的选择：LayerWise + Megatron 的 hyperball、梯度归约 bf16（A 是 fp32）、没有 fast step、训练中只测 val v2。
**数据完全一致**：两边都打印了的 1,583 个日志点里，1,552 个 teacher tail mass 每一位相同，其余 31 个只在第 7 位有效数字上不同（相对误差 ≤ 4.5e-7，fp32 求和顺序），所以每一步读的数据行和 teacher 行都和 A 相同。KD coverage 一直是 1，token mismatch 一直是 0。
**训练 loss**：lm loss 全程平均比 A 低约 0.1%；最后 500 步平均 1.70087（A 1.70254）。训练中的 val v2 lm loss 第 15000 步 1.3700。
**doc-isolated 评测**（和上图同样的 115 个 split，job 57306–57308）：下表 7 个指标的 C − A 在 −0.0019 到 +0.0001 之间；按 9 个 suite 看，最大 +0.0005（arxiv），平均 −0.0009（8K）/ −0.0008（32K），C 低的 6 个、高的 3 个。迁移后的 q1 和 ladder 原 run 一致，C 略低。

| 指标 | 8K 窗口 / C | 8K 窗口 / A | 8K 窗口 / C − A | 32K 窗口 / C | 32K 窗口 / A | 32K 窗口 / C − A |
|---|---|---|---|---|---|---|
| overall_tsqw | 1.7545 | 1.7552 | -0.0008 | 1.7245 | 1.7252 | -0.0007 |
| overall_tw | 1.7377 | 1.7382 | -0.0005 | 1.7087 | 1.7092 | -0.0005 |
| overall_macro | 1.8183 | 1.8192 | -0.0009 | 1.7973 | 1.7981 | -0.0008 |
| val_v2 | 1.4256 | 1.4264 | -0.0008 | 1.3737 | 1.3745 | -0.0007 |
| uncheatable | 1.7370 | 1.7370 | +0.0000 | 1.7122 | 1.7121 | +0.0001 |
| codefresh | 1.2414 | 1.2433 | -0.0019 | 1.2414 | 1.2433 | -0.0019 |
| private_internal | 1.9825 | 1.9843 | -0.0019 | 1.9807 | 1.9826 | -0.0018 |

#### Router health：A vs B（训练日志）

来自训练日志的 router health（每 100 步一行，所有层汇总）。两条线 = KD 的 A / B，颜色和上面评测图一致；鼠标移到图上看名字和数值。dead expert 的百分比按（层数 × 512）算。MaxVio 0 = 完全均衡。

**router health 各指标的说明**

数据来自训练时挂的监测脚本 `router_health.py`，每 100 步记一次，覆盖所有 MoE 层。图上方的按钮就是下表的 9 个指标。

| 指标 | 怎么算 | 怎么看 |
|---|---|---|
| MaxVio（层平均） | 每一层：在一整个训练 step（所有 micro-batch、所有 GPU）里数 512 个 expert 各收到多少 token，MaxVio = 最多的那个 ÷ 平均值 − 1（DeepSeek-V3 的定义）；再对所有 MoE 层取平均。 | 越小越均衡，0 = 完全均衡；1 表示最忙的 expert 收到平均值的 2 倍。 |
| MaxVio（最差层） | 同上，取最不均衡的那一层。 | 越小越好；看有没有个别层特别不均衡。 |
| dead expert (%) | 一个 step 里收到的 token 不到平均值 10% 的 expert 个数，占（层数 × 512）的百分比。 | 应为 0；大于 0 说明有 expert 几乎没被用到。 |
| \|bias\| 最大 | A（E2X router）每个 expert 有一个 bias，只影响选哪些 expert；取所有层里绝对值最大的那个。 | 预设健康上限 1（红色虚线）。同一层的 bias 一起抬高不改变路由，起作用的是层内 bias 之间的差。B 没有这条线：QBX 不用 expert bias，它的门槛 β 监测脚本没有记录。 |
| logit 饱和 (%) | router logit z（= 输入 × router 权重，fp32，不含 bias / β）中 \|z\| > 4 的比例，各层平均；只看 rank 0 的第一个 micro-batch。 | 同时包括 z < −4（明确不选某个 expert，正常，训练后期占大多数）和 z > +4（见下一行），所以单看这个数分不出好坏。 |
| z > +4 (%) | 同上，只数 z > +4 的比例。 | sigmoid 分数被钉在 1 附近，被选中的 expert 之间失去区分度（坏）；预设上限 5%（红色虚线）。 |
| top-8 pinned (%) | 每个 token 最大的 8 个 logit 里 z > +4 的比例（固定看前 8 个，虽然 E2X 每个 token 选 16 个 expert）。 | 越低越好；预设上限 5%（红色虚线）。 |
| 最大 \|logit\| | 所有层里最大的 \|z\|（rank 0 的第一个 micro-batch）。 | 看 logit 有没有一直变大、失控；持续上升是坏信号。 |
| gate 更新幅度 | router 权重这一步的变化量 ÷ 权重本身的大小（Frobenius 范数之比），各层平均。 | 只作参考，不作判据；突然变大或接近 0 时再细看。 |

**〔指标：MaxVio（层平均）〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~2,191 | 1.84 | 0.521 |
| q1 · step ~3,375 | 2.16 | 0.56 |
| q1 · step ~4,558 | 1.34 | 0.606 |
| q1 · step ~5,741 | 1.56 | 0.56 |
| q1 · step ~6,925 | 1.31 | 0.474 |
| q1 · step ~8,108 | 1.5 | 0.787 |
| q1 · step ~9,883 | 1.22 | 0.543 |
| q1 · step ~11,066 | 1.03 | 0.422 |
| q1 · step ~12,250 | 0.92 | 0.847 |
| q1 · step ~13,433 | 0.598 | 0.494 |
| q1 · step ~14,616 | 0.498 | 0.465 |
| q1 · step ~15,800 | 0.447 | 0.479 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 1.01 | 1.01 |
| q1 · step ~125 | 4.57 | 1.06 |
| q1 · step ~312 | 2.13 | 0.642 |
| q1 · step ~437 | 1.98 | 0.552 |
| q1 · step ~562 | 1.65 | 0.65 |
| q1 · step ~750 | 1.9 | 0.552 |
| q1 · step ~812 | 1.83 | 0.725 |
| q1 · step ~1,062 | 2.08 | 0.529 |
| q1 · step ~1,125 | 1.74 | 0.627 |
| q1 · step ~1,250 | 2.62 | 0.588 |
| q1 · step ~1,437 | 1.93 | 0.68 |
| q1 · step ~1,500 | 1.78 | 0.58 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~658 | 1.81 | 0.607 |
| q1 · step ~1,975 | 1.78 | 0.547 |
| q1 · step ~3,291 | 1.78 | 0.573 |
| q1 · step ~4,608 | 1.54 | 0.48 |
| q1 · step ~5,925 | 1.42 | 0.638 |
| q1 · step ~7,241 | 1.62 | 0.824 |
| q1 · step ~9,216 | 1.38 | 0.438 |
| q1 · step ~10,533 | 1.31 | 0.56 |
| q1 · step ~11,850 | 0.787 | 0.474 |
| q1 · step ~13,166 | 0.626 | 0.435 |
| q1 · step ~14,483 | 0.539 | 0.475 |
| q1 · step ~15,800 | 0.447 | 0.479 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~5,070 | 2.07 | 0.612 |
| q2 · step ~7,812 | 1.98 | 0.517 |
| q2 · step ~10,554 | 2.02 | 0.633 |
| q2 · step ~13,295 | 1.93 | 0.434 |
| q2 · step ~16,037 | 1.56 | 0.394 |
| q2 · step ~18,779 | 1.4 | 0.442 |
| q2 · step ~22,891 | 1.37 | 0.564 |
| q2 · step ~25,633 | 0.932 | 0.531 |
| q2 · step ~28,375 | 0.773 | 0.649 |
| q2 · step ~31,116 | 0.539 | 0.384 |
| q2 · step ~33,858 | 0.529 | 0.486 |
| q2 · step ~36,600 | 0.758 | 0.885 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~150 | 5.23 | 0.894 |
| q2 · step ~450 | 2.06 | 0.551 |
| q2 · step ~750 | 2.48 | 0.556 |
| q2 · step ~1,050 | 1.7 | 0.454 |
| q2 · step ~1,350 | 2.05 | 0.572 |
| q2 · step ~1,650 | 2.01 | 0.424 |
| q2 · step ~2,100 | 2.08 | 0.566 |
| q2 · step ~2,400 | 2.19 | 0.585 |
| q2 · step ~2,700 | 1.76 | 0.555 |
| q2 · step ~3,000 | 2.06 | 0.593 |
| q2 · step ~3,300 | 2.19 | 0.552 |
| q2 · step ~3,600 | 2.44 | 0.599 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~1,525 | 1.98 | 0.54 |
| q2 · step ~4,575 | 2.18 | 0.477 |
| q2 · step ~7,625 | 2.4 | 0.583 |
| q2 · step ~10,675 | 2 | 0.742 |
| q2 · step ~13,725 | 1.86 | 0.642 |
| q2 · step ~16,775 | 1.59 | 0.533 |
| q2 · step ~21,350 | 1.66 | 0.496 |
| q2 · step ~24,400 | 0.953 | 0.462 |
| q2 · step ~27,450 | 0.741 | 0.451 |
| q2 · step ~30,500 | 0.527 | 0.361 |
| q2 · step ~33,550 | 0.531 | 0.613 |
| q2 · step ~36,600 | 0.758 | 0.885 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~9,737 | 1.96 | 0.499 |
| q3 · step ~15,012 | 1.89 | 0.771 |
| q3 · step ~20,287 | 1.94 | 0.49 |
| q3 · step ~25,562 | 1.86 | 0.592 |
| q3 · step ~30,837 | 1.76 | 0.549 |
| q3 · step ~36,112 | 1.57 | 0.754 |
| q3 · step ~44,025 | 1.34 | 0.475 |
| q3 · step ~49,300 | 0.951 | 0.388 |
| q3 · step ~54,575 | 1.02 | 0.679 |
| q3 · step ~59,850 | 0.659 | 0.569 |
| q3 · step ~65,125 | 0.555 | 0.569 |
| q3 · step ~70,400 | 0.694 | 0.477 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~291 | 1.82 | 0.713 |
| q3 · step ~875 | 1.43 | 0.518 |
| q3 · step ~1,458 | 2.2 | 0.47 |
| q3 · step ~2,041 | 1.83 | 0.533 |
| q3 · step ~2,625 | 1.96 | 0.51 |
| q3 · step ~3,208 | 1.98 | 0.506 |
| q3 · step ~4,083 | 2.11 | 0.45 |
| q3 · step ~4,666 | 2.15 | 0.467 |
| q3 · step ~5,250 | 1.81 | 0.541 |
| q3 · step ~5,833 | 2 | 0.511 |
| q3 · step ~6,416 | 1.96 | 0.692 |
| q3 · step ~7,000 | 1.91 | 0.423 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~2,933 | 1.87 | 0.623 |
| q3 · step ~8,800 | 2.06 | 0.608 |
| q3 · step ~14,666 | 1.86 | 0.543 |
| q3 · step ~20,533 | 1.96 | 0.664 |
| q3 · step ~26,400 | 1.61 | 0.637 |
| q3 · step ~32,266 | 1.54 | 0.386 |
| q3 · step ~41,066 | 1.31 | 0.418 |
| q3 · step ~46,933 | 1.13 | 0.775 |
| q3 · step ~52,800 | 0.753 | 0.476 |
| q3 · step ~58,666 | 0.539 | 0.429 |
| q3 · step ~64,533 | 0.518 | 0.557 |
| q3 · step ~70,400 | 0.694 | 0.477 |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：MaxVio（最差层）〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~2,191 | 5.16 | 0.651 |
| q1 · step ~3,375 | 10.2 | 0.9 |
| q1 · step ~4,558 | 2.95 | 0.941 |
| q1 · step ~5,741 | 4.83 | 0.728 |
| q1 · step ~6,925 | 2.84 | 0.605 |
| q1 · step ~8,108 | 5.57 | 1.34 |
| q1 · step ~9,883 | 5.05 | 0.758 |
| q1 · step ~11,066 | 3.41 | 0.664 |
| q1 · step ~12,250 | 1.68 | 1.27 |
| q1 · step ~13,433 | 0.802 | 0.627 |
| q1 · step ~14,616 | 0.671 | 0.798 |
| q1 · step ~15,800 | 0.531 | 0.662 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 5 | 5 |
| q1 · step ~125 | 9.24 | 1.73 |
| q1 · step ~312 | 3.39 | 1.02 |
| q1 · step ~437 | 5.1 | 0.771 |
| q1 · step ~562 | 3.1 | 1 |
| q1 · step ~750 | 5.17 | 0.767 |
| q1 · step ~812 | 5.95 | 0.949 |
| q1 · step ~1,062 | 6.28 | 0.886 |
| q1 · step ~1,125 | 3.88 | 0.837 |
| q1 · step ~1,250 | 10.9 | 0.879 |
| q1 · step ~1,437 | 4.66 | 0.913 |
| q1 · step ~1,500 | 4.16 | 0.715 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~658 | 4.44 | 0.758 |
| q1 · step ~1,975 | 4.91 | 0.631 |
| q1 · step ~3,291 | 4.29 | 0.709 |
| q1 · step ~4,608 | 3.91 | 0.669 |
| q1 · step ~5,925 | 3.23 | 0.896 |
| q1 · step ~7,241 | 6.26 | 1.53 |
| q1 · step ~9,216 | 4.51 | 0.645 |
| q1 · step ~10,533 | 3.58 | 0.797 |
| q1 · step ~11,850 | 1.9 | 0.665 |
| q1 · step ~13,166 | 1.42 | 0.606 |
| q1 · step ~14,483 | 0.932 | 0.629 |
| q1 · step ~15,800 | 0.531 | 0.662 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~5,070 | 6.18 | 1.08 |
| q2 · step ~7,812 | 5.87 | 0.788 |
| q2 · step ~10,554 | 5.47 | 0.88 |
| q2 · step ~13,295 | 6.71 | 0.69 |
| q2 · step ~16,037 | 3.6 | 0.533 |
| q2 · step ~18,779 | 3.54 | 0.675 |
| q2 · step ~22,891 | 4.33 | 0.781 |
| q2 · step ~25,633 | 2.23 | 0.843 |
| q2 · step ~28,375 | 1.81 | 0.971 |
| q2 · step ~31,116 | 1.1 | 0.526 |
| q2 · step ~33,858 | 0.984 | 0.682 |
| q2 · step ~36,600 | 1.15 | 1.35 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~150 | 15.1 | 1.51 |
| q2 · step ~450 | 5.01 | 0.735 |
| q2 · step ~750 | 14.5 | 0.785 |
| q2 · step ~1,050 | 5.88 | 0.627 |
| q2 · step ~1,350 | 6.95 | 0.826 |
| q2 · step ~1,650 | 6.52 | 0.65 |
| q2 · step ~2,100 | 7.26 | 0.726 |
| q2 · step ~2,400 | 6.62 | 0.833 |
| q2 · step ~2,700 | 4.72 | 0.74 |
| q2 · step ~3,000 | 7.43 | 0.803 |
| q2 · step ~3,300 | 6.81 | 0.91 |
| q2 · step ~3,600 | 8.69 | 0.939 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~1,525 | 5.97 | 1.24 |
| q2 · step ~4,575 | 7.11 | 0.679 |
| q2 · step ~7,625 | 5.74 | 0.967 |
| q2 · step ~10,675 | 5.86 | 1.03 |
| q2 · step ~13,725 | 4.7 | 0.874 |
| q2 · step ~16,775 | 4.51 | 0.866 |
| q2 · step ~21,350 | 5.14 | 0.76 |
| q2 · step ~24,400 | 2.24 | 0.634 |
| q2 · step ~27,450 | 1.51 | 0.692 |
| q2 · step ~30,500 | 1.03 | 0.486 |
| q2 · step ~33,550 | 1.12 | 0.791 |
| q2 · step ~36,600 | 1.15 | 1.35 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~9,737 | 3.82 | 0.773 |
| q3 · step ~15,012 | 4.03 | 1.14 |
| q3 · step ~20,287 | 3.32 | 0.756 |
| q3 · step ~25,562 | 4.69 | 0.841 |
| q3 · step ~30,837 | 3.62 | 1.08 |
| q3 · step ~36,112 | 4.2 | 1.14 |
| q3 · step ~44,025 | 3.02 | 0.799 |
| q3 · step ~49,300 | 2.55 | 0.744 |
| q3 · step ~54,575 | 2.69 | 0.992 |
| q3 · step ~59,850 | 1.05 | 0.822 |
| q3 · step ~65,125 | 1.16 | 0.931 |
| q3 · step ~70,400 | 3.7 | 0.792 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~291 | 3.77 | 1.43 |
| q3 · step ~875 | 3.98 | 0.734 |
| q3 · step ~1,458 | 12.4 | 0.832 |
| q3 · step ~2,041 | 5.02 | 0.678 |
| q3 · step ~2,625 | 8.67 | 0.809 |
| q3 · step ~3,208 | 5.72 | 0.642 |
| q3 · step ~4,083 | 5.64 | 0.642 |
| q3 · step ~4,666 | 9.05 | 0.765 |
| q3 · step ~5,250 | 4.1 | 1.19 |
| q3 · step ~5,833 | 4.01 | 0.748 |
| q3 · step ~6,416 | 4.79 | 0.949 |
| q3 · step ~7,000 | 5.11 | 0.663 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~2,933 | 4.96 | 1.18 |
| q3 · step ~8,800 | 5.82 | 0.981 |
| q3 · step ~14,666 | 3.75 | 0.821 |
| q3 · step ~20,533 | 4.23 | 1.06 |
| q3 · step ~26,400 | 3.07 | 1.01 |
| q3 · step ~32,266 | 4.59 | 0.615 |
| q3 · step ~41,066 | 3.46 | 0.544 |
| q3 · step ~46,933 | 1.95 | 1.27 |
| q3 · step ~52,800 | 1.6 | 0.87 |
| q3 · step ~58,666 | 1.31 | 0.692 |
| q3 · step ~64,533 | 1.34 | 0.774 |
| q3 · step ~70,400 | 3.7 | 0.792 |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：dead expert (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~2,191 | 0.138% | 0% |
| q1 · step ~3,375 | 0.161% | 0% |
| q1 · step ~4,558 | 0.0919% | 0% |
| q1 · step ~5,741 | 0.0345% | 0% |
| q1 · step ~6,925 | 0.023% | 0% |
| q1 · step ~8,108 | 0.0345% | 0% |
| q1 · step ~9,883 | 0.023% | 0% |
| q1 · step ~11,066 | 0% | 0% |
| q1 · step ~12,250 | 0% | 0% |
| q1 · step ~13,433 | 0% | 0% |
| q1 · step ~14,616 | 0% | 0% |
| q1 · step ~15,800 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 0.023% | 0.023% |
| q1 · step ~125 | 1.76% | 0% |
| q1 · step ~312 | 0.54% | 0% |
| q1 · step ~437 | 0.528% | 0% |
| q1 · step ~562 | 0.276% | 0% |
| q1 · step ~750 | 0.172% | 0% |
| q1 · step ~812 | 0.161% | 0% |
| q1 · step ~1,062 | 0.115% | 0% |
| q1 · step ~1,125 | 0.207% | 0% |
| q1 · step ~1,250 | 0.207% | 0% |
| q1 · step ~1,437 | 0.0919% | 0% |
| q1 · step ~1,500 | 0.126% | 0% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~658 | 0.23% | 0% |
| q1 · step ~1,975 | 0.126% | 0% |
| q1 · step ~3,291 | 0.161% | 0% |
| q1 · step ~4,608 | 0.0804% | 0% |
| q1 · step ~5,925 | 0.126% | 0% |
| q1 · step ~7,241 | 0.0345% | 0% |
| q1 · step ~9,216 | 0.0115% | 0% |
| q1 · step ~10,533 | 0.0115% | 0% |
| q1 · step ~11,850 | 0% | 0% |
| q1 · step ~13,166 | 0% | 0% |
| q1 · step ~14,483 | 0% | 0% |
| q1 · step ~15,800 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~5,070 | 0.0934% | 0% |
| q2 · step ~7,812 | 0.11% | 0% |
| q2 · step ~10,554 | 0.0764% | 0% |
| q2 · step ~13,295 | 0.0764% | 0% |
| q2 · step ~16,037 | 0.0934% | 0% |
| q2 · step ~18,779 | 0% | 0% |
| q2 · step ~22,891 | 0.00849% | 0% |
| q2 · step ~25,633 | 0% | 0% |
| q2 · step ~28,375 | 0% | 0% |
| q2 · step ~31,116 | 0% | 0% |
| q2 · step ~33,858 | 0% | 0% |
| q2 · step ~36,600 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~150 | 1.26% | 0% |
| q2 · step ~450 | 0.628% | 0% |
| q2 · step ~750 | 0.289% | 0% |
| q2 · step ~1,050 | 0.17% | 0% |
| q2 · step ~1,350 | 0.187% | 0% |
| q2 · step ~1,650 | 0.178% | 0% |
| q2 · step ~2,100 | 0.0934% | 0% |
| q2 · step ~2,400 | 0.212% | 0% |
| q2 · step ~2,700 | 0.119% | 0% |
| q2 · step ~3,000 | 0.0934% | 0% |
| q2 · step ~3,300 | 0.0764% | 0% |
| q2 · step ~3,600 | 0.178% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~1,525 | 0.136% | 0% |
| q2 · step ~4,575 | 0.144% | 0% |
| q2 · step ~7,625 | 0.0594% | 0% |
| q2 · step ~10,675 | 0.0594% | 0% |
| q2 · step ~13,725 | 0.0425% | 0% |
| q2 · step ~16,775 | 0.0425% | 0% |
| q2 · step ~21,350 | 0% | 0% |
| q2 · step ~24,400 | 0% | 0% |
| q2 · step ~27,450 | 0% | 0% |
| q2 · step ~30,500 | 0% | 0% |
| q2 · step ~33,550 | 0% | 0% |
| q2 · step ~36,600 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~9,737 | 0.0539% | 0% |
| q3 · step ~15,012 | 0.0673% | 0% |
| q3 · step ~20,287 | 0.00673% | 0% |
| q3 · step ~25,562 | 0.0404% | 0% |
| q3 · step ~30,837 | 0.0202% | 0% |
| q3 · step ~36,112 | 0% | 0% |
| q3 · step ~44,025 | 0% | 0% |
| q3 · step ~49,300 | 0% | 0% |
| q3 · step ~54,575 | 0% | 0% |
| q3 · step ~59,850 | 0% | 0.00673% |
| q3 · step ~65,125 | 0% | 0% |
| q3 · step ~70,400 | 0.00673% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~291 | 0.141% | 0% |
| q3 · step ~875 | 0.0539% | 0% |
| q3 · step ~1,458 | 0.108% | 0% |
| q3 · step ~2,041 | 0.0943% | 0% |
| q3 · step ~2,625 | 0.0876% | 0% |
| q3 · step ~3,208 | 0.0539% | 0% |
| q3 · step ~4,083 | 0.0539% | 0% |
| q3 · step ~4,666 | 0.0741% | 0% |
| q3 · step ~5,250 | 0.0741% | 0% |
| q3 · step ~5,833 | 0.0606% | 0% |
| q3 · step ~6,416 | 0.0808% | 0% |
| q3 · step ~7,000 | 0.0741% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~2,933 | 0.0606% | 0% |
| q3 · step ~8,800 | 0.108% | 0% |
| q3 · step ~14,666 | 0.0943% | 0% |
| q3 · step ~20,533 | 0.0202% | 0% |
| q3 · step ~26,400 | 0.0337% | 0% |
| q3 · step ~32,266 | 0.0135% | 0% |
| q3 · step ~41,066 | 0% | 0% |
| q3 · step ~46,933 | 0.00673% | 0% |
| q3 · step ~52,800 | 0% | 0% |
| q3 · step ~58,666 | 0% | 0% |
| q3 · step ~64,533 | 0% | 0% |
| q3 · step ~70,400 | 0.00673% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：|bias| 最大〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q1 · step ~2,191 | 0.41 |
| q1 · step ~3,375 | 0.594 |
| q1 · step ~4,558 | 0.778 |
| q1 · step ~5,741 | 0.954 |
| q1 · step ~6,925 | 1.11 |
| q1 · step ~8,108 | 1.25 |
| q1 · step ~9,883 | 1.42 |
| q1 · step ~11,066 | 1.51 |
| q1 · step ~12,250 | 1.57 |
| q1 · step ~13,433 | 1.61 |
| q1 · step ~14,616 | 1.66 |
| q1 · step ~15,800 | 1.71 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q1 · step ~62 | 0.001 |
| q1 · step ~125 | 0.1 |
| q1 · step ~312 | 0.236 |
| q1 · step ~437 | 0.184 |
| q1 · step ~562 | 0.174 |
| q1 · step ~750 | 0.19 |
| q1 · step ~812 | 0.202 |
| q1 · step ~1,062 | 0.226 |
| q1 · step ~1,125 | 0.245 |
| q1 · step ~1,250 | 0.262 |
| q1 · step ~1,437 | 0.296 |
| q1 · step ~1,500 | 0.312 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q1 · step ~658 | 0.18 |
| q1 · step ~1,975 | 0.376 |
| q1 · step ~3,291 | 0.582 |
| q1 · step ~4,608 | 0.796 |
| q1 · step ~5,925 | 0.98 |
| q1 · step ~7,241 | 1.15 |
| q1 · step ~9,216 | 1.37 |
| q1 · step ~10,533 | 1.48 |
| q1 · step ~11,850 | 1.55 |
| q1 · step ~13,166 | 1.6 |
| q1 · step ~14,483 | 1.65 |
| q1 · step ~15,800 | 1.71 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q2 · step ~5,070 | 1.05 |
| q2 · step ~7,812 | 1.58 |
| q2 · step ~10,554 | 2.05 |
| q2 · step ~13,295 | 2.49 |
| q2 · step ~16,037 | 2.9 |
| q2 · step ~18,779 | 3.28 |
| q2 · step ~22,891 | 3.78 |
| q2 · step ~25,633 | 4.05 |
| q2 · step ~28,375 | 4.25 |
| q2 · step ~31,116 | 4.41 |
| q2 · step ~33,858 | 4.56 |
| q2 · step ~36,600 | 4.74 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q2 · step ~150 | 0.1 |
| q2 · step ~450 | 0.2 |
| q2 · step ~750 | 0.228 |
| q2 · step ~1,050 | 0.274 |
| q2 · step ~1,350 | 0.346 |
| q2 · step ~1,650 | 0.394 |
| q2 · step ~2,100 | 0.474 |
| q2 · step ~2,400 | 0.538 |
| q2 · step ~2,700 | 0.596 |
| q2 · step ~3,000 | 0.656 |
| q2 · step ~3,300 | 0.708 |
| q2 · step ~3,600 | 0.788 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q2 · step ~1,525 | 0.372 |
| q2 · step ~4,575 | 0.962 |
| q2 · step ~7,625 | 1.54 |
| q2 · step ~10,675 | 2.07 |
| q2 · step ~13,725 | 2.57 |
| q2 · step ~16,775 | 3.01 |
| q2 · step ~21,350 | 3.62 |
| q2 · step ~24,400 | 3.93 |
| q2 · step ~27,450 | 4.2 |
| q2 · step ~30,500 | 4.37 |
| q2 · step ~33,550 | 4.54 |
| q2 · step ~36,600 | 4.74 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q3 · step ~9,737 | 1.78 |
| q3 · step ~15,012 | 2.62 |
| q3 · step ~20,287 | 3.4 |
| q3 · step ~25,562 | 4.15 |
| q3 · step ~30,837 | 4.84 |
| q3 · step ~36,112 | 5.47 |
| q3 · step ~44,025 | 6.28 |
| q3 · step ~49,300 | 6.7 |
| q3 · step ~54,575 | 7.01 |
| q3 · step ~59,850 | 7.19 |
| q3 · step ~65,125 | 7.33 |
| q3 · step ~70,400 | 7.54 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q3 · step ~291 | 0.2 |
| q3 · step ~875 | 0.25 |
| q3 · step ~1,458 | 0.344 |
| q3 · step ~2,041 | 0.446 |
| q3 · step ~2,625 | 0.554 |
| q3 · step ~3,208 | 0.652 |
| q3 · step ~4,083 | 0.794 |
| q3 · step ~4,666 | 0.9 |
| q3 · step ~5,250 | 1.01 |
| q3 · step ~5,833 | 1.11 |
| q3 · step ~6,416 | 1.22 |
| q3 · step ~7,000 | 1.32 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD |
|---|---|
| q3 · step ~2,933 | 0.6 |
| q3 · step ~8,800 | 1.62 |
| q3 · step ~14,666 | 2.56 |
| q3 · step ~20,533 | 3.45 |
| q3 · step ~26,400 | 4.26 |
| q3 · step ~32,266 | 5.02 |
| q3 · step ~41,066 | 6 |
| q3 · step ~46,933 | 6.52 |
| q3 · step ~52,800 | 6.91 |
| q3 · step ~58,666 | 7.16 |
| q3 · step ~64,533 | 7.32 |
| q3 · step ~70,400 | 7.54 |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：logit 饱和 (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~2,191 | 49.3% | 46.9% |
| q1 · step ~3,375 | 56.7% | 57.2% |
| q1 · step ~4,558 | 62.4% | 61.7% |
| q1 · step ~5,741 | 65% | 66.8% |
| q1 · step ~6,925 | 66.9% | 67.4% |
| q1 · step ~8,108 | 60.3% | 63% |
| q1 · step ~9,883 | 62.3% | 65.9% |
| q1 · step ~11,066 | 67.2% | 73.5% |
| q1 · step ~12,250 | 63% | 69.6% |
| q1 · step ~13,433 | 63% | 70.8% |
| q1 · step ~14,616 | 62.1% | 71.8% |
| q1 · step ~15,800 | 64.6% | 72.3% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 0% | 0% |
| q1 · step ~125 | 0.03% | 0.33% |
| q1 · step ~312 | 3.13% | 6.52% |
| q1 · step ~437 | 14.3% | 15.4% |
| q1 · step ~562 | 17% | 15.4% |
| q1 · step ~750 | 27.6% | 27.9% |
| q1 · step ~812 | 33.7% | 30.9% |
| q1 · step ~1,062 | 39.3% | 37.2% |
| q1 · step ~1,125 | 44.4% | 41.6% |
| q1 · step ~1,250 | 43.3% | 42.1% |
| q1 · step ~1,437 | 32.9% | 35.4% |
| q1 · step ~1,500 | 44.6% | 44.1% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q1 · step ~658 | 27.5% | 26.1% |
| q1 · step ~1,975 | 46.7% | 47.3% |
| q1 · step ~3,291 | 55.1% | 53.9% |
| q1 · step ~4,608 | 65.5% | 64.2% |
| q1 · step ~5,925 | 67.3% | 66.8% |
| q1 · step ~7,241 | 63.7% | 60% |
| q1 · step ~9,216 | 67% | 63.4% |
| q1 · step ~10,533 | 68% | 62.8% |
| q1 · step ~11,850 | 70.5% | 65.3% |
| q1 · step ~13,166 | 71% | 58% |
| q1 · step ~14,483 | 71.1% | 63.2% |
| q1 · step ~15,800 | 72.3% | 64.6% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q2 · step ~5,070 | 66.6% | 63% |
| q2 · step ~7,812 | 68.9% | 62.1% |
| q2 · step ~10,554 | 68.4% | 62.3% |
| q2 · step ~13,295 | 69.8% | 59.7% |
| q2 · step ~16,037 | 70.5% | 62.5% |
| q2 · step ~18,779 | 69.2% | 60.3% |
| q2 · step ~22,891 | 71% | 57.1% |
| q2 · step ~25,633 | 69.6% | 57.2% |
| q2 · step ~28,375 | 67% | 53.5% |
| q2 · step ~31,116 | 71.3% | 59.5% |
| q2 · step ~33,858 | 72% | 59.1% |
| q2 · step ~36,600 | 71.6% | 57.1% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q2 · step ~150 | 0.84% | 0.07% |
| q2 · step ~450 | 21.9% | 19.8% |
| q2 · step ~750 | 32.1% | 31.9% |
| q2 · step ~1,050 | 43.5% | 41.7% |
| q2 · step ~1,350 | 47.2% | 47.3% |
| q2 · step ~1,650 | 52.2% | 49% |
| q2 · step ~2,100 | 53.9% | 54% |
| q2 · step ~2,400 | 59.2% | 56.9% |
| q2 · step ~2,700 | 59.8% | 59.1% |
| q2 · step ~3,000 | 61.8% | 60.7% |
| q2 · step ~3,300 | 57.1% | 55.2% |
| q2 · step ~3,600 | 66.8% | 64.2% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q2 · step ~1,525 | 46% | 44.3% |
| q2 · step ~4,575 | 64.1% | 59.4% |
| q2 · step ~7,625 | 67.4% | 57.4% |
| q2 · step ~10,675 | 69.7% | 63.1% |
| q2 · step ~13,725 | 68.9% | 61.5% |
| q2 · step ~16,775 | 69.9% | 61.6% |
| q2 · step ~21,350 | 69.8% | 59.5% |
| q2 · step ~24,400 | 70.9% | 61.3% |
| q2 · step ~27,450 | 70.1% | 59% |
| q2 · step ~30,500 | 71.3% | 57.7% |
| q2 · step ~33,550 | 63.4% | 36.9% |
| q2 · step ~36,600 | 71.6% | 57.1% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q3 · step ~9,737 | 71.9% | 64.9% |
| q3 · step ~15,012 | 71.1% | 63.3% |
| q3 · step ~20,287 | 71.4% | 62.6% |
| q3 · step ~25,562 | 71.7% | 60.4% |
| q3 · step ~30,837 | 70% | 59.9% |
| q3 · step ~36,112 | 71% | 59.3% |
| q3 · step ~44,025 | 69.4% | 55.8% |
| q3 · step ~49,300 | 69.2% | 55.6% |
| q3 · step ~54,575 | 71.7% | 57.8% |
| q3 · step ~59,850 | 71.3% | 54.2% |
| q3 · step ~65,125 | 70.7% | 52.7% |
| q3 · step ~70,400 | 71.4% | 53.9% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q3 · step ~291 | 3.4% | 1.31% |
| q3 · step ~875 | 42.8% | 41.9% |
| q3 · step ~1,458 | 42.7% | 39.2% |
| q3 · step ~2,041 | 54.6% | 54% |
| q3 · step ~2,625 | 61.6% | 58.9% |
| q3 · step ~3,208 | 57.8% | 55.1% |
| q3 · step ~4,083 | 63.6% | 57.1% |
| q3 · step ~4,666 | 68.1% | 62.7% |
| q3 · step ~5,250 | 68.3% | 63.2% |
| q3 · step ~5,833 | 68.5% | 62.5% |
| q3 · step ~6,416 | 70.2% | 64% |
| q3 · step ~7,000 | 67.4% | 61% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q3 · step ~2,933 | 62.8% | 59.5% |
| q3 · step ~8,800 | 71.9% | 64.8% |
| q3 · step ~14,666 | 70.2% | 59.2% |
| q3 · step ~20,533 | 69.5% | 60.4% |
| q3 · step ~26,400 | 69.8% | 52.3% |
| q3 · step ~32,266 | 71% | 60.5% |
| q3 · step ~41,066 | 68.7% | 53.5% |
| q3 · step ~46,933 | 71.2% | 58.5% |
| q3 · step ~52,800 | 68.5% | 46.6% |
| q3 · step ~58,666 | 70.7% | 55.2% |
| q3 · step ~64,533 | 72.1% | 53.3% |
| q3 · step ~70,400 | 71.4% | 53.9% |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：z > +4 (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~2,191 | 0% | 0% |
| q1 · step ~3,375 | 0% | 0% |
| q1 · step ~4,558 | 0% | 0% |
| q1 · step ~5,741 | 0% | 0% |
| q1 · step ~6,925 | 0% | 0% |
| q1 · step ~8,108 | 0% | 0% |
| q1 · step ~9,883 | 0% | 0% |
| q1 · step ~11,066 | 0% | 0% |
| q1 · step ~12,250 | 0% | 0% |
| q1 · step ~13,433 | 0% | 0% |
| q1 · step ~14,616 | 0% | 0% |
| q1 · step ~15,800 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 0% | 0% |
| q1 · step ~125 | 0.03% | 0.19% |
| q1 · step ~312 | 0% | 0% |
| q1 · step ~437 | 0% | 0% |
| q1 · step ~562 | 0% | 0% |
| q1 · step ~750 | 0% | 0% |
| q1 · step ~812 | 0% | 0% |
| q1 · step ~1,062 | 0% | 0% |
| q1 · step ~1,125 | 0% | 0% |
| q1 · step ~1,250 | 0% | 0% |
| q1 · step ~1,437 | 0% | 0% |
| q1 · step ~1,500 | 0% | 0% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~658 | 0% | 0% |
| q1 · step ~1,975 | 0% | 0% |
| q1 · step ~3,291 | 0% | 0% |
| q1 · step ~4,608 | 0% | 0% |
| q1 · step ~5,925 | 0% | 0% |
| q1 · step ~7,241 | 0% | 0% |
| q1 · step ~9,216 | 0% | 0% |
| q1 · step ~10,533 | 0% | 0% |
| q1 · step ~11,850 | 0% | 0% |
| q1 · step ~13,166 | 0% | 0% |
| q1 · step ~14,483 | 0% | 0% |
| q1 · step ~15,800 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~5,070 | 0% | 0% |
| q2 · step ~7,812 | 0% | 0% |
| q2 · step ~10,554 | 0% | 0% |
| q2 · step ~13,295 | 0% | 0% |
| q2 · step ~16,037 | 0% | 0% |
| q2 · step ~18,779 | 0% | 0% |
| q2 · step ~22,891 | 0.01% | 0.01% |
| q2 · step ~25,633 | 0% | 0.01% |
| q2 · step ~28,375 | 0% | 0.01% |
| q2 · step ~31,116 | 0% | 0% |
| q2 · step ~33,858 | 0% | 0% |
| q2 · step ~36,600 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q2 · step ~150 | 0.32% | 0.06% |
| q2 · step ~450 | 0% | 0% |
| q2 · step ~750 | 0% | 0% |
| q2 · step ~1,050 | 0% | 0% |
| q2 · step ~1,350 | 0% | 0% |
| q2 · step ~1,650 | 0% | 0% |
| q2 · step ~2,100 | 0% | 0% |
| q2 · step ~2,400 | 0% | 0% |
| q2 · step ~2,700 | 0% | 0% |
| q2 · step ~3,000 | 0% | 0% |
| q2 · step ~3,300 | 0% | 0% |
| q2 · step ~3,600 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~1,525 | 0% | 0% |
| q2 · step ~4,575 | 0% | 0% |
| q2 · step ~7,625 | 0% | 0% |
| q2 · step ~10,675 | 0% | 0% |
| q2 · step ~13,725 | 0% | 0% |
| q2 · step ~16,775 | 0% | 0% |
| q2 · step ~21,350 | 0% | 0.01% |
| q2 · step ~24,400 | 0% | 0% |
| q2 · step ~27,450 | 0% | 0.01% |
| q2 · step ~30,500 | 0% | 0% |
| q2 · step ~33,550 | 0.01% | 0.01% |
| q2 · step ~36,600 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~9,737 | 0% | 0% |
| q3 · step ~15,012 | 0.01% | 0.01% |
| q3 · step ~20,287 | 0.01% | 0.01% |
| q3 · step ~25,562 | 0.01% | 0.01% |
| q3 · step ~30,837 | 0.01% | 0.01% |
| q3 · step ~36,112 | 0.01% | 0.01% |
| q3 · step ~44,025 | 0.01% | 0.01% |
| q3 · step ~49,300 | 0.01% | 0.01% |
| q3 · step ~54,575 | 0.01% | 0.01% |
| q3 · step ~59,850 | 0.01% | 0.01% |
| q3 · step ~65,125 | 0.01% | 0.01% |
| q3 · step ~70,400 | 0.01% | 0.01% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q3 · step ~291 | 0.05% | 0.02% |
| q3 · step ~875 | 0% | 0% |
| q3 · step ~1,458 | 0% | 0% |
| q3 · step ~2,041 | 0% | 0% |
| q3 · step ~2,625 | 0% | 0% |
| q3 · step ~3,208 | 0% | 0% |
| q3 · step ~4,083 | 0% | 0% |
| q3 · step ~4,666 | 0% | 0% |
| q3 · step ~5,250 | 0% | 0% |
| q3 · step ~5,833 | 0% | 0% |
| q3 · step ~6,416 | 0% | 0% |
| q3 · step ~7,000 | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~2,933 | 0% | 0% |
| q3 · step ~8,800 | 0% | 0% |
| q3 · step ~14,666 | 0.01% | 0.01% |
| q3 · step ~20,533 | 0.01% | 0.01% |
| q3 · step ~26,400 | 0.01% | 0.01% |
| q3 · step ~32,266 | 0.01% | 0.01% |
| q3 · step ~41,066 | 0.01% | 0.01% |
| q3 · step ~46,933 | 0.01% | 0.01% |
| q3 · step ~52,800 | 0.01% | 0.01% |
| q3 · step ~58,666 | 0.01% | 0.01% |
| q3 · step ~64,533 | 0.01% | 0.01% |
| q3 · step ~70,400 | 0.01% | 0.01% |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：top-8 pinned (%)〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q1 · step ~2,191 | 0.03% | 0.02% |
| q1 · step ~3,375 | 0.02% | 0.02% |
| q1 · step ~4,558 | 0.02% | 0.02% |
| q1 · step ~5,741 | 0.03% | 0.03% |
| q1 · step ~6,925 | 0.04% | 0.05% |
| q1 · step ~8,108 | 0.07% | 0.09% |
| q1 · step ~9,883 | 0.1% | 0.07% |
| q1 · step ~11,066 | 0.07% | 0.05% |
| q1 · step ~12,250 | 0.07% | 0.07% |
| q1 · step ~13,433 | 0.1% | 0.09% |
| q1 · step ~14,616 | 0.07% | 0.05% |
| q1 · step ~15,800 | 0.13% | 0.08% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 0% | 0% |
| q1 · step ~125 | 1.72% | 11.9% |
| q1 · step ~312 | 0.02% | 0.02% |
| q1 · step ~437 | 0.01% | 0.01% |
| q1 · step ~562 | 0.03% | 0.04% |
| q1 · step ~750 | 0% | 0% |
| q1 · step ~812 | 0% | 0% |
| q1 · step ~1,062 | 0.01% | 0.01% |
| q1 · step ~1,125 | 0% | 0% |
| q1 · step ~1,250 | 0% | 0% |
| q1 · step ~1,437 | 0% | 0.01% |
| q1 · step ~1,500 | 0% | 0% |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q1 · step ~658 | 0.01% | 0% |
| q1 · step ~1,975 | 0.01% | 0.01% |
| q1 · step ~3,291 | 0.01% | 0.02% |
| q1 · step ~4,608 | 0.03% | 0.03% |
| q1 · step ~5,925 | 0.03% | 0.02% |
| q1 · step ~7,241 | 0.08% | 0.05% |
| q1 · step ~9,216 | 0.13% | 0.06% |
| q1 · step ~10,533 | 0.05% | 0.04% |
| q1 · step ~11,850 | 0.04% | 0.04% |
| q1 · step ~13,166 | 0.07% | 0.09% |
| q1 · step ~14,483 | 0.08% | 0.06% |
| q1 · step ~15,800 | 0.13% | 0.08% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q2 · step ~5,070 | 0.13% | 0.11% |
| q2 · step ~7,812 | 0.23% | 0.14% |
| q2 · step ~10,554 | 0.16% | 0.16% |
| q2 · step ~13,295 | 0.26% | 0.26% |
| q2 · step ~16,037 | 0.21% | 0.2% |
| q2 · step ~18,779 | 0.22% | 0.19% |
| q2 · step ~22,891 | 0.48% | 0.35% |
| q2 · step ~25,633 | 0.35% | 0.28% |
| q2 · step ~28,375 | 0.39% | 0.32% |
| q2 · step ~31,116 | 0.29% | 0.27% |
| q2 · step ~33,858 | 0.31% | 0.26% |
| q2 · step ~36,600 | 0.29% | 0.25% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q2 · step ~150 | 20.3% | 4.03% |
| q2 · step ~450 | 0.05% | 0.04% |
| q2 · step ~750 | 0.01% | 0.02% |
| q2 · step ~1,050 | 0.02% | 0.03% |
| q2 · step ~1,350 | 0.02% | 0.01% |
| q2 · step ~1,650 | 0.02% | 0.02% |
| q2 · step ~2,100 | 0.03% | 0.04% |
| q2 · step ~2,400 | 0.03% | 0.03% |
| q2 · step ~2,700 | 0.06% | 0.05% |
| q2 · step ~3,000 | 0.06% | 0.06% |
| q2 · step ~3,300 | 0.06% | 0.04% |
| q2 · step ~3,600 | 0.06% | 0.04% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~1,525 | 0.02% | 0.01% |
| q2 · step ~4,575 | 0.07% | 0.08% |
| q2 · step ~7,625 | 0.2% | 0.22% |
| q2 · step ~10,675 | 0.2% | 0.23% |
| q2 · step ~13,725 | 0.21% | 0.25% |
| q2 · step ~16,775 | 0.21% | 0.21% |
| q2 · step ~21,350 | 0.28% | 0.33% |
| q2 · step ~24,400 | 0.23% | 0.26% |
| q2 · step ~27,450 | 0.29% | 0.34% |
| q2 · step ~30,500 | 0.23% | 0.27% |
| q2 · step ~33,550 | 0.39% | 0.62% |
| q2 · step ~36,600 | 0.25% | 0.29% |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q3 · step ~9,737 | 0.3% | 0.24% |
| q3 · step ~15,012 | 0.35% | 0.33% |
| q3 · step ~20,287 | 0.52% | 0.46% |
| q3 · step ~25,562 | 0.74% | 0.6% |
| q3 · step ~30,837 | 0.75% | 0.64% |
| q3 · step ~36,112 | 0.65% | 0.55% |
| q3 · step ~44,025 | 0.75% | 0.65% |
| q3 · step ~49,300 | 0.9% | 0.73% |
| q3 · step ~54,575 | 0.63% | 0.55% |
| q3 · step ~59,850 | 0.72% | 0.57% |
| q3 · step ~65,125 | 0.69% | 0.55% |
| q3 · step ~70,400 | 0.79% | 0.63% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q3 · step ~291 | 3.21% | 1.22% |
| q3 · step ~875 | 0.07% | 0.07% |
| q3 · step ~1,458 | 0.07% | 0.05% |
| q3 · step ~2,041 | 0.08% | 0.06% |
| q3 · step ~2,625 | 0.13% | 0.11% |
| q3 · step ~3,208 | 0.11% | 0.11% |
| q3 · step ~4,083 | 0.16% | 0.15% |
| q3 · step ~4,666 | 0.16% | 0.17% |
| q3 · step ~5,250 | 0.22% | 0.18% |
| q3 · step ~5,833 | 0.28% | 0.23% |
| q3 · step ~6,416 | 0.23% | 0.21% |
| q3 · step ~7,000 | 0.22% | 0.2% |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~2,933 | 0.13% | 0.12% |
| q3 · step ~8,800 | 0.24% | 0.25% |
| q3 · step ~14,666 | 0.37% | 0.42% |
| q3 · step ~20,533 | 0.51% | 0.54% |
| q3 · step ~26,400 | 0.66% | 0.89% |
| q3 · step ~32,266 | 0.53% | 0.65% |
| q3 · step ~41,066 | 0.59% | 0.69% |
| q3 · step ~46,933 | 0.6% | 0.74% |
| q3 · step ~52,800 | 0.64% | 0.81% |
| q3 · step ~58,666 | 0.69% | 0.89% |
| q3 · step ~64,533 | 0.69% | 0.92% |
| q3 · step ~70,400 | 0.63% | 0.79% |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：最大 |logit|〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~2,191 | 11.3 | 9.96 |
| q1 · step ~3,375 | 11.3 | 11.2 |
| q1 · step ~4,558 | 11.8 | 11.4 |
| q1 · step ~5,741 | 12.3 | 12.8 |
| q1 · step ~6,925 | 12.8 | 12.2 |
| q1 · step ~8,108 | 12.7 | 12.6 |
| q1 · step ~9,883 | 13 | 13.5 |
| q1 · step ~11,066 | 12.4 | 13.3 |
| q1 · step ~12,250 | 13.1 | 12.8 |
| q1 · step ~13,433 | 12.9 | 13.6 |
| q1 · step ~14,616 | 12.9 | 12.4 |
| q1 · step ~15,800 | 13.7 | 12.9 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 3.57 | 3.57 |
| q1 · step ~125 | 7.4 | 7.24 |
| q1 · step ~312 | 6.68 | 7.27 |
| q1 · step ~437 | 7.81 | 8.04 |
| q1 · step ~562 | 7.8 | 8.36 |
| q1 · step ~750 | 8.49 | 8.02 |
| q1 · step ~812 | 8.89 | 8.14 |
| q1 · step ~1,062 | 9.78 | 8.53 |
| q1 · step ~1,125 | 10.2 | 8.99 |
| q1 · step ~1,250 | 10.8 | 8.92 |
| q1 · step ~1,437 | 10.7 | 9.78 |
| q1 · step ~1,500 | 11.1 | 10.4 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~658 | 8.14 | 8.12 |
| q1 · step ~1,975 | 11.3 | 10.3 |
| q1 · step ~3,291 | 11.1 | 11 |
| q1 · step ~4,608 | 11.6 | 11.8 |
| q1 · step ~5,925 | 11.9 | 11.9 |
| q1 · step ~7,241 | 12.7 | 12 |
| q1 · step ~9,216 | 12.4 | 13.3 |
| q1 · step ~10,533 | 13 | 12.9 |
| q1 · step ~11,850 | 13 | 13.1 |
| q1 · step ~13,166 | 13.7 | 12.3 |
| q1 · step ~14,483 | 13.1 | 12.9 |
| q1 · step ~15,800 | 13.7 | 12.9 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~5,070 | 14.6 | 12.6 |
| q2 · step ~7,812 | 12.6 | 13.6 |
| q2 · step ~10,554 | 12.8 | 14.7 |
| q2 · step ~13,295 | 14.3 | 15.2 |
| q2 · step ~16,037 | 14.1 | 16.9 |
| q2 · step ~18,779 | 15.9 | 15.3 |
| q2 · step ~22,891 | 16.3 | 15.8 |
| q2 · step ~25,633 | 17.9 | 16.2 |
| q2 · step ~28,375 | 15.6 | 15.8 |
| q2 · step ~31,116 | 19.8 | 16.1 |
| q2 · step ~33,858 | 20.1 | 16.4 |
| q2 · step ~36,600 | 20 | 18.1 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q2 · step ~150 | 8.45 | 7.19 |
| q2 · step ~450 | 8.9 | 9.41 |
| q2 · step ~750 | 9.39 | 9.53 |
| q2 · step ~1,050 | 9.78 | 9.83 |
| q2 · step ~1,350 | 9.78 | 11.6 |
| q2 · step ~1,650 | 10.3 | 12.5 |
| q2 · step ~2,100 | 11.4 | 12.7 |
| q2 · step ~2,400 | 11.2 | 13.4 |
| q2 · step ~2,700 | 10.6 | 13.7 |
| q2 · step ~3,000 | 11.4 | 13.4 |
| q2 · step ~3,300 | 13.7 | 13.4 |
| q2 · step ~3,600 | 12.8 | 13.8 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~1,525 | 12.5 | 9.94 |
| q2 · step ~4,575 | 13.6 | 13.8 |
| q2 · step ~7,625 | 12.6 | 13.7 |
| q2 · step ~10,675 | 13.5 | 15.2 |
| q2 · step ~13,725 | 13.7 | 15.8 |
| q2 · step ~16,775 | 15.5 | 14.8 |
| q2 · step ~21,350 | 15.7 | 16.8 |
| q2 · step ~24,400 | 17.4 | 15.1 |
| q2 · step ~27,450 | 17.8 | 16.6 |
| q2 · step ~30,500 | 19.1 | 16.7 |
| q2 · step ~33,550 | 15.7 | 16.3 |
| q2 · step ~36,600 | 20 | 18.1 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~9,737 | 15.7 | 15.5 |
| q3 · step ~15,012 | 17.1 | 18.7 |
| q3 · step ~20,287 | 18.7 | 17.9 |
| q3 · step ~25,562 | 19 | 23.2 |
| q3 · step ~30,837 | 21.9 | 20.9 |
| q3 · step ~36,112 | 25.8 | 20.8 |
| q3 · step ~44,025 | 24.2 | 23.4 |
| q3 · step ~49,300 | 28.2 | 20.7 |
| q3 · step ~54,575 | 28.7 | 23.5 |
| q3 · step ~59,850 | 27.9 | 22.3 |
| q3 · step ~65,125 | 29.9 | 20.1 |
| q3 · step ~70,400 | 30.1 | 22.4 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | B：E2X + QBX + KD | A：E2X + KD |
|---|---|---|
| q3 · step ~291 | 10.2 | 10.1 |
| q3 · step ~875 | 9.87 | 11.2 |
| q3 · step ~1,458 | 10.7 | 11.2 |
| q3 · step ~2,041 | 11.4 | 11.4 |
| q3 · step ~2,625 | 11.2 | 12.3 |
| q3 · step ~3,208 | 12.3 | 13.5 |
| q3 · step ~4,083 | 12 | 13.7 |
| q3 · step ~4,666 | 12.6 | 13.7 |
| q3 · step ~5,250 | 13 | 14.5 |
| q3 · step ~5,833 | 13 | 15 |
| q3 · step ~6,416 | 13.9 | 17.1 |
| q3 · step ~7,000 | 14.9 | 15.8 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~2,933 | 12.8 | 11.4 |
| q3 · step ~8,800 | 15.9 | 14.7 |
| q3 · step ~14,666 | 16.5 | 18.4 |
| q3 · step ~20,533 | 18.4 | 17.7 |
| q3 · step ~26,400 | 24.2 | 20.1 |
| q3 · step ~32,266 | 22.5 | 19.2 |
| q3 · step ~41,066 | 23.7 | 21.8 |
| q3 · step ~46,933 | 29.2 | 20.8 |
| q3 · step ~52,800 | 26.1 | 23.5 |
| q3 · step ~58,666 | 27.3 | 22.5 |
| q3 · step ~64,533 | 29.9 | 21.8 |
| q3 · step ~70,400 | 30.1 | 22.4 |

（共 24 个点，均匀取 12 个，含首尾）

**〔指标：gate 更新幅度〕**

**〔视图：q1〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~2,191 | 0.0098 | 0.0098 |
| q1 · step ~3,375 | 0.009 | 0.009 |
| q1 · step ~4,558 | 0.0083 | 0.0082 |
| q1 · step ~5,741 | 0.0075 | 0.0075 |
| q1 · step ~6,925 | 0.0067 | 0.0067 |
| q1 · step ~8,108 | 0.0059 | 0.0059 |
| q1 · step ~9,883 | 0.0049 | 0.0049 |
| q1 · step ~11,066 | 0.0041 | 0.0041 |
| q1 · step ~12,250 | 0.0034 | 0.0034 |
| q1 · step ~13,433 | 0.0027 | 0.0027 |
| q1 · step ~14,616 | 0.0019 | 0.0019 |
| q1 · step ~15,800 | 0.0007 | 0.0007 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~62 | 0.0111 | 0.0111 |
| q1 · step ~125 | 0.0112 | 0.0112 |
| q1 · step ~312 | 0.0109 | 0.0109 |
| q1 · step ~437 | 0.0108 | 0.0108 |
| q1 · step ~562 | 0.0108 | 0.0108 |
| q1 · step ~750 | 0.0107 | 0.0107 |
| q1 · step ~812 | 0.0106 | 0.0106 |
| q1 · step ~1,062 | 0.0105 | 0.0105 |
| q1 · step ~1,125 | 0.0104 | 0.0104 |
| q1 · step ~1,250 | 0.0103 | 0.0103 |
| q1 · step ~1,437 | 0.0102 | 0.0102 |
| q1 · step ~1,500 | 0.0102 | 0.0102 |

（共 16 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q1 · step ~658 | 0.0107 | 0.0107 |
| q1 · step ~1,975 | 0.0099 | 0.0099 |
| q1 · step ~3,291 | 0.0091 | 0.0091 |
| q1 · step ~4,608 | 0.0082 | 0.0082 |
| q1 · step ~5,925 | 0.0073 | 0.0073 |
| q1 · step ~7,241 | 0.0065 | 0.0065 |
| q1 · step ~9,216 | 0.0052 | 0.0052 |
| q1 · step ~10,533 | 0.0044 | 0.0044 |
| q1 · step ~11,850 | 0.0036 | 0.0036 |
| q1 · step ~13,166 | 0.0029 | 0.0029 |
| q1 · step ~14,483 | 0.002 | 0.002 |
| q1 · step ~15,800 | 0.0007 | 0.0007 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q2〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~5,070 | 0.0077 | 0.0077 |
| q2 · step ~7,812 | 0.0071 | 0.0071 |
| q2 · step ~10,554 | 0.0065 | 0.0065 |
| q2 · step ~13,295 | 0.0059 | 0.0059 |
| q2 · step ~16,037 | 0.0053 | 0.0053 |
| q2 · step ~18,779 | 0.0048 | 0.0048 |
| q2 · step ~22,891 | 0.0039 | 0.0039 |
| q2 · step ~25,633 | 0.0034 | 0.0034 |
| q2 · step ~28,375 | 0.0028 | 0.0028 |
| q2 · step ~31,116 | 0.0023 | 0.0023 |
| q2 · step ~33,858 | 0.0016 | 0.0016 |
| q2 · step ~36,600 | 0.0006 | 0.0006 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~150 | 0.0087 | 0.0087 |
| q2 · step ~450 | 0.0086 | 0.0086 |
| q2 · step ~750 | 0.0086 | 0.0086 |
| q2 · step ~1,050 | 0.0085 | 0.0085 |
| q2 · step ~1,350 | 0.0084 | 0.0084 |
| q2 · step ~1,650 | 0.0084 | 0.0084 |
| q2 · step ~2,100 | 0.0083 | 0.0083 |
| q2 · step ~2,400 | 0.0082 | 0.0082 |
| q2 · step ~2,700 | 0.0082 | 0.0082 |
| q2 · step ~3,000 | 0.0081 | 0.0081 |
| q2 · step ~3,300 | 0.008 | 0.008 |
| q2 · step ~3,600 | 0.008 | 0.008 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q2 · step ~1,525 | 0.0084 | 0.0084 |
| q2 · step ~4,575 | 0.0078 | 0.0078 |
| q2 · step ~7,625 | 0.0071 | 0.0071 |
| q2 · step ~10,675 | 0.0065 | 0.0065 |
| q2 · step ~13,725 | 0.0058 | 0.0058 |
| q2 · step ~16,775 | 0.0052 | 0.0052 |
| q2 · step ~21,350 | 0.0042 | 0.0042 |
| q2 · step ~24,400 | 0.0036 | 0.0036 |
| q2 · step ~27,450 | 0.003 | 0.003 |
| q2 · step ~30,500 | 0.0024 | 0.0024 |
| q2 · step ~33,550 | 0.0017 | 0.0017 |
| q2 · step ~36,600 | 0.0006 | 0.0006 |

（共 24 个点，均匀取 12 个，含首尾）

**〔视图：q3〕**

**〔窗口：后 90% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~9,737 | 0.0064 | 0.0064 |
| q3 · step ~15,012 | 0.0059 | 0.0059 |
| q3 · step ~20,287 | 0.0054 | 0.0054 |
| q3 · step ~25,562 | 0.005 | 0.005 |
| q3 · step ~30,837 | 0.0045 | 0.0045 |
| q3 · step ~36,112 | 0.0041 | 0.0041 |
| q3 · step ~44,025 | 0.0034 | 0.0034 |
| q3 · step ~49,300 | 0.0029 | 0.003 |
| q3 · step ~54,575 | 0.0025 | 0.0025 |
| q3 · step ~59,850 | 0.002 | 0.002 |
| q3 · step ~65,125 | 0.0014 | 0.0014 |
| q3 · step ~70,400 | 0.0005 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：前 10% step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~291 | 0.0072 | 0.0072 |
| q3 · step ~875 | 0.0072 | 0.0072 |
| q3 · step ~1,458 | 0.0071 | 0.0071 |
| q3 · step ~2,041 | 0.0071 | 0.0071 |
| q3 · step ~2,625 | 0.007 | 0.007 |
| q3 · step ~3,208 | 0.0069 | 0.0069 |
| q3 · step ~4,083 | 0.0069 | 0.0069 |
| q3 · step ~4,666 | 0.0068 | 0.0068 |
| q3 · step ~5,250 | 0.0068 | 0.0068 |
| q3 · step ~5,833 | 0.0067 | 0.0067 |
| q3 · step ~6,416 | 0.0067 | 0.0067 |
| q3 · step ~7,000 | 0.0066 | 0.0066 |

（共 24 个点，均匀取 12 个，含首尾）

**〔窗口：全 step〕**

| 横轴 | A：E2X + KD | B：E2X + QBX + KD |
|---|---|---|
| q3 · step ~2,933 | 0.007 | 0.007 |
| q3 · step ~8,800 | 0.0065 | 0.0065 |
| q3 · step ~14,666 | 0.0059 | 0.0059 |
| q3 · step ~20,533 | 0.0054 | 0.0054 |
| q3 · step ~26,400 | 0.0049 | 0.0049 |
| q3 · step ~32,266 | 0.0044 | 0.0044 |
| q3 · step ~41,066 | 0.0036 | 0.0036 |
| q3 · step ~46,933 | 0.0031 | 0.0031 |
| q3 · step ~52,800 | 0.0026 | 0.0027 |
| q3 · step ~58,666 | 0.0021 | 0.0021 |
| q3 · step ~64,533 | 0.0015 | 0.0015 |
| q3 · step ~70,400 | 0.0005 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

## 页签：老实验

### 优化器对比

虚线 = Boxiang 按新拟合的 LR 公式跑的同一优化器（MuonH：fit v2 η = 0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259，目前有 q2 / q3；Muon 没有按新公式跑）。同一数据、同一 token 数，只换优化器（及其 LR 规则 / schedule）。横轴：激活参数（不含 embedding，对数坐标）。

**相对 AdamW 的 Δloss（优化器 − AdamW，越负越好）**

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0607 | -0.0281 | -0.0217 | -0.0163 | -0.0139 |
| MuonH | -0.0779 | -0.0385 | -0.0256 | -0.0188 | -0.0138 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0829 | -0.0495 | -0.0428 | -0.0351 | · |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0612 | -0.0286 | -0.0220 | -0.0169 | -0.0142 |
| MuonH | -0.0790 | -0.0393 | -0.0261 | -0.0188 | -0.0133 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0838 | -0.0503 | -0.0437 | -0.0359 | · |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0607 | -0.0277 | -0.0211 | -0.0153 | -0.0133 |
| MuonH | -0.0764 | -0.0373 | -0.0240 | -0.0174 | -0.0129 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0824 | -0.0482 | -0.0414 | -0.0337 | · |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0474 | -0.0208 | -0.0164 | -0.0124 | -0.0109 |
| MuonH | -0.0646 | -0.0299 | -0.0220 | -0.0176 | -0.0158 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0677 | -0.0377 | -0.0336 | -0.0277 | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0642 | -0.0308 | -0.0225 | -0.0182 | -0.0148 |
| MuonH | -0.0829 | -0.0416 | -0.0260 | -0.0171 | -0.0102 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0879 | -0.0530 | -0.0455 | -0.0372 | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0846 | -0.0351 | -0.0248 | -0.0162 | -0.0148 |
| MuonH | -0.0949 | -0.0424 | -0.0245 | -0.0141 | -0.0110 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.1027 | -0.0578 | -0.0458 | -0.0342 | · |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0567 | -0.0240 | -0.0178 | -0.0118 | -0.0104 |
| MuonH | -0.0694 | -0.0295 | -0.0159 | -0.0087 | -0.0024 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0779 | -0.0408 | -0.0334 | -0.0253 | · |

### KD 对 CE

CE 与 KD 只差 loss（α = 0 vs 0.7 / 0.8 / 0.9），优化器、数据顺序、layout 完全相同。

**KD − CE：各 α 的 Δloss（越负越好）**

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0375 | -0.0420 | -0.0441 | -0.0486 | -0.0504 |
| KD α 0.8 | -0.0385 | -0.0419 | -0.0453 | -0.0492 | -0.0518 |
| KD α 0.9 | -0.0389 | -0.0432 | -0.0453 | -0.0486 | -0.0510 |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0396 | -0.0448 | -0.0469 | -0.0516 | -0.0539 |
| KD α 0.8 | -0.0408 | -0.0446 | -0.0486 | -0.0524 | -0.0552 |
| KD α 0.9 | -0.0415 | -0.0463 | -0.0487 | -0.0522 | -0.0549 |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0357 | -0.0391 | -0.0410 | -0.0455 | -0.0466 |
| KD α 0.8 | -0.0365 | -0.0389 | -0.0420 | -0.0458 | -0.0480 |
| KD α 0.9 | -0.0365 | -0.0401 | -0.0419 | -0.0448 | -0.0468 |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0261 | -0.0302 | -0.0308 | -0.0343 | -0.0360 |
| KD α 0.8 | -0.0272 | -0.0301 | -0.0315 | -0.0347 | -0.0372 |
| KD α 0.9 | -0.0283 | -0.0312 | -0.0309 | -0.0340 | -0.0362 |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0448 | -0.0521 | -0.0536 | -0.0596 | -0.0623 |
| KD α 0.8 | -0.0468 | -0.0514 | -0.0566 | -0.0604 | -0.0632 |
| KD α 0.9 | -0.0481 | -0.0551 | -0.0574 | -0.0613 | -0.0641 |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0434 | -0.0438 | -0.0488 | -0.0543 | -0.0542 |
| KD α 0.8 | -0.0450 | -0.0475 | -0.0502 | -0.0557 | -0.0569 |
| KD α 0.9 | -0.0459 | -0.0476 | -0.0518 | -0.0558 | -0.0583 |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0294 | -0.0318 | -0.0309 | -0.0380 | -0.0379 |
| KD α 0.8 | -0.0305 | -0.0305 | -0.0323 | -0.0364 | -0.0390 |
| KD α 0.9 | -0.0296 | -0.0335 | -0.0315 | -0.0354 | -0.0370 |

### 尾部估算方式

8 个 run 只差 KD 项里 teacher 分布的截断方式：α = 0.8、MuonH 优化器、seed 1、数据顺序全部相同；基线仍是 **CE**（MuonH，α = 0）；**B64**（top-64 + 剩余 tail 合成一个 bucket）就是 KD α 0.8 本身，作为一条线一起画出来，各变体看是否比 B64 更低。负数 = 比 CE 好。

**命名：字母 = tail 的处理方式 · 数字 = top-k 的大小 · 末尾 Y = 是否把 y 单独精确算**

| 部分 | 含义 |
|---|---|
| B | Bucket：top-k 以外的 tail 合成一个整体，只要求 student 在 tail 上的总概率对 |
| S | Sampled：tail 用 cache 里预存的 4 个采样 token 来估计，结果无偏 |
| DD | Data Draw：不用 teacher 的 tail，改用语料里真实的下一个 token 近似 tail |
| DROP | 丢掉 tail：teacher 只在 top-k 内重新归一化（对照组） |
| 64 / 128 | 精确计算的 top-k 有多少个 token |
| Y | y exact：当真实的下一个 token y 落在 top-k 以外时，把 y 从 tail 里拆出来单独精确算 |

**Δloss（KD 变体 − CE），越低越好**

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0385 | -0.0419 | -0.0453 | -0.0492 |
| S64Y · top-64 + 采样 tail + y exact | -0.0446 | -0.0466 | -0.0484 | -0.0529 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0409 | -0.0471 | -0.0492 | -0.0526 |
| S128 · top-128 + 采样 tail | -0.0411 | -0.0460 | -0.0487 | -0.0530 |
| B64Y · top-64 bucket + y exact | -0.0386 | -0.0436 | -0.0449 | · |
| B128 · top-128 + bucket | -0.0396 | -0.0437 | -0.0456 | · |
| DD64 · top-64 + data draw | -0.0390 | -0.0418 | -0.0437 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0408 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0526 |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0408 | -0.0446 | -0.0486 | -0.0524 |
| S64Y · top-64 + 采样 tail + y exact | -0.0467 | -0.0491 | -0.0515 | -0.0560 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0431 | -0.0498 | -0.0521 | -0.0559 |
| S128 · top-128 + 采样 tail | -0.0432 | -0.0486 | -0.0517 | -0.0560 |
| B64Y · top-64 bucket + y exact | -0.0410 | -0.0463 | -0.0479 | · |
| B128 · top-128 + bucket | -0.0416 | -0.0464 | -0.0485 | · |
| DD64 · top-64 + data draw | -0.0408 | -0.0439 | -0.0463 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0430 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0558 |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0365 | -0.0389 | -0.0420 | -0.0458 |
| S64Y · top-64 + 采样 tail + y exact | -0.0424 | -0.0442 | -0.0456 | -0.0499 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0391 | -0.0446 | -0.0466 | -0.0496 |
| S128 · top-128 + 采样 tail | -0.0392 | -0.0434 | -0.0459 | -0.0502 |
| B64Y · top-64 bucket + y exact | -0.0364 | -0.0406 | -0.0419 | · |
| B128 · top-128 + bucket | -0.0377 | -0.0408 | -0.0428 | · |
| DD64 · top-64 + data draw | -0.0374 | -0.0395 | -0.0412 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0388 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0497 |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0272 | -0.0301 | -0.0315 | -0.0347 |
| S64Y · top-64 + 采样 tail + y exact | -0.0311 | -0.0335 | -0.0334 | -0.0367 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0287 | -0.0337 | -0.0344 | -0.0369 |
| S128 · top-128 + 采样 tail | -0.0292 | -0.0335 | -0.0336 | -0.0373 |
| B64Y · top-64 bucket + y exact | -0.0277 | -0.0311 | -0.0314 | · |
| B128 · top-128 + bucket | -0.0280 | -0.0315 | -0.0319 | · |
| DD64 · top-64 + data draw | -0.0269 | -0.0311 | -0.0305 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0289 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0368 |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0468 | -0.0514 | -0.0566 | -0.0604 |
| S64Y · top-64 + 采样 tail + y exact | -0.0521 | -0.0561 | -0.0595 | -0.0642 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0483 | -0.0569 | -0.0593 | -0.0643 |
| S128 · top-128 + 采样 tail | -0.0483 | -0.0555 | -0.0596 | -0.0640 |
| B64Y · top-64 bucket + y exact | -0.0469 | -0.0536 | -0.0555 | · |
| B128 · top-128 + bucket | -0.0470 | -0.0532 | -0.0561 | · |
| DD64 · top-64 + data draw | -0.0454 | -0.0499 | -0.0531 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0484 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0639 |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0450 | -0.0475 | -0.0502 | -0.0557 |
| S64Y · top-64 + 采样 tail + y exact | -0.0535 | -0.0515 | -0.0543 | -0.0587 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0482 | -0.0529 | -0.0559 | -0.0570 |
| S128 · top-128 + 采样 tail | -0.0495 | -0.0508 | -0.0545 | -0.0582 |
| B64Y · top-64 bucket + y exact | -0.0448 | -0.0508 | -0.0517 | · |
| B128 · top-128 + bucket | -0.0477 | -0.0468 | -0.0520 | · |
| DD64 · top-64 + data draw | -0.0441 | -0.0465 | -0.0476 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0496 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0578 |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0305 | -0.0305 | -0.0323 | -0.0364 |
| S64Y · top-64 + 采样 tail + y exact | -0.0384 | -0.0386 | -0.0372 | -0.0421 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0338 | -0.0392 | -0.0381 | -0.0422 |
| S128 · top-128 + 采样 tail | -0.0355 | -0.0370 | -0.0386 | -0.0434 |
| B64Y · top-64 bucket + y exact | -0.0297 | -0.0330 | -0.0330 | · |
| B128 · top-128 + bucket | -0.0316 | -0.0332 | -0.0341 | · |
| DD64 · top-64 + data draw | -0.0331 | -0.0342 | -0.0337 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0312 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0424 |

### 老师 MiMo-2.6 vs. MiMo-2.5

0 线 = **同一条 CE：OPT_MUONH**（MuonH 老 LR，650B 数据；q0 为 3 个 seed 的平均），三个色系都减这一条。每个点 = 该 KD 臂的 seed 平均 − OPT_MUONH；q0 的 3 个 seed 平均成一个点。
绿 vs 橙：LR、45B KD corpus v1（tc_small cache）、seed 和数据顺序完全相同，只有 teacher 不同，两者的距离 = 2.5 − 2.6。蓝 vs 绿：同是 MiMo-2.6，但 LR 和 KD 数据都不同（蓝色系用 650B 数据），所以两者的距离不只是 LR 的影响。蓝色系的 S128Y 只跑了 q3。

**各 KD 臂 − CE（鼠标移到某个 rung 看所有线的数值）**

**蓝色系**：MiMo-2.6 teacher，α 0.8，MuonH **老 LR**（ArchScale 原公式），650B 数据— S64 / S64Y / S128Y（由浅到深；S128Y 只有 q3）

**绿色系**：MiMo-2.6 teacher，α 0.8，MuonH **新 LR 公式**（fit），tc_small 45B — S64 / S64Y / S128Y（由浅到深）

**橙色系**：MiMo-2.5 teacher，α 0.8，MuonH **新 LR 公式**（fit），tc_small 45B — S64 / S64Y / S128Y（由浅到深）

纵轴 = KD − CE：OPT_MUONH（MuonH 老 LR），三个色系都减这同一条；纵轴范围 = 当前数据的最小值到最大值。绿 / 橙色系（45B 语料）的 q3 用的是 TPP 100，和其他点不可比，不画。

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0421 | -0.0471 | -0.0492 | -0.0526 |
| MiMo-2.6 老 LR S64Y | -0.0458 | -0.0466 | -0.0484 | -0.0529 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0526 |
| MiMo-2.6 新 LR S64 | -0.0524 | -0.0605 | -0.0647 | · |
| MiMo-2.6 新 LR S64Y | -0.0518 | -0.0611 | -0.0651 | · |
| MiMo-2.6 新 LR S128Y | -0.0518 | -0.0615 | -0.0641 | · |
| MiMo-2.5 新 LR S64 | -0.0540 | -0.0651 | -0.0678 | · |
| MiMo-2.5 新 LR S64Y | -0.0546 | -0.0638 | -0.0671 | · |
| MiMo-2.5 新 LR S128Y | -0.0543 | -0.0642 | -0.0659 | · |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0441 | -0.0498 | -0.0521 | -0.0559 |
| MiMo-2.6 老 LR S64Y | -0.0478 | -0.0491 | -0.0515 | -0.0560 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0558 |
| MiMo-2.6 新 LR S64 | -0.0535 | -0.0633 | -0.0675 | · |
| MiMo-2.6 新 LR S64Y | -0.0527 | -0.0632 | -0.0679 | · |
| MiMo-2.6 新 LR S128Y | -0.0530 | -0.0641 | -0.0668 | · |
| MiMo-2.5 新 LR S64 | -0.0546 | -0.0668 | -0.0701 | · |
| MiMo-2.5 新 LR S64Y | -0.0553 | -0.0657 | -0.0694 | · |
| MiMo-2.5 新 LR S128Y | -0.0549 | -0.0659 | -0.0681 | · |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0406 | -0.0446 | -0.0466 | -0.0496 |
| MiMo-2.6 老 LR S64Y | -0.0440 | -0.0442 | -0.0456 | -0.0499 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0497 |
| MiMo-2.6 新 LR S64 | -0.0517 | -0.0578 | -0.0625 | · |
| MiMo-2.6 新 LR S64Y | -0.0513 | -0.0590 | -0.0627 | · |
| MiMo-2.6 新 LR S128Y | -0.0508 | -0.0590 | -0.0621 | · |
| MiMo-2.5 新 LR S64 | -0.0538 | -0.0632 | -0.0657 | · |
| MiMo-2.5 新 LR S64Y | -0.0541 | -0.0618 | -0.0650 | · |
| MiMo-2.5 新 LR S128Y | -0.0539 | -0.0624 | -0.0640 | · |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0305 | -0.0337 | -0.0344 | -0.0369 |
| MiMo-2.6 老 LR S64Y | -0.0329 | -0.0335 | -0.0334 | -0.0367 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0368 |
| MiMo-2.6 新 LR S64 | -0.0386 | -0.0438 | -0.0445 | · |
| MiMo-2.6 新 LR S64Y | -0.0383 | -0.0443 | -0.0452 | · |
| MiMo-2.6 新 LR S128Y | -0.0385 | -0.0441 | -0.0447 | · |
| MiMo-2.5 新 LR S64 | -0.0412 | -0.0488 | -0.0483 | · |
| MiMo-2.5 新 LR S64Y | -0.0416 | -0.0481 | -0.0481 | · |
| MiMo-2.5 新 LR S128Y | -0.0419 | -0.0485 | -0.0476 | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0496 | -0.0569 | -0.0593 | -0.0643 |
| MiMo-2.6 老 LR S64Y | -0.0535 | -0.0561 | -0.0595 | -0.0642 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0639 |
| MiMo-2.6 新 LR S64 | -0.0573 | -0.0714 | -0.0757 | · |
| MiMo-2.6 新 LR S64Y | -0.0563 | -0.0705 | -0.0764 | · |
| MiMo-2.6 新 LR S128Y | -0.0570 | -0.0716 | -0.0748 | · |
| MiMo-2.5 新 LR S64 | -0.0574 | -0.0731 | -0.0767 | · |
| MiMo-2.5 新 LR S64Y | -0.0579 | -0.0718 | -0.0765 | · |
| MiMo-2.5 新 LR S128Y | -0.0575 | -0.0723 | -0.0748 | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0507 | -0.0529 | -0.0559 | -0.0570 |
| MiMo-2.6 老 LR S64Y | -0.0561 | -0.0515 | -0.0543 | -0.0587 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0578 |
| MiMo-2.6 新 LR S64 | -0.0616 | -0.0631 | -0.0678 | · |
| MiMo-2.6 新 LR S64Y | -0.0616 | -0.0678 | -0.0691 | · |
| MiMo-2.6 新 LR S128Y | -0.0589 | -0.0669 | -0.0677 | · |
| MiMo-2.5 新 LR S64 | -0.0607 | -0.0667 | -0.0687 | · |
| MiMo-2.5 新 LR S64Y | -0.0625 | -0.0652 | -0.0690 | · |
| MiMo-2.5 新 LR S128Y | -0.0606 | -0.0658 | -0.0651 | · |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0362 | -0.0392 | -0.0381 | -0.0422 |
| MiMo-2.6 老 LR S64Y | -0.0408 | -0.0386 | -0.0372 | -0.0421 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0424 |
| MiMo-2.6 新 LR S64 | -0.0478 | -0.0518 | -0.0575 | · |
| MiMo-2.6 新 LR S64Y | -0.0476 | -0.0527 | -0.0567 | · |
| MiMo-2.6 新 LR S128Y | -0.0470 | -0.0509 | -0.0563 | · |
| MiMo-2.5 新 LR S64 | -0.0491 | -0.0560 | -0.0588 | · |
| MiMo-2.5 新 LR S64Y | -0.0502 | -0.0539 | -0.0587 | · |
| MiMo-2.5 新 LR S128Y | -0.0490 | -0.0550 | -0.0576 | · |

### 文档 mask：加 mask vs 不加 mask

0 线 = **OPT_MUONH**：纯 CE，MuonH 老 LR
三条线都是 KD MiMo-2.6 teacher，α 0.8，S64Y，同一份 KD 数据（650B），softmax router，无 SWA。**加 mask** = 打包的 8K 序列里每个文档只看自己（Megatron --dataloader-inter-document-masking）。灰线和紫线是我们跑的一对，都用 MuonH 新 LR 公式（fit），只差 mask：两者的距离 = 文档 mask 的效果。蓝线是 Boxiang 原来用老 LR（ArchScale 原公式）跑的、不加 mask：蓝线和灰线只差 LR。每个点 = seed 平均 − OPT_MUONH（q0 有 3 个 seed 时平均成一个点）。注意：评测是 doc-isolated（每个文档单独评），和加 mask 训练时的条件一致。

**各条线 − CE（鼠标移到某个 rung 看各条线的数值）**

**不加 mask，老 LR**（Boxiang，KD_MUONH_A0P8_S64Y）：MuonH 老 LR（ArchScale 原公式），q0–q3 各 1 个 seed

**不加 mask，新 LR**（我们跑的，KD_MUONH_A0P8_S64Y_FIT）：MuonH 新 LR 公式（fit），打包的 8K 序列里可以看到前面的其他文档

**加 mask，新 LR**（我们跑的，KD_MUONH_A0P8_S64Y_FIT_DOCMASK）：MuonH 新 LR 公式（fit），每个文档只看自己

纵轴 = 该线 − CE：OPT_MUONH（MuonH 老 LR），三条线都减这同一条；纵轴范围 = 当前数据的最小值到最大值

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| 不加 mask，老 LR（Boxiang） | -0.0458 | -0.0466 | -0.0484 | -0.0529 |
| 不加 mask，新 LR | -0.0473 | -0.0594 | -0.0669 | -0.0674 |
| 加 mask，新 LR | -0.0615 | -0.0729 | -0.0763 | -0.0780 |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| 不加 mask，老 LR（Boxiang） | -0.0478 | -0.0491 | -0.0515 | -0.0560 |
| 不加 mask，新 LR | -0.0494 | -0.0624 | -0.0703 | -0.0714 |
| 加 mask，新 LR | -0.0630 | -0.0752 | -0.0792 | -0.0814 |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| 不加 mask，老 LR（Boxiang） | -0.0440 | -0.0442 | -0.0456 | -0.0499 |
| 不加 mask，新 LR | -0.0460 | -0.0565 | -0.0641 | -0.0641 |
| 加 mask，新 LR | -0.0613 | -0.0717 | -0.0744 | -0.0759 |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| 不加 mask，老 LR（Boxiang） | -0.0329 | -0.0335 | -0.0334 | -0.0367 |
| 不加 mask，新 LR | -0.0340 | -0.0424 | -0.0458 | -0.0455 |
| 加 mask，新 LR | -0.0441 | -0.0510 | -0.0515 | -0.0525 |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| 不加 mask，老 LR（Boxiang） | -0.0535 | -0.0561 | -0.0595 | -0.0642 |
| 不加 mask，新 LR | -0.0558 | -0.0711 | -0.0799 | -0.0828 |
| 加 mask，新 LR | -0.0668 | -0.0822 | -0.0877 | -0.0908 |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| 不加 mask，老 LR（Boxiang） | -0.0561 | -0.0515 | -0.0543 | -0.0587 |
| 不加 mask，新 LR | -0.0551 | -0.0685 | -0.0763 | -0.0736 |
| 加 mask，新 LR | -0.0815 | -0.0918 | -0.0938 | -0.0941 |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| 不加 mask，老 LR（Boxiang） | -0.0408 | -0.0386 | -0.0372 | -0.0421 |
| 不加 mask，新 LR | -0.0422 | -0.0509 | -0.0561 | -0.0580 |
| 加 mask，新 LR | -0.0542 | -0.0639 | -0.0655 | -0.0679 |

### 滑动窗口注意力 SWA

设置：MuonH，新 LR 公式（fit v2），纯 CE（不用 KD），128 选 8 MoE；q0–q3，部分组 q0 有 3 个 seed。
左图：softmax router，0 线 = **MUONH_FIT**（全注意力）；右图：DSV3 router，0 线 = **MUONH_FIT_DSV3**（全注意力）。数值 = 改动 − 0 线（doc-isolated，负数 = 改动更好）；各改动的具体设定见下表。

| 改动 | Change ID | 具体改了什么 | 对照 | LR 公式（按实际峰值 LR 判断） | 已有结果 |
|---|---|---|---|---|---|
| ■ SWA（基础版） | `SWA_FIT` | 每 6 层中 5 层滑动窗口注意力（窗口 2048，RoPE）+ 1 层全注意力（NoPE） | `MUONH_FIT` | 新公式（fit v2） | q0 ×3, q1, q2, q3 |
| ■ SWA，全注意力层用 RoPE | `SWA_FIT_ROPE` | 同基础版，但全注意力层也用 RoPE | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA，窗口 4096 | `SWA_FIT_W4K` | 同基础版，窗口 4096 | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA，窗口 1024 | `SWA_FIT_W1K` | 同基础版，窗口 1024 | `MUONH_FIT` | 新公式（fit v2） | q0 ×3, q1, q2, q3 |
| ■ SWA + attention sink | `SWA_FIT_SINK` | 同基础版 + 可学习 attention sink（gpt-oss 式：每层每个 query head 一个可学习的 sink logit） | `MUONH_FIT` | 新公式（fit v2） | q0 ×3, q1, q2, q3 |
| ■ SWA + sink + 窗口 1024 | `SWA_FIT_SINK_W1K` | attention sink + 窗口 1024 | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + sink + 窗口 512 | `SWA_FIT_SINK_W512` | attention sink + 窗口 512（窗口这条轴往下扫） | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + sink + 窗口 128 | `SWA_FIT_SINK_W128` | attention sink + 窗口 128（窗口这条轴往下扫） | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + sink + 窗口 512，3:1（靠底，q3 没训） | `SWA_FIT_SINK_W512_R3` | 同窗口 512 + sink，但每 4 层 1 层全注意力（NoPE），局部:全局从 5:1 改成 3:1（比例这条轴；Boxiang 10-30） | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2 |
| ■ SWA + sink + 窗口 512，3:1（靠顶） | `SWA_FIT_SINK_W512_R3T` | 同 3:1，但全注意力层从顶往下数（最后一层一定是全注意力，和 5:1 一样）；R3 从底往上数，有的深度最顶两层都是 SWA。q0（12 层）和 q2（24 层）层数是 4 的倍数，两种数法排出来一样，两条线用同一个 run（q2 的 argv 与 R3 q2 的 golden 逐项相同）；只有 q1、q3 两者不同，R3 的 q3 没训 | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA（DSV3 router 底座） | `SWA_FIT_DSV3` | 基础版 SWA，但底座换成 DeepSeek-V3 式 router（对照也是 DSV3 底座） | `MUONH_FIT_DSV3` | 新公式（fit v2） | q0 ×3 |
| ■ SWA + sink（DSV3 底座，SWS） | `MUONH_FIT_DSV3_SWS` | DSV3 router 底座上的 SWA（窗口 2048，全注意力层 NoPE）+ 可学习 attention sink；Runlong 10-29 起 router 消融的新底座（SWS） | `MUONH_FIT_DSV3` | 新公式（fit v2） | q0 ×3, q1, q2, q3 |

**〔指标：overall_tsqw〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0047 | 0.0004 | -0.0028 | -0.0028 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0177 | -0.0016 | 0.0005 | 0.0003 |
| SWA，窗口 4096 − MUONH_FIT | 0.0019 | 0.0055 | -0.0030 | -0.0001 |
| SWA，窗口 1024 − MUONH_FIT | 0.0002 | -0.0048 | -0.0004 | -0.0033 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0129 | -0.0107 | -0.0067 | -0.0054 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0052 | -0.0098 | -0.0095 | -0.0106 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0072 | -0.0131 | -0.0138 | -0.0142 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0029 | -0.0096 | -0.0095 | -0.0117 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0129 | -0.0175 | -0.0117 | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | -0.0129 | -0.0159 | -0.0117 | -0.0130 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA（DSV3 router 底座）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0087 | · | · | · |
| SWA + sink（DSV3 router 底座，SWS）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0158 | -0.0063 | -0.0082 | -0.0095 |

**〔指标：overall_tw〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0049 | 0.0005 | -0.0033 | -0.0033 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0190 | -0.0013 | 0.0010 | 0.0009 |
| SWA，窗口 4096 − MUONH_FIT | 0.0018 | 0.0057 | -0.0036 | -0.0003 |
| SWA，窗口 1024 − MUONH_FIT | 0.0005 | -0.0050 | -0.0007 | -0.0037 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0124 | -0.0109 | -0.0065 | -0.0049 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0042 | -0.0094 | -0.0099 | -0.0108 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0066 | -0.0137 | -0.0144 | -0.0147 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0028 | -0.0104 | -0.0104 | -0.0125 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0128 | -0.0184 | -0.0121 | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | -0.0128 | -0.0168 | -0.0121 | -0.0139 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA（DSV3 router 底座）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0088 | · | · | · |
| SWA + sink（DSV3 router 底座，SWS）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0156 | -0.0060 | -0.0085 | -0.0097 |

**〔指标：overall_macro〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0034 | 0.0000 | -0.0023 | -0.0025 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0150 | -0.0026 | -0.0005 | -0.0004 |
| SWA，窗口 4096 − MUONH_FIT | 0.0023 | 0.0046 | -0.0022 | 0.0003 |
| SWA，窗口 1024 − MUONH_FIT | 0.0003 | -0.0048 | 0.0001 | -0.0025 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0130 | -0.0108 | -0.0068 | -0.0061 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0061 | -0.0106 | -0.0090 | -0.0105 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0068 | -0.0124 | -0.0129 | -0.0135 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0049 | -0.0081 | -0.0083 | -0.0105 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0110 | -0.0162 | -0.0108 | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | -0.0110 | -0.0150 | -0.0108 | -0.0121 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA（DSV3 router 底座）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0086 | · | · | · |
| SWA + sink（DSV3 router 底座，SWS）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0148 | -0.0067 | -0.0080 | -0.0096 |

**〔指标：val_v2〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0046 | 0.0013 | -0.0009 | -0.0006 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0241 | -0.0008 | 0.0012 | 0.0007 |
| SWA，窗口 4096 − MUONH_FIT | 0.0029 | 0.0061 | -0.0019 | 0.0004 |
| SWA，窗口 1024 − MUONH_FIT | -0.0002 | -0.0041 | -0.0001 | -0.0021 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0099 | -0.0076 | -0.0041 | -0.0034 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0055 | -0.0064 | -0.0059 | -0.0070 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0065 | -0.0093 | -0.0087 | -0.0093 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0025 | -0.0061 | -0.0053 | -0.0073 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0129 | -0.0134 | -0.0084 | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | -0.0129 | -0.0116 | -0.0084 | -0.0084 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA（DSV3 router 底座）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0078 | · | · | · |
| SWA + sink（DSV3 router 底座，SWS）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0140 | -0.0045 | -0.0055 | -0.0060 |

**〔指标：uncheatable〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0050 | 0.0010 | -0.0050 | -0.0048 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0230 | -0.0014 | 0.0020 | 0.0021 |
| SWA，窗口 4096 − MUONH_FIT | 0.0021 | 0.0062 | -0.0056 | -0.0011 |
| SWA，窗口 1024 − MUONH_FIT | 0.0021 | -0.0060 | -0.0015 | -0.0047 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0111 | -0.0111 | -0.0064 | -0.0038 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0005 | -0.0085 | -0.0107 | -0.0114 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0023 | -0.0146 | -0.0162 | -0.0165 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0054 | -0.0119 | -0.0123 | -0.0146 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0111 | -0.0212 | -0.0137 | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | -0.0111 | -0.0192 | -0.0137 | -0.0166 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA（DSV3 router 底座）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0093 | · | · | · |
| SWA + sink（DSV3 router 底座，SWS）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0141 | -0.0049 | -0.0089 | -0.0105 |

**〔指标：codefresh〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0054 | 0.0012 | -0.0022 | -0.0014 |
| SWA，全注意力层用 RoPE − MUONH_FIT | -0.0027 | -0.0047 | -0.0025 | -0.0021 |
| SWA，窗口 4096 − MUONH_FIT | 0.0008 | 0.0032 | -0.0009 | 0.0000 |
| SWA，窗口 1024 − MUONH_FIT | -0.0001 | -0.0026 | 0.0031 | -0.0014 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0194 | -0.0140 | -0.0113 | -0.0102 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0119 | -0.0166 | -0.0124 | -0.0129 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0081 | -0.0131 | -0.0160 | -0.0167 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0093 | -0.0065 | -0.0096 | -0.0120 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0102 | -0.0173 | -0.0149 | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | -0.0102 | -0.0147 | -0.0149 | -0.0144 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA（DSV3 router 底座）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0069 | · | · | · |
| SWA + sink（DSV3 router 底座，SWS）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0210 | -0.0079 | -0.0116 | -0.0149 |

**〔指标：private_internal〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0024 | -0.0006 | -0.0037 | -0.0048 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0163 | -0.0042 | -0.0022 | -0.0021 |
| SWA，窗口 4096 − MUONH_FIT | 0.0044 | 0.0050 | -0.0031 | -0.0011 |
| SWA，窗口 1024 − MUONH_FIT | 0.0029 | -0.0054 | -0.0029 | -0.0038 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0100 | -0.0101 | -0.0059 | -0.0062 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0038 | -0.0086 | -0.0082 | -0.0110 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0004 | -0.0102 | -0.0111 | -0.0138 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0150 | -0.0018 | -0.0048 | -0.0088 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0046 | -0.0130 | -0.0095 | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | -0.0046 | -0.0133 | -0.0095 | -0.0118 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA（DSV3 router 底座）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0092 | · | · | · |
| SWA + sink（DSV3 router 底座，SWS）− 同底座无 SWA（MUONH_FIT_DSV3） | -0.0146 | -0.0062 | -0.0072 | -0.0081 |

每种改动相对各自对照的 Δloss（全部是新 LR 公式；有 3 个 seed 的点 = 3 个 seed 按 seed 配对差的平均，其余是 1 个 seed；鼠标移到某个 rung 看所有改动的数值）

### Router 选择

0 线 = **MUONH_FIT**：MuonH，新 LR 公式（fit，q0 峰值 0.0164），**纯 CE（不用 KD）**，128 选 8 MoE，**全注意力**（不含 SWA / sink），原版 softmax router + Switch aux loss 1e-3，gate 用 AdamH、LR ×1。

**softmax router**

- 对 128 个 expert 的 logit 做 softmax，取分数最高的 8 个。
- 负载均衡靠 aux loss（Switch 式，系数 1e-3）：某些 expert 被选得太多时，额外加一项惩罚，让 router 把 token 分散开。
  - **怎么做的**：每个 MoE 层，在每个 micro-batch（32,768 个 token）里统计两样东西：f_i = expert i 实际分到的 token 比例，P_i = 这些 token 给 expert i 的平均 softmax 概率。aux = 1e-3 × 128 × Σ_i f_i·P_i，训练时相当于加到 loss 上一起反向传播。f_i 只是计数、不求导，梯度只走 P_i：分到 token 越多的 expert（f_i 越大），它的概率被往下压得越多。
- micro-batch 大小（ladder 每个 rung 的布局表里定的，按显存选）决定每次 aux 统计多少 token： rung 节点 micro-batch 每次 aux 统计的 token 数 EP q0 4 4 32,768 1 q1 8 4 32,768 1 q2 16 4 32,768 1 q3 16 4 32,768 4 q4 32 2 16,384 8 q5 64 1 8,192 8 q6 64 1 8,192 8
  - **EP（expert 并行）**：把 128 个 expert 分到几张 GPU 上存，每张只存 128 ÷ EP 个（q3：4 张卡各 32 个；q4–q6：8 张卡各 16 个）。每层 router 先在本卡给自己的 token 选好 8 个 expert，再用 all-to-all 通信把 token 发到存着这些 expert 的卡上计算，算完再发回。它只是为了省显存，不改变计算结果；router 的选择和 aux 统计都在 token 发出去之前、在本卡的 micro-batch 上完成，所以也不影响 aux loss。

**DSV3 router**

- 每个 expert 的分数单独过 sigmoid，各自在 0–1 之间，互相不竞争。
- 选 expert 时用“分数 + bias”排序。每个 expert 有一个 bias，它不是训练出来的参数，而是每步按规则调整：负载太多的 expert，bias 减 0.001；太少的，bias 加 0.001。
- **bias 只影响选谁，不影响被选中 expert 的输出权重**：选出 8 个之后，权重用它们原始的 sigmoid 分数（不含 bias）在这 8 个里归一化（Megatron `moe_utils.py` L953–959）。
- 另外保留一个很小的 aux loss（seq aux 1e-4），按每条序列计算。
  - **怎么做的**：和上面 Switch aux 是同一个公式，只是统计范围换成**每一条 8K 训练序列**（打包后的一行，可能含几篇文档），系数小 10 倍。每条序列里：f_i = expert i 分到的 token 比例，P_i = 这条序列的 token 给 expert i 的平均分数（每个 token 的 128 个 sigmoid 分数先归一化成和为 1）。aux = 1e-4 × 128 × Σ_i f_i·P_i，micro-batch 里 4 条序列各算一个再取平均；同样只有 P_i 传梯度。因为按序列统计，它和 micro-batch 大小无关。
- 设计思路：主要靠 bias 做负载均衡，几乎不用 aux loss，避免 aux loss 干扰主任务。

**gate（router 权重）用什么优化器、多大 LR**

gate 就是算 logit 的那个权重矩阵 W_g（128 × 宽度）。

- **AdamH**：MuonH 默认的做法，用 Adam 更新，但把权重约束在固定半径的球面上（hyperball），权重范数不会变大。
- **AdamW**：普通 AdamW，权重范数可以自由变化（B2 里 wd 设为 0）。
- **router LR ×1**：gate 和模型主体用同一个 LR（新公式下 q0 是 0.0164）。
- **router LR ×0.19**：gate 的 LR 降到约 3.1e-3，大约是 AdamW 基线自己的 LR 水平。之前的探针 B1 显示，AdamW gate 用 ×1 的 LR 会让 logit 饱和，所以才降到 0.19。

**MuonH 主体：各组 − 对照（softmax router，MUONH_FIT）**

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 | 0.0023 | -0.0024 | 0.0018 | 0.0017 |
| DSV3 + AdamW gate + router LR ×0.19 | 0.0051 | 0.0020 | · | · |
| DSV3 + router LR ×0.19 | 0.0074 | 0.0050 | · | · |
| DSV3 去掉 seq aux | -0.0003 | · | · | · |
| DSV3 + MuonH gate | 0.0029 | · | · | · |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 | 0.0021 | -0.0028 | 0.0019 | 0.0021 |
| DSV3 + AdamW gate + router LR ×0.19 | 0.0050 | 0.0014 | · | · |
| DSV3 + router LR ×0.19 | 0.0073 | 0.0048 | · | · |
| DSV3 去掉 seq aux | -0.0002 | · | · | · |
| DSV3 + MuonH gate | 0.0026 | · | · | · |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 | 0.0032 | -0.0024 | 0.0019 | 0.0017 |
| DSV3 + AdamW gate + router LR ×0.19 | 0.0056 | 0.0024 | · | · |
| DSV3 + router LR ×0.19 | 0.0082 | 0.0050 | · | · |
| DSV3 去掉 seq aux | -0.0000 | · | · | · |
| DSV3 + MuonH gate | 0.0036 | · | · | · |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 | 0.0011 | -0.0023 | 0.0005 | 0.0003 |
| DSV3 + AdamW gate + router LR ×0.19 | 0.0040 | 0.0015 | · | · |
| DSV3 + router LR ×0.19 | 0.0050 | 0.0029 | · | · |
| DSV3 去掉 seq aux | -0.0004 | · | · | · |
| DSV3 + MuonH gate | 0.0009 | · | · | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 | 0.0020 | -0.0040 | 0.0018 | 0.0031 |
| DSV3 + AdamW gate + router LR ×0.19 | 0.0045 | 0.0003 | · | · |
| DSV3 + router LR ×0.19 | 0.0073 | 0.0039 | · | · |
| DSV3 去掉 seq aux | 0.0007 | · | · | · |
| DSV3 + MuonH gate | 0.0030 | · | · | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 | 0.0061 | 0.0020 | 0.0076 | 0.0057 |
| DSV3 + AdamW gate + router LR ×0.19 | 0.0098 | 0.0093 | · | · |
| DSV3 + router LR ×0.19 | 0.0152 | 0.0148 | · | · |
| DSV3 去掉 seq aux | 0.0017 | · | · | · |
| DSV3 + MuonH gate | 0.0107 | · | · | · |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 | 0.0052 | -0.0023 | 0.0019 | 0.0014 |
| DSV3 + AdamW gate + router LR ×0.19 | 0.0075 | 0.0030 | · | · |
| DSV3 + router LR ×0.19 | 0.0095 | 0.0032 | · | · |
| DSV3 去掉 seq aux | 0.0017 | · | · | · |
| DSV3 + MuonH gate | 0.0055 | · | · | · |

LR 检查：换成 DSV3 router 后现用 LR 还是不是最优（q0，overall_tsqw；只扫整体 LR，不是新实验组）。格子读法同 LR 网格：大数字 = 抛物线顶点 m*，鼠标移到格子上看曲线；纵轴 = 相对现用 LR（3 个 seed 平均）的 loss 差

| LR 检查（q0） | LR 扫描 | 读法 | 结论 |
|---|---|---|---|
| S：MuonH + DSV3 router | A 的 LR ×0.7 / ×1 / ×1.4（横轴 = ArchScale 原版的倍数） · 1.28× · η* = 0.0172 (1× = 0.0134) · -0.0002 vs 现用 LR（3 seed 平均） · 5 个点（3 个 seed） | 最优 1.28×（ArchScale 原版），现用新公式 = 1.22×：最优点是现用 LR 的 1.05 倍，在最优点 loss 只比现用低 0.0002，现用 LR 接近最优。 | 不用改 LR：换成 DSV3 后，现用新公式仍接近最优（只差 5%，loss 差 0.0002，在噪声内）。只测了 q0，大 rung 没验证。 |
| router LR：MuonH + DSV3 router | 只改 gate 的 LR：×0.19 / ×0.5 / ×1 / ×2（横轴 = 主体 LR 的倍数，×1 = A） · 0.75× · η* = 0.0123 (1× = 0.0164) · -0.0007 vs 现用 LR（3 seed 平均） · 8 个点（3 个 seed） | 最优 router LR ≈ 主体 LR 的 0.75 倍；现用 ×1 时 loss 比最优高 0.0007。×1 和 ×0.19 各 3 个 seed，其余 1 个 seed（Runlong 10-29 加的）。 | router LR 保持 ×1：最优约 ×0.75，×1 只差 0.0007，在噪声内；降到 ×0.19 反而变差。只测了 q0。 |

**LR 扫描点：S：MuonH + DSV3 router / LR 扫描**（格子：A 的 LR ×0.7 / ×1 / ×1.4（横轴 = ArchScale 原版的倍数） · 1.28× · η* = 0.0172 (1× = 0.0134) · -0.0002 vs 现用 LR（3 seed 平均） · 5 个点（3 个 seed））

| 横轴 | overall_tsqw |
|---|---|
| q0 · 1.22356× (η = 0.01640) · seed 3 | +0.0008 vs 现用 LR（3 seed 平均） |
| q0 · 1.22356× (η = 0.01640) · seed 2 | +0.0015 vs 现用 LR（3 seed 平均） |
| q0 · 0.856494× (η = 0.01148) · seed 1 | +0.0112 vs 现用 LR（3 seed 平均） |
| q0 · 1.22356× (η = 0.01640) · seed 1 | -0.0023 vs 现用 LR（3 seed 平均） |
| q0 · 1.71224× (η = 0.02295) · seed 1 | +0.0055 vs 现用 LR（3 seed 平均） |

**LR 扫描点：router LR：MuonH + DSV3 router / LR 扫描**（格子：只改 gate 的 LR：×0.19 / ×0.5 / ×1 / ×2（横轴 = 主体 LR 的倍数，×1 = A） · 0.75× · η* = 0.0123 (1× = 0.0164) · -0.0007 vs 现用 LR（3 seed 平均） · 8 个点（3 个 seed））

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.19× (η = 0.00312) · seed 3 | +0.0064 vs 现用 LR（3 seed 平均） |
| q0 · 1× (η = 0.01640) · seed 3 | +0.0008 vs 现用 LR（3 seed 平均） |
| q0 · 0.19× (η = 0.00312) · seed 2 | +0.0048 vs 现用 LR（3 seed 平均） |
| q0 · 1× (η = 0.01640) · seed 2 | +0.0015 vs 现用 LR（3 seed 平均） |
| q0 · 0.19× (η = 0.00312) · seed 1 | +0.0040 vs 现用 LR（3 seed 平均） |
| q0 · 0.5× (η = 0.00820) · seed 1 | -0.0015 vs 现用 LR（3 seed 平均） |
| q0 · 1× (η = 0.01640) · seed 1 | -0.0023 vs 现用 LR（3 seed 平均） |
| q0 · 2× (η = 0.03280) · seed 1 | +0.0016 vs 现用 LR（3 seed 平均） |

#### router 健康统计

健康状态取自 Boxiang 的 router 监测（DECISIONS 10-26 19:1x–19:2x）：DSV3 在 q1–q3 上 expert bias 涨到 3–5（预设上限 1）、logit 失控到 60–87，负载均衡全靠 bias 撑——按预设规则不能直接采用；DSV3 + AdamW gate + router LR ×0.19 约 10% 的选中 expert 分数卡在 1 附近、bias 超过 1、logit 持续增大；DSV3 + router LR ×0.19 健康。两种病态原因不同：DSV3 的 gate 在 router LR ×1 下自己学不会均衡，bias 越涨越大，router LR 降到 ×0.19 就健康了；两个 ×0.19 的组 router LR 相同，只有用 AdamW gate 的那组把选中的 expert 分数卡在 1，所以“卡死”来自 AdamW gate 本身（DECISIONS 10-26 17:29）。

来自 Boxiang 的 router 监测 `router_health.py`（每 100 步一次）的汇总行，覆盖所有层。每个 rung 一张图，横轴 = 训练步数，每组一条线；上方按钮切换指标，鼠标悬停看各组数值。MUONH_FIT 的 q2 / q3 没有开监测，所以没有这条线。

**〔视图：MaxVio（层平均）〕**

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|---|---|
| q0 · step ~187 | 1.42 | 2.37 | 2.08 | 1.5 | 4.1 | 1.7 |
| q0 · step ~562 | 1.15 | 1.02 | 1.01 | 0.29 | 1.34 | 0.816 |
| q0 · step ~937 | 1.65 | 0.959 | 0.93 | 0.267 | 1.69 | 1.19 |
| q0 · step ~1,312 | 1.57 | 1.02 | 1.15 | 0.273 | 1.22 | 0.761 |
| q0 · step ~1,687 | 1.59 | 1.04 | 0.975 | 0.277 | 1.29 | 0.85 |
| q0 · step ~2,062 | 1.57 | 1.01 | 0.948 | 0.227 | 1.14 | 0.406 |
| q0 · step ~2,625 | 1.68 | 0.618 | 0.957 | 0.242 | 0.816 | 0.269 |
| q0 · step ~3,000 | 1.57 | 0.516 | 0.7 | 0.193 | 1.07 | 0.334 |
| q0 · step ~3,375 | 1.62 | 0.617 | 0.634 | 0.209 | 0.905 | 0.201 |
| q0 · step ~3,750 | 1.72 | 0.307 | 0.715 | 0.15 | 0.897 | 0.178 |
| q0 · step ~4,125 | 1.55 | 0.262 | 0.642 | 0.185 | 0.742 | 0.194 |
| q0 · step ~4,500 | 1.61 | 0.172 | 0.684 | 0.134 | 0.65 | 0.136 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|---|---|
| q1 · step ~608 | 0.831 | 0.932 | 0.955 | 0.29 |
| q1 · step ~1,825 | 1.27 | 0.851 | 0.86 | 0.236 |
| q1 · step ~3,041 | 1.38 | 0.79 | 0.949 | 0.174 |
| q1 · step ~4,258 | 1.34 | 0.885 | 1.17 | 0.211 |
| q1 · step ~5,475 | 1.46 | 0.67 | 0.92 | 0.231 |
| q1 · step ~6,691 | 1.44 | 0.597 | 0.914 | 0.164 |
| q1 · step ~8,516 | 1.36 | 0.625 | 0.696 | 0.195 |
| q1 · step ~9,733 | 1.23 | 0.565 | 0.751 | 0.202 |
| q1 · step ~10,950 | 1.18 | 0.408 | 0.78 | 0.18 |
| q1 · step ~12,166 | 1.1 | 0.289 | 0.765 | 0.165 |
| q1 · step ~13,383 | 1.07 | 0.204 | 0.631 | 0.136 |
| q1 · step ~14,600 | 1.11 | 0.175 | 0.68 | 0.155 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q2 · step ~1,412 | 0.632 |
| q2 · step ~4,237 | 0.661 |
| q2 · step ~7,062 | 0.767 |
| q2 · step ~9,887 | 0.686 |
| q2 · step ~12,712 | 0.679 |
| q2 · step ~15,537 | 0.621 |
| q2 · step ~19,775 | 0.46 |
| q2 · step ~22,600 | 0.411 |
| q2 · step ~25,425 | 0.363 |
| q2 · step ~28,250 | 0.303 |
| q2 · step ~31,075 | 0.193 |
| q2 · step ~33,900 | 0.171 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q3 · step ~2,712 | 0.596 |
| q3 · step ~8,137 | 0.541 |
| q3 · step ~13,562 | 0.61 |
| q3 · step ~18,987 | 0.576 |
| q3 · step ~24,412 | 0.534 |
| q3 · step ~29,837 | 0.493 |
| q3 · step ~37,975 | 0.527 |
| q3 · step ~43,400 | 0.456 |
| q3 · step ~48,825 | 0.424 |
| q3 · step ~54,250 | 0.312 |
| q3 · step ~59,675 | 0.232 |
| q3 · step ~65,100 | 0.153 |

（共 24 个点，均匀取 12 个，含首尾）

每层：一整个训练 step（所有 micro-batch、所有 rank）里分到 token 最多的 expert ÷ 平均值 − 1（DeepSeek-V3 的 MaxVio，0 = 完全均衡）；这里是所有层的平均。

**〔视图：MaxVio（最差层）〕**

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|---|---|
| q0 · step ~187 | 2.37 | 3.75 | 4.74 | 1.97 | 7.61 | 3.21 |
| q0 · step ~562 | 2.43 | 6.09 | 5.61 | 0.592 | 6.88 | 5.41 |
| q0 · step ~937 | 3.67 | 4.39 | 5.17 | 0.684 | 10.7 | 6.22 |
| q0 · step ~1,312 | 4.2 | 5.95 | 5.88 | 0.768 | 7.7 | 5.54 |
| q0 · step ~1,687 | 4.3 | 6.04 | 4.88 | 0.624 | 8.64 | 6.83 |
| q0 · step ~2,062 | 4.36 | 5.47 | 4.83 | 0.744 | 7.18 | 1.96 |
| q0 · step ~2,625 | 4.47 | 3.55 | 3.39 | 0.87 | 4.81 | 0.422 |
| q0 · step ~3,000 | 4.45 | 2.48 | 2.59 | 0.306 | 7.48 | 1.61 |
| q0 · step ~3,375 | 4.26 | 3.45 | 2.27 | 0.417 | 5.98 | 0.311 |
| q0 · step ~3,750 | 4.19 | 0.99 | 2.58 | 0.247 | 5.95 | 0.225 |
| q0 · step ~4,125 | 3.88 | 0.886 | 2.39 | 0.506 | 5.07 | 0.311 |
| q0 · step ~4,500 | 3.94 | 0.687 | 2.68 | 0.481 | 4.19 | 0.338 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|---|---|
| q1 · step ~608 | 1.37 | 6.48 | 5.75 | 0.517 |
| q1 · step ~1,825 | 4.12 | 4.78 | 3.91 | 0.393 |
| q1 · step ~3,041 | 5.08 | 5.6 | 2.8 | 0.271 |
| q1 · step ~4,258 | 5.31 | 6.56 | 3.7 | 0.58 |
| q1 · step ~5,475 | 5.63 | 3.69 | 2.3 | 0.364 |
| q1 · step ~6,691 | 5.27 | 3.42 | 3.99 | 0.477 |
| q1 · step ~8,516 | 4.97 | 4.01 | 2.37 | 0.386 |
| q1 · step ~9,733 | 4.29 | 3.07 | 3.85 | 0.297 |
| q1 · step ~10,950 | 4.14 | 1.98 | 2.54 | 0.272 |
| q1 · step ~12,166 | 3.66 | 0.77 | 3.77 | 0.216 |
| q1 · step ~13,383 | 3.35 | 0.302 | 2.43 | 0.184 |
| q1 · step ~14,600 | 3.3 | 0.42 | 3.57 | 0.269 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q2 · step ~1,412 | 4.49 |
| q2 · step ~4,237 | 5.55 |
| q2 · step ~7,062 | 4.51 |
| q2 · step ~9,887 | 4.84 |
| q2 · step ~12,712 | 3.66 |
| q2 · step ~15,537 | 3.76 |
| q2 · step ~19,775 | 2.32 |
| q2 · step ~22,600 | 1.46 |
| q2 · step ~25,425 | 1.47 |
| q2 · step ~28,250 | 0.593 |
| q2 · step ~31,075 | 0.376 |
| q2 · step ~33,900 | 0.445 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q3 · step ~2,712 | 4.72 |
| q3 · step ~8,137 | 4.21 |
| q3 · step ~13,562 | 4.43 |
| q3 · step ~18,987 | 3.75 |
| q3 · step ~24,412 | 2.09 |
| q3 · step ~29,837 | 1.67 |
| q3 · step ~37,975 | 2.41 |
| q3 · step ~43,400 | 1.63 |
| q3 · step ~48,825 | 2.27 |
| q3 · step ~54,250 | 0.879 |
| q3 · step ~59,675 | 0.446 |
| q3 · step ~65,100 | 0.307 |

（共 24 个点，均匀取 12 个，含首尾）

同上，取最不均衡的那一层。

**〔视图：dead expert (%)〕**

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|---|---|
| q0 · step ~187 | 1.04% | 4.3% | 3.39% | 0.26% | 17.4% | 1.82% |
| q0 · step ~562 | 0% | 0.846% | 0.846% | 0% | 1.56% | 0% |
| q0 · step ~937 | 0.0651% | 0.521% | 0.13% | 0% | 2.02% | 0.26% |
| q0 · step ~1,312 | 0.0651% | 0.326% | 0.195% | 0% | 2.41% | 0.13% |
| q0 · step ~1,687 | 0.13% | 0.326% | 0.391% | 0% | 2.86% | 0.26% |
| q0 · step ~2,062 | 0.0651% | 0.26% | 0.0651% | 0% | 1.69% | 0.0651% |
| q0 · step ~2,625 | 0.0651% | 0.195% | 0.13% | 0% | 1.04% | 0.0651% |
| q0 · step ~3,000 | 0.0651% | 0.26% | 0.13% | 0% | 1.76% | 0% |
| q0 · step ~3,375 | 0.0651% | 0% | 0.0651% | 0% | 1.17% | 0% |
| q0 · step ~3,750 | 0.0651% | 0% | 0.195% | 0% | 1.17% | 0% |
| q0 · step ~4,125 | 0.0651% | 0% | 0.13% | 0% | 1.11% | 0% |
| q0 · step ~4,500 | 0.0651% | 0% | 0.13% | 0% | 0.846% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|---|---|
| q1 · step ~608 | 0% | 0.26% | 0.391% | 0% |
| q1 · step ~1,825 | 0.0434% | 0.174% | 0.13% | 0% |
| q1 · step ~3,041 | 0.0434% | 0.174% | 0% | 0% |
| q1 · step ~4,258 | 0.0868% | 0.13% | 0.0434% | 0% |
| q1 · step ~5,475 | 0.0868% | 0.0868% | 0.217% | 0% |
| q1 · step ~6,691 | 0.0434% | 0.0868% | 0.13% | 0% |
| q1 · step ~8,516 | 0.0434% | 0.0868% | 0.0868% | 0% |
| q1 · step ~9,733 | 0.0434% | 0.0434% | 0.0868% | 0% |
| q1 · step ~10,950 | 0.0434% | 0% | 0.0868% | 0% |
| q1 · step ~12,166 | 0.0434% | 0% | 0.174% | 0% |
| q1 · step ~13,383 | 0.0434% | 0% | 0.13% | 0% |
| q1 · step ~14,600 | 0.0434% | 0% | 0.174% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q2 · step ~1,412 | 0.0977% |
| q2 · step ~4,237 | 0.163% |
| q2 · step ~7,062 | 0.13% |
| q2 · step ~9,887 | 0.0326% |
| q2 · step ~12,712 | 0.0651% |
| q2 · step ~15,537 | 0% |
| q2 · step ~19,775 | 0% |
| q2 · step ~22,600 | 0% |
| q2 · step ~25,425 | 0% |
| q2 · step ~28,250 | 0% |
| q2 · step ~31,075 | 0% |
| q2 · step ~33,900 | 0% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q3 · step ~2,712 | 0.104% |
| q3 · step ~8,137 | 0.13% |
| q3 · step ~13,562 | 0.0521% |
| q3 · step ~18,987 | 0.026% |
| q3 · step ~24,412 | 0% |
| q3 · step ~29,837 | 0.026% |
| q3 · step ~37,975 | 0% |
| q3 · step ~43,400 | 0% |
| q3 · step ~48,825 | 0% |
| q3 · step ~54,250 | 0% |
| q3 · step ~59,675 | 0% |
| q3 · step ~65,100 | 0% |

（共 24 个点，均匀取 12 个，含首尾）

分到的 token 不到平均值 10% 的 expert 数，占（层数 × 128）的百分比。

**〔视图：|bias| 最大〕**

| 横轴 | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|---|
| q0 · step ~187 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 |
| q0 · step ~562 | 0.214 | 0.2 | 0.222 | 0.26 | 0.332 |
| q0 · step ~937 | 0.296 | 0.254 | 0.218 | 0.292 | 0.288 |
| q0 · step ~1,312 | 0.376 | 0.34 | 0.212 | 0.452 | 0.322 |
| q0 · step ~1,687 | 0.456 | 0.408 | 0.208 | 0.58 | 0.368 |
| q0 · step ~2,062 | 0.568 | 0.52 | 0.218 | 0.764 | 0.432 |
| q0 · step ~2,625 | 0.714 | 0.684 | 0.239 | 0.99 | 0.502 |
| q0 · step ~3,000 | 0.794 | 0.754 | 0.251 | 1.1 | 0.514 |
| q0 · step ~3,375 | 0.872 | 0.832 | 0.27 | 1.25 | 0.54 |
| q0 · step ~3,750 | 0.92 | 0.908 | 0.286 | 1.4 | 0.544 |
| q0 · step ~4,125 | 0.952 | 0.992 | 0.3 | 1.55 | 0.556 |
| q0 · step ~4,500 | 0.99 | 1.1 | 0.312 | 1.7 | 0.568 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|---|
| q1 · step ~608 | 0.222 | 0.24 | 0.214 |
| q1 · step ~1,825 | 0.561 | 0.508 | 0.146 |
| q1 · step ~3,041 | 0.946 | 0.78 | 0.195 |
| q1 · step ~4,258 | 1.32 | 1 | 0.253 |
| q1 · step ~5,475 | 1.69 | 1.18 | 0.299 |
| q1 · step ~6,691 | 2.04 | 1.34 | 0.346 |
| q1 · step ~8,516 | 2.53 | 1.72 | 0.402 |
| q1 · step ~9,733 | 2.8 | 2.04 | 0.436 |
| q1 · step ~10,950 | 3.01 | 2.38 | 0.47 |
| q1 · step ~12,166 | 3.11 | 2.72 | 0.502 |
| q1 · step ~13,383 | 3.16 | 3.1 | 0.528 |
| q1 · step ~14,600 | 3.22 | 3.54 | 0.554 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q2 · step ~1,412 | 0.432 |
| q2 · step ~4,237 | 1.27 |
| q2 · step ~7,062 | 2.12 |
| q2 · step ~9,887 | 2.92 |
| q2 · step ~12,712 | 3.66 |
| q2 · step ~15,537 | 4.27 |
| q2 · step ~19,775 | 4.97 |
| q2 · step ~22,600 | 5.3 |
| q2 · step ~25,425 | 5.54 |
| q2 · step ~28,250 | 5.67 |
| q2 · step ~31,075 | 5.75 |
| q2 · step ~33,900 | 5.87 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q3 · step ~2,712 | 0.79 |
| q3 · step ~8,137 | 2.52 |
| q3 · step ~13,562 | 4.08 |
| q3 · step ~18,987 | 5.58 |
| q3 · step ~24,412 | 6.92 |
| q3 · step ~29,837 | 8.06 |
| q3 · step ~37,975 | 9.54 |
| q3 · step ~43,400 | 10.4 |
| q3 · step ~48,825 | 11.1 |
| q3 · step ~54,250 | 11.6 |
| q3 · step ~59,675 | 11.9 |
| q3 · step ~65,100 | 12 |

（共 24 个点，均匀取 12 个，含首尾）

DSV3 每个 expert 的 bias 在所有层里的最大绝对值；红色虚线 = Boxiang 预设的健康上限 1。注意 top-8 选择只看同一层 bias 之间的差，所有 expert 一起抬高并不改变路由（例如 A 的 q3 第 0 层 bias 在 +11.2 到 +11.7 之间）。softmax 没有 bias。

**〔视图：logit 饱和 (%)〕**

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|---|---|
| q0 · step ~187 | 0.19% | 0.12% | 15.8% | 0% | 0.13% | 0.03% |
| q0 · step ~562 | 2.97% | 41.2% | 77.1% | 19.2% | 48.4% | 11% |
| q0 · step ~937 | 11.1% | 40.9% | 79.2% | 33% | 44.8% | 19.9% |
| q0 · step ~1,312 | 17% | 41.9% | 80.3% | 37.7% | 51.3% | 23.6% |
| q0 · step ~1,687 | 23.1% | 45.1% | 80.8% | 44.1% | 54.8% | 28.2% |
| q0 · step ~2,062 | 28.3% | 49.7% | 80.8% | 49.9% | 57.1% | 31.9% |
| q0 · step ~2,625 | 26.3% | 46.8% | 77.9% | 49% | 58.2% | 33.8% |
| q0 · step ~3,000 | 30.7% | 50.2% | 78.3% | 52.6% | 59.1% | 37.2% |
| q0 · step ~3,375 | 29.8% | 47.4% | 76.2% | 50.4% | 60.7% | 36.7% |
| q0 · step ~3,750 | 41.6% | 48.8% | 75% | 51.6% | 59% | 36.3% |
| q0 · step ~4,125 | 34.7% | 51.9% | 75.9% | 54.6% | 61.4% | 40.5% |
| q0 · step ~4,500 | 36.8% | 48.9% | 73.3% | 52.6% | 63.1% | 38.6% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|---|---|
| q1 · step ~608 | 3.08% | 48.2% | 74.8% | 27.6% |
| q1 · step ~1,825 | 42.8% | 57.4% | 83.3% | 56.1% |
| q1 · step ~3,041 | 56.8% | 56.6% | 83.1% | 58.3% |
| q1 · step ~4,258 | 42.8% | 54.2% | 81.6% | 56.1% |
| q1 · step ~5,475 | 41.9% | 55.2% | 81.1% | 58.9% |
| q1 · step ~6,691 | 34.9% | 57.8% | 81.9% | 61% |
| q1 · step ~8,516 | 35.9% | 57.1% | 79.1% | 61.4% |
| q1 · step ~9,733 | 36.3% | 47.8% | 72.3% | 52.8% |
| q1 · step ~10,950 | 36.8% | 49.5% | 71.5% | 55% |
| q1 · step ~12,166 | 39.4% | 53% | 72.2% | 59.2% |
| q1 · step ~13,383 | 37.1% | 52.4% | 69.4% | 59.1% |
| q1 · step ~14,600 | 44.1% | 50.3% | 66.2% | 58.3% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q2 · step ~1,412 | 61.8% |
| q2 · step ~4,237 | 59.2% |
| q2 · step ~7,062 | 61.4% |
| q2 · step ~9,887 | 62.8% |
| q2 · step ~12,712 | 61.9% |
| q2 · step ~15,537 | 57.4% |
| q2 · step ~19,775 | 54.4% |
| q2 · step ~22,600 | 52% |
| q2 · step ~25,425 | 46.8% |
| q2 · step ~28,250 | 40.7% |
| q2 · step ~31,075 | 42.5% |
| q2 · step ~33,900 | 42.8% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q3 · step ~2,712 | 65.1% |
| q3 · step ~8,137 | 67.6% |
| q3 · step ~13,562 | 65% |
| q3 · step ~18,987 | 60.2% |
| q3 · step ~24,412 | 54.5% |
| q3 · step ~29,837 | 56.2% |
| q3 · step ~37,975 | 44.2% |
| q3 · step ~43,400 | 51.6% |
| q3 · step ~48,825 | 41.5% |
| q3 · step ~54,250 | 37.6% |
| q3 · step ~59,675 | 32.7% |
| q3 · step ~65,100 | 36.8% |

（共 24 个点，均匀取 12 个，含首尾）

router logit |z| > 4 的比例（各层平均；只看 rank 0 的第一个 micro-batch）。包括 z < −4（明确拒绝某个 expert，正常）。

**〔视图：z > +4 (%)〕**

| 横轴 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|
| q0 · step ~187 | 13.5% | 0% | 0.02% | 0.03% |
| q0 · step ~562 | 0.37% | 0% | 0.01% | 0.05% |
| q0 · step ~937 | 0.58% | 0.01% | 0.02% | 0.05% |
| q0 · step ~1,312 | 0.6% | 0.01% | 0.03% | 0.07% |
| q0 · step ~1,687 | 0.64% | 0.02% | 0.04% | 0.07% |
| q0 · step ~2,062 | 0.51% | 0.01% | 0.03% | 0.05% |
| q0 · step ~2,625 | 0.66% | 0.03% | 0.07% | 0.09% |
| q0 · step ~3,000 | 0.48% | 0.03% | 0.06% | 0.08% |
| q0 · step ~3,375 | 0.64% | 0.04% | 0.08% | 0.11% |
| q0 · step ~3,750 | 0.5% | 0.03% | 0.06% | 0.08% |
| q0 · step ~4,125 | 0.45% | 0.04% | 0.07% | 0.09% |
| q0 · step ~4,500 | 0.55% | 0.05% | 0.1% | 0.12% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|
| q1 · step ~608 | 0.57% | 0.01% |
| q1 · step ~1,825 | 0.79% | 0.04% |
| q1 · step ~3,041 | 1.02% | 0.08% |
| q1 · step ~4,258 | 1.18% | 0.12% |
| q1 · step ~5,475 | 1.17% | 0.12% |
| q1 · step ~6,691 | 1.14% | 0.13% |
| q1 · step ~8,516 | 1.03% | 0.15% |
| q1 · step ~9,733 | 1.16% | 0.19% |
| q1 · step ~10,950 | 0.97% | 0.16% |
| q1 · step ~12,166 | 0.84% | 0.15% |
| q1 · step ~13,383 | 0.77% | 0.17% |
| q1 · step ~14,600 | 0.68% | 0.14% |

（共 24 个点，均匀取 12 个，含首尾）

z > +4 的比例：分数被钉在 1，选中的 expert 之间失去区分度（坏）；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔视图：top-8 pinned (%)〕**

| 横轴 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|
| q0 · step ~187 | 59.7% | 0% | 0.38% | 0.46% |
| q0 · step ~562 | 5.92% | 0.03% | 0.08% | 0.78% |
| q0 · step ~937 | 9.27% | 0.15% | 0.35% | 0.78% |
| q0 · step ~1,312 | 9.54% | 0.22% | 0.48% | 1.19% |
| q0 · step ~1,687 | 10.3% | 0.29% | 0.71% | 1.09% |
| q0 · step ~2,062 | 8.22% | 0.21% | 0.51% | 0.87% |
| q0 · step ~2,625 | 10.6% | 0.49% | 1.07% | 1.49% |
| q0 · step ~3,000 | 7.67% | 0.55% | 0.89% | 1.32% |
| q0 · step ~3,375 | 10.2% | 0.58% | 1.32% | 1.73% |
| q0 · step ~3,750 | 7.99% | 0.46% | 0.92% | 1.25% |
| q0 · step ~4,125 | 7.21% | 0.56% | 1.15% | 1.48% |
| q0 · step ~4,500 | 8.87% | 0.77% | 1.53% | 1.91% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|
| q1 · step ~608 | 9.06% | 0.11% |
| q1 · step ~1,825 | 12.6% | 0.62% |
| q1 · step ~3,041 | 16.3% | 1.21% |
| q1 · step ~4,258 | 18.9% | 1.93% |
| q1 · step ~5,475 | 18.7% | 1.85% |
| q1 · step ~6,691 | 18.2% | 2.02% |
| q1 · step ~8,516 | 16.5% | 2.42% |
| q1 · step ~9,733 | 18.5% | 2.99% |
| q1 · step ~10,950 | 15.5% | 2.55% |
| q1 · step ~12,166 | 13.4% | 2.43% |
| q1 · step ~13,383 | 12.3% | 2.73% |
| q1 · step ~14,600 | 10.9% | 2.19% |

（共 24 个点，均匀取 12 个，含首尾）

选中的 8 个 expert 里分数卡在 1 附近的比例；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔视图：最大 |logit|〕**

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|---|---|
| q0 · step ~187 | 7.86 | 6.99 | 16 | 4.47 | 6.25 | 6.21 |
| q0 · step ~562 | 12.8 | 12.4 | 27.9 | 9.55 | 12.3 | 10.5 |
| q0 · step ~937 | 14.3 | 12.7 | 34 | 10.5 | 13.3 | 20 |
| q0 · step ~1,312 | 15.3 | 14.2 | 36.5 | 12.6 | 14.6 | 15.3 |
| q0 · step ~1,687 | 16.6 | 19.9 | 37.7 | 14.3 | 15.6 | 27.9 |
| q0 · step ~2,062 | 15.9 | 20.6 | 40.4 | 14.1 | 15.4 | 14.9 |
| q0 · step ~2,625 | 22.2 | 21 | 48.3 | 13.9 | 19.3 | 14.8 |
| q0 · step ~3,000 | 17.1 | 23.4 | 47.1 | 14.3 | 19 | 21.9 |
| q0 · step ~3,375 | 19 | 25.2 | 47.8 | 14.8 | 22.2 | 17.6 |
| q0 · step ~3,750 | 23.7 | 25.4 | 46.7 | 14.6 | 21.6 | 16.9 |
| q0 · step ~4,125 | 21.4 | 28.8 | 48.4 | 14.9 | 20.6 | 18 |
| q0 · step ~4,500 | 20.2 | 26.3 | 53.6 | 15.2 | 25.9 | 18.6 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|---|---|
| q1 · step ~608 | 13.5 | 16.4 | 30.6 | 10.4 |
| q1 · step ~1,825 | 17.7 | 20.6 | 47.5 | 13.8 |
| q1 · step ~3,041 | 17.9 | 25.5 | 68.8 | 16.9 |
| q1 · step ~4,258 | 19.7 | 32.2 | 96.6 | 19.8 |
| q1 · step ~5,475 | 20.6 | 49 | 119 | 23.6 |
| q1 · step ~6,691 | 26.2 | 56.9 | 127 | 23.1 |
| q1 · step ~8,516 | 26.2 | 73.1 | 131 | 30.1 |
| q1 · step ~9,733 | 30.4 | 89.1 | 139 | 28.9 |
| q1 · step ~10,950 | 31.3 | 89.8 | 146 | 30.5 |
| q1 · step ~12,166 | 36.8 | 92.4 | 152 | 28.8 |
| q1 · step ~13,383 | 40.8 | 100 | 138 | 32.9 |
| q1 · step ~14,600 | 35.3 | 99.9 | 153 | 29 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q2 · step ~1,412 | 19.1 |
| q2 · step ~4,237 | 28.2 |
| q2 · step ~7,062 | 38.1 |
| q2 · step ~9,887 | 49.5 |
| q2 · step ~12,712 | 64.8 |
| q2 · step ~15,537 | 78.4 |
| q2 · step ~19,775 | 91.3 |
| q2 · step ~22,600 | 103 |
| q2 · step ~25,425 | 120 |
| q2 · step ~28,250 | 123 |
| q2 · step ~31,075 | 132 |
| q2 · step ~33,900 | 146 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q3 · step ~2,712 | 25.7 |
| q3 · step ~8,137 | 46.3 |
| q3 · step ~13,562 | 59.5 |
| q3 · step ~18,987 | 80.1 |
| q3 · step ~24,412 | 115 |
| q3 · step ~29,837 | 114 |
| q3 · step ~37,975 | 145 |
| q3 · step ~43,400 | 149 |
| q3 · step ~48,825 | 156 |
| q3 · step ~54,250 | 179 |
| q3 · step ~59,675 | 187 |
| q3 · step ~65,100 | 184 |

（共 24 个点，均匀取 12 个，含首尾）

所有层里最大的 |logit|（rank 0 的第一个 micro-batch）。

**〔视图：gate 更新幅度〕**

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 | DSV3 去掉 seq aux | DSV3 + MuonH gate |
|---|---|---|---|---|---|---|
| q0 · step ~187 | 0.016 | 0.0161 | 0.0171 | 0.0037 | 0.0159 | 0.0159 |
| q0 · step ~562 | 0.0148 | 0.0145 | 0.0106 | 0.0035 | 0.0145 | 0.0145 |
| q0 · step ~937 | 0.0134 | 0.0132 | 0.0094 | 0.0033 | 0.0131 | 0.0132 |
| q0 · step ~1,312 | 0.012 | 0.0119 | 0.0089 | 0.0031 | 0.0119 | 0.0119 |
| q0 · step ~1,687 | 0.011 | 0.0109 | 0.0082 | 0.0029 | 0.0108 | 0.0109 |
| q0 · step ~2,062 | 0.0096 | 0.0096 | 0.0076 | 0.0026 | 0.0095 | 0.0095 |
| q0 · step ~2,625 | 0.0076 | 0.0075 | 0.0065 | 0.0023 | 0.0075 | 0.0075 |
| q0 · step ~3,000 | 0.0065 | 0.0065 | 0.0059 | 0.0021 | 0.0065 | 0.0065 |
| q0 · step ~3,375 | 0.0052 | 0.0052 | 0.005 | 0.0018 | 0.0052 | 0.0052 |
| q0 · step ~3,750 | 0.004 | 0.004 | 0.004 | 0.0015 | 0.004 | 0.004 |
| q0 · step ~4,125 | 0.0028 | 0.0027 | 0.0028 | 0.0011 | 0.0027 | 0.0027 |
| q0 · step ~4,500 | 0.0013 | 0.0013 | 0.0013 | 0.0006 | 0.0013 | 0.0013 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | softmax（MUONH_FIT） | DSV3 | DSV3 + AdamW gate + router LR ×0.19 | DSV3 + router LR ×0.19 |
|---|---|---|---|---|
| q1 · step ~608 | 0.0111 | 0.011 | 0.0103 | 0.0029 |
| q1 · step ~1,825 | 0.0102 | 0.0102 | 0.0088 | 0.0028 |
| q1 · step ~3,041 | 0.0093 | 0.0093 | 0.0081 | 0.0026 |
| q1 · step ~4,258 | 0.0084 | 0.0084 | 0.0075 | 0.0024 |
| q1 · step ~5,475 | 0.0076 | 0.0075 | 0.007 | 0.0023 |
| q1 · step ~6,691 | 0.0067 | 0.0067 | 0.0064 | 0.0021 |
| q1 · step ~8,516 | 0.0053 | 0.0053 | 0.0055 | 0.0018 |
| q1 · step ~9,733 | 0.0045 | 0.0045 | 0.0049 | 0.0016 |
| q1 · step ~10,950 | 0.0037 | 0.0037 | 0.0041 | 0.0014 |
| q1 · step ~12,166 | 0.003 | 0.0029 | 0.0033 | 0.0012 |
| q1 · step ~13,383 | 0.0021 | 0.0021 | 0.0023 | 0.0009 |
| q1 · step ~14,600 | 0.0008 | 0.0008 | 0.0009 | 0.0004 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q2 · step ~1,412 | 0.0086 |
| q2 · step ~4,237 | 0.0079 |
| q2 · step ~7,062 | 0.0073 |
| q2 · step ~9,887 | 0.0066 |
| q2 · step ~12,712 | 0.0059 |
| q2 · step ~15,537 | 0.0052 |
| q2 · step ~19,775 | 0.0043 |
| q2 · step ~22,600 | 0.0036 |
| q2 · step ~25,425 | 0.0029 |
| q2 · step ~28,250 | 0.0023 |
| q2 · step ~31,075 | 0.0016 |
| q2 · step ~33,900 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 |
|---|---|
| q3 · step ~2,712 | 0.0071 |
| q3 · step ~8,137 | 0.0066 |
| q3 · step ~13,562 | 0.006 |
| q3 · step ~18,987 | 0.0055 |
| q3 · step ~24,412 | 0.0049 |
| q3 · step ~29,837 | 0.0044 |
| q3 · step ~37,975 | 0.0036 |
| q3 · step ~43,400 | 0.0031 |
| q3 · step ~48,825 | 0.0025 |
| q3 · step ~54,250 | 0.002 |
| q3 · step ~59,675 | 0.0014 |
| q3 · step ~65,100 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

router 权重这一步的变化量 ÷ 权重大小，各层平均（Boxiang 只作参考，不作判据）。

### Router 负熵均衡 (phi balancing)

负熵均衡损失：每层对 router 概率做 EMA（η 0.65），得到每个 expert 长期分到的平均概率 m_e（在整个 global batch 上统计，每个 step 更新一次）；损失 = α·E·Σ_e p_e·(log m_e + 1)，p_e = 当前这批 token 给 expert e 的平均概率，括号里那项不传梯度，梯度只走 p_e。效果：长期被用得多的 expert（m_e 大）概率被往下压，用得少的被往上拉，把平均分配推向均匀（熵最大）。它替换原来的负载均衡损失（DSV3 底座的 seq aux 1e-4、softmax 底座的 Switch aux 1e-3）；DSV3 底座的 expert bias 默认保留（标了“去掉 bias”的组除外）。和 aux loss 的区别：统计范围是整个 global batch 再做滑动平均，用的是概率而不是实际分到的 token 数，所以和 micro-batch 大小无关。（源自 arXiv 2605.15403）

#### 全注意力底座：各组 − MUONH_FIT（MuonH，softmax router，CE）

0 线 = **MUONH_FIT**：MuonH，新 LR 公式（fit），纯 CE（不用 KD），128 选 8 MoE，全注意力，原版 softmax router + Switch aux loss 1e-3，gate 用 AdamH、LR ×1。

**〔指标：overall_tsqw〕**

**DSV3 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3（参照） | 0.0023 | -0.0024 | 0.0018 | 0.0017 |
| DSV3 + 负熵 α 1e-6 | -0.0001 | · | · | · |
| DSV3 + 负熵 α 1e-5 | 0.0001 | -0.0034 | -0.0021 | · |
| DSV3 + 负熵 α 1e-4 | 0.0008 | -0.0032 | · | · |
| DSV3 + 负熵 α 1e-3 | 0.0129 | · | · | · |
| DSV3 + 负熵 α 1e-5，去掉 bias | -0.0064 | · | · | · |
| DSV3 + 负熵 α 1e-4，去掉 bias | 0.0016 | · | · | · |

**softmax 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M |
|---|---|
| softmax + 负熵 α 1e-5 | -0.0005 |
| softmax + 负熵 α 1e-4 | 0.0029 |

**〔指标：overall_tw〕**

**DSV3 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3（参照） | 0.0021 | -0.0028 | 0.0019 | 0.0021 |
| DSV3 + 负熵 α 1e-6 | -0.0005 | · | · | · |
| DSV3 + 负熵 α 1e-5 | -0.0000 | -0.0038 | -0.0023 | · |
| DSV3 + 负熵 α 1e-4 | 0.0005 | -0.0033 | · | · |
| DSV3 + 负熵 α 1e-3 | 0.0126 | · | · | · |
| DSV3 + 负熵 α 1e-5，去掉 bias | -0.0067 | · | · | · |
| DSV3 + 负熵 α 1e-4，去掉 bias | 0.0013 | · | · | · |

**softmax 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M |
|---|---|
| softmax + 负熵 α 1e-5 | -0.0001 |
| softmax + 负熵 α 1e-4 | 0.0024 |

**〔指标：overall_macro〕**

**DSV3 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3（参照） | 0.0032 | -0.0024 | 0.0019 | 0.0017 |
| DSV3 + 负熵 α 1e-6 | 0.0011 | · | · | · |
| DSV3 + 负熵 α 1e-5 | 0.0005 | -0.0034 | -0.0015 | · |
| DSV3 + 负熵 α 1e-4 | 0.0017 | -0.0032 | · | · |
| DSV3 + 负熵 α 1e-3 | 0.0136 | · | · | · |
| DSV3 + 负熵 α 1e-5，去掉 bias | -0.0050 | · | · | · |
| DSV3 + 负熵 α 1e-4，去掉 bias | 0.0021 | · | · | · |

**softmax 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M |
|---|---|
| softmax + 负熵 α 1e-5 | -0.0005 |
| softmax + 负熵 α 1e-4 | 0.0038 |

**〔指标：val_v2〕**

**DSV3 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3（参照） | 0.0011 | -0.0023 | 0.0005 | 0.0003 |
| DSV3 + 负熵 α 1e-6 | -0.0007 | · | · | · |
| DSV3 + 负熵 α 1e-5 | -0.0009 | -0.0027 | -0.0015 | · |
| DSV3 + 负熵 α 1e-4 | -0.0000 | -0.0025 | · | · |
| DSV3 + 负熵 α 1e-3 | 0.0102 | · | · | · |
| DSV3 + 负熵 α 1e-5，去掉 bias | -0.0059 | · | · | · |
| DSV3 + 负熵 α 1e-4，去掉 bias | 0.0015 | · | · | · |

**softmax 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M |
|---|---|
| softmax + 负熵 α 1e-5 | -0.0002 |
| softmax + 负熵 α 1e-4 | 0.0026 |

**〔指标：uncheatable〕**

**DSV3 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3（参照） | 0.0020 | -0.0040 | 0.0018 | 0.0031 |
| DSV3 + 负熵 α 1e-6 | -0.0004 | · | · | · |
| DSV3 + 负熵 α 1e-5 | -0.0004 | -0.0050 | -0.0026 | · |
| DSV3 + 负熵 α 1e-4 | 0.0004 | -0.0037 | · | · |
| DSV3 + 负熵 α 1e-3 | 0.0127 | · | · | · |
| DSV3 + 负熵 α 1e-5，去掉 bias | -0.0066 | · | · | · |
| DSV3 + 负熵 α 1e-4，去掉 bias | 0.0015 | · | · | · |

**softmax 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M |
|---|---|
| softmax + 负熵 α 1e-5 | 0.0022 |
| softmax + 负熵 α 1e-4 | 0.0011 |

**〔指标：codefresh〕**

**DSV3 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3（参照） | 0.0061 | 0.0020 | 0.0076 | 0.0057 |
| DSV3 + 负熵 α 1e-6 | 0.0050 | · | · | · |
| DSV3 + 负熵 α 1e-5 | 0.0039 | -0.0027 | -0.0003 | · |
| DSV3 + 负熵 α 1e-4 | 0.0051 | -0.0039 | · | · |
| DSV3 + 负熵 α 1e-3 | 0.0199 | · | · | · |
| DSV3 + 负熵 α 1e-5，去掉 bias | -0.0091 | · | · | · |
| DSV3 + 负熵 α 1e-4，去掉 bias | 0.0036 | · | · | · |

**softmax 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M |
|---|---|
| softmax + 负熵 α 1e-5 | -0.0054 |
| softmax + 负熵 α 1e-4 | 0.0040 |

**〔指标：private_internal〕**

**DSV3 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3（参照） | 0.0052 | -0.0023 | 0.0019 | 0.0014 |
| DSV3 + 负熵 α 1e-6 | 0.0019 | · | · | · |
| DSV3 + 负熵 α 1e-5 | 0.0020 | -0.0031 | 0.0004 | · |
| DSV3 + 负熵 α 1e-4 | 0.0039 | -0.0033 | · | · |
| DSV3 + 负熵 α 1e-3 | 0.0143 | · | · | · |
| DSV3 + 负熵 α 1e-5，去掉 bias | -0.0056 | · | · | · |
| DSV3 + 负熵 α 1e-4，去掉 bias | 0.0037 | · | · | · |

**softmax 底座 + 负熵 − MUONH_FIT（鼠标移到某个 rung 看数值）**

| 线 | q0 · 48M |
|---|---|
| softmax + 负熵 α 1e-5 | 0.0005 |
| softmax + 负熵 α 1e-4 | 0.0027 |

#### SWS 底座：各组 − DSV3 SWS

0 线 = **DSV3 SWS**（MUONH_FIT_DSV3_SWS）：MuonH，新 LR 公式（fit），纯 CE（不用 KD），128 选 8 MoE，DSV3 router（sigmoid 打分 + expert bias + seq aux 1e-4，gate 用 AdamH、LR ×1），SWA（每 6 层 5 层窗口 2048）+ attention sink。

**SWS 底座 + 负熵 − DSV3 SWS（鼠标移到某个 rung 看数值）**

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| 1e-5 去掉 bias | -0.0044 | -0.0065 | -0.0070 | -0.0063 | -0.0050 |
| 1e-4 去掉 bias | 0.0149 | · | · | · | · |
| 1e-5 去掉 bias + 按选中频率统计 | -0.0008 | 0.0000 | · | · | · |
| 1e-5 去掉 EMA | 0.0035 | 0.0017 | -0.0030 | · | · |
| 1e-5 + AdamW gate ×0.19 | 0.0050 | 0.0036 | · | · | · |
| 1e-5 + bias γ 1e-4 | 0.0013 | 0.0033 | · | · | · |
| α 4e-4 | 0.0132 | -0.0001 | · | · | · |
| α 1e-3 | 0.0091 | 0.0020 | · | · | · |
| α 1e-6 | 0.0028 | · | · | · | · |
| α 1e-4 | 0.0022 | 0.0028 | -0.0010 | -0.0019 | · |
| α 1e-5 | -0.0004 | -0.0008 | -0.0025 | -0.0054 | · |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| 1e-5 去掉 bias | -0.0039 | -0.0063 | -0.0068 | -0.0066 | -0.0051 |
| 1e-4 去掉 bias | 0.0164 | · | · | · | · |
| 1e-5 去掉 bias + 按选中频率统计 | -0.0003 | 0.0000 | · | · | · |
| 1e-5 去掉 EMA | 0.0036 | 0.0024 | -0.0029 | · | · |
| 1e-5 + AdamW gate ×0.19 | 0.0053 | 0.0037 | · | · | · |
| 1e-5 + bias γ 1e-4 | 0.0017 | 0.0037 | · | · | · |
| α 4e-4 | 0.0140 | 0.0001 | · | · | · |
| α 1e-3 | 0.0095 | 0.0016 | · | · | · |
| α 1e-6 | 0.0030 | · | · | · | · |
| α 1e-4 | 0.0024 | 0.0033 | -0.0005 | -0.0020 | · |
| α 1e-5 | -0.0001 | -0.0006 | -0.0020 | -0.0060 | · |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| 1e-5 去掉 bias | -0.0049 | -0.0064 | -0.0072 | -0.0060 | -0.0047 |
| 1e-4 去掉 bias | 0.0120 | · | · | · | · |
| 1e-5 去掉 bias + 按选中频率统计 | -0.0018 | -0.0001 | · | · | · |
| 1e-5 去掉 EMA | 0.0034 | 0.0011 | -0.0032 | · | · |
| 1e-5 + AdamW gate ×0.19 | 0.0049 | 0.0036 | · | · | · |
| 1e-5 + bias γ 1e-4 | 0.0010 | 0.0029 | · | · | · |
| α 4e-4 | 0.0115 | 0.0002 | · | · | · |
| α 1e-3 | 0.0081 | 0.0028 | · | · | · |
| α 1e-6 | 0.0032 | · | · | · | · |
| α 1e-4 | 0.0022 | 0.0025 | -0.0016 | -0.0018 | · |
| α 1e-5 | -0.0015 | -0.0007 | -0.0031 | -0.0047 | · |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| 1e-5 去掉 bias | -0.0024 | -0.0042 | -0.0040 | -0.0049 | -0.0038 |
| 1e-4 去掉 bias | 0.0193 | · | · | · | · |
| 1e-5 去掉 bias + 按选中频率统计 | 0.0013 | 0.0007 | · | · | · |
| 1e-5 去掉 EMA | 0.0032 | 0.0010 | -0.0022 | · | · |
| 1e-5 + AdamW gate ×0.19 | 0.0040 | 0.0022 | · | · | · |
| 1e-5 + bias γ 1e-4 | 0.0024 | 0.0039 | · | · | · |
| α 4e-4 | 0.0149 | -0.0003 | · | · | · |
| α 1e-3 | 0.0083 | 0.0019 | · | · | · |
| α 1e-6 | 0.0031 | · | · | · | · |
| α 1e-4 | 0.0014 | 0.0022 | -0.0011 | -0.0011 | · |
| α 1e-5 | 0.0002 | -0.0004 | -0.0019 | -0.0040 | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| 1e-5 去掉 bias | -0.0019 | -0.0058 | -0.0067 | -0.0073 | -0.0051 |
| 1e-4 去掉 bias | 0.0191 | · | · | · | · |
| 1e-5 去掉 bias + 按选中频率统计 | 0.0007 | 0.0001 | · | · | · |
| 1e-5 去掉 EMA | 0.0042 | 0.0045 | -0.0027 | · | · |
| 1e-5 + AdamW gate ×0.19 | 0.0061 | 0.0044 | · | · | · |
| 1e-5 + bias γ 1e-4 | 0.0030 | 0.0052 | · | · | · |
| α 4e-4 | 0.0161 | 0.0003 | · | · | · |
| α 1e-3 | 0.0105 | 0.0013 | · | · | · |
| α 1e-6 | 0.0044 | · | · | · | · |
| α 1e-4 | 0.0036 | 0.0048 | 0.0007 | -0.0024 | · |
| α 1e-5 | 0.0003 | -0.0002 | -0.0009 | -0.0074 | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| 1e-5 去掉 bias | -0.0111 | -0.0137 | -0.0148 | -0.0077 | -0.0059 |
| 1e-4 去掉 bias | -0.0047 | · | · | · | · |
| 1e-5 去掉 bias + 按选中频率统计 | -0.0041 | -0.0037 | · | · | · |
| 1e-5 去掉 EMA | 0.0019 | -0.0038 | -0.0053 | · | · |
| 1e-5 + AdamW gate ×0.19 | 0.0067 | 0.0006 | · | · | · |
| 1e-5 + bias γ 1e-4 | -0.0046 | -0.0050 | · | · | · |
| α 1e-3 | 0.0088 | 0.0023 | · | · | · |
| α 4e-4 | 0.0052 | -0.0036 | · | · | · |
| α 1e-6 | 0.0033 | · | · | · | · |
| α 1e-4 | 0.0030 | -0.0018 | -0.0058 | -0.0026 | · |
| α 1e-5 | -0.0031 | -0.0067 | -0.0085 | -0.0040 | · |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| 1e-5 去掉 bias | -0.0065 | -0.0058 | -0.0070 | -0.0061 | -0.0033 |
| 1e-4 去掉 bias | 0.0116 | · | · | · | · |
| 1e-5 去掉 bias + 按选中频率统计 | -0.0028 | 0.0001 | · | · | · |
| 1e-5 去掉 EMA | 0.0023 | 0.0015 | -0.0026 | · | · |
| 1e-5 + AdamW gate ×0.19 | 0.0032 | 0.0045 | · | · | · |
| 1e-5 + bias γ 1e-4 | 0.0021 | 0.0056 | · | · | · |
| α 4e-4 | 0.0097 | 0.0024 | · | · | · |
| α 1e-3 | 0.0057 | 0.0045 | · | · | · |
| α 1e-6 | 0.0021 | · | · | · | · |
| α 1e-4 | 0.0001 | 0.0029 | -0.0016 | -0.0022 | · |
| α 1e-5 | -0.0012 | 0.0004 | -0.0026 | -0.0041 | · |

α 1e-2 没画：q0 +0.036，q1 训崩（+0.256）。

### 第 0 层 dense（第一层不用 MoE）

把第 0 层的 MoE 换成一个普通的 dense FFN（SwiGLU，宽 = 8 × expert），其余层不变；dense 实验都建在 DSV3 SWS 上。
0 线 = **MUONH_FIT**：MuonH，新 LR 公式（fit），纯 CE（不用 KD），128 选 8 MoE，全注意力，原版 softmax router。数值 = 该线 − MUONH_FIT（doc-isolated，按 seed 配对，q0 是 3 个 seed 的平均；负数 = 更好）。
**负熵均衡 φ（phi balancing），系数 α = 1e-5**：每层对 router 概率做滑动平均（EMA），得到每个 expert 长期分到的平均概率 m_e；损失 = α·E·Σ_e p_e·(log m_e + 1)，p_e = 当前这批 token 给 expert e 的平均概率（括号里那项不传梯度）。长期用得多的 expert 被往下压、用得少的被往上拉，把分配推向均匀（熵最大）。两种用法（各组成见下表）：**bias + 负熵** = 保留 DSV3 的 expert bias（γ = 1e-3），只把 seq aux 换成负熵；**只用负熵** = expert bias 和 seq aux 都去掉，只靠这一项均衡。统计范围是整个 global batch，和 micro-batch 大小无关（源自 arXiv 2605.15403；详见前面「Router 负熵均衡 (phi balancing)」一章）。
**结论：不采用。**loss 只比 DSV3 低一点（下图两条负熵实线比蓝色实线低 0.002–0.006），在单 seed 噪声（约 ±0.008）以内；在完整 PROD 配置里几乎没差（PROD1_PHI − PROD1_DPSK：q0 0.000，q1 −0.001，q2 −0.002）；只用负熵的版本 router 不健康（见下面 router 健康图）。Runlong 11-03 定 DSV3 为默认，负熵的 run 全部停掉。

| 线 | 注意力 | 第 0 层 | sigmoid 打分，top-8，权重归一化 | expert bias（γ = 1e-3，每步按负载调） | seq aux（α = 1e-4） | 负熵 φ（α = 1e-5） | Change ID |
|---|---|---|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 全注意力 | MoE | ✓ | ✓ | ✓ | ✗ | `MUONH_FIT_DSV3` |
| DSV3 · 全 MoE | SWS | MoE | ✓ | ✓ | ✓ | ✗ | `MUONH_FIT_DSV3_SWS` |
| DSV3 · 第 0 层 dense | SWS | dense | ✓ | ✓ | ✓ | ✗ | `MUONH_FIT_DSV3_SWS_DENSE1` |
| DSV3 · 第 0、1 层 dense | SWS | dense（第 1 层也 dense） | ✓ | ✓ | ✓ | ✗ | `MUONH_FIT_DSV3_SWS_DENSE2` |
| DSV3 · 第 0 层 dense（该层全注意力） | SWS；第 0 层全注意力（NoPE） | dense | ✓ | ✓ | ✓ | ✗ | `MUONH_FIT_DSV3_SWS_DENSE1_FA0` |
| bias + 负熵 · 全 MoE | SWS | MoE | ✓ | ✓ | ✗ | ✓ | `ROUTER_NE_1EM5_SWS` |
| bias + 负熵 · 第 0 层 dense | SWS | dense | ✓ | ✓ | ✗ | ✓ | `ROUTER_NE_1EM5_SWS_DENSE1` |
| 只用负熵 · 全 MoE | SWS | MoE | ✓ | ✗ | ✗ | ✓ | `ROUTER_NE_1EM5_NOBIAS_SWS` |
| 只用负熵 · 第 0 层 dense | SWS | dense | ✓ | ✗ | ✗ | ✓ | `ROUTER_NE_1EM5_NOBIAS_SWS_DENSE1` |

router 三种：**DSV3** = expert bias + seq aux；**bias + 负熵** = 把 DSV3 的 seq aux 换成负熵；**只用负熵** = expert bias 和 seq aux 都不要（只剩 sigmoid 打分，已不算 DSV3）。SWS = SWA 窗口 2048，局部:全局 5:1，加 attention sink。所有线相同：MuonH、拟合 LR、CE；128 个 expert 选 8 个（无 shared）；dense 层 = SwiGLU，宽 8 × expert（与 MoE 层激活宽度相同）；seed 1，同一数据顺序。同一种 router 的全 MoE（虚线）和第 0 层 dense（实线）用同一颜色；下面的 router 健康图用同样的颜色和线型。

**各线 − MUONH_FIT；虚线 = 全 MoE 参照（没有 dense 层），实线 = 第 0 层 dense（鼠标移到某个 rung 看所有线的数值）**

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 0.0023 | -0.0024 | 0.0018 | 0.0017 |
| DSV3 · 全 MoE | -0.0134 | -0.0087 | -0.0064 | -0.0078 |
| bias + 负熵 · 全 MoE | -0.0138 | -0.0095 | -0.0089 | -0.0132 |
| 只用负熵 · 全 MoE | -0.0165 | -0.0152 | -0.0134 | -0.0141 |
| DSV3 · 第 0、1 层 dense | · | -0.0126 | -0.0095 | -0.0112 |
| DSV3 · 第 0 层 dense | · | -0.0142 | -0.0124 | · |
| bias + 负熵 · 第 0 层 dense | · | -0.0193 | -0.0148 | · |
| 只用负熵 · 第 0 层 dense | · | -0.0195 | -0.0184 | · |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 0.0021 | -0.0028 | 0.0019 | 0.0021 |
| DSV3 · 全 MoE | -0.0135 | -0.0088 | -0.0066 | -0.0077 |
| bias + 负熵 · 全 MoE | -0.0135 | -0.0094 | -0.0086 | -0.0136 |
| 只用负熵 · 全 MoE | -0.0159 | -0.0151 | -0.0134 | -0.0142 |
| DSV3 · 第 0、1 层 dense | · | -0.0123 | -0.0093 | -0.0113 |
| DSV3 · 第 0 层 dense | · | -0.0143 | -0.0123 | · |
| bias + 负熵 · 第 0 层 dense | · | -0.0197 | -0.0146 | · |
| 只用负熵 · 第 0 层 dense | · | -0.0198 | -0.0185 | · |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 0.0032 | -0.0024 | 0.0019 | 0.0017 |
| DSV3 · 全 MoE | -0.0116 | -0.0091 | -0.0061 | -0.0079 |
| bias + 负熵 · 全 MoE | -0.0132 | -0.0098 | -0.0091 | -0.0126 |
| 只用负熵 · 全 MoE | -0.0162 | -0.0154 | -0.0133 | -0.0139 |
| DSV3 · 第 0、1 层 dense | · | -0.0133 | -0.0095 | -0.0111 |
| DSV3 · 第 0 层 dense | · | -0.0145 | -0.0124 | · |
| bias + 负熵 · 第 0 层 dense | · | -0.0191 | -0.0150 | · |
| 只用负熵 · 第 0 层 dense | · | -0.0195 | -0.0182 | · |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 0.0011 | -0.0023 | 0.0005 | 0.0003 |
| bias + 负熵 · 全 MoE | -0.0126 | -0.0072 | -0.0069 | -0.0097 |
| DSV3 · 全 MoE | -0.0129 | -0.0068 | -0.0050 | -0.0057 |
| 只用负熵 · 全 MoE | -0.0139 | -0.0110 | -0.0090 | -0.0106 |
| DSV3 · 第 0、1 层 dense | · | -0.0101 | -0.0063 | -0.0079 |
| DSV3 · 第 0 层 dense | · | -0.0116 | -0.0089 | · |
| 只用负熵 · 第 0 层 dense | · | -0.0147 | -0.0130 | · |
| bias + 负熵 · 第 0 层 dense | · | -0.0153 | -0.0098 | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 0.0020 | -0.0040 | 0.0018 | 0.0031 |
| bias + 负熵 · 全 MoE | -0.0118 | -0.0090 | -0.0080 | -0.0147 |
| DSV3 · 全 MoE | -0.0121 | -0.0089 | -0.0071 | -0.0074 |
| 只用负熵 · 全 MoE | -0.0125 | -0.0147 | -0.0138 | -0.0146 |
| DSV3 · 第 0、1 层 dense | · | -0.0116 | -0.0091 | -0.0120 |
| DSV3 · 第 0 层 dense | · | -0.0152 | -0.0125 | · |
| 只用负熵 · 第 0 层 dense | · | -0.0212 | -0.0194 | · |
| bias + 负熵 · 第 0 层 dense | · | -0.0214 | -0.0143 | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 0.0061 | 0.0020 | 0.0076 | 0.0057 |
| DSV3 · 全 MoE | -0.0148 | -0.0059 | -0.0041 | -0.0091 |
| bias + 负熵 · 全 MoE | -0.0179 | -0.0126 | -0.0126 | -0.0131 |
| 只用负熵 · 全 MoE | -0.0224 | -0.0196 | -0.0189 | -0.0168 |
| DSV3 · 第 0、1 层 dense | · | -0.0128 | -0.0115 | -0.0109 |
| DSV3 · 第 0 层 dense | · | -0.0137 | -0.0165 | · |
| bias + 负熵 · 第 0 层 dense | · | -0.0200 | -0.0220 | · |
| 只用负熵 · 第 0 层 dense | · | -0.0240 | -0.0250 | · |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| DSV3 · 全 MoE · 全注意力 | 0.0052 | -0.0023 | 0.0019 | 0.0014 |
| DSV3 · 全 MoE | -0.0094 | -0.0084 | -0.0053 | -0.0067 |
| bias + 负熵 · 全 MoE | -0.0106 | -0.0081 | -0.0078 | -0.0108 |
| 只用负熵 · 全 MoE | -0.0129 | -0.0142 | -0.0123 | -0.0127 |
| DSV3 · 第 0、1 层 dense | · | -0.0116 | -0.0093 | -0.0109 |
| DSV3 · 第 0 层 dense | · | -0.0125 | -0.0109 | · |
| bias + 负熵 · 第 0 层 dense | · | -0.0165 | -0.0140 | · |
| 只用负熵 · 第 0 层 dense | · | -0.0178 | -0.0175 | · |

还没有我们自己的评测、所以没画：DSV3 · 第 0 层 dense（该层全注意力）

#### router 健康：全 MoE（虚线）对比 dense 第 0 层（实线），颜色和线型同上表

与上面「router 健康统计」同一格式：来自训练日志（Boxiang 的 `router_health.py`，每 100 步汇总一次，覆盖所有 MoE 层，seed 1）。每个 rung 一张图，横轴 = 训练步数；上方按钮切换指标，鼠标悬停看数值。q4 的 dense 组还在训练，所以线比较短。

**〔视图：MaxVio（层平均）〕**

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 1.47 | 1.3 | 0.838 | 0.743 | 0.471 | 0.4 |
| q1 · step ~1,825 | 1.87 | 1.45 | 0.754 | 0.844 | 0.372 | 0.42 |
| q1 · step ~3,041 | 1.8 | 1.5 | 0.601 | 0.823 | 0.382 | 0.48 |
| q1 · step ~4,258 | 1.97 | 1.51 | 0.672 | 0.646 | 0.362 | 0.461 |
| q1 · step ~5,475 | 2 | 1.57 | 0.581 | 0.69 | 0.399 | 0.378 |
| q1 · step ~6,691 | 2 | 1.59 | 0.442 | 0.536 | 0.335 | 0.373 |
| q1 · step ~8,516 | 2.04 | 1.5 | 0.468 | 0.457 | 0.275 | 0.318 |
| q1 · step ~9,733 | 2.02 | 1.42 | 0.369 | 0.529 | 0.268 | 0.247 |
| q1 · step ~10,950 | 2.02 | 1.44 | 0.3 | 0.38 | 0.283 | 0.306 |
| q1 · step ~12,166 | 2 | 1.46 | 0.248 | 0.267 | 0.232 | 0.226 |
| q1 · step ~13,383 | 1.97 | 1.44 | 0.198 | 0.195 | 0.19 | 0.184 |
| q1 · step ~14,600 | 2.08 | 1.52 | 0.176 | 0.174 | 0.167 | 0.154 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 1.23 | 1.01 | 0.75 | 0.603 | 0.475 | 0.433 |
| q2 · step ~4,237 | 1.39 | 1.27 | 0.514 | 0.653 | 0.465 | 0.459 |
| q2 · step ~7,062 | 1.59 | 1.37 | 0.596 | 0.761 | 0.446 | 0.495 |
| q2 · step ~9,887 | 1.58 | 1.35 | 0.583 | 0.636 | 0.444 | 0.418 |
| q2 · step ~12,712 | 1.59 | 1.38 | 0.489 | 0.548 | 0.367 | 0.433 |
| q2 · step ~15,537 | 1.6 | 1.35 | 0.433 | 0.595 | 0.38 | 0.412 |
| q2 · step ~19,775 | 1.56 | 1.35 | 0.388 | 0.543 | 0.33 | 0.309 |
| q2 · step ~22,600 | 1.45 | 1.26 | 0.43 | 0.483 | 0.397 | 0.374 |
| q2 · step ~25,425 | 1.53 | 1.27 | 0.324 | 0.311 | 0.291 | 0.279 |
| q2 · step ~28,250 | 1.5 | 1.26 | 0.305 | 0.329 | 0.239 | 0.228 |
| q2 · step ~31,075 | 1.47 | 1.23 | 0.218 | 0.195 | 0.187 | 0.174 |
| q2 · step ~33,900 | 1.47 | 1.25 | 0.17 | 0.16 | 0.164 | 0.132 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 0.923 | 0.833 | 0.553 | 0.543 | 0.515 | 0.419 |
| q3 · step ~8,137 | 1.15 | 1.01 | 0.596 | 0.511 | 0.483 | 0.481 |
| q3 · step ~13,562 | 1.25 | 1.1 | 0.561 | 0.508 | 0.422 | 0.474 |
| q3 · step ~18,987 | 1.31 | 1.2 | 0.518 | 0.447 | 0.385 | 0.465 |
| q3 · step ~24,412 | 1.18 | 1.06 | 0.535 | 0.449 | 0.391 | 0.461 |
| q3 · step ~29,837 | 1.27 | 1.12 | 0.466 | 0.408 | 0.349 | 0.451 |
| q3 · step ~37,975 | 1.23 | 1.14 | 0.447 | 0.36 | 0.296 | 0.397 |
| q3 · step ~43,400 | 1.19 | 1.13 | 0.41 | 0.289 | 0.265 | 0.409 |
| q3 · step ~48,825 | 1.27 | 1.2 | 0.369 | 0.32 | 0.261 | 0.341 |
| q3 · step ~54,250 | 1.19 | 1.12 | 0.295 | 0.21 | 0.212 | 0.256 |
| q3 · step ~59,675 | 1.13 | 1.07 | 0.216 | 0.212 | 0.222 | 0.216 |
| q3 · step ~65,100 | 1.17 | 1.1 | 0.142 | 0.169 | 0.165 | 0.139 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 0.857 | 0.732 | 0.461 | 0.458 | 0.457 | 0.422 |
| q4 · step ~13,912 | 1.01 | 0.9 | 0.406 | 0.386 | 0.499 | 0.478 |
| q4 · step ~23,187 | 1.09 | 0.916 | 0.41 | 0.37 | 0.499 | 0.442 |
| q4 · step ~32,462 | 1.02 | 0.902 | 0.443 | 0.386 | 0.516 | 0.431 |
| q4 · step ~41,737 | 0.97 | 0.917 | 0.384 | 0.391 | 0.566 | 0.516 |
| q4 · step ~51,012 | 1.03 | 0.946 | 0.366 | 0.354 | 0.558 | 0.473 |
| q4 · step ~64,925 | 0.999 | 0.929 | 0.41 | 0.38 | 0.498 | 0.46 |
| q4 · step ~74,200 | 1.02 | 0.971 | 0.372 | 0.292 | 0.504 | 0.425 |
| q4 · step ~83,475 | 1.01 | 0.959 | 0.403 | 0.248 | 0.412 | 0.357 |
| q4 · step ~92,750 | 1.04 | 1.01 | 0.397 | 0.213 | 0.291 | 0.263 |
| q4 · step ~102,025 | 0.995 | 0.941 | 0.497 | 0.248 | 0.225 | 0.202 |
| q4 · step ~111,300 | 0.978 | 0.926 | 0.454 | 0.234 | 0.144 | 0.136 |

（共 24 个点，均匀取 12 个，含首尾）

每层：一整个训练 step（所有 micro-batch、所有 rank）里分到 token 最多的 expert ÷ 平均值 − 1（DeepSeek-V3 的 MaxVio，0 = 完全均衡）；这里是所有层的平均。

**〔视图：MaxVio（最差层）〕**

| 横轴 | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 5.76 | 5.3 | 4.38 | 2.15 | 0.808 | 0.722 |
| q1 · step ~1,825 | 5.2 | 4.88 | 7.96 | 2.95 | 0.735 | 1.2 |
| q1 · step ~3,041 | 4.63 | 2.83 | 8.48 | 3.52 | 0.802 | 1.26 |
| q1 · step ~4,258 | 5.3 | 4.94 | 8.43 | 3.57 | 0.853 | 1.24 |
| q1 · step ~5,475 | 4.97 | 4.31 | 8.56 | 3.61 | 0.969 | 0.67 |
| q1 · step ~6,691 | 2.87 | 2.54 | 8.67 | 3.65 | 0.728 | 1.08 |
| q1 · step ~8,516 | 2.19 | 3.11 | 8.51 | 3.23 | 0.378 | 0.809 |
| q1 · step ~9,733 | 3.89 | 1.75 | 8.24 | 2.94 | 0.33 | 0.363 |
| q1 · step ~10,950 | 1.69 | 0.719 | 8.65 | 2.81 | 0.359 | 0.608 |
| q1 · step ~12,166 | 0.573 | 0.391 | 8.53 | 3.03 | 0.27 | 0.361 |
| q1 · step ~13,383 | 0.437 | 0.309 | 8.43 | 3.03 | 0.284 | 0.312 |
| q1 · step ~14,600 | 0.28 | 0.271 | 8.46 | 3.4 | 0.242 | 0.275 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | 只用负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 6.32 | 3.99 | 3.73 | 2.2 | 2.13 | 1.14 |
| q2 · step ~4,237 | 8.93 | 4.79 | 3.04 | 1.9 | 4.19 | 1.78 |
| q2 · step ~7,062 | 9.62 | 4.83 | 3.27 | 1.37 | 4.78 | 1.63 |
| q2 · step ~9,887 | 9.59 | 4.36 | 3.91 | 1.02 | 4.74 | 0.844 |
| q2 · step ~12,712 | 9.64 | 3.97 | 3.02 | 0.668 | 4.31 | 0.864 |
| q2 · step ~15,537 | 9.54 | 3.44 | 2.41 | 1.67 | 4.15 | 1.57 |
| q2 · step ~19,775 | 9.4 | 4.47 | 1.54 | 0.481 | 3.7 | 0.511 |
| q2 · step ~22,600 | 9.41 | 2.83 | 1.22 | 0.639 | 3.38 | 0.978 |
| q2 · step ~25,425 | 9.55 | 0.918 | 0.857 | 0.372 | 3.23 | 0.439 |
| q2 · step ~28,250 | 9.45 | 1.15 | 0.531 | 0.407 | 2.87 | 0.374 |
| q2 · step ~31,075 | 9.26 | 0.392 | 0.487 | 0.272 | 2.67 | 0.238 |
| q2 · step ~33,900 | 9.29 | 0.329 | 0.357 | 0.242 | 2.42 | 0.201 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | DSV3 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 6.25 | 4.65 | 3.54 | 2.93 | 2.72 | 2.6 |
| q3 · step ~8,137 | 8.99 | 5.6 | 5.71 | 2.71 | 3.45 | 2.01 |
| q3 · step ~13,562 | 9.08 | 2.63 | 5.85 | 1.26 | 2.95 | 1.22 |
| q3 · step ~18,987 | 9 | 3.45 | 5.82 | 1.06 | 1.93 | 1.07 |
| q3 · step ~24,412 | 9.04 | 3.35 | 5.92 | 0.669 | 1.95 | 1.12 |
| q3 · step ~29,837 | 8.76 | 1.84 | 5.61 | 0.713 | 2.38 | 1.7 |
| q3 · step ~37,975 | 7.88 | 1.92 | 5.55 | 0.746 | 1.7 | 0.8 |
| q3 · step ~43,400 | 7.5 | 1.74 | 5.55 | 0.664 | 1.26 | 1.13 |
| q3 · step ~48,825 | 7.12 | 1.52 | 5.57 | 0.545 | 1.13 | 0.82 |
| q3 · step ~54,250 | 6.93 | 1.31 | 5.02 | 0.465 | 0.315 | 0.808 |
| q3 · step ~59,675 | 6.72 | 0.434 | 4.35 | 0.37 | 0.304 | 0.472 |
| q3 · step ~65,100 | 6.48 | 0.278 | 4.37 | 0.34 | 0.266 | 0.332 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 7.63 | 4.79 | 3.23 | 3.15 | 2.61 | 2.4 |
| q4 · step ~13,912 | 9.22 | 2.25 | 2.89 | 4.82 | 1.78 | 2.91 |
| q4 · step ~23,187 | 9.75 | 2.65 | 2.39 | 5.07 | 1.44 | 1.87 |
| q4 · step ~32,462 | 9.38 | 2.12 | 2.39 | 5.13 | 1.34 | 1.19 |
| q4 · step ~41,737 | 9.51 | 1.29 | 3.45 | 5.21 | 1.43 | 1.82 |
| q4 · step ~51,012 | 9.47 | 0.779 | 4.06 | 5.26 | 1.01 | 1.19 |
| q4 · step ~64,925 | 9.71 | 0.674 | 1.55 | 5.05 | 0.629 | 1.57 |
| q4 · step ~74,200 | 9.67 | 1.09 | 2.38 | 4.94 | 0.673 | 1.16 |
| q4 · step ~83,475 | 9.36 | 2.31 | 1.54 | 4.86 | 0.53 | 1.26 |
| q4 · step ~92,750 | 8.99 | 2.8 | 0.63 | 4.69 | 0.376 | 0.655 |
| q4 · step ~102,025 | 8.6 | 4.04 | 0.586 | 4.03 | 0.717 | 0.634 |
| q4 · step ~111,300 | 8.09 | 4.82 | 0.511 | 4 | 1.28 | 0.573 |

（共 24 个点，均匀取 12 个，含首尾）

同上，取最不均衡的那一层。

**〔视图：dead expert (%)〕**

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 1.65% | 0.23% | 0.217% | 0.0868% | 0% | 0% |
| q1 · step ~1,825 | 2.17% | 0.276% | 0.174% | 0.217% | 0% | 0% |
| q1 · step ~3,041 | 2% | 0.184% | 0.174% | 0.26% | 0% | 0% |
| q1 · step ~4,258 | 2.3% | 0.0919% | 0.174% | 0.13% | 0.046% | 0% |
| q1 · step ~5,475 | 1.91% | 0.23% | 0.0434% | 0.0434% | 0% | 0% |
| q1 · step ~6,691 | 1.91% | 0.184% | 0% | 0.0868% | 0% | 0% |
| q1 · step ~8,516 | 1.87% | 0.0919% | 0% | 0% | 0% | 0% |
| q1 · step ~9,733 | 1.26% | 0.046% | 0% | 0% | 0% | 0% |
| q1 · step ~10,950 | 1.56% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~12,166 | 0.781% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~13,383 | 0.608% | 0% | 0% | 0% | 0% | 0% |
| q1 · step ~14,600 | 0.26% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 1.92% | 0.611% | 0.228% | 0.034% | 0.0326% | 0% |
| q2 · step ~4,237 | 2.15% | 0.442% | 0.163% | 0.034% | 0.0326% | 0% |
| q2 · step ~7,062 | 2.12% | 0.34% | 0.0977% | 0% | 0.0326% | 0% |
| q2 · step ~9,887 | 1.89% | 0.238% | 0.163% | 0% | 0.0326% | 0% |
| q2 · step ~12,712 | 2.05% | 0.374% | 0.163% | 0% | 0% | 0% |
| q2 · step ~15,537 | 1.92% | 0.272% | 0.0651% | 0% | 0.0326% | 0% |
| q2 · step ~19,775 | 1.99% | 0.102% | 0.13% | 0% | 0.0326% | 0% |
| q2 · step ~22,600 | 1.56% | 0.034% | 0% | 0% | 0% | 0% |
| q2 · step ~25,425 | 1.2% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~28,250 | 1.37% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~31,075 | 1.17% | 0% | 0% | 0% | 0% | 0% |
| q2 · step ~33,900 | 0.684% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 1.41% | 0.835% | 0.104% | 0.0808% | 0.0521% | 0% |
| q3 · step ~8,137 | 1.51% | 0.997% | 0.0521% | 0% | 0.0521% | 0% |
| q3 · step ~13,562 | 1.82% | 0.781% | 0% | 0% | 0% | 0% |
| q3 · step ~18,987 | 1.67% | 0.781% | 0.0521% | 0% | 0.026% | 0.0269% |
| q3 · step ~24,412 | 1.51% | 0.647% | 0.026% | 0% | 0.026% | 0% |
| q3 · step ~29,837 | 1.54% | 0.539% | 0% | 0% | 0% | 0% |
| q3 · step ~37,975 | 1.54% | 0.431% | 0% | 0% | 0.026% | 0% |
| q3 · step ~43,400 | 1.48% | 0.485% | 0% | 0% | 0% | 0% |
| q3 · step ~48,825 | 1.41% | 0.377% | 0% | 0% | 0% | 0% |
| q3 · step ~54,250 | 1.12% | 0.189% | 0% | 0% | 0% | 0% |
| q3 · step ~59,675 | 0.885% | 0.135% | 0% | 0% | 0% | 0% |
| q3 · step ~65,100 | 0.651% | 0% | 0% | 0% | 0% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 0.803% | 0.402% | 0.0223% | 0.0217% | 0.0217% | 0% |
| q4 · step ~13,912 | 0.911% | 0.469% | 0% | 0.0217% | 0.0217% | 0.0223% |
| q4 · step ~23,187 | 1.13% | 0.603% | 0% | 0% | 0% | 0% |
| q4 · step ~32,462 | 1.11% | 0.379% | 0% | 0% | 0% | 0% |
| q4 · step ~41,737 | 1.17% | 0.446% | 0% | 0% | 0% | 0% |
| q4 · step ~51,012 | 1.13% | 0.446% | 0% | 0% | 0% | 0% |
| q4 · step ~64,925 | 0.955% | 0.29% | 0% | 0% | 0% | 0% |
| q4 · step ~74,200 | 1.13% | 0.312% | 0.067% | 0% | 0% | 0% |
| q4 · step ~83,475 | 0.911% | 0.223% | 0.692% | 0% | 0% | 0% |
| q4 · step ~92,750 | 0.694% | 0.246% | 0.848% | 0% | 0% | 0% |
| q4 · step ~102,025 | 0.651% | 0.134% | 0.915% | 0% | 0% | 0% |
| q4 · step ~111,300 | 0.434% | 0.0446% | 0.982% | 0% | 0.109% | 0% |

（共 24 个点，均匀取 12 个，含首尾）

分到的 token 不到平均值 10% 的 expert 数，占（层数 × 128）的百分比。

**〔视图：|bias| 最大〕**

| 横轴 | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense |
|---|---|---|---|---|
| q1 · step ~608 | 0.194 | 0.192 | 0.152 | 0.136 |
| q1 · step ~1,825 | 0.498 | 0.486 | 0.196 | 0.198 |
| q1 · step ~3,041 | 0.848 | 0.77 | 0.258 | 0.276 |
| q1 · step ~4,258 | 1.17 | 1.02 | 0.35 | 0.352 |
| q1 · step ~5,475 | 1.46 | 1.25 | 0.436 | 0.428 |
| q1 · step ~6,691 | 1.72 | 1.45 | 0.512 | 0.488 |
| q1 · step ~8,516 | 2.07 | 1.73 | 0.617 | 0.578 |
| q1 · step ~9,733 | 2.23 | 1.85 | 0.666 | 0.621 |
| q1 · step ~10,950 | 2.34 | 1.94 | 0.707 | 0.652 |
| q1 · step ~12,166 | 2.41 | 1.99 | 0.735 | 0.676 |
| q1 · step ~13,383 | 2.44 | 2.01 | 0.753 | 0.696 |
| q1 · step ~14,600 | 2.48 | 2.04 | 0.771 | 0.714 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|
| q2 · step ~1,412 | 0.368 | 0.352 | 0.252 | 0.174 |
| q2 · step ~4,237 | 1.08 | 1.12 | 0.63 | 0.428 |
| q2 · step ~7,062 | 1.73 | 1.95 | 0.868 | 0.692 |
| q2 · step ~9,887 | 2.32 | 2.68 | 1.06 | 0.918 |
| q2 · step ~12,712 | 2.87 | 3.39 | 1.22 | 1.11 |
| q2 · step ~15,537 | 3.36 | 3.96 | 1.35 | 1.27 |
| q2 · step ~19,775 | 4 | 4.66 | 1.51 | 1.44 |
| q2 · step ~22,600 | 4.32 | 5.02 | 1.58 | 1.53 |
| q2 · step ~25,425 | 4.53 | 5.29 | 1.63 | 1.59 |
| q2 · step ~28,250 | 4.62 | 5.48 | 1.67 | 1.63 |
| q2 · step ~31,075 | 4.67 | 5.57 | 1.72 | 1.66 |
| q2 · step ~33,900 | 4.73 | 5.66 | 1.76 | 1.69 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|
| q3 · step ~2,712 | 0.652 | 0.614 | 0.54 | 0.402 |
| q3 · step ~8,137 | 1.78 | 2.05 | 1.33 | 1.3 |
| q3 · step ~13,562 | 2.86 | 3.38 | 2.05 | 2.15 |
| q3 · step ~18,987 | 3.93 | 4.54 | 2.64 | 2.92 |
| q3 · step ~24,412 | 4.92 | 5.64 | 3.13 | 3.63 |
| q3 · step ~29,837 | 5.77 | 6.64 | 3.55 | 4.26 |
| q3 · step ~37,975 | 6.77 | 8.01 | 4.06 | 5.1 |
| q3 · step ~43,400 | 7.25 | 8.84 | 4.35 | 5.57 |
| q3 · step ~48,825 | 7.56 | 9.54 | 4.59 | 5.96 |
| q3 · step ~54,250 | 7.71 | 10.1 | 4.75 | 6.25 |
| q3 · step ~59,675 | 7.8 | 10.3 | 4.87 | 6.38 |
| q3 · step ~65,100 | 7.89 | 10.5 | 4.97 | 6.47 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|
| q4 · step ~4,637 | 0.966 | 0.954 | 0.882 | 0.702 |
| q4 · step ~13,912 | 2.54 | 2.5 | 3.11 | 2.27 |
| q4 · step ~23,187 | 3.96 | 3.72 | 5.01 | 3.71 |
| q4 · step ~32,462 | 5.22 | 4.69 | 6.72 | 5.02 |
| q4 · step ~41,737 | 6.3 | 5.51 | 8.33 | 6.23 |
| q4 · step ~51,012 | 7.18 | 6.22 | 9.87 | 7.34 |
| q4 · step ~64,925 | 8.23 | 7.1 | 11.9 | 8.85 |
| q4 · step ~74,200 | 8.71 | 7.57 | 13.1 | 9.72 |
| q4 · step ~83,475 | 9.03 | 7.97 | 14.1 | 10.5 |
| q4 · step ~92,750 | 9.24 | 8.27 | 14.8 | 11.1 |
| q4 · step ~102,025 | 9.38 | 8.98 | 15.2 | 11.4 |
| q4 · step ~111,300 | 9.54 | 12.3 | 15.3 | 11.5 |

（共 24 个点，均匀取 12 个，含首尾）

DSV3 每个 expert 的 bias 在所有层里的最大绝对值；红色虚线 = Boxiang 预设的健康上限 1。注意 top-8 选择只看同一层 bias 之间的差，所有 expert 一起抬高并不改变路由（例如 A 的 q3 第 0 层 bias 在 +11.2 到 +11.7 之间）。softmax 没有 bias。

**〔视图：logit 饱和 (%)〕**

| 横轴 | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE | DSV3 · 第 0 层 dense | DSV3 · 全 MoE |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 59.2% | 58.4% | 55% | 53.6% | 51.5% | 49.9% |
| q1 · step ~1,825 | 62.8% | 61.5% | 56.4% | 54.9% | 58.7% | 57.8% |
| q1 · step ~3,041 | 61.8% | 61.3% | 55.4% | 53.8% | 54.9% | 55.7% |
| q1 · step ~4,258 | 64.2% | 62.7% | 57.9% | 55% | 52.7% | 53.6% |
| q1 · step ~5,475 | 63.3% | 62.3% | 56.7% | 54.4% | 54.6% | 54.2% |
| q1 · step ~6,691 | 64.1% | 63.5% | 56.7% | 55.3% | 56.5% | 56% |
| q1 · step ~8,516 | 63.5% | 63.5% | 55.7% | 54% | 57% | 56.7% |
| q1 · step ~9,733 | 61.6% | 62.9% | 54.2% | 52.4% | 44.9% | 46.6% |
| q1 · step ~10,950 | 61.1% | 62.5% | 53.8% | 52.1% | 47.3% | 48.9% |
| q1 · step ~12,166 | 63% | 64.4% | 54.4% | 53.1% | 51.1% | 52.1% |
| q1 · step ~13,383 | 63.5% | 65.1% | 54.9% | 53.4% | 50.4% | 51.2% |
| q1 · step ~14,600 | 58.6% | 61% | 48.9% | 48.6% | 48% | 49.2% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | DSV3 · 第 0 层 dense | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 67.9% | 66.6% | 63.3% | 62.9% | 62.6% | 61.4% |
| q2 · step ~4,237 | 67.3% | 68.7% | 57.2% | 54.7% | 61.8% | 62.4% |
| q2 · step ~7,062 | 65% | 67.3% | 59% | 55.8% | 59% | 59% |
| q2 · step ~9,887 | 67.6% | 69.8% | 60.3% | 58.1% | 62.1% | 61.8% |
| q2 · step ~12,712 | 68.2% | 70.2% | 59.9% | 57.7% | 61.5% | 61.9% |
| q2 · step ~15,537 | 65.8% | 67.9% | 55% | 52.2% | 59.2% | 59.5% |
| q2 · step ~19,775 | 61.4% | 64.2% | 51.6% | 48.5% | 52.5% | 53.5% |
| q2 · step ~22,600 | 60.3% | 62.9% | 49.6% | 47.1% | 52.3% | 53.3% |
| q2 · step ~25,425 | 62.2% | 64.9% | 45.2% | 42% | 53% | 54.2% |
| q2 · step ~28,250 | 63.4% | 66.3% | 38.4% | 35.3% | 54.8% | 56.5% |
| q2 · step ~31,075 | 65% | 68% | 41% | 37.9% | 56.9% | 58.1% |
| q2 · step ~33,900 | 56.8% | 60.2% | 41% | 37.4% | 46.3% | 47.7% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | DSV3 · 全 MoE | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 72.2% | 71.4% | 67.4% | 67% | 65.1% | 65% |
| q3 · step ~8,137 | 70.2% | 68% | 64.2% | 62.3% | 66% | 63% |
| q3 · step ~13,562 | 70.9% | 68.1% | 64.4% | 61% | 62.3% | 58.9% |
| q3 · step ~18,987 | 69% | 66% | 62.5% | 59.4% | 56.9% | 53% |
| q3 · step ~24,412 | 71.2% | 68.8% | 64.8% | 61.5% | 50% | 45.9% |
| q3 · step ~29,837 | 70.5% | 67.3% | 63.1% | 60% | 53.4% | 50% |
| q3 · step ~37,975 | 67.1% | 63.5% | 59.2% | 55.2% | 39.9% | 36% |
| q3 · step ~43,400 | 67.1% | 64% | 58.7% | 54.6% | 47.8% | 43.7% |
| q3 · step ~48,825 | 60% | 55.8% | 50.8% | 46.6% | 37.6% | 33.5% |
| q3 · step ~54,250 | 61.2% | 56.8% | 51% | 47.1% | 34.3% | 30.1% |
| q3 · step ~59,675 | 65.1% | 60.6% | 55.2% | 51.4% | 29.7% | 26.1% |
| q3 · step ~65,100 | 58.2% | 52.8% | 46.9% | 42.5% | 34.1% | 29.6% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense | DSV3 · 全 MoE | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 76.1% | 74.5% | 73% | 72.2% | 70.9% | 70.5% |
| q4 · step ~13,912 | 75% | 72.6% | 67.4% | 70.3% | 67.9% | 62.4% |
| q4 · step ~23,187 | 74% | 71.6% | 62% | 68.7% | 66.4% | 56.4% |
| q4 · step ~32,462 | 74.7% | 71.6% | 55.3% | 68.8% | 65.8% | 50.5% |
| q4 · step ~41,737 | 71.7% | 68.3% | 54.8% | 64.9% | 61.1% | 49.3% |
| q4 · step ~51,012 | 69.8% | 65.4% | 45.4% | 61.5% | 57.3% | 40.2% |
| q4 · step ~64,925 | 66.6% | 62.3% | 44.6% | 56.6% | 52.1% | 39.6% |
| q4 · step ~74,200 | 66.2% | 61.7% | 44% | 56.9% | 51.6% | 38% |
| q4 · step ~83,475 | 63.4% | 58.6% | 41.9% | 52.6% | 47.8% | 36.2% |
| q4 · step ~92,750 | 60.3% | 54.7% | 37% | 49% | 43.9% | 31.6% |
| q4 · step ~102,025 | 62.8% | 57.5% | 26.3% | 52.3% | 46.8% | 21.6% |
| q4 · step ~111,300 | 58.6% | 52.9% | 25.1% | 47.5% | 42.3% | 20.2% |

（共 24 个点，均匀取 12 个，含首尾）

router logit |z| > 4 的比例（各层平均；只看 rank 0 的第一个 micro-batch）。包括 z < −4（明确拒绝某个 expert，正常）。

**〔视图：z > +4 (%)〕**

| 横轴 | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense | bias + 负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE | DSV3 · 全 MoE |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 0.07% | 0.06% | 0.06% | 0.06% | 0.06% | 0.05% |
| q1 · step ~1,825 | 0.09% | 0.08% | 0.09% | 0.09% | 0.1% | 0.09% |
| q1 · step ~3,041 | 0.15% | 0.14% | 0.15% | 0.15% | 0.16% | 0.15% |
| q1 · step ~4,258 | 0.22% | 0.2% | 0.23% | 0.23% | 0.23% | 0.22% |
| q1 · step ~5,475 | 0.21% | 0.21% | 0.22% | 0.22% | 0.23% | 0.22% |
| q1 · step ~6,691 | 0.22% | 0.22% | 0.23% | 0.21% | 0.24% | 0.23% |
| q1 · step ~8,516 | 0.25% | 0.23% | 0.24% | 0.23% | 0.26% | 0.24% |
| q1 · step ~9,733 | 0.31% | 0.29% | 0.33% | 0.32% | 0.34% | 0.3% |
| q1 · step ~10,950 | 0.26% | 0.25% | 0.27% | 0.26% | 0.29% | 0.25% |
| q1 · step ~12,166 | 0.22% | 0.22% | 0.24% | 0.21% | 0.23% | 0.22% |
| q1 · step ~13,383 | 0.24% | 0.24% | 0.25% | 0.21% | 0.27% | 0.23% |
| q1 · step ~14,600 | 0.18% | 0.18% | 0.2% | 0.17% | 0.21% | 0.19% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | DSV3 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | 只用负熵 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 0.15% | 0.14% | 0.14% | 0.14% | 0.14% | 0.14% |
| q2 · step ~4,237 | 0.35% | 0.25% | 0.28% | 0.27% | 0.3% | 0.28% |
| q2 · step ~7,062 | 0.37% | 0.29% | 0.34% | 0.3% | 0.34% | 0.3% |
| q2 · step ~9,887 | 0.45% | 0.33% | 0.39% | 0.37% | 0.43% | 0.35% |
| q2 · step ~12,712 | 0.38% | 0.31% | 0.35% | 0.32% | 0.36% | 0.29% |
| q2 · step ~15,537 | 0.49% | 0.35% | 0.41% | 0.41% | 0.46% | 0.39% |
| q2 · step ~19,775 | 0.39% | 0.3% | 0.34% | 0.32% | 0.38% | 0.29% |
| q2 · step ~22,600 | 0.41% | 0.3% | 0.35% | 0.32% | 0.37% | 0.3% |
| q2 · step ~25,425 | 0.43% | 0.29% | 0.33% | 0.36% | 0.41% | 0.33% |
| q2 · step ~28,250 | 0.53% | 0.3% | 0.34% | 0.45% | 0.53% | 0.45% |
| q2 · step ~31,075 | 0.49% | 0.28% | 0.34% | 0.41% | 0.48% | 0.38% |
| q2 · step ~33,900 | 0.3% | 0.21% | 0.24% | 0.23% | 0.28% | 0.21% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 0.29% | 0.28% | 0.27% | 0.27% | 0.26% | 0.25% |
| q3 · step ~8,137 | 0.38% | 0.35% | 0.35% | 0.31% | 0.32% | 0.31% |
| q3 · step ~13,562 | 0.51% | 0.49% | 0.47% | 0.43% | 0.44% | 0.41% |
| q3 · step ~18,987 | 0.59% | 0.58% | 0.49% | 0.5% | 0.51% | 0.42% |
| q3 · step ~24,412 | 0.81% | 0.76% | 0.54% | 0.7% | 0.67% | 0.47% |
| q3 · step ~29,837 | 0.62% | 0.58% | 0.43% | 0.52% | 0.49% | 0.36% |
| q3 · step ~37,975 | 0.79% | 0.77% | 0.52% | 0.7% | 0.68% | 0.42% |
| q3 · step ~43,400 | 0.62% | 0.58% | 0.45% | 0.49% | 0.5% | 0.38% |
| q3 · step ~48,825 | 0.57% | 0.53% | 0.43% | 0.47% | 0.45% | 0.35% |
| q3 · step ~54,250 | 0.58% | 0.55% | 0.38% | 0.47% | 0.46% | 0.3% |
| q3 · step ~59,675 | 0.6% | 0.58% | 0.32% | 0.5% | 0.48% | 0.25% |
| q3 · step ~65,100 | 0.42% | 0.4% | 0.32% | 0.33% | 0.31% | 0.26% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | 只用负熵 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 0.37% | 0.35% | 0.35% | 0.32% | 0.32% | 0.31% |
| q4 · step ~13,912 | 0.52% | 0.47% | 0.49% | 0.41% | 0.42% | 0.43% |
| q4 · step ~23,187 | 0.67% | 0.57% | 0.66% | 0.48% | 0.57% | 0.55% |
| q4 · step ~32,462 | 0.73% | 0.8% | 0.71% | 0.53% | 0.59% | 0.6% |
| q4 · step ~41,737 | 0.81% | 0.73% | 0.75% | 0.52% | 0.68% | 0.65% |
| q4 · step ~51,012 | 1% | 0.91% | 0.96% | 0.63% | 0.9% | 0.84% |
| q4 · step ~64,925 | 0.76% | 0.59% | 0.78% | 0.43% | 0.68% | 0.6% |
| q4 · step ~74,200 | 0.62% | 0.54% | 0.62% | 0.41% | 0.52% | 0.47% |
| q4 · step ~83,475 | 0.54% | 0.46% | 0.56% | 0.35% | 0.49% | 0.39% |
| q4 · step ~92,750 | 0.49% | 0.42% | 0.5% | 0.32% | 0.47% | 0.35% |
| q4 · step ~102,025 | 0.86% | 0.62% | 0.84% | 0.37% | 0.98% | 0.68% |
| q4 · step ~111,300 | 0.69% | 0.43% | 0.7% | 0.3% | 0.85% | 0.54% |

（共 24 个点，均匀取 12 个，含首尾）

z > +4 的比例：分数被钉在 1，选中的 expert 之间失去区分度（坏）；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔视图：top-8 pinned (%)〕**

| 横轴 | bias + 负熵 · 第 0 层 dense | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE | DSV3 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 全 MoE |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 1.06% | 1% | 0.92% | 0.89% | 0.88% | 0.82% |
| q1 · step ~1,825 | 1.47% | 1.47% | 1.58% | 1.31% | 1.44% | 1.44% |
| q1 · step ~3,041 | 2.38% | 2.39% | 2.6% | 2.3% | 2.43% | 2.35% |
| q1 · step ~4,258 | 3.53% | 3.63% | 3.68% | 3.27% | 3.61% | 3.46% |
| q1 · step ~5,475 | 3.4% | 3.46% | 3.73% | 3.39% | 3.46% | 3.45% |
| q1 · step ~6,691 | 3.49% | 3.38% | 3.84% | 3.45% | 3.66% | 3.63% |
| q1 · step ~8,516 | 4.04% | 3.74% | 4.23% | 3.64% | 3.89% | 3.81% |
| q1 · step ~9,733 | 4.9% | 5.12% | 5.38% | 4.69% | 5.26% | 4.81% |
| q1 · step ~10,950 | 4.19% | 4.1% | 4.57% | 3.97% | 4.29% | 4.05% |
| q1 · step ~12,166 | 3.54% | 3.39% | 3.76% | 3.53% | 3.77% | 3.55% |
| q1 · step ~13,383 | 3.84% | 3.43% | 4.38% | 3.84% | 4.07% | 3.63% |
| q1 · step ~14,600 | 2.85% | 2.67% | 3.34% | 2.95% | 3.2% | 3.07% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | DSV3 · 全 MoE | DSV3 · 第 0 层 dense | bias + 负熵 · 全 MoE | bias + 负熵 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 2.45% | 2.32% | 2.23% | 2.22% | 2.22% | 2.18% |
| q2 · step ~4,237 | 5.58% | 4.44% | 4.42% | 3.93% | 4.77% | 4.39% |
| q2 · step ~7,062 | 5.86% | 4.75% | 5.37% | 4.67% | 5.45% | 4.83% |
| q2 · step ~9,887 | 7.15% | 5.53% | 6.19% | 5.35% | 6.82% | 5.9% |
| q2 · step ~12,712 | 6.12% | 4.71% | 5.6% | 4.89% | 5.8% | 5.08% |
| q2 · step ~15,537 | 7.85% | 6.22% | 6.54% | 5.68% | 7.32% | 6.52% |
| q2 · step ~19,775 | 6.18% | 4.67% | 5.47% | 4.74% | 6.11% | 5.08% |
| q2 · step ~22,600 | 6.52% | 4.84% | 5.52% | 4.73% | 5.98% | 5.12% |
| q2 · step ~25,425 | 6.95% | 5.27% | 5.25% | 4.61% | 6.52% | 5.77% |
| q2 · step ~28,250 | 8.43% | 7.16% | 5.48% | 4.8% | 8.45% | 7.24% |
| q2 · step ~31,075 | 7.8% | 6.15% | 5.37% | 4.43% | 7.64% | 6.64% |
| q2 · step ~33,900 | 4.84% | 3.31% | 3.87% | 3.41% | 4.41% | 3.75% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | 只用负熵 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 4.62% | 4.46% | 4.26% | 4.25% | 4.15% | 3.98% |
| q3 · step ~8,137 | 6.14% | 5.64% | 5.65% | 4.95% | 5.05% | 4.99% |
| q3 · step ~13,562 | 8.19% | 7.84% | 7.47% | 6.81% | 7.02% | 6.54% |
| q3 · step ~18,987 | 9.46% | 9.23% | 7.79% | 7.88% | 8.09% | 6.74% |
| q3 · step ~24,412 | 12.9% | 12.1% | 8.46% | 11% | 10.6% | 7.43% |
| q3 · step ~29,837 | 9.9% | 9.21% | 6.72% | 8.27% | 7.77% | 5.72% |
| q3 · step ~37,975 | 12.5% | 12.2% | 8.05% | 10.9% | 10.7% | 6.62% |
| q3 · step ~43,400 | 9.78% | 9.28% | 7.16% | 7.77% | 7.83% | 6.11% |
| q3 · step ~48,825 | 8.95% | 8.48% | 6.8% | 7.32% | 6.98% | 5.52% |
| q3 · step ~54,250 | 9.02% | 8.66% | 5.92% | 7.22% | 7.06% | 4.79% |
| q3 · step ~59,675 | 9.31% | 9.15% | 5.13% | 7.7% | 7.45% | 4.04% |
| q3 · step ~65,100 | 6.63% | 6.35% | 5.08% | 5.24% | 4.98% | 4.2% |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense | bias + 负熵 · 第 0 层 dense | 只用负熵 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 5.86% | 5.64% | 5.61% | 5.08% | 5.05% | 5.02% |
| q4 · step ~13,912 | 8.27% | 7.47% | 7.89% | 6.52% | 6.79% | 6.81% |
| q4 · step ~23,187 | 10.7% | 9.11% | 10.6% | 7.66% | 9.19% | 8.71% |
| q4 · step ~32,462 | 11.6% | 9.98% | 11.3% | 7.63% | 9.3% | 9.38% |
| q4 · step ~41,737 | 12.5% | 10.4% | 11.9% | 8.08% | 10.6% | 10.1% |
| q4 · step ~51,012 | 15% | 11.5% | 14.9% | 8.89% | 13.6% | 12.4% |
| q4 · step ~64,925 | 11.7% | 9.2% | 12.2% | 6.8% | 10.5% | 9.22% |
| q4 · step ~74,200 | 9.71% | 8.26% | 9.87% | 6.4% | 8.21% | 7.38% |
| q4 · step ~83,475 | 8.55% | 7.4% | 8.73% | 5.62% | 7.55% | 6.23% |
| q4 · step ~92,750 | 7.78% | 6.75% | 7.91% | 5.12% | 6.95% | 5.57% |
| q4 · step ~102,025 | 12.9% | 7.87% | 12.8% | 5.53% | 12.6% | 10.1% |
| q4 · step ~111,300 | 10.7% | 6.48% | 10.8% | 4.68% | 10.6% | 8.26% |

（共 24 个点，均匀取 12 个，含首尾）

选中的 8 个 expert 里分数卡在 1 附近的比例；红色虚线 = 预设上限 5%。只有后期日志才有。

**〔视图：最大 |logit|〕**

| 横轴 | bias + 负熵 · 全 MoE | DSV3 · 第 0 层 dense | 只用负熵 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | 只用负熵 · 全 MoE |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 17 | 14.2 | 14.1 | 13.8 | 13 | 12.6 |
| q1 · step ~1,825 | 33.4 | 17 | 16.6 | 17.7 | 15.7 | 15.3 |
| q1 · step ~3,041 | 37.9 | 20.7 | 23.7 | 21.5 | 19.9 | 23.1 |
| q1 · step ~4,258 | 42.6 | 35.7 | 28.3 | 27.2 | 22.9 | 26.9 |
| q1 · step ~5,475 | 47.9 | 32.4 | 39.9 | 29.9 | 26.3 | 32.9 |
| q1 · step ~6,691 | 48.4 | 39.6 | 45.7 | 39.6 | 31.3 | 38.1 |
| q1 · step ~8,516 | 55.5 | 48.9 | 52.7 | 57.2 | 43.2 | 49.5 |
| q1 · step ~9,733 | 56.8 | 58.2 | 61.9 | 57.1 | 43.6 | 55.7 |
| q1 · step ~10,950 | 60.8 | 64.2 | 64.2 | 59.6 | 45.1 | 59 |
| q1 · step ~12,166 | 64.3 | 66.4 | 60.5 | 69.9 | 54.2 | 69.4 |
| q1 · step ~13,383 | 68.6 | 89.3 | 62.8 | 66.7 | 56.9 | 68 |
| q1 · step ~14,600 | 68.5 | 80.7 | 69.4 | 71.7 | 60.6 | 69 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 全 MoE | DSV3 · 第 0 层 dense | bias + 负熵 · 全 MoE | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | 只用负熵 · 第 0 层 dense |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 24.3 | 17.8 | 17.1 | 17 | 16.7 | 16.3 |
| q2 · step ~4,237 | 31.3 | 26.5 | 27.4 | 27.7 | 26.7 | 32.8 |
| q2 · step ~7,062 | 43.9 | 36.1 | 34 | 30.9 | 31.4 | 41.1 |
| q2 · step ~9,887 | 57.8 | 49.2 | 44.4 | 52.7 | 39.1 | 45.4 |
| q2 · step ~12,712 | 70.8 | 56.8 | 51.6 | 52.3 | 45.4 | 51.8 |
| q2 · step ~15,537 | 86.5 | 66.9 | 63.1 | 76.2 | 54.5 | 68.4 |
| q2 · step ~19,775 | 97.9 | 82.6 | 74.4 | 72.7 | 66.4 | 67.6 |
| q2 · step ~22,600 | 98.9 | 86.2 | 77.6 | 93.6 | 73 | 80 |
| q2 · step ~25,425 | 119 | 97.6 | 91.2 | 90.9 | 82.9 | 82.2 |
| q2 · step ~28,250 | 110 | 102 | 97 | 101 | 77.8 | 81.8 |
| q2 · step ~31,075 | 120 | 118 | 96.5 | 118 | 87.6 | 92.8 |
| q2 · step ~33,900 | 127 | 110 | 101 | 93.7 | 97.1 | 83.2 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | 只用负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | 只用负熵 · 全 MoE | bias + 负熵 · 全 MoE |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 27.9 | 26.2 | 25 | 22.4 | 21.6 | 21.3 |
| q3 · step ~8,137 | 43.8 | 41.3 | 37.9 | 30.4 | 35.1 | 34.6 |
| q3 · step ~13,562 | 55.2 | 62.7 | 60.5 | 47.2 | 57.1 | 57.8 |
| q3 · step ~18,987 | 69.4 | 76.1 | 79.2 | 54.3 | 62 | 63.8 |
| q3 · step ~24,412 | 71.8 | 95.9 | 100 | 71.5 | 69.2 | 77.6 |
| q3 · step ~29,837 | 76.6 | 102 | 113 | 74.4 | 71.8 | 89.5 |
| q3 · step ~37,975 | 93 | 140 | 129 | 77.1 | 79.9 | 100 |
| q3 · step ~43,400 | 91 | 131 | 161 | 91.3 | 97.7 | 117 |
| q3 · step ~48,825 | 90.3 | 142 | 173 | 96.7 | 95.1 | 120 |
| q3 · step ~54,250 | 96.1 | 145 | 170 | 107 | 120 | 112 |
| q3 · step ~59,675 | 108 | 159 | 173 | 105 | 114 | 157 |
| q3 · step ~65,100 | 106 | 159 | 187 | 118 | 115 | 132 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | bias + 负熵 · 第 0 层 dense | DSV3 · 第 0 层 dense | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE | bias + 负熵 · 全 MoE | DSV3 · 全 MoE |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 52.5 | 36.9 | 35.4 | 35.1 | 28.5 | 26.1 |
| q4 · step ~13,912 | 121 | 72.6 | 85.1 | 60 | 45.8 | 53.3 |
| q4 · step ~23,187 | 152 | 95.2 | 91.4 | 62.7 | 58 | 82.7 |
| q4 · step ~32,462 | 168 | 102 | 93 | 82.9 | 64.3 | 103 |
| q4 · step ~41,737 | 175 | 116 | 102 | 81.4 | 72.7 | 102 |
| q4 · step ~51,012 | 190 | 119 | 118 | 86.2 | 84.5 | 119 |
| q4 · step ~64,925 | 224 | 128 | 115 | 99.7 | 97.3 | 143 |
| q4 · step ~74,200 | 225 | 142 | 118 | 106 | 114 | 164 |
| q4 · step ~83,475 | 209 | 152 | 116 | 135 | 120 | 159 |
| q4 · step ~92,750 | 227 | 157 | 122 | 129 | 122 | 177 |
| q4 · step ~102,025 | 236 | 165 | 128 | 150 | 132 | 180 |
| q4 · step ~111,300 | 216 | 166 | 136 | 154 | 133 | 198 |

（共 24 个点，均匀取 12 个，含首尾）

所有层里最大的 |logit|（rank 0 的第一个 micro-batch）。

**〔视图：gate 更新幅度〕**

| 横轴 | DSV3 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE |
|---|---|---|---|---|---|---|
| q1 · step ~608 | 0.011 | 0.011 | 0.011 | 0.011 | 0.011 | 0.011 |
| q1 · step ~1,825 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 | 0.0102 |
| q1 · step ~3,041 | 0.0093 | 0.0093 | 0.0093 | 0.0093 | 0.0093 | 0.0093 |
| q1 · step ~4,258 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 | 0.0084 |
| q1 · step ~5,475 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 | 0.0075 |
| q1 · step ~6,691 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 | 0.0067 |
| q1 · step ~8,516 | 0.0053 | 0.0053 | 0.0053 | 0.0053 | 0.0053 | 0.0053 |
| q1 · step ~9,733 | 0.0045 | 0.0045 | 0.0045 | 0.0045 | 0.0045 | 0.0045 |
| q1 · step ~10,950 | 0.0037 | 0.0037 | 0.0037 | 0.0037 | 0.0037 | 0.0037 |
| q1 · step ~12,166 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0029 | 0.0029 |
| q1 · step ~13,383 | 0.0021 | 0.002 | 0.0021 | 0.0021 | 0.0021 | 0.0021 |
| q1 · step ~14,600 | 0.0008 | 0.0008 | 0.0008 | 0.0008 | 0.0008 | 0.0008 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE |
|---|---|---|---|---|---|---|
| q2 · step ~1,412 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 |
| q2 · step ~4,237 | 0.0079 | 0.0079 | 0.0079 | 0.0079 | 0.0079 | 0.0079 |
| q2 · step ~7,062 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0073 | 0.0073 |
| q2 · step ~9,887 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 |
| q2 · step ~12,712 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 | 0.0059 |
| q2 · step ~15,537 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 |
| q2 · step ~19,775 | 0.0043 | 0.0043 | 0.0043 | 0.0043 | 0.0043 | 0.0043 |
| q2 · step ~22,600 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 |
| q2 · step ~25,425 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 |
| q2 · step ~28,250 | 0.0023 | 0.0023 | 0.0024 | 0.0024 | 0.0024 | 0.0023 |
| q2 · step ~31,075 | 0.0016 | 0.0016 | 0.0017 | 0.0016 | 0.0017 | 0.0016 |
| q2 · step ~33,900 | 0.0005 | 0.0005 | 0.0005 | 0.0005 | 0.0005 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE |
|---|---|---|---|---|---|---|
| q3 · step ~2,712 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 | 0.0071 |
| q3 · step ~8,137 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 |
| q3 · step ~13,562 | 0.006 | 0.006 | 0.006 | 0.006 | 0.006 | 0.006 |
| q3 · step ~18,987 | 0.0055 | 0.0055 | 0.0055 | 0.0055 | 0.0055 | 0.0055 |
| q3 · step ~24,412 | 0.0049 | 0.0049 | 0.005 | 0.005 | 0.005 | 0.005 |
| q3 · step ~29,837 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 |
| q3 · step ~37,975 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 |
| q3 · step ~43,400 | 0.0031 | 0.0031 | 0.0031 | 0.0031 | 0.0031 | 0.0031 |
| q3 · step ~48,825 | 0.0026 | 0.0025 | 0.0026 | 0.0026 | 0.0026 | 0.0026 |
| q3 · step ~54,250 | 0.002 | 0.002 | 0.0021 | 0.0021 | 0.0021 | 0.002 |
| q3 · step ~59,675 | 0.0014 | 0.0014 | 0.0015 | 0.0014 | 0.0015 | 0.0014 |
| q3 · step ~65,100 | 0.0005 | 0.0005 | 0.0005 | 0.0005 | 0.0005 | 0.0005 |

（共 24 个点，均匀取 12 个，含首尾）

| 横轴 | DSV3 · 第 0 层 dense | DSV3 · 全 MoE | bias + 负熵 · 第 0 层 dense | bias + 负熵 · 全 MoE | 只用负熵 · 第 0 层 dense | 只用负熵 · 全 MoE |
|---|---|---|---|---|---|---|
| q4 · step ~4,637 | 0.0056 | 0.0056 | 0.0056 | 0.0056 | 0.0056 | 0.0056 |
| q4 · step ~13,912 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 | 0.0052 |
| q4 · step ~23,187 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0048 | 0.0048 |
| q4 · step ~32,462 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 | 0.0044 |
| q4 · step ~41,737 | 0.004 | 0.004 | 0.004 | 0.004 | 0.004 | 0.004 |
| q4 · step ~51,012 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 | 0.0036 |
| q4 · step ~64,925 | 0.003 | 0.0029 | 0.003 | 0.003 | 0.003 | 0.003 |
| q4 · step ~74,200 | 0.0026 | 0.0025 | 0.0026 | 0.0026 | 0.0026 | 0.0026 |
| q4 · step ~83,475 | 0.0021 | 0.0021 | 0.0022 | 0.0022 | 0.0022 | 0.0022 |
| q4 · step ~92,750 | 0.0017 | 0.0017 | 0.0017 | 0.0017 | 0.0017 | 0.0017 |
| q4 · step ~102,025 | 0.0012 | 0.0012 | 0.0012 | 0.0012 | 0.0012 | 0.0012 |
| q4 · step ~111,300 | 0.0004 | 0.0004 | 0.0004 | 0.0004 | 0.0004 | 0.0004 |

（共 24 个点，均匀取 12 个，含首尾）

router 权重这一步的变化量 ÷ 权重大小，各层平均（Boxiang 只作参考，不作判据）。

dense 第 0 层主要救的是只用负熵那组：q1 / q2 / q3 训练结束时 dead expert 从 0.26 / 0.68 / 0.65% 降到 0，MaxVio（最差层）从 8.5 / 9.3 / 6.5 降到 3.4 / 2.4 / 4.4，但仍远高于 DSV3 的约 0.3。不过训练过程中，第 1 层（dense 之后的第一个 MoE 层）仍有 dead expert：q2 前半段约 11–12 个，q3 大部分时间 18–25 个，到训练末尾才降到 0。DSV3 和 bias + 负熵加不加 dense 都健康（dead 0，MaxVio 最差层 ≤ 0.36）。
横轴是训练步数，每个点是该步所有 MoE 层的汇总（层平均 / 最差层），不是按层画的。q4 浅橙色实线（bias + 负熵 · 第 0 层 dense）在第 ~44,200 步的尖峰来自最后两层（L34 / L35，MaxVio 约 8.5，L35 有 4 个 dead expert），约 200 步后恢复；同一步只用负熵的 dense run 也跳了一下（来自第 1 层），两个全 MoE run 没有。

### Router 选择，SWS 架构，更杂的实验

0 线 = **DSV3 SWS**（MUONH_FIT_DSV3_SWS）：MuonH，新 LR 公式（fit），纯 CE（不用 KD），128 选 8 MoE，DSV3 router（sigmoid 打分 + expert bias + seq aux 1e-4，gate 用 AdamH、LR ×1），SWA（每 6 层 5 层窗口 2048）+ attention sink。

| 类别 | 线 | 名称 | 具体改动（相对 DSV3 SWS） | 有数据的 rung |
|---|---|---|---|---|
| 负载均衡 |   | 去掉 seq aux（只靠 bias） | 去掉 seq aux 1e-4，只靠 expert bias 均衡（DeepSeek-V3 的“无 aux loss”做法）。 | q0, q1, q2, q3 |
| 负载均衡 |   | 去掉 bias（只靠 seq aux） | 关掉 expert bias，只靠 seq aux 1e-4 均衡（和上一行互为镜像）。 | q0, q1, q2, q3 |
| 负载均衡 |   | 都去掉 | bias 和 aux 都去掉，完全不做负载均衡；作为下限参照，预计会出现 dead expert。 | q0 |
| 负载均衡 |   | aux 按 micro-batch | 按序列的 seq aux 换成按 micro-batch（32K token）统计的 Switch aux，系数仍是 1e-4；bias 保留。测的是统计范围（文献：micro-batch 最差，序列其次，global batch 最好）。 | q0 |
| 负载均衡 |   | seq aux ×10 | seq aux 系数加大 10 倍（1e-4 → 1e-3），bias 保留。 | q0, q1, q2, q3 |
| bias γ / 打分 |   | γ 1e-4 | expert bias 每步的调整量 γ 从 1e-3 降到 1e-4（调得慢 10 倍）。 | q0 |
| bias γ / 打分 |   | γ 1e-2 | γ 从 1e-3 升到 1e-2（调得快 10 倍；DeepSeek-V3 也扫过 γ）。 | q0 |
| bias γ / 打分 |   | softmax 打分 | 打分从 sigmoid 换成 softmax（选出 top-8 后在这 8 个里重新归一化），bias 和 seq aux 保留（LongCat 式 softmax + bias）。 | 还在训练 / 评测 |
| 缩放 / shared / 正则 |   | routed scaling 2.5 | 被选中 8 个 expert 的权重（加起来 = 1）整体乘 2.5 再相加，即 routed expert 的输出放大 2.5 倍（DeepSeek-V3 的取值）；不加 shared expert。 | q0 |
| 缩放 / shared / 正则 |   | +1 shared expert | 每层加 1 个 shared expert：所有 token 都过它，宽度和一个 routed expert 相同（3h/8，q0 是 192）；权重缩放保持 1。不是等参数，激活参数约多 7–8%。 | q0 |
| 缩放 / shared / 正则 |   | shared + scaling 2.5 | 上面两项一起加：1 个 shared expert + routed scaling 2.5，也就是完整的 DeepSeek-V3 MoE 设置。不是等参数，激活参数约多 7–8%。 | q0, q1, q2, q3 |
| 缩放 / shared / 正则 |   | z-loss 1e-3 | 对 router logit 加 z-loss 1e-3（ST-MoE / OLMoE 的做法）：惩罚 logit 的 log-sum-exp 的平方，防止 logit 变得太大；其余不变。 | q0 |
| gate 优化器 / LR |   | router LR ×0.19 | gate（router 权重）仍用 AdamH，LR 降到主体 LR 的 0.19 倍。 | q0 |
| gate 优化器 / LR |   | router LR ×0.5 | gate 用 AdamH，LR = 主体 LR × 0.5。 | q0, q1, q2, q3 |
| gate 优化器 / LR |   | router LR ×2 | gate 用 AdamH，LR = 主体 LR × 2。 | q0, q1, q2, q3 |
| gate 优化器 / LR |   | MuonH gate | gate 改用 MuonH 更新（在球面上），LR 同主体；GLM-4.5 是唯一公开在 router 上用 Muon 的模型。 | q0, q1, q2, q3 |
| gate 优化器 / LR |   | AdamW gate ×0.19 | gate 改用普通 AdamW（wd 0），LR = 主体 LR × 0.19（AdamW 规则下 router 的 LR）；就是全注意力上 B2 那组的设置搬到 SWS 上。 | q0, q1 |

**各组 − DSV3 SWS（鼠标移到某个 rung 看所有组的数值）**

**〔指标：overall_tsqw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| z-loss 1e-3 | 0.0294 | · | · | · |
| seq aux ×10 | 0.0098 | 0.0127 | 0.0115 | 0.0126 |
| MuonH gate | 0.0090 | -0.0041 | 0.0017 | 0.0026 |
| router LR ×0.19 | 0.0083 | · | · | · |
| router LR ×2 | 0.0053 | 0.0034 | 0.0024 | 0.0035 |
| routed scaling 2.5 | 0.0043 | · | · | · |
| AdamW gate ×0.19 | 0.0042 | 0.0060 | · | · |
| γ 1e-2 | 0.0024 | · | · | · |
| router LR ×0.5 | 0.0023 | -0.0021 | 0.0092 | 0.0011 |
| γ 1e-4 | 0.0018 | · | · | · |
| aux 按 micro-batch | 0.0008 | · | · | · |
| 去掉 seq aux（只靠 bias） | -0.0007 | -0.0010 | 0.0003 | -0.0048 |
| 都去掉 | -0.0032 | · | · | · |
| 去掉 bias（只靠 seq aux） | -0.0040 | -0.0013 | -0.0048 | -0.0013 |
| shared + scaling 2.5 | -0.0185 | -0.0268 | -0.0259 | -0.0249 |
| +1 shared expert | -0.0221 | · | · | · |

**〔指标：overall_tw〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| z-loss 1e-3 | 0.0318 | · | · | · |
| seq aux ×10 | 0.0103 | 0.0136 | 0.0123 | 0.0133 |
| MuonH gate | 0.0103 | -0.0040 | 0.0023 | 0.0027 |
| router LR ×0.19 | 0.0085 | · | · | · |
| router LR ×2 | 0.0054 | 0.0046 | 0.0031 | 0.0036 |
| routed scaling 2.5 | 0.0048 | · | · | · |
| AdamW gate ×0.19 | 0.0042 | 0.0067 | · | · |
| γ 1e-2 | 0.0027 | · | · | · |
| router LR ×0.5 | 0.0024 | -0.0024 | 0.0107 | 0.0009 |
| γ 1e-4 | 0.0020 | · | · | · |
| aux 按 micro-batch | 0.0010 | · | · | · |
| 去掉 seq aux（只靠 bias） | -0.0001 | -0.0008 | 0.0008 | -0.0050 |
| 都去掉 | -0.0029 | · | · | · |
| 去掉 bias（只靠 seq aux） | -0.0034 | -0.0009 | -0.0044 | -0.0015 |
| shared + scaling 2.5 | -0.0181 | -0.0271 | -0.0264 | -0.0259 |
| +1 shared expert | -0.0214 | · | · | · |

**〔指标：overall_macro〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| z-loss 1e-3 | 0.0247 | · | · | · |
| seq aux ×10 | 0.0093 | 0.0120 | 0.0105 | 0.0117 |
| router LR ×0.19 | 0.0085 | · | · | · |
| MuonH gate | 0.0057 | -0.0039 | 0.0011 | 0.0026 |
| router LR ×2 | 0.0051 | 0.0019 | 0.0014 | 0.0034 |
| routed scaling 2.5 | 0.0036 | · | · | · |
| AdamW gate ×0.19 | 0.0034 | 0.0053 | · | · |
| router LR ×0.5 | 0.0025 | -0.0013 | 0.0073 | 0.0015 |
| γ 1e-2 | 0.0019 | · | · | · |
| γ 1e-4 | 0.0014 | · | · | · |
| aux 按 micro-batch | 0.0006 | · | · | · |
| 去掉 seq aux（只靠 bias） | -0.0024 | -0.0011 | -0.0004 | -0.0046 |
| 都去掉 | -0.0033 | · | · | · |
| 去掉 bias（只靠 seq aux） | -0.0048 | -0.0020 | -0.0051 | -0.0010 |
| shared + scaling 2.5 | -0.0193 | -0.0263 | -0.0255 | -0.0239 |
| +1 shared expert | -0.0230 | · | · | · |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| z-loss 1e-3 | 0.0342 | · | · | · |
| MuonH gate | 0.0111 | -0.0036 | 0.0020 | 0.0017 |
| seq aux ×10 | 0.0080 | 0.0100 | 0.0088 | 0.0096 |
| router LR ×0.19 | 0.0074 | · | · | · |
| router LR ×2 | 0.0074 | 0.0035 | 0.0020 | 0.0027 |
| AdamW gate ×0.19 | 0.0053 | 0.0044 | · | · |
| routed scaling 2.5 | 0.0041 | · | · | · |
| γ 1e-2 | 0.0032 | · | · | · |
| γ 1e-4 | 0.0031 | · | · | · |
| router LR ×0.5 | 0.0020 | -0.0017 | 0.0078 | 0.0012 |
| aux 按 micro-batch | 0.0011 | · | · | · |
| 去掉 seq aux（只靠 bias） | 0.0004 | 0.0002 | 0.0014 | -0.0032 |
| 都去掉 | -0.0000 | · | · | · |
| 去掉 bias（只靠 seq aux） | -0.0011 | 0.0001 | -0.0032 | -0.0007 |
| shared + scaling 2.5 | -0.0133 | -0.0198 | -0.0187 | -0.0182 |
| +1 shared expert | -0.0183 | · | · | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| z-loss 1e-3 | 0.0381 | · | · | · |
| MuonH gate | 0.0121 | -0.0044 | 0.0036 | 0.0033 |
| seq aux ×10 | 0.0114 | 0.0161 | 0.0147 | 0.0154 |
| router LR ×0.19 | 0.0097 | · | · | · |
| router LR ×2 | 0.0067 | 0.0076 | 0.0051 | 0.0042 |
| routed scaling 2.5 | 0.0061 | · | · | · |
| AdamW gate ×0.19 | 0.0040 | 0.0088 | · | · |
| router LR ×0.5 | 0.0032 | -0.0028 | 0.0151 | 0.0006 |
| γ 1e-2 | 0.0032 | · | · | · |
| γ 1e-4 | 0.0031 | · | · | · |
| aux 按 micro-batch | 0.0019 | · | · | · |
| 去掉 seq aux（只靠 bias） | 0.0005 | -0.0002 | 0.0022 | -0.0060 |
| 都去掉 | -0.0014 | · | · | · |
| 去掉 bias（只靠 seq aux） | -0.0020 | 0.0002 | -0.0037 | -0.0020 |
| shared + scaling 2.5 | -0.0176 | -0.0288 | -0.0288 | -0.0293 |
| +1 shared expert | -0.0203 | · | · | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| seq aux ×10 | 0.0143 | 0.0170 | 0.0136 | 0.0153 |
| router LR ×0.19 | 0.0132 | · | · | · |
| AdamW gate ×0.19 | 0.0058 | 0.0040 | · | · |
| routed scaling 2.5 | 0.0058 | · | · | · |
| router LR ×0.5 | 0.0056 | -0.0032 | 0.0017 | 0.0048 |
| MuonH gate | 0.0052 | -0.0052 | -0.0006 | 0.0049 |
| z-loss 1e-3 | 0.0040 | · | · | · |
| γ 1e-4 | 0.0005 | · | · | · |
| router LR ×2 | -0.0000 | -0.0049 | -0.0028 | 0.0049 |
| γ 1e-2 | -0.0006 | · | · | · |
| aux 按 micro-batch | -0.0009 | · | · | · |
| 去掉 seq aux（只靠 bias） | -0.0013 | -0.0093 | -0.0077 | -0.0060 |
| 去掉 bias（只靠 seq aux） | -0.0116 | -0.0085 | -0.0096 | -0.0011 |
| 都去掉 | -0.0163 | · | · | · |
| shared + scaling 2.5 | -0.0277 | -0.0339 | -0.0296 | -0.0218 |
| +1 shared expert | -0.0317 | · | · | · |

**〔指标：private_internal〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| z-loss 1e-3 | 0.0258 | · | · | · |
| seq aux ×10 | 0.0087 | 0.0112 | 0.0076 | 0.0090 |
| router LR ×0.19 | 0.0084 | · | · | · |
| MuonH gate | 0.0071 | -0.0037 | 0.0014 | 0.0019 |
| routed scaling 2.5 | 0.0030 | · | · | · |
| router LR ×2 | 0.0029 | 0.0021 | 0.0017 | 0.0019 |
| router LR ×0.5 | 0.0024 | 0.0007 | 0.0079 | 0.0017 |
| AdamW gate ×0.19 | 0.0019 | 0.0055 | · | · |
| aux 按 micro-batch | 0.0018 | · | · | · |
| γ 1e-2 | 0.0014 | · | · | · |
| γ 1e-4 | 0.0008 | · | · | · |
| 去掉 seq aux（只靠 bias） | -0.0002 | 0.0019 | 0.0003 | -0.0045 |
| 都去掉 | -0.0052 | · | · | · |
| 去掉 bias（只靠 seq aux） | -0.0071 | -0.0016 | -0.0054 | -0.0017 |
| shared + scaling 2.5 | -0.0167 | -0.0229 | -0.0250 | -0.0231 |
| +1 shared expert | -0.0220 | · | · | · |

### Latent MoE

前两条线的 0 线 = **PROD1_DPSK**（PROD v1）：SWA 512 局部:全局 5:1 + sink，DSV3 router，第 0 层 dense，8 + 1 shared expert，32K 训练 + 文档间 mask，MuonH，纯 CE
latent MoE（Kimi K3 的形式）：MoE 先把 h 维投影到 d = h/2，routed expert 在 d 维上算，RMSNorm 后再投影回 h；router 和 shared expert 仍在 h 维。
数值 = 该线 − 它的对照（对照见下表 Change ID 列：前两条和第四条是 PROD1_DPSK，第三条是 PROD1_DPSK_LATENT2；我们的 115 split doc-isolated 评测，seed 1）。这些 run 都是 32K 训练：每个 checkpoint 只 load 一次，同一个 job 出 8K 窗口和 32K 窗口两份分数（图上方 tab 切换）。

|   | 名称 | 改动 | 有数据的 rung |
|---|---|---|---|
|   | latent MoE（等参数） | PROD1_DPSK_LATENT2：d = h/2，256 个 routed expert（宽 3h/8）选 16 个；总参数、routed FLOP、all-to-all 都和 0 线相同（只多两个投影，约每层 8%） | q0 8K, q0 32K, q1 8K, q1 32K, q2 8K, q2 32K, q3 8K, q3 32K, q4 8K, q4 32K |
|   | latent MoE，expert ×2 | PROD1_DPSK_LATENT2_E2X：在上一条基础上把 routed expert 翻倍到 512 个，仍选 16 个。每个 token 的计算量不变，但 routed 参数 ×2（不是等参数） | q0 8K, q0 32K, q1 8K, q1 32K, q2 8K, q2 32K, q3 8K, q3 32K, q4 8K, q4 32K |
|   | expert ×2（有 latent） | PROD1_DPSK_LATENT2_E2X − PROD1_DPSK_LATENT2（这条线的 0 线不同）：两边都有 latent，只把 routed expert 从 256 个加到 512 个，仍选 16 个，看 expert ×2 单独的作用 | q0 8K, q0 32K, q1 8K, q1 32K, q2 8K, q2 32K, q3 8K, q3 32K, q4 8K, q4 32K |
|   | expert ×2（无 latent） | PROD1_DPSK_E2X − PROD1_DPSK：不加 latent，routed expert 从 128 个加到 256 个，仍选 8 个；每个 token 计算量不变，routed 参数 ×2。和上一条对比：expert ×2 在有 / 没有 latent 时的作用 | q0 8K, q0 32K, q1 8K, q1 32K, q2 8K, q2 32K, q3 8K, q3 32K |

**各线 − 各自的对照（越负越好；数值见图下的表）**

**〔指标：overall_tsqw〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0091 | -0.0140 | -0.0192 | -0.0187 | -0.0188 |
| expert ×2（有 latent） | -0.0367 | -0.0355 | -0.0264 | -0.0243 | -0.0210 |
| expert ×2（无 latent） | -0.0370 | -0.0324 | -0.0286 | -0.0240 | · |
| latent MoE，expert ×2 | -0.0458 | -0.0495 | -0.0456 | -0.0430 | -0.0399 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0091 | -0.0140 | -0.0192 | -0.0187 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0458 | -0.0495 | -0.0456 | -0.0430 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0367 | -0.0355 | -0.0264 | -0.0243 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0370 | -0.0324 | -0.0286 | -0.0240 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0035 | -0.0054 | -0.0075 | -0.0073 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0178 | -0.0192 | -0.0178 | -0.0167 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0143 | -0.0138 | -0.0103 | -0.0095 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0144 | -0.0126 | -0.0111 | -0.0094 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0095 | -0.0139 | -0.0191 | -0.0185 | -0.0186 |
| expert ×2（有 latent） | -0.0358 | -0.0348 | -0.0256 | -0.0238 | -0.0205 |
| expert ×2（无 latent） | -0.0362 | -0.0317 | -0.0280 | -0.0235 | · |
| latent MoE，expert ×2 | -0.0453 | -0.0487 | -0.0448 | -0.0423 | -0.0391 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0095 | -0.0139 | -0.0191 | -0.0185 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0453 | -0.0487 | -0.0448 | -0.0423 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0358 | -0.0348 | -0.0256 | -0.0238 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0362 | -0.0317 | -0.0280 | -0.0235 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0037 | -0.0054 | -0.0074 | -0.0072 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0176 | -0.0189 | -0.0174 | -0.0164 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0139 | -0.0135 | -0.0100 | -0.0093 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0141 | -0.0123 | -0.0109 | -0.0092 |

**〔指标：overall_tw〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0096 | -0.0139 | -0.0199 | -0.0194 | -0.0196 |
| expert ×2（有 latent） | -0.0367 | -0.0364 | -0.0265 | -0.0245 | -0.0210 |
| expert ×2（无 latent） | -0.0370 | -0.0322 | -0.0287 | -0.0243 | · |
| latent MoE，expert ×2 | -0.0462 | -0.0503 | -0.0463 | -0.0439 | -0.0406 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0096 | -0.0139 | -0.0199 | -0.0194 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0462 | -0.0503 | -0.0463 | -0.0439 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0367 | -0.0364 | -0.0265 | -0.0245 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0370 | -0.0322 | -0.0287 | -0.0243 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0038 | -0.0055 | -0.0078 | -0.0076 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0182 | -0.0197 | -0.0182 | -0.0173 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0144 | -0.0143 | -0.0104 | -0.0096 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0145 | -0.0127 | -0.0113 | -0.0095 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0099 | -0.0138 | -0.0198 | -0.0192 | -0.0194 |
| expert ×2（有 latent） | -0.0359 | -0.0357 | -0.0257 | -0.0240 | -0.0205 |
| expert ×2（无 latent） | -0.0361 | -0.0316 | -0.0282 | -0.0238 | · |
| latent MoE，expert ×2 | -0.0457 | -0.0495 | -0.0456 | -0.0432 | -0.0399 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0099 | -0.0138 | -0.0198 | -0.0192 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0457 | -0.0495 | -0.0456 | -0.0432 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0359 | -0.0357 | -0.0257 | -0.0240 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0361 | -0.0316 | -0.0282 | -0.0238 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0039 | -0.0054 | -0.0078 | -0.0075 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0180 | -0.0194 | -0.0179 | -0.0170 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0141 | -0.0140 | -0.0101 | -0.0094 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0142 | -0.0124 | -0.0111 | -0.0094 |

**〔指标：overall_macro〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0094 | -0.0141 | -0.0184 | -0.0181 | -0.0182 |
| expert ×2（有 latent） | -0.0358 | -0.0337 | -0.0255 | -0.0233 | -0.0203 |
| expert ×2（无 latent） | -0.0364 | -0.0316 | -0.0277 | -0.0229 | · |
| latent MoE，expert ×2 | -0.0452 | -0.0478 | -0.0440 | -0.0414 | -0.0385 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0094 | -0.0141 | -0.0184 | -0.0181 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0452 | -0.0478 | -0.0440 | -0.0414 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0358 | -0.0337 | -0.0255 | -0.0233 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0364 | -0.0316 | -0.0277 | -0.0229 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0035 | -0.0053 | -0.0069 | -0.0068 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0170 | -0.0181 | -0.0166 | -0.0157 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0135 | -0.0128 | -0.0097 | -0.0088 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0137 | -0.0120 | -0.0105 | -0.0087 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0097 | -0.0140 | -0.0183 | -0.0180 | -0.0180 |
| expert ×2（有 latent） | -0.0352 | -0.0332 | -0.0250 | -0.0229 | -0.0199 |
| expert ×2（无 latent） | -0.0357 | -0.0311 | -0.0273 | -0.0226 | · |
| latent MoE，expert ×2 | -0.0449 | -0.0472 | -0.0433 | -0.0409 | -0.0380 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0097 | -0.0140 | -0.0183 | -0.0180 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0449 | -0.0472 | -0.0433 | -0.0409 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0352 | -0.0332 | -0.0250 | -0.0229 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0357 | -0.0311 | -0.0273 | -0.0226 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0036 | -0.0053 | -0.0069 | -0.0068 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0169 | -0.0178 | -0.0164 | -0.0154 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0133 | -0.0126 | -0.0094 | -0.0087 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0135 | -0.0118 | -0.0103 | -0.0086 |

**〔指标：val_v2〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0067 | -0.0102 | -0.0131 | -0.0139 | -0.0137 |
| expert ×2（无 latent） | -0.0310 | -0.0265 | -0.0230 | -0.0203 | · |
| expert ×2（有 latent） | -0.0318 | -0.0281 | -0.0224 | -0.0197 | -0.0185 |
| latent MoE，expert ×2 | -0.0385 | -0.0383 | -0.0355 | -0.0336 | -0.0323 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0067 | -0.0102 | -0.0131 | -0.0139 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0385 | -0.0383 | -0.0355 | -0.0336 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0318 | -0.0281 | -0.0224 | -0.0197 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0310 | -0.0265 | -0.0230 | -0.0203 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0027 | -0.0041 | -0.0053 | -0.0057 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0156 | -0.0156 | -0.0144 | -0.0137 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0129 | -0.0114 | -0.0091 | -0.0080 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0126 | -0.0108 | -0.0094 | -0.0083 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0072 | -0.0097 | -0.0130 | -0.0133 | -0.0134 |
| expert ×2（无 latent） | -0.0296 | -0.0252 | -0.0219 | -0.0196 | · |
| expert ×2（有 latent） | -0.0304 | -0.0270 | -0.0211 | -0.0189 | -0.0175 |
| latent MoE，expert ×2 | -0.0376 | -0.0367 | -0.0341 | -0.0322 | -0.0310 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0072 | -0.0097 | -0.0130 | -0.0133 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0376 | -0.0367 | -0.0341 | -0.0322 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0304 | -0.0270 | -0.0211 | -0.0189 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0296 | -0.0252 | -0.0219 | -0.0196 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0029 | -0.0040 | -0.0053 | -0.0054 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0153 | -0.0149 | -0.0139 | -0.0131 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0124 | -0.0110 | -0.0086 | -0.0077 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0120 | -0.0103 | -0.0089 | -0.0080 |

**〔指标：uncheatable〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0115 | -0.0142 | -0.0220 | -0.0217 | -0.0221 |
| expert ×2（无 latent） | -0.0367 | -0.0317 | -0.0287 | -0.0242 | · |
| expert ×2（有 latent） | -0.0368 | -0.0381 | -0.0263 | -0.0246 | -0.0200 |
| latent MoE，expert ×2 | -0.0483 | -0.0523 | -0.0483 | -0.0463 | -0.0422 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0115 | -0.0142 | -0.0220 | -0.0217 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0483 | -0.0523 | -0.0483 | -0.0463 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0368 | -0.0381 | -0.0263 | -0.0246 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0367 | -0.0317 | -0.0287 | -0.0242 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0045 | -0.0055 | -0.0085 | -0.0084 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0188 | -0.0203 | -0.0187 | -0.0180 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0143 | -0.0148 | -0.0102 | -0.0095 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0142 | -0.0123 | -0.0111 | -0.0094 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0116 | -0.0142 | -0.0219 | -0.0216 | -0.0219 |
| expert ×2（无 latent） | -0.0360 | -0.0314 | -0.0284 | -0.0239 | · |
| expert ×2（有 latent） | -0.0364 | -0.0377 | -0.0259 | -0.0243 | -0.0197 |
| latent MoE，expert ×2 | -0.0479 | -0.0519 | -0.0477 | -0.0459 | -0.0416 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0116 | -0.0142 | -0.0219 | -0.0216 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0479 | -0.0519 | -0.0477 | -0.0459 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0364 | -0.0377 | -0.0259 | -0.0243 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0360 | -0.0314 | -0.0284 | -0.0239 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0045 | -0.0055 | -0.0085 | -0.0084 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0186 | -0.0201 | -0.0185 | -0.0178 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0141 | -0.0146 | -0.0100 | -0.0094 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0140 | -0.0122 | -0.0110 | -0.0093 |

**〔指标：codefresh〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0101 | -0.0186 | -0.0209 | -0.0173 | -0.0179 |
| expert ×2（无 latent） | -0.0411 | -0.0373 | -0.0315 | -0.0226 | · |
| expert ×2（有 latent） | -0.0420 | -0.0387 | -0.0295 | -0.0257 | -0.0215 |
| latent MoE，expert ×2 | -0.0521 | -0.0573 | -0.0504 | -0.0430 | -0.0394 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0101 | -0.0186 | -0.0209 | -0.0173 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0521 | -0.0573 | -0.0504 | -0.0430 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0420 | -0.0387 | -0.0295 | -0.0257 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0411 | -0.0373 | -0.0315 | -0.0226 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0037 | -0.0068 | -0.0076 | -0.0063 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0190 | -0.0209 | -0.0184 | -0.0157 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0154 | -0.0142 | -0.0108 | -0.0094 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0150 | -0.0136 | -0.0115 | -0.0083 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0101 | -0.0186 | -0.0209 | -0.0173 | -0.0179 |
| expert ×2（无 latent） | -0.0411 | -0.0373 | -0.0315 | -0.0226 | · |
| expert ×2（有 latent） | -0.0420 | -0.0387 | -0.0295 | -0.0257 | -0.0215 |
| latent MoE，expert ×2 | -0.0521 | -0.0573 | -0.0504 | -0.0430 | -0.0394 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0101 | -0.0186 | -0.0209 | -0.0173 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0521 | -0.0573 | -0.0504 | -0.0430 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0420 | -0.0387 | -0.0295 | -0.0257 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0411 | -0.0373 | -0.0315 | -0.0226 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0037 | -0.0068 | -0.0076 | -0.0063 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0190 | -0.0209 | -0.0184 | -0.0157 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0154 | -0.0142 | -0.0108 | -0.0094 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0150 | -0.0136 | -0.0115 | -0.0083 |

**〔指标：private_internal〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0083 | -0.0118 | -0.0168 | -0.0170 | -0.0170 |
| expert ×2（无 latent） | -0.0292 | -0.0240 | -0.0217 | -0.0162 | · |
| expert ×2（有 latent） | -0.0294 | -0.0267 | -0.0176 | -0.0171 | -0.0145 |
| latent MoE，expert ×2 | -0.0377 | -0.0385 | -0.0344 | -0.0341 | -0.0315 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0083 | -0.0118 | -0.0168 | -0.0170 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0377 | -0.0385 | -0.0344 | -0.0341 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0294 | -0.0267 | -0.0176 | -0.0171 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0292 | -0.0240 | -0.0217 | -0.0162 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2` − `PROD1_DPSK` | -0.0028 | -0.0040 | -0.0056 | -0.0057 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK` | -0.0126 | -0.0129 | -0.0115 | -0.0115 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X` − `PROD1_DPSK_LATENT2` | -0.0099 | -0.0090 | -0.0059 | -0.0057 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X` − `PROD1_DPSK` | -0.0098 | -0.0081 | -0.0073 | -0.0054 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| latent MoE（等参数） | -0.0083 | -0.0118 | -0.0168 | -0.0170 | -0.0170 |
| expert ×2（无 latent） | -0.0293 | -0.0240 | -0.0217 | -0.0162 | · |
| expert ×2（有 latent） | -0.0294 | -0.0267 | -0.0176 | -0.0171 | -0.0145 |
| latent MoE，expert ×2 | -0.0377 | -0.0385 | -0.0343 | -0.0341 | -0.0315 |

Δloss（nats / token，和上图同一单位）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0083 | -0.0118 | -0.0168 | -0.0170 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0377 | -0.0385 | -0.0343 | -0.0341 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0294 | -0.0267 | -0.0176 | -0.0171 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0293 | -0.0240 | -0.0217 | -0.0162 |

Δbpb（bits / byte，按原文字节数换算，不受 tokenizer 影响）

|   |   | Change ID | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|---|---|
|   | latent MoE（等参数） | `PROD1_DPSK_LATENT2_W32K` − `PROD1_DPSK_W32K` | -0.0028 | -0.0040 | -0.0056 | -0.0057 |
|   | latent MoE，expert ×2 | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0126 | -0.0129 | -0.0115 | -0.0115 |
|   | expert ×2（有 latent） | `PROD1_DPSK_LATENT2_E2X_W32K` − `PROD1_DPSK_LATENT2_W32K` | -0.0099 | -0.0090 | -0.0059 | -0.0057 |
|   | expert ×2（无 latent） | `PROD1_DPSK_E2X_W32K` − `PROD1_DPSK_W32K` | -0.0098 | -0.0081 | -0.0073 | -0.0054 |

### 位置编码：NoPE / RoPE / partial RoPE

0 线 = **PROD1_DPSK**（PROD v1）：SWA 层用完整 RoPE（128 维全部旋转），全局层（每 6 层 1 层）NoPE；其余同上一章的 0 线
partial RoPE：每个 head 的 128 维里只有 32 维（1/4）加 RoPE（NeoX 排法，base 1e4），其余 96 维不带位置。
数值 = 该线 − PROD1_DPSK（我们的 115 split doc-isolated 评测，seed 1），8K / 32K 两个窗口同上一章。

|   | 名称 | 改动 | 有数据的 rung |
|---|---|---|---|
|   | SWA 层 1/4 RoPE | PROD1_DPSK_PROPE25：只改 SWA 层，RoPE 1 → 1/4；全局层仍是 NoPE（单变量） | q0 8K, q0 32K, q1 8K, q1 32K, q2 8K, q2 32K |
|   | 所有层 1/4 RoPE | PROD1_DPSK_PROPE25G：SWA 层 RoPE 1 → 1/4，全局层 NoPE → 1/4 RoPE（改了两处；和上一条之差 = 全局层 NoPE vs 1/4 RoPE） | q0 8K, q0 32K, q1 8K, q1 32K, q2 8K, q2 32K |

**各线 − PROD1_DPSK（越负越好；鼠标移到某个 rung 看数值）**

**〔指标：overall_tsqw〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | -0.0002 | -0.0008 | -0.0035 |
| SWA 层 1/4 RoPE | -0.0010 | 0.0006 | -0.0023 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0002 | -0.0007 | -0.0034 |
| SWA 层 1/4 RoPE | -0.0005 | 0.0006 | -0.0022 |

**〔指标：overall_tw〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | -0.0000 | -0.0009 | -0.0037 |
| SWA 层 1/4 RoPE | -0.0011 | 0.0006 | -0.0021 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0004 | -0.0007 | -0.0036 |
| SWA 层 1/4 RoPE | -0.0007 | 0.0006 | -0.0021 |

**〔指标：overall_macro〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | -0.0009 | -0.0011 | -0.0033 |
| SWA 层 1/4 RoPE | -0.0012 | 0.0006 | -0.0026 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | -0.0006 | -0.0010 | -0.0032 |
| SWA 层 1/4 RoPE | -0.0009 | 0.0006 | -0.0025 |

**〔指标：val_v2〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0000 | -0.0009 | -0.0022 |
| SWA 层 1/4 RoPE | -0.0007 | 0.0008 | -0.0018 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0004 | -0.0004 | -0.0023 |
| SWA 层 1/4 RoPE | 0.0002 | 0.0010 | -0.0017 |

**〔指标：uncheatable〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0004 | -0.0011 | -0.0046 |
| SWA 层 1/4 RoPE | -0.0013 | 0.0004 | -0.0018 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0009 | -0.0010 | -0.0045 |
| SWA 层 1/4 RoPE | -0.0008 | 0.0004 | -0.0018 |

**〔指标：codefresh〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0002 | -0.0031 | -0.0042 |
| SWA 层 1/4 RoPE | -0.0021 | -0.0017 | -0.0041 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | 0.0002 | -0.0031 | -0.0042 |
| SWA 层 1/4 RoPE | -0.0021 | -0.0017 | -0.0041 |

**〔指标：private_internal〕**

**〔视图：8K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | -0.0002 | -0.0010 | -0.0035 |
| SWA 层 1/4 RoPE | -0.0029 | 0.0007 | -0.0026 |

**〔视图：32K 窗口〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M |
|---|---|---|---|
| 所有层 1/4 RoPE | -0.0003 | -0.0011 | -0.0035 |
| SWA 层 1/4 RoPE | -0.0030 | 0.0007 | -0.0026 |

### 数据 derisk 和 2.5 vs 2.6

**数据**：80B 的 KD 语料预先打包成 32K 的行（pack plan e9r500：一行由若干文档块拼成，块之间互不 attend），teacher cache = tc_80b，seed 1（plan 固定了数据顺序）。
**实验**：MUONH_FIT 底座在同一份 plan 上训 CE / KD 2.6 / KD 2.5，检查新数据管线、KD 在新数据上的增益，以及 teacher 2.5 对 2.6。KD 都是 α 0.8（KD 0.8 + CE 0.2）、tail = S64Y。
**每个 checkpoint 评两份**：8K 窗口（长文档按 8192 切块，和之前所有实验一样，可直接比较）和 32K 窗口（按 32768 切块，和训练长度一致）。

| 线 | 数据 | 架构 | loss | Change ID（8K 窗口） |
|---|---|---|---|---|
| MUONH_FIT_PP32K | 80B pack plan，32K | MUONH_FIT：softmax router、全注意力、文档 mask | CE | `MUONH_FIT_PP32K` |
| KD 2.6 · MUONH_FIT · 新数据 | 80B pack plan，32K | 同上 | KD，teacher MiMo-2.6-Pro-RL | `KD_MUONH_A0P8_S64Y_FIT_PP32K` |
| KD 2.5 · MUONH_FIT · 新数据 | 80B pack plan，32K | 同上 | KD，teacher MiMo-2.5-Pro-Base | `KD_MUONH_A0P8_S64Y_FIT_MIMO25_PP32K` |
| KD 2.5 · PROD1_DPSK · 新数据 | 80B pack plan，32K | PROD1_DPSK（PROD v1：SWA 512 局部:全局 5:1 + sink、DSV3 router、第 0 层 dense、8 + 1 shared expert、文档 mask） | KD，teacher MiMo-2.5-Pro-Base | `PROD1_DPSK_KD_A0P8_S64Y_MIMO25_PP32K` |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | 650B 数据，8K | MUONH_FIT + 文档 mask | KD，teacher MiMo-2.6-Pro-RL | `KD_MUONH_A0P8_S64Y_FIT_DOCMASK` |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | 45B KD 语料，8K | MUONH_FIT（无文档 mask） | KD，teacher MiMo-2.5-Pro-Base | `KD_MUONH_FIT_A0P8_S64Y_TCS_MIMO25` |
| CE · PROD1_DPSK · 650B 数据（参照） | 650B 数据，32K | PROD1_DPSK，和「KD 2.5 · PROD1_DPSK · 新数据」同一架构；激活参数比 MUONH_FIT 多约 8%，训练 token 也多约 8%（TPP 200 按自己的激活参数算） | CE | `PROD1_DPSK` |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | 650B 数据，32K | PROD1_DPSK + latent MoE（d = h/2），routed expert 512 个选 16 个：每个 token 的计算量和 PROD1_DPSK 基本相同，routed 参数 ×2（不是等参数）；文档 mask | CE | `PROD1_DPSK_LATENT2_E2X` |

所有 KD 组都是 α 0.8（KD 0.8 + CE 0.2），tail = S64Y（top-64 + 采样 tail 4 draws，y 精确），MuonH + 拟合 LR。32K 窗口的评测 Change ID 在后面加 _W32K。虚线 = 之前的同类 run（8K 训练）作参照：KD 2.6 用 650B 数据上的；KD 2.5 在 650B 数据上没有 run，用 45B KD 语料上的（它的 q3 是 TPP 100，不画；只有 8K 窗口）。PROD1_DPSK 和 latent MoE expert ×2 两条参照都是 650B 数据上 32K 训练（加文档 mask）的 CE，所以三个窗口 tab 都画。

**〔指标：overall_tsqw〕**

**〔视图：8K 窗口〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0041 | -0.0033 | 0.0005 | 0.0027 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0325 | -0.0417 | -0.0395 | -0.0397 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0483 | -0.0528 | -0.0517 | -0.0539 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0505 | -0.0556 | -0.0520 | -0.0561 |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | -0.0506 | -0.0529 | -0.0498 | · |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | -0.0575 | -0.0620 | -0.0591 | -0.0617 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0775 | -0.0870 | -0.0882 | -0.0897 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0782 | -0.0912 | -0.0851 | -0.0827 |

**〔视图：32K 窗口〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0280 | -0.0290 | -0.0253 | -0.0229 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0655 | -0.0729 | -0.0695 | -0.0686 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0717 | -0.0781 | -0.0772 | -0.0790 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0737 | -0.0810 | -0.0774 | -0.0810 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.1105 | -0.1179 | -0.1180 | -0.1182 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1108 | -0.1216 | -0.1143 | -0.1109 |

**〔视图：32K 窗口 · 0 线 = 新 CE〕**

**32K 窗口：各线 − MUONH_FIT_PP32K（新数据 CE，32K 窗口）**

0 线 = **MUONH_FIT_PP32K**：同一份 80B pack plan、32K 训练的 CE，也按 32K 窗口评，按 seed 配对。各线和它一样是 32K 窗口分数；负数 = 比新 CE 好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0409 | -0.0439 | -0.0441 | -0.0458 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0437 | -0.0491 | -0.0519 | -0.0561 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0457 | -0.0520 | -0.0520 | -0.0581 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0825 | -0.0889 | -0.0926 | -0.0953 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0862 | -0.0926 | -0.0889 | -0.0880 |

**〔指标：overall_tw〕**

**〔视图：8K 窗口〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0028 | -0.0024 | 0.0008 | 0.0031 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0320 | -0.0427 | -0.0404 | -0.0406 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0490 | -0.0547 | -0.0541 | -0.0565 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0508 | -0.0569 | -0.0537 | -0.0578 |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | -0.0513 | -0.0548 | -0.0518 | · |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | -0.0591 | -0.0643 | -0.0616 | -0.0643 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0782 | -0.0930 | -0.0868 | -0.0846 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0784 | -0.0897 | -0.0915 | -0.0930 |

**〔视图：32K 窗口〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0267 | -0.0279 | -0.0248 | -0.0222 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0640 | -0.0729 | -0.0694 | -0.0686 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0726 | -0.0797 | -0.0794 | -0.0813 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0742 | -0.0821 | -0.0789 | -0.0824 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1097 | -0.1224 | -0.1149 | -0.1118 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.1104 | -0.1195 | -0.1201 | -0.1205 |

**〔视图：32K 窗口 · 0 线 = 新 CE〕**

**32K 窗口：各线 − MUONH_FIT_PP32K（新数据 CE，32K 窗口）**

0 线 = **MUONH_FIT_PP32K**：同一份 80B pack plan、32K 训练的 CE，也按 32K 窗口评，按 seed 配对。各线和它一样是 32K 窗口分数；负数 = 比新 CE 好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0401 | -0.0450 | -0.0446 | -0.0464 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0459 | -0.0518 | -0.0546 | -0.0591 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0474 | -0.0542 | -0.0541 | -0.0602 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0837 | -0.0916 | -0.0954 | -0.0983 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0858 | -0.0945 | -0.0902 | -0.0896 |

**〔指标：overall_macro〕**

**〔视图：8K 窗口〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0049 | -0.0050 | -0.0003 | 0.0022 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0321 | -0.0408 | -0.0384 | -0.0389 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0480 | -0.0522 | -0.0497 | -0.0516 |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | -0.0495 | -0.0509 | -0.0476 | · |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0503 | -0.0553 | -0.0505 | -0.0546 |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | -0.0566 | -0.0609 | -0.0570 | -0.0596 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0762 | -0.0848 | -0.0849 | -0.0864 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0773 | -0.0886 | -0.0824 | -0.0803 |

**〔视图：32K 窗口〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0218 | -0.0232 | -0.0185 | -0.0159 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0554 | -0.0628 | -0.0595 | -0.0591 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0641 | -0.0699 | -0.0677 | -0.0692 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0663 | -0.0733 | -0.0684 | -0.0721 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0995 | -0.1066 | -0.1057 | -0.1063 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1003 | -0.1100 | -0.1028 | -0.1000 |

**〔视图：32K 窗口 · 0 线 = 新 CE〕**

**32K 窗口：各线 − MUONH_FIT_PP32K（新数据 CE，32K 窗口）**

0 线 = **MUONH_FIT_PP32K**：同一份 80B pack plan、32K 训练的 CE，也按 32K 窗口评，按 seed 配对。各线和它一样是 32K 窗口分数；负数 = 比新 CE 好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0389 | -0.0396 | -0.0409 | -0.0432 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0423 | -0.0468 | -0.0491 | -0.0534 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0445 | -0.0501 | -0.0498 | -0.0562 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0778 | -0.0834 | -0.0871 | -0.0904 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0838 | -0.0869 | -0.0843 | -0.0841 |

**〔指标：val_v2〕**

**〔视图：8K 窗口〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0041 | -0.0026 | 0.0004 | 0.0030 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0270 | -0.0316 | -0.0280 | -0.0276 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0362 | -0.0373 | -0.0347 | -0.0366 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0387 | -0.0406 | -0.0379 | -0.0398 |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | -0.0389 | -0.0403 | -0.0366 | · |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | -0.0414 | -0.0432 | -0.0399 | -0.0424 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0622 | -0.0651 | -0.0643 | -0.0648 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0654 | -0.0699 | -0.0636 | -0.0612 |

**〔视图：32K 窗口〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0460 | -0.0467 | -0.0433 | -0.0412 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0776 | -0.0808 | -0.0782 | -0.0797 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0796 | -0.0843 | -0.0807 | -0.0827 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0844 | -0.0858 | -0.0797 | -0.0775 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.1197 | -0.1187 | -0.1158 | -0.1144 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1220 | -0.1225 | -0.1138 | -0.1097 |

**〔视图：32K 窗口 · 0 线 = 新 CE〕**

**32K 窗口：各线 − MUONH_FIT_PP32K（新数据 CE，32K 窗口）**

0 线 = **MUONH_FIT_PP32K**：同一份 80B pack plan、32K 训练的 CE，也按 32K 窗口评，按 seed 配对。各线和它一样是 32K 窗口分数；负数 = 比新 CE 好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| KD 2.6 · MUONH_FIT · 新数据 | -0.0316 | -0.0341 | -0.0349 | -0.0385 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0336 | -0.0376 | -0.0374 | -0.0415 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0401 | -0.0391 | -0.0364 | -0.0363 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0737 | -0.0721 | -0.0724 | -0.0732 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0777 | -0.0758 | -0.0705 | -0.0685 |

**〔指标：uncheatable〕**

**〔视图：8K 窗口〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | 0.0006 | -0.0009 | 0.0018 | 0.0045 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0302 | -0.0466 | -0.0435 | -0.0442 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0517 | -0.0613 | -0.0606 | -0.0633 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0524 | -0.0617 | -0.0583 | -0.0625 |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | -0.0538 | -0.0604 | -0.0570 | · |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | -0.0627 | -0.0708 | -0.0682 | -0.0708 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0785 | -0.0990 | -0.0918 | -0.0905 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0817 | -0.0985 | -0.1008 | -0.1027 |

**〔视图：32K 窗口〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0229 | -0.0245 | -0.0217 | -0.0192 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0564 | -0.0719 | -0.0687 | -0.0691 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0749 | -0.0844 | -0.0836 | -0.0863 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0755 | -0.0850 | -0.0814 | -0.0854 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.1043 | -0.1238 | -0.1165 | -0.1150 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.1080 | -0.1240 | -0.1261 | -0.1276 |

**〔视图：32K 窗口 · 0 线 = 新 CE〕**

**32K 窗口：各线 − MUONH_FIT_PP32K（新数据 CE，32K 窗口）**

0 线 = **MUONH_FIT_PP32K**：同一份 80B pack plan、32K 训练的 CE，也按 32K 窗口评，按 seed 配对。各线和它一样是 32K 窗口分数；负数 = 比新 CE 好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0368 | -0.0474 | -0.0471 | -0.0499 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0520 | -0.0598 | -0.0619 | -0.0671 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0526 | -0.0605 | -0.0598 | -0.0662 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0848 | -0.0993 | -0.0948 | -0.0958 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0851 | -0.0994 | -0.1044 | -0.1084 |

**〔指标：codefresh〕**

**〔视图：8K 窗口〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0119 | -0.0087 | 0.0041 | 0.0074 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0386 | -0.0429 | -0.0416 | -0.0431 |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | -0.0567 | -0.0497 | -0.0477 | · |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0613 | -0.0642 | -0.0541 | -0.0598 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0618 | -0.0611 | -0.0591 | -0.0599 |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | -0.0756 | -0.0764 | -0.0725 | -0.0740 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0853 | -0.0890 | -0.0872 | -0.0894 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0907 | -0.1002 | -0.0920 | -0.0861 |

**〔视图：32K 窗口〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0119 | -0.0087 | 0.0041 | 0.0074 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0386 | -0.0429 | -0.0416 | -0.0431 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0613 | -0.0642 | -0.0541 | -0.0598 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0618 | -0.0611 | -0.0591 | -0.0599 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0853 | -0.0890 | -0.0872 | -0.0894 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0907 | -0.1002 | -0.0920 | -0.0861 |

**〔视图：32K 窗口 · 0 线 = 新 CE〕**

**32K 窗口：各线 − MUONH_FIT_PP32K（新数据 CE，32K 窗口）**

0 线 = **MUONH_FIT_PP32K**：同一份 80B pack plan、32K 训练的 CE，也按 32K 窗口评，按 seed 配对。各线和它一样是 32K 窗口分数；负数 = 比新 CE 好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0348 | -0.0343 | -0.0457 | -0.0505 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0494 | -0.0555 | -0.0582 | -0.0672 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0499 | -0.0525 | -0.0632 | -0.0673 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0734 | -0.0803 | -0.0912 | -0.0968 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0869 | -0.0916 | -0.0961 | -0.0935 |

**〔指标：private_internal〕**

**〔视图：8K 窗口〕**

**8K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**：650B 数据、8K 训练、MuonH、拟合 LR、CE、softmax router、全注意力（和本报告其他章节同一条 0 线）。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0076 | -0.0074 | -0.0038 | -0.0015 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0262 | -0.0366 | -0.0355 | -0.0368 |
| KD 2.5 · MUONH_FIT · 45B 语料（参照） | -0.0436 | -0.0426 | -0.0412 | · |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0438 | -0.0480 | -0.0442 | -0.0462 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0448 | -0.0489 | -0.0444 | -0.0485 |
| KD 2.6 · MUONH_FIT · 650B 数据（参照） | -0.0477 | -0.0525 | -0.0480 | -0.0513 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0639 | -0.0752 | -0.0699 | -0.0710 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0663 | -0.0752 | -0.0752 | -0.0784 |

**〔视图：32K 窗口〕**

**32K 窗口：各线 − MUONH_FIT**

0 线 = **MUONH_FIT**，和 8K 窗口 tab 同一条（它是 8K 训练，用的就是它的 8K 窗口分数，只作基准参考）；各线是 32K 窗口的分数。负数 = 更好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MUONH_FIT_PP32K | -0.0096 | -0.0093 | -0.0057 | -0.0033 |
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0280 | -0.0384 | -0.0373 | -0.0385 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0458 | -0.0498 | -0.0460 | -0.0479 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0467 | -0.0507 | -0.0461 | -0.0502 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0657 | -0.0769 | -0.0716 | -0.0727 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0682 | -0.0770 | -0.0770 | -0.0801 |

**〔视图：32K 窗口 · 0 线 = 新 CE〕**

**32K 窗口：各线 − MUONH_FIT_PP32K（新数据 CE，32K 窗口）**

0 线 = **MUONH_FIT_PP32K**：同一份 80B pack plan、32K 训练的 CE，也按 32K 窗口评，按 seed 配对。各线和它一样是 32K 窗口分数；负数 = 比新 CE 好。

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| CE · PROD1_DPSK · 650B 数据（参照） | -0.0221 | -0.0291 | -0.0316 | -0.0352 |
| KD 2.6 · MUONH_FIT · 新数据 | -0.0361 | -0.0405 | -0.0403 | -0.0446 |
| KD 2.5 · MUONH_FIT · 新数据 | -0.0371 | -0.0414 | -0.0405 | -0.0469 |
| KD 2.5 · PROD1_DPSK · 新数据 | -0.0586 | -0.0677 | -0.0713 | -0.0768 |
| CE · PROD1_DPSK + latent MoE，expert ×2 · 650B 数据（参照） | -0.0597 | -0.0676 | -0.0659 | -0.0693 |

## 页签：LR 拟合实验

最优 LR 的扫描与拟合（MuonH 网格、Muon 网格、深度 × 宽度假设检查）。数据同 doc-isolated tab（我们的评测）。

### MuonH 学习率：每个格子找最优 LR（同一 MuonH、CE）

本节固定只看 **overall_tsqw**（token-sqrt-weighted：全部 7 个集合，即 val_v2、uncheatable、codefresh、v3small、private_internal、pile_test、**pile_10k**，各自的 token 加权 loss 再按 √token 数加权平均；权重约 uncheatable 31%、pile_test 23%、val_v2 15%、codefresh 13%、pile_10k 8%、private_internal 5%、v3small 5%，介于 tw 和 macro 之间，避免最长或最短的集合主导；和 overall_tw / macro 不同，pile_10k 也算在内），不随上方的指标切换。 每个格子 = 一个固定的（模型大小，训练 token 数）。格子里按 HyperP 公式算出的 LR 的 0.5 / 0.7 / 1 / 1.2 / 1.4 / 2（/ 2.8 / 4）倍各训一个模型，纵轴 = 相对该格 1× 的 loss 差（越低越好）；格子里的大数字 = 拟合出的最优倍数 **m***（抛物线顶点，可能外推到已测倍数之外；m* > 1 表示公式算低了），下面是对应的绝对 LR **η***（括号里是该格 1× 的 LR，即 HyperP 公式按层数和训练 token 数算出的 LR）和最优点比 1× 好多少；主线 TPP 200 的格子沿对角线排列；**鼠标移到格子上显示该格的 LR 测试曲线**（虚线 = 在 log(倍数) 上拟合的抛物线，橙线 = m*）。同一列看深度、q0 一行看训练量。**不同格子的训练量不同，只在格子内部比较。**空白 = 不在设计里。 **所有倍数都相对 ArchScale 原版公式 η = 0.016 × (L/8)^−0.5 × (T/10.4B)^−0.32，由每个 run 实际的峰值 LR 计算（不看 Change ID 的名字），不随 ladder 改用的新公式变化。**

|   | 9.6B token | ~30B token | 71.1B token | 86.4B token | 136.6B token |
|---|---|---|---|---|---|
| q0<br>12 层 · 48M | 主线 TPP 200 · 1.23× · η* = 0.0165 (1× = 0.0134) · -0.0024 vs 1× · 16 个点（3 个 seed） | 28.8B，TPP 600 · 1.32× · η* = 0.0125 (1× = 0.0094) · -0.0050 vs 1× · 5 个点 |   | 86.4B，TPP 1800 · 1.51× · η* = 0.0100 (1× = 0.0066) · -0.0058 vs 1× · 5 个点 |   |
| q1<br>18 层 · 154M | 9.6B，TPP 62（IT4577） · 1.48× · η* = 0.0162 (1× = 0.0109) · -0.0149 vs 1× · 5 个点 | 主线 TPP 200 · 1.52× · η* = 0.0114 (1× = 0.0075) · -0.0117 vs 1× · 5 个点 |   |   |   |
| q2<br>24 层 · 356M | 9.6B，TPP 27（IT4577） · 1.62× · η* = 0.0153 (1× = 0.0095) · -0.0232 vs 1× · 15 个点（3 个 seed） | 30.8B，TPP 87 · 1.70× · η* = 0.0111 (1× = 0.0065) · -0.0189 vs 1× · 5 个点 | 主线 TPP 200 · 1.73× · η* = 0.0086 (1× = 0.0050) · -0.0169 vs 1× · 5 个点 |   |   |
| q3<br>30 层 · 683M | 9.6B，TPP 14（IT4577） · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点 | 30.8B，TPP 45 · 1.76× · η* = 0.0103 (1× = 0.0058) · -0.0278 vs 1× · 6 个点 |   |   | 主线 TPP 200（不在 TODO 3 里） · 待测1× = 0.0036 |
| q4<br>36 层 · 1.17B | 9.6B，TPP 8（IT4577） · 1.76× · η* = 0.0136 (1× = 0.0077) · -0.0391 vs 1× · 5 个点 |   |   |   |   |
| q5<br>42 层 · 1.84B | 9.6B，TPP 5（IT4577） · 1.82× · η* = 0.0131 (1× = 0.0072) · -0.0400 vs 1× · 5 个点 |   |   |   |   |
| q6<br>48 层 · 2.73B | 9.6B，TPP 3.5（IT4577） · 1.80× · η* = 0.0121 (1× = 0.0067) · -0.0425 vs 1× · 5 个点 |   |   |   |   |

**LR 扫描点：q0 / 9.6B token**（格子：主线 TPP 200 · 1.23× · η* = 0.0165 (1× = 0.0134) · -0.0024 vs 1× · 16 个点（3 个 seed））

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.699967× (η = 0.00938) · seed 3 | +0.0260 vs 1× (按 seed 偏移对齐) |
| q0 · 0.99974× (η = 0.01340) · seed 3 | +0.0015 vs 1× (按 seed 偏移对齐) |
| q0 · 1.19969× (η = 0.01608) · seed 3 | -0.0008 vs 1× (按 seed 偏移对齐) |
| q0 · 1.39964× (η = 0.01876) · seed 3 | +0.0021 vs 1× (按 seed 偏移对齐) |
| q0 · 2.00023× (η = 0.02681) · seed 3 | +0.0137 vs 1× (按 seed 偏移对齐) |
| q0 · 0.699967× (η = 0.00938) · seed 2 | +0.0238 vs 1× (按 seed 偏移对齐) |
| q0 · 0.99974× (η = 0.01340) · seed 2 | +0.0016 vs 1× (按 seed 偏移对齐) |
| q0 · 1.19969× (η = 0.01608) · seed 2 | -0.0005 vs 1× (按 seed 偏移对齐) |
| q0 · 1.39964× (η = 0.01876) · seed 2 | -0.0016 vs 1× (按 seed 偏移对齐) |
| q0 · 2.00023× (η = 0.02681) · seed 2 | +0.0193 vs 1× (按 seed 偏移对齐) |
| q0 · 0.500019× (η = 0.00670) · seed 1 | +0.0705 vs 1× |
| q0 · 0.699967× (η = 0.00938) · seed 1 | +0.0264 vs 1× |
| q0 · 0.99974× (η = 0.01340) · seed 1 | +0.0000 vs 1× |
| q0 · 1.19969× (η = 0.01608) · seed 1 | -0.0038 vs 1× |
| q0 · 1.39964× (η = 0.01876) · seed 1 | -0.0026 vs 1× |
| q0 · 2.00023× (η = 0.02681) · seed 1 | +0.0216 vs 1× |

**LR 扫描点：q0 / ~30B token**（格子：28.8B，TPP 600 · 1.32× · η* = 0.0125 (1× = 0.0094) · -0.0050 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.700046× (η = 0.00660) · seed 1 | +0.0191 vs 1× |
| q0 · 1.00002× (η = 0.00943) · seed 1 | +0.0000 vs 1× |
| q0 · 1.20032× (η = 0.01132) · seed 1 | -0.0046 vs 1× |
| q0 · 1.39967× (η = 0.01320) · seed 1 | -0.0049 vs 1× |
| q0 · 1.99983× (η = 0.01886) · seed 1 | +0.0052 vs 1× |

**LR 扫描点：q0 / 86.4B token**（格子：86.4B，TPP 1800 · 1.51× · η* = 0.0100 (1× = 0.0066) · -0.0058 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.700023× (η = 0.00464) · seed 1 | +0.0136 vs 1× |
| q0 · 0.999925× (η = 0.00664) · seed 1 | +0.0000 vs 1× |
| q0 · 1.20006× (η = 0.00796) · seed 1 | -0.0048 vs 1× |
| q0 · 1.40005× (η = 0.00929) · seed 1 | -0.0050 vs 1× |
| q0 · 1.99985× (η = 0.01327) · seed 1 | -0.0032 vs 1× |

**LR 扫描点：q1 / 9.6B token**（格子：9.6B，TPP 62（IT4577） · 1.48× · η* = 0.0162 (1× = 0.0109) · -0.0149 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q1 · 0.700025× (η = 0.00766) · seed 1 | +0.0388 vs 1× |
| q1 · 0.999644× (η = 0.01094) · seed 1 | +0.0000 vs 1× |
| q1 · 1.19976× (η = 0.01313) · seed 1 | -0.0106 vs 1× |
| q1 · 1.39987× (η = 0.01532) · seed 1 | -0.0148 vs 1× |
| q1 · 2.0002× (η = 0.02189) · seed 1 | -0.0060 vs 1× |

**LR 扫描点：q1 / ~30B token**（格子：主线 TPP 200 · 1.52× · η* = 0.0114 (1× = 0.0075) · -0.0117 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q1 · 0.699946× (η = 0.00528) · seed 1 | +0.0261 vs 1× |
| q1 · 0.99996× (η = 0.00754) · seed 1 | +0.0000 vs 1× |
| q1 · 1.20006× (η = 0.00904) · seed 1 | -0.0076 vs 1× |
| q1 · 1.39989× (η = 0.01055) · seed 1 | -0.0128 vs 1× |
| q1 · 1.99966× (η = 0.01507) · seed 1 | -0.0065 vs 1× |

**LR 扫描点：q2 / 9.6B token**（格子：9.6B，TPP 27（IT4577） · 1.62× · η* = 0.0153 (1× = 0.0095) · -0.0232 vs 1× · 15 个点（3 个 seed））

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.699959× (η = 0.00663) · seed 3 | +0.0456 vs 1× (按 seed 偏移对齐) |
| q2 · 1.00003× (η = 0.00948) · seed 3 | +0.0014 vs 1× (按 seed 偏移对齐) |
| q2 · 1.19966× (η = 0.01137) · seed 3 | -0.0150 vs 1× (按 seed 偏移对齐) |
| q2 · 1.40013× (η = 0.01327) · seed 3 | -0.0205 vs 1× (按 seed 偏移对齐) |
| q2 · 2.00049× (η = 0.01896) · seed 3 | -0.0191 vs 1× (按 seed 偏移对齐) |
| q2 · 0.699959× (η = 0.00663) · seed 2 | +0.0453 vs 1× (按 seed 偏移对齐) |
| q2 · 1.00003× (η = 0.00948) · seed 2 | +0.0018 vs 1× (按 seed 偏移对齐) |
| q2 · 1.19966× (η = 0.01137) · seed 2 | -0.0150 vs 1× (按 seed 偏移对齐) |
| q2 · 1.40013× (η = 0.01327) · seed 2 | -0.0224 vs 1× (按 seed 偏移对齐) |
| q2 · 2.00049× (η = 0.01896) · seed 2 | -0.0175 vs 1× (按 seed 偏移对齐) |
| q2 · 0.699959× (η = 0.00663) · seed 1 | +0.0477 vs 1× |
| q2 · 1.00003× (η = 0.00948) · seed 1 | +0.0000 vs 1× |
| q2 · 1.19966× (η = 0.01137) · seed 1 | -0.0147 vs 1× |
| q2 · 1.40013× (η = 0.01327) · seed 1 | -0.0221 vs 1× |
| q2 · 2.00049× (η = 0.01896) · seed 1 | -0.0185 vs 1× |

**LR 扫描点：q2 / ~30B token**（格子：30.8B，TPP 87 · 1.70× · η* = 0.0111 (1× = 0.0065) · -0.0189 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.700055× (η = 0.00457) · seed 1 | +0.0352 vs 1× |
| q2 · 1.00006× (η = 0.00653) · seed 1 | +0.0000 vs 1× |
| q2 · 1.20001× (η = 0.00783) · seed 1 | -0.0095 vs 1× |
| q2 · 1.39996× (η = 0.00914) · seed 1 | -0.0169 vs 1× |
| q2 · 1.9995× (η = 0.01305) · seed 1 | -0.0170 vs 1× |

**LR 扫描点：q2 / 71.1B token**（格子：主线 TPP 200 · 1.73× · η* = 0.0086 (1× = 0.0050) · -0.0169 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.699918× (η = 0.00349) · seed 1 | +0.0292 vs 1× |
| q2 · 0.999912× (η = 0.00499) · seed 1 | +0.0000 vs 1× |
| q2 · 1.19997× (η = 0.00599) · seed 1 | -0.0093 vs 1× |
| q2 · 1.40004× (η = 0.00699) · seed 1 | -0.0145 vs 1× |
| q2 · 2.00002× (η = 0.00999) · seed 1 | -0.0156 vs 1× |

**LR 扫描点：q3 / 9.6B token**（格子：9.6B，TPP 14（IT4577） · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.700003× (η = 0.00593) · seed 1 | +0.0528 vs 1× |
| q3 · 0.999988× (η = 0.00848) · seed 1 | +0.0000 vs 1× |
| q3 · 1.1997× (η = 0.01017) · seed 1 | -0.0213 vs 1× |
| q3 · 1.40024× (η = 0.01187) · seed 1 | -0.0309 vs 1× |
| q3 · 1.9995× (η = 0.01695) · seed 1 | -0.0323 vs 1× |
| q3 · 2.80048× (η = 0.02374) · seed 1 | -0.0007 vs 1× |

**LR 扫描点：q3 / ~30B token**（格子：30.8B，TPP 45 · 1.76× · η* = 0.0103 (1× = 0.0058) · -0.0278 vs 1× · 6 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.699946× (η = 0.00409) · seed 1 | +0.0399 vs 1× |
| q3 · 1.00007× (η = 0.00584) · seed 1 | +0.0000 vs 1× |
| q3 · 1.19998× (η = 0.00700) · seed 1 | -0.0148 vs 1× |
| q3 · 1.40006× (η = 0.00817) · seed 1 | -0.0240 vs 1× |
| q3 · 2.00082× (η = 0.01168) · seed 1 | -0.0292 vs 1× |
| q3 · 2.80081× (η = 0.01635) · seed 1 | -0.0089 vs 1× |

**LR 扫描点：q4 / 9.6B token**（格子：9.6B，TPP 8（IT4577） · 1.76× · η* = 0.0136 (1× = 0.0077) · -0.0391 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q4 · 1.00006× (η = 0.00774) · seed 1 | +0.0000 vs 1× |
| q4 · 1.3995× (η = 0.01083) · seed 1 | -0.0334 vs 1× |
| q4 · 2.00039× (η = 0.01548) · seed 1 | -0.0364 vs 1× |
| q4 · 2.80028× (η = 0.02167) · seed 1 | -0.0133 vs 1× |
| q4 · 3.99948× (η = 0.03095) · seed 1 | +0.0426 vs 1× |

**LR 扫描点：q5 / 9.6B token**（格子：9.6B，TPP 5（IT4577） · 1.82× · η* = 0.0131 (1× = 0.0072) · -0.0400 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q5 · 0.999936× (η = 0.00716) · seed 1 | +0.0000 vs 1× |
| q5 · 1.39997× (η = 0.01003) · seed 1 | -0.0341 vs 1× |
| q5 · 2.00015× (η = 0.01433) · seed 1 | -0.0400 vs 1× |
| q5 · 2.79993× (η = 0.02006) · seed 1 | -0.0171 vs 1× |
| q5 · 4.0003× (η = 0.02866) · seed 1 | +0.0257 vs 1× |

**LR 扫描点：q6 / 9.6B token**（格子：9.6B，TPP 3.5（IT4577） · 1.80× · η* = 0.0121 (1× = 0.0067) · -0.0425 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q6 · 1.00004× (η = 0.00670) · seed 1 | +0.0000 vs 1× |
| q6 · 1.39993× (η = 0.00938) · seed 1 | -0.0331 vs 1× |
| q6 · 1.99948× (η = 0.01340) · seed 1 | -0.0384 vs 1× |
| q6 · 2.79927× (η = 0.01876) · seed 1 | -0.0228 vs 1× |
| q6 · 4.00045× (η = 0.02681) · seed 1 | +0.0397 vs 1× |

#### 拟合：最优 LR 随层数和训练量的关系（ArchScale 形式）

|   |   |
|---|---|
| ■ ArchScale 原版（= 每个格子的 1×，ladder 现用的 LR） | η*(L, T) = 0.016 × (L/8)^−0.5 × (T/10.4B)^−0.32 |
| ■ 我们拟合的 | η*(L, T) = 0.0184 × (L/8)^−0.221 × (T/10.4B)^−0.259 |
| ■ Boxiang 的拟合 v2（10-25 冻结，MUONH_FIT 在用；val_v2、16 格） | η*(L, T) = 0.01725 × (L/8)^−0.176 × (T/10.4B)^−0.259 |

**3D 拟合图的数据**（横轴 层数 L，纵轴 训练 token T，高度 η*）

- 灰（参考）：η = 0.016 × (层数 L/8)^-0.5 × (T/10.4B)^-0.32
- 橙（我们拟合的）：η = 0.018364 × (层数 L/8)^-0.2211 × (T/10.4B)^-0.2592
- 青（Boxiang）：η = 0.01725 × (层数 L/8)^-0.1764 × (T/10.4B)^-0.2591

| 格子 | 层数 L | T | 实测最优 η* | 外推 |
|---|---|---|---|---|
| q0 · 12 层 · T 9.6B · TPP 200 | 12 | 9.6B | 0.01651 |   |
| q0 · 12 层 · T 28.8B · TPP 600 | 12 | 28.8B | 0.01249 |   |
| q0 · 12 层 · T 86.4B · TPP 1800 | 12 | 86.4B | 0.00999 |   |
| q1 · 18 层 · T 9.6B · TPP 62 | 18 | 9.6B | 0.01618 |   |
| q1 · 18 层 · T 30.8B · TPP 200 | 18 | 30.8B | 0.01142 |   |
| q2 · 24 层 · T 9.6B · TPP 27 | 24 | 9.6B | 0.01533 |   |
| q2 · 24 层 · T 30.8B · TPP 87 | 24 | 30.8B | 0.01109 |   |
| q2 · 24 层 · T 71.1B · TPP 200 | 24 | 71.1B | 0.00863 |   |
| q3 · 30 层 · T 9.6B · TPP 14 | 30 | 9.6B | 0.01411 |   |
| q4 · 36 层 · T 9.6B · TPP 8 | 36 | 9.6B | 0.01363 |   |
| q5 · 42 层 · T 9.6B · TPP 5 | 42 | 9.6B | 0.01305 |   |
| q6 · 48 层 · T 9.6B · TPP 3.5 | 48 | 9.6B | 0.01207 |   |
| q3 · 30 层 · T 30.8B · TPP 45 | 30 | 30.8B | 0.01028 |   |

### Muon 学习率：同样的格子（同一 Muon、CE）

本节固定只看 **overall_tsqw**（token-sqrt-weighted：全部 7 个集合，即 val_v2、uncheatable、codefresh、v3small、private_internal、pile_test、**pile_10k**，各自的 token 加权 loss 再按 √token 数加权平均；权重约 uncheatable 31%、pile_test 23%、val_v2 15%、codefresh 13%、pile_10k 8%、private_internal 5%、v3small 5%，介于 tw 和 macro 之间，避免最长或最短的集合主导；和 overall_tw / macro 不同，pile_10k 也算在内），不随上方的指标切换。 Boxiang 10-24 决定的 Muon 全因子网格：格子与上面 MuonH 相同，倍数 0.25 / 0.5 / 1 / 2 / 4×（间隔更粗，因为 Muon 的最优点位置未知）。1× = ladder 现用的 Muon LR（AdamW 规则，只随模型大小变，**不随训练 token 变**）。读法同上：大数字 = 抛物线顶点 m*，η* = 绝对 LR，鼠标移到格子上看曲线。目的：Muon 也用各自最优 LR 时，MuonH 是否仍然领先。 **倍数相对各 rung 现用的 Muon LR（固定值），由每个 run 实际的峰值 LR 计算。**

|   | 9.6B token | ~30B token | 71.1B token | 86.4B token | 136.6B token |
|---|---|---|---|---|---|
| q0<br>12 层 · 48M | 主线 TPP 200 · 1.83× · η* = 0.0056 (1× = 0.0031) · -0.0059 vs 1× · 5 个点 | 28.8B，TPP 600 · 1.60× · η* = 0.0049 (1× = 0.0031) · -0.0022 vs 1× · 5 个点 |   | 86.4B，TPP 1800 · 0.99× · η* = 0.0031 (1× = 0.0031) · +0.0002 vs 1× · 5 个点 |   |
| q1<br>18 层 · 154M | 9.6B，TPP 62（IT4577） · 2.05× · η* = 0.0043 (1× = 0.0021) · -0.0110 vs 1× · 5 个点 | 主线 TPP 200 · 1.53× · η* = 0.0032 (1× = 0.0021) · -0.0012 vs 1× · 5 个点 |   |   |   |
| q2<br>24 层 · 356M | 9.6B，TPP 27（IT4577） · 2.37× · η* = 0.0037 (1× = 0.0016) · -0.0157 vs 1× · 5 个点 |   | 主线 TPP 200 · 1.04× · η* = 0.0016 (1× = 0.0016) · +0.0006 vs 1× · 5 个点 |   |   |
| q3<br>30 层 · 683M | 9.6B，TPP 14（IT4577） · 2.46× · η* = 0.0031 (1× = 0.0013) · -0.0154 vs 1× · 5 个点 |   |   |   | 主线 TPP 200 · 0.74× · η* = 0.0009 (1× = 0.0013) · -0.0009 vs 1× · 3 个点 |

**LR 扫描点：q0 / 9.6B token**（格子：主线 TPP 200 · 1.83× · η* = 0.0056 (1× = 0.0031) · -0.0059 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.249968× (η = 0.00077) · seed 1 | +0.0486 vs 1× |
| q0 · 0.5× (η = 0.00154) · seed 1 | +0.0158 vs 1× |
| q0 · 1× (η = 0.00308) · seed 1 | +0.0000 vs 1× |
| q0 · 1.99968× (η = 0.00616) · seed 1 | -0.0059 vs 1× |
| q0 · 4× (η = 0.01232) · seed 1 | +0.0023 vs 1× |

**LR 扫描点：q0 / ~30B token**（格子：28.8B，TPP 600 · 1.60× · η* = 0.0049 (1× = 0.0031) · -0.0022 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.249968× (η = 0.00077) · seed 1 | +0.0331 vs 1× |
| q0 · 0.5× (η = 0.00154) · seed 1 | +0.0086 vs 1× |
| q0 · 1× (η = 0.00308) · seed 1 | +0.0000 vs 1× |
| q0 · 1.99968× (η = 0.00616) · seed 1 | +0.0008 vs 1× |
| q0 · 4× (η = 0.01232) · seed 1 | +0.0048 vs 1× |

**LR 扫描点：q0 / 86.4B token**（格子：86.4B，TPP 1800 · 0.99× · η* = 0.0031 (1× = 0.0031) · +0.0002 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.249968× (η = 0.00077) · seed 1 | +0.0260 vs 1× |
| q0 · 0.5× (η = 0.00154) · seed 1 | +0.0057 vs 1× |
| q0 · 1× (η = 0.00308) · seed 1 | +0.0000 vs 1× |
| q0 · 1.99968× (η = 0.00616) · seed 1 | +0.0080 vs 1× |
| q0 · 4× (η = 0.01232) · seed 1 | +0.0257 vs 1× |

**LR 扫描点：q1 / 9.6B token**（格子：9.6B，TPP 62（IT4577） · 2.05× · η* = 0.0043 (1× = 0.0021) · -0.0110 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q1 · 0.25× (η = 0.00052) · seed 1 | +0.0585 vs 1× |
| q1 · 0.5× (η = 0.00104) · seed 1 | +0.0152 vs 1× |
| q1 · 1× (η = 0.00209) · seed 1 | +0.0000 vs 1× |
| q1 · 2× (η = 0.00418) · seed 1 | -0.0109 vs 1× |
| q1 · 4× (η = 0.00835) · seed 1 | -0.0047 vs 1× |

**LR 扫描点：q1 / ~30B token**（格子：主线 TPP 200 · 1.53× · η* = 0.0032 (1× = 0.0021) · -0.0012 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q1 · 0.25× (η = 0.00052) · seed 1 | +0.0294 vs 1× |
| q1 · 0.5× (η = 0.00104) · seed 1 | +0.0114 vs 1× |
| q1 · 1× (η = 0.00209) · seed 1 | +0.0000 vs 1× |
| q1 · 2× (η = 0.00418) · seed 1 | -0.0008 vs 1× |
| q1 · 4× (η = 0.00835) · seed 1 | +0.0077 vs 1× |

**LR 扫描点：q2 / 9.6B token**（格子：9.6B，TPP 27（IT4577） · 2.37× · η* = 0.0037 (1× = 0.0016) · -0.0157 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.249937× (η = 0.00039) · seed 1 | +0.0656 vs 1× |
| q2 · 0.499937× (η = 0.00079) · seed 1 | +0.0180 vs 1× |
| q2 · 1× (η = 0.00158) · seed 1 | +0.0000 vs 1× |
| q2 · 1.99937× (η = 0.00316) · seed 1 | -0.0161 vs 1× |
| q2 · 3.99937× (η = 0.00632) · seed 1 | -0.0116 vs 1× |

**LR 扫描点：q2 / 71.1B token**（格子：主线 TPP 200 · 1.04× · η* = 0.0016 (1× = 0.0016) · +0.0006 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.249937× (η = 0.00039) · seed 1 | +0.0230 vs 1× |
| q2 · 0.499937× (η = 0.00079) · seed 1 | +0.0074 vs 1× |
| q2 · 1× (η = 0.00158) · seed 1 | +0.0000 vs 1× |
| q2 · 1.99937× (η = 0.00316) · seed 1 | +0.0053 vs 1× |
| q2 · 3.99937× (η = 0.00632) · seed 1 | +0.0207 vs 1× |

**LR 扫描点：q3 / 9.6B token**（格子：9.6B，TPP 14（IT4577） · 2.46× · η* = 0.0031 (1× = 0.0013) · -0.0154 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.249882× (η = 0.00032) · seed 1 | +0.0760 vs 1× |
| q3 · 0.499843× (η = 0.00064) · seed 1 | +0.0248 vs 1× |
| q3 · 1× (η = 0.00127) · seed 1 | +0.0000 vs 1× |
| q3 · 1.99921× (η = 0.00254) · seed 1 | -0.0130 vs 1× |
| q3 · 3.99843× (η = 0.00508) · seed 1 | -0.0124 vs 1× |

**LR 扫描点：q3 / 136.6B token**（格子：主线 TPP 200 · 0.74× · η* = 0.0009 (1× = 0.0013) · -0.0009 vs 1× · 3 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.499843× (η = 0.00064) · seed 1 | +0.0007 vs 1× |
| q3 · 1× (η = 0.00127) · seed 1 | +0.0000 vs 1× |
| q3 · 1.99921× (η = 0.00254) · seed 1 | +0.0090 vs 1× |

#### 拟合：Muon 最优 LR 随激活参数量 N 和训练量的关系（与 Muon 现用的 adamw_active 规则同一写法）

|   |   |
|---|---|
| ■ Muon / AdamW 现用 LR（ladder 的 adamw_active 规则，不是 ArchScale；每个格子的 1×） | η = 2.35e-3 × (N_active / 1.08e8)^−1/3（只随激活参数量 N 变，不含 T 项） |
| ■ 我们拟合的 | η* = 0.00501 × (N_active / 1.08e8)^−0.316 × (T/10.4B)^−0.378 |
| ■ Boxiang 的 Muon 拟合 v3（10-26 记录；val_v2、9 格 43 点；未用于实验；有效范围 L 12–30、T 9.6–137B） | η = 4.93e-3 × (N_active / 1.08e8)^−0.339 × (T/10.4B)^−0.361 |

**3D 拟合图的数据**（横轴 激活参数 N，纵轴 训练 token T，高度 η*）

- 灰（参考）：η = 0.00235 × (激活参数 N/1.08e+08)^-0.3333 × (T/10.4B)^0
- 橙（我们拟合的）：η = 0.0050113 × (激活参数 N/1.08e+08)^-0.3157 × (T/10.4B)^-0.3784
- 青（Boxiang）：η = 0.00493 × (激活参数 N/1.08e+08)^-0.339 × (T/10.4B)^-0.361

| 格子 | 激活参数 N | T | 实测最优 η* | 外推 |
|---|---|---|---|---|
| q0 · N 48M · T 9.6B · TPP 200 | 4.8e+07 | 9.6B | 0.00563 |   |
| q0 · N 48M · T 28.8B · TPP 600 | 4.8e+07 | 28.8B | 0.00493 |   |
| q0 · N 48M · T 86.4B · TPP 1800 | 4.8e+07 | 86.4B | 0.00305 |   |
| q1 · N 154M · T 9.6B · TPP 62 | 1.539e+08 | 9.6B | 0.00428 |   |
| q1 · N 154M · T 30.8B · TPP 200 | 1.539e+08 | 30.8B | 0.00319 |   |
| q2 · N 356M · T 9.6B · TPP 27 | 3.555e+08 | 9.6B | 0.00374 |   |
| q2 · N 356M · T 71.1B · TPP 200 | 3.555e+08 | 71.1B | 0.00165 |   |
| q3 · N 683M · T 9.6B · TPP 14 | 6.832e+08 | 9.6B | 0.00313 |   |
| q3 · N 683M · T 136.7B · TPP 200 | 6.832e+08 | 136.7B | 0.00094 |   |

### LR 公式的假设检查：深度 × 宽度，对角线用作 ArchScale 锚点（同一 MuonH、CE、训练量 9.6B）

Runlong 计划 TODO 3 第 27、30、35 步：训练量固定 9.6B（4,577 步，GBS 2M），在不同层数 L 和宽度 h 上各扫一遍 LR（ArchScale 公式的倍数），看最优倍数 m* 是否只随深度变（公式假设宽度无关）。对角线 = ladder 各 rung（q0–q6）；其余格子 = 额外的深度 / 宽度点。指标 overall_tsqw；格子读法同上（悬停看曲线）。注意 9.6B 对大模型是严重欠训练（q6 TPP 3.5）。

| L \ h | h 512 | h 768 | h 1024 | h 1280 | h 1536 | h 1792 | h 2048 | h 4096 |
|---|---|---|---|---|---|---|---|---|
| L 12 | ladder q0 · 1.23× · η* = 0.0165 (1× = 0.0134) · -0.0024 vs 1× · 16 个点（3 个 seed） |   | 额外格子 · 1.11× · η* = 0.0149 (1× = 0.0134) · -0.0029 vs 1× · 5 个点 |   |   |   |   |   |
| L 18 |   | ladder q1 · 1.48× · η* = 0.0162 (1× = 0.0109) · -0.0149 vs 1× · 5 个点 |   |   |   |   |   |   |
| L 24 | 额外格子 · 1.68× · η* = 0.0160 (1× = 0.0095) · -0.0250 vs 1× · 5 个点 |   | ladder q2 · 1.62× · η* = 0.0153 (1× = 0.0095) · -0.0232 vs 1× · 15 个点（3 个 seed） |   | 额外格子 · 1.43× · η* = 0.0135 (1× = 0.0095) · -0.0169 vs 1× · 5 个点 |   | 额外格子 · 0.99× · η* = 0.0093 (1× = 0.0095) · -0.0551 vs 1× · 5 个点 | router 崩溃（负载均衡 loss 9–16），不是 LR 点 · 0.97× · η* = 0.0092 (1× = 0.0095) · -0.0113 vs 1× · 3 个点 |
| L 30 |   |   |   | ladder q3 · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点 |   |   |   |   |
| L 36 |   |   |   |   | ladder q4 · 1.76× · η* = 0.0136 (1× = 0.0077) · -0.0391 vs 1× · 5 个点 |   |   |   |
| L 42 |   |   |   |   |   | ladder q5 · 1.82× · η* = 0.0131 (1× = 0.0072) · -0.0400 vs 1× · 5 个点 |   |   |
| L 48 |   |   | 额外格子（无 1×：相对最小倍数） · 2.16× · η* = 0.0145 (1× = 0.0067) · -0.0199 vs 1× · 5 个点 |   |   |   | ladder q6 · 1.80× · η* = 0.0121 (1× = 0.0067) · -0.0425 vs 1× · 5 个点 |   |
| L 60 |   |   | 额外格子 · 2.40× · η* = 0.0144 (1× = 0.0060) · -0.0801 vs 1× · 5 个点 |   |   |   |   |   |
| L 96 |   |   | 额外格子（无 1×：相对最小倍数） · 2.98× · η* = 0.0141 (1× = 0.0047) · -0.0621 vs 1× · 5 个点 |   |   |   |   |   |

**LR 扫描点：L 12 / h 512**（格子：ladder q0 · 1.23× · η* = 0.0165 (1× = 0.0134) · -0.0024 vs 1× · 16 个点（3 个 seed））

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.699967× (η = 0.00938) · seed 3 | +0.0260 vs 1× (按 seed 偏移对齐) |
| q0 · 0.99974× (η = 0.01340) · seed 3 | +0.0015 vs 1× (按 seed 偏移对齐) |
| q0 · 1.19969× (η = 0.01608) · seed 3 | -0.0008 vs 1× (按 seed 偏移对齐) |
| q0 · 1.39964× (η = 0.01876) · seed 3 | +0.0021 vs 1× (按 seed 偏移对齐) |
| q0 · 2.00023× (η = 0.02681) · seed 3 | +0.0137 vs 1× (按 seed 偏移对齐) |
| q0 · 0.699967× (η = 0.00938) · seed 2 | +0.0238 vs 1× (按 seed 偏移对齐) |
| q0 · 0.99974× (η = 0.01340) · seed 2 | +0.0016 vs 1× (按 seed 偏移对齐) |
| q0 · 1.19969× (η = 0.01608) · seed 2 | -0.0005 vs 1× (按 seed 偏移对齐) |
| q0 · 1.39964× (η = 0.01876) · seed 2 | -0.0016 vs 1× (按 seed 偏移对齐) |
| q0 · 2.00023× (η = 0.02681) · seed 2 | +0.0193 vs 1× (按 seed 偏移对齐) |
| q0 · 0.500019× (η = 0.00670) · seed 1 | +0.0705 vs 1× |
| q0 · 0.699967× (η = 0.00938) · seed 1 | +0.0264 vs 1× |
| q0 · 0.99974× (η = 0.01340) · seed 1 | +0.0000 vs 1× |
| q0 · 1.19969× (η = 0.01608) · seed 1 | -0.0038 vs 1× |
| q0 · 1.39964× (η = 0.01876) · seed 1 | -0.0026 vs 1× |
| q0 · 2.00023× (η = 0.02681) · seed 1 | +0.0216 vs 1× |

**LR 扫描点：L 12 / h 1024**（格子：额外格子 · 1.11× · η* = 0.0149 (1× = 0.0134) · -0.0029 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.699967× (η = 0.00938) · seed 1 | +0.0195 vs 1× |
| q2 · 0.99974× (η = 0.01340) · seed 1 | +0.0000 vs 1× |
| q2 · 1.19969× (η = 0.01608) · seed 1 | -0.0031 vs 1× |
| q2 · 1.39964× (η = 0.01876) · seed 1 | +0.0018 vs 1× |
| q2 · 2.00023× (η = 0.02681) · seed 1 | +0.0339 vs 1× |

**LR 扫描点：L 18 / h 768**（格子：ladder q1 · 1.48× · η* = 0.0162 (1× = 0.0109) · -0.0149 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q1 · 0.700025× (η = 0.00766) · seed 1 | +0.0388 vs 1× |
| q1 · 0.999644× (η = 0.01094) · seed 1 | +0.0000 vs 1× |
| q1 · 1.19976× (η = 0.01313) · seed 1 | -0.0106 vs 1× |
| q1 · 1.39987× (η = 0.01532) · seed 1 | -0.0148 vs 1× |
| q1 · 2.0002× (η = 0.02189) · seed 1 | -0.0060 vs 1× |

**LR 扫描点：L 24 / h 512**（格子：额外格子 · 1.68× · η* = 0.0160 (1× = 0.0095) · -0.0250 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.699959× (η = 0.00663) · seed 1 | +0.0452 vs 1× |
| q0 · 1.00003× (η = 0.00948) · seed 1 | +0.0000 vs 1× |
| q0 · 1.19966× (η = 0.01137) · seed 1 | -0.0140 vs 1× |
| q0 · 1.40013× (η = 0.01327) · seed 1 | -0.0226 vs 1× |
| q0 · 2.00049× (η = 0.01896) · seed 1 | -0.0221 vs 1× |

**LR 扫描点：L 24 / h 1024**（格子：ladder q2 · 1.62× · η* = 0.0153 (1× = 0.0095) · -0.0232 vs 1× · 15 个点（3 个 seed））

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.699959× (η = 0.00663) · seed 3 | +0.0456 vs 1× (按 seed 偏移对齐) |
| q2 · 1.00003× (η = 0.00948) · seed 3 | +0.0014 vs 1× (按 seed 偏移对齐) |
| q2 · 1.19966× (η = 0.01137) · seed 3 | -0.0150 vs 1× (按 seed 偏移对齐) |
| q2 · 1.40013× (η = 0.01327) · seed 3 | -0.0205 vs 1× (按 seed 偏移对齐) |
| q2 · 2.00049× (η = 0.01896) · seed 3 | -0.0191 vs 1× (按 seed 偏移对齐) |
| q2 · 0.699959× (η = 0.00663) · seed 2 | +0.0453 vs 1× (按 seed 偏移对齐) |
| q2 · 1.00003× (η = 0.00948) · seed 2 | +0.0018 vs 1× (按 seed 偏移对齐) |
| q2 · 1.19966× (η = 0.01137) · seed 2 | -0.0150 vs 1× (按 seed 偏移对齐) |
| q2 · 1.40013× (η = 0.01327) · seed 2 | -0.0224 vs 1× (按 seed 偏移对齐) |
| q2 · 2.00049× (η = 0.01896) · seed 2 | -0.0175 vs 1× (按 seed 偏移对齐) |
| q2 · 0.699959× (η = 0.00663) · seed 1 | +0.0477 vs 1× |
| q2 · 1.00003× (η = 0.00948) · seed 1 | +0.0000 vs 1× |
| q2 · 1.19966× (η = 0.01137) · seed 1 | -0.0147 vs 1× |
| q2 · 1.40013× (η = 0.01327) · seed 1 | -0.0221 vs 1× |
| q2 · 2.00049× (η = 0.01896) · seed 1 | -0.0185 vs 1× |

**LR 扫描点：L 24 / h 1536**（格子：额外格子 · 1.43× · η* = 0.0135 (1× = 0.0095) · -0.0169 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q4 · 0.699959× (η = 0.00663) · seed 1 | +0.0397 vs 1× |
| q4 · 1.00003× (η = 0.00948) · seed 1 | +0.0000 vs 1× |
| q4 · 1.19966× (η = 0.01137) · seed 1 | -0.0143 vs 1× |
| q4 · 1.40013× (η = 0.01327) · seed 1 | -0.0184 vs 1× |
| q4 · 2.00049× (η = 0.01896) · seed 1 | -0.0035 vs 1× |

**LR 扫描点：L 24 / h 2048**（格子：额外格子 · 0.99× · η* = 0.0093 (1× = 0.0095) · -0.0551 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q4 · 0.699959× (η = 0.00663) · seed 1 | +0.0369 vs 1× |
| q4 · 1.00003× (η = 0.00948) · seed 1 | +0.0000 vs 1× |
| q4 · 1.19966× (η = 0.01137) · seed 1 | -0.0074 vs 1× |
| q4 · 1.40013× (η = 0.01327) · seed 1 | -0.0064 vs 1× |
| q4 · 2.00049× (η = 0.01896) · seed 1 | +0.4376 vs 1× |

**LR 扫描点：L 24 / h 4096**（格子：router 崩溃（负载均衡 loss 9–16），不是 LR 点 · 0.97× · η* = 0.0092 (1× = 0.0095) · -0.0113 vs 1× · 3 个点）

| 横轴 | overall_tsqw |
|---|---|
| q6 · 0.699959× (η = 0.00663) · seed 1 | +1.7484 vs 1× |
| q6 · 1.00003× (η = 0.00948) · seed 1 | +0.0000 vs 1× |
| q6 · 1.19966× (η = 0.01137) · seed 1 | +0.6900 vs 1× |

**LR 扫描点：L 30 / h 1280**（格子：ladder q3 · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.700003× (η = 0.00593) · seed 1 | +0.0528 vs 1× |
| q3 · 0.999988× (η = 0.00848) · seed 1 | +0.0000 vs 1× |
| q3 · 1.1997× (η = 0.01017) · seed 1 | -0.0213 vs 1× |
| q3 · 1.40024× (η = 0.01187) · seed 1 | -0.0309 vs 1× |
| q3 · 1.9995× (η = 0.01695) · seed 1 | -0.0323 vs 1× |
| q3 · 2.80048× (η = 0.02374) · seed 1 | -0.0007 vs 1× |

**LR 扫描点：L 36 / h 1536**（格子：ladder q4 · 1.76× · η* = 0.0136 (1× = 0.0077) · -0.0391 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q4 · 1.00006× (η = 0.00774) · seed 1 | +0.0000 vs 1× |
| q4 · 1.3995× (η = 0.01083) · seed 1 | -0.0334 vs 1× |
| q4 · 2.00039× (η = 0.01548) · seed 1 | -0.0364 vs 1× |
| q4 · 2.80028× (η = 0.02167) · seed 1 | -0.0133 vs 1× |
| q4 · 3.99948× (η = 0.03095) · seed 1 | +0.0426 vs 1× |

**LR 扫描点：L 42 / h 1792**（格子：ladder q5 · 1.82× · η* = 0.0131 (1× = 0.0072) · -0.0400 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q5 · 0.999936× (η = 0.00716) · seed 1 | +0.0000 vs 1× |
| q5 · 1.39997× (η = 0.01003) · seed 1 | -0.0341 vs 1× |
| q5 · 2.00015× (η = 0.01433) · seed 1 | -0.0400 vs 1× |
| q5 · 2.79993× (η = 0.02006) · seed 1 | -0.0171 vs 1× |
| q5 · 4.0003× (η = 0.02866) · seed 1 | +0.0257 vs 1× |

**LR 扫描点：L 48 / h 1024**（格子：额外格子（无 1×：相对最小倍数） · 2.16× · η* = 0.0145 (1× = 0.0067) · -0.0199 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 1.39993× (η = 0.00938) · seed 1 | +0.0000 vs 1× |
| q2 · 1.99948× (η = 0.01340) · seed 1 | -0.0189 vs 1× |
| q2 · 2.79927× (η = 0.01876) · seed 1 | -0.0126 vs 1× |
| q2 · 4.00045× (η = 0.02681) · seed 1 | +0.0206 vs 1× |
| q2 · 5.60004× (η = 0.03753) · seed 1 | +0.0785 vs 1× |

**LR 扫描点：L 48 / h 2048**（格子：ladder q6 · 1.80× · η* = 0.0121 (1× = 0.0067) · -0.0425 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q6 · 1.00004× (η = 0.00670) · seed 1 | +0.0000 vs 1× |
| q6 · 1.39993× (η = 0.00938) · seed 1 | -0.0331 vs 1× |
| q6 · 1.99948× (η = 0.01340) · seed 1 | -0.0384 vs 1× |
| q6 · 2.79927× (η = 0.01876) · seed 1 | -0.0228 vs 1× |
| q6 · 4.00045× (η = 0.02681) · seed 1 | +0.0397 vs 1× |

**LR 扫描点：L 60 / h 1024**（格子：额外格子 · 2.40× · η* = 0.0144 (1× = 0.0060) · -0.0801 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 0.999964× (η = 0.00599) · seed 1 | +0.0000 vs 1× |
| q2 · 1.40002× (η = 0.00839) · seed 1 | -0.0494 vs 1× |
| q2 · 2.00026× (η = 0.01199) · seed 1 | -0.0772 vs 1× |
| q2 · 2.79936× (η = 0.01678) · seed 1 | -0.0770 vs 1× |
| q2 · 4.00052× (η = 0.02398) · seed 1 | -0.0532 vs 1× |

**LR 扫描点：L 96 / h 1024**（格子：额外格子（无 1×：相对最小倍数） · 2.98× · η* = 0.0141 (1× = 0.0047) · -0.0621 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q2 · 1.39992× (η = 0.00663) · seed 1 | +0.0000 vs 1× |
| q2 · 2.00007× (η = 0.00948) · seed 1 | -0.0430 vs 1× |
| q2 · 2.80026× (η = 0.01327) · seed 1 | -0.0616 vs 1× |
| q2 · 4.00097× (η = 0.01896) · seed 1 | -0.0543 vs 1× |
| q2 · 5.60052× (η = 0.02654) · seed 1 | -0.0173 vs 1× |

|   |   |
|---|---|
| ■ Runlong 的逐 rung LR | η(rung) = ArchScale(L, T) × m*_9.6B(rung) × (T / 9.6B)^0.03 |

m*_9.6B(rung) = 上表对角线上该 rung 实测的最优倍数（没有拟合）；0.03 是训练量的经验值。q4 已按此用 5.36e-3。

#### 其余检查：batch、LR floor、按参数组分 LR

每格和上面的 LR 格子一样：一个 LR 扫描，大数字 = 抛物线顶点 m*（相对 ArchScale 原版公式，按实际峰值 LR 计算），鼠标移到格子上看曲线。

| 检查 | 对照 | 实验 | 结论 |
|---|---|---|---|
| batch（q1，L 18，9.6B） | GBS 2M · 1.48× · η* = 0.0162 (1× = 0.0109) · -0.0149 vs 1× · 5 个点 | GBS 4M · 1.86× · η* = 0.0204 (1× = 0.0109) · -0.0396 vs 1× · 5 个点 | batch 翻倍、步数减半时最优倍数从 1.48 升到 1.86，最接近 Runlong 预先写下的“LR 按步数算”（1.81）→ 换 batch 时按步数调 LR。 |
| LR floor（q0，L 12） | 衰减到峰值的 1%（ladder） · 1.23× · η* = 0.0165 (1× = 0.0134) · -0.0024 vs 1× · 16 个点（3 个 seed） | 衰减到峰值的 10%（ArchScale） · 1.04× · η* = 0.0139 (1× = 0.0134) · -0.0000 vs 1× · 4 个点 | 衰减到 10% 时 ArchScale 原版几乎正好（m* ≈ 1）；ladder 衰减到 1%，需要高约 20% 的峰值 LR。 |
| LR floor（q3，L 30） | 衰减到峰值的 1%（ladder） · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点 | 衰减到峰值的 10%（ArchScale） · 1.47× · η* = 0.0124 (1× = 0.0085) · -0.0235 vs 1× · 3 个点 | q3 上同样：10% floor 时最优点往低移。 |
| 按参数组分 LR（q3，L 30） | 全部参数一起改 LR · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点 | 只给一组参数 1.74×（菱形） · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点 | 只给 hidden 矩阵加 LR（C）就拿到几乎全部收益；只给 embedding / 1-D 参数（A）没有用。 |

**LR 扫描点：batch（q1，L 18，9.6B） / 对照**（格子：GBS 2M · 1.48× · η* = 0.0162 (1× = 0.0109) · -0.0149 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q1 · 0.700025× (η = 0.00766) · seed 1 | +0.0388 vs 1× |
| q1 · 0.999644× (η = 0.01094) · seed 1 | +0.0000 vs 1× |
| q1 · 1.19976× (η = 0.01313) · seed 1 | -0.0106 vs 1× |
| q1 · 1.39987× (η = 0.01532) · seed 1 | -0.0148 vs 1× |
| q1 · 2.0002× (η = 0.02189) · seed 1 | -0.0060 vs 1× |

**LR 扫描点：batch（q1，L 18，9.6B） / 实验**（格子：GBS 4M · 1.86× · η* = 0.0204 (1× = 0.0109) · -0.0396 vs 1× · 5 个点）

| 横轴 | overall_tsqw |
|---|---|
| q1 · 0.999714× (η = 0.01094) · seed 1 | +0.0000 vs 1× |
| q1 · 1.39997× (η = 0.01532) · seed 1 | -0.0296 vs 1× |
| q1 · 2.00034× (η = 0.02189) · seed 1 | -0.0390 vs 1× |
| q1 · 2.79993× (η = 0.03064) · seed 1 | -0.0237 vs 1× |
| q1 · 3.99977× (η = 0.04377) · seed 1 | +0.0221 vs 1× |

**LR 扫描点：LR floor（q0，L 12） / 对照**（格子：衰减到峰值的 1%（ladder） · 1.23× · η* = 0.0165 (1× = 0.0134) · -0.0024 vs 1× · 16 个点（3 个 seed））

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.699967× (η = 0.00938) · seed 3 | +0.0260 vs 1× (按 seed 偏移对齐) |
| q0 · 0.99974× (η = 0.01340) · seed 3 | +0.0015 vs 1× (按 seed 偏移对齐) |
| q0 · 1.19969× (η = 0.01608) · seed 3 | -0.0008 vs 1× (按 seed 偏移对齐) |
| q0 · 1.39964× (η = 0.01876) · seed 3 | +0.0021 vs 1× (按 seed 偏移对齐) |
| q0 · 2.00023× (η = 0.02681) · seed 3 | +0.0137 vs 1× (按 seed 偏移对齐) |
| q0 · 0.699967× (η = 0.00938) · seed 2 | +0.0238 vs 1× (按 seed 偏移对齐) |
| q0 · 0.99974× (η = 0.01340) · seed 2 | +0.0016 vs 1× (按 seed 偏移对齐) |
| q0 · 1.19969× (η = 0.01608) · seed 2 | -0.0005 vs 1× (按 seed 偏移对齐) |
| q0 · 1.39964× (η = 0.01876) · seed 2 | -0.0016 vs 1× (按 seed 偏移对齐) |
| q0 · 2.00023× (η = 0.02681) · seed 2 | +0.0193 vs 1× (按 seed 偏移对齐) |
| q0 · 0.500019× (η = 0.00670) · seed 1 | +0.0705 vs 1× |
| q0 · 0.699967× (η = 0.00938) · seed 1 | +0.0264 vs 1× |
| q0 · 0.99974× (η = 0.01340) · seed 1 | +0.0000 vs 1× |
| q0 · 1.19969× (η = 0.01608) · seed 1 | -0.0038 vs 1× |
| q0 · 1.39964× (η = 0.01876) · seed 1 | -0.0026 vs 1× |
| q0 · 2.00023× (η = 0.02681) · seed 1 | +0.0216 vs 1× |

**LR 扫描点：LR floor（q0，L 12） / 实验**（格子：衰减到峰值的 10%（ArchScale） · 1.04× · η* = 0.0139 (1× = 0.0134) · -0.0000 vs 1× · 4 个点）

| 横轴 | overall_tsqw |
|---|---|
| q0 · 0.699967× (η = 0.00938) · seed 1 | +0.0186 vs 1× |
| q0 · 0.99974× (η = 0.01340) · seed 1 | +0.0000 vs 1× |
| q0 · 1.39964× (η = 0.01876) · seed 1 | +0.0106 vs 1× |
| q0 · 2.00023× (η = 0.02681) · seed 1 | +0.0506 vs 1× |

**LR 扫描点：LR floor（q3，L 30） / 对照**（格子：衰减到峰值的 1%（ladder） · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.700003× (η = 0.00593) · seed 1 | +0.0528 vs 1× |
| q3 · 0.999988× (η = 0.00848) · seed 1 | +0.0000 vs 1× |
| q3 · 1.1997× (η = 0.01017) · seed 1 | -0.0213 vs 1× |
| q3 · 1.40024× (η = 0.01187) · seed 1 | -0.0309 vs 1× |
| q3 · 1.9995× (η = 0.01695) · seed 1 | -0.0323 vs 1× |
| q3 · 2.80048× (η = 0.02374) · seed 1 | -0.0007 vs 1× |

**LR 扫描点：LR floor（q3，L 30） / 实验**（格子：衰减到峰值的 10%（ArchScale） · 1.47× · η* = 0.0124 (1× = 0.0085) · -0.0235 vs 1× · 3 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.999988× (η = 0.00848) · seed 1 | +0.0000 vs 1× |
| q3 · 1.40024× (η = 0.01187) · seed 1 | -0.0232 vs 1× |
| q3 · 1.9995× (η = 0.01695) · seed 1 | -0.0083 vs 1× |

**LR 扫描点：按参数组分 LR（q3，L 30） / 对照**（格子：全部参数一起改 LR · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点）

| 横轴 | overall_tsqw |
|---|---|
| q3 · 0.700003× (η = 0.00593) · seed 1 | +0.0528 vs 1× |
| q3 · 0.999988× (η = 0.00848) · seed 1 | +0.0000 vs 1× |
| q3 · 1.1997× (η = 0.01017) · seed 1 | -0.0213 vs 1× |
| q3 · 1.40024× (η = 0.01187) · seed 1 | -0.0309 vs 1× |
| q3 · 1.9995× (η = 0.01695) · seed 1 | -0.0323 vs 1× |
| q3 · 2.80048× (η = 0.02374) · seed 1 | -0.0007 vs 1× |

**LR 扫描点：按参数组分 LR（q3，L 30） / 实验**（格子：只给一组参数 1.74×（菱形） · 1.66× · η* = 0.0141 (1× = 0.0085) · -0.0338 vs 1× · 6 个点）

| 线 | q3 · 0.700003× (η = 0.00593) · seed 1 | q3 · 0.999988× (η = 0.00848) · seed 1 | q3 · 1.1997× (η = 0.01017) · seed 1 | q3 · 1.40024× (η = 0.01187) · seed 1 | q3 · 1.9995× (η = 0.01695) · seed 1 | q3 · 2.80048× (η = 0.02374) · seed 1 | x |
|---|---|---|---|---|---|---|---|
| overall_tsqw | +0.0528 vs 1× | +0.0000 vs 1× | -0.0213 vs 1× | -0.0309 vs 1× | -0.0323 vs 1× | -0.0007 vs 1× | · |
| A：只给 AdamW 组（embedding、1-D） | · | · | · | · | · | · | +0.0007 vs 1× |
| B：hidden 矩阵 + 输出头 + router | · | · | · | · | · | · | -0.0355 vs 1× |
| C：只给 hidden 矩阵 | · | · | · | · | · | · | -0.0325 vs 1× |

## 页签：packed（Boxiang 训练时验证）

- 数据来自 Boxiang 的 `results/<Change ID>/scores.json`：训练结束时自带的 **packed** 验证（文档首尾拼接、不加 attention mask），我们不重新测。
- 只有他的 6 个合并验证集（val_v2 不拆 split，没有 private_internal）；“六集平均”= 这 6 个的简单平均（Boxiang 的定义）。
- packed 比 doc-isolated 高约 0.013–0.016，**两个 tab 的绝对值不能互相比较**，只在同一 tab 内比差值。

### 优化器对比

虚线 = Boxiang 按新拟合的 LR 公式跑的同一优化器（MuonH：fit v2 η = 0.01725 · (L/8)^−0.176 · (T/10.4B)^−0.259，目前有 q2 / q3；Muon 没有按新公式跑）。同一数据、同一 token 数，只换优化器（及其 LR 规则 / schedule）。横轴：激活参数（不含 embedding，对数坐标）。

**相对 AdamW 的 Δloss（优化器 − AdamW，越负越好）**

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0476 | -0.0219 | -0.0168 | -0.0121 | -0.0104 |
| MuonH | -0.0640 | -0.0308 | -0.0225 | -0.0171 | -0.0151 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0674 | -0.0387 | -0.0336 | -0.0278 | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0652 | -0.0320 | -0.0230 | -0.0189 | -0.0150 |
| MuonH | -0.0829 | -0.0417 | -0.0263 | -0.0177 | -0.0107 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0876 | -0.0532 | -0.0457 | -0.0371 | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0797 | -0.0312 | -0.0232 | -0.0142 | -0.0133 |
| MuonH | -0.0938 | -0.0403 | -0.0222 | -0.0110 | -0.0084 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.1007 | -0.0556 | -0.0422 | -0.0309 | · |

**〔指标：六集平均〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| Muon | -0.0602 | -0.0283 | -0.0218 | -0.0161 | -0.0127 |
| MuonH | -0.0772 | -0.0387 | -0.0258 | -0.0189 | -0.0137 |
| MuonH（新拟合 LR，MUONH_FIT） | -0.0824 | -0.0497 | -0.0399 | -0.0266 | · |

### KD 对 CE

CE 与 KD 只差 loss（α = 0 vs 0.7 / 0.8 / 0.9），优化器、数据顺序、layout 完全相同。

**KD − CE：各 α 的 Δloss（越负越好）**

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0265 | -0.0304 | -0.0308 | -0.0346 | -0.0367 |
| KD α 0.8 | -0.0277 | -0.0303 | -0.0312 | -0.0348 | -0.0339 |
| KD α 0.9 | -0.0285 | -0.0310 | -0.0305 | -0.0339 | -0.0378 |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0455 | -0.0533 | -0.0545 | -0.0604 | -0.0628 |
| KD α 0.8 | -0.0482 | -0.0528 | -0.0577 | -0.0610 | -0.0639 |
| KD α 0.9 | -0.0489 | -0.0564 | -0.0584 | -0.0620 | -0.0650 |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0431 | -0.0478 | -0.0501 | -0.0546 | -0.0573 |
| KD α 0.8 | -0.0476 | -0.0504 | -0.0529 | -0.0570 | -0.0590 |
| KD α 0.9 | -0.0479 | -0.0519 | -0.0523 | -0.0564 | -0.0611 |

**〔指标：六集平均〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M | q4 · 1.17B |
|---|---|---|---|---|---|
| KD α 0.7 | -0.0370 | -0.0417 | -0.0435 | -0.0474 | -0.0495 |
| KD α 0.8 | -0.0383 | -0.0415 | -0.0444 | -0.0479 | -0.0465 |
| KD α 0.9 | -0.0380 | -0.0422 | -0.0437 | -0.0464 | -0.0455 |

### 尾部估算方式

8 个 run 只差 KD 项里 teacher 分布的截断方式：α = 0.8、MuonH 优化器、seed 1、数据顺序全部相同；基线仍是 **CE**（MuonH，α = 0）；**B64**（top-64 + 剩余 tail 合成一个 bucket）就是 KD α 0.8 本身，作为一条线一起画出来，各变体看是否比 B64 更低。负数 = 比 CE 好。

**命名：字母 = tail 的处理方式 · 数字 = top-k 的大小 · 末尾 Y = 是否把 y 单独精确算**

| 部分 | 含义 |
|---|---|
| B | Bucket：top-k 以外的 tail 合成一个整体，只要求 student 在 tail 上的总概率对 |
| S | Sampled：tail 用 cache 里预存的 4 个采样 token 来估计，结果无偏 |
| DD | Data Draw：不用 teacher 的 tail，改用语料里真实的下一个 token 近似 tail |
| DROP | 丢掉 tail：teacher 只在 top-k 内重新归一化（对照组） |
| 64 / 128 | 精确计算的 top-k 有多少个 token |
| Y | y exact：当真实的下一个 token y 落在 top-k 以外时，把 y 从 tail 里拆出来单独精确算 |

**Δloss（KD 变体 − CE），越低越好**

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0277 | -0.0303 | -0.0312 | -0.0348 |
| S64Y · top-64 + 采样 tail + y exact | -0.0311 | -0.0335 | -0.0334 | -0.0368 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0290 | -0.0335 | -0.0342 | -0.0371 |
| S128 · top-128 + 采样 tail | -0.0291 | -0.0336 | -0.0337 | · |
| B64Y · top-64 bucket + y exact | -0.0279 | -0.0312 | -0.0311 | · |
| B128 · top-128 + bucket | -0.0282 | -0.0311 | -0.0317 | · |
| DD64 · top-64 + data draw | -0.0274 | -0.0310 | -0.0303 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0287 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0369 |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0482 | -0.0528 | -0.0577 | -0.0610 |
| S64Y · top-64 + 采样 tail + y exact | -0.0534 | -0.0576 | -0.0605 | -0.0652 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0498 | -0.0583 | -0.0604 | -0.0653 |
| S128 · top-128 + 采样 tail | -0.0496 | -0.0568 | -0.0608 | · |
| B64Y · top-64 bucket + y exact | -0.0477 | -0.0549 | -0.0565 | · |
| B128 · top-128 + bucket | -0.0479 | -0.0542 | -0.0570 | · |
| DD64 · top-64 + data draw | -0.0468 | -0.0509 | -0.0540 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0491 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0649 |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0476 | -0.0504 | -0.0529 | -0.0570 |
| S64Y · top-64 + 采样 tail + y exact | -0.0524 | -0.0545 | -0.0577 | -0.0604 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0498 | -0.0563 | -0.0570 | -0.0592 |
| S128 · top-128 + 采样 tail | -0.0495 | -0.0543 | -0.0554 | · |
| B64Y · top-64 bucket + y exact | -0.0454 | -0.0521 | -0.0533 | · |
| B128 · top-128 + bucket | -0.0478 | -0.0496 | -0.0542 | · |
| DD64 · top-64 + data draw | -0.0464 | -0.0494 | -0.0509 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0489 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0609 |

**〔指标：六集平均〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| B64 · top-64 + bucket（= KD α 0.8） | -0.0383 | -0.0415 | -0.0444 | -0.0479 |
| S64Y · top-64 + 采样 tail + y exact | -0.0432 | -0.0460 | -0.0479 | -0.0517 |
| S64 · top-64 + 采样 tail（4 draws） | -0.0403 | -0.0463 | -0.0483 | -0.0515 |
| S128 · top-128 + 采样 tail | -0.0398 | -0.0457 | -0.0477 | · |
| B64Y · top-64 bucket + y exact | -0.0375 | -0.0426 | -0.0439 | · |
| B128 · top-128 + bucket | -0.0387 | -0.0434 | -0.0448 | · |
| DD64 · top-64 + data draw | -0.0392 | -0.0415 | -0.0434 | · |
| DROP64 · top-64，丢掉 tail（对照） | -0.0394 | · | · | · |
| S128Y · top-128 + 采样 tail + y exact | · | · | · | -0.0519 |

### 老师 MiMo-2.6 vs. MiMo-2.5

0 线 = **同一条 CE：OPT_MUONH**（MuonH 老 LR，650B 数据；q0 为 3 个 seed 的平均），三个色系都减这一条。每个点 = 该 KD 臂的 seed 平均 − OPT_MUONH；q0 的 3 个 seed 平均成一个点。
绿 vs 橙：LR、45B KD corpus v1（tc_small cache）、seed 和数据顺序完全相同，只有 teacher 不同，两者的距离 = 2.5 − 2.6。蓝 vs 绿：同是 MiMo-2.6，但 LR 和 KD 数据都不同（蓝色系用 650B 数据），所以两者的距离不只是 LR 的影响。蓝色系的 S128Y 只跑了 q3。 这里是 Boxiang 式的数值：训练结束时的 packed 验证（6 个 decon 集合，mean6 = 六个的简单平均），取自训练日志。

**各 KD 臂 − CE（鼠标移到某个 rung 看所有线的数值）**

**蓝色系**：MiMo-2.6 teacher，α 0.8，MuonH **老 LR**（ArchScale 原公式），650B 数据— S64 / S64Y / S128Y（由浅到深；S128Y 只有 q3）

**绿色系**：MiMo-2.6 teacher，α 0.8，MuonH **新 LR 公式**（fit），tc_small 45B — S64 / S64Y / S128Y（由浅到深）

**橙色系**：MiMo-2.5 teacher，α 0.8，MuonH **新 LR 公式**（fit），tc_small 45B — S64 / S64Y / S128Y（由浅到深）

纵轴 = KD − CE：OPT_MUONH（MuonH 老 LR），三个色系都减这同一条；纵轴范围 = 当前数据的最小值到最大值。绿 / 橙色系（45B 语料）的 q3 用的是 TPP 100，和其他点不可比，不画。

**〔指标：六集平均〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0427 | -0.0463 | -0.0483 | -0.0515 |
| MiMo-2.6 老 LR S64Y | -0.0456 | -0.0460 | -0.0479 | -0.0517 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0519 |
| MiMo-2.6 新 LR S64 | -0.0528 | -0.0610 | -0.0643 | · |
| MiMo-2.6 新 LR S64Y | -0.0525 | -0.0613 | -0.0645 | · |
| MiMo-2.6 新 LR S128Y | -0.0526 | -0.0615 | -0.0637 | · |
| MiMo-2.5 新 LR S64 | -0.0561 | -0.0638 | -0.0661 | · |
| MiMo-2.5 新 LR S64Y | -0.0559 | -0.0635 | -0.0655 | · |
| MiMo-2.5 新 LR S128Y | -0.0554 | -0.0629 | -0.0675 | · |

**〔指标：val_v2〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0303 | -0.0335 | -0.0342 | -0.0371 |
| MiMo-2.6 老 LR S64Y | -0.0324 | -0.0335 | -0.0334 | -0.0368 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0369 |
| MiMo-2.6 新 LR S64 | -0.0390 | -0.0439 | -0.0442 | · |
| MiMo-2.6 新 LR S64Y | -0.0387 | -0.0440 | -0.0450 | · |
| MiMo-2.6 新 LR S128Y | -0.0392 | -0.0439 | -0.0444 | · |
| MiMo-2.5 新 LR S64 | -0.0420 | -0.0493 | -0.0497 | · |
| MiMo-2.5 新 LR S64Y | -0.0422 | -0.0495 | -0.0493 | · |
| MiMo-2.5 新 LR S128Y | -0.0426 | -0.0488 | -0.0482 | · |

**〔指标：uncheatable〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0511 | -0.0583 | -0.0604 | -0.0653 |
| MiMo-2.6 老 LR S64Y | -0.0547 | -0.0576 | -0.0605 | -0.0652 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0649 |
| MiMo-2.6 新 LR S64 | -0.0588 | -0.0731 | -0.0767 | · |
| MiMo-2.6 新 LR S64Y | -0.0580 | -0.0717 | -0.0774 | · |
| MiMo-2.6 新 LR S128Y | -0.0586 | -0.0730 | -0.0757 | · |
| MiMo-2.5 新 LR S64 | -0.0590 | -0.0745 | -0.0781 | · |
| MiMo-2.5 新 LR S64Y | -0.0592 | -0.0730 | -0.0780 | · |
| MiMo-2.5 新 LR S128Y | -0.0589 | -0.0736 | -0.0765 | · |

**〔指标：codefresh〕**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| MiMo-2.6 老 LR S64 | -0.0518 | -0.0563 | -0.0570 | -0.0592 |
| MiMo-2.6 老 LR S64Y | -0.0543 | -0.0545 | -0.0577 | -0.0604 |
| MiMo-2.6 老 LR S128Y | · | · | · | -0.0609 |
| MiMo-2.6 新 LR S64 | -0.0608 | -0.0700 | -0.0714 | · |
| MiMo-2.6 新 LR S64Y | -0.0619 | -0.0696 | -0.0710 | · |
| MiMo-2.6 新 LR S128Y | -0.0601 | -0.0701 | -0.0700 | · |
| MiMo-2.5 新 LR S64 | -0.0628 | -0.0713 | -0.0741 | · |
| MiMo-2.5 新 LR S64Y | -0.0633 | -0.0693 | -0.0762 | · |
| MiMo-2.5 新 LR S128Y | -0.0624 | -0.0704 | -0.0695 | · |

### 滑动窗口注意力 SWA

设置：MuonH，新 LR 公式（fit v2），纯 CE（不用 KD），128 选 8 MoE；q0–q3，部分组 q0 有 3 个 seed。
左图：softmax router，0 线 = **MUONH_FIT**（全注意力）；右图：DSV3 router，0 线 = **MUONH_FIT_DSV3**（全注意力）。数值 = 改动 − 0 线（doc-isolated，负数 = 改动更好）；各改动的具体设定见下表。

| 改动 | Change ID | 具体改了什么 | 对照 | LR 公式（按实际峰值 LR 判断） | 已有结果 |
|---|---|---|---|---|---|
| ■ SWA（基础版） | `SWA_FIT` | 每 6 层中 5 层滑动窗口注意力（窗口 2048，RoPE）+ 1 层全注意力（NoPE） | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA，全注意力层用 RoPE | `SWA_FIT_ROPE` | 同基础版，但全注意力层也用 RoPE | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA，窗口 4096 | `SWA_FIT_W4K` | 同基础版，窗口 4096 | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA，窗口 1024 | `SWA_FIT_W1K` | 同基础版，窗口 1024 | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + attention sink | `SWA_FIT_SINK` | 同基础版 + 可学习 attention sink（gpt-oss 式：每层每个 query head 一个可学习的 sink logit） | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + sink + 窗口 1024 | `SWA_FIT_SINK_W1K` | attention sink + 窗口 1024 | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + sink + 窗口 512 | `SWA_FIT_SINK_W512` | attention sink + 窗口 512（窗口这条轴往下扫） | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + sink + 窗口 128 | `SWA_FIT_SINK_W128` | attention sink + 窗口 128（窗口这条轴往下扫） | `MUONH_FIT` | 新公式（fit v2） | q0, q1, q2, q3 |
| ■ SWA + sink + 窗口 512，3:1（靠底，q3 没训） | `SWA_FIT_SINK_W512_R3` | 同窗口 512 + sink，但每 4 层 1 层全注意力（NoPE），局部:全局从 5:1 改成 3:1（比例这条轴；Boxiang 10-30） | `MUONH_FIT` | 新公式（fit v2） | q0, q1 |
| ■ SWA + sink + 窗口 512，3:1（靠顶） | `SWA_FIT_SINK_W512_R3T` | 同 3:1，但全注意力层从顶往下数（最后一层一定是全注意力，和 5:1 一样）；R3 从底往上数，有的深度最顶两层都是 SWA。q0（12 层）和 q2（24 层）层数是 4 的倍数，两种数法排出来一样，两条线用同一个 run（q2 的 argv 与 R3 q2 的 golden 逐项相同）；只有 q1、q3 两者不同，R3 的 q3 没训 | `MUONH_FIT` | 新公式（fit v2） | q1, q2, q3 |

**〔指标：val_v2〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0030 | 0.0012 | -0.0011 | 0.0000 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0216 | -0.0003 | 0.0016 | 0.0011 |
| SWA，窗口 4096 − MUONH_FIT | 0.0026 | 0.0056 | -0.0018 | 0.0003 |
| SWA，窗口 1024 − MUONH_FIT | 0.0023 | -0.0035 | 0.0005 | -0.0012 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0031 | -0.0053 | -0.0027 | -0.0020 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0029 | -0.0043 | -0.0043 | -0.0055 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0042 | -0.0060 | -0.0081 | -0.0087 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0044 | -0.0043 | -0.0056 | -0.0070 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0103 | -0.0131 | · | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | · | -0.0092 | -0.0086 | -0.0072 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

**〔指标：uncheatable〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0025 | 0.0000 | -0.0037 | -0.0040 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0144 | -0.0020 | 0.0015 | 0.0013 |
| SWA，窗口 4096 − MUONH_FIT | 0.0006 | 0.0031 | -0.0034 | -0.0008 |
| SWA，窗口 1024 − MUONH_FIT | 0.0059 | -0.0041 | 0.0011 | -0.0031 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0050 | -0.0092 | -0.0048 | -0.0038 |
| SWA + sink + 窗口 1024 − MUONH_FIT | 0.0007 | -0.0065 | -0.0078 | -0.0096 |
| SWA + sink + 窗口 512 − MUONH_FIT | 0.0002 | -0.0107 | -0.0125 | -0.0137 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0093 | -0.0079 | -0.0086 | -0.0113 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0071 | -0.0165 | · | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | · | -0.0149 | -0.0102 | -0.0139 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

**〔指标：codefresh〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0054 | -0.0047 | -0.0045 | -0.0030 |
| SWA，全注意力层用 RoPE − MUONH_FIT | -0.0031 | -0.0049 | -0.0030 | -0.0000 |
| SWA，窗口 4096 − MUONH_FIT | 0.0027 | 0.0041 | -0.0032 | 0.0003 |
| SWA，窗口 1024 − MUONH_FIT | 0.0012 | -0.0078 | -0.0037 | -0.0047 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0081 | -0.0093 | -0.0069 | -0.0070 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0043 | -0.0133 | -0.0091 | -0.0096 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0050 | -0.0124 | -0.0146 | -0.0139 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0135 | -0.0060 | -0.0091 | -0.0107 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0042 | -0.0144 | · | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | · | -0.0143 | -0.0107 | -0.0104 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

**〔指标：v3small〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | 0.0012 | -0.0019 | -0.0185 | -0.0555 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0114 | -0.0041 | -0.0175 | -0.0529 |
| SWA，窗口 4096 − MUONH_FIT | 0.0029 | -0.0000 | -0.0180 | -0.0511 |
| SWA，窗口 1024 − MUONH_FIT | -0.0001 | -0.0062 | -0.0144 | -0.0534 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0010 | -0.0062 | -0.0209 | -0.0567 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0003 | -0.0090 | -0.0209 | -0.0444 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0029 | -0.0056 | 0.0292 | -0.0085 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0086 | -0.0025 | 0.0012 | -0.0059 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0046 | 0.0018 | · | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | · | -0.0113 | -0.0060 | -0.0469 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

**〔指标：pile_test〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0051 | -0.0010 | -0.0037 | -0.0017 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0131 | 0.0000 | -0.0010 | 0.0010 |
| SWA，窗口 4096 − MUONH_FIT | 0.0007 | 0.0046 | -0.0035 | 0.0014 |
| SWA，窗口 1024 − MUONH_FIT | 0.0004 | -0.0038 | -0.0023 | -0.0029 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0066 | -0.0075 | -0.0057 | -0.0033 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0037 | -0.0069 | -0.0090 | -0.0066 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0097 | -0.0118 | -0.0114 | -0.0091 |
| SWA + sink + 窗口 128 − MUONH_FIT | -0.0002 | -0.0090 | -0.0100 | -0.0067 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0130 | -0.0134 | · | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | · | -0.0124 | -0.0080 | -0.0083 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

**〔指标：pile_10k〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0058 | 0.0010 | -0.0002 | -0.0022 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0226 | 0.0005 | 0.0052 | 0.0023 |
| SWA，窗口 4096 − MUONH_FIT | 0.0018 | 0.0079 | -0.0009 | 0.0002 |
| SWA，窗口 1024 − MUONH_FIT | 0.0036 | -0.0053 | 0.0014 | -0.0031 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0077 | -0.0073 | -0.0020 | -0.0030 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0027 | -0.0065 | -0.0055 | -0.0114 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0067 | -0.0151 | -0.0089 | -0.0121 |
| SWA + sink + 窗口 128 − MUONH_FIT | -0.0004 | -0.0113 | -0.0099 | -0.0096 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0163 | -0.0196 | · | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | · | -0.0136 | -0.0108 | -0.0034 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

**〔指标：六集平均〕**

**softmax router：各改动 − MUONH_FIT（全注意力，softmax router）**

| 线 | q0 · 48M | q1 · 154M | q2 · 356M | q3 · 683M |
|---|---|---|---|---|
| SWA − 无 SWA（MUONH_FIT） | -0.0034 | -0.0009 | -0.0053 | -0.0111 |
| SWA，全注意力层用 RoPE − MUONH_FIT | 0.0134 | -0.0018 | -0.0022 | -0.0079 |
| SWA，窗口 4096 − MUONH_FIT | 0.0019 | 0.0042 | -0.0051 | -0.0083 |
| SWA，窗口 1024 − MUONH_FIT | 0.0022 | -0.0051 | -0.0029 | -0.0114 |
| SWA + 可学习 attention sink（gpt-oss 式）− MUONH_FIT | -0.0052 | -0.0075 | -0.0072 | -0.0126 |
| SWA + sink + 窗口 1024 − MUONH_FIT | -0.0022 | -0.0078 | -0.0094 | -0.0145 |
| SWA + sink + 窗口 512 − MUONH_FIT | -0.0047 | -0.0103 | -0.0044 | -0.0110 |
| SWA + sink + 窗口 128 − MUONH_FIT | 0.0059 | -0.0068 | -0.0070 | -0.0085 |
| SWA + sink + 窗口 512，局部:全局 3:1（全注意力层靠底，q3 没训）− MUONH_FIT | -0.0092 | -0.0125 | · | · |
| SWA + sink + 窗口 512，3:1（全注意力层靠顶）− MUONH_FIT | · | -0.0126 | -0.0090 | -0.0150 |

**DSV3 router：各改动 − MUONH_FIT_DSV3（全注意力，DSV3 router）**

每种改动相对各自对照的 Δloss（全部是新 LR 公式；有 3 个 seed 的点 = 3 个 seed 按 seed 配对差的平均，其余是 1 个 seed；鼠标移到某个 rung 看所有改动的数值）

### KD − CE（负数 = KD 更好）

| rung | 优化器 | loss type | α | val_v2 | uncheatable | codefresh | v3small | pile_test | pile_10k | 六集平均 |
|---|---|---|---|---|---|---|---|---|---|---|
| q0 | MuonH | KD | 0.7 | −0.027 | −0.046 | −0.043 | −0.036 | −0.035 | −0.035 | −0.037 |
| q0 | MuonH | KD | 0.8 | −0.028 | −0.048 | −0.048 | −0.036 | −0.035 | −0.035 | −0.038 |
| q0 | MuonH | KD | 0.9 | −0.029 | −0.049 | −0.048 | −0.034 | −0.035 | −0.034 | −0.038 |
| q1 | MuonH | KD | 0.7 | −0.030 | −0.053 | −0.048 | −0.039 | −0.039 | −0.041 | −0.042 |
| q1 | MuonH | KD | 0.8 | −0.030 | −0.053 | −0.050 | −0.036 | −0.038 | −0.041 | −0.041 |
| q1 | MuonH | KD | 0.9 | −0.031 | −0.056 | −0.052 | −0.036 | −0.037 | −0.040 | −0.042 |
| q2 | MuonH | KD | 0.7 | −0.031 | −0.054 | −0.050 | −0.041 | −0.042 | −0.042 | −0.043 |
| q2 | MuonH | KD | 0.8 | −0.031 | −0.058 | −0.053 | −0.041 | −0.041 | −0.042 | −0.044 |
| q2 | MuonH | KD | 0.9 | −0.030 | −0.058 | −0.052 | −0.039 | −0.040 | −0.042 | −0.044 |
| q3 | MuonH | KD | 0.7 | −0.035 | −0.060 | −0.055 | −0.045 | −0.044 | −0.046 | −0.047 |
| q3 | MuonH | KD | 0.8 | −0.035 | −0.061 | −0.057 | −0.043 | −0.045 | −0.046 | −0.048 |
| q3 | MuonH | KD | 0.9 | −0.034 | −0.062 | −0.056 | −0.039 | −0.042 | −0.044 | −0.046 |
| q4 | MuonH | KD | 0.7 | −0.037 | −0.063 | −0.057 | −0.044 | −0.048 | −0.048 | −0.050 |
| q4 | MuonH | KD | 0.8 | −0.034 | −0.064 | −0.059 | −0.015 | −0.048 | −0.059 | −0.046 |
| q4 | MuonH | KD | 0.9 | −0.038 | −0.065 | −0.061 | −0.011 | −0.045 | −0.054 | −0.045 |

## 页签：EMA实验

### 59B checkpoint 平均 vs Qwen3-30B-A3B-Base · downstream

把 59B 生产 run 的几个 checkpoint 按权重平均成一个模型，再用同一套评测。每一组用它最新的一步命名（M94 = 最新的是第 94,000 步，M97 = 最终的第 97,330 步）。分数 ×100，每个任务取主指标（和 59B downstream 成绩表相同的 36 个）。Δ = 平均模型 − Qwen3-30B-A3B-Base；▲ / ▼ = 差距超过 2 倍标准误，≈ = 在噪声以内。评测还没跑完的模型，平均 Δ 只算它已出分的任务，和别的行不能直接比（灰色）；“vs 未平均”只算两边都有分的任务。

| 模型 | 平均方式 | 已出分 | 有分任务 | 平均 Δ vs Base | ▲ | ▼ | 平均 Δ vs 未平均 |
|---|---|---|---|---|---|---|---|
| M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 |
| 第 94,000 步（未平均） | 这一组最新的 checkpoint 本身，作对照 | 66 / 66 | 36 / 36 | +3.44 | 17 | 2 |   |
| M94_U2 | uniform, last 2 | 66 / 66 | 36 / 36 | +3.37 | 17 | 1 | -0.070 ▲ · 0 ▼ |
| M94_U3 | uniform, last 3 | 66 / 66 | 36 / 36 | +3.55 | 17 | 2 | +0.101 ▲ · 0 ▼ |
| M94_U5 | uniform, last 5 | 66 / 66 | 36 / 36 | +3.88 | 20 | 2 | +0.442 ▲ · 0 ▼ |
| M94_U8 | uniform, last 8 | 66 / 66 | 36 / 36 | +4.09 | 20 | 1 | +0.652 ▲ · 0 ▼ |
| M94_LIN5 | linear 5:4:3:2:1, last 5 | 66 / 66 | 36 / 36 | +3.81 | 18 | 1 | +0.372 ▲ · 0 ▼ |
| M94_EXP6 | exp 0.67, last 6 | 66 / 66 | 36 / 36 | +3.99 | 19 | 1 | +0.552 ▲ · 0 ▼ |
| M94_EXPr05 | exp 0.5, last 4 | 66 / 66 | 36 / 36 | +3.69 | 17 | 1 | +0.251 ▲ · 0 ▼ |
| M94_POLYH | Polyak, 2nd half of the decay | 66 / 66 | 36 / 36 | +4.21 | 20 | 1 | +0.773 ▲ · 0 ▼ |
| M94_POLY | Polyak, all of phase 2 | 66 / 66 | 36 / 36 | +3.25 | 18 | 2 | -0.193 ▲ · 6 ▼ |
| M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 |
| 第 97,330 步（未平均） | 这一组最新的 checkpoint 本身，作对照 | 66 / 66 | 36 / 36 | +3.68 | 19 | 1 |   |
| M97_U2 | uniform, last 2 | 66 / 66 | 36 / 36 | +3.62 | 18 | 1 | -0.070 ▲ · 0 ▼ |
| M97_U3 | uniform, last 3 | 66 / 66 | 36 / 36 | +3.80 | 19 | 1 | +0.110 ▲ · 0 ▼ |
| M97_U5 | uniform, last 5 | 66 / 66 | 36 / 36 | +3.85 | 18 | 1 | +0.170 ▲ · 0 ▼ |
| M97_U8 | uniform, last 8 | 66 / 66 | 36 / 36 | +4.01 | 19 | 2 | +0.330 ▲ · 0 ▼ |
| M97_LIN5 | linear 5:4:3:2:1, last 5 | 66 / 66 | 36 / 36 | +3.87 | 19 | 1 | +0.190 ▲ · 0 ▼ |
| M97_EXP6 | exp 0.67, last 6 | 66 / 66 | 36 / 36 | +3.95 | 20 | 1 | +0.270 ▲ · 0 ▼ |
| M97_EXPr05 | exp 0.5, last 4 | 66 / 66 | 36 / 36 | +3.69 | 19 | 1 | +0.000 ▲ · 0 ▼ |
| M97_POLYH | Polyak, 2nd half of the decay | 66 / 66 | 36 / 36 | +4.05 | 20 | 1 | +0.360 ▲ · 0 ▼ |
| M97_POLY | Polyak, all of phase 2 | 66 / 66 | 36 / 36 | +3.50 | 18 | 2 | -0.182 ▲ · 6 ▼ |
| M97_DU3 | dense: uniform, last 3 (250-step) | 66 / 66 | 36 / 36 | +3.69 | 18 | 1 | +0.010 ▲ · 0 ▼ |
| M97_DU5 | dense: uniform, last 5 | 66 / 66 | 36 / 36 | +3.69 | 18 | 1 | +0.000 ▲ · 0 ▼ |
| M97_DU10 | dense: uniform, last 10 (~2,080 steps) | 66 / 66 | 36 / 36 | +3.56 | 17 | 1 | -0.120 ▲ · 0 ▼ |
| M97_DLIN5 | dense: last 5, 5:4:3:2:1 | 66 / 66 | 36 / 36 | +3.74 | 17 | 1 | +0.060 ▲ · 0 ▼ |
| M97_DEXPT500 | dense: exp(-d/500 steps) | 66 / 66 | 36 / 36 | +3.64 | 18 | 1 | -0.040 ▲ · 0 ▼ |
| M97_DEXPT1000 | dense: exp(-d/1000 steps) | 66 / 66 | 36 / 36 | +3.79 | 18 | 1 | +0.100 ▲ · 0 ▼ |

各任务成绩：每格上面是分数，下面是 Δ vs Base；每行最高分加粗

**〔视图：M94：最新 checkpoint 第 94,000 步〕**

| 任务 | 指标 | Qwen3-30B-A3B-Base | 未平均 | U2 | U3 | U5 | U8 | LIN5 | EXP6 | EXPr05 | POLYH | POLY |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 |
| MMLU-Pro | EM（官方） | 61.7 | 66.9+5.2 ▲ | 67.5+5.8 ▲ | 68.3+6.6 ▲ | 68.2+6.6 ▲ | 68.8+7.1 ▲ | 68.3+6.6 ▲ | 68.2+6.6 ▲ | 68.0+6.4 ▲ | 69.3+7.6 ▲ | 69.6+8.0 ▲ |
| MMLU | acc 总分 | 80.9 | 84.5+3.5 ▲ | 84.6+3.7 ▲ | 84.5+3.6 ▲ | 84.7+3.8 ▲ | 84.8+3.8 ▲ | 84.7+3.8 ▲ | 84.8+3.9 ▲ | 84.7+3.8 ▲ | 84.8+3.8 ▲ | 84.4+3.5 ▲ |
| MMLU-Redux | acc | 85.4 | 87.5+2.1 ▲ | 88.0+2.6 ▲ | 87.9+2.5 ▲ | 88.0+2.6 ▲ | 88.3+2.9 ▲ | 88.0+2.7 ▲ | 88.0+2.7 ▲ | 87.7+2.4 ▲ | 88.0+2.7 ▲ | 87.9+2.6 ▲ |
| GPQA-Diamond 采样 | pass@1 | 33.5 | 42.7+9.2 ▲ | 42.6+9.1 ▲ | 42.6+9.2 ▲ | 43.2+9.7 ▲ | 44.0+10.6 ▲ | 42.1+8.7 ▲ | 43.8+10.3 ▲ | 43.2+9.7 ▲ | 43.9+10.4 ▲ | 41.7+8.3 ▲ |
| GPQA-Diamond greedy | EM | 38.3 | 42.3+4.1 ≈ | 39.8+1.5 ≈ | 40.8+2.6 ≈ | 41.8+3.6 ≈ | 44.9+6.6 ≈ | 44.4+6.1 ≈ | 47.4+9.2 ≈ | 41.8+3.6 ≈ | 42.3+4.1 ≈ | 37.8-0.5 ≈ |
| AGIEval-en | EM 宏平均（官方） | 65.6 | 67.3+1.7 ≈ | 67.2+1.6 ≈ | 68.0+2.5 ≈ | 68.9+3.4 ▲ | 69.3+3.7 ▲ | 69.4+3.8 ▲ | 68.7+3.1 ▲ | 68.0+2.4 ≈ | 69.7+4.1 ▲ | 70.1+4.6 ▲ |
| SuperGPQA | EM | 35.2 | 38.2+3.0 ▲ | 38.4+3.2 ▲ | 38.9+3.8 ▲ | 39.3+4.1 ▲ | 39.3+4.2 ▲ | 39.2+4.0 ▲ | 39.1+3.9 ▲ | 39.1+3.9 ▲ | 39.7+4.5 ▲ | 39.0+3.8 ▲ |
| 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 |
| MATH-500 | pass@1 | 58.6 | 61.1+2.6 ≈ | 61.3+2.7 ≈ | 60.7+2.1 ≈ | 62.4+3.8 ≈ | 62.1+3.5 ≈ | 61.8+3.2 ≈ | 62.2+3.7 ≈ | 61.3+2.7 ≈ | 62.1+3.6 ≈ | 59.8+1.3 ≈ |
| Minerva MATH | EM | 63.2 | 67.7+4.5 ▲ | 67.7+4.5 ▲ | 67.6+4.4 ▲ | 68.6+5.4 ▲ | 67.1+3.9 ▲ | 68.0+4.8 ▲ | 68.5+5.3 ▲ | 67.7+4.5 ▲ | 68.1+4.9 ▲ | 64.8+1.6 ≈ |
| GSM8K NeMo 提示 | EM | 88.9 | 89.4+0.5 ≈ | 89.4+0.5 ≈ | 89.2+0.3 ≈ | 89.1+0.2 ≈ | 90.6+1.7 ≈ | 88.9+0.0 ≈ | 88.9-0.1 ≈ | 89.2+0.3 ≈ | 90.8+1.9 ≈ | 91.6+2.7 ▲ |
| GSM8K Wei 提示 | EM strict | 82.9 | 89.1+6.1 ▲ | 90.1+7.1 ▲ | 89.8+6.9 ▲ | 90.4+7.4 ▲ | 91.2+8.3 ▲ | 90.5+7.6 ▲ | 90.8+7.8 ▲ | 90.4+7.5 ▲ | 91.8+8.9 ▲ | 91.7+8.7 ▲ |
| AIME 2024 | pass@1 | 4.0 | 5.5+1.6 ≈ | 4.8+0.8 ≈ | 4.9+0.9 ≈ | 4.9+0.9 ≈ | 6.9+2.9 ≈ | 6.5+2.5 ≈ | 6.8+2.8 ≈ | 5.6+1.7 ≈ | 6.5+2.5 ≈ | 6.5+2.5 ≈ |
| AIME 2025 | pass@1 | 2.2 | 3.7+1.6 ≈ | 3.1+0.9 ≈ | 3.2+1.0 ≈ | 5.3+3.1 ≈ | 3.9+1.7 ≈ | 4.2+2.0 ≈ | 4.0+1.8 ≈ | 2.5+0.3 ≈ | 4.3+2.1 ≈ | 2.9+0.7 ≈ |
| HMMT Feb 2025 | pass@1 | 0.3 | 1.1+0.8 ≈ | 0.6+0.3 ≈ | 0.8+0.5 ≈ | 1.0+0.7 ≈ | 1.1+0.8 ≈ | 1.0+0.7 ≈ | 1.1+0.8 ≈ | 0.8+0.5 ≈ | 1.1+0.8 ≈ | 0.7+0.4 ≈ |
| 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 |
| LiveCodeBench greedy | pass@1 | 36.1 | 37.7+1.6 ≈ | 39.1+2.9 ≈ | 38.9+2.7 ≈ | 39.4+3.3 ≈ | 40.8+4.6 ▲ | 39.3+3.2 ≈ | 40.1+4.0 ≈ | 39.3+3.2 ≈ | 41.7+5.6 ▲ | 38.7+2.6 ≈ |
| HumanEval | pass@1 | 69.5 | 77.1+7.6 ≈ | 77.2+7.8 ≈ | 76.8+7.4 ≈ | 78.8+9.3 ▲ | 76.9+7.5 ≈ | 77.4+8.0 ≈ | 77.7+8.3 ≈ | 77.3+7.8 ≈ | 76.6+7.2 ≈ | 76.2+6.7 ≈ |
| MBPP | pass@1 | 78.6 | 80.5+2.0 ≈ | 80.6+2.1 ≈ | 80.2+1.6 ≈ | 80.8+2.2 ≈ | 81.2+2.7 ≈ | 80.5+2.0 ≈ | 80.9+2.3 ≈ | 80.4+1.9 ≈ | 81.8+3.3 ≈ | 81.6+3.0 ≈ |
| LiveCodeBench 采样 | pass@1 | 35.8 | 37.8+1.9 ≈ | 38.8+3.0 ≈ | 39.1+3.3 ≈ | 40.3+4.5 ▲ | 40.7+4.9 ▲ | 39.6+3.8 ≈ | 39.8+4.0 ▲ | 39.2+3.4 ≈ | 41.1+5.3 ▲ | 39.2+3.4 ≈ |
| 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 |
| TriviaQA | EM | 69.6 | 81.7+12.1 ▲ | 82.1+12.5 ▲ | 81.9+12.3 ▲ | 82.1+12.5 ▲ | 81.8+12.2 ▲ | 82.2+12.6 ▲ | 82.3+12.7 ▲ | 82.2+12.6 ▲ | 81.4+11.8 ▲ | 80.0+10.4 ▲ |
| Natural Questions | EM | 33.1 | 40.9+7.8 ▲ | 41.0+7.9 ▲ | 41.3+8.2 ▲ | 41.2+8.1 ▲ | 41.3+8.2 ▲ | 41.4+8.3 ▲ | 41.4+8.3 ▲ | 41.3+8.2 ▲ | 41.2+8.1 ▲ | 40.2+7.1 ▲ |
| PopQA | acc（子串，官方） | 28.7 | 42.4+13.7 ▲ | 42.7+14.0 ▲ | 42.8+14.2 ▲ | 42.9+14.2 ▲ | 42.8+14.1 ▲ | 43.1+14.4 ▲ | 43.1+14.5 ▲ | 42.9+14.3 ▲ | 42.7+14.0 ▲ | 40.3+11.6 ▲ |
| SimpleQA | F1 | 6.2 | 11.6+5.4 ▲ | 11.4+5.3 ▲ | 11.3+5.2 ▲ | 11.2+5.0 ▲ | 11.0+4.8 ▲ | 11.3+5.2 ▲ | 11.5+5.3 ▲ | 11.4+5.3 ▲ | 10.9+4.8 ▲ | 10.0+3.8 ▲ |
| SimpleQA-Verified | 裁判准确率 | 6.8 | 12.7+5.9 ▲ | 12.6+5.8 ▲ | 13.1+6.3 ▲ | 12.5+5.7 ▲ | 12.2+5.4 ▲ | 12.5+5.7 ▲ | 12.6+5.8 ▲ | 13.1+6.3 ▲ | 12.0+5.2 ▲ | 9.8+3.0 ▲ |
| FACTS-parametric | 裁判准确率 | 3.5 | 14.8+11.3 ▲ | 14.7+11.2 ▲ | 14.7+11.2 ▲ | 15.0+11.5 ▲ | 14.6+11.1 ▲ | 15.1+11.7 ▲ | 15.1+11.6 ▲ | 14.9+11.4 ▲ | 14.9+11.4 ▲ | 11.5+8.0 ▲ |
| 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 |
| Global-MMLU-zh | acc | 77.5 | 78.0+0.5 ≈ | 77.0-0.5 ≈ | 79.0+1.5 ≈ | 79.0+1.5 ≈ | 79.2+1.8 ≈ | 78.2+0.8 ≈ | 78.2+0.8 ≈ | 78.8+1.2 ≈ | 80.2+2.8 ≈ | 78.0+0.5 ≈ |
| INCLUDE-zh | acc | 87.0 | 70.3-16.7 ▼ | 69.0-18.0 ▼ | 69.5-17.4 ▼ | 68.4-18.5 ▼ | 69.2-17.8 ▼ | 68.4-18.5 ▼ | 68.4-18.5 ▼ | 69.7-17.2 ▼ | 70.1-16.9 ▼ | 67.7-19.3 ▼ |
| MGSM-zh | EM | 82.8 | 85.6+2.8 ≈ | 83.6+0.8 ≈ | 86.4+3.6 ≈ | 84.8+2.0 ≈ | 86.8+4.0 ≈ | 84.8+2.0 ≈ | 83.2+0.4 ≈ | 85.2+2.4 ≈ | 86.8+4.0 ≈ | 86.0+3.2 ≈ |
| 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 |
| HellaSwag | acc_norm | 83.1 | 86.1+3.0 ▲ | 86.2+3.1 ▲ | 86.1+3.0 ▲ | 86.0+2.9 ▲ | 86.0+2.9 ▲ | 86.1+3.0 ▲ | 86.1+3.0 ▲ | 86.2+3.1 ▲ | 86.0+2.9 ▲ | 85.7+2.6 ▲ |
| WinoGrande | acc | 78.5 | 83.3+4.7 ▲ | 83.9+5.4 ▲ | 84.1+5.6 ▲ | 83.6+5.1 ▲ | 83.4+4.9 ▲ | 83.1+4.6 ▲ | 84.0+5.4 ▲ | 84.0+5.4 ▲ | 84.0+5.4 ▲ | 83.7+5.1 ▲ |
| ARC-Challenge | acc_norm | 94.1 | 95.1+1.0 ≈ | 94.8+0.7 ≈ | 94.8+0.7 ≈ | 95.2+1.1 ≈ | 95.1+1.0 ≈ | 95.1+0.9 ≈ | 95.0+0.9 ≈ | 95.1+1.0 ≈ | 94.9+0.8 ≈ | 94.6+0.5 ≈ |
| CommonsenseQA | acc | 87.0 | 83.9-3.0 ▼ | 84.2-2.8 ≈ | 83.7-3.3 ▼ | 83.8-3.2 ▼ | 84.5-2.5 ≈ | 84.4-2.6 ≈ | 84.4-2.5 ≈ | 84.4-2.6 ≈ | 84.3-2.7 ≈ | 84.0-2.9 ▼ |
| PIQA | acc_norm | 81.1 | 85.0+3.9 ▲ | 84.7+3.6 ▲ | 84.8+3.7 ▲ | 84.8+3.7 ▲ | 85.0+3.9 ▲ | 84.8+3.7 ▲ | 84.9+3.8 ▲ | 84.7+3.6 ▲ | 85.0+3.9 ▲ | 85.4+4.2 ▲ |
| RACE-high | acc | 89.3 | 88.3-1.0 ≈ | 88.3-1.0 ≈ | 88.6-0.7 ≈ | 88.6-0.7 ≈ | 88.9-0.5 ≈ | 88.5-0.9 ≈ | 88.3-1.0 ≈ | 88.2-1.1 ≈ | 88.9-0.4 ≈ | 88.9-0.4 ≈ |
| OpenBookQA | acc_norm | 44.8 | 48.4+3.6 ≈ | 48.2+3.4 ≈ | 46.6+1.8 ≈ | 48.4+3.6 ≈ | 48.0+3.2 ≈ | 47.8+3.0 ≈ | 48.2+3.4 ≈ | 48.2+3.4 ≈ | 48.6+3.8 ≈ | 48.6+3.8 ≈ |
| Social IQa | acc | 52.5 | 50.7-1.8 ≈ | 51.1-1.4 ≈ | 50.6-1.9 ≈ | 51.3-1.2 ≈ | 51.2-1.3 ≈ | 51.1-1.4 ≈ | 50.9-1.6 ≈ | 50.9-1.6 ≈ | 51.5-1.0 ≈ | 52.7+0.2 ≈ |
| TruthfulQA | acc | 45.8 | 56.7+11.0 ▲ | 56.9+11.1 ▲ | 57.4+11.7 ▲ | 57.5+11.7 ▲ | 56.3+10.5 ▲ | 57.1+11.3 ▲ | 57.2+11.4 ▲ | 57.1+11.4 ▲ | 56.6+10.8 ▲ | 57.5+11.7 ▲ |

**〔视图：M97：最新 checkpoint 第 97,330 步〕**

| 任务 | 指标 | Qwen3-30B-A3B-Base | 未平均 | U2 | U3 | U5 | U8 | LIN5 | EXP6 | EXPr05 | POLYH | POLY | DU3 | DU5 | DU10 | DLIN5 | DEXPT500 | DEXPT1000 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 | 知识 / 推理考试 |
| MMLU-Pro | EM（官方） | 61.7 | 67.8+6.1 ▲ | 67.4+5.7 ▲ | 67.3+5.6 ▲ | 68.2+6.5 ▲ | 68.5+6.8 ▲ | 67.8+6.1 ▲ | 67.9+6.2 ▲ | 67.4+5.7 ▲ | 68.9+7.2 ▲ | 69.4+7.7 ▲ | 67.4+5.7 ▲ | 67.3+5.7 ▲ | 67.4+5.7 ▲ | 67.5+5.8 ▲ | 67.6+5.9 ▲ | 67.5+5.8 ▲ |
| MMLU | acc 总分 | 80.9 | 84.7+3.8 ▲ | 84.7+3.8 ▲ | 84.8+3.9 ▲ | 84.8+3.8 ▲ | 84.8+3.9 ▲ | 84.7+3.8 ▲ | 84.9+4.0 ▲ | 84.8+3.8 ▲ | 84.9+4.0 ▲ | 84.4+3.5 ▲ | 84.6+3.7 ▲ | 84.6+3.7 ▲ | 84.6+3.6 ▲ | 84.6+3.7 ▲ | 84.6+3.7 ▲ | 84.7+3.8 ▲ |
| MMLU-Redux | acc | 85.4 | 88.1+2.8 ▲ | 88.1+2.8 ▲ | 87.9+2.6 ▲ | 88.1+2.7 ▲ | 88.2+2.9 ▲ | 87.9+2.5 ▲ | 88.1+2.8 ▲ | 88.0+2.6 ▲ | 88.1+2.8 ▲ | 87.9+2.5 ▲ | 87.8+2.5 ▲ | 87.9+2.6 ▲ | 87.9+2.6 ▲ | 87.8+2.5 ▲ | 88.0+2.6 ▲ | 88.0+2.6 ▲ |
| GPQA-Diamond 采样 | pass@1 | 33.5 | 43.8+10.3 ▲ | 43.4+9.9 ▲ | 43.4+9.9 ▲ | 42.8+9.3 ▲ | 43.8+10.4 ▲ | 43.8+10.3 ▲ | 43.6+10.1 ▲ | 43.7+10.2 ▲ | 44.0+10.5 ▲ | 41.2+7.7 ▲ | 44.4+10.9 ▲ | 43.5+10.0 ▲ | 43.1+9.6 ▲ | 43.8+10.3 ▲ | 43.5+10.0 ▲ | 43.9+10.4 ▲ |
| GPQA-Diamond greedy | EM | 38.3 | 37.8-0.5 ≈ | 39.8+1.5 ≈ | 40.8+2.6 ≈ | 42.9+4.6 ≈ | 42.9+4.6 ≈ | 43.9+5.6 ≈ | 44.9+6.6 ≈ | 37.8-0.5 ≈ | 38.8+0.5 ≈ | 42.3+4.1 ≈ | 41.8+3.6 ≈ | 42.3+4.1 ≈ | 39.3+1.0 ≈ | 41.8+3.6 ≈ | 37.2-1.0 ≈ | 41.8+3.6 ≈ |
| AGIEval-en | EM 宏平均（官方） | 65.6 | 68.1+2.5 ▲ | 67.9+2.3 ≈ | 68.3+2.7 ▲ | 69.0+3.4 ▲ | 69.1+3.5 ▲ | 68.9+3.3 ▲ | 68.4+2.8 ▲ | 68.9+3.4 ▲ | 69.3+3.7 ▲ | 69.6+4.0 ▲ | 67.7+2.1 ≈ | 67.2+1.7 ≈ | 67.7+2.1 ≈ | 67.4+1.9 ≈ | 67.3+1.7 ≈ | 68.2+2.7 ▲ |
| SuperGPQA | EM | 35.2 | 38.9+3.7 ▲ | 38.8+3.6 ▲ | 38.6+3.5 ▲ | 38.8+3.6 ▲ | 39.3+4.1 ▲ | 38.9+3.8 ▲ | 38.7+3.6 ▲ | 38.6+3.4 ▲ | 39.7+4.5 ▲ | 39.1+4.0 ▲ | 39.0+3.9 ▲ | 38.8+3.6 ▲ | 38.8+3.6 ▲ | 38.7+3.5 ▲ | 38.6+3.5 ▲ | 38.9+3.8 ▲ |
| 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 | 数学 |
| MATH-500 | pass@1 | 58.6 | 61.0+2.4 ≈ | 60.9+2.4 ≈ | 61.3+2.7 ≈ | 61.6+3.1 ≈ | 62.7+4.1 ≈ | 61.2+2.6 ≈ | 61.5+2.9 ≈ | 61.5+2.9 ≈ | 62.5+3.9 ≈ | 59.5+0.9 ≈ | 61.1+2.5 ≈ | 60.7+2.1 ≈ | 60.9+2.3 ≈ | 60.6+2.1 ≈ | 61.2+2.7 ≈ | 61.3+2.7 ≈ |
| Minerva MATH | EM | 63.2 | 68.3+5.1 ▲ | 68.3+5.1 ▲ | 68.0+4.8 ▲ | 68.0+4.8 ▲ | 68.5+5.3 ▲ | 68.2+5.0 ▲ | 68.3+5.1 ▲ | 68.2+5.0 ▲ | 67.7+4.5 ▲ | 65.3+2.1 ▲ | 68.0+4.8 ▲ | 67.7+4.5 ▲ | 68.0+4.8 ▲ | 67.6+4.4 ▲ | 68.1+4.9 ▲ | 68.1+4.9 ▲ |
| GSM8K NeMo 提示 | EM | 88.9 | 89.0+0.1 ≈ | 89.3+0.4 ≈ | 88.9-0.1 ≈ | 88.2-0.7 ≈ | 90.0+1.1 ≈ | 88.9-0.1 ≈ | 88.6-0.3 ≈ | 89.1+0.2 ≈ | 90.7+1.7 ≈ | 90.9+2.0 ≈ | 89.2+0.2 ≈ | 88.8-0.2 ≈ | 88.9+0.0 ≈ | 89.3+0.4 ≈ | 89.5+0.5 ≈ | 89.1+0.2 ≈ |
| GSM8K Wei 提示 | EM strict | 82.9 | 89.2+6.2 ▲ | 89.4+6.4 ▲ | 89.8+6.9 ▲ | 90.7+7.7 ▲ | 90.7+7.7 ▲ | 90.1+7.1 ▲ | 90.3+7.4 ▲ | 90.0+7.1 ▲ | 91.0+8.0 ▲ | 92.2+9.2 ▲ | 89.0+6.1 ▲ | 89.5+6.6 ▲ | 89.5+6.5 ▲ | 89.6+6.7 ▲ | 89.5+6.6 ▲ | 89.0+6.1 ▲ |
| AIME 2024 | pass@1 | 4.0 | 5.1+1.1 ≈ | 5.1+1.1 ≈ | 5.6+1.7 ≈ | 5.7+1.8 ≈ | 6.1+2.2 ≈ | 4.6+0.6 ≈ | 5.9+2.0 ≈ | 5.5+1.6 ≈ | 6.7+2.7 ≈ | 6.1+2.2 ≈ | 4.8+0.8 ≈ | 5.0+1.0 ≈ | 5.7+1.8 ≈ | 5.9+2.0 ≈ | 5.3+1.4 ≈ | 4.9+0.9 ≈ |
| AIME 2025 | pass@1 | 2.2 | 4.5+2.3 ≈ | 3.7+1.6 ≈ | 3.4+1.2 ≈ | 4.8+2.6 ≈ | 4.0+1.8 ≈ | 3.4+1.2 ≈ | 4.3+2.1 ≈ | 3.5+1.4 ≈ | 4.4+2.2 ≈ | 3.1+0.9 ≈ | 3.2+1.0 ≈ | 3.9+1.7 ≈ | 3.6+1.5 ≈ | 3.7+1.6 ≈ | 3.4+1.2 ≈ | 4.1+1.9 ≈ |
| HMMT Feb 2025 | pass@1 | 0.3 | 1.0+0.7 ≈ | 0.9+0.6 ≈ | 0.9+0.6 ≈ | 1.1+0.8 ≈ | 0.8+0.5 ≈ | 0.6+0.3 ≈ | 1.1+0.8 ≈ | 0.5+0.2 ≈ | 0.6+0.3 ≈ | 0.6+0.3 ≈ | 0.6+0.3 ≈ | 0.5+0.2 ≈ | 1.0+0.7 ≈ | 0.9+0.6 ≈ | 0.9+0.6 ≈ | 0.6+0.3 ≈ |
| 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 | 代码 |
| LiveCodeBench greedy | pass@1 | 36.1 | 39.2+3.1 ≈ | 39.2+3.1 ≈ | 39.2+3.1 ≈ | 39.7+3.6 ≈ | 40.3+4.2 ≈ | 40.1+4.0 ≈ | 40.7+4.5 ▲ | 40.1+4.0 ≈ | 40.9+4.7 ▲ | 39.3+3.2 ≈ | 39.5+3.4 ≈ | 39.4+3.3 ≈ | 39.5+3.4 ≈ | 39.6+3.5 ≈ | 39.7+3.6 ≈ | 39.4+3.3 ≈ |
| HumanEval | pass@1 | 69.5 | 77.7+8.2 ≈ | 76.9+7.4 ≈ | 77.5+8.0 ≈ | 76.6+7.1 ≈ | 77.5+8.0 ≈ | 77.0+7.6 ≈ | 76.9+7.4 ≈ | 77.3+7.8 ≈ | 76.2+6.8 ≈ | 75.6+6.1 ≈ | 77.6+8.1 ≈ | 77.2+7.8 ≈ | 76.4+7.0 ≈ | 77.4+7.9 ≈ | 77.2+7.8 ≈ | 77.1+7.6 ≈ |
| MBPP | pass@1 | 78.6 | 80.8+2.3 ≈ | 80.3+1.7 ≈ | 80.7+2.2 ≈ | 80.7+2.1 ≈ | 81.0+2.4 ≈ | 80.7+2.1 ≈ | 80.7+2.1 ≈ | 80.6+2.0 ≈ | 81.7+3.1 ≈ | 81.6+3.1 ≈ | 80.4+1.8 ≈ | 80.3+1.8 ≈ | 80.5+2.0 ≈ | 80.5+2.0 ≈ | 80.6+2.0 ≈ | 80.6+2.1 ≈ |
| LiveCodeBench 采样 | pass@1 | 35.8 | 39.7+3.9 ▲ | 39.8+3.9 ▲ | 39.9+4.1 ▲ | 39.4+3.6 ≈ | 40.2+4.4 ▲ | 40.0+4.1 ▲ | 40.0+4.2 ▲ | 39.9+4.1 ▲ | 40.7+4.9 ▲ | 39.6+3.8 ≈ | 39.8+4.0 ▲ | 39.8+4.0 ▲ | 39.6+3.7 ≈ | 39.6+3.8 ≈ | 39.9+4.1 ▲ | 39.6+3.8 ≈ |
| 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 | 世界知识问答 |
| TriviaQA | EM | 69.6 | 82.4+12.8 ▲ | 82.4+12.8 ▲ | 82.2+12.6 ▲ | 82.3+12.7 ▲ | 82.2+12.6 ▲ | 82.4+12.8 ▲ | 82.3+12.7 ▲ | 82.4+12.8 ▲ | 81.7+12.1 ▲ | 80.2+10.6 ▲ | 82.4+12.8 ▲ | 82.5+12.9 ▲ | 82.4+12.8 ▲ | 82.5+12.9 ▲ | 82.5+12.9 ▲ | 82.4+12.8 ▲ |
| Natural Questions | EM | 33.1 | 41.3+8.2 ▲ | 41.4+8.3 ▲ | 41.6+8.5 ▲ | 41.6+8.4 ▲ | 41.4+8.3 ▲ | 41.8+8.7 ▲ | 41.8+8.7 ▲ | 41.8+8.7 ▲ | 41.8+8.7 ▲ | 40.6+7.5 ▲ | 41.4+8.3 ▲ | 41.4+8.3 ▲ | 41.6+8.5 ▲ | 41.4+8.3 ▲ | 41.8+8.7 ▲ | 41.6+8.5 ▲ |
| PopQA | acc（子串，官方） | 28.7 | 42.9+14.2 ▲ | 43.0+14.4 ▲ | 43.1+14.5 ▲ | 43.4+14.7 ▲ | 43.1+14.5 ▲ | 43.3+14.7 ▲ | 43.3+14.6 ▲ | 43.2+14.5 ▲ | 43.1+14.4 ▲ | 40.9+12.3 ▲ | 42.9+14.2 ▲ | 42.9+14.3 ▲ | 43.0+14.4 ▲ | 42.9+14.3 ▲ | 42.9+14.3 ▲ | 43.0+14.3 ▲ |
| SimpleQA | F1 | 6.2 | 12.0+5.8 ▲ | 11.7+5.5 ▲ | 11.5+5.4 ▲ | 11.6+5.5 ▲ | 11.5+5.3 ▲ | 11.8+5.6 ▲ | 11.8+5.6 ▲ | 11.9+5.8 ▲ | 11.1+5.0 ▲ | 10.1+4.0 ▲ | 11.9+5.7 ▲ | 12.0+5.9 ▲ | 11.8+5.7 ▲ | 11.7+5.6 ▲ | 12.0+5.8 ▲ | 12.0+5.8 ▲ |
| SimpleQA-Verified | 裁判准确率 | 6.8 | 13.4+6.6 ▲ | 13.5+6.7 ▲ | 13.5+6.7 ▲ | 12.8+6.0 ▲ | 12.9+6.1 ▲ | 13.1+6.3 ▲ | 12.9+6.1 ▲ | 13.3+6.5 ▲ | 12.1+5.3 ▲ | 10.2+3.4 ▲ | 13.2+6.4 ▲ | 13.4+6.6 ▲ | 13.7+6.9 ▲ | 13.2+6.4 ▲ | 13.3+6.5 ▲ | 13.2+6.4 ▲ |
| FACTS-parametric | 裁判准确率 | 3.5 | 15.9+12.4 ▲ | 16.6+13.1 ▲ | 16.0+12.5 ▲ | 15.9+12.5 ▲ | 15.6+12.1 ▲ | 15.9+12.4 ▲ | 16.0+12.5 ▲ | 16.4+13.0 ▲ | 14.8+11.3 ▲ | 12.1+8.6 ▲ | 16.3+12.8 ▲ | 16.2+12.7 ▲ | 16.3+12.8 ▲ | 16.3+12.8 ▲ | 16.2+12.7 ▲ | 16.6+13.1 ▲ |
| 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 | 中文 |
| Global-MMLU-zh | acc | 77.5 | 78.5+1.0 ≈ | 78.2+0.8 ≈ | 79.0+1.5 ≈ | 78.8+1.2 ≈ | 78.5+1.0 ≈ | 78.0+0.5 ≈ | 78.2+0.8 ≈ | 78.0+0.5 ≈ | 80.5+3.0 ≈ | 79.0+1.5 ≈ | 78.5+1.0 ≈ | 77.5+0.0 ≈ | 78.2+0.8 ≈ | 77.5+0.0 ≈ | 78.0+0.5 ≈ | 78.0+0.5 ≈ |
| INCLUDE-zh | acc | 87.0 | 70.6-16.3 ▼ | 69.9-17.1 ▼ | 70.3-16.7 ▼ | 69.4-17.6 ▼ | 69.5-17.4 ▼ | 69.9-17.1 ▼ | 69.5-17.4 ▼ | 69.2-17.8 ▼ | 69.5-17.4 ▼ | 68.1-18.9 ▼ | 70.1-16.9 ▼ | 70.1-16.9 ▼ | 69.9-17.1 ▼ | 70.3-16.7 ▼ | 71.2-15.8 ▼ | 70.6-16.3 ▼ |
| MGSM-zh | EM | 82.8 | 84.0+1.2 ≈ | 82.8+0.0 ≈ | 84.8+2.0 ≈ | 84.4+1.6 ≈ | 85.2+2.4 ≈ | 84.8+2.0 ≈ | 84.0+1.2 ≈ | 83.2+0.4 ≈ | 86.8+4.0 ≈ | 87.6+4.8 ≈ | 83.6+0.8 ≈ | 84.0+1.2 ≈ | 82.8+0.0 ≈ | 84.8+2.0 ≈ | 84.4+1.6 ≈ | 85.2+2.4 ≈ |
| 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 | 常识 / 阅读 |
| HellaSwag | acc_norm | 83.1 | 86.3+3.2 ▲ | 86.3+3.2 ▲ | 86.4+3.3 ▲ | 86.2+3.1 ▲ | 86.1+3.0 ▲ | 86.4+3.3 ▲ | 86.3+3.2 ▲ | 86.3+3.2 ▲ | 86.1+3.0 ▲ | 85.8+2.7 ▲ | 86.3+3.2 ▲ | 86.3+3.2 ▲ | 86.4+3.3 ▲ | 86.3+3.2 ▲ | 86.3+3.2 ▲ | 86.4+3.3 ▲ |
| WinoGrande | acc | 78.5 | 83.6+5.1 ▲ | 83.6+5.1 ▲ | 84.1+5.5 ▲ | 83.3+4.7 ▲ | 83.7+5.1 ▲ | 84.1+5.5 ▲ | 83.7+5.2 ▲ | 84.1+5.5 ▲ | 83.7+5.2 ▲ | 83.6+5.1 ▲ | 83.4+4.9 ▲ | 83.9+5.4 ▲ | 83.4+4.9 ▲ | 83.7+5.1 ▲ | 83.7+5.1 ▲ | 83.7+5.1 ▲ |
| ARC-Challenge | acc_norm | 94.1 | 95.2+1.1 ≈ | 95.0+0.9 ≈ | 95.3+1.2 ≈ | 95.4+1.3 ≈ | 95.2+1.1 ≈ | 95.1+0.9 ≈ | 95.2+1.1 ≈ | 95.1+1.0 ≈ | 95.1+1.0 ≈ | 95.1+1.0 ≈ | 95.2+1.1 ≈ | 95.1+1.0 ≈ | 95.1+0.9 ≈ | 95.0+0.9 ≈ | 95.2+1.1 ≈ | 95.1+0.9 ≈ |
| CommonsenseQA | acc | 87.0 | 84.8-2.1 ≈ | 84.8-2.2 ≈ | 84.2-2.8 ≈ | 84.4-2.6 ≈ | 83.9-3.0 ▼ | 84.4-2.5 ≈ | 84.7-2.3 ≈ | 84.4-2.5 ≈ | 84.4-2.5 ≈ | 83.9-3.0 ▼ | 84.8-2.1 ≈ | 84.8-2.2 ≈ | 84.4-2.6 ≈ | 84.8-2.1 ≈ | 84.6-2.4 ≈ | 84.6-2.4 ≈ |
| PIQA | acc_norm | 81.1 | 85.0+3.9 ▲ | 84.9+3.8 ▲ | 84.9+3.8 ▲ | 85.0+3.9 ▲ | 84.8+3.6 ▲ | 84.8+3.7 ▲ | 84.8+3.7 ▲ | 85.0+3.9 ▲ | 85.0+3.9 ▲ | 85.5+4.4 ▲ | 84.9+3.8 ▲ | 85.1+4.0 ▲ | 84.9+3.8 ▲ | 85.0+3.9 ▲ | 85.1+4.0 ▲ | 84.9+3.8 ▲ |
| RACE-high | acc | 89.3 | 88.7-0.6 ≈ | 88.6-0.7 ≈ | 88.2-1.1 ≈ | 88.5-0.8 ≈ | 88.6-0.7 ≈ | 88.3-1.0 ≈ | 88.4-0.9 ≈ | 88.5-0.9 ≈ | 88.9-0.4 ≈ | 88.9-0.5 ≈ | 88.5-0.8 ≈ | 88.6-0.7 ≈ | 88.6-0.7 ≈ | 88.6-0.7 ≈ | 88.4-0.9 ≈ | 88.6-0.7 ≈ |
| OpenBookQA | acc_norm | 44.8 | 47.8+3.0 ≈ | 47.6+2.8 ≈ | 48.8+4.0 ≈ | 48.4+3.6 ≈ | 48.0+3.2 ≈ | 48.8+4.0 ≈ | 48.6+3.8 ≈ | 48.8+4.0 ≈ | 48.0+3.2 ≈ | 48.2+3.4 ≈ | 48.4+3.6 ≈ | 48.4+3.6 ≈ | 48.2+3.4 ≈ | 48.6+3.8 ≈ | 48.2+3.4 ≈ | 48.4+3.6 ≈ |
| Social IQa | acc | 52.5 | 50.6-1.9 ≈ | 50.9-1.6 ≈ | 51.1-1.4 ≈ | 50.9-1.6 ≈ | 50.8-1.7 ≈ | 50.8-1.7 ≈ | 51.0-1.5 ≈ | 50.8-1.7 ≈ | 51.4-1.1 ≈ | 52.8+0.3 ≈ | 50.7-1.8 ≈ | 50.8-1.7 ≈ | 50.7-1.8 ≈ | 50.7-1.8 ≈ | 50.3-2.2 ≈ | 50.7-1.8 ≈ |
| TruthfulQA | acc | 45.8 | 56.7+10.9 ▲ | 56.8+11.0 ▲ | 56.8+11.0 ▲ | 57.2+11.4 ▲ | 57.0+11.2 ▲ | 57.1+11.3 ▲ | 56.8+11.0 ▲ | 56.7+10.9 ▲ | 56.8+11.0 ▲ | 57.6+11.8 ▲ | 56.4+10.6 ▲ | 57.0+11.2 ▲ | 56.4+10.6 ▲ | 56.7+10.9 ▲ | 56.5+10.7 ▲ | 56.4+10.6 ▲ |

### 59B checkpoint 平均 vs Qwen3-30B-A3B-Base · val loss

只测了 8K 窗口的 val_v2 / v3small（val_loss）。Δ 负数 = 更低、更好。

| 模型 | 平均方式 | val_v2 | Δ vs 未平均 | Δ vs Base | v3small | Δ vs 未平均 | Δ vs Base |
|---|---|---|---|---|---|---|---|
| M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 | M97：最新 checkpoint 第 97,330 步 |
| 第 97,330 步（未平均） | 这一组最新的 checkpoint 本身，作对照 | 1.0308 |   | -0.0114 | 2.0223 |   | -0.0997 |
| M97_DU3 | 密集点（每 250 步）：最近 3 个等权 | 1.0308 | -0.0000 | -0.0115 | 2.0222 | -0.0001 | -0.0998 |
| M97_DLIN5 | 密集点：最近 5 个，5:4:3:2:1 | 1.0308 | -0.0000 | -0.0115 | 2.0221 | -0.0001 | -0.0999 |
| M97_DEXPT500 | 密集点：exp(−距离 / 500 步) | 1.0308 | -0.0000 | -0.0115 | 2.0221 | -0.0002 | -0.0999 |
| M97_DEXPT1000 | 密集点：exp(−距离 / 1,000 步) | 1.0309 | +0.0001 | -0.0114 | 2.0221 | -0.0002 | -0.0999 |
| M97_DU5 | 密集点：最近 5 个等权 | 1.0309 | +0.0001 | -0.0114 | 2.0222 | -0.0001 | -0.0998 |
| M97_EXPr05 | 最近 4 个，0.5 指数衰减 | 1.0310 | +0.0002 | -0.0113 | 2.0222 | -0.0001 | -0.0999 |
| M97_U2 | 最近 2 个等权 | 1.0312 | +0.0004 | -0.0111 | 2.0225 | +0.0002 | -0.0995 |
| M97_DU10 | 密集点：最近 10 个等权（约 2,080 步） | 1.0312 | +0.0004 | -0.0111 | 2.0224 | +0.0001 | -0.0996 |
| M97_EXP6 | 最近 6 个，0.67 指数衰减 | 1.0313 | +0.0005 | -0.0109 | 2.0225 | +0.0002 | -0.0995 |
| M97_LIN5 | 最近 5 个，5:4:3:2:1 | 1.0315 | +0.0007 | -0.0107 | 2.0226 | +0.0003 | -0.0994 |
| M97_U3 | 最近 3 个等权 | 1.0317 | +0.0009 | -0.0105 | 2.0229 | +0.0006 | -0.0991 |
| M97_U5 | 最近 5 个等权 | 1.0328 | +0.0019 | -0.0095 | 2.0240 | +0.0018 | -0.0980 |
| M97_U8 | 最近 8 个等权 | 1.0353 | +0.0045 | -0.0069 | 2.0275 | +0.0052 | -0.0945 |
| M97_POLYH | Polyak，退火后半段等权 | 1.0401 | +0.0092 | -0.0022 | 2.0343 | +0.0120 | -0.0877 |
| M97_POLY | Polyak，phase 2 全部等权 | 1.0647 | +0.0339 | +0.0225 | 2.0726 | +0.0503 | -0.0494 |
| M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 | M94：最新 checkpoint 第 94,000 步 |
| 第 94,000 步（未平均） | 这一组最新的 checkpoint 本身，作对照 | 1.0370 |   | -0.0053 | 2.0289 |   | -0.0931 |
| M94_EXPr05 | 最近 4 个，0.5 指数衰减 | 1.0349 | -0.0021 | -0.0074 | 2.0263 | -0.0027 | -0.0958 |
| M94_EXP6 | 最近 6 个，0.67 指数衰减 | 1.0350 | -0.0019 | -0.0072 | 2.0265 | -0.0024 | -0.0955 |
| M94_LIN5 | 最近 5 个，5:4:3:2:1 | 1.0353 | -0.0017 | -0.0070 | 2.0268 | -0.0022 | -0.0953 |
| M94_U2 | 最近 2 个等权 | 1.0360 | -0.0010 | -0.0063 | 2.0277 | -0.0013 | -0.0944 |
| M94_U3 | 最近 3 个等权 | 1.0360 | -0.0010 | -0.0063 | 2.0276 | -0.0013 | -0.0944 |
| M94_U5 | 最近 5 个等权 | 1.0371 | +0.0001 | -0.0052 | 2.0291 | +0.0002 | -0.0929 |
| M94_U8 | 最近 8 个等权 | 1.0408 | +0.0038 | -0.0015 | 2.0344 | +0.0055 | -0.0876 |
| M94_POLYH | Polyak，退火后半段等权 | 1.0445 | +0.0075 | +0.0022 | 2.0402 | +0.0113 | -0.0818 |
| M94_POLY | Polyak，phase 2 全部等权 | 1.0668 | +0.0299 | +0.0246 | 2.0751 | +0.0461 | -0.0470 |

## 页签：LC Preliminary

### LC Preliminary：59B 长上下文续训（32K → 256K → 1M）

Boxiang 在 59B 生产 run 第 97,330 步（训练长度 32K）之上做的长上下文续训：先在 256K 长度训练 2,000 步（67.1B token），再在 1M 长度训练 1,000 步（33.6B token），共 100.7B token。只用交叉熵（不用 KD），常数 LR 7.9e-5，每步 2^25 token，数据一半是 phase-2 数据、一半是 Nemotron 长上下文数据。A 组做文档间屏蔽（Boxiang 发布的版本），B 组不屏蔽（对照）。这是初步结果：iso-doc 是我们的评测，RULER 和下游取自 Boxiang 11-18 的报告，没有在我们的流程里复测。

### 结论

- 长上下文：1M final（A）的 RULER NIAH 在 512K 是 96.3，1M 是 90.4，4K–32K 和起点持平；256K final 超过自己的训练长度就掉下来（A：512K 71.7，1M 24.2）。起点 97,330 在 128K 只剩 15.3。
- 短文本 loss：第二轮 4 个 final 的 iso-doc overall_tsqw 比起点高 +0.0045 到 +0.0096，8K 和 32K 的变化几乎一样；1M final 比 256K final 再高一点。
- 下游：22 项平均从 70.8 升到 73.3（256K A）和 72.6（1M A），升得最多的是数学，其次是综合知识和代码；1M 阶段 MATH-500 从 73.8 降到 66.7（Boxiang：长篇分步解答变少了）。训练数据一半是 phase-2 数据，提升的来源没有拆开。
- 文档间屏蔽：不屏蔽（B）在 iso-doc 上 40 / 40 个集合 × 窗口都比 A 差（8K overall_tsqw 256K 差 +0.0015，1M 差 +0.0031）；下游 22 项平均比 A 低 1.7（256K）和 1.1（1M），LiveCodeBench 低 18.6 和 15.8；256K 的 B 超过 256K 基本失效（512K 16.4，1M 0.0）。B 只在 1M final 的 1M 长度上略高（93.0 对 90.4）。Boxiang 发布的是 A。

### RULER NIAH 随上下文长度（Boxiang 的评测）

纵轴 = 8 个 needle 任务的平均分，横轴按长度的对数等距。蓝 = 256K 阶段结束，橙 = 1M 阶段结束，灰 = 起点；实线 = A（文档间屏蔽），虚线 = B（不屏蔽）。起点在 512K 和 1M 没测。鼠标移到某个长度上看各条线的数值。

| 横轴 | 起点 97,330 | A · 256K final | B · 256K final | A · 1M final | B · 1M final |
|---|---|---|---|---|---|
| 上下文 4K | 99.6 | 99.9 | 99.6 | 99.9 | 99.8 |
| 上下文 8K | 99.6 | 99.3 | 99.1 | 99.1 | 99.0 |
| 上下文 16K | 99.1 | 99.6 | 99.5 | 99.1 | 99.2 |
| 上下文 32K | 98.9 | 99.2 | 99.6 | 98.9 | 99.0 |
| 上下文 64K | 78.7 | 99.2 | 99.5 | 99.2 | 99.2 |
| 上下文 128K | 15.3 | 98.8 | 98.9 | 98.7 | 99.6 |
| 上下文 256K | 12.2 | 95.2 | 96.5 | 98.5 | 98.2 |
| 上下文 512K | 未测 | 71.7 | 16.4 | 96.3 | 96.4 |
| 上下文 1M | 未测 | 24.2 | 0.0 | 90.4 | 93.0 |

| 检查点 | 4K | 8K | 16K | 32K | 64K | 128K | 256K | 512K | 1M |
|---|---|---|---|---|---|---|---|---|---|
| 起点 97,330 | 99.6 | 99.6 | 99.1 | 98.9 | 78.7 | 15.3 | 12.2 | - | - |
| A · 256K final | 99.9 | 99.3 | 99.6 | 99.2 | 99.2 | 98.8 | 95.2 | 71.7 | 24.2 |
| B · 256K final | 99.6 | 99.1 | 99.5 | 99.6 | 99.5 | 98.9 | 96.5 | 16.4 | 0.0 |
| A · 1M final | 99.9 | 99.1 | 99.1 | 98.9 | 99.2 | 98.7 | 98.5 | 96.3 | 90.4 |
| B · 1M final | 99.8 | 99.0 | 99.2 | 99.0 | 99.2 | 99.6 | 98.2 | 96.4 | 93.0 |

### iso-doc val loss（我们的评测）

每篇验证文档单独打分，和 59B val loss 页同一套代码、同一批文档；8K / 32K 是评测窗口，不是训练长度。只看文档内部的 loss，测不到长上下文能力。Δ = 减去起点 97,330，正数 = 比起点差。

| 检查点 | 文档间屏蔽 | LC 训练 | LC token | 8K overall_tsqw | Δ | 32K overall_tsqw | Δ |
|---|---|---|---|---|---|---|---|
| 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 |
| 59B · 第 97,330 步 |   |   |   | 1.2467 |   | 1.2225 |   |
| 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） |
| A · 256K · 第 2,000 步 | 有 | 256K × 2,000 步 | 67.1B | 1.2513 | +0.0046 | 1.2265 | +0.0041 |
| B · 256K · 第 2,000 步 | 无 | 256K × 2,000 步 | 67.1B | 1.2531 | +0.0064 | 1.2284 | +0.0059 |
| B + EOD 标签 · 第 500 步 | 无 | 256K × 2,000 步 + 500 步（EOD 标签） | 83.9B | 1.2534 | +0.0066 | 1.2286 | +0.0062 |
| 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） |
| A · 256K final | 有 | 256K × 2,000 步 | 67.1B | 1.2517 | +0.0050 | 1.2269 | +0.0045 |
| B · 256K final | 无 | 256K × 2,000 步 | 67.1B | 1.2532 | +0.0065 | 1.2285 | +0.0060 |
| A · 1M final | 有 | 256K × 2,000 步 + 1M × 1,000 步 | 100.7B | 1.2532 | +0.0065 | 1.2286 | +0.0061 |
| B · 1M final | 无 | 256K × 2,000 步 + 1M × 1,000 步 | 100.7B | 1.2563 | +0.0096 | 1.2317 | +0.0092 |

### 各集合明细，8K 窗口（val loss，小字 = 减去起点）

| 检查点 | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|
| 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 |
| 59B · 第 97,330 步 | 1.2467 | 1.2181 | 1.3285 | 1.0308 | 1.1885 | 0.7156 | 2.0223 | 1.5534 | 1.4606 | 1.4506 |
| 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） |
| A · 256K · 第 2,000 步 | 1.2513+0.0046 | 1.2235+0.0054 | 1.3328+0.0043 | 1.0330+0.0021 | 1.1957+0.0072 | 0.7193+0.0038 | 2.0284+0.0061 | 1.5556+0.0022 | 1.4647+0.0041 | 1.4527+0.0022 |
| B · 256K · 第 2,000 步 | 1.2531+0.0064 | 1.2253+0.0072 | 1.3344+0.0059 | 1.0350+0.0041 | 1.1969+0.0084 | 0.7214+0.0059 | 2.0291+0.0068 | 1.5567+0.0034 | 1.4674+0.0069 | 1.4547+0.0041 |
| B + EOD 标签 · 第 500 步 | 1.2534+0.0066 | 1.2254+0.0073 | 1.3349+0.0064 | 1.0351+0.0042 | 1.1965+0.0080 | 0.7216+0.0060 | 2.0308+0.0085 | 1.5574+0.0041 | 1.4683+0.0077 | 1.4548+0.0043 |
| 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） |
| A · 256K final | 1.2517+0.0050 | 1.2239+0.0058 | 1.3332+0.0047 | 1.0333+0.0024 | 1.1960+0.0075 | 0.7198+0.0042 | 2.0289+0.0067 | 1.5559+0.0026 | 1.4654+0.0048 | 1.4531+0.0025 |
| B · 256K final | 1.2532+0.0065 | 1.2254+0.0073 | 1.3346+0.0061 | 1.0352+0.0044 | 1.1968+0.0084 | 0.7215+0.0059 | 2.0294+0.0071 | 1.5569+0.0035 | 1.4678+0.0072 | 1.4548+0.0042 |
| A · 1M final | 1.2532+0.0065 | 1.2251+0.0071 | 1.3350+0.0065 | 1.0346+0.0038 | 1.1966+0.0081 | 0.7204+0.0048 | 2.0324+0.0101 | 1.5585+0.0052 | 1.4677+0.0071 | 1.4555+0.0050 |
| B · 1M final | 1.2563+0.0096 | 1.2284+0.0103 | 1.3380+0.0095 | 1.0376+0.0068 | 1.1998+0.0113 | 0.7236+0.0081 | 2.0347+0.0124 | 1.5610+0.0077 | 1.4712+0.0106 | 1.4579+0.0074 |

### 各集合明细，32K 窗口（val loss，小字 = 减去起点）

| 检查点 | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|
| 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 | 起点 |
| 59B · 第 97,330 步 | 1.2225 | 1.1946 | 1.3115 | 0.9895 | 1.1664 | 0.7156 | 2.0126 | 1.5518 | 1.4331 | 1.3966 |
| 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） | 第一轮（checkpoint 已被删除） |
| A · 256K · 第 2,000 步 | 1.2265+0.0041 | 1.1995+0.0049 | 1.3154+0.0039 | 0.9908+0.0013 | 1.1729+0.0065 | 0.7193+0.0038 | 2.0186+0.0061 | 1.5540+0.0022 | 1.4370+0.0038 | 1.3974+0.0008 |
| B · 256K · 第 2,000 步 | 1.2284+0.0059 | 1.2013+0.0067 | 1.3171+0.0056 | 0.9928+0.0033 | 1.1742+0.0078 | 0.7214+0.0059 | 2.0196+0.0070 | 1.5552+0.0034 | 1.4397+0.0066 | 1.3994+0.0027 |
| B + EOD 标签 · 第 500 步 | 1.2286+0.0062 | 1.2014+0.0068 | 1.3177+0.0062 | 0.9929+0.0034 | 1.1739+0.0075 | 0.7216+0.0060 | 2.0212+0.0086 | 1.5559+0.0041 | 1.4405+0.0074 | 1.3995+0.0029 |
| 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） | 第二轮（Boxiang 发布的一轮：从头训练 EOD 标签） |
| A · 256K final | 1.2269+0.0045 | 1.1999+0.0053 | 1.3159+0.0044 | 0.9912+0.0016 | 1.1731+0.0067 | 0.7198+0.0042 | 2.0192+0.0067 | 1.5543+0.0026 | 1.4376+0.0045 | 1.3977+0.0011 |
| B · 256K final | 1.2285+0.0060 | 1.2014+0.0068 | 1.3173+0.0058 | 0.9930+0.0035 | 1.1741+0.0078 | 0.7215+0.0059 | 2.0197+0.0071 | 1.5553+0.0035 | 1.4401+0.0069 | 1.3995+0.0028 |
| A · 1M final | 1.2286+0.0061 | 1.2013+0.0067 | 1.3178+0.0063 | 0.9928+0.0032 | 1.1741+0.0077 | 0.7204+0.0048 | 2.0227+0.0101 | 1.5570+0.0052 | 1.4399+0.0068 | 1.4004+0.0038 |
| B · 1M final | 1.2317+0.0092 | 1.2045+0.0099 | 1.3207+0.0092 | 0.9956+0.0061 | 1.1772+0.0108 | 0.7236+0.0081 | 2.0251+0.0125 | 1.5595+0.0077 | 1.4434+0.0103 | 1.4028+0.0062 |

### 下游 22 项关键指标（Boxiang 的评测）

Boxiang 的下游评测（和他 32K 报告同一套 harness），他选的 22 个关键指标，和 59B downstream 页的指标集不同。LC 列下面的小字 = 减去起点；分类行 = 该类各指标差值的平均。

| 指标 | 起点 97,330 | A · 256K final | B · 256K final | A · 1M final | B · 1M final |
|---|---|---|---|---|---|
| 22 项平均 | 70.8 | 73.3+2.46 | 71.6+0.80 | 72.6+1.79 | 71.5+0.70 |
| 综合知识 · 5 |   | +3.17 | +3.01 | +2.46 | +2.58 |
| MMLU | 84.7 | 84.0-0.6 | 84.2-0.5 | 84.1-0.6 | 84.1-0.6 |
| MMLU-Pro | 67.8 | 72.9+5.1 | 72.6+4.8 | 72.9+5.1 | 72.5+4.7 |
| SuperGPQA | 38.9 | 43.4+4.6 | 42.9+4.0 | 42.6+3.7 | 42.2+3.3 |
| AGIEval（英文） | 68.1 | 71.1+3.0 | 71.1+3.0 | 69.7+1.6 | 69.0+0.9 |
| GPQA Diamond（采样） | 43.8 | 47.6+3.9 | 47.4+3.6 | 46.2+2.4 | 48.2+4.4 |
| 数学 · 3 |   | +8.54 | +2.28 | +4.49 | +2.58 |
| GSM8K | 89.2 | 92.3+3.1 | 90.9+1.7 | 92.5+3.3 | 91.1+1.9 |
| MATH-500 | 61.0 | 73.8+12.8 | 64.9+4.0 | 66.7+5.8 | 65.6+4.6 |
| MATH 全集（Minerva） | 68.3 | 78.0+9.7 | 69.5+1.1 | 72.7+4.4 | 69.5+1.2 |
| 代码 · 3 |   | +3.17 | -3.33 | +3.11 | -1.94 |
| HumanEval | 77.7 | 80.1+2.5 | 79.3+1.7 | 79.0+1.4 | 80.0+2.3 |
| MBPP | 80.8 | 84.7+3.8 | 84.5+3.7 | 84.9+4.1 | 84.6+3.8 |
| LiveCodeBench | 39.2 | 42.5+3.2 | 23.9-15.4 | 43.1+3.9 | 27.3-11.9 |
| 知识问答 · 3 |   | +0.13 | +0.08 | -0.15 | -0.34 |
| TriviaQA | 82.4 | 82.7+0.2 | 82.3-0.2 | 82.5+0.1 | 81.7-0.8 |
| Natural Questions | 41.3 | 41.4+0.2 | 41.9+0.7 | 40.8-0.5 | 41.4+0.2 |
| PopQA | 42.9 | 42.9+0.0 | 42.7-0.3 | 42.8-0.1 | 42.5-0.4 |
| 中文 · 3 |   | +1.31 | +1.64 | +1.63 | +0.87 |
| Global-MMLU（中文） | 78.5 | 78.5+0.0 | 79.8+1.2 | 78.2-0.2 | 79.0+0.5 |
| MGSM（中文） | 84.0 | 87.2+3.2 | 88.4+4.4 | 88.4+4.4 | 87.2+3.2 |
| INCLUDE（中文） | 70.6 | 71.4+0.7 | 69.9-0.7 | 71.4+0.7 | 69.5-1.1 |
| 常识与阅读 · 5 |   | -0.24 | +0.12 | -0.01 | -0.20 |
| ARC-Challenge | 95.2 | 95.3+0.1 | 95.2+0.0 | 95.5+0.3 | 95.4+0.2 |
| HellaSwag | 86.3 | 86.6+0.2 | 86.6+0.2 | 86.5+0.1 | 86.3-0.0 |
| CommonsenseQA | 84.8 | 83.5-1.3 | 84.3-0.6 | 83.3-1.6 | 84.3-0.6 |
| WinoGrande | 83.6 | 82.6-0.9 | 83.3-0.2 | 83.0-0.6 | 82.1-1.5 |
| RACE-High | 88.7 | 89.5+0.8 | 89.9+1.2 | 90.4+1.7 | 89.7+1.0 |

说明

- 运行目录（Boxiang）：第二轮 ultra59b_muonh_kd_qbk3_lc_r2（A，256K）、..._lc_nomask_r2（B，256K）、..._lc1m_mask_r2（A，1M）、..._lc1m_r2（B，1M）；1M 阶段接着同一组的 256K final 训练。A 组每个样本最多屏蔽 768 段文档。
- 第一轮（..._lc、..._lc_nomask，以及 B 组加 EOD 标签再训 500 步的 ..._lc_nomask_eod）的 checkpoint 已被 Boxiang 删除；A 组加 EOD 标签那一点的测试作业遇到节点 Lustre 故障失败，checkpoint 已删，没法补测。第二轮从一开始就训练 EOD 标签，是发布的那一轮。
- 和 Boxiang 自己的 loss 评测对照（8K，减去起点；括号里是他的数）：A · 256K final v3small +0.0067（+0.0067）、val_v2 +0.0024（+0.0025）；B · 256K final v3small +0.0071（+0.0071）、val_v2 +0.0044（+0.0043）；A · 1M final v3small +0.0101（+0.0101）、val_v2 +0.0038（+0.0038）；B · 1M final v3small +0.0124（+0.0125）、val_v2 +0.0068（+0.0068）。
- Boxiang 提醒：LC 之后模型结束一篇完整文档的倾向变弱（24 篇测试文档里 8 篇会结束，起点是 15 篇），生成时要显式设置停止条件。
- RULER 和下游的数据：Boxiang 的 runs/report_lc/lc_data.json（11-18 生成）；页面读他的文件，读不到时用 results_xx/lc 里的副本。

## 页签：59B v2 val loss

### 59B v2 val loss：按 461B schedule 训练的 59B

59B v2（ultra59b_muonh_kd_qbk3_v2）= 结构和 59B v1 相同的 59B（48 层，hidden 2048，512 个 expert 选 16），按 461B 的 schedule 训练：全程 745,058 步（25T token），LR 从 3.93e-3 线性降到 3.93e-5，KD α 0.8。用来和 461B（94 层，hidden 4096，同一 schedule，LR 2.8e-3）在同样的训练步数下对比。三个 run 每步都是 2^25 token，所以同步数 = 同 token 数。59B v1 是主页面的生产 run（全程 97,330 步，LR 7.9e-3，KD α 0.75）。59B v2 每 5,000 步自动测一次 iso-doc，测完本页自动更新。

**〔窗口：8K〕**

**〔视图：val_loss〕**

59B v2 最新测点 · overall_tsqw · 8K · val_loss

1.3777

第 25,000 步 · 839B token

同步数下 59B v2 − 461B

+0.1103

461B 第 25,000 步（相邻测点线性插值）：≈1.2674

相当于 59B v1 的步数

≈ 第 41,200 步

59B v2 用 25,000 步达到 59B v1 约第 41,200 步的数值（步数的 1.6 倍）

**〔视图：bpb〕**

59B v2 最新测点 · overall_tsqw · 8K · bpb

0.5364

第 25,000 步 · 839B token

同步数下 59B v2 − 461B

+0.0430

461B 第 25,000 步（相邻测点线性插值）：≈0.4934

相当于 59B v1 的步数

≈ 第 41,200 步

59B v2 用 25,000 步达到 59B v1 约第 41,200 步的数值（步数的 1.6 倍）

**〔窗口：32K〕**

**〔视图：val_loss〕**

59B v2 最新测点 · overall_tsqw · 32K · val_loss

1.3511

第 25,000 步 · 839B token

同步数下 59B v2 − 461B

+0.1090

461B 第 25,000 步（相邻测点线性插值）：≈1.2421

相当于 59B v1 的步数

≈ 第 41,100 步

59B v2 用 25,000 步达到 59B v1 约第 41,100 步的数值（步数的 1.6 倍）

**〔视图：bpb〕**

59B v2 最新测点 · overall_tsqw · 32K · bpb

0.5259

第 25,000 步 · 839B token

同步数下 59B v2 − 461B

+0.0425

461B 第 25,000 步（相邻测点线性插值）：≈0.4834

相当于 59B v1 的步数

≈ 第 41,200 步

59B v2 用 25,000 步达到 59B v1 约第 41,200 步的数值（步数的 1.6 倍）

### val loss / bpb 随训练步数的变化

上面的按钮切换窗口（8K / 32K）和 val_loss / bpb，整页一起切换；下面一排按钮换指标。横轴是训练步数（每步 2^25 token）。灰色虚线是 59B v1，只画到图的右边界。鼠标移到点上看数值。

**〔窗口：8K〕**

**〔视图：val_loss〕**

**〔指标：overall_tsqw〕**

| 横轴 | overall_tsqw · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.4847 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.4450 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.4276 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.4086 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.3808 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.3548 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.4898 | 168B token |
| 59B v2 · 第 8,000 步 | 1.4444 | 268B token |
| 59B v2 · 第 10,000 步 | 1.4298 | 336B token |
| 59B v2 · 第 14,000 步 | 1.4092 | 470B token |
| 59B v2 · 第 15,000 步 | 1.4036 | 503B token |
| 59B v2 · 第 20,000 步 | 1.3885 | 671B token |
| 59B v2 · 第 25,000 步 | 1.3777 | 839B token |
| 461B · 第 8,000 步 | 1.3360 | 268B token |
| 461B · 第 14,000 步 | 1.2951 | 470B token |
| 461B · 第 16,000 步 | 1.2869 | 537B token |
| 461B · 第 18,000 步 | 1.2814 | 604B token |
| 461B · 第 20,000 步 | 1.2764 | 671B token |
| 461B · 第 22,000 步 | 1.2717 | 738B token |
| 461B · 第 24,000 步 | 1.2682 | 805B token |
| 461B · 第 26,000 步 | 1.2666 | 872B token |
| 461B · 第 28,000 步 | 1.2619 | 940B token |
| 461B · 第 30,000 步 | 1.2593 | 1.01T token |
| 461B · 第 32,000 步 | 1.2587 | 1.07T token |
| 461B · 第 34,000 步 | 1.2556 | 1.14T token |
| 461B · 第 36,000 步 | 1.2544 | 1.21T token |
| 461B · 第 38,000 步 | 1.2508 | 1.28T token |
| 461B · 第 40,000 步 | 1.2497 | 1.34T token |
| 461B · 第 42,000 步 | 1.2479 | 1.41T token |
| 461B · 第 44,000 步 | 1.2463 | 1.48T token |
| 461B · 第 46,000 步 | 1.2450 | 1.54T token |

**〔指标：overall_tw〕**

| 横轴 | overall_tw · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.4602 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.4197 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.4021 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.3823 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.3545 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.3275 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.4676 | 168B token |
| 59B v2 · 第 8,000 步 | 1.4202 | 268B token |
| 59B v2 · 第 10,000 步 | 1.4054 | 336B token |
| 59B v2 · 第 14,000 步 | 1.3839 | 470B token |
| 59B v2 · 第 15,000 步 | 1.3789 | 503B token |
| 59B v2 · 第 20,000 步 | 1.3634 | 671B token |
| 59B v2 · 第 25,000 步 | 1.3522 | 839B token |
| 461B · 第 8,000 步 | 1.3106 | 268B token |
| 461B · 第 14,000 步 | 1.2689 | 470B token |
| 461B · 第 16,000 步 | 1.2608 | 537B token |
| 461B · 第 18,000 步 | 1.2552 | 604B token |
| 461B · 第 20,000 步 | 1.2496 | 671B token |
| 461B · 第 22,000 步 | 1.2451 | 738B token |
| 461B · 第 24,000 步 | 1.2417 | 805B token |
| 461B · 第 26,000 步 | 1.2403 | 872B token |
| 461B · 第 28,000 步 | 1.2353 | 940B token |
| 461B · 第 30,000 步 | 1.2328 | 1.01T token |
| 461B · 第 32,000 步 | 1.2318 | 1.07T token |
| 461B · 第 34,000 步 | 1.2291 | 1.14T token |
| 461B · 第 36,000 步 | 1.2278 | 1.21T token |
| 461B · 第 38,000 步 | 1.2243 | 1.28T token |
| 461B · 第 40,000 步 | 1.2230 | 1.34T token |
| 461B · 第 42,000 步 | 1.2213 | 1.41T token |
| 461B · 第 44,000 步 | 1.2197 | 1.48T token |
| 461B · 第 46,000 步 | 1.2181 | 1.54T token |

**〔指标：overall_macro〕**

| 横轴 | overall_macro · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.5584 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.5210 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.5034 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.4850 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.4577 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.4332 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.5634 | 168B token |
| 59B v2 · 第 8,000 步 | 1.5197 | 268B token |
| 59B v2 · 第 10,000 步 | 1.5061 | 336B token |
| 59B v2 · 第 14,000 步 | 1.4876 | 470B token |
| 59B v2 · 第 15,000 步 | 1.4800 | 503B token |
| 59B v2 · 第 20,000 步 | 1.4654 | 671B token |
| 59B v2 · 第 25,000 步 | 1.4550 | 839B token |
| 461B · 第 8,000 步 | 1.4146 | 268B token |
| 461B · 第 14,000 步 | 1.3752 | 470B token |
| 461B · 第 16,000 步 | 1.3665 | 537B token |
| 461B · 第 18,000 步 | 1.3612 | 604B token |
| 461B · 第 20,000 步 | 1.3577 | 671B token |
| 461B · 第 22,000 步 | 1.3529 | 738B token |
| 461B · 第 24,000 步 | 1.3488 | 805B token |
| 461B · 第 26,000 步 | 1.3470 | 872B token |
| 461B · 第 28,000 步 | 1.3428 | 940B token |
| 461B · 第 30,000 步 | 1.3405 | 1.01T token |
| 461B · 第 32,000 步 | 1.3407 | 1.07T token |
| 461B · 第 34,000 步 | 1.3369 | 1.14T token |
| 461B · 第 36,000 步 | 1.3357 | 1.21T token |
| 461B · 第 38,000 步 | 1.3317 | 1.28T token |
| 461B · 第 40,000 步 | 1.3308 | 1.34T token |
| 461B · 第 42,000 步 | 1.3293 | 1.41T token |
| 461B · 第 44,000 步 | 1.3274 | 1.48T token |
| 461B · 第 46,000 步 | 1.3268 | 1.54T token |

**〔指标：val_v2〕**

| 横轴 | val_v2 · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.2199 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.1880 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.1759 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.1611 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.1377 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.1166 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.2159 | 168B token |
| 59B v2 · 第 8,000 步 | 1.1837 | 268B token |
| 59B v2 · 第 10,000 步 | 1.1717 | 336B token |
| 59B v2 · 第 14,000 步 | 1.1550 | 470B token |
| 59B v2 · 第 15,000 步 | 1.1516 | 503B token |
| 59B v2 · 第 20,000 步 | 1.1387 | 671B token |
| 59B v2 · 第 25,000 步 | 1.1313 | 839B token |
| 461B · 第 8,000 步 | 1.0916 | 268B token |
| 461B · 第 14,000 步 | 1.0607 | 470B token |
| 461B · 第 16,000 步 | 1.0531 | 537B token |
| 461B · 第 18,000 步 | 1.0495 | 604B token |
| 461B · 第 20,000 步 | 1.0443 | 671B token |
| 461B · 第 22,000 步 | 1.0414 | 738B token |
| 461B · 第 24,000 步 | 1.0387 | 805B token |
| 461B · 第 26,000 步 | 1.0360 | 872B token |
| 461B · 第 28,000 步 | 1.0324 | 940B token |
| 461B · 第 30,000 步 | 1.0311 | 1.01T token |
| 461B · 第 32,000 步 | 1.0292 | 1.07T token |
| 461B · 第 34,000 步 | 1.0266 | 1.14T token |
| 461B · 第 36,000 步 | 1.0269 | 1.21T token |
| 461B · 第 38,000 步 | 1.0238 | 1.28T token |
| 461B · 第 40,000 步 | 1.0224 | 1.34T token |
| 461B · 第 42,000 步 | 1.0215 | 1.41T token |
| 461B · 第 44,000 步 | 1.0204 | 1.48T token |
| 461B · 第 46,000 步 | 1.0195 | 1.54T token |

**〔指标：uncheatable〕**

| 横轴 | uncheatable · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.4329 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.3920 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.3724 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.3516 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.3244 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.2960 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.4508 | 168B token |
| 59B v2 · 第 8,000 步 | 1.3975 | 268B token |
| 59B v2 · 第 10,000 步 | 1.3827 | 336B token |
| 59B v2 · 第 14,000 步 | 1.3602 | 470B token |
| 59B v2 · 第 15,000 步 | 1.3559 | 503B token |
| 59B v2 · 第 20,000 步 | 1.3390 | 671B token |
| 59B v2 · 第 25,000 步 | 1.3266 | 839B token |
| 461B · 第 8,000 步 | 1.2852 | 268B token |
| 461B · 第 14,000 步 | 1.2423 | 470B token |
| 461B · 第 16,000 步 | 1.2347 | 537B token |
| 461B · 第 18,000 步 | 1.2285 | 604B token |
| 461B · 第 20,000 步 | 1.2226 | 671B token |
| 461B · 第 22,000 步 | 1.2175 | 738B token |
| 461B · 第 24,000 步 | 1.2151 | 805B token |
| 461B · 第 26,000 步 | 1.2130 | 872B token |
| 461B · 第 28,000 步 | 1.2090 | 940B token |
| 461B · 第 30,000 步 | 1.2064 | 1.01T token |
| 461B · 第 32,000 步 | 1.2055 | 1.07T token |
| 461B · 第 34,000 步 | 1.2028 | 1.14T token |
| 461B · 第 36,000 步 | 1.2011 | 1.21T token |
| 461B · 第 38,000 步 | 1.1981 | 1.28T token |
| 461B · 第 40,000 步 | 1.1962 | 1.34T token |
| 461B · 第 42,000 步 | 1.1947 | 1.41T token |
| 461B · 第 44,000 步 | 1.1934 | 1.48T token |
| 461B · 第 46,000 步 | 1.1916 | 1.54T token |

**〔指标：codefresh〕**

| 横轴 | codefresh · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.9787 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.9408 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.9235 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.9079 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.8783 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.8539 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.9873 | 168B token |
| 59B v2 · 第 8,000 步 | 0.9417 | 268B token |
| 59B v2 · 第 10,000 步 | 0.9282 | 336B token |
| 59B v2 · 第 14,000 步 | 0.9067 | 470B token |
| 59B v2 · 第 15,000 步 | 0.9021 | 503B token |
| 59B v2 · 第 20,000 步 | 0.8888 | 671B token |
| 59B v2 · 第 25,000 步 | 0.8752 | 839B token |
| 461B · 第 8,000 步 | 0.8455 | 268B token |
| 461B · 第 14,000 步 | 0.8056 | 470B token |
| 461B · 第 16,000 步 | 0.7974 | 537B token |
| 461B · 第 18,000 步 | 0.7919 | 604B token |
| 461B · 第 20,000 步 | 0.7888 | 671B token |
| 461B · 第 22,000 步 | 0.7827 | 738B token |
| 461B · 第 24,000 步 | 0.7797 | 805B token |
| 461B · 第 26,000 步 | 0.7781 | 872B token |
| 461B · 第 28,000 步 | 0.7743 | 940B token |
| 461B · 第 30,000 步 | 0.7714 | 1.01T token |
| 461B · 第 32,000 步 | 0.7715 | 1.07T token |
| 461B · 第 34,000 步 | 0.7679 | 1.14T token |
| 461B · 第 36,000 步 | 0.7672 | 1.21T token |
| 461B · 第 38,000 步 | 0.7628 | 1.28T token |
| 461B · 第 40,000 步 | 0.7613 | 1.34T token |
| 461B · 第 42,000 步 | 0.7612 | 1.41T token |
| 461B · 第 44,000 步 | 0.7582 | 1.48T token |
| 461B · 第 46,000 步 | 0.7599 | 1.54T token |

**〔指标：private_internal〕**

| 横轴 | private_internal · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.7519 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.7201 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.7027 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.6884 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.6645 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.6456 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.7668 | 168B token |
| 59B v2 · 第 8,000 步 | 1.7252 | 268B token |
| 59B v2 · 第 10,000 步 | 1.7137 | 336B token |
| 59B v2 · 第 14,000 步 | 1.6950 | 470B token |
| 59B v2 · 第 15,000 步 | 1.6915 | 503B token |
| 59B v2 · 第 20,000 步 | 1.6765 | 671B token |
| 59B v2 · 第 25,000 步 | 1.6682 | 839B token |
| 461B · 第 8,000 步 | 1.6329 | 268B token |
| 461B · 第 14,000 步 | 1.5957 | 470B token |
| 461B · 第 16,000 步 | 1.5886 | 537B token |
| 461B · 第 18,000 步 | 1.5852 | 604B token |
| 461B · 第 20,000 步 | 1.5813 | 671B token |
| 461B · 第 22,000 步 | 1.5776 | 738B token |
| 461B · 第 24,000 步 | 1.5760 | 805B token |
| 461B · 第 26,000 步 | 1.5732 | 872B token |
| 461B · 第 28,000 步 | 1.5688 | 940B token |
| 461B · 第 30,000 步 | 1.5694 | 1.01T token |
| 461B · 第 32,000 步 | 1.5671 | 1.07T token |
| 461B · 第 34,000 步 | 1.5643 | 1.14T token |
| 461B · 第 36,000 步 | 1.5640 | 1.21T token |
| 461B · 第 38,000 步 | 1.5607 | 1.28T token |
| 461B · 第 40,000 步 | 1.5587 | 1.34T token |
| 461B · 第 42,000 步 | 1.5587 | 1.41T token |
| 461B · 第 44,000 步 | 1.5563 | 1.48T token |
| 461B · 第 46,000 步 | 1.5579 | 1.54T token |

**〔视图：bpb〕**

**〔指标：overall_tsqw〕**

| 横轴 | overall_tsqw · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5782 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5627 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5560 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5486 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5377 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5276 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5801 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5624 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5568 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5487 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5465 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5407 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5364 | 839B token |
| 461B · 第 8,000 步 | 0.5202 | 268B token |
| 461B · 第 14,000 步 | 0.5042 | 470B token |
| 461B · 第 16,000 步 | 0.5010 | 537B token |
| 461B · 第 18,000 步 | 0.4989 | 604B token |
| 461B · 第 20,000 步 | 0.4969 | 671B token |
| 461B · 第 22,000 步 | 0.4951 | 738B token |
| 461B · 第 24,000 步 | 0.4937 | 805B token |
| 461B · 第 26,000 步 | 0.4931 | 872B token |
| 461B · 第 28,000 步 | 0.4913 | 940B token |
| 461B · 第 30,000 步 | 0.4903 | 1.01T token |
| 461B · 第 32,000 步 | 0.4900 | 1.07T token |
| 461B · 第 34,000 步 | 0.4888 | 1.14T token |
| 461B · 第 36,000 步 | 0.4884 | 1.21T token |
| 461B · 第 38,000 步 | 0.4870 | 1.28T token |
| 461B · 第 40,000 步 | 0.4865 | 1.34T token |
| 461B · 第 42,000 步 | 0.4858 | 1.41T token |
| 461B · 第 44,000 步 | 0.4852 | 1.48T token |
| 461B · 第 46,000 步 | 0.4847 | 1.54T token |

**〔指标：overall_tw〕**

| 横轴 | overall_tw · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5737 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5578 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5509 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5431 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5322 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5216 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5767 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5580 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5522 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5438 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5418 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5357 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5313 | 839B token |
| 461B · 第 8,000 步 | 0.5150 | 268B token |
| 461B · 第 14,000 步 | 0.4986 | 470B token |
| 461B · 第 16,000 步 | 0.4954 | 537B token |
| 461B · 第 18,000 步 | 0.4932 | 604B token |
| 461B · 第 20,000 步 | 0.4910 | 671B token |
| 461B · 第 22,000 步 | 0.4892 | 738B token |
| 461B · 第 24,000 步 | 0.4879 | 805B token |
| 461B · 第 26,000 步 | 0.4873 | 872B token |
| 461B · 第 28,000 步 | 0.4854 | 940B token |
| 461B · 第 30,000 步 | 0.4844 | 1.01T token |
| 461B · 第 32,000 步 | 0.4840 | 1.07T token |
| 461B · 第 34,000 步 | 0.4829 | 1.14T token |
| 461B · 第 36,000 步 | 0.4824 | 1.21T token |
| 461B · 第 38,000 步 | 0.4811 | 1.28T token |
| 461B · 第 40,000 步 | 0.4806 | 1.34T token |
| 461B · 第 42,000 步 | 0.4799 | 1.41T token |
| 461B · 第 44,000 步 | 0.4792 | 1.48T token |
| 461B · 第 46,000 步 | 0.4786 | 1.54T token |

**〔指标：overall_macro〕**

| 横轴 | overall_macro · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5845 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5703 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5638 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5568 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5465 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5372 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5863 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5698 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5646 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5576 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5548 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5493 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5454 | 839B token |
| 461B · 第 8,000 步 | 0.5301 | 268B token |
| 461B · 第 14,000 步 | 0.5152 | 470B token |
| 461B · 第 16,000 步 | 0.5119 | 537B token |
| 461B · 第 18,000 步 | 0.5099 | 604B token |
| 461B · 第 20,000 步 | 0.5086 | 671B token |
| 461B · 第 22,000 步 | 0.5067 | 738B token |
| 461B · 第 24,000 步 | 0.5052 | 805B token |
| 461B · 第 26,000 步 | 0.5046 | 872B token |
| 461B · 第 28,000 步 | 0.5029 | 940B token |
| 461B · 第 30,000 步 | 0.5021 | 1.01T token |
| 461B · 第 32,000 步 | 0.5021 | 1.07T token |
| 461B · 第 34,000 步 | 0.5007 | 1.14T token |
| 461B · 第 36,000 步 | 0.5002 | 1.21T token |
| 461B · 第 38,000 步 | 0.4987 | 1.28T token |
| 461B · 第 40,000 步 | 0.4984 | 1.34T token |
| 461B · 第 42,000 步 | 0.4978 | 1.41T token |
| 461B · 第 44,000 步 | 0.4971 | 1.48T token |
| 461B · 第 46,000 步 | 0.4969 | 1.54T token |

**〔指标：val_v2〕**

| 横轴 | val_v2 · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.4959 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.4829 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.4780 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.4720 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.4625 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.4539 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.4943 | 168B token |
| 59B v2 · 第 8,000 步 | 0.4812 | 268B token |
| 59B v2 · 第 10,000 步 | 0.4763 | 336B token |
| 59B v2 · 第 14,000 步 | 0.4695 | 470B token |
| 59B v2 · 第 15,000 步 | 0.4681 | 503B token |
| 59B v2 · 第 20,000 步 | 0.4629 | 671B token |
| 59B v2 · 第 25,000 步 | 0.4599 | 839B token |
| 461B · 第 8,000 步 | 0.4438 | 268B token |
| 461B · 第 14,000 步 | 0.4312 | 470B token |
| 461B · 第 16,000 步 | 0.4281 | 537B token |
| 461B · 第 18,000 步 | 0.4266 | 604B token |
| 461B · 第 20,000 步 | 0.4245 | 671B token |
| 461B · 第 22,000 步 | 0.4233 | 738B token |
| 461B · 第 24,000 步 | 0.4222 | 805B token |
| 461B · 第 26,000 步 | 0.4212 | 872B token |
| 461B · 第 28,000 步 | 0.4197 | 940B token |
| 461B · 第 30,000 步 | 0.4192 | 1.01T token |
| 461B · 第 32,000 步 | 0.4184 | 1.07T token |
| 461B · 第 34,000 步 | 0.4173 | 1.14T token |
| 461B · 第 36,000 步 | 0.4174 | 1.21T token |
| 461B · 第 38,000 步 | 0.4162 | 1.28T token |
| 461B · 第 40,000 步 | 0.4156 | 1.34T token |
| 461B · 第 42,000 步 | 0.4153 | 1.41T token |
| 461B · 第 44,000 步 | 0.4148 | 1.48T token |
| 461B · 第 46,000 步 | 0.4144 | 1.54T token |

**〔指标：uncheatable〕**

| 横轴 | uncheatable · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5564 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5405 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5329 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5248 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5142 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5032 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5633 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5427 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5369 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5282 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5265 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5199 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5151 | 839B token |
| 461B · 第 8,000 步 | 0.4990 | 268B token |
| 461B · 第 14,000 步 | 0.4824 | 470B token |
| 461B · 第 16,000 步 | 0.4794 | 537B token |
| 461B · 第 18,000 步 | 0.4770 | 604B token |
| 461B · 第 20,000 步 | 0.4747 | 671B token |
| 461B · 第 22,000 步 | 0.4727 | 738B token |
| 461B · 第 24,000 步 | 0.4718 | 805B token |
| 461B · 第 26,000 步 | 0.4710 | 872B token |
| 461B · 第 28,000 步 | 0.4695 | 940B token |
| 461B · 第 30,000 步 | 0.4684 | 1.01T token |
| 461B · 第 32,000 步 | 0.4681 | 1.07T token |
| 461B · 第 34,000 步 | 0.4671 | 1.14T token |
| 461B · 第 36,000 步 | 0.4664 | 1.21T token |
| 461B · 第 38,000 步 | 0.4652 | 1.28T token |
| 461B · 第 40,000 步 | 0.4645 | 1.34T token |
| 461B · 第 42,000 步 | 0.4639 | 1.41T token |
| 461B · 第 44,000 步 | 0.4634 | 1.48T token |
| 461B · 第 46,000 步 | 0.4627 | 1.54T token |

**〔指标：codefresh〕**

| 横轴 | codefresh · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.3577 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.3439 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.3376 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.3319 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.3211 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.3121 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.3609 | 168B token |
| 59B v2 · 第 8,000 步 | 0.3442 | 268B token |
| 59B v2 · 第 10,000 步 | 0.3393 | 336B token |
| 59B v2 · 第 14,000 步 | 0.3314 | 470B token |
| 59B v2 · 第 15,000 步 | 0.3297 | 503B token |
| 59B v2 · 第 20,000 步 | 0.3249 | 671B token |
| 59B v2 · 第 25,000 步 | 0.3199 | 839B token |
| 461B · 第 8,000 步 | 0.3091 | 268B token |
| 461B · 第 14,000 步 | 0.2945 | 470B token |
| 461B · 第 16,000 步 | 0.2915 | 537B token |
| 461B · 第 18,000 步 | 0.2895 | 604B token |
| 461B · 第 20,000 步 | 0.2883 | 671B token |
| 461B · 第 22,000 步 | 0.2861 | 738B token |
| 461B · 第 24,000 步 | 0.2850 | 805B token |
| 461B · 第 26,000 步 | 0.2844 | 872B token |
| 461B · 第 28,000 步 | 0.2830 | 940B token |
| 461B · 第 30,000 步 | 0.2820 | 1.01T token |
| 461B · 第 32,000 步 | 0.2820 | 1.07T token |
| 461B · 第 34,000 步 | 0.2807 | 1.14T token |
| 461B · 第 36,000 步 | 0.2804 | 1.21T token |
| 461B · 第 38,000 步 | 0.2788 | 1.28T token |
| 461B · 第 40,000 步 | 0.2783 | 1.34T token |
| 461B · 第 42,000 步 | 0.2782 | 1.41T token |
| 461B · 第 44,000 步 | 0.2771 | 1.48T token |
| 461B · 第 46,000 步 | 0.2778 | 1.54T token |

**〔指标：private_internal〕**

| 横轴 | private_internal · 8K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5881 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5774 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5715 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5667 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5587 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5524 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5931 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5791 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5752 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5690 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5678 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5628 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5600 | 839B token |
| 461B · 第 8,000 步 | 0.5481 | 268B token |
| 461B · 第 14,000 步 | 0.5356 | 470B token |
| 461B · 第 16,000 步 | 0.5333 | 537B token |
| 461B · 第 18,000 步 | 0.5321 | 604B token |
| 461B · 第 20,000 步 | 0.5308 | 671B token |
| 461B · 第 22,000 步 | 0.5295 | 738B token |
| 461B · 第 24,000 步 | 0.5290 | 805B token |
| 461B · 第 26,000 步 | 0.5281 | 872B token |
| 461B · 第 28,000 步 | 0.5266 | 940B token |
| 461B · 第 30,000 步 | 0.5268 | 1.01T token |
| 461B · 第 32,000 步 | 0.5260 | 1.07T token |
| 461B · 第 34,000 步 | 0.5251 | 1.14T token |
| 461B · 第 36,000 步 | 0.5250 | 1.21T token |
| 461B · 第 38,000 步 | 0.5239 | 1.28T token |
| 461B · 第 40,000 步 | 0.5232 | 1.34T token |
| 461B · 第 42,000 步 | 0.5232 | 1.41T token |
| 461B · 第 44,000 步 | 0.5224 | 1.48T token |
| 461B · 第 46,000 步 | 0.5229 | 1.54T token |

**〔窗口：32K〕**

**〔视图：val_loss〕**

**〔指标：overall_tsqw〕**

| 横轴 | overall_tsqw · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.4566 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.4171 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.4002 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.3815 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.3540 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.3285 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.4622 | 168B token |
| 59B v2 · 第 8,000 步 | 1.4172 | 268B token |
| 59B v2 · 第 10,000 步 | 1.4027 | 336B token |
| 59B v2 · 第 14,000 步 | 1.3825 | 470B token |
| 59B v2 · 第 15,000 步 | 1.3767 | 503B token |
| 59B v2 · 第 20,000 步 | 1.3620 | 671B token |
| 59B v2 · 第 25,000 步 | 1.3511 | 839B token |
| 461B · 第 8,000 步 | 1.3098 | 268B token |
| 461B · 第 14,000 步 | 1.2694 | 470B token |
| 461B · 第 16,000 步 | 1.2613 | 537B token |
| 461B · 第 18,000 步 | 1.2560 | 604B token |
| 461B · 第 20,000 步 | 1.2511 | 671B token |
| 461B · 第 22,000 步 | 1.2464 | 738B token |
| 461B · 第 24,000 步 | 1.2429 | 805B token |
| 461B · 第 26,000 步 | 1.2414 | 872B token |
| 461B · 第 28,000 步 | 1.2368 | 940B token |
| 461B · 第 30,000 步 | 1.2342 | 1.01T token |
| 461B · 第 32,000 步 | 1.2338 | 1.07T token |
| 461B · 第 34,000 步 | 1.2306 | 1.14T token |
| 461B · 第 36,000 步 | 1.2295 | 1.21T token |
| 461B · 第 38,000 步 | 1.2259 | 1.28T token |
| 461B · 第 40,000 步 | 1.2249 | 1.34T token |
| 461B · 第 42,000 步 | 1.2231 | 1.41T token |
| 461B · 第 44,000 步 | 1.2215 | 1.48T token |
| 461B · 第 46,000 步 | 1.2203 | 1.54T token |

**〔指标：overall_tw〕**

| 横轴 | overall_tw · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.4330 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.3927 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.3754 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.3561 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.3285 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.3021 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.4408 | 168B token |
| 59B v2 · 第 8,000 步 | 1.3938 | 268B token |
| 59B v2 · 第 10,000 步 | 1.3790 | 336B token |
| 59B v2 · 第 14,000 步 | 1.3578 | 470B token |
| 59B v2 · 第 15,000 步 | 1.3528 | 503B token |
| 59B v2 · 第 20,000 步 | 1.3376 | 671B token |
| 59B v2 · 第 25,000 步 | 1.3265 | 839B token |
| 461B · 第 8,000 步 | 1.2851 | 268B token |
| 461B · 第 14,000 步 | 1.2439 | 470B token |
| 461B · 第 16,000 步 | 1.2360 | 537B token |
| 461B · 第 18,000 步 | 1.2305 | 604B token |
| 461B · 第 20,000 步 | 1.2250 | 671B token |
| 461B · 第 22,000 步 | 1.2203 | 738B token |
| 461B · 第 24,000 步 | 1.2171 | 805B token |
| 461B · 第 26,000 步 | 1.2157 | 872B token |
| 461B · 第 28,000 步 | 1.2109 | 940B token |
| 461B · 第 30,000 步 | 1.2083 | 1.01T token |
| 461B · 第 32,000 步 | 1.2075 | 1.07T token |
| 461B · 第 34,000 步 | 1.2047 | 1.14T token |
| 461B · 第 36,000 步 | 1.2034 | 1.21T token |
| 461B · 第 38,000 步 | 1.2001 | 1.28T token |
| 461B · 第 40,000 步 | 1.1989 | 1.34T token |
| 461B · 第 42,000 步 | 1.1972 | 1.41T token |
| 461B · 第 44,000 步 | 1.1956 | 1.48T token |
| 461B · 第 46,000 步 | 1.1941 | 1.54T token |

**〔指标：overall_macro〕**

| 横轴 | overall_macro · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.5388 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.5016 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.4843 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.4661 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.4391 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.4150 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.5441 | 168B token |
| 59B v2 · 第 8,000 步 | 1.5007 | 268B token |
| 59B v2 · 第 10,000 步 | 1.4872 | 336B token |
| 59B v2 · 第 14,000 步 | 1.4696 | 470B token |
| 59B v2 · 第 15,000 步 | 1.4614 | 503B token |
| 59B v2 · 第 20,000 步 | 1.4470 | 671B token |
| 59B v2 · 第 25,000 步 | 1.4365 | 839B token |
| 461B · 第 8,000 步 | 1.3963 | 268B token |
| 461B · 第 14,000 步 | 1.3572 | 470B token |
| 461B · 第 16,000 步 | 1.3487 | 537B token |
| 461B · 第 18,000 步 | 1.3436 | 604B token |
| 461B · 第 20,000 步 | 1.3402 | 671B token |
| 461B · 第 22,000 步 | 1.3353 | 738B token |
| 461B · 第 24,000 步 | 1.3311 | 805B token |
| 461B · 第 26,000 步 | 1.3295 | 872B token |
| 461B · 第 28,000 步 | 1.3254 | 940B token |
| 461B · 第 30,000 步 | 1.3231 | 1.01T token |
| 461B · 第 32,000 步 | 1.3237 | 1.07T token |
| 461B · 第 34,000 步 | 1.3195 | 1.14T token |
| 461B · 第 36,000 步 | 1.3183 | 1.21T token |
| 461B · 第 38,000 步 | 1.3143 | 1.28T token |
| 461B · 第 40,000 步 | 1.3135 | 1.34T token |
| 461B · 第 42,000 步 | 1.3120 | 1.41T token |
| 461B · 第 44,000 步 | 1.3101 | 1.48T token |
| 461B · 第 46,000 步 | 1.3095 | 1.54T token |

**〔指标：val_v2〕**

| 横轴 | val_v2 · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.1718 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.1397 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.1285 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.1145 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.0916 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.0712 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.1681 | 168B token |
| 59B v2 · 第 8,000 步 | 1.1367 | 268B token |
| 59B v2 · 第 10,000 步 | 1.1245 | 336B token |
| 59B v2 · 第 14,000 步 | 1.1088 | 470B token |
| 59B v2 · 第 15,000 步 | 1.1053 | 503B token |
| 59B v2 · 第 20,000 步 | 1.0932 | 671B token |
| 59B v2 · 第 25,000 步 | 1.0856 | 839B token |
| 461B · 第 8,000 步 | 1.0469 | 268B token |
| 461B · 第 14,000 步 | 1.0166 | 470B token |
| 461B · 第 16,000 步 | 1.0096 | 537B token |
| 461B · 第 18,000 步 | 1.0062 | 604B token |
| 461B · 第 20,000 步 | 1.0012 | 671B token |
| 461B · 第 22,000 步 | 0.9981 | 738B token |
| 461B · 第 24,000 步 | 0.9954 | 805B token |
| 461B · 第 26,000 步 | 0.9930 | 872B token |
| 461B · 第 28,000 步 | 0.9896 | 940B token |
| 461B · 第 30,000 步 | 0.9883 | 1.01T token |
| 461B · 第 32,000 步 | 0.9866 | 1.07T token |
| 461B · 第 34,000 步 | 0.9842 | 1.14T token |
| 461B · 第 36,000 步 | 0.9843 | 1.21T token |
| 461B · 第 38,000 步 | 0.9816 | 1.28T token |
| 461B · 第 40,000 步 | 0.9800 | 1.34T token |
| 461B · 第 42,000 步 | 0.9791 | 1.41T token |
| 461B · 第 44,000 步 | 0.9783 | 1.48T token |
| 461B · 第 46,000 步 | 0.9772 | 1.54T token |

**〔指标：uncheatable〕**

| 横轴 | uncheatable · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.4080 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.3672 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.3477 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.3274 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.3002 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.2723 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.4261 | 168B token |
| 59B v2 · 第 8,000 步 | 1.3731 | 268B token |
| 59B v2 · 第 10,000 步 | 1.3581 | 336B token |
| 59B v2 · 第 14,000 步 | 1.3358 | 470B token |
| 59B v2 · 第 15,000 步 | 1.3313 | 503B token |
| 59B v2 · 第 20,000 步 | 1.3149 | 671B token |
| 59B v2 · 第 25,000 步 | 1.3025 | 839B token |
| 461B · 第 8,000 步 | 1.2611 | 268B token |
| 461B · 第 14,000 步 | 1.2186 | 470B token |
| 461B · 第 16,000 步 | 1.2111 | 537B token |
| 461B · 第 18,000 步 | 1.2050 | 604B token |
| 461B · 第 20,000 步 | 1.1991 | 671B token |
| 461B · 第 22,000 步 | 1.1937 | 738B token |
| 461B · 第 24,000 步 | 1.1916 | 805B token |
| 461B · 第 26,000 步 | 1.1895 | 872B token |
| 461B · 第 28,000 步 | 1.1857 | 940B token |
| 461B · 第 30,000 步 | 1.1830 | 1.01T token |
| 461B · 第 32,000 步 | 1.1821 | 1.07T token |
| 461B · 第 34,000 步 | 1.1795 | 1.14T token |
| 461B · 第 36,000 步 | 1.1778 | 1.21T token |
| 461B · 第 38,000 步 | 1.1749 | 1.28T token |
| 461B · 第 40,000 步 | 1.1732 | 1.34T token |
| 461B · 第 42,000 步 | 1.1717 | 1.41T token |
| 461B · 第 44,000 步 | 1.1704 | 1.48T token |
| 461B · 第 46,000 步 | 1.1686 | 1.54T token |

**〔指标：codefresh〕**

| 横轴 | codefresh · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.9787 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.9408 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.9235 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.9079 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.8783 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.8539 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.9873 | 168B token |
| 59B v2 · 第 8,000 步 | 0.9417 | 268B token |
| 59B v2 · 第 10,000 步 | 0.9282 | 336B token |
| 59B v2 · 第 14,000 步 | 0.9067 | 470B token |
| 59B v2 · 第 15,000 步 | 0.9021 | 503B token |
| 59B v2 · 第 20,000 步 | 0.8888 | 671B token |
| 59B v2 · 第 25,000 步 | 0.8752 | 839B token |
| 461B · 第 8,000 步 | 0.8455 | 268B token |
| 461B · 第 14,000 步 | 0.8056 | 470B token |
| 461B · 第 16,000 步 | 0.7974 | 537B token |
| 461B · 第 18,000 步 | 0.7919 | 604B token |
| 461B · 第 20,000 步 | 0.7888 | 671B token |
| 461B · 第 22,000 步 | 0.7827 | 738B token |
| 461B · 第 24,000 步 | 0.7797 | 805B token |
| 461B · 第 26,000 步 | 0.7781 | 872B token |
| 461B · 第 28,000 步 | 0.7743 | 940B token |
| 461B · 第 30,000 步 | 0.7714 | 1.01T token |
| 461B · 第 32,000 步 | 0.7715 | 1.07T token |
| 461B · 第 34,000 步 | 0.7679 | 1.14T token |
| 461B · 第 36,000 步 | 0.7672 | 1.21T token |
| 461B · 第 38,000 步 | 0.7628 | 1.28T token |
| 461B · 第 40,000 步 | 0.7613 | 1.34T token |
| 461B · 第 42,000 步 | 0.7612 | 1.41T token |
| 461B · 第 44,000 步 | 0.7582 | 1.48T token |
| 461B · 第 46,000 步 | 0.7599 | 1.54T token |

**〔指标：private_internal〕**

| 横轴 | private_internal · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 1.7502 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 1.7183 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 1.7009 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 1.6866 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 1.6628 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 1.6439 | 1.68T token |
| 59B v2 · 第 5,000 步 | 1.7651 | 168B token |
| 59B v2 · 第 8,000 步 | 1.7235 | 268B token |
| 59B v2 · 第 10,000 步 | 1.7120 | 336B token |
| 59B v2 · 第 14,000 步 | 1.6934 | 470B token |
| 59B v2 · 第 15,000 步 | 1.6898 | 503B token |
| 59B v2 · 第 20,000 步 | 1.6749 | 671B token |
| 59B v2 · 第 25,000 步 | 1.6665 | 839B token |
| 461B · 第 8,000 步 | 1.6312 | 268B token |
| 461B · 第 14,000 步 | 1.5940 | 470B token |
| 461B · 第 16,000 步 | 1.5870 | 537B token |
| 461B · 第 18,000 步 | 1.5836 | 604B token |
| 461B · 第 20,000 步 | 1.5797 | 671B token |
| 461B · 第 22,000 步 | 1.5759 | 738B token |
| 461B · 第 24,000 步 | 1.5744 | 805B token |
| 461B · 第 26,000 步 | 1.5716 | 872B token |
| 461B · 第 28,000 步 | 1.5672 | 940B token |
| 461B · 第 30,000 步 | 1.5678 | 1.01T token |
| 461B · 第 32,000 步 | 1.5655 | 1.07T token |
| 461B · 第 34,000 步 | 1.5627 | 1.14T token |
| 461B · 第 36,000 步 | 1.5623 | 1.21T token |
| 461B · 第 38,000 步 | 1.5591 | 1.28T token |
| 461B · 第 40,000 步 | 1.5571 | 1.34T token |
| 461B · 第 42,000 步 | 1.5571 | 1.41T token |
| 461B · 第 44,000 步 | 1.5547 | 1.48T token |
| 461B · 第 46,000 步 | 1.5563 | 1.54T token |

**〔视图：bpb〕**

**〔指标：overall_tsqw〕**

| 横轴 | overall_tsqw · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5670 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5516 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5450 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5378 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5270 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5171 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5691 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5516 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5459 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5381 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5358 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5301 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5259 | 839B token |
| 461B · 第 8,000 步 | 0.5097 | 268B token |
| 461B · 第 14,000 步 | 0.4940 | 470B token |
| 461B · 第 16,000 步 | 0.4909 | 537B token |
| 461B · 第 18,000 步 | 0.4888 | 604B token |
| 461B · 第 20,000 步 | 0.4868 | 671B token |
| 461B · 第 22,000 步 | 0.4850 | 738B token |
| 461B · 第 24,000 步 | 0.4836 | 805B token |
| 461B · 第 26,000 步 | 0.4831 | 872B token |
| 461B · 第 28,000 步 | 0.4813 | 940B token |
| 461B · 第 30,000 步 | 0.4803 | 1.01T token |
| 461B · 第 32,000 步 | 0.4801 | 1.07T token |
| 461B · 第 34,000 步 | 0.4788 | 1.14T token |
| 461B · 第 36,000 步 | 0.4784 | 1.21T token |
| 461B · 第 38,000 步 | 0.4770 | 1.28T token |
| 461B · 第 40,000 步 | 0.4766 | 1.34T token |
| 461B · 第 42,000 步 | 0.4760 | 1.41T token |
| 461B · 第 44,000 步 | 0.4753 | 1.48T token |
| 461B · 第 46,000 步 | 0.4748 | 1.54T token |

**〔指标：overall_tw〕**

| 横轴 | overall_tw · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5630 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5472 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5404 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5328 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5220 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5116 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5661 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5476 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5418 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5335 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5315 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5256 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5212 | 839B token |
| 461B · 第 8,000 步 | 0.5049 | 268B token |
| 461B · 第 14,000 步 | 0.4887 | 470B token |
| 461B · 第 16,000 步 | 0.4856 | 537B token |
| 461B · 第 18,000 步 | 0.4835 | 604B token |
| 461B · 第 20,000 步 | 0.4813 | 671B token |
| 461B · 第 22,000 步 | 0.4795 | 738B token |
| 461B · 第 24,000 步 | 0.4782 | 805B token |
| 461B · 第 26,000 步 | 0.4777 | 872B token |
| 461B · 第 28,000 步 | 0.4758 | 940B token |
| 461B · 第 30,000 步 | 0.4748 | 1.01T token |
| 461B · 第 32,000 步 | 0.4745 | 1.07T token |
| 461B · 第 34,000 步 | 0.4734 | 1.14T token |
| 461B · 第 36,000 步 | 0.4728 | 1.21T token |
| 461B · 第 38,000 步 | 0.4715 | 1.28T token |
| 461B · 第 40,000 步 | 0.4711 | 1.34T token |
| 461B · 第 42,000 步 | 0.4704 | 1.41T token |
| 461B · 第 44,000 步 | 0.4698 | 1.48T token |
| 461B · 第 46,000 步 | 0.4692 | 1.54T token |

**〔指标：overall_macro〕**

| 横轴 | overall_macro · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5767 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5626 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5561 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5493 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5390 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5299 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5786 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5622 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5571 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5504 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5474 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5419 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5380 | 839B token |
| 461B · 第 8,000 步 | 0.5228 | 268B token |
| 461B · 第 14,000 步 | 0.5080 | 470B token |
| 461B · 第 16,000 步 | 0.5048 | 537B token |
| 461B · 第 18,000 步 | 0.5029 | 604B token |
| 461B · 第 20,000 步 | 0.5016 | 671B token |
| 461B · 第 22,000 步 | 0.4997 | 738B token |
| 461B · 第 24,000 步 | 0.4981 | 805B token |
| 461B · 第 26,000 步 | 0.4975 | 872B token |
| 461B · 第 28,000 步 | 0.4960 | 940B token |
| 461B · 第 30,000 步 | 0.4951 | 1.01T token |
| 461B · 第 32,000 步 | 0.4953 | 1.07T token |
| 461B · 第 34,000 步 | 0.4937 | 1.14T token |
| 461B · 第 36,000 步 | 0.4933 | 1.21T token |
| 461B · 第 38,000 步 | 0.4918 | 1.28T token |
| 461B · 第 40,000 步 | 0.4915 | 1.34T token |
| 461B · 第 42,000 步 | 0.4909 | 1.41T token |
| 461B · 第 44,000 步 | 0.4902 | 1.48T token |
| 461B · 第 46,000 步 | 0.4900 | 1.54T token |

**〔指标：val_v2〕**

| 横轴 | val_v2 · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.4763 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.4633 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.4587 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.4531 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.4438 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.4354 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.4748 | 168B token |
| 59B v2 · 第 8,000 步 | 0.4621 | 268B token |
| 59B v2 · 第 10,000 步 | 0.4571 | 336B token |
| 59B v2 · 第 14,000 步 | 0.4508 | 470B token |
| 59B v2 · 第 15,000 步 | 0.4493 | 503B token |
| 59B v2 · 第 20,000 步 | 0.4444 | 671B token |
| 59B v2 · 第 25,000 步 | 0.4413 | 839B token |
| 461B · 第 8,000 步 | 0.4256 | 268B token |
| 461B · 第 14,000 步 | 0.4133 | 470B token |
| 461B · 第 16,000 步 | 0.4104 | 537B token |
| 461B · 第 18,000 步 | 0.4090 | 604B token |
| 461B · 第 20,000 步 | 0.4070 | 671B token |
| 461B · 第 22,000 步 | 0.4057 | 738B token |
| 461B · 第 24,000 步 | 0.4047 | 805B token |
| 461B · 第 26,000 步 | 0.4037 | 872B token |
| 461B · 第 28,000 步 | 0.4023 | 940B token |
| 461B · 第 30,000 步 | 0.4018 | 1.01T token |
| 461B · 第 32,000 步 | 0.4011 | 1.07T token |
| 461B · 第 34,000 步 | 0.4001 | 1.14T token |
| 461B · 第 36,000 步 | 0.4001 | 1.21T token |
| 461B · 第 38,000 步 | 0.3990 | 1.28T token |
| 461B · 第 40,000 步 | 0.3984 | 1.34T token |
| 461B · 第 42,000 步 | 0.3980 | 1.41T token |
| 461B · 第 44,000 步 | 0.3977 | 1.48T token |
| 461B · 第 46,000 步 | 0.3972 | 1.54T token |

**〔指标：uncheatable〕**

| 横轴 | uncheatable · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5467 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5309 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5233 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5154 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5049 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.4940 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5538 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5332 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5274 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5187 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5170 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5106 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5058 | 839B token |
| 461B · 第 8,000 步 | 0.4897 | 268B token |
| 461B · 第 14,000 步 | 0.4732 | 470B token |
| 461B · 第 16,000 步 | 0.4703 | 537B token |
| 461B · 第 18,000 步 | 0.4679 | 604B token |
| 461B · 第 20,000 步 | 0.4656 | 671B token |
| 461B · 第 22,000 步 | 0.4635 | 738B token |
| 461B · 第 24,000 步 | 0.4627 | 805B token |
| 461B · 第 26,000 步 | 0.4619 | 872B token |
| 461B · 第 28,000 步 | 0.4604 | 940B token |
| 461B · 第 30,000 步 | 0.4594 | 1.01T token |
| 461B · 第 32,000 步 | 0.4590 | 1.07T token |
| 461B · 第 34,000 步 | 0.4580 | 1.14T token |
| 461B · 第 36,000 步 | 0.4574 | 1.21T token |
| 461B · 第 38,000 步 | 0.4562 | 1.28T token |
| 461B · 第 40,000 步 | 0.4555 | 1.34T token |
| 461B · 第 42,000 步 | 0.4550 | 1.41T token |
| 461B · 第 44,000 步 | 0.4545 | 1.48T token |
| 461B · 第 46,000 步 | 0.4538 | 1.54T token |

**〔指标：codefresh〕**

| 横轴 | codefresh · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.3577 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.3439 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.3376 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.3319 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.3211 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.3121 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.3609 | 168B token |
| 59B v2 · 第 8,000 步 | 0.3442 | 268B token |
| 59B v2 · 第 10,000 步 | 0.3393 | 336B token |
| 59B v2 · 第 14,000 步 | 0.3314 | 470B token |
| 59B v2 · 第 15,000 步 | 0.3297 | 503B token |
| 59B v2 · 第 20,000 步 | 0.3249 | 671B token |
| 59B v2 · 第 25,000 步 | 0.3199 | 839B token |
| 461B · 第 8,000 步 | 0.3091 | 268B token |
| 461B · 第 14,000 步 | 0.2945 | 470B token |
| 461B · 第 16,000 步 | 0.2915 | 537B token |
| 461B · 第 18,000 步 | 0.2895 | 604B token |
| 461B · 第 20,000 步 | 0.2883 | 671B token |
| 461B · 第 22,000 步 | 0.2861 | 738B token |
| 461B · 第 24,000 步 | 0.2850 | 805B token |
| 461B · 第 26,000 步 | 0.2844 | 872B token |
| 461B · 第 28,000 步 | 0.2830 | 940B token |
| 461B · 第 30,000 步 | 0.2820 | 1.01T token |
| 461B · 第 32,000 步 | 0.2820 | 1.07T token |
| 461B · 第 34,000 步 | 0.2807 | 1.14T token |
| 461B · 第 36,000 步 | 0.2804 | 1.21T token |
| 461B · 第 38,000 步 | 0.2788 | 1.28T token |
| 461B · 第 40,000 步 | 0.2783 | 1.34T token |
| 461B · 第 42,000 步 | 0.2782 | 1.41T token |
| 461B · 第 44,000 步 | 0.2771 | 1.48T token |
| 461B · 第 46,000 步 | 0.2778 | 1.54T token |

**〔指标：private_internal〕**

| 横轴 | private_internal · 32K | 值 |
|---|---|---|
| 59B v1（生产 run） · 第 10,000 步 | 0.5875 | 336B token |
| 59B v1（生产 run） · 第 20,000 步 | 0.5768 | 671B token |
| 59B v1（生产 run） · 第 24,000 步 | 0.5709 | 805B token |
| 59B v1（生产 run） · 第 30,000 步 | 0.5662 | 1.01T token |
| 59B v1（生产 run） · 第 40,000 步 | 0.5582 | 1.34T token |
| 59B v1（生产 run） · 第 50,000 步 | 0.5518 | 1.68T token |
| 59B v2 · 第 5,000 步 | 0.5925 | 168B token |
| 59B v2 · 第 8,000 步 | 0.5785 | 268B token |
| 59B v2 · 第 10,000 步 | 0.5747 | 336B token |
| 59B v2 · 第 14,000 步 | 0.5684 | 470B token |
| 59B v2 · 第 15,000 步 | 0.5672 | 503B token |
| 59B v2 · 第 20,000 步 | 0.5622 | 671B token |
| 59B v2 · 第 25,000 步 | 0.5594 | 839B token |
| 461B · 第 8,000 步 | 0.5476 | 268B token |
| 461B · 第 14,000 步 | 0.5351 | 470B token |
| 461B · 第 16,000 步 | 0.5327 | 537B token |
| 461B · 第 18,000 步 | 0.5316 | 604B token |
| 461B · 第 20,000 步 | 0.5302 | 671B token |
| 461B · 第 22,000 步 | 0.5290 | 738B token |
| 461B · 第 24,000 步 | 0.5285 | 805B token |
| 461B · 第 26,000 步 | 0.5275 | 872B token |
| 461B · 第 28,000 步 | 0.5261 | 940B token |
| 461B · 第 30,000 步 | 0.5263 | 1.01T token |
| 461B · 第 32,000 步 | 0.5255 | 1.07T token |
| 461B · 第 34,000 步 | 0.5246 | 1.14T token |
| 461B · 第 36,000 步 | 0.5244 | 1.21T token |
| 461B · 第 38,000 步 | 0.5233 | 1.28T token |
| 461B · 第 40,000 步 | 0.5227 | 1.34T token |
| 461B · 第 42,000 步 | 0.5227 | 1.41T token |
| 461B · 第 44,000 步 | 0.5219 | 1.48T token |
| 461B · 第 46,000 步 | 0.5224 | 1.54T token |

**〔窗口：8K〕**

**〔视图：val_loss〕**

### 同步数对照 · overall_tsqw · 8K · val_loss

每行一个 59B v2 的测点。461B 和 59B v1 取同一步数的数值；那一步没有测点时，用相邻两个测点线性插值（带 ≈，灰色），两端之外不外推（“-”）。Δ = 59B v2 减去对方，负数 = 59B v2 更好。最后一列 = 59B v1 要训练到第几步才达到 59B v2 这一步的数值（插值）。

| 59B v2 测点 | token | 59B v2 | 461B | Δ | 59B v1 | Δ | 相当于 59B v1 的步数 |
|---|---|---|---|---|---|---|---|
| 第 25,000 步 | 839B | 1.3777 | ≈1.2674 | +0.1103 | ≈1.4245 | -0.0468 | ≈41,200 |
| 第 20,000 步 | 671B | 1.3885 | 1.2764 | +0.1121 | 1.4450 | -0.0565 | ≈37,200 |
| 第 15,000 步 | 503B | 1.4036 | ≈1.2910 | +0.1126 | ≈1.4648 | -0.0612 | ≈31,800 |
| 第 14,000 步 | 470B | 1.4092 | 1.2951 | +0.1141 | ≈1.4688 | -0.0596 | ≈29,800 |
| 第 10,000 步 | 336B | 1.4298 | ≈1.3223 | +0.1075 | 1.4847 | -0.0548 | ≈23,500 |
| 第 8,000 步 | 268B | 1.4444 | 1.3360 | +0.1084 | - | - | ≈20,100 |
| 第 5,000 步 | 168B | 1.4898 | - | - | - | - | - |

### 数据表格 · 8K · val_loss

各 run 已测的 checkpoint，最新的在前；59B v1 只列到图的右边界为止（更后面的见主页面的 59B val loss）。

| checkpoint | token | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 |
| 59B v2 · 第 25,000 步 | 839B | 1.3777 | 1.3522 | 1.4550 | 1.1313 | 1.3266 | 0.8752 | 2.1326 | 1.6682 | 1.5961 | 1.5754 |
| 59B v2 · 第 20,000 步 | 671B | 1.3885 | 1.3634 | 1.4654 | 1.1387 | 1.3390 | 0.8888 | 2.1437 | 1.6765 | 1.6058 | 1.5865 |
| 59B v2 · 第 15,000 步 | 503B | 1.4036 | 1.3789 | 1.4800 | 1.1516 | 1.3559 | 0.9021 | 2.1582 | 1.6915 | 1.6209 | 1.6024 |
| 59B v2 · 第 14,000 步 | 470B | 1.4092 | 1.3839 | 1.4876 | 1.1550 | 1.3602 | 0.9067 | 2.1817 | 1.6950 | 1.6270 | 1.6079 |
| 59B v2 · 第 10,000 步 | 336B | 1.4298 | 1.4054 | 1.5061 | 1.1717 | 1.3827 | 0.9282 | 2.1910 | 1.7137 | 1.6495 | 1.6298 |
| 59B v2 · 第 8,000 步 | 268B | 1.4444 | 1.4202 | 1.5197 | 1.1837 | 1.3975 | 0.9417 | 2.2040 | 1.7252 | 1.6662 | 1.6465 |
| 59B v2 · 第 5,000 步 | 168B | 1.4898 | 1.4676 | 1.5634 | 1.2159 | 1.4508 | 0.9873 | 2.2496 | 1.7668 | 1.7102 | 1.6925 |
| 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B |
| 461B · 第 46,000 步 | 1.54T | 1.2450 | 1.2181 | 1.3268 | 1.0195 | 1.1916 | 0.7599 | 1.9848 | 1.5579 | 1.4472 | 1.4258 |
| 461B · 第 44,000 步 | 1.48T | 1.2463 | 1.2197 | 1.3274 | 1.0204 | 1.1934 | 0.7582 | 1.9863 | 1.5563 | 1.4500 | 1.4275 |
| 461B · 第 42,000 步 | 1.41T | 1.2479 | 1.2213 | 1.3293 | 1.0215 | 1.1947 | 0.7612 | 1.9882 | 1.5587 | 1.4517 | 1.4285 |
| 461B · 第 40,000 步 | 1.34T | 1.2497 | 1.2230 | 1.3308 | 1.0224 | 1.1962 | 0.7613 | 1.9910 | 1.5587 | 1.4549 | 1.4320 |
| 461B · 第 38,000 步 | 1.28T | 1.2508 | 1.2243 | 1.3317 | 1.0238 | 1.1981 | 0.7628 | 1.9899 | 1.5607 | 1.4549 | 1.4330 |
| 461B · 第 36,000 步 | 1.21T | 1.2544 | 1.2278 | 1.3357 | 1.0269 | 1.2011 | 0.7672 | 1.9960 | 1.5640 | 1.4589 | 1.4360 |
| 461B · 第 34,000 步 | 1.14T | 1.2556 | 1.2291 | 1.3369 | 1.0266 | 1.2028 | 0.7679 | 1.9994 | 1.5643 | 1.4604 | 1.4367 |
| 461B · 第 32,000 步 | 1.07T | 1.2587 | 1.2318 | 1.3407 | 1.0292 | 1.2055 | 0.7715 | 2.0080 | 1.5671 | 1.4629 | 1.4402 |
| 461B · 第 30,000 步 | 1.01T | 1.2593 | 1.2328 | 1.3405 | 1.0311 | 1.2064 | 0.7714 | 2.0008 | 1.5694 | 1.4641 | 1.4408 |
| 461B · 第 28,000 步 | 940B | 1.2619 | 1.2353 | 1.3428 | 1.0324 | 1.2090 | 0.7743 | 2.0052 | 1.5688 | 1.4669 | 1.4452 |
| 461B · 第 26,000 步 | 872B | 1.2666 | 1.2403 | 1.3470 | 1.0360 | 1.2130 | 0.7781 | 2.0068 | 1.5732 | 1.4751 | 1.4487 |
| 461B · 第 24,000 步 | 805B | 1.2682 | 1.2417 | 1.3488 | 1.0387 | 1.2151 | 0.7797 | 2.0089 | 1.5760 | 1.4743 | 1.4512 |
| 461B · 第 22,000 步 | 738B | 1.2717 | 1.2451 | 1.3529 | 1.0414 | 1.2175 | 0.7827 | 2.0184 | 1.5776 | 1.4798 | 1.4542 |
| 461B · 第 20,000 步 | 671B | 1.2764 | 1.2496 | 1.3577 | 1.0443 | 1.2226 | 0.7888 | 2.0260 | 1.5813 | 1.4835 | 1.4601 |
| 461B · 第 18,000 步 | 604B | 1.2814 | 1.2552 | 1.3612 | 1.0495 | 1.2285 | 0.7919 | 2.0221 | 1.5852 | 1.4900 | 1.4657 |
| 461B · 第 16,000 步 | 537B | 1.2869 | 1.2608 | 1.3665 | 1.0531 | 1.2347 | 0.7974 | 2.0298 | 1.5886 | 1.4952 | 1.4730 |
| 461B · 第 14,000 步 | 470B | 1.2951 | 1.2689 | 1.3752 | 1.0607 | 1.2423 | 0.8056 | 2.0425 | 1.5957 | 1.5043 | 1.4803 |
| 461B · 第 8,000 步 | 268B | 1.3360 | 1.3106 | 1.4146 | 1.0916 | 1.2852 | 0.8455 | 2.0826 | 1.6329 | 1.5496 | 1.5238 |
| 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） |
| 59B v1 · 第 50,000 步 | 1.68T | 1.3548 | 1.3275 | 1.4332 | 1.1166 | 1.2960 | 0.8539 | 2.1103 | 1.6456 | 1.5768 | 1.5539 |
| 59B v1 · 第 40,000 步 | 1.34T | 1.3808 | 1.3545 | 1.4577 | 1.1377 | 1.3244 | 0.8783 | 2.1364 | 1.6645 | 1.6052 | 1.5800 |
| 59B v1 · 第 30,000 步 | 1.01T | 1.4086 | 1.3823 | 1.4850 | 1.1611 | 1.3516 | 0.9079 | 2.1655 | 1.6884 | 1.6355 | 1.6108 |
| 59B v1 · 第 24,000 步 | 805B | 1.4276 | 1.4021 | 1.5034 | 1.1759 | 1.3724 | 0.9235 | 2.1893 | 1.7027 | 1.6569 | 1.6299 |
| 59B v1 · 第 20,000 步 | 671B | 1.4450 | 1.4197 | 1.5210 | 1.1880 | 1.3920 | 0.9408 | 2.2120 | 1.7201 | 1.6731 | 1.6479 |
| 59B v1 · 第 10,000 步 | 336B | 1.4847 | 1.4602 | 1.5584 | 1.2199 | 1.4329 | 0.9787 | 2.2488 | 1.7519 | 1.7179 | 1.6927 |

**〔视图：bpb〕**

### 同步数对照 · overall_tsqw · 8K · bpb

每行一个 59B v2 的测点。461B 和 59B v1 取同一步数的数值；那一步没有测点时，用相邻两个测点线性插值（带 ≈，灰色），两端之外不外推（“-”）。Δ = 59B v2 减去对方，负数 = 59B v2 更好。最后一列 = 59B v1 要训练到第几步才达到 59B v2 这一步的数值（插值）。

| 59B v2 测点 | token | 59B v2 | 461B | Δ | 59B v1 | Δ | 相当于 59B v1 的步数 |
|---|---|---|---|---|---|---|---|
| 第 25,000 步 | 839B | 0.5364 | ≈0.4934 | +0.0430 | ≈0.5548 | -0.0183 | ≈41,200 |
| 第 20,000 步 | 671B | 0.5407 | 0.4969 | +0.0437 | 0.5627 | -0.0221 | ≈37,300 |
| 第 15,000 步 | 503B | 0.5465 | ≈0.5026 | +0.0439 | ≈0.5705 | -0.0239 | ≈31,900 |
| 第 14,000 步 | 470B | 0.5487 | 0.5042 | +0.0445 | ≈0.5720 | -0.0233 | ≈29,900 |
| 第 10,000 步 | 336B | 0.5568 | ≈0.5148 | +0.0419 | 0.5782 | -0.0215 | ≈23,500 |
| 第 8,000 步 | 268B | 0.5624 | 0.5202 | +0.0423 | - | - | ≈20,200 |
| 第 5,000 步 | 168B | 0.5801 | - | - | - | - | - |

### 数据表格 · 8K · bpb

各 run 已测的 checkpoint，最新的在前；59B v1 只列到图的右边界为止（更后面的见主页面的 59B val loss）。

| checkpoint | token | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 |
| 59B v2 · 第 25,000 步 | 839B | 0.5364 | 0.5313 | 0.5454 | 0.4599 | 0.5151 | 0.3199 | 0.7604 | 0.5600 | 0.6568 | 0.6167 |
| 59B v2 · 第 20,000 步 | 671B | 0.5407 | 0.5357 | 0.5493 | 0.4629 | 0.5199 | 0.3249 | 0.7644 | 0.5628 | 0.6609 | 0.6210 |
| 59B v2 · 第 15,000 步 | 503B | 0.5465 | 0.5418 | 0.5548 | 0.4681 | 0.5265 | 0.3297 | 0.7695 | 0.5678 | 0.6671 | 0.6273 |
| 59B v2 · 第 14,000 步 | 470B | 0.5487 | 0.5438 | 0.5576 | 0.4695 | 0.5282 | 0.3314 | 0.7779 | 0.5690 | 0.6696 | 0.6294 |
| 59B v2 · 第 10,000 步 | 336B | 0.5568 | 0.5522 | 0.5646 | 0.4763 | 0.5369 | 0.3393 | 0.7813 | 0.5752 | 0.6788 | 0.6380 |
| 59B v2 · 第 8,000 步 | 268B | 0.5624 | 0.5580 | 0.5698 | 0.4812 | 0.5427 | 0.3442 | 0.7859 | 0.5791 | 0.6857 | 0.6445 |
| 59B v2 · 第 5,000 步 | 168B | 0.5801 | 0.5767 | 0.5863 | 0.4943 | 0.5633 | 0.3609 | 0.8022 | 0.5931 | 0.7038 | 0.6625 |
| 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B |
| 461B · 第 46,000 步 | 1.54T | 0.4847 | 0.4786 | 0.4969 | 0.4144 | 0.4627 | 0.2778 | 0.7077 | 0.5229 | 0.5956 | 0.5581 |
| 461B · 第 44,000 步 | 1.48T | 0.4852 | 0.4792 | 0.4971 | 0.4148 | 0.4634 | 0.2771 | 0.7083 | 0.5224 | 0.5967 | 0.5588 |
| 461B · 第 42,000 步 | 1.41T | 0.4858 | 0.4799 | 0.4978 | 0.4153 | 0.4639 | 0.2782 | 0.7089 | 0.5232 | 0.5974 | 0.5592 |
| 461B · 第 40,000 步 | 1.34T | 0.4865 | 0.4806 | 0.4984 | 0.4156 | 0.4645 | 0.2783 | 0.7100 | 0.5232 | 0.5988 | 0.5605 |
| 461B · 第 38,000 步 | 1.28T | 0.4870 | 0.4811 | 0.4987 | 0.4162 | 0.4652 | 0.2788 | 0.7095 | 0.5239 | 0.5988 | 0.5609 |
| 461B · 第 36,000 步 | 1.21T | 0.4884 | 0.4824 | 0.5002 | 0.4174 | 0.4664 | 0.2804 | 0.7117 | 0.5250 | 0.6004 | 0.5621 |
| 461B · 第 34,000 步 | 1.14T | 0.4888 | 0.4829 | 0.5007 | 0.4173 | 0.4671 | 0.2807 | 0.7129 | 0.5251 | 0.6010 | 0.5624 |
| 461B · 第 32,000 步 | 1.07T | 0.4900 | 0.4840 | 0.5021 | 0.4184 | 0.4681 | 0.2820 | 0.7160 | 0.5260 | 0.6021 | 0.5638 |
| 461B · 第 30,000 步 | 1.01T | 0.4903 | 0.4844 | 0.5021 | 0.4192 | 0.4684 | 0.2820 | 0.7134 | 0.5268 | 0.6025 | 0.5640 |
| 461B · 第 28,000 步 | 940B | 0.4913 | 0.4854 | 0.5029 | 0.4197 | 0.4695 | 0.2830 | 0.7150 | 0.5266 | 0.6037 | 0.5657 |
| 461B · 第 26,000 步 | 872B | 0.4931 | 0.4873 | 0.5046 | 0.4212 | 0.4710 | 0.2844 | 0.7156 | 0.5281 | 0.6071 | 0.5671 |
| 461B · 第 24,000 步 | 805B | 0.4937 | 0.4879 | 0.5052 | 0.4222 | 0.4718 | 0.2850 | 0.7163 | 0.5290 | 0.6067 | 0.5681 |
| 461B · 第 22,000 步 | 738B | 0.4951 | 0.4892 | 0.5067 | 0.4233 | 0.4727 | 0.2861 | 0.7197 | 0.5295 | 0.6090 | 0.5692 |
| 461B · 第 20,000 步 | 671B | 0.4969 | 0.4910 | 0.5086 | 0.4245 | 0.4747 | 0.2883 | 0.7224 | 0.5308 | 0.6105 | 0.5715 |
| 461B · 第 18,000 步 | 604B | 0.4989 | 0.4932 | 0.5099 | 0.4266 | 0.4770 | 0.2895 | 0.7210 | 0.5321 | 0.6132 | 0.5738 |
| 461B · 第 16,000 步 | 537B | 0.5010 | 0.4954 | 0.5119 | 0.4281 | 0.4794 | 0.2915 | 0.7238 | 0.5333 | 0.6153 | 0.5766 |
| 461B · 第 14,000 步 | 470B | 0.5042 | 0.4986 | 0.5152 | 0.4312 | 0.4824 | 0.2945 | 0.7283 | 0.5356 | 0.6191 | 0.5795 |
| 461B · 第 8,000 步 | 268B | 0.5202 | 0.5150 | 0.5301 | 0.4438 | 0.4990 | 0.3091 | 0.7426 | 0.5481 | 0.6377 | 0.5965 |
| 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） |
| 59B v1 · 第 50,000 步 | 1.68T | 0.5276 | 0.5216 | 0.5372 | 0.4539 | 0.5032 | 0.3121 | 0.7525 | 0.5524 | 0.6489 | 0.6083 |
| 59B v1 · 第 40,000 步 | 1.34T | 0.5377 | 0.5322 | 0.5465 | 0.4625 | 0.5142 | 0.3211 | 0.7618 | 0.5587 | 0.6606 | 0.6185 |
| 59B v1 · 第 30,000 步 | 1.01T | 0.5486 | 0.5431 | 0.5568 | 0.4720 | 0.5248 | 0.3319 | 0.7722 | 0.5667 | 0.6731 | 0.6306 |
| 59B v1 · 第 24,000 步 | 805B | 0.5560 | 0.5509 | 0.5638 | 0.4780 | 0.5329 | 0.3376 | 0.7806 | 0.5715 | 0.6819 | 0.6380 |
| 59B v1 · 第 20,000 步 | 671B | 0.5627 | 0.5578 | 0.5703 | 0.4829 | 0.5405 | 0.3439 | 0.7888 | 0.5774 | 0.6885 | 0.6451 |
| 59B v1 · 第 10,000 步 | 336B | 0.5782 | 0.5737 | 0.5845 | 0.4959 | 0.5564 | 0.3577 | 0.8019 | 0.5881 | 0.7070 | 0.6626 |

**〔窗口：32K〕**

**〔视图：val_loss〕**

### 同步数对照 · overall_tsqw · 32K · val_loss

每行一个 59B v2 的测点。461B 和 59B v1 取同一步数的数值；那一步没有测点时，用相邻两个测点线性插值（带 ≈，灰色），两端之外不外推（“-”）。Δ = 59B v2 减去对方，负数 = 59B v2 更好。最后一列 = 59B v1 要训练到第几步才达到 59B v2 这一步的数值（插值）。

| 59B v2 测点 | token | 59B v2 | 461B | Δ | 59B v1 | Δ | 相当于 59B v1 的步数 |
|---|---|---|---|---|---|---|---|
| 第 25,000 步 | 839B | 1.3511 | ≈1.2421 | +0.1090 | ≈1.3971 | -0.0459 | ≈41,100 |
| 第 20,000 步 | 671B | 1.3620 | 1.2511 | +0.1109 | 1.4171 | -0.0552 | ≈37,100 |
| 第 15,000 步 | 503B | 1.3767 | ≈1.2654 | +0.1114 | ≈1.4369 | -0.0602 | ≈31,700 |
| 第 14,000 步 | 470B | 1.3825 | 1.2694 | +0.1132 | ≈1.4408 | -0.0583 | ≈29,700 |
| 第 10,000 步 | 336B | 1.4027 | ≈1.2963 | +0.1064 | 1.4566 | -0.0539 | ≈23,400 |
| 第 8,000 步 | 268B | 1.4172 | 1.3098 | +0.1074 | - | - | ≈20,000 |
| 第 5,000 步 | 168B | 1.4622 | - | - | - | - | - |

### 数据表格 · 32K · val_loss

各 run 已测的 checkpoint，最新的在前；59B v1 只列到图的右边界为止（更后面的见主页面的 59B val loss）。

| checkpoint | token | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 |
| 59B v2 · 第 25,000 步 | 839B | 1.3511 | 1.3265 | 1.4365 | 1.0856 | 1.3025 | 0.8752 | 2.1235 | 1.6665 | 1.5658 | 1.5166 |
| 59B v2 · 第 20,000 步 | 671B | 1.3620 | 1.3376 | 1.4470 | 1.0932 | 1.3149 | 0.8888 | 2.1349 | 1.6749 | 1.5754 | 1.5276 |
| 59B v2 · 第 15,000 步 | 503B | 1.3767 | 1.3528 | 1.4614 | 1.1053 | 1.3313 | 0.9021 | 2.1497 | 1.6898 | 1.5901 | 1.5433 |
| 59B v2 · 第 14,000 步 | 470B | 1.3825 | 1.3578 | 1.4696 | 1.1088 | 1.3358 | 0.9067 | 2.1770 | 1.6934 | 1.5961 | 1.5484 |
| 59B v2 · 第 10,000 步 | 336B | 1.4027 | 1.3790 | 1.4872 | 1.1245 | 1.3581 | 0.9282 | 2.1823 | 1.7120 | 1.6183 | 1.5705 |
| 59B v2 · 第 8,000 步 | 268B | 1.4172 | 1.3938 | 1.5007 | 1.1367 | 1.3731 | 0.9417 | 2.1948 | 1.7235 | 1.6346 | 1.5870 |
| 59B v2 · 第 5,000 步 | 168B | 1.4622 | 1.4408 | 1.5441 | 1.1681 | 1.4261 | 0.9873 | 2.2403 | 1.7651 | 1.6779 | 1.6322 |
| 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B |
| 461B · 第 46,000 步 | 1.54T | 1.2203 | 1.1941 | 1.3095 | 0.9772 | 1.1686 | 0.7599 | 1.9752 | 1.5563 | 1.4198 | 1.3714 |
| 461B · 第 44,000 步 | 1.48T | 1.2215 | 1.1956 | 1.3101 | 0.9783 | 1.1704 | 0.7582 | 1.9768 | 1.5547 | 1.4224 | 1.3726 |
| 461B · 第 42,000 步 | 1.41T | 1.2231 | 1.1972 | 1.3120 | 0.9791 | 1.1717 | 0.7612 | 1.9791 | 1.5571 | 1.4240 | 1.3736 |
| 461B · 第 40,000 步 | 1.34T | 1.2249 | 1.1989 | 1.3135 | 0.9800 | 1.1732 | 0.7613 | 1.9819 | 1.5571 | 1.4272 | 1.3771 |
| 461B · 第 38,000 步 | 1.28T | 1.2259 | 1.2001 | 1.3143 | 0.9816 | 1.1749 | 0.7628 | 1.9804 | 1.5591 | 1.4271 | 1.3778 |
| 461B · 第 36,000 步 | 1.21T | 1.2295 | 1.2034 | 1.3183 | 0.9843 | 1.1778 | 0.7672 | 1.9870 | 1.5623 | 1.4311 | 1.3810 |
| 461B · 第 34,000 步 | 1.14T | 1.2306 | 1.2047 | 1.3195 | 0.9842 | 1.1795 | 0.7679 | 1.9900 | 1.5627 | 1.4325 | 1.3817 |
| 461B · 第 32,000 步 | 1.07T | 1.2338 | 1.2075 | 1.3237 | 0.9866 | 1.1821 | 0.7715 | 2.0013 | 1.5655 | 1.4351 | 1.3846 |
| 461B · 第 30,000 步 | 1.01T | 1.2342 | 1.2083 | 1.3231 | 0.9883 | 1.1830 | 0.7714 | 1.9918 | 1.5678 | 1.4361 | 1.3856 |
| 461B · 第 28,000 步 | 940B | 1.2368 | 1.2109 | 1.3254 | 0.9896 | 1.1857 | 0.7743 | 1.9964 | 1.5672 | 1.4390 | 1.3898 |
| 461B · 第 26,000 步 | 872B | 1.2414 | 1.2157 | 1.3295 | 0.9930 | 1.1895 | 0.7781 | 1.9975 | 1.5716 | 1.4469 | 1.3931 |
| 461B · 第 24,000 步 | 805B | 1.2429 | 1.2171 | 1.3311 | 0.9954 | 1.1916 | 0.7797 | 1.9992 | 1.5744 | 1.4461 | 1.3955 |
| 461B · 第 22,000 步 | 738B | 1.2464 | 1.2203 | 1.3353 | 0.9981 | 1.1937 | 0.7827 | 2.0094 | 1.5759 | 1.4516 | 1.3990 |
| 461B · 第 20,000 步 | 671B | 1.2511 | 1.2250 | 1.3402 | 1.0012 | 1.1991 | 0.7888 | 2.0171 | 1.5797 | 1.4552 | 1.4038 |
| 461B · 第 18,000 步 | 604B | 1.2560 | 1.2305 | 1.3436 | 1.0062 | 1.2050 | 0.7919 | 2.0133 | 1.5836 | 1.4614 | 1.4093 |
| 461B · 第 16,000 步 | 537B | 1.2613 | 1.2360 | 1.3487 | 1.0096 | 1.2111 | 0.7974 | 2.0204 | 1.5870 | 1.4665 | 1.4163 |
| 461B · 第 14,000 步 | 470B | 1.2694 | 1.2439 | 1.3572 | 1.0166 | 1.2186 | 0.8056 | 2.0327 | 1.5940 | 1.4754 | 1.4236 |
| 461B · 第 8,000 步 | 268B | 1.3098 | 1.2851 | 1.3963 | 1.0469 | 1.2611 | 0.8455 | 2.0736 | 1.6312 | 1.5197 | 1.4662 |
| 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） |
| 59B v1 · 第 50,000 步 | 1.68T | 1.3285 | 1.3021 | 1.4150 | 1.0712 | 1.2723 | 0.8539 | 2.1020 | 1.6439 | 1.5468 | 1.4955 |
| 59B v1 · 第 40,000 步 | 1.34T | 1.3540 | 1.3285 | 1.4391 | 1.0916 | 1.3002 | 0.8783 | 2.1274 | 1.6628 | 1.5742 | 1.5206 |
| 59B v1 · 第 30,000 步 | 1.01T | 1.3815 | 1.3561 | 1.4661 | 1.1145 | 1.3274 | 0.9079 | 2.1565 | 1.6866 | 1.6039 | 1.5509 |
| 59B v1 · 第 24,000 步 | 805B | 1.4002 | 1.3754 | 1.4843 | 1.1285 | 1.3477 | 0.9235 | 2.1802 | 1.7009 | 1.6249 | 1.5697 |
| 59B v1 · 第 20,000 步 | 671B | 1.4171 | 1.3927 | 1.5016 | 1.1397 | 1.3672 | 0.9408 | 2.2030 | 1.7183 | 1.6407 | 1.5869 |
| 59B v1 · 第 10,000 步 | 336B | 1.4566 | 1.4330 | 1.5388 | 1.1718 | 1.4080 | 0.9787 | 2.2393 | 1.7502 | 1.6848 | 1.6311 |

**〔视图：bpb〕**

### 同步数对照 · overall_tsqw · 32K · bpb

每行一个 59B v2 的测点。461B 和 59B v1 取同一步数的数值；那一步没有测点时，用相邻两个测点线性插值（带 ≈，灰色），两端之外不外推（“-”）。Δ = 59B v2 减去对方，负数 = 59B v2 更好。最后一列 = 59B v1 要训练到第几步才达到 59B v2 这一步的数值（插值）。

| 59B v2 测点 | token | 59B v2 | 461B | Δ | 59B v1 | Δ | 相当于 59B v1 的步数 |
|---|---|---|---|---|---|---|---|
| 第 25,000 步 | 839B | 0.5259 | ≈0.4834 | +0.0425 | ≈0.5438 | -0.0179 | ≈41,200 |
| 第 20,000 步 | 671B | 0.5301 | 0.4868 | +0.0432 | 0.5516 | -0.0215 | ≈37,200 |
| 第 15,000 步 | 503B | 0.5358 | ≈0.4924 | +0.0434 | ≈0.5593 | -0.0235 | ≈31,800 |
| 第 14,000 步 | 470B | 0.5381 | 0.4940 | +0.0441 | ≈0.5609 | -0.0228 | ≈29,800 |
| 第 10,000 步 | 336B | 0.5459 | ≈0.5045 | +0.0415 | 0.5670 | -0.0211 | ≈23,500 |
| 第 8,000 步 | 268B | 0.5516 | 0.5097 | +0.0419 | - | - | ≈20,000 |
| 第 5,000 步 | 168B | 0.5691 | - | - | - | - | - |

### 数据表格 · 32K · bpb

各 run 已测的 checkpoint，最新的在前；59B v1 只列到图的右边界为止（更后面的见主页面的 59B val loss）。

| checkpoint | token | overall_tsqw | overall_tw | overall_macro | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 | 59B v2 |
| 59B v2 · 第 25,000 步 | 839B | 0.5259 | 0.5212 | 0.5380 | 0.4413 | 0.5058 | 0.3199 | 0.7572 | 0.5594 | 0.6444 | 0.5937 |
| 59B v2 · 第 20,000 步 | 671B | 0.5301 | 0.5256 | 0.5419 | 0.4444 | 0.5106 | 0.3249 | 0.7613 | 0.5622 | 0.6484 | 0.5980 |
| 59B v2 · 第 15,000 步 | 503B | 0.5358 | 0.5315 | 0.5474 | 0.4493 | 0.5170 | 0.3297 | 0.7665 | 0.5672 | 0.6544 | 0.6041 |
| 59B v2 · 第 14,000 步 | 470B | 0.5381 | 0.5335 | 0.5504 | 0.4508 | 0.5187 | 0.3314 | 0.7763 | 0.5684 | 0.6569 | 0.6061 |
| 59B v2 · 第 10,000 步 | 336B | 0.5459 | 0.5418 | 0.5571 | 0.4571 | 0.5274 | 0.3393 | 0.7781 | 0.5747 | 0.6660 | 0.6148 |
| 59B v2 · 第 8,000 步 | 268B | 0.5516 | 0.5476 | 0.5622 | 0.4621 | 0.5332 | 0.3442 | 0.7826 | 0.5785 | 0.6727 | 0.6212 |
| 59B v2 · 第 5,000 步 | 168B | 0.5691 | 0.5661 | 0.5786 | 0.4748 | 0.5538 | 0.3609 | 0.7988 | 0.5925 | 0.6905 | 0.6389 |
| 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B | 461B |
| 461B · 第 46,000 步 | 1.54T | 0.4748 | 0.4692 | 0.4900 | 0.3972 | 0.4538 | 0.2778 | 0.7043 | 0.5224 | 0.5843 | 0.5368 |
| 461B · 第 44,000 步 | 1.48T | 0.4753 | 0.4698 | 0.4902 | 0.3977 | 0.4545 | 0.2771 | 0.7049 | 0.5219 | 0.5854 | 0.5373 |
| 461B · 第 42,000 步 | 1.41T | 0.4760 | 0.4704 | 0.4909 | 0.3980 | 0.4550 | 0.2782 | 0.7057 | 0.5227 | 0.5861 | 0.5377 |
| 461B · 第 40,000 步 | 1.34T | 0.4766 | 0.4711 | 0.4915 | 0.3984 | 0.4555 | 0.2783 | 0.7067 | 0.5227 | 0.5874 | 0.5391 |
| 461B · 第 38,000 步 | 1.28T | 0.4770 | 0.4715 | 0.4918 | 0.3990 | 0.4562 | 0.2788 | 0.7062 | 0.5233 | 0.5873 | 0.5394 |
| 461B · 第 36,000 步 | 1.21T | 0.4784 | 0.4728 | 0.4933 | 0.4001 | 0.4574 | 0.2804 | 0.7085 | 0.5244 | 0.5889 | 0.5406 |
| 461B · 第 34,000 步 | 1.14T | 0.4788 | 0.4734 | 0.4937 | 0.4001 | 0.4580 | 0.2807 | 0.7096 | 0.5246 | 0.5895 | 0.5409 |
| 461B · 第 32,000 步 | 1.07T | 0.4801 | 0.4745 | 0.4953 | 0.4011 | 0.4590 | 0.2820 | 0.7136 | 0.5255 | 0.5906 | 0.5420 |
| 461B · 第 30,000 步 | 1.01T | 0.4803 | 0.4748 | 0.4951 | 0.4018 | 0.4594 | 0.2820 | 0.7102 | 0.5263 | 0.5910 | 0.5424 |
| 461B · 第 28,000 步 | 940B | 0.4813 | 0.4758 | 0.4960 | 0.4023 | 0.4604 | 0.2830 | 0.7119 | 0.5261 | 0.5922 | 0.5440 |
| 461B · 第 26,000 步 | 872B | 0.4831 | 0.4777 | 0.4975 | 0.4037 | 0.4619 | 0.2844 | 0.7123 | 0.5275 | 0.5955 | 0.5454 |
| 461B · 第 24,000 步 | 805B | 0.4836 | 0.4782 | 0.4981 | 0.4047 | 0.4627 | 0.2850 | 0.7129 | 0.5285 | 0.5951 | 0.5463 |
| 461B · 第 22,000 步 | 738B | 0.4850 | 0.4795 | 0.4997 | 0.4057 | 0.4635 | 0.2861 | 0.7165 | 0.5290 | 0.5974 | 0.5477 |
| 461B · 第 20,000 步 | 671B | 0.4868 | 0.4813 | 0.5016 | 0.4070 | 0.4656 | 0.2883 | 0.7192 | 0.5302 | 0.5989 | 0.5495 |
| 461B · 第 18,000 步 | 604B | 0.4888 | 0.4835 | 0.5029 | 0.4090 | 0.4679 | 0.2895 | 0.7179 | 0.5316 | 0.6014 | 0.5517 |
| 461B · 第 16,000 步 | 537B | 0.4909 | 0.4856 | 0.5048 | 0.4104 | 0.4703 | 0.2915 | 0.7204 | 0.5327 | 0.6035 | 0.5544 |
| 461B · 第 14,000 步 | 470B | 0.4940 | 0.4887 | 0.5080 | 0.4133 | 0.4732 | 0.2945 | 0.7248 | 0.5351 | 0.6072 | 0.5573 |
| 461B · 第 8,000 步 | 268B | 0.5097 | 0.5049 | 0.5228 | 0.4256 | 0.4897 | 0.3091 | 0.7394 | 0.5476 | 0.6254 | 0.5740 |
| 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） | 59B v1（生产 run） |
| 59B v1 · 第 50,000 步 | 1.68T | 0.5171 | 0.5116 | 0.5299 | 0.4354 | 0.4940 | 0.3121 | 0.7495 | 0.5518 | 0.6366 | 0.5854 |
| 59B v1 · 第 40,000 步 | 1.34T | 0.5270 | 0.5220 | 0.5390 | 0.4438 | 0.5049 | 0.3211 | 0.7586 | 0.5582 | 0.6478 | 0.5953 |
| 59B v1 · 第 30,000 步 | 1.01T | 0.5378 | 0.5328 | 0.5493 | 0.4531 | 0.5154 | 0.3319 | 0.7690 | 0.5662 | 0.6601 | 0.6071 |
| 59B v1 · 第 24,000 步 | 805B | 0.5450 | 0.5404 | 0.5561 | 0.4587 | 0.5233 | 0.3376 | 0.7774 | 0.5709 | 0.6687 | 0.6145 |
| 59B v1 · 第 20,000 步 | 671B | 0.5516 | 0.5472 | 0.5626 | 0.4633 | 0.5309 | 0.3439 | 0.7855 | 0.5768 | 0.6752 | 0.6212 |
| 59B v1 · 第 10,000 步 | 336B | 0.5670 | 0.5630 | 0.5767 | 0.4763 | 0.5467 | 0.3577 | 0.7985 | 0.5875 | 0.6934 | 0.6385 |

说明

- 测法和 59B val loss 页相同：每篇验证文档单独打分（doc-isolated，packed），115 个子集、9 个集合，8K 和 32K 出自同一次模型加载。三个 run 用的是同一份冻结的评测代码，数值是同一个量。
- 59B v2 的 5,000 步测点由 doc-isolate 会话的监控自动提交（checkpoint 存好就测，1 个节点约 48 分钟）；第 8,000 / 14,000 步和 461B 的全部测点来自 461B 评测流程（tmp/eval461）。
- 59B v2 和 461B 在第 448,000 步换成 phase-2 数据（59B v1 是第 58,000 步）；461B 每 2,000 步一个测点。
- ≈ = 相邻两个测点之间的线性插值。loss 曲线是下凸的，插值会略高于真实值，只用来看量级。

## 附录 A：核心 6 组的绝对 loss（doc-isolated，8K 窗口）

Boxiang ladder 的主线：AdamW / Muon / MuonH 三个 CE 优化器，和 MuonH 上 α 0.7 / 0.8 / 0.9 的 KD（teacher MiMo-V2.6-Pro-RL，tail = B64，ArchScale 老 LR，650B 数据，无文档 mask）。KD 的 CE 对照 = OPT_MUONH（同 recipe，α = 0）。`·` = 还没有结果。

| rung | Change ID | 优化器 | loss | α | val_v2 | uncheatable | codefresh | v3small | private_internal | pile_test | pile_10k | overall_tw | overall_macro | overall_tsqw |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| q0 | `BASE` | AdamW | CE | — | 1.8226 | 2.2790 | 1.8133 | 3.0675 | 2.4251 | 2.4808 | 2.5078 | 2.2519 | 2.3147 | 2.2608 |
| q0 | `OPT_MUON` | Muon | CE | — | 1.7752 | 2.2147 | 1.7287 | 3.0110 | 2.3683 | 2.4264 | 2.4512 | 2.1907 | 2.2541 | 2.2001 |
| q0 | `OPT_MUONH` | MuonH | CE | — | 1.7580 | 2.1961 | 1.7185 | 2.9948 | 2.3556 | 2.4071 | 2.4307 | 2.1728 | 2.2383 | 2.1829 |
| q0 | `KD_MUONH_A0P7` | MuonH | KD | 0.7 | 1.7318 | 2.1513 | 1.6751 | 2.9596 | 2.3262 | 2.3720 | 2.3956 | 2.1333 | 2.2027 | 2.1453 |
| q0 | `KD_MUONH_A0P8` | MuonH | KD | 0.8 | 1.7307 | 2.1493 | 1.6734 | 2.9605 | 2.3252 | 2.3722 | 2.3960 | 2.1320 | 2.2019 | 2.1444 |
| q0 | `KD_MUONH_A0P9` | MuonH | KD | 0.9 | 1.7297 | 2.1480 | 1.6726 | 2.9620 | 2.3260 | 2.3725 | 2.3963 | 2.1313 | 2.2018 | 2.1439 |
| q1 | `BASE` | AdamW | CE | — | 1.5718 | 1.9481 | 1.4556 | 2.7475 | 2.1421 | 2.1739 | 2.1869 | 1.9353 | 2.0065 | 1.9479 |
| q1 | `OPT_MUON` | Muon | CE | — | 1.5510 | 1.9173 | 1.4205 | 2.7181 | 2.1182 | 2.1481 | 2.1591 | 1.9067 | 1.9789 | 1.9198 |
| q1 | `OPT_MUONH` | MuonH | CE | — | 1.5419 | 1.9065 | 1.4132 | 2.7055 | 2.1127 | 2.1354 | 2.1471 | 1.8960 | 1.9692 | 1.9094 |
| q1 | `KD_MUONH_A0P7` | MuonH | KD | 0.7 | 1.5117 | 1.8544 | 1.3693 | 2.6677 | 2.0809 | 2.0967 | 2.1069 | 1.8512 | 1.9301 | 1.8674 |
| q1 | `KD_MUONH_A0P8` | MuonH | KD | 0.8 | 1.5118 | 1.8550 | 1.3657 | 2.6699 | 2.0822 | 2.0973 | 2.1071 | 1.8514 | 1.9303 | 1.8675 |
| q1 | `KD_MUONH_A0P9` | MuonH | KD | 0.9 | 1.5107 | 1.8514 | 1.3655 | 2.6691 | 2.0792 | 2.0984 | 2.1069 | 1.8497 | 1.9291 | 1.8662 |
| q2 | `BASE` | AdamW | CE | — | 1.4361 | 1.7530 | 1.2677 | 2.5579 | 1.9877 | 2.0021 | 1.9985 | 1.7546 | 1.8341 | 1.7709 |
| q2 | `OPT_MUON` | Muon | CE | — | 1.4197 | 1.7305 | 1.2429 | 2.5357 | 1.9700 | 1.9790 | 1.9761 | 1.7326 | 1.8130 | 1.7491 |
| q2 | `OPT_MUONH` | MuonH | CE | — | 1.4141 | 1.7269 | 1.2432 | 2.5312 | 1.9718 | 1.9730 | 1.9707 | 1.7285 | 1.8100 | 1.7453 |
| q2 | `KD_MUONH_A0P7` | MuonH | KD | 0.7 | 1.3833 | 1.6734 | 1.1944 | 2.4910 | 1.9410 | 1.9313 | 1.9285 | 1.6816 | 1.7690 | 1.7012 |
| q2 | `KD_MUONH_A0P8` | MuonH | KD | 0.8 | 1.3827 | 1.6703 | 1.1930 | 2.4913 | 1.9395 | 1.9314 | 1.9288 | 1.6799 | 1.7680 | 1.7000 |
| q2 | `KD_MUONH_A0P9` | MuonH | KD | 0.9 | 1.3832 | 1.6695 | 1.1914 | 2.4922 | 1.9403 | 1.9326 | 1.9291 | 1.6797 | 1.7682 | 1.7000 |
| q3 | `BASE` | AdamW | CE | — | 1.3442 | 1.6196 | 1.1449 | 2.4307 | 1.8853 | 1.8811 | 1.8703 | 1.6308 | 1.7176 | 1.6502 |
| q3 | `OPT_MUON` | Muon | CE | — | 1.3319 | 1.6014 | 1.1287 | 2.4141 | 1.8735 | 1.8644 | 1.8520 | 1.6139 | 1.7023 | 1.6339 |
| q3 | `OPT_MUONH` | MuonH | CE | — | 1.3266 | 1.6025 | 1.1307 | 2.4079 | 1.8766 | 1.8568 | 1.8467 | 1.6120 | 1.7002 | 1.6314 |
| q3 | `KD_MUONH_A0P7` | MuonH | KD | 0.7 | 1.2924 | 1.5429 | 1.0765 | 2.3654 | 1.8386 | 1.8125 | 1.8010 | 1.5604 | 1.6547 | 1.5829 |
| q3 | `KD_MUONH_A0P8` | MuonH | KD | 0.8 | 1.2919 | 1.5421 | 1.0750 | 2.3661 | 1.8402 | 1.8114 | 1.8004 | 1.5595 | 1.6545 | 1.5822 |
| q3 | `KD_MUONH_A0P9` | MuonH | KD | 0.9 | 1.2926 | 1.5411 | 1.0749 | 2.3688 | 1.8413 | 1.8137 | 1.8021 | 1.5598 | 1.6554 | 1.5829 |
| q4 | `BASE` | AdamW | CE | — | 1.2818 | 1.5284 | 1.0675 | 2.3398 | 1.8144 | 1.7966 | 1.7794 | 1.5462 | 1.6381 | 1.5678 |
| q4 | `OPT_MUON` | Muon | CE | — | 1.2709 | 1.5137 | 1.0527 | 2.3254 | 1.8040 | 1.7820 | 1.7641 | 1.5320 | 1.6248 | 1.5538 |
| q4 | `OPT_MUONH` | MuonH | CE | — | 1.2660 | 1.5182 | 1.0566 | 2.3209 | 1.8120 | 1.7776 | 1.7613 | 1.5329 | 1.6252 | 1.5540 |
| q4 | `KD_MUONH_A0P7` | MuonH | KD | 0.7 | 1.2300 | 1.4559 | 1.0023 | 2.2788 | 1.7741 | 1.7305 | 1.7137 | 1.4790 | 1.5786 | 1.5035 |
| q4 | `KD_MUONH_A0P8` | MuonH | KD | 0.8 | 1.2288 | 1.4550 | 0.9996 | 2.2779 | 1.7729 | 1.7288 | 1.7127 | 1.4777 | 1.5772 | 1.5022 |
| q4 | `KD_MUONH_A0P9` | MuonH | KD | 0.9 | 1.2298 | 1.4541 | 0.9982 | 2.2815 | 1.7750 | 1.7315 | 1.7147 | 1.4781 | 1.5784 | 1.5029 |
| q5 | `BASE` | AdamW | CE | — | 1.2335 | 1.4621 | 1.0061 | 2.2686 | 1.7616 | 1.7306 | 1.7107 | 1.4826 | 1.5771 | 1.5052 |

模型大小（MoE，每层 128 个 expert 选 8 个）：

| rung | 层数 × hidden | 激活参数（不含 embedding） | 总参数（含 embedding） | 主线训练 token（TPP 200） |
|---|---|---:|---:|---:|
| q0 | 12 × 512 | 48M | 0.63B | 9.6B |
| q1 | 18 × 768 | 154M | 1.82B | 30.8B |
| q2 | 24 × 1024 | 356M | 4.06B | 71.1B |
| q3 | 30 × 1280 | 683M | 7.71B | 136.6B |
| q4 | 36 × 1536 | 1.17B | 13.1B | 233.6B |
| q5 | 42 × 1792 | 1.84B | 20.6B | 368.0B |
| q6 | 48 × 2048 | 2.73B | — | — |

## 附录 B：全部 checkpoint 的 overall_tsqw（doc-isolated）

`trichord/dense_pretrain_result` 里的全部 380 个 Change ID。后缀约定：`_S2` / `_S3` = 第 2、3 个 seed（无后缀 = seed 1）；`_W32K` = 同一 checkpoint 按 32K 窗口评（无后缀 = 8K 窗口）；`_PP32K` = 80B pack plan、32K 训练的新数据管线；`_IT4577` 等 = 改了训练步数（LR 格子）。Change ID 的含义以正文各节的说明为准。

| Change ID | q0 | q1 | q2 | q3 | q4 | q5 | q6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `BASE` | 2.2608 | 1.9479 | 1.7709 | 1.6502 | 1.5678 | 1.5052 |  |
| `BASE_DSV3_ONETREE` | 2.2614 | 1.9533 | 1.7731 |  |  |  |  |
| `BASE_DSV3_ONETREE_LR0P5X` | 2.2755 |  |  |  |  |  |  |
| `BASE_DSV3_ONETREE_LR2X` | 2.2630 |  |  |  |  |  |  |
| `BASE_DSV3_ONETREE_S2` | 2.2615 |  |  |  |  |  |  |
| `BASE_DSV3_ONETREE_S3` | 2.2569 |  |  |  |  |  |  |
| `BASE_LR0P5X` |  | 1.9557 | 1.7746 |  |  |  |  |
| `BASE_LR2X` |  | 1.9520 | 1.7780 |  |  |  |  |
| `BASE_S2` | 2.2578 | 1.9557 |  |  |  |  |  |
| `BASE_S3` | 2.2650 | 1.9486 |  |  |  |  |  |
| `KD_MUONH_A0P7` | 2.1453 | 1.8674 | 1.7012 | 1.5829 | 1.5035 |  |  |
| `KD_MUONH_A0P8` | 2.1444 | 1.8675 | 1.7000 | 1.5822 | 1.5022 |  |  |
| `KD_MUONH_A0P8_B128` | 2.1433 | 1.8656 | 1.6997 |  |  |  |  |
| `KD_MUONH_A0P8_B64Y` | 2.1443 | 1.8658 | 1.7003 |  |  |  |  |
| `KD_MUONH_A0P8_DD64` | 2.1439 | 1.8676 | 1.7016 |  |  |  |  |
| `KD_MUONH_A0P8_DROP64` | 2.1421 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S128` | 2.1418 | 1.8634 | 1.6966 | 1.5785 |  |  |  |
| `KD_MUONH_A0P8_S128Y` |  |  |  | 1.5788 |  |  |  |
| `KD_MUONH_A0P8_S64` | 2.1420 | 1.8622 | 1.6960 | 1.5788 |  |  |  |
| `KD_MUONH_A0P8_S64Y` | 2.1383 | 1.8628 | 1.6969 | 1.5786 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT` | 2.1335 | 1.8500 | 1.6783 | 1.5641 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_DOCMASK` | 2.1241 | 1.8365 | 1.6689 | 1.5534 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_DOCMASK_S2` | 2.1215 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_DOCMASK_S3` | 2.1220 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_DOCMASK_W32K` | 2.3985 | 2.0606 | 2.0691 | 1.9835 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_DOCMASK_W32K_S2` | 2.3046 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_DOCMASK_W32K_S3` | 2.3450 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_MIMO25_PP32K` | 2.1274 | 1.8428 | 1.6760 | 1.5590 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_MIMO25_PP32K_S2` | 2.1294 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_MIMO25_PP32K_S3` | 2.1320 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_MIMO25_PP32K_W32K` | 2.1040 | 1.8174 | 1.6507 | 1.5341 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_MIMO25_PP32K_W32K_S2` | 2.1058 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_MIMO25_PP32K_W32K_S3` | 2.1093 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_PP32K` | 2.1302 | 1.8456 | 1.6763 | 1.5612 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_PP32K_S2` | 2.1326 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_PP32K_S3` | 2.1326 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_PP32K_W32K` | 2.1068 | 1.8203 | 1.6508 | 1.5361 |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_PP32K_W32K_S2` | 2.1085 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_PP32K_W32K_S3` | 2.1097 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_S2` | 2.1372 |  |  |  |  |  |  |
| `KD_MUONH_A0P8_S64Y_FIT_S3` | 2.1396 |  |  |  |  |  |  |
| `KD_MUONH_A0P9` | 2.1439 | 1.8662 | 1.7000 | 1.5829 | 1.5029 |  |  |
| `KD_MUONH_FIT_A0P8_S128Y_TCS_MIMO25` | 2.1306 | 1.8452 | 1.6794 |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S128Y_TCS_MIMO25_S2` | 2.1262 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S128Y_TCS_MIMO25_S3` | 2.1325 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S128Y_TCS_MIMO26` | 2.1323 | 1.8479 | 1.6811 |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S128Y_TCS_MIMO26_S2` | 2.1288 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S128Y_TCS_MIMO26_S3` | 2.1359 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64Y_TCS_MIMO25` | 2.1309 | 1.8455 | 1.6782 | 1.6132 |  |  |  |
| `KD_MUONH_FIT_A0P8_S64Y_TCS_MIMO25_S2` | 2.1263 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64Y_TCS_MIMO25_S3` | 2.1312 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64Y_TCS_MIMO26` | 2.1338 | 1.8483 | 1.6802 | 1.6127 |  |  |  |
| `KD_MUONH_FIT_A0P8_S64Y_TCS_MIMO26_S2` | 2.1289 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64Y_TCS_MIMO26_S3` | 2.1342 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64_TCS_MIMO25` | 2.1324 | 1.8443 | 1.6775 | 1.6120 |  |  |  |
| `KD_MUONH_FIT_A0P8_S64_TCS_MIMO25_S2` | 2.1256 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64_TCS_MIMO25_S3` | 2.1321 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64_TCS_MIMO26` | 2.1328 | 1.8488 | 1.6805 | 1.6111 |  |  |  |
| `KD_MUONH_FIT_A0P8_S64_TCS_MIMO26_S2` | 2.1297 |  |  |  |  |  |  |
| `KD_MUONH_FIT_A0P8_S64_TCS_MIMO26_S3` | 2.1325 |  |  |  |  |  |  |
| `MUONH_FIT` | 2.1779 | 1.8984 | 1.7280 | 1.6151 |  |  |  |
| `MUONH_FIT_DSV3` | 2.1801 | 1.8960 | 1.7298 | 1.6168 |  |  |  |
| `MUONH_FIT_DSV3_BIASONLY` | 2.1775 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_LR0P7X` | 2.1936 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_LR1P4X` | 2.1880 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_NE_1EM4` | 2.1787 | 1.8952 |  |  |  |  |  |
| `MUONH_FIT_DSV3_NE_1EM5` | 2.1784 | 1.8950 | 1.7260 |  |  |  |  |
| `MUONH_FIT_DSV3_NE_1EM5_S2` | 2.1832 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_NE_1EM5_S3` | 2.1789 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_RT0P19` | 2.1864 | 1.9034 |  |  |  |  |  |
| `MUONH_FIT_DSV3_RT0P19_S2` | 2.1872 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_RT0P19_S3` | 2.1888 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_RT0P5` | 2.1809 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_RT2` | 2.1840 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_RTADAMW_RT0P19` | 2.1832 | 1.9004 |  |  |  |  |  |
| `MUONH_FIT_DSV3_RTADAMW_RT0P19_S2` | 2.1861 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_RTADAMW_RT0P19_S3` | 2.1862 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_RTMUONH` | 2.1807 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_S2` | 2.1839 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_S3` | 2.1832 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWA` | 2.1735 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWA_S2` | 2.1718 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWA_S3` | 2.1757 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS` | 2.1658 | 1.8897 | 1.7216 | 1.6073 | 1.5263 |  |  |
| `MUONH_FIT_DSV3_SWS_AUX1EM3` | 2.1756 | 1.9024 | 1.7331 | 1.6199 |  |  |  |
| `MUONH_FIT_DSV3_SWS_AUXBATCH` | 2.1665 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_BIASONLY` | 2.1682 | 1.8887 | 1.7219 | 1.6025 |  |  |  |
| `MUONH_FIT_DSV3_SWS_BIASONLY_S2` | 2.1657 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_BIASONLY_S3` | 2.1639 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_DENSE1` |  | 1.8842 | 1.7156 |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_DENSE2` |  | 1.8858 | 1.7185 | 1.6039 |  |  |  |
| `MUONH_FIT_DSV3_SWS_GAMMA1EM2` | 2.1682 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_GAMMA1EM4` | 2.1676 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM3` |  | 1.8917 |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM4` |  |  |  | 1.6054 |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_BATCH` | 2.1693 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_DENSE1` |  | 1.8791 |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_DENSE2` |  | 1.8871 | 1.7148 |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_GAMMA1EM4` | 2.1670 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_NOBIAS` |  |  | 1.7147 | 1.6010 |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_NOBIAS_DENSE2` |  | 1.8805 | 1.7121 |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_NOBIAS_FREQ` | 2.1650 | 1.8897 |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_S2` | 2.1677 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_1EM5_S3` | 2.1635 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NE_4EM4` |  | 1.8896 |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NOBAL` | 2.1626 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_NOBIAS` | 2.1618 | 1.8884 | 1.7168 | 1.6060 |  |  |  |
| `MUONH_FIT_DSV3_SWS_RS2P5` | 2.1700 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_RT0P19` | 2.1741 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_RT0P5` | 2.1681 | 1.8876 | 1.7308 | 1.6084 |  |  |  |
| `MUONH_FIT_DSV3_SWS_RT2` | 2.1711 | 1.8931 | 1.7240 | 1.6108 |  |  |  |
| `MUONH_FIT_DSV3_SWS_RTADAMW_RT0P19` | 2.1699 | 1.8957 |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_RTMUONH` | 2.1908 | 1.8856 | 1.7233 | 1.6099 |  |  |  |
| `MUONH_FIT_DSV3_SWS_RTMUONH_S2` | 2.1703 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_RTMUONH_S3` | 2.1659 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_S2` | 2.1720 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_S3` | 2.1622 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_SHARED` | 2.1436 |  |  |  |  |  |  |
| `MUONH_FIT_DSV3_SWS_SHARED_RS2P5` | 2.1473 | 1.8629 | 1.6957 | 1.5824 |  |  |  |
| `MUONH_FIT_DSV3_SWS_ZLOSS1EM3` | 2.1951 |  |  |  |  |  |  |
| `MUONH_FIT_PP32K` | 2.1771 | 1.8951 | 1.7285 | 1.6178 |  |  |  |
| `MUONH_FIT_PP32K_S2` | 2.1751 |  |  |  |  |  |  |
| `MUONH_FIT_PP32K_S3` | 2.1757 |  |  |  |  |  |  |
| `MUONH_FIT_PP32K_W32K` | 2.1532 | 1.8694 | 1.7027 | 1.5922 |  |  |  |
| `MUONH_FIT_PP32K_W32K_S2` | 2.1508 |  |  |  |  |  |  |
| `MUONH_FIT_PP32K_W32K_S3` | 2.1521 |  |  |  |  |  |  |
| `MUONH_FIT_S16K` | 2.1783 | 1.8841 |  |  |  |  |  |
| `MUONH_FIT_S2` | 2.1825 | 1.8980 |  |  |  |  |  |
| `MUONH_FIT_S3` | 2.1799 | 1.8950 |  |  |  |  |  |
| `MUONH_FIT_SWA_ROPE` | 2.1955 | 1.8968 |  |  |  |  |  |
| `MUONH_FIT_SWA_S2` | 2.1778 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_S3` | 2.1737 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_SINK` |  |  |  | 1.6097 |  |  |  |
| `MUONH_FIT_SWA_SINK_S2` | 2.1662 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_SINK_S3` | 2.1663 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_SINK_SMOKE60_IT60` | 6.9350 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_SINK_W128` |  |  |  | 1.6034 |  |  |  |
| `MUONH_FIT_SWA_SINK_W128_SMOKE60_IT60` | 6.8516 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_SINK_W1K` |  | 1.8886 | 1.7185 |  |  |  |  |
| `MUONH_FIT_SWA_SINK_W512` |  |  |  | 1.6009 |  |  |  |
| `MUONH_FIT_SWA_SINK_W512_L32K` |  | 1.8590 |  |  |  |  |  |
| `MUONH_FIT_SWA_SINK_W512_R3` |  | 1.8809 |  |  |  |  |  |
| `MUONH_FIT_SWA_SINK_W512_S16K` | 2.1649 | 1.8714 |  |  |  |  |  |
| `MUONH_FIT_SWA_W1K_S2` | 2.1778 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_W1K_S3` | 2.1815 |  |  |  |  |  |  |
| `MUONH_FIT_SWA_W4K` |  |  |  | 1.6150 |  |  |  |
| `MUONH_LR0P5X` | 2.2534 |  |  |  |  |  |  |
| `MUONH_LR0P7X` | 2.2093 | 1.9355 | 1.7745 |  |  |  |  |
| `MUONH_LR0P7X_FLOOR10` | 2.2147 |  |  |  |  |  |  |
| `MUONH_LR0P7X_IT14685` |  |  | 1.8598 | 1.8146 |  |  |  |
| `MUONH_LR0P7X_IT4577` |  | 2.0872 | 2.0262 | 1.9878 |  |  |  |
| `MUONH_LR0P7X_IT4577_S2` |  |  | 2.0207 |  |  |  |  |
| `MUONH_LR0P7X_IT4577_S3` |  |  | 2.0209 |  |  |  |  |
| `MUONH_LR0P7X_L12H1024_IT4577` |  |  | 2.0532 |  |  |  |  |
| `MUONH_LR0P7X_L24H1536_IT4577` |  |  |  |  | 1.9608 |  |  |
| `MUONH_LR0P7X_L24H2048_IT4577` |  |  |  |  | 1.9252 |  |  |
| `MUONH_LR0P7X_L24H4096_IT4577` |  |  |  |  |  |  | 4.1875 |
| `MUONH_LR0P7X_L24H512_IT4577` | 2.1580 |  |  |  |  |  |  |
| `MUONH_LR0P7X_S2` | 2.2068 |  |  |  |  |  |  |
| `MUONH_LR0P7X_S3` | 2.2092 |  |  |  |  |  |  |
| `MUONH_LR0P7X_TPP1800` | 2.0157 |  |  |  |  |  |  |
| `MUONH_LR0P7X_TPP600` | 2.0921 |  |  |  |  |  |  |
| `MUONH_LR1P2X` | 2.1791 | 1.9018 | 1.7360 |  |  |  |  |
| `MUONH_LR1P2X_IT14685` |  |  | 1.8150 | 1.7599 |  |  |  |
| `MUONH_LR1P2X_IT4577` |  | 2.0379 | 1.9637 | 1.9138 |  |  |  |
| `MUONH_LR1P2X_IT4577_S2` |  |  | 1.9605 |  |  |  |  |
| `MUONH_LR1P2X_IT4577_S3` |  |  | 1.9603 |  |  |  |  |
| `MUONH_LR1P2X_L12H1024_IT4577` |  |  | 2.0306 |  |  |  |  |
| `MUONH_LR1P2X_L24H1536_IT4577` |  |  |  |  | 1.9068 |  |  |
| `MUONH_LR1P2X_L24H2048_IT4577` |  |  |  |  | 1.8809 |  |  |
| `MUONH_LR1P2X_L24H4096_IT4577` |  |  |  |  |  |  | 3.1291 |
| `MUONH_LR1P2X_L24H512_IT4577` | 2.0989 |  |  |  |  |  |  |
| `MUONH_LR1P2X_S2` | 2.1825 |  |  |  |  |  |  |
| `MUONH_LR1P2X_S3` | 2.1825 |  |  |  |  |  |  |
| `MUONH_LR1P2X_TPP1800` | 1.9973 |  |  |  |  |  |  |
| `MUONH_LR1P2X_TPP600` | 2.0683 |  |  |  |  |  |  |
| `MUONH_LR1P4X` | 2.1803 | 1.8966 | 1.7308 |  |  |  |  |
| `MUONH_LR1P4X_B4M_IT2289` |  | 2.0634 |  |  |  |  |  |
| `MUONH_LR1P4X_FLOOR10` | 2.2067 |  |  |  |  |  |  |
| `MUONH_LR1P4X_FLOOR10_IT4577` |  |  |  | 1.9142 |  |  |  |
| `MUONH_LR1P4X_IT14685` |  |  | 1.8077 | 1.7507 |  |  |  |
| `MUONH_LR1P4X_IT4577` |  | 2.0336 | 1.9563 | 1.9041 | 1.8763 | 1.8556 | 1.8399 |
| `MUONH_LR1P4X_IT4577_FLOOR10` |  |  |  | 1.9142 |  |  |  |
| `MUONH_LR1P4X_IT4577_S2` |  |  | 1.9531 |  |  |  |  |
| `MUONH_LR1P4X_IT4577_S3` |  |  | 1.9549 |  |  |  |  |
| `MUONH_LR1P4X_L12H1024_IT4577` |  |  | 2.0355 |  |  |  |  |
| `MUONH_LR1P4X_L24H1536_IT4577` |  |  |  |  | 1.9026 |  |  |
| `MUONH_LR1P4X_L24H2048_IT4577` |  |  |  |  | 1.8819 |  |  |
| `MUONH_LR1P4X_L24H512_IT4577` | 2.0902 |  |  |  |  |  |  |
| `MUONH_LR1P4X_L48H1024_IT4577` |  |  | 1.9138 |  |  |  |  |
| `MUONH_LR1P4X_L60H1024_IT4577` |  |  | 1.9120 |  |  |  |  |
| `MUONH_LR1P4X_L96H1024_IT4577` |  |  | 1.9125 |  |  |  |  |
| `MUONH_LR1P4X_S2` | 2.1814 |  |  |  |  |  |  |
| `MUONH_LR1P4X_S3` | 2.1853 |  |  |  |  |  |  |
| `MUONH_LR1P4X_TPP1800` | 1.9971 |  |  |  |  |  |  |
| `MUONH_LR1P4X_TPP600` | 2.0680 |  |  |  |  |  |  |
| `MUONH_LR1X_B4M_IT2289` |  | 2.0931 |  |  |  |  |  |
| `MUONH_LR1X_FLOOR10` | 2.1961 |  |  |  |  |  |  |
| `MUONH_LR1X_FLOOR10_IT4577` |  |  |  | 1.9374 |  |  |  |
| `MUONH_LR1X_IT14685` |  |  | 1.8246 | 1.7747 |  |  |  |
| `MUONH_LR1X_IT4577` |  | 2.0485 | 1.9785 | 1.9350 | 1.9097 | 1.8897 | 1.8730 |
| `MUONH_LR1X_IT4577_FLOOR10` |  |  |  | 1.9374 |  |  |  |
| `MUONH_LR1X_IT4577_S2` |  |  | 1.9773 |  |  |  |  |
| `MUONH_LR1X_IT4577_S3` |  |  | 1.9767 |  |  |  |  |
| `MUONH_LR1X_L12H1024_IT4577` |  |  | 2.0337 |  |  |  |  |
| `MUONH_LR1X_L24H1536_IT4577` |  |  |  |  | 1.9211 |  |  |
| `MUONH_LR1X_L24H2048_IT4577` |  |  |  |  | 1.8883 |  |  |
| `MUONH_LR1X_L24H4096_IT4577` |  |  |  |  |  |  | 2.4391 |
| `MUONH_LR1X_L24H512_IT4577` | 2.1129 |  |  |  |  |  |  |
| `MUONH_LR1X_L60H1024_IT4577` |  |  | 1.9614 |  |  |  |  |
| `MUONH_LR1X_TPP1800` | 2.0021 |  |  |  |  |  |  |
| `MUONH_LR1X_TPP600` | 2.0729 |  |  |  |  |  |  |
| `MUONH_LR2P8X_B4M_IT2289` |  | 2.0694 |  |  |  |  |  |
| `MUONH_LR2P8X_IT14685` |  |  |  | 1.7658 |  |  |  |
| `MUONH_LR2P8X_IT4577` |  |  |  | 1.9344 | 1.8964 | 1.8726 | 1.8502 |
| `MUONH_LR2P8X_L48H1024_IT4577` |  |  | 1.9012 |  |  |  |  |
| `MUONH_LR2P8X_L60H1024_IT4577` |  |  | 1.8843 |  |  |  |  |
| `MUONH_LR2P8X_L96H1024_IT4577` |  |  | 1.8509 |  |  |  |  |
| `MUONH_LR2X` | 2.2045 | 1.9029 | 1.7296 |  |  |  |  |
| `MUONH_LR2X_B4M_IT2289` |  | 2.0541 |  |  |  |  |  |
| `MUONH_LR2X_FLOOR10` | 2.2467 |  |  |  |  |  |  |
| `MUONH_LR2X_FLOOR10_IT4577` |  |  |  | 1.9291 |  |  |  |
| `MUONH_LR2X_IT14685` |  |  | 1.8076 | 1.7455 |  |  |  |
| `MUONH_LR2X_IT4577` |  | 2.0424 | 1.9599 | 1.9028 | 1.8733 | 1.8496 | 1.8346 |
| `MUONH_LR2X_IT4577_FLOOR10` |  |  |  | 1.9291 |  |  |  |
| `MUONH_LR2X_IT4577_S2` |  |  | 1.9579 |  |  |  |  |
| `MUONH_LR2X_IT4577_S3` |  |  | 1.9562 |  |  |  |  |
| `MUONH_LR2X_L12H1024_IT4577` |  |  | 2.0676 |  |  |  |  |
| `MUONH_LR2X_L24H1536_IT4577` |  |  |  |  | 1.9175 |  |  |
| `MUONH_LR2X_L24H2048_IT4577` |  |  |  |  | 2.3259 |  |  |
| `MUONH_LR2X_L24H512_IT4577` | 2.0907 |  |  |  |  |  |  |
| `MUONH_LR2X_L48H1024_IT4577` |  |  | 1.8949 |  |  |  |  |
| `MUONH_LR2X_L60H1024_IT4577` |  |  | 1.8842 |  |  |  |  |
| `MUONH_LR2X_L96H1024_IT4577` |  |  | 1.8695 |  |  |  |  |
| `MUONH_LR2X_S2` | 2.2022 |  |  |  |  |  |  |
| `MUONH_LR2X_S3` | 2.1969 |  |  |  |  |  |  |
| `MUONH_LR2X_TPP1800` | 1.9989 |  |  |  |  |  |  |
| `MUONH_LR2X_TPP600` | 2.0781 |  |  |  |  |  |  |
| `MUONH_LR4X_B4M_IT2289` |  | 2.1152 |  |  |  |  |  |
| `MUONH_LR4X_IT4577` |  |  |  |  | 1.9523 | 1.9154 | 1.9127 |
| `MUONH_LR4X_L48H1024_IT4577` |  |  | 1.9344 |  |  |  |  |
| `MUONH_LR4X_L60H1024_IT4577` |  |  | 1.9081 |  |  |  |  |
| `MUONH_LR4X_L96H1024_IT4577` |  |  | 1.8582 |  |  |  |  |
| `MUONH_LR5P6X_L48H1024_IT4577` |  |  | 1.9923 |  |  |  |  |
| `MUONH_LR5P6X_L96H1024_IT4577` |  |  | 1.8952 |  |  |  |  |
| `MUONH_LRSPLIT_A_IT4577` |  |  |  | 1.9357 |  |  |  |
| `MUONH_LRSPLIT_B_IT4577` |  |  |  | 1.8995 |  |  |  |
| `MUONH_LRSPLIT_C_IT4577` |  |  |  | 1.9025 |  |  |  |
| `MUONH_SPLITFC1` | 2.1821 |  |  |  |  |  |  |
| `MUONH_SWA` | 2.1796 |  |  |  |  |  |  |
| `MUON_LR0P25X` |  | 1.9492 |  |  |  |  |  |
| `MUON_LR0P5X` |  |  |  | 1.6346 |  |  |  |
| `MUON_LR0P5X_TPP1800` | 2.0134 |  |  |  |  |  |  |
| `MUON_LR1X_TPP1800` | 2.0077 |  |  |  |  |  |  |
| `MUON_LR2X` |  |  |  | 1.6429 |  |  |  |
| `OPT_MUON` | 2.2001 | 1.9198 | 1.7491 | 1.6339 | 1.5538 |  |  |
| `OPT_MUONH` | 2.1829 | 1.9094 | 1.7453 | 1.6314 | 1.5540 |  |  |
| `OPT_MUONH_S2` | 2.1846 |  |  |  |  |  |  |
| `OPT_MUONH_S3` | 2.1848 |  |  |  |  |  |  |
| `OPT_MUON_LR0P25X` | 2.2487 |  | 1.7721 |  |  |  |  |
| `OPT_MUON_LR0P25X_IT4577` |  | 2.1199 | 2.0539 | 2.0153 |  |  |  |
| `OPT_MUON_LR0P25X_TPP1800` | 2.0337 |  |  |  |  |  |  |
| `OPT_MUON_LR0P25X_TPP600` | 2.1211 |  |  |  |  |  |  |
| `OPT_MUON_LR0P5X` | 2.2159 | 1.9312 | 1.7565 |  |  |  |  |
| `OPT_MUON_LR0P5X_IT4577` |  | 2.0766 | 2.0063 | 1.9642 |  |  |  |
| `OPT_MUON_LR0P5X_TPP600` | 2.0966 |  |  |  |  |  |  |
| `OPT_MUON_LR1X_IT4577` |  | 2.0614 | 1.9883 | 1.9394 |  |  |  |
| `OPT_MUON_LR1X_TPP600` | 2.0880 |  |  |  |  |  |  |
| `OPT_MUON_LR2X` | 2.1942 | 1.9190 | 1.7544 |  |  |  |  |
| `OPT_MUON_LR2X_IT4577` |  | 2.0505 | 1.9722 | 1.9263 |  |  |  |
| `OPT_MUON_LR2X_TPP1800` | 2.0157 |  |  |  |  |  |  |
| `OPT_MUON_LR2X_TPP600` | 2.0888 |  |  |  |  |  |  |
| `OPT_MUON_LR4X` | 2.2024 | 1.9275 | 1.7698 |  |  |  |  |
| `OPT_MUON_LR4X_IT4577` |  | 2.0567 | 1.9767 | 1.9270 |  |  |  |
| `OPT_MUON_LR4X_TPP1800` | 2.0334 |  |  |  |  |  |  |
| `OPT_MUON_LR4X_TPP600` | 2.0928 |  |  |  |  |  |  |
| `OPT_MUON_S2` | 2.1986 | 1.9210 |  |  |  |  |  |
| `OPT_MUON_S3` | 2.2019 | 1.9192 |  |  |  |  |  |
| `PROD1_DPSK` | 2.1454 | 1.8567 | 1.6886 | 1.5754 | 1.4945 | 1.4315 |  |
| `PROD1_DPSK_CLAMP20` |  |  |  | 1.5756 |  |  |  |
| `PROD1_DPSK_CLAMP20_W32K` |  |  |  | 1.5466 |  |  |  |
| `PROD1_DPSK_CLAMP7` |  |  |  | 1.5760 |  |  |  |
| `PROD1_DPSK_CLAMP7_W32K` |  |  |  | 1.5470 |  |  |  |
| `PROD1_DPSK_E2X` | 2.1084 | 1.8243 | 1.6600 | 1.5514 |  |  |  |
| `PROD1_DPSK_E2X_W32K` | 2.0762 | 1.7938 | 1.6306 | 1.5229 |  |  |  |
| `PROD1_DPSK_GAUX` |  |  |  | 1.5740 |  |  |  |
| `PROD1_DPSK_GAUX_NOBIAS` |  |  |  | 1.5734 |  |  |  |
| `PROD1_DPSK_GAUX_NOBIAS_W32K` |  |  |  | 1.5445 |  |  |  |
| `PROD1_DPSK_GAUX_W32K` |  |  |  | 1.5451 |  |  |  |
| `PROD1_DPSK_KD_A0P8_S64Y_MIMO25_PP32K` | 2.1002 | 1.8114 | 1.6398 | 1.5254 |  |  |  |
| `PROD1_DPSK_KD_A0P8_S64Y_MIMO25_PP32K_S2` | 2.1035 |  |  |  |  |  |  |
| `PROD1_DPSK_KD_A0P8_S64Y_MIMO25_PP32K_S3` | 2.1040 |  |  |  |  |  |  |
| `PROD1_DPSK_KD_A0P8_S64Y_MIMO25_PP32K_W32K` | 2.0669 | 1.7805 | 1.6101 | 1.4969 |  |  |  |
| `PROD1_DPSK_KD_A0P8_S64Y_MIMO25_PP32K_W32K_S2` | 2.0706 |  |  |  |  |  |  |
| `PROD1_DPSK_KD_A0P8_S64Y_MIMO25_PP32K_W32K_S3` | 2.0712 |  |  |  |  |  |  |
| `PROD1_DPSK_LATENT2` | 2.1363 | 1.8427 | 1.6693 | 1.5567 | 1.4757 |  |  |
| `PROD1_DPSK_LATENT2_E2X` | 2.0996 | 1.8072 | 1.6429 | 1.5324 | 1.4546 |  |  |
| `PROD1_DPSK_LATENT2_E2X_BIASONLY` |  | 1.8061 | 1.6394 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_BIASONLY_W32K` |  | 1.7757 | 1.6101 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_G2P5EM4` |  | 1.8091 | 1.6422 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_G2P5EM4_W32K` |  | 1.7787 | 1.6130 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_G5EM4` |  | 1.8080 | 1.6423 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_G5EM4_W32K` |  | 1.7775 | 1.6130 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_KD_A0P8_S64Y_MIMO25_PPFULL` |  | 1.7552 | 1.5871 | 1.4751 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_KD_A0P8_S64Y_MIMO25_PPFULL_W32K` |  | 1.7252 | 1.5584 | 1.4474 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QB` |  | 1.8074 | 1.6394 | 1.5327 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBK3` |  | 1.8065 | 1.6394 | 1.5320 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBK3_W32K` |  | 1.7760 | 1.6102 | 1.5038 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBK3_WU` |  | 1.8074 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBK3_WU_W32K` |  | 1.7770 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX` |  | 1.8079 | 1.6400 | 1.5323 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_EMA5` |  | 1.8082 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_EMA5_W32K` |  | 1.7778 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_KD_A0P8_S64Y_MIMO25_PPFULL` |  | 1.7555 | 1.5858 | 1.4744 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_KD_A0P8_S64Y_MIMO25_PPFULL_W32K` |  | 1.7255 | 1.5570 | 1.4468 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RLR0P5` |  | 1.8087 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RLR0P5_W32K` |  | 1.7781 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RLR2` |  | 1.8075 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RLR2_W32K` |  | 1.7770 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RTADAMW` |  | 1.8143 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RTADAMW_W32K` |  | 1.7838 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RTMUONH` |  | 1.8093 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RTMUONH_W32K` |  | 1.7788 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RTPIN` |  | 1.8082 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_RTPIN_W32K` |  | 1.7777 |  |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QBX_W32K` |  | 1.7774 | 1.6106 | 1.5040 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_QB_W32K` |  | 1.7770 | 1.6102 | 1.5045 |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_RTADAMW` |  | 1.8127 | 1.6490 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_RTADAMW_W32K` |  | 1.7822 | 1.6196 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_RTPIN` |  | 1.8085 | 1.6418 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_RTPIN_W32K` |  | 1.7781 | 1.6126 |  |  |  |  |
| `PROD1_DPSK_LATENT2_E2X_W32K` | 2.0671 | 1.7768 | 1.6138 | 1.5042 | 1.4272 |  |  |
| `PROD1_DPSK_LATENT2_W32K` | 2.1029 | 1.8116 | 1.6394 | 1.5280 | 1.4477 |  |  |
| `PROD1_DPSK_PROPE25` | 2.1444 | 1.8573 | 1.6863 |  |  |  |  |
| `PROD1_DPSK_PROPE25G` | 2.1452 | 1.8559 | 1.6851 |  |  |  |  |
| `PROD1_DPSK_PROPE25G_W32K` | 2.1126 | 1.8248 | 1.6552 |  |  |  |  |
| `PROD1_DPSK_PROPE25_W32K` | 2.1118 | 1.8261 | 1.6563 |  |  |  |  |
| `PROD1_DPSK_RS1` |  |  |  | 1.5760 |  |  |  |
| `PROD1_DPSK_RS1_W32K` |  |  |  | 1.5469 |  |  |  |
| `PROD1_DPSK_W32K` | 2.1124 | 1.8255 | 1.6586 | 1.5465 | 1.4664 | 1.4040 |  |
| `ROUTER_NE_1EM2_SWS` | 2.2021 | 2.1458 |  |  |  |  |  |
| `ROUTER_NE_1EM3` | 2.1907 |  |  |  |  |  |  |
| `ROUTER_NE_1EM3_SWS` | 2.1748 | 1.8917 |  |  |  |  |  |
| `ROUTER_NE_1EM4` | 2.1787 |  |  |  |  |  |  |
| `ROUTER_NE_1EM4_NOBIAS` | 2.1795 |  |  |  |  |  |  |
| `ROUTER_NE_1EM4_NOBIAS_SWS` | 2.1807 |  |  |  |  |  |  |
| `ROUTER_NE_1EM4_SOFTMAX` | 2.1808 |  |  |  |  |  |  |
| `ROUTER_NE_1EM4_SWS` | 2.1679 | 1.8925 | 1.7206 | 1.6054 |  |  |  |
| `ROUTER_NE_1EM5` | 2.1784 |  |  |  |  |  |  |
| `ROUTER_NE_1EM5_BATCH_SWS` | 2.1693 | 1.8914 | 1.7186 |  |  |  |  |
| `ROUTER_NE_1EM5_GAMMA1EM4_SWS` | 2.1670 | 1.8930 |  |  |  |  |  |
| `ROUTER_NE_1EM5_NOBIAS` | 2.1715 |  |  |  |  |  |  |
| `ROUTER_NE_1EM5_NOBIAS_FREQ_SWS` | 2.1650 | 1.8897 |  |  |  |  |  |
| `ROUTER_NE_1EM5_NOBIAS_SWS` | 2.1613 | 1.8832 | 1.7147 | 1.6010 | 1.5213 |  |  |
| `ROUTER_NE_1EM5_NOBIAS_SWS_DENSE1` |  | 1.8789 | 1.7096 |  |  |  |  |
| `ROUTER_NE_1EM5_NOBIAS_SWS_DENSE2` |  | 1.8805 | 1.7121 |  |  |  |  |
| `ROUTER_NE_1EM5_RTADAMW_SWS` | 2.1707 | 1.8933 |  |  |  |  |  |
| `ROUTER_NE_1EM5_SOFTMAX` | 2.1774 |  |  |  |  |  |  |
| `ROUTER_NE_1EM5_SWS` | 2.1675 | 1.8889 | 1.7191 | 1.6019 |  |  |  |
| `ROUTER_NE_1EM5_SWS_DENSE1` |  | 1.8791 | 1.7132 |  |  |  |  |
| `ROUTER_NE_1EM5_SWS_DENSE2` |  | 1.8871 | 1.7148 |  |  |  |  |
| `ROUTER_NE_1EM6` | 2.1778 |  |  |  |  |  |  |
| `ROUTER_NE_1EM6_SWS` | 2.1686 |  |  |  |  |  |  |
| `ROUTER_NE_4EM4_SWS` | 2.1790 | 1.8896 |  |  |  |  |  |
| `SWA` | 2.1796 |  |  |  |  |  |  |
| `SWA_FIT` | 2.1746 | 1.8988 | 1.7252 | 1.6123 |  |  |  |
| `SWA_FIT_ROPE` |  | 1.8968 | 1.7285 | 1.6154 |  |  |  |
| `SWA_FIT_SINK` | 2.1691 | 1.8877 | 1.7214 |  |  |  |  |
| `SWA_FIT_SINK_W128` | 2.1807 | 1.8889 | 1.7185 |  |  |  |  |
| `SWA_FIT_SINK_W1K` | 2.1726 |  |  | 1.6045 |  |  |  |
| `SWA_FIT_SINK_W512` | 2.1707 | 1.8853 | 1.7143 |  |  |  |  |
| `SWA_FIT_SINK_W512_L32K` | 2.1430 |  |  |  |  |  |  |
| `SWA_FIT_SINK_W512_R3` | 2.1650 |  |  |  |  |  |  |
| `SWA_FIT_SINK_W512_R3T` |  | 1.8825 | 1.7164 | 1.6021 |  |  |  |
| `SWA_FIT_SINK_W512_S32K` | 2.1668 | 1.8755 |  |  |  |  |  |
| `SWA_FIT_SINK_W512_W32K` | 2.1410 | 1.8562 | 1.6866 | 1.5747 |  |  |  |
| `SWA_FIT_W1K` | 2.1813 | 1.8936 | 1.7276 | 1.6118 |  |  |  |
| `SWA_FIT_W4K` | 2.1798 | 1.9040 | 1.7250 |  |  |  |  |
| `ULTRA_XXDEV_3B_KD_A0P8_S64Y_MIMO25_PPFULL` |  | 1.7545 |  |  |  |  |  |
| `ULTRA_XXDEV_3B_KD_A0P8_S64Y_MIMO25_PPFULL_W32K` |  | 1.7245 |  |  |  |  |  |

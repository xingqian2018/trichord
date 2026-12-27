# Looped Transformer 调研与 461B 改造方案

2026-11-24[removed]"Loop Transformer - Runlong" [removed]

读了 28 份材料：你列的 10 篇，加 18 篇与"大 MoE 模型中途改造"直接相关的。每份由一个只读网页的子任务读原文后回报，我再汇总。
标 † 的数字来自图上读数，标 ‡ 的来自论文附录的机器摘要，都没有逐字核对。LoopCoder 只读到摘要（PDF 没解析出来）。
GLM-5.4 的内容我自己对照了 Z.ai 文档原文和架构图（11-24 晚），原件存在 `refs/glm54/`。

## 0. 结论

1. **值得做，我们正好落在文献里最有利的那一类：稀疏 MoE、已有预训练权重、中途改造。** GLM-5.4（750B MoE）就是把预训练好的底座继续训练成循环模型；它的 30B 同参数消融只多花约 10 % 训练算力，AIME25 从 19.17 到 30.42、GPQA-Diamond 从 47.58 到 56.26。
2. **从头训练循环模型没有优势，中途打开循环是共识。** GLM、Dory、ELR、UpLoop、Inkling 都是先按不循环训练，再打开循环。
3. **设计上的共识有四条：** 循环中间一段（占层数 36–56 %），不循环开头和结尾；两轮拿到大部分收益，三轮接近饱和；第二轮起的输出要经过一个门再写回，门在切换时关着，模型与切换前逐位相同；MoE 每轮重新路由。
4. **收益集中在推理、数学、代码、长上下文，知识类基本不涨。** Inkling 和 Dory 的知识类评测随轮数持平。
5. **KV 的拓扑必须在训练前定，训练和推理用同一种。** 训练后再换拓扑会明显掉点。主方案是全保留、各轮各存各的；GLM 式的"第一轮 KV + 自己的本地窗口"留到 1M 上下文的部署成本成为问题时再做（3.3）。

## 1. 改造对象：461B 现在的结构

来自 `production/ultra_461b_phase1.sh`（megatron-lm `ultra-prod`）。

| 项 | 值 |
| --- | --- |
| 层数 / 宽度 | 94 层，hidden 4096，64 头，GQA 4 组，`kv-channels` 128 |
| 注意力排布 | 每 6 层为一组：5 层 SWA（窗口 512）+ 1 层 Full，共 15 组，最后是 3 层 SWA + 1 层 Full |
| 位置编码 | SWA 层用 RoPE，Full 层不用 RoPE |
| softmax | `--softmax-type learnable`（带 sink），`--qk-layernorm` |
| MoE | 第 1 层是 dense FFN，其余 93 层各 512 个 expert，top-16，expert 宽 1536，另有 1 个 shared expert |
| 路由 | sigmoid 打分 + QBK3 偏置，无辅助 loss |
| 归一化 / 优化器 | pre-norm RMSNorm；MuonH（hyperball），无 weight decay |
| 损失 | Training loss = 0.8 × KL loss + 0.2 × CE loss，teacher top-64 缓存 |
| 并行 | PP 4（28 个 stage），CP 4，EP 16；1,024 节点 |
| 进度 | 共 745,058 步；phase 1 到第 448,000 步（60.1 %）；11-24 傍晚约第 54,780 步（7.35 %） |

## 2. 文献结论，按设计问题整理

### 2.1 收益有多大

| 来源 | 规模 | 对照 | 结果 |
| --- | --- | --- | --- |
| GLM-5.4 的 30B 消融 | 30B MoE | 同参数，训练算力多约 10 % | AIME25 19.17 / 30.42，GPQA-Diamond 47.58 / 56.26，AA-LCR 40.33 / 47.67，MMLU-Pro 71.65 / 75.05，IFBench 50.20 / 53.47（不循环 / 循环）；平均输出长度 AIME25 −2 %，其余 −9.7 % 到 −14.9 % |
| Inkling 2 Mini | 26.4B MoE | 不循环模型（第 2,000 步时比较） | 等效算力 1.51–1.91 倍；循环最后一块只有 1.24–1.36 倍；28 项评测中间块赢 27 项 |
| ELR 30B-A3B | 30B MoE，300B tokens | 同骨干同数据的不循环模型 | 十项平均 65.04 / 70.83（不循环 / 4 轮） |
| ELR 4B | 4B dense，1T tokens | 同上 | 65.65 / 72.38 |
| Dory1.0-4B | 4B dense | 同一模型不同轮数 | 12 项平均 35.17 / 39.67 / 40.60（1 / 2 / 4 轮）；SWE-bench Verified 50.3 / 59.5 / 61.8 |
| UpLoop（蚂蚁） | Qwen3-4B Base，13B tokens | 不循环模型 | 20 项平均 51.90 / 58.07（3 轮）；MoE 模型 Ling-3.0 Tiny 17 项平均 50.98 / 55.01 |
| Closing the Loop | Qwen3-1.7B，60B / 84B tokens | 同数据同步数继续训练的不循环模型 | 11 项赢 9 项；GSM8K 66.64 / 70.96，MMLU-Pro 30.76 / 34.52 |
| SMELT | 最大 54B MoE | 训练 FLOPs、参数、KV 都相等 | 同 val loss 省 6.8–18.0 % 训练 FLOPs；200M 档 val loss 1.9445 / 1.9257 |
| Foil | 0.55B MoE | 同参数 | 循环两次 val loss 低 0.064 nat |

反面证据：*There Is No Free Loop*（微软）用很小的预算（0.1B–5.2B tokens）改造 Qwen3.5 的 0.8B / 4B / 9B，只有 0.8B 有收益；等推理算力时，更大的不循环模型更好。它循环的是靠前的 8 层，预算比上表小一到三个量级。

### 2.2 从头训练还是中途改造

| 来源 | 做法 | 结果 |
| --- | --- | --- |
| GLM-5.4 | 预训练完成后继续训练成循环 | Z.ai 原话：从头训练的循环模型在相同预训练算力下仍落后于不共享权重的模型 |
| Dory1.0-4B | 前 4.535T tokens（76 %）只跑一轮，之后到 6T 打开循环 | 见 2.1 |
| ELR | 在 25 / 50 / 75 % 处打开多轮 | 训练算力 1.60 / 1.40 / 1.20 倍（从头多轮是 1.79 倍），保住五轮收益的 97 / 90 / 84 % |
| ELR，75 % 处打开并加零初始化的轮数调制 | 同上 | 五轮 loss 1.6147，低于从头多轮的 1.6273 |
| UpLoop（上交） | 44.3 % 处打开 | val NLL 2.74，从头循环 2.76（后者 FLOPs 多 20 %）；跨轮梯度余弦 0.586，从头循环 0.374 |
| Inkling 2 Mini | 训练中途引入循环，之后用 1T tokens 从更大的模型蒸馏做修复 | 见 2.1 |

打开得越早保住的收益越多，但 25 % 到 75 % 都成立。

### 2.3 循环哪些层

| 模型 | 总层数 | 前段 / 循环块 / 后段 | 循环块占比 |
| --- | --- | --- | --- |
| GLM-5.4 | 78 | 26 / 28 / 24（L1–26 / L27–54 / L55–78） | 36 % |
| ELR 4B、30B-A3B | 52 | 14 / 24 / 14 | 46 % |
| Done Right I | 28 | 8 / 12 / 8 | 43 % |
| Inkling 2 Mini | 24 | 6 / 12 / 6 | 50 % |
| SMELT | 10–30 | 中间一半 | 50 % |
| LatentLoop | 12–20 | 1/4、1/2、1/4 | 50 % |
| Dory1.0-4B | 72 | 16 / 40 / 16 | 56 % |

- 中间块优于最后一块（Inkling：1.51–1.91 倍对 1.24–1.36 倍）。
- 中间块优于全栈循环（SMELT：1.9257 对 1.9322；Done Right I：MATH500 高 12.00）。
- 免训练循环的最佳窗口中心在深度的 0.43–0.71（Training-Free）。
- 反例：No Free Loop 按 held-out perplexity 搜出来的是靠前的 8 层；FAIR 在 ≤ 500M 的 dense 模型上，不限算力时全栈循环 loss 最低。

### 2.4 循环几轮

| 来源 | 1 轮 | 2 轮 | 3 轮 | 4 轮 | 更多 |
| --- | --- | --- | --- | --- | --- |
| ELR 4B（十项平均） | 65.13 | 70.85 ‡ | 72.08 ‡ | 72.38 | — |
| ELR 30B-A3B | 66.08 | 70.22 ‡ | 70.40 ‡ | 70.83 | — |
| Dory（12 项平均） | 35.17 | 39.67 | — | 40.60 | MMLU 在 6、8 轮持平 |
| Inkling 研究版（no-CoT time horizon，秒） | 16 | 26 † | 37 | — | 5 轮 42 †，10 轮 40 † |
| UpLoop（蚂蚁，20 项平均，每加一轮的增量） | — | +3.66 | +2.51 | +0.63 | 第 4 轮数学和 Aider 反降 |
| Scaling Laws LoopMoE（相对 1 轮）‡ | — | +6.4 | +9.4 | +10.1 | 5 轮 +10.3 |

两轮拿到大部分收益（ELR 4B：79 %），三轮接近饱和（96 %）。GLM-5.4 只做了两轮，更多轮没有报告。

### 2.5 第二轮的输出怎么写回

| 来源 | 规则 | 切换时的状态 |
| --- | --- | --- |
| GLM-5.4 | `x1 = x0 + β1·(h1 − x0)`，`x2 = x1 + β2·(h2 − x1)`；两轮各有一个门，β 由该轮的输入状态经 RMSNorm、Linear、sigmoid 算出，逐 token | 训练后第 1 轮门值小，保守地写；第 2 轮把门打开，写完整更新。初始值未说明 |
| Inkling 2 Mini | 门 + attention residuals | 门全关，每轮与不循环模型相同 |
| ELR | `s_i = s_{i−1} + β_i·(r_i − s_{i−1})`，`β_i = sigmoid(W·s + b)·softplus(γ)`，逐 token 逐通道 | 步长约 0.35 |
| UpLoop（蚂蚁） | 第 2 轮起每个残差写入乘逐通道的门 | 0.3 |
| Closing the Loop（改造） | `z_t = w·e + (1−w)·h_{t−1}`，一个标量 | w = 0.99 |
| LoopRes（改造，11-25 补） | 不写回：循环段切 2 块，段内每个子层的输入 = 对"段入口状态、上一轮两块的输出、本轮已完成的块、本块的累计更新"做 softmax 加权；logit = 该来源的可训练位置键 · query + 内容键（来源的 RMSNorm）· query；更早的轮不读（窗口 1） | query 全 0（各来源等权），位置键 N(0, 1) |

- 不加门直接覆盖会让激活范数逐轮变大（GLM 原话；SMELT 测到第二轮的更新范数是第一轮的 1.2–3.5 倍；残差缩放论文给出共享权重下残差流从 √N 增长变成 N 增长）。
- ELR 的消融：自适应门是唯一在 1 轮时不输不循环模型的规则；直接替换最差；普通残差相加三轮后不再变好。
- UpLoop：不加门的循环 54.60，加门 58.07（不循环 51.90）。

### 2.6 每轮要不要有自己的参数

| 选项 | 证据 | 判断 |
| --- | --- | --- |
| 每轮自己的 attention，expert 共享 | Foil：同形状下 loss 低 0.042–0.049 nat，下游高 3.3 分（参数多 6–13 %）。LatentLoop：参数相等时 2.0199 对 2.0237 | 值得做；461B 上每层 attention 约 71M 参数，48 层、第 2 和第 3 轮各一份共 6.8B，占 1.5 % |
| 每轮自己的 router | LOOM：共享 router 的 ppl 19.83，逐轮 router 18.62（350M，第 5,000 步）。LatentLoop、Foil 用共享 router | 便宜（每层 2.1M），可做，证据只有小模型 |
| 轮数调制（按轮数调 norm） | ELR：1 轮到 5 轮的 loss 降幅从 0.038 增到 0.059 | 多种轮数混合训练时有用 |
| 每轮 LoRA | Closing the Loop：没有稳定收益。FAIR：2 轮时收益很小，500M–1B 时更小 | 不做 |
| attention residuals | ARLoop[removed]"[removed]"[removed] |

### 2.7 MoE 的路由

- 共享 router 时各轮选的 expert 本来就不一样：Sparse Layers 测到 25–53 % 的 token 两轮选的 expert 完全不重合；ELR 测到第 1 轮的 expert 只有 53 % 留到第 4 轮；Done Right I 相邻两轮 top-1 切换率 49.4 % ‡。
- 强制后面各轮沿用第一轮的路由：Done Right I 六项全降（MMLU −11.2、ARC-Easy −9.6 ‡）；ELR 的 route replay val loss 高 0.0038，任务分数在噪声内，换来训练快 11.7 %。不在意算力时每轮重新路由。
- 稀疏是循环有效的前提：dense 循环模型比不循环差，循环 MoE 持平或更好（Sparse Layers）；SMELT 的优势在 85–97 % 稀疏度下成立，稀疏度 0 时第二轮几乎重用全部 expert。461B 是 512 选 16。

### 2.8 训练怎么做

| 问题 | 证据 | 判断 |
| --- | --- | --- |
| 固定轮数还是混合轮数 | 固定轮数的模型在自己的轮数上最好（ELR；Loop-Count Schedules：差 0.008–0.013 nat；One Model Two Paths）。只练固定 2 轮时 1 轮路径坏掉（loss 4.956 对 2.919）。Inkling 发布版固定 3 轮，研究版 1–5 轮按 1:2:6:2:1 | 以目标轮数为主，留少量 1 轮 |
| 留多少 1 轮 | ELR、Dory：约 10 % 的副本强制 1 轮，1 轮路径不输不循环模型 | 10 % |
| 反传 | Truncate or Not（592 次训练）：同算力下"完整反传较少的轮数"一律优于截断；2 轮时截断没有任何节省。Dory 只反传最后一轮也能用 | 完整反传 |
| loss 放哪 | Dory、ELR、FAIR 都只在最后一轮算 loss。逐轮 loss 加 exit gate 会出现门塌缩（Closing the Loop） | 只在最后一轮 |
| 蒸馏 | 没有论文用 teacher 缓存训练循环模型；Inkling 在引入循环后用 1T tokens 从更大模型蒸馏 | 现有 KD 不变 |

### 2.9 KV 怎么处理

| 来源 | 做法 | 结果 |
| --- | --- | --- |
| Shared Memory（IBM / Cornell） | 只有第 1 轮写全量 KV；后面各轮读"第 1 轮全部 + 自己最近 64 个位置"，训练时就这样 | 比各轮独立更好：各尺寸各轮数下 PPL 低 0.38–1.09（5 轮时约 1.0–1.1），准确率高 0.4–4.8 分，KV 少 2.0–4.7 倍；自己的窗口取 0 也仍然更好 |
| GLM-5.4 | 第 2 轮的每一层做一次 softmax，读两路：第 1 轮在 indexer 选出的 2,048 个位置上的 KV，加第 2 轮自己最近 128 个 token 的 KV；两路在同一位置可以重叠（见 2.11） | 复用索引"与每轮重算几乎一样"；KV 这样做的质量代价没有数字，文档给的理由是部署成本 |
| FAIR（PLT） | 第 1 轮 KV 共享 + 每轮滑动窗口 | 各轮独立"质量最好"，共享方案"接近" |
| KV Replay | 训练和推理用同一种复用拓扑 | stride 3 与各轮独立相当（CORE 18.71 对 18.96）；训练 stride 2 推理 stride 3 时 PPL 从 31 到 163 |
| BeNice | 只留最后一轮的 KV | 不为它训练：1.3B 模型全共享时 PPL 从 10.80 到 1.71e4；专门训练后持平 |
| Dory、ELR | 只留最后一轮，不重训 | 4 轮时 −2.1 到 +0.4 分 |
| UpLoop（蚂蚁），推理时直接换 | 第 3 轮读第 2 轮的 KV | 58.07 / 58.04；第 2、3 轮都读第 1 轮的 KV 则 55.50 |

两点结论：读第 1 轮的 KV 不只是省内存，训练进去之后质量不输各轮独立；拓扑必须训练前定。

### 2.10 已知的坏处

- 知识类不涨：Inkling 的知识评测随轮数持平，Dory 的 AA-Omniscience 准确率 10.03 / 10.08 / 10.03。
- 等推理算力时不如更大的不循环模型（No Free Loop；Closing the Loop 的 3.9B dense 在 12 项上全部领先或持平；Done Right I 的不循环 MoE 10 项赢 7 项）。循环换来的是每个参数的质量。
- 行为：GLM 自己列的主要问题是思考过长；Inkling 的 model card 提到重复调试循环。
- 轮数外推不可靠：ARLoop 超过训练轮数后不再变好；Inkling 研究版在 3 轮以外"行为可能不可预测"。

### 2.11 GLM-5.4 的做法（对照 Z.ai 文档原文和架构图）

- **分段**：前段 L1–26，循环块 L27–54（28 层，两轮共享权重），后段 L55–78。
- **底座的注意力**：每一层都是带 indexer 的稀疏全局注意力（图上叫 DSA Block，注意力是 MLA）。每 4 层一组，组里第一层跑 indexer 选出 top-k 个历史位置，后三层沿用；L1–2 各自有 indexer。底座没有 SWA 层。
- **门**：两轮各有一个，`x1 = x0 + β1·(h1 − x0)`，`x2 = x1 + β2·(h2 − x1)`。β 由该轮的输入状态经 RMSNorm、Linear、sigmoid 算出，逐 token。训练后第 1 轮门值小，第 2 轮把门打开；难的 token 上第 1 轮写得更多。
- **第 1 轮**：照常跑，含 7 个 indexer。每层把 KV（latent）和 top-k 索引（k = 2048）存进 per-layer cache。
- **第 2 轮**：28 层都不跑 indexer。每层的注意力在图上标为 "Two-Bank Sparse MLA: Single Softmax over Sparse Prefix + Local Window"。query 来自第 2 轮；一路是第 1 轮在那 2,048 个位置上的 KV，另一路是第 2 轮自己最近 128 个 token 的 KV。原文说两路可以在同一位置重叠。
- **缓存**：第 1 轮的 KV 整个上下文都留着，与不循环时一样；第 2 轮每层只留 128 个 token。
- **理由**：文档把这套 KV 设计写成部署成本的选择（多一轮只多一个滑动窗口的 KV），没有给它与"每轮完整 KV"的质量对比。
- **没有公开**：门的初始值、继续训练的 token 数和学习率、是否蒸馏、3 轮以上的结果。

## 3. 461B 的方案

### 3.1 主方案

| 项 | 建议 | 依据 |
| --- | --- | --- |
| 怎么得到 | 从 461B 的 checkpoint 分叉继续训练，不从头训 | 2.2 |
| 循环块 | 中间 48 层：第 25–72 层（8 组 5 SWA + 1 Full）；前段 24 层，后段 22 层 | 2.3；块的两端落在组边界上，接缝处仍是 5 SWA + 1 Full 的节奏 |
| 轮数 | 目标 3 轮 | 2.4 |
| 写回 | 每轮一个门（含第 1 轮），由该轮的输入状态算出，逐 token；切换时第 1 轮开、后面各轮关，logits 与分叉点相同 | 2.5、2.11 |
| 每轮专属参数 | attention、router、norm 增益每轮一份，切换时从原权重复制；expert 全部共享 | 2.6 |
| 路由 | 每轮重新路由 | 2.7 |
| 轮数采样 | 3 轮约 70 %，2 轮约 20 %，1 轮约 10 % | 2.8 |
| 反传 / loss | 完整反传；Training loss 只在最后一轮算，KD 不变 | 2.8 |
| KV | 全保留，各轮各存各的（见 3.3） | 2.9 |

前向写出来是：

```
x0 = 前段(tokens)                          # 第 1–24 层
s_0 = x0
for i = 1..K:
    h_i = 循环块_i(s_{i-1})                # expert 共享；attention / router / norm 增益用第 i 轮的副本
    β_i = sigmoid(W_i · RMSNorm(s_{i-1}) + b_i)      # 每轮一个门，含第 1 轮（GLM-5.4 的做法，见 2.11）
    s_i = s_{i-1} + β_i ⊙ (h_i − s_{i-1})
y = 后段(s_K)                              # 第 73–94 层
```

切换时用偏置把第 1 轮的门设成开（β_1 ≈ 1）、后面各轮设成关（β_i ≈ 0），所以 s_K ≈ 循环块(x0)，就是分叉点的输出。要逐位相同，可以把第 1 轮的门初期固定为 1，后面各轮的门再乘一个初值为 0 的标量。训练可以自己走到 GLM 训练后的分工（第 1 轮写得少，最后一轮写全量）。

### 3.2 保守方案（照 GLM-5.4）

循环中间 36 层（第 31–66 层，占 38 %），2 轮，只加门，其余全共享。这是唯一在 750B 上实际跑通的配置。

| | 层的执行次数 | 相对现在的每步算力（估） |
| --- | --- | --- |
| 现在 | 94 | 1.00 |
| 保守：36 层 × 2 轮 | 130 | 1.38 |
| 36 层 × 3 轮 | 166 | 1.77 |
| 48 层 × 2 轮 | 142 | 1.51 |
| 主方案：48 层 × 3 轮 | 190 | 2.02 |

GLM-5.4 是 78 层变 106 次执行（1.36 倍），Inkling 是 24 变 48（2.0 倍）。

### 3.3 KV

**[removed]

- 这是绝大多数循环模型训练时的做法（ELR、Dory、Ouro 一系、UpLoop、FAIR）；FAIR 的结论是这样质量最好。
- 不用改 attention，同一层再调用一次；训练和推理的拓扑天然一致。
- 与"attention 每轮一份"不冲突。
- 代价只落在循环块的层上：

| 每条序列的 KV | 不循环 | 36 层 × 2 轮 | 48 层 × 2 轮 | 48 层 × 3 轮 |
| --- | --- | --- | --- | --- |
| Full 层，相对值 | 1.00 | 1.375 | 1.50 | 2.00 |
| Full 层，32K 上下文 | 1.0 GiB | 1.4 GiB | 1.5 GiB | 2.0 GiB |
| Full 层，1M 上下文 | 32 GiB | 44 GiB | 48 GiB | 64 GiB |
| SWA 层（固定，与上下文无关） | 78 MiB | 108 MiB | 118 MiB | 158 MiB |

按 BF16、每 token 每层 K 和 V 各 512 个值（GQA 4 组 × 128）算。

**放弃的东西和对照臂。** Shared Memory 那篇报告，第 2 轮同时读第 1 轮的 KV 比各轮独立更好（PPL 低 0.24–1.15，自己那一路留全量时也成立）。59B 验证里加一个对照臂：Full 层第 2 轮一次 softmax 读两路（第 1 轮全部 + 自己全部），两路都全保留。

**GLM 式的 128 窗口**（你贴的方案里 Full 层的做法）只在 1M 上下文的部署成本成为问题时再做。要做的话需要带着这个拓扑训练或微调，训练后直接换会掉点（2.9）。

两路注意力的实现要点（对照臂和以后的 128 窗口都适用）：

1. 461B 的 Full 层不用 RoPE，不需要处理位置编号，只要两个 mask。sink 只计一次，与你贴的一致。
2. 3 轮时第 3 轮读"第 1 轮 + 第 3 轮自己"（Shared Memory 的做法）。
3. GLM-5.4 是循环块的 28 层在第 2 轮全部用两路注意力；它的底座没有 SWA 层，SWA 层怎么做没有先例。
4. 需要 attention 能返回并反传 LSE，或者真正拼接后带 mask 计算。TE 的 attention 在 THD 打包 + CP 4 下是否支持，还没有读代码确认。

### 3.4 什么时候分叉

| 分叉点 | 大约日期（按 3.5 s/step 估，不含中断） | 循环分支自己的算力（主方案按全部 3 轮算，以整个 461B 训练为 1） |
| --- | --- | --- |
| 第 186,265 步（25.0 %） | 11-30 | 1.52 |
| 第 372,529 步（50.0 %） | 12-07 | 1.01 |
| 第 448,000 步（60.1 %，phase 1 结束） | 12-10 | 0.81 |

- ELR 的数据是越早保住的收益越多（25 % 处 97 %，75 % 处 84 %）。
- 在 phase 交界处分叉会把"换数据"和"加循环"混在一起，不好归因。
- [removed]

### 3.5 预期（我的估计，不是文献里的数）

- val_v2 的 CE 降 0.02–0.05 nat。依据是同参数对照里的降幅：UpLoop（上交）0.035、Loop-Count Schedules 0.04、Foil 0.064，都是小模型。
- 推理、数学、代码、长上下文类评测的涨幅会大于 CE 降幅对应的涨幅（SMELT：下游收益超过 val loss 的预测；GLM 的 30B 消融是 3–11 分）。
- 知识类评测基本不动。

## 4. 验证阶梯与工程清单

### 4.1 验证

| 阶段 | 内容 | 成本 |
| --- | --- | --- |
| S0 免训练探针 | 在现有 checkpoint 上对候选窗口做带阻尼的重复（Training-Free 的更新式），看 val loss 随窗口位置和大小的变化；同时量 x0 与 s1 的范数和夹角 | 只用评测 GPU |
| S1 59B 级对照 | 从 59B 的 checkpoint 分叉。对照：原样继续。臂：36 层 × 2 轮只加门；48 层 × 3 轮主方案；主方案去掉每轮专属参数；主方案的 Full 层第 2 轮起改读两路（第 1 轮全部 + 自己全部） | 每臂 128 节点，需要你点头 |
| S2 461B 分叉 | 按 S1 选出的配置 | 1,024 节点，需要你点头 |

### 4.2 工程

1. 前向：循环块重复执行、门、每轮副本；checkpoint 转换工具；"转换后 logits 逐位相同"的测试。
2. Pipeline parallel：同一 microbatch 要经过循环块 K 次。循环块占的 stage 数取 4 的倍数应当能让每轮落在同样的 rank 上（36 层 = 12 × 3，48 层 = 12 × 4），这是我的推断，没有读代码确认。这是最大的一块。
3. 显存：完整反传时循环块的激活乘以 K。461B 现在靠 receive budget 3.0 和 fc1 recompute 才放得下，需要实测；放不下就对前几轮做整段 recompute，用算力换显存。
4. QBK3 与 EP 容量：每轮是一次单独的 dispatch，负载统计要按轮计。
5. 门的参数归哪个优化器组：MuonH 把矩阵约束在球面上，零初始化的矩阵放不进去；γ、b_β 按 norm 增益那样走 Adam。
6. 两路注意力（3.3）：只有对照臂需要，主方案不需要。
7. 推理与评测：lm-evaluation-harness 走的推理路径、`--moe-health`、`--hyperp-norm-monitor` 都要认识轮数。
8. 日志：每轮门的开度、每轮更新范数、跨轮路由重合度、1 轮路径的 loss。

## 5. 逐篇笔记

| # | 材料 | 规模 | 对我们有用的一句话 |
| --- | --- | --- | --- |
| 1 | [GLM-5.4](https://docs.z.ai/guides/llm/glm-5.4)（Z.ai，11-23） | 约 750B MoE | 预训练底座继续训练成循环；28 层 × 2 轮；逐 token 的门；第 2 轮复用第 1 轮的 KV 和索引；训练 token 数、学习率未公开 |
| 2 | [Inkling 2 Mini](https://thinkingmachines.ai/news/inkling-2-mini/)（Thinking Machines，11-20） | 26.4B MoE | 中间 12 层 × 3 轮；门初始全关；中间块远好于最后一块；CoT 长度减半（GPQA 3,703 到 1,731 tokens）；知识类不涨 |
| 3 | [Sparse Layers are Critical](https://arxiv.org/abs/2605.09165)（v3，11-17） | ≤ 0.3B | dense 循环比不循环差，循环 MoE 不差；两轮路由 25–53 % 完全不重合 |
| 4 | [Architectures and KV Replay](https://arxiv.org/abs/2611.19446)（11-14） | 0.4B | KV 复用拓扑要训练时就用；训练和推理拓扑不一致时 PPL 从 31 到 163 |
| 5 | [ARLoop](https://arxiv.org/abs/2611.05234)（11-03） | 0.6B / 1.2B | attention residuals 比 PreNorm 循环 GSM8K +5.2；轮数越多优势越大；超过训练轮数不再变好 |
| 6 | [Dory1.0-4B](https://arxiv.org/abs/2611.03998)（NVIDIA，11-02） | 4B dense | 16 / 40 / 16 层；前 76 % 一轮后打开循环；轮数均匀采样 1–4，约 10 % 强制 1 轮；只反传最后一轮；只留最后一轮 KV |
| 7 | [Elastic Latent Recurrence](https://arxiv.org/abs/2610.12582)（NVIDIA，10-08） | 4B dense，30B MoE | 门的公式；晚打开循环的成本与保住的收益；route replay 省 11.7 % 时间，loss 高 0.0038 |
| 8 | [Closing the Loop](https://arxiv.org/abs/2610.00673)（v2，11-23） | 1.4B，Qwen3-1.7B | 改造只需一个混合标量；exit gate 会塌缩；LoRA 没用；从头训 310B tokens 即可 |
| 9 | [SMELT](https://arxiv.org/abs/2609.01343)（清华 / 字节，9 月） | 至 54B MoE | 中间一半 × 2 轮，算力相等时省 6.8–18.0 % 训练 FLOPs；3、4 轮在算力相等时不如 2 轮；残差按 1/r 缩放 |
| 10 | [Training-Free Looped Transformers](https://arxiv.org/abs/2605.23872)（5 月） | 现成模型 | 直接重复会坏（PPL 13 到 1054）；带阻尼的重复 +1–2.6 分；可用来选窗口 |
| 11 | [Looping Beyond Twice（LOOM）](https://arxiv.org/abs/2610.01153) | ≤ 1.7B MoE | 逐轮 router；多轮需要残差缩放和重注入，否则 loss 发散 |
| 12 | [Scaling Laws for Looped MoE](https://arxiv.org/abs/2609.40316)（Meta） | ≤ 2.4B MoE | 循环的收益有上限；最优轮数随稀疏度升高；算力相等时总分落后于不循环 MoE ‡ |
| 13 | [LatentLoop](https://arxiv.org/abs/2610.19975) | ≤ 7B MoE | 每轮自己的 attention + 共享 expert 最好；第一轮的系数取 0.25 好于 1 |
| 14 | [UpLoop，Gated Loop](https://arxiv.org/abs/2610.25004)（蚂蚁） | Qwen3-4B，7B MoE | 改造 + 逐通道门；3 轮 +6.17 分；不加门无稳定收益；第 4 轮收益很小 |
| 15 | [UpLoop，Upcycling](https://arxiv.org/abs/2610.41720)（上交） | ≤ 1.3B | 44 % 处打开循环，优于从头循环 |
| 16 | [There Is No Free Loop](https://arxiv.org/abs/2610.42030)（微软） | Qwen3.5 0.8–9B | 小预算改造只在 0.8B 上有收益；要和"同样继续训练的不循环模型"比 |
| 17 | [Towards Looped Models Done Right I](https://arxiv.org/abs/2610.23036) | 0.7B dense，8B MoE | 前段-循环-后段优于全栈循环；冻结路由六项全降 |
| 18 | [How to Loop Your Transformer](https://arxiv.org/abs/2610.40325)（FAIR） | ≤ 1B dense | 轮数过多会变差或不稳；每轮 LoRA 收益小；各轮独立 KV 质量最好 |
| 19 | [Loop-Count Schedules](https://arxiv.org/abs/2611.29704) | ≤ 85M | 固定 2 轮在别的轮数上崩；采样范围含 1 轮时门会缩小 |
| 20 | [BeNice!](https://arxiv.org/abs/2610.31633)（UCSD / Together） | ≤ 1.3B | KV 共享要专门训练；随机深度训练让模型更耐共享 |
| 21 | [Truncate or Not?](https://arxiv.org/abs/2610.26030) | ≤ 0.9B | 同算力下完整反传较少的轮数更好；2 轮时截断不省 |
| 22 | [How to Loop MoE（Foil）](https://arxiv.org/abs/2609.35751) | 0.55B MoE | 每轮自己的 attention 低 0.042–0.049 nat |
| 23 | [Loop the Loopies!](https://arxiv.org/abs/2607.16051) | 20B-A2B MoE | 每层连续执行两次；约 600B tokens 后超过 30B-A3B 的不循环模型 |
| 24 | [Shared Memory in Looped Transformers](https://arxiv.org/abs/2610.02383)（IBM / Cornell） | ≤ 1B | 后面各轮读第 1 轮 KV + 自己的小窗口，比各轮独立更好 |
| 25 | [One Model, Two Paths](https://arxiv.org/abs/2610.33517) | 0.13B | 只练循环时 1 轮路径 loss 高 0.171 nat；保护 1 轮路径要付出 0.003–0.004 nat 的循环质量 |
| 26 | [Residual Scaling / Loop-μP](https://arxiv.org/abs/2606.18524)（清华 / 字节） | 小模型 | 共享权重的残差流按 N 增长；更新按 1/N 缩放 |
| 27 | [LoopCoder](https://aclanthology.org/2026.findings-acl.796/)（ACL 2026 Findings） | 40B | 只读到摘要：用预训练的 dense checkpoint 折叠初始化循环块 |
| 29 | [LoopRes](https://arxiv.org/abs/2611.31094)（NUS，11 月；代码 github.com/NUS-HPC-AI-Lab/LoopRes，本地 `refs/loopres/`） | Qwen3 1.7B–30B-A3B、Llama-3.2-1B，SFT 改造 | 前 1/4、中间 1/2 循环、后 1/4；3 轮性价比最高（2 轮 52.1、3 轮 55.8、5 轮 56.8、7 轮 57.8、9 轮 56.7）；只用位置键 54.9 / 57.5，只用内容键 54.9 / 55.8（2× / 4×）；窗口 2 比 1 低 0.3–0.6；同为 2× 时中间一半 53.9 对全部层 50.9；多数普通循环从 3 轮加到 7 轮不涨或倒退；模型越大涨得越少（1.7B +29 %，8B +20 %，30B-A3B +10 %）；loss 只降 6 % 而得分涨 29 %；每轮自己的 KV，只算最后一轮的 loss；不融合 kernel 时步时 +55 %、显存 +47 % |
| 28 | [Awesome-Loop-Transformers](https://github.com/Mrkkew/Awesome-Loop-Transformers) | 277 篇的清单 | 用来查漏 |

清单里相关但没读的：Retrofitted Recurrence（2511.07384）、Adaptive-Depth Is a Finishing Stage（2610.14252）、Recurrent Self-Improvement（2610.10623，跨轮蒸馏）、What Makes Recurrence Effective（2609.36636，知识随轮数退化）、Running Fewer Loops Removes Refusal Behaviour（2610.15218）、Looping Deeper Without Growing the KV Cache（2611.13378，552B 模型循环 8 轮）、Done Right II（2610.06833）、Parcae（2604.12946）。

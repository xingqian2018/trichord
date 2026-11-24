# MXFP8 学习笔记（给 agent 读的文字版）

2026-11-21。给人看的图解版：同目录 `mxfp8_study.html`。起因：Runlong 11-21 怀疑 MXFP8 的反向 kernel 有问题（"BP kernel 全是 agent 写的"），用户问 BP kernel 和 MXFP8 的原理。

## 速览

- MXFP8 = 按小块缩放的 8 位浮点格式。每 32 个数一块，每块存 1 个缩放系数（8 位，只存指数，所以是 2 的幂）加 32 个 E4M3 的 8 位数。真实值 = 缩放系数 × 8 位数。平均每个数 8.25 位。
- E4M3：1 位符号、4 位指数、3 位尾数。最大 448，每个 2 倍区间 8 个刻度，单个数的舍入误差最大约 6%。
- 只用在线性层的矩阵乘法上。主权重和优化器保持高精度；每次矩阵乘法前把输入现场量化成 8 位，输出是高精度。
- 一个线性层一步有三次矩阵乘法：前向 y = W·x；反向 dx = Wᵀ·dy（对输入的梯度）；反向 dW = dy·xᵀ（对权重的梯度）。
- 块必须沿被求和的维度切，缩放系数才能提到求和号外。前向用 W、反向用 Wᵀ，所以同一个权重要按行、按列各量化一份。
- BP kernel = backpropagation（反向传播）用的 GPU 计算核。手写的融合算子 autograd 推不出梯度，要另写反向 kernel。

## 易错点

1. 缩放系数取小一档会让块内最大值超过 448 被截断。截断是单方向偏差，不会像舍入那样抵消。例：块内最大 3.7，取 2⁻⁶ 得 236.8（正常）；取 2⁻⁷ 得 473.6，截成 448，还原为 3.5。
2. 块的方向用错（反向用了按行切的那份 W）不报错，前向 loss 正常，梯度错。
3. 比块内最大值小五个数量级以上的数变成 0。
4. norm、softmax、embedding 通常不量化。

## 手算例子（缩放系数 2⁻⁶）

| 原值 | ÷ 2⁻⁶ | 最近刻度 | 还原 | 误差 |
|---|---|---|---|---|
| 3.7 | 236.8 | 240 | 3.75 | +1.4% |
| −1.2 | −76.8 | −80 | −1.25 | +4.2% |
| 0.8 | 51.2 | 52 | 0.8125 | +1.6% |
| 0.05 | 3.2 | 3.25 | 0.0508 | +1.6% |

## 来源和核对状态

- 【核对】"每 1×32 一块、缩放系数 2 的幂、E4M3、Blackwell 原生、权重有 row-wise / column-wise 两份（`--keep-fp8-transpose-cache`）"：`Project/megatron-lm/docs/user-guide/features/low_precision_training.md`（ultra-prod 分支，11-21 读）。启用参数：`--fp8-format e4m3 --fp8-recipe mxfp8 --fp8-param-gather --reuse-grad-buf-for-mxfp8-param-ag`。
- 【核对】Megatron 把反向叫 "Bprop"（`megatron/core/model_parallel_config.py` 的 all-gather / reduce-scatter overlap 说明）；`megatron/core/fusions/` 下有多组 `*_bwd_kernel` / `*_backward_kernel`。
- 【核对】`reports_xx/2026-11-21_megatron_ultra_prod_mr_changes_1120_1121.html`：11-19 在 59B 上发现 MXFP8 让 MoE MLP 前面的 gain 漂移，production 先不带 MXFP8，MXFP8 部分留在 !51。
- 【记忆，未对源码核实】E4M3 的位宽和数值范围（最大 448，最小正规数 2⁻⁶，最小次正规数 2⁻⁹）、缩放系数的取整方向，来自 OCP Microscaling Formats 规范和 NVIDIA 的 MXFP8 预训练论文；没有对着 TransformerEngine 源码核对。
- 【未查】!51 的代码；Runlong 具体指哪些 kernel。

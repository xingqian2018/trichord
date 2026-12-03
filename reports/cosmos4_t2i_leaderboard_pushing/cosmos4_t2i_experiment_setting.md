# Cosmos4 T2I 实验设定

适用配置：`cosmos4_470bm235b_t2ionly_base` 及继承它的 `cosmos4_470bm235b_t2ionly_exp000_000` / `_001` / `_002`。更新于 2026-11-29。

<!-- tab: Cosmos4 T2I Exp000 -->

## 0. 测试

测试变量：base lr。arm exp000 下三个子实验，其余设定完全相同（见下文各节）。

| 子实验                                  | base lr | 相对 _000 |
|-----------------------------------------|---------|-----------|
| `cosmos4_470bm235b_t2ionly_exp000_000`  | 2e-5    | × 1       |
| `cosmos4_470bm235b_t2ionly_exp000_001`  | 4e-5    | × 2       |
| `cosmos4_470bm235b_t2ionly_exp000_002`  | 1.4e-5  | × 0.7     |

参考：
- 之前 Cosmos3.5 470B t2i（`exp005_*_ultra_sanity`）用 2e-5、常数 lr，但 `muon_lr_scale = 0.5`；本组是 0.2，所以同为 2e-5 时 Muon 参数的每步更新是当时的 0.4 倍。
- production 在加载点（iter 348,032）的实际 lr 是 7.92e-5；ruofan 的 image SFT 按每步 token 开方缩放后用 1.45e-5（32 节点，每步 1.18M token）。

---

## 1. 一览

| 项目           | Cosmos4 T2I Exp000                                                                         | production v1p7 midtrain                                           |
|----------------|--------------------------------------------------------------------------------------------|--------------------------------------------------------------------|
| <!--diff-->模型 | MoT：冻结的 Ultra reasoner（理解塔）+ 可训练的生成塔，94 层，每层都是 MoE；只做 t2i       | 同一 MoT 结构；图像、视频、多视角、声音、action、LiDAR、radar、超分 |
| <!--diff-->初始化 | Ultra v1p7 midtrain，iter 348,032（与 ruofan 的 image SFT 相同），EMA 权重作为常规权重载入，不载入优化器 / scheduler 状态 | 接 v1p6（iter 344,064），载入优化器 / scheduler 状态 |
| <!--diff-->训练参数 | 只训练生成塔：`moe_gen`、`time_embedder`、`vae2llm`、`llm2vae`、`sound2llm`、`llm2sound`   | 同左，另加 action、LiDAR、radar 投影                               |
| 优化器         | Dion2WithAuxAdamW：隐层矩阵走 Muon（Dion2），其余走 AdamW                                  | 同左，超参完全一致                                                 |
| <!--diff-->学习率 | base lr 2e-5 / 4e-5 / 1.4e-5（exp000_000 / _001 / _002），constant，无 warmup，无 decay                                                | base lr 1e-4，wsfd（iter 348,032 处实际 7.92e-5）                  |
| <!--diff-->训练步数 | 10,000 步（每步约 9.2 秒，约 26 小时；共约 256 万张图）                                  | 接续 midtrain，不单独设短跑步数                                     |
| Muon 倍率      | `muon_lr_scale = 0.2`，实际 lr = base lr × 0.2 × √max(A, B)                                | 同左                                                               |
| 负载均衡       | 选择 bias（sign 更新，步长 0.0002，每层去均值，`max_bias = 0.05`）+ LBL（sample，系数 0.04） | 同左                                                               |
| loss reduction | `global_sample_mean`                                                                       | 同左                                                               |
| <!--diff-->并行 | FSDP2 64 + CP 8，无 TP / PP / EP，32 节点（128 卡）                                        | FSDP2 128 + CP 64，无 TP / PP / EP，1,024 节点                      |
| <!--diff-->全局 batch | 256 张图 / 步（16 个 CP 组 × batch 16）                                               | 64 个 pack / 步，约 35.2M token                                    |
| <!--diff-->每个 pack 的 token 上限 | 74K                                                                               | 非多视角 550K，多视角 1.4M                                         |
| <!--diff-->联合注意力 | `two_way`                                                                                  | `multiview`                                                        |
| <!--diff-->数据 | `ds_union_v0`：real 55 / SDG 20 / text 25，全部 s1024 档                                   | 多模态混合，图像部分用 Cosmos 3.5 Midtraining image 配方           |
| EMA            | 开，power EMA，rate 0.10；iteration 从 0 计，EMA 从本 run 起点开始平均                     | 开，rate 0.10（`iteration_shift = −344,064`，从 v1p7 起点重新计 EMA 年龄） |
| <!--diff-->监控 | `RouterHealthCallback`，每 100 步                                                          | MoE stability / specialization / router geometry 等 callback       |

---

## 2. 网络结构

### 2.1 两个塔

| 塔                   | 来源                                                | 训练 | 说明                                                                       |
|----------------------|-----------------------------------------------------|------|----------------------------------------------------------------------------|
| 理解塔（und）        | Cosmos3.5-Ultra-Reasoner-MidTrain-1029              | 冻结 | Qwen3-VL-235B-A22B 结构：文本 token、视觉塔、LM head 都在这里              |
| <!--diff-->生成塔（gen，MoT） | v1p7 midtrain checkpoint                            | 训练 | 每层一套自己的 attention 投影、归一化和 MoE，和理解塔做联合注意力（two-way） |

### 2.2 主干参数

| 参数                       | 理解塔                 | 生成塔                   |
|----------------------------|------------------------|--------------------------|
| 层数                       | 94                     | 94（逐层与理解塔配对）   |
| hidden size                | 4,096                  | 4,096                    |
| Query heads / head dim     | 64 / 128               | 64 / 128                 |
| KV heads                   | 4                      | **64**（`gen_num_key_value_heads`） |
| QK norm                    | 有                     | 有                       |
| MoE 层                     | 全部 94 层             | 全部 94 层               |
| 路由 expert 数 / top-k     | 128 / 8                | 128 / **8**（`gen_moe_top_k`）       |
| expert 宽度                | 1,536                  | 1,536                    |
| shared expert              | 无                     | **有**，宽度 1,536       |
| router 激活                | softmax                | **sigmoid**，点积 logit，不做 cosine |
| 位置编码                   | 3D mRoPE（theta 5e6）  | unified 3D mRoPE         |
| 词表                       | 151,936                | —                        |

### 2.3 精度约定

| 环节                         | dtype | 来源                                                                 |
|------------------------------|-------|----------------------------------------------------------------------|
| 参数主副本（FSDP 分片存储、优化器读写、checkpoint） | fp32  | `fsdp_master_dtype = "float32"`（默认值）                |
| 前向 / 反向计算（FSDP all-gather 后的参数） | bf16  | `precision = "bfloat16"`（默认值）                              |
| 梯度 reduce-scatter          | fp32  | `fsdp_reduce_dtype = None`，跟随主副本                               |
| 优化器状态（Muon 动量、Adam 一二阶矩） | fp32  | Dion2WithAuxAdamW 直接在 fp32 主副本上更新                  |
| 例外                         | fp32  | router 的 sigmoid；`time_embedder` 在 fp32 autocast 下计算；`expert_bias` 是 fp32 buffer |

下表"存储"指参数主副本，"计算"指前向 / 反向时的 dtype。

### 2.4 生成塔每层参数（× 94 层）

| 所属      | 参数                                       | 形状                             | 数量（单层）  | bias | 存储 | 计算                     | 训练梯度                     |
|-----------|--------------------------------------------|----------------------------------|---------------|------|------|--------------------------|------------------------------|
| 归一化    | `input_layernorm_moe_gen`                  | 4,096                            | 4,096         | 无   | fp32 | bf16                     | 是                           |
| Attention | `q_proj_moe_gen`                           | 8,192 × 4,096                    | 33.6M         | 无   | fp32 | bf16                     | 是                           |
| Attention | `k_proj_moe_gen`                           | 8,192 × 4,096                    | 33.6M         | 无   | fp32 | bf16                     | 是                           |
| Attention | `v_proj_moe_gen`                           | 8,192 × 4,096                    | 33.6M         | 无   | fp32 | bf16                     | 是                           |
| Attention | `o_proj_moe_gen`                           | 4,096 × 8,192                    | 33.6M         | 无   | fp32 | bf16                     | 是                           |
| Attention | `q_norm_moe_gen` / `k_norm_moe_gen`        | 128 / 128                        | 256           | 无   | fp32 | bf16                     | 是                           |
| 归一化    | `post_attention_layernorm_moe_gen`         | 4,096                            | 4,096         | 无   | fp32 | bf16                     | 是                           |
| MoE       | router `mlp_moe_gen.gate`                  | 128 × 4,096                      | 0.52M         | 无   | fp32 | logit bf16，sigmoid fp32 | 是                           |
| MoE       | 路由 expert `gate_up_proj`                 | 128 expert：每个 2 × 1,536 × 4,096 | 1.61B       | 无   | fp32 | bf16                     | 是                           |
| MoE       | 路由 expert `down_proj`                    | 128 expert：每个 4,096 × 1,536   | 0.81B         | 无   | fp32 | bf16                     | 是                           |
| MoE       | shared expert `gate_up_proj`               | 3,072 × 4,096                    | 12.6M         | 无   | fp32 | bf16                     | 是                           |
| MoE       | shared expert `down_proj`                  | 4,096 × 1,536                    | 6.3M          | 无   | fp32 | bf16                     | 是                           |
| MoE       | `expert_bias`（buffer）                    | 128                              | —             | —    | fp32 | fp32                     | 否                           |

### 2.5 生成塔的输入输出（全局一份）

| 所属         | 参数                       | 形状                                 | bias | 存储 | 计算 | 说明                                                   |
|--------------|----------------------------|--------------------------------------|------|------|------|--------------------------------------------------------|
| 图像输入     | `vae2llm`                  | 4,096 × 192                          | 无   | fp32 | bf16 | 192 = 2 × 2 patch × 48 通道（Wan2.2 VAE，16× 下采样）  |
| 图像输出     | `llm2vae`                  | 192 × 4,096                          | **有**（192） | fp32 | bf16 |                                          |
| 声音输入     | `sound2llm`                | 4,096 × 64                           | 无   | fp32 | bf16 | t2i 训练里不会被激活                                   |
| 声音输出     | `llm2sound`                | 64 × 4,096                           | **有**（64） | fp32 | bf16 | 同上                                              |
| 时间步       | `time_embedder` MLP        | 4,096 × 256 → 4,096 × 4,096          | 无   | fp32 | fp32（autocast） | 256 维正弦频率编码                         |
| 最后归一化   | `norm_moe_gen`             | 4,096                                | 无   | fp32 | bf16 |                                                        |

bias 的来源：生成塔 attention 沿用 Qwen3-VL 的 `attention_bias = False`；router、expert、shared expert 构造时 `bias=False`；输入投影和 `time_embedder` 由 `enable_input_bias = False` 关掉；输出投影 `llm2vae` / `llm2sound` 是默认带 bias 的 `nn.Linear`。

### 2.6 参数量（来自 ruofan image SFT job 的优化器初始化日志，模型与 production 相同）

| 分组                                        | 参数个数 | 元素数   |
|---------------------------------------------|----------|----------|
| Muon，dense 矩阵（attention + shared expert） | 564      | 14.4B    |
| Muon，逐 expert（路由 expert）              | 188      | 227.1B   |
| <!--diff-->AdamW                            | 487      | 75.8M    |

AdamW 一行包含 production 模型里的 action、LiDAR、radar 投影；本设定没有这些模块，实际 AdamW 参数会少一些。Muon 两行与本设定一致。

### 2.7 路由

| 项目           | 设定                                                                     | 说明                                                                                           |
|----------------|--------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| 分数           | s = sigmoid(x · W_gate)，logit bf16，sigmoid fp32                         | 每个 expert 一个独立的 (0, 1) 分数，不像 softmax 那样互相竞争                                  |
| 选择           | top-8 of (s + bias)                                                      | 训练和推理都加 bias；bias 只决定选谁                                                           |
| 组合权重       | 只用 s，对选中的 8 个归一化                                              | 不含 bias，所以 bias 不放大被选中 expert 的输出                                                |
| bias 更新      | 每个 optimizer step：bias += 0.0002 · sign(平均负载 − 该 expert 负载)    | 负载低于平均就加、高于平均就减；负载在所有 dp rank 上汇总后再比较                              |
| bias 去均值    | 每次更新后减去本层 128 个 expert 的均值                                  | 均值不影响 top-k，只防止整体漂移；所以每层 bias 均值恒为 0                                     |
| `max_bias`     | 0.05                                                                     | bias clamp 到 [−0.05, 0.05]，两两差最大 0.1，远小于 1，所以不会出现强制选中 / 淘汰             |
| LBL            | `sample`，`coeff_gen = 0.04`                                             | 用不加 bias 的自然 top-k 统计负载，按样本算；有梯度，直接训练 router                           |
| QBK3           | 代码已就绪（`mot_fsdp3`、`method="qbk3"`）                               | **本设定未启用**；启用后每步按全局分位数直接设定 bias，替代 sign 更新                          |

---

## 3. 优化器与学习率

### 3.1 全局超参（对照 production v1p7 midtrain）

| 超参                                | Cosmos4 T2I Exp000     | production v1p7        |
|-------------------------------------|------------------------|------------------------|
| 优化器                              | Dion2WithAuxAdamW      | 同左                   |
| <!--diff-->base lr                  | 2e-5 / 4e-5 / 1.4e-5（exp000_000 / _001 / _002） | 1e-4（wsfd 下 iter 348,032 处实际 7.92e-5） |
| <!--diff-->scheduler                | constant，无 warmup    | wsfd：warmup 2k，慢降到 0.549，最后 39,590 步降到 0 |
| `muon_lr_scale`                     | 0.2                    | 同左                   |
| Muon 动量 / Nesterov / NS 步数      | 0.95 / 是 / 5          | 同左                   |
| Adam betas                          | (0.9, 0.99)            | 同左                   |
| Adam eps                            | 1e-11                  | 同左                   |
| weight decay（二维参数）            | 0.05                   | 同左                   |
| weight decay（一维参数）            | 0.05                   | 同左                   |
| grad clip                           | 1.0                    | 同左                   |
| `orthogonalize_skip_patterns`       | production 那一套（12 条） | 同左               |
| `split_expert_gate_up`              | True：gate、up 分开正交化 | 同左                |
| `batch_split_expert_ns` / `max_moe_expert_ns_matrices` | True / 36 | 同左                |
| `dion2_allgather_redistribute` / intra group | True / 64     | 同左                   |
| `max_dion2_megabatch_width`         | 25                     | 同左                   |

除 scheduler 外，优化器设定与 production 一致。

### 3.2 各层优化器与 lr 倍率

实际 lr = base lr × 倍率。Muon 的倍率 = 0.2 × √max(A, B)，A × B 是矩阵形状。

| 所属         | 参数                                        | 形状（参与倍率计算）     | 优化器          | lr 倍率   | weight decay |
|--------------|---------------------------------------------|--------------------------|-----------------|-----------|--------------|
| Attention    | `q/k/v_proj_moe_gen`                        | 8,192 × 4,096            | Muon（Dion2）   | 18.10     | 0.05         |
| Attention    | `o_proj_moe_gen`                            | 4,096 × 8,192            | Muon（Dion2）   | 18.10     | 0.05         |
| MoE          | 路由 expert `gate_up_proj`（gate、up 分开）  | 每个 expert：两个 1,536 × 4,096 | Muon，逐 expert | 12.80 | 0.05         |
| MoE          | 路由 expert `down_proj`                     | 每个 expert：4,096 × 1,536 | Muon，逐 expert | 12.80     | 0.05         |
| MoE          | shared expert `gate_up_proj`（gate、up 分开） | 两个 1,536 × 4,096     | Muon（Dion2）   | 12.80     | 0.05         |
| MoE          | shared expert `down_proj`                   | 4,096 × 1,536            | Muon（Dion2）   | 12.80     | 0.05         |
| MoE          | router `mlp_moe_gen.gate`                   | 128 × 4,096              | AdamW           | 1         | 0.05         |
| 输入输出     | `vae2llm` / `llm2vae`                       | 4,096 × 192 / 192 × 4,096 | AdamW          | 1         | 0.05         |
| 输入输出     | `sound2llm` / `llm2sound`                   | 4,096 × 64 / 64 × 4,096  | AdamW           | 1         | 0.05         |
| 时间步       | `time_embedder` MLP                         | 4,096 × 256、4,096 × 4,096 | AdamW         | 1         | 0.05         |
| 一维参数     | 所有归一化增益、`llm2vae` / `llm2sound` 的 bias | —                     | AdamW           | 1         | 0.05         |
| 理解塔       | 全部                                        | —                        | 冻结            | —         | —            |

- router 的 lr 可以单独设：`optimizer.lr_multipliers = {"mlp_moe_gen.gate.": 倍率}`。本设定未设，倍率为 1。
- Muon 倍率的作用：正交化后的更新每个元素的幅度约为 1/√max(A, B)，乘上 √max(A, B) 再乘 0.2 后，每个元素的更新幅度约为 0.2 × lr，和 AdamW 一致。所以两组参数在同一个 lr 下每步的变化量是同一量级。

---

## 4. 训练拓扑

| 维度                    | 设定                                   | 说明                                                              |
|-------------------------|----------------------------------------|-------------------------------------------------------------------|
| TP                      | 1                                      | 不切张量                                                          |
| PP / VPP                | 1 / —                                  | 不做流水线                                                        |
| EP                      | 无                                     | expert 权重和其他参数一起由 FSDP 切分，每张卡算全部 expert        |
| <!--diff-->FSDP（`dp_shard`） | base 128，exp000 **64**                | FSDP2，参数 master 为 fp32                                        |
| <!--diff-->节点 / 卡    | 32 / 128                               |                                                                   |
| <!--diff-->HSDP（`dp_replicate`） | 128 / 64 = 2                           |                                                                   |
| <!--diff-->CP           | 8                                      | 一个 pack 的序列切到 8 张卡，共 16 个 CP 组                       |
| CFG-P                   | 1                                      |                                                                   |
| <!--diff-->每个 pack 的 token 上限 | 74,000                                 | `max_num_tokens_after_packing`                                    |
| <!--diff-->每卡 batch   | 16                                     | 每张卡每 8 步取一次 16 张图，CP 组内 8 张卡的 batch 轮流作为整组那一步的输入 |
| <!--diff-->全局 batch   | 16 × 16 = 256 张图 / 步                | s1024 每张约 1K–2.3K 图像 token，每个 pack 约 16K–37K，每步约 0.26–0.6M 图像 token（另加文本） |
| Activation checkpoint   | full                                   |                                                                   |
| <!--diff-->torch.compile | 开                                     | tokenizer 预热 256 / 480 / 720                                    |
| 硬件                    | GCP GB200，每节点 4 卡                 |                                                                   |

dp 的 mesh 覆盖全部卡（`dp_replicate × dp_shard = 卡数`），CP 叠在它上面，所以负载均衡的统计在 dp mesh 上 all-reduce 就能覆盖所有 token。

---

## 5. 训练配置

### 5.1 目标与时间步

| 项目              | 设定                                                         |
|-------------------|--------------------------------------------------------------|
| 训练目标          | Rectified Flow                                               |
| 时间步分布        | waver，权重 uniform，`timestep_range = 1000`                 |
| loss scale        | 10                                                           |
| <!--diff-->shift  | 按样本分辨率：s1024 为 6.0（= 6 × √面积 / 1024）             |
| <!--diff-->分辨率 | s1024 档（面积 ≥ 1024²，宽高比 0.5–2.0），reflection pad 到画布 |

### 5.2 数据（`ds_union_v0`）

每个 batch 只来自一个数据集，ratio 是 batch 份额。所有数据集 batch size 为 16（`get_dataloader(..., batch_size=16)` 统一覆盖），筛选方式都是 s1024 lower_bdd。

| 类别       | 数据集                     | ratio |
|------------|----------------------------|-------|
| <!--diff-->real（55） | pretrain_real   | 32.5  |
| <!--diff-->           | midtrain_real   | 22.5  |
| <!--diff-->SDG（20）  | pretrain_sdg    | 15    |
| <!--diff-->           | midtrain_sdg    | 5     |
| <!--diff-->text（25） | pretrain_text_sdg | 15  |
| <!--diff-->           | midtrain_text_sdg_extra | 5 |
| <!--diff-->           | midtrain_text_sdg | 4.9 |
| <!--diff-->           | pretrain_text_real | 0.1 |

caption：poster 两个数据集用 `caption_sp_for_html_poster_v0`，其余用 hamid dense caption（recover 优先）。

### 5.3 Router 监控（`RouterHealthCallback`，每 100 步）

| 位置   | 内容                                                                                                  |
|--------|-------------------------------------------------------------------------------------------------------|
| <!--diff-->wandb | `max_vio`（全局最大）、`max_vio_mean`（每层最大 vio 的层平均）、`experts_overloaded`（> 5×）、`experts_underloaded`（< 0.2×）、`unbiased_topk_agreement`（均值 / 最小层）、`sigmoid_grad_ratio`（均值 / 最小 expert）、`cold_expert_max` / `cold_expert_mean`（各 expert 冷专家比例的最大 / 平均）、`count_multiplier`；每 1,000 步另加 `experts_mostly_dead_fraction`、`dead_channel_fraction` |
| <!--diff-->文件 | 只存原始数据：`tokens`、`vio`、`unbiased_topk_agreement`、`sigmoid_grad_ratio`、`sigmoid_logit_histogram`（100 bin）、`cold_expert`、`bias`；每 1,000 步另存 `expert_weight_frobenius_norm` |

- 存储格式与推理端 `--compute_vio` 对齐（去掉 timestep 和 cond/uncond 两维），全部读训练权重 `net`，不读 EMA。
- vio = 实际负载 / 均匀负载 − 1。
- 各指标的定义和原理见「Router 健康探针」tab。

<!-- tab: 对照：production v1p7 midtrain -->

## 0. 一览

配置：`cosmos3p5_ga_470bm235b_v1p7_midtrain`（Ultra midtrain v1p7，本设定的初始化 checkpoint 来自这个 run）。

| 项目           | production v1p7 midtrain                                                                   | Cosmos4 T2I Exp000                    |
|----------------|--------------------------------------------------------------------------------------------|---------------------------|
| 模型           | 同一 MoT 结构，多模态：图像、视频、多视角、声音、action、LiDAR、radar、超分             | 只做 t2i                  |
| 初始化         | 接 v1p6（iter 344,064），载入优化器 / scheduler 状态                                       | v1p7 iter 348,032，只载入权重 |
| 优化器         | Dion2WithAuxAdamW                                                                          | 同左                      |
| 学习率         | base lr 1e-4，wsfd                                                                         | 2e-5 / 4e-5 / 1.4e-5，constant |
| Muon 倍率      | `muon_lr_scale = 0.2`                                                                      | 同左                      |
| 负载均衡       | 选择 bias（sign 更新，步长 0.0002，`max_bias = 0.05`）+ LBL（sample，系数 0.04）           | 同左                      |
| 并行           | FSDP2 128 + CP **64**，1024 节点                                                           | FSDP 64 + CP 8，32 节点   |
| 全局 batch     | 64 个 pack / 步，约 35.2M token                                                            | 256 张图 / 步             |
| EMA            | 开，rate 0.10                                                                              | 同左                      |

---

## 1. 网络结构

生成塔和理解塔的主干（层数、hidden、heads、expert 数、top-k、shared expert、sigmoid router）与本设定**完全相同**，见 Exp000 tab 的 §2。差别只在多模态的输入输出和 attention 形式：

| 项目                 | production v1p7 midtrain                                   | Cosmos4 T2I Exp000 |
|----------------------|------------------------------------------------------------|--------------------|
| 模态                 | 图像、视频、多视角视频、声音、action、LiDAR、radar         | 图像（声音投影存在但不激活） |
| 联合注意力           | `multiview`（flex_cudnn，跨视角分解 mask）                 | `two_way`          |
| 额外投影             | `action2llm` / `llm2action`、`lidar2llm` / `llm2lidar`、`radar2llm` / `llm2radar` | 无 |
| 超分（SR）路径       | 有，HR 退化分支                                           | 无                 |
| router 输入中心化    | `none`                                                     | `none`（默认值）   |

---

## 2. 优化器与学习率

### 2.1 全局超参

| 超参                                | production v1p7 midtrain                                        |
|-------------------------------------|-----------------------------------------------------------------|
| 优化器                              | Dion2WithAuxAdamW                                               |
| base lr                             | 1e-4                                                            |
| scheduler                           | wsfd：warmup 2,000 步 → 线性慢降到 0.5487 → 最后 39,590 步线性降到 0，总 791,807 步 |
| iter 348,032 处的 lr 系数           | 0.7918（实际 lr 7.92e-5）                                       |
| `muon_lr_scale`                     | 0.2                                                             |
| Muon 动量 / Nesterov / NS 步数      | 0.95 / 是 / 5                                                   |
| Adam betas / eps                    | (0.9, 0.99) / 1e-11                                             |
| weight decay（二维 / 一维）         | 0.05 / 0.05                                                     |
| grad clip                           | 1.0                                                             |
| `split_expert_gate_up`              | True                                                            |
| `batch_split_expert_ns` / `max_moe_expert_ns_matrices` | True / 36                                    |
| `dion2_allgather_redistribute` / intra group | True / 64                                              |
| `lr_multipliers`                    | action 投影 × 1.0                                               |

### 2.2 各层优化器与 lr 倍率

与 Exp000 §3.2 相同（同一套 `orthogonalize_skip_patterns`）。多出的模态投影：

| 所属       | 参数                                   | 优化器 | lr 倍率 | weight decay |
|------------|----------------------------------------|--------|---------|--------------|
| action     | `action2llm` / `llm2action`            | AdamW  | 1.0     | 0.05         |
| LiDAR      | `lidar2llm` / `llm2lidar`              | AdamW  | 1       | 0.05         |
| radar      | `radar2llm` / `llm2radar`              | AdamW  | 1       | 0.05         |

---

## 3. 训练拓扑

| 维度                    | production v1p7 midtrain                 | Cosmos4 T2I Exp000        |
|-------------------------|------------------------------------------|---------------------------|
| 节点 / 卡               | 1,024 / 4,096（GB200）                   | 32 / 128                  |
| TP / PP / VPP / EP      | 1 / 1 / — / 无                           | 同左                      |
| FSDP（`dp_shard`）      | 128                                      | 64                        |
| HSDP（`dp_replicate`）  | 32                                       | 2                         |
| CP                      | 64                                       | 8                         |
| 每步 pack 数            | 4,096 / 64 = 64                          | 128 / 8 = 16              |
| 每个 pack 的 token 上限 | 非多视角 550K，多视角 1.4M               | 74K                       |
| 每个 pack 的内容        | 打包到上限                               | 16 张 s1024 图            |
| 每步 token（非多视角）  | 64 × 550K = 35.2M                        | 约 0.26–0.6M 图像 token（另加文本） |
| Activation checkpoint   | full                                     | full                      |
| torch.compile           | 开                                       | 开                        |

---

## 4. 训练配置

### 4.1 目标与时间步

| 项目              | production v1p7 midtrain                                        | Cosmos4 T2I Exp000        |
|-------------------|-----------------------------------------------------------------|---------------------------|
| 训练目标          | Rectified Flow                                                  | 同左                      |
| 时间步分布        | waver，权重 uniform，`timestep_range = 1000`                    | 同左                      |
| loss scale        | 10（图像 10，声音 2，LiDAR 10）                                 | 10                        |
| loss reduction    | `global_sample_mean`                                            | 同左                      |
| shift             | 按分辨率：256 → 1.5，480 → 3.5，720 → 6，768 → 6               | 按样本：s1024 → 6.0       |

### 4.2 负载均衡

| 项目              | production v1p7 midtrain              | Cosmos4 T2I Exp000 |
|-------------------|---------------------------------------|--------------------|
| bias 更新步长     | 0.0002                                | 同左               |
| `max_bias`        | 0.05（bias 差最大 0.1，不会出现强制选中 / 淘汰） | 同左     |
| LBL 方式          | `sample`（按样本统计）                | 同左               |
| LBL 系数          | 0.04                                  | 同左               |

### 4.3 数据

多模态混合（图像只是其中一路，图像部分用 Cosmos 3.5 Midtraining image 配方），与本设定的纯 t2i 数据不可直接对比，不展开。

---

## 5. 和 Cosmos4 T2I Exp000 的差异汇总

| 类别     | 项目                         | production v1p7 midtrain     | Cosmos4 T2I Exp000     |
|----------|------------------------------|------------------------------|------------------------|
| 学习率   | scheduler                    | wsfd                         | constant               |
| 训练目标 | shift                        | 按分辨率表                   | 按样本，s1024 → 6.0    |
| 拓扑     | CP / 每个 pack 的 token 上限 | 64 / 550K                    | 8 / 74K                |
| 结构     | 联合注意力                   | multiview                    | two_way                |

<!-- tab: Router 健康探针 -->

## 0. 要回答的问题

生成塔每层 128 个 routed expert + 1 个 shared expert，top-8。router 用 sigmoid：s = sigmoid(z)，z 是 router logit；选 expert 时用 s + bias（aux-free 负载均衡），combine 权重用 s 在选中的 8 个里归一化。探针回答四件事：

1. 负载是否均匀（vio）；
2. 选择有多少是 bias 决定、而不是 logit 决定的（unbiased_topk_agreement）；
3. router 的 sigmoid 饱和了多少，梯度还能不能传回 gate（sigmoid_grad_ratio、sigmoid_logit_histogram）；
4. expert 内部有多少通道已经死掉（由 `expert_weight_frobenius_norm` 判断）。

存储格式与推理端 `--compute_vio` 一致（去掉 timestep 和 cond/uncond 两维），训练端全部读训练权重 `net`，不读 EMA。

## 1. 存储内容（`s3://rundir/router_health/iter_*.pt`）

只存原始数据，key 和推理端一致（推理端多 T 维和 cond/uncond 后缀）：

| key | 形状 / 类型 | 定义 |
|-----|------|------|
| `tokens` | [L,E] int64 | 每个 routed expert 实际分到的真实 token 数（padding 不计） |
| `vio` | [L,E] float32 | tokens / (Σ_e tokens / E) − 1；0 = 均匀，−1 = 没有 token；由 `tokens` 算出，同样不含 padding |
| `unbiased_topk_agreement` | [L] float32 | Σ_token \|实际派发 top-8 ∩ 不加 bias 的 top-8\| / (真实 token 数 × 8)；1 = 完全由 logit 决定，1 − 它 = 被 bias 换掉的比例 |
| `sigmoid_grad_ratio` | [L,E] float32 | 只看选中位置：Σ_{选中 e 的真实 token} s_e(1−s_e) / tokens，即精确的 ds/dz，上限 1/4；tokens = 0 时为 NaN |
| `sigmoid_logit_histogram` | [L,E,100] int32 | 只看选中位置：s 落在 [0, 0.01), [0.01, 0.02), …, [0.99, 1] 的计数；每行之和 = tokens |
| `cold_expert` | [L,E] int32 | 冷专家：e 被选中、但不在不加 bias 的 top-8 里（被 bias 救回来），且 s_e < 0.01 的次数；比例 = cold_expert / tokens |
| `bias` | [L,E] float32 | 记录时刻的 `expert_bias` |
| `expert_weight_frobenius_norm` | [L,E+1,1536,3] float32 | 每 1,000 步一次；每个中间通道的 gate 行、up 行、down 列的 L2 范数，shared expert 在下标 E |

真实 token 数只在内部用作分母，不单独存；需要时可由 Σ_e tokens / 8 还原。

记录频率：每 100 步一次，统计窗口是上一次记录以来的全部训练步。

## 2. 为什么看 s(1−s)

链式法则：

∂L/∂z = ∂L/∂s · s(1−s)，其中 s(1−s) ≤ 1/4（s = 0.5 时取到）。

s(1−s) 就是 sigmoid 把梯度传回 logit 的倍数。s 贴近 0 或 1 时它趋于 0，gate 几乎收不到梯度，router 学不动。`sigmoid_grad_ratio` 按 expert 存它在被选中位置上的均值：没被选中的位置 s 大多接近 0，若对全部 token 平均会被这些位置主导，看不出被选中时 router 还学不学得动。`sigmoid_logit_histogram` 同样只统计被选中位置，可以看出被选中时 s 堆在 0 端还是 1 端。`cold_expert` 统计被 bias 硬塞进 top-8、但 s 不到 0.01 的位置：组合权重约为 0，白占一个名额。

版本说明：exp000_000 / 001 / 002 提交时用的是旧定义（`sigmoid_grad_ratio` 和直方图对全部 token 统计，没有 `cold_expert`），读这三个 run 的 `.pt` 要按旧定义解读。

## 3. 旧做法为什么不能用

旧探针在 logit 和 score 上各插一个恒等的 `autograd.Function`，在反向里把 ‖grad‖² 原地累加到 buffer。为了不让 compile 追踪这个副作用，函数加了 `@torch.compiler.disable`。

问题在于 MoE 前向被包在 activation checkpoint 里。checkpoint 在 compile 下是一个高阶算子，内部要求整段成图、不允许断图；而 `compiler.disable` 恰恰要求断图跳过，两者冲突，训练第一次前向就报 `torch._dynamo.exc.Unsupported`。

现在的统计全部只用前向张量：s 本身前向就有，s(1−s) 也是。不需要反向，就没有这个冲突。

## 4. 统计方式

- 每层 MoE 在训练前向里（`no_grad`）累加：派发计数、真实 token 数（已有的 buffer）；Σ s(1−s) [E]（fp64）；histogram [E,100]（bin = clamp(floor(s × 100), 0, 99)，s = 1 进最后一档）；agreement 命中数 [1]。
- s 用干净的 fp32 sigmoid 分数。不加 bias 的 top-8 直接对 s 取 topk，不复用带噪声的选择分数，以后打开 noisy gating 口径也不变。
- padding token 按 token mask 权重为 0，不参与任何统计。
- callback 每 100 步读出并清零，在全部数据并行 rank 上求和后再相除。
- 只用前向张量和原地累加，和已有的 expert 计数是同一类操作，compile + checkpoint 下整段成图。本地用 `fullgraph=True` 在 checkpoint 内编译验证过：不断图，各项与直接计算一致，padding 被正确排除。

## 5. 计数倍数（`count_multiplier`）

activation checkpoint 为了省显存，反向时会把前向重跑一遍。eager 模式下重跑的前向会再累加一次，绝对计数变成 2 倍；本地测试里开了 torch.compile 后只累加一次。比例类指标（vio、agreement、sigmoid_grad_ratio、归一化后的 histogram）分子分母同倍数，不受影响。原始计数照常存；wandb 上的 `count_multiplier` = Σ_e tokens / (真实 token 数 × 8) 记下实测倍数，正常为 1，和推理端比绝对计数时按它还原。

## 6. 死通道（`expert_weight_frobenius_norm`）

每个 expert 的 FFN 是 input → latent（1536 维）→ input。对每个 latent 通道 j，看三段权重的 L2 范数：gate 行、up 行（routed 由 `gate_up_proj` [E,2I,D] 前后两半拆出，shared 由 [2I,D] 拆出）、down 列（routed `down_proj` [E,D,I]，shared [D,I]）。

- 存的是原始范数，判死放到读数据时做：某段范数 < 同一层全部 E+1 个 expert 同类段范数的中位数（`torch.median`，偶数个时取较小的中间值）× 5%，算近似为 0；中位数为 0 时退化为严格等于 0。
- 近似为 0 的段数 ≥ 2 算死：两段为 0 时三段梯度都消失，永远回不来；只有一段为 0 还能被拉回（比如 shared expert 的 down 初始化为全 0）。
- 中位数取整层而不是单个 expert，避免一个 expert 死了一半以上时自己的中位数失效。
- 训练时参数是 FSDP 的 DTensor：直接在 DTensor 上求平方和，再用 `.full_tensor()` 只取回范数（每层约 2.4MB），不 gather 整个权重。
- wandb 上的 `experts_mostly_dead_fraction`（死通道过半的 expert 占全部 94 × 129 个 expert 的比例）和 `dead_channel_fraction`（死通道占全部 94 × 129 × 1536 个通道的比例）在记录时按上面的规则现算。

## 7. 局限

- `sigmoid_grad_ratio` 是 sigmoid 这一段的放大倍数，不是梯度本身：它不包含 ∂L/∂s 的大小，也不反映 gate 权重梯度。
- 训练端读 `net`，推理端读 EMA 权重。`bias` 是 buffer，不参与 EMA 滑动平均，每步都从 `net` 原样拷进 `net_ema`，两边完全一致，可以直接比。权重两边不同，所以 `expert_weight_frobenius_norm` 不能直接比；router logit 由权重算出，vio、agreement、`sigmoid_grad_ratio` 两边也会有差别。

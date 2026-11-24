# megatron-lm ultra-prod

<style>
:root{--hl:#9a6700}
@media (prefers-color-scheme: dark){:root{--hl:#e3b341}}
.hl,.hl code,.hl strong{color:var(--hl)}
main{max-width:1700px}
figure svg{max-width:min(100%,960px) !important}
</style>

<!-- tab: 461B-A26B Prod Config -->

取自 ultra-prod `b3e5b5602` 的 `production/ultra_461b_phase1.sh`。phase 2 的脚本只在数据和退出步数上不同，见第 7 节。

## 1. 规模和训练计划

| 项       | 值                                                                                |
|----------|-----------------------------------------------------------------------------------|
| 模型     | 461B-A26B：总参数 461B，每个 token 用到约 26B                                     |
| 序列长度 | 32,768 token                                                                      |
| GBS      | 1,024 条序列 × 32,768 = 33,554,432 个 token（2 的 25 次方）                       |
| 总步数   | 745,058 步，共 25T token                                                          |
| TPP      | 约 1,024：25.00T token ÷ 24.4B 个每个 token 用到的参数（不算 embedding 和输出层） |
| phase 1  | 到 step 448,000，15.03T token                                                     |
| phase 2  | step 448,000 到 745,058，共 297,058 步，9.97T token                               |
| seed     | 1234                                                                              |

## 2. 模型结构

| 项                   | 值                                                          |
|----------------------|-------------------------------------------------------------|
| 层数                 | 94                                                          |
| hidden               | 4,096                                                       |
| 哪些层是 MoE         | 第 1 层是普通 MLP（中间维度 13,824），其余 93 层是 MoE      |
| attention head       | 64 个，每个 128 维                                          |
| K/V 分组             | 4 组（grouped-query attention）                             |
| 位置编码             | RoPE，base 10000                                            |
| 窗口注意力           | 窗口 512 个 token                                           |
| 全注意力层           | 第 6、12、…、90 层和第 94 层，共 16 层；这些层不加 RoPE     |
| attention 的其他设置 | Q 和 K 上有 layernorm；softmax 类型是 learnable             |
| 归一化               | RMSNorm，epsilon 1e-6                                       |
| 激活函数             | SwiGLU                                                      |
| 其他                 | 线性层没有 bias；dropout 是 0；embedding 和输出层不共享权重 |
| 词表                 | 151,936，Qwen3-32B 的 tokenizer                             |

## 3. MoE

| 项                       | 值                                                                            |
|--------------------------|-------------------------------------------------------------------------------|
| expert 数                | 512                                                                           |
| 每个 token 选几个        | 16                                                                            |
| expert MLP 的中间维度    | 1,536                                                                         |
| latent 维度              | 2,048（进 expert 之前从 4,096 降下来，出来之后升回去；升回去之前有一个 norm） |
| shared expert 的中间维度 | 1,536                                                                         |
| router 打分              | sigmoid，fp32                                                                 |
| 负载均衡                 | expert bias 加 QBK3（1,000 个 bin，EMA 关），没有 aux loss                    |
| top-k 缩放系数           | 2.5                                                                           |

## 4. 并行布局

1,024 个节点，每个节点 4 个 GPU，共 4,096 个 rank。

| 项                                     | 值                                              |
|----------------------------------------|-------------------------------------------------|
| TP                                     | 1                                               |
| CP                                     | 4，通信方式 a2a                                 |
| PP                                     | 4，共 28 个 pipeline stage（每个 PP rank 7 个） |
| EP                                     | 16                                              |
| DP                                     | 256                                             |
| micro batch                            | 1 条序列；每个 rank 每步 4 个 micro-batch       |
| 每个 rank 每个 micro-batch 的 token 数 | 8,192，上限 8,448                               |

pipeline 布局（`E` 是 embedding，`t` 是一层，`L` 是 loss，竖线分开各个 stage）：

```
Ett|tt|ttt|(ttt|)*8,(tttt|)*15,ttt|L
```

## 5. 优化器和学习率

| 项                               | 值                                                                 |
|----------------------------------|--------------------------------------------------------------------|
| 权重矩阵                         | MuonH：momentum 0.95，Nesterov，5 步 Newton-Schulz（quintic 系数） |
| router                           | AdamH                                                              |
| 其余参数（embedding、各种 gain） | Adam：beta 0.9 和 0.95，epsilon 1e-8，weight decay 0               |
| peak LR                          | 2.8e-3                                                             |
| LR 计划                          | 没有 warmup，线性衰减到 2.8e-5，衰减跨越全部 745,058 步            |
| 梯度裁剪                         | 1.0                                                                |
| 初始化                           | kaiming uniform；embedding 的 std 是 1e-4；输出层的 std 是 0.02    |
| optimizer 的实现                 | LayerWise；批量更新，范数逐矩阵算；Newton-Schulz 用单一内存布局    |

## 6. KD

| 项            | 值                           |
|---------------|------------------------------|
| teacher cache | `tc_full/mimo-v2.5-pro-base` |
| alpha         | 0.8                          |
| top-k         | 64                           |
| temperature   | 1.0                          |
| tail          | sampled，4 个采样            |

## 7. 数据

| 项       | phase 1                                                                                       | phase 2                                         |
|----------|-----------------------------------------------------------------------------------------------|-------------------------------------------------|
| 训练数据 | pack plan `prepack_tcfull_snap1120_1421_rtf500_461b_p1_dedup_15p033T_W32768_first_fit_B8W_s1` | pack plan 还没有建，脚本会在这里停下            |
| blend    | `blend_phase1_ultra_v3_dedup_valv2.json`                                                      | `blend_461b_phase2_lightning_papers_valv2.json` |
| 退出步数 | 448,000                                                                                       | 745,058                                         |

两个 phase 相同的设置：

| 项                              | 值                                   |
|---------------------------------|--------------------------------------|
| EOD 位置不算 loss               | 开                                   |
| label 是 EOD 的位置算 loss      | 开                                   |
| token 不一致的上限              | 0                                    |
| 文档之间互不可见                | 开                                   |
| DataLoader worker               | 4 个                                 |
| 一次读超过多久打日志 / 结束 job | 10 秒 / 3,000 秒                     |
| validation                      | 每 1,000 步一次，每次 8 个 iteration |

## 8. 精度和显存

| 项            | 值                            |
|---------------|-------------------------------|
| 精度          | BF16                          |
| MXFP8         | 不开                          |
| 梯度汇总      | BF16，NCCL 固定用树形顺序     |
| 选择性重算    | `moe_act`、`layernorm`、`mlp` |
| expert 的 fc1 | 不保留输出，反向时重算        |

## 9. throughput stack

| 项             | 值                                                                                          |
|----------------|---------------------------------------------------------------------------------------------|
| token 分发     | HybridEP：dispatch 和 combine 用 48 个 SM，准备元数据用 32 个 SM，combine 每块 128 个 token |
| NVLink 域      | 16 个 rank，即同一个机架里连续的 4 个节点                                                   |
| 接收预算       | 3.0，超出时整步重放                                                                         |
| MoE 的流程     | 捕获成 CUDA graph：1 个 chunk，预热 1 步，shared expert 也在里面                            |
| paged stash    | 开，策略 `intermediates`                                                                    |
| attention      | 捕获成 CUDA graph，最多 192 条打包的序列                                                    |
| CP 的 a2a      | 快速打包、快速解包、K/V 合并                                                                |
| 其他           | query 的快速拷贝；梯度汇总和反向重叠，6 个 bucket                                           |
| overlay 里的库 | cuDNN 9.26.1.1、cuBLAS 13.6.3.23、打过补丁的 Transformer Engine、打过补丁的 DeepEP          |

## 10. checkpoint、日志和防护

| 项                   | 值                                                                               |
|----------------------|----------------------------------------------------------------------------------|
| 保存                 | 每 250 步一次；每 2,000 步的那一个长期保留；格式 `torch_dist`                    |
| 日志                 | 每 10 步一行                                                                     |
| TensorBoard 和 W&B   | 每 10 步写一次，loss 每一步都有点                                                |
| W&B                  | project `cosmos3_transformer`，entity `cosmos-lab`                               |
| step watchdog        | 一步 45 分钟没有进展就结束；启动阶段给 180 分钟                                  |
| 进程组超时           | 60 分钟                                                                          |
| job 自己保存并退出   | 运行 2,850 分钟（47.5 小时）时                                                   |
| 副本权重的 hash 检查 | 每 20,000 步；LayerWise 的 hash 每 1,000 步                                      |
| run 目录的 MDT       | 固定在父目录所在的那个 MDT 上；run 目录或 `checkpoints/` 落在 MDT 9 上就拒绝启动 |
| 启动前读库           | 每个 rank 先在自己的节点上读 overlay 的 5 个库文件，读不了就不启动               |

## 11. 集群

| 项                                  | 值                                                                                  |
|-------------------------------------|-------------------------------------------------------------------------------------|
| 节点                                | 1,024 个，每个节点 4 个 task、4 个 GPU                                              |
| 时限                                | 48 小时                                                                             |
| partition                           | `batch_long`                                                                        |
| account / reservation / QOS / wckey | `cosmos_base_training` / `sla_res_quota` / `normal` / `p0`                          |
| segment                             | 4                                                                                   |
| 排除的节点                          | `nvl72d189-t11`、`nvl72d298-t08`、`nvl72d116-t02`、`nvl72d208-t16`、`nvl72d034-t14` |
| 同名 job                            | 一次只跑一个（`--dependency=singleton`）                                            |
| job 名                              | `ultra461b_muonh_kd_phase1`                                                         |
| run 目录                            | `cosmos_base_training/users/boxiangw/runs/ultra461b_muonh_kd_qbk3`                  |

<!-- tab: 启动检查 -->

461B phase 1 一次正常启动里的检查，按先后顺序。取自 ultra-prod `b3e5b5602` 的 `production/ultra_461b_phase1.sh` 和入口 `examples/hyperp_layerwise/pretrain_hyperp_layerwise.py`。

## 1. 启动脚本：分到节点之后、`srun` 之前

只在 job 的第一个节点上跑，这时一个 rank 都还没起。任何一项不过，脚本就 `exit 1`。前 4 项在提交之前也能查：`DRY_RUN=1 bash production/ultra_461b_phase1.sh`。

| 顺序                                       | 检查                                                                                                                                                                           | 防什么                                                                                             |
|--------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| 1                                          | 所有输入都存在：入口、`env.sh`、ladder 的 `hyperp` 和 `kd` 两个包、`tokenizer.json`、blend、pack plan 的 `manifest.json`、teacher cache 目录、W&B key 文件                     | 缺入口说明不是从 checkout 的根目录提交的                                                           |
| <span style="color:var(--muted)">2</span>  | <span style="color:var(--muted)">W&B key 文件的第一行有 key</span>                                                                                                             | <span style="color:var(--muted)">W&B 连不上</span>                                                 |
| 3                                          | <span class="hl">overlay 里的库逐个文件核对 sha256（`production/overlays/verify_overlays.sh`）：cuDNN 9.26.1.1、cuBLAS 13.6.3.23、Transformer Engine、DeepEP / HybridEP</span> | 库不是验证过的那一份 build                                                                         |
| 4                                          | checkout 的代码认识 `--moe-router-qbk3`                                                                                                                                        | 代码比脚本旧时，4,096 个 rank 会在分到节点之后一起死在参数解析上                                   |
| 5                                          | tracker（`latest_checkpointed_iteration.txt`）里是纯数字                                                                                                                       | Megatron 只写纯数字，别的内容一律拒绝                                                              |
| 6                                          | `latest_train_state.pt` 和 tracker 指向的那个 `iter_<步数>/train_state.pt` 逐字节相同                                                                                          | Megatron 优先读前者；两者不一致时会从另一步继续                                                    |
| 7                                          | tracker 已经到 448,000 时：打印 phase 1 已完成，`exit 0`，不训练                                                                                                               | 过了边界 Megatron 会开一个新 phase，从第一条 sample 重读 phase 1 的数据                            |
| <span style="color:var(--muted)">8</span>  | <span style="color:var(--muted)">必须用 `sbatch` 提交（`SLURM_JOB_ID` 有值）</span>                                                                                            | <span style="color:var(--muted)">直接用 bash 跑</span>                                             |
| 9                                          | run 目录和 `checkpoints/` 不在 MDT 9 上；`lfs getdirstripe` 读不出父目录的 MDT 也停                                                                                            | MDT 9 在 11-13 变成只读并停止响应过，落在它上面的保存会让 job 结束                                 |
| <span style="color:var(--muted)">10</span> | <span style="color:var(--muted)">node 0 报出 rendezvous 的主机名和一个空闲端口</span>                                                                                          | <span style="color:var(--muted)">这个集群上 rank 0 所在的 node 0 不是节点列表排序后的第一个</span> |

- 第 9 项同时做一件事：run 目录建在父目录所在的 MDT 上，并设默认布局，让之后在它下面建的东西都留在这个 MDT。不这样做的话，Lustre 会把新的子目录轮流分给 16 个 MDT，每 16 个 `iter_*` 就有一个落在 MDT 9。
- 第 9 项之后，脚本把 checkout 的 HEAD、`git status`、`git diff`、所有路径、overlay 的核对结果、环境变量、参数和命令写进 `logs/phase1/*.env.log`，然后才 `srun`。
- 脚本开头是 `set -euo pipefail`：任何一条命令失败，脚本都会停下。

## 2. 每个 rank：Python 启动之前

- <span class="hl">每个 rank 先在自己的节点上读 5 个文件的前 64 KiB，读不了就 `exit 1`</span>：`libcublas.so.13`、`libcublasLt.so.13`、`libcudnn.so.9`、Transformer Engine 的 `grouped_linear.py`、HybridEP 的扩展模块。
- **防什么。** 第 1 节的 sha256 只在第一个节点上核对。某个节点读不到 overlay 时（11-15 的 Lustre client 故障），进程会从搜索路径的后面加载环境自带的 cuBLAS 13.1.1.3（BF16 有 bug 的那一版）和原版 Transformer Engine，然后不出一声地训练下去。
- **一个 rank 停，整个 job 停。** rank 是用 `srun --kill-on-bad-exit=1` 起的：任何一个 rank 以非 0 退出，job 立刻结束。后面每一项"停"都靠它从一个 rank 变成整个 job。

## 3. 入口：建任何东西之前

每个 rank 都跑，这时进程组、模型、数据都还没建。

| 日志里的标记                                                  | 查什么                                                                                        | 不过的时候                                                  |
|---------------------------------------------------------------|-----------------------------------------------------------------------------------------------|-------------------------------------------------------------|
| `[pretrain_hyperp_layerwise] cannot run with these arguments` | 参数之间是否自洽                                                                              | 所有问题列在一个块里，退出                                  |
| <span class="hl">`[checkpoint-dir]`</span>                    | <span class="hl">这次启动的起始步数，和 checkpoint 目录里实际有的东西对不对得上</span>        | rank 0 打印原因和处理办法，所有 rank 退出；磁盘上什么都不动 |
| `[kd-recipe]`                                                 | KD 设置就是定下来的 recipe                                                                    | 问题列在 `[kd-packplan]` 的块里，退出                       |
| `[kd-packplan]`                                               | 走 pack plan 的 KD 参数自洽：alpha 在 0 到 1 之间，带了 `--dataloader-inter-document-masking` | 所有问题列在一个块里，退出                                  |

通过时，`[checkpoint-dir]` 那一行写出从哪一步起跑、目录里完整的和没存完的 checkpoint 各有几个；`[kd-recipe]` 那一行写 on the recipe of record。

**参数检查里和 461B 有关的几条。**

- CP 用 a2a 时，query head 和 K/V head 的个数都要能被 CP 整除。不在这里查的话，TE 要到第一次注意力调用才 assert。
- PP 大于 1 时，embedding 和输出层不能共享权重。
- 三个 MuonH 拆分开关（`--hyperp-split-qkv`、`--hyperp-split-gate-up-spheres`、`--hyperp-dense-blocks`）要求 Megatron 自己的 optimizer 类和 TP 1。
- batched MuonH 更新必须写明 norm 模式（`--hyperp-muonh-norms`），没有默认值。
- 旧的环境变量（`HYPERP_MUONH_FOREACH`、`HYPERP_MUONH_NORMS`、`HYPERP_NS_LAYOUT`）还设着，而参数没带对应的开关：拒绝。
- 开了 expert bias、更新率是 0、又没带 `--moe-router-qbk3`：拒绝，因为没有任何东西会更新这个 bias。
- watchdog 的两个分钟数合法，启动阶段的不小于训练阶段的。

**`[checkpoint-dir]` 拒绝的六种情况。**

1. 这次启动什么都不加载，而 `--save` 或 `--load` 目录里有能加载的 checkpoint。两个 tracker 文件丢了、`iter_*` 还在，就是这一种。
2. 会把 `--save` 里的 checkpoint 甩在后面或者覆盖掉：目录里有比要加载的那一步更新的完整 checkpoint。
3. 要加载的那一步没有 `iter_` 目录，或者目录里没有 Megatron 能加载的文件，或者不完整（没有 `train_state.pt`）。
4. `--save` 里有 checkpoint，而 `--load` 是另一个目录。
5. 目录或文件在，但列不出、读不了、打不开。Megatron 会把它当成不存在。
6. Megatron 要从中读步数的文件在，但里面不是步数。

**`[kd-recipe]` 查的内容。**

- recipe 是 alpha 0.8、top-64、temperature 1.0、tail 用存好的 4 个采样。这几个 flag 必须写在命令行上，不能靠默认值。
- pack plan 上必须是 `--pack-plan-max-token-mismatch 0`，并带 `--pack-plan-eod-mask-loss`。
- 没有设会改变 teacher 贡献的环境变量：`LADDER_KD_ALLOW_MISSING_PREFIX`、`LADDER_KD_MAX_SEGMENTS`、小于 1 的 `PACK_PLAN_MIN_KD_COVERAGE`、`HYPERP_KD_SLICE_NEGCTL`。
- teacher cache 的第一个 unit 里有采样文件；cache 的 meta 读不了就停。
- teacher 是按固定的 32K 块打分的，块前面没有上下文，所以不带 pack plan 的 on-the-fly KD 算偏离 recipe。
- 任何一项偏离 recipe，只有带 `--kd-off-recipe 原因` 才能跑。production 脚本不带。

## 4. 建模型、建 optimizer、加载 checkpoint、建数据

按 Megatron 启动的先后顺序。

| 阶段            | 日志里的标记                                            | 查什么                                                                                                                                                                                                                             | 不过的时候                                                                                 |
|-----------------|---------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| 模型包好之后    | <span class="hl">`[grad-reduce-check]`</span>           | <span class="hl">BF16 梯度汇总的自测</span>：在模型自己的汇总组上（dense 是 1,024 个 rank 的 dp_cp 组，expert 是 64 个 rank 的 expert-DP 组），按真实的 bucket 大小，把同号的 BF16 值做一次 BF16 all-reduce，和 fp32 all-reduce 比 | 平均误差或 rms 超过 3% 就拒绝；组里多于 128 个 rank 时，rms 超过 ring 顺序的 0.75 倍也拒绝 |
| 建 optimizer    | `[hyperball] SPLIT GATE UP`、`[hyperball] DENSE BLOCKS` | 三个拆分开关真的作用到了每个该拆的权重：`linear_qkv`、fused SwiGLU 的 fc1、dense 的 fc1 和 fc2 都带着拆分用的标记                                                                                                                  | 有不带标记的就停；否则它会被当成一个矩阵更新，不报错                                       |
| 加载 checkpoint | Megatron 自己的 assert                                  | 层数、hidden size、head 数、`--moe-router-qbk3` 和它的 bins / EMA、global batch size，和 checkpoint 里存的参数相同                                                                                                                 | 停                                                                                         |
| 加载 checkpoint | `[hyperp]`                                              | `--hyperp-init-routed-fc2-depth-scale 0` 和 checkpoint 里权重当初的抽法一致                                                                                                                                                        | 不一致就拒绝                                                                               |
| 加载 checkpoint | `[kd-recipe]`                                           | KD 的设置（开关、alpha、top-k、temperature、tail、采样数）和存这个 checkpoint 的那次相同                                                                                                                                           | 停，除非带 `--kd-change-at-resume 原因`                                                    |
| 加载 checkpoint | `[finite-guard]`                                        | 加载进来的 model 和 optimizer state 全部是有限值，绝对值不超过 1e9                                                                                                                                                                 | 拒绝，什么都不训练、不写                                                                   |
| 建数据          | `[pack-plan] train =`                                   | plan 能不能喂这个 run                                                                                                                                                                                                              | 所有问题列在一个块里，停                                                                   |

- `SPLIT GATE UP` 还要人看一眼：各 rank 这一行里的数加起来应该是 47,710（93 × 512 + 93 + 1），`DENSE BLOCKS` 应该恰好有一个 rank 报 dense fc1、一个 rank 报 dense fc2。这个总数代码不查。
- 续跑时三个拆分开关和 checkpoint 里存的不一样：只打印一行 `[hyperball] WARNING`，不停。

**`[pack-plan]` 查的内容。**

- 每个 rank：plan 的格式是 `dpl.pack_plan_32k/1`；一行的长度等于 `--seq-length`；行数不少于这个 phase 要读的 sample 数（plan 有 458,784,768 行，phase 1 读 458,752,000 条）；manifest 里各 shard 的起始行号对得上；run 的 train list 和打包这个 plan 用的 blend 相同；前 64 行里的文档都以同一个 EOD id 结尾。
- 只有 rank 0：每个 shard 的 `blocks.npy` 和 `nblocks.npy` 都在，大小和 manifest 记录的一致；每个 prefix 的 `.idx` 文件头是 int32 token 的索引。
- 读 teacher 的 rank 和 rank 0：`--kd-cache-dir` 是 plan 记录的 teacher root；第一个 teacher unit 的 `meta.json` 是 `dpl.teacher_cache/2.2`，k 64、m 4，temperature 相同，window 是 32,769 且块前没有上下文，EOD id 和语料的相同，vocab_limit 不超过 padded vocab。

## 5. 第一步

| 日志里的标记                            | 什么时候                                              | 查什么                                                                                                                                               | 不过的时候                          |
|-----------------------------------------|-------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------|
| `[row-guard]`                           | 第一个训练步和第一个 evaluation batch，每次启动各一次 | 数据并行的 256 个副本拿到的行互不相同：至少 90%，即 231 个；语料里本来就重复的行允许                                                                 | 前向之前停                          |
| `[row-guard]`                           | 每一步的前向之前                                      | 同一条 sample 的各个 pipeline stage、各个 CP rank 读的是同一行（比 token 和文档边界的摘要）                                                          | 前向之前停                          |
| `[row-guard]`                           | 每一步的前向过程中                                    | 一个 rank 的各个 model chunk 读的是这一步的那一行                                                                                                    | 这个 chunk 开始算之前停             |
| `[layerwise hash]`                      | 第一次更新之前和之后                                  | 每个参数和 persistent buffer 的指纹在组内相同：dense 在 dp_cp 组里比，expert 在 expert-DP 组里比                                                     | 所有 rank 停，这个状态不存          |
| <span class="hl">`[kd-packplan]`</span> | 每个训练 micro-batch，算 loss 之前                    | <span class="hl">带着 teacher 行；按 CP 切完之后，每个 teacher 行记录的下一个 token 就是它那个位置的 label；有 loss 的位置 teacher 覆盖率是 1</span> | 停，不会退化成只训 CE               |
| `[pack-plan]`                           | 每读一行                                              | teacher 行和 token 对不上的个数是 0；teacher 行内容的七条规则；每个 unit 第一次读到时查它的 `meta.json`                                              | 停，写出是 plan 的哪一行、哪个 rank |

第一次 `[layerwise hash]` 只说明加载给了每个 rank 相同的值。

## 6. 启动时装上、训练中一直在查的

| 日志里的标记                 | 什么时候                            | 查什么                                                                                                                                                          |
|------------------------------|-------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `[step-watchdog]`            | 从入口的第一行起                    | 一个 rank 45 分钟没有完成一个训练步、一个 evaluation 步或日志里一个带时间的里程碑，就把所有线程的调用栈写出来并退出；这个 job 的第一个训练步返回之前是 180 分钟 |
| NaN / Inf 检查               | 每一步记在 GPU 上，每 10 步读一次   | loss 和各 rank 自己的梯度；仍然会让 run 停，最多晚 10 步                                                                                                        |
| `[finite-guard]`             | 每一步更新之前；每次保存之前        | 汇总后的梯度范数不是有限值或超过 1e12：不更新、不保存。state 里有非有限值或超过 1e9：这个 checkpoint 不写，什么都不删                                           |
| `[layerwise hash]`           | 每 1,000 步的更新之前；每次保存之前 | 和第 5 节相同                                                                                                                                                   |
| Megatron 自带的副本权重 hash | 每 20,000 步                        | 数据并行副本的权重一致                                                                                                                                          |
| `[pack-plan]`                | 每次读文件                          | 一次读 10 秒没返回就记下是哪个文件；3,000 秒没返回，这个进程自己结束                                                                                            |
| 进程组超时                   | 每个 collective                     | 60 分钟                                                                                                                                                         |

<span style="color:var(--muted)">启动时还有两行不是检查：`[per-step-loss]`（每一步的 loss 都写进 TensorBoard / W&B）和 `[mem world-max]`（每 10 步报一次全集群的显存峰值和 EP 路由的不均衡）。</span>

## 7. 其他三个脚本的差别

| 脚本                                         | 和上面不同的地方                                                                                                                                                                                                                 |
|----------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `ultra_461b_phase2.sh`                       | 多两项：`PACK_PLAN` 是空的就拒绝；tracker 还没到 448,000 就拒绝，要先跑 phase 1。其余相同                                                                                                                                        |
| `ultra_59b_phase1.sh`、`ultra_59b_phase2.sh` | 没有 overlay 的 sha256 核对，没有每个 rank 读库的那一步，没有 MDT 那一项；梯度用 fp32 汇总，所以 `[grad-reduce-check]` 没有可测的组；watchdog 是 30 和 120 分钟；没有 `[per-step-loss]`。phase 2 同样要求 tracker 先到自己的边界 |

<!-- tab: MR 变更 -->

2026-11-22 01:25 更新。仓库 `boxiangw/megatron-lm`。范围：从 11-20 0 点的 ultra-prod（`30e01c389`）到现在的 ultra-prod（`b3e5b5602`，11-22 00:28），共 57 个 commit，从新到旧逐个 MR 说明，最新的在最上面。<span class="hl">黄色的条目是重要改动。</span><span style="color:var(--muted)">灰色的条目是次要改动：加一个参数、排除节点、改注释这一类。</span>

## 1. 现在的状态（11-22 01:20）

- <span class="hl">**ultra-prod 现在是 `b3e5b5602`**（11-22 00:28）。</span>11-21 晚上到 11-22 凌晨合进去三个 MR：23:07 的 !70（连同 !66 的 cuBLAS 和 !72 的 run 目录修补），23:47 的 !71（六个防护），00:28 的 !73（每一步的 loss 都写进 TensorBoard 和 W&B）。

## 2. 这条线长什么样

一条直线，没有分叉，最新的在最上面。现在全部都在 ultra-prod 里。

```
 ┌─ !73   11-22 00:28  已合并   每一步的 loss 都写进 TensorBoard / W&B      ← ultra-prod 现在在这里（b3e5b5602）
 ├─ !71   11-21 23:47  已合并   六个防护：出问题就停，不再悄悄训练下去
 ├─ !70   11-21 23:07  已合并   461B 启动前的修复（带着 !72 和 !66 一起合进来）
 ├─ !72   11-21 22:24  随 !70 合并   run 目录固定在一个 MDT 上的那段：补两个漏洞
 ├─ !66   11-21 13:19  随 !70 合并   cuBLAS 13.6.3.23
 ├─ !65   11-21 03:21  已合并   461B 每个 phase 一个脚本
 ├─ !63   11-21 02:47  已合并   pack plan 在 PP > 1 的补充检查
 ├─ !64   11-20 23:10  已合并   !47 的 review 遗留项
 ├─ !47   11-20 21:44  已合并   E2X throughput stack 第 2、3 层
 ├─ !61   11-20 16:36  已合并   461B 读 pack plan，pack plan KD 支持 PP > 1
 ├─ !60   11-20 14:01  已合并   461B 最后一层全注意力 + fp32 梯度汇总
 ├─ !48   11-20 13:58  已合并   59B 长上下文
 ├─ !55   11-20 12:48  已合并   DocumentRange 取单个文档号
30e01c389  11-19 23:35  起点（ultra-prod）
```

## 3. 总表

| 时间        | MR   | 作者           | 状态        | 一句话                                                                                       | 规模                               | 动了 `megatron/` 吗                           |
|-------------|------|----------------|-------------|----------------------------------------------------------------------------------------------|------------------------------------|-----------------------------------------------|
| 11-22 00:28 | !73  | Boxiang        | 已合并      | 461B 每一步的 loss 都写进 TensorBoard / W&B，记录间隔仍然是 10 步                            | 7 个文件，+274 −3                  | 否                                            |
| 11-21 23:47 | !71  | Runlong 的分支 | 已合并      | 六个防护：重启检查、step watchdog、finite guard、replica 检查、teacher 行内容检查、row guard | 43 个文件，+7,607 −387             | 是：7 个文件，包括 `pack_plan_dataset.py`     |
| 11-21 23:07 | !70  | Boxiang        | 已合并      | 461B 启动前的修复，peak LR 2.8e-3                                                            | 11 个文件，+422 −89（含 !66、!72） | 否                                            |
| 11-21 22:24 | !72  | Runlong 的分支 | 随 !70 合并 | run 目录固定 MDT 的那段补两个漏洞                                                            | 4 个文件，+139 −24                 | 否                                            |
| 11-21 13:19 | !66  | Boxiang        | 随 !70 合并 | overlay 的 cuBLAS 换成 13.6.3.23                                                             | 2 个 commit                        | 否                                            |
| 11-21 03:21 | !65  | Boxiang        | 已合并      | 461B 每个 phase 只留一个脚本，stack 并进正式脚本                                             | 12 个文件，+1,108 −958             | 否                                            |
| 11-21 02:47 | !63  | Runlong 的分支 | 已合并      | pack plan 在 PP > 1 时 rank 0 检查 teacher root；GPU 检查记录                                | 10 个文件，+297 −54                | 是：`pack_plan_dataset.py`、`arguments.py`    |
| 11-20 23:10 | !64  | Boxiang        | 已合并      | !47 review 留下的五项                                                                        | 19 个文件，+1,635 −282             | 只有 `hyperball.py`                           |
| 11-20 21:44 | !47  | Yufan Huang    | 已合并      | E2X throughput stack 第 2、3 层（不含 MXFP8）                                                | 65 个文件，+7,902 −291             | 是：moe、distributed、optimizer 等很多        |
| 11-20 16:36 | !61  | Boxiang        | 已合并      | 461B 改读 pack plan；pack plan KD 支持 PP > 1                                                | 11 个文件，+593 −152               | 是：`pack_plan_dataset.py`、`pretrain_gpt.py` |
| 11-20 14:01 | !60  | Boxiang        | 已合并      | 461B 最后一层改成全注意力层，梯度用 fp32 汇总                                                | 5 个文件，+100 −24                 | 否                                            |
| 11-20 13:58 | !48  | Boxiang        | 已合并      | 59B 长上下文：262,144 和 1,048,576 token 两个阶段                                            | 15 个文件，+6,637                  | 是：attention、`gpt_dataset.py`、arguments    |
| 11-20 12:48 | !55  | Boxiang        | 已合并      | `DocumentRange` 取单个文档号时不再建整个数组                                                 | 2 个文件，+43                      | 是：`megatron_dataset.py`                     |

!66、!70、!72 只改了 `production/` 的脚本、overlay、README 和 `examples/hyperp_layerwise/` 的测试。11-21 03:21 之后动了 `megatron/` 的只有 !71：7 个文件，其中 dataloader 的 `pack_plan_dataset.py` 是 +141 −15。

## 4. !73：每一步的 loss 都写进 TensorBoard / W&B

Boxiang，合并时压成 1 个 commit（`848eadcbf`），7 个文件，+274 −3。没有动 `megatron/`。

**要解决的问题。** 461B 的脚本每 10 步往 TensorBoard 和 W&B 写一次，所以 loss 曲线每 10 步才有一个点。想要每一步都有点，最直接的办法是把间隔改成 1，但这样会变慢：512 节点上实测每步 3.416 秒，间隔 10 时是 3.268 和 3.297 秒，慢 4.1%（job 95306）。原因是间隔为 1 时，负责写日志的 rank 每一步都要把 loss 从 GPU 读回来，参数范数也要每一步算一次。

**做法**（新文件 `examples/hyperp_layerwise/per_step_loss.py`，入口参数 `--hyperp-per-step-loss`）。

- 间隔仍然是 10。中间的 9 步，负责写日志的 rank 只把这一步的 loss 留在 GPU 上，不读回来。
- 到第 10 步，把留着的 9 步一次读回来，按步数顺序写进 TensorBoard 和 W&B，用的是和原来一样的名字。第 10 步本身照原来的方式写。
- 学习率、梯度范数、参数范数还是每 10 步写一次。
- 461B 的两个脚本固定带这个参数。59B 和长上下文的脚本没有变。

**实测**（512 节点，global batch 512，每次 200 步，同一批节点上依次跑；job 95762、95921）。

| 顺序   | 带不带这个参数   | 每步秒数   | 第 200 步的 lm loss   |
|--------|------------------|------------|-----------------------|
| 之前   | 不带             | 3.306      | —                     |
| 之前   | 不带             | 3.326      | 3.2036                |
| 这次   | 带               | 3.281      | 3.1941                |
| 之后   | 不带             | 3.3        | 3.1922                |

- 步时间没有可测量的差别。
- 200 步里 TensorBoard 有 200 个 `lm loss` 点（不带这个参数是 20 个）；学习率和参数范数仍然是 20 个点。
- 每 10 个逐步的点取平均，和日志里那一行的 10 步平均值相差不超过 7e-7。

**限制。**

- 一个点最多晚 9 步才出现在 TensorBoard 和 W&B 里。
- 进程如果死在两个第 10 步之间，最后那几步的点不会被写出去。
- GPU 上跑的是 `379f79c14`（!70 合并前的分支）加上这个改动，不是合并后的这个 commit。合并时，合并后的这个 commit 还没有在 GPU 上跑过。

## 5. !71：六个防护（出问题就停，不再悄悄训练下去）

分支 `runlong/ultra-prod-guards`，合并时压成 1 个 commit（`39c97e4bc`），43 个文件，+7,607 −387。

**为什么。** 11-20 的 GPU 验证找到六种情况：production run 出了错，但日志里一行都不会多。每一种都在 GPU 上复现过，这个 MR 给每种加一个防护。

1. **重启检查**（`checkpoint_dir_guard.py`）。原来：run 目录里两个 tracker 文件都丢了、但 `iter_*` 还在时，启动会从随机权重、step 0 重新开始，并覆盖掉这个 run 的 checkpoint。现在：建任何东西之前，先把这次启动的起始步数和目录里实际有的东西对一下；会覆盖或者会从错误步数继续的启动被拒绝，磁盘上什么都不动。
2. **step watchdog 扩展**。原来只给训练步计时。现在每个 rank 从入口的第一行起就有一个计时器，覆盖启动、训练步、evaluation 和保存；超时没有进展时，每个在等的 rank 打印调用栈，job 自己结束。461B 的两个脚本从 !70 的 65 分钟改成 45 分钟，启动阶段另给 180 分钟；59B 和长上下文脚本是 30 和 120 分钟。
3. <span class="hl">**finite guard**（`megatron/core/optimizer/finite_guard.py`）。</span>原来：逐 rank 检查之后出现的一个 NaN，一步之后会让所有参数变成 NaN，并被存成最新的 checkpoint。现在：汇总后的梯度范数不是有限值时，不更新也不保存；每次保存和加载都检查状态；router 的平衡 bias 在它自己的更新里检查。
4. **replica 检查**（`replica_check.py`）。原来：数据并行的副本之间不一致，只会打印一行。现在：每 1,000 步和每次保存前，比较每个参数和 buffer 的指纹，对不上就停，并写出是哪个 rank。每次检查 0.3 到 1.3 秒。
5. <span class="hl">**teacher 行内容检查**（`teacher_row_checks.py`、`pack_plan_dataset.py`）。</span>原来：cache 里一块损坏的 teacher 行会被当成 teacher 的输出来训练，任何 loss 曲线都看不出来。现在：每读一块就按七条规则检查（见下），第一块不通过的就让 run 停下，并写出是哪个 unit 的哪些行。
6. **row guard**（`row_guard.py`）。原来：没有任何东西比较同一步里各个 pipeline stage、CP rank、model chunk 拿到的数据。现在：前向之前，在每个组里比较每个 micro-batch 的摘要；数据并行的副本必须拿到不同的行。对不上就在更新之前停下。

**teacher 行内容检查的七条规则**（合并进来的代码是七条；MR 描述里写的"五条"是旧的说法）。每读一块 teacher 行，七个行文件都会读，不管 KD 用哪种 tail。

```
teacher 行内容检查
├─ id 是否合理
│   ├─ id_range    top-64 的 id、4 个采样的 id、记录的下一个 token，都要小于这个 unit 的 vocab_limit
│   ├─ id_repeat   一行的 64 个 id 互不相同
│   └─ rank        下一个 token 的记录是 id 和 rank：rank 在 0..63 时，top-64 的第 rank 个 id 必须就是它；
│                  rank 是 255 时，它不能出现在这 64 个 id 里；其他 rank 值一律不通过
├─ 概率是否合理
│   ├─ logp_order  64 个 log-prob 都是有限值、不大于 0、从大到小排列
│   ├─ mass        64 个概率之和加上 tail 的概率，和 1 相差不超过 0.01；tail 的 log-prob 不大于 0
│   └─ next_logp   log p_y 是有限值；rank 小于 64 时必须和 top-64 第 rank 列的 log-prob 逐位相同，
│                  否则不能大于第 63 列
└─ tail 的 4 个采样是否合理
    └─ draws       采样的 id 不在 top-64 里；它的 log-prob 是有限值，不大于第 63 列，也不大于 tail 的总质量；
                   id 相同的采样 log-prob 相同；采到下一个 token 时，log-prob 必须等于 log p_y
```

- **什么时候停。** 一块里有不通过的行，而且这一行本来会被用来训练（loss 打开、token 检查没有丢掉它），run 就停下，并写出 unit、行号、哪条规则、plan 的哪一行、哪个 rank。没有任何参数能放行。

**正常的 run 要付出什么。**

- 日志：每个防护启动时一行，每次 replica 检查、每次保存和加载各一行，别的没有。
- 数值：冻结权重（学习率 0）时，10 步的 lm loss、kd loss 等和原来的 ultra-prod 完全相同，59B 布局（8 节点）、461B 布局（16 节点）、461B 带 stack 三种都测了。
- 速度：步时间的中位数在 run 之间的波动范围内（59B 1,129 对 1,126 ms；461B 3,640 对 3,699 ms；461B 带 stack 1,699 对 1,714 ms）。

**验证。**

- CPU：`examples/hyperp_layerwise` 下 81 个测试全过；`test_pack_plan_dataset` 105 passed（原来 32）。
- GPU：四个 job，59B 布局 8 节点和 461B 布局 16 节点。每个防护各注入一种故障，都按预期停下：tracker 文件被挪走，在任何一步之前被拒绝；一个 rank 挂住，约 185 秒后 job 自己结束；梯度里一个 NaN，所有 rank 在更新前停下，什么都没存；一个 rank 上改一个权重位，所有 rank 在下一次更新前停下并写出是哪个 rank；一块损坏的 teacher 行，run 停在读到它的那一行；数据并行的副本拿到相同的行，在第一步之前停下。

**顺带发现。** 在原来的 ultra-prod 上，`scancel --signal=USR2` 会让正在跑的 job 结束：没设 `HYPERP_STACK_SIGNAL=1` 的脚本一定结束，设了的 14 次里有 11 次（rank 在打印所有线程的调用栈时死掉）。现在改成只打印收到信号的那个线程的调用栈，16 次都活下来了。

**没覆盖的。** rank 都退出之后 batch 节点或 `srun` 自己卡住；461B 的 job 卡住时，集群的空闲 GPU 服务（约 30 分钟）可能先于 45 分钟的 watchdog 把它取消，这样就看不到调用栈；461B 在 4,096 个 rank 上保存和冷启动要多久没有测过，第一次 production 的保存和 resume 要对照 45 和 180 分钟看一下。

## 6. !70：461B 启动前的修复

Boxiang，3 个 commit，叠在 !66 的两个 commit 上；11-21 23:07 连同 !66 和 !72 一起合进 ultra-prod。只改 `ultra_461b_phase1.sh`、`ultra_461b_phase2.sh`、测试和 README。

- **`b60fbc8dc`：run 目录和读超时。**
    - `RUN_ROOT` 改到 `cosmos_base_training/users/boxiangw/runs`（Lustre 项目 10583，约 2.6P 可用）。原来的位置在项目 10582 上，只剩 17.3T，而一个完整的 461B checkpoint 估计 4.2 TiB，跑几千步就会写满。输入路径没有变。
    - `PACK_PLAN_SLOW_READ_S=10`、`PACK_PLAN_READ_ABORT_S=3000`。pack plan 的读取默认在一次读卡住 900 秒后结束 job，而这个文件系统出现过 20 到 30 分钟的元数据服务器卡顿，59B 的 run 因此丢过 job。这一项只设环境变量，没有改 dataloader 代码。
- **`98ca5a378`：五项修复。**
    1. <span style="color:var(--muted)">sbatch 头部的 `--exclude` 多排除三个有硬件问题的节点：`nvl72d116-t02`（不可纠正的主机内存错误）、`nvl72d208-t16`（GPU ECC）、`nvl72d034-t14`（怀疑 GPU 2 有静默数据损坏）。命令行上再写 `--exclude` 会整个替换头部的列表。</span>
    2. <span style="color:var(--muted)">`PEAK_LR` 写死在脚本里，不再读调用 shell 里的值。</span>
    3. <span style="color:var(--muted)">加 `--hyperp-step-watchdog-minutes 65`（!64 引入的开关）。65 分钟高于读超时的 3,000 秒和 60 分钟的进程组超时。没有在 GPU 上跑过。!71 后来把它改成 45 分钟，并给启动阶段另加 180 分钟。</span>
    4. run 目录建在父目录所在的那个元数据服务器（MDT）上，并设置默认布局让下面所有子目录都留在同一个 MDT；run 目录落在 MDT 9 会被拒绝。项目默认的布局会把新目录轮流分到 16 个 MDT 上。
    5. 每个 rank 在 Python 启动之前，先在自己的节点上读 5 个 overlay 文件的开头，读不到就结束 job。否则那个节点会悄悄用回环境自带的 cuBLAS 13.1.1.3。
- <span class="hl">**`379f79c14`：peak LR 从 2.71e-3 改成 2.8e-3。** 两个 phase 的脚本一起改，最小 LR 是它的百分之一，变成 2.8e-05。只在 CPU 上验证过。</span>

**验证。** `98ca5a378` 的 phase-1 脚本被用作 461B LR sweep 的载体：job 94960、94771、94691，各 256 节点，LR 分别是 3.22e-3、2.71e-3、3.83e-3，各 2,000 步。看到的：MDT 检查、overlay 校验（cuBLAS 13.6.3.23）、1,024 个 rank 上的 overlay 读取、step watchdog 启动、每步 10.4 到 11.2 秒且没有报错。这个载体和脚本本身有几处不同：没有捕获注意力的 CUDA graph，plan 用的是 `/1` 格式的那份，保存间隔是 500。这个分支上还没有 GPU run 用过 2.8e-3。

## 7. !72：run 目录固定 MDT 的那段，补两个漏洞

分支 `runlong/ultra-prod-461b-rundir-fix`，1 个 commit（`99d70ee45`），4 个文件，+139 −24。11-21 23:06 先合进 !70 的分支，再随 !70 进 ultra-prod。是对 !70 做 review 时在 16 节点上实测出来的两个漏洞。

- **`lfs getdirstripe` 失败时照样启动。** 原来这段代码会打印一句"不在 Lustre 上"，然后用普通的 `mkdir` 继续，run 在没有布局的情况下启动：run 目录落在 MDT 9，它下面的 12 个目录分散在 9 个 MDT 上（job 95554）。现在这条命令失败就报错退出。
- **已经存在的 `checkpoints/` 不受新布局约束。** 默认布局原来只设在 run 目录上。如果 `checkpoints/` 比这个布局更早建好（由 ultra-prod 的旧脚本或手工建的），它仍然按轮流的方式分配：脚本打印"新目录都留在 MDT 1"，但下一次保存的两个目录去了 MDT 10 和 11（job 95605）。现在 `checkpoints/` 在 MDT 9 上会被拒绝，并且 `checkpoints/`、`logs/`、`tensorboard/`、`data_cache/` 各自在它所在的 MDT 上设默认布局。已有的内容不搬动。

**验证。** GPU job 95670（16 节点）：`lfs` 失败时 10 秒内在 `srun` 之前退出，什么都没建；旧脚本建的 run 目录由新脚本 resume 后，新的 checkpoint 留在 `checkpoints/` 所在的 MDT 上；全新的 run 目录 10 个目录全在一个 MDT 上。没有跑的：1,024 节点；真正的 run 根目录。

## 8. !66：cuBLAS 换成 13.6.3.23

Boxiang，2 个 commit。!66 自己关闭了没有单独合并；这两个 commit 是 !70 分支的底座，11-21 23:07 随 !70 进了 ultra-prod。

- <span class="hl">**`1a07e8f51`：换 cuBLAS。**</span>
    - NVBug 6580689：overlay 里的 cuBLAS 13.5.1.27 在半精度的 A × Bᵀ 上，对某些尺寸会漏掉最后几项，结果是 expert 的权重梯度丢掉最后几行。
    - 修复在 13.8.0 及以后，以及补丁版 13.6.3、13.4.3、13.1.2、12.9.3；13.5 没有修复版。13.6.3.23 是最接近的带修复的版本。
    - 461B 的两个脚本和 59B 的 fast 脚本的 `OVERLAY_DIR` 指向新 overlay（`overlays/mr47_faafe48_cublas1363`）；checksum 文件、`verify_overlays.sh`、两个启动测试和 README 同步。
- **`f5e5a4289`：单节点 GPU 验证（job 92857）。** 在四种 expert 形状上测 bf16 的 Aᵀ·B，行数从 1 到 70,000：

| cuBLAS 版本             | 算错的行数个数（四种形状）   |
|-------------------------|------------------------------|
| 环境自带的 13.1.1.3     | 751 / 565 / 354 / 0          |
| 旧 overlay 的 13.5.1.27 | 731 / 565 / 354 / 0          |
| 新 overlay 的 13.6.3.23 | 没有                         |

当时还没有训练 run 加载过这个 cuBLAS。

## 9. !65：461B 每个 phase 只留一个脚本

Boxiang，6 个 commit，12 个文件，+1,108 −958。没有动 `megatron/`。

**决定（Boxiang，11-20）。** 每个 phase 只留一个脚本。在这之前，!47 的 stack 由另一个脚本 `ultra_461b_phase1_fast.sh` 启动，和不带 stack 的 `ultra_461b_phase1.sh` 并存。

**改动。**

- <span class="hl">**`58df78ee9`：stack 并进正式脚本。**</span>
    - `ultra_461b_phase1.sh` 现在就是 fast 脚本的启动内容，用正式脚本自己的 job 名和 run 目录（`ultra461b_muonh_kd_phase1`、`runs/ultra461b_muonh_kd_qbk3`）。
    - `ultra_461b_phase2.sh` 做同样的改动，两个 phase 的参数只差 `--exit-interval`。phase 2 仍然停在空的 pack plan 那一行。
    - 461B 的 fast 脚本删掉。
    - <span class="hl">写进两个脚本的遗留问题：梯度汇总。带 stack 时用 BF16 加 NCCL 树形顺序；fp32 加 stack 在 128 节点上显存不足（job 88893，只跑了一次），这不能说明 1,024 节点的情况（那里每个 rank 持有的 optimizer 状态更少）。</span>
- **`6e048c274`：测试和 README 跟上。** `test_ultra_launch_cpu.py` 里 461B 的预期改成带 stack 的配置：HybridEP 用 48 个 SM，28 个 pipeline stage（PP 4 × VPP 7，原来是 VPP 12），选择性重算 `moe_act layernorm mlp`，梯度用 bf16 汇总；布局是 CP 4、EP 16、PP 4、VPP 7、DP 256，每个 rank 4 个 micro-batch。461B 现在有 138 项检查。
- <span style="color:var(--muted)">**`e7752eb4f`、`0c76d2f60`：** 更新过期的注释；README 记下 job 89089 在 step 1000 和 2000 保存了模型（只有模型，每个 860 GB）。</span>
- <span style="color:var(--muted)">**`0a69fea3a`：59B 的 fast 脚本保留。** 59B 的 stack 配置还没有并进正式脚本，也没有验证过，所以 `ultra_59b_phase1_fast.sh` 和它的测试（23 项）恢复回来。</span>

**验证。** GPU 上跑过的是这套启动参数在 GBS 128 下的结果：128 节点（job 88113、88216）和 256 节点（job 88463），用的是别的脚本文件。这两个脚本文件本身没有跑过；1,024 节点没有跑过；phase 2 从来没有跑过。

## 10. !63：pack plan 在 PP > 1 的补充检查

分支 `runlong/ultra-prod-461b-packplan-followup`，2 个 commit，10 个文件，+297 −54。是 !61 的后续。

- **`8f174294a`：global rank 0 检查 teacher root。**
    - PP > 1 时 global rank 0 在第一个 stage 上，它的 dataset 不读 teacher，所以 !61 之后它不再检查这次 run 的 teacher root，但它的启动日志里还写着这个 root。
    - 现在 rank 0 即使自己的 dataset 不读 teacher，也会跑两项启动检查：这个 root 是不是 plan 里列的；第一个 unit 的 `meta.json`。
    - `test_kd_packplan_cpu.py` 加了第 8 个用例：按 461B 的 PP 4 × VPP 12，走 `pretrain_gpt.py` 真实的 provider 和 `vpp_shared_data`。一条 pipeline 建 4 个 dataset，只有 PP rank 3（为 chunk 11 建的那个）带 teacher root；算 loss 的 chunk 在每个 loss 位置都有 teacher 行；48 个 chunk 拿到同一个 batch。
- <span style="color:var(--muted)">**`9427c40cc`：只改注释和文档。**</span>
    - <span style="color:var(--muted)">记录了 11-20 的 GPU 检查（Runlong）：59B 在 CP 4 × PP 4 × VPP 6 下对 PP 1，读相同的 plan 行，30、100、300 步的 loss 相同，还包括 validation、一次保存和 resume、一个负对照；461B 本身读自己的 phase-1 plan，在 16 节点和 64 节点上跑了 60、300、150 步。</span>
    - <span style="color:var(--muted)">还没在 plan 上跑过的：461B 的完整规模、461B 自己的 resume、phase 边界、HybridEP。</span>
    - <span style="color:var(--muted)">写明 phase-2 plan 需要什么：train list、行数、`continue_from`（带 phase-1 plan manifest 的 sha256）、teacher root、文档 index。</span>

## 11. !64：!47 的 review 遗留项

Boxiang，6 个 commit，19 个文件，+1,635 −282。

- **`b953db76d`：BF16 梯度汇总检查不再受环境影响。**
    - 原来提交 job 的 shell 里有四个环境变量能影响这个检查：一个直接跳过，两个替换阈值，一个设置大 buffer 的尺寸。现在都不读了，阈值是模块里的常量。只留一个入口参数 `--hyperp-grad-reduce-check 0`（默认 1），它会出现在启动脚本、日志和 checkpoint 里。
    - 大 buffer 原来固定 256 MiB，而 NCCL 是按 buffer 大小选顺序的：256 个 rank 上，128 MiB 的 buffer 走树形并通过检查，256 MiB 的 buffer 和真实的 bucket 走环形（+10.9%，job 87941）。现在检查用的大小取自模型：每个组里最小和最大的 BF16 bucket。
    - 没有在 GPU 上跑过。
- <span style="color:var(--muted)">**`c7cbcc91d`：fast 脚本里的 overlay 目录写死。** `OVERLAY_DIR` 原来从调用的 shell 里读，没有默认值；现在是脚本里固定的一行。启动测试另外固定了"只有 fast 脚本才有的那些行"的行数和 sha256，这样只在真实启动时才生效的行也不会被悄悄改掉。</span>
- <span style="color:var(--muted)">**`91bc0005a`：kernel determinism 检查恢复通过。** !47 合并后这个检查是失败的：`capacity_need.py`（一个 Triton kernel）没有登记；`param_and_grad_buffer.py` 改了但没有对应的测试。两处都补上了。新的 kernel 测试需要 GPU，没有跑。</span>
- **`1139867e7`：`--hyperp-step-watchdog-minutes N`，默认 0（关闭）。**
    - 问题：一个节点卡在一步里，可以让整个 job 占着节点直到时限。11-20 的实测（8 节点，用 SIGSTOP 停掉一个节点上的 4 个训练进程）里，进程组超时按时触发了，但之后没有进程退出。
    - 做法：N > 0 时，每个 rank 在一步开始时启动一个计时器，这一步返回时取消。超过 N 分钟还在同一步里的 rank 会把每个线程的调用栈写到 stderr，然后以退出码 1 退出，`srun --kill-on-bad-exit=1` 随后结束整个 job。
    - 只覆盖 `train_step` 这一次调用。启动、打日志、evaluation、保存 checkpoint 都不计时。
    - 建议 N 不低于 20 分钟。没有在 GPU 上验证过。
- <span style="color:var(--muted)">**`f5692a117`：MuonH 开关。** `--hyperp-muonh-norms` 不再有默认值，开批量更新时必须写明用哪种范数；`--hyperp-ns-layout 0|1` 代替环境变量 `HYPERP_NS_LAYOUT`。</span>
- <span style="color:var(--muted)">**`415949f2f`：** fast 脚本改传 `--hyperp-ns-layout 1`。</span>

## 12. !47：E2X throughput stack 第 2、3 层

Yufan Huang（最后一个 commit 是 Boxiang），16 个 commit，65 个文件，+7,902 −291。MR 标题：路由不动，MFU 从 7.8% 到 22.6%。

<span class="hl">**范围。** 这是不含 MXFP8 的版本。11-19 在 59B 上发现 MXFP8 会让 MoE MLP 前面的 gain 漂移，所以 production 先不带它，MXFP8 的部分留在 !51。每一项都是不传对应选项就不生效。`router.py`、`moe_utils.py`、`finalize_model_grads.py` 没有动。</span>

**第 2 层（`e9e761904`）：MoE 的 EP 通信和计算重叠。**

- 调度好的 MoE plan：一个或两个 token 块的 dispatch、experts、combine 和 shared expert 各自跑在自己的 stream 上，并被捕获成 CUDA graph。新文件 `moe_ep_overlap.py`（+1,008）和 `moe_ep_overlap_capture.py`（+484）。
- paged stash：expert 的中间结果按页暂存，池子可以增长（`paged_stash.py`，+727）。
- HybridEP 的接收预算固定；某一步超出预算时，这一步不丢 token 地重放一遍。

**第 3 层（`41e509865`）。**

- `HYPERP_NS_LAYOUT`：Newton-Schulz 在同一种内存布局上算。
- `HYPERP_QKV_FASTSPLIT`：query 的拷贝按 8 字节的字来做。
- 融合的 KD loss：后来在 `143e8f6e8` 里删掉了。它只支持 bucket tail，而现在的 KD 配方用的是 sampled tail（4 次采样），所以没有任何启动脚本会用到它。

**入口和工具。**

- <span style="color:var(--muted)">`HYPERP_STACK_SIGNAL=1`：给 rank 发 SIGUSR2，它会打印每个线程的 Python 调用栈，然后继续运行。</span>
- <span style="color:var(--muted)">设了接收预算时拒绝 `--overlap-param-gather`；拒绝两种 MuonH 开关组合。</span>
- **overlay 工具（`production/overlays`）**：启动时优先加载的库，包括 cuDNN 9.26.1.1、cuBLAS 13.5.1.27、打了 5 个补丁的 Transformer Engine、打了 1 个补丁的 DeepEP HybridEP。仓库里只有补丁、checksum 列表、构建和校验脚本，没有二进制文件。
- <span class="hl">DeepEP 的 `02_wait_timeout` 补丁被去掉了：它在 300 秒超时后会拿没到达的数据继续算，这一步的结果是有限但错误的，而且没有任何东西会停下或重放这一步。</span>

**两个 fast 脚本（`5c6249363`）。** `ultra_461b_phase1_fast.sh` 和 `ultra_59b_phase1_fast.sh`，内容是"正式脚本加上 stack 的开关"。461B 的接收预算是 3.0，不是 4.8：不带 MXFP8 时，461B 只有在预算 3.0 并且重算 fc1 的情况下才放得进显存（64 节点：每步 3.14 到 3.22 秒，MFU 15.9% 到 16.3%；带 MXFP8 时是 2.33 秒、21.9%）。

**BF16 梯度汇总的启动检查（`21602fa07`）。**

- 用 BF16 的梯度 buffer 时，梯度由一次 all-reduce 在整个数据并行组上求和（1,024 节点时是 1,024 个 rank）。按环形顺序加，累加到几百个之后，BF16 会丢掉同号的小加数。
- 新增 `grad_reduce_check.py`：第一步之前，用模型自己的 BF16 bucket 分组做一次 BF16 的 all-reduce，和 fp32 的结果比。平均误差或 rms 超过 3% 就拒绝启动；超过 128 个 rank 的组另有一条更严的规则（rms 不能接近环形求和的水平）。
- 256 个 rank 上的对比测试（59B，不带 MXFP8，150 次更新后和 fp32 比）：

| 汇总顺序                            | embedding 范数   | Adam 训练的范数   |
|-------------------------------------|------------------|-------------------|
| 环形（NCCL 在 256 rank 上自己选的） | −1.95%           | −1.45%            |
| 树形（`NCCL_ALGO=allreduce:tree`）  | −0.32%           | −0.22%            |

- <span class="hl">树形不增加步时间，所以 461B 的 fast 脚本固定了 `NCCL_ALGO=allreduce:tree`（`faafe486e`）。每种顺序只跑了一次；256 个 rank 以上没有测过。</span>

**最后一个 commit（`bfb8032cd`，Boxiang）。** fast 脚本跟上当天正式脚本的两处变化：读 pack plan（!61），最后一层全注意力（!60）。有一处故意不跟：fast 脚本保留 `--grad-reduce-in-bf16` 加树形顺序。原因是带 stack 时 fp32 汇总放不进显存：128 节点上第 2 步有三个 rank 显存不足（job 88893），而带这个参数时同样的节点跑完了 2,000 步（job 88216）。

**验证。** GPU：这套参数在 128 节点上跑了 800 步和 2,000 步（job 88113、88216），在 256 节点上跑了 300 步（job 88463）。脚本文件本身、1,024 节点、checkpoint 保存和 resume 都没有跑过。

## 13. !61：461B 改读 pack plan，pack plan KD 支持 PP > 1

Boxiang，4 个 commit，11 个文件，+593 −152。

**为什么。** 461B 的两个脚本原来是现场打包 blend。从 11-18 起这种方式对 461B 被禁止了，因为 tc_full 的 teacher 是按固定的 32K 块、不带上下文打分的，现场打包对不上。所以脚本一启动就退出。

**四个 commit。**

- <span class="hl">**`293d6d245`：脚本改读 pack plan；PP > 1 放开。**</span>
    - 脚本用 59B 的四个 plan 参数（`--pack-plan`、`--pack-plan-max-token-mismatch 0`、`--pack-plan-eod-mask-loss`、`--pack-plan-eod-label-loss`）代替 `--eod-label-loss`。
    - 461B 是 PP 4，而入口原来拒绝 PP > 1 的 pack plan KD：每个 pipeline stage 都要建 plan dataset（都需要 `cu_seqlens`），于是每个 stage 都会去读 teacher，但只有最后一个 stage 的最后一个 chunk 算 loss。
    - 现在只有那一个 dataset 带 teacher（`pack_plan_dataset.reads_teacher`）。每个 dataset 用同一个 sampler、同样的已消耗样本数和 DP rank，所以同一个 micro-batch 在每个 stage 上都是相同的 plan 行。
- <span style="color:var(--muted)">**`c7e684ea1`：`PACK_PLAN_LOG_DRAWS=N`。** 默认关闭。打开后，每个 rank 打印它前 N 个训练 batch 的 token 摘要和 `cu_seqlens` 摘要，以及有没有 teacher 行，用来核对各个 stage 读的是不是同一行。</span>
- **`70496480e`：GPU 检查。**
    - 两个 8 节点的 job，59B 模型读 59B 的 phase-1 plan，带 KD，60 步，GBS 32，CP 4：PP 1（job 87454）对 PP 2 × VPP 3（job 87455）。
    - PP 2 的 job 里，45,200 个 batch 全部是 sampler 指定的行，两个 stage、三个 chunk 都一样；teacher 行只出现在最后一个 stage 的最后一个 chunk；KD 覆盖率是 1，token 不一致数是 0。
    - 第 1 步的 lm loss 和 PP 1 的 job 前 7 位相同，第 31 到 60 步平均相差不超过 0.014。
- <span class="hl">**`08dbe28d9`：phase 1 改用 461B 自己的 plan。**</span>
    - plan 是 11-20 建好的：458,784,768 行，每行 32,768 token，共 15.03T token。phase 1 读前 458,752,000 行（448,000 步 × 1,024），多出 32 步。
    - 基于 de-dup blend 的 train list（全部 1,975 个 prefix），覆盖 tc_full 的 147,131 个 unit。
    - 脚本里不再有任何会拦住启动的代码。phase 2 的 plan 那一行还是空的，脚本到那里会停。
    - 同时更正了一个说法：VPP 下入口是每个 rank 建一个 dataset（`vpp_shared_data`），不是每个 chunk 一个。所以放开 PP > 1 之前，teacher 会被 4 个 PP rank 各读一遍，而不是被 48 个 dataset 读。

**验证。** CPU：`check_plan` 在真实 plan 上 0 个问题；第 0 行和第 458,751,999 行带 teacher 读出来，每个 loss 位置都有 teacher 行，token 不一致数是 0。启动测试固定了 plan manifest 的 sha256。合并时还没有 GPU run 读过这个 plan，这一点由 !63 补上。

## 14. !60：461B 最后一层全注意力，梯度用 fp32 汇总

Boxiang，1 个 commit（`6c12012ef`），5 个文件，+100 −24。只改脚本、测试和 README。

**改动一：注意力布局。**

- 461B 有 94 层，是 15 组 6 层再加 4 层。原来的 `--window-attn-skip-freq 6` 让第 91 到 94 层都是窗口层，也就是说整个模型的最上面几层只能看到 512 个 token。
- scaling ladder 上测过：顶部是窗口层的模型会丢掉长上下文的外推能力（18 层，R3 对 R3T，11-03）。
- <span class="hl">现在全注意力层是第 6、12、…、90 层，再加第 94 层，一共 16 层（原来 15 层）。全注意力层也就是不加位置编码的层。第 1 到 90 层没有变。</span>
- 128 节点上各跑 800 步对比新旧布局：lm loss 1.4909 对 1.4912，validation 1.8204 对 1.8209，步时间 6.464 秒对 6.465 秒，内存都是 129.9 GiB。461B 上没有测长上下文。

**改动二：梯度汇总精度。**

- <span class="hl">去掉 `--grad-reduce-in-bf16`，梯度改成用 fp32 累加和汇总，和 59B 的脚本一样。</span>
- 原因：用 bf16 时，dense 梯度要在 1,024 个 rank 上求和，超出了已经测过的范围（README 的 Known issue 14）。
- <span class="hl">这一项后来被 !65 改回去了：stack 并进正式脚本后，又回到 bf16 加 NCCL 树形顺序。所以现在 461B 的 production 脚本用的不是 fp32，而是 BF16 加树形顺序（`NCCL_ALGO=allreduce:tree`）；59B 的脚本是 fp32。原因是带 stack 时 fp32 汇总在 128 节点上显存不够（job 88893，只跑了一次），这一项在脚本里仍然标为未解决。</span>

**验证。** 两项改动没有作为同一个配置在 GPU 上跑过：新布局是配 bf16 梯度跑的，fp32 是配 HybridEP 跑的。

## 15. !48：59B 长上下文

Boxiang，1 个 commit（`6bb972852`，合并时压成了一个），15 个文件，+6,637 −3。

**是什么。** 第一个 59B run（`ultra59b_muonh_kd_qbk3`，32,768 token 的样本，到 step 97,330 结束）之后的长上下文扩展，分两个阶段：262,144 token 和 1,048,576 token。这两个阶段在 11-17、11-18 已经跑完，这个 MR 把当时用的代码改动和启动脚本补进仓库。

**两处代码改动。**

- **注意力分段数上限**：`--dataloader-max-documents-per-sample N` 和 `--dataloader-max-documents-per-train-sample N`。
    - 开了 inter-document masking 后，一个样本里每篇文档都是融合注意力里的一条序列，而 cuDNN 9.26 一次调用最多接受 4,096 条。262,144 token 的样本如果全是短文档，会超过这个数（让两次试跑失败的那个样本有 4,324 篇）。
    - 超过上限时，相邻的短文档合用一个分段。默认不设上限，行为不变。
    - 和 `--pack-plan` 一起用时，这个上限只作用于 validation 和 test，启动时会打一条警告。
- <span class="hl">**重复 K/V 的 head**：`--attention-kv-head-repeat R`。</span>
    - <span class="hl">a2a 的 context parallel 在注意力这一步把数据从按 token 切换成按 head 切：每个 rank 拿整条序列的一部分 head。所以 K/V 的 head 数必须是 CP 的整数倍。Ultra 模型只有 4 组 K/V，CP 最多到 4。</span>
    - <span class="hl">这个参数在进注意力之前，把每组 K、V 的激活复制 R 份（复制的是算出来的激活，不是权重）。函数不变，权重和 checkpoint 也不变。R = 4 时 59B 可以跑 CP 16，1,048,576 token 时每个 GPU 处理 65,536 token。默认是 1，行为不变。</span>

**脚本和数据。** `production/ultra_59b_lc256k.sh`（阶段 1）、`ultra_59b_lc1m.sh`（阶段 2）、`ultra_59b_lc.sh`（两个阶段放在一个 job 里）、两个 blend 文件、README 的 *Long context* 一节，以及 CPU 启动检查 `test_ultra_lc_launch_cpu.py`。

|                       | 阶段 1                                                                               | 阶段 2                                                  |
|-----------------------|--------------------------------------------------------------------------------------|---------------------------------------------------------|
| 样本长度              | 262,144 token                                                                        | 1,048,576 token                                         |
| 起点（只取权重）      | `ultra59b_muonh_kd_qbk3` 的 step 97,330                                              | 阶段 1 的 step 2,000                                    |
| 节点和布局            | 128 节点；TP1 · CP4 · PP1 · EP16 · DP128                                             | 128 节点；TP1 · CP16 · PP1 · EP16 · DP32，K/V 重复 4 次 |
| batch                 | GBS 128                                                                              | GBS 32                                                  |
| 步数                  | 2,000 步，67.1B token                                                                | 1,000 步，33.6B token                                   |
| loss 和 LR            | 只有 cross-entropy；LR 恒定 7.9e-5，没有 warmup                                      | 同左                                                    |
| 训练数据              | 一半是 phase 2 的 train list，一半是 Nemotron 长上下文数据；现场打包，不用 pack plan | 同左                                                    |
| 分段上限              | 训练样本 768，validation 样本 4,000                                                  | 同左                                                    |
| 实际运行（job 79451） | 5 小时 42 分，约 9.5 秒一步                                                          | 5 小时 55 分，约 20 秒一步                              |

**结果。** RULER（8 个 needle 子任务的平均分）：扩展前在 262,144 token 上是 12.2；阶段 2 最后一个 checkpoint 在 262,144 / 524,288 / 1,048,576 token 上分别是 98.5 / 96.3 / 90.4。

**验证。**

- CPU：两个新参数的单元测试（26 passed，2 个需要 CUDA 的跳过），`test_ultra_lc_launch_cpu.py` 58 项全过。
- GPU：都是在当时的代码快照上跑的，不是这个分支。分段上限的试跑（job 74418、74423）跑完 40 步；不设上限的两个 job 在第 27 步失败。K/V 重复在 CP 4、CP 4 + 重复 4、CP 16 + 重复 4 三种配置下，loss 和梯度范数相同。
- MR 自己写明：**没有 GPU job 是从这个分支跑的。**

## 16. !55：DocumentRange 取单个文档号

Boxiang，1 个 commit（`1a1fe5faa`），2 个文件，+43。

**问题。** `DocumentRange`（MR !8 引入）把一个 split 的文档号存成一个区间，用到时才建 int32 数组。但它的 `__getitem__` 对任何下标都会先建整个数组，取一个整数下标也一样。`GPTDataset` 只在建 cache 时读这些下标，影响不大；`SFTDataset` 和 `VarlenDataset` 每个样本都读一次 `self.indices[idx % len(self.indices)]`，于是每取一个样本就按 split 的文档数分配一次内存（每篇文档 4 字节）。

**改动。**

- 整数下标（Python 或 numpy，负数也可以）直接返回 `start + index`，类型是 `numpy.int32`；越界时抛 `IndexError`，和数组的行为一样。
- 切片和下标数组还是走数组，没有变。
- 文件：`megatron/core/datasets/megatron_dataset.py`（+12）。

**验证。** 新测试 `test_document_range_indexing`：值和类型对照 `numpy.arange`，单个下标不触发建数组，越界下标报错。这个测试在改动前会失败。只在一台没有 GPU 的 Mac 上跑了这一个测试，其余单元测试没有跑。

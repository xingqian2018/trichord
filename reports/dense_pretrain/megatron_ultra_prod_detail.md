# megatron-lm ultra-prod detail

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

<!-- tab: 59B-A4B Prod Config -->

模型结构、优化器、throughput stack 和启动设置取自 ultra-prod `b3e5b5602` 的 `production/ultra_59b_phase1_fast.sh`，也就是 59B 带 throughput stack 的那份脚本；并行布局：CP 4，和 461B 一样（CP 1 时每个 micro-batch 32K token，带 stack 显存不够）；节点从 256 减到 128，这样能和 461B 同时跑；每个 rank 每步 8 个 micro-batch，梯度累积。phase 2 只在数据和退出步数上不同，见第 7 节。

<span class="hl">训练计划和数据和 461B 相同：相同的 phase、相同的 token 数。</span>

## 1. 规模和训练计划

| 项       | 值                                                                                                   |
|----------|------------------------------------------------------------------------------------------------------|
| 模型     | 59B-A4B：总参数 59B，每个 token 用到约 4B                                                            |
| 序列长度 | 32,768 token                                                                                         |
| GBS      | 1,024 条序列 × 32,768 = 33,554,432 个 token（2 的 25 次方）                                          |
| 总步数   | 745,058 步，共 25T token                                                                             |
| TPP      | 约 7,840：25.00T token ÷ 3.19B 个每个 token 用到的参数（不算 embedding 和输出层）；是 461B 的 7.7 倍 |
| phase 1  | 到 step 448,000，15.03T token                                                                        |
| phase 2  | step 448,000 到 745,058，共 297,058 步，9.97T token                                                  |
| seed     | 1234                                                                                                 |

## 2. 模型结构

| 项                   | 值                                                          |
|----------------------|-------------------------------------------------------------|
| 层数                 | 48                                                          |
| hidden               | 2,048                                                       |
| 哪些层是 MoE         | 第 1 层是普通 MLP（中间维度 6,912），其余 47 层是 MoE       |
| attention head       | 32 个，每个 128 维                                          |
| K/V 分组             | 4 组（grouped-query attention）                             |
| 位置编码             | RoPE，base 10000                                            |
| 窗口注意力           | 窗口 512 个 token                                           |
| 全注意力层           | 第 6、12、…、48 层，共 8 层；这些层不加 RoPE                |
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
| expert MLP 的中间维度    | 768                                                                           |
| latent 维度              | 1,024（进 expert 之前从 2,048 降下来，出来之后升回去；升回去之前有一个 norm） |
| shared expert 的中间维度 | 768                                                                           |
| router 打分              | sigmoid，fp32                                                                 |
| 负载均衡                 | expert bias 加 QBK3（1,000 个 bin，EMA 关），没有 aux loss                    |
| top-k 缩放系数           | 2.5                                                                           |

## 4. 并行布局

128 个节点，每个节点 4 个 GPU，共 512 个 rank。

| 项                                     | 值                                                          |
|----------------------------------------|-------------------------------------------------------------|
| TP                                     | 1                                                           |
| CP                                     | 4，通信方式 a2a                                             |
| PP                                     | 1，没有 pipeline stage                                      |
| EP                                     | 16                                                          |
| DP                                     | 128                                                         |
| micro batch                            | 1 条序列；每个 rank 每步 8 个 micro-batch，梯度累加后再汇总 |
| 每个 rank 每个 micro-batch 的 token 数 | 8,192，上限 8,448                                           |

没有 pipeline 布局。

## 5. 优化器和学习率

| 项                               | 值                                                                 |
|----------------------------------|--------------------------------------------------------------------|
| 权重矩阵                         | MuonH：momentum 0.95，Nesterov，5 步 Newton-Schulz（quintic 系数） |
| router                           | AdamH                                                              |
| 其余参数（embedding、各种 gain） | Adam：beta 0.9 和 0.95，epsilon 1e-8，weight decay 0               |
| peak LR                          | 3.93e-3                                                            |
| LR 计划                          | 没有 warmup，线性衰减到 3.93e-5，衰减跨越全部 745,058 步           |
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
| 训练数据 | pack plan `prepack_tcfull_snap1120_1421_rtf500_461b_p1_dedup_15p033T_W32768_first_fit_B8W_s1` | pack plan 还没有建                              |
| blend    | `blend_phase1_ultra_v3_dedup_valv2.json`                                                      | `blend_461b_phase2_lightning_papers_valv2.json` |
| 退出步数 | 448,000                                                                                       | 745,058                                         |

两个 phase 相同的设置：

| 项                              | 值               |
|---------------------------------|------------------|
| EOD 位置不算 loss               | 开               |
| label 是 EOD 的位置算 loss      | 开               |
| token 不一致的上限              | 0                |
| 文档之间互不可见                | 开               |
| DataLoader worker               | 4 个             |
| 一次读超过多久打日志 / 结束 job | 10 秒 / 3,000 秒 |
| validation                      | 不做             |

## 8. 精度和显存

| 项            | 值                                                      |
|---------------|---------------------------------------------------------|
| 精度          | BF16                                                    |
| MXFP8         | 不开                                                    |
| 梯度汇总      | fp32，NCCL 固定用树形顺序（`NCCL_ALGO=allreduce:tree`） |
| 选择性重算    | `moe_act`、`layernorm`                                  |
| expert 的 fc1 | 不保留输出，反向时重算                                  |

## 9. throughput stack

| 项             | 值                                                                                          |
|----------------|---------------------------------------------------------------------------------------------|
| token 分发     | HybridEP：dispatch 和 combine 用 48 个 SM，准备元数据用 32 个 SM，combine 每块 128 个 token |
| NVLink 域      | 16 个 rank，即同一个机架里连续的 4 个节点                                                   |
| 接收预算       | 4.8，超出时整步重放                                                                         |
| MoE 的流程     | 捕获成 CUDA graph：1 个 chunk，预热 1 步，shared expert 也在里面                            |
| paged stash    | 开，策略 `intermediates`                                                                    |
| attention      | 捕获成 CUDA graph，最多 192 条打包的序列                                                    |
| CP 的 a2a      | 快速打包、快速解包、K/V 合并                                                                |
| 其他           | query 的快速拷贝；梯度汇总和反向重叠，6 个 bucket                                           |
| overlay 里的库 | cuDNN 9.26.1.1、cuBLAS 13.6.3.23、打过补丁的 Transformer Engine、打过补丁的 DeepEP          |

## 10. checkpoint、日志和防护

| 项                   | 值                                                                               |
|----------------------|----------------------------------------------------------------------------------|
| 保存                 | 每 5,000 步一次，全部保留；格式 `torch_dist`                                     |
| 日志                 | 每 10 步一行                                                                     |
| TensorBoard 和 W&B   | 每 10 步写一次，loss 也是每 10 步一个点                                          |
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
| 节点                                | 128 个，每个节点 4 个 task、4 个 GPU                                                |
| 时限                                | 48 小时                                                                             |
| partition                           | `batch_long`                                                                        |
| account / reservation / QOS / wckey | `cosmos_base_training` / `sla_res_quota` / `normal` / `p0`                          |
| segment                             | 4                                                                                   |
| 排除的节点                          | `nvl72d189-t11`、`nvl72d298-t08`、`nvl72d116-t02`、`nvl72d208-t16`、`nvl72d034-t14` |
| 同名 job                            | 一次只跑一个（`--dependency=singleton`）                                            |
| job 名                              | `ultra59b_muonh_kd_phase1`                                                          |
| run 目录                            | `cosmos_base_training/users/xingqianx/runs/ultra59b_muonh_kd_qbk3_v2`               |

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

<!-- tab: cuBLAS 的 bug -->

## 1. cuBLAS 是什么

- **谁做的**：NVIDIA。它是 CUDA 工具包自带的库，闭源，随 CUDA 版本一起发布。
- **功能**：BLAS（基础线性代数子程序）的 GPU 版本，在 GPU 上做最基础的向量和矩阵运算。深度学习里用得最多的是其中的矩阵乘法（GEMM）。
- **cuBLASLt**：其中专门做矩阵乘法的部分。支持混合精度，并且按矩阵的形状自动挑算法。入口是 `cublasLtMatmul()`。
- **两个库的关系**：
    - 它们在同一个包（`nvidia-cublas`）里，版本号相同，一起发布、一起换。
    - `libcublas.so.13` 依赖 `libcublasLt.so.13`，反过来不依赖。cuBLASLt 有 612 MB，cuBLAS 只有 70 MB：矩阵乘法的各种算法实现主要在 cuBLASLt 里。
- **和训练的关系**：PyTorch 和 Transformer Engine 在 GPU 上算线性层时，底层调用的就是它。前向是 `y = x · Wᵀ`，反向的权重梯度是 `dW = dyᵀ · x`。

## 2. bug 是什么：NVBug 6580689

- <span class="hl">`cublasLtMatmul()` 用 split-K 算法时，如果 K 方向的切分数不能整除 K 的大小，结果会算错，而函数照样返回成功，没有任何报错。</span>
- 表现：半精度（bf16、fp16）的 A × Bᵀ 在某些尺寸下漏掉最后几项。fp32 不受影响。
- 这个 bug 从 cuBLAS 12.6.3 起就存在。

## 3. split-K 是什么

矩阵乘法的一种并行方式：把被求和的那个维度切成几段，各段同时算，最后把几段的结果加起来。

- **K 是什么**：`C = A × B`，A 是 M×K，B 是 K×N，结果 C 是 M×N。C 的每个元素是 K 项乘积的和，K 就是被求和的那个维度。
- **为什么要切 K**：
    - GPU 上通常按输出来并行：把 C 分成很多小块，每块由一组线程把 K 项从头加到尾。
    - 输出很小而 K 很大时，小块没几个，GPU 大部分空着，每一块又要串行加很长的一串。
    - split-K 把 K 切成 S 段，每个输出小块由 S 组线程同时算各自那一段，再把 S 个部分和加起来。并行度变成原来的 S 倍，代价是多一步求和和一些临时空间。
- **权重梯度正是这种情况**：`dW = dyᵀ · x` 的输出是权重的形状（59B 的 `fc2` 是 1024 × 768，不大），K 是行数，也就是路由到这个 expert 的 token 数（比如 16,384，很大）。所以在某些行数下 cuBLASLt 会挑 split-K，bug 也就只在某些行数出现。
- **bug 出在余数上**：S 不能整除 K 时会剩下一小截，这一截被漏掉了。举例（说明用的数字，不是 cuBLAS 的真实参数）：K = 10 切成 4 段，每段 2 项，只覆盖 8 项，最后 2 项丢了。实测丢的总是最后 1 到 8 行，行数刚好整除时不出错。

cuBLAS 是闭源的，它内部怎么切、什么时候选 split-K 看不到；上面关于机制的说法来自 NVIDIA 的 bug 描述和实测现象。

## 4. 对训练的影响

被求和的维度是这一步路由到某个 expert 的 token 数，所以结果是：expert 的权重梯度丢掉最后 1 到 8 个 token 的贡献，训练在没有任何提示的情况下用缺了一截的梯度更新。

bf16，单节点实测，行数从 1 到 70,000（job 92857）：

| 权重（输出 × 输入）       | 第一个出错的行数：13.1.1.3 / 13.5.1.27   | 出错的行数个数：13.1.1.3 / 13.5.1.27 / 13.6.3.23   | 每个 expert 每个 micro-batch 的行数   |
|---------------------------|------------------------------------------|----------------------------------------------------|---------------------------------------|
| 59B `fc2`（1024 × 768）   | 9,601 / 12,161                           | 751 / 731 / 0                                      | 16,384（CP 1 × EP 16）                |
| 59B `fc1`（1536 × 1024）  | 18,433 / 18,433                          | 565 / 565 / 0                                      | 16,384                                |
| 461B `fc2`（2048 × 1536） | 24,705 / 24,705                          | 354 / 354 / 0                                      | 4,096（CP 4 × EP 16）                 |
| 461B `fc1`（3072 × 2048） | 没有 / 没有                              | 0 / 0 / 0                                          | 4,096                                 |

- <span class="hl">**59B 在出错范围内**：12,000 到 24,000 之间约 1% 的行数会出错，而它平均每个 expert 16,384 行。</span>
- **461B 平均在范围以下**：平均 4,096 行；某个 expert 收到平均值 6 倍的 token 时会碰到。

**和并行布局（PP、EP、CP）的关系。** split-K 不是由某种布局触发的，触发条件只看单个 GPU 上这一次矩阵乘法的尺寸。

- cuBLASLt 不知道 PP、EP、CP。它只看这一次调用的输出形状、K 的大小、精度和 GPU 型号，再决定用不用 split-K。
- 复现完全不需要并行：上面的表是在一个节点上只用 torch 算 bf16 的 `Aᵀ · B` 测出来的。
- 布局只是间接起作用：它决定 K，也就是一个 rank 上一个 micro-batch 里路由到某个 expert 的 token 数。
    - CP 把一个样本的 token 分给几个 rank：59B 是 CP 1，每个 expert 16,384 行；461B 是 CP 4，每个 expert 4,096 行。
    - EP、expert 个数、每个 token 选几个 expert、路由是否均衡，也都会改变这个数。
    - PP 只是把层分到不同的 rank 上，不改变每一层看到的 token 数，所以不影响 K。
- 表里只测了 expert 的四种权重形状。其他线性层的 K 是这个 rank 上的全部 token，它们会不会碰到出错的行数，没有测过。

## 5. 发现和修复版本

- **11-20**：Runlong 在我们的训练里发现，写了 C 的复现程序，在 13.1.1 和 13.5.1 上都能复现，报给了 cuBLAS 团队。之后只用 torch 也在环境自带的 13.1.1.3 上复现了（job 88872）。
- **11-21**：cuBLAS 团队回复了带修复的版本：13.8.0 及以后，以及补丁版 13.6.3、13.4.3、13.1.2（13.1.2.11）、12.9.3。13.5 没有补丁版。
- **这是 NVIDIA 已经知道并修过的 bug**：overlay 里 13.6.3.23 的库文件日期是 10 月 26 日，比我们发现它早了将近一个月。我们是独立撞上的，因为用的两个版本都没带修复。

| 版本      | 谁在用                                                                                                                 | 有这个 bug 吗                |
|-----------|------------------------------------------------------------------------------------------------------------------------|------------------------------|
| 13.1.1.3  | 环境自带。不用 overlay 的脚本加载它：59B 的两个正式脚本、长上下文的脚本                                                | 有（它的修复版是 13.1.2.11） |
| 13.5.1.27 | 11-20 的 overlay（`overlays/mr47_faafe48`）。11-21 23:07 之前 ultra-prod 上 461B 的脚本和 59B 的 fast 脚本用的是它     | 有（13.5 没有补丁版）        |
| 13.6.3.23 | 11-21 的 overlay（`overlays/mr47_faafe48_cublas1363`）。!70 合并后，ultra-prod 上 461B 的脚本和 59B 的 fast 脚本都用它 | 没有                         |

## 6. 我们怎么补救

换一个带修复的 cuBLAS 版本，没有改任何训练代码。

- **换库（!66）**：
    - 新 overlay 目录 `overlays/mr47_faafe48_cublas1363` 就是 11-20 的 overlay，只把 cuBLAS 从 13.5.1.27 换成 13.6.3.23，其他文件逐字节不变。
    - 461B 的两个脚本和 59B 的 fast 脚本的 `OVERLAY_DIR` 指向它。启动时这个目录里的库排在环境自带的库前面加载。
    - checksum 列表和 `verify_overlays.sh` 同步更新：启动时校验 overlay 里的文件，对不上就不启动。
- **验证新库**：
    - 单节点 GPU 测试（job 92857）：四种 expert 形状、行数 1 到 70,000，13.6.3.23 上没有任何行数算错。
    - Transformer Engine 的 `Linear` 和 `GroupedLinear` 在新库上结果正确。TE 是按 13.5.1.27 的头文件编译的，没有重新编译，直接跑在 13.6.3.23 上。
    - !70 的 LR sweep（3 个 256 节点的 job）实际加载了它，每步 10.4 到 11.2 秒，没有报错。
- **防止悄悄用回旧库（!70）**：每个 rank 在 Python 启动前，先在自己的节点上读 overlay 里 5 个文件的开头，读不到就结束 job。否则那个节点会不报错地加载环境自带的 13.1.1.3。
- <span class="hl">**已经进了 ultra-prod。**</span> !66 自己没有单独合并，它的两个 commit 随 !70 在 11-21 23:07 合进 ultra-prod。在这之前，修复只存在于 !70 的分支上。

## 7. 还没补救的

- **59B 的两个正式脚本和长上下文脚本没有动。** 它们不用 overlay，加载环境自带的 13.1.1.3，在 59B 的形状上有这个 bug。
- **已经跑完的 run 没有重跑。** 包括已完成的 59B run，以及 11-20 在旧 overlay 上跑的 128 节点 461B 测试（job 88216、89089、91283）。这个 bug 对它们的结果影响有多大，没有测量。

<!-- tab: MXFP8 的漂移 -->

## 1. MXFP8 是什么

- 一种 8 位的数值格式。线性层的权重和激活存成 8 位的码（E4M3），每 32 个元素共用一个 2 的幂次的缩放系数。矩阵乘法直接在这种格式上做。
- 用它是为了速度和显存。461B 在 64 节点上：BF16 的 MFU 是 16.4%，MXFP8 是 21.9%。

## 2. 原本要用在网络的哪些地方

除了第一层和最后一层，中间所有层的线性层。

- **按深度**：第一层和最后一层保持 BF16（脚本参数 `--first-last-layers-bf16`，首尾各 1 层）。中间的层全部用 MXFP8：461B 是第 2 到 93 层（共 94 层），59B 是第 2 到 47 层（共 48 层）。
- **一层之内**，用 MXFP8 的是下面这些线性层。占比是 59B 上各部分在 MXFP8 乘加运算量里的份额。

| 模块                                                        | 占比   |
|-------------------------------------------------------------|--------|
| routed expert 的 fc1、fc2（融合的 expert MLP）              | 57.6%  |
| attention 的 QKV 投影和输出投影                             | 28.8%  |
| shared expert 的 fc1、fc2                                   | 7.2%   |
| latent projection（进 expert 前降维、出来后升维的两个投影） | 6.4%   |

- **"用 MXFP8"具体指三件事**：
    - 权重存成 MXFP8。optimizer 仍然保存 fp32 的主权重，每步再转一次。
    - 矩阵乘法的输入激活先舍入成 MXFP8 再乘，前向和反向都是。
    - expert 为反向暂存的中间结果也存成 MXFP8。正因为这样省显存，接收预算才能从 3.0 放到 4.8。
- **不用 MXFP8 的部分**：word embedding、所有 RMSNorm 的 gain、router、最后的输出层。漂移的正是这些 gain：它们自己没有被量化，但它们的梯度要经过量化过的矩阵乘法传回来。
- **试过的一个缩小范围的方案**：让 shared expert 和两个 latent projection 保持 BF16，其余不变。实测没有去掉剩余的漂移，attention 一侧反而更差。

## 3. 什么在漂移

开了 MXFP8 之后，有几类参数的大小会一步一步稳定地朝一个方向走，而 loss 几乎看不出来。下面是 59B 上的数字，对照的是已经跑完的参考 run（同样的 seed、数据和 teacher）。

| 量                                       | 开 MXFP8（两个 run）                  | 不开 MXFP8（三个 run）      |
|------------------------------------------|---------------------------------------|-----------------------------|
| 总参数范数减去参考值，step 2,500         | +5.4、+8.0                            | +1.1、+0.1                  |
| 同上，step 16,600 到 18,500              | +75、+72（总范数约 4,900，即约 1.5%） | 没跑到这么远                |
| MoE MLP 前面那个 gain 的平均值，step 501 | 1.0114                                | 1.0035 到 1.0040            |
| 训练 lm loss 相对参考值                  | +0.05% 到 +0.15%                      | −0.10%、−0.02%              |
| validation 相对参考值                    | 约 ±0.003 的散布                      | 同样的散布                  |
| router 平衡 bias 的范围，step 8,000 之后 | 0.47 到 0.48                          | 没跑到这么远（参考值 0.41） |

- <span class="hl">**最先漂的是每个 MoE MLP 前面的 RMSNorm gain**（`pre_mlp_layernorm`）。</span>47 个 MoE 层全部一起往上走，不是个别通道。step 501 时高 0.7%，step 1,000 时高 2.2%。
- **后来是 word embedding**。到 step 18,500，总范数的差距已经大于所有 gain 的范数平方之和，所以大部分差距这时在 embedding 里（step 17,700 时 embedding 的范数平方约高 7%）。embedding 是被 MXFP8 直接推动的，还是被漂移后的 gain 带动的，没有测过。
- **attention 一侧的 gain 和 fc2 前的 norm gain 也在漂**。这是后来 12,000 步的长 run 里看到的（第 6 节）。
- **router 也有反应**：它读的是同一个被 gain 缩放过的输入，平衡 bias 的范围和负载不均衡都更高。

## 4. 为什么会漂

<span class="hl">**一句话：MXFP8 的前向用的是舍入后的激活 Q(x)，反向却把它当成 x。这在"整体缩放"这个方向上留下一个很小、但符号始终相同的梯度误差。**</span>

- **gain 的梯度本来应该是多少。** 这个 gain 只决定 MLP 输入的整体大小，而 MLP 的输出在回到残差流之前还会再被归一化一次。所以 loss 基本不依赖这个大小，沿"把整个输入放大"这个方向的真实梯度是零。
- **MXFP8 下反向传播实际算出来的是什么。** 反向把 Q(x) 当成 x，于是缩放方向的梯度变成"在 Q(x) 处的梯度 · x"。它等于真实值减去"在 Q(x) 处的梯度 · 舍入误差"。平均下来，多出来的这一项是负的（舍入噪声的方差 × loss 的曲率），每个通道都一样，而且和输入的大小无关，因为 MXFP8 的舍入误差是相对误差。
- **结果。** 每一步的梯度都在说"gain 再大一点，loss 会降"，但 loss 其实不变，也没有任何东西把 gain 拉回来。

在真实的 MXFP8 kernel 上的函数级测量（单个 GPU，20 个 seed，随机权重，一个不依赖输入大小的测试 loss）：

| 量                                           | 结果                                                                           |
|----------------------------------------------|--------------------------------------------------------------------------------|
| 缩放方向的梯度，BF16 前向                    | 均值为零                                                                       |
| 同上，MXFP8 前向，反向传播算出来的           | 每放大 e 倍，是 loss 的 −0.56% 到 −0.61%，各种条件下都一样                     |
| 同上，MXFP8 前向，用有限差分量出来的真实导数 | −0.001% 到 −0.03%                                                              |
| 把反向换成 BF16                              | 偏移不变（−0.5647 对 −0.5637）                                                 |
| 误差来自哪些量                               | 两个被舍入的激活（MLP 输入 −0.29%，激活函数之后 −0.28%）；被舍入的权重贡献是 0 |
| 少一位尾数                                   | 偏移变成 3.94 倍（舍入噪声的功率是 3.93 倍），说明是二阶效应                   |

**为什么我们的配方会把它放大。**

- Adam 按梯度的大小做归一化，所以 0.5% 的偏差会变成每一步固定大小的移动，不会被平均掉。
- 这些 gain 和 MuonH 管的矩阵共用 7.9e-3 的学习率，一步大约移动 0.00004。换成常规 AdamW 的学习率，同样的偏差会小 20 到 30 倍。
- gain 没有 weight decay，Adam 的 epsilon 是 1e-8，没有东西把它拉回来。
- MuonH 把每个矩阵的范数固定住，MLP 输入的大小完全由这个 gain 决定，别处吸收不了。

**为什么 loss 几乎不动。** 漂移的方向正好是 loss 几乎看不见的方向：动的都是"大小"，而每个用到它们的地方后面都跟着一次归一化，会把这个大小除掉。也正因为这个方向上真实梯度很小，一个 0.5% 的偏差才不会被信号盖住。所以"漂得很远"和"loss 没反应"是同一个原因。

## 5. 怎么发现的

- **11-18 凌晨：从日志里的总参数范数看出来的。** 带 MXFP8 的优化版 59B run（!47 的代码），日志里的 `params norm` 减去参考 run 的值，从大约 step 700 起是一条直线，每 1,000 步增加 4.5 到 5.0，所有 256 节点的优化版 run 都这样，而 loss 一直贴着参考值。最早能看出来是 job 79468 的 step 1,910 到 3,000，当天 14:52 被正式提出。Runlong 对 !47 做 review 时也独立看到了同一个现象。
- **先排除了一个读数错误。** 前 800 步的差距是假的：日志里的范数读的是 rank 上不归自己管的权重的 MXFP8 副本。后面的增长是真的：在一个 64 节点的 run 里每 50 步记录 fp32 主权重的真实范数（job 84007），差距照样在涨。
- **11-18 21:10：Yufan 派了 4 个 agent 并行调查。** 每个 agent 一个角度（机制、噪声路径、对照、影响和修复），第 5 个 agent 负责跑 GPU 实验。规则是：所有发现写到同一块公告板上，标明是实测、读代码还是推断；每个 agent 结束前必须用自己的检查去确认或反驳别人的至少两条结论。
- **21:25 的结论是"还不能确定是 MXFP8"。** 当时所有超过 31 步的优化版 run 都开着 MXFP8，没有对照；"MXFP8 的梯度噪声经过 Adam 的 epsilon 累积"这个假设和时间曲线对不上。结论里列出了要做的对照实验。
- **11-19 早上定案**（04:15 根因总结，06:45 团队总结）。起决定作用的实验：
    1. **固定状态重放。** 取一个不开 MXFP8 时在 step 500 存下的状态，分别开和不开 MXFP8 继续跑，seed 和数据相同。第一步时权重完全一样，两边的 gain 梯度余弦是 0.998，但开 MXFP8 的那个在前 21 步的每一步都朝同一个方向偏了 0.3% 到 1.3%。平均 gain 在 20 次更新后高 0.0006，100 次后 0.0038，300 次后 0.0107，是一条直线。说明这个效应立刻就有，和训练到哪一步无关。
    2. **打开 MXFP8 模式但什么都不量化，结果是干净的。** 所以参数 gather、梯度 buffer 复用、stash、主权重的处理都不是原因。
    3. **分部件试。** 只在 routed expert 里用 MXFP8，偏移是完整的；除 routed expert 以外都用，偏移大约一半。
    4. **排除的因素。** 融合的 expert kernel（不融合也一样漂）、第一层和最后一层、节点数（64 和 256 节点一致）、run 之间的随机差异。
- **试过但没用的办法**：输入端多留几层 BF16（反而更差）；expert 不融合；expert 的第一个矩阵乘法用 BF16；前向用 MXFP8、反向用高精度（偏移完全一样，说明偏差是前向带进来的）；把这个 gain 的范数固定住（gain 不动了，embedding 却涨起来）。

## 6. 修复做到哪了：corrected backward

- **做法。** 对输入的每一行 x，设舍入误差 e = Q(x) − x，反向返回 `dX + x · <dX, e> / <x, x>`，前向逐位不变。它是加了一项，不是一个更精确的梯度。
- **加在三个地方**：MoE 里 `te.Linear` 的输入（shared expert 和 latent projection）；routed expert 的 fc1 输入（在 dispatch 复制之前，每个 token 改一次）；routed expert 的 fc2 输入（在 SwiGLU 的反向 kernel 里）。
- **函数级效果**：缩放方向的偏移从 −0.56% 降到 −0.008%。

训练里的效果（59B，16 节点，4 个 seed，step 250 到 1,250，看第 17 到 47 层 MoE MLP 前的 gain）：

| 配置                                        | 超出 BF16 的漂移   | 去掉了多少   | 步时间（相对不带修正的 MXFP8）   |
|---------------------------------------------|--------------------|--------------|----------------------------------|
| MXFP8，不修正                               | +1.24              | —            | 2,516 ms                         |
| 只修正第一个矩阵乘法                        | +0.80              | 36%          | +0.4%                            |
| Yufan 的完整修正（单独一遍）                | +0.14              | 89%          | +27%                             |
| 放进 kernel 里的修正（Rohit，定下来的方案） | +0.12              | 91%          | +0.8%                            |
| BF16                                        | 参考               |              | +16%（2,923 ms）                 |

- **59B 的长 run（12,000 步）**：带修正时，MoE MLP 前的 gain 全程和 BF16 同一水平（+0.24%；两个 BF16 run 之间本身相差 +0.43%；不修正是 +2.09%）。
- <span class="hl">**没修好的**：attention 一侧的 gain 和 fc2 前的 norm gain。</span>到 step 11,900，带修正的 run 分别是 +2.76%（attention 前的 gain）、+2.64%（QKV norm gain）、+3.37%（fc2 norm gain），比不修正时的一半略多，还在涨，是两个 BF16 run 之间差异的 2.5 到 4 倍。训练和 validation 的 loss 看不出任何区别。
- **461B 上**：修正能减小漂移，但去不掉。59B 上"和 BF16 同一水平"的结果不能直接搬过来。
- **速度**（461B，64 和 128 节点）：BF16 16.4% MFU；MXFP8 21.9%；MXFP8 加修正 21.5% 到 21.7%。

## 7. 现在的决定和还不知道的

- <span class="hl">**461B 的 production 用 BF16，不开 MXFP8**（模型负责人 11-21 的决定）。</span>脚本里写的是：在 corrected backward 进入正式代码之前，MXFP8 不用于 production。代价是大约 5 个百分点的 MFU。
- **代码在哪**：合进 ultra-prod 的 !47 是不含 MXFP8 的版本。MXFP8 加 corrected backward 在 !51（Yufan，Draft）和 Rohit 的几个分支上，没有合并。
- **还不知道的**：
    - 上面的机制能不能解释训练里漂移的全部大小。形式对得上，大小取决于真实 loss 的曲率，没有测过。
    - embedding 为什么后来会涨，以及为什么固定住 gain 之后它涨得更快。
    - 461B 跑完 745,000 步会不会因此受损。59B 只跟到了 step 18,500，loss 一直在 +0.15% 以内。

<!-- tab: HybridEP -->

## 1. 要解决的问题：token 要送到 expert 所在的 GPU

- MoE 层里，router 给每个 token 选出 top-k 个 expert。expert 分散在一个 expert 组（EP 组）的多个 GPU 上，所以 token 的向量要先送到 expert 所在的 GPU（dispatch），算完再送回来合并（combine）。
- 461B 的数字：512 个 expert，每个 token 选 16 个；EP 是 16，所以每个 rank 放 32 个 expert。每个 rank 一个 micro-batch 有 8,192 个 token（32,768 除以 CP 4）。每个 token 要去 16 个 expert，于是平均每个 rank 每个 micro-batch 要接收 131,072 行，每个 expert 平均 4,096 行。
- 每个 MoE 层的前向做一次，反向再做一次，所以它的速度直接进到步时间里。

<figure style="margin:18px 0"><svg viewBox="0 0 850 300" role="img" aria-label="一个 token 从 rank 0 经 NVLink 被分发到放着它的 expert 的 rank，算完再送回 rank 0" style="max-width:100%;height:auto"><defs><marker id="hy1b" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" style="fill:var(--accent)"/></marker><marker id="hy1y" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" style="fill:var(--hl)"/></marker><marker id="hy1c" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" fill="currentColor"/></marker></defs><rect x="10" y="36" width="830" height="252" rx="10" fill="none" stroke="currentColor" stroke-opacity="0.5" stroke-dasharray="6 5"/><text x="22" y="26" font-size="13" fill="currentColor">一个 NVLink 域：同一个机架里的 4 个节点、16 个 rank（一个 expert 组）</text><rect x="50" y="58" width="160" height="192" rx="6" style="fill:var(--head)" opacity="0.45"/><text x="130" y="74" text-anchor="middle" font-size="12" fill="currentColor">rank 0</text><rect x="60" y="82" width="140" height="38" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="130" y="105" text-anchor="middle" font-size="12" fill="currentColor">8,192 个 token</text><rect x="60" y="148" width="140" height="28" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="130" y="166" text-anchor="middle" font-size="12" fill="currentColor">接收缓冲区</text><rect x="60" y="198" width="140" height="42" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="130" y="223" text-anchor="middle" font-size="12" fill="currentColor">32 个 expert</text><rect x="240" y="58" width="160" height="192" rx="6" style="fill:var(--head)" opacity="0.45"/><text x="320" y="74" text-anchor="middle" font-size="12" fill="currentColor">rank 1</text><rect x="250" y="82" width="140" height="38" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="320" y="105" text-anchor="middle" font-size="12" fill="currentColor">8,192 个 token</text><rect x="250" y="148" width="140" height="28" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="320" y="166" text-anchor="middle" font-size="12" fill="currentColor">接收缓冲区</text><rect x="250" y="198" width="140" height="42" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="320" y="223" text-anchor="middle" font-size="12" fill="currentColor">32 个 expert</text><rect x="430" y="58" width="160" height="192" rx="6" style="fill:var(--head)" opacity="0.45"/><text x="510" y="74" text-anchor="middle" font-size="12" fill="currentColor">rank 2</text><rect x="440" y="82" width="140" height="38" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="510" y="105" text-anchor="middle" font-size="12" fill="currentColor">8,192 个 token</text><rect x="440" y="148" width="140" height="28" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="510" y="166" text-anchor="middle" font-size="12" fill="currentColor">接收缓冲区</text><rect x="440" y="198" width="140" height="42" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="510" y="223" text-anchor="middle" font-size="12" fill="currentColor">32 个 expert</text><rect x="650" y="58" width="160" height="192" rx="6" style="fill:var(--head)" opacity="0.45"/><text x="730" y="74" text-anchor="middle" font-size="12" fill="currentColor">rank 15</text><rect x="660" y="82" width="140" height="38" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="730" y="105" text-anchor="middle" font-size="12" fill="currentColor">8,192 个 token</text><rect x="660" y="148" width="140" height="28" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="730" y="166" text-anchor="middle" font-size="12" fill="currentColor">接收缓冲区</text><rect x="660" y="198" width="140" height="42" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="730" y="223" text-anchor="middle" font-size="12" fill="currentColor">32 个 expert</text><text x="620" y="160" text-anchor="middle" font-size="18" fill="currentColor">…</text><g fill="none" stroke-width="1.8" style="stroke:var(--accent)"><path d="M130 120 L130 147" marker-end="url(#hy1b)"/><path d="M130 134 L730 134"/><path d="M320 134 L320 147" marker-end="url(#hy1b)"/><path d="M730 134 L730 147" marker-end="url(#hy1b)"/></g><text x="525" y="129" text-anchor="middle" font-size="12" style="fill:var(--accent)">① dispatch：直接写进目标 rank 的接收缓冲区</text><g fill="none" stroke="currentColor" stroke-width="1.4"><path d="M130 176 L130 197" marker-end="url(#hy1c)"/><path d="M320 176 L320 197" marker-end="url(#hy1c)"/><path d="M730 176 L730 197" marker-end="url(#hy1c)"/></g><text x="338" y="191" font-size="12" fill="currentColor">② 算 MLP</text><g fill="none" stroke-width="1.8" style="stroke:var(--hl)"><path d="M130 240 L130 262"/><path d="M320 240 L320 262"/><path d="M730 240 L730 262"/><path d="M730 262 L30 262 L30 101 L58 101" marker-end="url(#hy1y)"/></g><text x="525" y="279" text-anchor="middle" font-size="12" style="fill:var(--hl)">③ combine：结果送回 rank 0，按路由概率加权求和</text></svg><figcaption style="color:var(--muted);font-size:13px;margin-top:6px">图 1：rank 0 上的一个 token 被 router 分给了 rank 0、1、15 上的 expert。蓝色是送出去，黄色是送回来。rank 2 上没有它选中的 expert，所以什么都不收。</figcaption></figure>

## 2. HybridEP 是什么

- NVIDIA 写的 token 分发后端，代码在 DeepEP 仓库的 `hybrid-ep` 分支。Megatron 通过它的 flex dispatcher 调用。
- 针对的硬件：一个机架里所有 GPU 都用 NVLink 连在一起的机器（GB200、GB300 的 NVL72）。
- 做法：用 GPU 上的 kernel 直接把 token 写进目标 GPU 的接收缓冲区，走 NVLink，不经过 NCCL，也不经过 CPU。排序、发送、在目标端按 expert 排好，融合在一次 kernel 调用里。
- 名字里的 hybrid 指两种通路：同一个 NVLink 域内走 NVLink，跨域走 RDMA。<span class="hl">我们用的这个版本没有跨机架的通路，所以一个 EP 组必须在同一个机架里。</span>

<figure style="margin:18px 0"><svg viewBox="0 0 850 215" role="img" aria-label="all-to-all 分五步做，HybridEP 把排序和发送融合成一个 kernel" style="max-width:100%;height:auto"><defs><marker id="hy2c" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" fill="currentColor"/></marker></defs><text x="20" y="24" font-size="13" fill="currentColor">all-to-all：五步分开做，发送交给通用的通信库 NCCL</text><rect x="20" y="36" width="140" height="40" rx="5" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="90" y="60" text-anchor="middle" font-size="12" fill="currentColor">按 expert 排序</text><path d="M160 56 L178 56" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#hy2c)"/><rect x="180" y="36" width="140" height="40" rx="5" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="250" y="60" text-anchor="middle" font-size="12" fill="currentColor">NCCL all-to-all</text><path d="M320 56 L338 56" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#hy2c)"/><rect x="340" y="36" width="140" height="40" rx="5" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="410" y="60" text-anchor="middle" font-size="12" fill="currentColor">expert 计算</text><path d="M480 56 L498 56" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#hy2c)"/><rect x="500" y="36" width="140" height="40" rx="5" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="570" y="60" text-anchor="middle" font-size="12" fill="currentColor">NCCL all-to-all</text><path d="M640 56 L658 56" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#hy2c)"/><rect x="660" y="36" width="140" height="40" rx="5" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="730" y="60" text-anchor="middle" font-size="12" fill="currentColor">还原顺序</text><text x="20" y="128" font-size="13" fill="currentColor">HybridEP：排序和发送融合成一个 GPU kernel，直接写对方的显存</text><rect x="20" y="140" width="300" height="40" rx="5" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.8"/><text x="170" y="164" text-anchor="middle" font-size="12" fill="currentColor">dispatch kernel：排序 + 发送 + 按 expert 排好</text><path d="M320 160 L338 160" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#hy2c)"/><rect x="340" y="140" width="140" height="40" rx="5" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="410" y="164" text-anchor="middle" font-size="12" fill="currentColor">expert 计算</text><path d="M480 160 L498 160" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#hy2c)"/><rect x="500" y="140" width="300" height="40" rx="5" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.8"/><text x="650" y="164" text-anchor="middle" font-size="12" fill="currentColor">combine kernel：还原 + 送回 + 加权求和</text><g stroke="currentColor" stroke-opacity="0.35" stroke-dasharray="3 4"><path d="M20 80 L20 138"/><path d="M320 80 L320 138"/><path d="M500 80 L500 138"/><path d="M800 80 L800 138"/></g></svg><figcaption style="color:var(--muted);font-size:13px;margin-top:6px">图 2：两种做法对同一件事的分工。上面两格在 HybridEP 里是一格，下面同理。</figcaption></figure>

|                 | all-to-all         | HybridEP                                  |
|-----------------|--------------------|-------------------------------------------|
| 谁搬数据        | NCCL（通用通信库） | 专用的 GPU kernel，直接写对方显存         |
| 排序和发送      | 分开的几步         | 融合成一步                                |
| 占用的 GPU 资源 | 由 NCCL 决定       | 固定数量的 SM（GPU 上的计算单元），可以设 |
| 硬件要求        | 没有特别要求       | EP 组在同一个 NVLink 域里                 |

## 3. 一个 MoE 层里的四步

1. **路由。** router 给出每个 token 的 16 个 expert 和对应的概率。
2. **准备元数据。** EP 组内交换路由表（一次 all-gather），每个 rank 就知道自己会从谁那里收到多少行。
3. **dispatch，然后 expert 计算。** token 被写到目标 rank 的接收缓冲区，并且已经按 expert 排好，expert 的 MLP 直接在上面算。
4. **combine。** 结果送回发出 token 的 rank，按路由概率加权求和，恢复原来的 token 顺序。

反向正好反过来：combine 的反向是把梯度分发出去，dispatch 的反向是把梯度收回来。

## 4. 接收预算：缓冲区固定多大，超了怎么办

<figure style="margin:18px 0"><svg viewBox="0 0 850 200" role="img" aria-label="接收缓冲区固定为平均值的 3.0 倍，超出的一步整步重放" style="max-width:100%;height:auto"><g font-size="12" fill="currentColor"><text x="140" y="62" text-anchor="end">一般的一步</text><text x="140" y="122" text-anchor="end">超出预算的一步</text><text x="330" y="26" text-anchor="middle">平均值</text><text x="690" y="26" text-anchor="middle">预算 3.0</text></g><g stroke="currentColor" stroke-opacity="0.5" stroke-dasharray="3 4"><path d="M330 32 L330 150"/></g><path d="M690 32 L690 150" stroke="currentColor" stroke-width="1.6"/><rect x="150" y="44" width="540" height="28" rx="4" fill="none" stroke="currentColor" stroke-opacity="0.45"/><rect x="150" y="44" width="250" height="28" rx="4" style="fill:var(--accent)" opacity="0.55"/><rect x="150" y="104" width="540" height="28" rx="4" fill="none" stroke="currentColor" stroke-opacity="0.45"/><rect x="150" y="104" width="540" height="28" rx="4" style="fill:var(--accent)" opacity="0.55"/><rect x="690" y="104" width="80" height="28" style="fill:var(--hl)" opacity="0.85"/><text x="780" y="122" font-size="12" style="fill:var(--hl)">放不下</text><text x="150" y="172" font-size="12" fill="currentColor">框 = 固定分配的接收缓冲区；蓝色 = 这一步实际收到的行数</text><text x="150" y="190" font-size="12" style="fill:var(--hl)">超出时不丢 token：这一步整个重放一遍，重放时按实际需要的行数来</text></svg><figcaption style="color:var(--muted);font-size:13px;margin-top:6px">图 3：接收预算。每一步路由不同，一个 rank 收到的行数会变；缓冲区的大小是固定的。</figcaption></figure>

- **预算是什么。** `--moe-expert-rank-capacity-factor` 给每个 rank 的接收行数设一个固定的上限。461B 是 3.0。
- **为什么要固定。** stack 把 MoE 的整个流程捕获成 CUDA graph，形状必须是固定的；接收缓冲区和 expert 为反向暂存的中间结果，也都按这个上限分配显存。
- <span class="hl">**超了怎么办：不丢 token，整步重放。**</span> HybridEP 自己的行为是丢掉超出的 token。我们检测到超出后，把这一步整个重放一遍，重放时不用固定上限，按这一步真正需要的行数来。为此给 DeepEP 打了一个补丁：发生超出时，kernel 报告这一步实际需要多少行。
- **3.0 和 4.8。** 带 MXFP8 时，expert 暂存的是 8 位数据，显存够用，预算可以是 4.8。不带 MXFP8（现在的 production）只放得下 3.0，而且 expert 要在反向里重算 fc1，不保留它的输出。
- **没有测过的**：真实数据上有多少步会超过 3.0，以及重放那一步要多少显存。

## 5. 我们怎么接进来的

- **库。** DeepEP `hybrid-ep` 分支的 commit `4e890fd`。Python 环境里没有它，用 `production/build_deepep_hybridep.sh` 针对我们的环境编译。带 stack 的启动用的是 overlay 里打过补丁的那一份，排在 `PYTHONPATH` 前面。
- **Megatron 这边。** 参数是 `--moe-token-dispatcher-type flex --moe-flex-dispatcher-backend hybridep`。代码在 `megatron/core/transformer/moe/fused_a2a.py`（`HybridEPDispatch`、`HybridEPCombine`）和 `token_dispatcher.py`（`_HybridEPManager`）。
- **kernel 在启动时编译。** 每个 rank 启动时用 `nvcc` 编译自己的 dispatch 和 combine kernel，放在节点本地的目录（`HYBRID_EP_CACHE_DIR=/tmp/<user>/hybridep`）。库的默认目录是 home（NFS）；放在 Lustre 上遇到过存储抖动，第一步卡了几分钟。
- **机架约束。** 一个 EP 组的 16 个 rank 是连续的 4 个节点，必须在同一个机架，sbatch 用 `--segment=4` 保证。跨两个机架的组会在第一步的第一次 dispatch 停下。
- <span class="hl">**关掉了库自带的 all-gather。**</span> 它在有 rank 迟到约 20 秒后会放弃等待，继续用那个 rank 上一次的路由表，悄悄把数据弄错。我们改用 NCCL 的 all-gather。

461B 的设置：

| 设置                                       | 值   | 含义                                         |
|--------------------------------------------|------|----------------------------------------------|
| `--moe-flex-dispatcher-num-sms`            | 48   | dispatch 和 combine kernel 占用的 SM 数      |
| `--moe-hybridep-num-sms-preprocessing`     | 32   | 准备元数据的 kernel 占用的 SM 数             |
| `NUM_OF_HYBRID_EP_RANKS_PER_NVLINK_DOMAIN` | 16   | 一个 NVLink 域里的 rank 数，等于 EP 组的大小 |
| `USE_MNNVL`                                | 1    | 使用多节点 NVLink                            |
| `NUM_OF_TOKENS_PER_CHUNK_COMBINE_API`      | 128  | combine kernel 每一块搬的 token 数           |
| `--moe-expert-rank-capacity-factor`        | 3.0  | 接收预算                                     |
| `--moe-permute-fusion`                     | 开   | 排序和发送融合                               |

## 6. 效果和限制

- **速度**（59B，8 节点）：combine 每块搬 128 个 token 时，每步 3.16 秒，all-to-all 是 3.53 秒，短 11%。用库的默认值 64 时和 all-to-all 一样，都是 3.62 秒。在完整的 stack 上换回 all-to-all 会慢 14% 到 18%。
- **数值。** 同样的初始权重和数据，第 1 步的 lm loss：HybridEP 是 12.33947，all-to-all 是 12.34046。相差约 1.3e-3，是 bf16 下求和顺序不同的量级。那次没有设预算，没有 token 被丢。
- **什么时候开始用的。** 59B 从 11-11 起；461B 从 11-20 起，之前用的是 Megatron 的 all-to-all。
- **限制**：EP 组必须在同一个机架；路由概率只支持 fp32；dispatch 不支持 FP8。

<!-- tab: 梯度汇总的顺序 -->

## 1. 要做的事：把 1,024 份梯度加起来

- 数据并行时，每个 rank 用自己的数据算出一份梯度。更新之前，要把所有 rank 的梯度加在一起（all-reduce）。
- 461B 的 dense 梯度要在 1,024 个 rank 上相加；expert 的梯度在 64 个 rank 上相加。
- 这一步由通信库 NCCL 完成。按什么顺序加，由 NCCL 自己根据 rank 数和数据块的大小决定，我们事先不知道。
- 用 `--grad-reduce-in-bf16` 时，梯度的 buffer 是 BF16：每个 rank 先把自己的梯度除以 rank 数，再用 BF16 相加。不用这个参数时是 fp32。

## 2. 两种相加顺序

<figure style="margin:18px 0"><svg viewBox="0 0 850 235" role="img" aria-label="环形是一个接一个往累计和上加，树形是两两相加再两两相加" style="max-width:100%;height:auto"><defs><marker id="gr1c" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" fill="currentColor"/></marker></defs><text x="20" y="22" font-size="13" fill="currentColor">环形：一个接一个，往累计和上加</text><text x="455" y="22" font-size="13" fill="currentColor">树形：两两相加，结果再两两相加</text><path d="M425 10 L425 225" stroke="currentColor" stroke-opacity="0.3" stroke-dasharray="3 4"/><circle cx="45" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="45" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M45 76 L45 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="28" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="45" y="116" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M62 112 L73 112" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><circle cx="91" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="91" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M91 76 L91 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="74" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="91" y="116" text-anchor="middle" font-size="12" fill="currentColor">2</text><path d="M108 112 L119 112" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><circle cx="137" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="137" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M137 76 L137 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="120" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="137" y="116" text-anchor="middle" font-size="12" fill="currentColor">3</text><path d="M154 112 L165 112" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><circle cx="183" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="183" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M183 76 L183 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="166" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="183" y="116" text-anchor="middle" font-size="12" fill="currentColor">4</text><path d="M200 112 L211 112" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><circle cx="229" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="229" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M229 76 L229 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="212" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="229" y="116" text-anchor="middle" font-size="12" fill="currentColor">5</text><path d="M246 112 L257 112" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><circle cx="275" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="275" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M275 76 L275 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="258" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="275" y="116" text-anchor="middle" font-size="12" fill="currentColor">6</text><path d="M292 112 L303 112" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><circle cx="321" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="321" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M321 76 L321 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="304" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="321" y="116" text-anchor="middle" font-size="12" fill="currentColor">7</text><path d="M338 112 L349 112" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><circle cx="367" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="367" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><path d="M367 76 L367 97" fill="none" stroke="currentColor" stroke-width="1.3" marker-end="url(#gr1c)"/><rect x="350" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="367" y="116" text-anchor="middle" font-size="12" fill="currentColor">8</text><text x="20" y="150" font-size="12" fill="currentColor">上排：每个 rank 的值。下排：传到这个 rank 时的累计和。</text><text x="20" y="170" font-size="12" style="fill:var(--hl)">越往后，越是"一个大数加一个小数"。</text><circle cx="470" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="470" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><circle cx="516" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="516" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><circle cx="562" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="562" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><circle cx="608" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="608" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><circle cx="654" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="654" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><circle cx="700" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="700" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><circle cx="746" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="746" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><circle cx="792" cy="62" r="14" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="792" y="66" text-anchor="middle" font-size="12" fill="currentColor">1</text><g fill="none" stroke="currentColor" stroke-width="1.3"><path d="M470 76 L493 99"/><path d="M516 76 L493 99"/><path d="M562 76 L585 99"/><path d="M608 76 L585 99"/><path d="M654 76 L677 99"/><path d="M700 76 L677 99"/><path d="M746 76 L769 99"/><path d="M792 76 L769 99"/><path d="M493 125 L539 147"/><path d="M585 125 L539 147"/><path d="M677 125 L723 147"/><path d="M769 125 L723 147"/><path d="M539 173 L631 195"/><path d="M723 173 L631 195"/></g><rect x="476" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="493" y="116" text-anchor="middle" font-size="12" fill="currentColor">2</text><rect x="568" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="585" y="116" text-anchor="middle" font-size="12" fill="currentColor">2</text><rect x="660" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="677" y="116" text-anchor="middle" font-size="12" fill="currentColor">2</text><rect x="752" y="99" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="769" y="116" text-anchor="middle" font-size="12" fill="currentColor">2</text><rect x="522" y="147" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="539" y="164" text-anchor="middle" font-size="12" fill="currentColor">4</text><rect x="706" y="147" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="723" y="164" text-anchor="middle" font-size="12" fill="currentColor">4</text><rect x="614" y="195" width="34" height="26" rx="4" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="631" y="212" text-anchor="middle" font-size="12" fill="currentColor">8</text><text x="455" y="215" font-size="12" style="fill:var(--accent)">每次相加的两个数一样大。</text></svg><figcaption style="color:var(--muted);font-size:13px;margin-top:6px">图 1：8 个 rank、每个 rank 的值都是 1 时的两种相加顺序。结果都是 8，区别在于每一次相加时两个数的大小差多少。</figcaption></figure>

- **环形**：rank 排成一串，累计和一个接一个往下传，每个 rank 把自己的值加上去。算式是 `((g1 + g2) + g3) + g4 + …`。
- **树形**：两两相加，结果再两两相加，一层一层往上。算式是 `(g1 + g2) + (g3 + g4)`，再往上合并。

## 3. BF16 下为什么顺序有影响

BF16 只有 8 位二进制有效数字。大数加小数时，小数如果比大数相邻两个可表示值的间隔的一半还小，就被舍入掉，等于没加。

<figure style="margin:18px 0"><svg viewBox="0 0 850 265" role="img" aria-label="把 1,024 个 1 用 BF16 按环形顺序相加，累计和到 256 就不再增加" style="max-width:100%;height:auto"><path d="M90 25 L90 220 L785 220" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M260 220 L260 225" stroke="currentColor"/><text x="260" y="239" text-anchor="middle" font-size="12" fill="currentColor">256</text><path d="M430 220 L430 225" stroke="currentColor"/><text x="430" y="239" text-anchor="middle" font-size="12" fill="currentColor">512</text><path d="M600 220 L600 225" stroke="currentColor"/><text x="600" y="239" text-anchor="middle" font-size="12" fill="currentColor">768</text><path d="M770 220 L770 225" stroke="currentColor"/><text x="770" y="239" text-anchor="middle" font-size="12" fill="currentColor">1,024</text><path d="M85 172.5 L90 172.5" stroke="currentColor"/><text x="81" y="176.5" text-anchor="end" font-size="12" fill="currentColor">256</text><path d="M85 125 L90 125" stroke="currentColor"/><text x="81" y="129" text-anchor="end" font-size="12" fill="currentColor">512</text><path d="M85 77.5 L90 77.5" stroke="currentColor"/><text x="81" y="81.5" text-anchor="end" font-size="12" fill="currentColor">768</text><path d="M85 30 L90 30" stroke="currentColor"/><text x="81" y="34" text-anchor="end" font-size="12" fill="currentColor">1,024</text><text x="437.5" y="260" text-anchor="middle" font-size="12" fill="currentColor">已经加进去的个数</text><text x="98" y="20" font-size="12" fill="currentColor">累计和</text><path d="M260 172.5 L260 220" stroke="currentColor" stroke-opacity="0.35" stroke-dasharray="3 4"/><path d="M90 220 L770 30" fill="none" stroke-width="2.2" style="stroke:var(--accent)"/><path d="M90 220 L260 172.5 L770 172.5" fill="none" stroke-width="2.6" style="stroke:var(--hl)"/><text x="762" y="34" text-anchor="end" font-size="12" style="fill:var(--accent)">fp32，或者 BF16 按树形加：1,024</text><text x="515" y="163.5" text-anchor="middle" font-size="12" style="fill:var(--hl)">BF16 按环形加：到 256 就不再涨，后面 768 个 1 全丢了</text></svg><figcaption style="color:var(--muted);font-size:13px;margin-top:6px">图 2：把 1,024 个 1 加起来。BF16 在 256 以上只能表示偶数，256 + 1 会舍入回 256。</figcaption></figure>

- **环形**：加到几百个之后，累计和已经比每一个加数大几百倍，后面的加数开始被丢掉，结果系统性地偏小。
- **树形**：每次相加的两个数大小差不多，丢得少得多，但不是完全不丢。
- **fp32**：有 24 位有效数字，1,024 个数相加没有这个问题。
- **丢掉的偏偏是信号。** 只有各个 rank 符号一致的那部分梯度才会让累计和越来越大，而符号一致的部分正是梯度里有用的信号。符号随机的噪声部分反而不受影响。
- **别的检查看不出来。** 每个 rank 收到的是同一个（偏小的）和，所以比较各个副本是否一致的检查发现不了它。

## 4. 实测

对同样的输入，BF16 汇总和 fp32 汇总的差距（job 36698）：

| rank 数   | 环形                                                       | 树形            |
|-----------|------------------------------------------------------------|-----------------|
| 128       | 偏 1.1% 到 1.6%（这是 NCCL 在 128 个 rank 上自己选的顺序） | —               |
| 256       | 偏 1.6% 到 5.2%，系统性偏差最多 3%                         | 偏 0.3% 到 0.5% |

训练里的对比（59B，256 个 rank，不带 MXFP8，同样的节点，150 次更新后和 fp32 汇总的 run 比）：

| 汇总顺序                                            | embedding 范数   | Adam 训练的那部分参数的范数   |
|-----------------------------------------------------|------------------|-------------------------------|
| 环形（NCCL 在 256 个 rank 上对 dense 梯度自己选的） | −1.95%           | −1.45%                        |
| 树形（`NCCL_ALGO=allreduce:tree`）                  | −0.32%           | −0.22%                        |

- 树形不增加步时间。
- 每种顺序只跑了一次。<span class="hl">256 个 rank 以上没有测过，461B 上也没有测过。</span>
- 树形还剩多少偏差只有估算：NCCL 的树形只在节点之间是树，同一个节点里的 4 个 rank 仍然是一串。按这个结构估算，1,024 个 rank 时偏差约 −0.65%，4,096 个 rank 时约 −0.96%。

## 5. 启动检查

`examples/hyperp_layerwise/grad_reduce_check.py`，!47 加的，!64 改过。

- **做什么。** 第一步之前，在模型真正用来汇总梯度的那些进程组上，用一组已知的同号数做一次 BF16 的汇总，和 fp32 的结果比，每个组打印一行。
- **什么时候拒绝启动。** 平均误差或 rms 超过 3%；或者组里超过 128 个 rank，而结果没有明显好过环形求和。
- **为什么要按模型的数据块大小来测。** NCCL 按数据块的大小选顺序。在 256 个 rank 上实测过：128 MiB 的块走了树形，通过了检查；256 MiB 的块和真实的梯度块走的是环形，偏 10.9%（job 87941）。所以 !64 把检查改成用模型里最小和最大的 BF16 梯度块的大小来测。
- **不能被环境变量关掉。** 原来有四个环境变量可以跳过检查或者放宽阈值，!64 之后都不读了。只留一个入口参数 `--hyperp-grad-reduce-check 0`，用了会记在日志和 checkpoint 里，production 脚本都不传它。
- 用 fp32 汇总的启动（59B）不做这个检查，也不打印。

## 6. 现在各个脚本用什么

| 脚本            | 梯度汇总         | 顺序                                                                        |
|-----------------|------------------|-----------------------------------------------------------------------------|
| 59B 的正式脚本  | fp32（11-09 起） | 不固定，NCCL 自己选（bucket 这么大的 buffer 选的是环形）；fp32 下不影响结果 |
| 461B 的正式脚本 | BF16             | 固定树形：`NCCL_ALGO=allreduce:tree`                                        |

461B 是怎么变成现在这样的：

| 时间                     | 461B 的设置      | 原因                                         |
|--------------------------|------------------|----------------------------------------------|
| 11-20 之前               | BF16，不固定顺序 | 原来的默认                                   |
| 11-20 14:01（!60）       | fp32             | BF16 在 1,024 个 rank 上求和超出了测过的范围 |
| 11-21 03:21（!65）到现在 | BF16，固定树形   | stack 并进来之后，fp32 汇总放不进显存        |

- <span class="hl">**461B 的 production 现在用的是 BF16 加树形。**</span>
- **为什么不用 fp32。** 带 stack 时，同样的参数去掉 `--grad-reduce-in-bf16`，在 128 节点上第 2 步有三个 rank 显存不足（job 88893，只跑了一次）；带这个参数时同样的节点跑完了 2,000 步（job 88216）。
- **fp32 的代价**（59B 上的数字）：梯度 buffer 每个参数多 2 字节，每个 GPU 多约 17 GiB；每步汇总的数据量翻倍。
- **还没有定的。** 脚本里把这一项标为未解决：128 节点的显存不足不能说明 1,024 节点的情况，那里每个 rank 持有的 optimizer 状态更少。要么在 1,024 节点上试一次 fp32 看放不放得下，要么决定就用 BF16。

<!-- tab: MoE 问答 -->

## 问题 1：每个 expert 拿到的 token 数不一样，代码里怎么处理

<span class="hl">不把各个 expert 补成一样长。所有行按 expert 排成一个连续的大张量，另外带一张"每个 expert 多少行"的表，矩阵乘法按这张表分段做。</span>

<figure style="margin:18px 0"><svg viewBox="0 0 850 345" role="img" aria-label="6 个 token 各选 2 个 expert，按 expert 排成 12 行，分成 5、4、3 行三段各乘各的权重，再加回原来的位置" style="max-width:100%;height:auto"><defs><marker id="mq1c" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" fill="currentColor"/></marker></defs><text x="30" y="20" font-size="13" fill="currentColor">6 个 token，每个选 2 个 expert</text><text x="300" y="20" font-size="13" fill="currentColor">按 expert 排好的 12 行</text><text x="700" y="20" font-size="13" fill="currentColor">加回原来的位置</text><rect x="30" y="40" width="130" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="95" y="56" text-anchor="middle" font-size="12" fill="currentColor">t0：E0、E1</text><rect x="30" y="70" width="130" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="95" y="86" text-anchor="middle" font-size="12" fill="currentColor">t1：E0、E2</text><rect x="30" y="100" width="130" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="95" y="116" text-anchor="middle" font-size="12" fill="currentColor">t2：E0、E1</text><rect x="30" y="130" width="130" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="95" y="146" text-anchor="middle" font-size="12" fill="currentColor">t3：E0、E1</text><rect x="30" y="160" width="130" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="95" y="176" text-anchor="middle" font-size="12" fill="currentColor">t4：E0、E2</text><rect x="30" y="190" width="130" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="95" y="206" text-anchor="middle" font-size="12" fill="currentColor">t5：E1、E2</text><rect x="300" y="40" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="345" y="54" text-anchor="middle" font-size="12" fill="currentColor">t0</text><rect x="300" y="63" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="345" y="77" text-anchor="middle" font-size="12" fill="currentColor">t1</text><rect x="300" y="86" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="345" y="100" text-anchor="middle" font-size="12" fill="currentColor">t2</text><rect x="300" y="109" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="345" y="123" text-anchor="middle" font-size="12" fill="currentColor">t3</text><rect x="300" y="132" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--accent)" stroke-width="1.6"/><text x="345" y="146" text-anchor="middle" font-size="12" fill="currentColor">t4</text><rect x="300" y="155" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="345" y="169" text-anchor="middle" font-size="12" fill="currentColor">t0</text><rect x="300" y="178" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="345" y="192" text-anchor="middle" font-size="12" fill="currentColor">t2</text><rect x="300" y="201" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="345" y="215" text-anchor="middle" font-size="12" fill="currentColor">t3</text><rect x="300" y="224" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--hl)" stroke-width="1.6"/><text x="345" y="238" text-anchor="middle" font-size="12" fill="currentColor">t5</text><rect x="300" y="247" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--good)" stroke-width="1.6"/><text x="345" y="261" text-anchor="middle" font-size="12" fill="currentColor">t1</text><rect x="300" y="270" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--good)" stroke-width="1.6"/><text x="345" y="284" text-anchor="middle" font-size="12" fill="currentColor">t4</text><rect x="300" y="293" width="90" height="20" rx="3" style="fill:var(--head);stroke:var(--good)" stroke-width="1.6"/><text x="345" y="307" text-anchor="middle" font-size="12" fill="currentColor">t5</text><path d="M398 40 L404 40 L404 152 L398 152" fill="none" stroke-width="1.8" style="stroke:var(--accent)"/><text x="412" y="100" font-size="12" style="fill:var(--accent)">expert 0：5 行，乘 W0</text><path d="M398 155 L404 155 L404 244 L398 244" fill="none" stroke-width="1.8" style="stroke:var(--hl)"/><text x="412" y="203.5" font-size="12" style="fill:var(--hl)">expert 1：4 行，乘 W1</text><path d="M398 247 L404 247 L404 313 L398 313" fill="none" stroke-width="1.8" style="stroke:var(--good)"/><text x="412" y="284" font-size="12" style="fill:var(--good)">expert 2：3 行，乘 W2</text><rect x="700" y="40" width="120" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="760" y="56" text-anchor="middle" font-size="12" fill="currentColor">t0 的输出</text><rect x="700" y="70" width="120" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="760" y="86" text-anchor="middle" font-size="12" fill="currentColor">t1 的输出</text><rect x="700" y="100" width="120" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="760" y="116" text-anchor="middle" font-size="12" fill="currentColor">t2 的输出</text><rect x="700" y="130" width="120" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="760" y="146" text-anchor="middle" font-size="12" fill="currentColor">t3 的输出</text><rect x="700" y="160" width="120" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="760" y="176" text-anchor="middle" font-size="12" fill="currentColor">t4 的输出</text><rect x="700" y="190" width="120" height="24" rx="4" style="fill:var(--head)" stroke="currentColor" stroke-opacity="0.45"/><text x="760" y="206" text-anchor="middle" font-size="12" fill="currentColor">t5 的输出</text><path d="M166 112 L292 112" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#mq1c)"/><text x="229" y="104" text-anchor="middle" font-size="12" fill="currentColor">① 排序</text><text x="229" y="130" text-anchor="middle" font-size="12" fill="currentColor">index_select</text><text x="412" y="322" font-size="12" fill="currentColor">② 一次 grouped GEMM，分段表是 [5, 4, 3]</text><path d="M585 112 L692 112" fill="none" stroke="currentColor" stroke-width="1.4" marker-end="url(#mq1c)"/><text x="638" y="104" text-anchor="middle" font-size="12" fill="currentColor">③ 还原</text><text x="638" y="130" text-anchor="middle" font-size="12" fill="currentColor">scatter_add</text></svg><figcaption style="color:var(--muted);font-size:13px;margin-top:6px">图 1：三个 expert 分别拿到 5、4、3 行。中间那一列是一个连续的张量，三段长短不一，没有补成一样长。t0 选了 E0 和 E1，所以在中间出现两次，最后两个结果加回同一个位置。</figcaption></figure>

**四步，以及对应的代码**（`megatron/core/transformer/moe/` 下）

1. **路由表和计数表。** router 给出一个 `[token 数 × expert 数]` 的 0/1 矩阵 `routing_map`，1 表示这个 token 选了这个 expert。每一列求和就是计数表：`tokens_per_expert = routing_map.sum(dim=0)`，图里是 `[5, 4, 3]`。
2. **排序**（`moe_utils.py` 的 `permute`）。把路由表转置成 `[expert × token]`，按行展开，取出所有为 1 的位置，得到一串 token 下标 `sorted_indices`：先是 expert 0 的全部 token，再是 expert 1 的，以此类推。然后一行代码取出数据：`permuted_input = tokens.index_select(0, sorted_indices)`。一个 token 选了几个 expert，就在这个大张量里出现几次。
3. **expert 计算**（`experts.py` 的 `TEGroupedMLP`）。把大张量和计数表一起交给 Transformer Engine 的 `GroupedLinear`。它按计数表把输入切成几段，每段乘各自 expert 的权重，一次调用全部算完。这就是 grouped GEMM，每段可以长短不一。
4. **还原**（`moe_utils.py` 的 `unpermute`）。每一行先乘上路由概率，再按 `sorted_indices` 加回一个全零的 `[token 数 × hidden]` 张量，用的是 `scatter_add_`。同一个 token 的几个 expert 输出，就是在这一步加到一起的。

**最朴素的写法**是 `experts.py` 里的 `SequentialMLP`：`torch.split(permuted_input, tokens_per_expert)` 把大张量切成几段，再用 Python 循环逐个 expert 算，最后 `torch.cat` 拼回去。结果一样，只是 expert 多的时候慢。

**什么时候会补零**

- **对齐。** 量化格式（FP8 等）和能被 CUDA graph 捕获的那条路径，要求每一段的行数是 16 或 32 的倍数。这时每段末尾补几行，计数表里记的是补齐后的行数。浪费很小。
- **固定预算。** 设了接收预算时，大张量的总行数是固定的，尾部空着。空的是整个张量的尾部，不是每个 expert 各补一截。
- **每个 expert 固定容量的模式**（`drop_and_pad`，我们没有用）。每个 expert 的容量相同，多出来的 token 丢掉，不够的补齐。只有这种模式才是"全部补成一样长"。

**反向。** `index_select` 的反向就是一次 scatter-add，由 autograd 自动完成。grouped GEMM 的反向里，每个 expert 的权重梯度是 `dW = dyᵀ · x`，其中 x 的行数就是这个 expert 这一步拿到的 token 数。cuBLAS 那个 bug 里说的"行数"，指的就是这个数。

**和 EP 的关系。** 上面四步在单个 GPU 上就成立，和 EP 无关。开了 EP 之后，只是在排序和 expert 计算之间多了"把行送到 expert 所在的 GPU"，在 expert 计算和还原之间多了"送回来"。HybridEP 把排序和发送融合成了一个 kernel。

**461B 用的是哪条路径。** `--moe-grouped-gemm --moe-use-grouped-tensor --moe-permute-fusion`：排序融合在 HybridEP 的 dispatch 里；expert 计算走 Transformer Engine 的 GroupedTensor 路径，每段补齐到对齐的倍数，计数表放在 GPU 上，这样整个流程可以被 CUDA graph 捕获。

<!-- tab: CP 问答 -->

## 问题 1：CP 是按 token 切，还是按 head 切

<span class="hl">整体上按 token 切。只有在注意力这一步里面，a2a 这种通信方式会临时换成按 head 切。</span>

<figure style="margin:18px 0"><svg viewBox="0 0 850 315" role="img" aria-label="注意力之外每个 rank 拿一段 token 的全部 head，注意力里面每个 rank 拿全部 token 的一部分 head，两者之间靠 all-to-all 互换" style="max-width:100%;height:auto"><defs><marker id="cp1c" markerWidth="9" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" fill="currentColor"/></marker></defs><text x="210" y="24" text-anchor="middle" font-size="13" fill="currentColor">注意力之外：按 token 切</text><text x="640" y="24" text-anchor="middle" font-size="13" fill="currentColor">注意力里面：按 head 切</text><text x="210" y="44" text-anchor="middle" font-size="12" fill="currentColor">每个 rank：8,192 个 token × 64 个 head</text><text x="640" y="44" text-anchor="middle" font-size="12" fill="currentColor">每个 rank：32,768 个 token × 16 个 head</text><rect x="90" y="70" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="150" y="70" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="210" y="70" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="270" y="70" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="90" y="108" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="150" y="108" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="210" y="108" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="270" y="108" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="90" y="146" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="150" y="146" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="210" y="146" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="270" y="146" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="90" y="184" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="150" y="184" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="210" y="184" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="270" y="184" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="520" y="70" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="580" y="70" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="640" y="70" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="700" y="70" width="60" height="38" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="520" y="108" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="580" y="108" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="640" y="108" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="700" y="108" width="60" height="38" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="520" y="146" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="580" y="146" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="640" y="146" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="700" y="146" width="60" height="38" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="520" y="184" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="580" y="184" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="640" y="184" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><rect x="700" y="184" width="60" height="38" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><text x="210" y="240" text-anchor="middle" font-size="12" fill="currentColor">token：4 段，每段 8,192 个</text><text x="76" y="146" text-anchor="middle" font-size="12" fill="currentColor" transform="rotate(-90 76 146)">head：4 组，每组 16 个</text><text x="640" y="240" text-anchor="middle" font-size="12" fill="currentColor">token：4 段，每段 8,192 个</text><text x="506" y="146" text-anchor="middle" font-size="12" fill="currentColor" transform="rotate(-90 506 146)">head：4 组，每组 16 个</text><path d="M345 120 L505 120" fill="none" stroke="currentColor" stroke-width="1.5" marker-end="url(#cp1c)"/><text x="425" y="112" text-anchor="middle" font-size="12" fill="currentColor">进注意力：all-to-all</text><path d="M505 176 L345 176" fill="none" stroke="currentColor" stroke-width="1.5" marker-end="url(#cp1c)"/><text x="425" y="196" text-anchor="middle" font-size="12" fill="currentColor">出注意力：all-to-all</text><rect x="255" y="278" width="16" height="16" style="fill:var(--accent)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><text x="277" y="291" font-size="12" fill="currentColor">rank 0</text><rect x="345" y="278" width="16" height="16" style="fill:var(--hl)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><text x="367" y="291" font-size="12" fill="currentColor">rank 1</text><rect x="435" y="278" width="16" height="16" style="fill:var(--good)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><text x="457" y="291" font-size="12" fill="currentColor">rank 2</text><rect x="525" y="278" width="16" height="16" style="fill:var(--bad)" fill-opacity="0.5" stroke="currentColor" stroke-opacity="0.5"/><text x="547" y="291" font-size="12" fill="currentColor">rank 3</text></svg><figcaption style="color:var(--muted);font-size:13px;margin-top:6px">图 1：461B 的一条序列（32,768 个 token，64 个 head，CP 4）。同一块数据，两种切法。一种颜色是一个 rank 手里的部分：左边是一竖条，右边是一横条。</figcaption></figure>

| 位置                              | 每个 CP rank 拿到的               | 切的是哪一维   |
|-----------------------------------|-----------------------------------|----------------|
| 注意力之外（QKV 投影、MLP、norm） | 8,192 个 token × 全部 64 个 head  | token          |
| 注意力里面                        | 全部 32,768 个 token × 16 个 head | head           |

- **为什么注意力里要换切法。** 注意力是唯一需要"每个 token 看到整条序列"的操作。按 token 切时，一个 rank 上没有别的段的 K 和 V，必须想办法拿到。
- **a2a 的办法。** 进注意力时做一次 all-to-all，把数据换成按 head 切：每个 rank 拿到整条序列，但只有一部分 head。各个 head 之间互不相干，所以每个 rank 可以独立算自己那几个 head。出注意力时再做一次 all-to-all 换回去。
- **CP 切的是数据，不是权重。** 每个 CP rank 都有完整的权重。

## 问题 2：为什么 K/V 的组数要能被 CP 整除，"重复 K/V 的 head"是什么

- 按 head 切时，Q、K、V 三个张量都要按 head 平均分给各个 rank。
- 我们的模型用 grouped-query attention：query 有很多个 head，K 和 V 只有 4 组，每一组由多个 query head 共用。4 组最多平均分给 4 个 rank，所以 CP 最多到 4。
- 461B 是 CP 4：每个 rank 16 个 query head、1 组 K/V，刚好。
- 59B 的长上下文脚本要 CP 16。它用 `--attention-kv-head-repeat 4`：QKV 投影照常算出 4 组 K 和 V，进注意力之前把这 4 组**激活**每组复制 4 份，变成 16 组，每个 rank 1 组。
- 复制的是算出来的激活，不是权重。每个 query head 看到的还是它原来那一组 K/V 的值，所以结果不变，权重和 checkpoint 也不变。

## 问题 3：这样每个 rank 是不是都要算完整的注意力

是，每个 rank 在整条序列上算自己那几个 head。但总量没有变多。

- **计算量只是换了分法。** 注意力的计算量是 head 数 × 序列长度的平方。按 token 切时，每个 rank 算"自己的一段"对"整条序列"、全部 head；按 head 切时，每个 rank 算"整条序列"对"整条序列"、四分之一的 head。两种都是总量的四分之一。
- **完整的注意力矩阵不会被存下来。** 融合的注意力实现是分块算的，不把"序列 × 序列"的矩阵放进显存。每个 rank 上占显存的是它那几个 head 的 Q、K、V，大小和按 token 切时一样。
- **实际的计算量还要小得多。** 一个样本里打包的几十篇文档互不可见，计算量是各篇文档长度的平方之和；而且 94 层里只有 16 层是全注意力，其余层每个 token 只看 512 个 token。
- **真正的代价是通信**：每个注意力层两次 all-to-all。

## 问题 4：a2a 是不是只在注意力里用

是。`--cp-comm-type a2a` 只传给每一层的注意力，94 层都用它。QKV 投影、MLP、norm 是逐 token 算的，不需要 CP rank 之间通信。

CP rank 之间还有别的通信，但不归这个参数管：

- 梯度汇总：在 DP × CP 的整个组上做 all-reduce。
- 每步的 loss 和 token 数的汇总。
- MoE 的 token 分发：EP 组的 16 个 rank 是从 DP × CP 的 rank 里划出来的。
- QBK3 每步结束时汇总各个 rank 的路由统计。

一条序列怎么切成 4 段，是取数据时就定好的（按文档切），不涉及通信。

## 问题 5：除了 a2a 还有哪些方式

| 方式      | 注意力里面数据怎么放   | 怎么凑齐整条序列                                   |
|-----------|------------------------|----------------------------------------------------|
| p2p       | 仍然按 token 切        | 各个 rank 之间一轮一轮传 K、V 的分段，每轮算一部分 |
| allgather | 仍然按 token 切        | 每个 rank 把整条序列的 K、V 都收过来               |
| a2a       | 换成按 head 切         | 一次 all-to-all 换过去，算完再换回来               |
| a2a+p2p   | 两者混合               | —                                                  |

只有 a2a 有"head 数要被 CP 整除"的限制。我们的脚本都用 a2a。

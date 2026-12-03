# Cosmos3.5 T2I Leaderboard 冲刺进展

更新于 2026-12-01

## 整体 Action 计划

### Evaluation

- [Done] 接入 Qwen-Image-Bench（EMNLP 2026, arXiv 2605.28091）作为额外 benchmark。
  - 5 个维度：visual quality、aesthetics、prompt alignment、real-world fidelity、creative generation
- [Done] 准备适合 Cosmos 需求的 baseline prompts。
- [Done] 重新计算 baseline scores。
  - 报告：[Design Doc: QImageBench](https://docs.google.com/document/d/14rYXYUI6Jpq4WHGXrDpOEZWXdPR8-oGPVnucS2ntxTw/edit?tab=t.0)
- [In Progress] 辅助跟踪 midtrain 图片分数。
- [Untracked] 登陆团队 official benchmark system。

### Data

- [In Progress] 追踪并整理现有 Cosmos 图像数据。凡是数据相关的都算 UQ 数据候选，按子项目分别跟踪。
  - [Done] 针对所有 Image 数据的追踪统计
    - 报告：[Report: Cosmos3.5 Image Training Data Stats](https://docs.google.com/document/d/1o1P3OlvYmV4ibPRFlXARaENRbbL8FXD63oU2geswZEc/edit?tab=t.0#heading=h.e3rm0z80wmcg)
  - [Done] Super resolution 数据研究
  - [In Progress] Editing 数据研究
  - [In Progress] Multi-reference 数据研究
- [In Progress] 追踪 Getty / SSTK 新数据获取并做测试。
  - 涉及外部协议，可能赶不上计划时间线。
  - [Done] Getty 数据研究
    - 报告：[Report: Cosmos3.5 Getty Image Data Investigation](https://docs.google.com/document/d/1gldvwfqfYIIwVo6WBIVLYtHtQH-_smwxkVZjx3iD2nk/edit?tab=t.0#heading=h.e3rm0z80wmcg)
  - [Done] SSTK 数据研究
    - 报告：[Report: Cosmos3.5 SSTK Image Data Investigation](https://docs.google.com/document/d/1bSdqa7wkP0YUAS-MVuo8C17zcUTHJQMPQ2q-SoRPokM/edit?tab=t.0)
  - [In Progress] 正式数据获取
- [In Progress] OCR：持续生成新的 poster / UI / chart 数据。
  - [In Progress] 高质量图片数据生成
  - [In Progress] 高清分辨率图片生成，作为 SR 数据
  - [In Progress] 高质量 Caption 生成
  - [Done] OCR poster 数据 SFT 初步验证：poster 占 text share 的 20%，iter8k 时 QIB 54.25，对基线 52.31，+1.94
- [Done] 设计新的 filter，可以将 40M 数据筛选到 1M 大小。
  - [Done] SILA 基础设施建设
  - [Done] 对全部 midtrain 数据做 filter，筛出约 1M 高质量图片
- [In Progress] SDG 数据研究
  - [In Progress] 收集整理我们已有的 GPT / Gemini 数据（最好的蒸馏数据），尝试探索模型上限
  - [Not Start] 根据已有的 Super Resolution 模型，把图片放大再缩小，看数据质量是否有提升。

### Modeling & Training

- [Done] 对 midtrain 数据 recipe 的研究，以及数据使用报告的最终指引。
  - 报告：[Report: Cosmos3.5 Mid-train Image Recipe](https://docs.google.com/document/d/1cC03VVSlRiEv8Z_S8ULZAGeH-wSr0lNUXLZ6hjwyy2M/edit?tab=t.0)
- [Done] 对 SDG 数据混合比例做 ablation 研究。
  - [Done] SDG 与真实数据的初步对比：用 QImageBench 打分器没有发现 SDG 数据有显著问题，基于 Cosmos 的 SDG 数据可以安全用于训练。
  - [Done] Super7M 数据消融（只换 SDG 来源，其他相同）：Ultra 训练到 20K 步时 53.90 对旧 SDG 52.75，Super 训练到 30K 步时 52.15 对 51.27。recipe v2 据此采用 Super7M 14.06%、旧 SDG 0.94%。
- [Done] Image midtrain recipe v2（MR 16686）：加入 Super7M SDG（占 14.06%），常规 HQ 从 real 的 30% 降到 15%。
- [Done] 排查 midtrain reasoner 切换导致的 QIB 掉分（1029 比原版低约 1 分）。
  - [Done] 两个 reasoner 的权重对比
  - [Done] 两个 reasoner 交换后，结果的对比
  - [Done] 部分找到原因：MidTrain-1029 的 value 范数小约 10%，text gain 1.106 可补回；怀疑改变了 flow matching 的 velocity scale
    - 报告：[Report: Cosmos 3.5 Reasoner Swap](https://docs.google.com/document/d/1H2921zNB0TMpAUDdel--LlTDWxWVhdnqxNmwypwHLMI/edit?tab=t.0)
- [In Progress] 针对 real 数据 filter 等的 ablation 研究。
  - UHQ40 对照比 T20 只高约 0.2，效果不明显
- [In Progress] 对 LoRA 设置做 ablation，找到更适合 text-to-image 的配置。
  - Yogesh 报告：[Report: Cosmos 3.5 Generator LoRA](https://docs.google.com/document/d/1aKw0IY29L6uVjgk9mqysVNg2KoY8jArdIwiIhzjWFh4/edit?tab=t.0)
  - Yogesh 推荐配置：rank 16 / alpha 32，只加在生成塔 attention 上；lr 5e-4；保持 router 均衡 bias 更新（冻结会让负载均衡明显变差）
  - Wave2 LoRA 已能达到 full FT 的效果（QIB 55.77，同数据 full FT 55.72）
- [In Progress] LR 调试等一系列超参数调试，包括 router 相关的。
- [In Progress] 生成模型 router health 研究。
  - 报告：[Report: Cosmos4 Generator Tower Inference Time Router Health Inspection on T2I](https://docs.google.com/document/d/1QngoZxRir4qQtuLAqw-jt-oSSBPb0hTtg6MElHyvt1Q/edit?tab=t.0)
  - 负载不均衡严重；很多 bias 卡在 −0.05 下限
- [Not Start] 2K SFT。
- [In Progress] 针对模型进行 RL 的研究（可作为最后的提升手段）。
  - [In Progress] Yuxuan 的 SFT-as-RL（SD-RL）在 image 侧的跟进
  - [Not Start] RL with mixture of judges
- [Done] 探索 super resolution 作为后处理，QIB 提升 +1.5。
  - 报告：[Effect of super-resolution on image/video benchmarks](https://docs.google.com/document/d/1APJd_4jEX4upPqmFj4SiVpJb8B0OY6f92mD6gbF9abs/edit?tab=t.0)

### Prompt Upsampling

- [In Progress] 找到最佳 upsampler 方法。
  - 报告：[Design Doc: Cosmos 3.5 Image Prompt Upsampler Capability](https://docs.google.com/document/d/1WL13lMwbGdVlZRwTgH6oxGwqcqqoNUIHNCTrS4mZHmg/edit?tab=t.nt1wa0vr8cte)
  - [Done] K19 Schema 最优：长而密集的 prompt，加轻量的结构排序。
  - [Done] 采用新的 QImageBench，看 K19 是否依旧有效。
  - [Done] 进一步研究更前沿的 Prompt Upsampling Schema：Qwen-K19 混合版（Qwen 2.1 PE 的场景细节，加上 K19 保留用户要求的规则，并限制额外编造的文字）成为新的最优 system prompt。
    - QIB：Qwen-K19 混合版 53.63，原版 Qwen 53.68，原版 K19 52.96；Arena OCR 分别是 59.45、57.92、57.95。
    - 报告：[QIB prompt-upsampling study report](https://docs.google.com/document/d/1MbiLf5GoVTstXn8-nW73KrBooJdyiJNKy5N9a6-yNSk/edit)
  - [In Progress] Finetune Reasoner 作为前沿的 Image Prompt Upsampler，研究提升效果是否能追赶 KIMI / Astra 等前沿模型。
    - open loop 57.32 已经追平 Kimi K3（57.47）；closed loop 55.95，需要扩大数据
- [In Progress] Agentic 图像生成：用 agentic harness 和 tool calling 修复 OCR / poster。
  - 设计文档：[Design Doc: Cosmos 4 Agentic Image Generation Taskflow](https://docs.google.com/document/d/1bXn1t-ASF-OYrnxF6I2sFT4p9bzxbM6vxn8VOfWueHE/edit?tab=t.nt1wa0vr8cte)
  - [Done] Kimi-K3.1 加 toolbox 初步验证：QIB SYSTEM 54.34
  - [Done] 探索更多 tools：matplotlib / HTML 渲染文字和图形，image editing 改善人体结构
    - 加更多 tool calls 后，QIB 在 Kimi-K3.1 + toolbox（54.34）基础上再涨 1.0 以上
    - 带 bbox 的 inpainting：文字修复约 +0.3，瑕疵修复约 +0.2
    - 可视化：[Akash tool-use artifact](https://claude.ai/artifact/1EgRsDfoT8Kf9jQNBbHmwV?sk=8nmZem_1Qg4cNU34j5n15A)
  - [Done] 失败案例分析
    - 超分对无文字图默认开启；inpainting 文字修复约 +0.3、瑕疵修复约 +0.2；网页搜索 / 参考图无收益，建议移除
  - [In Progress] 无限次工具调用的 agentic 流程，并且 best of 5 选择，QIB 可以高达 59.5，待验证

### Leaderboard Tracking

- [Not Start] 搭建 Arena serving 的 endpoint。
- [Not Start] 早期版本 leaderboard 提交，再根据实际测试覆盖的内容调优模型。

### Other Research

- [Deprioritized] 尝试 hot-swap VAE，看能否提升 Cosmos3.5 图像质量，尤其是小字。
- [Not Start] 按需 ablate 其他模型参数。

## 周汇报流水

周汇报文档：[Design Doc: Cosmos3.5 Text2Image Lora UQ-Midtrain SoTA Plan](https://docs.google.com/document/d/1L6LFDJkRzTjT2koI2FjSvaqi8by18Fb-7uSGFiWAONI/edit?tab=t.0#heading=h.e3rm0z80wmcg)

### 2026-12-01

#### 本周结果

1. @Jiaojiao 不用无限工具时，最好的生成器配各 reasoner 的 QIB。
   - Opus 5.5：closed loop 58.72，open loop 57.97；Kimi K3：closed loop 57.92，open loop 57.47。
   - 我们自己的 Ultra reasoner（100% IPU 数据，iter4445）：open loop 57.32，已经追平了 Kimi K3（57.47）；closed loop 55.95，还差一截，需要扩大数据。
   - generic v1 负向 prompt 在每一组上带来 +0.5 到 +1.0。
2. **关键结论：**@Ruofan 部分找到了 reasoner 切换后掉分的原因。
   - 报告：[Report: Cosmos 3.5 Reasoner Swap](https://docs.google.com/document/d/1H2921zNB0TMpAUDdel--LlTDWxWVhdnqxNmwypwHLMI/edit?tab=t.0)
   - MidTrain-1029 reasoner 的 value 范数比 Ultra 小约 10%，生成器读到的文本信号变弱；text gain 1.106 就能补回差距（+1.3），1.2 能再提 +2.55，但图上会出现 artifact（纯色块上有明显 noise）。
   - 怀疑改变了 flow matching 的 velocity scale：图上多一点细小 noise，看着更像胶片，VLM judger 偏好这种风格，所以分数高。
   - midtrain reasoner + poster SFT checkpoint + text gain，QIB 56.96。
3. @Xingqian @Ruofan 有了 UHQ 相关的结果，但效果不明显。
   - UHQ40 对照：同一起点，把 T20 的 real 数据换成 40% UHQ，其他不变。QIB：UHQ40 10K 55.75，T20 10K 55.51，T20 20K 55.56，只高约 0.2。
   - UHQ75（在 poster SFT checkpoint 上续训）同 seed 出图和之前几乎看不出区别。
4. @Xingqian 对生成模型 router health 进行了研究。
   - 报告：[Report: Cosmos4 Generator Tower Inference Time Router Health Inspection on T2I](https://docs.google.com/document/d/1QngoZxRir4qQtuLAqw-jt-oSSBPb0hTtg6MElHyvt1Q/edit?tab=t.0)
   - 负载不均衡严重：midtrain 平均 MaxVio 2.56，T2I SFT 20K 步后降到 1.89（−26%），仍然偏高。
   - 很多 expert 的 bias 卡在下限 −0.05（midtrain 148 个，SFT 后 286 个，主要在深层），bias 已经帮不上忙，SFT 也救不回来。
5. @Jiaojiao 汇总了 agentic 各个工具的失败分析。
   - 超分：建议对不含文字的图默认开启，含文字的跳过。
   - 带 bbox 的 inpainting（@Akash）：文字修复约 +0.3，瑕疵修复约 +0.2。
   - 网页搜索和参考图生成：没有看到收益，建议移除。
6. @Akash 用无限次工具调用的 agentic 流程，并且 best of 5 选择，QIB 可以高达 59.5。
   - 详情：[Akash QIB agentic report](https://claude.ai/artifact/Y6yRNwq8rTMHZKtfWqVKVK?sk=9HtEnSjM8LUW6tJrpN4ptg)
   - 生成器：poster20 iter20K（T20 +20K）、旧 Ultra reasoner、不加 text gain；正在换新 reasoner 加 text gain 重跑。
   - 成本：平均每条 prompt 约 25 次 Kimi 调用、约 6 张生成图（含局部重绘）。
   - 有待进一步验证。
7. @Yogesh 发布了 image 侧 LoRA 研究报告和 MR 17319。
   - 报告：[Report: Cosmos 3.5 Generator LoRA](https://docs.google.com/document/d/1aKw0IY29L6uVjgk9mqysVNg2KoY8jArdIwiIhzjWFh4/edit?tab=t.0)
   - 推荐配置：rank 16 / alpha 32，只加在生成塔 attention 上；AdamW，lr 5e-4；训练时保持 router 均衡 bias 更新（update_speed 0.0002）；16 节点、CP 8。
   - router 健康：如果冻结均衡 bias，LoRA 的 loss 和 full FT 接近，但负载均衡明显变差（平均 LIF 2.21 对 1.41）；打开 bias 更新后恢复到 full FT 水平。
8. @Ruofan 的第二轮 LoRA（Wave2）已经能达到 full FT 的效果。
   - 设置：从 T20 20K 出发，用 UHQ75 数据续训；LoRA 用 16 节点，full FT 用 32 节点。
   - QIB Overall：Wave2 r64（扩展模块）lr 5e-5 是 55.77，r16（只加 attention）lr 5e-5 是 55.73；同数据的 full FT +5K 是 55.72，+10K 是 55.79。
   - 第一轮 LoRA（Wave1，lr 5e-4）只有 55.15（5K）/ 55.25（10K），学习率过大导致 rank 塌缩；降到 5e-5 后追平 full FT。
9. @Xingqian 交付了 40K 张更高分辨率的 poster 数据，给 @Yogesh 和 @Lanxiang 做 SR 研究。

#### 近期计划

1. 查清 UHQ 没有提升的原因，看 UHQ40 20K 和 UHQ75 的结果。 @Ruofan @Xingqian
2. 做完 training 和 architecture 的 derisk，来测试数据上限。 @Ruofan
3. 多做一轮 LR 调试，并开启 router 监控，正在训练，等结果。 @Xingqian
4. 2K SFT，还没开始，要等 1K SFT 的结果。 @Lanxiang @Xingqian
5. 把工具（以及 @Akash 用到的可能改进）整合进新版 reasoning trace。 @Jiaojiao
6. 继续生成 poster 数据，因为已经被证明有效。 @Xingqian
7. 追踪收集对 SSTK Data Vendor 的要求。 @Xingqian

### 2026-11-24

#### 本周结果

1. 混合 poster 数据，基础模型上效果提升比较明显。
   - poster20 iter8k 的 QIB 是 54.25，同条件的 v1p7 348k 基线（MidTrain-1029 reasoner）是 52.31，提升 1.94。
   - 视觉上，文字效果有主要的提升。
2. **关键结论：**Prompt upsampler 针对 QIB 重新优化，@Jiaojiao @Akash @Ruofan 发布了研究报告。
   - 报告：[QIB prompt-upsampling study report](https://docs.google.com/document/d/1MbiLf5GoVTstXn8-nW73KrBooJdyiJNKy5N9a6-yNSk/edit)
   - 最好的 taskflow：Qwen 2.1 PE 的场景细节，加上 K19 保留用户要求的规则。
   - teacher 排序：Opus 5.5 > Kimi-K3 > Kimi-K3.1 > Qwen3.8-27B。
   - 固定负向 prompt generic_v1 约 +0.6；@Ruofan 在最新 midtrain 检查点上测到 53.02 → 53.65。
   - 新版 reasoning trace（约 40 万条，统一 taskflow，加负向 prompt，输入分布更贴近 QIB）正在生成。
3. @Xingqian 做了两个独立验证，确认 Qwen-Image PE 的 system prompt 比我们自己设计的 K19 更好，约高 1 分。
   - 设置：两组图都由 Ultra midtrain v1p7 iter360064 生成，只有 prompt upsampling 不同（Qwen PE 对 K19）；用同一批 1011 条 prompt（QIB 的 non-agentic 子集）。
   - 验证一：三个 judge 复评。按 QIB 打分规则，Q-Judger、GPT-6、Opus 5.5 分别打分，按图配对后 Qwen PE 版分别高 +0.73 ± 0.30、+0.77 ± 0.24、+1.01 ± 0.26（均值 ± 标准误），三个 judge 方向一致，且都明显大于噪声；1011 张全部出分，0 失败。
   - 验证二：更严格的盲测。judge 不再遵循 Q-Judge 的打分准则，独立打分（满分 100），Qwen PE 版仍高约 1 分。
4. 目前最好的系统 QIB 分数。 @Jiaojiao
   - 设置：@Ruofan 的 T20 recipe（iter20000）、旧 reasoner、generic_v1 负向 prompt；upsampler 用 Qwen PE 加 closed loop。
   - Opus 5.5 做 upsampler：closed loop 57.47，open loop 56.45，介于 Cosmos3-Super-T2I（55.1）和 Fibo 2.0 dev（57.6）之间。
   - 用我们自己的 reasoner 做 upsampler：closed loop 55.96，open loop 55.84；它还是用旧 taskflow 训练的。
5. @Xingqian 离 MiniMax-H3 还有多远。
   - QIB：Nano Banana 2.1 61.0，MiniMax-H3 60.5，Qwen-Image 2.1 59.3，Cosmos3-Super 55.1，Cosmos4-Ultra 最好的原始分 54.3。
   - 原始分没有用 agentic、负向 prompt 和 SR。
   - 路线：先超过 Cosmos3，再到 Qwen 2.1 水平，然后追 MiniMax 和 Nano Banana，最后是 GPT-Image。
6. @Xingqian 完成了 midtrain 数据 filter。
   - 筛出约 1M 高质量图片，已交给 @Ruofan。
   - 研究用数据：`gs://nv-00-10206-vfm/lancedb/image/regular/midtrain_filtered_20261123.lance`
7. @Ruofan 梳理文字和 poster 数据的 midtrain recipe。
   - 现在的 midtrain config 还没有 poster 数据，Cosmos3 时期的 poster 和 PowerPoint 文字数据质量较差。
   - 建议 Screen & UI 数据（350K）大幅降权。
   - 计划加入 @Xingqian 的 poster 数据。
8. @Yogesh 发布了 super resolution 对图像和视频 benchmark 影响的报告。
   - 报告：[Effect of super-resolution on image/video benchmarks](https://docs.google.com/document/d/1APJd_4jEX4upPqmFj4SiVpJb8B0OY6f92mD6gbF9abs/edit?tab=t.0)
   - QIB：加 SR 后从 52.58 到 54.08，每张图平均 +1.42（95% CI +1.06 到 +1.79）；把 SR 的 shift 调到 3 时最高 54.52。
   - 视频上提升较小：AA I2V 的 Overall quality +0.05，DynamicsBench +0.04 在 seed 噪声范围内。
   - QIB 的提升主要来自更细的细节和材质纹理。
9. Mid-training 进展。
   - 时间线：11-23 开始 v1p8；11-25 开始 v1p9（image 占比提议从 4.4% 提到 7%）；11-30 换更高质量数据；12-7 mid-training 冻结并换新 reasoner；12-11 做 LoRA；12-16 最终 EA 冻结。
   - reasoner 切换：Ruofan 发现用新旧 reasoner 训练结果差不多，但用新 reasoner 训出的生成器拿旧 reasoner 测反而更好；初步看切换本身可能没问题。

#### 近期计划

1. Ruofan 用 filter 后的 1M 数据训练并验证效果。 @Ruofan @Xingqian
2. 把 poster 数据加入 midtrain recipe。 @Ruofan
3. 用新 taskflow 生成约 40 万条 reasoning trace 并训练 reasoner。 @Jiaojiao @Akash
4. 跟踪 Getty、SSTK 等下一批高质量数据；调研并统计 Image Editing / Multi-ref 数据，看能否增加训练数据。 @Xingqian
5. 进行 image 侧 LoRA 参数的研究。 @Ruofan

### 2026-11-18

#### 本周结果

1. Jiaojiao 和 Ruofan 提出并实验了用 agentic harness 加 tool calling 来修复 Cosmos3.5 在 OCR 和 poster 上效果不好的问题，初步验证有效。
   - Jiaojiao 的 Kimi-K3.1 加 toolbox（zoom、OCR、chart 渲染、合成等工具）在 QImageBench 上得到 SYSTEM 54.34。
   - 提升主要来自平面图形和文字，但研究表明，对手、人体结构、物理帮助有限。
   - Jiaojiao 还试了更多 tool call，QIB 可以再涨 1.0 以上，正在做失败案例分析。
   - 只调 prompt upsampler 没有抬高 Cosmos 作为纯 T2I 模型的上限，最好约 53.25。
2. Xingqian 把最新的 OCR poster 数据和 caption 交给 Ruofan，Ruofan SFT 了一个版本的 checkpoint。
   - 实验设定：poster 占 text share 的 20%，5K 步。
   - QIB overall 是 53.57，对 production 348032 基线的 52.76，提升 0.81，说明数据初步有效。
   - Arena w/ OCR 350 子集是 58.14 对 57.47，Cosmos 500 是 51.18 对 50.26。
   - 对照：基线检查点之间的差异基本是噪声（v1p6 343k 53.90、v1p7 348k 53.53、352k 53.88）。
   - 但从视觉效果看，用 agentic harness 修复 OCR 的效果更好。
3. Yogesh 初步验证了 super resolution 能够修复小字。 @Yogesh
   - 部分图片上效果明显。
4. Ruofan 的 image midtrain recipe v2（MR 16686）。
   - 加入 Super7M SDG（占 14.06%），常规 HQ 从 real 的 30% 降到 15%。
   - 数据消融（只换 SDG 来源，其他设置相同）：
     - Ultra 训练到 20K 步时，QIB 上 Super7M 是 53.90，旧 SDG 是 52.75。
     - Super 训练到 30K 步时，是 52.15 对 51.27。
5. Ruofan 发现 midtrain reasoner 切换会让 QIB 掉约 1 分。
   - 用 Cosmos3.5-Ultra-Reasoner-MidTrain-1029 比原版 reasoner 低：348K 检查点上是 52.7 对 53.8，352000 上仍然存在。
   - 切换是在 v1p3 引入的；AA I2V 不受影响。
   - Xingqian 对比了两个 reasoner 的权重：每层都变了约 12% 到 15%，attn k/v_proj 约 20%，lm_head 约 20%，vision encoder 约 1%。不算是轻量 finetune。
6. Xingqian 正在 filter 所有 midtrain 数据，筛选最高质量的图片，为 LoRA 模型提供支持。
   - 已完成相关的 SILA infrastructure。
   - 目前已完成约 50%。

#### 近期计划

1. Xingqian 为 Ruofan 的 OCR SFT checkpoint（如有 10K 步版本）和 agentic 方法生成的 1500 张图打 QIB 分。@Xingqian
2. 为 Yuxuan 的 SFT-as-RL（SD-RL）在 image 侧的研究找人认领（Jiaojiao 或 Ruofan）。
3. Jiaojiao 继续探索更多 tools：用 matplotlib 和 HTML 渲染处理文字和图形，用 image editing 改善人体结构，并做失败案例分析。@Jiaojiao
4. Xingqian 跟进 midtrain 数据 filter 的进度，Ruofan 用 filter 后的数据做 ablation。@Xingqian @Ruofan

### 2026-11-12

#### 本周结果

1. 新的 QImageBench（Xingqian Xu 开发）已正式采用，并合并进 data 和 research 两个环节。
   - 设计文档：[Design Doc: QImageBench](https://docs.google.com/document/d/14rYXYUI6Jpq4WHGXrDpOEZWXdPR8-oGPVnucS2ntxTw/edit?tab=t.0)
2. **关键结论：**Ruofan Liang 和 Jiaojiao Fan 在新 QImageBench 上验证，K19 prompt upsampling 依然有效。他们正基于 QImageBench 更细粒度的打分，在 open loop 和 close loop 两个方向上继续提升。
3. Ruofan 用 QImageBench 打分器对 SDG 数据和真实数据做了初步对比研究，没有发现 SDG 数据有显著问题。至少在这个结果上，基于 Cosmos 的 SDG 数据可以安全地用于训练。
4. Jiaojiao 正在 finetune Cosmos Reason，验证 prompt upsampling 的 data trace 是否有用。
5. Ultra Training 的 infrastructure 已跑通，为更大规模的实验做好准备。

#### 近期计划

1. 对当前所有 midtrain 训练数据做新一轮 filtering，筛选出最佳训练数据。@Xingqian
2. 继续跟踪 Getty、SSTK 等新的高质量 stock photo 数据源。@Xingqian
   - 报告：[Report: Cosmos3.5 SSTK Image Data Investigation](https://docs.google.com/document/d/1bSdqa7wkP0YUAS-MVuo8C17zcUTHJQMPQ2q-SoRPokM/edit?tab=t.0)
3. 继续通过 open loop 和 close loop 提升 prompt upsampling 效果。内容包括新的测试、新的 reason ablation，以及 reason 与 generator 如何协作。@Jiaojiao
4. 对 SDG 数据做进一步的质量提升，通过 ablation 进行验证。@Ruofan
5. 对 OCR 数据做 caption 处理。@Xingqian

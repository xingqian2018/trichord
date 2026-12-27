# VLM 通用任务：数据、模型、Benchmark

2026-12-16

## TL;DR

- **正式设计文档：** [Design Doc: Cosmos4 Multimodal VL Pre-training](https://docs.google.com/document/d/1vF4czttXE2u1CS4PsMI53j8UgLgFBjc_iPUxfkFQdSA/edit) (2026-12)
- **Benchmark（优先）：** 基础 captioning 加上 frontier/通用 VLM benchmark（不含 Metropolis），定 caption spec，做一项整体研究。
- **目标：** Finetune C4 LLM，让它具备优秀的基础视觉能力。通用知识包括其他专项能力（计数 → 小区域 → OCR → … → 3D → 机器人）。
- **范围：** 本文只讲本月（约到 2027 年 1 月中）要做的事。
- **通用数据：** 包含三类：caption、图文交错和 VQA。
- **模型：** 给 C4 LLM 接上 ViT，加一个和预训练对齐的 VLM 训练阶段，用它做数据消融。
- **目前的负责人：** @Xingqian Xu（caption 数据），@Ruipu Luo、@Yatian Pang（图文交错和视频 caption），@Haotian Zhang（VQA），@Boxiang Wang 等（benchmark），完整分工见 §5。

## 1. 动机和目标

VLM 的两个领域：

1. **通用知识：** 对视觉世界的广泛知识，从大规模 caption、图文交错文档和 VQA 里学。**但我们目前数据数量严重不足。**
2. **专项能力：** 具体的能力，主要靠有针对性的 VQA 数据来教：计数、小区域、OCR、…、3D、机器人。

**目的是：**补全和补充通用 VLM 数据，设定 benchmark，通过实验验证提升，并和 N4-Super-VL 进行严格对比。

## 2. 数据

### 2.1 数据类型和目标规模

| 数据类型 | 来源 | 目标规模 | 负责人 |
|---|---|---|---|
| 图文交错（interleaved） | 网页、arXiv 论文、视频 | 约 20T token | @Ruipu Luo、@Yatian Pang |
| VQA（含 OCR） | 在现有图片上蒸馏；针对各项能力的数据（§2.2） | 约 4T token | @Haotian Zhang |
| Caption | 现有图片库（重新打 caption、重采样） | 500M + 500M 条，约 0.3T token | @Xingqian Xu |

### 2.2 专项能力（VQA 覆盖）

下表第三列是 **[提议]**：每项能力的数据先从哪里来。

| 能力 | 覆盖什么 | 建议的第一条数据路线 [提议] |
|---|---|---|
| 计数 | 某类物体有几个 | 在现有图片上蒸馏计数问答，用检测器的计数做校验 |
| 小区域 | 区域级理解：一个框或一块裁剪、指代表达、小物体 | 用裁剪和框生成区域 caption 和问答 |
| OCR | 读场景文字和文档，并在其上推理 | 用 taxonomy 的场景文字标签找出文字密集的图；渲染后的 arXiv 页面 |
| 3D | 深度、空间布局、多视角一致性 | 待定 |
| 机器人 | 具身理解：可供性（affordance）、动作、轨迹 | 待定 |

### 2.3 数据可能来源

本月只用已有的数据：

- **蒸馏：** 用强的 teacher VLM 给已有图片打标，生成 caption 和 VQA。teacher 的许可必须允许这样用。
- **重采样：** 从现有图片库里按这些维度重新挑选：类别、泛化性、语义、场景、尺寸/质量。可以直接用现有的 taxonomy（`taxonomy_tag_v0_subcategory`）和质量分（Q-Judger、美学分）。
- **SOP：** 模板使用。

## 3. 模型调研和训练

在 C4 LLM 上调。选定并接上 ViT。在 C4 LLM checkpoint 之后加一个 VLM 训练阶段，配方和预训练对齐。用它当数据消融的代理模型。

### 3.1 已有工作：多模态 midtraining 两阶段训练（@Shijie Wang、@Xuan Li）

文档：[Design Doc: Two-stage training of multi-modal midtraining](https://docs.google.com/document/d/1SSan9v7BvcFMUwHW_rUt4zYTXHbQZ7LqYhG8NJzyXFk/edit) (2026-12)

从 `cosmos4_super_reasoner_init` 出发，先做 1,000 步对齐，再做短上下文和长上下文两个阶段。每个阶段只继承上一阶段的权重。全程 512 节点、2,048 GPU，共 22,896 步，约 1.12T token。

| 阶段 | 训练什么 | 优化器和学习率 | 数据 | 结果 |
|---|---|---|---|---|
| 对齐（1,000 步） | 只训 vision merger、deepstack merger、audio projector；decoder 和编码器冻结 | AdamW 5e-4 | 030_101 视觉-音频混合数据 | val 2.06 → 0.84；下一阶段起点 0.62（不对齐是 0.95） |
| 短上下文（17,672 步） | 全部参数；16k pack，CP1 | decoder MuonH 1e-3；视觉和音频塔 AdamW 1e-4 | 240.8M 条对话，565.9B token；视觉占 69% token | 全程无 loss 尖峰；val 0.44 → 0.353 |
| 长上下文（4,224 步） | 全部参数；256k pack，CP4 | 学习率减半（5e-4 / 5e-5） | 41.9M 条，553.8B token；新长数据 : 短上下文回放 = 2 : 1 | val 0.69 → 0.585，无尖峰 |

**主要结论：**

- **对齐阶段是必要的。** 训练前 decoder 读不了媒体：纯文本 loss 1.27，图片 3.28，视频 6.33。单独先训 adapter，把两次 loss 台阶放在 decoder 冻结时完成，后面阶段起步更干净。
- **decoder 要用 MuonH。** C4 decoder 预训练时保持范数不变；AdamW 只有降到 2e-5 才稳定。同样数据和步数下，MuonH 1e-3 的 val 低约 0.04。
- **长上下文用分层打包。** 每步的长度分布一致，训练 loss 抖动降到约 1/4.5，步数少 7%，val 持平或更好。
- **Benchmark：** 15 项均分从 49.3（Cosmos3.5 Super 231_lc）提到 54.8（短上下文后）和 55.2（长上下文后），15 项里 14 项领先。提升大部分在短上下文阶段就有了。长上下文 checkpoint 已发布为 Cosmos4-Super-Reasoner-1130。
- **局限：** 骨干、数据和优化器都和 baseline 不同，提升没法归因到单一因素；每格只评测一次，没有噪声估计。

## 4. Benchmark

Benchmark 面板由 @Boxiang Wang、@Xingqian Xu、@Ruipu Luo、@Yatian Pang 负责，参考 N4 的测试集和 harness；baseline 对比由 @Ke Ding、@Shumian Xin 负责。

### 4.1 VLM通用

https://docs.google.com/spreadsheets/d/1fiHYX2My6FUG-UjUqxqY2KAJ41R55htacNoSVOfaZqs/edit

| 类别 | Benchmark | 说明 |
|---|---|---|
| 综合理解 | MMBench_DEV_EN_V11 `Xuan` `N4` | 上海 AI Lab 的综合选择题集，覆盖约 20 个能力维度（感知、推理等），用 CircularEval 打乱选项防止猜对；这里是英文 dev 集 v1.1。 |
|  | RealWorldQA `Xuan` `N4` | xAI 发布，真实场景照片（很多来自车载摄像头），考真实世界的空间理解和常识。 |
|  | CVBench `Xuan` `N4` | Cambrian-1 提出，用 COCO、ADE20K、Omni3D 等标注改造成题：2D（空间关系、计数）和 3D（深度先后、相对距离）。 |
|  | MMMU_Pro_10c `Xuan` | MMMU 的加强版：大学多学科专业题，去掉只看文字就能答的题，选项扩到 10 个（10c）。 |
|  | HallusionBench `Xuan` `N4` | 考幻觉：语言先验导致的幻觉和视觉错觉，多为是/否题，常配原图和改图对照。 |
| 数学和推理 | MathVision `Xuan` `N4` | MATH-Vision，题目来自真实数学竞赛，带图，按学科和难度分级。 |
|  | LogicVista `Xuan` `N4` | 图像里的逻辑推理选择题：归纳、演绎、数值、空间、机械等。 |
|  | BabyVision_avg3 `Xuan` `N4` | 考不依赖语言的基础视觉能力（细粒度辨别、追踪、空间、图形规律），人类幼儿就会，模型常错；avg3 应是 3 次平均（待确认）。 |
| 计数 | CountBenchQA `Xuan` | 来自 CountBench（"Teaching CLIP to Count"），自然图片里数物体，数量 2–10。 |
| OCR、文档和图表 | OCRBench_v2 `Xuan` `N4` | OCR 综合集，中英文，覆盖文字识别、文字定位、文档解析、图文推理等多种任务。 |
|  | InfoVQA_VAL `Xuan` | InfographicVQA，信息图（图文混排、图表）上的问答，用 ANLS 打分；这里是 val 集。 |
|  | AI2D_TEST `Xuan` | AI2 的小学科学示意图（食物链、生命周期等）选择题；test 集。 |
| Grounding 和检测 | gRefCOCO | RefCOCO 的扩展（GRES/GREC，NTU Henghui Ding 组）：一句描述可对应多个物体（输出一组框），也可一个都没有（应输出空，即拒答），考多目标和防幻觉。 |
|  | ODinW13 `Xuan` | Object Detection in the Wild（GLIP 提出），13 个 Roboflow 开放检测集，各算 mAP 再平均。 |
| 感知 | PerceptionBench `Xuan` | 细粒度视觉感知题，按 tag 分（Grid、Table、Bar Chart、Dot、Cube Stack、Arrows、Intersection Points 等），含 330 题计数子集，官方用 GPT-oss-120B 判分。 |
|  | SparBench `Xuan` | SPAR-Bench（"From Flatland to Space"），单视角和多视角的空间感知与推理题：深度、距离、物体关系、相机位姿等。 |
|  | TimeLens `Xuan` | 视频时序定位：给一句描述，输出视频里对应的起止时间；重新标注了 Charades-STA、ActivityNet Captions、QVHighlights，取平均。 |
| 机器人和具身推理 | ERQA `Xuan` `N4` | Google DeepMind 随 Gemini Robotics 发布的具身推理选择题，约 400 题：空间关系、轨迹、动作、状态估计、任务推理、指点、多视角等。 |

分类是我们按能力分的，Xuan 的表格里这 23 项都归在 General 一类。SparBench、TimeLens 是 Xuan 后来补充的，在他的 Leaderboard 里归 Perception。ERQA 在 Xuan 的表格里归 Robotics。gRefCOCO 是我们换的，替代 Xuan 表格里的 RefCOCO，不在 Xuan 和 N4 清单里。

`Xuan` 表示来自 Xuan 的表格；`N4` 表示也在 N4 清单里。

#### VLM通用P1

| 类别 | 项数 | Benchmark |
|---|---|---|
| 空间、深度和 3D | 4 | BlinkSpatial `Xuan`<br>BlinkDepth `Xuan`<br>MetricDepthMini10p `Xuan`<br>WildDet3D_Bench `Xuan` |
| 视频和时序定位 | 1 | MVBench_2fps64f `Xuan` |

### 4.2 N4测试

Nemotron 有自己的一套 benchmark 清单，按 P0 / P1 分级。N4 Super VL 的清单目前没找到；最新公开的是 Nemotron 3.5 Super VL（120B-A12B），下表取自它的 [Nemotron 3.5 Super VL Overall Tracker](https://docs.google.com/spreadsheets/d/1i6VAaub-JSDAZvLpyI8w8kKGYM1nUNBYcl-AxcAg-Ls/edit)「P0 Benchmarks」tab，只列视觉相关项。N4 这边能找到的是 [Measuring the Right Capabilities for Nemotron](https://docs.google.com/document/d/1nXNbk_GtWdP5rmOjx2eIkQkusQmTMSGZdoFS3C-Ufrs/edit) 里 N4 Ultra 的 P0 多模态 5 项：Chart2Code、ChartQA-Pro、MMMU-Pro、OCRBenchV2、VideoMME2。

| 能力 | P0（优化目标） | P1（只测） |
|---|---|---|
| 综合理解 | MMStar、**RealWorldQA**、**CVBench** | **MMBenchEN-DEV-v1.1**、MMMU、MMMU Pro、**HallusionBench**、CV-Bench 2D |
| 数学和推理 | **MathVision**、**LogicVista**、**BabyVision** | MathVista-Mini、DynaMath |
| 计数 | — | CountBench |
| OCR 和文档 | **OCRBenchV2**、OCR reasoning、MMLongBench-Doc | OCRBench、CC-OCR、DocVQA、InfoVQA |
| 图表 | CharXiv（RQ / DQ）、ChartMuseum、ChartQA Pro | ChartQA |
| 高分辨率和细节 | HRBench-8K、V*（不用代码）、Dense200 | — |
| grounding 和空间 | — | RefCOCO、RefDrone、RefSpatialBench、EmbSpatialBench |
| 机器人和具身推理 | — | **ERQA** |
| 视频 | VideoMME（无字幕）、VideoMME2 | LVBench、MLVU、VideoMMMU |
| GUI 和视觉 agent | OSWorld-Verified、ScreenSpot Pro、WebArena、WebVoyager | VisualWebArena、VideoWebArena、Vision2Web、SWE Bench Multimodal、ClawMultimodal-101 |
| VL 安全 | Dehumanization、RTVLM、VLGuard | — |

**加粗**表示 「VLM通用」或「Xuan专项P0」里也有（名字规范化后一致）。

和「VLM通用」对比：我们的 23 项里有 8 项和 Nemotron 清单是同一个 benchmark（MMBench、MathVision、RealWorldQA、CVBench、OCRBench_v2、LogicVista、HallusionBench、BabyVision；只忽略大小写、空格和下划线）。Nemotron 的 P0 重点在图表、长文档、高分辨率、视频和 GUI agent，这几块我们的通用清单基本没有覆盖。

### 4.3 Xuan通用 / Xuan专项P0 / Xuan专项P1

来源：@Xuan Li 维护的 Cosmos 4 Experiment

https://docs.google.com/spreadsheets/d/1fiHYX2My6FUG-UjUqxqY2KAJ41R55htacNoSVOfaZqs/edit

#### Xuan通用（Mid Training Ultra）

| 类别 | 项数 | Benchmark |
|---|---|---|
| 综合理解 | 5 | MMBench_DEV_EN_V11<br>RealWorldQA<br>CVBench<br>MMMU_Pro_10c<br>HallusionBench |
| 数学和推理 | 3 | MathVision<br>LogicVista<br>BabyVision_avg3 |
| 计数 | 1 | CountBenchQA |
| OCR、文档和图表 | 3 | OCRBench_v2<br>InfoVQA_VAL<br>AI2D_TEST |
| Grounding 和检测 | 2 | RefCOCO<br>ODinW13 |
| 空间、深度和 3D | 4 | BlinkSpatial<br>BlinkDepth<br>MetricDepthMini10p<br>WildDet3D_Bench |
| 视频和时序定位 | 4 | MVBench_2fps64f<br>TimeLens_Charades<br>TimeLens_ActivityNet<br>TimeLens_QVHighlights |
| 感知 | 1 | PerceptionBench |

分类是我们按能力分的，Xuan 的表格里这 23 项都归在 General 一类。

#### Xuan专项P0：理解指标（Leaderboard）

| 大类 | 项数 | Benchmark |
|---|---|---|
| Perception | 4 | PerceptionBench<br>WildDet3D_Bench<br>SparBench<br>TimeLens(average) |
| Robotics | 3 | ERQA<br>RoboRewardBench<br>WGO-Bench(average) |
| Smart Infrastructure | 4 | VANTAGE(average)<br>IndustrialAOI(average)<br>IndustryASM(average)<br>RoboflowDet |
| Driving | 2 | LingoQA<br>AVMVR(average) |
| Multi-view understanding | 2 | Multi-view (AllAngle)<br>Multi-view (MMSI) |

#### Xuan专项P1：生成指标（Leaderboard）

| 大类 | 项数 | Benchmark |
|---|---|---|
| Multi-media gen | 18 | Open Loop Image upsampler<br>Open loop image generation with visual coding<br>Close loop image upsampler<br>video upsampler<br>Vision - semantic seg. (Cityscapes mIoU)<br>Vision - referring seg. (RefCOCOg cIoU)<br>Vision - instance seg. (SA-Co/Gold cgF1)<br>Open Loop Image Editing — PBenchEdit<br>Open Loop Image Editing — GEditBench v2<br>Open Loop Image Editing — ImgEdit<br>Close Loop Image Editing — PBenchEdit<br>Close Loop Image Editing — GEditBench v2<br>Close Loop Image Editing — ImgEdit<br>Close Loop Image Editing — Artificial Analysis v2<br>Open-loop Video Editing — Edit success<br>Open-loop Video Editing — Content preservation<br>Open-loop Video Editing — Temporal consistency<br>Open-loop Video Editing — Visual quality |
| 3D coding | 6 | AA3D Local<br>BpyBench (blender text-to-3D)<br>Video-to-3D BVB (20 videos) ↑<br>Video-to-3D BlenderWorld (15 videos) ↑<br>Video-to-3D PhysCodeGym (20 videos) ↑<br>Video-to-3D 4DCodeBench (20 videos) ↑ |
| Robotics | 5 | AA-Robotics Mockup<br>LIBERO-Pro<br>RoboLab<br>RoboDojo<br>RoboLab YAM |
| Multiview AV generation | 2 | I2V DOVER ↑<br>I2V CSE% ↓ |
| Multiview non-AV generation | 2 | I2V DOVER ↑<br>I2V CSE% ↓ |
| Multiview AV WSM transfer | 4 | WSM I2V DOVER ↑<br>WSM I2V CSE% ↓<br>WSM T2V DOVER ↑<br>WSM T2V CSE% ↓ |
| Multiview non-AV transfer | 16 | Depth I2V DOVER ↑<br>Depth I2V CSE% ↓<br>Depth T2V DOVER ↑<br>Depth T2V CSE% ↓<br>Seg I2V DOVER ↑<br>Seg I2V CSE% ↓<br>Seg T2V DOVER ↑<br>Seg T2V CSE% ↓<br>Edge I2V DOVER ↑<br>Edge I2V CSE% ↓<br>Edge T2V DOVER ↑<br>Edge T2V CSE% ↓<br>Blur I2V DOVER ↑<br>Blur I2V CSE% ↓<br>Blur T2V DOVER ↑<br>Blur T2V CSE% ↓ |

## 5. 具体负责人

依据 [Design Doc: Cosmos4 Multimodal VL Pre-training](https://docs.google.com/document/d/1vF4czttXE2u1CS4PsMI53j8UgLgFBjc_iPUxfkFQdSA/edit) (2026-12)。

| 方向 | 负责人 |
|---|---|
| 图像 caption 数据 | @Xingqian Xu |
| 图文交错和视频 caption 数据 | @Ruipu Luo、@Yatian Pang |
| VQA 和专项能力 | @Haotian Zhang |
| 数据量和配比 | @Yatian Pang、@Ruipu Luo、@Xuan Li |
| Vision encoder 选型 | @Xuan Li |
| 注意力和视觉 token 效率 | @Ruipu Luo、@Haotian Zhang |
| 训练阶段 | @Boxiang Wang、@Runlong Liao、@Yatian Pang、@Ruipu Luo |
| Benchmark 面板 | @Boxiang Wang、@Xingqian Xu、@Ruipu Luo、@Yatian Pang |
| Baseline 对比 | @Ke Ding、@Shumian Xin |
| 资源分配 | @Daniel Li、@Tsung-Yi Lin、@Ming-Yu Liu |


# VLMDB 数据统计（2026-12-21）

主表：`s3://nv-00-10206-vlm/vlm-db/v1.1/conversations.lance`（GCS：`gs://nv-00-10206-vlm/vlm-db/v1.1/conversations.lance`），version 36767，扫描时间 2026-12-21 09:03:23

元数据表：`s3://nv-00-10206-vlm/vlm-db/v1.1/datasets.lance`（data_collection、media_type、ingestion_status 取自这里）

**全表扫描。** 共 42,748 个 fragment（ID 0–48,351），701,286,969 条 conversation，3502 个 dataset_name，归属 127 个 data_collection。逐 fragment 读取 dataset_name 列做 value_counts，再按数据集汇总行数和 fragment ID 范围。

## 概览

| 指标 | 数值 |
|---|---|
| conversation 总数 | 701,286,969 |
| 数据集（dataset_name） | 3502 |
| data_collection | 127 |
| fragment 数 | 42,748（ID 0–48,351） |
| fragment 范围不连续的数据集 | 160 |
| datasets 表登记但主表没有数据的数据集 | 107 |

## 按数据类型

按 conv_type 归并成的大类，最后一列是包含的 conv_type。

| 数据类型 | 数据集数 | conversation 数 | 占比 | image | video | 其他 media | 包含的 conv_type |
|---|---|---|---|---|---|---|---|
| Caption | 128 | 8,317,464 | 1.2% | 4,417,520 | 2,859,321 | 1,040,623 | Image Captioning、Video Captioning、Video Caption |
| VQA | 964 | 147,058,493 | 21.0% | 85,216,518 | 38,754,059 | 23,087,916 | Video QA、Visual QA、vqa、Visual Instruction Tuning |
| Grounding | 711 | 248,732,021 | 35.5% | 248,732,021 | 0 | 0 | 2D Grounding、3D Grounding、Grounding、Referring Expression Grounding |
| OCR | 651 | 45,216,826 | 6.4% | 45,216,826 | 0 | 0 | OCR、OCRBench Task Fit Relabel |
| Interleave | 121 | 5,201,610 | 0.7% | 2,637,122 | 0 | 2,564,488 | Interleave Pretrain、interleave_pretrain |
| 视觉推理 | 425 | 67,001,967 | 9.6% | 53,251,899 | 9,954,110 | 3,795,958 | Video Reasoning、Image Reasoning |
| Agentic | 248 | 51,189,403 | 7.3% | 5,297,023 | 0 | 45,892,380 | Capability Trajectory、Function Call |
| 纯文本 | 220 | 119,268,094 | 17.0% | 422,373 | 12,988 | 118,832,733 | Text Instruction Tuning、Text Reasoning、Code、Text QA、Text Instruct、Math、Safety |
| 生成 | 34 | 9,301,091 | 1.3% | 9,301,091 | 0 | 0 | multi_reference_image_generation |

## PretrainVLM 子集

全库 3502 个数据集，排除生成相关能力（Gen）、专项能力、模板数据、thinking trace、agentic trace、text only、面向 benchmark、重复版本 8 类数据（可重叠）：572 个数据集，105,480,700 条。生成相关能力（Gen） 144 个数据集，24,936,390 条；专项能力 602 个数据集，100,064,533 条；模板数据 2021 个数据集，338,288,622 条；thinking trace 693 个数据集，157,692,482 条；agentic trace 237 个数据集，54,727,773 条；text only 329 个数据集，159,587,880 条；面向 benchmark 843 个数据集，62,920,098 条；重复版本 534 个数据集，173,225,753 条。按数据类型：VQA 49,507,037、Grounding 43,249,791、Interleave 5,201,610、Caption 4,912,293、视觉推理 1,380,427、OCR 1,229,542。按媒体类型：image 65,210,780、video + audio 27,600,374、multi-image 8,527,238、video only 2,895,330、video 部分有声 1,246,978。

| data_collection | 数据集数 | conversation 数 |
|---|---|---|
| cosmos3_video | 95 | 30,229,287 |
| cosmos3_2d_grounding | 76 | 27,285,245 |
| roboflow_hubble | 47 | 15,082,177 |
| nemotron_nano_v2_vl_sft | 51 | 7,423,034 |
| valley_stage1p5 | 35 | 7,212,690 |
| valley_stage2 | 93 | 5,310,580 |
| cosmos3_interleave | 120 | 5,201,510 |
| spatial_g3d | 5 | 1,875,787 |
| hao_synth_table_formula_chart_fix_0611 | 2 | 1,824,713 |
| spatial_intelligence | 6 | 1,609,040 |
| cosmos_reason2 | 28 | 1,352,236 |
| reasoner_capabilities | 7 | 966,613 |
| deepvision_103k_v1 | 2 | 92,491 |
| tal_stem | 2 | 10,137 |
| mathnet_v0 | 2 | 5,060 |
| omnicorpus_gold_set | 1 | 100 |

## PretrainVLM 可选

其他规则都符合、只因为 thinking trace 被暂时排除的数据集；去掉 thinking 等少量 reformat 后可能可以加回：108 个数据集，16,505,903 条。按数据类型：视觉推理 14,099,862、VQA 1,665,496、Caption 308,291、Grounding 238,496、Agentic 169,405、纯文本 24,352、OCR 1。按媒体类型：image 12,328,330、video 部分有声 2,492,458、image + video 534,312、video only 496,045、video + audio 485,353、multi-image 169,405。

| data_collection | 数据集数 | conversation 数 |
|---|---|---|
| synthetic_math_datasets | 1 | 10,000,028 |
| cosmos_reason2 | 7 | 2,025,831 |
| kimi_distill_pretrain | 38 | 1,151,570 |
| nemotron_nano_v2_vl_sft | 32 | 751,464 |
| kimi_distill_posttrain_verifiable | 7 | 672,452 |
| reasoner_capabilities | 2 | 467,379 |
| kimi_distill_posttrain_judged | 9 | 400,765 |
| kimi_distill_posttrain_gt_cond | 1 | 238,496 |
| cs20_full20_matched_exploded114516_visualizer_20260814_v1 | 2 | 229,032 |
| cs20_full20_matched_visualizer_20260811_v1 | 2 | 225,280 |
| multiview_reasoning_thinking_direct_k3 | 1 | 169,405 |
| cs20_raw22_legacy_visualizer_repair_20260815_v1 | 2 | 80,000 |
| nemotron_s9k_mm_safety_sft | 1 | 49,558 |
| qwen35_distill_posttrain | 2 | 40,428 |
| spatial_g3d | 1 | 4,215 |

## Token 数量预估

按 C4 Super 当前训练设置估算（`pre_exp030_000`）：tokenizer 和 chat template（`qwen3_vl_with_empty_thinking`）与训练一致，Qwen 词表 + 视觉 token + 新增的 `<audio_start>` / `<audio_pad>` / `<audio_end>`；图像 32×32 像素 = 1 token；视频 4 fps 抽帧、每 2 帧 1 组，每组带一个时间戳；每条 conversation 的图像、视频各最多 8,192 token；视频音轨不转 audio token（`extract_audio_from_video=False`）。每个数据集抽最多 8 个 fragment × 64 条，平均每条 token 数 × 条数。媒体尺寸取自 media_files 元数据。脚本：`scripts/vlm_data/vlmdb_token_count.py`。

| 集合 | conversation | token 总数 | 文本（含 chat 模板） | 图像 | 视频 | 视频时间戳和分隔 | 平均每条 | 超过 16K | thinking | per_item 不封顶 | 打开音轨另加 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PretrainVLM 子集 | 105,480,700 | 419.9B | 49.8B | 122.2B | 216.1B | 31.9B | 3,981 | 0.28% | 23.7M | 1259.2B | 20.4B |
| PretrainVLM 可选 | 16,505,903 | 43.2B | 7.4B | 8.9B | 26.1B | 731.0M | 2,616 | 0.12% | 5.9B | 68.1B | 279.7M |

**PretrainVLM 子集 · 按data_collection**

| data_collection | 数据集数 | conversation | token | 占比 | 平均每条 |
|---|---|---|---|---|---|
| cosmos3_video | 95 | 30,229,287 | 240.9B | 57.4% | 7,968 |
| cosmos3_2d_grounding | 76 | 27,285,245 | 60.1B | 14.3% | 2,202 |
| roboflow_hubble | 47 | 15,082,177 | 59.0B | 14.1% | 3,913 |
| valley_stage2 | 93 | 5,310,580 | 14.0B | 3.3% | 2,638 |
| nemotron_nano_v2_vl_sft | 51 | 7,423,034 | 11.8B | 2.8% | 1,588 |
| cosmos3_interleave | 120 | 5,201,510 | 10.6B | 2.5% | 2,038 |
| cosmos_reason2 | 28 | 1,352,236 | 6.1B | 1.4% | 4,489 |
| valley_stage1p5 | 35 | 7,212,690 | 6.0B | 1.4% | 830 |
| reasoner_capabilities | 7 | 966,613 | 3.6B | 0.9% | 3,769 |
| spatial_intelligence | 6 | 1,609,040 | 3.6B | 0.9% | 2,260 |
| spatial_g3d | 5 | 1,875,787 | 2.3B | 0.5% | 1,204 |
| hao_synth_table_formula_chart_fix_0611 | 2 | 1,824,713 | 1.9B | 0.5% | 1,037 |
| deepvision_103k_v1 | 2 | 92,491 | 42.2M | 0.0% | 456 |
| mathnet_v0 | 2 | 5,060 | 7.4M | 0.0% | 1,471 |
| tal_stem | 2 | 10,137 | 6.1M | 0.0% | 601 |
| omnicorpus_gold_set | 1 | 100 | 0.2M | 0.0% | 2,116 |

**PretrainVLM 子集 · 按数据类型**

| 数据类型 | 数据集数 | conversation | token | 占比 | 平均每条 |
|---|---|---|---|---|---|
| VQA | 248 | 49,507,037 | 259.5B | 61.8% | 5,242 |
| Grounding | 129 | 43,249,791 | 120.4B | 28.7% | 2,784 |
| Caption | 54 | 4,912,293 | 19.4B | 4.6% | 3,956 |
| Interleave | 121 | 5,201,610 | 10.6B | 2.5% | 2,038 |
| OCR | 3 | 1,229,542 | 7.8B | 1.9% | 6,338 |
| 视觉推理 | 17 | 1,380,427 | 2.1B | 0.5% | 1,549 |

**PretrainVLM 子集 · 按媒体类型**

| 媒体类型 | 数据集数 | conversation | token | 占比 | 平均每条 |
|---|---|---|---|---|---|
| video + audio | 89 | 27,600,374 | 220.8B | 52.6% | 8,001 |
| image | 296 | 65,210,780 | 146.2B | 34.8% | 2,243 |
| multi-image | 133 | 8,527,238 | 22.0B | 5.2% | 2,579 |
| video only | 38 | 2,895,330 | 21.4B | 5.1% | 7,407 |
| video 部分有声 | 16 | 1,246,978 | 9.4B | 2.2% | 7,536 |

**PretrainVLM 可选 · 按data_collection**

| data_collection | 数据集数 | conversation | token | 占比 | 平均每条 |
|---|---|---|---|---|---|
| cosmos_reason2 | 7 | 2,025,831 | 16.7B | 38.6% | 8,235 |
| synthetic_math_datasets | 1 | 10,000,028 | 7.8B | 18.0% | 779 |
| kimi_distill_posttrain_verifiable | 7 | 672,452 | 4.6B | 10.7% | 6,866 |
| reasoner_capabilities | 2 | 467,379 | 3.5B | 8.1% | 7,484 |
| kimi_distill_posttrain_judged | 9 | 400,765 | 2.5B | 5.8% | 6,276 |
| kimi_distill_pretrain | 38 | 1,151,570 | 1.7B | 4.0% | 1,514 |
| multiview_reasoning_thinking_direct_k3 | 1 | 169,405 | 1.4B | 3.2% | 8,125 |
| cs20_full20_matched_visualizer_20260811_v1 | 2 | 225,280 | 1.3B | 3.1% | 5,992 |
| nemotron_nano_v2_vl_sft | 32 | 751,464 | 1.2B | 2.7% | 1,561 |
| cs20_full20_matched_exploded114516_visualizer_20260814_v1 | 2 | 229,032 | 1.1B | 2.5% | 4,786 |
| cs20_raw22_legacy_visualizer_repair_20260815_v1 | 2 | 80,000 | 546.5M | 1.3% | 6,831 |
| qwen35_distill_posttrain | 2 | 40,428 | 410.9M | 1.0% | 10,164 |
| kimi_distill_posttrain_gt_cond | 1 | 238,496 | 215.3M | 0.5% | 903 |
| nemotron_s9k_mm_safety_sft | 1 | 49,558 | 142.5M | 0.3% | 2,876 |
| spatial_g3d | 1 | 4,215 | 16.7M | 0.0% | 3,953 |

**PretrainVLM 可选 · 按数据类型**

| 数据类型 | 数据集数 | conversation | token | 占比 | 平均每条 |
|---|---|---|---|---|---|
| 视觉推理 | 62 | 14,099,862 | 31.2B | 72.2% | 2,209 |
| VQA | 32 | 1,665,496 | 8.6B | 19.9% | 5,147 |
| Caption | 9 | 308,291 | 1.8B | 4.2% | 5,935 |
| Agentic | 1 | 169,405 | 1.4B | 3.2% | 8,125 |
| Grounding | 1 | 238,496 | 215.3M | 0.5% | 903 |
| 纯文本 | 2 | 24,352 | 29.7M | 0.1% | 1,219 |
| OCR | 1 | 1 | 0.0M | 0.0% | 5,804 |

**PretrainVLM 可选 · 按媒体类型**

| 媒体类型 | 数据集数 | conversation | token | 占比 | 平均每条 |
|---|---|---|---|---|---|
| video 部分有声 | 11 | 2,492,458 | 21.2B | 49.2% | 8,518 |
| image | 75 | 12,328,330 | 11.2B | 26.0% | 909 |
| video + audio | 4 | 485,353 | 3.7B | 8.5% | 7,576 |
| image + video | 6 | 534,312 | 3.0B | 6.9% | 5,601 |
| video only | 11 | 496,045 | 2.7B | 6.2% | 5,413 |
| multi-image | 1 | 169,405 | 1.4B | 3.2% | 8,125 |

### 已排除：生成相关能力（Gen）数据

全库所有 Gen 相关 collection。

| 生成能力类别 | data_collection | 数据集数 | conversation 数 | 按数据类型 |
|---|---|---|---|---|
| Prompt upsampling（Cosmos 生成模型） | cosmos_upsampler_sft | 21 | 9,831,344 | 纯文本 8,443,697、VQA 1,387,647 |
| 多参考图生成 | multi_reference_image_generation | 34 | 9,301,091 | 生成 9,301,091 |
| Prompt upsampling（图像编辑） | image_editing_prompt_upsampling | 3 | 1,492,548 | VQA 968,326、Agentic 524,222 |
| Prompt upsampling（T2I） | open_loop_image_prompt_upsampler | 9 | 1,403,210 | Agentic 1,403,210 |
| Prompt upsampling（视频） | video_upsampling | 10 | 753,833 | Agentic 753,833 |
| 生成视频瑕疵评判 | cosmos_reason2 | 2 | 578,592 | 视觉推理 578,592 |
| Prompt upsampling（T2I） | closed_loop_image_prompt_upsampler | 6 | 447,024 | Agentic 447,024 |
| Prompt upsampling（T2I） | t2i_user_upsample_only_kimi_k3 | 2 | 212,465 | Agentic 212,465 |
| VFM caption | cosmos3_vfm | 1 | 209,978 | Caption 209,978 |
| VFM caption | cosmos3_vfm_video_captioning | 26 | 209,977 | Caption 209,977 |
| Prompt upsampling（多视角） | multiview_prompt_upsampling_20261201 | 12 | 186,358 | Agentic 186,358 |
| Prompt upsampling（多参考图） | multi_reference_native_upsample | 7 | 114,034 | Agentic 114,034 |
| Prompt upsampling（T2I） | t2i_user_iterative_kimi_k3 | 2 | 92,923 | Agentic 92,923 |
| 图像编辑 agent | agenttraj_kimi_image_editing | 1 | 60,783 | Agentic 60,783 |
| 生成视频评测（PBench / HUE） | autohue_human_v1 | 4 | 27,128 | VQA 13,564、视觉推理 13,564 |
| 生成视频评测（PBench / HUE） | kimi_distill_posttrain_verifiable | 2 | 10,791 | VQA 10,791 |
| 生成视频物理合理性评判 | cosmos_reason2 | 1 | 3,343 | VQA 3,343 |
| 生成视频物理合理性评判 | kimi_distill_posttrain_verifiable | 1 | 968 | VQA 968 |

### 已排除：专项能力

面向特定领域的专项能力数据（机器人 / 具身、自动驾驶、智慧城市 / 仓储监控、工业质检、3D 感知），不属于通用 PretrainVLM。按 data_collection 和数据集名规则判定。

| 专项能力类别 | data_collection | 数据集数 | conversation 数 | 按数据类型 |
|---|---|---|---|---|
| 3D 感知（深度 / 3D 框 / 3D 轨迹） | cosmos3_3d_grounding | 54 | 18,461,043 | Grounding 18,461,043 |
| 机器人 / 具身 | cosmos_reason2 | 71 | 16,825,170 | 视觉推理 14,599,929、VQA 1,906,145、Caption 319,096 |
| 机器人 / 具身 | reasoner_capabilities | 39 | 13,009,972 | 视觉推理 12,789,206、VQA 220,766 |
| 机器人 / 具身 | cosmos3_2d_grounding | 19 | 8,181,686 | Grounding 8,181,686 |
| 3D 感知（深度 / 3D 框 / 3D 轨迹） | metric_depth_training | 61 | 8,059,035 | VQA 8,059,035 |
| 机器人 / 具身 | erqa | 21 | 4,982,103 | Grounding 4,982,103 |
| 3D 感知（深度 / 3D 框 / 3D 轨迹） | metric_depth_training_legacy_depth_only | 7 | 4,334,065 | VQA 4,334,065 |
| 机器人 / 具身 | visual_critic | 32 | 3,418,696 | 视觉推理 2,391,103、Caption 1,027,593 |
| 机器人 / 具身 | cosmos3_video | 9 | 2,630,351 | VQA 2,630,351 |
| 机器人 / 具身 | cosmos3_nav | 1 | 2,481,102 | VQA 2,481,102 |
| 机器人 / 具身 | kimi_distill_posttrain_gt_cond | 8 | 1,493,850 | Grounding 1,448,786、VQA 45,064 |
| 机器人 / 具身 | visual_critic_reasoning | 9 | 1,440,791 | 视觉推理 1,440,791 |
| 机器人 / 具身 | robotics_2d | 3 | 1,325,020 | Grounding 1,325,020 |
| 机器人 / 具身 | kimi_distill_posttrain_judged | 5 | 1,307,217 | 视觉推理 1,004,741、VQA 302,476 |
| 工业质检（AOI） | cosmos35_aoi | 34 | 1,306,572 | VQA 1,306,572 |
| 自动驾驶 | cosmos_reason2 | 26 | 1,224,324 | Caption 986,501、视觉推理 195,873、VQA 41,950 |
| 机器人 / 具身 | visual_critic_desc | 7 | 1,190,028 | 视觉推理 1,190,028 |
| 自动驾驶 | cosmos3_2d_grounding | 17 | 1,129,209 | Grounding 1,129,209 |
| 自动驾驶 | cosmos_reason2_natural_terms_20260708_v2 | 62 | 1,111,093 | 视觉推理 821,397、VQA 177,426、Caption 112,270 |
| 3D 感知（深度 / 3D 框 / 3D 轨迹） | cosmos3_track3d | 3 | 836,893 | VQA 836,893 |
| 自动驾驶 | avp_hl_v0126_visualizer_20260807_v1 | 1 | 554,097 | 视觉推理 554,097 |
| 自动驾驶 | avp_hl_v0126_full554_mr8648_natterm_ref_visualizer_20260814_v2 | 1 | 554,089 | VQA 554,089 |
| 自动驾驶 | avp_hl_v0126_full554_mr8648_natterm_exact554089_shard_candidate_20260820_v2 | 1 | 554,089 | VQA 554,089 |
| 自动驾驶 | avp_hl_v0126_full554_mr8648_natterm_exact554089_20260813_v2 | 1 | 554,089 | VQA 554,089 |
| 机器人 / 具身 | spatial_g3d | 7 | 551,030 | Grounding 406,780、VQA 144,250 |
| 智慧城市 / 仓储监控 | cosmos_reason2 | 6 | 237,989 | VQA 235,855、Caption 2,134 |
| 自动驾驶 | cosmos_reason2_natural_terms_20260708_v1 | 11 | 208,365 | 视觉推理 156,332、VQA 29,571、Caption 22,462 |
| 自动驾驶 | multiview_prompt_upsampling_20261201 | 12 | 186,358 | Agentic 186,358 |
| 自动驾驶 | kimi_distill_posttrain_judged | 7 | 171,936 | 视觉推理 140,563、Caption 20,722、VQA 10,651 |
| 自动驾驶 | reasoner_capabilities | 2 | 141,689 | 视觉推理 93,874、Caption 47,815 |
| 自动驾驶 | avp_hl_v0126_mr8648_natterm_exploded114516_visualizer_20260814_v1 | 1 | 114,516 | VQA 114,516 |
| 自动驾驶 | avp_hl_v0126_raw_matched_exploded114516_visualizer_20260814_v1 | 1 | 114,516 | VQA 114,516 |
| 自动驾驶 | avp_hl_v0126_mr8648_forensic7270_exploded114516_visualizer_20260814_v1 | 1 | 114,516 | VQA 114,516 |
| 自动驾驶 | avp_hl_v0126_mr8648_extended7270_replica_exploded114516_visualizer_20260820_v1 | 1 | 114,516 | VQA 114,516 |
| 自动驾驶 | avp_hl_v0126_mr8648_natterm_visualizer_20260813_v1 | 1 | 112,640 | VQA 112,640 |
| 自动驾驶 | avp_hl_v0126_raw_matched_visualizer_20260813_v1 | 1 | 112,640 | VQA 112,640 |
| 自动驾驶 | avp_hl_v0126_mr8648_forensic7270_visualizer_20260813_v1 | 1 | 112,640 | VQA 112,640 |
| 自动驾驶 | avp_hl_v0126_mr8648_extended7270_replica_visualizer_20260820_v1 | 1 | 112,640 | VQA 112,640 |
| 自动驾驶 | cosmos35_av | 1 | 98,812 | VQA 98,812 |
| 自动驾驶 | avp_hl_v0126_mr8648_natterm_candidate_only78848_visualizer_20260814_v1 | 1 | 78,848 | VQA 78,848 |
| 自动驾驶 | avp_hl_v0126_raw_matched_candidate_only78848_visualizer_20260814_v1 | 1 | 78,848 | VQA 78,848 |
| 机器人 / 具身 | kimi_distill_posttrain_verifiable | 10 | 74,177 | 视觉推理 46,636、VQA 27,541 |
| 机器人 / 具身 | agentic_robotics_dsh_solve | 8 | 71,180 | Agentic 71,180 |
| 机器人 / 具身 | multiview_reasoning | 2 | 49,036 | Agentic 49,036 |
| 机器人 / 具身 | cosmos35_erqa | 2 | 36,000 | VQA 36,000 |
| 自动驾驶 | kimi_distill_posttrain_verifiable | 5 | 33,480 | VQA 27,198、视觉推理 6,282 |
| 自动驾驶 | cosmos_reason2_av11_ready_repairs_20260714_v1 | 5 | 22,740 | 视觉推理 22,490、VQA 250 |
| 机器人 / 具身 | cosmos_reason_erqa_factory | 2 | 20,434 | VQA 20,434 |
| 工业质检（AOI） | reasoner_capabilities | 1 | 19,200 | 视觉推理 19,200 |
| 自动驾驶 | av11r69n3p_12_forensic_c7270_20260727_v1 | 2 | 14,540 | VQA 14,540 |
| 自动驾驶 | cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | 3 | 12,250 | 视觉推理 12,250 |
| 自动驾驶 | cosmos_reason2_av11_reasoning_d2_20260718_v1 | 1 | 10,240 | 视觉推理 10,240 |
| 自动驾驶 | cosmos_reason2_av11_collision_r1_20260720_v1 | 1 | 10,240 | VQA 10,240 |
| 自动驾驶 | cosmos_reason2_natural_terms_cotmetar1_20260713_v1 | 1 | 10,240 | 视觉推理 10,240 |
| 自动驾驶 | cosmos_reason2_av11_caption_human_r3_20260715_v1 | 1 | 10,210 | Caption 10,210 |
| 自动驾驶 | cosmos3_vfm_video_captioning | 1 | 10,000 | Caption 10,000 |
| 自动驾驶 | av_forensic_repair_sys2usr_20260804_v1 | 1 | 7,270 | VQA 7,270 |
| 自动驾驶 | av_forensic_repair_sys2usr_singleturn_20260806_v1 | 1 | 7,270 | VQA 7,270 |
| 机器人 / 具身 | agentic_robotics_stirrup | 2 | 6,232 | Agentic 6,232 |
| 自动驾驶 | cosmos_reason2_av11_common_sense_repair_20260716_v1 | 1 | 5,710 | 视觉推理 5,710 |
| 机器人 / 具身 | cosmos35_mmsi_v3 | 2 | 4,800 | VQA 4,800 |
| 自动驾驶 | cosmos3_video | 1 | 1,892 | VQA 1,892 |
| 智慧城市 / 仓储监控 | kimi_distill_posttrain_judged | 1 | 309 | Caption 309 |

### 已排除：模板数据

问题或回答套固定模板生成的数据。除 Caption 和 Interleave 外的数据集按问题判断：每个数据集抽首尾 fragment 各 12 条第一轮 user 问题，「固定 prompt」（几乎每条都一样）或「模板（含近义改写）」（4-gram 大量重复）排除；再抽首尾 fragment 各 100 条看问题池，≥ 30% 的样本落在重复出现的问题上算「有限模板池」（从几十到几百条指令里随机选），也排除。「自由内容 + 固定输出格式」和「自由问题」保留。Caption 的问题本来就是固定指令，按回答判断，见下方核验记录。

| 模板类别 | data_collection | 数据集数 | conversation 数 | 按数据类型 |
|---|---|---|---|---|
| 模板（含近义改写） | cosmos3_2d_grounding | 256 | 89,503,129 | Grounding 89,503,129 |
| 模板（含近义改写） | cosmos_reason2 | 72 | 14,072,874 | 视觉推理 12,913,177、VQA 1,159,697 |
| 模板（含近义改写） | cosmos3_3d_grounding | 43 | 14,005,410 | Grounding 14,005,410 |
| 模板（含近义改写） | reasoner_capabilities | 44 | 13,166,815 | 视觉推理 12,991,121、VQA 175,694 |
| 模板（含近义改写） | nemotron_nano_v2_vl_sft | 117 | 12,278,423 | OCR 9,662,857、VQA 1,892,158、视觉推理 569,885、纯文本 138,829、Grounding 14,694 |
| 有限模板池 | nemotron_cascade3 | 3 | 11,977,415 | Agentic 11,977,415 |
| 模板（含近义改写） | cosmos3_video | 71 | 10,830,207 | VQA 10,830,207 |
| 模板（含近义改写） | kimi_distill_pretrain | 63 | 10,552,692 | OCR 10,427,970、视觉推理 124,722 |
| 模板（含近义改写） | synthetic_math_datasets | 2 | 10,100,096 | 视觉推理 10,100,096 |
| 模板（含近义改写） | cosmos_upsampler_sft | 18 | 9,715,375 | 纯文本 8,443,695、VQA 1,271,680 |
| 模板（含近义改写） | spatial_g3d | 28 | 9,079,471 | Grounding 7,802,254、VQA 1,277,217 |
| 固定 prompt | cosmos3_video | 18 | 8,144,410 | VQA 8,144,410 |
| 有限模板池 | molparser_7m | 5 | 7,832,037 | OCR 7,832,037 |
| 固定 prompt | metric_depth_training | 59 | 7,019,035 | VQA 7,019,035 |
| 模板（含近义改写） | erqa | 25 | 6,703,079 | Grounding 6,221,301、VQA 481,778 |
| 固定 prompt | cosmos3_2d_grounding | 60 | 6,470,211 | Grounding 6,470,211 |
| 有限模板池 | cosmos3_2d_grounding | 10 | 5,579,009 | Grounding 5,579,009 |
| 模板（含近义改写） | valley_stage1p5 | 219 | 4,526,660 | OCR 4,516,559、VQA 10,101 |
| 固定 prompt | metric_depth_training_legacy_depth_only | 7 | 4,334,065 | VQA 4,334,065 |
| 有限模板池 | hao_synth_table_formula_chart_fix_0611 | 4 | 3,760,246 | VQA 2,807,266、OCR 952,980 |
| 有限模板池 | perceptionbench_1217 | 1 | 3,520,000 | VQA 3,520,000 |
| 有限模板池 | valley_stage1p5 | 14 | 2,920,952 | VQA 2,053,518、OCR 867,434 |
| 有限模板池 | valley_stage2 | 17 | 2,832,569 | VQA 2,398,358、OCR 252,771、纯文本 181,440 |
| 固定 prompt | cosmos_reason2 | 58 | 2,804,439 | VQA 2,394,335、视觉推理 410,104 |
| 模板（含近义改写） | nemotron_3p5_sft | 22 | 2,725,770 | 纯文本 2,613,796、Agentic 111,974 |
| 模板（含近义改写） | kimi_distill_posttrain_gt_cond | 16 | 2,633,163 | Grounding 2,343,652、VQA 289,511 |
| 固定 prompt | cosmos3_nav | 1 | 2,481,102 | VQA 2,481,102 |
| 模板（含近义改写） | nemotron3_general_reasoning_dss_20260917 | 5 | 2,252,409 | 纯文本 2,252,409 |
| 有限模板池 | cosmos_reason2 | 10 | 2,155,390 | 视觉推理 2,043,343、VQA 112,047 |
| 有限模板池 | nemotron_nano_v2_vl_sft | 12 | 2,003,480 | VQA 1,744,143、OCR 249,801、视觉推理 9,536 |
| 模板（含近义改写） | roboflow_hubble | 6 | 2,002,258 | Grounding 2,002,258 |
| 固定 prompt | visual_critic_desc | 14 | 1,920,177 | 视觉推理 1,920,177 |
| 模板（含近义改写） | valley_stage2 | 33 | 1,798,570 | VQA 1,257,205、OCR 334,619、纯文本 206,746 |
| 有限模板池 | nemotron_cascade3_bycat_staging | 1 | 1,793,863 | Agentic 1,793,863 |
| 模板（含近义改写） | cosmos35_temporal | 7 | 1,567,174 | Grounding 796,492、VQA 770,682 |
| 模板（含近义改写） | kimi_distill_posttrain_judged | 9 | 1,537,570 | 视觉推理 1,190,542、VQA 347,028 |
| 模板（含近义改写） | nemotron_cascade3_part1 | 3 | 1,529,335 | Agentic 1,529,335 |
| 模板（含近义改写） | spatial_intelligence | 13 | 1,515,261 | VQA 1,488,112、Grounding 27,149 |
| 模板（含近义改写） | image_editing_prompt_upsampling | 3 | 1,492,548 | VQA 968,326、Agentic 524,222 |
| 固定 prompt | perceptionbench_1217 | 3 | 1,454,856 | VQA 1,454,856 |
| 固定 prompt | valley_stage2 | 9 | 1,437,001 | OCR 947,424、VQA 489,577 |
| 模板（含近义改写） | open_loop_image_prompt_upsampler | 9 | 1,403,210 | Agentic 1,403,210 |
| 模板（含近义改写） | nemotron_cascade3_bycat_staging | 7 | 1,337,110 | Agentic 1,337,110 |
| 模板（含近义改写） | cosmos35_mtv_grounding | 15 | 1,301,449 | VQA 1,252,906、视觉推理 48,543 |
| 模板（含近义改写） | visual_critic | 12 | 1,294,465 | 视觉推理 1,294,465 |
| 有限模板池 | kimi_distill_pretrain | 12 | 1,256,898 | OCR 1,155,960、视觉推理 98,676、纯文本 2,262 |
| 模板（含近义改写） | multimath_300k | 1 | 1,194,464 | VQA 1,194,464 |
| 有限模板池 | cosmos3_video | 17 | 1,189,901 | VQA 1,189,901 |
| 固定 prompt | cosmos_camera_motion | 2 | 1,163,755 | VQA 1,163,755 |
| 固定 prompt | cosmos35_aoi | 30 | 1,098,991 | VQA 1,098,991 |
| 固定 prompt | visual_critic | 14 | 1,096,638 | 视觉推理 1,096,638 |
| 模板（含近义改写） | visual_critic_reasoning | 8 | 1,046,518 | 视觉推理 1,046,518 |
| 模板（含近义改写） | metric_depth_training | 2 | 1,040,000 | VQA 1,040,000 |
| 固定 prompt | visual_critic_reasoning | 8 | 1,017,671 | 视觉推理 1,017,671 |
| 模板（含近义改写） | cosmos_reason_erqa_factory | 115 | 946,220 | VQA 946,220 |
| 固定 prompt | cosmos3_3d_grounding | 4 | 927,732 | Grounding 927,732 |
| 模板（含近义改写） | cosmos3_action_understanding | 2 | 895,318 | VQA 895,318 |
| 有限模板池 | nemotron_cascade_2_sft | 1 | 811,938 | 纯文本 811,938 |
| 模板（含近义改写） | video_upsampling | 10 | 753,833 | Agentic 753,833 |
| 固定 prompt | tal_stem | 1 | 750,499 | 纯文本 750,499 |
| 模板（含近义改写） | nemotron_cascade_2_sft_dedup | 2 | 718,293 | 纯文本 718,293 |
| 模板（含近义改写） | cosmos3_track3d | 2 | 639,573 | VQA 639,573 |
| 固定 prompt | kimi_distill_posttrain_judged | 4 | 564,224 | VQA 564,224 |
| 模板（含近义改写） | multiview_reasoning_agentic_dsh_qwen | 6 | 563,254 | Agentic 563,254 |
| 固定 prompt | avp_hl_v0126_visualizer_20260807_v1 | 1 | 554,097 | 视觉推理 554,097 |
| 固定 prompt | valley_stage1p5 | 43 | 528,807 | OCR 528,807 |
| 模板（含近义改写） | perception_agentic_dsh_qwen | 1 | 488,175 | Agentic 488,175 |
| Caption 回答大量重复 | cosmos_reason2 | 4 | 485,250 | Caption 485,250 |
| 固定 prompt | nemotron_nano_v2_vl_sft | 5 | 461,202 | 视觉推理 445,952、纯文本 15,250 |
| 模板（含近义改写） | closed_loop_image_prompt_upsampler | 6 | 447,024 | Agentic 447,024 |
| 模板（含近义改写） | cosmos35_multiview_spatial | 3 | 432,652 | VQA 432,652 |
| 固定 prompt | kimi_distill_pretrain | 5 | 413,986 | 视觉推理 411,937、纯文本 2,049 |
| 模板（含近义改写） | nemotron_cascade_2_sft | 1 | 387,281 | 纯文本 387,281 |
| 模板（含近义改写） | kimi_distill_posttrain_verifiable | 20 | 354,468 | VQA 233,435、视觉推理 121,033 |
| 有限模板池 | reasoner_capabilities | 5 | 346,937 | 视觉推理 346,937 |
| 固定 prompt | ypang_vqa_agentic_kimi | 24 | 294,205 | Agentic 294,205 |
| 有限模板池 | nemotron_3p5_sft | 2 | 275,360 | 纯文本 271,110、Agentic 4,250 |
| 固定 prompt | reasoner_capabilities | 5 | 270,465 | 视觉推理 225,393、VQA 45,072 |
| 模板（含近义改写） | perceptionbench_1217 | 1 | 269,791 | VQA 269,791 |
| 模板（含近义改写） | cosmos_reason2_natural_terms_20260708_v2 | 27 | 230,912 | VQA 147,855、视觉推理 83,057 |
| 模板（含近义改写） | nemotron3_lc_agent_dss_20260921 | 12 | 223,232 | 纯文本 119,111、Agentic 104,121 |
| 固定 prompt | t2i_user_upsample_only_kimi_k3 | 2 | 212,465 | Agentic 212,465 |
| 模板（含近义改写） | cosmos35_aoi | 4 | 207,581 | VQA 207,581 |
| 模板（含近义改写） | multiview_reasoning_thinking_direct_k3 | 2 | 206,854 | Agentic 206,854 |
| 固定 prompt | cosmos3_track3d | 1 | 197,320 | VQA 197,320 |
| 模板（含近义改写） | cosmos35_erqa | 11 | 197,198 | VQA 197,198 |
| 模板（含近义改写） | robotics_next_subtask | 8 | 194,918 | Agentic 194,918 |
| 固定 prompt | spatial_g3d | 2 | 190,920 | VQA 190,920 |
| 固定 prompt | cosmos_reason2_natural_terms_20260708_v2 | 8 | 189,667 | 视觉推理 160,096、VQA 29,571 |
| 模板（含近义改写） | multiview_prompt_upsampling_20261201 | 12 | 186,358 | Agentic 186,358 |
| 模板（含近义改写） | multiview_reasoning | 6 | 183,127 | Agentic 183,127 |
| 固定 prompt | cosmos_reason2_natural_terms_20260708_v1 | 7 | 179,566 | 视觉推理 149,995、VQA 29,571 |
| 固定 prompt | nemotron_cascade3_bycat_staging | 2 | 157,540 | Agentic 157,540 |
| 模板（含近义改写） | visual_action_critic | 2 | 153,596 | Agentic 153,596 |
| 固定 prompt | kimi_distill_posttrain_verifiable | 9 | 148,804 | VQA 102,043、视觉推理 46,761 |
| Caption 回答大量重复 | cosmos3_video | 1 | 127,813 | Caption 127,813 |
| 模板（含近义改写） | cosmos35_camera_motion | 3 | 120,480 | 视觉推理 100,000、VQA 20,480 |
| 模板（含近义改写） | multiview_reasoning_instruct | 2 | 118,653 | Agentic 118,653 |
| 模板（含近义改写） | avp_hl_v0126_raw_matched_exploded114516_visualizer_20260814_v1 | 1 | 114,516 | VQA 114,516 |
| 固定 prompt | multi_reference_native_upsample | 7 | 114,034 | Agentic 114,034 |
| 模板（含近义改写） | avp_hl_v0126_raw_matched_visualizer_20260813_v1 | 1 | 112,640 | VQA 112,640 |
| 模板（含近义改写） | tal_stem | 3 | 100,142 | OCR 100,142 |
| 有限模板池 | agentic_text_sft_20260922 | 1 | 96,968 | Agentic 96,968 |
| 固定 prompt | t2i_user_iterative_kimi_k3 | 2 | 92,923 | Agentic 92,923 |
| 固定 prompt | mads_temporal_distill | 3 | 87,349 | 视觉推理 87,349 |
| 固定 prompt | blender_video_to_3d | 4 | 83,070 | Agentic 83,070 |
| 固定 prompt | avp_hl_v0126_raw_matched_candidate_only78848_visualizer_20260814_v1 | 1 | 78,848 | VQA 78,848 |
| 模板（含近义改写） | agentic_robotics_dsh_solve | 8 | 71,180 | Agentic 71,180 |
| 模板（含近义改写） | aa3d_prod_v2_0_4 | 1 | 65,939 | Agentic 65,939 |
| 模板（含近义改写） | agenttraj_kimi_image_editing | 1 | 60,783 | Agentic 60,783 |
| 固定 prompt | cosmos3_action_understanding | 1 | 54,721 | VQA 54,721 |
| 有限模板池 | multiview_reasoning_thinking_direct_k3 | 1 | 53,886 | Agentic 53,886 |
| 固定 prompt | spatial_intelligence | 2 | 51,221 | VQA 51,221 |
| 模板（含近义改写） | blender_video_to_3d | 2 | 46,971 | Agentic 46,971 |
| 模板（含近义改写） | jussilva_blender_agentic_cap186 | 1 | 43,563 | Agentic 43,563 |
| 模板（含近义改写） | cosmos35_vsi_video | 5 | 43,544 | VQA 43,544 |
| 模板（含近义改写） | s12_agentic_s2v2 | 8 | 41,889 | Agentic 41,889 |
| 固定 prompt | ypang_vsearch_agentic_kimi | 4 | 37,771 | Agentic 37,771 |
| 模板（含近义改写） | agentic_text_sft_20260922 | 2 | 35,089 | Agentic 35,089 |
| 模板（含近义改写） | aa3d_prod_v1_2_2_train | 1 | 30,320 | Agentic 30,320 |
| 模板（含近义改写） | s12_agentic_s2v3 | 2 | 28,987 | Agentic 28,987 |
| 模板（含近义改写） | autohue_human_v1 | 4 | 27,128 | VQA 13,564、视觉推理 13,564 |
| 固定 prompt | s12_agentic_s2v2 | 4 | 20,743 | Agentic 20,743 |
| 固定 prompt | cosmos_reason2_av11_ready_repairs_20260714_v1 | 3 | 20,730 | 视觉推理 20,480、VQA 250 |
| 模板（含近义改写） | mmsivsi_v1_extension | 1 | 20,611 | VQA 20,611 |
| 模板（含近义改写） | forensicrepair_extended_20000_clean_option2_collection_20260818_v1 | 1 | 20,000 | VQA 20,000 |
| 有限模板池 | nemotron3_lc_agent_dss_20260921 | 2 | 18,236 | Agentic 18,236 |
| 模板（含近义改写） | cosmos35_mmsi_v3 | 6 | 17,925 | VQA 17,925 |
| 固定 prompt | nemotron_3p5_sft | 3 | 15,599 | Agentic 15,599 |
| 模板（含近义改写） | av11r69n3p_12_forensic_c7270_20260727_v1 | 2 | 14,540 | VQA 14,540 |
| 固定 prompt | cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | 1 | 10,240 | 视觉推理 10,240 |
| 固定 prompt | cosmos_reason2_av11_reasoning_d2_20260718_v1 | 1 | 10,240 | 视觉推理 10,240 |
| 固定 prompt | cosmos_reason2_av11_collision_r1_20260720_v1 | 1 | 10,240 | VQA 10,240 |
| 固定 prompt | cosmos_reason2_natural_terms_cotmetar1_20260713_v1 | 1 | 10,240 | 视觉推理 10,240 |
| 模板（含近义改写） | av_forensic_repair_sys2usr_20260804_v1 | 1 | 7,270 | VQA 7,270 |
| 模板（含近义改写） | av_forensic_repair_sys2usr_singleturn_20260806_v1 | 1 | 7,270 | VQA 7,270 |
| 有限模板池 | kimi_distill_posttrain_verifiable | 1 | 6,675 | VQA 6,675 |
| 模板（含近义改写） | cosmos_reason2_natural_terms_20260708_v1 | 2 | 6,337 | 视觉推理 6,337 |
| 模板（含近义改写） | agentic_robotics_stirrup | 2 | 6,232 | Agentic 6,232 |
| 模板（含近义改写） | cosmos_reason2_av11_common_sense_repair_20260716_v1 | 1 | 5,710 | 视觉推理 5,710 |
| 固定 prompt | s12_agentic_s2v3 | 1 | 2,174 | Agentic 2,174 |
| 模板（含近义改写） | cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | 2 | 2,010 | 视觉推理 2,010 |
| 模板（含近义改写） | cosmos_reason2_av11_ready_repairs_20260714_v1 | 2 | 2,010 | 视觉推理 2,010 |
| 模板（含近义改写） | nemotron_cascade3 | 1 | 1,796 | Agentic 1,796 |
| 固定 prompt | cosmos35_mmsi_v3 | 1 | 639 | VQA 639 |
| 模板（含近义改写） | aa3d_prod_v1_2_2_validation | 1 | 329 | Agentic 329 |
| 固定 prompt | ypang_vsearch_trial | 1 | 140 | Agentic 140 |

#### Caption 模板核验记录

全库 Caption 类数据集逐个抽首尾 fragment 各 12 条第一轮回答：去重后占比 ≤ 0.5 或同一条回答占 ≥ 25% 算「回答大量重复」；回答里 4-gram 在至少 1/8 样本中重复出现的比例 ≥ 0.5 算「回答套模板」。

| dataset_name | data_collection | 4-gram 重复率 | 去重占比 | 最多重复 | 结论 | 说明 | conversation 数 |
|---|---|---|---|---|---|---|---|
| mimicgen_temporal_localization_dataset-mimicgen_temporal_localization_webdataset_20260126 | cosmos_reason2 | 0.98 | 0.25 | 0.33 | 回答大量重复 |  | 3,644 |
| tl_nexar_20250708_5min | cosmos_reason2 | 0.95 | 0.12 | 0.75 | 回答大量重复 |  | 240,070 |
| tl_nexar_20250708_5min-reformat | cosmos_reason2 | 0.95 | 0.12 | 0.75 | 回答大量重复 |  | 240,070 |
| metropolis_its_TL_20251119 | cosmos_reason2 | 0.94 | 0.12 | 0.62 | 回答大量重复 |  | 1,466 |
| shot2story_134k | cosmos3_video | 0.51 | 0.54 | 0.50 | 回答大量重复 | 全量扫描：90,862 / 127,813 条（71%）回答是占位文本 “Placeholder for visual caption.” | 127,813 |
| tl_agibot_fisheye_20250630 | cosmos_reason2 | 0.41 | 0.83 | 0.12 | 保留 |  | 157,726 |
| tl_agibot_fisheye_20250630-reformat | cosmos_reason2 | 0.41 | 0.83 | 0.12 | 保留 |  | 157,726 |
| mecka_dense_caption_20260413 | cosmos3_video | 0.33 | 1.00 | 0.04 | 保留 |  | 10,074 |
| mecka_dense_caption_20260903 | cosmos3_video | 0.30 | 1.00 | 0.04 | 保留 |  | 41,240 |
| tl_yt_cctv_warehouse_20250724 | cosmos_reason2 | 0.24 | 1.00 | 0.04 | 保留 |  | 334 |
| tl_yt_cctv_warehouse_20250724-reformat | cosmos_reason2 | 0.24 | 1.00 | 0.04 | 保留 |  | 334 |
| tl_activitynet_20250630_thres_2-reformat | cosmos_reason2 | 0.23 | 1.00 | 0.04 | 保留 |  | 18,560 |
| tl_distill_2dvlm_recaption_20251121_thres_2-reformat_qwen35_judge_best_thres_5 | qwen35_distill_posttrain | 0.21 | 1.00 | 0.04 | 保留 |  | 22,670 |
| tl_activitynet_20250630 | cosmos_reason2 | 0.21 | 1.00 | 0.04 | 保留 |  | 19,180 |
| tl_youcook2_20250716_5min | cosmos_reason2 | 0.21 | 1.00 | 0.04 | 保留 |  | 604 |
| tl_youcook2_20250716_5min-reformat | cosmos_reason2 | 0.21 | 1.00 | 0.04 | 保留 |  | 604 |
| tl_distill_2dvlm_recaption_20250627_thres_2-reformat_qwen35_judge_best_thres_5 | qwen35_distill_posttrain | 0.20 | 1.00 | 0.04 | 保留 |  | 17,758 |
| av_reasoning_localization_20250627 | cosmos_reason2 | 0.20 | 1.00 | 0.04 | 保留 |  | 11,120 |
| av_reasoning_localization_20250627-reformat | cosmos_reason2 | 0.20 | 1.00 | 0.04 | 保留 |  | 11,120 |
| tl_plm_sav_20250714_5min | cosmos_reason2 | 0.19 | 1.00 | 0.04 | 保留 |  | 39,125 |
| tl_plm_sav_20250714_5min-reformat | cosmos_reason2 | 0.19 | 1.00 | 0.04 | 保留 |  | 39,125 |
| av_caption-human_annotated_20260128 | cosmos_reason2 | 0.19 | 1.00 | 0.04 | 保留 |  | 10,213 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v1 | cosmos_reason2_natural_terms_20260708_v1 | 0.18 | 1.00 | 0.04 | 保留 |  | 10,213 |
| vistext | nemotron_nano_v2_vl_sft | 0.17 | 0.79 | 0.08 | 保留 |  | 9,969 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_caption_human_claimrepair_semantic_audit_20260714_r3 | cosmos_reason2_av11_caption_human_r3_20260715_v1 | 0.17 | 1.00 | 0.04 | 保留 |  | 10,210 |
| seed21pro_20260720_caption_489k_temporal_dense_v1 | cosmos3_video | 0.16 | 1.00 | 0.04 | 保留 |  | 489,148 |
| tl_2dvlm_20250627-reformat | cosmos_reason2 | 0.16 | 1.00 | 0.04 | 保留 |  | 34,671 |
| tl_2dvlm_20251121 | cosmos_reason2 | 0.16 | 1.00 | 0.04 | 保留 |  | 45,730 |
| tl_2dvlm_20251121-reformat | cosmos_reason2 | 0.16 | 1.00 | 0.04 | 保留 |  | 45,730 |
| tl_2dvlm_20250627 | cosmos_reason2 | 0.14 | 1.00 | 0.04 | 保留 |  | 34,671 |
| cosmos3_vfm_video_captioning_talkinghead | cosmos3_vfm_video_captioning | 0.12 | 1.00 | 0.04 | 保留 |  | 9,992 |
| tl_distill_plm_sav_20250714_5min-reformat_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.12 | 1.00 | 0.04 | 保留 |  | 33,736 |
| cosmos3_vfm_video_captioning_talkshow | cosmos3_vfm_video_captioning | 0.12 | 1.00 | 0.04 | 保留 |  | 10,000 |
| av_caption_golden_v52_v0 | reasoner_capabilities | 0.11 | 1.00 | 0.04 | 保留 |  | 47,815 |
| cosmos3_vfm_video_captioning_news | cosmos3_vfm_video_captioning | 0.10 | 1.00 | 0.04 | 保留 |  | 9,999 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2 | cosmos_reason2_natural_terms_20260708_v2 | 0.10 | 1.00 | 0.08 | 保留 |  | 10,205 |
| cosmos3_vfm_video_captioning_drone | cosmos3_vfm_video_captioning | 0.10 | 1.00 | 0.04 | 保留 |  | 10,000 |
| critic-ma2_bimanual_yam-atomic-desc | visual_critic | 0.10 | 1.00 | 0.04 | 保留 |  | 185,476 |
| cosmos3_vfm_video_captioning_animation | cosmos3_vfm_video_captioning | 0.10 | 1.00 | 0.04 | 保留 |  | 24 |
| cosmos3_vfm_video_captioning_driving | cosmos3_vfm_video_captioning | 0.09 | 1.00 | 0.04 | 保留 |  | 10,000 |
| cosmos3_vfm_video_captioning_fashion | cosmos3_vfm_video_captioning | 0.09 | 1.00 | 0.04 | 保留 |  | 9,959 |
| mecka_dense_cap_tg_activity_v5_20261020 | cosmos3_video | 0.09 | 1.00 | 0.04 | 保留 |  | 40,869 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | cosmos_reason2_natural_terms_20260708_v2 | 0.09 | 1.00 | 0.04 | 保留 |  | 12,249 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | cosmos_reason2_natural_terms_20260708_v2 | 0.09 | 1.00 | 0.04 | 保留 |  | 12,249 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | cosmos_reason2_natural_terms_20260708_v2 | 0.09 | 1.00 | 0.04 | 保留 |  | 12,249 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | cosmos_reason2_natural_terms_20260708_v2 | 0.09 | 1.00 | 0.04 | 保留 |  | 12,249 |
| cosmos3_vfm_video_captioning_tvdrama | cosmos3_vfm_video_captioning | 0.09 | 1.00 | 0.04 | 保留 |  | 9,981 |
| cosmos3_vfm_video_captioning_food | cosmos3_vfm_video_captioning | 0.09 | 1.00 | 0.04 | 保留 |  | 9,989 |
| cosmos3_vfm_video_captioning_egocentric | cosmos3_vfm_video_captioning | 0.09 | 1.00 | 0.04 | 保留 |  | 9,999 |
| cosmos3_vfm_video_captioning_nature | cosmos3_vfm_video_captioning | 0.09 | 1.00 | 0.04 | 保留 |  | 10,000 |
| av_caption-reason1_sft_20260128 | cosmos_reason2 | 0.08 | 1.00 | 0.04 | 保留 |  | 12,249 |
| cosmos3_vfm_video_captioning_city | cosmos3_vfm_video_captioning | 0.08 | 1.00 | 0.04 | 保留 |  | 10,000 |
| cosmos3_vfm_video_captioning_digital | cosmos3_vfm_video_captioning | 0.08 | 1.00 | 0.04 | 保留 |  | 36 |
| av11_full_natural3p_forensic_nosys_sft_20260728_v1_visualizer_20260804_v2 | cosmos_reason2 | 0.08 | 1.00 | 0.04 | 保留 |  | 231,160 |
| av11_full_natural3p_forensic_nosys_sft_20260728_v1 | cosmos_reason2 | 0.08 | 1.00 | 0.04 | 保留 |  | 230,499 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | cosmos_reason2_natural_terms_20260708_v2 | 0.08 | 1.00 | 0.04 | 保留 |  | 10,205 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | cosmos_reason2_natural_terms_20260708_v2 | 0.08 | 1.00 | 0.04 | 保留 |  | 10,205 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | cosmos_reason2_natural_terms_20260708_v2 | 0.08 | 1.00 | 0.04 | 保留 |  | 10,205 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | cosmos_reason2_natural_terms_20260708_v2 | 0.08 | 1.00 | 0.04 | 保留 |  | 10,205 |
| cosmos3_vfm_video_captioning_review | cosmos3_vfm_video_captioning | 0.08 | 1.00 | 0.04 | 保留 |  | 9,990 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v1 | cosmos_reason2_natural_terms_20260708_v1 | 0.08 | 1.00 | 0.04 | 保留 |  | 12,249 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2 | cosmos_reason2_natural_terms_20260708_v2 | 0.08 | 1.00 | 0.04 | 保留 |  | 12,249 |
| vidln_cc | nemotron_nano_v2_vl_sft | 0.08 | 1.00 | 0.04 | 保留 |  | 375 |
| cosmos3_vfm_video_captioning_travel | cosmos3_vfm_video_captioning | 0.08 | 1.00 | 0.04 | 保留 |  | 9,999 |
| cosmos3_vfm_video_captioning_home | cosmos3_vfm_video_captioning | 0.08 | 1.00 | 0.04 | 保留 |  | 9,996 |
| cosmos3_vfm_video_captioning_person | cosmos3_vfm_video_captioning | 0.08 | 1.00 | 0.04 | 保留 |  | 9,958 |
| cosmos3_vfm_video_captioning_pattern | cosmos3_vfm_video_captioning | 0.07 | 1.00 | 0.04 | 保留 |  | 79 |
| cosmos3_vfm_video_captioning_cooking | cosmos3_vfm_video_captioning | 0.07 | 1.00 | 0.04 | 保留 |  | 9,998 |
| cosmos3_vfm_video_captioning_movie | cosmos3_vfm_video_captioning | 0.07 | 1.00 | 0.04 | 保留 |  | 9,982 |
| cosmos3_vfm_video_captioning_howto | cosmos3_vfm_video_captioning | 0.07 | 1.00 | 0.04 | 保留 |  | 9,997 |
| cosmos3_vfm_video_captioning_sports | cosmos3_vfm_video_captioning | 0.07 | 1.00 | 0.04 | 保留 |  | 9,992 |
| structured_video_captioning | cosmos3_vfm | 0.07 | 1.00 | 0.04 | 保留 |  | 209,978 |
| cosmos3_vfm_video_captioning_animal | cosmos3_vfm_video_captioning | 0.07 | 1.00 | 0.04 | 保留 |  | 9,995 |
| cosmos3_vfm_video_captioning_pets | cosmos3_vfm_video_captioning | 0.07 | 1.00 | 0.04 | 保留 |  | 9,997 |
| describe_anything_judged_strict_20261006 | cosmos_reason2 | 0.06 | 1.00 | 0.04 | 保留 |  | 65,664 |
| tl_distill_youcook2_20250716_5min-reformat_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.06 | 1.00 | 0.04 | 保留 |  | 575 |
| tl_2dvlm_recaption_20251121 | cosmos_reason2 | 0.06 | 1.00 | 0.04 | 保留 |  | 24,179 |
| tl_2dvlm_recaption_20251121_thres_2-reformat | cosmos_reason2 | 0.06 | 1.00 | 0.04 | 保留 |  | 23,968 |
| tl_2dvlm_recaption_20250627 | cosmos_reason2 | 0.06 | 1.00 | 0.04 | 保留 |  | 19,002 |
| tl_2dvlm_recaption_20250627_thres_2-reformat | cosmos_reason2 | 0.06 | 1.00 | 0.04 | 保留 |  | 18,822 |
| seed21pro_20260720_caption_489k | cosmos3_video | 0.05 | 1.00 | 0.04 | 保留 |  | 489,148 |
| describe-anything-dataset | cosmos_reason2 | 0.05 | 1.00 | 0.04 | 保留 |  | 177,926 |
| describe-anything-dataset-reformat | cosmos_reason2 | 0.05 | 1.00 | 0.04 | 保留 |  | 177,926 |
| tl_distill_yt_cctv_warehouse_20250724-reformat_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.05 | 1.00 | 0.04 | 保留 |  | 309 |
| tl_distill_activitynet_20250630_thres_2-reformat_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.04 | 1.00 | 0.04 | 保留 |  | 17,399 |
| critic-vi_failback_failures-atomic-desc | visual_critic | 0.04 | 1.00 | 0.04 | 保留 |  | 97,791 |
| tl_distill_2dvlm_20251121-reformat_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.04 | 1.00 | 0.04 | 保留 |  | 42,389 |
| tl_distill_2dvlm_20250627-reformat_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.04 | 1.00 | 0.04 | 保留 |  | 32,106 |
| describe-anything_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.04 | 1.00 | 0.04 | 保留 |  | 132,999 |
| pixmo-cap_94k | valley_stage2 | 0.04 | 1.00 | 0.04 | 保留 |  | 59,138 |
| cosmos3_vfm_video_captioning_game | cosmos3_vfm_video_captioning | 0.04 | 1.00 | 0.12 | 保留 |  | 8 |
| critic-droid_success-atomic-desc | visual_critic | 0.03 | 1.00 | 0.04 | 保留 |  | 189,128 |
| Image Captioning 1M (df_v1) | nemotron_nano_v2_vl_sft | 0.03 | 1.00 | 0.04 | 保留 |  | 24,998 |
| critic-vi_failback_correct-atomic-desc | visual_critic | 0.03 | 1.00 | 0.04 | 保留 |  | 93,491 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.03 | 1.00 | 0.04 | 保留 |  | 11,241 |
| cosmos3_vfm_video_captioning_cartoon | cosmos3_vfm_video_captioning | 0.03 | 1.00 | 0.14 | 保留 |  | 7 |
| critic-mecka_v0-atomic-desc | visual_critic | 0.03 | 1.00 | 0.04 | 保留 |  | 372,787 |
| image_textualization_26k | valley_stage2 | 0.03 | 1.00 | 0.04 | 保留 |  | 26,984 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.03 | 1.00 | 0.04 | 保留 |  | 9,481 |
| localized_narratives | valley_stage2 | 0.03 | 1.00 | 0.04 | 保留 |  | 199,819 |
| critic-vi_failback_regress-atomic-desc | visual_critic | 0.02 | 1.00 | 0.04 | 保留 |  | 88,920 |
| coco_67k | valley_stage1p5 | 0.02 | 1.00 | 0.04 | 保留 |  | 67,764 |
| image_captioning_1m_df_v1_rinse_qwen3p6_test | nemotron_nano_v2_vl_sft | 0.02 | 1.00 | 0.04 | 保留 |  | 500 |
| laion_gpt4v | valley_stage2 | 0.01 | 1.00 | 0.04 | 保留 |  | 9,294 |
| lvis_150k | valley_stage1p5 | 0.01 | 1.00 | 0.04 | 保留 |  | 150,436 |
| DenseFusion_47k | valley_stage1p5 | 0.01 | 1.00 | 0.04 | 保留 |  | 47,358 |
| Describe_Anything_20k | valley_stage2 | 0.01 | 1.00 | 0.04 | 保留 |  | 20,465 |
| miradata | cosmos3_video | 0.01 | 1.00 | 0.04 | 保留 |  | 196,864 |
| understanding-copatop100_20250219_1280x720_10fps | cosmos_reason2 | 0.01 | 1.00 | 0.04 | 保留 |  | 2,545 |
| sharegpt4o_302k | valley_stage1p5 | 0.01 | 1.00 | 0.04 | 保留 |  | 156,556 |
| lvis_43k | valley_stage2 | 0.01 | 1.00 | 0.04 | 保留 |  | 43,657 |
| understanding-copaHop2PerSeg_20250219_1280x720_10fps_thres_2-reformat_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 0.01 | 1.00 | 0.04 | 保留 |  | 8,659 |
| Describe_Anything_318k | valley_stage1p5 | 0.01 | 1.00 | 0.04 | 保留 |  | 317,287 |
| coco_18k | valley_stage2 | 0.01 | 1.00 | 0.04 | 保留 |  | 18,178 |
| wildvision | valley_stage2 | 0.01 | 0.96 | 0.08 | 保留 |  | 308 |
| Vendor_VQA_and_Image_Caption_H1_2024_Scale_AI | nemotron_nano_v2_vl_sft | 0.00 | 1.00 | 0.04 | 保留 |  | 14,872 |
| pixmo-cap | nemotron_nano_v2_vl_sft | 0.00 | 1.00 | 0.04 | 保留 |  | 706,141 |
| commercial_wit_1_8m | nemotron_nano_v2_vl_sft | 0.00 | 1.00 | 0.04 | 保留 |  | 538,951 |
| pixmo-cap_326k | valley_stage1p5 | 0.00 | 1.00 | 0.04 | 保留 |  | 216,444 |
| textcaps_commercial | nemotron_nano_v2_vl_sft | 0.00 | 1.00 | 0.04 | 保留 |  | 109,765 |
| textvqa_commercial | nemotron_nano_v2_vl_sft | 0.00 | 0.88 | 0.08 | 保留 |  | 34,602 |
| sharegpt4o_56k | valley_stage2 | 0.00 | 1.00 | 0.04 | 保留 |  | 31,965 |
| nv_metropolis_textcaps | nemotron_nano_v2_vl_sft | 0.00 | 1.00 | 0.04 | 保留 |  | 21,953 |
| understanding-copaHop2PerSeg_20250219_1280x720_10fps | cosmos_reason2 | 0.00 | 1.00 | 0.04 | 保留 |  | 9,168 |
| understanding-copaHop2PerSeg_20250219_1280x720_10fps_thres_2-reformat | cosmos_reason2 | 0.00 | 1.00 | 0.04 | 保留 |  | 9,047 |
| textcaps_8k | valley_stage2 | 0.00 | 1.00 | 0.04 | 保留 |  | 8,008 |
| vatex_cc | nemotron_nano_v2_vl_sft | 0.00 | 1.00 | 0.04 | 保留 |  | 2,880 |
| youcook2_cc | nemotron_nano_v2_vl_sft | 0.00 | 1.00 | 0.04 | 保留 |  | 36 |

#### Prompt 模板池核验记录

按问题判断的数据集中没有被「固定 prompt」「模板（含近义改写）」命中、但抽样 200 条问题里重复率 ≥ 15% 的数据集。重复率 = 落在出现 ≥ 2 次的问题上的样本占比（数字归一化后比较）；≥ 30% 排除。

| dataset_name | data_collection | 类型 | 抽样数 | 不同问题数 | 重复率 | 结论 | 最常见问题 | conversation 数 |
|---|---|---|---|---|---|---|---|---|
| nemotron_cascade3 | nemotron_cascade3 | Agentic | 200 | 123 | 0.47 | 排除 | since the v#.# tag, downstream table renderers that pin our vendored go text-seg ×8 | 11,973,862 |
| molparser_7m_pretrain_synthetic_7m | molparser_7m | OCR | 200 | 28 | 1.00 | 排除 | convert this molecule diagram into the exact extended-smiles sequence. output on ×13 | 7,720,468 |
| pb1217_mlcqa | perceptionbench_1217 | VQA | 200 | 52 | 0.83 | 排除 | which state has the worst ratio (most patients per doctor)? ×10 | 3,520,000 |
| code_render_synth_formula_v3_en | hao_synth_table_formula_chart_fix_0611 | VQA | 200 | 51 | 0.94 | 排除 | for formula (#), write the limit in the image in latex. ×10 | 2,201,299 |
| nemotron_cascade3_chat | nemotron_cascade3_bycat_staging | Agentic | 200 | 121 | 0.50 | 排除 | what are the mashromms that cause halucinaion? ×5 | 1,793,863 |
| open_images_det2nlp_1 | nemotron_nano_v2_vl_sft | VQA | 200 | 20 | 1.00 | 排除 | what do you see in the box at <box>[#, #, #, #]</box>? ×15 | 1,664,533 |
| open_images_det2nlp_1_qwen3_vl_format | cosmos3_2d_grounding | Grounding | 200 | 20 | 1.00 | 排除 | describe the object situated at [#, #, #, #]. ×16 | 1,664,533 |
| open_images_det2nlp_1_qwen3_vl_format_rinsed | cosmos3_2d_grounding | Grounding | 200 | 20 | 1.00 | 排除 | what can be found at the position [#, #, #, #]? ×13 | 1,664,533 |
| open_images_det2nlp_1_qwen3_vl_format_rinsed_v5 | cosmos3_2d_grounding | Grounding | 200 | 20 | 1.00 | 排除 | what can be found at the position [#, #, #, #]? ×13 | 1,664,533 |
| DocStruct_1M | valley_stage2 | VQA | 200 | 135 | 0.40 | 排除 | what dose the picture say? ×9 | 1,253,944 |
| llava_1M | valley_stage1p5 | VQA | 200 | 131 | 0.44 | 排除 | describe the image concisely. ×15 | 1,159,968 |
| reasoning_robovqa_20251119-reformat | cosmos_reason2 | 视觉推理 | 200 | 139 | 0.35 | 排除 | what is a possible next action for the agent? ×21 | 919,767 |
| reasoning_robovqa_20251119_distill_qwen3p5_direct_v0 | cosmos_reason2 | 视觉推理 | 200 | 140 | 0.35 | 排除 | what is likely to happen next? ×22 | 919,765 |
| nemotron_cascade_2_sft_mr14320_v2_instruction_following | nemotron_cascade_2_sft | 纯文本 | 200 | 144 | 0.42 | 排除 | are you davinci-#? ×6 | 811,938 |
| ChartVerse_SFT_603k_short | hao_synth_table_formula_chart_fix_0611 | VQA | 200 | 150 | 0.50 | 排除 | what is the smallest spread of habitat percentages across the five habitat types ×2 | 605,967 |
| onevision_1M | valley_stage1p5 | VQA | 200 | 134 | 0.39 | 排除 | 图中写了什么？请直接使用图中出现的文字回答，不用考虑上下文，只回答图中出现的文字。 ×51 | 556,137 |
| code_render_synth_table_parse_v1 | hao_synth_table_formula_chart_fix_0611 | OCR | 200 | 49 | 0.99 | 排除 | convert the picture's table into a complete html table. ×8 | 476,514 |
| code_render_synth_formula_parse_v1 | hao_synth_table_formula_chart_fix_0611 | OCR | 200 | 49 | 0.98 | 排除 | output latex for the whole image: headings, text, and equations. ×12 | 476,466 |
| v3det_detection_20260212 | cosmos3_2d_grounding | Grounding | 100 | 54 | 0.56 | 排除 | which object is in the image?. ×18 | 432,011 |
| cambrians_vript_long | cosmos3_video | VQA | 100 | 30 | 0.98 | 排除 | please examine the video and describe the scene in a detailed and contextual man ×6 | 400,040 |
| nvpdftex_translated_zh_augmented_0828_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | OCR | 200 | 58 | 0.96 | 排除 | 按阅读顺序将此文档转写为包含 latex 公式与 html 表格的 mathpix markdown。 ×10 | 364,277 |
| ureader_470k | valley_stage2 | VQA | 200 | 104 | 0.56 | 排除 | give some essential details in this illustration. ×15 | 300,334 |
| onevision_877k | valley_stage2 | VQA | 200 | 20 | 0.94 | 排除 | 图中写了什么？请直接使用图中出现的文字回答，不用考虑上下文，只回答图中出现的文字。 ×165 | 295,018 |
| Pure-text_8M_mm | valley_stage1p5 | VQA | 200 | 129 | 0.41 | 排除 | 请逐段从上到下、从左到右对这张图片进行ocr。输出文本时不要插入换行符。如果图片中的换行符将一个词拆分了，请使用空格代替。 ×53 | 292,031 |
| nemotron_3p5_sft_mr14320_v2_super_35_instruction_following_for_response_length_reasoning_off_duplicate_c7d456d0 | nemotron_3p5_sft | 纯文本 | 200 | 57 | 0.95 | 排除 | what is position in will leaving the wife your shares ×12 | 271,110 |
| molmo_tracks_visual_prompt_v1 | reasoner_capabilities | 视觉推理 | 200 | 117 | 0.50 | 排除 | one dot has been drawn on this frame. give its color and location as json: {"col ×14 | 256,142 |
| olmOCR-mix-0225-documents | valley_stage2 | OCR | 200 | 20 | 1.00 | 排除 | list all the words visible in this document image. ×15 | 227,894 |
| synthdog_1M-part0-reinse | valley_stage1p5 | OCR | 200 | 124 | 0.52 | 排除 | transcribe the text visible in the image. ×15 | 225,244 |
| synthdog_1M-part3-reinse | valley_stage1p5 | OCR | 200 | 121 | 0.53 | 排除 | transcribe the text visible in the image. ×20 | 225,080 |
| cambrians_k400_targz | cosmos3_video | VQA | 100 | 21 | 0.98 | 排除 | what is happening in the video scene? ×11 | 221,966 |
| zhwiki_v5_augmented_0828 | nemotron_nano_v2_vl_sft | OCR | 100 | 20 | 1.00 | 排除 | can you extract all visible text from the document here in reading order and out ×8 | 200,000 |
| eswiki_v5_0828_0611_kimi_thinking_20261012 | kimi_distill_pretrain | OCR | 200 | 20 | 0.99 | 排除 | convierta el texto de esta imagen en un documento legible en formato mathpix mar ×18 | 199,310 |
| zhwiki_v5_0828_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | OCR | 100 | 20 | 0.99 | 排除 | can you read the text from this document in reading order? output the text in ma ×8 | 198,504 |
| zhwiki_v5_0828_0611_kimi_thinking_20261012 | kimi_distill_pretrain | OCR | 200 | 20 | 1.00 | 排除 | convert the text in this image into a readable document in mathpix markdown form ×17 | 198,484 |
| jawiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | OCR | 100 | 20 | 1.00 | 排除 | この文書のテキストを読書順に読み取れますか？ テキストは markdown 形式で出力し、表を html として抽出してください。 ×11 | 195,385 |
| DocStruct_2M-part0-reinse | valley_stage1p5 | OCR | 200 | 136 | 0.38 | 排除 | extract the data from the bar chart and present it as a markdown table. ×18 | 187,672 |
| DocStruct_2M-part4-reinse | valley_stage1p5 | OCR | 200 | 147 | 0.36 | 排除 | extract the data from the bar chart and present it as a markdown table. ×23 | 187,068 |
| websight_181k | valley_stage2 | 纯文本 | 200 | 23 | 0.99 | 排除 | implement the website design from the image into a working html webpage. ×18 | 181,440 |
| tinychart_353k | valley_stage2 | VQA | 200 | 128 | 0.40 | 排除 | generate underlying data table of the chart. ×64 | 181,256 |
| reasoning_video_critique_20250602 | cosmos_reason2 | 视觉推理 | 200 | 17 | 1.00 | 排除 | does the video contain any anomalies or artifacts associated with ai generation? ×12 | 178,823 |
| plm_coin | cosmos3_video | VQA | 200 | 148 | 0.42 | 排除 | what is the action shown? ×21 | 177,959 |
| vision_flan_260k | valley_stage2 | VQA | 200 | 151 | 0.30 | 排除 | what is the title of the book shown in the image? ×8 | 149,165 |
| spacer_151k | cosmos3_video | VQA | 200 | 115 | 0.65 | 排除 | offer a detailed interpretation of the video's message and imagery. ×7 | 121,217 |
| coco_colors | valley_stage2 | VQA | 200 | 85 | 0.62 | 排除 | describe the objects in this image and their specific colors. ×105 | 118,032 |
| physgame_20251119 | cosmos_reason2 | VQA | 200 | 108 | 0.54 | 排除 | what in-game action caused the glitch? ×12 | 97,705 |
| nemotron_rl_conversational_tool_use_pivot_v1_sft | agentic_text_sft_20260922 | Agentic | 200 | 147 | 0.47 | 排除 | hello, i'm a connoisseur member and i'm reaching out about the upcoming retinol  ×4 | 96,968 |
| molparser_7m_sft_real | molparser_7m | OCR | 100 | 28 | 0.97 | 排除 | transcribe this structure image into precise extended-smiles. no explanation. ×7 | 91,166 |
| llava_video_178k_0_30_s_youtube_v0_1_cap_processed | cosmos3_video | VQA | 100 | 19 | 0.99 | 排除 | dissect the video's content, explaining each element thoroughly. ×9 | 72,971 |
| chartqa | nemotron_nano_v2_vl_sft | VQA | 100 | 61 | 0.49 | 排除 | transform the chart's core data into a csv file. ×9 | 60,438 |
| som_llava_visual_prompt_v1 | reasoner_capabilities | 视觉推理 | 200 | 60 | 0.77 | 排除 | looking at tag #, what is it marking? ×24 | 54,529 |
| multiview_reasoning_thinking_direct_k3_mmsivsi_v1 | multiview_reasoning_thinking_direct_k3 | Agentic | 200 | 109 | 0.50 | 排除 | the two images show the same scene from two viewpoints. compared with the first  ×20 | 53,886 |
| alfredplpl_45k | valley_stage1p5 | VQA | 100 | 80 | 0.31 | 排除 | describe the visual content and artistic style of the painting shown in the imag ×8 | 45,382 |
| chartqa_qwen_adlr_cot_v2_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 视觉推理 | 100 | 60 | 0.49 | 排除 | convert the essential information from the graph into a csv format. ×7 | 42,256 |
| chartqa_qwen_adlr_cot_v2_0611_kimi_thinking_20261012 | kimi_distill_pretrain | 视觉推理 | 200 | 112 | 0.49 | 排除 | reformat the main statistics from the chart into a csv file. ×16 | 42,245 |
| cambrians_textvr_rinse_qwen3p6_27b_v1 | cosmos3_video | VQA | 100 | 47 | 0.58 | 排除 | write a detailed caption for this video. ×39 | 39,648 |
| clevr-cogent-r1_37k | valley_stage2 | VQA | 100 | 75 | 0.30 | 排除 | how many objects are visible in the image? ×20 | 37,480 |
| Pixmo-count_pointing_locate_anything | cosmos3_2d_grounding | Grounding | 100 | 24 | 0.81 | 排除 | point to: people. ×69 | 34,295 |
| Pixmo-count_pointing_locate_anything_rinsed_v4 | cosmos3_2d_grounding | Grounding | 100 | 45 | 0.71 | 排除 | point to: people. output the point coordinates in json format, e.g. [{"point_#d" ×12 | 34,295 |
| Pixmo-count_pointing_locate_anything_rinsed_v5 | cosmos3_2d_grounding | Grounding | 100 | 45 | 0.71 | 排除 | point to: people. output the point coordinates in json format, e.g. [{"point_#d" ×12 | 34,295 |
| Pixmo-count_pointing_locate_anything_rinsed_v6 | cosmos3_2d_grounding | Grounding | 100 | 45 | 0.71 | 排除 | point to: people. output the point coordinates in json format, e.g. [{"point_#d" ×12 | 34,295 |
| ureader_741k-part4-reinse | valley_stage1p5 | OCR | 155 | 122 | 0.30 | 排除 | what is the name of the organization listed at the top of the document? ×9 | 31,627 |
| synthdog-en | nemotron_nano_v2_vl_sft | OCR | 100 | 21 | 1.00 | 排除 | 请分析图像并提取其中可以辨认的任何文本信息。 ×11 | 29,765 |
| llava_video_178k_2_3_m_youtube_v0_1_cap_processed | cosmos3_video | VQA | 100 | 19 | 1.00 | 排除 | detail the video's plot development, character arcs, and thematic elements. ×10 | 24,685 |
| llava_video_178k_2_3_m_youtube_v0_1_cap_processed_rinse_qwen3p6_27b_v1 | cosmos3_video | VQA | 100 | 65 | 0.41 | 排除 | what is happening in this video? ×17 | 24,667 |
| llava_video_178k_1_2_m_youtube_v0_1_cap_processed | cosmos3_video | VQA | 100 | 19 | 0.98 | 排除 | convey the narrative and visual elements of the video in detail. ×10 | 24,234 |
| llava_video_178k_1_2_m_youtube_v0_1_cap_processed_rinse_qwen3p6_27b_v1 | cosmos3_video | VQA | 100 | 50 | 0.63 | 排除 | what is happening in this video? ×20 | 22,676 |
| llava_video_178k_30_60_s_youtube_v0_1_cap_processed_rinse_qwen3p6_27b_v1 | cosmos3_video | VQA | 100 | 58 | 0.52 | 排除 | describe the visible events in this video. ×19 | 19,966 |
| est_vqa | valley_stage2 | VQA | 100 | 71 | 0.35 | 排除 | 这家店的名字是什么? ×16 | 19,156 |
| postText_SFT_search---browsecomp---opencode---glm-5-1-version-v1-0 | nemotron3_lc_agent_dss_20260921 | Agentic | 100 | 43 | 0.60 | 排除 | continue with the next steps. ×36 | 15,652 |
| olmOCR-mix-0225-books | valley_stage2 | OCR | 100 | 20 | 1.00 | 排除 | can you read the text shown in the image? ×9 | 15,177 |
| grss_retail_shoplifting_reasoning_v0 | reasoner_capabilities | 视觉推理 | 100 | 71 | 0.36 | 排除 | do you see any suspicious or dangerous activity? answer with yes or no. ×7 | 14,829 |
| grss_retail_shoplifting_reasoning_v0_in_place_reasoning | reasoner_capabilities | 视觉推理 | 100 | 71 | 0.36 | 排除 | do you see any suspicious or dangerous activity? answer with yes or no. ×7 | 14,829 |
| df_human_v1 | nemotron_nano_v2_vl_sft | VQA | 100 | 19 | 1.00 | 排除 | elaborate on all aspects of the video you are viewing. ×11 | 14,256 |
| llava_video_178k_0_30_s_academic_v0_1_cap_processed | cosmos3_video | VQA | 100 | 19 | 0.99 | 排除 | write a comprehensive depiction of the entire video clip. ×10 | 11,985 |
| datikz_11k | valley_stage2 | VQA | 100 | 16 | 1.00 | 排除 | transform this figure into its tikz equivalent. ×11 | 11,356 |
| llava_video_178k_30_60_s_academic_v0_1_cap_processed | cosmos3_video | VQA | 100 | 19 | 0.99 | 排除 | share a detailed breakdown of the video's storyline and visuals. ×10 | 10,514 |
| molparser_7m_test_simple_10k | molparser_7m | OCR | 100 | 28 | 0.94 | 排除 | convert this molecule diagram into the exact extended-smiles sequence. output on ×8 | 10,000 |
| molparser_7m_test_markush_10k | molparser_7m | OCR | 100 | 28 | 0.97 | 排除 | read the molecule drawing and output only the exact e-smiles representation. ×6 | 10,000 |
| cauldron_websight | nemotron_nano_v2_vl_sft | OCR | 100 | 18 | 1.00 | 排除 | render the html code that corresponds to this web design. ×9 | 9,809 |
| sujet_finance | valley_stage2 | VQA | 100 | 78 | 0.32 | 排除 | who is the issuer of the invoice? ×9 | 9,785 |
| rendered_11k | valley_stage2 | OCR | 100 | 48 | 0.79 | 排除 | read and rewrite the image's text. ×6 | 9,700 |
| simchart9k | nemotron_nano_v2_vl_sft | 视觉推理 | 100 | 56 | 0.72 | 排除 | 转换图像信息为csv格式文件。 ×5 | 9,536 |
| cambrians_vript_short | cosmos3_video | VQA | 100 | 29 | 0.97 | 排除 | please review the video and provide a detailed description of the scene's elemen ×8 | 8,776 |
| invoices_qa_grounding_0611_kimi_thinking_20261012 | kimi_distill_pretrain | 视觉推理 | 100 | 81 | 0.37 | 排除 | what is the vendor address of this invoice? ×3 | 8,373 |
| hateful_memes | valley_stage2 | VQA | 100 | 70 | 0.36 | 排除 | what text is written on the image? ×10 | 8,301 |
| Sku110k_pointing_locate_anything | cosmos3_2d_grounding | Grounding | 100 | 18 | 0.99 | 排除 | point to: individual product. ×9 | 8,218 |
| icdar2017_rctw | nemotron_nano_v2_vl_sft | OCR | 100 | 16 | 0.99 | 排除 | 将图片中的文字转换为可读格式。 ×13 | 8,034 |
| OWDOD_pointing_locate_anything | cosmos3_2d_grounding | Grounding | 100 | 57 | 0.55 | 排除 | point to: wheat. ×30 | 8,001 |
| perception_test_mcq_20250828 | cosmos_reason2 | VQA | 100 | 80 | 0.33 | 排除 | is the camera moving or static? (a) static or shaking (b) i don't know (c) movin ×5 | 7,410 |
| cambrian_8k | valley_stage2 | VQA | 100 | 67 | 0.44 | 排除 | what objects are visible in the image? ×14 | 7,299 |
| spot_the_diff | valley_stage2 | VQA | 100 | 65 | 0.45 | 排除 | describe the scene shown in the image. ×8 | 7,232 |
| qwen3rft_common_sense_robovqa_20250725-reformat | cosmos_reason2 | 视觉推理 | 100 | 55 | 0.90 | 排除 | does the hand hold the stem of the pear to move it? choices: a. yes. b. no. ×2 | 7,003 |
| perception_test_mcq_20250828_distill_qwen3p5_rej_v0 | cosmos_reason2 | VQA | 100 | 79 | 0.35 | 排除 | is the camera moving or static? (a) i don't know (b) static or shaking (c) movin ×5 | 6,932 |
| qwen3rft_common_sense_robovqa_20250725_distill_qwen3p5_rej_v0_remove_suffix | cosmos_reason2 | 视觉推理 | 100 | 54 | 0.92 | 排除 | does the hand hold the stem of the pear to move it? choices: a. yes. b. no. ×2 | 6,799 |
| perception_test_mcq_20250828_kimi_2@4 | kimi_distill_posttrain_verifiable | VQA | 100 | 83 | 0.30 | 排除 | is the camera moving or static? (a) i don't know (b) static or shaking (c) movin ×4 | 6,675 |
| grss_retail_shoplifting_reasoning_v1_in_place_reasoning | reasoner_capabilities | 视觉推理 | 100 | 71 | 0.36 | 排除 | do you see any suspicious or dangerous activity? answer with yes or no. ×7 | 6,608 |
| reason1rft_common_sense_av_20250725-reformat | cosmos_reason2 | 视觉推理 | 100 | 61 | 0.78 | 排除 | is there a dedicated bike lane on the right side of the road where the ego vehic ×2 | 5,711 |
| reason1rft_common_sense_av_20250725_distill_qwen3p5_rej_v0_remove_suffix | cosmos_reason2 | 视觉推理 | 100 | 59 | 0.82 | 排除 | is there a dedicated bike lane on the right side of the road where the ego vehic ×2 | 5,475 |
| invoices_qa_qwen_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 视觉推理 | 100 | 83 | 0.31 | 排除 | who is the bill to? ×4 | 4,996 |
| llava_video_178k_1_2_m_academic_v0_1_cap_processed | cosmos3_video | VQA | 100 | 18 | 1.00 | 排除 | elaborate on all aspects of the video you are viewing. ×9 | 4,627 |
| nemotron_3p5_sft_mr14320_v2_super_35_deepswe_51cfd3ad | nemotron_3p5_sft | Agentic | 200 | 141 | 0.36 | 排除 | add an opentelemetry-native in-memory trace store to jaeger's v# storage layer a ×8 | 4,250 |
| nemotron_cascade3_recovered_20261204 | nemotron_cascade3 | Agentic | 200 | 103 | 0.49 | 排除 | "you are a helpful assistant that can interact with a computer. this is a revers ×74 | 3,201 |
| llava_video_178k_2_3_m_academic_v0_1_cap_processed | cosmos3_video | VQA | 100 | 19 | 0.99 | 排除 | characterize each scene of the video using a detailed description. ×15 | 3,124 |
| postText_SFT_search---browsecomp---opencode-harness---kimi-k3-version-v1-0 | nemotron3_lc_agent_dss_20260921 | Agentic | 100 | 50 | 0.54 | 排除 | what did we do so far? ×39 | 2,584 |
| charts2500 | nemotron_nano_v2_vl_sft | VQA | 100 | 56 | 0.70 | 排除 | 能否请你帮我把图片中的内容转换成markdown格式呢？ ×4 | 2,486 |
| pmc_vqa | nemotron_nano_v2_vl_sft | VQA | 100 | 32 | 0.94 | 排除 | describe the given image ×7 | 2,266 |
| textcaps_12k-part0-reinse | valley_stage1p5 | OCR | 100 | 73 | 0.31 | 排除 | provide a one-sentence caption for the provided image. ×16 | 2,264 |
| textcaps_12k-part4-reinse | valley_stage1p5 | OCR | 100 | 64 | 0.40 | 排除 | provide a one-sentence caption for the provided image. ×26 | 2,262 |
| identity_nosys_nano_v2_filtered_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 纯文本 | 100 | 50 | 0.78 | 排除 | are you based on davinci-#? ×8 | 2,262 |
| textcaps_12k-part3-reinse | valley_stage1p5 | OCR | 100 | 66 | 0.37 | 排除 | provide a one-sentence caption for the provided image. ×24 | 2,227 |
| textcaps_12k-part2-reinse | valley_stage1p5 | OCR | 100 | 65 | 0.39 | 排除 | provide a one-sentence caption for the provided image. ×24 | 2,205 |
| casia | nemotron_nano_v2_vl_sft | OCR | 100 | 74 | 0.49 | 排除 | 转录这张图片上的所有文字。 ×3 | 2,193 |
| textcaps_12k-part3-VQA_with_position_en | valley_stage1p5 | OCR | 100 | 68 | 0.37 | 排除 | what is the visible text and its bounding box in the image? ×12 | 1,785 |
| vcf_timeit_hirest_1k | cosmos3_video | VQA | 100 | 45 | 0.61 | 排除 | locate and pinpoint a sequential series of specific actions or steps in the vide ×14 | 846 |
| spot_the_diff_nmh5r_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 视觉推理 | 100 | 70 | 0.36 | 排除 | could you summarize the differences between the two images? ×23 | 404 |
| molparser_7m_valid | molparser_7m | OCR | 100 | 25 | 0.98 | 排除 | transcribe this structure image into precise extended-smiles. no explanation. ×9 | 403 |
| spot_the_diff_nmh5r_0611_kimi_thinking_20261012 | kimi_distill_pretrain | 视觉推理 | 100 | 69 | 0.38 | 排除 | could you summarize the differences between the two images? ×22 | 402 |
| nemotron_cascade3_recovered_c_20261205 | nemotron_cascade3 | Agentic | 100 | 51 | 0.70 | 排除 | hi, i'm having trouble sending mms messages. every time i try to send photos to  ×7 | 352 |
| vcg_human_cc | nemotron_nano_v2_vl_sft | VQA | 100 | 81 | 0.30 | 排除 | what is happening in the video? ×5 | 164 |
| open_images_det2nlp_2 | nemotron_nano_v2_vl_sft | VQA | 200 | 170 | 0.26 | 保留 | tell me the positions of all person that you see. ×5 | 1,664,533 |
| open_images_det2nlp_2_qwen3_vl_format | cosmos3_2d_grounding | Grounding | 200 | 173 | 0.24 | 保留 | tell me the positions of all person that you see. ×3 | 1,664,533 |
| wikipedia_2m_1M | valley_stage1p5 | VQA | 200 | 179 | 0.15 | 保留 | describe the visual content and text of the movie poster shown in the image. ×6 | 1,221,992 |
| pb1217_shortboard | perceptionbench_1217 | VQA | 200 | 153 | 0.28 | 保留 | how many separate closed cords form this knotwork? follow a cord straight throug ×31 | 1,189,998 |
| open_images_det2nlp_3 | nemotron_nano_v2_vl_sft | VQA | 200 | 180 | 0.18 | 保留 | what is your estimation of the area covered by the person in the image? ×3 | 1,128,326 |
| IDLOCR_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 200 | 167 | 0.18 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×29 | 1,105,222 |
| Pixmo_points_pointing_locate_anything | cosmos3_2d_grounding | Grounding | 100 | 87 | 0.21 | 保留 | point to: shoes. ×4 | 572,452 |
| live_whisperx_rinse_qwen3p6_27b_v1 | cosmos3_video | VQA | 100 | 81 | 0.21 | 保留 | provide a comprehensive description of the video's content and themes. ×17 | 527,465 |
| roboflow_hubble_industrial_delivered_v1_multi | roboflow_hubble | Grounding | 200 | 177 | 0.15 | 保留 | detect all objects in this image belonging to these classes: door. output a json ×9 | 500,000 |
| roboflow_hubble_industrial_delivered_v2_multi | roboflow_hubble | Grounding | 200 | 177 | 0.15 | 保留 | detect all objects in this image belonging to these classes: door. output a json ×9 | 500,000 |
| roboflow_hubble_industrial_delivered_v1_single | roboflow_hubble | Grounding | 200 | 174 | 0.19 | 保留 | detect all instances of "single phase meter" in this image. output a json list w ×8 | 479,027 |
| roboflow_hubble_industrial_delivered_v2_single | roboflow_hubble | Grounding | 200 | 174 | 0.19 | 保留 | detect all instances of "single phase meter" in this image. output a json list w ×8 | 479,027 |
| refspatial_2d_choice_20260212_rinsed | cosmos3_2d_grounding | Grounding | 200 | 180 | 0.16 | 保留 | which point is closer to the camera taking this photo? (a) [#, #] (b) [#, #] ×5 | 460,657 |
| refspatial_2d_choice_20260212_rinsed_v5 | cosmos3_2d_grounding | Grounding | 200 | 180 | 0.16 | 保留 | which point is closer to the camera taking this photo? (a) [#, #] (b) [#, #] ×5 | 460,657 |
| roboflow_hubble_industrial_delivered_v3_multi | roboflow_hubble | Grounding | 200 | 177 | 0.15 | 保留 | detect all objects in this image belonging to these classes: door. output a json ×9 | 446,336 |
| roboflow_hubble_industrial_delivered_v4_multi | roboflow_hubble | Grounding | 200 | 177 | 0.15 | 保留 | detect all objects in this image belonging to these classes: door. output a json ×9 | 446,336 |
| roboflow_hubble_industrial_delivered_v4_nosys_multi | roboflow_hubble | Grounding | 200 | 177 | 0.15 | 保留 | detect all objects in this image belonging to these classes: door. output a json ×9 | 446,336 |
| roboflow_hubble_ood_delivered_v3_multi | roboflow_hubble | Grounding | 200 | 172 | 0.17 | 保留 | detect all objects in this image belonging to these classes: coin. output a json ×18 | 443,315 |
| roboflow_hubble_ood_delivered_v4_multi | roboflow_hubble | Grounding | 200 | 172 | 0.17 | 保留 | detect all objects in this image belonging to these classes: coin. output a json ×18 | 443,315 |
| roboflow_hubble_ood_delivered_v4_nosys_multi | roboflow_hubble | Grounding | 200 | 172 | 0.17 | 保留 | detect all objects in this image belonging to these classes: coin. output a json ×18 | 443,315 |
| v3det_detection_20260212_rinsed_v8 | cosmos3_2d_grounding | Grounding | 200 | 164 | 0.19 | 保留 | which object is in the image?. ×36 | 431,106 |
| roboflow_hubble_industrial_delivered_v3_single | roboflow_hubble | Grounding | 200 | 176 | 0.17 | 保留 | detect all instances of "excavator" in this image. output a json list where each ×5 | 421,001 |
| roboflow_hubble_industrial_delivered_v4_single | roboflow_hubble | Grounding | 200 | 176 | 0.17 | 保留 | detect all instances of "excavator" in this image. output a json list where each ×5 | 421,001 |
| roboflow_hubble_industrial_delivered_v4_nosys_single | roboflow_hubble | Grounding | 200 | 176 | 0.17 | 保留 | detect all instances of "excavator" in this image. output a json list where each ×5 | 421,001 |
| google_landmarks | valley_stage2 | VQA | 200 | 158 | 0.29 | 保留 | what is the name of the landmark shown in the image? ×12 | 282,028 |
| Tablebank_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 200 | 164 | 0.20 | 保留 | locate every instance that belongs to the following categories: 'table'. report  ×20 | 278,581 |
| lnqa_302k_273k | valley_stage1p5 | VQA | 200 | 176 | 0.17 | 保留 | what is the main subject of the image? ×9 | 273,549 |
| roboflow_hubble_industrial_delivered_v1_negative | roboflow_hubble | Grounding | 200 | 178 | 0.15 | 保留 | detect all instances of "gloves" in this image. output a json list where each en ×9 | 237,139 |
| roboflow_hubble_industrial_delivered_v2_negative | roboflow_hubble | Grounding | 200 | 178 | 0.15 | 保留 | detect all instances of "gloves" in this image. output a json list where each en ×9 | 237,139 |
| plm_ego4d | cosmos3_video | VQA | 200 | 156 | 0.23 | 保留 | what is the action shown? ×44 | 221,647 |
| plm_human_fgqa_ego4d_reencoded | cosmos3_video | VQA | 200 | 161 | 0.20 | 保留 | what is the action shown? ×39 | 221,645 |
| llava_video_178k_0_30_s_academic_oe_v0_1_qa_processed | cosmos3_video | VQA | 100 | 83 | 0.26 | 保留 | what is the person wearing in the video? ×7 | 220,647 |
| DocStruct_2M-part3-reinse | valley_stage1p5 | OCR | 200 | 169 | 0.21 | 保留 | extract the data from the bar chart and present it as a markdown table. ×8 | 188,289 |
| DocStruct_2M-part2-reinse | valley_stage1p5 | OCR | 200 | 170 | 0.17 | 保留 | identify the text within the bounding box <bbox>#,#,#,#</bbox> ×17 | 187,617 |
| DocStruct_2M-part1-reinse | valley_stage1p5 | OCR | 200 | 161 | 0.26 | 保留 | extract the data from the bar chart and present it as a markdown table. ×11 | 186,830 |
| cambrians_activitynet | cosmos3_video | VQA | 100 | 81 | 0.22 | 保留 | can you describe the entire video in detail from start to finish? ×8 | 150,350 |
| llava_144k | valley_stage2 | VQA | 200 | 168 | 0.22 | 保留 | describe the image concisely. ×10 | 130,157 |
| pixmo-docs_123k | valley_stage2 | VQA | 200 | 169 | 0.21 | 保留 | what is the title of the document? ×15 | 123,053 |
| CoSyn_400k_chart | valley_stage2 | VQA | 200 | 148 | 0.29 | 保留 | what is the title of the figure? ×22 | 116,814 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | cosmos_reason2_natural_terms_20260708_v2 | 视觉推理 | 100 | 86 | 0.21 | 保留 | what is the vehicle doing as it approaches the intersection? ×5 | 115,921 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 视觉推理 | 200 | 163 | 0.27 | 保留 | what critical action is needed to navigate this scenario safely? ×8 | 109,710 |
| understanding_common_sense_20251119 | cosmos_reason2 | VQA | 200 | 167 | 0.23 | 保留 | what is the setting of the video? ×10 | 99,000 |
| df_vqa_20260915_v1 | cosmos35_av | VQA | 200 | 171 | 0.18 | 保留 | what does your vehicle start doing at # seconds? ×14 | 98,812 |
| vcf_vcg_plus_97k | cosmos3_video | VQA | 100 | 81 | 0.22 | 保留 | can you describe the entire video in detail from start to finish? ×8 | 96,444 |
| ov_single_image_104k | valley_stage2 | VQA | 200 | 175 | 0.18 | 保留 | what is the title of the chart? ×6 | 87,073 |
| understanding_common_sense_20251119_filtered | cosmos_reason2 | VQA | 200 | 166 | 0.23 | 保留 | what is the setting of the video? ×7 | 81,306 |
| nemotron_cascade3_scicode | nemotron_cascade3_bycat_staging | Agentic | 200 | 178 | 0.21 | 保留 | problem description: you will be provided with problem steps along with backgrou ×3 | 72,560 |
| mimic_cgd | valley_stage2 | VQA | 200 | 176 | 0.18 | 保留 | what is the person in the image doing? ×11 | 70,937 |
| understanding_common_sense_20251119_reannotated | cosmos_reason2 | VQA | 200 | 172 | 0.20 | 保留 | what is the lighting like in the video? ×8 | 70,816 |
| cs20_raw22_full20_combined_raw_c70000_visualizer_20260815_v1 | cs20_raw22_legacy_visualizer_repair_20260815_v1 | VQA | 200 | 181 | 0.15 | 保留 | observe the physical scenario in this video. is the scenario shown physically po ×5 | 70,000 |
| RoboAfford_pointing_locate_anything | cosmos3_2d_grounding | Grounding | 100 | 88 | 0.19 | 保留 | point to: tables. ×4 | 62,803 |
| pointqa_visual_prompt_v1 | reasoner_capabilities | 视觉推理 | 200 | 163 | 0.27 | 保留 | how many of these are there? ×16 | 61,995 |
| screenqa_174k | valley_stage2 | VQA | 200 | 176 | 0.17 | 保留 | what is the application name? ×13 | 59,394 |
| OCR_dense_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 200 | 168 | 0.18 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×29 | 57,929 |
| tallyqa_134k | valley_stage1p5 | VQA | 200 | 180 | 0.15 | 保留 | how many zebras are visible in the image? ×5 | 56,483 |
| ureader_741k-part4-document_parsing_en | valley_stage1p5 | OCR | 200 | 172 | 0.24 | 保留 | parse the text content from the document image and return the result in markdown ×6 | 55,848 |
| ureader_741k-part2-document_parsing_en | valley_stage1p5 | OCR | 200 | 168 | 0.26 | 保留 | extract all visible text from the image and reconstruct the document structure i ×4 | 55,710 |
| ureader_741k-part1-document_parsing_en | valley_stage1p5 | OCR | 200 | 181 | 0.15 | 保留 | extract the text content from the document and reconstruct the structure using m ×5 | 55,523 |
| wilddet3d_essential_box_grounding_uvd_20260825_g3dfmt_v2 | cosmos3_3d_grounding | Grounding | 100 | 72 | 0.29 | 保留 | the #d bounding box of one object in this image is given as [x#, y#, x#, y#] = [ ×29 | 49,593 |
| aetc_v0.4_20260417 | reasoner_capabilities | 视觉推理 | 100 | 86 | 0.18 | 保留 | explain the relationship between the event at #:# and the situation at #:#. ×8 | 44,040 |
| aetc_v0.5_20260422 | reasoner_capabilities | 视觉推理 | 100 | 88 | 0.16 | 保留 | explain the relationship between the event at #:# and the situation at #:#. ×7 | 44,040 |
| aetc_v0.5_20260422_in_place_reasoning | reasoner_capabilities | 视觉推理 | 100 | 88 | 0.16 | 保留 | explain the relationship between the event at #:# and the situation at #:#. ×7 | 44,040 |
| aetc_v0.4_20260414 | reasoner_capabilities | 视觉推理 | 100 | 84 | 0.22 | 保留 | explain the relationship between the event at #:# and the situation at #:#. ×8 | 44,029 |
| LLaVA_43k | valley_stage1p5 | VQA | 100 | 87 | 0.21 | 保留 | what is the main subject of the image? ×5 | 42,949 |
| vg_54k | valley_stage2 | Grounding | 100 | 87 | 0.19 | 保留 | what is the person in the image doing? ×5 | 40,187 |
| Humanref_pointing_locate_anything | cosmos3_2d_grounding | Grounding | 100 | 88 | 0.22 | 保留 | point to: the people hugging each other. ×3 | 37,057 |
| dam_paco_visual_prompt_v1 | reasoner_capabilities | 视觉推理 | 200 | 179 | 0.20 | 保留 | which part does the blue highlighted region mark? answer like 'x of the y'. ×3 | 35,763 |
| screenqa | nemotron_nano_v2_vl_sft | VQA | 100 | 84 | 0.26 | 保留 | what is the application name? ×6 | 32,723 |
| ureader_741k-part0-reinse | valley_stage1p5 | OCR | 159 | 132 | 0.26 | 保留 | what is the order # listed on the invoice? ×9 | 31,560 |
| ureader_741k-part2-reinse | valley_stage1p5 | OCR | 156 | 126 | 0.28 | 保留 | what is the number listed under the 'contract / revision' field? ×7 | 31,311 |
| ureader_741k-part1-reinse | valley_stage1p5 | OCR | 163 | 138 | 0.24 | 保留 | what is the name of the organization listed at the top of the document? ×5 | 31,285 |
| ureader_741k-part3-reinse | valley_stage1p5 | OCR | 160 | 142 | 0.18 | 保留 | what is the order # listed on the invoice? ×5 | 31,223 |
| LSVT_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 87 | 0.17 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×10 | 29,992 |
| omni3d_category_grounding_uvd_20260825_g3dfmt_v2 | cosmos3_3d_grounding | Grounding | 100 | 85 | 0.23 | 保留 | find every visible instance of the category "cabinet" in this image. the normali ×5 | 29,652 |
| docreason25k | nemotron_nano_v2_vl_sft | 视觉推理 | 100 | 90 | 0.16 | 保留 | what is the date mentioned? answer the question with detailed explanation. ×5 | 25,863 |
| nemotron_3p5_sft_mr14320_v2_20260430_dsv4_pro_high_8k_cot_coding_ocr_python_8d8d7d0a | nemotron_3p5_sft | 纯文本 | 200 | 184 | 0.16 | 保留 | you are an expert competitive programmer. you will be given a problem statement, ×2 | 25,060 |
| deepvision103k_visual_logic_train | deepvision_103k_v1 | 视觉推理 | 100 | 90 | 0.16 | 保留 | how many times do the blue and red lines touch each other? ×6 | 24,493 |
| TextOCR_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 82 | 0.20 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×18 | 21,778 |
| ReCTS_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 84 | 0.19 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×15 | 19,998 |
| docmatix_single | nemotron_nano_v2_vl_sft | VQA | 100 | 91 | 0.15 | 保留 | q#: ×4 | 19,992 |
| reasoning_active_learning_max_token4096_extended | nemotron_nano_v2_vl_sft | 视觉推理 | 100 | 86 | 0.22 | 保留 | tell me what this image is about. ×5 | 18,442 |
| reasoning_active_learning_max_token4096_extended_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 视觉推理 | 100 | 86 | 0.23 | 保留 | what is the main subject of the image? ×5 | 16,440 |
| reasoning_active_learning_max_token4096_extended_0611_kimi_thinking_20261012 | kimi_distill_pretrain | 视觉推理 | 100 | 82 | 0.27 | 保留 | tell me what this image is about. ×6 | 16,381 |
| Crowdhuman_single_category_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 84 | 0.19 | 保留 | locate every instance that belongs to the following categories: 'person'. report ×13 | 15,000 |
| Humanpart_single_category_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 85 | 0.19 | 保留 | locate every instance that belongs to the following categories: 'face'. report b ×9 | 14,962 |
| invoices_qa_grounding | nemotron_nano_v2_vl_sft | 视觉推理 | 100 | 87 | 0.23 | 保留 | which address should receive payment? ×3 | 11,258 |
| CoSyn_400k_circuit | valley_stage2 | VQA | 100 | 88 | 0.21 | 保留 | what is the input voltage of this circuit? ×4 | 10,470 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | cosmos_reason2_natural_terms_20260708_v2 | 视觉推理 | 100 | 87 | 0.16 | 保留 | what critical actions are needed to navigate this scenario safely? ×12 | 10,256 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | cosmos_reason2_natural_terms_20260708_v2 | 视觉推理 | 100 | 87 | 0.16 | 保留 | what critical actions are needed to navigate this scenario safely? ×12 | 10,256 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | cosmos_reason2_natural_terms_20260708_v2 | 视觉推理 | 100 | 81 | 0.22 | 保留 | which objects in the scene are critical for safe navigation? ×16 | 10,109 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 视觉推理 | 100 | 80 | 0.23 | 保留 | which objects in the scene are critical for safe navigation? ×17 | 9,513 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_judge_best_thres_5 | kimi_distill_posttrain_judged | 视觉推理 | 100 | 86 | 0.17 | 保留 | what critical actions are needed to navigate this scenario safely? ×13 | 9,417 |
| CoSyn_400k_chemical | valley_stage2 | VQA | 100 | 87 | 0.21 | 保留 | what is the name of this chemical? ×6 | 8,926 |
| invoices_qa_grounding_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 视觉推理 | 100 | 88 | 0.23 | 保留 | where was the shipment sent to? ×3 | 8,377 |
| RCTW_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 80 | 0.21 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×21 | 7,986 |
| lrv_instruction | nemotron_nano_v2_vl_sft | VQA | 100 | 83 | 0.22 | 保留 | please summary the statistics and relations of the chart ×8 | 7,198 |
| memotion | valley_stage2 | VQA | 100 | 86 | 0.23 | 保留 | break down this meme's emotional profile: humor level, sarcasm, offensiveness, m ×4 | 6,957 |
| invoices_qa_qwen | nemotron_nano_v2_vl_sft | 视觉推理 | 100 | 85 | 0.28 | 保留 | which address should receive payment? ×3 | 6,471 |
| Tabrecset_chinese_all-line_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 85 | 0.19 | 保留 | locate every instance that belongs to the following categories: 'table'. report  ×12 | 5,515 |
| Tabrecset_chinese_no-line_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 78 | 0.25 | 保留 | locate every instance that belongs to the following categories: 'table'. report  ×14 | 5,488 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 88 | 0.15 | 保留 | locate every instance that belongs to the following categories: 'table'. report  ×10 | 5,488 |
| gpt77k_7k | valley_stage2 | VQA | 100 | 90 | 0.18 | 保留 | what is the main subject of the image? ×3 | 5,440 |
| Tabrecset_english_all-line_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 83 | 0.20 | 保留 | locate every instance that belongs to the following categories: 'table'. report  ×11 | 5,257 |
| rft_20250512_common_sense_easy_20250313_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | kimi_distill_posttrain_verifiable | 视觉推理 | 100 | 91 | 0.18 | 保留 | what are the locations where the lights are present? (a) over the tables (b) cei ×2 | 5,193 |
| fintabnet_html_bbox_augmented_v2_mixprompts_nmh5r_qa_reason_qwen_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 视觉推理 | 100 | 85 | 0.21 | 保留 | how many rows are in the table (excluding header)? ×8 | 5,060 |
| Tabrecset_english_no-line_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 82 | 0.20 | 保留 | locate every instance that belongs to the following categories: 'table'. report  ×14 | 5,055 |
| Tabrecset_english_three-line_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 85 | 0.19 | 保留 | locate every instance that belongs to the following categories: 'table'. report  ×7 | 5,055 |
| Cdla_single_layout_grounding_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 90 | 0.16 | 保留 | locate every instance that belongs to the following categories: 'title'. report  ×5 | 5,000 |
| invoices_qa_qwen_0611_kimi_thinking_20261012 | kimi_distill_pretrain | 视觉推理 | 100 | 87 | 0.25 | 保留 | what is the vendor address of this invoice? ×3 | 4,996 |
| egoexo4d_keystep_20251121_720p_6fps | cosmos_reason2 | VQA | 100 | 88 | 0.19 | 保留 | what is the person doing? what will the person likely do next? ×6 | 4,780 |
| phash--ocr_split_22k-part2-text_recognition_en | valley_stage1p5 | OCR | 100 | 87 | 0.22 | 保留 | what is the text content visible in the image? ×4 | 4,381 |
| science-r1_9k | valley_stage2 | VQA | 100 | 85 | 0.21 | 保留 | which state is highlighted in dark green on the map of the united states? ×6 | 4,295 |
| phash--ocr_split_22k-part4-text_recognition_en | valley_stage1p5 | OCR | 100 | 90 | 0.17 | 保留 | what is the text visible in the image? ×4 | 4,223 |
| drivelm | valley_stage2 | VQA | 100 | 83 | 0.28 | 保留 | what is the weather condition and road surface state in the image? ×5 | 3,984 |
| redstar-geo-r1_11k | valley_stage2 | VQA | 100 | 91 | 0.18 | 保留 | find the value of x in the given pentagon abcde. ×2 | 3,784 |
| stvqa_23k-part3-text_grounding_en | valley_stage1p5 | OCR | 100 | 89 | 0.15 | 保留 | where is the visible text "stop" located? ×6 | 2,989 |
| image_textualization_69k-part1-text_grounding_en | valley_stage1p5 | OCR | 100 | 82 | 0.22 | 保留 | where is the visible text "#" located? ×16 | 2,924 |
| image_textualization_69k-part4-text_grounding_en | valley_stage1p5 | OCR | 100 | 79 | 0.26 | 保留 | where is the visible text "#" located? ×17 | 2,845 |
| stvqa_23k-part0-text_grounding_en | valley_stage1p5 | OCR | 100 | 85 | 0.22 | 保留 | where is the visible text "stop" located? ×6 | 2,817 |
| azure_tables_aug_v2_mixprompts_fixed_nmh5r_qa_reason_qwen_0611_k3_thinking_20261012_completed | kimi_distill_pretrain | 视觉推理 | 100 | 85 | 0.22 | 保留 | how many columns are in the table for the first table? ×4 | 2,678 |
| rft_20250512_common_sense_hard_20250313_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | kimi_distill_posttrain_verifiable | 视觉推理 | 100 | 91 | 0.18 | 保留 | can the woman put the chip in her hand inside the bowl without filling it comple ×2 | 2,400 |
| screen2words_15k-part2-reinse | valley_stage1p5 | OCR | 100 | 83 | 0.26 | 保留 | give me a narrative description of this picture. ×5 | 2,392 |
| screen2words_15k-part1-reinse | valley_stage1p5 | OCR | 100 | 84 | 0.28 | 保留 | what is displayed on the screen in this image? ×4 | 2,357 |
| screen2words_15k-part4-reinse | valley_stage1p5 | OCR | 100 | 82 | 0.25 | 保留 | describe the key features of this screenshot. ×7 | 2,357 |
| yesbut | valley_stage2 | VQA | 100 | 82 | 0.27 | 保留 | what is the satirical meaning behind this image? ×5 | 2,348 |
| screen2words_15k-part3-reinse | valley_stage1p5 | OCR | 100 | 81 | 0.29 | 保留 | give me a narrative description of this picture. ×7 | 2,344 |
| screen2words_15k-part0-reinse | valley_stage1p5 | OCR | 100 | 90 | 0.17 | 保留 | provide a detailed account of this screenshot. ×4 | 2,312 |
| textcaps_12k-part1-reinse | valley_stage1p5 | OCR | 100 | 74 | 0.28 | 保留 | provide a one-sentence caption for the provided image. ×20 | 2,202 |
| vistext_20k-part3-reinse | valley_stage1p5 | OCR | 100 | 80 | 0.26 | 保留 | summarize the key information in this chart. ×7 | 2,093 |
| vistext_20k-part4-reinse | valley_stage1p5 | OCR | 100 | 89 | 0.15 | 保留 | describe the pattern or trend evident in this chart. ×6 | 2,076 |
| vistext_20k-part1-reinse | valley_stage1p5 | OCR | 100 | 83 | 0.23 | 保留 | explain the trends shown in this chart. ×9 | 2,007 |
| vistext_20k-part0-reinse | valley_stage1p5 | OCR | 100 | 89 | 0.17 | 保留 | summarize the key information in this chart. ×5 | 1,963 |
| image_textualization_69k-part2-reinse | valley_stage1p5 | OCR | 100 | 91 | 0.15 | 保留 | what are the key elements in this picture? ×3 | 1,912 |
| image_textualization_69k-part0-reinse | valley_stage1p5 | OCR | 100 | 82 | 0.26 | 保留 | write a detailed description of the given image. ×6 | 1,888 |
| image_textualization_69k-part3-reinse | valley_stage1p5 | OCR | 100 | 89 | 0.17 | 保留 | explain the visual content of the image in great detail. ×4 | 1,880 |
| image_textualization_69k-part4-reinse | valley_stage1p5 | OCR | 100 | 88 | 0.18 | 保留 | what are the key elements in this picture? ×4 | 1,863 |
| textcaps_12k-part1-text_grounding_en | valley_stage1p5 | OCR | 100 | 86 | 0.18 | 保留 | where is the visible text "#" located? ×11 | 1,852 |
| textcaps_12k-part2-text_grounding_en | valley_stage1p5 | OCR | 100 | 84 | 0.18 | 保留 | where is the visible text "#" located? ×16 | 1,850 |
| LLaVA_1k | valley_stage2 | VQA | 100 | 89 | 0.15 | 保留 | what is the main subject of the image? ×7 | 1,806 |
| rad_med | nemotron_nano_v2_vl_sft | 纯文本 | 100 | 91 | 0.16 | 保留 | what is the location of the mass? ×3 | 1,793 |
| WildReceipt_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 82 | 0.20 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×18 | 1,267 |
| mmra | valley_stage2 | VQA | 100 | 89 | 0.18 | 保留 | what activity is taking place in the image? ×3 | 1,023 |
| invoices-and-receipts_ocr_3k-part3-reinse | valley_stage1p5 | OCR | 100 | 88 | 0.19 | 保留 | extract the invoice number, date of issue, seller name, client name, and the tot ×5 | 920 |
| invoices-and-receipts_ocr_3k-part1-reinse | valley_stage1p5 | OCR | 100 | 86 | 0.23 | 保留 | what is the invoice number and the date of issue shown in the document? ×4 | 904 |
| invoices-and-receipts_ocr_3k-part4-reinse | valley_stage1p5 | OCR | 100 | 79 | 0.29 | 保留 | what is the invoice number and the date of issue shown in the document? ×9 | 889 |
| invoices-and-receipts_ocr_3k-part2-reinse | valley_stage1p5 | OCR | 100 | 88 | 0.20 | 保留 | what is the invoice number and the date of issue shown in the document? ×4 | 865 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_2@4 | kimi_distill_posttrain_verifiable | 视觉推理 | 100 | 83 | 0.27 | 保留 | does the video show the vehicle completing a left turn at the intersection? a. y ×5 | 832 |
| SROIE_text_detection_locate_anything_rinsed_v8 | cosmos3_2d_grounding | Grounding | 100 | 85 | 0.17 | 保留 | detect all the text in the image. output json: [{"bbox_#d": [x#, y#, x#, y#], "l ×15 | 704 |
| textvqa_8k-part2-text_grounding_en | valley_stage1p5 | OCR | 100 | 87 | 0.15 | 保留 | where is the visible text "#" located? ×13 | 693 |
| alfworldgpt_0k | valley_stage2 | VQA | 100 | 87 | 0.20 | 保留 | what items are visible inside the refrigerator, and on which shelves are they lo ×8 | 649 |
| textvqa_8k-part3-VQA_with_position_en | valley_stage1p5 | OCR | 100 | 78 | 0.25 | 保留 | what is the visible text and its bounding box in the image? ×12 | 625 |
| invoices-and-receipts_ocr_3k-part1-document_parsing_en | valley_stage1p5 | OCR | 100 | 82 | 0.26 | 保留 | parse the content of the invoice document shown in the image and output the stru ×7 | 478 |
| invoices-and-receipts_ocr_3k-part4-document_parsing_en | valley_stage1p5 | OCR | 100 | 90 | 0.17 | 保留 | parse the content of the invoice document shown in the image and output the stru ×4 | 474 |
| invoices-and-receipts_ocr_3k-part0-document_parsing_en | valley_stage1p5 | OCR | 100 | 83 | 0.25 | 保留 | parse the content of the invoice document shown in the image and output the stru ×6 | 424 |
| cocotext_2k-part1-text_grounding_en | valley_stage1p5 | OCR | 100 | 88 | 0.15 | 保留 | where is the visible text "#" located? ×11 | 332 |
| sherlock_0k | valley_stage2 | Grounding | 40 | 34 | 0.17 | 保留 | what is the color format of this image? ×7 | 40 |

### Atomic 说明

Cosmos4 Ultra midtrain SC 配方的 Atomic 组（LC 整组 replay），对上 VLMDB 1019 个数据集、129,006,955 条。只是说明这组数据包含什么，不作为排除依据。prompt 模板类型：每个数据集抽首尾 fragment 各 12 条第一轮 user 问题判断。

| data_collection | 数据集数 | conversation 数 | prompt 模板类型（按条数） |
|---|---|---|---|
| cosmos3_2d_grounding | 71 | 27,536,024 | 自由内容 + 固定输出格式 61%、自由问题 31%、模板（含近义改写） 8% |
| valley_stage1p5 | 330 | 21,014,420 | 自由问题 59%、模板（含近义改写） 21%、有限模板池 14%、自由内容 + 固定输出格式 4%、固定 prompt 2% |
| cosmos3_video | 76 | 16,284,479 | 自由内容 + 固定输出格式 32%、模板（含近义改写） 31%、自由问题 29%、固定 prompt 6%、有限模板池 2% |
| kimi_distill_pretrain | 74 | 12,911,931 | 模板（含近义改写） 35%、自由内容 + 固定输出格式 33%、自由问题 27%、有限模板池 3%、固定 prompt 1% |
| valley_stage2 | 158 | 11,905,847 | 自由问题 46%、有限模板池 24%、模板（含近义改写） 17%、固定 prompt 12%、自由内容 + 固定输出格式 2% |
| nemotron_nano_v2_vl_sft | 95 | 8,045,258 | 模板（含近义改写） 68%、自由问题 25%、自由内容 + 固定输出格式 5%、固定 prompt 1%、有限模板池 1% |
| hao_synth_table_formula_chart_fix_0611 | 6 | 5,584,959 | 有限模板池 67%、自由问题 33% |
| cosmos3_3d_grounding | 9 | 4,031,210 | 模板（含近义改写） 100% |
| kimi_distill_posttrain_judged | 28 | 2,652,230 | 模板（含近义改写） 59%、固定 prompt 31%、自由问题 10% |
| roboflow_hubble | 8 | 2,525,078 | 自由内容 + 固定输出格式 100% |
| cosmos3_nav | 1 | 2,481,102 | 固定 prompt 100% |
| cosmos_reason2 | 20 | 1,988,858 | 固定 prompt 75%、模板（含近义改写） 15%、自由内容 + 固定输出格式 10% |
| reasoner_capabilities | 27 | 1,858,327 | 模板（含近义改写） 87%、固定 prompt 10%、自由问题 2%、有限模板池 1%、自由内容 + 固定输出格式 0% |
| kimi_distill_posttrain_verifiable | 49 | 1,607,170 | 自由内容 + 固定输出格式 60%、模板（含近义改写） 22%、固定 prompt 9%、自由问题 8%、有限模板池 0% |
| erqa | 6 | 1,501,622 | 自由内容 + 固定输出格式 89%、模板（含近义改写） 11% |
| tal_stem | 2 | 1,350,499 | 固定 prompt 56%、自由问题 44% |
| metric_depth_training | 1 | 1,024,000 | 固定 prompt 100% |
| cosmos35_aoi | 21 | 971,421 | 固定 prompt 98%、模板（含近义改写） 2% |
| cosmos3_action_understanding | 3 | 950,039 | 模板（含近义改写） 94%、固定 prompt 6% |
| spatial_g3d | 7 | 739,229 | 自由内容 + 固定输出格式 72%、模板（含近义改写） 14%、固定 prompt 14% |
| spatial_intelligence | 2 | 592,557 | 自由问题 98%、模板（含近义改写） 2% |
| cosmos35_temporal | 3 | 538,836 | 模板（含近义改写） 100% |
| cosmos35_mtv_grounding | 5 | 311,884 | 模板（含近义改写） 68%、自由内容 + 固定输出格式 32% |
| cosmos35_multiview_spatial | 2 | 134,040 | 模板（含近义改写） 63%、自由内容 + 固定输出格式 37% |
| nemotron_sft_safety_v2 | 2 | 129,250 | 自由问题 100% |
| cosmos35_av | 1 | 98,812 | 自由问题 100% |
| cosmos35_erqa | 6 | 80,599 | 模板（含近义改写） 100% |
| mads_temporal_distill | 1 | 72,803 | 固定 prompt 100% |
| cosmos35_spatial_qa | 2 | 69,731 | 自由内容 + 固定输出格式 100% |
| cosmos35_vsi_video | 2 | 13,740 | 模板（含近义改写） 100% |
| model_identity | 1 | 1,000 | 自由问题 100% |

### 暂时排除：Thinking trace

出现 thinking（`<think>` / `reasoning_content`，包括空 think）、但没有 tool call 的数据集，暂时整个排除。每个数据集抽样首尾 fragment 各 6 条 conv_text 判断。

| data_collection | 标记 | 数据集数 | conversation 数 |
|---|---|---|---|
| kimi_distill_pretrain | thinking 148 | 148 | 28,807,342 |
| nemotron_cascade_2_sft | thinking 8 | 8 | 27,572,987 |
| nemotron_nano_v2_vl_sft | 空 think 65、thinking 40 | 105 | 21,714,100 |
| cosmos_reason2 | thinking 117 | 117 | 17,437,589 |
| nemotron_cascade_2_sft_dedup | thinking 6 | 6 | 14,509,282 |
| perceptionbench_1217 | thinking 6 | 6 | 12,126,137 |
| synthetic_math_datasets | thinking 2 | 2 | 10,100,092 |
| nemotron_3p5_sft | thinking 33 | 33 | 6,220,312 |
| nemotron_cascade3_bycat_staging | thinking 10 | 10 | 3,468,305 |
| kimi_distill_posttrain_gt_cond | thinking 18 | 18 | 3,263,842 |
| kimi_distill_posttrain_judged | thinking 28 | 28 | 2,652,230 |
| visual_critic_reasoning | thinking 16 | 16 | 2,064,189 |
| kimi_distill_posttrain_verifiable | thinking 49 | 49 | 1,607,170 |
| image_editing_prompt_upsampling | thinking 2 | 2 | 968,326 |
| cosmos_reason2_natural_terms_20260708_v2 | thinking 45 | 45 | 803,395 |
| cosmos3_3d_grounding | thinking 4 | 4 | 600,000 |
| reasoner_capabilities | thinking 4 | 4 | 488,816 |
| erqa | thinking 3 | 3 | 481,778 |
| cosmos35_mtv_grounding | thinking 4 | 4 | 442,947 |
| multiview_reasoning_thinking_direct_k3 | thinking 4 | 4 | 430,145 |
| spatial_g3d | thinking 3、空 think 1 | 4 | 262,458 |
| cs20_full20_matched_exploded114516_visualizer_20260814_v1 | thinking 2 | 2 | 229,032 |
| cs20_full20_matched_visualizer_20260811_v1 | thinking 2 | 2 | 225,280 |
| nemotron3_lc_agent_dss_20260921 | thinking 1 | 1 | 204,372 |
| cosmos_reason_erqa_factory | thinking 35 | 35 | 164,843 |
| cosmos_reason2_natural_terms_20260708_v1 | thinking 7 | 7 | 156,332 |
| nemotron_sft_safety_v2 | thinking 2 | 2 | 129,250 |
| visual_action_critic | thinking 1 | 1 | 102,396 |
| cosmos35_multiview_spatial | thinking 2 | 2 | 102,386 |
| cs20_raw22_legacy_visualizer_repair_20260815_v1 | thinking 2 | 2 | 80,000 |
| nemotron_s9k_mm_safety_sft | thinking 1 | 1 | 49,558 |
| cosmos35_spatial_qa | thinking 2 | 2 | 48,869 |
| qwen35_distill_posttrain | thinking 2 | 2 | 40,428 |
| cosmos_reason2_av11_ready_repairs_20260714_v1 | thinking 4 | 4 | 22,490 |
| robotics_next_subtask | thinking 1 | 1 | 20,621 |
| forensicrepair_extended_20000_clean_option2_collection_20260818_v1 | thinking 1 | 1 | 20,000 |
| av11r69n3p_12_forensic_c7270_20260727_v1 | thinking 2 | 2 | 14,540 |
| cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | thinking 3 | 3 | 12,250 |
| cosmos_reason2_av11_reasoning_d2_20260718_v1 | thinking 1 | 1 | 10,240 |
| cosmos_reason2_natural_terms_cotmetar1_20260713_v1 | thinking 1 | 1 | 10,240 |
| cosmos35_vsi_video | thinking 2 | 2 | 7,663 |
| av_forensic_repair_sys2usr_20260804_v1 | thinking 1 | 1 | 7,270 |
| av_forensic_repair_sys2usr_singleturn_20260806_v1 | thinking 1 | 1 | 7,270 |
| cosmos_reason2_av11_common_sense_repair_20260716_v1 | thinking 1 | 1 | 5,710 |

### 已排除：Agentic trace

出现 tool call 的数据集整个排除，不管有没有 thinking。每个数据集抽样首尾 fragment 各 6 条 conv_text 判断。

| data_collection | 标记 | 数据集数 | conversation 数 |
|---|---|---|---|
| nemotron_cascade3 | thinking + tool call 4 | 4 | 11,979,211 |
| nemotron_cascade3_part2 | thinking + tool call 1 | 1 | 10,444,502 |
| nemotron_cascade3_bycat_staging | thinking + tool call 13 | 13 | 8,315,254 |
| nemotron_cascade_2_sft | thinking + tool call 2 | 2 | 7,865,225 |
| nemotron_cascade_2_sft_dedup | thinking + tool call 2 | 2 | 2,458,760 |
| nemotron_3p5_sft | thinking + tool call 38、tool call 6 | 44 | 2,217,178 |
| nemotron3_lc_agent_dss_20260921 | tool call 20 | 20 | 1,846,465 |
| nemotron_cascade3_part1 | thinking + tool call 4 | 4 | 1,529,338 |
| open_loop_image_prompt_upsampler | thinking + tool call 9 | 9 | 1,403,210 |
| kimi_distill_pretrain | thinking + tool call 2 | 2 | 793,098 |
| video_upsampling | thinking + tool call 10 | 10 | 753,833 |
| nemotron3_general_reasoning_dss_20260917 | tool call 12 | 12 | 676,003 |
| multiview_reasoning_agentic_dsh_qwen | thinking + tool call 6 | 6 | 563,254 |
| image_editing_prompt_upsampling | thinking + tool call 1 | 1 | 524,222 |
| perception_agentic_dsh_qwen | thinking + tool call 1 | 1 | 488,175 |
| closed_loop_image_prompt_upsampler | thinking + tool call 6 | 6 | 447,024 |
| nemotron_nano_v2_vl_sft | 空 think + tool call 1 | 1 | 403,619 |
| agentic_text_sft_20260922 | tool call 5 | 5 | 396,199 |
| ypang_vqa_agentic_kimi | thinking + tool call 24 | 24 | 294,205 |
| t2i_user_upsample_only_kimi_k3 | thinking + tool call 2 | 2 | 212,465 |
| multiview_prompt_upsampling_20261201 | thinking + tool call 12 | 12 | 186,358 |
| multiview_reasoning | thinking + tool call 6 | 6 | 183,127 |
| blender_video_to_3d | thinking + tool call 6 | 6 | 130,041 |
| multi_reference_native_upsample | thinking + tool call 7 | 7 | 114,034 |
| t2i_user_iterative_kimi_k3 | thinking + tool call 2 | 2 | 92,923 |
| agentic_robotics_dsh_solve | thinking + tool call 8 | 8 | 71,180 |
| aa3d_prod_v2_0_4 | thinking + tool call 1 | 1 | 65,939 |
| s12_agentic_s2v2 | thinking + tool call 12 | 12 | 62,632 |
| agenttraj_kimi_image_editing | thinking + tool call 1 | 1 | 60,783 |
| jussilva_blender_agentic_cap186 | thinking + tool call 1 | 1 | 43,563 |
| ypang_vsearch_agentic_kimi | thinking + tool call 4 | 4 | 37,771 |
| s12_agentic_s2v3 | thinking + tool call 3 | 3 | 31,161 |
| aa3d_prod_v1_2_2_train | thinking + tool call 1 | 1 | 30,320 |
| agentic_robotics_stirrup | thinking + tool call 2 | 2 | 6,232 |
| aa3d_prod_v1_2_2_validation | thinking + tool call 1 | 1 | 329 |
| ypang_vsearch_trial | thinking + tool call 1 | 1 | 140 |

### 已排除：Text only

抽样的 conversation 里没有任何图片或视频（media_files 为空、conv_text 无 image / video 引用）的数据集。

| data_collection | 数据集数 | conversation 数 |
|---|---|---|
| nemotron_cascade_2_sft | 11 | 36,250,150 |
| nemotron_cascade_2_sft_dedup | 10 | 24,077,215 |
| kimi_distill_pretrain | 34 | 16,229,605 |
| nemotron_nano_v2_vl_sft | 24 | 14,382,419 |
| nemotron_3p5_sft | 89 | 12,213,049 |
| nemotron_cascade3 | 5 | 11,979,574 |
| nemotron_cascade3_bycat_staging | 25 | 11,967,652 |
| nemotron_cascade3_part2 | 1 | 10,444,502 |
| nemotron3_general_reasoning_dss_20260917 | 41 | 9,673,705 |
| cosmos_upsampler_sft | 12 | 3,072,435 |
| nemotron3_lc_agent_dss_20260921 | 32 | 2,743,634 |
| nemotron_cascade3_part1 | 4 | 1,529,338 |
| tal_stem | 7 | 1,449,005 |
| open_loop_image_prompt_upsampler | 9 | 1,403,210 |
| valley_stage2 | 7 | 926,787 |
| agentic_text_sft_20260922 | 7 | 442,186 |
| nemotron_instruction_following_chat_v1 | 2 | 430,978 |
| t2i_user_upsample_only_kimi_k3 | 2 | 212,465 |
| nemotron_sft_safety_v2 | 2 | 129,250 |
| mathnet_v0 | 1 | 24,282 |
| video_upsampling | 1 | 3,439 |
| model_identity | 3 | 3,000 |

### 已排除：面向 benchmark 造的数据

| 针对的 benchmark | data_collection | 判定依据 | 数据集数 | conversation 数 |
|---|---|---|---|---|
| PerceptionBench | perceptionbench_1217 | `data_collection = perceptionbench_1217` | 16 | 21,459,708 |
| OCRBench | valley_stage1p5 | `conv_type = OCRBench Task Fit Relabel` | 484 | 12,070,722 |
| ERQA | erqa | `data_collection = erqa` | 37 | 11,153,579 |
| RoboSpatial-Home（同源训练集） | cosmos3_2d_grounding | `数据集名匹配 /robospatial/` | 3 | 4,466,845 |
| Where2Place（同源训练集） | cosmos3_2d_grounding | `数据集名匹配 /robopoint/` | 10 | 3,332,890 |
| ERQA | kimi_distill_posttrain_gt_cond | `数据集名匹配 /erqa/` | 8 | 2,238,408 |
| ERQA | cosmos_reason_erqa_factory | `data_collection = cosmos_reason_erqa_factory` | 144 | 1,222,925 |
| Astro2D（内部） | cosmos_reason2 | `数据集名匹配 /metropolis_2d-astro/` | 5 | 1,039,465 |
| MMSI-Bench | cosmos35_mtv_grounding | `数据集名匹配 /mmsi/` | 9 | 988,808 |
| VSI-Bench | spatial_g3d | `数据集名匹配 /vsi/` | 12 | 876,495 |
| VSI-Bench | cosmos35_multiview_spatial | `data_collection = cosmos35_multiview_spatial` | 5 | 535,038 |
| 其他 benchmark | cosmos_reason2 | `数据集名匹配 /pbench|bench/` | 1 | 398,453 |
| RoboSpatial-Home（同源训练集） | spatial_g3d | `数据集名匹配 /robospatial/` | 1 | 396,419 |
| VSI-Bench | cosmos3_video | `数据集名匹配 /vsi/` | 1 | 374,148 |
| MMSI-Bench | spatial_g3d | `数据集名匹配 /mmsi/` | 2 | 334,066 |
| ERQA | cosmos35_erqa | `data_collection = cosmos35_erqa` | 11 | 197,198 |
| MMSI-Bench | kimi_distill_posttrain_verifiable | `数据集名匹配 /mmsi/` | 3 | 189,393 |
| ERQA | kimi_distill_posttrain_verifiable | `数据集名匹配 /erqa/` | 4 | 182,078 |
| AV Special Collision（内部，同源训练集） | cosmos_reason2_natural_terms_20260708_v2 | `数据集名匹配 /^av_special-av_collision/` | 6 | 175,926 |
| Astro2D（内部） | kimi_distill_posttrain_gt_cond | `数据集名匹配 /metropolis_2d-astro/` | 2 | 168,837 |
| ViewSpatial / All-Angles | cosmos35_camera_motion | `data_collection = cosmos35_camera_motion` | 3 | 120,480 |
| MMSI / VSI-Bench | mmsivsi_v1_extension | `data_collection = mmsivsi_v1_extension` | 2 | 113,837 |
| MMSI / VSI-Bench | cosmos35_spatial_qa | `data_collection = cosmos35_spatial_qa` | 3 | 95,180 |
| WarehouseSpatialAI（内部） | cosmos_reason2 | `数据集名匹配 /warehouse_spatial_ai/` | 1 | 79,951 |
| MMSI-Bench | cosmos35_mmsi_v3 | `data_collection = cosmos35_mmsi_v3` | 13 | 64,168 |
| MMSI-Bench | multiview_reasoning_agentic_dsh_qwen | `数据集名匹配 /mmsi/` | 1 | 58,512 |
| All-Angles / ViewSpatial | kimi_distill_posttrain_verifiable | `数据集名匹配 /allangles|all_angles|viewspatial/` | 1 | 54,946 |
| MMSI-Bench | multiview_reasoning_thinking_direct_k3 | `数据集名匹配 /mmsi/` | 1 | 53,886 |
| ERQA | multiview_reasoning | `数据集名匹配 /erqa/` | 2 | 49,036 |
| VSI-Bench | cosmos35_vsi_video | `data_collection = cosmos35_vsi_video` | 5 | 43,544 |
| ERQA | multiview_reasoning_agentic_dsh_qwen | `数据集名匹配 /erqa/` | 2 | 40,535 |
| ERQA | nemotron_nano_v2_vl_sft | `数据集名匹配 /erqa/` | 1 | 40,000 |
| benchmark 验证/污染检查 | nemotron_3p5_sft | `数据集名匹配 /contam|val\d+$/` | 2 | 31,581 |
| AV Special Collision（内部，同源训练集） | cosmos_reason2 | `数据集名匹配 /^av_special-av_collision/` | 1 | 29,321 |
| AV Special Collision（内部，同源训练集） | cosmos_reason2_natural_terms_20260708_v1 | `数据集名匹配 /^av_special-av_collision/` | 1 | 29,321 |
| PBench | autohue_human_v1 | `data_collection = autohue_human_v1` | 4 | 27,128 |
| AV Special Collision（内部，同源训练集） | kimi_distill_posttrain_verifiable | `数据集名匹配 /^av_special-av_collision/` | 1 | 27,041 |
| VSI-Bench | kimi_distill_posttrain_verifiable | `数据集名匹配 /vsi/` | 1 | 24,420 |
| PerceptionTest | nemotron_nano_v2_vl_sft | `数据集名匹配 /perception_?test/` | 6 | 23,132 |
| benchmark 验证/污染检查 | nemotron3_lc_agent_dss_20260921 | `数据集名匹配 /contam|val\d+$/` | 1 | 14,587 |
| PerceptionTest | cosmos_reason2 | `数据集名匹配 /perception_?test/` | 2 | 14,342 |
| PerceptionTest | cosmos3_video | `数据集名匹配 /perception_?test/` | 2 | 10,874 |
| 其他 benchmark | kimi_distill_posttrain_verifiable | `数据集名匹配 /pbench|bench/` | 2 | 10,791 |
| AV Special Collision（内部，同源训练集） | cosmos_reason2_av11_collision_r1_20260720_v1 | `数据集名匹配 /^av_special-av_collision/` | 1 | 10,240 |
| 其他 benchmark | reasoner_capabilities | `数据集名匹配 /pbench|bench/` | 1 | 9,000 |
| 其他 benchmark | nemotron3_lc_agent_dss_20260921 | `数据集名匹配 /pbench|bench/` | 1 | 7,878 |
| 其他 benchmark | nemotron_3p5_sft | `数据集名匹配 /pbench|bench/` | 1 | 7,878 |
| 其他 benchmark | nemotron_cascade3_bycat_staging | `数据集名匹配 /pbench|bench/` | 1 | 7,861 |
| PerceptionTest | kimi_distill_posttrain_verifiable | `数据集名匹配 /perception_?test/` | 1 | 6,675 |
| ITScollision（内部） | cosmos_reason2 | `数据集名匹配 /itscollision/` | 2 | 6,406 |
| ITScollision（内部） | kimi_distill_posttrain_verifiable | `数据集名匹配 /itscollision/` | 1 | 2,762 |
| AV Special Stop Behavior（内部，同源训练集） | cosmos_reason2_natural_terms_20260708_v2 | `数据集名匹配 /^av_special-av_stop_behavior/` | 6 | 1,500 |
| Tailgating（内部） | cosmos_reason2 | `数据集名匹配 /tailgating/` | 1 | 522 |
| Tailgating（内部） | kimi_distill_posttrain_verifiable | `数据集名匹配 /tailgating/` | 1 | 455 |
| AV Special Stop Behavior（内部，同源训练集） | cosmos_reason2 | `数据集名匹配 /^av_special-av_stop_behavior/` | 1 | 250 |
| AV Special Stop Behavior（内部，同源训练集） | cosmos_reason2_natural_terms_20260708_v1 | `数据集名匹配 /^av_special-av_stop_behavior/` | 1 | 250 |
| AV Special Stop Behavior（内部，同源训练集） | cosmos_reason2_av11_ready_repairs_20260714_v1 | `数据集名匹配 /^av_special-av_stop_behavior/` | 1 | 250 |
| AV Special Stop Behavior（内部，同源训练集） | kimi_distill_posttrain_verifiable | `数据集名匹配 /^av_special-av_stop_behavior/` | 1 | 157 |

#### 同源核验记录

和内部 / 公开 benchmark 疑似同源的数据集逐个核验：比较问题模板、数据来源，并用媒体文件 sha256 和 benchmarks.lance 的 media_key 比对（size + 分辨率 + 时长相同的候选全部读出字节计算 sha256）。结论为「排除」的数据集，同名系列的其他版本按同一条名字规则一并标记。

| dataset_name | 对比的 benchmark | 依据 | 与 benchmark 字节相同的媒体 | 结论 | conversation 数 |
|---|---|---|---|---|---|
| av_special-av_collision_20260126 | avspecialcollisionbench | 问题原文和 benchmark 一样（只少了 benchmark 的 system prompt） | 0/300 | 排除（同源训练集） | 29,321 |
| av_special-av_stop_behavior_20260126 | avspecialstopbehaviorbench | 问题原文和 benchmark 一样（只少了 benchmark 的 system prompt） | 1/49 | 排除（同源训练集） | 250 |
| robospatial_llava_qa_20260212 | robospatialhome | RoboSpatial 官方训练集，问题模板和 RoboSpatial-Home 相同 | 0/42 | 排除（同源训练集） | 3,133,922 |
| robospatial_llava_qa_bbox_20260212 | robospatialhome | RoboSpatial 官方训练集，问题模板和 RoboSpatial-Home 相同 | 0/42 | 排除（同源训练集） | 817,762 |
| robospatial_llava_qa_point_20260212 | robospatialhome | RoboSpatial 官方训练集，问题模板和 RoboSpatial-Home 相同 | 0/42 | 排除（同源训练集） | 515,161 |
| pointing_inhouse_v1_robospatial_arkit | robospatialhome | RoboSpatial 官方训练集，问题模板和 RoboSpatial-Home 相同 | 0/42 | 排除（同源训练集） | 396,419 |
| robopoint_region_ref_20260212_rinsed_v8 | where2place | RoboPoint 训练集，Where2Place 和它出自同一篇论文 | 0/100 | 排除（同源训练集） | 319,961 |
| robopoint_object_ref_20260212_rinsed_v8 | where2place | RoboPoint 训练集，Where2Place 和它出自同一篇论文 | 0/100 | 排除（同源训练集） | 346,617 |
| pointing_inhouse_v1_refspatial_droid | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 5,622 |
| pointing_inhouse_v1_refspatial_homerobot | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 4,739 |
| pointing_inhouse_v1_refspatial_arkit | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 79,028 |
| refspatial_ca1m_v1 | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 500,000 |
| refspatial_oim_v1 | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 155,940 |
| refspatial_sim_v2 | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 245,926 |
| RefSpatial_OIM_human | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 312,151 |
| refspatial_2d_choice_20260212_rinsed_v5 | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 460,657 |
| refspatial_2d_reasoning_20260212_rinsed_v5 | refspatial | RefSpatial 训练集，和 RefSpatial-Bench 出自同一篇论文；point_2d JSON 模板是 Qwen 通用格式，不算证据 | 0/97 | 待定，暂未排除 | 460,657 |
| language_table_20250902 | mvpbench | MVPBench 的来源数据集（source_url 在 cosmos_reason2/mvpbench/ 下），问题是原数据集自带的 QA，和 MVPBench 题型不同 | 0/16035 | 不算 benchmark 数据 | 442,226 |
| clevrer_20250923 | mvpbench | MVPBench 的来源数据集（source_url 在 cosmos_reason2/mvpbench/ 下），问题是原数据集自带的 QA，和 MVPBench 题型不同 | 0/16035 | 不算 benchmark 数据 | 152,572 |
| intphys_20250829 | mvpbench | MVPBench 的来源数据集（source_url 在 cosmos_reason2/mvpbench/ 下），问题是原数据集自带的 QA，和 MVPBench 题型不同 | 0/16035 | 不算 benchmark 数据 | 30,000 |
| inflevel_lab_20250829 | mvpbench | MVPBench 的来源数据集（source_url 在 cosmos_reason2/mvpbench/ 下），问题是原数据集自带的 QA，和 MVPBench 题型不同 | 0/16035 | 不算 benchmark 数据 | 11,544 |
| star_20250923 | mvpbench | MVPBench 的来源数据集（source_url 在 cosmos_reason2/mvpbench/ 下），问题是原数据集自带的 QA，和 MVPBench 题型不同 | 0/16035 | 不算 benchmark 数据 | 45,731 |
| metropolis_its_20251119 | metropolisvqa_realworld、metropolistemporal_10fps | 同是交通监控领域，题型不同（计数 vs 选择题 / 时间定位） | 0/283、0/118 | 不算 benchmark 数据 | 232,359 |
| metropolis_warehouse_20251119 | warehousenearmiss | 仓储视频 caption，和 near-miss 判断任务不同 | 0/46 | 不算 benchmark 数据 | 1,748 |
| tl_agibot_fisheye_20250630 | temporallocalization | 机器人视频 caption，和事件时间定位任务不同 | 0/60 | 不算 benchmark 数据 | 157,726 |

### 已排除：重复版本

同一 collection 内去掉版本后缀后同名的数据集归为一个家族，只保留最新版本；旧版本抽样 2,000 条，至少一半 media_key 出现在保留版本里才算重复；quality_failed 一律排除。

| 数据集家族 | data_collection | 保留的版本 | 排除的版本数 | 排除的条数 |
|---|---|---|---|---|
| Openimages_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Openimages_multi_category_positive_detection_locate_anything_rinsed_v8 | 6 | 10,457,202 |
| Object365_multi_category_detectionv3_locate_anything | cosmos3_2d_grounding | Object365_multi_category_detectionv3_locate_anything_rinsed_v8_dedup_nosys | 6 | 9,409,614 |
| Object365_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Object365_multi_category_positive_detection_locate_anything_rinsed_v8 | 6 | 9,409,614 |
| Openimages_multi_category_detectionv3_locate_anything | cosmos3_2d_grounding | Openimages_multi_category_detectionv3_locate_anything_rinsed_v8_dedup_nosys | 5 | 8,714,335 |
| Object365_multi_category_detection_locate_anything | cosmos3_2d_grounding | Object365_multi_category_detection_locate_anything_rinsed_v8 | 5 | 7,841,345 |
| Object365_multi_category_detectionv2_locate_anything | cosmos3_2d_grounding | Object365_multi_category_detectionv2_locate_anything_rinsed_v8 | 5 | 7,841,345 |
| pixmo_pointing_fix | cosmos3_2d_grounding | pixmo_pointing_fix_20260212_rinsed_v8 | 4 | 7,457,407 |
| Openimages_groundingv2_locate_anything | cosmos3_2d_grounding | Openimages_groundingv2_locate_anything_rinsed_v8 | 5 | 7,140,122 |
| Openimages_multi_category_detectionv2_locate_anything | cosmos3_2d_grounding | Openimages_multi_category_detectionv2_locate_anything_rinsed_v8 | 4 | 6,971,468 |
| Openimages_single_category_detection_locate_anything | cosmos3_2d_grounding | Openimages_single_category_detection_locate_anything_rinsed_v8 | 4 | 6,971,468 |
| pointing_inhouse_v2_sgturn | spatial_g3d | pointing_inhouse_v2_sgturn_rinsed_v4 | 2 | 5,213,240 |
| IDLOCR_text_detection_locate_anything | cosmos3_2d_grounding | IDLOCR_text_detection_locate_anything_rinsed_v8 | 4 | 4,420,888 |
| Openimages_multi_category_detection_locate_anything | cosmos3_2d_grounding | Openimages_multi_category_detection_locate_anything_rinsed_v5 | 2 | 3,485,734 |
| open_images_det2nlp_2_qwen3_vl_format | cosmos3_2d_grounding | open_images_det2nlp_2_qwen3_vl_format_rinsed_v5 | 2 | 3,329,066 |
| open_images_det2nlp_1_qwen3_vl_format | cosmos3_2d_grounding | open_images_det2nlp_1_qwen3_vl_format_rinsed_v5 | 2 | 3,329,066 |
| Object365_single_category_detection_locate_anything | cosmos3_2d_grounding | Object365_single_category_detection_locate_anything_rinsed_v5 | 2 | 3,136,538 |
| erqa_oxe_grounding_format_converted | erqa | erqa_oxe_grounding_format_converted_rinsed_v8 | 7 | 3,059,964 |
| Flickr30k_grounding_locate_anything | cosmos3_2d_grounding | Flickr30k_grounding_locate_anything_rinsed_v8 | 4 | 2,660,644 |
| Publaynet_multi_category_layout_grounding_locate_anything | cosmos3_2d_grounding | Publaynet_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup_nosys | 7 | 2,349,722 |
| wilddet3d_synthetic_referring_grounding_uvd_20260825_g3dfmt | cosmos3_3d_grounding | wilddet3d_synthetic_referring_grounding_uvd_20260825_g3dfmt_v2 | 1 | 2,338,188 |
| vitra_2d_hand_pose | cosmos3_2d_grounding | vitra_2d_hand_pose_20260812_rinsed_v8 | 1 | 2,305,306 |
| Pixmo_points_pointing_locate_anything | cosmos3_2d_grounding | Pixmo_points_pointing_locate_anything_rinsed_v8 | 4 | 2,289,808 |
| molmoact_object | cosmos_reason2 | molmoact_object_20250918_rinsed_v6 | 2 | 2,142,678 |
| Object365_groundingv1_locate_anything | cosmos3_2d_grounding | Object365_groundingv1_locate_anything_rinsed_v8 | 5 | 2,039,955 |
| Publaynet_single_category_layout_grounding_locate_anything | cosmos3_2d_grounding | Publaynet_single_category_layout_grounding_locate_anything_rinsed_v8 | 6 | 2,014,064 |
| erqa_robopoint_format_converted | erqa | erqa_robopoint_format_converted_rinsed_v8 | 3 | 1,999,731 |
| mgrounding | cosmos3_2d_grounding | mgrounding_20260212_rinsed_v6 | 3 | 1,946,724 |
| v3det_detection | cosmos3_2d_grounding | v3det_detection_20260212_rinsed_v8 | 4 | 1,725,329 |
| UnSplash_groundingv1_locate_anything | cosmos3_2d_grounding | UnSplash_groundingv1_locate_anything_rinsed_v8 | 4 | 1,549,212 |
| human1m_tc | cosmos3_video | human1m_tc_20261107_v2 | 1 | 1,462,992 |
| Tablebank_layout_grounding_locate_anything | cosmos3_2d_grounding | Tablebank_layout_grounding_locate_anything_rinsed_v8 | 5 | 1,392,906 |
| robopoint_object_ref | cosmos3_2d_grounding | robopoint_object_ref_20260212_rinsed_v8 | 4 | 1,386,468 |
| robopoint_region_ref | cosmos3_2d_grounding | robopoint_region_ref_20260212_rinsed_v8 | 4 | 1,279,844 |
| Object365_pointing_locate_anything | cosmos3_2d_grounding | Object365_pointing_locate_anything_rinsed_v8 | 6 | 1,270,044 |
| Object365_dense_multi_category_detection_locate_anything | cosmos3_2d_grounding | Object365_dense_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | 7 | 1,218,140 |
| OpenImages_pointing_locate_anything | cosmos3_2d_grounding | OpenImages_pointing_locate_anything_rinsed_v8 | 5 | 1,208,080 |
| pointing_inhouse | spatial_g3d | pointing_inhouse_v2_rinsed_v8 | 4 | 1,113,277 |
| V3det_multi_category_detection_locate_anything | cosmos3_2d_grounding | V3det_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | 6 | 1,098,924 |
| molmoact_action | cosmos_reason2 | molmoact_action_20250918_rinsed_v6 | 1 | 1,071,526 |
| molmoact_combined | cosmos_reason2 | molmoact_combined_20250918_rinsed_v6 | 1 | 1,071,526 |
| Object365_dense_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Object365_dense_multi_category_positive_detection_locate_anything_rinsed_v8 | 6 | 1,044,120 |
| Blip3_text_grounding_locate_anything | cosmos3_2d_grounding | Blip3_text_grounding_locate_anything_rinsed_v5 | 2 | 1,028,291 |
| OpenImages_groundingv1_locate_anything | cosmos3_2d_grounding | OpenImages_groundingv1_locate_anything_rinsed_v5 | 2 | 939,434 |
| refspatial_2d_choice | cosmos3_2d_grounding | refspatial_2d_choice_20260212_rinsed_v5 | 2 | 921,314 |
| refspatial_2d_reasoning | cosmos3_2d_grounding | refspatial_2d_reasoning_20260212_rinsed_v5 | 2 | 921,233 |
| Object365_dense_single_category_detection_locate_anything | cosmos3_2d_grounding | Object365_dense_single_category_detection_locate_anything_rinsed_v8 | 5 | 870,100 |
| erqa_oxe_grounding_format_converted_matched_v6a | erqa | erqa_oxe_grounding_format_converted_matched_v6a_v5 | 2 | 860,000 |
| metropolis_2d-astro_training | cosmos_reason2 | metropolis_2d-astro_training_20260205_rinsed_v8 | 4 | 831,572 |
| Deepfashion2_single_category_dectection_locate_anything | cosmos3_2d_grounding | Deepfashion2_single_category_dectection_locate_anything_rinsed_v6 | 4 | 767,872 |
| droid_object | cosmos_reason2 | droid_object_20251027_rinsed_v6 | 2 | 754,094 |
| V3det_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | V3det_multi_category_positive_detection_locate_anything_rinsed_v8 | 4 | 732,672 |
| V3det_single_category_detection_locate_anything | cosmos3_2d_grounding | V3det_single_category_detection_locate_anything_rinsed_v8 | 4 | 732,290 |
| open_loop_image_prompt_upsampler_k19 | open_loop_image_prompt_upsampler | open_loop_image_prompt_upsampler_k19_v4 | 3 | 696,110 |
| robot_tc | cosmos3_video | robot_tc_20261107_v2 | 1 | 683,472 |
| wilddet3d_synthetic_category_grounding_uvd_20260825_g3dfmt | cosmos3_3d_grounding | wilddet3d_synthetic_category_grounding_uvd_20260825_g3dfmt_v2 | 1 | 649,945 |
| Egoobjects_multi_category_detection_locate_anything | cosmos3_2d_grounding | Egoobjects_multi_category_detection_locate_anything_rinsed_v9_quality_kept | 9 | 640,242 |
| human1m_tg_qa | cosmos3_video | human1m_tg_qa_20261107_v2 | 1 | 592,228 |
| Bdd100k_multi_category_detection_locate_anything | cosmos3_2d_grounding | Bdd100k_multi_category_detection_locate_anything_rinsed_v9_quality_kept | 9 | 577,962 |
| Doclaynet_multi_category_layout_grounding_locate_anything | cosmos3_2d_grounding | Doclaynet_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup_nosys | 7 | 485,405 |
| refcoco_plus | cosmos3_2d_grounding | refcoco_plus_20260212_rinsed_v8 | 4 | 480,752 |
| Egoobjects_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Egoobjects_multi_category_positive_detection_locate_anything_rinsed_v8 | 6 | 473,370 |
| robot_tg_qa | cosmos3_video | robot_tg_qa_20261108_v2 | 1 | 430,065 |
| Bdd100k_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Bdd100k_multi_category_positive_detection_locate_anything_rinsed_v8 | 6 | 420,000 |
| wilddet3d_synthetic_box_grounding_uvd_20260825_g3dfmt | cosmos3_3d_grounding | wilddet3d_synthetic_box_grounding_uvd_20260825_g3dfmt_v2 | 1 | 414,273 |
| Partimagenetpp_single_category_detection_locate_anything | cosmos3_2d_grounding | Partimagenetpp_single_category_detection_locate_anything_rinsed_v6 | 4 | 407,180 |
| lvis | cosmos3_2d_grounding | lvis_v1_20260212_rinsed_v8 | 4 | 395,046 |
| Paco_lvis_multi_category_detection_locate_anything | cosmos3_2d_grounding | Paco_lvis_multi_category_detection_locate_anything_rinsed_v9_quality_kept | 9 | 380,246 |
| droid_combined | cosmos_reason2 | droid_combined_20251027_rinsed_v6 | 1 | 379,212 |
| droid_action | cosmos_reason2 | droid_action_20251027_rinsed_v6 | 1 | 379,212 |
| OCR_dense_text_detection_locate_anything | cosmos3_2d_grounding | OCR_dense_text_detection_locate_anything_rinsed_v8 | 6 | 347,575 |
| Doclaynet_single_category_layout_grounding_locate_anything | cosmos3_2d_grounding | Doclaynet_single_category_layout_grounding_locate_anything_rinsed_v8 | 5 | 345,927 |
| erqa_roboafford_pixmo_format_converted | erqa | erqa_roboafford_pixmo_format_converted_rinsed_v8 | 2 | 323,408 |
| refcocog | cosmos3_2d_grounding | refcocog_20260212_rinsed_v8 | 4 | 322,048 |
| Refcocog_grounding_locate_anything | cosmos3_2d_grounding | Refcocog_grounding_locate_anything_rinsed_v8 | 4 | 322,048 |
| wilddet3d_essential_referring_grounding_uvd_20260825_g3dfmt | cosmos3_3d_grounding | wilddet3d_essential_referring_grounding_uvd_20260825_g3dfmt_v2 | 1 | 277,654 |
| paco_lvis | cosmos3_2d_grounding | paco_lvis_20260212_rinsed_v6 | 3 | 243,975 |
| Paco_lvis_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Paco_lvis_multi_category_positive_detection_locate_anything_rinsed_v8 | 5 | 228,950 |
| pixmo_point_explanations | cosmos3_2d_grounding | pixmo_point_explanations_20260212_rinsed_v6 | 3 | 209,101 |
| erqa_roborefit_format_converted | erqa | erqa_roborefit_format_converted_rinsed_v8 | 5 | 184,575 |
| Pixmo-count_pointing_locate_anything | cosmos3_2d_grounding | Pixmo-count_pointing_locate_anything_rinsed_v8 | 5 | 171,475 |
| lsi108k_train | cosmos35_mtv_grounding | lsi108k_train_v3 | 2 | 166,403 |
| Nuimages_multi_category_detection_locate_anything | cosmos3_2d_grounding | Nuimages_multi_category_detection_locate_anything_rinsed_v5 | 2 | 134,540 |
| cosmos_upsampler_sft_gen_us4.2_t2v_only_dv4.2.0_distill_opus_kl | cosmos_upsampler_sft | cosmos_upsampler_sft_gen_us4.2_t2v_only_dv4.2.0_distill_opus_kl_v2 | 1 | 133,998 |
| Roboafford_grounding_locate_anything | cosmos3_2d_grounding | Roboafford_grounding_locate_anything_rinsed_v5 | 2 | 129,028 |
| sav_boxtrack_train | cosmos35_temporal | sav_boxtrack_train_20260731_v3 | 1 | 128,828 |
| RoboAfford_pointing_locate_anything | cosmos3_2d_grounding | RoboAfford_pointing_locate_anything_rinsed_v5 | 2 | 125,606 |
| Nuimages_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Nuimages_multi_category_positive_detection_locate_anything_rinsed_v5 | 2 | 120,554 |
| LSVT_text_detection_locate_anything | cosmos3_2d_grounding | LSVT_text_detection_locate_anything_rinsed_v8 | 4 | 119,968 |
| cosmos_upsampler_sft_gen_us4.2_i2v_only_dv4.2.0_distill_opus_kl | cosmos_upsampler_sft | cosmos_upsampler_sft_gen_us4.2_i2v_only_dv4.2.0_distill_opus_kl_v2 | 1 | 115,967 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 115,921 |
| Art_text_detection_locate_anything | cosmos3_2d_grounding | Art_text_detection_locate_anything_rinsed_v5 | 2 | 110,640 |
| Paco_ego4d_multi_category_detection_locate_anything | cosmos3_2d_grounding | Paco_ego4d_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | 7 | 109,669 |
| understanding_common_sense | cosmos_reason2 | understanding_common_sense_20251119_filtered | 1 | 99,000 |
| coohom_category_grounding_hirescropk_part1_uvd_20260901_g3dfmt | cosmos3_3d_grounding | coohom_category_grounding_hirescropk_part1_uvd_20260901_g3dfmt_v2 | 1 | 98,456 |
| ref3coco | cosmos3_2d_grounding | ref3coco_20260212_rinsed_v8 | 4 | 97,628 |
| open_loop_image_prompt_upsampler_k9 | open_loop_image_prompt_upsampler | open_loop_image_prompt_upsampler_k9_v4 | 3 | 96,567 |
| blender_video_to_3d | blender_video_to_3d | blender_video_to_3d_v9 | 5 | 96,386 |
| Paco_ego4d_multi_category_positive_detection_locate_anything | cosmos3_2d_grounding | Paco_ego4d_multi_category_positive_detection_locate_anything_rinsed_v8 | 6 | 94,002 |
| erqa_roboafford_lvis_format_converted | erqa | erqa_roboafford_lvis_format_converted_rinsed_v8 | 2 | 91,580 |
| coohom_category_grounding_hirescropk_part2_uvd_20260901_g3dfmt | cosmos3_3d_grounding | coohom_category_grounding_hirescropk_part2_uvd_20260901_g3dfmt_v2 | 1 | 89,036 |
| TextOCR_text_detection_locate_anything | cosmos3_2d_grounding | TextOCR_text_detection_locate_anything_rinsed_v8 | 4 | 87,112 |
| wilddet3d_essential_category_grounding_uvd_20260825_g3dfmt | cosmos3_3d_grounding | wilddet3d_essential_category_grounding_uvd_20260825_g3dfmt_v2 | 1 | 84,413 |
| ReCTS_text_detection_locate_anything | cosmos3_2d_grounding | ReCTS_text_detection_locate_anything_rinsed_v8 | 4 | 79,992 |
| Crowdhuman_single_category_detection_locate_anything | cosmos3_2d_grounding | Crowdhuman_single_category_detection_locate_anything_rinsed_v8 | 5 | 75,000 |
| Humanpart_single_category_detection_locate_anything | cosmos3_2d_grounding | Humanpart_single_category_detection_locate_anything_rinsed_v8 | 5 | 74,810 |
| Humanref_pointing_locate_anything | cosmos3_2d_grounding | Humanref_pointing_locate_anything_rinsed_v5 | 2 | 74,091 |
| ypang_vqa_oe_agentic_kimi_sage | ypang_vqa_agentic_kimi | ypang_vqa_oe_agentic_kimi_sage_v4 | 3 | 73,833 |
| Humanref_grounding_locate_anything | cosmos3_2d_grounding | Humanref_grounding_locate_anything_rinsed_v5 | 2 | 73,811 |
| pixmo_count | cosmos3_2d_grounding | pixmo_count_20260212_rinsed_v8 | 4 | 73,524 |
| reasoning_common_sense | cosmos_reason2 | reasoning_common_sense_20251119_filtered | 1 | 59,302 |
| v7w_pointing_qwen3_vl_format | cosmos3_2d_grounding | v7w_pointing_qwen3_vl_format_rinsed_v5 | 2 | 51,465 |
| coohom_mmsi_train | cosmos35_mtv_grounding | coohom_mmsi_train_v2_20260820 | 1 | 50,000 |
| wilddet3d_essential_box_grounding_uvd_20260825_g3dfmt | cosmos3_3d_grounding | wilddet3d_essential_box_grounding_uvd_20260825_g3dfmt_v2 | 1 | 49,593 |
| multiview_reasoning_instruct_drive | multiview_reasoning_instruct | multiview_reasoning_instruct_drive_v2 | 1 | 48,854 |
| OWDOD_single_category_detection_locate_anything | cosmos3_2d_grounding | OWDOD_single_category_detection_locate_anything_rinsed_v8 | 6 | 48,006 |
| aetc_v0.4 | reasoner_capabilities | aetc_v0.4_20260417 | 1 | 44,029 |
| sims_vsi | spatial_g3d | sims_vsi_v1 | 1 | 42,085 |
| OWDOD_pointing_locate_anything | cosmos3_2d_grounding | OWDOD_pointing_locate_anything_rinsed_v8 | 5 | 40,005 |
| RCTW_text_detection_locate_anything | cosmos3_2d_grounding | RCTW_text_detection_locate_anything_rinsed_v8 | 5 | 39,930 |
| ypang_vqa_agentic_kimi_plm | ypang_vqa_agentic_kimi | ypang_vqa_agentic_kimi_plm_v4 | 3 | 38,480 |
| ypang_vqa_agentic_kimi_lcq | ypang_vqa_agentic_kimi | ypang_vqa_agentic_kimi_lcq_v4 | 3 | 33,871 |
| embodied_r1_fsd_merged | spatial_g3d | embodied_r1_fsd_merged_rinsed_v8 | 1 | 32,790 |
| Cdla_multi_category_layout_grounding_locate_anything | cosmos3_2d_grounding | Cdla_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup_nosys | 6 | 30,000 |
| omni3d_category_grounding_uvd_20260825_g3dfmt | cosmos3_3d_grounding | omni3d_category_grounding_uvd_20260825_g3dfmt_v2 | 1 | 29,652 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 1 | 29,321 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 29,321 |
| ypang_vqa_agentic_kimi_sage | ypang_vqa_agentic_kimi | ypang_vqa_agentic_kimi_sage_v4 | 3 | 29,277 |
| ypang_vsearch_agentic_kimi_sage_spans | ypang_vsearch_agentic_kimi | ypang_vsearch_agentic_kimi_sage_spans_v4 | 3 | 28,364 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything | cosmos3_2d_grounding | Tabrecset_chinese_three-line_layout_grounding_locate_anything_rinsed_v8 | 5 | 27,453 |
| Cdla_single_layout_grounding_locate_anything | cosmos3_2d_grounding | Cdla_single_layout_grounding_locate_anything_rinsed_v8 | 5 | 25,000 |
| ypang_vqa_agentic_kimi_videomarathon | ypang_vqa_agentic_kimi | ypang_vqa_agentic_kimi_videomarathon_v4 | 3 | 24,654 |
| Tabrecset_chinese_all-line_layout_grounding_locate_anything | cosmos3_2d_grounding | Tabrecset_chinese_all-line_layout_grounding_locate_anything_rinsed_v8 | 4 | 22,073 |
| Tabrecset_chinese_no-line_layout_grounding_locate_anything | cosmos3_2d_grounding | Tabrecset_chinese_no-line_layout_grounding_locate_anything_rinsed_v8 | 4 | 21,965 |
| M6doc_multi_category_layout_grounding_locate_anything | cosmos3_2d_grounding | M6doc_multi_category_layout_grounding_locate_anything_rinsed_v6 | 4 | 21,792 |
| M6doc_single_category_layout_grounding_locate_anything | cosmos3_2d_grounding | M6doc_single_category_layout_grounding_locate_anything_rinsed_v6 | 4 | 21,792 |
| Tabrecset_english_all-line_layout_grounding_locate_anything | cosmos3_2d_grounding | Tabrecset_english_all-line_layout_grounding_locate_anything_rinsed_v8 | 4 | 21,087 |
| ypang_vqa_agentic_kimi_youtubecc | ypang_vqa_agentic_kimi | ypang_vqa_agentic_kimi_youtubecc_v4 | 3 | 20,733 |
| Tabrecset_english_three-line_layout_grounding_locate_anything | cosmos3_2d_grounding | Tabrecset_english_three-line_layout_grounding_locate_anything_rinsed_v8 | 4 | 20,278 |
| Tabrecset_english_no-line_layout_grounding_locate_anything | cosmos3_2d_grounding | Tabrecset_english_no-line_layout_grounding_locate_anything_rinsed_v8 | 4 | 20,278 |
| MOT20_single_category_detection_locate_anything | cosmos3_2d_grounding | MOT20_single_category_detection_locate_anything_rinsed_v5 | 2 | 17,862 |
| MOT20_pointing_locate_anything | cosmos3_2d_grounding | MOT20_pointing_locate_anything_rinsed_v5 | 2 | 17,862 |
| Heirtext_text_detection_locate_anything | cosmos3_2d_grounding | Heirtext_text_detection_locate_anything_rinsed_v5 | 2 | 16,544 |
| human_annotation_ocr_ground_aug_tables_mixprompts | nemotron_nano_v2_vl_sft | human_annotation_ocr_ground_aug_tables_mixprompts_v3 | 1 | 14,232 |
| spatialsense | cosmos3_2d_grounding | spatialsense_20260212_rinsed_v5 | 2 | 13,182 |
| agentic_robotics_dsh_solve_libero | agentic_robotics_dsh_solve | agentic_robotics_dsh_solve_libero_20261213 | 1 | 12,956 |
| agentic_robotics_dsh_solve_libero_div | agentic_robotics_dsh_solve | agentic_robotics_dsh_solve_libero_div_20261213 | 1 | 12,956 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 1 | 12,307 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 12,307 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 12,249 |
| MOT17_single_category_detection_locate_anything | cosmos3_2d_grounding | MOT17_single_category_detection_locate_anything_rinsed_v5 | 2 | 10,632 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 1 | 10,256 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 10,256 |
| erqa_data_factory_20260822_strat10k_clean2 | cosmos_reason_erqa_factory | erqa_data_factory_20260822_strat10k_clean2_nosys | 1 | 10,217 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 10,205 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 10,109 |
| spatial_reasoning_qa_freespace | spatial_intelligence | spatial_reasoning_qa_freespace_v1 | 1 | 9,730 |
| tables_ocr_augmented | nemotron_nano_v2_vl_sft | tables_ocr_augmented_v3 | 2 | 8,566 |
| human_annotation_2_ocr_ground_aug_tables_mixprompts | nemotron_nano_v2_vl_sft | human_annotation_2_ocr_ground_aug_tables_mixprompts_v2 | 1 | 8,461 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 1 | 5,711 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 5,711 |
| WildReceipt_text_detection_locate_anything | cosmos3_2d_grounding | WildReceipt_text_detection_locate_anything_rinsed_v8 | 4 | 5,068 |
| refcocog_s | cosmos3_2d_grounding | refcocog_s_formatted_20260212_rinsed_v8 | 4 | 4,084 |
| SROIE_text_detection_locate_anything | cosmos3_2d_grounding | SROIE_text_detection_locate_anything_rinsed_v8 | 5 | 3,520 |
| Cocotextv2_text_detection_locate_anything | cosmos3_2d_grounding | Cocotextv2_text_detection_locate_anything_rinsed_v5 | 2 | 2,960 |
| ICDAR2015_text_detection_locate_anything | cosmos3_2d_grounding | ICDAR2015_text_detection_locate_anything_rinsed_v5 | 2 | 1,986 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 1 | 1,394 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 1,394 |
| ICDAR2013_text_detection_locate_anything | cosmos3_2d_grounding | ICDAR2013_text_detection_locate_anything_rinsed_v8 | 5 | 1,145 |
| cosmos3_identity | model_identity | cosmos3_identity_v3 | 1 | 1,000 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 626 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 1 | 250 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt | cosmos_reason2_natural_terms_20260708_v2 | av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 1 | 250 |

名字像版本、但 media_key 重合不到一半（未排除）：

| dataset_name | 保留版本 | media_key 重合 | conversation 数 |
|---|---|---|---|
| pointing_inhouse_v3 | pointing_inhouse_v2_rinsed_v8 | 0% | 275,903 |
| sav_boxtrack_train_20260731 | sav_boxtrack_train_20260731_v3 | 34% | 128,828 |
| t2i_user_upsample_only_kimi_k3_v2 | t2i_user_upsample_only_kimi_k3_v3 | 0% | 106,257 |
| gqa_20260212 | gqa_updated_new_20260212 | 0% | 72,140 |
| allangles_viewspatial_final_20261003_v1_k3direct_v1 | allangles_viewspatial_final_20261003_v1_k3direct_v2 | 0% | 52,994 |
| t2i_user_iterative_kimi_k3_v2 | t2i_user_iterative_kimi_k3_v3 | 0% | 47,151 |
| vsi_inhouse_v2 | vsi_inhouse_v4 | 0% | 43,567 |
| vsi_inhouse_v3 | vsi_inhouse_v4 | 0% | 43,567 |
| tl_2dvlm_20250627 | tl_2dvlm_20251121 | 0% | 34,671 |
| spatial_qa_u1_f4f8_20261004_v1_k3direct_v1 | spatial_qa_u1_f4f8_20261004_v1_k3direct_v2 | 0% | 25,449 |
| next_subtask_part1_v1 | next_subtask_part1_v2 | 0% | 21,040 |
| tl_2dvlm_recaption_20250627 | tl_2dvlm_recaption_20251121 | 0% | 19,002 |
| s12_agentic_s2v2_wam_20261116 | s12_agentic_s2v2_wam_v2_20261117 | 0% | 11,309 |
| vsi_video_arkit_coohom_20261004_v1 | vsi_video_arkit_coohom_20261005_v3 | 0% | 10,639 |
| mecka_dense_caption_20260413 | mecka_dense_caption_20260903 | 0% | 10,074 |
| s12_agentic_s2v2_oracle_20261116 | s12_agentic_s2v2_oracle_v2_20261117 | 0% | 9,706 |
| vsr_ext_20260212 | vsr_20260212 | 0% | 6,202 |
| erqa_real_robot_yam_f24f25f26_20261123_v1 | erqa_real_robot_yam_f24f25f26_20261124_v2 | 0% | 6,000 |
| agentic_robotics_dsh_solve_simdojo_20261212 | agentic_robotics_dsh_solve_simdojo_20261213 | 0% | 5,694 |
| agentic_robotics_dsh_solve_simdojo_div_20261212 | agentic_robotics_dsh_solve_simdojo_div_20261213 | 0% | 5,694 |
| vsi_multiimage_arkit_coohom_20261117_v1_k3direct_v1 | vsi_multiimage_arkit_coohom_20261117_v1_k3direct_v2 | 0% | 4,562 |
| s12_agentic_s2v2_wam_prompt_lean_20261116 | s12_agentic_s2v2_wam_prompt_lean_v2_20261117 | 0% | 3,770 |
| erqa_data_factory_20260812 | erqa_data_factory_20260822 | 0% | 3,709 |
| s12_agentic_s2v2_oracle_prompt_lean_20261116 | s12_agentic_s2v2_oracle_prompt_lean_v2_20261117 | 0% | 3,229 |
| gqa_s_ext_20260212 | gqa_s_20260212 | 0% | 2,954 |
| s12_agentic_s2v2_dagger_20261116 | s12_agentic_s2v2_dagger_v2_20261117 | 0% | 2,575 |
| cosmos3_identity | cosmos3_identity_v3 | 0% | 1,000 |
| s12_agentic_s2v2_dagger_prompt_lean_20261116 | s12_agentic_s2v2_dagger_prompt_lean_v2_20261117 | 0% | 854 |

## 按 media_type

| media_type | 数据集数 | conversation 数 | 占比 |
|---|---|---|---|
| image | 2452 | 454,492,393 | 64.8% |
| text | 323 | 164,063,859 | 23.4% |
| video | 492 | 51,580,478 | 7.4% |
| 未标注 | 229 | 29,817,848 | 4.3% |
| interleaved | 6 | 1,332,391 | 0.2% |

## 按 data_collection（按 conversation 数降序）

| data_collection | 数据集数 | conversation 数 | fragment 数 | fragment 范围 | media_type |
|---|---|---|---|---|---|
| cosmos3_2d_grounding | 525 | 186,085,818 | 3,358 | 571–47174 | image 525 |
| cosmos3_video | 205 | 51,387,185 | 1,493 | 375–47166 | video 149、未标注 55、image 1 |
| nemotron_nano_v2_vl_sft | 238 | 37,168,766 | 399 | 0–4153 | image 169、video 42、text 23、未标注 4 |
| nemotron_cascade_2_sft | 11 | 36,250,150 | 1,176 | 23029–28988 | text 11 |
| kimi_distill_pretrain | 150 | 29,600,440 | 969 | 26673–29618 | image 116、text 34 |
| cosmos_reason2 | 195 | 25,095,200 | 631 | 490–30931 | video 150、image 30、未标注 15 |
| nemotron_cascade_2_sft_dedup | 10 | 24,077,215 | 1,127 | 27621–28747 | text 10 |
| perceptionbench_1217 | 16 | 21,459,708 | 438 | 47767–48204 | image 16 |
| valley_stage1p5 | 525 | 21,347,031 | 933 | 25250–26538 | image 525 |
| synthetic_math_datasets | 3 | 20,100,124 | 23 | 2655–7708 | image 2、未标注 1 |
| cosmos3_3d_grounding | 54 | 18,461,043 | 223 | 6805–47318 | image 54 |
| roboflow_hubble | 53 | 17,084,435 | 367 | 31701–47667 | image 53 |
| reasoner_capabilities | 65 | 15,310,053 | 156 | 1503–30854 | image 47、video 15、未标注 2、interleaved 1 |
| spatial_g3d | 44 | 14,588,972 | 1,490 | 1344–30989 | image 34、未标注 5、video 4、interleaved 1 |
| valley_stage2 | 159 | 12,305,507 | 358 | 25249–26539 | image 152、text 7 |
| nemotron_3p5_sft | 89 | 12,213,049 | 985 | 24218–27620 | text 89 |
| nemotron_cascade3 | 5 | 11,979,574 | 5,426 | 35923–41397 | text 5 |
| nemotron_cascade3_bycat_staging | 25 | 11,967,652 | 5,439 | 41430–46868 | text 25 |
| erqa | 37 | 11,153,579 | 192 | 1590–31068 | image 37 |
| nemotron_cascade3_part2 | 1 | 10,444,502 | 3,900 | 32023–35922 | text 1 |
| cosmos_upsampler_sft | 21 | 9,831,344 | 87 | 1835–4031 | text 11、image 4、未标注 4、interleaved 2 |
| nemotron3_general_reasoning_dss_20260917 | 41 | 9,673,705 | 6,061 | 10195–16566 | text 41 |
| multi_reference_image_generation | 34 | 9,301,091 | 945 | 8391–48247 | image 34 |
| metric_depth_training | 61 | 8,059,035 | 1,252 | 16193–46871 | image 61 |
| molparser_7m | 5 | 7,832,037 | 12 | 1662–1673 | image 5 |
| hao_synth_table_formula_chart_fix_0611 | 6 | 5,584,959 | 60 | 25189–25248 | image 6 |
| cosmos3_interleave | 120 | 5,201,510 | 120 | 1600–2795 | image 60、未标注 60 |
| metric_depth_training_legacy_depth_only | 7 | 4,334,065 | 868 | 17089–17974 | image 7 |
| visual_critic | 32 | 3,418,696 | 32 | 4167–7144 | image 32 |
| kimi_distill_posttrain_gt_cond | 18 | 3,263,842 | 44 | 28843–28886 | image 18 |
| spatial_intelligence | 21 | 3,175,522 | 55 | 1596–18960 | image 18、未标注 3 |
| nemotron3_lc_agent_dss_20260921 | 32 | 2,743,634 | 281 | 16582–16990 | text 32 |
| kimi_distill_posttrain_judged | 28 | 2,652,230 | 55 | 26543–26672 | video 23、image 5 |
| cosmos3_nav | 1 | 2,481,102 | 260 | 7718–7977 | image 1 |
| visual_critic_reasoning | 16 | 2,064,189 | 16 | 7980–7995 | image 16 |
| visual_critic_desc | 14 | 1,920,177 | 14 | 8241–8277 | image 14 |
| kimi_distill_posttrain_verifiable | 49 | 1,607,170 | 72 | 26542–26649 | video 34、image 14、interleaved 1 |
| cosmos35_temporal | 7 | 1,567,174 | 25 | 7093–8309 | image 7 |
| tal_stem | 12 | 1,559,284 | 12 | 662–1057 | text 7、image 5 |
| nemotron_cascade3_part1 | 4 | 1,529,338 | 948 | 29676–30626 | text 4 |
| image_editing_prompt_upsampling | 3 | 1,492,548 | 17 | 30649–31819 | image 3 |
| cosmos35_mtv_grounding | 17 | 1,451,449 | 17 | 6803–21592 | image 17 |
| open_loop_image_prompt_upsampler | 9 | 1,403,210 | 286 | 28919–30754 | text 9 |
| robotics_2d | 3 | 1,325,020 | 28 | 47443–47470 | image 3 |
| cosmos35_aoi | 34 | 1,306,572 | 34 | 8000–8390 | image 34 |
| cosmos_reason_erqa_factory | 144 | 1,222,925 | 144 | 7588–18958 | image 144 |
| multimath_300k | 1 | 1,194,464 | 2 | 2112–2113 | image 1 |
| cosmos_camera_motion | 2 | 1,163,755 | 65 | 3586–7080 | video 2 |
| cosmos_reason2_natural_terms_20260708_v2 | 62 | 1,111,093 | 103 | 4321–8321 | 未标注 51、video 11 |
| cosmos3_action_understanding | 3 | 950,039 | 3 | 7637–7639 | image 3 |
| cosmos3_track3d | 3 | 836,893 | 3 | 8301–8303 | image 3 |
| video_upsampling | 10 | 753,833 | 126 | 28991–31984 | image 10 |
| multiview_reasoning_agentic_dsh_qwen | 6 | 563,254 | 116 | 31016–31956 | image 6 |
| avp_hl_v0126_visualizer_20260807_v1 | 1 | 554,097 | 1 | 7264–7264 | 未标注 1 |
| avp_hl_v0126_full554_mr8648_natterm_ref_visualizer_20260814_v2 | 1 | 554,089 | 17 | 7673–7689 | 未标注 1 |
| avp_hl_v0126_full554_mr8648_natterm_exact554089_shard_candidate_20260820_v2 | 1 | 554,089 | 17 | 8047–8063 | 未标注 1 |
| avp_hl_v0126_full554_mr8648_natterm_exact554089_20260813_v2 | 1 | 554,089 | 17 | 8153–8169 | 未标注 1 |
| cosmos35_multiview_spatial | 5 | 535,038 | 5 | 19552–30629 | image 3、video 2 |
| perception_agentic_dsh_qwen | 1 | 488,175 | 98 | 47669–47766 | image 1 |
| closed_loop_image_prompt_upsampler | 6 | 447,024 | 91 | 30755–46895 | image 6 |
| agentic_text_sft_20260922 | 7 | 442,186 | 98 | 16991–17088 | text 7 |
| nemotron_instruction_following_chat_v1 | 2 | 430,978 | 5 | 969–973 | text 2 |
| multiview_reasoning_thinking_direct_k3 | 4 | 430,145 | 87 | 31069–31229 | image 4 |
| ypang_vqa_agentic_kimi | 24 | 294,205 | 24 | 29024–30648 | image 24 |
| cs20_full20_matched_exploded114516_visualizer_20260814_v1 | 2 | 229,032 | 8 | 7690–7697 | 未标注 2 |
| cs20_full20_matched_visualizer_20260811_v1 | 2 | 225,280 | 8 | 7531–7538 | 未标注 2 |
| t2i_user_upsample_only_kimi_k3 | 2 | 212,465 | 25 | 28889–29234 | image 2 |
| cosmos3_vfm | 1 | 209,978 | 1 | 1466–1466 | video 1 |
| cosmos3_vfm_video_captioning | 26 | 209,977 | 26 | 1476–1501 | video 26 |
| cosmos_reason2_natural_terms_20260708_v1 | 11 | 208,365 | 50 | 4271–4320 | video 11 |
| cosmos35_erqa | 11 | 197,198 | 11 | 8376–30664 | image 11 |
| robotics_next_subtask | 8 | 194,918 | 44 | 47329–48351 | image 8 |
| multiview_prompt_upsampling_20261201 | 12 | 186,358 | 97 | 31820–31916 | image 12 |
| multiview_reasoning | 6 | 183,127 | 40 | 28894–29023 | image 6 |
| visual_action_critic | 2 | 153,596 | 32 | 48315–48346 | image 2 |
| blender_video_to_3d | 6 | 130,041 | 24 | 31985–47476 | image 6 |
| nemotron_sft_safety_v2 | 2 | 129,250 | 2 | 28989–28990 | text 2 |
| cosmos35_camera_motion | 3 | 120,480 | 12 | 16567–19543 | image 3 |
| multiview_reasoning_instruct | 2 | 118,653 | 24 | 31212–31930 | image 2 |
| avp_hl_v0126_mr8648_natterm_exploded114516_visualizer_20260814_v1 | 1 | 114,516 | 4 | 7655–7658 | 未标注 1 |
| avp_hl_v0126_raw_matched_exploded114516_visualizer_20260814_v1 | 1 | 114,516 | 4 | 7659–7662 | 未标注 1 |
| avp_hl_v0126_mr8648_forensic7270_exploded114516_visualizer_20260814_v1 | 1 | 114,516 | 4 | 7663–7666 | 未标注 1 |
| avp_hl_v0126_mr8648_extended7270_replica_exploded114516_visualizer_20260820_v1 | 1 | 114,516 | 4 | 8043–8046 | 未标注 1 |
| multi_reference_native_upsample | 7 | 114,034 | 8 | 30633–30641 | image 7 |
| mmsivsi_v1_extension | 2 | 113,837 | 2 | 30632–30636 | interleaved 1、image 1 |
| avp_hl_v0126_mr8648_natterm_visualizer_20260813_v1 | 1 | 112,640 | 4 | 7643–7646 | 未标注 1 |
| avp_hl_v0126_raw_matched_visualizer_20260813_v1 | 1 | 112,640 | 4 | 7647–7650 | 未标注 1 |
| avp_hl_v0126_mr8648_forensic7270_visualizer_20260813_v1 | 1 | 112,640 | 4 | 7651–7654 | 未标注 1 |
| avp_hl_v0126_mr8648_extended7270_replica_visualizer_20260820_v1 | 1 | 112,640 | 4 | 8039–8042 | 未标注 1 |
| cosmos35_av | 1 | 98,812 | 20 | 30665–30684 | video 1 |
| cosmos35_spatial_qa | 3 | 95,180 | 3 | 25122–30627 | image 3 |
| t2i_user_iterative_kimi_k3 | 2 | 92,923 | 12 | 28892–29244 | image 2 |
| deepvision_103k_v1 | 2 | 92,491 | 4 | 10165–10168 | image 2 |
| mads_temporal_distill | 3 | 87,349 | 3 | 25184–27601 | 未标注 3 |
| cs20_raw22_legacy_visualizer_repair_20260815_v1 | 2 | 80,000 | 8 | 7709–7716 | 未标注 2 |
| avp_hl_v0126_mr8648_natterm_candidate_only78848_visualizer_20260814_v1 | 1 | 78,848 | 3 | 7667–7669 | 未标注 1 |
| avp_hl_v0126_raw_matched_candidate_only78848_visualizer_20260814_v1 | 1 | 78,848 | 3 | 7670–7672 | 未标注 1 |
| agentic_robotics_dsh_solve | 8 | 71,180 | 60 | 47189–48280 | image 8 |
| aa3d_prod_v2_0_4 | 1 | 65,939 | 129 | 47502–47630 | image 1 |
| cosmos35_mmsi_v3 | 13 | 64,168 | 13 | 19540–19554 | image 13 |
| s12_agentic_s2v2 | 12 | 62,632 | 96 | 29165–29302 | image 12 |
| agenttraj_kimi_image_editing | 1 | 60,783 | 13 | 47350–47362 | image 1 |
| nemotron_s9k_mm_safety_sft | 1 | 49,558 | 10 | 47175–47184 | image 1 |
| jussilva_blender_agentic_cap186 | 1 | 43,563 | 17 | 31957–31973 | image 1 |
| cosmos35_vsi_video | 5 | 43,544 | 5 | 25117–30628 | image 3、video 2 |
| qwen35_distill_posttrain | 2 | 40,428 | 2 | 28887–28888 | video 2 |
| ypang_vsearch_agentic_kimi | 4 | 37,771 | 4 | 29031–30642 | image 4 |
| s12_agentic_s2v3 | 3 | 31,161 | 42 | 29303–29345 | image 3 |
| aa3d_prod_v1_2_2_train | 1 | 30,320 | 31 | 41399–41429 | image 1 |
| mathnet_v0 | 3 | 29,342 | 3 | 2083–2085 | image 2、text 1 |
| autohue_human_v1 | 4 | 27,128 | 4 | 3582–4497 | video 4 |
| cosmos_reason2_av11_ready_repairs_20260714_v1 | 5 | 22,740 | 26 | 4503–4528 | video 5 |
| forensicrepair_extended_20000_clean_option2_collection_20260818_v1 | 1 | 20,000 | 1 | 7979–7979 | 未标注 1 |
| av11r69n3p_12_forensic_c7270_20260727_v1 | 2 | 14,540 | 2 | 7161–7163 | 未标注 2 |
| cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | 3 | 12,250 | 5 | 4464–4468 | video 3 |
| cosmos_reason2_av11_reasoning_d2_20260718_v1 | 1 | 10,240 | 11 | 6338–6348 | video 1 |
| cosmos_reason2_av11_collision_r1_20260720_v1 | 1 | 10,240 | 11 | 6352–6362 | video 1 |
| cosmos_reason2_natural_terms_cotmetar1_20260713_v1 | 1 | 10,240 | 11 | 6367–6377 | video 1 |
| cosmos_reason2_av11_caption_human_r3_20260715_v1 | 1 | 10,210 | 11 | 5425–5435 | video 1 |
| av_forensic_repair_sys2usr_20260804_v1 | 1 | 7,270 | 1 | 7165–7165 | 未标注 1 |
| av_forensic_repair_sys2usr_singleturn_20260806_v1 | 1 | 7,270 | 1 | 7256–7256 | 未标注 1 |
| agentic_robotics_stirrup | 2 | 6,232 | 21 | 48248–48296 | image 2 |
| cosmos_reason2_av11_common_sense_repair_20260716_v1 | 1 | 5,710 | 6 | 5436–5441 | video 1 |
| model_identity | 3 | 3,000 | 3 | 2759–7263 | text 2、未标注 1 |
| aa3d_prod_v1_2_2_validation | 1 | 329 | 1 | 41398–41398 | image 1 |
| ypang_vsearch_trial | 1 | 140 | 1 | 29030–29030 | image 1 |
| omnicorpus_gold_set | 1 | 100 | 1 | 443–443 | image 1 |

## 数据集 → fragment 范围（按最早的 fragment ID 排序）

| dataset_name | 数据类型 | 生成相关能力（Gen） | 专项能力 | Midtrain Atomic | 模板数据 | Thinking / agentic trace | Text only | 面向 benchmark | 重复版本 | conv_type | data_collection | media_type | ingested_by | conversation 数 | fragment 数 | fragment_ids | 连续 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nv_metropolis_refcoco_updated | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | Referring Expression Grounding | nemotron_nano_v2_vl_sft | image | svasilev | 14,694 | 1 | 0 | 是 |
| gqa_commercial_updated | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 21,433 | 1 | 1 | 是 |
| nv_metropolis_textcaps | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 21,953 | 1 | 2 | 是 |
| textcaps_commercial | Caption |  |  | 固定 prompt |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 109,765 | 1 | 3 | 是 |
| nv_metropolis_vqav2_updated | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 28,555 | 1 | 4 | 是 |
| textvqa_commercial | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 34,602 | 1 | 5 | 是 |
| vatex_cc | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Video Captioning | nemotron_nano_v2_vl_sft | video | svasilev | 2,880 | 1 | 6 | 是 |
| youcook2_cc | Caption |  |  | 有限模板池 |  |  |  |  |  | Video Captioning | nemotron_nano_v2_vl_sft | video | svasilev | 36 | 1 | 7 | 是 |
| vcg_human_cc | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 164 | 1 | 8 | 是 |
| vidln_cc | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Video Captioning | nemotron_nano_v2_vl_sft | video | svasilev | 375 | 1 | 9 | 是 |
| synthdog-en | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 29,765 | 1 | 10 | 是 |
| nextqa_mc_cc | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 10,368 | 1 | 11 | 是 |
| reason_clevrer_qa | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | video | svasilev | 40,000 | 1 | 12 | 是 |
| reason_clevrermc | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | nemotron_nano_v2_vl_sft | video | svasilev | 42,620 | 1 | 13 | 是 |
| clevr_math | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 70,000 | 1 | 14 | 是 |
| clevr_merge_explanation | 视觉推理 |  |  | 自由问题 |  |  |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 70,000 | 1 | 15 | 是 |
| df_human_v1 | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 14,256 | 1 | 16 | 是 |
| Screen_QA_Dataset | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 286,992 | 1 | 17 | 是 |
| nvpdftex_clean_v12_charts_18K_grounding_v2 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 18,280 | 1 | 18 | 是 |
| doclaynet_ro_v4 | OCR |  |  |  | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 48,367 | 1 | 19 | 是 |
| doclaynet_ro_v4_augmented_v2_tables_mixprompts_v2 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 48,247 | 1 | 20 | 是 |
| doclaynet_ro_v4_augmented_v1_tables_mixprompts | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 48,265 | 1 | 21 | 是 |
| human_annotation_2_ocr_ground_aug_tables_mixprompts_v1 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 8,461 | 1 | 22 | 是 |
| SynthTables | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 4,887 | 1 | 23 | 是 |
| human_annotation_2_ocr_ground_aug_tables_mixprompts_v2 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 8,462 | 1 | 24 | 是 |
| human_annotation_ocr_ground_aug_tables_mixprompts_v3 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 14,236 | 1 | 25 | 是 |
| human_annotation_ocr_ground_aug_tables_mixprompts | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 14,232 | 1 | 26 | 是 |
| tabrecset_html_augmented_v2 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 25,281 | 1 | 27 | 是 |
| smoketest_ascii_v5_15K | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 14,533 | 1 | 28 | 是 |
| tabrecset_html | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 25,281 | 1 | 29 | 是 |
| smoketest_ascii_v5_15K_augmented_v1 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 14,533 | 1 | 30 | 是 |
| fintabnet_html_bbox | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 57,137 | 1 | 31 | 是 |
| fintabnet_html_bbox_augmented_v2_mixprompts | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 57,131 | 1 | 32 | 是 |
| fintabnet_html_bbox_augmented_v3_mixprompts | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 57,129 | 1 | 33 | 是 |
| smoketest_chinese_v5_30K | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 29,108 | 1 | 34 | 是 |
| SynthTabNet | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 35 | 是 |
| smoketest_chinese_v5_30K_augmented_v1 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 29,108 | 1 | 36 | 是 |
| nv_metropolis_aokvqa_legal | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 20,832 | 1 | 37 | 是 |
| pubtables_1m_html_bbox_fixed | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 224,170 | 1 | 38 | 是 |
| pubtables_1m_html_bbox_fixed_augmented | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 224,169 | 1 | 39 | 是 |
| nvpdftex_translated_it_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 40 | 是 |
| nvpdftex_translated_de_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 418,059 | 1 | 41 | 是 |
| nvpdftex_translated_fr_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 199,995 | 1 | 42 | 是 |
| pubtables_1m_html_bbox_fixed_augmented_mixprompts | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 225,108 | 1 | 43 | 是 |
| NVPDFTex_v11_600K | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 599,920 | 2 | 44-45 | 是 |
| nvpdftex_translated_ja_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 399,999 | 2 | 46-47 | 是 |
| nvpdftex_translated_zh_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 400,000 | 2 | 48-49 | 是 |
| aokvqa_commercial | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 16,131 | 1 | 50 | 是 |
| nvpdftex_translated_es_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,001 | 1 | 51 | 是 |
| smoketest_english_v5_15K | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 14,525 | 1 | 52 | 是 |
| smoketest_english_v5_15K_augmented_v1 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 14,525 | 1 | 53 | 是 |
| itwiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 54 | 是 |
| enwiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 55 | 是 |
| frwiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 56 | 是 |
| dewiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 57 | 是 |
| eswiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 58 | 是 |
| jawiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 199,999 | 1 | 59 | 是 |
| kowiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 60 | 是 |
| nlwiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 61 | 是 |
| ptwiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 62 | 是 |
| zhwiki_v5_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 63 | 是 |
| enwiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 64 | 是 |
| eswiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 65 | 是 |
| dewiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 199,999 | 1 | 66 | 是 |
| frwiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 199,999 | 1 | 67 | 是 |
| textocr_clean_v3 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 21,727 | 1 | 68 | 是 |
| commercial_wit_1_8m | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 538,951 | 1 | 69 | 是 |
| textocr_clean_v3_augmented | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 21,138 | 1 | 70 | 是 |
| oi_vila_caption | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 1,278,221 | 2 | 71-72 | 是 |
| itwiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 73 | 是 |
| azure_tables | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 19,359 | 1 | 74 | 是 |
| FUNSD | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 149 | 1 | 75 | 是 |
| HierText | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 8,278 | 1 | 76 | 是 |
| azure_tables_aug_v2_mixprompts_fixed | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 19,351 | 1 | 77 | 是 |
| azure_tables_aug_v3_mixprompts_fixed | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 19,350 | 1 | 78 | 是 |
| Vendor_VQA_and_Image_Caption_H1_2024_Scale_AI | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 14,872 | 1 | 79 | 是 |
| Vendor Enterprise VQA H2 2024 (Invisible) | VQA |  |  |  |  | thinking |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 20,250 | 1 | 80 | 是 |
| jawiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 81 | 是 |
| Vendor Enterprise VQA H2 2024 (Turing) | VQA |  |  |  |  | thinking |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 20,098 | 1 | 82 | 是 |
| scienceqa_onevision | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 19,196 | 1 | 83 | 是 |
| Image Captioning 1M (df_v1) | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 24,998 | 1 | 84 | 是 |
| NeVA Textbook VQA (textbooks_nv) | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 46,745 | 1 | 85 | 是 |
| HME100K_s | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 6,499 | 1 | 86 | 是 |
| kowiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 199,999 | 1 | 87 | 是 |
| TAL_OCR_ENG | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 9,998 | 1 | 88 | 是 |
| TAL_HW_MATH | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 22,244 | 1 | 89 | 是 |
| tallyqa | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 68,775 | 1 | 90 | 是 |
| HME100K | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 74,502 | 1 | 91 | 是 |
| pixmo-ask-model-anything | VQA |  |  | 自由问题 |  |  |  |  |  | Visual Instruction Tuning | nemotron_nano_v2_vl_sft | image | svasilev | 153,592 | 1 | 92 | 是 |
| tab_mwp_qwenvl_cot | 视觉推理 |  |  | 自由问题 |  |  |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 20,305 | 1 | 93 | 是 |
| nlwiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 94 | 是 |
| ptwiki_v5_augmented_0828 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 200,000 | 1 | 95 | 是 |
| icdar2019_rects | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 20,000 | 1 | 96 | 是 |
| icdar2017_rctw | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 8,034 | 1 | 97 | 是 |
| nv11_equations_cropped | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 2,000 | 1 | 98 | 是 |
| pixmo-docs | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 251,165 | 1 | 99 | 是 |
| pixmo-cap-qa | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 214,978 | 1 | 100 | 是 |
| sparsetables_mixprompts | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 100,000 | 1 | 101 | 是 |
| geomverse_cot | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 9,298 | 1 | 102 | 是 |
| mapqa_cot | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 16,832 | 1 | 103 | 是 |
| VisualWebInstruct | VQA |  |  | 自由问题 |  |  |  |  |  | Visual Instruction Tuning | nemotron_nano_v2_vl_sft | image | svasilev | 260,418 | 1 | 104 | 是 |
| vision_r1_llava_cot_nmh5r_legal_v1 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 63,019 | 1 | 105 | 是 |
| plotqa_cot | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 16,256 | 1 | 106 | 是 |
| v7w_telling_cot | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 62,592 | 1 | 107 | 是 |
| v7w_pointing | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 25,733 | 1 | 108 | 是 |
| mulberry_sft_cot_nmh5_legal_v2 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 191,332 | 1 | 109 | 是 |
| screenqa | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 32,723 | 1 | 110 | 是 |
| charts2500 | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 2,486 | 1 | 111 | 是 |
| wave_ui_25k | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 24,978 | 1 | 112 | 是 |
| educhat_math | 视觉推理 |  |  | 自由问题 |  |  |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 2,105 | 1 | 113 | 是 |
| vistext | Caption |  |  | 有限模板池 |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 9,969 | 1 | 114 | 是 |
| simchart9k | 视觉推理 |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 9,536 | 1 | 115 | 是 |
| casia | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 2,193 | 1 | 116 | 是 |
| cyrillic | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 72,284 | 1 | 117 | 是 |
| metamathqa_ocr_en_cot | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 220,544 | 1 | 118 | 是 |
| docmatix_single | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 19,992 | 1 | 119 | 是 |
| metamathqa_en_cot | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 225,408 | 1 | 120 | 是 |
| arxivqa | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 99,995 | 1 | 121 | 是 |
| mmtab | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 232,746 | 1 | 122 | 是 |
| lrv_instruction | VQA |  |  | 自由问题 |  |  |  |  |  | Visual Instruction Tuning | nemotron_nano_v2_vl_sft | image | svasilev | 7,198 | 1 | 123 | 是 |
| docreason25k | 视觉推理 |  |  | 自由问题 |  |  |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 25,863 | 1 | 124 | 是 |
| spot_the_diff_nmh5r | 视觉推理 |  |  |  | 模板（含近义改写） | 空 think |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 8,007 | 1 | 125 | 是 |
| docmatix_multi_20k_en_nmh5rfixed | 视觉推理 |  |  | 自由问题 |  | 空 think |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 19,969 | 1 | 126 | 是 |
| docvqa_qwen_adlr_cot_v2 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 36,333 | 1 | 127 | 是 |
| infovqa_qwen_adlr_cot_v2 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 19,548 | 1 | 128 | 是 |
| chartqa_qwen_adlr_cot_v2 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 45,710 | 1 | 129 | 是 |
| visualwebinstruct_cot_v0 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 48,929 | 1 | 130 | 是 |
| unigeo_cot_nmh5r_v2 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 9,728 | 1 | 131 | 是 |
| dreamsim_nmh5rfixed_cot_v2 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 12,906 | 1 | 132 | 是 |
| human_annotation_0_ocr_ground_aug_tables_mixprompts_v2_nmh5r_QA_reason_qwen | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 1,668 | 1 | 133 | 是 |
| human_annotation_2_ocr_ground_aug_tables_mixprompts_v2_nmh5r_QA_reason_qwen | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 586 | 1 | 134 | 是 |
| mulbbery_qwen_adlr_cot_legal_v2 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 103,763 | 1 | 135 | 是 |
| mantis_instruct_nlvr2_nmh5rfixed_cot_v2 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 67,723 | 1 | 136 | 是 |
| hiertext_nmh5r_ocrqa_qwen | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 514 | 1 | 137 | 是 |
| fintabnet_html_bbox_augmented_v2_mixprompts_nmh5r_QA_reason_qwen | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 8,356 | 1 | 138 | 是 |
| figureqa | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 100,000 | 1 | 139 | 是 |
| azure_tables_aug_v2_mixprompts_fixed_nmh5r_QA_reason_qwen | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 4,846 | 1 | 140 | 是 |
| invoices_qa_qwen | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 6,471 | 1 | 141 | 是 |
| invoices_qa_grounding | 视觉推理 |  |  |  |  | 空 think |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 11,258 | 1 | 142 | 是 |
| ecd_reasoning | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 132,613 | 1 | 143 | 是 |
| video-vqa-nextqa | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 34,132 | 1 | 158 | 是 |
| video-vqa-clevrerqa | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 40,000 | 1 | 159 | 是 |
| video-vqa-videochat2-egoqa (source videos: Ego4D) | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 7,797 | 1 | 160 | 是 |
| video-cls-videochat2-k710 (source videos: Kinetics-400/600/700) | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 39,452 | 1 | 161 | 是 |
| multiimage-cap-mementos | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | image | svasilev | 4,060 | 1 | 162 | 是 |
| video-vqa-tvqa-long-mcq-multiturn-shuffle-repeat-2 | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 34,870 | 1 | 163 | 是 |
| video-vqa-perceptiontest-mcq-singleturn | VQA |  |  |  | 模板（含近义改写） |  |  | PerceptionTest |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 7,392 | 1 | 165 | 是 |
| video-cap-egoexolearn-ego-untrimmed | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 36,373 | 1 | 166 | 是 |
| video-tal-hirest-class-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 822 | 1 | 167 | 是 |
| video-tal-perceptiontest-train | VQA |  |  |  | 模板（含近义改写） |  |  | PerceptionTest |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 2,135 | 1 | 168 | 是 |
| pixmo-cap | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | svasilev | 706,141 | 1 | 169 | 是 |
| video-dvpc-hirest-step-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 525 | 1 | 170 | 是 |
| video-tal-anet-train | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 10,024 | 1 | 171 | 是 |
| video-tal-fineaction-train | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 7,508 | 1 | 172 | 是 |
| video-vtg-didemo-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 7,452 | 1 | 173 | 是 |
| video-vtg-medvidqa-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 933 | 1 | 174 | 是 |
| video-dvpc-youcook2-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 1,180 | 1 | 175 | 是 |
| video-vtg-ego4d-nlq-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 2,665 | 1 | 176 | 是 |
| video-vtg-queryd | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 1,562 | 1 | 177 | 是 |
| video-tas-breakfast-train | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 1,204 | 1 | 178 | 是 |
| open_images_det2nlp_3 | VQA |  |  |  |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 1,128,326 | 2 | 179-180 | 是 |
| video-dvfc-anet-caption-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 9,064 | 1 | 181 | 是 |
| multipage_qa_reason_qwen_fixed_v3_LC | VQA |  |  |  |  | thinking |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 455 | 1 | 182 | 是 |
| video-vtg-youcook2-train | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 2,270 | 1 | 183 | 是 |
| multi_page_ocr_qwen332_v3_clean | VQA |  |  |  |  | thinking |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 7,261 | 1 | 184 | 是 |
| video-vqa-egoexolearn-video-oe | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 9,998 | 1 | 185 | 是 |
| video-vqa-egoexolearn-video-mcq | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 6,832 | 1 | 186 | 是 |
| open_images_det2nlp_2 | VQA |  |  |  |  |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 1,664,533 | 2 | 187-188 | 是 |
| open_images_det2nlp_1 | VQA |  |  |  | 有限模板池 |  |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | svasilev | 1,664,533 | 2 | 189-190 | 是 |
| tables_ocr_augmented_v2 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  | 旧版本 | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 4,285 | 1 | 191 | 是 |
| reasoning_active_learning_max_token1024 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 13,843 | 1 | 192 | 是 |
| tables_ocr_augmented_v3 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 4,282 | 1 | 193 | 是 |
| tables_ocr_augmented_v1 | OCR |  |  |  | 模板（含近义改写） | 空 think |  |  | 旧版本 | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 4,281 | 1 | 194 | 是 |
| reasoning_active_learning_max_token4096_extended | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 18,442 | 1 | 195 | 是 |
| perceptiontest_train_nmh5r_direct | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | 空 think |  | PerceptionTest |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 7,392 | 1 | 196 | 是 |
| perceptiontest_train_nmh5r_cot | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | PerceptionTest |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 4,977 | 1 | 197 | 是 |
| video-tal-ego4d-mq-train | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 1,506 | 1 | 198 | 是 |
| reasoning_off_identity_fix_hle_jun19_15percent_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  | 自由内容 + 固定输出格式 |  |  | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 67,000 | 1 | 199 | 是 |
| reasoning_off_identity_fix_openstem_syngpqa11_12_partial0613_holdout_rl_15percent_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 288,000 | 1 | 200 | 是 |
| reasoning_off_identity_fix_code_ocr_r1_0528_inst34k_all_15percent_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 175,000 | 1 | 201 | 是 |
| identity_fix_nemo_safety_blend_v0_2_2_with_deepseek_r1_0528_safe_responses_oai_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 30,710 | 1 | 202 | 是 |
| identity_nosys_nano_v2_filtered_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  | 固定 prompt | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 2,262 | 1 | 203 | 是 |
| its_hs3_hs2_qwen3_253b_sys1_responses_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 3,636 | 1 | 204 | 是 |
| its_hs3_hs2_qwen3_253b_sys2_responses_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 32,752 | 1 | 205 | 是 |
| identity_fix_qwen_yian_sys2_filtered_gemma_3_4b_safe_responses_only_filtered_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 353,526 | 2 | 206-207 | 是 |
| identity_fix_qwen_yian_sys1_filtered_gemma_3_4b_safe_responses_only_filtered_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 361,733 | 1 | 208 | 是 |
| identity_fix_code_ocr_r1_0528_inst34k_all_merged_unpacked_transformed_with_sys_prompt2 | 纯文本 |  |  |  |  | thinking | text only |  |  | Code | nemotron_nano_v2_vl_sft | text | svasilev | 1,165,591 | 28 | 209-236 | 是 |
| wildchat_qwen3_235b_30b_sys1_responses_identity_fixed_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  | 模板（含近义改写） | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 81,876 | 1 | 237 | 是 |
| reasoning_off_identity_fix_math_new_r1_strict-filter_holdout_rl_15percent_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 239,467 | 1 | 238 | 是 |
| widentity_fix_brainy_mantis_system1_system2_mix_notool_gemma_3_4b_safety_filtered_empty_response_filtered_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | 空 think | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 389,350 | 2 | 239-240 | 是 |
| wildchat_qwen3_235b_30b_sys2_responses_identity_fixed_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 545,844 | 3 | 241-243 | 是 |
| tool_calling_glaive_xlam_synth_multi_turn_0703_qwen_responses_nano_v2_format_400k_sys1_5pct_sys2_95pct_filtered_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | 空 think + tool call | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 403,619 | 4 | 244-247 | 是 |
| identity_fix_hle_jun19_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 445,958 | 5 | 248-252 | 是 |
| identity_fix_openstem_syngpqa11_12_partial0613_holdout_rl_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 1,922,012 | 15 | 253-267 | 是 |
| identity_fix_code_ocr_r1_0528_inst34k_all_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 1,165,591 | 28 | 268-295 | 是 |
| identity_fix_math_new_r1_strict_filter_holdout_rl_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 1,591,641 | 30 | 296-325 | 是 |
| multilingual_de_es_fr_it_ja_code_math_stem_20_percent_5M_samples_shuffled_subset_think_in_english_identity_fixed_oai_format_merged_unpacked_transformed_with_sys_prompt | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_nano_v2_vl_sft | text | svasilev | 4,999,794 | 45 | 326-370 | 是 |
| nvpdftex_augmented_v3_augmented_v2_mixprompts | OCR |  |  |  | 模板（含近义改写） |  |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | svasilev | 1,565,007 | 3 | 371-373 | 是 |
| llava_video_178k_0_30_s_activitynetqa_oe_qa_processed | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 2,950 | 1 | 375 | 是 |
| llava_video_178k_0_30_s_nextqa_oe_qa_processed | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 5,492 | 1 | 376 | 是 |
| llava_video_178k_0_30_s_nextqa_mc_qa_processed | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 5,496 | 1 | 377 | 是 |
| vcf_caption_vidln_uvo_dense_1k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 563 | 1 | 383 | 是 |
| vcf_caption_vidln_uvo_sparse_6k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 5,702 | 1 | 387 | 是 |
| vcf_caption_sharegpt4o_3k | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 2,111 | 1 | 388 | 是 |
| vcf_classification_ssv2_40k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 10,000 | 1 | 390 | 是 |
| vcf_vcg_plus_97k | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 96,444 | 1 | 392 | 是 |
| llava_video_178k_1_2_m_academic_v0_1_cap_processed | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 4,627 | 1 | 393 | 是 |
| vcf_classification_k710_40k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 10,000 | 1 | 396 | 是 |
| llava_video_178k_1_2_m_nextqa_mc_qa_processed | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 4,633 | 1 | 398 | 是 |
| llava_video_178k_1_2_m_activitynetqa_oe_qa_processed | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 8,590 | 1 | 399 | 是 |
| vcf_reasoning_clevrer_qa_40k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 40,000 | 1 | 400 | 是 |
| vcf_reasoning_clevrer_mc_43k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 42,620 | 1 | 401 | 是 |
| llava_video_178k_1_2_m_nextqa_oe_qa_processed | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 4,694 | 1 | 402 | 是 |
| vcf_caption_youcook2_9k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 8,700 | 1 | 403 | 是 |
| vcf_reasoning_star_46k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 45,731 | 1 | 404 | 是 |
| vcf_reasoning_next_qa_oe_35k | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 34,132 | 1 | 405 | 是 |
| vcf_vqa_ego_qa_8k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 7,797 | 1 | 406 | 是 |
| vcf_lsmdc_297k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 74,232 | 1 | 410 | 是 |
| vcf_reasoning_next_qa_35k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 34,132 | 1 | 411 | 是 |
| vcf_vqa_rgbd_110k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 27,354 | 1 | 412 | 是 |
| vcf_grounding_anethl_11k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 10,340 | 1 | 414 | 是 |
| llava_video_178k_0_30_s_academic_v0_1_cap_processed | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 11,985 | 1 | 415 | 是 |
| vcf_grounding_anetrtl_34k | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 33,557 | 1 | 416 | 是 |
| vcf_timeit_anet_11k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 10,009 | 1 | 417 | 是 |
| vcf_timeit_coin_10k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 9,026 | 1 | 419 | 是 |
| vcf_timeit_didemo_33k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 32,944 | 1 | 420 | 是 |
| llava_video_178k_0_30_s_youtube_v0_1_cap_processed | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 72,971 | 1 | 421 | 是 |
| vcf_timeit_hirest_1k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 846 | 1 | 422 | 是 |
| vcf_timeit_queryd_15k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 13,791 | 1 | 423 | 是 |
| vcf_timeit_vitt_6k | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 5,086 | 1 | 424 | 是 |
| llava_video_178k_1_2_m_youtube_v0_1_cap_processed | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 24,234 | 1 | 426 | 是 |
| llava_video_178k_2_3_m_academic_v0_1_cap_processed | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 3,124 | 1 | 428 | 是 |
| pe_video | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 998,812 | 1 | 433 | 是 |
| llava_video_178k_2_3_m_youtube_v0_1_cap_processed | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 24,685 | 1 | 435 | 是 |
| llava_video_178k_30_60_s_academic_v0_1_cap_processed | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 10,514 | 1 | 438 | 是 |
| llava_video_178k_0_30_s_academic_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 24,535 | 1 | 440 | 是 |
| llava_video_178k_0_30_s_academic_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 220,647 | 1 | 441 | 是 |
| llava_video_178k_0_30_s_perceptiontest_mc_qa_processed | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | PerceptionTest |  | Video QA | cosmos3_video | video | ypang | 5,437 | 1 | 442 | 是 |
| interleave_gold_val | Interleave |  |  |  |  |  |  |  |  | interleave_pretrain | omnicorpus_gold_set | image | ypang | 100 | 1 | 443 | 是 |
| llava_video_178k_0_30_s_youtube_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 167,846 | 1 | 444 | 是 |
| llava_video_178k_0_30_s_youtube_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,762,355 | 2 | 445-446 | 是 |
| llava_video_178k_1_2_m_academic_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 18,043 | 1 | 447 | 是 |
| llava_video_178k_1_2_m_academic_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 119,042 | 1 | 448 | 是 |
| llava_video_178k_1_2_m_youtube_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 168,849 | 1 | 449 | 是 |
| llava_video_178k_1_2_m_youtube_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 623,843 | 1 | 450 | 是 |
| llava_video_178k_2_3_m_academic_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 29,330 | 1 | 451 | 是 |
| llava_video_178k_2_3_m_academic_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 81,912 | 1 | 452 | 是 |
| llava_video_178k_2_3_m_youtube_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 169,870 | 1 | 453 | 是 |
| llava_video_178k_2_3_m_youtube_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 639,651 | 1 | 454 | 是 |
| llava_video_178k_30_60_s_academic_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 86,531 | 1 | 455 | 是 |
| llava_video_178k_30_60_s_academic_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 263,259 | 1 | 456 | 是 |
| llava_video_178k_30_60_s_youtube_mc_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 169,745 | 1 | 458 | 是 |
| llava_video_178k_30_60_s_youtube_oe_v0_1_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 503,049 | 1 | 459 | 是 |
| llava_video_178k_30_60_s_youtube_v0_1_cap_processed | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 19,994 | 1 | 462 | 是 |
| llava_video_178k_2_3_m_activitynetqa_oe_qa_processed | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 6,490 | 1 | 465 | 是 |
| llava_video_178k_2_3_m_nextqa_mc_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 52 | 1 | 466 | 是 |
| llava_video_178k_2_3_m_nextqa_oe_qa_processed | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 61 | 1 | 467 | 是 |
| llava_video_178k_30_60_s_activitynetqa_oe_qa_processed | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 3,840 | 1 | 468 | 是 |
| llava_video_178k_30_60_s_perceptiontest_mc_qa_processed | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | PerceptionTest |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 618 | 1 | 469 | 是 |
| llava_video_178k_30_60_s_nextqa_mc_qa_processed | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 6,843 | 1 | 470 | 是 |
| llava_video_178k_30_60_s_nextqa_oe_qa_processed | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | video | svasilev | 6,843 | 1 | 471 | 是 |
| finevideo_qa | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 217,825 | 5 | 472-476 | 是 |
| live_whisperx | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 527,465 | 11 | 479-489 | 是 |
| reasoning_aot_highquality_20251119 | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 808 | 1 | 490 | 是 |
| reasoning_libero_20251119 | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 11,465 | 1 | 491 | 是 |
| understanding_agibot_20251119 | VQA |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 19,534 | 1 | 492 | 是 |
| reasoning_agibot_20251119 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 19,450 | 1 | 493 | 是 |
| reasoning_puzzle_20251119 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 11,773 | 1 | 494 | 是 |
| understanding_bridgev2_20251119 | VQA |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 129,213 | 1 | 495 | 是 |
| reasoning_bridgev2_20251119 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 129,106 | 1 | 496 | 是 |
| reasoning_av_20251119 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 12,307 | 1 | 500 | 是 |
| metropolis_warehouse_20251119 | VQA |  | 智慧城市 / 仓储监控 |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 1,748 | 1 | 502 | 是 |
| reasoning_holoAssist_20251119 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 136,308 | 1 | 507 | 是 |
| av_action_20250929 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 10,256 | 1 | 508 | 是 |
| understanding_av_20251119 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 12,379 | 1 | 511 | 是 |
| understanding_holoAssist_20251119 | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 136,312 | 1 | 512 | 是 |
| understanding_robovqa_20251119 | VQA |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 218,504 | 1 | 517 | 是 |
| av_special-av_stop_behavior_20260126 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | cosmos_reason2 | video | xuali | 250 | 1 | 518 | 是 |
| physical_plausibility-videophy2_train_20251217_1280x720_10fps | VQA | 生成视频物理合理性评判 |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 3,343 | 1 | 521 | 是 |
| egoexo4d_keystep_20251121_720p_6fps | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 4,780 | 1 | 522 | 是 |
| omni3d-omni3d_training_20260107 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos_reason2 | image | xuali | 29,652 | 1 | 523 | 是 |
| 3d_grounding_av-20260122 | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | image | xuali | 79,050 | 1 | 524 | 是 |
| tailgating-courtyard20251216_576x320_4fps | VQA |  |  |  | 固定 prompt |  |  | Tailgating（内部） |  | Video QA | cosmos_reason2 | video | xuali | 522 | 1 | 525 | 是 |
| mimicgen_temporal_localization_dataset-mimicgen_temporal_localization_webdataset_20260126 | Caption |  | 机器人 / 具身 |  | Caption 回答大量重复 |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 3,644 | 1 | 526 | 是 |
| ITScollision-batch_123_20251217 | VQA |  |  |  | 固定 prompt |  |  | ITScollision（内部） |  | Video QA | cosmos_reason2 | video | xuali | 3,404 | 1 | 527 | 是 |
| understanding-copatop100_20250219_1280x720_10fps | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 2,545 | 1 | 529 | 是 |
| understanding-copaHop2PerSeg_20250219_1280x720_10fps | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 9,168 | 1 | 530 | 是 |
| metropolis_2d-astro_training_20260205 | VQA |  |  |  | 固定 prompt |  |  | Astro2D（内部） | 旧版本 | Visual QA | cosmos_reason2 | image | xuali | 207,893 | 1 | 531 | 是 |
| droid_object_20251027 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 379,212 | 1 | 532 | 是 |
| droid_combined_20251027 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 379,212 | 1 | 533 | 是 |
| av_caption-human_annotated_20260128 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 10,213 | 1 | 534 | 是 |
| av_special-av_collision_20260126 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Collision（内部，同源训练集） |  | Video QA | cosmos_reason2 | video | xuali | 29,321 | 1 | 535 | 是 |
| droid_action_20251027 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 379,212 | 1 | 536 | 是 |
| molmoact_action_20250918 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 1,071,526 | 2 | 537-538 | 是 |
| av_caption-reason1_sft_20260128 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 12,249 | 1 | 539 | 是 |
| molmoact_object_20250918 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 1,071,526 | 2 | 540-541 | 是 |
| molmoact_combined_20250918 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 1,071,526 | 2 | 542-543 | 是 |
| warehouse_spatial_ai-sdg_20251217_1920x1080_80k | VQA |  |  |  | 模板（含近义改写） |  |  | WarehouseSpatialAI（内部） |  | Visual QA | cosmos_reason2 | image | xuali | 79,951 | 1 | 544 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 115,929 | 1 | 545 | 是 |
| language_table_20250902 | VQA |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 442,226 | 1 | 546 | 是 |
| tl_yt_cctv_warehouse_20250724 | Caption |  | 智慧城市 / 仓储监控 |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 334 | 1 | 556 | 是 |
| tl_youcook2_20250716_5min | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 604 | 1 | 562 | 是 |
| describe-anything-dataset | Caption |  |  |  |  |  |  |  |  | Image Captioning | cosmos_reason2 | image | xuali | 177,926 | 1 | 563 | 是 |
| av_reasoning_localization_20250627 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 11,120 | 1 | 564 | 是 |
| tl_2dvlm_recaption_20250627 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 19,002 | 1 | 566 | 是 |
| tl_plm_sav_20250714_5min | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 39,125 | 1 | 567 | 是 |
| tl_2dvlm_recaption_20251121 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 24,179 | 1 | 568 | 是 |
| refcocog_s_formatted_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,021 | 1 | 571 | 是 |
| gqa_s_ext_20260212 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 2,954 | 1 | 572 | 是 |
| gqa_s_20260212 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 3,060 | 1 | 573 | 是 |
| vsr_ext_20260212 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 6,202 | 1 | 574 | 是 |
| vsr_20260212 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 6,241 | 1 | 575 | 是 |
| refcoco_updated_20260212 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 14,694 | 1 | 576 | 是 |
| spatialsense_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 6,591 | 1 | 577 | 是 |
| pixmo_count_20260212 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 18,381 | 1 | 578 | 是 |
| tl_2dvlm_20251121 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 45,730 | 1 | 579 | 是 |
| gqa_updated_new_20260212 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 21,433 | 1 | 580 | 是 |
| ref3coco_20260212 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 24,407 | 1 | 581 | 是 |
| gqa_20260212 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 72,140 | 1 | 585 | 是 |
| refcocog_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 1 | 586 | 是 |
| paco_lvis_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 81,325 | 1 | 587 | 是 |
| lvis_v1_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 98,769 | 1 | 588 | 是 |
| pixmo_point_explanations_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 71,671 | 1 | 589 | 是 |
| refcoco_plus_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 120,188 | 1 | 590 | 是 |
| robopoint_region_ref_20260212 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 319,961 | 1 | 591 | 是 |
| robopoint_object_ref_20260212 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 346,617 | 1 | 592 | 是 |
| tl_agibot_fisheye_20250630 | Caption |  | 机器人 / 具身 |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 157,726 | 1 | 599 | 是 |
| v3det_detection_20260212 | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 432,011 | 1 | 600 | 是 |
| robospatial_llava_qa_point_20260212 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | RoboSpatial-Home（同源训练集） |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 515,161 | 1 | 601 | 是 |
| refspatial_2d_choice_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 460,657 | 1 | 604 | 是 |
| refspatial_2d_reasoning_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 460,657 | 1 | 605 | 是 |
| robospatial_llava_qa_bbox_20260212 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | RoboSpatial-Home（同源训练集） |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 817,762 | 1 | 606 | 是 |
| cambrians_tgif | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | image | ypang | 191,851 | 2 | 624-625 | 是 |
| mgrounding_20260212 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 648,945 | 1 | 626 | 是 |
| robotics-healthsurgibench_1e6_20260206 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | 其他 benchmark |  | Visual QA | cosmos_reason2 | image | xuali | 398,453 | 1 | 638 | 是 |
| tl_nexar_20250708_5min | Caption |  | 自动驾驶 |  | Caption 回答大量重复 |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 240,070 | 1 | 639 | 是 |
| pixmo_pointing_fix_20260212 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,864,516 | 2 | 640-641 | 是 |
| robospatial_llava_qa_20260212 | Grounding |  | 机器人 / 具身 |  |  |  |  | RoboSpatial-Home（同源训练集） |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 3,133,922 | 4 | 642-645 | 是 |
| cambrians_ADL | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 11,452 | 1 | 660 | 是 |
| cambrians_ChardesEgo | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 47,946 | 1 | 661 | 是 |
| ck12_adding_10_distractor_options | 纯文本 |  |  |  |  |  | text only |  |  | Text QA | tal_stem | text | yufhuang | 25,589 | 1 | 662 | 是 |
| ck12_original_data | 纯文本 |  |  |  |  |  | text only |  |  | Text QA | tal_stem | text | yufhuang | 41,328 | 1 | 663 | 是 |
| ck12_shuffle_options | 纯文本 |  |  |  |  |  | text only |  |  | Text QA | tal_stem | text | yufhuang | 25,589 | 1 | 664 | 是 |
| cambrians_Ego4d | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,851 | 1 | 665 | 是 |
| cambrians_EgoTask | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 13,692 | 1 | 666 | 是 |
| cambrians_EgoProceL | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 20,552 | 1 | 669 | 是 |
| cambrians_EGTEA | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 36,139 | 1 | 670 | 是 |
| cambrians_HoloAssist | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 94,160 | 1 | 691 | 是 |
| cambrians_IndustReal | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 37,347 | 1 | 699 | 是 |
| cambrians_star | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 45,731 | 1 | 703 | 是 |
| cambrians_EpicKitchens | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 32,777 | 1 | 706 | 是 |
| nemotron_if_chat_v1_structured_outputs | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_instruction_following_chat_v1 | text | yifand | 4,969 | 1 | 969 | 是 |
| nemotron_if_chat_v1_chat_if | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_instruction_following_chat_v1 | text | yifand | 426,009 | 4 | 970-973 | 是 |
| mumath | 纯文本 |  |  | 固定 prompt | 固定 prompt |  | text only |  |  | Text QA | tal_stem | text | yufhuang | 750,499 | 1 | 976 | 是 |
| mumath_code | 纯文本 |  |  | 自由问题 |  |  | text only |  |  | Text QA | tal_stem | text | yufhuang | 600,000 | 1 | 977 | 是 |
| cmmath | VQA |  |  |  |  |  |  |  |  | Visual QA | tal_stem | image | yufhuang | 7,140 | 1 | 978 | 是 |
| scq5k_en_train | 纯文本 |  |  |  |  |  | text only |  |  | Text QA | tal_stem | text | yufhuang | 3,000 | 1 | 979 | 是 |
| scq5k_cn_train | 纯文本 |  |  |  |  |  | text only |  |  | Text QA | tal_stem | text | yufhuang | 3,000 | 1 | 981 | 是 |
| solidgeo | VQA |  |  |  |  |  |  |  |  | Visual QA | tal_stem | image | yufhuang | 2,997 | 1 | 983 | 是 |
| ocr_math_hw_digpen | OCR |  |  |  | 模板（含近义改写） |  |  |  |  | OCR | tal_stem | image | yufhuang | 41,908 | 1 | 1055 | 是 |
| ocr_k12_textbook | OCR |  |  |  | 模板（含近义改写） |  |  |  |  | OCR | tal_stem | image | yufhuang | 47,844 | 1 | 1056 | 是 |
| ocr_chn_hw_train | OCR |  |  |  | 模板（含近义改写） |  |  |  |  | OCR | tal_stem | image | yufhuang | 10,390 | 1 | 1057 | 是 |
| allava-4v_vflan | VQA |  |  |  |  |  |  |  |  | Visual Instruction Tuning | nemotron_nano_v2_vl_sft | image | yufhuang | 202,223 | 1 | 1114 | 是 |
| oasst_processed_laion_openasst | 纯文本 |  |  |  | 模板（含近义改写） | 空 think | text only |  |  | Text Instruction Tuning | nemotron_nano_v2_vl_sft | text | yufhuang | 47,118 | 1 | 1115 | 是 |
| zhwiki_v5_augmented_0828 | OCR |  |  |  | 有限模板池 | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | yufhuang | 200,000 | 1 | 1116 | 是 |
| gretel_safety_alignment | 纯文本 |  |  |  |  | 空 think | text only |  |  | Safety | nemotron_nano_v2_vl_sft | text | yufhuang | 19,779 | 1 | 1117 | 是 |
| plm_coin | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 177,959 | 2 | 1118-1119 | 是 |
| plm_crosstask | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 15,741 | 1 | 1120 | 是 |
| plm_ego4d | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 221,647 | 3 | 1121-1123 | 是 |
| plm_egoexo4d | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 126,049 | 2 | 1124-1125 | 是 |
| allava-4v_laion | VQA |  |  |  |  |  |  |  |  | Visual Instruction Tuning | nemotron_nano_v2_vl_sft | image | yufhuang | 505,360 | 1 | 1126 | 是 |
| molmo2_longcapqa | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 189,128 | 2 | 1127-1128 | 是 |
| molmo2_capqa | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 829,361 | 9 | 1129-1137 | 是 |
| cauldron_ocrvqa | VQA |  |  |  | 模板（含近义改写） | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 165,746 | 1 | 1138 | 是 |
| cauldron_st_vqa | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 17,232 | 1 | 1139 | 是 |
| cauldron_websight | OCR |  |  |  | 有限模板池 | 空 think |  |  |  | OCR | nemotron_nano_v2_vl_sft | image | yufhuang | 9,809 | 1 | 1140 | 是 |
| slide_vqa | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 5,773 | 1 | 1143 | 是 |
| pmc_vqa | VQA |  |  |  | 有限模板池 | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 2,266 | 1 | 1144 | 是 |
| tab_mwp | 视觉推理 |  |  |  |  | 空 think |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | yufhuang | 23,058 | 1 | 1145 | 是 |
| chartqa | VQA |  |  |  | 有限模板池 | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 60,438 | 1 | 1148 | 是 |
| docvqa | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 39,463 | 1 | 1149 | 是 |
| stem_deepseek | 纯文本 |  |  |  |  | thinking | text only |  |  | Safety | nemotron_nano_v2_vl_sft | text | yufhuang | 37,444 | 1 | 1150 | 是 |
| slake_med | 纯文本 |  |  |  | 模板（含近义改写） | 空 think |  |  |  | Safety | nemotron_nano_v2_vl_sft | image | yufhuang | 9,835 | 1 | 1151 | 是 |
| rad_med | 纯文本 |  |  |  |  | 空 think |  |  |  | Safety | nemotron_nano_v2_vl_sft | image | yufhuang | 1,793 | 1 | 1152 | 是 |
| multimodal_safety | 纯文本 |  |  |  |  | 空 think |  |  |  | Safety | nemotron_nano_v2_vl_sft | image | yufhuang | 22,559 | 1 | 1153 | 是 |
| alfred_action | 纯文本 |  |  |  | 固定 prompt | 空 think |  |  |  | Safety | nemotron_nano_v2_vl_sft | video | yufhuang | 6,524 | 1 | 1154 | 是 |
| alfred_goal | 纯文本 |  |  |  | 固定 prompt | 空 think |  |  |  | Safety | nemotron_nano_v2_vl_sft | video | yufhuang | 6,464 | 1 | 1155 | 是 |
| ai2d | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 12,413 | 1 | 1156 | 是 |
| scienceqa | VQA |  |  |  |  | 空 think | text only |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 12,716 | 1 | 1157 | 是 |
| chartqa_aug | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 15,121 | 1 | 1158 | 是 |
| chartqa_aug_yn | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 15,050 | 1 | 1159 | 是 |
| chartqa_qwen_max_cot | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 23,571 | 1 | 1160 | 是 |
| geo_170k | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 13,263 | 1 | 1161 | 是 |
| infovqa | VQA |  |  |  |  | 空 think |  |  |  | Visual QA | nemotron_nano_v2_vl_sft | image | yufhuang | 23,946 | 1 | 1162 | 是 |
| docvqa_cot | 视觉推理 |  |  |  | 模板（含近义改写） | 空 think |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | yufhuang | 16,881 | 1 | 1163 | 是 |
| miradata | Caption |  |  |  |  |  |  |  |  | Video Caption | cosmos3_video | video | ypang | 196,864 | 2 | 1164-1165 | 是 |
| shot2story_qa | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 11,107 | 1 | 1178 | 是 |
| vsi_590k | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Video QA | cosmos3_video | video | ypang | 374,148 | 4 | 1179-1182 | 是 |
| spacer_151k | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 121,217 | 2 | 1183-1184 | 是 |
| shot2story_134k | Caption |  |  |  | Caption 回答大量重复 |  |  |  |  | Video Caption | cosmos3_video | video | ypang | 127,813 | 2 | 1185-1186 | 是 |
| plm_ht100m | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,389,899 | 14 | 1187-1200 | 是 |
| cambrians_k400_targz | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 221,966 | 1 | 1341 | 是 |
| v7w_pointing_qwen3_vl_format | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 25,733 | 1 | 1343 | 是 |
| messytable | VQA |  |  |  | 模板（含近义改写） | 空 think |  |  |  | Visual QA | spatial_g3d | image | sifeil | 40,000 | 1 | 1344 | 是 |
| cambrians_clevrer | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 82,620 | 1 | 1345 | 是 |
| cambrians_favd | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 10,000 | 1 | 1346 | 是 |
| cambrians_guiworld | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 94,998 | 1 | 1347 | 是 |
| cambrians_k710 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 10,000 | 1 | 1348 | 是 |
| cambrians_lsmdc | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 74,232 | 1 | 1349 | 是 |
| cambrians_moviechat | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,590 | 1 | 1350 | 是 |
| cambrians_nextqa | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 68,264 | 1 | 1351 | 是 |
| cambrians_nturgbd | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 27,354 | 1 | 1352 | 是 |
| cambrians_sharegpt4o | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 2,111 | 1 | 1353 | 是 |
| cambrians_ssv2 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 40,000 | 1 | 1354 | 是 |
| cambrians_textvr | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 39,648 | 1 | 1355 | 是 |
| cambrians_timeit | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 127,259 | 1 | 1356 | 是 |
| cambrians_vidln | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 44,181 | 1 | 1357 | 是 |
| cambrians_vript_long | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 400,040 | 1 | 1358 | 是 |
| cambrians_vript_short | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 8,776 | 1 | 1359 | 是 |
| cambrians_webvid | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 99,923 | 1 | 1360 | 是 |
| cambrians_youcook2 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 8,700 | 1 | 1361 | 是 |
| open_images_det2nlp_2_qwen3_vl_format | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,664,533 | 2 | 1362-1363 | 是 |
| open_images_det2nlp_1_qwen3_vl_format | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,664,533 | 2 | 1364-1365 | 是 |
| cambrians_activitynet | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 150,350 | 1 | 1366 | 是 |
| mmsi_inhouse_v0_arkitscenes | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  | MMSI-Bench |  | Video QA | spatial_g3d | image | sifeil | 206,491 | 1 | 1370 | 是 |
| RefSpatial_OIM_human | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 312,151 | 1 | 1371 | 是 |
| pointing_inhouse_v1_refspatial_homerobot | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 4,739 | 1 | 1384 | 是 |
| vsi_commercial_robotics | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | VSI-Bench |  | Visual QA | spatial_g3d | image | sifeil | 19,645 | 1 | 1385 | 是 |
| spatialmqa | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | spatial_g3d | image | sifeil | 5,392 | 1 | 1386 | 是 |
| vsi_commercial_ytb_roomtour | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Visual QA | spatial_g3d | image | sifeil | 20,100 | 1 | 1387 | 是 |
| pointing_inhouse_v1_refspatial_droid | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 5,622 | 1 | 1388 | 是 |
| pointing_inhouse_v1_refspatial_arkit | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 79,028 | 1 | 1389 | 是 |
| vlm3r_arkitscenes | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | spatial_g3d | video | sifeil | 1,375 | 1 | 1390 | 是 |
| vsi_commercial_hypersim | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Visual QA | spatial_g3d | image | sifeil | 176,774 | 1 | 1391 | 是 |
| refspatial_oim_v1 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 155,940 | 1 | 1392 | 是 |
| refspatial_sim_v2 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 245,926 | 1 | 1393 | 是 |
| vsi_commercial_procthor | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Video QA | spatial_g3d | video | sifeil | 20,092 | 1 | 1394 | 是 |
| vsi_inhouse_v1_arkitscenes | VQA |  |  |  |  |  |  | VSI-Bench |  | Video QA | spatial_g3d | video | sifeil | 168,597 | 1 | 1395 | 是 |
| srgpt_v3 | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_g3d | image | sifeil | 919,738 | 2 | 1396-1397 | 是 |
| bopask_v2_1m | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_g3d | image | sifeil | 72,415 | 1 | 1398 | 是 |
| structured_video_captioning | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm | video | xuali | 209,978 | 1 | 1466 | 是 |
| cosmos3_vfm_video_captioning_animation | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 24 | 1 | 1476 | 是 |
| cosmos3_vfm_video_captioning_cartoon | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 7 | 1 | 1477 | 是 |
| cosmos3_vfm_video_captioning_game | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 8 | 1 | 1478 | 是 |
| cosmos3_vfm_video_captioning_digital | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 36 | 1 | 1479 | 是 |
| cosmos3_vfm_video_captioning_pattern | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 79 | 1 | 1480 | 是 |
| cosmos3_vfm_video_captioning_tvdrama | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,981 | 1 | 1481 | 是 |
| cosmos3_vfm_video_captioning_movie | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,982 | 1 | 1482 | 是 |
| cosmos3_vfm_video_captioning_talkshow | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 10,000 | 1 | 1483 | 是 |
| cosmos3_vfm_video_captioning_fashion | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,959 | 1 | 1484 | 是 |
| cosmos3_vfm_video_captioning_news | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,999 | 1 | 1485 | 是 |
| cosmos3_vfm_video_captioning_home | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,996 | 1 | 1486 | 是 |
| cosmos3_vfm_video_captioning_cooking | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,998 | 1 | 1487 | 是 |
| cosmos3_vfm_video_captioning_food | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,989 | 1 | 1488 | 是 |
| cosmos3_vfm_video_captioning_talkinghead | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,992 | 1 | 1489 | 是 |
| cosmos3_vfm_video_captioning_review | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,990 | 1 | 1490 | 是 |
| cosmos3_vfm_video_captioning_person | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,958 | 1 | 1491 | 是 |
| cosmos3_vfm_video_captioning_travel | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,999 | 1 | 1492 | 是 |
| cosmos3_vfm_video_captioning_drone | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 10,000 | 1 | 1493 | 是 |
| cosmos3_vfm_video_captioning_animal | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,995 | 1 | 1494 | 是 |
| cosmos3_vfm_video_captioning_howto | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,997 | 1 | 1495 | 是 |
| cosmos3_vfm_video_captioning_nature | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 10,000 | 1 | 1496 | 是 |
| cosmos3_vfm_video_captioning_sports | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,992 | 1 | 1497 | 是 |
| cosmos3_vfm_video_captioning_pets | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,997 | 1 | 1498 | 是 |
| cosmos3_vfm_video_captioning_city | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 10,000 | 1 | 1499 | 是 |
| cosmos3_vfm_video_captioning_egocentric | Caption | VFM caption |  |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 9,999 | 1 | 1500 | 是 |
| cosmos3_vfm_video_captioning_driving | Caption | VFM caption | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos3_vfm_video_captioning | video | xuali | 10,000 | 1 | 1501 | 是 |
| pointing_inhouse_v1_robospatial_arkit | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | RoboSpatial-Home（同源训练集） |  | 2D Grounding | spatial_g3d | image | sifeil | 396,419 | 1 | 1502 | 是 |
| robotic_high_level_planning_behavior_1k_20260410 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Visual QA | reasoner_capabilities | image | xuali | 83,452 | 1 | 1503 | 是 |
| foundationmotion_videoqa_20260408 | VQA |  |  |  |  |  |  |  |  | Video QA | reasoner_capabilities | video | xuali | 492,899 | 1 | 1504 | 是 |
| mecka_dense_caption_20260413 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos3_video | video | yinc | 10,074 | 1 | 1589 | 是 |
| erqa_qwen_prompts | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | erqa | image | xuali | 160,594 | 1 | 1590 | 是 |
| erqa_roborefit | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | 2D Grounding | erqa | image | xuali | 36,915 | 1 | 1591 | 是 |
| erqa_roboafford_pixmo | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | 2D Grounding | erqa | image | xuali | 161,704 | 1 | 1592 | 是 |
| erqa_roboafford_lvis | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | 2D Grounding | erqa | image | xuali | 45,790 | 1 | 1593 | 是 |
| erqa_oxe_grounding | Grounding |  |  |  |  |  |  | ERQA |  | 2D Grounding | erqa | image | xuali | 479,688 | 1 | 1594 | 是 |
| erqa_robopoint | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | 2D Grounding | erqa | image | xuali | 666,578 | 1 | 1595 | 是 |
| spatial_reasoning_qa_freespace_v0 | Grounding |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | spatial_intelligence | image | xuali | 9,730 | 1 | 1596 | 是 |
| aetc_v0.4_20260414 | 视觉推理 |  |  |  |  |  |  |  | 旧版本 | Video Reasoning | reasoner_capabilities | video | xuali | 44,029 | 1 | 1597 | 是 |
| spatial_intelligence_sdg_v0 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 621,310 | 1 | 1598 | 是 |
| vsi_commercial_arkitscenes | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Video QA | spatial_g3d | video | sifeil | 57,816 | 1 | 1599 | 是 |
| omnicorpus_CC-MAIN-2015-32 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 3,274 | 1 | 1600 | 是 |
| omnicorpus_CC-MAIN-2015-22 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 4,039 | 1 | 1601 | 是 |
| omnicorpus_CC-MAIN-2015-27 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 2,112 | 1 | 1602 | 是 |
| omnicorpus_CC-MAIN-2016-18 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 2,626 | 1 | 1603 | 是 |
| omnicorpus_CC-MAIN-2015-11 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 3,930 | 1 | 1604 | 是 |
| omnicorpus_CC-MAIN-2015-18 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 4,000 | 1 | 1605 | 是 |
| omnicorpus_CC-MAIN-2015-40 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 4,477 | 1 | 1606 | 是 |
| omnicorpus_CC-MAIN-2016-30 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 4,456 | 1 | 1607 | 是 |
| omnicorpus_CC-MAIN-2014-52 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 4,580 | 1 | 1608 | 是 |
| omnicorpus_CC-MAIN-2015-35 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 5,327 | 1 | 1609 | 是 |
| omnicorpus_CC-MAIN-2016-26 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 3,126 | 1 | 1610 | 是 |
| omnicorpus_CC-MAIN-2015-06 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 4,610 | 1 | 1611 | 是 |
| omnicorpus_CC-MAIN-2017-09 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 7,153 | 1 | 1612 | 是 |
| omnicorpus_CC-MAIN-2014-49 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 3,403 | 1 | 1613 | 是 |
| omnicorpus_CC-MAIN-2016-36 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 3,712 | 1 | 1614 | 是 |
| omnicorpus_CC-MAIN-2015-48 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 6,147 | 1 | 1615 | 是 |
| omnicorpus_CC-MAIN-2016-22 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 5,838 | 1 | 1616 | 是 |
| omnicorpus_CC-MAIN-2015-14 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 4,512 | 1 | 1617 | 是 |
| omnicorpus_CC-MAIN-2016-40 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 6,093 | 1 | 1618 | 是 |
| omnicorpus_CC-MAIN-2014-23 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 5,307 | 1 | 1619 | 是 |
| omnicorpus_CC-MAIN-2017-04 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 8,313 | 1 | 1620 | 是 |
| omnicorpus_CC-MAIN-2016-07 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 8,173 | 1 | 1621 | 是 |
| omnicorpus_CC-MAIN-2014-15 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 13,775 | 1 | 1622 | 是 |
| omnicorpus_CC-MAIN-2014-41 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 6,998 | 1 | 1623 | 是 |
| omnicorpus_CC-MAIN-2016-44 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 11,128 | 1 | 1624 | 是 |
| omnicorpus_CC-MAIN-2014-42 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 8,858 | 1 | 1625 | 是 |
| omnicorpus_CC-MAIN-2014-35 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 12,969 | 1 | 1626 | 是 |
| omnicorpus_CC-MAIN-2017-13 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 14,590 | 1 | 1627 | 是 |
| omnicorpus_CC-MAIN-2014-10 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 15,521 | 1 | 1628 | 是 |
| omnicorpus_CC-MAIN-2017-17 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 16,954 | 1 | 1629 | 是 |
| omnicorpus_CC-MAIN-2017-22 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 18,667 | 1 | 1630 | 是 |
| omnicorpus_CC-MAIN-2017-30 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 24,564 | 1 | 1631 | 是 |
| omnicorpus_CC-MAIN-2017-26 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 24,775 | 1 | 1632 | 是 |
| omnicorpus_CC-MAIN-2017-39 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 37,643 | 1 | 1633 | 是 |
| omnicorpus_CC-MAIN-2013-48 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 30,391 | 1 | 1635 | 是 |
| omnicorpus_CC-MAIN-2018-34 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 40,612 | 1 | 1636 | 是 |
| omnicorpus_CC-MAIN-2013-20 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 43,418 | 1 | 1637 | 是 |
| omnicorpus_CC-MAIN-2017-34 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 41,160 | 1 | 1638 | 是 |
| omnicorpus_CC-MAIN-2017-43 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 48,549 | 1 | 1640 | 是 |
| omnicorpus_CC-MAIN-2018-39 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 51,127 | 1 | 1641 | 是 |
| omnicorpus_CC-MAIN-2017-47 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 57,753 | 1 | 1642 | 是 |
| omnicorpus_CC-MAIN-2018-13 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 57,521 | 1 | 1643 | 是 |
| omnicorpus_CC-MAIN-2018-47 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 59,914 | 1 | 1644 | 是 |
| omnicorpus_CC-MAIN-2018-43 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 64,181 | 1 | 1645 | 是 |
| omnicorpus_CC-MAIN-2017-51 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 71,213 | 1 | 1646 | 是 |
| omnicorpus_CC-MAIN-2018-17 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 112,636 | 1 | 1647 | 是 |
| omnicorpus_CC-MAIN-2020-16 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 105,693 | 1 | 1648 | 是 |
| omnicorpus_CC-MAIN-2019-30 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 98,318 | 1 | 1649 | 是 |
| omnicorpus_CC-MAIN-2019-18 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 108,949 | 1 | 1650 | 是 |
| omnicorpus_CC-MAIN-2018-51 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 116,008 | 1 | 1651 | 是 |
| omnicorpus_CC-MAIN-2018-05 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 100,003 | 1 | 1652 | 是 |
| omnicorpus_CC-MAIN-2019-35 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 106,466 | 1 | 1653 | 是 |
| omnicorpus_CC-MAIN-2019-26 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 113,093 | 1 | 1654 | 是 |
| omnicorpus_CC-MAIN-2020-24 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 129,450 | 1 | 1655 | 是 |
| omnicorpus_CC-MAIN-2018-09 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 123,228 | 1 | 1656 | 是 |
| omnicorpus_CC-MAIN-2022-05 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 134,127 | 1 | 1657 | 是 |
| omnicorpus_CC-MAIN-2019-22 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 113,444 | 1 | 1658 | 是 |
| omnicorpus_CC-MAIN-2020-29 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 130,583 | 1 | 1659 | 是 |
| omnicorpus_CC-MAIN-2022-21 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 136,706 | 1 | 1660 | 是 |
| omnicorpus_CC-MAIN-2019-04 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | image | ypang | 130,829 | 1 | 1661 | 是 |
| molparser_7m_valid | OCR |  |  |  | 有限模板池 |  |  |  |  | OCR | molparser_7m | image | yufhuang | 403 | 1 | 1662 | 是 |
| molparser_7m_test_simple_10k | OCR |  |  |  | 有限模板池 |  |  |  |  | OCR | molparser_7m | image | yufhuang | 10,000 | 1 | 1663 | 是 |
| molparser_7m_pretrain_synthetic_7m | OCR |  |  |  | 有限模板池 |  |  |  |  | OCR | molparser_7m | image | yufhuang | 7,720,468 | 8 | 1664-1671 | 是 |
| molparser_7m_sft_real | OCR |  |  |  | 有限模板池 |  |  |  |  | OCR | molparser_7m | image | yufhuang | 91,166 | 1 | 1672 | 是 |
| molparser_7m_test_markush_10k | OCR |  |  |  | 有限模板池 |  |  |  |  | OCR | molparser_7m | image | yufhuang | 10,000 | 1 | 1673 | 是 |
| Cocotextv2_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,480 | 1 | 1674 | 是 |
| Cdla_multi_category_layout_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 1675 | 是 |
| Cdla_single_layout_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 1676 | 是 |
| Heirtext_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,272 | 1 | 1677 | 是 |
| Humanpart_single_category_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 14,962 | 1 | 1678 | 是 |
| Crowdhuman_single_category_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,000 | 1 | 1679 | 是 |
| Flickr30k_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 665,161 | 1 | 1680 | 是 |
| ICDAR2015_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 993 | 1 | 1681 | 是 |
| ICDAR2013_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 229 | 1 | 1682 | 是 |
| Art_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 55,320 | 1 | 1683 | 是 |
| M6doc_multi_category_layout_grounding_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 1684 | 是 |
| Humanref_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 37,057 | 1 | 1685 | 是 |
| MOT17_single_category_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,316 | 1 | 1686 | 是 |
| Bdd100k_multi_category_positive_detection_locate_anything | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 1 | 1687 | 是 |
| Bdd100k_multi_category_detection_locate_anything | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 1 | 1688 | 是 |
| Humanref_pointing_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 37,057 | 1 | 1689 | 是 |
| MOT20_single_category_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,931 | 1 | 1690 | 是 |
| M6doc_single_category_layout_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 1691 | 是 |
| OWDOD_pointing_locate_anything | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 1692 | 是 |
| OWDOD_single_category_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 1693 | 是 |
| LSVT_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 29,992 | 1 | 1694 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,371 | 1 | 1695 | 是 |
| Doclaynet_single_category_layout_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,371 | 1 | 1696 | 是 |
| Egoobjects_multi_category_positive_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 1 | 1697 | 是 |
| Egoobjects_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 1 | 1698 | 是 |
| OCR_dense_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 57,930 | 1 | 1699 | 是 |
| Nuimages_multi_category_positive_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 60,277 | 1 | 1700 | 是 |
| Nuimages_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 67,270 | 1 | 1701 | 是 |
| Deepfashion2_single_category_dectection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 191,968 | 1 | 1702 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 1703 | 是 |
| Paco_ego4d_multi_category_positive_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 1704 | 是 |
| Paco_lvis_multi_category_positive_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 1705 | 是 |
| Paco_lvis_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 1706 | 是 |
| Object365_dense_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 2 | 1707-1708 | 是 |
| Object365_dense_single_category_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 1 | 1709 | 是 |
| Object365_dense_multi_category_positive_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 1 | 1710 | 是 |
| RCTW_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 7,986 | 1 | 1711 | 是 |
| Blip3_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 294,856 | 1 | 1712 | 是 |
| Pixmo-count_pointing_locate_anything | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 34,295 | 1 | 1713 | 是 |
| Object365_pointing_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 211,674 | 1 | 1714 | 是 |
| SROIE_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 704 | 1 | 1715 | 是 |
| Object365_groundingv1_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 407,991 | 1 | 1716 | 是 |
| ReCTS_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 19,998 | 1 | 1717 | 是 |
| Tabrecset_chinese_no-line_layout_grounding_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,501 | 1 | 1718 | 是 |
| Tabrecset_chinese_all-line_layout_grounding_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,528 | 1 | 1719 | 是 |
| Sku110k_pointing_locate_anything | Grounding |  |  |  | 有限模板池 |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,218 | 1 | 1720 | 是 |
| Sku110k_single_category_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,218 | 1 | 1721 | 是 |
| Tabrecset_english_all-line_layout_grounding_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,316 | 1 | 1722 | 是 |
| Tabrecset_english_three-line_layout_grounding_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,113 | 1 | 1723 | 是 |
| Tabrecset_english_no-line_layout_grounding_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,113 | 1 | 1724 | 是 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,501 | 1 | 1725 | 是 |
| Refcocog_grounding_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 1 | 1726 | 是 |
| Roboafford_grounding_locate_anything | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 64,514 | 1 | 1727 | 是 |
| WildReceipt_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,267 | 1 | 1728 | 是 |
| gRefcoco_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 209,344 | 1 | 1729 | 是 |
| TextOCR_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 21,778 | 1 | 1730 | 是 |
| Partimagenetpp_single_category_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 101,795 | 1 | 1731 | 是 |
| RoboAfford_pointing_locate_anything | Grounding |  | 机器人 / 具身 |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 62,803 | 1 | 1732 | 是 |
| OpenImages_pointing_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 241,616 | 1 | 1733 | 是 |
| Blip3_text_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 514,150 | 1 | 1734 | 是 |
| V3det_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,354 | 2 | 1735-1736 | 是 |
| V3det_single_category_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,353 | 1 | 1737 | 是 |
| Pixmo_points_pointing_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 572,452 | 1 | 1738 | 是 |
| V3det_multi_category_positive_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,354 | 1 | 1739 | 是 |
| OpenImages_groundingv1_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 469,717 | 1 | 1740 | 是 |
| Tablebank_layout_grounding_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 278,582 | 1 | 1741 | 是 |
| Publaynet_single_category_layout_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,684 | 1 | 1742 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,684 | 1 | 1743 | 是 |
| Object365_multi_category_detectionv3_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 12 | 1744-1755 | 是 |
| Object365_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 12 | 1756-1767 | 是 |
| Object365_single_category_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 3 | 1768-1770 | 是 |
| IDLOCR_text_detection_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,105,222 | 3 | 1771-1773 | 是 |
| Openimages_groundingv2_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,428,025 | 2 | 1774-1775 | 是 |
| Openimages_multi_category_detectionv3_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 10 | 1776-1785 | 是 |
| Object365_multi_category_positive_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 2 | 1786-1787 | 是 |
| Openimages_multi_category_positive_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 2 | 1788-1789 | 是 |
| Openimages_multi_category_detectionv2_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 10 | 1790-1799 | 是 |
| UnSplash_groundingv1_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 387,303 | 1 | 1800 | 是 |
| Openimages_multi_category_detection_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 10 | 1801-1810 | 是 |
| Openimages_single_category_detection_locate_anything | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 2 | 1811-1812 | 是 |
| MOT20_pointing_locate_anything | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,931 | 1 | 1813 | 是 |
| Object365_multi_category_detectionv2_locate_anything | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 12 | 1814-1825 | 是 |
| unichart | 视觉推理 |  |  | 自由问题 |  |  |  |  |  | Image Reasoning | nemotron_nano_v2_vl_sft | image | svasilev | 504,885 | 1 | 1826 | 是 |
| erqa_qwen_prompts_format_converted | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | erqa | image | yinc | 160,594 | 1 | 1828 | 是 |
| erqa_roboafford_lvis_format_converted | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 45,790 | 1 | 1829 | 是 |
| erqa_roboafford_pixmo_format_converted | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 161,704 | 1 | 1830 | 是 |
| erqa_roborefit_format_converted | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 36,915 | 1 | 1831 | 是 |
| erqa_robopoint_format_converted | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 666,577 | 1 | 1833 | 是 |
| aetc_v0.4_20260417 | 视觉推理 |  |  |  |  |  |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 44,040 | 1 | 1834 | 是 |
| cosmos_upsampler_sft_iris_probe_1776619836 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  |  |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 1 | 1 | 1835 | 是 |
| cosmos_upsampler_sft_gen_us3.0_t2v_dv3.0.2 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 419,944 | 4 | 1836-1839 | 是 |
| cosmos_upsampler_sft_gen_us3.0_i2v_dv3.0.2 | VQA | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos_upsampler_sft | image | yifand | 419,930 | 4 | 1840-1843 | 是 |
| cosmos_upsampler_sft_gen_us3.0_t2i_dv3.0.2 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 517,185 | 5 | 1844-1848 | 是 |
| plm_auto_yt1b_cap_clip | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,343,150 | 6 | 1849-1854 | 是 |
| image_captioning_1m_df_v1_rinse_qwen3p6_test | Caption |  |  |  |  |  |  |  |  | Image Captioning | nemotron_nano_v2_vl_sft | image | ypang | 500 | 1 | 1855 | 是 |
| plm_auto_yt1b_mcqa | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 3,080,060 | 12 | 1856-1867 | 是 |
| mathnet_text_reasoning | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | mathnet_v0 | text | sdharur | 24,282 | 1 | 2083 | 是 |
| mathnet_single_image_reasoning | 视觉推理 |  |  |  |  |  |  |  |  | Image Reasoning | mathnet_v0 | image | sdharur | 3,733 | 1 | 2084 | 是 |
| mathnet_multi_image_reasoning | 视觉推理 |  |  |  |  |  |  |  |  | Image Reasoning | mathnet_v0 | image | sdharur | 1,327 | 1 | 2085 | 是 |
| multimath_300k_instruction_all | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | multimath_300k | image | sdharur | 1,194,464 | 2 | 2112-2113 | 是 |
| coco_depth | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | spatial_g3d | image | sifeil | 100,252 | 101 | 2115-2215 | 是 |
| embodied_r1_fsd_merged | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  | 旧版本 | Visual QA | spatial_g3d | image | sifeil | 32,790 | 33 | 2216-2248 | 是 |
| vsi_inhouse_v2 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  | VSI-Bench |  | Video QA | spatial_g3d | image | sifeil | 43,567 | 44 | 2249-2292 | 是 |
| pointing_inhouse_v2 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | spatial_g3d | image | sifeil | 278,322 | 279 | 2293-2571 | 是 |
| spatial_intelligence_sdg_v0.2.1_single_category_only_size_and_count | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 55,824 | 1 | 2572 | 是 |
| spatial_intelligence_sdg_v0.2.1_single_category_only_camera_and_viewpoint | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 74,676 | 1 | 2573 | 是 |
| spatial_intelligence_sdg_v0.2.1_single_category_only_complex_reasoning | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 105,776 | 1 | 2574 | 是 |
| spatial_intelligence_sdg_v0.2.1_single_category_only_grounding_and_placement | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 101,071 | 1 | 2575 | 是 |
| spatial_intelligence_sdg_v0.2.1_single_category_only_distance_and_depth | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 114,198 | 1 | 2576 | 是 |
| spatial_intelligence_sdg_v0.2.1_single_category_only_direction_and_position | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 127,039 | 1 | 2577 | 是 |
| cosmos_upsampler_sft_gen_us4.1_t2v_dv4.1.0 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 268,000 | 3 | 2578-2580 | 是 |
| cosmos_upsampler_sft_gen_us4.1_t2i_dv4.1.0 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 263,663 | 3 | 2581-2583 | 是 |
| plm_auto_yt1b_cap_full | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,987,262 | 22 | 2584-2605 | 是 |
| llava_video_178k_0_30_s_youtube_v0_1_cap_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 72,877 | 1 | 2606 | 是 |
| llava_video_178k_30_60_s_youtube_v0_1_cap_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 19,966 | 1 | 2607 | 是 |
| llava_video_178k_1_2_m_youtube_v0_1_cap_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 22,676 | 1 | 2608 | 是 |
| llava_video_178k_2_3_m_youtube_v0_1_cap_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | video | ypang | 24,667 | 1 | 2609 | 是 |
| plm_auto_yt1b_cap_clip_reencoded | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,343,090 | 7 | 2610-2616 | 是 |
| cosmos_upsampler_sft_gen_us4.1_t2v_only_dv4.1.0 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 134,000 | 2 | 2617-2618 | 是 |
| cosmos_upsampler_sft_gen_us4.2_t2v_dv4.2.0 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | 未标注 | heghbalzadeh | 268,000 | 4 | 2621-2624 | 是 |
| aetc_v0.5_20260422 | 视觉推理 |  |  |  |  |  |  |  |  | Video Reasoning | reasoner_capabilities | 未标注 | xuali | 44,040 | 1 | 2626 | 是 |
| spatial_intelligence_sdg_v0.2.1_sage_augmented | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_intelligence | 未标注 | xuali | 100,000 | 1 | 2629 | 是 |
| spatial_intelligence_sdg_v0.2.1_sage_unaugmented | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_intelligence | 未标注 | xuali | 99,998 | 1 | 2630 | 是 |
| plm_auto_yt1b_mcqa_reencoded | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 3,078,481 | 16 | 2631-2646 | 是 |
| spatial_intelligence_sdg_v0.2.2 | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | spatial_intelligence | 未标注 | xuali | 582,827 | 1 | 2647 | 是 |
| llava_video_178k_30_60_s_youtube_oe_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 502,475 | 1 | 2650 | 是 |
| llava_video_178k_1_2_m_youtube_oe_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 584,134 | 1 | 2651 | 是 |
| llava_video_178k_2_3_m_youtube_oe_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 639,114 | 1 | 2652 | 是 |
| llava_video_178k_0_30_s_youtube_oe_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由问题 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 1,760,622 | 2 | 2653-2654 | 是 |
| mathgen_v0 | 视觉推理 |  |  |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | synthetic_math_datasets | image | sdharur | 10,000,032 | 11 | 2655-2665 | 是 |
| llava_video_178k_30_60_s_youtube_mc_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 168,485 | 1 | 2667 | 是 |
| cosmos_upsampler_sft_gen_us4.2_t2i_dv4.2.0 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | 未标注 | heghbalzadeh | 263,663 | 3 | 2668-2670 | 是 |
| cosmos_upsampler_sft_gen_us4.2_i2v_only_dv4.2.0 | VQA | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos_upsampler_sft | 未标注 | heghbalzadeh | 115,971 | 2 | 2671-2672 | 是 |
| cosmos_upsampler_sft_gen_us4.2_t2v_only_dv4.2.0 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | 未标注 | heghbalzadeh | 134,000 | 2 | 2673-2674 | 是 |
| omnicorpus_CC-MAIN-2013-20_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 42,503 | 1 | 2675 | 是 |
| omnicorpus_CC-MAIN-2013-48_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 29,098 | 1 | 2676 | 是 |
| omnicorpus_CC-MAIN-2014-10_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 14,405 | 1 | 2677 | 是 |
| omnicorpus_CC-MAIN-2014-15_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 13,463 | 1 | 2678 | 是 |
| omnicorpus_CC-MAIN-2014-23_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 5,176 | 1 | 2679 | 是 |
| omnicorpus_CC-MAIN-2014-35_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 12,678 | 1 | 2680 | 是 |
| omnicorpus_CC-MAIN-2014-41_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 6,861 | 1 | 2681 | 是 |
| omnicorpus_CC-MAIN-2014-42_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 8,626 | 1 | 2682 | 是 |
| omnicorpus_CC-MAIN-2014-49_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 3,328 | 1 | 2683 | 是 |
| omnicorpus_CC-MAIN-2014-52_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 4,479 | 1 | 2684 | 是 |
| omnicorpus_CC-MAIN-2015-06_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 4,505 | 1 | 2685 | 是 |
| omnicorpus_CC-MAIN-2015-11_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 3,850 | 1 | 2686 | 是 |
| omnicorpus_CC-MAIN-2015-14_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 4,423 | 1 | 2687 | 是 |
| omnicorpus_CC-MAIN-2015-18_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 3,927 | 1 | 2688 | 是 |
| omnicorpus_CC-MAIN-2015-22_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 3,947 | 1 | 2689 | 是 |
| omnicorpus_CC-MAIN-2015-27_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 2,068 | 1 | 2690 | 是 |
| omnicorpus_CC-MAIN-2015-32_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 3,200 | 1 | 2691 | 是 |
| omnicorpus_CC-MAIN-2015-35_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 5,203 | 1 | 2692 | 是 |
| omnicorpus_CC-MAIN-2015-40_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 4,385 | 1 | 2693 | 是 |
| omnicorpus_CC-MAIN-2015-48_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 6,008 | 1 | 2694 | 是 |
| omnicorpus_CC-MAIN-2016-07_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 7,992 | 1 | 2695 | 是 |
| omnicorpus_CC-MAIN-2016-18_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 2,570 | 1 | 2696 | 是 |
| omnicorpus_CC-MAIN-2016-22_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 5,680 | 1 | 2697 | 是 |
| omnicorpus_CC-MAIN-2016-26_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 3,057 | 1 | 2698 | 是 |
| omnicorpus_CC-MAIN-2016-30_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 4,287 | 1 | 2699 | 是 |
| omnicorpus_CC-MAIN-2016-36_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 3,626 | 1 | 2700 | 是 |
| omnicorpus_CC-MAIN-2016-40_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 5,967 | 1 | 2701 | 是 |
| omnicorpus_CC-MAIN-2016-44_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 10,931 | 1 | 2702 | 是 |
| omnicorpus_CC-MAIN-2017-04_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 8,128 | 1 | 2703 | 是 |
| omnicorpus_CC-MAIN-2017-09_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 6,927 | 1 | 2704 | 是 |
| omnicorpus_CC-MAIN-2017-13_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 14,314 | 1 | 2705 | 是 |
| omnicorpus_CC-MAIN-2017-17_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 16,643 | 1 | 2706 | 是 |
| omnicorpus_CC-MAIN-2017-22_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 18,316 | 1 | 2707 | 是 |
| omnicorpus_CC-MAIN-2017-26_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 24,220 | 1 | 2708 | 是 |
| omnicorpus_CC-MAIN-2017-30_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 24,076 | 1 | 2709 | 是 |
| omnicorpus_CC-MAIN-2017-34_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 40,356 | 1 | 2710 | 是 |
| omnicorpus_CC-MAIN-2017-39_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 36,853 | 1 | 2711 | 是 |
| omnicorpus_CC-MAIN-2017-43_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 47,599 | 1 | 2712 | 是 |
| omnicorpus_CC-MAIN-2017-47_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 56,574 | 1 | 2713 | 是 |
| sims_vsi | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench | 旧版本 | Video QA | spatial_g3d | 未标注 | sifeil | 42,085 | 43 | 2714-2756 | 是 |
| omnicorpus_CC-MAIN-2017-51_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 69,213 | 1 | 2757 | 是 |
| omnicorpus_CC-MAIN-2018-05_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 97,078 | 1 | 2758 | 是 |
| cosmos3_identity | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | model_identity | 未标注 | xuali | 1,000 | 1 | 2759 | 是 |
| plm_auto_yt1b_cap_clip_reencoded_rinse_qwen3p6_27b_v1 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 1,342,810 | 2 | 2760-2761 | 是 |
| llava_video_178k_0_30_s_youtube_mc_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 167,516 | 1 | 2762 | 是 |
| omnicorpus_CC-MAIN-2018-09_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 118,707 | 1 | 2763 | 是 |
| omnicorpus_CC-MAIN-2018-13_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 56,192 | 1 | 2764 | 是 |
| omnicorpus_CC-MAIN-2018-34_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 39,638 | 1 | 2765 | 是 |
| omnicorpus_CC-MAIN-2018-39_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 50,005 | 1 | 2766 | 是 |
| omnicorpus_CC-MAIN-2018-43_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 61,791 | 1 | 2767 | 是 |
| omnicorpus_CC-MAIN-2018-47_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 58,544 | 1 | 2768 | 是 |
| omnicorpus_CC-MAIN-2018-51_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 113,550 | 1 | 2769 | 是 |
| omnicorpus_CC-MAIN-2019-04_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 128,129 | 1 | 2770 | 是 |
| omnicorpus_CC-MAIN-2019-18_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 106,165 | 1 | 2771 | 是 |
| omnicorpus_CC-MAIN-2019-22_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 110,556 | 1 | 2772 | 是 |
| omnicorpus_CC-MAIN-2019-26_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 110,138 | 1 | 2773 | 是 |
| omnicorpus_CC-MAIN-2019-30_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 95,813 | 1 | 2774 | 是 |
| omnicorpus_CC-MAIN-2019-35_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 102,132 | 1 | 2775 | 是 |
| omnicorpus_CC-MAIN-2020-16_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 101,598 | 1 | 2776 | 是 |
| omnicorpus_CC-MAIN-2020-24_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 126,076 | 1 | 2777 | 是 |
| omnicorpus_CC-MAIN-2020-29_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 126,566 | 1 | 2778 | 是 |
| omnicorpus_CC-MAIN-2022-05_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 129,620 | 1 | 2779 | 是 |
| omnicorpus_CC-MAIN-2022-21_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 132,165 | 1 | 2780 | 是 |
| plm_human_fgqa_crosstask_reencoded | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 16,080 | 1 | 2781 | 是 |
| plm_human_fgqa_egoexo4d_reencoded | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 126,049 | 1 | 2782 | 是 |
| llava_video_178k_1_2_m_youtube_mc_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 168,475 | 1 | 2783 | 是 |
| llava_video_178k_2_3_m_youtube_mc_v0_1_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 169,433 | 1 | 2784 | 是 |
| plm_human_fgqa_ego4d_reencoded | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 221,645 | 2 | 2785-2786 | 是 |
| plm_human_fgqa_ht100m_reencoded | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 1,403,514 | 8 | 2787-2794 | 是 |
| omnicorpus_CC-MAIN-2018-17_rinse_qwen3p6_27b_v1 | Interleave |  |  |  |  |  |  |  |  | Interleave Pretrain | cosmos3_interleave | 未标注 | ypang | 110,563 | 1 | 2795 | 是 |
| cosmos_upsampler_sft_heghbalzadeh_v42_probe_1778739783 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  |  |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 1 | 1 | 2796 | 是 |
| cosmos_upsampler_sft_gen_us4.2_t2v_only_dv4.2.0_distill_opus_kl_v1 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  | 旧版本 | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 133,998 | 2 | 2797-2798 | 是 |
| cosmos_upsampler_sft_gen_us4.2_i2v_only_dv4.2.0_distill_opus_kl_v1 | VQA | Prompt upsampling（Cosmos 生成模型） |  |  |  |  |  |  | 旧版本 | Visual Instruction Tuning | cosmos_upsampler_sft | image | heghbalzadeh | 115,967 | 1 | 2799 | 是 |
| plm_human_fgqa_crosstask_reencoded_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 16,076 | 1 | 2800 | 是 |
| plm_human_fgqa_ego4d_reencoded_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 221,533 | 1 | 2801 | 是 |
| plm_human_fgqa_egoexo4d_reencoded_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 126,006 | 1 | 2802 | 是 |
| plm_human_fgqa_ht100m_reencoded_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 1,402,076 | 2 | 2803-2804 | 是 |
| cosmos_upsampler_sft_gen_us4.2_t2v_only_dv4.2.0_distill_opus_kl_v2 | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 669,980 | 8 | 2805-2812 | 是 |
| cosmos_upsampler_sft_gen_us4.2_i2v_only_dv4.2.0_distill_opus_kl_v2 | VQA | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos_upsampler_sft | image | heghbalzadeh | 579,812 | 3 | 2813-2815 | 是 |
| hispatial | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_g3d | 未标注 | sifeil | 172,335 | 173 | 2816-2988 | 是 |
| refspatial_ca1m_v1 | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_g3d | 未标注 | sifeil | 500,000 | 500 | 2989-3488 | 是 |
| plm_auto_yt1b_mcqa_reencoded_rinse_qwen3p6_27b_v1 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 3,071,645 | 4 | 3489-3492 | 是 |
| sims_vsi_v1 | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Video QA | spatial_g3d | 未标注 | sifeil | 42,085 | 43 | 3493-3535 | 是 |
| vsi_inhouse_v3 | VQA |  |  |  |  |  |  | VSI-Bench |  | Video QA | spatial_g3d | 未标注 | sifeil | 43,567 | 44 | 3536-3579 | 是 |
| pointing_inhouse_v3 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 275,903 | 1 | 3580 | 是 |
| vsi_inhouse_v4 | VQA |  |  |  |  |  |  | VSI-Bench |  | Video QA | spatial_g3d | interleaved | sifeil | 42,167 | 1 | 3581 | 是 |
| hue_human_pbench_v2_full_20260414 | VQA | 生成视频评测（PBench / HUE） |  |  | 模板（含近义改写） |  |  | PBench |  | Video QA | autohue_human_v1 | video | haotzhang | 6,342 | 1 | 3582 | 是 |
| hue_human_pbench_v2_t2v_full_20260414 | VQA | 生成视频评测（PBench / HUE） |  |  | 模板（含近义改写） |  |  | PBench |  | Video QA | autohue_human_v1 | video | haotzhang | 7,222 | 1 | 3583 | 是 |
| nv_metropolis_refcoco_updated_qwen3_vl_format | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 14,694 | 2 | 3584-3585 | 是 |
| camera_motion_v1_20260410 | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos_camera_motion | video | shitaot | 630,282 | 64 | 3586-3649 | 是 |
| av_object_20250929 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 10,109 | 2 | 3650-3651 | 是 |
| clevrer_20250923 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 152,572 | 16 | 3652-3667 | 是 |
| inflevel_lab_20250829 | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 11,544 | 2 | 3668-3669 | 是 |
| intphys_20250829 | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 30,000 | 3 | 3670-3672 | 是 |
| metropolis_its_20251119 | VQA |  | 智慧城市 / 仓储监控 |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos_reason2 | image | xuali | 232,359 | 24 | 3673-3696 | 是 |
| metropolis_its_TL_20251119 | Caption |  | 智慧城市 / 仓储监控 |  | Caption 回答大量重复 |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 1,466 | 1 | 3697 | 是 |
| perception_test_mcq_20250828 | VQA |  |  |  | 有限模板池 |  |  | PerceptionTest |  | Video QA | cosmos_reason2 | video | xuali | 7,410 | 1 | 3698 | 是 |
| physgame_20251119 | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 97,705 | 10 | 3699-3708 | 是 |
| qwen3rft_common_sense_robovqa_20250725 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 7,003 | 1 | 3709 | 是 |
| reason1rft_common_sense_av_20250725 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 5,711 | 1 | 3711 | 是 |
| reasoning_common_sense_20251119 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | video | xuali | 59,302 | 6 | 3712-3717 | 是 |
| reasoning_common_sense_20251119_filtered | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | chiawenk | 49,696 | 5 | 3718-3722 | 是 |
| reasoning_common_sense_20251119_reannotated_format_new | 视觉推理 |  |  |  |  |  |  |  |  | Video Reasoning | cosmos_reason2 | video | chiawenk | 49,696 | 5 | 3723-3727 | 是 |
| reasoning_common_sense_20251119_reannotated_format_old | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | chiawenk | 49,696 | 5 | 3728-3732 | 是 |
| reasoning_cosmos_hq_20251119 | 视觉推理 |  |  |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 601,959 | 61 | 3733-3793 | 是 |
| reasoning_robovqa_20251119 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 919,767 | 92 | 3794-3885 | 是 |
| reasoning_video_critique_20250602 | 视觉推理 |  |  |  | 有限模板池 | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 178,823 | 18 | 3886-3903 | 是 |
| rft_0729_av_meta_actions_mcq_20250309 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 626 | 1 | 3905 | 是 |
| rft_0729_holoAssist_mcq_20250309 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 699 | 1 | 3906 | 是 |
| rft_0729_robovqa_mcq_20250309 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 997 | 1 | 3907 | 是 |
| rft_20250512_agibot_mcq_20250309 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 982 | 1 | 3908 | 是 |
| rft_20250512_aot_howto_20250310 | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 21,087 | 3 | 3909-3911 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,394 | 1 | 3912 | 是 |
| rft_20250512_bridgev2_mcq_20250309 | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,483 | 1 | 3913 | 是 |
| rft_20250512_common_sense_easy_20250313 | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 5,251 | 1 | 3914 | 是 |
| rft_20250512_common_sense_hard_20250313 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 3,155 | 1 | 3915 | 是 |
| rft_20250512_common_sense_normal_20250313 | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 4,344 | 1 | 3916 | 是 |
| rft_20250512_holoAssist_mcq_20250309 | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,165 | 1 | 3917 | 是 |
| rft_20250512_libero_20250316 | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 34,509 | 4 | 3918-3921 | 是 |
| rft_20250512_robovqa_mcq_20250309 | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,893 | 1 | 3922 | 是 |
| star_20250923 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 45,731 | 5 | 3923-3927 | 是 |
| tl_2dvlm_20250627 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 34,671 | 4 | 3928-3931 | 是 |
| tl_activitynet_20250630 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 19,180 | 2 | 3932-3933 | 是 |
| understanding_common_sense_20251119 | VQA |  |  |  |  |  |  |  | 旧版本 | Video QA | cosmos_reason2 | video | xuali | 99,000 | 10 | 3934-3943 | 是 |
| understanding_common_sense_20251119_filtered | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos_reason2 | video | chiawenk | 81,306 | 9 | 3944-3952 | 是 |
| understanding_common_sense_20251119_reannotated | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos_reason2 | video | chiawenk | 70,816 | 8 | 3953-3960 | 是 |
| video_critic_v2_20250723_fixed | 视觉推理 | 生成视频瑕疵评判 |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 289,296 | 29 | 3961-3989 | 是 |
| vcf_caption_vidln_kinetics_28k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 25,442 | 1 | 3990 | 是 |
| vcf_caption_vidln_oops_11k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 10,081 | 1 | 3991 | 是 |
| mathgen_v1_100k | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | synthetic_math_datasets | 未标注 | sdharur | 100,064 | 1 | 3992 | 是 |
| cosmos_upsampler_sft_gen_us4.2_i2v_only_dv4.2.0_distill_opus_kl_v1_jun24fix | VQA | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos_upsampler_sft | image | heghbalzadeh | 115,967 | 2 | 3993-3994 | 是 |
| cosmos_upsampler_sft_mads_large_dm_world_scenario_prod_20260507_v2_full_yf23_annotations_jun24fix | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 3,351,219 | 22 | 3995-4016 | 是 |
| cosmos_upsampler_sft_transfer_hq_prod_20260507_v5_maxparallel_annotations_jun24fix | 纯文本 | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Text Instruction Tuning | cosmos_upsampler_sft | text | heghbalzadeh | 2,020,043 | 13 | 4017-4029 | 是 |
| cosmos_upsampler_sft_mads_large_dm_world_scenario_prod_20260507_v2_full_yf23_annotations_jun24fix_subset20k | VQA | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos_upsampler_sft | interleaved | heghbalzadeh | 20,000 | 1 | 4030 | 是 |
| cosmos_upsampler_sft_transfer_hq_prod_20260507_v5_maxparallel_annotations_jun24fix_subset20k | VQA | Prompt upsampling（Cosmos 生成模型） |  |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos_upsampler_sft | interleaved | heghbalzadeh | 20,000 | 1 | 4031 | 是 |
| reason1rft_bridgev2_mcq_20250309 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 247 | 1 | 4032 | 是 |
| rft_0729_agibot_mcq_20250309 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 660 | 1 | 4032 | 是 |
| cosmos3_identity_v2 | 纯文本 |  |  |  |  |  | text only |  | 旧版本 | Text Instruction Tuning | model_identity | text | xuali | 1,000 | 1 | 4033 | 是 |
| vsi_inhouse_v2_sgturn | VQA |  |  |  |  |  |  | VSI-Bench |  | Video QA | spatial_g3d | image | sifeil | 200,000 | 4 | 4034-4037 | 是 |
| pointing_inhouse_v2_sgturn | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | spatial_g3d | image | sifeil | 2,606,625 | 53 | 4050-4102 | 是 |
| embodied_r1_fsd_merged_sgturn | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_g3d | image | sifeil | 59,025 | 2 | 4103-4104 | 是 |
| bopask_v2_1m_sgturn | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_g3d | image | sifeil | 660,225 | 14 | 4105-4118 | 是 |
| llava_video_178k_0_30_s_activitynetqa_oe_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 2,950 | 1 | 4119 | 是 |
| vcf_caption_vidln_uvo_dense_1k_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 563 | 1 | 4120 | 是 |
| cambrians_Ego4d_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 1,851 | 1 | 4121 | 是 |
| vcf_caption_sharegpt4o_3k_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 2,111 | 1 | 4122 | 是 |
| cambrians_sharegpt4o_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 2,111 | 1 | 4123 | 是 |
| llava_video_178k_30_60_s_activitynetqa_oe_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | 未标注 | ypang | 3,840 | 1 | 4124 | 是 |
| llava_video_178k_1_2_m_nextqa_mc_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 4,633 | 1 | 4125 | 是 |
| llava_video_178k_1_2_m_nextqa_oe_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 4,694 | 1 | 4126 | 是 |
| llava_video_178k_0_30_s_perceptiontest_mc_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  | PerceptionTest |  | Video QA | cosmos3_video | 未标注 | ypang | 5,437 | 1 | 4127 | 是 |
| llava_video_178k_0_30_s_nextqa_oe_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 5,492 | 1 | 4128 | 是 |
| llava_video_178k_0_30_s_nextqa_mc_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 5,496 | 1 | 4129 | 是 |
| vcf_caption_vidln_uvo_sparse_6k_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 5,702 | 1 | 4130 | 是 |
| llava_video_178k_30_60_s_nextqa_mc_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | 未标注 | ypang | 6,843 | 1 | 4131 | 是 |
| llava_video_178k_30_60_s_nextqa_oe_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | nemotron_nano_v2_vl_sft | 未标注 | ypang | 6,843 | 1 | 4132 | 是 |
| cambrians_youcook2_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 8,700 | 1 | 4133 | 是 |
| vcf_caption_youcook2_9k_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 8,700 | 1 | 4134 | 是 |
| llava_video_178k_1_2_m_activitynetqa_oe_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 8,590 | 1 | 4135 | 是 |
| vcf_vqa_ego_qa_8k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 7,797 | 1 | 4136 | 是 |
| vcf_classification_k710_40k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 10,000 | 1 | 4137 | 是 |
| vcf_classification_ssv2_40k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 10,000 | 1 | 4138 | 是 |
| cambrians_k710_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 10,000 | 1 | 4139 | 是 |
| vcf_caption_vidln_oops_11k_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 10,081 | 1 | 4140 | 是 |
| vcf_caption_vidln_kinetics_28k_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 25,442 | 1 | 4141 | 是 |
| vcf_vqa_rgbd_110k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 27,354 | 1 | 4142 | 是 |
| vcf_reasoning_next_qa_35k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 34,132 | 1 | 4143 | 是 |
| vcf_reasoning_next_qa_oe_35k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 34,132 | 1 | 4144 | 是 |
| cambrians_textvr_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 有限模板池 |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 39,648 | 1 | 4145 | 是 |
| vcf_reasoning_clevrer_qa_40k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 40,000 | 1 | 4146 | 是 |
| cambrians_vidln_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 44,181 | 1 | 4147 | 是 |
| vcf_reasoning_star_46k_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 45,731 | 1 | 4148 | 是 |
| vcf_vcg_plus_97k_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 96,444 | 1 | 4149 | 是 |
| finevideo_qa_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 217,825 | 1 | 4150 | 是 |
| cambrians_k400_targz_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 221,966 | 1 | 4151 | 是 |
| live_whisperx_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 527,465 | 1 | 4152 | 是 |
| llava_video_178k_30_60_s_perceptiontest_mc_qa_processed_rinse_qwen3p6_27b_v1 | VQA |  |  |  | 模板（含近义改写） |  |  | PerceptionTest |  | Video QA | nemotron_nano_v2_vl_sft | 未标注 | ypang | 618 | 1 | 4153 | 是 |
| molmo2_capqa_rinse_qwen3p6_27b_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 829,361 | 1 | 4154 | 是 |
| erqa_roboafford_lvis_format_converted_sgturn | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | 2D Grounding | erqa | image | yinc | 560,836 | 12 | 4155-4166 | 是 |
| critic-droid_success | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 189,128 | 1 | 4167 | 是 |
| critic-droid_success_val | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 3,817 | 1 | 4168 | 是 |
| erqa_oxe_grounding_format_converted | Grounding |  |  |  |  |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 479,688 | 12 | 4169-4180 | 是 |
| critic-mecka_v0 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 372,787 | 1 | 4181 | 是 |
| critic-mecka_v0_val | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 6,665 | 1 | 4182 | 是 |
| critic-ma2_bimanual_yam | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 185,476 | 1 | 4183 | 是 |
| critic-ma2_bimanual_yam_val | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 3,131 | 1 | 4184 | 是 |
| critic-vi_failback_failures | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 97,791 | 1 | 4187 | 是 |
| critic-vi_failback_failures_val | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 2,001 | 1 | 4188 | 是 |
| critic-vi_failback_correct | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 93,491 | 1 | 4189 | 是 |
| critic-vi_failback_correct_val | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 1,150 | 1 | 4190 | 是 |
| critic-vi_failback_regress | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 88,920 | 1 | 4191 | 是 |
| critic-vi_failback_regress_val | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 919 | 1 | 4192 | 是 |
| erqa_roborefit_format_converted_rinsed | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 36,915 | 1 | 4193 | 是 |
| metropolis_2d-astro_training_20260205_rinsed | VQA |  |  |  | 固定 prompt |  |  | Astro2D（内部） | 旧版本 | Visual QA | cosmos_reason2 | image | xuali | 207,893 | 5 | 4194-4198 | 是 |
| pointing_inhouse_v2_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | spatial_g3d | image | sifeil | 278,312 | 6 | 4199-4204 | 是 |
| erqa_oxe_grounding_format_converted_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 430,046 | 9 | 4205-4213 | 是 |
| pointing_inhouse_v2_sgturn_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | spatial_g3d | image | sifeil | 2,606,615 | 53 | 4214-4266 | 是 |
| erqa_qwen_prompts_collision_fixed | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | erqa | image | xuali | 160,590 | 1 | 4267 | 是 |
| critic-robopulse | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 1,800 | 1 | 4269 | 是 |
| critic-robolab_val | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 500 | 1 | 4270 | 是 |
| av_object_20250929_natural_terms_20260708_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 10,109 | 3 | 4271-4273 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v1 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 10,213 | 3 | 4274-4276 | 是 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v1 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 12,249 | 3 | 4277-4279 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v1 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Collision（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 29,321 | 6 | 4280-4285 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v1 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 250 | 1 | 4286 | 是 |
| av_action_20250929_natural_terms_20260708_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 10,256 | 3 | 4287-4289 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 626 | 1 | 4290 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 1,394 | 1 | 4291 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 115,929 | 24 | 4292-4315 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 12,307 | 3 | 4316-4318 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v1 | video | yifand | 5,711 | 2 | 4319-4320 | 是 |
| av_object_20250929_natural_terms_20260708_v2 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 10,109 | 3 | 4321-4323 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 10,205 | 4 | 4324-4326, 6351 | 否 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 12,249 | 3 | 4327-4329 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Collision（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 29,321 | 6 | 4330-4335 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 250 | 1 | 4336 | 是 |
| av_action_20250929_natural_terms_20260708_v2 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 10,256 | 3 | 4337-4339 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 626 | 1 | 4340 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 1,394 | 1 | 4341 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 115,921 | 25 | 4342-4365, 6351 | 否 |
| reasoning_av_20251119_natural_terms_20260708_v2 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 12,307 | 3 | 4366-4368 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | video | yifand | 5,711 | 2 | 4369-4370 | 是 |
| pointing_inhouse_v2_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | spatial_g3d | image | sifeil | 278,321 | 6 | 4371-4376 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v4 | Grounding |  |  |  |  |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 430,046 | 9 | 4377-4385 | 是 |
| pointing_inhouse_v2_sgturn_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_g3d | image | sifeil | 2,606,624 | 53 | 4386-4438 | 是 |
| erqa_roborefit_format_converted_rinsed_v5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 36,915 | 1 | 4439 | 是 |
| pointing_inhouse_v2_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | spatial_g3d | image | sifeil | 278,322 | 6 | 4440-4445 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 430,046 | 9 | 4446-4454 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v3 | Grounding |  |  |  |  |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 430,046 | 9 | 4455-4463 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_actmcqd1_20260709_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | video | yifand@nvidia.com | 620 | 1 | 4464 | 是 |
| av_action_20250929_natural_terms_20260708_v2_actmcqd1_20260709_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | video | yifand@nvidia.com | 10,240 | 3 | 4465-4467 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_actmcqd1_20260709_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_actmcqd1_20260709_v1 | video | yifand@nvidia.com | 1,390 | 1 | 4468 | 是 |
| erqa_oxe_grounding_format_converted_matched_v6a_original | Grounding |  |  |  |  |  |  | ERQA |  | 2D Grounding | erqa | image | yangf | 430,000 | 9 | 4469-4477 | 是 |
| erqa_oxe_grounding_format_converted_matched_v6a_v1 | Grounding |  |  |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yangf | 430,000 | 9 | 4478-4486 | 是 |
| erqa_oxe_grounding_format_converted_matched_v6a_v4 | Grounding |  |  |  |  |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yangf | 430,000 | 9 | 4487-4495 | 是 |
| hue_human_pbench_v2_t2v_full_20260414_gemini_reasoning | 视觉推理 | 生成视频评测（PBench / HUE） |  |  | 模板（含近义改写） |  |  | PBench |  | Video Reasoning | autohue_human_v1 | video | xuali | 7,222 | 1 | 4496 | 是 |
| hue_human_pbench_v2_full_20260414_gemini_reasoning | 视觉推理 | 生成视频评测（PBench / HUE） |  |  | 模板（含近义改写） |  |  | PBench |  | Video Reasoning | autohue_human_v1 | video | xuali | 6,342 | 1 | 4497 | 是 |
| metropolis_2d-astro_training_20260205_rinsed_v5 | VQA |  |  |  | 模板（含近义改写） |  |  | Astro2D（内部） | 旧版本 | Visual QA | cosmos_reason2 | image | xuali | 207,893 | 5 | 4498-4502 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_stopaudit_20260713_v1 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | cosmos_reason2_av11_ready_repairs_20260714_v1 | video | yifand | 250 | 1 | 4503 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_actmcqcohr2_20260712_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_av11_ready_repairs_20260714_v1 | video | yifand | 620 | 1 | 4504 | 是 |
| av_action_20250929_natural_terms_20260708_v2_actmcqcohr2_20260712_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_av11_ready_repairs_20260714_v1 | video | yifand | 10,240 | 11 | 4505-4515 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_actmcqcohr2_20260712_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_av11_ready_repairs_20260714_v1 | video | yifand | 1,390 | 2 | 4516-4517 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_reasonrepair_20260713_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_av11_ready_repairs_20260714_v1 | video | yifand | 10,240 | 11 | 4518-4528 | 是 |
| erqa_oxe_grounding_format_converted_matched_v6a_v5 | Grounding |  |  |  |  |  |  | ERQA |  | 2D Grounding | erqa | image | yangf | 430,000 | 9 | 4529-4537 | 是 |
| ICDAR2013_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 229 | 1 | 4538 | 是 |
| ICDAR2013_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 229 | 1 | 4539 | 是 |
| SROIE_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 704 | 1 | 4540 | 是 |
| SROIE_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 704 | 1 | 4541 | 是 |
| Cdla_single_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 4542 | 是 |
| Cdla_single_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 4543 | 是 |
| Cdla_single_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 4544 | 是 |
| M6doc_multi_category_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 4545 | 是 |
| M6doc_multi_category_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 4546 | 是 |
| M6doc_multi_category_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 4547 | 是 |
| M6doc_single_category_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 4548 | 是 |
| M6doc_single_category_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 4549 | 是 |
| M6doc_single_category_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 4550 | 是 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,488 | 1 | 4551 | 是 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,488 | 1 | 4552 | 是 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,488 | 1 | 4553 | 是 |
| RCTW_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 7,986 | 1 | 4554 | 是 |
| RCTW_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 7,986 | 1 | 4555 | 是 |
| OWDOD_pointing_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 4556 | 是 |
| OWDOD_pointing_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 4557 | 是 |
| OWDOD_pointing_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 4558 | 是 |
| OWDOD_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 4559 | 是 |
| OWDOD_single_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 4560 | 是 |
| OWDOD_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 4561 | 是 |
| Humanpart_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 14,962 | 1 | 4562 | 是 |
| Humanpart_single_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 14,962 | 1 | 4563 | 是 |
| Humanpart_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 14,962 | 1 | 4564 | 是 |
| Crowdhuman_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,000 | 1 | 4565 | 是 |
| Crowdhuman_single_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,000 | 1 | 4566 | 是 |
| Crowdhuman_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,000 | 1 | 4567 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 4568 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 4569 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 4570 | 是 |
| Paco_ego4d_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 4571 | 是 |
| Paco_ego4d_multi_category_positive_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 4572 | 是 |
| Paco_ego4d_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 4573 | 是 |
| ReCTS_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 19,998 | 1 | 4574 | 是 |
| ReCTS_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 19,998 | 1 | 4575 | 是 |
| LSVT_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 29,992 | 1 | 4576 | 是 |
| LSVT_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 29,992 | 1 | 4577 | 是 |
| Pixmo-count_pointing_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 34,295 | 1 | 4578 | 是 |
| Pixmo-count_pointing_locate_anything_rinsed_v4 | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 34,295 | 1 | 4579 | 是 |
| Pixmo-count_pointing_locate_anything_rinsed_v5 | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 34,295 | 1 | 4580 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 4581 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 4582 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 4583 | 是 |
| Paco_lvis_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 4584 | 是 |
| Paco_lvis_multi_category_positive_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 4585 | 是 |
| Paco_lvis_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 4586 | 是 |
| OCR_dense_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 57,929 | 2 | 4587-4588 | 是 |
| OCR_dense_text_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 57,929 | 2 | 4589-4590 | 是 |
| OCR_dense_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 57,929 | 2 | 4591-4592 | 是 |
| Doclaynet_single_category_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,139 | 2 | 4593-4594 | 是 |
| Doclaynet_single_category_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,139 | 2 | 4595-4596 | 是 |
| Doclaynet_single_category_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,139 | 2 | 4597-4598 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,339 | 2 | 4599-4600 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,339 | 2 | 4601-4602 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,339 | 2 | 4603-4604 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 4605-4606 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v4 | Grounding |  | 自动驾驶 |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 4607-4608 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  | 自动驾驶 |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 4609-4610 | 是 |
| Bdd100k_multi_category_positive_detection_locate_anything_rinsed | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 4611-4612 | 是 |
| Bdd100k_multi_category_positive_detection_locate_anything_rinsed_v4 | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 4613-4614 | 是 |
| Bdd100k_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 4615-4616 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 4617-4618 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 4619-4620 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 4621-4622 | 是 |
| Egoobjects_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 4623-4624 | 是 |
| Egoobjects_multi_category_positive_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 4625-4626 | 是 |
| Egoobjects_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 4627-4628 | 是 |
| Partimagenetpp_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 101,795 | 3 | 4629-4631 | 是 |
| Partimagenetpp_single_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 101,795 | 3 | 4632-4634 | 是 |
| Partimagenetpp_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 101,795 | 3 | 4635-4637 | 是 |
| Object365_dense_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4638-4641 | 是 |
| Object365_dense_multi_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4642-4645 | 是 |
| Object365_dense_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4646-4649 | 是 |
| Object365_dense_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4650-4653 | 是 |
| Object365_dense_multi_category_positive_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4654-4657 | 是 |
| Object365_dense_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4658-4661 | 是 |
| Object365_dense_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4662-4665 | 是 |
| Object365_dense_single_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4666-4669 | 是 |
| Object365_dense_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 4670-4673 | 是 |
| Deepfashion2_single_category_dectection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 191,968 | 4 | 4674-4677 | 是 |
| Deepfashion2_single_category_dectection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 191,968 | 4 | 4678-4681 | 是 |
| Deepfashion2_single_category_dectection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 191,968 | 4 | 4682-4685 | 是 |
| Object365_pointing_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 211,674 | 5 | 4686-4690 | 是 |
| Object365_pointing_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 211,674 | 5 | 4691-4695 | 是 |
| Object365_pointing_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 211,674 | 5 | 4696-4700 | 是 |
| OpenImages_pointing_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 241,616 | 5 | 4701-4705 | 是 |
| OpenImages_pointing_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 241,616 | 5 | 4706-4710 | 是 |
| OpenImages_pointing_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 241,616 | 5 | 4711-4715 | 是 |
| Tablebank_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 278,581 | 6 | 4716-4721 | 是 |
| Tablebank_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 278,581 | 6 | 4722-4727 | 是 |
| Tablebank_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 278,581 | 6 | 4728-4733 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,673 | 7 | 4734-4740 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,673 | 7 | 4741-4747 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,673 | 7 | 4748-4754 | 是 |
| Publaynet_single_category_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,676 | 7 | 4755-4761 | 是 |
| Publaynet_single_category_layout_grounding_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,676 | 7 | 4762-4768 | 是 |
| Publaynet_single_category_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,676 | 7 | 4769-4775 | 是 |
| Object365_groundingv1_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 407,991 | 9 | 4776-4784 | 是 |
| Object365_groundingv1_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 407,991 | 9 | 4785-4793 | 是 |
| Object365_groundingv1_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 407,991 | 9 | 4794-4802 | 是 |
| IDLOCR_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,105,222 | 23 | 4803-4825 | 是 |
| IDLOCR_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,105,222 | 23 | 4826-4848 | 是 |
| Openimages_groundingv2_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,428,023 | 29 | 4849-4877 | 是 |
| Openimages_groundingv2_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,428,024 | 29 | 4878-4906 | 是 |
| Openimages_groundingv2_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,428,025 | 29 | 4907-4935 | 是 |
| Object365_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 4936-4967 | 是 |
| Object365_multi_category_detection_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 4968-4999 | 是 |
| Object365_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5000-5031 | 是 |
| Object365_multi_category_detectionv2_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5032-5063 | 是 |
| Object365_multi_category_detectionv2_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5064-5095 | 是 |
| Object365_multi_category_detectionv2_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5096-5127 | 是 |
| Object365_multi_category_detectionv3_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5128-5159 | 是 |
| Object365_multi_category_detectionv3_locate_anything_rinsed_v4 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5160-5191 | 是 |
| Object365_multi_category_detectionv3_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5192-5223 | 是 |
| Object365_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5224-5255 | 是 |
| Object365_multi_category_positive_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5256-5287 | 是 |
| Object365_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5288-5319 | 是 |
| Openimages_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 5320-5354 | 是 |
| Openimages_multi_category_positive_detection_locate_anything_rinsed_v4 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 5355-5389 | 是 |
| Openimages_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 5390-5424 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_caption_human_claimrepair_semantic_audit_20260714_r3 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_av11_caption_human_r3_20260715_v1 | video | yifand | 10,210 | 11 | 5425-5435 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_csavrepair_20260713_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_av11_common_sense_repair_20260716_v1 | video | yifand | 5,710 | 6 | 5436-5441 | 是 |
| spatialsense_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 6,591 | 1 | 5444 | 是 |
| spatialsense_20260212_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 6,591 | 1 | 5445 | 是 |
| Blip3_text_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 514,141 | 11 | 5446-5456 | 是 |
| Blip3_text_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 514,141 | 11 | 5457-5467 | 是 |
| Humanref_pointing_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 37,034 | 1 | 5468 | 是 |
| Humanref_pointing_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 37,034 | 1 | 5469 | 是 |
| ICDAR2015_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 993 | 1 | 5470 | 是 |
| ICDAR2015_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 993 | 1 | 5471 | 是 |
| MOT17_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,316 | 1 | 5472 | 是 |
| MOT17_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,316 | 1 | 5473 | 是 |
| Object365_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5474-5505 | 是 |
| Object365_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 5506-5537 | 是 |
| OpenImages_groundingv1_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 469,717 | 10 | 5538-5547 | 是 |
| OpenImages_groundingv1_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 469,717 | 10 | 5548-5557 | 是 |
| Openimages_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 5558-5592 | 是 |
| Openimages_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 5593-5627 | 是 |
| Roboafford_grounding_locate_anything_rinsed | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 64,514 | 2 | 5628-5629 | 是 |
| Roboafford_grounding_locate_anything_rinsed_v5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 64,514 | 2 | 5630-5631 | 是 |
| open_images_det2nlp_1_qwen3_vl_format_rinsed | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,664,533 | 34 | 5632-5665 | 是 |
| open_images_det2nlp_1_qwen3_vl_format_rinsed_v5 | Grounding |  |  |  | 有限模板池 |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,664,533 | 34 | 5666-5699 | 是 |
| open_images_det2nlp_2_qwen3_vl_format_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,664,533 | 34 | 5700-5733 | 是 |
| open_images_det2nlp_2_qwen3_vl_format_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,664,533 | 34 | 5734-5767 | 是 |
| v7w_pointing_qwen3_vl_format_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 25,732 | 1 | 5768 | 是 |
| v7w_pointing_qwen3_vl_format_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 25,732 | 1 | 5769 | 是 |
| WildReceipt_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,267 | 1 | 5774 | 是 |
| WildReceipt_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,267 | 1 | 5775 | 是 |
| Cocotextv2_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,480 | 1 | 5776 | 是 |
| Cocotextv2_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,480 | 1 | 5777 | 是 |
| Cdla_multi_category_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 5778 | 是 |
| Cdla_multi_category_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 5779 | 是 |
| Tabrecset_english_no-line_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,055 | 1 | 5780 | 是 |
| Tabrecset_english_no-line_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,055 | 1 | 5781 | 是 |
| Tabrecset_english_three-line_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,055 | 1 | 5782 | 是 |
| Tabrecset_english_three-line_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,055 | 1 | 5783 | 是 |
| Tabrecset_english_all-line_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,257 | 1 | 5784 | 是 |
| Tabrecset_english_all-line_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,257 | 1 | 5785 | 是 |
| Tabrecset_chinese_no-line_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,488 | 1 | 5786 | 是 |
| Tabrecset_chinese_no-line_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,488 | 1 | 5787 | 是 |
| Tabrecset_chinese_all-line_layout_grounding_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,515 | 1 | 5788 | 是 |
| Tabrecset_chinese_all-line_layout_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,515 | 1 | 5789 | 是 |
| Heirtext_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,272 | 1 | 5790 | 是 |
| Heirtext_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,272 | 1 | 5791 | 是 |
| MOT20_pointing_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,931 | 1 | 5792 | 是 |
| MOT20_pointing_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,931 | 1 | 5793 | 是 |
| MOT20_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,931 | 1 | 5794 | 是 |
| MOT20_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,931 | 1 | 5795 | 是 |
| TextOCR_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 21,778 | 1 | 5796 | 是 |
| TextOCR_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 21,778 | 1 | 5797 | 是 |
| ref3coco_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 24,407 | 1 | 5798 | 是 |
| ref3coco_20260212_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 24,407 | 1 | 5799 | 是 |
| Humanref_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 36,754 | 1 | 5800 | 是 |
| Humanref_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 36,754 | 1 | 5801 | 是 |
| Art_text_detection_locate_anything_rinsed | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 55,320 | 2 | 5802-5803 | 是 |
| Art_text_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 55,320 | 2 | 5804-5805 | 是 |
| Nuimages_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 60,277 | 2 | 5806-5807 | 是 |
| Nuimages_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 60,277 | 2 | 5808-5809 | 是 |
| RoboAfford_pointing_locate_anything_rinsed | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 62,803 | 2 | 5810-5811 | 是 |
| RoboAfford_pointing_locate_anything_rinsed_v5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 62,803 | 2 | 5812-5813 | 是 |
| pixmo_point_explanations_20260212_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 65,760 | 2 | 5814-5815 | 是 |
| Nuimages_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 67,270 | 2 | 5816-5817 | 是 |
| Nuimages_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 67,270 | 2 | 5818-5819 | 是 |
| pixmo_point_explanations_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 71,670 | 2 | 5820-5821 | 是 |
| Refcocog_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 2 | 5822-5823 | 是 |
| Refcocog_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 2 | 5824-5825 | 是 |
| refcocog_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 2 | 5826-5827 | 是 |
| refcocog_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 2 | 5828-5829 | 是 |
| refcoco_plus_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 120,188 | 3 | 5830-5832 | 是 |
| refcoco_plus_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 120,188 | 3 | 5833-5835 | 是 |
| V3det_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 182,979 | 4 | 5836-5839 | 是 |
| V3det_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 182,979 | 4 | 5840-5843 | 是 |
| V3det_multi_category_positive_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,106 | 4 | 5844-5847 | 是 |
| V3det_multi_category_positive_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,106 | 4 | 5848-5851 | 是 |
| V3det_multi_category_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,114 | 4 | 5852-5855 | 是 |
| V3det_multi_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,114 | 4 | 5856-5859 | 是 |
| UnSplash_groundingv1_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 387,303 | 8 | 5860-5867 | 是 |
| UnSplash_groundingv1_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 387,303 | 8 | 5868-5875 | 是 |
| v3det_detection_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 431,106 | 9 | 5876-5884 | 是 |
| v3det_detection_20260212_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 431,106 | 9 | 5885-5893 | 是 |
| refspatial_2d_reasoning_20260212_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 460,576 | 10 | 5894-5903 | 是 |
| refspatial_2d_choice_20260212_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 460,657 | 10 | 5904-5913 | 是 |
| refspatial_2d_choice_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 460,657 | 10 | 5914-5923 | 是 |
| refspatial_2d_reasoning_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 460,657 | 10 | 5924-5933 | 是 |
| Pixmo_points_pointing_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 572,452 | 12 | 5934-5945 | 是 |
| Pixmo_points_pointing_locate_anything_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 572,452 | 12 | 5946-5957 | 是 |
| Flickr30k_grounding_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 665,161 | 14 | 5958-5971 | 是 |
| Flickr30k_grounding_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 665,161 | 14 | 5972-5985 | 是 |
| Openimages_multi_category_detectionv2_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 5986-6020 | 是 |
| Openimages_multi_category_detectionv2_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 6021-6055 | 是 |
| Openimages_multi_category_detectionv3_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 6056-6090 | 是 |
| Openimages_multi_category_detectionv3_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 6091-6125 | 是 |
| Openimages_single_category_detection_locate_anything_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 6126-6160 | 是 |
| Openimages_single_category_detection_locate_anything_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 6161-6195 | 是 |
| pixmo_pointing_fix_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,864,297 | 38 | 6196-6233 | 是 |
| pixmo_pointing_fix_20260212_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,864,297 | 38 | 6234-6271 | 是 |
| refcocog_s_formatted_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,021 | 1 | 6272 | 是 |
| refcocog_s_formatted_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,021 | 1 | 6273 | 是 |
| pixmo_count_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 18,381 | 1 | 6274 | 是 |
| pixmo_count_20260212_rinsed_v5 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 18,381 | 1 | 6275 | 是 |
| paco_lvis_20260212_rinsed | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 81,325 | 2 | 6276-6277 | 是 |
| paco_lvis_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 81,325 | 2 | 6278-6279 | 是 |
| lvis_v1_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 98,759 | 2 | 6280-6281 | 是 |
| lvis_v1_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 98,759 | 2 | 6282-6283 | 是 |
| robopoint_region_ref_20260212_rinsed | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 319,961 | 7 | 6284-6290 | 是 |
| robopoint_region_ref_20260212_rinsed_v5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 319,961 | 7 | 6291-6297 | 是 |
| robopoint_object_ref_20260212_rinsed | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 346,617 | 7 | 6298-6304 | 是 |
| robopoint_object_ref_20260212_rinsed_v5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 346,617 | 7 | 6305-6311 | 是 |
| mgrounding_20260212_rinsed | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 648,836 | 13 | 6312-6324 | 是 |
| mgrounding_20260212_rinsed_v5 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 648,943 | 13 | 6325-6337 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_d2_style_reasoning_20260718_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_av11_reasoning_d2_20260718_v1 | video | yifand | 10,240 | 11 | 6338-6348 | 是 |
| critic-droid_success-atomic-desc | Caption |  | 机器人 / 具身 |  |  |  |  |  |  | Image Captioning | visual_critic | image | yihongs | 189,128 | 1 | 6349 | 是 |
| critic-ma2_bimanual_yam-atomic-desc | Caption |  | 机器人 / 具身 |  |  |  |  |  |  | Image Captioning | visual_critic | image | yihongs | 185,476 | 1 | 6350 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_collisionr1_20260713_v1 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  | AV Special Collision（内部，同源训练集） |  | Video QA | cosmos_reason2_av11_collision_r1_20260720_v1 | video | yifand | 10,240 | 11 | 6352-6362 | 是 |
| critic-mecka_v0-atomic-desc | Caption |  | 机器人 / 具身 |  |  |  |  |  |  | Image Captioning | visual_critic | image | yihongs | 372,787 | 1 | 6363 | 是 |
| critic-vi_failback_correct-atomic-desc | Caption |  | 机器人 / 具身 |  |  |  |  |  |  | Image Captioning | visual_critic | image | yihongs | 93,491 | 1 | 6364 | 是 |
| critic-vi_failback_failures-atomic-desc | Caption |  | 机器人 / 具身 |  |  |  |  |  |  | Image Captioning | visual_critic | image | yihongs | 97,791 | 1 | 6365 | 是 |
| critic-vi_failback_regress-atomic-desc | Caption |  | 机器人 / 具身 |  |  |  |  |  |  | Image Captioning | visual_critic | image | yihongs | 88,920 | 1 | 6366 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_cotmetar1_20260713_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_cotmetar1_20260713_v1 | video | yifand | 10,240 | 11 | 6367-6377 | 是 |
| droid_object_20251027_rinsed | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 374,882 | 8 | 6378-6385 | 是 |
| molmoact_object_20250918_rinsed | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2 | image | xuali | 1,071,152 | 22 | 6386-6407 | 是 |
| seed21pro_20260720_caption_489k | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos3_video | video | ypang | 489,148 | 49 | 6408-6456 | 是 |
| seed21pro_20260720_caption_489k_temporal_dense_v1 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos3_video | 未标注 | ypang | 489,148 | 1 | 6457 | 是 |
| critic-roboarena_grasp | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 33,834 | 1 | 6458 | 是 |
| critic-roboarena_grasp_val | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 639 | 1 | 6459 | 是 |
| critic-roboarena_general | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 85,848 | 1 | 6460 | 是 |
| critic-roboarena_general_val | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 1,685 | 1 | 6461 | 是 |
| ICDAR2013_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 229 | 1 | 6462 | 是 |
| Openimages_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 6463-6497 | 是 |
| Object365_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 6498-6529 | 是 |
| erqa_robopoint_format_converted_rinsed_v6 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 666,577 | 14 | 6530-6543 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 430,046 | 9 | 6544-6552 | 是 |
| Publaynet_single_category_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,676 | 7 | 6553-6559 | 是 |
| Object365_pointing_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 211,674 | 5 | 6560-6564 | 是 |
| Object365_dense_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 6565-6568 | 是 |
| Egoobjects_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 6569-6570 | 是 |
| Bdd100k_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 6571-6572 | 是 |
| OCR_dense_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 57,929 | 2 | 6573-6574 | 是 |
| erqa_roborefit_format_converted_rinsed_v6 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 36,915 | 1 | 6575 | 是 |
| Paco_ego4d_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 6576 | 是 |
| OWDOD_single_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 6577 | 是 |
| RCTW_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 7,986 | 1 | 6578 | 是 |
| SROIE_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 704 | 1 | 6579 | 是 |
| Object365_multi_category_detectionv3_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 6580-6611 | 是 |
| Object365_multi_category_detectionv2_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 6612-6643 | 是 |
| Object365_multi_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 6644-6675 | 是 |
| OpenImages_pointing_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 241,616 | 5 | 6676-6680 | 是 |
| Openimages_groundingv2_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,428,025 | 29 | 6681-6709 | 是 |
| Object365_dense_single_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 6710-6713 | 是 |
| Partimagenetpp_single_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 101,795 | 3 | 6714-6716 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,673 | 7 | 6717-6723 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 6724-6725 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,339 | 2 | 6726-6727 | 是 |
| metropolis_2d-astro_training_20260205_rinsed_v6 | VQA |  |  |  | 模板（含近义改写） |  |  | Astro2D（内部） | 旧版本 | Visual QA | cosmos_reason2 | image | xuali | 207,893 | 5 | 6728-6732 | 是 |
| IDLOCR_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,105,222 | 23 | 6733-6755 | 是 |
| Object365_groundingv1_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 407,991 | 9 | 6756-6764 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 6765 | 是 |
| ReCTS_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 19,998 | 1 | 6766 | 是 |
| Humanpart_single_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 14,962 | 1 | 6767 | 是 |
| M6doc_single_category_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 6768 | 是 |
| Tablebank_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 278,581 | 6 | 6769-6774 | 是 |
| Deepfashion2_single_category_dectection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 191,968 | 4 | 6775-6778 | 是 |
| erqa_roboafford_pixmo_format_converted_rinsed_v6 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 161,704 | 4 | 6779-6782 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v6 | Grounding |  | 自动驾驶 |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 6783-6784 | 是 |
| Paco_lvis_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 45,790 | 1 | 6785 | 是 |
| LSVT_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 29,992 | 1 | 6786 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 6787 | 是 |
| OWDOD_pointing_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 6788 | 是 |
| M6doc_multi_category_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,448 | 1 | 6789 | 是 |
| Object365_dense_multi_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 6790-6793 | 是 |
| Doclaynet_single_category_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 69,139 | 2 | 6794-6795 | 是 |
| erqa_roboafford_lvis_format_converted_rinsed_v6 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 45,790 | 1 | 6796 | 是 |
| Pixmo-count_pointing_locate_anything_rinsed_v6 | Grounding |  |  |  | 有限模板池 |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 34,295 | 1 | 6797 | 是 |
| Crowdhuman_single_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,000 | 1 | 6798 | 是 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,488 | 1 | 6799 | 是 |
| Cdla_single_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 6800 | 是 |
| xvr_train_20260729 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_mtv_grounding | image | yangf | 103,576 | 1 | 6803 | 是 |
| omnispatial_train_20260729 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_mtv_grounding | image | yangf | 6,819 | 1 | 6804 | 是 |
| wilddet3d_essential_referring_grounding_20260724 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 277,654 | 1 | 6805 | 是 |
| wilddet3d_essential_category_grounding_20260727 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 84,413 | 1 | 6807 | 是 |
| reason1rft_bridgev2_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 208 | 1 | 6808 | 是 |
| rft_0729_holoassist_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 623 | 1 | 6809 | 是 |
| rft_0729_robovqa_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 977 | 1 | 6810 | 是 |
| rft_20250512_common_sense_hard_20250313_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 2,805 | 1 | 6811 | 是 |
| qwen3rft_common_sense_robovqa_20250725_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 有限模板池 | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 6,799 | 1 | 6812 | 是 |
| rft_20250512_bridgev2_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,283 | 1 | 6813 | 是 |
| rft_0729_agibot_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 525 | 1 | 6814 | 是 |
| rft_20250512_agibot_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 832 | 1 | 6815 | 是 |
| reason1rft_common_sense_av_20250725_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 自动驾驶 |  | 有限模板池 | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 5,475 | 1 | 6816 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 533 | 1 | 6817 | 是 |
| rft_20250512_common_sense_easy_20250313_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 5,227 | 1 | 6818 | 是 |
| rft_20250512_robovqa_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,855 | 1 | 6819 | 是 |
| reasoning_agibot_20251119_distill_qwen3p5_direct_v0 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 19,450 | 1 | 6820 | 是 |
| reasoning_av_20251119_distill_qwen3p5_direct_v0 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 12,307 | 1 | 6821 | 是 |
| rft_20250512_libero_20250316_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 33,044 | 1 | 6822 | 是 |
| rft_20250512_common_sense_normal_20250313_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 4,171 | 1 | 6823 | 是 |
| reasoning_common_sense_20251119_distill_qwen3p5_direct_v0 | 视觉推理 |  |  |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 59,255 | 1 | 6824 | 是 |
| reasoning_libero_20251119_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 10,618 | 1 | 6825 | 是 |
| rft_20250512_aot_howto_20250310_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 12,705 | 1 | 6826 | 是 |
| reasoning_bridgev2_20251119_distill_qwen3p5_direct_v0 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 129,106 | 1 | 6827 | 是 |
| reasoning_holoassist_20251119_distill_qwen3p5_direct_v0 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 136,308 | 1 | 6828 | 是 |
| mindcube_train_20260730 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_mtv_grounding | image | yangf | 9,494 | 1 | 6829 | 是 |
| wilddet3d_synthetic_referring_grounding_20260724 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 2,338,188 | 3 | 6830-6832 | 是 |
| wilddet3d_synthetic_category_grounding_20260727 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 649,945 | 1 | 6834 | 是 |
| reasoning_puzzle_20251119_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 11,728 | 1 | 6835 | 是 |
| metropolis_warehouse_20251119_distill_qwen3p5_direct_instruct_v0 | VQA |  | 智慧城市 / 仓储监控 |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 1,748 | 1 | 6836 | 是 |
| rft_20250512_holoassist_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,085 | 1 | 6837 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,188 | 1 | 6838 | 是 |
| Openimages_multi_category_positive_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 6839-6873 | 是 |
| erqa_robopoint_format_converted_rinsed_v7 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 666,577 | 14 | 6909-6922 | 是 |
| Object365_multi_category_positive_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,568,269 | 32 | 6923-6954 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 430,046 | 9 | 6987-6995 | 是 |
| Publaynet_single_category_layout_grounding_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 335,676 | 7 | 6996-7002 | 是 |
| Object365_pointing_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 211,674 | 5 | 7003-7007 | 是 |
| Object365_dense_multi_category_positive_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 174,020 | 4 | 7008-7011 | 是 |
| Egoobjects_multi_category_positive_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 78,895 | 2 | 7012-7013 | 是 |
| Bdd100k_multi_category_positive_detection_locate_anything_rinsed_v7 | Grounding |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 70,000 | 2 | 7014-7015 | 是 |
| OCR_dense_text_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 57,929 | 2 | 7016-7017 | 是 |
| erqa_roborefit_format_converted_rinsed_v7 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA | 旧版本 | 2D Grounding | erqa | image | yinc | 36,915 | 1 | 7018 | 是 |
| Paco_ego4d_multi_category_positive_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 15,667 | 1 | 7019 | 是 |
| OWDOD_single_category_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 8,001 | 1 | 7020 | 是 |
| RCTW_text_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 7,986 | 1 | 7021 | 是 |
| SROIE_text_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 704 | 1 | 7022 | 是 |
| ICDAR2013_text_detection_locate_anything_rinsed_v7 | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 229 | 1 | 7023 | 是 |
| reasoning_robovqa_20251119_distill_qwen3p5_direct_v0 | 视觉推理 |  | 机器人 / 具身 |  | 有限模板池 | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 919,765 | 3 | 7025-7027 | 是 |
| spatialmqa_distill_qwen3p5_rej_v0 | VQA |  |  |  |  | thinking |  |  |  | Visual QA | spatial_g3d | image | xuali | 4,215 | 1 | 7029 | 是 |
| inflevel_lab_20250829_distill_qwen3p5_rej_v0 | VQA |  |  |  | 固定 prompt | thinking |  |  |  | Video QA | cosmos_reason2 | video | xuali | 11,010 | 1 | 7030 | 是 |
| perception_test_mcq_20250828_distill_qwen3p5_rej_v0 | VQA |  |  |  | 有限模板池 | thinking |  | PerceptionTest |  | Video QA | cosmos_reason2 | video | xuali | 6,932 | 1 | 7031 | 是 |
| intphys_20250829_distill_qwen3p5_rej_v0 | VQA |  |  |  | 固定 prompt | thinking |  |  |  | Video QA | cosmos_reason2 | video | xuali | 22,707 | 1 | 7032 | 是 |
| itscollision-batch_123_20251217_distill_qwen3p5_rej_v0 | VQA |  |  |  | 固定 prompt | thinking |  | ITScollision（内部） |  | Video QA | cosmos_reason2 | video | xuali | 3,002 | 1 | 7033 | 是 |
| star_20250923_distill_qwen3p5_rej_v0 | VQA |  |  |  |  | thinking |  |  |  | Video QA | cosmos_reason2 | video | xuali | 40,992 | 1 | 7034 | 是 |
| coco_depth_distill_qwen3p5_rej_v0 | VQA |  |  |  | 固定 prompt | thinking |  |  |  | Visual QA | spatial_g3d | image | xuali | 90,668 | 1 | 7035 | 是 |
| clevrer_20250923_distill_qwen3p5_rej_v0 | VQA |  |  |  |  | thinking |  |  |  | Video QA | cosmos_reason2 | video | xuali | 133,306 | 1 | 7036 | 是 |
| omni3d_category_grounding_20260731 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 29,652 | 1 | 7037 | 是 |
| mmsi_inhouse_v0_arkitscenes_distill_qwen3p5_rej_v0 | VQA |  |  |  |  | thinking |  | MMSI-Bench |  | Video QA | spatial_g3d | image | xuali | 127,575 | 2 | 7038-7039 | 是 |
| tl_yt_cctv_warehouse_20250724-reformat | Caption |  | 智慧城市 / 仓储监控 | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 334 | 1 | 7040 | 是 |
| tl_youcook2_20250716_5min-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 604 | 1 | 7041 | 是 |
| av_reasoning_localization_20250627-reformat | Caption |  | 自动驾驶 | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 11,120 | 1 | 7042 | 是 |
| tl_activitynet_20250630_thres_2-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 18,560 | 1 | 7043 | 是 |
| ipt_answeronly_train_20260731 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_mtv_grounding | image | yangf | 48,814 | 1 | 7044 | 是 |
| tl_2dvlm_recaption_20250627_thres_2-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 18,822 | 1 | 7045 | 是 |
| describe-anything-dataset-reformat | Caption |  |  |  |  |  |  |  |  | Image Captioning | cosmos_reason2 | image | xuali | 177,926 | 1 | 7046 | 是 |
| tl_2dvlm_recaption_20251121_thres_2-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 23,968 | 1 | 7047 | 是 |
| understanding-copaHop2PerSeg_20250219_1280x720_10fps_thres_2-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 9,047 | 1 | 7048 | 是 |
| understanding_bridgev2_20251119_thres_2-reformat | VQA |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 118,285 | 1 | 7049 | 是 |
| understanding_agibot_20251119_thres_2-reformat | VQA |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 17,253 | 1 | 7050 | 是 |
| tl_2dvlm_20250627-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 34,671 | 1 | 7051 | 是 |
| tl_plm_sav_20250714_5min-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 39,125 | 1 | 7052 | 是 |
| understanding_holoAssist_20251119_thres_2-reformat | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 128,013 | 1 | 7053 | 是 |
| reason1rft_bridgev2_mcq_20250309-reformat | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 247 | 1 | 7054 | 是 |
| rft_0729_holoAssist_mcq_20250309-reformat | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 699 | 1 | 7055 | 是 |
| rft_20250512_agibot_mcq_20250309-reformat | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 982 | 1 | 7056 | 是 |
| rft_0729_robovqa_mcq_20250309-reformat | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 997 | 1 | 7057 | 是 |
| rft_0729_agibot_mcq_20250309-reformat | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 660 | 1 | 7058 | 是 |
| rft_20250512_bridgev2_mcq_20250309-reformat | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,483 | 1 | 7059 | 是 |
| rft_20250512_holoAssist_mcq_20250309-reformat | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,165 | 1 | 7060 | 是 |
| rft_20250512_robovqa_mcq_20250309-reformat | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,893 | 1 | 7061 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309-reformat | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 1,394 | 1 | 7062 | 是 |
| rft_0729_av_meta_actions_mcq_20250309-reformat | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 626 | 1 | 7063 | 是 |
| understanding_robovqa_20251119_thres_2-reformat | VQA |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 206,756 | 1 | 7064 | 是 |
| reasoning_agibot_20251119-reformat | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 19,450 | 1 | 7065 | 是 |
| reasoning_av_20251119-reformat | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 12,307 | 1 | 7066 | 是 |
| tl_2dvlm_20251121-reformat | Caption |  |  | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 45,730 | 1 | 7067 | 是 |
| reasoning_video_critique_20250602-reformat | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 178,823 | 1 | 7068 | 是 |
| foundationmotion_videoqa_20260408_distill_qwen3p5_rej_v0 | VQA |  |  |  |  | thinking |  |  |  | Video QA | reasoner_capabilities | video | xuali | 423,339 | 2 | 7069-7070 | 是 |
| reasoning_bridgev2_20251119-reformat | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 129,106 | 1 | 7071 | 是 |
| video_critic_v2_20250723_fixed-reformat | 视觉推理 | 生成视频瑕疵评判 |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 289,296 | 1 | 7072 | 是 |
| reasoning_holoAssist_20251119-reformat | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 136,308 | 1 | 7073 | 是 |
| reasoning_aot_highquality_20251119-reformat | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 808 | 1 | 7074 | 是 |
| tl_agibot_fisheye_20250630-reformat | Caption |  | 机器人 / 具身 | 固定 prompt |  |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 157,726 | 1 | 7075 | 是 |
| reasoning_robovqa_20251119-reformat | 视觉推理 |  | 机器人 / 具身 |  | 有限模板池 | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 919,767 | 2 | 7076-7077 | 是 |
| reasoning_cosmos_hq_20251119_distill_qwen3p5_rej_v0 | 视觉推理 |  |  |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 538,664 | 2 | 7078-7079 | 是 |
| camera_motion_v1_20260410_thres_2-reformat | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos_camera_motion | video | xuali | 533,473 | 1 | 7080 | 是 |
| rft_20250512_common_sense_hard_20250313-reformat | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 3,155 | 1 | 7081 | 是 |
| qwen3rft_common_sense_robovqa_20250725-reformat | 视觉推理 |  | 机器人 / 具身 |  | 有限模板池 | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 7,003 | 1 | 7082 | 是 |
| rft_20250512_common_sense_normal_20250313-reformat | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 4,344 | 1 | 7083 | 是 |
| rft_20250512_common_sense_easy_20250313-reformat | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 5,251 | 1 | 7084 | 是 |
| reason1rft_common_sense_av_20250725-reformat | 视觉推理 |  | 自动驾驶 |  | 有限模板池 | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 5,711 | 1 | 7085 | 是 |
| reasoning_libero_20251119-reformat | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 11,465 | 1 | 7086 | 是 |
| rft_20250512_libero_20250316-reformat | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 34,509 | 1 | 7087 | 是 |
| rft_20250512_aot_howto_20250310-reformat | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 21,087 | 1 | 7088 | 是 |
| reasoning_common_sense_20251119_filtered-reformat | 视觉推理 |  |  |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 49,696 | 1 | 7089 | 是 |
| reasoning_puzzle_20251119-reformat | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 11,773 | 1 | 7090 | 是 |
| reasoning_cosmos_hq_20251119-reformat | 视觉推理 |  |  |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2 | video | xuali | 601,959 | 1 | 7091 | 是 |
| tl_nexar_20250708_5min-reformat | Caption |  | 自动驾驶 | 固定 prompt | Caption 回答大量重复 |  |  |  |  | Video Captioning | cosmos_reason2 | video | xuali | 240,070 | 1 | 7092 | 是 |
| sav_boxtrack_train_20260731 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos35_temporal | image | yangf | 128,828 | 7 | 7093-7099 | 是 |
| molmo2_videopoint_v1_generated | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 12,554 | 1 | 7100 | 是 |
| molmo2_videopoint_v1_mammalnet | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 20,614 | 1 | 7101 | 是 |
| molmo2_videopoint_v1_youtube | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 136,118 | 1 | 7108 | 是 |
| sav_boxtrack_train_20260731_v2 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos35_temporal | image | yangf | 128,828 | 7 | 7109-7115 | 是 |
| molmo2_videotrack_v1_aptv2 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,132 | 1 | 7116 | 是 |
| molmo2_videotrack_v1_uavdt | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 437 | 1 | 7117 | 是 |
| molmo2_videotrack_v1_animaltrack | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 542 | 1 | 7118 | 是 |
| molmo2_videotrack_v1_bdd100k | VQA |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,892 | 1 | 7119 | 是 |
| molmo2_videotrack_v1_dancetrack | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 3,735 | 1 | 7120 | 是 |
| molmo2_videotrack_v1_seadrones | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 408 | 1 | 7121 | 是 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | 视觉推理 |  | 自动驾驶 |  |  |  |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,256 | 1 | 7122 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | 视觉推理 |  | 自动驾驶 |  |  |  |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 115,921 | 1 | 7123 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,205 | 1 | 7124 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） |  |  | AV Special Collision（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 29,321 | 1 | 7126 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） |  |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 250 | 1 | 7127 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 626 | 1 | 7128 | 是 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,249 | 1 | 7129 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 1,394 | 1 | 7130 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 5,711 | 1 | 7131 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,307 | 1 | 7132 | 是 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_20260728_v1 | 视觉推理 |  | 自动驾驶 |  |  |  |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,109 | 1 | 7133 | 是 |
| language_table_20250902_thres_2-reformat | VQA |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos_reason2 | video | xuali | 355,921 | 1 | 7134 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Collision（内部，同源训练集） | 旧版本 | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 29,321 | 1 | 7135 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Stop Behavior（内部，同源训练集） | 旧版本 | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 250 | 1 | 7136 | 是 |
| critic-armnet_success_val | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 305 | 1 | 7137 | 是 |
| critic-armnet_success | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 19,047 | 1 | 7138 | 是 |
| critic-robomind_success_val | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 12,517 | 1 | 7139 | 是 |
| critic-robomind_success | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 618,593 | 1 | 7140 | 是 |
| critic-armnet_failure_val | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 630 | 1 | 7141 | 是 |
| critic-armnet_failure | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 35,280 | 1 | 7142 | 是 |
| critic-robomind_wrong-task_val | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 10,630 | 1 | 7143 | 是 |
| critic-robomind_wrong-task | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | visual_critic | image | yihongs | 524,519 | 1 | 7144 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 626 | 1 | 7145 | 是 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,249 | 1 | 7146 | 是 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,256 | 1 | 7147 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 1,394 | 1 | 7148 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 5,711 | 1 | 7149 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,307 | 1 | 7150 | 是 |
| coohom_mmsi_train_20260803 | VQA |  |  |  |  |  |  | MMSI-Bench | 旧版本 | Visual QA | cosmos35_mtv_grounding | image | yangf | 50,000 | 1 | 7151 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,205 | 1 | 7152 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Collision（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 29,321 | 1 | 7153 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 250 | 1 | 7154 | 是 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,256 | 1 | 7155 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 1,394 | 1 | 7156 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 5,711 | 1 | 7157 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,307 | 1 | 7158 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 115,921 | 1 | 7159 | 是 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,109 | 1 | 7160 | 是 |
| av11_row69_natural3p_forensic7270_convrow_20260727_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video QA | av11r69n3p_12_forensic_c7270_20260727_v1 | 未标注 | yifand | 7,270 | 1 | 7161 | 是 |
| av11_full_natural3p_forensic_nosys_sft_20260728_v1 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | 未标注 | yifand | 230,499 | 1 | 7162 | 是 |
| av_forensic_repair_natural3p_7270_20260727_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video QA | av11r69n3p_12_forensic_c7270_20260727_v1 | 未标注 | yifand | 7,270 | 1 | 7163 | 是 |
| av11_full_natural3p_forensic_nosys_sft_20260728_v1_visualizer_20260804_v2 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2 | 未标注 | yifand | 231,160 | 1 | 7164 | 是 |
| av_forensic_repair_natural3p_sys2usr_7270_20260804_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video QA | av_forensic_repair_sys2usr_20260804_v1 | 未标注 | yifand | 7,270 | 1 | 7165 | 是 |
| droid_action_20251027_rinsed_v6 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 379,212 | 8 | 7166-7173 | 是 |
| droid_combined_20251027_rinsed_v6 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 379,212 | 8 | 7174-7181 | 是 |
| droid_object_20251027_rinsed_v6 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 374,882 | 8 | 7182-7189 | 是 |
| molmoact_action_20250918_rinsed_v6 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 1,071,526 | 22 | 7190-7211 | 是 |
| molmoact_combined_20250918_rinsed_v6 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 1,071,526 | 22 | 7212-7233 | 是 |
| molmoact_object_20250918_rinsed_v6 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | image | xuali | 1,071,152 | 22 | 7234-7255 | 是 |
| av_forensic_repair_natural3p_sys2usr_singleturn_7270_20260806_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video QA | av_forensic_repair_sys2usr_singleturn_20260806_v1 | 未标注 | yifand | 7,270 | 1 | 7256 | 是 |
| wilddet3d_essential_box_grounding_20260724 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 49,593 | 1 | 7257 | 是 |
| wilddet3d_synthetic_box_grounding_20260724 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 414,273 | 1 | 7258 | 是 |
| plm_auto_yt1b_cap_full_temporal_gemini100k | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | 未标注 | ypang | 97,335 | 1 | 7259 | 是 |
| coohom_mmsi_vid_train_v1_20260805 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | MMSI-Bench |  | Video QA | cosmos35_mtv_grounding | image | yangf | 50,000 | 1 | 7260 | 是 |
| molmopoint_trackany_v1_1fps | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 11,045 | 1 | 7261 | 是 |
| molmopoint_trackany_v1_2fps | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 11,045 | 1 | 7262 | 是 |
| cosmos3_identity_v3 | 纯文本 |  |  | 自由问题 |  |  | text only |  |  | Text Instruction Tuning | model_identity | text | xuali | 1,000 | 1 | 7263 | 是 |
| avp_hl_v0.1.26_visualizer_20260807_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt |  |  |  |  | Video Reasoning | avp_hl_v0126_visualizer_20260807_v1 | 未标注 | yifand | 554,097 | 1 | 7264 | 是 |
| coohom_mmsi_vid_train_v2_answer_20260807 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Video QA | cosmos35_mtv_grounding | image | yangf | 50,000 | 1 | 7265 | 是 |
| coohom_mmsi_vid_train_v2_reason_20260807 | VQA |  |  |  | 模板（含近义改写） | thinking |  | MMSI-Bench |  | Video QA | cosmos35_mtv_grounding | image | yangf | 50,000 | 1 | 7266 | 是 |
| refcocog_s_formatted_20260212_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,021 | 1 | 7267 | 是 |
| pixmo_count_20260212_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 18,381 | 1 | 7268 | 是 |
| paco_lvis_20260212_rinsed_v6 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 81,325 | 2 | 7269-7270 | 是 |
| lvis_v1_20260212_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 98,759 | 2 | 7271-7272 | 是 |
| robopoint_region_ref_20260212_rinsed_v6 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 319,961 | 7 | 7273-7279 | 是 |
| robopoint_object_ref_20260212_rinsed_v6 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | Where2Place（同源训练集） | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 346,617 | 7 | 7280-7286 | 是 |
| mgrounding_20260212_rinsed_v6 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 648,943 | 13 | 7287-7299 | 是 |
| sav_boxtrack_train_20260731_v3 | Grounding |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos35_temporal | image | yangf | 128,828 | 7 | 7303-7309 | 是 |
| pixmo_pointing_fix_20260212_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,864,297 | 38 | 7310-7347 | 是 |
| UnSplash_groundingv1_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 387,303 | 8 | 7348-7355 | 是 |
| V3det_multi_category_positive_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,106 | 4 | 7356-7359 | 是 |
| Refcocog_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 2 | 7360-7361 | 是 |
| Tabrecset_chinese_no-line_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,488 | 1 | 7362 | 是 |
| Tabrecset_english_three-line_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,055 | 1 | 7363 | 是 |
| Openimages_single_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 7364-7398 | 是 |
| v3det_detection_20260212_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 431,106 | 9 | 7400-7408 | 是 |
| V3det_multi_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 183,114 | 4 | 7409-7412 | 是 |
| refcoco_plus_20260212_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 120,188 | 3 | 7413-7415 | 是 |
| pixmo_point_explanations_20260212_rinsed_v6 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | yinc | 71,670 | 2 | 7416-7417 | 是 |
| Openimages_multi_category_detectionv2_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 7418-7452 | 是 |
| Openimages_multi_category_detectionv3_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,742,867 | 35 | 7453-7487 | 是 |
| Flickr30k_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 665,161 | 14 | 7488-7501 | 是 |
| refcocog_20260212_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 80,512 | 2 | 7502-7503 | 是 |
| ref3coco_20260212_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 24,407 | 1 | 7504 | 是 |
| Tabrecset_chinese_all-line_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,515 | 1 | 7505 | 是 |
| Tabrecset_english_all-line_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,257 | 1 | 7506 | 是 |
| Cdla_multi_category_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,000 | 1 | 7507 | 是 |
| Pixmo_points_pointing_locate_anything_rinsed_v6 | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 572,452 | 12 | 7508-7519 | 是 |
| V3det_single_category_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 182,979 | 4 | 7520-7523 | 是 |
| TextOCR_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 21,778 | 1 | 7524 | 是 |
| Tabrecset_english_no-line_layout_grounding_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 5,055 | 1 | 7525 | 是 |
| WildReceipt_text_detection_locate_anything_rinsed_v6 | Grounding |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yinc | 1,267 | 1 | 7526 | 是 |
| cs20_full20_matched_raw_b33792_c78848_visualizer_20260811_v1 | VQA |  |  |  |  | thinking |  |  |  | Visual Instruction Tuning | cs20_full20_matched_visualizer_20260811_v1 | 未标注 | yifand | 112,640 | 4 | 7531-7534 | 是 |
| cs20_full20_matched_rinsev2p_b33792_c78848_visualizer_20260811_v1 | VQA |  |  |  |  | thinking |  |  |  | Visual Instruction Tuning | cs20_full20_matched_visualizer_20260811_v1 | 未标注 | yifand | 112,640 | 4 | 7535-7538 | 是 |
| molmopoint_tracksyn_track2d_20260812 | Grounding |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos35_temporal | image | yangf | 362,523 | 1 | 7586 | 是 |
| molmopoint_trackany_track2d_20260812 | Grounding |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos35_temporal | image | yangf | 47,485 | 1 | 7587 | 是 |
| erqa_data_factory_20260812 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | yangf | 3,709 | 1 | 7588 | 是 |
| vitra_2d_hand_pose_20260812 | Grounding |  |  |  | 固定 prompt |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | yuq | 2,305,306 | 47 | 7589-7635 | 是 |
| erqa_data_factory_20260812_balanced | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | yangf | 3,709 | 1 | 7636 | 是 |
| vitra_action_understanding_20260812_egoexo4d | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Visual Instruction Tuning | cosmos3_action_understanding | image | yuq | 54,721 | 1 | 7637 | 是 |
| vitra_action_understanding_20260812_cooking | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos3_action_understanding | image | yuq | 427,533 | 1 | 7638 | 是 |
| vitra_action_understanding_20260812_other | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | cosmos3_action_understanding | image | yuq | 467,785 | 1 | 7639 | 是 |
| erqa_data_factory_20260812_balanced_x3 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | yangf | 11,127 | 1 | 7640 | 是 |
| erqa_data_factory_20260812_fmtdiv_x3 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | yangf | 11,127 | 1 | 7641 | 是 |
| erqa_data_factory_20260812_fmtdiv2_x3 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | yangf | 11,127 | 1 | 7642 | 是 |
| avp_hl_v0126_mr8648_natterm_rinse_final_b33792_c78848_visualizer_20260813_v1 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_mr8648_natterm_visualizer_20260813_v1 | 未标注 | yifand | 112,640 | 4 | 7643-7646 | 是 |
| avp_hl_v0126_raw_matched_b33792_c78848_visualizer_20260813_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_raw_matched_visualizer_20260813_v1 | 未标注 | yifand | 112,640 | 4 | 7647-7650 | 是 |
| avp_hl_v0126_mr8648_forensic7270_b33792_c78848_visualizer_20260813_v1 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_mr8648_forensic7270_visualizer_20260813_v1 | 未标注 | yifand | 112,640 | 4 | 7651-7654 | 是 |
| avp_hl_v0126_mr8648_natterm_rinse_final_exploded114516_visualizer_20260814_v1 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_mr8648_natterm_exploded114516_visualizer_20260814_v1 | 未标注 | yifand | 114,516 | 4 | 7655-7658 | 是 |
| avp_hl_v0126_raw_matched_exploded114516_visualizer_20260814_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_raw_matched_exploded114516_visualizer_20260814_v1 | 未标注 | yifand | 114,516 | 4 | 7659-7662 | 是 |
| avp_hl_v0126_mr8648_forensic7270_exploded114516_visualizer_20260814_v1 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_mr8648_forensic7270_exploded114516_visualizer_20260814_v1 | 未标注 | yifand | 114,516 | 4 | 7663-7666 | 是 |
| avp_hl_v0126_mr8648_natterm_rinse_candidate_only78848_visualizer_20260814_v1 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_mr8648_natterm_candidate_only78848_visualizer_20260814_v1 | 未标注 | yifand | 78,848 | 3 | 7667-7669 | 是 |
| avp_hl_v0126_raw_matched_candidate_only78848_visualizer_20260814_v1 | VQA |  | 自动驾驶 |  | 固定 prompt |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_raw_matched_candidate_only78848_visualizer_20260814_v1 | 未标注 | yifand | 78,848 | 3 | 7670-7672 | 是 |
| avp_hl_v0126_full554_mr8648_natterm_exact554089_ref_visualizer_20260814_v2 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_full554_mr8648_natterm_ref_visualizer_20260814_v2 | 未标注 | yifand | 554,089 | 17 | 7673-7689 | 是 |
| cs20_full20_matched_raw_exploded114516_visualizer_20260814_v1 | VQA |  |  |  |  | thinking |  |  |  | Visual Instruction Tuning | cs20_full20_matched_exploded114516_visualizer_20260814_v1 | 未标注 | yifand | 114,516 | 4 | 7690-7693 | 是 |
| cs20_full20_matched_rinsev2p_exploded114516_visualizer_20260814_v1 | VQA |  |  |  |  | thinking |  |  |  | Visual Instruction Tuning | cs20_full20_matched_exploded114516_visualizer_20260814_v1 | 未标注 | yifand | 114,516 | 4 | 7694-7697 | 是 |
| mathgen_v1_10m_0814 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | synthetic_math_datasets | image | sdharur | 10,000,028 | 11 | 7698-7708 | 是 |
| cs20_raw22_full20_combined_raw_c70000_visualizer_20260815_v1 | VQA |  |  |  |  | thinking |  |  |  | Visual Instruction Tuning | cs20_raw22_legacy_visualizer_repair_20260815_v1 | 未标注 | yifand | 70,000 | 7 | 7709-7715 | 是 |
| cs20_raw22_full20_combined_raw_100k10k_c10000_visualizer_20260815_v1 | VQA |  |  |  |  | thinking |  |  |  | Visual Instruction Tuning | cs20_raw22_legacy_visualizer_repair_20260815_v1 | 未标注 | yifand | 10,000 | 1 | 7716 | 是 |
| erqa_data_factory_20260812_ingest2 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 3,709 | 1 | 7717 | 是 |
| coohom2nav_stepwise_qwen3_vl_235b_v1 | VQA |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Visual Instruction Tuning | cosmos3_nav | image | yangf | 2,481,102 | 260 | 7718-7977 | 是 |
| foundationpose_referring_grounding_20260818 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 334,432 | 1 | 7978 | 是 |
| forensicrepair_extended_natural3p_sys2usr_singleturn_20000_20260817_v1 | VQA |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video QA | forensicrepair_extended_20000_clean_option2_collection_20260818_v1 | 未标注 | yifand | 20,000 | 1 | 7979 | 是 |
| critic_reason-roboarena_grasp_realign_task | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 32,409 | 1 | 7980 | 是 |
| critic_reason-armnet_success | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 19,039 | 1 | 7981 | 是 |
| critic_reason-roboarena_grasp | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 32,243 | 1 | 7982 | 是 |
| critic_reason-armnet_failure | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 31,901 | 1 | 7983 | 是 |
| critic_reason-roboarena_general | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 84,118 | 1 | 7984 | 是 |
| critic_reason-vi_failback_failures | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 78,029 | 1 | 7985 | 是 |
| critic_reason-ma2_bimanual_yam-100k-bwd | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 79,731 | 1 | 7986 | 是 |
| critic_reason-vi_failback_success-bwd | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 76,633 | 1 | 7987 | 是 |
| critic_reason-ma2_bimanual_yam-100k-fwd | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 83,281 | 1 | 7988 | 是 |
| critic_reason-droid_success-bwd | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 82,665 | 1 | 7989 | 是 |
| critic_reason-vi_failback_success-fwd | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 93,092 | 1 | 7990 | 是 |
| critic_reason-droid_success-fwd | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 89,913 | 1 | 7991 | 是 |
| critic_reason-mecka_v0-bwd | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 139,663 | 1 | 7992 | 是 |
| critic_reason-mecka_v0-fwd | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 185,041 | 1 | 7993 | 是 |
| critic_reason-robomind_wrong-task | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 347,102 | 1 | 7994 | 是 |
| critic_reason-robomind_success | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt | thinking |  |  |  | Image Reasoning | visual_critic_reasoning | image | yihongs | 609,329 | 1 | 7995 | 是 |
| FoundationMotion_spatial_v0 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 3,037 | 1 | 7996 | 是 |
| EgoHOI_Annotation_v0 | 视觉推理 |  |  |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 57,568 | 1 | 7997 | 是 |
| isaac_vlm_critic_autograder_sft_v0 | 视觉推理 |  |  |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 9,619 | 1 | 7998 | 是 |
| multiview_aoi_3d_defect_detection_v0 | 视觉推理 |  | 工业质检（AOI） | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 19,200 | 1 | 7999 | 是 |
| AOI_PCB_Vision_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 106 | 1 | 8000 | 是 |
| AOI_PCB_Component_Nayak_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 2,592 | 1 | 8001 | 是 |
| AOI_CompDetect_v0 | VQA |  | 工业质检（AOI） | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 3,319 | 1 | 8002 | 是 |
| NVPAW_Pair_MPI_PCB_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 220 | 1 | 8003 | 是 |
| AOI_PCB_AoI_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 4,332 | 1 | 8004 | 是 |
| NVPAW_Pair_MeiweiPCB_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 1,908 | 1 | 8005 | 是 |
| AOI_Opteam_Comp_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 4,304 | 1 | 8006 | 是 |
| NVPAW_Pair_Mixed_PCB_Defect_Dataset_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 2,739 | 1 | 8007 | 是 |
| AOI_Mixed_PCB_Defect_Dataset_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 3,482 | 1 | 8008 | 是 |
| AOI_MeiweiPCB_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 1,938 | 1 | 8009 | 是 |
| AOI_PCB_Oriented_Detect_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 372 | 1 | 8010 | 是 |
| AOI_PCB_Component_detect_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 6,790 | 1 | 8011 | 是 |
| NVPAW_Pair_PCB_Vision_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 2,314 | 1 | 8012 | 是 |
| AOI_MPI_PCB_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 1,852 | 1 | 8013 | 是 |
| AOI_PCB_Inspector_Component_Detection_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 6,374 | 1 | 8014 | 是 |
| AOI_DsPCBSD_plus_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 33,531 | 1 | 8015 | 是 |
| NVPAW_Pair_CompDetect_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 20,356 | 1 | 8016 | 是 |
| NV_FXHC_Bianca_v0 | VQA |  | 工业质检（AOI） | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 14,300 | 1 | 8017 | 是 |
| NVPAW_Pair_DsPCBSD_plus_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 66,258 | 1 | 8018 | 是 |
| NVPAW_Pair_PCB_Component_Nayak_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 52,414 | 1 | 8019 | 是 |
| AOI_Opteam_XML_defect_images_pair_curated_v0 | VQA |  | 工业质检（AOI） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 741,920 | 1 | 8020 | 是 |
| coohom_mmsi_train_v2_20260820 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  | MMSI-Bench |  | Visual QA | cosmos35_mtv_grounding | image | yangf | 100,000 | 1 | 8038 | 是 |
| avp_hl_v0126_mr8648_extended7270_replica_b33792_c78848_visualizer_20260820_v1 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_mr8648_extended7270_replica_visualizer_20260820_v1 | 未标注 | yifand | 112,640 | 4 | 8039-8042 | 是 |
| avp_hl_v0126_mr8648_extended7270_replica_exploded114516_visualizer_20260820_v1 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_mr8648_extended7270_replica_exploded114516_visualizer_20260820_v1 | 未标注 | yifand | 114,516 | 4 | 8043-8046 | 是 |
| avp_hl_v0126_full554_mr8648_natterm_exact554089_shard_candidate_20260820_v2 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_full554_mr8648_natterm_exact554089_shard_candidate_20260820_v2 | 未标注 | yifand | 554,089 | 17 | 8047-8063 | 是 |
| system2_for_manipulation_v0 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | reasoner_capabilities | interleaved | xuali | 1,132,578 | 2 | 8064-8065 | 是 |
| robolab_system2_planning_v0 | VQA |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | reasoner_capabilities | image | xuali | 8,790 | 1 | 8095 | 是 |
| erqa_data_factory_20260822 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 18,028 | 1 | 8123 | 是 |
| erqa_data_factory_20260822_strat10k | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 8124 | 是 |
| erqa_data_factory_20260822_strat10k_clean1 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8125 | 是 |
| erqa_data_factory_20260822_strat10k_clean2 | VQA |  |  |  |  |  |  | ERQA | 旧版本 | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8126 | 是 |
| robotic_high_level_planning_behavior_1k_20260410_rinse_mr8648_qwen3p6_20260820_v1 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Visual QA | reasoner_capabilities | 未标注 | yifand | 83,452 | 1 | 8128 | 是 |
| egoexo4d_keystep_20251121_720p_6fps_rinse_mr8648_qwen3p6_20260820_v1 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos_reason2 | 未标注 | yifand | 4,780 | 1 | 8129 | 是 |
| reasoning_agibot_20251119_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  |  |  |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 19,450 | 1 | 8130 | 是 |
| reasoning_bridgev2_20251119_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  |  |  |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 129,106 | 1 | 8131 | 是 |
| reasoning_holoAssist_20251119_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  |  |  |  |  |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 136,308 | 1 | 8132 | 是 |
| reasoning_robovqa_20251119_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  |  |  |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 919,767 | 1 | 8133 | 是 |
| reason1rft_bridgev2_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 247 | 1 | 8134 | 是 |
| rft_0729_agibot_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 660 | 1 | 8135 | 是 |
| rft_0729_holoAssist_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 699 | 1 | 8136 | 是 |
| rft_0729_robovqa_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 997 | 1 | 8137 | 是 |
| rft_20250512_agibot_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 982 | 1 | 8138 | 是 |
| rft_20250512_holoAssist_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 1,165 | 1 | 8139 | 是 |
| rft_20250512_bridgev2_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 1,483 | 1 | 8140 | 是 |
| rft_20250512_robovqa_mcq_20250309_rinse_mr8648_qwen3p6_20260820_v1 | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2 | 未标注 | yifand | 1,893 | 1 | 8141 | 是 |
| erqa_data_factory_20260822_strat10k_cbal | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 8142 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_cbal | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8143 | 是 |
| avp_hl_v0126_full554_mr8648_natterm_exact554089_20260813_v2 | VQA |  | 自动驾驶 |  |  |  |  |  |  | Visual Instruction Tuning | avp_hl_v0126_full554_mr8648_natterm_exact554089_20260813_v2 | 未标注 | yifand | 554,089 | 17 | 8153-8169 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_nosys | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8170 | 是 |
| omni3d_sunrgbd_category_grounding_20260824 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 11,525 | 1 | 8171 | 是 |
| textile_aoi_v0 | VQA |  | 工业质检（AOI） |  | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 95,497 | 1 | 8172 | 是 |
| roboreward_dataset_v0 | VQA |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | reasoner_capabilities | video | xuali | 45,072 | 1 | 8173 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_cbal2 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8174 | 是 |
| grss_retail_shoplifting_reasoning_v0 | 视觉推理 |  |  |  | 有限模板池 |  |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 14,829 | 1 | 8175 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ff | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,212 | 1 | 8176 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_fd1p | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8177 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_fd0 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8178 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_fdma | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8202 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_fdmx | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,218 | 1 | 8203 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ffmix | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8205 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_tfmt | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8206 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ffneg | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8207 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_c2neg | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 8,167 | 1 | 8208 | 是 |
| aetc_v0.5_20260422_in_place_reasoning | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 44,040 | 1 | 8209 | 是 |
| grss_retail_shoplifting_reasoning_v0_in_place_reasoning | 视觉推理 |  |  | 有限模板池 | 有限模板池 | thinking |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 14,829 | 1 | 8210 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_srcdroid | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8211 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_srcumi | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8212 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_srcmecka | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8213 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_rmphoto | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8214 | 是 |
| wilddet3d_essential_box_grounding_uvd_20260825 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 49,593 | 1 | 8215 | 是 |
| wilddet3d_essential_category_grounding_uvd_20260825 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 84,413 | 1 | 8216 | 是 |
| wilddet3d_essential_referring_grounding_uvd_20260825 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 277,654 | 2 | 8217-8218 | 是 |
| wilddet3d_synthetic_box_grounding_uvd_20260825 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 414,273 | 3 | 8219-8221 | 是 |
| wilddet3d_synthetic_category_grounding_uvd_20260825 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 649,945 | 4 | 8222-8225 | 是 |
| wilddet3d_synthetic_referring_grounding_uvd_20260825 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 2,338,188 | 12 | 8226-8237 | 是 |
| omni3d_category_grounding_uvd_20260825 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 29,652 | 1 | 8238 | 是 |
| critic_desc-armnet_success | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 19,860 | 1 | 8241 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ff_rmdroid | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8242 | 是 |
| critic_desc-roboarena_grasp | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 34,473 | 1 | 8243 | 是 |
| critic_desc-armnet_failure | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 35,910 | 1 | 8244 | 是 |
| critic_desc-roboarena_general | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 87,533 | 1 | 8247 | 是 |
| critic_desc-vi_failback_success-bwd | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 94,643 | 1 | 8251 | 是 |
| critic_desc-vi_failback_success-fwd | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 100,000 | 1 | 8252 | 是 |
| critic_desc-droid_success-bwd | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 97,682 | 1 | 8253 | 是 |
| critic_desc-vi_failback_failures | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 100,014 | 1 | 8254 | 是 |
| critic_desc-ma2_bimanual_yam-100k-bwd | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 96,868 | 1 | 8255 | 是 |
| critic_desc-ma2_bimanual_yam-100k-fwd | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 99,956 | 1 | 8256 | 是 |
| critic_desc-droid_success-fwd | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 99,986 | 1 | 8257 | 是 |
| critic_desc-mecka_v0-bwd | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 187,941 | 1 | 8274 | 是 |
| critic_desc-mecka_v0-fwd | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 191,781 | 1 | 8275 | 是 |
| critic_desc-robomind_success | 视觉推理 |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Image Reasoning | visual_critic_desc | image | yihongs | 673,530 | 1 | 8277 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ff_rmumi | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8278 | 是 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_tasklocked_qarepair_20260826_v1 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,109 | 1 | 8279 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ff_rmmecka | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8280 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ff_rmphoto | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8281 | 是 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,109 | 1 | 8283 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Stop Behavior（内部，同源训练集） | 旧版本 | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 250 | 1 | 8284 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 626 | 1 | 8285 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 1,394 | 1 | 8286 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 5,711 | 1 | 8287 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | Caption |  | 自动驾驶 |  |  |  |  |  | 旧版本 | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,205 | 1 | 8288 | 是 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,256 | 1 | 8289 | 是 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | Caption |  | 自动驾驶 |  |  |  |  |  | 旧版本 | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,249 | 1 | 8290 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,307 | 1 | 8291 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Collision（内部，同源训练集） | 旧版本 | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 29,321 | 1 | 8292 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260826_v1 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  | 旧版本 | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 115,921 | 1 | 8293 | 是 |
| ipt_textcot_train_20260729 | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | cosmos35_mtv_grounding | image | yangf | 48,543 | 1 | 8294 | 是 |
| coohom_category_grounding_hires_20260826 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 250,164 | 1 | 8295 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_cfu | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8296 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_cfmp | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8297 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_cfmb | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8298 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_thk | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8299 | 是 |
| molmo_motion_traj2d_20260817 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_track3d | image | yangf | 197,320 | 1 | 8301 | 是 |
| molmo_motion_trajuvd_20260817 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_track3d | image | yangf | 307,832 | 1 | 8302 | 是 |
| molmo_motion_traj3d_20260817 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_track3d | image | yangf | 331,741 | 1 | 8303 | 是 |
| coohom_mmsi_vid_nav_qa_v1_prod1k_20260821 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Video QA | cosmos35_mtv_grounding | image | yangf | 172,997 | 1 | 8304 | 是 |
| coohom_mmsi_vid_nav_qa_v1_prod950r_20260824 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Video QA | cosmos35_mtv_grounding | image | yangf | 171,407 | 1 | 8305 | 是 |
| coohom_mmsi_vid_nav_qa_v1think_prod1k_20260822 | VQA |  |  |  | 模板（含近义改写） | thinking |  | MMSI-Bench |  | Video QA | cosmos35_mtv_grounding | image | yangf | 172,997 | 1 | 8306 | 是 |
| coohom_mmsi_vid_nav_qa_v1think_prod950r_20260826 | VQA |  |  |  | 模板（含近义改写） | thinking |  | MMSI-Bench |  | Video QA | cosmos35_mtv_grounding | image | yangf | 171,407 | 1 | 8307 | 是 |
| molmo_motion_track2d_20260817 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos35_temporal | image | yangf | 381,038 | 1 | 8308 | 是 |
| molmo_motion_visibility_20260817 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos35_temporal | image | yangf | 389,644 | 1 | 8309 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_cfrm | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8310 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,205 | 1 | 8311 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Collision（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 29,321 | 1 | 8312 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | VQA |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 250 | 1 | 8313 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 626 | 1 | 8314 | 是 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,249 | 1 | 8315 | 是 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,256 | 1 | 8316 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 1,394 | 1 | 8317 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 5,711 | 1 | 8318 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 视觉推理 |  | 自动驾驶 |  | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 12,307 | 1 | 8319 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 115,921 | 1 | 8320 | 是 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_pairpreserving_cleanprompt_20260827_v4 | 视觉推理 |  | 自动驾驶 |  |  | thinking |  |  |  | Video Reasoning | cosmos_reason2_natural_terms_20260708_v2 | 未标注 | yifand | 10,109 | 1 | 8321 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_thk7 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8322 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_thk3 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8323 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_thk37 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8324 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_resph | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8325 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_resphd | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8326 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_resphu | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8327 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_resphud | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8328 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_c2negrmph | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 6,363 | 1 | 8329 | 是 |
| robometer_v0_progress_middle_to_success | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 1,388,692 | 2 | 8330-8331 | 是 |
| robometer_v0_progress_forward_window | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 1,388,692 | 2 | 8332-8333 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_rmphcoh | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 8334 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ffthk37 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,212 | 1 | 8335 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ffrmphcoh | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 8336 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_gndf1 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8337 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_gndf4 | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8338 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ffresph | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,212 | 1 | 8339 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_trc | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,217 | 1 | 8340 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_c2coh | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,234 | 1 | 8341 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ffcoh | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,234 | 1 | 8342 | 是 |
| robometer_v0_progress_full_success | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 694,943 | 1 | 8343 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_fft2b4b | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,234 | 1 | 8344 | 是 |
| erqa_data_factory_20260822_strat10k_clean2_ffgndf1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,212 | 1 | 8345 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_ff | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8346 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_ff | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 30,501 | 1 | 8347 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmcoh | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8348 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmph | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8349 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmadd | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8350 | 是 |
| robometer_progress_forward_window_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 32,085 | 1 | 8351 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmauto | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8352 | 是 |
| robometer_progress_rewind_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 31,466 | 1 | 8353 | 是 |
| robometer_preference_rewind_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 47,418 | 1 | 8354 | 是 |
| robometer_success_detection_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 51,825 | 1 | 8355 | 是 |
| robometer_progress_forward_prefix_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 104,435 | 1 | 8356 | 是 |
| robometer_progress_middle_to_success_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 104,053 | 1 | 8357 | 是 |
| robometer_v0_progress_rewind | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 1,388,692 | 2 | 8358-8359 | 是 |
| robometer_preference_same_trajectory_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 200,000 | 1 | 8360 | 是 |
| robometer_progress_full_success_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 200,000 | 1 | 8361 | 是 |
| robometer_v0_progress_forward_prefix | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 1,388,692 | 2 | 8362-8363 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmcohadd | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8364 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmt7a | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8365 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmt3a | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8366 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmt3a7a | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8367 | 是 |
| erqa_data_factory_20260829_ms1strat20k_clean2_ff | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 20,479 | 1 | 8368 | 是 |
| robometer_v0_preference_same_trajectory | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 1,393,924 | 2 | 8369-8370 | 是 |
| erqa_data_factory_20260829_ms1s10kff_rmphcohadd | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8371 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 8372 | 是 |
| erqa_data_factory_20260829_ms1s10kffa50w | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8373 | 是 |
| robometer_preference_instruction_negative_v0_200k | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 200,000 | 1 | 8374 | 是 |
| erqa_data_factory_20260829_ms1s10kff_t3ah | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,239 | 1 | 8375 | 是 |
| erqa_data_factory_freeform_multiview_20260829 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 10,292 | 1 | 8376 | 是 |
| erqa_data_factory_freeform_trajectory_20260829 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 10,045 | 1 | 8377 | 是 |
| erqa_data_factory_freeform_state_20260829 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 10,164 | 1 | 8378 | 是 |
| AOI_MPI_PCB_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 165 | 1 | 8379 | 是 |
| NVPAW_Pair_CompDetect_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 16,910 | 1 | 8380 | 是 |
| NVPAW_Pair_DsPCBSD_plus_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 61,266 | 1 | 8381 | 是 |
| NVPAW_Pair_Mixed_PCB_Defect_Dataset_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 2,554 | 1 | 8382 | 是 |
| NVPAW_Pair_PCB_Component_Nayak_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 32,677 | 1 | 8383 | 是 |
| NVPAW_Pair_PCB_Vision_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 1,793 | 1 | 8384 | 是 |
| AOI_DsPCBSD_plus_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 23,272 | 1 | 8385 | 是 |
| textile_aoi_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 94,465 | 1 | 8386 | 是 |
| AOI_MeiweiPCB_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 969 | 1 | 8387 | 是 |
| AOI_Mixed_PCB_Defect_Dataset_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 1,741 | 1 | 8388 | 是 |
| NVPAW_Pair_MeiweiPCB_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 954 | 1 | 8389 | 是 |
| AOI_PCB_AoI_v0_bcq_balance | VQA |  | 工业质检（AOI） |  | 固定 prompt |  |  |  |  | Visual QA | cosmos35_aoi | image | xuali | 2,888 | 1 | 8390 | 是 |
| OmniRef | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 14,559 | 1 | 8391 | 是 |
| foundationpose_referring_grounding_uvd_20260901 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 334,432 | 2 | 8392-8393 | 是 |
| omni3d_sunrgbd_category_grounding_uvd_20260901 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 11,525 | 1 | 8394 | 是 |
| MACRO-Customization | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 100,000 | 1 | 8396 | 是 |
| coohom_category_grounding_hires_part2_20260901 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 223,083 | 1 | 8397 | 是 |
| MiCO | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 137,962 | 1 | 8398 | 是 |
| coohom_category_grounding_hirescropk_part2_20260901 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 89,036 | 1 | 8399 | 是 |
| coohom_category_grounding_hirescropk_part1_20260901 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 98,456 | 1 | 8400 | 是 |
| coohom_category_grounding_hirescropk_part1_uvd_20260901 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 98,456 | 1 | 8401 | 是 |
| coohom_category_grounding_hirescropk_part2_uvd_20260901 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 89,036 | 1 | 8402 | 是 |
| robometer_v0_preference_rewind | 视觉推理 |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 1,393,924 | 2 | 8403-8404 | 是 |
| mrgen_ga_v3p4_selected_1261392_20260813 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 6,869,900 | 687 | 8405-9091 | 是 |
| multiref_gen_macro_filtered_0717 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 94,731 | 10 | 9092-9101 | 是 |
| multiref_gen_mico_filtered_0710 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 116,681 | 12 | 9102-9113 | 是 |
| multiref_gen_data_engine_0627_human | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 332,572 | 34 | 9114-9147 | 是 |
| multiref_gen_data_engine_0626_general | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 496,424 | 50 | 9148-9197 | 是 |
| multiref_gen_krea2k_0810_prompt_fix | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | fferroni | 678,845 | 68 | 9198-9265 | 是 |
| omni3d_category_grounding_uvd_20260825_lowres730 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 29,652 | 1 | 9266 | 是 |
| coohom_category_grounding_hirescropk_part1_uvd_20260901_lowres730 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 98,456 | 1 | 9267 | 是 |
| coohom_category_grounding_hirescropk_part2_uvd_20260901_lowres730 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 89,036 | 1 | 9268 | 是 |
| omni3d_category_grounding_20260731_lowres730 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 29,652 | 1 | 9269 | 是 |
| coohom_category_grounding_hirescropk_part1_20260901_lowres730 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 98,456 | 1 | 9270 | 是 |
| coohom_category_grounding_hirescropk_part2_20260901_lowres730 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 89,036 | 1 | 9271 | 是 |
| omni3d_sunrgbd_kv1xtion_category_grounding_uvd_20260906 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 6,098 | 1 | 9272 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 9273 | 是 |
| erqa400_thk_d1t_contam | VQA |  |  |  |  |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 400 | 1 | 9274 | 是 |
| erqa400_thk_d2t_contam | VQA |  |  |  |  | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 400 | 1 | 9275 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r91_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 1,024 | 1 | 9276 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r91_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 9,216 | 1 | 9277 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r31_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 9278 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r31_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 9279 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r11_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 5,120 | 1 | 9280 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r11_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 5,120 | 1 | 9281 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r13_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 9282 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r13_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 9283 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r19_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 9,216 | 1 | 9284 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r19_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 1,024 | 1 | 9285 | 是 |
| timelens2_93k_temporal_grounding_single_qa_v1 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 93,153 | 728 | 9286-10013 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_d2unc | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,549 | 1 | 10014 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_d1gtc | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,691 | 1 | 10015 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r41_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,048 | 1 | 10016 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r41_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 8,192 | 1 | 10017 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r73_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 3,072 | 1 | 10018 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r73_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,168 | 1 | 10019 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r32_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 4,096 | 1 | 10020 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r32_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 6,144 | 1 | 10021 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_conf31b_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 10022 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_conf31b_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 10023 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_conf31a_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 10024 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_conf31a_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 10025 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r31lt2k_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 10026 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_r31lt2k_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 10027 | 是 |
| qwen_mico_ta_full_s2-0914-attribute-pose | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 2,436 | 1 | 10028 | 是 |
| qwen_mico_ta_full_s2-0914-pose-style | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 3,894 | 1 | 10029 | 是 |
| qwen_mico_ta_full_s2-0914-attribute | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 12,096 | 2 | 10030-10031 | 是 |
| qwen_mico_ta_full_s2-0914-pose | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 22,161 | 3 | 10032-10034 | 是 |
| plm_auto_yt1b_cap_full_temporal_gemini_valid_20260915_v1 | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,018,789 | 125 | 10035-10159 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30r31_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,627 | 1 | 10160 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30r31_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 22,882 | 1 | 10161 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30c31b_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,627 | 1 | 10162 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30c31b_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 22,882 | 1 | 10163 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb10_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 1,024 | 1 | 10164 | 是 |
| deepvision103k_math_train | 视觉推理 |  |  |  |  |  |  |  |  | Image Reasoning | deepvision_103k_v1 | image | sdharur | 67,998 | 3 | 10165-10167 | 是 |
| deepvision103k_visual_logic_train | 视觉推理 |  |  |  |  |  |  |  |  | Image Reasoning | deepvision_103k_v1 | image | sdharur | 24,493 | 1 | 10168 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb20_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,048 | 1 | 10169 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb30_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 3,072 | 1 | 10170 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb40_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 4,065 | 1 | 10171 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb50_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 5,001 | 1 | 10172 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb10_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 9,216 | 1 | 10173 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb20_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 8,192 | 1 | 10174 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb30_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,168 | 1 | 10175 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb40_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 6,175 | 1 | 10176 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_confb50_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 5,239 | 1 | 10177 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selaf_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 10178 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selc3_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 10179 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selc4_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,531 | 1 | 10180 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selaf_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 10181 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selc3_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 10182 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selc4_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,709 | 1 | 10183 | 是 |
| syntheticv2-nanobananapro-0911-1k-0916-attribute | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 18 | 1 | 10184 | 是 |
| syntheticv2-nanobananapro-0911-1k-0916-attribute-pose | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 60 | 1 | 10185 | 是 |
| syntheticv2-nanobananapro-0911-1k-0916-pose | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 92 | 1 | 10186 | 是 |
| syntheticv2-nanobananapro-0911-1k-0916-style | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 274 | 1 | 10187 | 是 |
| syntheticv2-nanobananapro-0911-1k-0916-pose-style | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 1,287 | 1 | 10188 | 是 |
| syntheticv2-nanobananapro-0911-1k-0916-base | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 1,418 | 1 | 10189 | 是 |
| syntheticv2-nanobananapro-0911-1k-neutral-lighting-0916-base | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 1,452 | 1 | 10190 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selk1_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 10191 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selk1_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 10192 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30p74_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,874 | 1 | 10193 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30p50_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 14,874 | 1 | 10194 | 是 |
| postText_SFT_super-35-bbq-fairness-age-appearance-disability | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 5,995 | 1 | 10195 | 是 |
| postText_SFT_identity-nosys-general-nemotron-sgd-v2-multilingual-SFT-fmt | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 25,992 | 3 | 10196-10198 | 是 |
| postText_SFT_kimi-k3-low-turing-and-scale-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 13,066 | 2 | 10199-10200 | 是 |
| postText_SFT_kimi-k3-low-math-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 106,838 | 11 | 10201-10211 | 是 |
| postText_SFT_ultra-v3-nemotron-sft-safety-multilingual-v1-fixed | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 117,922 | 12 | 10212-10223 | 是 |
| postText_SFT_super-35-instruction-following-for-response-length-reasoning-off-duplicate | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 271,115 | 28 | 10224-10251 | 是 |
| postText_SFT_kimi-k3-low-chemistry-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 186,331 | 19 | 10252-10270 | 是 |
| postText_SFT_super-v3-nemotron-text2sql | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 94,289 | 18 | 10271-10288 | 是 |
| postText_SFT_kimi-k3-chemistry-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 26,316 | 21 | 10289-10309 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30p50_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 15,635 | 1 | 10310 | 是 |
| postText_SFT_scicode-mercor-data-v1 | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 72,612 | 22 | 10311-10332 | 是 |
| postText_SFT_tulu-instruction-following | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 97,760 | 21 | 10333-10353 | 是 |
| postText_SFT_kimi-k3-low-stem-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 343,477 | 35 | 10354-10388 | 是 |
| postText_SFT_super-35-instruction-following-for-response-length | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 266,187 | 27 | 10389-10415 | 是 |
| postText_SFT_ultra-v3-instruction-following-gpt-oss-medium-03162026-rlhf-prompts-filtered | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 151,987 | 27 | 10416-10442 | 是 |
| postText_SFT_kimi-k3-stem-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 70,725 | 45 | 10443-10487 | 是 |
| postText_SFT_kimi-k3-turing-scale-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 42,793 | 48 | 10488-10535 | 是 |
| postText_SFT_super-v3-cuda-100k-filtered | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 92,712 | 48 | 10536-10583 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30p74_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 22,635 | 1 | 10584 | 是 |
| postText_SFT_all-hi-ja-ko-pt-multiling-mix-shuf-v3-1-2-2603 | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 138,705 | 50 | 10585-10634 | 是 |
| postText_SFT_super-35-multi-turn-instruction-following-reasoning-off-duplicate | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 783,884 | 126 | 10635-10760 | 是 |
| postText_SFT_kimi-k3-math-cot | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 172,656 | 153 | 10761-10913 | 是 |
| postText_SFT_super-35-chat-reasoning-off-duplicate | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 932,783 | 173 | 10914-11086 | 是 |
| erqa_data_factory_20260829_ms1trainfull_clean2_q30p00_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 30,509 | 1 | 11087 | 是 |
| postText_SFT_super-35-multi-turn-instruction-following | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 1,000,134 | 303 | 11088-11390 | 是 |
| postText_SFT_super-35-chat | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 916,724 | 370 | 11391-11760 | 是 |
| postText_SFT_super-v3-math-lean-sft-860k | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 860,076 | 381 | 11761-12141 | 是 |
| postText_SFT_ultra-v3-cvdp | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 1,233,246 | 202 | 12142-12343 | 是 |
| postText_SFT_kimi-k3-chemistry-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 33,365 | 23 | 12344-12366 | 是 |
| postText_SFT_kimi-k3-low-turing-and-scale-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 14,656 | 2 | 12367-12368 | 是 |
| postText_SFT_kimi-k3-low-math-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 32,081 | 4 | 12369-12372 | 是 |
| postText_SFT_kimi-k3-low-stem-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 84,698 | 9 | 12373-12381 | 是 |
| postText_SFT_kimi-k3-turing-scale-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 6,921 | 8 | 12382-12389 | 是 |
| postText_SFT_kimi-k3-stem-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 10,285 | 8 | 12390-12397 | 是 |
| postText_SFT_kimi-k3-search | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 15,620 | 8 | 12398-12405 | 是 |
| postText_SFT_kimi-k3-low-search | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 58,127 | 10 | 12406-12415 | 是 |
| postText_SFT_kimi-k3-low-chemistry-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 193,027 | 20 | 12416-12435 | 是 |
| postText_SFT_kimi-k3-math-python-tir | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 15,493 | 12 | 12436-12447 | 是 |
| postText_SFT_super-35-bio-risk-securebio-biotier-safety-data | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Instruction Tuning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 19,715 | 24 | 12448-12471 | 是 |
| postText_SFT_ultra-v3-arc-agi-ultra | 纯文本 |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 192,015 | 189 | 12472-12660 | 是 |
| postText_SFT_super-v35-competitive-coding-ccc-v2-glm52 | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 470,518 | 1,588 | 12661-14248 | 是 |
| postText_SFT_super-v35-aceproof | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 414,890 | 1,936 | 14249-16184 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gpt40_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 4,033 | 1 | 16185 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gpt_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 16186 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gpt40_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 6,207 | 1 | 16187 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gpt_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 16188 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gem40_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 4,021 | 1 | 16189 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gem_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 16190 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gem40_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 6,219 | 1 | 16191 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69gem_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 16192 | 是 |
| metric_depth_training_hypersim_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 59,340 | 12 | 16193-16204 | 是 |
| metric_depth_training_hypersim_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 14,876 | 3 | 16205-16207 | 是 |
| metric_depth_training_arkitscenes_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 31,156 | 7 | 16208-16214 | 是 |
| metric_depth_training_arkitscenes_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 7,844 | 2 | 16215-16216 | 是 |
| metric_depth_training_boreas_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 10,128 | 3 | 16217-16219 | 是 |
| metric_depth_training_boreas_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 2,540 | 1 | 16220 | 是 |
| metric_depth_training_bs3d_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 9,276 | 2 | 16221-16222 | 是 |
| metric_depth_training_bs3d_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 2,280 | 1 | 16223 | 是 |
| metric_depth_training_drivingstereo_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 58,813 | 12 | 16224-16235 | 是 |
| metric_depth_training_drivingstereo_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 14,806 | 3 | 16236-16238 | 是 |
| metric_depth_training_dsec_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 4,254 | 1 | 16239 | 是 |
| metric_depth_training_dsec_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 1,040 | 1 | 16240 | 是 |
| metric_depth_training_durlar_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 11,653 | 3 | 16241-16243 | 是 |
| metric_depth_training_durlar_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 2,941 | 1 | 16244 | 是 |
| metric_depth_training_eden_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 32,251 | 7 | 16245-16251 | 是 |
| metric_depth_training_eden_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 8,131 | 2 | 16252-16253 | 是 |
| metric_depth_training_gtasfm_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 1,518 | 1 | 16254 | 是 |
| metric_depth_training_gtasfm_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 366 | 1 | 16255 | 是 |
| metric_depth_training_icl_nuim_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 754 | 1 | 16256 | 是 |
| metric_depth_training_icl_nuim_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 170 | 1 | 16257 | 是 |
| metric_depth_training_influx_indoor_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 10,527 | 3 | 16258-16260 | 是 |
| metric_depth_training_influx_indoor_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 2,598 | 1 | 16261 | 是 |
| metric_depth_training_irs_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 8,366 | 2 | 16262-16263 | 是 |
| metric_depth_training_irs_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 2,007 | 1 | 16264 | 是 |
| metric_depth_training_mushroom_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 13,193 | 3 | 16265-16267 | 是 |
| metric_depth_training_mushroom_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 3,290 | 1 | 16268 | 是 |
| metric_depth_training_pandaset_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 3,939 | 1 | 16269 | 是 |
| metric_depth_training_pandaset_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 1,005 | 1 | 16270 | 是 |
| metric_depth_training_redwood_indoor_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 9,891 | 2 | 16271-16272 | 是 |
| metric_depth_training_redwood_indoor_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 2,456 | 1 | 16273 | 是 |
| metric_depth_training_spring_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 428 | 1 | 16274 | 是 |
| metric_depth_training_spring_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 88 | 1 | 16275 | 是 |
| metric_depth_training_tartanair_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 158,374 | 32 | 16276-16307 | 是 |
| metric_depth_training_tartanair_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 39,361 | 8 | 16308-16315 | 是 |
| metric_depth_training_unrealstereo4k_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 6,573 | 2 | 16316-16317 | 是 |
| metric_depth_training_unrealstereo4k_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 1,627 | 1 | 16318 | 是 |
| metric_depth_training_urbansyn_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 6,033 | 2 | 16319-16320 | 是 |
| metric_depth_training_urbansyn_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 1,506 | 1 | 16321 | 是 |
| metric_depth_training_wildrgbd_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 650,286 | 131 | 16322-16452 | 是 |
| metric_depth_training_wildrgbd_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 161,973 | 33 | 16453-16485 | 是 |
| metric_depth_training_ycb_video_depth_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 9,128 | 2 | 16486-16487 | 是 |
| metric_depth_training_ycb_video_point_distance_20260920 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 2,231 | 1 | 16488 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selsdfill_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 3,884 | 1 | 16489 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selsdself_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,560 | 1 | 16490 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selsdfill_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 6,356 | 1 | 16491 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_selsdself_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,680 | 1 | 16492 | 是 |
| postText_SFT_20260430-dsv4-pro-high-8k-cot-coding-ocr-python | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 25,060 | 59 | 16493-16551 | 是 |
| postText_SFT_super-35-document-grounded-sdg-finance-reasoning-sft | 纯文本 |  |  |  |  |  | text only |  |  | Text Reasoning | nemotron3_general_reasoning_dss_20260917 | text | sdharur | 62,909 | 15 | 16552-16566 | 是 |
| camera_motion_20260921_100K | 视觉推理 |  |  |  | 模板（含近义改写） |  |  | ViewSpatial / All-Angles |  | Image Reasoning | cosmos35_camera_motion | image | yangf | 98,270 | 10 | 16567-16576 | 是 |
| camera_motion_20260921_val | 视觉推理 |  |  |  | 模板（含近义改写） |  |  | ViewSpatial / All-Angles |  | Image Reasoning | cosmos35_camera_motion | image | yangf | 1,730 | 1 | 16577 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69qwen40_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 3,890 | 1 | 16578 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69qwen_d2 | VQA |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 2,466 | 1 | 16579 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69qwen40_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 6,350 | 1 | 16580 | 是 |
| erqa_data_factory_20260829_ms1strat10k_clean2_sels69qwen_d1 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 7,774 | 1 | 16581 | 是 |
| postText_SFT_afterquery-glm-5-2-fp8-full-available-rollouts | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 871 | 1 | 16582 | 是 |
| postText_SFT_afterquery-gdpval-kimi-k3-full-rollouts | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 1,960 | 1 | 16583 | 是 |
| postText_SFT_mercor-ots-kimi-k3-full-agent-trajectories | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 2,746 | 1 | 16584 | 是 |
| postText_SFT_super-35-long-context-transduction | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 9,760 | 1 | 16585 | 是 |
| postText_SFT_super-35-long-translation | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 4,148 | 1 | 16586 | 是 |
| postText_SFT_long-context-pdf-translation-version-v1-0 | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 722 | 2 | 16587-16588 | 是 |
| postText_SFT_long-context-general-data | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 10,113 | 2 | 16589-16590 | 是 |
| postText_SFT_search---browsecomp---opencode-harness---kimi-k3-version-v1-0 | Agentic |  |  |  | 有限模板池 | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 2,584 | 1 | 16591 | 是 |
| postText_SFT_super-35-long-context-browsecomp-search-data | 纯文本 |  |  |  |  | tool call | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 21,609 | 3 | 16592-16594 | 是 |
| postText_SFT_search---browsecomp---opencode---glm-5-1-version-v1-0 | Agentic |  |  |  | 有限模板池 | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 15,652 | 1 | 16595 | 是 |
| postText_SFT_search---browsecomp---nv-internal-harness---kimi-k3-version-v1-0 | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 17,727 | 1 | 16596 | 是 |
| postText_SFT_opencode-terminal-agent-sft-glm-5-1-fp8-success-trajectories-tb-decontaminated | Agentic |  |  |  | 模板（含近义改写） | tool call | text only | benchmark 验证/污染检查 |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 14,587 | 1 | 16597 | 是 |
| postText_SFT_compaction-for-swe-agent | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 23,938 | 2 | 16598-16599 | 是 |
| postText_SFT_search---browsecomp---nv-internal-harness---glm-5-1-version-v1-0 | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 18,523 | 1 | 16600 | 是 |
| postText_SFT_super-35-long-context-mrcr-and-graphwalks-data | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 32,165 | 3 | 16601-16603 | 是 |
| postText_SFT_super-35-finance-agentic-tool-calling-dataset-based-on-vals-v1-finance-benchmark | Agentic |  |  |  |  |  | text only | 其他 benchmark |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 7,878 | 1 | 16604 | 是 |
| postText_SFT_search---browsecomp---nv-internal-harness---browsecomp-pro-ots---kimi-k3-glm-5-1-version-v1-0 | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 19,516 | 2 | 16605-16606 | 是 |
| postText_SFT_agentic-software-engineering-multiharness-dsv4f-0731-max | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 15,752 | 2 | 16607-16608 | 是 |
| postText_SFT_super-graph-walk-sdg | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 5,939 | 1 | 16609 | 是 |
| postText_SFT_super-35-deepswe | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 4,253 | 1 | 16610 | 是 |
| postText_SFT_super-v3-agentless-swe | Agentic |  |  |  |  | thinking | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 204,372 | 3 | 16611-16613 | 是 |
| postText_SFT_super-35-knowledge-agent-tau3-reasoning-off-duplicate | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 85,342 | 4 | 16614-16617 | 是 |
| postText_SFT_super-v3-deepseek-838domains | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 238,782 | 3 | 16618-16620 | 是 |
| postText_SFT_super-35-knowledge-agent | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 84,930 | 4 | 16621-16624 | 是 |
| postText_SFT_super-35-general-purpose-tool-calling-reasoning-off-duplicate | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 515,692 | 4 | 16625-16628 | 是 |
| postText_SFT_super-35-general-purpose-tool-calling | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 544,665 | 5 | 16629-16633 | 是 |
| postText_SFT_aalcr-32k-256k | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 65,608 | 17 | 16634-16650 | 是 |
| postText_SFT_lc-nothink-256k | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 62,333 | 27 | 16707-16733 | 是 |
| postText_SFT_table-300k | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 49,902 | 31 | 16734-16764 | 是 |
| postText_SFT_super-35-agentic-code | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 211,397 | 21 | 16837-16857 | 是 |
| postText_SFT_aalcr-512k | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 52,630 | 55 | 16858-16912 | 是 |
| postText_SFT_ruler-256k | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron3_lc_agent_dss_20260921 | text | chiawenk | 397,538 | 78 | 16913-16990 | 是 |
| when2call_train_sft | Agentic |  |  |  |  |  | text only |  |  | Function Call | agentic_text_sft_20260922 | text | shijiew | 14,876 | 3 | 16991-16993 | 是 |
| nemotron_sft_agentic_v2_tool_calling | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | agentic_text_sft_20260922 | text | shijiew | 245,602 | 50 | 16994-17043 | 是 |
| nemotron_sft_agentic_v2_interactive_agent | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | agentic_text_sft_20260922 | text | shijiew | 40,098 | 9 | 17044-17052 | 是 |
| nemotron_rl_conversational_tool_use_pivot_v1_sft | Agentic |  |  |  | 有限模板池 | tool call | text only |  |  | Function Call | agentic_text_sft_20260922 | text | shijiew | 96,968 | 20 | 17053-17072 | 是 |
| nemotron_rl_function_calling_pivot_v1_sft | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | agentic_text_sft_20260922 | text | shijiew | 9,553 | 2 | 17073-17074 | 是 |
| nemotron_rl_swe_pivot_v1_sft | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | agentic_text_sft_20260922 | text | shijiew | 3,978 | 3 | 17075-17077 | 是 |
| nemotron_rl_terminal_pivot_v1_sft | Agentic |  |  |  | 模板（含近义改写） |  | text only |  |  | Function Call | agentic_text_sft_20260922 | text | shijiew | 31,111 | 11 | 17078-17088 | 是 |
| metric_depth_training_foundationstereo_depth_20260923 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training_legacy_depth_only | image | yangf | 19,997 | 4 | 17089-17092 | 是 |
| metric_depth_training_kubric_movi_f_depth_20260923 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training_legacy_depth_only | image | yangf | 17,209 | 4 | 17093-17096 | 是 |
| robometer_v1_progress_annotated_endpoint | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 25,268 | 1 | 17097 | 是 |
| metric_depth_training_v2d_chord_v4_depth_20260923 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training_legacy_depth_only | image | yangf | 1,000,000 | 200 | 17098-17297 | 是 |
| robometer_v1_progress_forward_prefix | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17298 | 是 |
| robometer_v1_progress_forward_window | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17299 | 是 |
| robometer_v1_progress_full_success | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17300 | 是 |
| robometer_v1_progress_middle_to_success | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17301 | 是 |
| robometer_v1_progress_rewind | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17302 | 是 |
| robometer_v1_preference_partial_success | 视觉推理 |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 22,519 | 1 | 17303 | 是 |
| metric_depth_training_behavior1k_depth_20260923 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training_legacy_depth_only | image | yangf | 1,000,000 | 200 | 17304-17503 | 是 |
| metric_depth_training_coohom_depth_20260923 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training_legacy_depth_only | image | yangf | 1,000,000 | 200 | 17504-17703 | 是 |
| robometer_v1_preference_instruction_hard_negative | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17704 | 是 |
| robometer_v1_success_detection_forward_prefix | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17705 | 是 |
| robometer_v1_success_detection_full_success | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17706 | 是 |
| robometer_v1_success_detection_forward_window | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17707 | 是 |
| robometer_v1_preference_same_trajectory | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17708 | 是 |
| robometer_v1_success_detection_middle_to_success | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17709 | 是 |
| robometer_v1_preference_rewind | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17710 | 是 |
| robometer_v1_success_detection_real_failure | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17711 | 是 |
| robometer_v1_preference_instruction_negative | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17712 | 是 |
| robometer_v1_success_detection_rewind | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17713 | 是 |
| robometer_v1_preference_real_quality | 视觉推理 |  | 机器人 / 具身 | 固定 prompt | 固定 prompt |  |  |  |  | Video Reasoning | reasoner_capabilities | image | xuali | 100,000 | 1 | 17714 | 是 |
| metric_depth_training_drivesim_camera_control_depth_20260923 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training_legacy_depth_only | image | yangf | 1,000,000 | 200 | 17715-17914 | 是 |
| metric_depth_training_pointworld_droid_depth_20260923 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training_legacy_depth_only | image | yangf | 296,859 | 60 | 17915-17974 | 是 |
| metric_depth_training_kubric_movi_f_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 13,637 | 3 | 17975-17977 | 是 |
| metric_depth_training_foundationstereo_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 16,023 | 4 | 17978-17981 | 是 |
| metric_depth_training_kubric_movi_f_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 3,572 | 1 | 17982 | 是 |
| metric_depth_training_foundationstereo_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 3,974 | 1 | 17983 | 是 |
| metric_depth_training_pointworld_droid_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 237,400 | 48 | 17984-18031 | 是 |
| metric_depth_training_coohom_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 800,229 | 161 | 18032-18192 | 是 |
| metric_depth_training_behavior1k_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 800,226 | 161 | 18193-18353 | 是 |
| metric_depth_training_drivesim_camera_control_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 799,857 | 160 | 18354-18513 | 是 |
| metric_depth_training_v2d_chord_v4_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 800,270 | 161 | 18514-18674 | 是 |
| metric_depth_training_pointworld_droid_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 59,459 | 12 | 18675-18686 | 是 |
| metric_depth_training_coohom_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 199,771 | 40 | 18687-18726 | 是 |
| metric_depth_training_behavior1k_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 199,774 | 40 | 18727-18766 | 是 |
| metric_depth_training_v2d_chord_v4_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 199,730 | 40 | 18767-18806 | 是 |
| metric_depth_training_drivesim_camera_control_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 200,143 | 41 | 18808-18848 | 是 |
| metric_depth_training_foundationstereo_300k_depth_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 233,632 | 47 | 18853-18899 | 是 |
| metric_depth_training_foundationstereo_300k_point_distance_20260928 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 58,321 | 12 | 18900-18911 | 是 |
| lsi108k_train | VQA |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | Visual QA | cosmos35_mtv_grounding | image | yangf | 82,786 | 1 | 18912 | 是 |
| spatial_reasoning_qa_freespace_v1 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_intelligence | image | xuali | 9,730 | 20 | 18913-18932 | 是 |
| spatial_reasoning_qa_freespace_v1_judge_gemma_ge2_convrow | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | spatial_intelligence | image | xuali | 7,689 | 16 | 18933-18948 | 是 |
| erqa_data_factory_20260930_ms2val400 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 400 | 1 | 18949 | 是 |
| spatial_intelligence_sdg_v0.2.2_mcq | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 345,664 | 1 | 18950 | 是 |
| spatial_intelligence_sdg_v0.2.2_numeric | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 102,753 | 1 | 18951 | 是 |
| spatial_intelligence_sdg_v0.2.2_point_list | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 63,098 | 1 | 18952 | 是 |
| spatial_intelligence_sdg_v0.2.2_camera_motion_parameters | VQA |  |  |  | 固定 prompt |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 32,032 | 1 | 18953 | 是 |
| spatial_intelligence_sdg_v0.2.2_bbox | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 20,091 | 1 | 18954 | 是 |
| spatial_intelligence_sdg_v0.2.2_category_label | VQA |  |  |  | 固定 prompt |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 19,189 | 1 | 18955 | 是 |
| erqa_data_factory_20260930_fs10kff | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 18956 | 是 |
| erqa_data_factory_20260930_ds10kff | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 18957 | 是 |
| erqa_data_factory_20260930_fs10kbw | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos_reason_erqa_factory | image | anghu | 10,240 | 1 | 18958 | 是 |
| spatial_intelligence_sdg_v0.2.2_verifiable | VQA |  |  |  |  |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 353,512 | 1 | 18959 | 是 |
| spatial_intelligence_sdg_v0.2.2_other | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_intelligence | image | xuali | 229,315 | 1 | 18960 | 是 |
| erqa_data_factory_freeform_multiview_set2_20260930 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 16,265 | 1 | 18961 | 是 |
| erqa_data_factory_freeform_trajectory_set2_20260930 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 16,990 | 1 | 18962 | 是 |
| erqa_data_factory_freeform_state_set2_20260930 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 16,843 | 1 | 18963 | 是 |
| counting_family5_objects_20261001_v1 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 1,830 | 1 | 19540 | 是 |
| allangles_multiview_20260930_v2 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 6,010 | 1 | 19541 | 是 |
| mmsi_v3_20260930_20k_rebalanced_v1 | VQA |  |  |  |  |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 20,480 | 1 | 19542 | 是 |
| camera_motion_20260923_20k_combined_v1 | VQA |  |  |  | 模板（含近义改写） |  |  | ViewSpatial / All-Angles |  | Visual QA | cosmos35_camera_motion | image | yangf | 20,480 | 1 | 19543 | 是 |
| perspective_taking_arkit_20260930_v1 | VQA |  |  |  |  |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 4,273 | 1 | 19544 | 是 |
| allangles_multiview_egoexo4d_20260930_v2 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 3,412 | 1 | 19545 | 是 |
| relative_direction_family8_20261001_v2 | VQA |  |  |  |  |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 4,000 | 1 | 19546 | 是 |
| frame_orientation_20260930_12k_v1 | VQA |  |  |  |  |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 12,000 | 1 | 19547 | 是 |
| counting_family5_egoexo4d_20261001_v1 | VQA |  |  |  | 固定 prompt |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 639 | 1 | 19548 | 是 |
| perspective_taking_coco_20260930_v2 | VQA |  |  |  |  |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 3,499 | 1 | 19549 | 是 |
| manipulation_family7_egoexo4d_20261001_v1 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 1,400 | 1 | 19550 | 是 |
| manipulation_family7_20261001_v1 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 3,400 | 1 | 19551 | 是 |
| allangles_viewspatial_final_20261003_v1 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | VSI-Bench |  | Visual QA | cosmos35_multiview_spatial | image | yangf | 84,648 | 1 | 19552 | 是 |
| person_camera_orientation_egoexo4d_20261001_v1 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 1,873 | 1 | 19553 | 是 |
| person_relative_direction_family10_20261002_v1 | VQA |  |  |  |  |  |  | MMSI-Bench |  | Visual QA | cosmos35_mmsi_v3 | image | yangf | 1,352 | 1 | 19554 | 是 |
| metric_depth_training_topup512k_20260928_sop1024000_seed1993 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 1,024,000 | 21 | 20862-20882 | 是 |
| erqa_data_factory_mcq_trajectory_20261005 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 27,035 | 1 | 20883 | 是 |
| erqa_data_factory_mcq_multiview_20261005 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 26,557 | 1 | 20884 | 是 |
| lsi108k_train_v2 | VQA |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | Visual QA | cosmos35_mtv_grounding | image | yangf | 83,617 | 1 | 20895 | 是 |
| erqa_data_factory_mcq_state_20261005 | VQA |  |  |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | anghu | 27,007 | 1 | 20896 | 是 |
| sims_vsi_200k_20261005 | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Video QA | cosmos35_multiview_spatial | video | yangf | 203,048 | 1 | 21591 | 是 |
| lsi108k_train_v3 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Visual QA | cosmos35_mtv_grounding | image | yangf | 78,992 | 1 | 21592 | 是 |
| sims_vsi_32f_20261006 | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Video QA | cosmos35_multiview_spatial | video | yangf | 144,956 | 1 | 21593 | 是 |
| describe_anything_judged_strict_20261006 | Caption |  |  | 固定 prompt |  |  |  |  |  | Image Captioning | cosmos_reason2 | image | parisz | 65,664 | 1 | 22019 | 是 |
| topology_spatialbench_label_v1 | 视觉推理 |  |  | 固定 prompt | 固定 prompt |  |  | 其他 benchmark |  | Image Reasoning | reasoner_capabilities | image | xuali | 9,000 | 1 | 22966 | 是 |
| pixmo_expl_visual_prompt_v1 | 视觉推理 |  |  |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 3,385 | 1 | 22967 | 是 |
| topology_path_tracing_label_v1 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 9,004 | 1 | 22968 | 是 |
| som_llava_visual_prompt_v1 | 视觉推理 |  |  |  | 有限模板池 |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 54,529 | 6 | 22969-22974 | 是 |
| dam_paco_visual_prompt_v1 | 视觉推理 |  |  |  |  |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 35,763 | 4 | 22975-22978 | 是 |
| pointqa_visual_prompt_v1 | 视觉推理 |  |  |  |  |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 61,995 | 7 | 22979-22985 | 是 |
| pixmo_points_visual_prompt_v1 | 视觉推理 |  |  |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 49,496 | 5 | 22986-22990 | 是 |
| describe_anything_marks_v1 | 视觉推理 |  |  |  | 模板（含近义改写） |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 118,594 | 12 | 22991-23002 | 是 |
| molmo_tracks_visual_prompt_v1 | 视觉推理 |  |  |  | 有限模板池 |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 256,142 | 26 | 23003-23028 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_safety | 纯文本 |  |  |  |  | thinking | text only |  |  | Safety | nemotron_cascade_2_sft | text | shijiew | 4,004 | 1 | 23029 | 是 |
| vg_visual_prompt_v1 | 视觉推理 |  |  |  |  |  |  |  |  | Image Reasoning | reasoner_capabilities | image | xuali | 284,839 | 29 | 23030-23058 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_instruction_following | 纯文本 |  |  |  | 有限模板池 |  | text only |  |  | Text Instruction Tuning | nemotron_cascade_2_sft | text | shijiew | 811,938 | 9 | 23059-23067 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_long_context | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_cascade_2_sft | text | shijiew | 145,346 | 41 | 23068-23108 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_conversational_agent | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_cascade_2_sft | text | shijiew | 2,350,195 | 46 | 23109-23154 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_terminal_agent | 纯文本 |  |  |  | 模板（含近义改写） | thinking | text only |  |  | Code | nemotron_cascade_2_sft | text | shijiew | 387,281 | 21 | 23155-23175 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_swe | 纯文本 |  |  |  |  | thinking | text only |  |  | Code | nemotron_cascade_2_sft | text | shijiew | 920,533 | 87 | 23176-23262 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_science | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_cascade_2_sft | text | shijiew | 2,953,881 | 49 | 23263-23311 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_math | 纯文本 |  |  |  |  | thinking + tool call | text only |  |  | Text Reasoning | nemotron_cascade_2_sft | text | shijiew | 5,515,030 | 231 | 23312-23542 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_chat | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_cascade_2_sft | text | shijiew | 15,907,940 | 245 | 23543-23787 | 是 |
| nemotron_cascade_2_sft_mr14320_v2_code_reasoning | 纯文本 |  |  |  |  | thinking | text only |  |  | Code | nemotron_cascade_2_sft | text | shijiew | 6,472,599 | 430 | 23788-24217 | 是 |
| nemotron_3p5_sft_mr14320_v2_aalcr_512k_d3d2d940 | 纯文本 |  |  |  | 模板（含近义改写） | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 52,443 | 109 | 24218-24326 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v35_competitive_coding_ccc_v2_glm52_a3a380c7 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 470,517 | 100 | 24327-24426 | 是 |
| nemotron_3p5_sft_mr14320_v2_ruler_256k_4f7df5d2 | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 397,538 | 157 | 24427-24583 | 是 |
| nemotron_3p5_sft_mr14320_v2_aalcr_32k_256k_706f11d4 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 65,591 | 34 | 24584-24617 | 是 |
| nemotron_3p5_sft_mr14320_v2_table_300k_2f2fb1f8 | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 49,883 | 61 | 24618-24678 | 是 |
| nemotron_3p5_sft_mr14320_v2_lc_nothink_256k_48ef7dc7 | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 62,332 | 54 | 24679-24732 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_multi_turn_instruction_following_9b9c99f5 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 1,000,084 | 20 | 24733-24752 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_chat_37387a7a | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 916,579 | 26 | 24753-24778 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v35_aceproof_cb4f4d4e | 纯文本 |  |  |  | 模板（含近义改写） | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 414,887 | 125 | 24779-24903 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_agentic_code_b46833ee | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 195,126 | 38 | 24904-24941 | 是 |
| nemotron_3p5_sft_mr14320_v2_ultra_v3_cvdp_7e64b04d | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 1,233,247 | 13 | 24942-24954 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v3_math_lean_sft_860k_fce96114 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 860,402 | 26 | 24955-24980 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_math_cot_c9529577 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 172,697 | 10 | 24981-24990 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_chat_reasoning_off_duplicate_f68ece31 | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 932,658 | 13 | 24991-25003 | 是 |
| nemotron_3p5_sft_mr14320_v2_ultra_v3_arc_agi_ultra_40466fbf | 纯文本 |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 188,108 | 12 | 25004-25015 | 是 |
| nemotron_3p5_sft_mr14320_v2_20260430_dsv4_pro_high_8k_cot_coding_ocr_python_8d8d7d0a | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 25,060 | 4 | 25016-25019 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_general_purpose_tool_calling_694eb77e | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 505,180 | 10 | 25020-25029 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v3_agentless_swe_2cf685ef | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 204,359 | 6 | 25030-25035 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_long_context_mrcr_and_graphwalks_data_c0857918 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 32,165 | 5 | 25036-25040 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_turing_scale_cot_09406431 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 42,793 | 4 | 25041-25044 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_multi_turn_instruction_following_reasoning_off_duplicate_a7a96e91 | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 783,819 | 9 | 25045-25053 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_general_purpose_tool_calling_reasoning_off_duplicate_86a38dd3 | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 343,210 | 5 | 25054-25058 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_stem_cot_37b437e0 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 70,723 | 3 | 25059-25061 | 是 |
| nemotron_3p5_sft_mr14320_v2_search___browsecomp___nv_internal_harness___browsecomp_pro_ots___kimi_k3_glm_5_1_version_v1_0_8054960f | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 19,131 | 4 | 25062-25065 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_long_translation_2eacce13 | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 4,148 | 3 | 25066-25068 | 是 |
| nemotron_3p5_sft_mr14320_v2_long_context_general_data_86adc9f7 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 10,100 | 3 | 25069-25071 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_long_context_browsecomp_search_data_74c461e0 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 20,513 | 4 | 25072-25075 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_knowledge_agent_14eaf69c | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 78,805 | 8 | 25076-25083 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_instruction_following_for_response_length_1e44a1e9 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 266,180 | 3 | 25084-25086 | 是 |
| nemotron_3p5_sft_mr14320_v2_long_context_pdf_translation_version_v1_0_a3da2c88 | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 722 | 3 | 25087-25089 | 是 |
| nemotron_3p5_sft_mr14320_v2_all_hi_ja_ko_pt_multiling_mix_shuf_v3_1_2_2603_d3aec43e | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 138,705 | 4 | 25090-25093 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_chemistry_cot_588635ca | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 26,316 | 2 | 25094-25095 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v3_deepseek_838domains_d5d4b600 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 236,991 | 5 | 25096-25100 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_knowledge_agent_tau3_reasoning_off_duplicate_99d94382 | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 79,168 | 6 | 25101-25106 | 是 |
| nemotron_3p5_sft_mr14320_v2_tulu_instruction_following_fa04b560 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 97,760 | 2 | 25107-25108 | 是 |
| nemotron_3p5_sft_mr14320_v2_search___browsecomp___nv_internal_harness___kimi_k3_version_v1_0_ac5cdf07 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 17,651 | 2 | 25109-25110 | 是 |
| nemotron_3p5_sft_mr14320_v2_identity_nosys_general_nemotron_sgd_v2_multilingual_SFT_fmt_36342c0a | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 22,464 | 1 | 25111 | 是 |
| nemotron_3p5_sft_mr14320_v2_agentic_conversational_tool_use_with_document_lookup_dsv4f_0731_max_483f0deb | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 3 | 1 | 25112 | 是 |
| nemotron_3p5_sft_mr14320_v2_agentic_conversational_tool_use_with_document_lookup_kimi_k3_max_153afef5 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 101 | 1 | 25113 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v3_cuda_100k_filtered_ae67db57 | 纯文本 |  |  |  | 模板（含近义改写） | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 93,029 | 3 | 25114-25116 | 是 |
| vsi_video_arkit_coohom_20261004_v1 | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Visual QA | cosmos35_vsi_video | video | yangf | 10,639 | 1 | 25117 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_long_context_transduction_54df8e48 | 纯文本 |  |  |  | 模板（含近义改写） |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 9,760 | 2 | 25118-25119 | 是 |
| nemotron_3p5_sft_mr14320_v2_search___browsecomp___opencode_harness___kimi_k3_version_v1_0_a7b20c71 | Agentic |  |  |  | 固定 prompt | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 990 | 1 | 25120 | 是 |
| vsi_video_arkit_coohom_20261005_v3 | VQA |  |  |  | 模板（含近义改写） |  |  | VSI-Bench |  | Visual QA | cosmos35_vsi_video | video | yangf | 14,603 | 1 | 25121 | 是 |
| spatial_qa_u1_f4f8_20261004_v1 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  | MMSI / VSI-Bench |  | Visual QA | cosmos35_spatial_qa | image | yangf | 46,311 | 1 | 25122 | 是 |
| nemotron_3p5_sft_mr14320_v2_ultra_v3_instruction_following_gpt_oss_medium_03162026_rlhf_prompts_filtered_a5f71e5b | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 151,987 | 2 | 25123-25124 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_math_python_tir_8e5b5d8f | 纯文本 |  |  |  |  | thinking + tool call | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 32,103 | 1 | 25125 | 是 |
| nemotron_3p5_sft_mr14320_v2_terminus_2_terminal_agent_sft_glm_5_2_fp8_atcb_mercor_full_corpus_uncapped_anticheat_filtered_1dff9da1 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 8,120 | 2 | 25126-25127 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_chemistry_python_tir_3d67f4f0 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 33,360 | 2 | 25128-25129 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_stem_python_tir_ab509606 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 84,698 | 1 | 25130 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v3_nemotron_text2sql_670fc8bf | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 94,289 | 2 | 25131-25132 | 是 |
| nemotron_3p5_sft_mr14320_v2_agentic_software_engineering_opencode_dsv4f_0731_instruct_e0a6ebe6 | Agentic |  |  |  | 模板（含近义改写） | tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 8,098 | 2 | 25133-25134 | 是 |
| nemotron_3p5_sft_mr14320_v2_search___browsecomp___nv_internal_harness___glm_5_1_version_v1_0_4bcbc088 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 17,462 | 2 | 25135-25136 | 是 |
| nemotron_3p5_sft_mr14320_v2_terminus_2_terminal_agent_sft_kimi_k3_mercor_ots_0819_39c44257 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 2,801 | 1 | 25137 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_math_python_tir_6646e0a7 | 纯文本 |  |  |  |  | thinking + tool call | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 15,499 | 1 | 25138 | 是 |
| nemotron_3p5_sft_mr14320_v2_compaction_for_swe_agent_d44cfc78 | Agentic |  |  |  | 固定 prompt | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 10,302 | 2 | 25139-25140 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_instruction_following_for_response_length_reasoning_off_duplicate_c7d456d0 | 纯文本 |  |  |  | 有限模板池 |  | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 271,110 | 3 | 25141-25143 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_finance_agentic_tool_calling_dataset_based_on_vals_v1_finance_benchmark_43f08917 | 纯文本 |  |  |  |  |  | text only | 其他 benchmark |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 7,878 | 1 | 25144 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_bbq_fairness_age_appearance_disability_db59c015 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 5,995 | 1 | 25145 | 是 |
| nemotron_3p5_sft_mr14320_v2_mercor_ots_kimi_k3_full_agent_trajectories_266ae947 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 2,739 | 1 | 25146 | 是 |
| nemotron_3p5_sft_mr14320_v2_opencode_terminal_agent_sft_glm_5_2_fp8_deepseek_v4_pro_model_diverse_tb_decontaminated_c6fceb31 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only | benchmark 验证/污染检查 |  | Function Call | nemotron_3p5_sft | text | shijiew | 17,168 | 2 | 25147-25148 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_search_f03cae20 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 15,594 | 1 | 25149 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_turing_and_scale_python_tir_57a5edad | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 14,656 | 1 | 25150 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_turing_and_scale_cot_1b5d51a9 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 13,066 | 1 | 25151 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_chemistry_cot_bb212989 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 186,331 | 2 | 25152-25153 | 是 |
| nemotron_3p5_sft_mr14320_v2_search___browsecomp___opencode___glm_5_1_version_v1_0_d9736770 | Agentic |  |  |  | 固定 prompt | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 4,307 | 1 | 25154 | 是 |
| nemotron_3p5_sft_mr14320_v2_agentic_software_engineering_opencode_dsv4f_0731_high_fba59493 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 8,332 | 2 | 25155-25156 | 是 |
| nemotron_3p5_sft_mr14320_v2_terminus_2_terminal_agent_sft_glm_5_1_fp8_success_trajectories_c8c1da9a | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 5,877 | 1 | 25157 | 是 |
| nemotron_3p5_sft_mr14320_v2_terminus_2_terminal_agent_sft_kimi_k3_atcb_3500_05a6fc90 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 1,354 | 1 | 25158 | 是 |
| nemotron_3p5_sft_mr14320_v2_agentic_software_engineering_multiharness_dsv4f_0731_max_54ca4ded | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 2,142 | 1 | 25159 | 是 |
| nemotron_3p5_sft_mr14320_v2_afterquery_glm_5_2_fp8_full_available_rollouts_851093c4 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 866 | 1 | 25160 | 是 |
| nemotron_3p5_sft_mr14320_v2_opencode_terminal_agent_sft_glm_5_1_fp8_success_trajectories_tb_decontaminated_3d9905be | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only | benchmark 验证/污染检查 |  | Function Call | nemotron_3p5_sft | text | shijiew | 14,413 | 2 | 25161-25162 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_graph_walk_sdg_01cbe420 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 5,938 | 1 | 25163 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_math_cot_419d7c35 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 106,949 | 2 | 25164-25165 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_document_grounded_sdg_finance_reasoning_sft_9f5b8746 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 62,909 | 1 | 25166 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_stem_python_tir_41e2c2b1 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 10,282 | 1 | 25167 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_turing_scale_python_tir_baf2f31b | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 6,921 | 1 | 25168 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_search_c9cbcc0f | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 58,124 | 1 | 25169 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_chemistry_python_tir_ff5d117b | 纯文本 |  |  |  |  | thinking + tool call | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 193,027 | 2 | 25170-25171 | 是 |
| nemotron_3p5_sft_mr14320_v2_afterquery_gdpval_kimi_k3_full_rollouts_e6b8f4a1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 1,959 | 1 | 25172 | 是 |
| nemotron_3p5_sft_mr14320_v2_ultra_v3_nemotron_sft_safety_multilingual_v1_fixed_215a6378 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 117,918 | 2 | 25173-25174 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_bio_risk_securebio_biotier_safety_data_0f193465 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 18,514 | 1 | 25175 | 是 |
| nemotron_3p5_sft_mr14320_v2_scicode_mercor_data_v1_b4fbcb61 | 纯文本 |  |  |  | 模板（含近义改写） | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 72,612 | 2 | 25176-25177 | 是 |
| nemotron_3p5_sft_mr14320_v2_kimi_k3_low_stem_cot_c8687ba3 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 343,477 | 4 | 25178-25181 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_deepswe_51cfd3ad | Agentic |  |  |  | 有限模板池 | tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 4,250 | 2 | 25182-25183 | 是 |
| mads_temporal_distill_golden10k_exact9982_20261007 | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Video Reasoning | mads_temporal_distill | 未标注 | yifand | 7,273 | 1 | 25184 | 是 |
| mads_temporal_distill_golden10k_exact9982_selective_dense_v2_20261008 | 视觉推理 |  |  |  | 固定 prompt |  |  |  |  | Video Reasoning | mads_temporal_distill | 未标注 | yifand | 7,273 | 1 | 25185 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_v3_deepseek_838domains_d5d4b600_supplement_20261008 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 1,543 | 1 | 25186 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_general_purpose_tool_calling_694eb77e_supplement_20261008 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 11,533 | 1 | 25187 | 是 |
| nemotron_3p5_sft_mr14320_v2_super_35_general_purpose_tool_calling_reasoning_off_duplicate_86a38dd3_supplement_20261008 | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 11,959 | 1 | 25188 | 是 |
| code_render_synth_table_v1 | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | hao_synth_table_formula_chart_fix_0611 | image | haoyuan | 805,095 | 9 | 25189-25197 | 是 |
| code_render_synth_table_v2_no_zhcount | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | hao_synth_table_formula_chart_fix_0611 | image | haoyuan | 1,019,618 | 11 | 25198-25208 | 是 |
| code_render_synth_table_parse_v1 | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | hao_synth_table_formula_chart_fix_0611 | image | haoyuan | 476,514 | 5 | 25209-25213 | 是 |
| code_render_synth_formula_v3_en | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | hao_synth_table_formula_chart_fix_0611 | image | haoyuan | 2,201,299 | 23 | 25214-25236 | 是 |
| code_render_synth_formula_parse_v1 | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | hao_synth_table_formula_chart_fix_0611 | image | haoyuan | 476,466 | 5 | 25237-25241 | 是 |
| ChartVerse_SFT_603k_short | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | hao_synth_table_formula_chart_fix_0611 | image | haoyuan | 605,967 | 7 | 25242-25248 | 是 |
| CoSyn_400k_math | 纯文本 |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Math | valley_stage2 | image | ruipul | 66,684 | 2 | 25249, 25273 | 否 |
| Describe_Anything_318k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage1p5 | image | ruipul | 317,287 | 7 | 25250, 25262, 25268, 25279, 25304, 25306, 25329 | 否 |
| DocDownstream_106k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 94,108 | 2 | 25251, 25253 | 否 |
| CoSyn_400k_music | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 11,969 | 1 | 25252 | 是 |
| DocDownstream_216k-part0-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 14,898 | 1 | 25254 | 是 |
| CoSyn_400k_table | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 46,518 | 1 | 25255 | 是 |
| DocDownstream_216k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 14,338 | 1 | 25256 | 是 |
| DocDownstream_216k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 25,116 | 2 | 25257-25258 | 是 |
| DocDownstream_216k-part1-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 21,265 | 1 | 25259 | 是 |
| DocDownstream_216k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,668 | 1 | 25260 | 是 |
| CoSyn_400k_chart | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 116,814 | 3 | 25261, 25265, 25311 | 否 |
| DocDownstream_216k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,856 | 2 | 25263-25264 | 是 |
| DocDownstream_216k-part2-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 21,468 | 1 | 25266 | 是 |
| DocDownstream_216k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,879 | 1 | 25267 | 是 |
| DocDownstream_216k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,939 | 2 | 25269, 25271 | 否 |
| DenseFusion_47k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage1p5 | image | ruipul | 47,358 | 1 | 25270 | 是 |
| CoSyn_400k_chemical | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 8,926 | 1 | 25272 | 是 |
| CoSyn_400k_circuit | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 10,470 | 1 | 25274 | 是 |
| DocDownstream_216k-part3-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 21,101 | 1 | 25275 | 是 |
| DenseFusion_50k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 50,561 | 2 | 25276, 25314 | 否 |
| CoSyn_400k_document | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 62,505 | 2 | 25277, 25305 | 否 |
| CoSyn_400k_nutrition | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 6,931 | 1 | 25278 | 是 |
| DocDownstream_216k-part4-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 21,227 | 1 | 25280 | 是 |
| CoSyn_400k_graphic | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 26,909 | 1 | 25281 | 是 |
| DocDownstream_216k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,763 | 1 | 25282 | 是 |
| DocDownstream_216k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,656 | 2 | 25283, 25313 | 否 |
| DocReason_21k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,690 | 2 | 25284, 25341 | 否 |
| DocDownstream_216k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,870 | 2 | 25285, 25318 | 否 |
| DocReason_21k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,975 | 1 | 25286 | 是 |
| DocReason_21k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,979 | 1 | 25287 | 是 |
| DocReason_21k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,102 | 1 | 25288 | 是 |
| DocReason_21k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,663 | 2 | 25289, 25324 | 否 |
| DocReason_21k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,718 | 2 | 25290, 25322 | 否 |
| DocReason_21k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,772 | 2 | 25291, 25293 | 否 |
| DocReason_21k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,113 | 1 | 25292 | 是 |
| DocReason_21k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,097 | 1 | 25294 | 是 |
| DocReason_21k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,813 | 2 | 25295, 25299 | 否 |
| DocStruct_1M | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 1,253,944 | 26 | 25296, 25298, 25300-25303, 25307, 25312, 25315-25317, 25319-25321, 25323, 25325-25328, 25331-25332, 25344, 25348, 25350, 25354, 25375 | 否 |
| DocReason_4k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 4,556 | 1 | 25297 | 是 |
| CoSyn_400k_diagram | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 34,960 | 1 | 25308 | 是 |
| DocDownstream_216k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 24,786 | 1 | 25309 | 是 |
| Describe_Anything_20k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 20,465 | 1 | 25310 | 是 |
| DocStruct_2M-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 284,689 | 7 | 25330, 25333-25335, 25338, 25345, 25356 | 否 |
| DocStruct_2M-part0-reinse | OCR |  |  | 有限模板池 | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 187,672 | 5 | 25336-25337, 25339-25340, 25355 | 否 |
| DocStruct_2M-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 402,776 | 9 | 25342-25343, 25346-25347, 25351, 25368-25369, 25372, 25396 | 否 |
| DocStruct_2M-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 186,830 | 5 | 25349, 25352, 25357, 25374, 25377 | 否 |
| DocStruct_2M-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 402,019 | 9 | 25353, 25358-25362, 25380-25381, 25383 | 否 |
| DocStruct_2M-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 187,617 | 5 | 25363-25366, 25371 | 否 |
| DocStruct_2M-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 401,434 | 9 | 25367, 25370, 25373, 25376, 25378-25379, 25387, 25402, 25407 | 否 |
| DocStruct_2M-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 401,960 | 9 | 25382, 25385-25386, 25390, 25397, 25413-25415, 25419 | 否 |
| DocStruct_2M-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 188,289 | 5 | 25384, 25388-25389, 25394, 25404 | 否 |
| DocStruct_2M-part4-reinse | OCR |  |  | 有限模板池 | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 187,068 | 5 | 25391-25392, 25416, 25421, 25423 | 否 |
| DoclingMatix | OCR |  |  | 自由问题 |  |  |  |  |  | OCR | valley_stage2 | image | ruipul | 1,179,212 | 24 | 25393, 25395, 25398-25401, 25403, 25405-25406, 25408-25412, 25417-25418, 25420, 25422, 25424-25425, 25428, 25448, 25452, 25465 | 否 |
| Docmatix_1M-part0-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 106,596 | 3 | 25426-25427, 25429 | 否 |
| Docmatix_1M-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 594,676 | 13 | 25430, 25432-25433, 25437-25440, 25442, 25453, 25455, 25457, 25461, 25463 | 否 |
| Docmatix_1M-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 132,058 | 3 | 25431, 25434, 25462 | 否 |
| Docmatix_1M-part1-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 100,170 | 3 | 25435-25436, 25451 | 否 |
| Docmatix_1M-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 111,804 | 3 | 25441, 25443, 25469 | 否 |
| Docmatix_1M-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 597,271 | 13 | 25444-25447, 25449-25450, 25454, 25458, 25460, 25464, 25467, 25473-25474 | 否 |
| Docmatix_1M-part2-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 99,877 | 3 | 25456, 25459, 25466 | 否 |
| Docmatix_1M-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 111,455 | 3 | 25468, 25470, 25475 | 否 |
| Docmatix_1M-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 595,882 | 13 | 25471-25472, 25476-25482, 25485, 25489-25491 | 否 |
| Docmatix_1M-part3-full-page_OCR_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 111,916 | 3 | 25483-25484, 25501 | 否 |
| Docmatix_1M-part3-document_parsing_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 99,659 | 2 | 25486, 25496 | 否 |
| Docmatix_1M-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 596,187 | 13 | 25487-25488, 25492, 25495, 25497-25498, 25507, 25509, 25511-25513, 25515, 25517 | 否 |
| Docmatix_1M-part4-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 99,786 | 2 | 25493, 25499 | 否 |
| Docmatix_1M-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 111,652 | 3 | 25494, 25500, 25514 | 否 |
| Docmatix_1M-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 595,049 | 13 | 25502-25506, 25508, 25510, 25516, 25526, 25533, 25535-25536, 25549 | 否 |
| Docmatix_591k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 440,628 | 9 | 25518-25523, 25532, 25545, 25553 | 否 |
| FigureQA_74k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 66,322 | 2 | 25524, 25540 | 否 |
| K12_Vista_21k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 20,715 | 1 | 25525 | 是 |
| GeoQA+_5k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 2,524 | 1 | 25527 | 是 |
| LLaVA_43k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 42,949 | 1 | 25528 | 是 |
| LLaVA_1k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 1,806 | 1 | 25529 | 是 |
| PMC-VQA_24k-part0-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,530 | 1 | 25530 | 是 |
| MathV360K_82k | 纯文本 |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Math | valley_stage2 | image | ruipul | 67,539 | 2 | 25531, 25559 | 否 |
| MetaMath_601k | 纯文本 |  |  | 自由问题 |  |  | text only |  |  | Math | valley_stage2 | text | ruipul | 107,935 | 3 | 25534, 25558, 25560 | 否 |
| PMC-VQA_24k-part1-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,821 | 1 | 25537 | 是 |
| PMC-VQA_24k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,264 | 2 | 25538-25539 | 是 |
| PMC-VQA_24k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,307 | 2 | 25541, 25567 | 否 |
| PMC-VQA_24k-part4-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,910 | 1 | 25542 | 是 |
| PMC-VQA_24k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,305 | 2 | 25543-25544 | 是 |
| PMC-VQA_24k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,237 | 2 | 25546, 25564 | 否 |
| K12_pem_44k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 13,341 | 1 | 25547 | 是 |
| PMC-VQA_24k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,312 | 2 | 25548, 25574 | 否 |
| Pure-text_8M_mm | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 292,031 | 6 | 25550-25551, 25554-25556, 25576 | 否 |
| Geoqa_13k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 10,869 | 1 | 25552 | 是 |
| SynthChartNet | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 477,608 | 10 | 25557, 25561-25563, 25565-25566, 25568, 25572, 25587, 25590 | 否 |
| SynthCodeNet | OCR |  |  | 固定 prompt | 固定 prompt |  |  |  |  | OCR | valley_stage2 | image | ruipul | 497,063 | 10 | 25569, 25573, 25575, 25591, 25599-25603, 25608 | 否 |
| PMC-VQA_24k-part2-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,806 | 1 | 25570 | 是 |
| PMC-VQA_24k-part3-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,813 | 1 | 25571 | 是 |
| PMC-VQA_7k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 5,632 | 1 | 25577 | 是 |
| SynthFormulaNet | OCR |  |  | 固定 prompt | 固定 prompt |  |  |  |  | OCR | valley_stage2 | image | ruipul | 439,076 | 9 | 25578-25584, 25605, 25618 | 否 |
| VisualWebInstruct_206k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 9,336 | 2 | 25585-25586 | 是 |
| VisualWebInstruct_206k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 9,402 | 2 | 25588, 25592 | 否 |
| VisualWebInstruct_206k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 9,415 | 2 | 25589, 25598 | 否 |
| VisualWebInstruct_206k-part1-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 13,507 | 1 | 25593 | 是 |
| VisualWebInstruct_206k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 9,329 | 2 | 25594, 25597 | 否 |
| VisualWebInstruct_206k-part3-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 13,565 | 1 | 25595 | 是 |
| VisualWebInstruct_206k-part4-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 13,406 | 1 | 25596 | 是 |
| VisualWebInstruct_206k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 9,289 | 2 | 25604, 25623 | 否 |
| aguvis-stage-1 | Grounding |  |  |  |  |  |  |  |  | Grounding | valley_stage2 | image | ruipul | 399,660 | 8 | 25606, 25609-25610, 25612, 25624, 25627-25628, 25633 | 否 |
| VisualWebInstruct_53k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 44,835 | 1 | 25607 | 是 |
| VisualWebInstruct_206k-part0-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 12,158 | 1 | 25611 | 是 |
| VisualWebInstruct_206k-part2-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 13,655 | 1 | 25613 | 是 |
| alfworldgpt_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 649 | 1 | 25614 | 是 |
| alfworld_51k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 40,970 | 1 | 25615 | 是 |
| ai2d_17k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 11,343 | 1 | 25616 | 是 |
| android_control_75k | 纯文本 |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Code | valley_stage2 | image | ruipul | 72,523 | 2 | 25617, 25641 | 否 |
| alfworldgpt_86k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 43,631 | 1 | 25619 | 是 |
| art | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 5,473 | 1 | 25620 | 是 |
| aops_forum_3k | VQA |  |  | 自由问题 |  |  | text only |  |  | Visual QA | valley_stage2 | text | ruipul | 3,306 | 1 | 25621 | 是 |
| arxivqa_112k-part0-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 14,260 | 1 | 25622 | 是 |
| arxivqa_112k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,585 | 2 | 25625, 25642 | 否 |
| arxivqa_112k-part0-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 9,203 | 1 | 25626 | 是 |
| arxivqa_112k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,399 | 1 | 25629 | 是 |
| arxivqa_112k-part0-table_parsing_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,206 | 1 | 25630 | 是 |
| alfredplpl_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 1 | 1 | 25631 | 是 |
| arxivqa_112k-part1-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 11,687 | 1 | 25632 | 是 |
| arxivqa_112k-part1-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 14,760 | 1 | 25634 | 是 |
| aokvqa_41k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 16,883 | 1 | 25635 | 是 |
| arxivqa_112k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,579 | 2 | 25636-25637 | 是 |
| arxivqa_112k-part2-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 14,808 | 1 | 25638 | 是 |
| arxivqa_112k-part1-table_parsing_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,745 | 1 | 25639 | 是 |
| aokvqa_3k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 1,936 | 1 | 25640 | 是 |
| alfworld_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 472 | 1 | 25643 | 是 |
| arxivqa_112k-part2-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 11,767 | 1 | 25644 | 是 |
| arxivqa_112k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,670 | 2 | 25645, 25648 | 否 |
| alfredplpl_45k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 45,382 | 1 | 25646 | 是 |
| arxivqa_112k-part3-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 11,598 | 1 | 25647 | 是 |
| arxivqa_112k-part3-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 14,627 | 1 | 25649 | 是 |
| arxivqa_112k-part2-table_parsing_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,793 | 1 | 25650 | 是 |
| arxivqa_112k-part3-table_parsing_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,917 | 1 | 25651 | 是 |
| arxivqa_112k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 12,676 | 1 | 25652 | 是 |
| arxivqa_209k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 85,017 | 2 | 25653-25654 | 是 |
| arxivqa_112k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 12,583 | 1 | 25655 | 是 |
| arxivqa_112k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 12,808 | 1 | 25656 | 是 |
| arxivqa_112k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,499 | 1 | 25657 | 是 |
| captcha | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 113,052 | 3 | 25658, 25661, 25663 | 否 |
| cambrian_98k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 71,067 | 2 | 25659-25660 | 是 |
| cambrian_8k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 7,299 | 1 | 25662 | 是 |
| clevr_641k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 348,653 | 7 | 25664, 25668, 25670, 25673-25674, 25678, 25693 | 否 |
| clevr_324k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 207,480 | 5 | 25665-25666, 25671, 25686, 25719 | 否 |
| clevr-cogent-r1_37k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 37,480 | 1 | 25667 | 是 |
| arxivqa_112k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 12,792 | 1 | 25669 | 是 |
| arxivqa_112k-part4-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 11,539 | 1 | 25672 | 是 |
| coco_67k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage1p5 | image | ruipul | 67,764 | 2 | 25675, 25695 | 否 |
| arxivqa_112k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,562 | 1 | 25676 | 是 |
| arxivqa_112k-part4-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 14,525 | 1 | 25677 | 是 |
| arxivqa_112k-part4-table_parsing_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,854 | 1 | 25679 | 是 |
| bentham | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 10,422 | 1 | 25680 | 是 |
| chartqa_20k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 17,684 | 1 | 25681 | 是 |
| coco_colors | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 118,032 | 3 | 25682-25683, 25700 | 否 |
| chart2text_4k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 4,207 | 1 | 25684 | 是 |
| cocotext_2k-part0-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 442 | 1 | 25685 | 是 |
| cocoqa | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 46,283 | 1 | 25687 | 是 |
| cocotext_2k-part1-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 479 | 1 | 25688 | 是 |
| coco_18k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 18,178 | 1 | 25689 | 是 |
| cocotext_2k-part1-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 445 | 1 | 25690 | 是 |
| cocotext_2k-part0-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 170 | 1 | 25691 | 是 |
| cocotext_2k-part1-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 169 | 1 | 25692 | 是 |
| cocotext_2k-part1-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 332 | 1 | 25694 | 是 |
| cocotext_2k-part2-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 322 | 1 | 25696 | 是 |
| cocotext_2k-part2-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 467 | 1 | 25697 | 是 |
| cocotext_2k-part2-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 288 | 1 | 25698 | 是 |
| cocotext_2k-part3-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 485 | 1 | 25699 | 是 |
| cocotext_2k-part3-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 510 | 1 | 25701 | 是 |
| cocotext_2k-part4-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 454 | 1 | 25702 | 是 |
| cocotext_2k-part3-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 203 | 1 | 25703 | 是 |
| cocotext_2k-part3-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 350 | 1 | 25704 | 是 |
| cocotext_2k-part4-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 301 | 1 | 25705 | 是 |
| cocotext_11k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 11,064 | 1 | 25706 | 是 |
| cocotext_2k-part0-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 424 | 1 | 25707 | 是 |
| cocotext_2k-part4-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 477 | 1 | 25708 | 是 |
| cocotext_2k-part4-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 190 | 1 | 25709 | 是 |
| cocotext_2k-part1-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 460 | 1 | 25710 | 是 |
| cocotext_2k-part0-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 334 | 1 | 25711 | 是 |
| cocotext_2k-part4-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 448 | 1 | 25712 | 是 |
| cocotext_2k-part4-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 337 | 1 | 25713 | 是 |
| cocotext_2k-part1-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 298 | 1 | 25714 | 是 |
| docvqa_15k-part0-chart_parsing_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,527 | 1 | 25715 | 是 |
| docvqa_15k-part0-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,901 | 1 | 25716 | 是 |
| docvqa_15k-part1-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,957 | 1 | 25717 | 是 |
| design2code_0k-part0-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2 | 1 | 25718 | 是 |
| cocotext_2k-part0-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 180 | 1 | 25720 | 是 |
| docvqa_15k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,701 | 2 | 25721, 25744 | 否 |
| docvqa_15k-part1-chart_parsing_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,600 | 1 | 25722 | 是 |
| docvqa_15k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,752 | 1 | 25723 | 是 |
| docvqa_15k-part2-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,900 | 1 | 25724 | 是 |
| cocotext_2k-part3-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 336 | 1 | 25725 | 是 |
| cocotext_2k-part2-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 456 | 1 | 25726 | 是 |
| cocotext_2k-part2-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 449 | 1 | 25727 | 是 |
| docvqa_15k-part2-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,520 | 1 | 25728 | 是 |
| cocotext_2k-part3-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 483 | 1 | 25729 | 是 |
| docvqa_15k-part3-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,546 | 1 | 25730 | 是 |
| docvqa_15k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,700 | 1 | 25731 | 是 |
| cocotext_2k-part0-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 321 | 1 | 25732 | 是 |
| docvqa_27k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 25,315 | 1 | 25733 | 是 |
| docvqa_15k-part4-chart_parsing_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,546 | 1 | 25734 | 是 |
| docvqa_15k-part3-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,916 | 1 | 25735 | 是 |
| docvqa_15k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,637 | 1 | 25736 | 是 |
| est_vqa | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 19,156 | 1 | 25737 | 是 |
| geo170k_86k | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 35,569 | 1 | 25738 | 是 |
| docvqa_15k-part4-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,933 | 1 | 25739 | 是 |
| google_landmarks | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 282,028 | 6 | 25740, 25745, 25747-25748, 25761, 25773 | 否 |
| design2code_0k-part2-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3 | 1 | 25741 | 是 |
| geomverse_5k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 4,889 | 1 | 25742 | 是 |
| datikz_11k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 11,356 | 1 | 25743 | 是 |
| gpt77k_61k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 40,885 | 1 | 25746 | 是 |
| gpt77k_7k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 5,440 | 1 | 25749 | 是 |
| gsm_2k | VQA |  |  | 自由问题 |  |  | text only |  |  | Visual QA | valley_stage2 | text | ruipul | 2,103 | 1 | 25750 | 是 |
| cocotext_2k-part2-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 163 | 1 | 25751 | 是 |
| hateful_memes | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 8,301 | 1 | 25752 | 是 |
| gqa_4k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,507 | 1 | 25753 | 是 |
| hitab_2k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 2,173 | 1 | 25754 | 是 |
| handwriting_forms | OCR |  |  | 固定 prompt | 固定 prompt |  |  |  |  | OCR | valley_stage2 | image | ruipul | 809 | 1 | 25755 | 是 |
| gqa_134k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 78,590 | 2 | 25756, 25768 | 否 |
| drivelm | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,984 | 1 | 25757 | 是 |
| idefics375k_166k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 111,866 | 3 | 25758, 25764, 25776 | 否 |
| docvqa_15k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,688 | 1 | 25759 | 是 |
| hw_squad | OCR |  |  | 自由问题 |  |  |  |  |  | OCR | valley_stage2 | image | ruipul | 20,456 | 1 | 25760 | 是 |
| idefics375k_305k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 254,925 | 6 | 25762, 25769, 25771-25772, 25774, 25778 | 否 |
| face_emotion | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 797 | 1 | 25763 | 是 |
| finqa_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 551 | 1 | 25765 | 是 |
| geo3k_9k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 5,330 | 1 | 25766 | 是 |
| design2code_0k-part4-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 5 | 1 | 25767 | 是 |
| design2code_0k-part3-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3 | 1 | 25770 | 是 |
| idk_30k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 15,685 | 1 | 25775 | 是 |
| iiit_0k-part2-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 66 | 1 | 25777 | 是 |
| idk_1k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 731 | 1 | 25779 | 是 |
| iiit_2k | OCR |  |  | 固定 prompt | 固定 prompt |  |  |  |  | OCR | valley_stage2 | image | ruipul | 1,151 | 1 | 25780 | 是 |
| iiit_0k-part3-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 52 | 1 | 25781 | 是 |
| iiit_0k-part4-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 62 | 1 | 25782 | 是 |
| image_textualization_26k | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 26,984 | 1 | 25783 | 是 |
| iiit_0k-part1-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 68 | 1 | 25784 | 是 |
| image_textualization_69k-part0-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,823 | 1 | 25785 | 是 |
| image_textualization_69k-part0-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,916 | 1 | 25786 | 是 |
| image_textualization_69k-part1-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,626 | 1 | 25787 | 是 |
| iiit_0k-part0-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 62 | 1 | 25788 | 是 |
| image_textualization_69k-part0-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,200 | 1 | 25789 | 是 |
| image_textualization_69k-part0-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,315 | 1 | 25790 | 是 |
| image_textualization_69k-part0-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,553 | 1 | 25791 | 是 |
| image_textualization_69k-part1-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,924 | 1 | 25792 | 是 |
| image_textualization_69k-part0-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,945 | 1 | 25793 | 是 |
| image_textualization_69k-part0-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,888 | 1 | 25794 | 是 |
| image_textualization_69k-part1-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,546 | 1 | 25795 | 是 |
| image_textualization_69k-part1-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,945 | 1 | 25796 | 是 |
| image_textualization_69k-part1-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,697 | 1 | 25797 | 是 |
| image_textualization_69k-part1-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,940 | 1 | 25798 | 是 |
| image_textualization_69k-part1-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,613 | 1 | 25799 | 是 |
| image_textualization_69k-part2-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,529 | 1 | 25800 | 是 |
| image_textualization_69k-part2-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,960 | 1 | 25801 | 是 |
| image_textualization_69k-part2-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,677 | 1 | 25802 | 是 |
| image_textualization_69k-part2-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,912 | 1 | 25803 | 是 |
| image_textualization_69k-part2-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,505 | 1 | 25804 | 是 |
| image_textualization_69k-part2-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,604 | 1 | 25805 | 是 |
| image_textualization_69k-part2-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,868 | 1 | 25806 | 是 |
| image_textualization_69k-part3-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,538 | 1 | 25807 | 是 |
| image_textualization_69k-part3-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,440 | 1 | 25808 | 是 |
| image_textualization_69k-part3-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,880 | 1 | 25809 | 是 |
| image_textualization_69k-part3-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,615 | 1 | 25810 | 是 |
| image_textualization_69k-part3-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,865 | 1 | 25811 | 是 |
| image_textualization_69k-part3-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,532 | 1 | 25812 | 是 |
| image_textualization_69k-part3-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,909 | 1 | 25813 | 是 |
| image_textualization_69k-part4-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,863 | 1 | 25814 | 是 |
| image_textualization_69k-part4-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,435 | 1 | 25815 | 是 |
| image_textualization_69k-part4-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,845 | 1 | 25816 | 是 |
| image_textualization_69k-part4-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,514 | 1 | 25817 | 是 |
| image_textualization_69k-part4-VQA_with_position_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,532 | 1 | 25818 | 是 |
| image_textualization_69k-part4-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,585 | 1 | 25819 | 是 |
| image_textualization_69k-part4-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,851 | 1 | 25820 | 是 |
| infinity_synthesis_data_641k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 638,585 | 13 | 25821, 25823, 25828-25836, 25838-25839 | 否 |
| infinity_synthesis_data_122k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 120,909 | 3 | 25822, 25824-25825 | 否 |
| indoor_qa | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,150 | 1 | 25826 | 是 |
| infinity_mm_data_engine_21k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 17,655 | 1 | 25827 | 是 |
| infographic_3k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,782 | 1 | 25837 | 是 |
| invoices-and-receipts_ocr_0k | OCR |  |  | 固定 prompt | 固定 prompt |  |  |  |  | OCR | valley_stage2 | image | ruipul | 940 | 1 | 25840 | 是 |
| invoices-and-receipts_ocr_3k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 866 | 1 | 25841 | 是 |
| invoices-and-receipts_ocr_3k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 904 | 1 | 25842 | 是 |
| invoices-and-receipts_ocr_3k-part1-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 478 | 1 | 25843 | 是 |
| invoices-and-receipts_ocr_3k-part0-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 424 | 1 | 25844 | 是 |
| invoices-and-receipts_ocr_3k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 364 | 1 | 25845 | 是 |
| invoices-and-receipts_ocr_3k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 489 | 1 | 25846 | 是 |
| invoices-and-receipts_ocr_3k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 500 | 1 | 25847 | 是 |
| invoices-and-receipts_ocr_3k-part2-document_parsing_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 458 | 1 | 25848 | 是 |
| invoices-and-receipts_ocr_3k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 920 | 1 | 25849 | 是 |
| invoices-and-receipts_ocr_3k-part3-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 469 | 1 | 25850 | 是 |
| invoices-and-receipts_ocr_3k-part4-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 474 | 1 | 25851 | 是 |
| invoices-and-receipts_ocr_3k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 555 | 1 | 25852 | 是 |
| laion_gpt4v | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 9,294 | 1 | 25853 | 是 |
| invoices-and-receipts_ocr_3k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 865 | 1 | 25854 | 是 |
| invoices-and-receipts_ocr_3k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 509 | 1 | 25855 | 是 |
| latex_ocr_236k | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 180,558 | 4 | 25856, 25858, 25860, 25873 | 否 |
| invoices-and-receipts_ocr_3k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 889 | 1 | 25857 | 是 |
| llava_144k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 130,157 | 3 | 25859, 25862, 25864 | 否 |
| llava_1M | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 1,159,968 | 24 | 25861, 25863, 25865-25872, 25874-25880, 25883, 25894, 25899, 25901-25902, 25916, 25932 | 否 |
| llrv_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 305 | 1 | 25881 | 是 |
| llrv_13k-part0-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,091 | 1 | 25882 | 是 |
| llrv_13k-part0-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,714 | 1 | 25884 | 是 |
| llrv_13k-part1-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,691 | 1 | 25885 | 是 |
| llrv_13k-part2-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,000 | 1 | 25886 | 是 |
| llrv_13k-part1-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,035 | 1 | 25887 | 是 |
| llrv_13k-part3-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,181 | 2 | 25888, 25908 | 否 |
| llrv_13k-part4-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,037 | 1 | 25889 | 是 |
| lnqa_302k_273k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 273,549 | 6 | 25890-25893, 25895-25896 | 否 |
| lnqa_302k_22k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 22,222 | 1 | 25897 | 是 |
| localized_narratives | Caption |  |  | 模板（含近义改写） |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 199,819 | 4 | 25898, 25903-25904, 25927 | 否 |
| llava_cot_29k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 27,373 | 1 | 25900 | 是 |
| llrv_13k-part2-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,337 | 1 | 25905 | 是 |
| lrv_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 16 | 1 | 25906 | 是 |
| lvis_43k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 43,657 | 1 | 25907 | 是 |
| llrv_13k-part3-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,005 | 1 | 25909 | 是 |
| lvis_150k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage1p5 | image | ruipul | 150,436 | 4 | 25910-25911, 25931, 25938 | 否 |
| maptext | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 200 | 1 | 25912 | 是 |
| memotion | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 6,957 | 1 | 25913 | 是 |
| mavis_math_rule_geo_5k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 5,172 | 1 | 25914 | 是 |
| mimic_cgd | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 70,937 | 2 | 25915, 25934 | 否 |
| mmra | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 1,023 | 1 | 25917 | 是 |
| mmevol | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 159,938 | 4 | 25918-25919, 25922, 25967 | 否 |
| lrv_2k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 1,012 | 1 | 25920 | 是 |
| mmsoc_memotion | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 6,983 | 1 | 25921 | 是 |
| olmOCR-mix-0225-books | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | valley_stage2 | image | ruipul | 15,177 | 1 | 25923 | 是 |
| nlvr2 | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 50,383 | 2 | 25924, 25942 | 否 |
| olmOCR-mix-0225-documents | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | valley_stage2 | image | ruipul | 227,894 | 5 | 25925-25926, 25928-25930 | 否 |
| mapqa_22k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 17,832 | 1 | 25933 | 是 |
| onevision_1M | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 556,137 | 12 | 25935-25937, 25939-25941, 25943-25946, 25966, 25988 | 否 |
| onevision_877k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 295,018 | 6 | 25947-25950, 25954, 25970 | 否 |
| ov_multi_image_439k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 326,777 | 7 | 25951, 25953, 25956-25957, 25959-25960, 25969 | 否 |
| oroikon_chart_captioning_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 1 | 1 | 25952 | 是 |
| ov_multi_image_170k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 114,189 | 3 | 25955, 25975-25976 | 否 |
| ov_single_image_104k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 87,073 | 2 | 25958, 25964 | 否 |
| ov_single_image_529k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 498,762 | 10 | 25961, 25963, 25965, 25971-25974, 25978-25979, 25985 | 否 |
| llrv_13k-part4-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,501 | 1 | 25962 | 是 |
| multihiertt | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 7,539 | 1 | 25968 | 是 |
| pathvqa_75k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,430 | 1 | 25977 | 是 |
| pathvqa_1k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 895 | 1 | 25980 | 是 |
| pathvqa_75k-part0-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 6,291 | 1 | 25981 | 是 |
| pathvqa_75k-part2-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 6,522 | 1 | 25982 | 是 |
| pathvqa_75k-part1-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 6,520 | 1 | 25983 | 是 |
| pathvqa_75k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,528 | 2 | 25984, 26001 | 否 |
| pathvqa_75k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,475 | 1 | 25986 | 是 |
| pathvqa_75k-part4-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 6,455 | 1 | 25987 | 是 |
| pdfvqa | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 8,591 | 1 | 25989 | 是 |
| pathvqa_75k-part3-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 6,356 | 1 | 25990 | 是 |
| phash--ocr_split_0k | OCR |  |  | 固定 prompt | 固定 prompt |  |  |  |  | OCR | valley_stage2 | image | ruipul | 33 | 1 | 25991 | 是 |
| pathvqa_75k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,369 | 1 | 25992 | 是 |
| phash--ocr_split_22k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,471 | 1 | 25993 | 是 |
| phash--ocr_split_22k-part0-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,197 | 1 | 25994 | 是 |
| phash--ocr_split_22k-part1-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,366 | 1 | 25995 | 是 |
| phash--ocr_split_22k-part0-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,784 | 1 | 25996 | 是 |
| phash--ocr_split_22k-part1-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,287 | 1 | 25997 | 是 |
| phash--ocr_split_22k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,150 | 1 | 25998 | 是 |
| phash--ocr_split_22k-part0-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,096 | 1 | 25999 | 是 |
| phash--ocr_split_22k-part0-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,370 | 1 | 26000 | 是 |
| phash--ocr_split_22k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,112 | 1 | 26002 | 是 |
| phash--ocr_split_22k-part1-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,571 | 1 | 26003 | 是 |
| phash--ocr_split_22k-part2-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,301 | 1 | 26004 | 是 |
| pathvqa_75k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,405 | 1 | 26005 | 是 |
| phash--ocr_split_22k-part1-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,836 | 1 | 26006 | 是 |
| phash--ocr_split_22k-part3-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,318 | 1 | 26007 | 是 |
| phash--ocr_split_22k-part3-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,258 | 1 | 26008 | 是 |
| phash--ocr_split_22k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,007 | 1 | 26009 | 是 |
| phash--ocr_split_22k-part4-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,223 | 1 | 26010 | 是 |
| phash--ocr_split_22k-part2-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,381 | 1 | 26011 | 是 |
| pixmo-cap_94k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 59,138 | 2 | 26012, 26017 | 否 |
| pixmo-cap_326k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage1p5 | image | ruipul | 216,444 | 5 | 26013-26015, 26018, 26033 | 否 |
| pixmo-docs_123k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 123,053 | 3 | 26016, 26019, 26021 | 否 |
| phash--ocr_split_22k-part4-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,151 | 1 | 26020 | 是 |
| pixmo-docs_128k-part0-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 15,218 | 1 | 26022 | 是 |
| pixmo-docs_128k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 79,378 | 2 | 26023, 26025 | 否 |
| pixmo-docs_128k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 13,605 | 1 | 26024 | 是 |
| pixmo-docs_128k-part1-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 15,950 | 1 | 26026 | 是 |
| phash--ocr_split_22k-part2-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,567 | 1 | 26027 | 是 |
| phash--ocr_split_22k-part2-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,849 | 1 | 26028 | 是 |
| pixmo-docs_128k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 19,532 | 1 | 26029 | 是 |
| pixmo-docs_128k-part1-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 16,533 | 1 | 26030 | 是 |
| pixmo-docs_128k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 80,301 | 2 | 26031, 26046 | 否 |
| phash--ocr_split_22k-part3-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,542 | 1 | 26032 | 是 |
| phash--ocr_split_22k-part3-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,839 | 1 | 26034 | 是 |
| pixmo-docs_128k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 19,463 | 1 | 26035 | 是 |
| phash--ocr_split_22k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,095 | 1 | 26036 | 是 |
| pixmo-docs_128k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 79,964 | 3 | 26037, 26039, 26054 | 否 |
| phash--ocr_split_22k-part4-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,501 | 1 | 26038 | 是 |
| pixmo-docs_128k-part3-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 15,913 | 1 | 26040 | 是 |
| phash--ocr_split_22k-part4-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,689 | 1 | 26041 | 是 |
| pixmo-docs_128k-part3-document_parsing_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 16,593 | 1 | 26042 | 是 |
| pixmo-docs_128k-part0-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 15,712 | 1 | 26043 | 是 |
| pixmo-docs_128k-part2-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 15,926 | 1 | 26044 | 是 |
| pixmo-docs_128k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 79,705 | 3 | 26045, 26050-26051 | 否 |
| plotqa_130k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 125,119 | 3 | 26047, 26053, 26055 | 否 |
| pixmo-docs_128k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 80,009 | 3 | 26048, 26052, 26092 | 否 |
| pixmo-docs_128k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 19,364 | 1 | 26049 | 是 |
| pixmo-docs_128k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 19,428 | 1 | 26056 | 是 |
| qvq-r1_184k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 172,938 | 4 | 26057-26058, 26060, 26073 | 否 |
| pixmo-docs_128k-part4-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 16,437 | 1 | 26059 | 是 |
| pixmo-docs_128k-part4-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 15,817 | 1 | 26061 | 是 |
| rects_12k-part0-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,068 | 1 | 26062 | 是 |
| recall_nocaption_324k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 147,405 | 3 | 26063, 26066, 26081 | 否 |
| rects_12k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 476 | 1 | 26064 | 是 |
| pixmo-docs_128k-part2-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 16,616 | 1 | 26065 | 是 |
| rects_12k-part0-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,185 | 1 | 26067 | 是 |
| rects_12k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,306 | 1 | 26068 | 是 |
| rects_12k-part1-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,341 | 1 | 26069 | 是 |
| rects_12k-part1-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,315 | 1 | 26070 | 是 |
| rects_12k-part0-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,230 | 1 | 26071 | 是 |
| rects_12k-part1-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 461 | 1 | 26072 | 是 |
| rects_12k-part0-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 432 | 1 | 26074 | 是 |
| rects_12k-part2-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,282 | 1 | 26075 | 是 |
| rects_12k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,278 | 1 | 26076 | 是 |
| r1_90k_instruct_93k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 81,880 | 2 | 26077, 26083 | 否 |
| rects_12k-part2-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 998 | 1 | 26078 | 是 |
| rects_12k-part2-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 459 | 1 | 26079 | 是 |
| raven_3k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,022 | 1 | 26080 | 是 |
| rects_12k-part2-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,303 | 1 | 26082 | 是 |
| rects_12k-part1-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,029 | 1 | 26084 | 是 |
| rects_12k-part3-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,046 | 1 | 26085 | 是 |
| rects_12k-part3-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,332 | 1 | 26086 | 是 |
| rects_12k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,270 | 1 | 26087 | 是 |
| rects_21k | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 11,251 | 1 | 26088 | 是 |
| rects_12k-part4-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,327 | 1 | 26089 | 是 |
| rendered_11k | OCR |  |  | 有限模板池 | 有限模板池 |  |  |  |  | OCR | valley_stage2 | image | ruipul | 9,700 | 1 | 26090 | 是 |
| rects_12k-part3-caption | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,304 | 1 | 26091 | 是 |
| redstar-geo-r1_11k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,784 | 1 | 26093 | 是 |
| rendered_9k-part2-text_recognition_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,754 | 1 | 26094 | 是 |
| rects_12k-part3-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 471 | 1 | 26095 | 是 |
| rects_12k-part4-text_grounding_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,085 | 1 | 26096 | 是 |
| rendered_9k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,786 | 1 | 26097 | 是 |
| rendered_9k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,780 | 1 | 26098 | 是 |
| rects_12k-part4-text_recognition_en | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,346 | 1 | 26099 | 是 |
| rendered_9k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,725 | 1 | 26100 | 是 |
| rendered_9k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,744 | 1 | 26101 | 是 |
| rendered_9k-part4-text_recognition_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,728 | 1 | 26102 | 是 |
| rects_12k-part4-text_spotting_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 493 | 1 | 26103 | 是 |
| rects_12k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,311 | 1 | 26104 | 是 |
| screen2words_15k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,615 | 1 | 26105 | 是 |
| robut_78k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 45,746 | 1 | 26106 | 是 |
| rendered_9k-part3-text_recognition_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,764 | 1 | 26107 | 是 |
| rendered_9k-part0-text_recognition_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,750 | 1 | 26108 | 是 |
| science-r1_9k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 4,295 | 1 | 26109 | 是 |
| rendered_9k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,776 | 1 | 26110 | 是 |
| screen2words_15k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,144 | 1 | 26111 | 是 |
| screenqa_174k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 59,394 | 2 | 26112, 26131 | 否 |
| screen2words_15k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,607 | 1 | 26113 | 是 |
| screen2words_15k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,344 | 1 | 26114 | 是 |
| screen2words_15k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,312 | 1 | 26115 | 是 |
| screenqa_32k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,685 | 2 | 26116, 26134 | 否 |
| screenqa_32k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,722 | 2 | 26117, 26119 | 否 |
| rendered_9k-part1-text_recognition_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,756 | 1 | 26118 | 是 |
| screenqa_32k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,671 | 1 | 26120 | 是 |
| screenqa_32k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,094 | 1 | 26121 | 是 |
| screenqa_32k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,695 | 2 | 26122, 26125 | 否 |
| screen2words_15k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,357 | 1 | 26123 | 是 |
| screen2words_15k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,656 | 1 | 26124 | 是 |
| screen2words_15k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,620 | 1 | 26126 | 是 |
| screen2words_15k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,392 | 1 | 26127 | 是 |
| screenqa_32k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,111 | 1 | 26128 | 是 |
| screen2words_15k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,357 | 1 | 26129 | 是 |
| screenqa_32k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,511 | 1 | 26130 | 是 |
| screenqa_32k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,133 | 1 | 26132 | 是 |
| sharegpt4o_302k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage1p5 | image | ruipul | 156,556 | 4 | 26133, 26139, 26142, 26145 | 否 |
| screenqa_32k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,699 | 2 | 26135-26136 | 是 |
| sherlock_0k | Grounding |  |  | 自由问题 |  |  |  |  |  | Referring Expression Grounding | valley_stage2 | image | ruipul | 40 | 1 | 26137 | 是 |
| sharegpt4o_56k | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 31,965 | 1 | 26138 | 是 |
| sketchyvqa_0k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 19 | 1 | 26140 | 是 |
| sherlock_46k | Grounding |  |  | 自由问题 |  |  |  |  |  | Referring Expression Grounding | valley_stage1p5 | image | ruipul | 23,669 | 1 | 26141 | 是 |
| screenqa_32k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,070 | 1 | 26143 | 是 |
| spark | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,776 | 1 | 26144 | 是 |
| sroie_28k | OCR |  |  | 固定 prompt | 固定 prompt |  |  |  |  | OCR | valley_stage2 | image | ruipul | 8,352 | 1 | 26146 | 是 |
| spot_the_diff | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 7,232 | 1 | 26147 | 是 |
| sroie_4k-part1-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 283 | 1 | 26148 | 是 |
| spatialsense | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 10,436 | 1 | 26149 | 是 |
| stvqa_23k-part0-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,049 | 1 | 26150 | 是 |
| sroie_4k-part4-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 277 | 1 | 26151 | 是 |
| sroie_4k-part2-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 272 | 1 | 26152 | 是 |
| stvqa_23k-part0-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,706 | 1 | 26153 | 是 |
| stvqa_23k-part1-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,480 | 1 | 26154 | 是 |
| stvqa_23k-part0-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,379 | 1 | 26155 | 是 |
| stvqa_23k-part1-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,803 | 1 | 26156 | 是 |
| stvqa_23k-part2-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,579 | 1 | 26157 | 是 |
| stvqa_23k-part0-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,817 | 1 | 26158 | 是 |
| stvqa_23k-part1-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,572 | 1 | 26159 | 是 |
| stvqa_23k-part0-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,074 | 1 | 26160 | 是 |
| stvqa_23k-part2-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,451 | 1 | 26161 | 是 |
| stvqa_23k-part1-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,997 | 1 | 26162 | 是 |
| stvqa_23k-part2-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,647 | 1 | 26163 | 是 |
| stvqa_23k-part2-text_spotting_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,864 | 1 | 26164 | 是 |
| sroie_4k-part3-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 286 | 1 | 26165 | 是 |
| sroie_4k-part0-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 286 | 1 | 26166 | 是 |
| stvqa_23k-part3-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,544 | 1 | 26167 | 是 |
| stvqa_23k-part3-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,420 | 1 | 26168 | 是 |
| stvqa_23k-part1-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,670 | 1 | 26169 | 是 |
| stvqa_23k-part3-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,989 | 1 | 26170 | 是 |
| stvqa_23k-part3-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,638 | 1 | 26171 | 是 |
| stvqa_23k-part2-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,028 | 1 | 26172 | 是 |
| stvqa_23k-part3-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,851 | 1 | 26173 | 是 |
| stvqa_23k-part4-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,466 | 1 | 26174 | 是 |
| stvqa_23k-part4-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,407 | 1 | 26175 | 是 |
| stvqa_23k-part4-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,901 | 1 | 26176 | 是 |
| stvqa_23k-part4-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,799 | 1 | 26177 | 是 |
| stvqa_23k-part4-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,562 | 1 | 26178 | 是 |
| svit_1M | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 845,647 | 17 | 26179-26182, 26184-26188, 26190-26197 | 否 |
| sujet_finance | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 9,785 | 1 | 26183 | 是 |
| stvqa_31k | OCR |  |  | 自由问题 |  |  |  |  |  | OCR | valley_stage2 | image | ruipul | 29,874 | 1 | 26189 | 是 |
| synthdog_1M-part0-reinse | OCR |  |  | 有限模板池 | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 225,244 | 6 | 26198, 26200-26203, 26206 | 否 |
| svit_47k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 33,670 | 1 | 26199 | 是 |
| synthdog_1M-part1-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 224,542 | 6 | 26204, 26207, 26209-26210, 26212-26213 | 否 |
| synthdog_1M-part2-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 225,649 | 6 | 26205, 26208, 26211, 26214-26215, 26221 | 否 |
| synthdog_1M-part3-reinse | OCR |  |  | 有限模板池 | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 225,080 | 6 | 26216-26220, 26224 | 否 |
| synthdog_1M-part4-reinse | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 225,151 | 6 | 26222-26223, 26225, 26227-26228, 26232 | 否 |
| tabmwp_35k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 24,411 | 1 | 26226 | 是 |
| tal_interleave_filter | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 73,073 | 2 | 26229-26230 | 是 |
| tallyqa_134k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 56,483 | 2 | 26231, 26234 | 否 |
| tallyqa_158k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 65,369 | 2 | 26233, 26236 | 否 |
| text_mathqa | 纯文本 |  |  | 自由问题 |  |  | text only |  |  | Text Instruct | valley_stage2 | text | ruipul | 78,549 | 2 | 26235, 26238 | 否 |
| text_numinamath_cot | 纯文本 |  |  | 自由问题 |  |  | text only |  |  | Text Instruct | valley_stage2 | text | ruipul | 724,285 | 15 | 26237, 26240, 26242-26254 | 否 |
| tatqa_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 653 | 1 | 26239 | 是 |
| text_mathstepdpo10k | 纯文本 |  |  | 自由问题 |  |  | text only |  |  | Text Instruct | valley_stage2 | text | ruipul | 9,827 | 1 | 26241 | 是 |
| textcaps_12k-part0-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,743 | 1 | 26255 | 是 |
| textcaps_12k-part0-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 700 | 1 | 26256 | 是 |
| textcaps_12k-part0-reinse | OCR |  |  |  | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,264 | 1 | 26257 | 是 |
| textcaps_12k-part0-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,233 | 1 | 26258 | 是 |
| text_theoremqa | 纯文本 |  |  | 自由问题 |  |  | text only |  |  | Text Instruct | valley_stage2 | text | ruipul | 782 | 1 | 26259 | 是 |
| textcaps_12k-part0-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,843 | 1 | 26260 | 是 |
| textcaps_12k-part1-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,202 | 1 | 26261 | 是 |
| textcaps_12k-part1-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,263 | 1 | 26262 | 是 |
| textcaps_12k-part0-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,144 | 1 | 26263 | 是 |
| textcaps_12k-part1-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,019 | 1 | 26264 | 是 |
| textcaps_12k-part0-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 931 | 1 | 26265 | 是 |
| textcaps_12k-part1-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,728 | 1 | 26266 | 是 |
| textcaps_12k-part1-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,852 | 1 | 26267 | 是 |
| textcaps_12k-part1-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 995 | 1 | 26268 | 是 |
| textcaps_12k-part1-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,310 | 1 | 26269 | 是 |
| textcaps_12k-part2-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,260 | 1 | 26270 | 是 |
| textcaps_12k-part2-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,689 | 1 | 26271 | 是 |
| textcaps_12k-part2-reinse | OCR |  |  |  | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,205 | 1 | 26272 | 是 |
| textcaps_12k-part2-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,977 | 1 | 26273 | 是 |
| textcaps_12k-part2-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,007 | 1 | 26274 | 是 |
| textcaps_12k-part2-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,313 | 1 | 26275 | 是 |
| textcaps_12k-part2-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,850 | 1 | 26276 | 是 |
| textcaps_12k-part3-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,028 | 1 | 26277 | 是 |
| textcaps_12k-part3-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,902 | 1 | 26278 | 是 |
| textcaps_12k-part3-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,285 | 1 | 26279 | 是 |
| textcaps_12k-part3-VQA_with_position_en | OCR |  |  |  | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,785 | 1 | 26280 | 是 |
| textcaps_12k-part3-reinse | OCR |  |  |  | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,227 | 1 | 26281 | 是 |
| textcaps_12k-part3-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,332 | 1 | 26282 | 是 |
| textcaps_12k-part4-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,750 | 1 | 26283 | 是 |
| textcaps_12k-part4-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,293 | 1 | 26284 | 是 |
| textcaps_12k-part4-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,067 | 1 | 26285 | 是 |
| textcaps_12k-part3-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,013 | 1 | 26286 | 是 |
| textcaps_8k | Caption |  |  | 固定 prompt |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 8,008 | 1 | 26287 | 是 |
| textcaps_12k-part4-reinse | OCR |  |  |  | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,262 | 1 | 26288 | 是 |
| textcaps_12k-part4-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,363 | 1 | 26289 | 是 |
| textcaps_12k-part4-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,897 | 1 | 26290 | 是 |
| textvqa_8k-part0-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 623 | 1 | 26291 | 是 |
| textvqa_8k-part0-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 241 | 1 | 26292 | 是 |
| textocr_gpt4v_0k | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 286 | 1 | 26293 | 是 |
| textcaps_12k-part4-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,003 | 1 | 26294 | 是 |
| textvqa_6k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,821 | 1 | 26295 | 是 |
| textvqa_8k-part0-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 822 | 1 | 26296 | 是 |
| textvqa_8k-part0-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 702 | 1 | 26297 | 是 |
| textvqa_8k-part0-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 302 | 1 | 26298 | 是 |
| textvqa_8k-part0-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 819 | 1 | 26299 | 是 |
| textvqa_8k-part1-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 819 | 1 | 26300 | 是 |
| textvqa_8k-part1-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 914 | 1 | 26301 | 是 |
| textvqa_8k-part0-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 856 | 1 | 26302 | 是 |
| textvqa_8k-part1-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 941 | 1 | 26303 | 是 |
| textvqa_8k-part2-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 644 | 1 | 26304 | 是 |
| textvqa_8k-part1-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 674 | 1 | 26305 | 是 |
| textvqa_8k-part1-text_spotting_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 360 | 1 | 26306 | 是 |
| textvqa_8k-part2-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 693 | 1 | 26307 | 是 |
| textvqa_8k-part1-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 894 | 1 | 26308 | 是 |
| textvqa_8k-part1-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 738 | 1 | 26309 | 是 |
| textvqa_8k-part2-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 877 | 1 | 26310 | 是 |
| textvqa_8k-part2-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 897 | 1 | 26311 | 是 |
| textvqa_8k-part2-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 846 | 1 | 26312 | 是 |
| textvqa_8k-part2-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 786 | 1 | 26313 | 是 |
| textvqa_8k-part3-VQA_with_position_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 625 | 1 | 26314 | 是 |
| textvqa_8k-part3-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 875 | 1 | 26315 | 是 |
| textvqa_8k-part2-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 357 | 1 | 26316 | 是 |
| textvqa_8k-part3-text_grounding_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 725 | 1 | 26317 | 是 |
| textvqa_8k-part3-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 911 | 1 | 26318 | 是 |
| textvqa_8k-part3-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 793 | 1 | 26319 | 是 |
| textvqa_8k-part3-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 344 | 1 | 26320 | 是 |
| textvqa_8k-part4-caption | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 916 | 1 | 26321 | 是 |
| textvqa_8k-part4-VQA_with_position_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 678 | 1 | 26322 | 是 |
| textvqa_8k-part4-full-page_OCR_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 835 | 1 | 26323 | 是 |
| textvqa_8k-part4-text_grounding_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 742 | 1 | 26324 | 是 |
| textvqa_8k-part4-text_spotting_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 371 | 1 | 26325 | 是 |
| tinychart_353k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 181,256 | 4 | 26326, 26329, 26332, 26340 | 否 |
| textvqa_8k-part4-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 914 | 1 | 26327 | 是 |
| textvqa_8k-part3-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 870 | 1 | 26328 | 是 |
| tqa_75k-part1-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,826 | 1 | 26330 | 是 |
| textvqa_8k-part4-text_recognition_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 962 | 1 | 26331 | 是 |
| tqa_75k-part0-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 8,866 | 1 | 26333 | 是 |
| tqa_75k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,980 | 2 | 26334-26335 | 是 |
| tqa_26k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 11,145 | 1 | 26336 | 是 |
| tqa_75k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,011 | 2 | 26337, 26343 | 否 |
| tqa_75k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,993 | 2 | 26338, 26341 | 否 |
| tqa_75k-part2-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,480 | 1 | 26339 | 是 |
| tqa_75k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 3,977 | 2 | 26342, 26344 | 否 |
| tqa_75k-part4-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 4,021 | 2 | 26345, 26348 | 否 |
| unichart_valley_stage2 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 554,035 | 12 | 26346-26347, 26349, 26351-26352, 26354-26358, 26361, 26364 | 否 |
| tqa_75k-part4-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,760 | 1 | 26350 | 是 |
| tqa_75k-part3-chart_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 10,619 | 1 | 26353 | 是 |
| unigeo_4k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 2,297 | 1 | 26359 | 是 |
| ureader_470k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 300,334 | 7 | 26360, 26362-26363, 26365, 26368, 26370, 26373 | 否 |
| ureader_741k-part0-document_parsing_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 54,193 | 2 | 26366, 26369 | 否 |
| ureader_741k-part0-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 31,560 | 2 | 26367, 26374 | 否 |
| ureader_741k-part0-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 47,100 | 1 | 26371 | 是 |
| ureader_741k-part1-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 55,523 | 2 | 26372, 26377 | 否 |
| ureader_741k-part1-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 57,209 | 2 | 26375-26376 | 是 |
| ureader_741k-part2-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 55,710 | 2 | 26378, 26381 | 否 |
| ureader_741k-part1-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 31,285 | 2 | 26379, 26410 | 否 |
| ureader_741k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 57,166 | 2 | 26380, 26382 | 否 |
| ureader_741k-part2-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 31,311 | 2 | 26383, 26385 | 否 |
| ureader_741k-part3-document_parsing_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 55,826 | 2 | 26384, 26398 | 否 |
| ureader_741k-part3-reinse | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 31,223 | 2 | 26386, 26416 | 否 |
| ureader_741k-part4-document_parsing_en | OCR |  |  | 自由内容 + 固定输出格式 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 55,848 | 2 | 26387, 26403 | 否 |
| ureader_741k-part3-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 57,209 | 2 | 26388, 26400 | 否 |
| v4_50K_12k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 10,082 | 1 | 26389 | 是 |
| ureader_741k-part4-reinse | OCR |  |  | 有限模板池 | 有限模板池 |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 31,627 | 2 | 26390, 26412 | 否 |
| v4_50K_212k | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 208,848 | 5 | 26391, 26394, 26414, 26421, 26429 | 否 |
| ureader_741k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 57,413 | 2 | 26392, 26418 | 否 |
| vg_194k | Grounding |  |  | 自由问题 |  |  |  |  |  | Referring Expression Grounding | valley_stage1p5 | image | ruipul | 140,491 | 3 | 26393, 26399, 26427 | 否 |
| viquae_3k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 2,289 | 1 | 26395 | 是 |
| visdial_112k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 112,165 | 3 | 26396, 26428, 26434 | 否 |
| vg_54k | Grounding |  |  | 自由问题 |  |  |  |  |  | Referring Expression Grounding | valley_stage2 | image | ruipul | 40,187 | 1 | 26397 | 是 |
| visdial_3k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 3,300 | 1 | 26401 | 是 |
| vision_flan_769k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 423,223 | 9 | 26402, 26404, 26407-26409, 26411, 26419, 26423, 26437 | 否 |
| vision_flan_260k | VQA |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 149,165 | 3 | 26405-26406, 26422 | 否 |
| vistext_20k-part0-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,963 | 1 | 26413 | 是 |
| vistext_20k-part0-chart_parsing_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,980 | 1 | 26415 | 是 |
| vistext_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 12 | 1 | 26417 | 是 |
| vistext_20k-part1-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,007 | 1 | 26420 | 是 |
| vistext_20k-part2-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,951 | 1 | 26424 | 是 |
| vistext_20k-part1-chart_parsing_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,521 | 1 | 26425 | 是 |
| vistext_20k-part3-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,093 | 1 | 26426 | 是 |
| vistext_20k-part2-chart_parsing_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,456 | 1 | 26430 | 是 |
| vistext_20k-part4-chart_parsing_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,524 | 1 | 26431 | 是 |
| visualmrc_2k-part0-document_parsing_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 383 | 1 | 26432 | 是 |
| vistext_20k-part3-chart_parsing_en | OCR |  |  |  | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,520 | 1 | 26433 | 是 |
| visual7w_22k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 16,420 | 1 | 26435 | 是 |
| visualmrc_2k-part1-document_parsing_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 342 | 1 | 26436 | 是 |
| visualmrc_2k-part1-full-page_OCR_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 233 | 1 | 26438 | 是 |
| visualmrc_2k-part0-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,290 | 2 | 26439, 26462 | 否 |
| visualmrc_2k-part1-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,405 | 2 | 26440-26441 | 是 |
| visualmrc_2k-part2-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,333 | 2 | 26442, 26452 | 否 |
| vistext_20k-part4-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 2,076 | 1 | 26443 | 是 |
| visualmrc_2k-part4-document_parsing_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 377 | 1 | 26444 | 是 |
| visualmrc_2k-part3-full-page_OCR_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 233 | 1 | 26445 | 是 |
| visual7w_58k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 39,296 | 1 | 26446 | 是 |
| visualmrc_2k-part4-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,480 | 2 | 26447, 26473 | 否 |
| vqaonbd | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 31,795 | 1 | 26448 | 是 |
| visualmrc_2k-part4-full-page_OCR_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 249 | 1 | 26449 | 是 |
| visualmrc_2k-part0-full-page_OCR_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 308 | 1 | 26450 | 是 |
| vsr_2k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 1,808 | 1 | 26451 | 是 |
| vqarad_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 240 | 1 | 26453 | 是 |
| vqarad_2k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 1,937 | 1 | 26454 | 是 |
| websight_181k | 纯文本 |  |  | 有限模板池 | 有限模板池 |  |  |  |  | Code | valley_stage2 | image | ruipul | 181,440 | 4 | 26455, 26458, 26460, 26470 | 否 |
| websight_656k-part0-full-page_OCR_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 123,283 | 3 | 26456, 26461, 26463 | 否 |
| vsr_3k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 1,986 | 1 | 26457 | 是 |
| visualmrc_2k-part2-document_parsing_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 329 | 1 | 26459 | 是 |
| visualmrc_2k-part2-full-page_OCR_en | OCR |  |  |  | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 222 | 1 | 26464 | 是 |
| websight_656k-part0-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 119,615 | 3 | 26465, 26467, 26481 | 否 |
| vizwiz_29k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 14,367 | 1 | 26466 | 是 |
| websight_656k-part1-full-page_OCR_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 125,864 | 3 | 26468-26469, 26472 | 否 |
| visualmrc_2k-part3-document_parsing_en | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 362 | 1 | 26471 | 是 |
| websight_656k-part1-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 126,059 | 3 | 26474, 26478-26479 | 否 |
| vizwiz_9k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 5,789 | 1 | 26475 | 是 |
| websight_656k-part2-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 125,762 | 3 | 26476, 26484, 26491 | 否 |
| vqasynth_12k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 12,663 | 1 | 26477 | 是 |
| visualmrc_2k-part3-reinse | OCR |  |  |  |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 1,425 | 1 | 26480 | 是 |
| websight_656k-part2-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 125,916 | 3 | 26482-26483, 26485 | 否 |
| websight_656k-part3-full-page_OCR_en | OCR |  |  | 固定 prompt | 固定 prompt |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 125,108 | 3 | 26486, 26492-26493 | 否 |
| websight_656k-part3-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 125,141 | 3 | 26487-26488, 26490 | 否 |
| websight_656k-part4-full-page_OCR_en | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 125,483 | 3 | 26489, 26495, 26497 | 否 |
| websight_656k-part4-web_parsing | OCR |  |  | 自由问题 |  |  |  | OCRBench |  | OCRBench Task Fit Relabel | valley_stage1p5 | image | ruipul | 125,528 | 3 | 26494, 26496, 26506 | 否 |
| wikipedia_2m_1M | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 1,221,992 | 25 | 26498-26503, 26505, 26507-26523, 26526 | 否 |
| wikipedia_2m_0k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 300 | 1 | 26504 | 是 |
| wildvision | Caption |  |  | 自由问题 |  |  |  |  |  | Image Captioning | valley_stage2 | image | ruipul | 308 | 1 | 26524 | 是 |
| wit_15k | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 2,363 | 1 | 26525 | 是 |
| wit_1M | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage1p5 | image | ruipul | 532,972 | 11 | 26527-26534, 26536-26538 | 否 |
| wordart | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | OCR | valley_stage2 | image | ruipul | 4,786 | 1 | 26535 | 是 |
| yesbut | VQA |  |  | 自由问题 |  |  |  |  |  | Visual QA | valley_stage2 | image | ruipul | 2,348 | 1 | 26539 | 是 |
| omni3d_category_grounding_uvd_repaired_20261012 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 130,656 | 2 | 26540-26541 | 是 |
| av_special-av_stop_behavior_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_2@4 | VQA |  | 自动驾驶 | 模板（含近义改写） | 模板（含近义改写） | thinking |  | AV Special Stop Behavior（内部，同源训练集） |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 157 | 1 | 26542 | 是 |
| tl_distill_yt_cctv_warehouse_20250724-reformat_kimi_judge_best_thres_5 | Caption |  | 智慧城市 / 仓储监控 | 固定 prompt |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 309 | 1 | 26543 | 是 |
| egohoi_annotation_v0_no_reasoning | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 57,568 | 1 | 26544 | 是 |
| understanding_av_20251119_kimi_judge_best_thres_5 | VQA |  | 自动驾驶 | 固定 prompt | 固定 prompt | thinking |  |  |  | Video QA | kimi_distill_posttrain_judged | video | xuali | 10,651 | 1 | 26545 | 是 |
| tl_distill_youcook2_20250716_5min-reformat_kimi_judge_best_thres_5 | Caption |  |  | 固定 prompt |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 575 | 1 | 26546 | 是 |
| reasoning_av_20251119_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_judge_best_thres_5 | 视觉推理 |  | 自动驾驶 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 11,923 | 1 | 26547 | 是 |
| coohom_mmsi_vid_train_v1_20260805_kimi_2@4 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  | MMSI-Bench |  | Video QA | kimi_distill_posttrain_verifiable | image | xuali | 31,341 | 2 | 26548-26549 | 是 |
| mmsi_inhouse_v0_arkitscenes_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | MMSI-Bench |  | Video QA | kimi_distill_posttrain_verifiable | image | xuali | 94,021 | 4 | 26550-26553 | 是 |
| rft_0729_holoAssist_mcq_20250309-reformat_kimi_2@4 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 583 | 1 | 26554 | 是 |
| rft_0729_robovqa_mcq_20250309-reformat_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 933 | 1 | 26555 | 是 |
| reason1rft_bridgev2_mcq_20250309-reformat_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 187 | 1 | 26556 | 是 |
| rft_20250512_holoAssist_mcq_20250309-reformat_kimi_2@4 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 996 | 1 | 26557 | 是 |
| embodied_r1_fsd_merged_kimi_judge_best_thres_5 | VQA |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_judged | image | xuali | 24,323 | 1 | 26558 | 是 |
| vitra_action_understanding_20260812_egoexo4d_kimi_judge_best_thres_5 | VQA |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Visual Instruction Tuning | kimi_distill_posttrain_judged | image | xuali | 17,978 | 1 | 26559 | 是 |
| tl_distill_activitynet_20250630_thres_2-reformat_kimi_judge_best_thres_5 | Caption |  |  | 固定 prompt |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 17,399 | 1 | 26560 | 是 |
| rft_0729_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_2@4 | 视觉推理 |  | 自动驾驶 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 402 | 1 | 26561 | 是 |
| av_object_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | 视觉推理 |  | 自动驾驶 | 自由问题 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 9,513 | 1 | 26562 | 是 |
| FoundationMotion_spatial_v0_kimi_2@4 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 2,590 | 1 | 26563 | 是 |
| understanding-copaHop2PerSeg_20250219_1280x720_10fps_thres_2-reformat_kimi_judge_best_thres_5 | Caption |  |  | 固定 prompt |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 8,659 | 1 | 26564 | 是 |
| av_caption-human_annotated_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | Caption |  | 自动驾驶 | 模板（含近义改写） |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 9,481 | 1 | 26565 | 是 |
| reasoning_libero_20251119_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 固定 prompt | 固定 prompt | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 8,526 | 1 | 26566 | 是 |
| rft_20250512_common_sense_hard_20250313_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 2,400 | 1 | 26567 | 是 |
| spatialmqa_kimi_2@4 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 4,108 | 1 | 26568 | 是 |
| reason1rft_common_sense_av_20250725_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_2@4 | 视觉推理 |  | 自动驾驶 | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 5,048 | 1 | 26569 | 是 |
| av_caption-reason1_sft_20260128_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | Caption |  | 自动驾驶 | 模板（含近义改写） |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 11,241 | 1 | 26570 | 是 |
| describe-anything_kimi_judge_best_thres_5 | Caption |  |  | 固定 prompt |  | thinking |  |  |  | Image Captioning | kimi_distill_posttrain_judged | image | xuali | 132,999 | 2 | 26571-26572 | 是 |
| rft_20250512_common_sense_normal_20250313_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 3,913 | 1 | 26573 | 是 |
| rft_20250512_libero_20250316_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 固定 prompt | 固定 prompt | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 26,514 | 1 | 26574 | 是 |
| mindcube_train_20260730_kimi_2@4 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 7,877 | 1 | 26575 | 是 |
| hue_human_pbench_v2_full_20260414_kimi_2@4 | VQA | 生成视频评测（PBench / HUE） |  | 自由内容 + 固定输出格式 |  | thinking |  | 其他 benchmark |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 4,978 | 1 | 26576 | 是 |
| allangles_viewspatial_final_20261003_v1_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | All-Angles / ViewSpatial |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 54,946 | 3 | 26577-26579 | 是 |
| rft_0729_agibot_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 449 | 1 | 26580 | 是 |
| rft_20250512_av_meta_actions_mcq_20250309_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_2@4 | 视觉推理 |  | 自动驾驶 | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 832 | 1 | 26581 | 是 |
| coco_depth_kimi_2@4 | VQA |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 88,994 | 1 | 26582 | 是 |
| av_caption_golden_v52_v0 | Caption |  | 自动驾驶 |  |  |  |  |  |  | Video Captioning | reasoner_capabilities | video | xuali | 47,815 | 1 | 26583 | 是 |
| av_caption_cot_v0 | 视觉推理 |  | 自动驾驶 |  | 固定 prompt |  |  |  |  | Video Reasoning | reasoner_capabilities | video | xuali | 93,874 | 2 | 26584-26585 | 是 |
| rft_20250512_agibot_mcq_20250309_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 755 | 1 | 26586 | 是 |
| erqa_data_factory_mcq_trajectory_20261005_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | ERQA |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 22,997 | 1 | 26587 | 是 |
| coohom_mmsi_train_v2_20260820_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | MMSI-Bench |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 64,031 | 3 | 26588-26590 | 是 |
| av_action_20250929_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_judge_best_thres_5 | 视觉推理 |  | 自动驾驶 | 自由问题 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 9,417 | 1 | 26591 | 是 |
| reasoning_common_sense_20251119_distill_qwen3p5_direct_v0_kimi_judge_best_thres_5 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 55,885 | 1 | 26592 | 是 |
| reasoning_video_critique_20250602-reformat_kimi_2@4 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 102,223 | 3 | 26593-26595 | 是 |
| reasoning_aot_highquality_20251119-reformat_kimi_2@4 | 视觉推理 |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 549 | 1 | 26596 | 是 |
| reasoning_puzzle_20251119_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | image | xuali | 11,660 | 1 | 26597 | 是 |
| rft_20250512_aot_howto_20250310_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 11,172 | 1 | 26598 | 是 |
| reasoning_agibot_20251119_distill_qwen3p5_direct_v0_kimi_judge_best_thres_5 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 18,048 | 1 | 26599 | 是 |
| perception_test_mcq_20250828_kimi_2@4 | VQA |  |  | 有限模板池 | 有限模板池 | thinking |  | PerceptionTest |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 6,675 | 1 | 26600 | 是 |
| reasoning_holoAssist_20251119-reformat_kimi_judge_best_thres_5 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 124,320 | 2 | 26601-26602 | 是 |
| erqa_data_factory_mcq_multiview_20261005_kimi_2@4 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  | ERQA |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 17,823 | 1 | 26603 | 是 |
| reasoning_bridgev2_20251119-reformat_kimi_judge_best_thres_5 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 124,946 | 2 | 26604-26605 | 是 |
| roboreward_dataset_v0_kimi_2@4 | VQA |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 27,541 | 1 | 26606 | 是 |
| av_special-av_collision_20260126_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260804_v2_kimi_2@4 | VQA |  | 自动驾驶 | 模板（含近义改写） | 模板（含近义改写） | thinking |  | AV Special Collision（内部，同源训练集） |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 27,041 | 1 | 26607 | 是 |
| erqa_data_factory_mcq_state_20261005_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | ERQA |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 18,502 | 1 | 26608 | 是 |
| tl_distill_2dvlm_20250627-reformat_kimi_judge_best_thres_5 | Caption |  |  | 固定 prompt |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 32,106 | 1 | 26609 | 是 |
| qwen3rft_common_sense_robovqa_20250725-reformat_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 6,427 | 1 | 26610 | 是 |
| rft_20250512_common_sense_easy_20250313_distill_qwen3p5_rej_v0_remove_suffix_kimi_2@4 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 5,193 | 1 | 26611 | 是 |
| ipt_answeronly_train_20260731_kimi_2@4 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 38,298 | 2 | 26612-26613 | 是 |
| erqa_qwen_prompts_collision_fixed_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | ERQA |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 122,756 | 3 | 26614-26616 | 是 |
| inflevel_lab_20250829_kimi_2@4 | VQA |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 8,864 | 1 | 26617 | 是 |
| physical_plausibility-videophy2_train_20251217_1280x720_10fps_kimi_2@4 | VQA | 生成视频物理合理性评判 |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 968 | 1 | 26618 | 是 |
| xvr_train_20260729_kimi_2@4 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_verifiable | image | xuali | 79,249 | 6 | 26619-26624 | 是 |
| rft_20250512_robovqa_mcq_20250309-reformat_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 1,769 | 1 | 26625 | 是 |
| clevrer_20250923_kimi_2@4 | VQA |  |  | 自由问题 |  | thinking |  |  |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 125,495 | 2 | 26626-26627 | 是 |
| rft_20250512_bridgev2_mcq_20250309-reformat_kimi_2@4 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 1,076 | 1 | 26628 | 是 |
| tailgating-courtyard20251216_576x320_4fps_kimi_2@4 | VQA |  |  | 固定 prompt | 固定 prompt | thinking |  | Tailgating（内部） |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 455 | 1 | 26629 | 是 |
| hue_human_pbench_v2_t2v_full_20260414_kimi_2@4 | VQA | 生成视频评测（PBench / HUE） |  | 自由内容 + 固定输出格式 |  | thinking |  | 其他 benchmark |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 5,813 | 1 | 26630 | 是 |
| ITScollision-batch_123_20251217_kimi_2@4 | VQA |  |  | 固定 prompt | 固定 prompt | thinking |  | ITScollision（内部） |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 2,762 | 1 | 26631 | 是 |
| forensicrepair_extended_natural3p_sys2usr_singleturn_20000_20260817_v1_kimi_judge_best_thres_5 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video QA | kimi_distill_posttrain_judged | video | xuali | 19,239 | 1 | 26632 | 是 |
| star_20250923_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video QA | kimi_distill_posttrain_verifiable | video | xuali | 36,344 | 1 | 26633 | 是 |
| tl_distill_plm_sav_20250714_5min-reformat_kimi_judge_best_thres_5 | Caption |  |  | 固定 prompt |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 33,736 | 1 | 26634 | 是 |
| vsi_inhouse_v2_kimi_2@4 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | VSI-Bench |  | Video QA | kimi_distill_posttrain_verifiable | interleaved | xuali | 24,420 | 1 | 26635 | 是 |
| tl_distill_2dvlm_20251121-reformat_kimi_judge_best_thres_5 | Caption |  |  | 固定 prompt |  | thinking |  |  |  | Video Captioning | kimi_distill_posttrain_judged | video | xuali | 42,389 | 1 | 26636 | 是 |
| EgoHOI_Annotation_v0_kimi_judge_best_thres_5 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 49,558 | 1 | 26637 | 是 |
| av_cot_meta_action_20251111_1280x720_10fps_natural_terms_20260708_v2_rinse_qwen3p6_av11_full_natural3p_cleanprompt_20260803_v1_kimi_judge_best_thres_5 | 视觉推理 |  | 自动驾驶 | 自由问题 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 109,710 | 2 | 26638-26639 | 是 |
| understanding_common_sense_20251119_filtered_kimi_judge_best_thres_5 | VQA |  |  | 自由问题 |  | thinking |  |  |  | Video QA | kimi_distill_posttrain_judged | video | xuali | 77,017 | 1 | 26640 | 是 |
| language_table_20250902_thres_2-reformat_kimi_judge_best_thres_5 | VQA |  | 机器人 / 具身 | 固定 prompt | 固定 prompt | thinking |  |  |  | Video QA | kimi_distill_posttrain_judged | video | xuali | 278,153 | 4 | 26641-26644 | 是 |
| reasoning_cosmos_hq_20251119_distill_qwen3p5_rej_v0_kimi_2@4 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_verifiable | video | xuali | 496,517 | 5 | 26645-26649 | 是 |
| vitra_action_understanding_20260812_cooking_kimi_judge_best_thres_5 | VQA |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Visual Instruction Tuning | kimi_distill_posttrain_judged | image | xuali | 257,442 | 6 | 26650-26655 | 是 |
| reasoning_robovqa_20251119-reformat_kimi_judge_best_thres_5 | 视觉推理 |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Video Reasoning | kimi_distill_posttrain_judged | video | xuali | 861,747 | 9 | 26656-26664 | 是 |
| vitra_action_understanding_20260812_other_kimi_judge_best_thres_5 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Visual Instruction Tuning | kimi_distill_posttrain_judged | image | xuali | 303,466 | 8 | 26665-26672 | 是 |
| nvpdftex_augmented_v3_augmented_v2_mixprompts_0611_kimi_thinking_20261012 | OCR |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 1 | 1 | 26673 | 是 |
| human_annotation_2_ocr_ground_aug_tables_mixprompts_v2_nmh5r_qa_reason_qwen_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 390 | 1 | 26674 | 是 |
| spot_the_diff_nmh5r_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 有限模板池 | 有限模板池 | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 402 | 1 | 26675 | 是 |
| hiertext_nmh5r_ocrqa_qwen_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 358 | 1 | 26676 | 是 |
| human_annotation_0_ocr_ground_aug_tables_mixprompts_v2_nmh5r_qa_reason_qwen_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 1,083 | 1 | 26677 | 是 |
| multi_page_ocr_qwen332_v3_clean_0611_kimi_thinking_20261012 | VQA |  |  | 自由问题 |  | thinking |  |  |  | Visual QA | kimi_distill_pretrain | image | sdharur | 1,943 | 1 | 26678 | 是 |
| geomverse_cot_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 1,602 | 1 | 26679 | 是 |
| identity_nosys_nano_v2_filtered_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 固定 prompt | 固定 prompt | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 2,049 | 1 | 26680 | 是 |
| azure_tables_aug_v2_mixprompts_fixed_nmh5r_qa_reason_qwen_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 2,618 | 1 | 26681 | 是 |
| tables_ocr_augmented_v1_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 3,351 | 1 | 26682 | 是 |
| tables_ocr_augmented_v3_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 3,351 | 1 | 26683 | 是 |
| its_hs3_hs2_qwen3_253b_sys1_responses_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 3,563 | 1 | 26684 | 是 |
| tables_ocr_augmented_v2_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 3,362 | 1 | 26685 | 是 |
| fintabnet_html_bbox_augmented_v2_mixprompts_nmh5r_qa_reason_qwen_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 4,920 | 1 | 26686 | 是 |
| plotqa_cot_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 16,137 | 1 | 26687 | 是 |
| reasoning_active_learning_max_token4096_extended_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 16,381 | 1 | 26688 | 是 |
| vendor_enterprise_vqa_h2_2024_turing_0611_kimi_thinking_20261012 | VQA |  |  | 自由问题 |  | thinking |  |  |  | Visual QA | kimi_distill_pretrain | image | sdharur | 17,829 | 2 | 26689-26690 | 是 |
| vendor_enterprise_vqa_h2_2024_invisible_0611_kimi_thinking_20261012 | VQA |  |  | 自由问题 |  | thinking |  |  |  | Visual QA | kimi_distill_pretrain | image | sdharur | 18,325 | 2 | 26691-26692 | 是 |
| infovqa_qwen_adlr_cot_v2_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 18,720 | 2 | 26693-26694 | 是 |
| visualwebinstruct_cot_v0_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 41,379 | 3 | 26695-26697 | 是 |
| nvpdftex_translated_it_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 38,870 | 3 | 26698-26700 | 是 |
| chartqa_qwen_adlr_cot_v2_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 有限模板池 | 有限模板池 | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 42,245 | 3 | 26701-26703 | 是 |
| vision_r1_llava_cot_nmh5r_legal_v1_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 55,642 | 4 | 26704-26707 | 是 |
| mulbbery_qwen_adlr_cot_legal_v2_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 77,687 | 5 | 26708-26712 | 是 |
| wildchat_qwen3_235b_30b_sys1_responses_identity_fixed_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 80,020 | 5 | 26713-26717 | 是 |
| metamathqa_ocr_en_cot_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 92,720 | 6 | 26718-26723 | 是 |
| ecd_reasoning_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 97,510 | 6 | 26724-26729 | 是 |
| metamathqa_en_cot_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 固定 prompt | 固定 prompt | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 98,833 | 7 | 26730-26736 | 是 |
| mulberry_sft_cot_nmh5_legal_v2_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由内容 + 固定输出格式 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 149,397 | 10 | 26737-26746 | 是 |
| reasoning_off_identity_fix_code_ocr_r1_0528_inst34k_all_15percent_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 138,131 | 9 | 26747-26755 | 是 |
| nvpdftex_translated_de_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 105,341 | 7 | 26756-26762 | 是 |
| nvpdftex_translated_es_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 153,954 | 10 | 26763-26772 | 是 |
| kowiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 187,658 | 12 | 26773-26784 | 是 |
| nvpdftex_translated_fr_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 166,052 | 11 | 26785-26795 | 是 |
| jawiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 187,898 | 12 | 26796-26807 | 是 |
| dewiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 189,068 | 12 | 26808-26819 | 是 |
| enwiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 190,720 | 12 | 26820-26831 | 是 |
| nlwiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 190,810 | 12 | 26832-26843 | 是 |
| eswiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 191,143 | 12 | 26844-26855 | 是 |
| frwiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 191,076 | 12 | 26856-26867 | 是 |
| itwiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 191,173 | 12 | 26868-26879 | 是 |
| zhwiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 有限模板池 | 有限模板池 | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 198,484 | 13 | 26880-26892 | 是 |
| ptwiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 198,939 | 13 | 26893-26905 | 是 |
| ptwiki_v5_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 191,543 | 12 | 26906-26917 | 是 |
| dewiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 198,983 | 13 | 26918-26930 | 是 |
| itwiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 199,141 | 13 | 26931-26943 | 是 |
| jawiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 198,998 | 13 | 26944-26956 | 是 |
| nlwiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 199,179 | 13 | 26957-26969 | 是 |
| kowiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 199,268 | 13 | 26970-26982 | 是 |
| frwiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 199,203 | 13 | 26983-26995 | 是 |
| eswiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 有限模板池 | 有限模板池 | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 199,310 | 13 | 26996-27008 | 是 |
| enwiki_v5_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 199,289 | 13 | 27009-27021 | 是 |
| reasoning_off_identity_fix_openstem_syngpqa11_12_partial0613_holdout_rl_15percent_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由内容 + 固定输出格式 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 283,120 | 18 | 27022-27039 | 是 |
| identity_fix_qwen_yian_sys1_filtered_gemma_3_4b_safe_responses_only_filtered_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 355,568 | 22 | 27040-27061 | 是 |
| widentity_fix_brainy_mantis_system1_system2_mix_notool_gemma_3_4b_safety_filtered_empty_response_filtered_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 382,467 | 24 | 27062-27085 | 是 |
| identity_fix_hle_jun19_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由内容 + 固定输出格式 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 420,354 | 26 | 27086-27111 | 是 |
| tool_calling_glaive_xlam_synth_multi_turn_0703_qwen_responses_nano_v2_format_400k_sys1_5pct_sys2_95pct_filtered_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking + tool call | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 389,479 | 24 | 27112-27135 | 是 |
| wildchat_qwen3_235b_30b_sys2_responses_identity_fixed_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 532,948 | 33 | 27136-27168 | 是 |
| identity_fix_math_new_r1_strict_filter_holdout_rl_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由内容 + 固定输出格式 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 1,430,212 | 88 | 27169-27256 | 是 |
| identity_fix_openstem_syngpqa11_12_partial0613_holdout_rl_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由内容 + 固定输出格式 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 1,875,312 | 115 | 27257-27371 | 是 |
| invoices_qa_grounding_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 有限模板池 | 有限模板池 | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 8,373 | 1 | 27372 | 是 |
| invoices_qa_qwen_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 4,996 | 1 | 27373 | 是 |
| unigeo_cot_nmh5r_v2_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 8,991 | 1 | 27374 | 是 |
| reasoning_active_learning_max_token1024_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 10,950 | 1 | 27375 | 是 |
| mapqa_cot_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 14,759 | 1 | 27376 | 是 |
| doclaynet_ro_v4_augmented_v2_tables_mixprompts_v2_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 20,901 | 2 | 27377-27378 | 是 |
| identity_fix_nemo_safety_blend_v0_2_2_with_deepseek_r1_0528_safe_responses_oai_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 30,608 | 2 | 27379-27380 | 是 |
| its_hs3_hs2_qwen3_253b_sys2_responses_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 32,156 | 2 | 27381-27382 | 是 |
| v7w_telling_cot_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 33,831 | 3 | 27383-27385 | 是 |
| docvqa_qwen_adlr_cot_v2_0611_kimi_thinking_20261012 | 视觉推理 |  |  | 自由问题 |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | sdharur | 35,717 | 3 | 27386-27388 | 是 |
| nvpdftex_translated_ja_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 308,054 | 19 | 27389-27407 | 是 |
| nvpdftex_translated_zh_augmented_0828_0611_kimi_thinking_20261012 | OCR |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | sdharur | 311,460 | 20 | 27408-27427 | 是 |
| identity_fix_qwen_yian_sys2_filtered_gemma_3_4b_safe_responses_only_filtered_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 346,450 | 22 | 27428-27449 | 是 |
| instruction_following_0611_kimi_thinking_20261012 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | kimi_distill_pretrain | text | sdharur | 433,079 | 27 | 27450-27476 | 是 |
| identity_fix_code_ocr_r1_0528_inst34k_all_merged_unpacked_transformed_with_sys_prompt_0611_kimi_thinking_20261012 | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | sdharur | 919,176 | 57 | 27477-27533 | 是 |
| plm_auto_yt1b_dense_cap_tg_activity_20261018 | VQA |  |  |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 156,160 | 20 | 27534-27553 | 是 |
| mecka_dense_caption_20260903 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos3_video | video | ypang | 41,240 | 42 | 27554-27595 | 是 |
| mecka_dense_cap_tg_activity_v5_20261020 | Caption |  |  |  |  |  |  |  |  | Video Captioning | cosmos3_video | video | ypang | 40,869 | 5 | 27596-27600 | 是 |
| mads_temporal_distill_golden100k_exact_selective_dense_v2_20261014 | 视觉推理 |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video Reasoning | mads_temporal_distill | 未标注 | yifand | 72,803 | 1 | 27601 | 是 |
| nemotron_3p5_repair_20261027_super_35_chat_37387a7a | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 1 | 1 | 27602 | 是 |
| nemotron_3p5_repair_20261027_super_35_bio_risk_securebio_biotier_safety_data_0f193465 | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_3p5_sft | text | shijiew | 1,176 | 6 | 27603-27608 | 是 |
| nemotron_3p5_repair_20261027_super_35_knowledge_agent_14eaf69c | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 5,713 | 6 | 27609-27614 | 是 |
| nemotron_3p5_repair_20261027_super_35_knowledge_agent_tau3_reasoning_off_duplicate_99d94382 | Agentic |  |  |  |  | tool call | text only |  |  | Function Call | nemotron_3p5_sft | text | shijiew | 5,759 | 6 | 27615-27620 | 是 |
| nemotron_cascade_2_sft_dedup_safety | 纯文本 |  |  |  |  | thinking | text only |  |  | Safety | nemotron_cascade_2_sft_dedup | text | shijiew | 3,991 | 1 | 27621 | 是 |
| nemotron_cascade_2_sft_dedup_conversational_agent | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Function Call | nemotron_cascade_2_sft_dedup | text | shijiew | 1,950,176 | 46 | 27622-27667 | 是 |
| nemotron_cascade_2_sft_dedup_chat | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_cascade_2_sft_dedup | text | shijiew | 6,559,818 | 230 | 27668-27897 | 是 |
| nemotron_cascade_2_sft_dedup_code_reasoning | 纯文本 |  |  |  |  | thinking | text only |  |  | Code | nemotron_cascade_2_sft_dedup | text | shijiew | 6,355,611 | 430 | 27898-28327 | 是 |
| nemotron_cascade_2_sft_dedup_instruction_following | 纯文本 |  |  |  |  |  | text only |  |  | Text Instruction Tuning | nemotron_cascade_2_sft_dedup | text | shijiew | 549,355 | 9 | 28328-28336 | 是 |
| nemotron_cascade_2_sft_dedup_long_context | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_cascade_2_sft_dedup | text | shijiew | 145,331 | 41 | 28337-28377 | 是 |
| nemotron_cascade_2_sft_dedup_math | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_cascade_2_sft_dedup | text | shijiew | 5,402,757 | 231 | 28378-28608 | 是 |
| nemotron_cascade_2_sft_dedup_science | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | nemotron_cascade_2_sft_dedup | text | shijiew | 2,391,883 | 49 | 28609-28657 | 是 |
| nemotron_cascade_2_sft_dedup_terminal_agent | 纯文本 |  |  |  | 模板（含近义改写） | thinking | text only |  |  | Code | nemotron_cascade_2_sft_dedup | text | shijiew | 209,709 | 20 | 28658-28677 | 是 |
| nemotron_cascade_2_sft_dedup_swe | 纯文本 |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Code | nemotron_cascade_2_sft_dedup | text | shijiew | 508,584 | 70 | 28678-28747 | 是 |
| plm_auto_yt1b_tg_qa_20261026 | VQA |  |  |  |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 777,555 | 95 | 28748-28842 | 是 |
| bopask_v2_1m_gt_cond_call2_gt_thres_5 | VQA |  |  |  | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_gt_cond | image | xuali | 38,970 | 1 | 28843 | 是 |
| bopask_v2_1m_gt_cond_call3_thres_5 | VQA |  |  |  | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_gt_cond | image | xuali | 36,640 | 1 | 28844 | 是 |
| embodied_r1_fsd_merged_gt_cond_call2_gt_thres_5 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_gt_cond | image | xuali | 24,266 | 1 | 28845 | 是 |
| embodied_r1_fsd_merged_gt_cond_call3_thres_5 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  |  |  | Visual QA | kimi_distill_posttrain_gt_cond | image | xuali | 20,798 | 1 | 28846 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v6_gt_cond_call2_gt_thres_5 | Grounding |  |  |  | 模板（含近义改写） | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 397,439 | 4 | 28847-28850 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v6_gt_cond_call3_thres_5 | Grounding |  |  |  |  | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 392,183 | 4 | 28851-28854 | 是 |
| erqa_roboafford_lvis_format_converted_rinsed_v6_gt_cond_call2_gt_thres_5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 32,953 | 1 | 28855 | 是 |
| erqa_roboafford_lvis_format_converted_rinsed_v6_gt_cond_call3_thres_5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 32,339 | 1 | 28856 | 是 |
| erqa_roboafford_pixmo_format_converted_rinsed_v6_gt_cond_call2_gt_thres_5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 108,599 | 2 | 28857-28858 | 是 |
| erqa_roboafford_pixmo_format_converted_rinsed_v6_gt_cond_call3_thres_5 | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 102,440 | 2 | 28859-28860 | 是 |
| erqa_robopoint_format_converted_rinsed_v6_gt_cond_call2_gt_all | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 662,290 | 7 | 28861-28867 | 是 |
| erqa_robopoint_format_converted_rinsed_v6_gt_cond_call3_all | Grounding |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking |  | ERQA |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 510,165 | 6 | 28868-28873 | 是 |
| metropolis_2d-astro_training_20260205_rinsed_v6_gt_cond_call2_gt_thres_5 | VQA |  |  |  | 模板（含近义改写） | thinking |  | Astro2D（内部） |  | Visual QA | kimi_distill_posttrain_gt_cond | image | xuali | 84,714 | 1 | 28874 | 是 |
| metropolis_2d-astro_training_20260205_rinsed_v6_gt_cond_call3_thres_5 | VQA |  |  |  | 模板（含近义改写） | thinking |  | Astro2D（内部） |  | Visual QA | kimi_distill_posttrain_gt_cond | image | xuali | 84,123 | 1 | 28875 | 是 |
| pointing_inhouse_v2_gt_cond_call2_gt_thres_5 | Grounding |  |  |  | 模板（含近义改写） | thinking |  |  |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 247,638 | 3 | 28876-28878 | 是 |
| pointing_inhouse_v2_gt_cond_call3_thres_5 | Grounding |  |  |  |  | thinking |  |  |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 238,496 | 3 | 28879-28881 | 是 |
| sav_boxtrack_train_20260731_v3_gt_cond_call2_gt_all | Grounding |  |  |  | 模板（含近义改写） | thinking |  |  |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 128,826 | 3 | 28882-28884 | 是 |
| sav_boxtrack_train_20260731_v3_gt_cond_call3_all | Grounding |  |  |  | 模板（含近义改写） | thinking |  |  |  | 2D Grounding | kimi_distill_posttrain_gt_cond | image | xuali | 120,963 | 2 | 28885-28886 | 是 |
| tl_distill_2dvlm_recaption_20250627_thres_2-reformat_qwen35_judge_best_thres_5 | Caption |  |  |  |  | thinking |  |  |  | Video Captioning | qwen35_distill_posttrain | video | xuali | 17,758 | 1 | 28887 | 是 |
| tl_distill_2dvlm_recaption_20251121_thres_2-reformat_qwen35_judge_best_thres_5 | Caption |  |  |  |  | thinking |  |  |  | Video Captioning | qwen35_distill_posttrain | video | xuali | 22,670 | 1 | 28888 | 是 |
| t2i_user_upsample_only_kimi_k3_v2 | Agentic | Prompt upsampling（T2I） |  |  | 固定 prompt | thinking + tool call | text only |  |  | Capability Trajectory | t2i_user_upsample_only_kimi_k3 | image | fferroni | 106,257 | 3 | 28889-28891 | 是 |
| t2i_user_iterative_kimi_k3_v2 | Agentic | Prompt upsampling（T2I） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | t2i_user_iterative_kimi_k3 | image | fferroni | 47,151 | 2 | 28892-28893 | 是 |
| multiview_reasoning_drive | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_reasoning | image | jiaojiaof | 10,096 | 3 | 28894-28896 | 是 |
| multiview_reasoning_erqa_robotics | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  | ERQA |  | Capability Trajectory | multiview_reasoning | image | jiaojiaof | 45,579 | 10 | 28897-28906 | 是 |
| multiview_reasoning_yangf_selected | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_reasoning | image | jiaojiaof | 58,833 | 12 | 28907-28918 | 是 |
| open_loop_image_prompt_upsampler_k9 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  | 旧版本 | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 32,178 | 7 | 28919-28925 | 是 |
| open_loop_image_prompt_upsampler_k19 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  | 旧版本 | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 232,016 | 47 | 28926-28972 | 是 |
| nemotron_cascade_2_sft_instruction_following | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | nemotron_cascade_2_sft | text | xuali | 781,403 | 16 | 28973-28988 | 是 |
| nemotron_sft_safety_v2_english | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Safety | nemotron_sft_safety_v2 | text | andrewwan | 43,493 | 1 | 28989 | 是 |
| nemotron_sft_safety_v2_non_english | 纯文本 |  |  | 自由问题 |  | thinking | text only |  |  | Safety | nemotron_sft_safety_v2 | text | andrewwan | 85,757 | 1 | 28990 | 是 |
| video_upsampling_plan_b_v4_delivery_20261106_v5_direct | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | mengyaox | 13,999 | 1 | 28991 | 是 |
| video_upsampling_plan_b_v4_delivery_20261106_v5_local | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | mengyaox | 179,224 | 9 | 28992-29000 | 是 |
| multiview_reasoning_erqa_robotics_32k | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  | ERQA |  | Capability Trajectory | multiview_reasoning | image | jiaojiaof | 3,457 | 1 | 29001 | 是 |
| video_upsampling_audio_v4a_s1v12a_part1 | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | tinglel | 18,643 | 4 | 29002-29005 | 是 |
| multiview_reasoning_drive_32k | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_reasoning | image | jiaojiaof | 7,501 | 2 | 29006-29007 | 是 |
| video_upsampling_plan_b_v4_delivery_20261106_v5_native_canonical | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | mengyaox | 19,498 | 4 | 29008-29011 | 是 |
| multiview_reasoning_yangf_rest_32k | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_reasoning | image | jiaojiaof | 57,661 | 12 | 29012-29023 | 是 |
| ypang_vqa_agentic_kimi_sage_clean | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 9,875 | 1 | 29024 | 是 |
| ypang_vqa_agentic_kimi_plm_clean | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 12,834 | 1 | 29025 | 是 |
| ypang_vqa_agentic_kimi_youtubecc_clean | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 6,928 | 1 | 29026 | 是 |
| ypang_vqa_oe_agentic_kimi_sage_clean | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 24,786 | 1 | 29027 | 是 |
| ypang_vqa_agentic_kimi_lcq_clean | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 11,295 | 1 | 29028 | 是 |
| ypang_vqa_agentic_kimi_videomarathon_clean | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 8,224 | 1 | 29029 | 是 |
| ypang_vsearch_trial140_v1 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vsearch_trial | image | ypang | 140 | 1 | 29030 | 是 |
| ypang_vsearch_agentic_kimi_sage_spans | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vsearch_agentic_kimi | image | ypang | 9,478 | 1 | 29031 | 是 |
| video_upsampling_audio_v4a_s1v12a_part2 | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | tinglel | 46,562 | 10 | 29032-29041 | 是 |
| video_upsampling_audio_v4a_s1v12a_part3 | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | tinglel | 41,047 | 9 | 29042-29050 | 是 |
| video_upsampling_audio_v4a_s1v12a_part4 | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | video_upsampling | image | tinglel | 3,439 | 1 | 29051 | 是 |
| global_controls_1107-1108-nanobanana-lighting | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 10,957 | 1 | 29052 | 是 |
| global_controls_1107-1108-nanobanana-sketch | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 12,634 | 1 | 29053 | 是 |
| global_controls_1107-1108-real-lighting | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 17,452 | 1 | 29054 | 是 |
| global_controls_1107-1108-real-sketch | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 19,781 | 1 | 29055 | 是 |
| global_controls_1107-1108-synthetic-lighting | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 13,829 | 1 | 29056 | 是 |
| global_controls_1107-1108-synthetic-sketch | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 15,879 | 1 | 29057 | 是 |
| global_controls_1107-1109-nanobanana-depth | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 12,635 | 1 | 29058 | 是 |
| global_controls_1107-1109-real-depth | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 19,781 | 1 | 29059 | 是 |
| global_controls_1107-1109-synthetic-depth | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 15,879 | 1 | 29060 | 是 |
| robot_tg_qa_20261108 | VQA |  | 机器人 / 具身 |  |  |  |  |  | 旧版本 | Video QA | cosmos3_video | video | ypang | 430,065 | 9 | 29061-29069 | 是 |
| human1m_event_dtc_20261107 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 300,000 | 3 | 29070-29072 | 是 |
| human1m_tc_20261107 | VQA |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | Video QA | cosmos3_video | video | ypang | 1,462,992 | 15 | 29073-29087 | 是 |
| robot_activity_dtc_20261107 | VQA |  | 机器人 / 具身 |  | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 145,958 | 2 | 29088-29089 | 是 |
| robot_event_dtc_20261107 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 144,471 | 2 | 29090-29091 | 是 |
| robot_tc_20261107 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  | 旧版本 | Video QA | cosmos3_video | video | ypang | 683,472 | 7 | 29092-29098 | 是 |
| human1m_event_dtc_wgo_style_20261113 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 247,746 | 5 | 29099-29103 | 是 |
| robot_event_dtc_wgo_style_20261113 | VQA |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 25,708 | 1 | 29104 | 是 |
| human1m_tg_qa_20261107 | VQA |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | Video QA | cosmos3_video | video | ypang | 592,228 | 12 | 29105-29116 | 是 |
| flora_stitch_p0_tier0_20261113 | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 16,995 | 1 | 29117 | 是 |
| flora_stitch_p0_tier1_20261113 | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 6,300 | 1 | 29118 | 是 |
| s12_agentic_s2v2_dagger_prompt_lean_20261116 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 854 | 2 | 29165-29166 | 是 |
| s12_agentic_s2v2_dagger_20261116 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 2,575 | 5 | 29167-29171 | 是 |
| s12_agentic_s2v2_wam_prompt_lean_20261116 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 3,770 | 5 | 29172-29176 | 是 |
| s12_agentic_s2v2_wam_20261116 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 11,309 | 15 | 29177-29191 | 是 |
| s12_agentic_s2v2_oracle_prompt_lean_20261116 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 3,229 | 5 | 29192-29196 | 是 |
| s12_agentic_s2v2_oracle_20261116 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 9,706 | 16 | 29197-29212 | 是 |
| t2i_user_upsample_only_kimi_k3_v3 | Agentic | Prompt upsampling（T2I） |  |  | 固定 prompt | thinking + tool call | text only |  |  | Capability Trajectory | t2i_user_upsample_only_kimi_k3 | image | fferroni | 106,208 | 22 | 29213-29234 | 是 |
| t2i_user_iterative_kimi_k3_v3 | Agentic | Prompt upsampling（T2I） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | t2i_user_iterative_kimi_k3 | image | fferroni | 45,772 | 10 | 29235-29244 | 是 |
| vsi_multiimage_arkit_coohom_20261117_v1 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  | VSI-Bench |  | Visual QA | cosmos35_vsi_video | image | yangf | 10,639 | 1 | 29245 | 是 |
| spatial_qa_u1_f4f8_20261004_v1_k3direct_v1 | VQA |  |  |  |  | thinking |  | MMSI / VSI-Bench |  | Visual QA | cosmos35_spatial_qa | image | yangf | 25,449 | 1 | 29246 | 是 |
| vsi_multiimage_arkit_coohom_20261117_v1_k3direct_v1 | VQA |  |  |  | 模板（含近义改写） | thinking |  | VSI-Bench |  | Visual QA | cosmos35_vsi_video | image | yangf | 4,562 | 1 | 29247 | 是 |
| allangles_viewspatial_final_20261003_v1_k3direct_v1 | VQA |  |  |  |  | thinking |  | VSI-Bench |  | Visual QA | cosmos35_multiview_spatial | image | yangf | 52,994 | 1 | 29248 | 是 |
| ypang_vqa_agentic_kimi_plm_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 12,825 | 1 | 29249 | 是 |
| ypang_vqa_agentic_kimi_sage_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 9,771 | 1 | 29250 | 是 |
| ypang_vqa_agentic_kimi_lcq_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 11,289 | 1 | 29251 | 是 |
| ypang_vqa_agentic_kimi_videomarathon_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 8,217 | 1 | 29252 | 是 |
| ypang_vqa_agentic_kimi_youtubecc_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 6,904 | 1 | 29253 | 是 |
| ypang_vqa_oe_agentic_kimi_sage_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 24,529 | 1 | 29254 | 是 |
| s12_agentic_s2v2_dagger_prompt_lean_v2_20261117 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 843 | 2 | 29255-29256 | 是 |
| s12_agentic_s2v2_oracle_v2_20261117 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 9,603 | 16 | 29257-29272 | 是 |
| s12_agentic_s2v2_wam_v2_20261117 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 11,240 | 15 | 29273-29287 | 是 |
| s12_agentic_s2v2_wam_prompt_lean_v2_20261117 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 3,745 | 5 | 29288-29292 | 是 |
| s12_agentic_s2v2_dagger_v2_20261117 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 2,559 | 5 | 29293-29297 | 是 |
| s12_agentic_s2v2_oracle_prompt_lean_v2_20261117 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v2 | image | anghu | 3,199 | 5 | 29298-29302 | 是 |
| s12_agentic_s2v3_dagger_20261117 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v3 | image | anghu | 2,174 | 4 | 29303-29306 | 是 |
| ypang_vsearch_agentic_kimi_sage_spans_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vsearch_agentic_kimi | image | ypang | 9,451 | 1 | 29307 | 是 |
| s12_agentic_s2v3_wam_20261117 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v3 | image | anghu | 15,275 | 17 | 29308-29324 | 是 |
| s12_agentic_s2v3_oracle_20261117 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | s12_agentic_s2v3 | image | anghu | 13,712 | 21 | 29325-29345 | 是 |
| flora_seg_s0_20261118 | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 116,393 | 3 | 29346-29348 | 是 |
| flora_seg_s1_20261118 | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 63,800 | 2 | 29349-29350 | 是 |
| human1m_tg_qa_20261107_v2 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 592,228 | 6 | 29351-29356 | 是 |
| robot_tg_qa_20261108_v2 | VQA |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  |  |  |  |  | Video QA | cosmos3_video | video | ypang | 430,065 | 5 | 29357-29361 | 是 |
| robot_tc_20261107_v2 | VQA |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 683,472 | 7 | 29362-29368 | 是 |
| human1m_tc_20261107_v2 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 1,462,992 | 15 | 29369-29383 | 是 |
| flora_cap_c0_20261119 | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 421,308 | 9 | 29384-29392 | 是 |
| open_loop_image_prompt_upsampler_k9_v2 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  | 旧版本 | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 32,197 | 7 | 29393-29399 | 是 |
| flora_cap_c1_20261119 | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 163,315 | 4 | 29400-29403 | 是 |
| flora_cap_c2_20261119 | VQA |  |  | 固定 prompt | 固定 prompt |  |  |  |  | Video QA | cosmos3_video | video | ypang | 259,931 | 6 | 29404-29409 | 是 |
| open_loop_image_prompt_upsampler_k19_v2 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  | 旧版本 | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 232,063 | 47 | 29410-29456 | 是 |
| open_loop_image_prompt_upsampler_k9_v3 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  | 旧版本 | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 32,192 | 7 | 29457-29463 | 是 |
| open_loop_image_prompt_upsampler_k19_v3 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  | 旧版本 | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 232,031 | 47 | 29464-29510 | 是 |
| azure_tables_aug_v2_mixprompts_fixed_nmh5r_qa_reason_qwen_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 2,678 | 1 | 29511 | 是 |
| instruction_following_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Instruction Tuning | kimi_distill_pretrain | text | xuali | 781,403 | 2 | 29512-29513 | 是 |
| chartqa_qwen_adlr_cot_v2_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 有限模板池 | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 42,256 | 1 | 29514 | 是 |
| dewiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,136 | 1 | 29515 | 是 |
| dewiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 194,073 | 1 | 29516 | 是 |
| doclaynet_ro_v4_augmented_v2_tables_mixprompts_v2_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 47,112 | 1 | 29517 | 是 |
| docvqa_qwen_adlr_cot_v2_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 35,720 | 1 | 29518 | 是 |
| ecd_reasoning_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 97,866 | 1 | 29519 | 是 |
| enwiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,327 | 1 | 29520 | 是 |
| enwiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 193,728 | 1 | 29521 | 是 |
| eswiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,365 | 1 | 29522 | 是 |
| eswiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 194,462 | 1 | 29523 | 是 |
| fintabnet_html_bbox_augmented_v2_mixprompts_nmh5r_qa_reason_qwen_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 5,060 | 1 | 29524 | 是 |
| frwiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,266 | 1 | 29525 | 是 |
| frwiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 194,754 | 1 | 29526 | 是 |
| geomverse_cot_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 8,723 | 1 | 29527 | 是 |
| hiertext_nmh5r_ocrqa_qwen_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 362 | 1 | 29528 | 是 |
| human_annotation_0_ocr_ground_aug_tables_mixprompts_v2_nmh5r_qa_reason_qwen_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 1,108 | 1 | 29529 | 是 |
| human_annotation_2_ocr_ground_aug_tables_mixprompts_v2_nmh5r_qa_reason_qwen_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 396 | 1 | 29530 | 是 |
| infovqa_qwen_adlr_cot_v2_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 18,729 | 1 | 29531 | 是 |
| invoices_qa_grounding_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 8,377 | 1 | 29532 | 是 |
| invoices_qa_qwen_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 有限模板池 | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 4,996 | 1 | 29533 | 是 |
| itwiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,289 | 1 | 29534 | 是 |
| itwiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 194,486 | 1 | 29535 | 是 |
| jawiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,047 | 1 | 29536 | 是 |
| jawiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 有限模板池 | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 195,385 | 1 | 29537 | 是 |
| kowiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,301 | 1 | 29538 | 是 |
| kowiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 195,557 | 1 | 29539 | 是 |
| mapqa_cot_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 15,503 | 1 | 29540 | 是 |
| metamathqa_en_cot_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 113,817 | 1 | 29541 | 是 |
| metamathqa_ocr_en_cot_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 固定 prompt | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 106,567 | 1 | 29542 | 是 |
| mulbbery_qwen_adlr_cot_legal_v2_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 77,706 | 1 | 29543 | 是 |
| mulberry_sft_cot_nmh5_legal_v2_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 149,521 | 1 | 29544 | 是 |
| multi_page_ocr_qwen332_v3_clean_0611_k3_thinking_20261012_completed | VQA |  |  |  |  | thinking |  |  |  | Visual QA | kimi_distill_pretrain | image | xuali | 2,086 | 1 | 29545 | 是 |
| nlwiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 199,282 | 1 | 29546 | 是 |
| nlwiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 194,784 | 1 | 29547 | 是 |
| nvpdftex_augmented_v3_augmented_v2_mixprompts_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 1,475,558 | 3 | 29548-29550 | 是 |
| nvpdftex_translated_de_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 207,561 | 1 | 29551 | 是 |
| nvpdftex_translated_es_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 175,129 | 1 | 29552 | 是 |
| nvpdftex_translated_fr_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 188,761 | 1 | 29553 | 是 |
| nvpdftex_translated_it_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 188,573 | 1 | 29554 | 是 |
| nvpdftex_translated_ja_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 365,201 | 2 | 29555-29556 | 是 |
| nvpdftex_translated_zh_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 有限模板池 | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 364,277 | 2 | 29557-29558 | 是 |
| plotqa_cot_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 16,152 | 1 | 29559 | 是 |
| ptwiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 198,987 | 1 | 29560 | 是 |
| ptwiki_v5_augmented_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 194,577 | 1 | 29561 | 是 |
| reasoning_active_learning_max_token1024_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 10,957 | 1 | 29562 | 是 |
| reasoning_active_learning_max_token4096_extended_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 16,440 | 1 | 29563 | 是 |
| spot_the_diff_nmh5r_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 有限模板池 | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 404 | 1 | 29564 | 是 |
| tables_ocr_augmented_v1_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 3,969 | 1 | 29565 | 是 |
| tables_ocr_augmented_v2_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 3,953 | 1 | 29566 | 是 |
| tables_ocr_augmented_v3_0611_k3_thinking_20261012_completed | OCR |  |  |  | 模板（含近义改写） | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 3,947 | 1 | 29567 | 是 |
| unigeo_cot_nmh5r_v2_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  | 模板（含近义改写） | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 9,024 | 1 | 29568 | 是 |
| v7w_telling_cot_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 34,871 | 1 | 29569 | 是 |
| vendor_enterprise_vqa_h2_2024_invisible_0611_k3_thinking_20261012_completed | VQA |  |  |  |  | thinking |  |  |  | Visual QA | kimi_distill_pretrain | image | xuali | 18,482 | 1 | 29570 | 是 |
| vendor_enterprise_vqa_h2_2024_turing_0611_k3_thinking_20261012_completed | VQA |  |  |  |  | thinking |  |  |  | Visual QA | kimi_distill_pretrain | image | xuali | 17,915 | 1 | 29571 | 是 |
| vision_r1_llava_cot_nmh5r_legal_v1_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 55,830 | 1 | 29572 | 是 |
| visualwebinstruct_cot_v0_0611_k3_thinking_20261012_completed | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | kimi_distill_pretrain | image | xuali | 41,620 | 1 | 29573 | 是 |
| zhwiki_v5_0828_0611_k3_thinking_20261012_completed | OCR |  |  |  | 有限模板池 | thinking |  |  |  | OCR | kimi_distill_pretrain | image | xuali | 198,504 | 1 | 29574 | 是 |
| identity_fix_code_ocr_r1_0528_inst34k_all_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 1,165,591 | 14 | 29575-29588 | 是 |
| identity_fix_hle_jun19_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 445,958 | 2 | 29589-29590 | 是 |
| identity_fix_math_new_r1_strict_filter_holdout_rl_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 1,591,641 | 7 | 29591-29597 | 是 |
| identity_fix_nemo_safety_blend_v0_2_2_with_deepseek_r1_0528_safe_responses_oai_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 30,710 | 1 | 29598 | 是 |
| identity_fix_openstem_syngpqa11_12_partial0613_holdout_rl_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 1,922,012 | 4 | 29599-29602 | 是 |
| identity_fix_qwen_yian_sys1_filtered_gemma_3_4b_safe_responses_only_filtered_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 361,733 | 1 | 29603 | 是 |
| identity_fix_qwen_yian_sys2_filtered_gemma_3_4b_safe_responses_only_filtered_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 353,526 | 1 | 29604 | 是 |
| identity_nosys_nano_v2_filtered_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  | 有限模板池 | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 2,262 | 1 | 29605 | 是 |
| its_hs3_hs2_qwen3_253b_sys1_responses_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 3,636 | 1 | 29606 | 是 |
| its_hs3_hs2_qwen3_253b_sys2_responses_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 32,752 | 1 | 29607 | 是 |
| reasoning_off_identity_fix_code_ocr_r1_0528_inst34k_all_15percent_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 175,000 | 1 | 29608 | 是 |
| reasoning_off_identity_fix_openstem_syngpqa11_12_partial0613_holdout_rl_15percent_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 288,000 | 1 | 29609 | 是 |
| tool_calling_glaive_xlam_synth_multi_turn_0703_qwen_responses_nano_v2_format_400k_sys1_5pct_sys2_95pct_filtered_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking + tool call | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 403,619 | 4 | 29610-29613 | 是 |
| widentity_fix_brainy_mantis_system1_system2_mix_notool_gemma_3_4b_safety_filtered_empty_response_filtered_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 389,350 | 2 | 29614-29615 | 是 |
| wildchat_qwen3_235b_30b_sys1_responses_identity_fixed_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 81,876 | 1 | 29616 | 是 |
| wildchat_qwen3_235b_30b_sys2_responses_identity_fixed_merged_unpacked_transformed_with_sys_prompt_0611_k3_thinking_20261012_completed | 纯文本 |  |  |  |  | thinking | text only |  |  | Text Reasoning | kimi_distill_pretrain | text | xuali | 545,844 | 2 | 29617-29618 | 是 |
| open_loop_image_prompt_upsampler_k9_v4 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 32,191 | 7 | 29619-29625 | 是 |
| open_loop_image_prompt_upsampler_k19_v4 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 232,023 | 47 | 29626-29672 | 是 |
| ypang_vqa_agentic_kimi_sage_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 9,631 | 1 | 29673 | 是 |
| ypang_vqa_agentic_kimi_videomarathon_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 8,213 | 1 | 29674 | 是 |
| ypang_vqa_agentic_kimi_youtubecc_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 6,901 | 1 | 29675 | 是 |
| nemotron_cascade3_part1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_part1 | text | shijiew | 1,416,151 | 777 | 29676-30452 | 是 |
| nemotron_cascade3_part1_recovered_20261122 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_part1 | text | shijiew | 97,860 | 136 | 30453-30588 | 是 |
| ypang_vqa_agentic_kimi_plm_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 12,821 | 1 | 30589 | 是 |
| ypang_vqa_agentic_kimi_lcq_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 11,287 | 1 | 30590 | 是 |
| nemotron_cascade3_part1_reviewed_20261122 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_part1 | text | shijiew | 15,324 | 34 | 30591-30624 | 是 |
| ypang_vqa_oe_agentic_kimi_sage_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 24,518 | 1 | 30625 | 是 |
| nemotron_cascade3_part1_identity_recovered_20261122 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_part1 | text | shijiew | 3 | 1 | 30626 | 是 |
| spatial_qa_u1_f4f8_20261004_v1_k3direct_v2 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | MMSI / VSI-Bench |  | Visual QA | cosmos35_spatial_qa | image | yangf | 23,420 | 1 | 30627 | 是 |
| vsi_multiimage_arkit_coohom_20261117_v1_k3direct_v2 | VQA |  |  | 模板（含近义改写） | 模板（含近义改写） | thinking |  | VSI-Bench |  | Visual QA | cosmos35_vsi_video | image | yangf | 3,101 | 1 | 30628 | 是 |
| allangles_viewspatial_final_20261003_v1_k3direct_v2 | VQA |  |  | 自由内容 + 固定输出格式 |  | thinking |  | VSI-Bench |  | Visual QA | cosmos35_multiview_spatial | image | yangf | 49,392 | 1 | 30629 | 是 |
| ypang_vsearch_agentic_kimi_sage_spans_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | ypang_vsearch_agentic_kimi | image | ypang | 9,435 | 1 | 30630 | 是 |
| erqa_real_robot_yam_f24f25f26_20261123_v1 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | yangf | 6,000 | 1 | 30631 | 是 |
| mmsivsi_v1_ext_samedomain_20261123_v1 | VQA |  |  |  |  |  |  | MMSI / VSI-Bench |  | Visual QA | mmsivsi_v1_extension | interleaved | yangf | 93,226 | 1 | 30632 | 是 |
| r2i_native_upsample_qwen_b4 | Agentic | Prompt upsampling（多参考图） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | multi_reference_native_upsample | image | mins | 19,355 | 1 | 30633 | 是 |
| r2i_native_upsample_qwen_b2 | Agentic | Prompt upsampling（多参考图） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | multi_reference_native_upsample | image | mins | 19,709 | 1 | 30634 | 是 |
| r2i_native_upsample_k3_b1 | Agentic | Prompt upsampling（多参考图） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | multi_reference_native_upsample | image | mins | 9,971 | 1 | 30635 | 是 |
| mmsivsi_v1_ext_crossdomain_20261123_v1 | VQA |  |  |  | 模板（含近义改写） |  |  | MMSI / VSI-Bench |  | Visual QA | mmsivsi_v1_extension | image | yangf | 20,611 | 1 | 30636 | 是 |
| r2i_native_upsample_qwen_b3a | Agentic | Prompt upsampling（多参考图） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | multi_reference_native_upsample | image | mins | 9,901 | 1 | 30637 | 是 |
| r2i_native_upsample_k3_b2 | Agentic | Prompt upsampling（多参考图） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | multi_reference_native_upsample | image | mins | 297 | 1 | 30638 | 是 |
| r2i_native_upsample_qwen_b1 | Agentic | Prompt upsampling（多参考图） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | multi_reference_native_upsample | image | mins | 5,855 | 1 | 30639 | 是 |
| r2i_native_upsample_qwen_b3b | Agentic | Prompt upsampling（多参考图） |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | multi_reference_native_upsample | image | mins | 48,946 | 2 | 30640-30641 | 是 |
| ypang_vsearch_agentic_kimi_sage_spans_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vsearch_agentic_kimi | image | ypang | 9,407 | 1 | 30642 | 是 |
| ypang_vqa_agentic_kimi_plm_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 12,821 | 1 | 30643 | 是 |
| ypang_vqa_agentic_kimi_lcq_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 11,284 | 1 | 30644 | 是 |
| ypang_vqa_agentic_kimi_youtubecc_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 6,897 | 1 | 30645 | 是 |
| ypang_vqa_agentic_kimi_videomarathon_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 8,212 | 1 | 30646 | 是 |
| ypang_vqa_agentic_kimi_sage_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 9,631 | 1 | 30647 | 是 |
| ypang_vqa_oe_agentic_kimi_sage_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | ypang_vqa_agentic_kimi | image | ypang | 24,512 | 1 | 30648 | 是 |
| omniedit_prompt_upsampling_kimi_k3_v18_reasoning_cosmos_v1 | VQA | Prompt upsampling（图像编辑） |  |  | 模板（含近义改写） | thinking |  |  |  | Visual QA | image_editing_prompt_upsampling | image | fferroni | 253,534 | 4 | 30649-30652 | 是 |
| nhr_edit_prompt_upsampling_kimi_k3_v18_reasoning_cosmos_v1 | VQA | Prompt upsampling（图像编辑） |  |  | 模板（含近义改写） | thinking |  |  |  | Visual QA | image_editing_prompt_upsampling | image | fferroni | 714,792 | 11 | 30653-30663 | 是 |
| erqa_real_robot_yam_f24f25f26_20261124_v2 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  | ERQA |  | Visual QA | cosmos35_erqa | image | yangf | 30,000 | 1 | 30664 | 是 |
| df_vqa_20260915_v1 | VQA |  | 自动驾驶 | 自由问题 |  |  |  |  |  | Video QA | cosmos35_av | video | xuali | 98,812 | 20 | 30665-30684 | 是 |
| open_loop_image_prompt_upsampler_qibshape_qwen_k19_v2_2 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | open_loop_image_prompt_upsampler | text | jiaojiaof | 346,319 | 70 | 30685-30754 | 是 |
| closed_loop_image_prompt_upsampler_qibshape_qwen_k19_v2_5 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | closed_loop_image_prompt_upsampler | image | jiaojiaof | 108,617 | 22 | 30755-30776 | 是 |
| video_upsampling_v527_k31_400k_cleaned_20261126 | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | mengyaox | 328,164 | 66 | 30777-30842 | 是 |
| video_upsampling_v527_k31_400k_cleaned_20261126_identity_repair_v1 | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | mengyaox | 50,381 | 11 | 30843-30853 | 是 |
| grss_retail_shoplifting_reasoning_v1_in_place_reasoning | 视觉推理 |  |  |  | 有限模板池 | thinking |  |  |  | Video Reasoning | reasoner_capabilities | video | parisz | 6,608 | 1 | 30854 | 是 |
| SROIE_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 704 | 1 | 30855 | 是 |
| ICDAR2013_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 229 | 1 | 30856 | 是 |
| WildReceipt_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,267 | 1 | 30857 | 是 |
| Cdla_multi_category_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,000 | 1 | 30858 | 是 |
| Cdla_single_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,000 | 1 | 30860 | 是 |
| RCTW_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 7,986 | 1 | 30861 | 是 |
| Humanpart_single_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 14,962 | 1 | 30862 | 是 |
| Crowdhuman_single_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 15,000 | 1 | 30863 | 是 |
| Tabrecset_english_no-line_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,055 | 1 | 30864 | 是 |
| Tabrecset_chinese_all-line_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,515 | 1 | 30865 | 是 |
| Tabrecset_english_all-line_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,257 | 1 | 30866 | 是 |
| Tabrecset_chinese_no-line_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,488 | 1 | 30867 | 是 |
| Tabrecset_chinese_three-line_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,488 | 1 | 30868 | 是 |
| OWDOD_single_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 8,001 | 1 | 30869 | 是 |
| Tabrecset_english_three-line_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,055 | 1 | 30870 | 是 |
| ReCTS_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 19,998 | 1 | 30871 | 是 |
| LSVT_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 29,992 | 1 | 30872 | 是 |
| pixmo_count_20260212_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 18,381 | 1 | 30873 | 是 |
| Paco_ego4d_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 15,667 | 1 | 30874 | 是 |
| ref3coco_20260212_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 24,407 | 1 | 30875 | 是 |
| TextOCR_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 21,778 | 1 | 30876 | 是 |
| Pixmo-count_pointing_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 34,295 | 1 | 30877 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 15,667 | 1 | 30878 | 是 |
| erqa_roborefit_format_converted_rinsed_v8 | Grounding |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  |  |  | ERQA |  | 2D Grounding | erqa | image | parisz | 36,915 | 1 | 30879 | 是 |
| erqa_roboafford_lvis_format_converted_rinsed_v8 | Grounding |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  |  |  | ERQA |  | 2D Grounding | erqa | image | parisz | 45,790 | 1 | 30880 | 是 |
| embodied_r1_fsd_merged_rinsed_v8 | VQA |  | 机器人 / 具身 | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | Visual QA | spatial_g3d | image | parisz | 32,790 | 1 | 30881 | 是 |
| Paco_lvis_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 45,790 | 1 | 30882 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 45,790 | 1 | 30883 | 是 |
| OCR_dense_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 57,929 | 2 | 30884-30885 | 是 |
| Doclaynet_single_category_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 69,139 | 2 | 30886-30887 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 69,339 | 2 | 30888-30889 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v8 | Grounding |  | 自动驾驶 | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 70,000 | 2 | 30890-30891 | 是 |
| Bdd100k_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  | 自动驾驶 | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 70,000 | 2 | 30892-30893 | 是 |
| Egoobjects_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 78,895 | 2 | 30894-30895 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 78,895 | 2 | 30898-30899 | 是 |
| lvis_v1_20260212_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 98,759 | 2 | 30905-30906 | 是 |
| erqa_roboafford_pixmo_format_converted_rinsed_v8 | Grounding |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  |  |  | ERQA |  | 2D Grounding | erqa | image | parisz | 161,704 | 4 | 30907-30910 | 是 |
| Object365_dense_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 174,020 | 4 | 30911-30914 | 是 |
| V3det_single_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 182,979 | 4 | 30915-30918 | 是 |
| Object365_dense_single_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 174,020 | 4 | 30919-30922 | 是 |
| V3det_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 183,106 | 4 | 30923-30926 | 是 |
| metropolis_2d-astro_training_20260205_rinsed_v8 | VQA |  |  | 自由内容 + 固定输出格式 |  |  |  | Astro2D（内部） |  | Visual QA | cosmos_reason2 | image | parisz | 207,893 | 5 | 30927-30931 | 是 |
| Object365_pointing_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 211,674 | 5 | 30932-30936 | 是 |
| Object365_dense_multi_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 174,020 | 4 | 30937-30940 | 是 |
| V3det_multi_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 183,114 | 4 | 30941-30944 | 是 |
| OpenImages_pointing_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 241,616 | 5 | 30945-30949 | 是 |
| Tablebank_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 278,581 | 6 | 30950-30955 | 是 |
| robopoint_region_ref_20260212_rinsed_v8 | Grounding |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  |  |  | Where2Place（同源训练集） |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 319,961 | 7 | 30956-30962 | 是 |
| Publaynet_single_category_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 335,676 | 7 | 30963-30969 | 是 |
| robopoint_object_ref_20260212_rinsed_v8 | Grounding |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  |  |  | Where2Place（同源训练集） |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 346,617 | 7 | 30970-30976 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 335,673 | 7 | 30977-30983 | 是 |
| pointing_inhouse_v2_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | spatial_g3d | image | parisz | 278,322 | 6 | 30984-30989 | 是 |
| Object365_groundingv1_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 407,991 | 9 | 30990-30998 | 是 |
| erqa_oxe_grounding_format_converted_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  | ERQA |  | 2D Grounding | erqa | image | parisz | 430,046 | 9 | 30999-31007 | 是 |
| UnSplash_groundingv1_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 387,303 | 8 | 31008-31015 | 是 |
| multiview_reasoning_agentic_dsh_qwen_erqa_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  | ERQA |  | Capability Trajectory | multiview_reasoning_agentic_dsh_qwen | image | haotzhang | 23,465 | 5 | 31016-31020 | 是 |
| v3det_detection_20260212_rinsed_v8 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 431,106 | 9 | 31021-31029 | 是 |
| Pixmo_points_pointing_locate_anything_rinsed_v8 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 509,117 | 11 | 31044-31054 | 是 |
| erqa_robopoint_format_converted_rinsed_v8 | Grounding |  | 机器人 / 具身 | 自由内容 + 固定输出格式 |  |  |  | ERQA |  | 2D Grounding | erqa | image | parisz | 666,577 | 14 | 31055-31068 | 是 |
| multiview_reasoning_thinking_direct_k3_mmsivsi_v1 | Agentic |  |  |  | 有限模板池 | thinking |  | MMSI-Bench |  | Capability Trajectory | multiview_reasoning_thinking_direct_k3 | image | haotzhang | 53,886 | 11 | 31069-31079 | 是 |
| multiview_reasoning_agentic_dsh_qwen_mmsivsi_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  | MMSI-Bench |  | Capability Trajectory | multiview_reasoning_agentic_dsh_qwen | image | haotzhang | 58,512 | 12 | 31080-31091 | 是 |
| Openimages_groundingv2_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,428,025 | 29 | 31092-31120 | 是 |
| IDLOCR_text_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,105,222 | 23 | 31121-31143 | 是 |
| multiview_reasoning_thinking_direct_k3_simspatial_v1 | Agentic |  |  |  |  | thinking |  |  |  | Capability Trajectory | multiview_reasoning_thinking_direct_k3 | image | haotzhang | 169,405 | 34 | 31144-31177 | 是 |
| multiview_reasoning_thinking_direct_k3_main_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking |  |  |  | Capability Trajectory | multiview_reasoning_thinking_direct_k3 | image | haotzhang | 166,875 | 34 | 31178-31211 | 是 |
| multiview_reasoning_instruct_drive_v1 | Agentic |  |  |  | 模板（含近义改写） |  |  |  | 旧版本 | Capability Trajectory | multiview_reasoning_instruct | image | haotzhang | 48,854 | 10 | 31212-31221 | 是 |
| multiview_reasoning_thinking_direct_k3_drive_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking |  |  |  | Capability Trajectory | multiview_reasoning_thinking_direct_k3 | image | haotzhang | 39,979 | 8 | 31222-31229 | 是 |
| OWDOD_pointing_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 8,001 | 1 | 31230 | 是 |
| multiview_reasoning_agentic_dsh_qwen_drive_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_reasoning_agentic_dsh_qwen | image | haotzhang | 40,642 | 9 | 31231-31239 | 是 |
| Object365_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,568,269 | 32 | 31240-31271 | 是 |
| multiview_reasoning_agentic_dsh_qwen_simspatial_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_reasoning_agentic_dsh_qwen | image | haotzhang | 226,327 | 46 | 31272-31317 | 是 |
| multiview_reasoning_agentic_dsh_qwen_main_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_reasoning_agentic_dsh_qwen | image | haotzhang | 197,238 | 40 | 31318-31357 | 是 |
| Object365_multi_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,568,269 | 32 | 31358-31389 | 是 |
| Object365_multi_category_detectionv2_locate_anything_rinsed_v8 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,568,269 | 32 | 31390-31421 | 是 |
| Object365_multi_category_detectionv3_locate_anything_rinsed_v8 | Grounding |  |  | 自由问题 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,568,269 | 32 | 31422-31453 | 是 |
| Openimages_single_category_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,742,867 | 35 | 31454-31488 | 是 |
| Openimages_multi_category_positive_detection_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,742,867 | 35 | 31489-31523 | 是 |
| Openimages_multi_category_detectionv2_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,742,867 | 35 | 31524-31558 | 是 |
| pixmo_pointing_fix_20260212_rinsed_v8 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,864,292 | 38 | 31559-31596 | 是 |
| Openimages_multi_category_detectionv3_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,742,867 | 35 | 31597-31631 | 是 |
| vitra_2d_hand_pose_20260812_rinsed_v8 | Grounding |  |  | 模板（含近义改写） | 模板（含近义改写） |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 2,305,306 | 47 | 31632-31678 | 是 |
| Refcocog_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 80,512 | 2 | 31679-31680 | 是 |
| Flickr30k_grounding_locate_anything_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 665,161 | 14 | 31681-31694 | 是 |
| refcocog_s_formatted_20260212_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,021 | 1 | 31695 | 是 |
| refcocog_20260212_rinsed_v8 | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 80,512 | 2 | 31696-31697 | 是 |
| refcoco_plus_20260212_rinsed_v8 | Grounding |  |  | 自由问题 |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 120,188 | 3 | 31698-31700 | 是 |
| roboflow_hubble_industrial_delivered_v1_multi | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 31701-31710 | 是 |
| roboflow_hubble_industrial_delivered_v1_selective | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 69,672 | 2 | 31711-31712 | 是 |
| roboflow_hubble_industrial_delivered_v1_negative | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 237,139 | 5 | 31713-31717 | 是 |
| roboflow_hubble_industrial_delivered_v1_single | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 479,027 | 10 | 31718-31727 | 是 |
| omni3d_category_grounding_uvd_20260825_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 29,652 | 1 | 31728 | 是 |
| roboflow_hubble_ood_delivered_v1_multi | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 31729-31738 | 是 |
| roboflow_hubble_ood_delivered_v1_single | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 436,927 | 9 | 31739-31747 | 是 |
| roboflow_hubble_ood_delivered_v1_negative | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 232,610 | 5 | 31748-31752 | 是 |
| wilddet3d_essential_box_grounding_uvd_20260825_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 49,593 | 1 | 31753 | 是 |
| roboflow_hubble_ood_delivered_v1_selective | Grounding |  |  | 自由内容 + 固定输出格式 |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 69,703 | 2 | 31754-31755 | 是 |
| wilddet3d_essential_category_grounding_uvd_20260825_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 84,413 | 1 | 31756 | 是 |
| coohom_category_grounding_hirescropk_part2_uvd_20260901_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 89,036 | 1 | 31757 | 是 |
| coohom_category_grounding_hirescropk_part1_uvd_20260901_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 98,456 | 1 | 31758 | 是 |
| wilddet3d_synthetic_referring_grounding_uvd_20260825_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 2,338,188 | 3 | 31759-31761 | 是 |
| wilddet3d_essential_referring_grounding_uvd_20260825_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 277,654 | 1 | 31762 | 是 |
| wilddet3d_synthetic_box_grounding_uvd_20260825_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 414,273 | 1 | 31763 | 是 |
| wilddet3d_synthetic_category_grounding_uvd_20260825_g3dfmt_v1 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） | 模板（含近义改写） | 模板（含近义改写） |  |  |  | 旧版本 | 3D Grounding | cosmos3_3d_grounding | image | yangf | 649,945 | 1 | 31764 | 是 |
| roboflow_hubble_industrial_delivered_v2_selective | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 69,672 | 2 | 31765-31766 | 是 |
| roboflow_hubble_industrial_delivered_v2_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 237,139 | 5 | 31767-31771 | 是 |
| roboflow_hubble_industrial_delivered_v2_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 479,027 | 10 | 31772-31781 | 是 |
| roboflow_hubble_industrial_delivered_v2_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 31782-31791 | 是 |
| roboflow_hubble_ood_delivered_v2_selective | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 69,703 | 2 | 31792-31793 | 是 |
| roboflow_hubble_ood_delivered_v2_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 232,610 | 5 | 31794-31798 | 是 |
| roboflow_hubble_ood_delivered_v2_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 436,927 | 9 | 31799-31807 | 是 |
| roboflow_hubble_ood_delivered_v2_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 31808-31817 | 是 |
| imgedit_singleturn_prompt_upsampling_kimi_k3_v49_reasoning | Agentic | Prompt upsampling（图像编辑） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | image_editing_prompt_upsampling | image | snah | 524,222 | 2 | 31818-31819 | 是 |
| multiview_prompt_upsampling_20261201_av_wsm_t2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,278 | 5 | 31820-31824 | 是 |
| multiview_prompt_upsampling_20261201_av_wsm_i2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,258 | 5 | 31825-31829 | 是 |
| multiview_prompt_upsampling_20261201_non_av_edge_i2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,523 | 5 | 31830-31834 | 是 |
| multiview_prompt_upsampling_20261201_non_av_blur_t2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,330 | 5 | 31835-31839 | 是 |
| multiview_prompt_upsampling_20261201_av_generation_i2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 45,581 | 23 | 31840-31862 | 是 |
| multiview_prompt_upsampling_20261201_non_av_generation_i2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 46,599 | 24 | 31863-31886 | 是 |
| multiview_prompt_upsampling_20261201_non_av_edge_t2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,478 | 5 | 31887-31891 | 是 |
| multiview_prompt_upsampling_20261201_non_av_depth_t2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,546 | 5 | 31892-31896 | 是 |
| multiview_prompt_upsampling_20261201_non_av_seg_i2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,470 | 5 | 31897-31901 | 是 |
| multiview_prompt_upsampling_20261201_non_av_blur_i2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,549 | 5 | 31902-31906 | 是 |
| multiview_prompt_upsampling_20261201_non_av_seg_t2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,365 | 5 | 31907-31911 | 是 |
| multiview_prompt_upsampling_20261201_non_av_depth_i2v | Agentic | Prompt upsampling（多视角） | 自动驾驶 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | multiview_prompt_upsampling_20261201 | image | andrewwan | 9,381 | 5 | 31912-31916 | 是 |
| multiview_reasoning_instruct_drive_v2 | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | multiview_reasoning_instruct | image | haotzhang | 69,799 | 14 | 31917-31930 | 是 |
| closed_loop_image_prompt_upsampler_qibshape_qwen_k19_v2_5_part2 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | closed_loop_image_prompt_upsampler | image | jiaojiaof | 49,289 | 10 | 31931-31940 | 是 |
| closed_loop_image_prompt_upsampler_qibshape_qwen_k19_v2_5_part3 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | closed_loop_image_prompt_upsampler | image | jiaojiaof | 59,097 | 12 | 31941-31952 | 是 |
| multiview_reasoning_agentic_dsh_qwen_erqa_yam_v1 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  | ERQA |  | Capability Trajectory | multiview_reasoning_agentic_dsh_qwen | image | haotzhang | 17,070 | 4 | 31953-31956 | 是 |
| jussilva_blender_agentic_cap186_v4 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | jussilva_blender_agentic_cap186 | image | jussilva | 43,563 | 17 | 31957-31973 | 是 |
| video_upsampling_plan_b_v527_tool_call_100k_i2v_20261202_partial67k | Agentic | Prompt upsampling（视频） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | video_upsampling | image | mengyaox | 52,876 | 11 | 31974-31984 | 是 |
| blender_video_to_3d_v3 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | blender_video_to_3d | image | kangxuey | 5,956 | 2 | 31985-31986 | 是 |
| blender_video_to_3d_v4 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | blender_video_to_3d | image | kangxuey | 9,804 | 2 | 31987-31988 | 是 |
| omni3d_category_grounding_uvd_20260825_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  |  |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 29,652 | 1 | 31989 | 是 |
| wilddet3d_essential_box_grounding_uvd_20260825_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  |  |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 49,593 | 1 | 31990 | 是 |
| coohom_category_grounding_hirescropk_part1_uvd_20260901_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  |  |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 98,456 | 1 | 31991 | 是 |
| coohom_category_grounding_hirescropk_part2_uvd_20260901_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 89,036 | 1 | 31992 | 是 |
| wilddet3d_essential_referring_grounding_uvd_20260825_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  |  |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 277,654 | 1 | 31993 | 是 |
| wilddet3d_synthetic_referring_grounding_uvd_20260825_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  |  |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 2,338,188 | 3 | 31994-31996 | 是 |
| wilddet3d_synthetic_category_grounding_uvd_20260825_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  |  |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 649,945 | 1 | 31997 | 是 |
| wilddet3d_essential_category_grounding_uvd_20260825_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  |  |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 84,413 | 1 | 31998 | 是 |
| wilddet3d_synthetic_box_grounding_uvd_20260825_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 414,273 | 1 | 31999 | 是 |
| closed_loop_image_prompt_upsampler_qibshape_qwen_k19_v2_5_part4 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | closed_loop_image_prompt_upsampler | image | jiaojiaof | 7,434 | 2 | 32000-32001 | 是 |
| closed_loop_image_prompt_upsampler_qibshape_qwen_k19_v2_5_part5 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | closed_loop_image_prompt_upsampler | image | jiaojiaof | 104,891 | 21 | 32002-32022 | 是 |
| nemotron_cascade3_part2_20261203 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_part2 | text | shijiew | 10,444,502 | 3,900 | 32023-35922 | 是 |
| nemotron_cascade3 | Agentic |  |  |  | 有限模板池 | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3 | text | shijiew | 11,973,862 | 5,415 | 35923-41337 | 是 |
| nemotron_cascade3_recovered_20261204 | Agentic |  |  |  | 有限模板池 | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3 | text | shijiew | 3,201 | 7 | 41338-41344 | 是 |
| roboflow_hubble_industrial_delivered_v3_selective | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 62,869 | 2 | 41345-41346 | 是 |
| roboflow_hubble_industrial_delivered_v3_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 212,219 | 5 | 41347-41351 | 是 |
| roboflow_hubble_industrial_delivered_v3_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 446,336 | 9 | 41352-41360 | 是 |
| roboflow_hubble_industrial_delivered_v3_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 421,001 | 9 | 41361-41369 | 是 |
| roboflow_hubble_ood_delivered_v3_selective | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 60,553 | 2 | 41370-41371 | 是 |
| roboflow_hubble_ood_delivered_v3_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 206,245 | 5 | 41372-41376 | 是 |
| roboflow_hubble_ood_delivered_v3_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 375,513 | 8 | 41377-41384 | 是 |
| roboflow_hubble_ood_delivered_v3_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 443,315 | 9 | 41385-41393 | 是 |
| nemotron_cascade3_recovered_c_20261205 | Agentic |  |  |  | 有限模板池 | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3 | text | shijiew | 352 | 1 | 41394 | 是 |
| nemotron_cascade3_recovered_b2_20261205 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3 | text | shijiew | 1,796 | 2 | 41395-41396 | 是 |
| nemotron_cascade3_recovered_safety_20261205 | Agentic |  |  |  |  |  | text only |  |  | Capability Trajectory | nemotron_cascade3 | text | shijiew | 363 | 1 | 41397 | 是 |
| aa3d_prod_v1_2_2_validation | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | aa3d_prod_v1_2_2_validation | image | zhengfeik | 329 | 1 | 41398 | 是 |
| aa3d_prod_v1_2_2_train | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | aa3d_prod_v1_2_2_train | image | zhengfeik | 30,320 | 31 | 41399-41429 | 是 |
| nemotron_cascade3_gdpval | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 5,577 | 5 | 41430-41434 | 是 |
| nemotron_cascade3_identity | Agentic |  |  |  |  |  | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 25,333 | 6 | 41435-41440 | 是 |
| nemotron_cascade3_math | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 2,399,288 | 534 | 41441-41974 | 是 |
| nemotron_cascade3_chat | Agentic |  |  |  | 有限模板池 | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 1,793,863 | 369 | 41975-42343 | 是 |
| nemotron_cascade3_swe_v31 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 3,274,527 | 1,722 | 42344-44065 | 是 |
| nemotron_cascade3_lcb | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 924,080 | 236 | 44066-44301 | 是 |
| nemotron_cascade3_frontend | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 561,372 | 529 | 44302-44830 | 是 |
| nemotron_cascade3_tau3 | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 495,486 | 182 | 44831-45012 | 是 |
| nemotron_cascade3_nl2repo_v2 | Agentic |  |  |  | 固定 prompt | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 149,679 | 284 | 45013-45296 | 是 |
| nemotron_cascade3_stem | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 412,002 | 89 | 45297-45385 | 是 |
| nemotron_cascade3_search | Agentic |  |  |  |  | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 109,931 | 53 | 45386-45438 | 是 |
| nemotron_cascade3_instruction_following | Agentic |  |  |  |  |  | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 158,760 | 32 | 45439-45470 | 是 |
| nemotron_cascade3_swe_v31_stage2 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 71,749 | 53 | 45471-45523 | 是 |
| nemotron_cascade3_scicode | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 72,560 | 16 | 45524-45539 | 是 |
| nemotron_cascade3_cyber | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 196,636 | 188 | 45540-45727 | 是 |
| nemotron_cascade3_safety | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 71,005 | 17 | 45728-45744 | 是 |
| nemotron_cascade3_long_context | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 38,297 | 46 | 45745-45790 | 是 |
| nemotron_cascade3_terminal | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 945,260 | 942 | 45791-46732 | 是 |
| nemotron_cascade3_finance | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 70,785 | 15 | 46733-46747 | 是 |
| nemotron_cascade3_programbench | Agentic |  |  |  | 固定 prompt | thinking + tool call | text only | 其他 benchmark |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 7,861 | 19 | 46748-46766 | 是 |
| nemotron_cascade3_hle | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 49,713 | 11 | 46767-46777 | 是 |
| nemotron_cascade3_3d_blender | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 23,615 | 47 | 46778-46824 | 是 |
| nemotron_cascade3_cuda_sql_cvdp | Agentic |  |  |  | 模板（含近义改写） | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 20,000 | 5 | 46825-46829 | 是 |
| nemotron_cascade3_multilingual | Agentic |  |  |  |  | thinking | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 16,000 | 5 | 46830-46834 | 是 |
| nemotron_cascade3_toolathlon_v2 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call | text only |  |  | Capability Trajectory | nemotron_cascade3_bycat_staging | text | shijiew | 74,273 | 34 | 46835-46868 | 是 |
| metric_depth_training_3dqa_arm_c_unused_16000_v2_20261109_mdfmt_v1 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 16,000 | 1 | 46869 | 是 |
| metric_depth_training_topup512k_20260928_sop1024000_seed1993_mdfmt_v1 | VQA |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） |  |  |  |  | Visual QA | metric_depth_training | image | yangf | 1,024,000 | 2 | 46870-46871 | 是 |
| closed_loop_image_prompt_upsampler_qibshape_qwen_k19_v2_5_part6 | Agentic | Prompt upsampling（T2I） |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | closed_loop_image_prompt_upsampler | image | jiaojiaof | 117,696 | 24 | 46872-46895 | 是 |
| neon_3d_grounding_reasoning_100k_20261207 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） | thinking |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 100,000 | 25 | 46896-46920 | 是 |
| roboflow_hubble_industrial_delivered_v4_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 446,336 | 9 | 46921-46929 | 是 |
| roboflow_hubble_industrial_delivered_v4_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 421,001 | 9 | 46930-46938 | 是 |
| roboflow_hubble_industrial_delivered_v4_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 75,501 | 2 | 46939-46940 | 是 |
| roboflow_hubble_industrial_delivered_v4_selective | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 62,869 | 2 | 46943-46944 | 是 |
| roboflow_hubble_ood_delivered_v4_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 443,315 | 9 | 46945-46953 | 是 |
| roboflow_hubble_ood_delivered_v4_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 375,513 | 8 | 46954-46961 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 78,895 | 2 | 46962-46963 | 是 |
| V3det_multi_category_detection_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 183,114 | 4 | 46964-46967 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v8_dedup | Grounding |  | 自动驾驶 |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 70,000 | 2 | 46968-46969 | 是 |
| roboflow_hubble_ood_delivered_v4_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 71,005 | 2 | 46970-46971 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 15,667 | 1 | 46972 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 45,790 | 1 | 46973 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 335,673 | 7 | 46974-46980 | 是 |
| Object365_dense_multi_category_detection_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 174,020 | 4 | 46981-46984 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 69,339 | 2 | 46985-46986 | 是 |
| Cdla_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,000 | 1 | 46987 | 是 |
| roboflow_hubble_industrial_delivered_v4_nosys_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 421,001 | 9 | 46988-46996 | 是 |
| roboflow_hubble_industrial_delivered_v4_nosys_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 446,336 | 9 | 46997-47005 | 是 |
| roboflow_hubble_industrial_delivered_v4_nosys_selective | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 62,869 | 2 | 47006-47007 | 是 |
| roboflow_hubble_industrial_delivered_v4_nosys_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 75,501 | 2 | 47008-47009 | 是 |
| roboflow_hubble_ood_delivered_v4_nosys_single | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 375,513 | 8 | 47010-47017 | 是 |
| roboflow_hubble_ood_delivered_v4_nosys_multi | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 443,315 | 9 | 47018-47026 | 是 |
| roboflow_hubble_ood_delivered_v4_nosys_negative | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 71,005 | 2 | 47027-47028 | 是 |
| roboflow_hubble_ood_delivered_v4_nosys_selective | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 60,553 | 2 | 47029-47030 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 78,895 | 2 | 47031-47032 | 是 |
| V3det_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 183,114 | 4 | 47033-47036 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | Grounding |  | 自动驾驶 |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 70,000 | 2 | 47037-47038 | 是 |
| Paco_ego4d_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 15,667 | 1 | 47039 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  | 旧版本 | 2D Grounding | cosmos3_2d_grounding | image | parisz | 45,790 | 1 | 47040 | 是 |
| Publaynet_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 335,673 | 7 | 47041-47047 | 是 |
| Object365_dense_multi_category_detection_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 174,020 | 4 | 47048-47051 | 是 |
| Doclaynet_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 69,339 | 2 | 47052-47053 | 是 |
| Cdla_multi_category_layout_grounding_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 5,000 | 1 | 47054 | 是 |
| 3d_grounding_reasoning_100k_20261207_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） | thinking |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 100,000 | 25 | 47055-47079 | 是 |
| Openimages_multi_category_detectionv3_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,742,867 | 35 | 47080-47114 | 是 |
| Object365_multi_category_detectionv3_locate_anything_rinsed_v8_dedup_nosys | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 1,568,269 | 32 | 47115-47146 | 是 |
| robot_event_dtc_wgo_style_fix_20261208 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 25,708 | 1 | 47147 | 是 |
| human1m_event_dtc_wgo_style_fix_20261208 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 247,741 | 5 | 47148-47152 | 是 |
| robot_tg_qa_fix_20261208 | VQA |  | 机器人 / 具身 |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 61,432 | 2 | 47153-47154 | 是 |
| human1m_tg_qa_fix_20261208 | VQA |  |  |  | 模板（含近义改写） |  |  |  |  | Video QA | cosmos3_video | video | ypang | 592,248 | 12 | 47155-47166 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v9_quality_kept | Grounding |  | 自动驾驶 |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 61,247 | 2 | 47167-47168 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v9_quality_kept | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 73,025 | 2 | 47169-47170 | 是 |
| Bdd100k_multi_category_detection_locate_anything_rinsed_v9_quality_failed | Grounding |  | 自动驾驶 |  |  |  |  |  | quality_failed | 2D Grounding | cosmos3_2d_grounding | image | parisz | 17,962 | 1 | 47171 | 是 |
| Egoobjects_multi_category_detection_locate_anything_rinsed_v9_quality_failed | Grounding |  |  |  |  |  |  |  | quality_failed | 2D Grounding | cosmos3_2d_grounding | image | parisz | 9,082 | 1 | 47172 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v9_quality_kept | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | cosmos3_2d_grounding | image | parisz | 36,103 | 1 | 47173 | 是 |
| Paco_lvis_multi_category_detection_locate_anything_rinsed_v9_quality_failed | Grounding |  |  |  |  |  |  |  | quality_failed | 2D Grounding | cosmos3_2d_grounding | image | parisz | 13,926 | 1 | 47174 | 是 |
| nemotron_s9k_mm_safety_sft_sc_reviewed_20261210 | 视觉推理 |  |  |  |  | thinking |  |  |  | Image Reasoning | nemotron_s9k_mm_safety_sft | image | andrewwan | 49,558 | 10 | 47175-47184 | 是 |
| blender_video_to_3d_v6 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  | 旧版本 | Capability Trajectory | blender_video_to_3d | image | kangxuey | 23,605 | 4 | 47185-47188 | 是 |
| agentic_robotics_dsh_solve_libero_20261212 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  | 旧版本 | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 12,956 | 8 | 47189-47196 | 是 |
| agentic_robotics_dsh_solve_libero_div_20261212 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  | 旧版本 | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 12,956 | 8 | 47197-47204 | 是 |
| agentic_robotics_dsh_solve_simdojo_20261212 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 5,694 | 8 | 47205-47212 | 是 |
| agentic_robotics_dsh_solve_simdojo_div_20261212 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 5,694 | 8 | 47213-47220 | 是 |
| 3d_grounding_reasoning_200k_20261212 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） | thinking |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 200,000 | 49 | 47221-47269 | 是 |
| 3d_grounding_reasoning_200k_20261212_g3dfmt_v2 | Grounding |  | 3D 感知（深度 / 3D 框 / 3D 轨迹） |  | 模板（含近义改写） | thinking |  |  |  | 3D Grounding | cosmos3_3d_grounding | image | yangf | 200,000 | 49 | 47270-47318 | 是 |
| blender_video_to_3d_v7 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  | 旧版本 | Capability Trajectory | blender_video_to_3d | image | kangxuey | 23,366 | 4 | 47319-47322 | 是 |
| blender_video_to_3d_v8 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  | 旧版本 | Capability Trajectory | blender_video_to_3d | image | kangxuey | 33,655 | 6 | 47323-47328 | 是 |
| next_subtask_k1l | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 19,968 | 4 | 47329-47332 | 是 |
| next_subtask_part1_comp | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 11,256 | 3 | 47333-47335 | 是 |
| next_subtask_part1_v2 | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 21,040 | 5 | 47336-47340 | 是 |
| next_subtask_part1_dense | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 41,472 | 9 | 47341-47349 | 是 |
| agenttraj_kimi_image_editing_v9_12_ultra30_60p8k_sopv2 | Agentic | 图像编辑 agent |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agenttraj_kimi_image_editing | image | fferroni | 60,783 | 13 | 47350-47362 | 是 |
| roboflow_hubble_v2_ood_v5_reference | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 47363-47372 | 是 |
| roboflow_hubble_v2_industrial_v5_reference | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 47373-47382 | 是 |
| roboflow_hubble_v2_ood_v5_reference_dec16 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 259 | 1 | 47383 | 是 |
| roboflow_hubble_v2_industrial_v5_reference_dec16 | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 1,999 | 1 | 47384 | 是 |
| roboflow_hubble_v2_ood_v5_train | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 656,099 | 14 | 47385-47398 | 是 |
| roboflow_hubble_v2_industrial_v5_train | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 659,497 | 14 | 47399-47412 | 是 |
| roboflow_hubble_v2_ood_v5_train_dec16 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 351 | 1 | 47413 | 是 |
| roboflow_hubble_v2_industrial_v5_train_dec16 | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 2,477 | 1 | 47414 | 是 |
| roboflow_hubble_v2_ood_v5b_train | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 656,450 | 14 | 47415-47428 | 是 |
| roboflow_hubble_v2_industrial_v5b_train | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 661,974 | 14 | 47429-47442 | 是 |
| robotics_2d_keypoints_v1_pointing | Grounding |  | 机器人 / 具身 |  |  |  |  |  |  | 2D Grounding | robotics_2d | image | parisz | 1,014,760 | 21 | 47443-47463 | 是 |
| robotics_2d_keypoints_v1_bbox | Grounding |  | 机器人 / 具身 |  |  |  |  |  |  | 2D Grounding | robotics_2d | image | parisz | 238,359 | 5 | 47464-47468 | 是 |
| robotics_2d_keypoints_v1_free_space | Grounding |  | 机器人 / 具身 |  |  |  |  |  |  | 2D Grounding | robotics_2d | image | parisz | 71,901 | 2 | 47469-47470 | 是 |
| blender_video_to_3d_v9 | Agentic |  |  |  | 固定 prompt | thinking + tool call |  |  |  | Capability Trajectory | blender_video_to_3d | image | kangxuey | 33,655 | 6 | 47471-47476 | 是 |
| multiref_gen_macro_filtered_0717_filter_mvimgnet_dl3dv_opensubject_fix_fireredimageedit_1217 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 349 | 1 | 47477 | 是 |
| roboflow_hubble_v2_industrial_v6_reference | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 47478-47487 | 是 |
| roboflow_hubble_v2_industrial_v6_train | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 659,611 | 14 | 47488-47501 | 是 |
| aa3d_prod_v2_0_4 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | aa3d_prod_v2_0_4 | image | zhengfeik | 65,939 | 129 | 47502-47630 | 是 |
| roboflow_hubble_v2_ood_v6_reference | Grounding |  |  |  | 模板（含近义改写） |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 500,000 | 10 | 47631-47640 | 是 |
| multiref_gen_mico_filtered_0710_filter_vitonhd_fix_fireredimageedit_1217 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 63,292 | 13 | 47641-47653 | 是 |
| roboflow_hubble_v2_ood_v6_train | Grounding |  |  |  |  |  |  |  |  | 2D Grounding | roboflow_hubble | image | parisz | 655,878 | 14 | 47654-47667 | 是 |
| multiref_gen_macro_filtered_0717_filter_mvimgnet_dl3dv_opensubject_fix_fireredimageedit_origsize_1218 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 349 | 1 | 47668 | 是 |
| perception_agentic_dsh_qwen_v10 | Agentic |  |  |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | perception_agentic_dsh_qwen | image | haotzhang | 488,175 | 98 | 47669-47766 | 是 |
| pb1217_magazines | VQA |  |  |  |  |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 29,012 | 1 | 47767 | 是 |
| pb1217_p1234 | VQA |  |  |  |  | thinking |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 4,869,130 | 98 | 47768-47865 | 是 |
| pb1217_shortboard | VQA |  |  |  |  | thinking |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 1,189,998 | 24 | 47866-47889 | 是 |
| pb1217_wave1_hf | VQA |  |  |  |  | thinking |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 2,908,882 | 59 | 47890-47948 | 是 |
| pb1217_depth3d | VQA |  |  |  |  |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 1,054,411 | 22 | 47949-47970 | 是 |
| pb1217_puzzlegen_v2_open_images_v7 | VQA |  |  |  |  |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 166,005 | 4 | 47971-47974 | 是 |
| pb1217_b8_thinking | VQA |  |  |  |  | thinking |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 1,030,182 | 21 | 47975-47995 | 是 |
| pb1217_b9 | VQA |  |  |  |  | thinking |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 1,044,114 | 21 | 47996-48016 | 是 |
| pb1217_b10_fg | VQA |  |  |  |  | thinking |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 1,083,831 | 22 | 48017-48038 | 是 |
| pb1217_derived_p01_p02 | VQA |  |  |  |  |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 264,636 | 6 | 48039-48044 | 是 |
| pb1217_grounding_v5 | VQA |  |  |  | 模板（含近义改写） |  |  | PerceptionBench |  | Visual QA | perceptionbench_1217 | image | sdharur | 269,791 | 6 | 48045-48050 | 是 |
| pb1217_mlcqa | VQA |  |  |  | 有限模板池 |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 3,520,000 | 71 | 48051-48121 | 是 |
| pb1217_persian_ocr | VQA |  |  |  | 固定 prompt |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 1,299,994 | 26 | 48122-48147 | 是 |
| pb1217_khmer_math | VQA |  |  |  | 固定 prompt |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 100,401 | 3 | 48148-48150 | 是 |
| pb1217_openhand | VQA |  |  |  | 固定 prompt |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 54,461 | 2 | 48151-48152 | 是 |
| pb1217_wave2_b1 | VQA |  |  |  |  |  |  | PerceptionBench |  | vqa | perceptionbench_1217 | image | sdharur | 2,574,860 | 52 | 48153-48204 | 是 |
| multiref_gen_mico_filtered_0710_fix_vitonhd_fireredimageedit_1218 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 116,681 | 24 | 48205-48228 | 是 |
| multiref_gen_macro_filtered_0717_fix_mvimgnet_dl3dv_opensubject_fireredimageedit_1218 | 生成 | 多参考图生成 |  |  |  |  |  |  |  | multi_reference_image_generation | multi_reference_image_generation | image | mins | 94,731 | 19 | 48229-48247 | 是 |
| agentic_robotics_stirrup_libero_20261218 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_stirrup | image | anghu | 2,552 | 5 | 48248-48252 | 是 |
| agentic_robotics_dsh_solve_libero_20261213 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 12,997 | 8 | 48253-48260 | 是 |
| agentic_robotics_dsh_solve_libero_div_20261213 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 12,997 | 8 | 48261-48268 | 是 |
| agentic_robotics_dsh_solve_simdojo_div_20261213 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 3,943 | 6 | 48269-48274 | 是 |
| agentic_robotics_dsh_solve_simdojo_20261213 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_dsh_solve | image | anghu | 3,943 | 6 | 48275-48280 | 是 |
| agentic_robotics_stirrup_simdojo_20261218 | Agentic |  | 机器人 / 具身 |  | 模板（含近义改写） | thinking + tool call |  |  |  | Capability Trajectory | agentic_robotics_stirrup | image | anghu | 3,680 | 16 | 48281-48296 | 是 |
| next_subtask_part2_v2 | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 8,321 | 2 | 48297-48298 | 是 |
| next_subtask_part1_v1 | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 21,040 | 5 | 48299-48303 | 是 |
| next_subtask_list_k1 | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 51,200 | 11 | 48304-48314 | 是 |
| cap072_k8vc102400_v3t100 | Agentic |  |  |  | 模板（含近义改写） | thinking |  |  |  | Capability Trajectory | visual_action_critic | image | yihongs | 102,396 | 21 | 48315-48335 | 是 |
| cap072_k7tct51200_v3t00 | Agentic |  |  |  | 模板（含近义改写） |  |  |  |  | Capability Trajectory | visual_action_critic | image | yihongs | 51,200 | 11 | 48336-48346 | 是 |
| next_subtask_part13_thinking | Agentic |  |  |  | 模板（含近义改写） | thinking |  |  |  | Capability Trajectory | robotics_next_subtask | image | yihongs | 20,621 | 5 | 48347-48351 | 是 |

## 数据丢失：datasets 表登记但主表没有数据

datasets.lance 有登记、conversations 表里没有任何行，ingestion 没完成或报错，不进入任何统计：16 个数据集。

| dataset_name | data_collection | ingestion_status |
|---|---|---|
| Object365_multi_category_detectionv3_locate_anything_rinsed_v8_dedup | cosmos3_2d_grounding | ingestion_in_progress |
| Openimages_multi_category_detectionv3_locate_anything_rinsed_v8_dedup | cosmos3_2d_grounding | ingestion_in_progress |
| avp_hl_v0126_full554_mr8648_natterm_exact554089_shard_candidate_20260820_v1 | avp_hl_v0126_full554_mr8648_natterm_exact554089_shard_candidate_20260820_v1 | ingestion_error |
| avp_hl_v0126_full554_mr8648_natterm_exact554089_visualizer_20260814_v1 | avp_hl_v0126_full554_mr8648_natterm_visualizer_20260814_v1 | ingestion_in_progress |
| camera_moving_old_100k_gpt55_general_v2_no_camera_two_part_v0 | cosmos3_video | ingestion_in_progress |
| cosmos_upsampler_sft_heghbalzadeh_i2v_probe_1778740905 | cosmos_upsampler_sft | ingestion_error |
| live_whisperx_526k | cosmos3_video | ingestion_in_progress |
| llava_video_178k_0_30_s_perceptiontest_mc_qa_single_conv | cosmos3_video | not_started |
| metropolis_its_20251119_distill_qwen3p5_rej_v0 | cosmos_reason2 | ingestion_in_progress |
| molmo2_ask_model_anything_humanqa | cosmos3_video | not_started |
| multiref_gen_mico_filtered_0710_filter_vitonhd_fix_fireredimageedit_origsize_1218 | multi_reference_image_generation | ingestion_in_progress |
| roboflow_hubble_ood_delivered_v4_selective | roboflow_hubble | reset_in_progress |
| robometer_v0_preference_instruction_negative | reasoner_capabilities | ingestion_in_progress |
| robometer_v0_success_detection | reasoner_capabilities | ingestion_in_progress |
| vcf_vqa_tgif_action_20k | cosmos3_video | ingestion_in_progress |
| vcf_vqa_tgif_count_27k | cosmos3_video | ingestion_in_progress |

另有 91 个 data_collection = benchmarks 的数据集同样不在 conversations 表，但 ingestion 已完成、数据在 benchmarks.lance，不算丢失。

## 说明

- conversation 数是逐 fragment 实际读出的行数（已扣除 deletion），不是 datasets 表登记的 num_conversations。
- fragment ID 不连续：被删除或 compaction 合并的 fragment 不再出现，所以 fragment 总数小于最大 ID + 1。
- 生成：`scripts/vlm_data/vlmdb_fragment_stats.py`（扫描，支持 `--resume_json` 增量，只重扫新增或有变动的 fragment）+ `scripts/vlm_data/vlmdb_trace_probe.py`（抽样检测 thinking / tool call / text only）+ `scripts/vlm_data/vlmdb_version_dups.py`（版本家族 + media_key 重复验证）+ `scripts/vlm_data/vlmdb_bench_overlap.py`（疑似同源数据集和 benchmark 的媒体 sha256 比对）+ `scripts/vlm_data/vlmdb_midtrain_recipe.py`（midtrain SC / LC 配方）+ `scripts/vlm_data/vlmdb_template_probe.py`（抽样判断 prompt / 回答的模板程度）+ `scripts/vlm_data/vlmdb_media_probe.py`（抽样 media_files 判断媒体类型）+ `scripts/vlm_data/vlmdb_audio_probe.py`（抽样视频用 ffprobe 查音轨）+ `scripts/vlm_data/build_vlmdb_status_report.py --trace_json --dup_json --overlap_json --midtrain_json --template_json --media_json --audio_json`（出报告）。

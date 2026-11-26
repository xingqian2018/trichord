# Editing 表原始源图候选

在 image_edit_pairs 中，主表 image_meta_table_full 里没有、且不是模型生成的原始源图

去掉已在主表、ms_coco、模型生成源图、工业小众图之后，剩余 17 个 source：第一档 10 个（5,055,255 行），第二档 7 个（3,666,165 行）。

## 第一档：确认是真实源图

| source_dataset | 行数 | 短边中位数 | 面积中位数 (MP) | 短边≥1k 占比 | 编辑对数据集 | 源图路径 | 判断依据 |
|---|---|---|---|---|---|---|---|
| imgedit_singleturn | 1,685,894 | 832 | 1.06 | 0% | imgedit_singleturn_kimi_k3_v18_qwen_image_2p1 | aligned_sources/*.jpg | ImgEdit 真实源图的对齐副本；Qwen-Image-2.1 只负责生成编辑后的图 |
| nhr_edit | 1,431,022 | 880 | 1.04 | 4% | nhr_edit_kimi_k3_v18_qwen_image_2p1 | aligned_sources/*.jpg | NHR-Edit 真实源图的对齐副本；Qwen-Image-2.1 只负责生成编辑后的图 |
| NHR-Edit-part2 | 361,625 | 896 | 0.98 | 8% | nhr_edit | nhr_edit/media/v0/part2/*.tar | nhr_edit_import_v0，直接导入的原版 |
| NHR-Edit | 358,463 | 896 | 0.98 | 4% | nhr_edit | nhr_edit/media/v0/part1/*.tar | nhr_edit_import_v0，直接导入的原版 |
| omniedit | 518,262 | 832 | 1.04 | 12% | omniedit_kimi_k3_v18_qwen_image_2p1 | aligned_sources/*.jpg | OmniEdit 真实源图的对齐副本；Qwen-Image-2.1 只负责生成编辑后的图 |
| OmniEdit | 259,171 | 816 | 1.00 | 21% | omniedit | omniedit/single_prompt_v1/media/*.tar | omniedit_openimages_import_v1，源图来自 OpenImages |
| HumanEdit | 5,751 | 1080 | 1.17 | 67% | humanedit | humanedit/media/*.tar | humanedit_import_v1，直接导入的原版，量小 |
| VINS-120K-nano-consistent | 22,199 | 3412 | 17.47 | 100% | vins_120k_nano_consistent | vins_120k_nano_consistent/media/v0/*.tar | vins_120k_nano_consistent_import_v0，真高分辨率，量小，样本只有 6 张 |
| InstructPix2Pix-CLIP-filtered | 313,010 | 512 | 0.26 | 0% | instructpix2pix_clip_filtered | instructpix2pix_clip_filtered/media/v0/*.tar | 直接导入的原版，但分辨率只有 512 |
| X2Edit/bagel | 99,858 | 512 | 0.26 | 0% | x2edit | x2edit/bagel_english_v2/media/*.tar | x2edit_bagel_english_v2，直接导入的原版，但分辨率只有 512 |

## 第二档：无法确认，需要看图

| source_dataset | 行数 | 短边中位数 | 面积中位数 (MP) | 短边≥1k 占比 | 编辑对数据集 | 源图路径 | 判断依据 |
|---|---|---|---|---|---|---|---|
| omni_qwenimage | 921,213 | 784 | 1.02 | 17% | chronoedit_20260212_omni_qwenimage | chronoedit_all_data_20260212/omni_qwenimage | 名字里的 qwenimage 可能指源图，也可能指编辑图，表里没有字段能区分 |
| anyedit_qwenimage | 1,273,960 | 512 | 0.26 | 33% | chronoedit_20260212_anyedit_qwenimage | chronoedit_all_data_20260212/anyedit_qwenimage | 同上；另外分辨率只有 512 |
| cosmos_high_quality | 415,744 | 840 | 1.38 | 17% | chronoedit_20260212_cosmos_high_quality | chronoedit_all_data_20260212/cosmos_high_quality | 可能是视频帧，也可能是 Cosmos 生成的，无法确认 |
| laion_lvis | 439,232 | 1024 | 1.05 | 75% | ultraedit_kimi_k3_v18_qwen_image_2p1 | ultraedit/media/v1 与 model_distillation/.../sources | UltraEdit 数据；名字像真实数据集，但图是整齐的 1024×1024，不确定是不是真实原图 |
| textcaps | 234,656 | 1024 | 1.05 | 100% | ultraedit_kimi_k3_v18_qwen_image_2p1 | ultraedit/media/v1 与 model_distillation/.../sources | 同上，与 ms_coco 同一批来源 |
| vizwiz_caption | 264,616 | 512 | 0.26 | 25% | ultraedit_kimi_k3_v18_qwen_image_2p1 | ultraedit/media/v1 | 同上；另外分辨率只有 512 |
| flickr30k | 116,744 | 512 | 0.26 | 25% | ultraedit_kimi_k3_v18_qwen_image_2p1 | ultraedit/media/v1 | 同上；另外分辨率只有 512 |

## 已排除

| 排除原因 | 行数合计 | source 数 | source_dataset | 说明 |
|---|---|---|---|---|
| 已在主表 image_meta_table_full | 13,205,884 | 2 | coyo_700m、datacomp_1b | 按 source 名字判断，主表已有 |
| 用户指定不要 | 4,530,438 | 1 | ms_coco | 与 laion_lvis、textcaps 同属 UltraEdit 来源 |
| 源图是模型生成的 | 2,224,922 | 6 | qwenimage_autosdg_character_consistency_v2、qwenimage_autosdg_text、qwenimage_autosdg_character_consistency_v1、qwenimage_autosdg_style、wan_sdg、wan_fusionx_sdg | 名字中的 autosdg、wan_sdg 表示由 Qwen-Image 或 Wan 自动合成源图 |
| 工业缺陷、仿真等小众图 | 611,957 | 28 | robustad_metalparts、robustad_metalparts_defect_inject、phone_screen、phone_screen_defect_inject、mulsen_ad、mulsen_ad_defect_inject、anomalygen、magnetic_tile、magnetic_tile_defect_inject、gas_pipelines、gas_pipelines_defect_inject、damsegment、damsegment_defect_inject、concrete400、concrete400_defect_inject、weld_quality_inspection、weld_quality_inspection_defect_inject、TILDA-OBB、tilda_obb、tilda_obb_defect_inject、WFDD、wfdd、wfdd_defect_inject、pcb-aoi、digdag_v2、dig_dag、odp_sim2real、odp_v2 | 电子板、金属件、屏幕、管道、焊缝等垂直领域图 |
| 其他小众 | 257,512 | 4 | rendering、driving_transfer_sdg、agibot、PA-100K | 渲染、驾驶迁移、机器人、行人属性图 |
| 没有源图 | 4,177,786 | 1 | highquality_20260515_all | 视频帧对，source_image_uri 为空 |

## 说明

- 数据来自 `gs://nv-00-10206-lancedb/prod/image/image_edit_pairs.lance`（版本 7179，共 33,729,919 行），按 `source_dataset` 统计；筛选对象是编辑前的原始源图，不是编辑后的图。
- 行数是编辑对行数，同一张源图可能出现在多行里，去重后的源图数会更少，这里没有去重。
- 分辨率是对每个 source 抽样 5–24 张图后读出图片头得到的真实宽高，样本很小，只能看趋势。
- `aligned_sources` 是蒸馏流程里存的对齐副本，大小都落在约 1MP，很可能被缩放过，原图分辨率不一定是这个值。
- 已在主表的判断只按 `source_dataset` 名字比对（主表取 `lancedb_fragid_mapping_20261028` 的 60 个 source），没有比对图片内容。
- 可视化页面：`scripts/visualizer/edit_source_viewer.py`，用于抽样查看每个 source 的源图。

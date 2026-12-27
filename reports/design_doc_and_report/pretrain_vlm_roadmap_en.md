# General VLM Tasks: Data, Models, Benchmarks

2026-12-16

## TL;DR

- **Design doc:** [Design Doc: Cosmos4 Multimodal VL Pre-training](https://docs.google.com/document/d/1vF4czttXE2u1CS4PsMI53j8UgLgFBjc_iPUxfkFQdSA/edit) (2026-12)
- **Benchmarks (priority):** basic captioning plus frontier/general VLM benchmarks (no Metropolis), a caption spec, and an overall study.
- **Goal:** fine-tune the C4 LLM so it has strong basic visual ability. General knowledge includes the other specialized skills (counting → smaller regions → OCR → … → 3D → robot).
- **Scope:** this doc covers only this month (through ~mid-January 2027).
- **General data:** three types: captions, interleaved image-text, and VQA.
- **Models:** attach a ViT to the C4 LLM and add a VLM training stage aligned with pretraining, and use it for data ablations.
- **Owners so far:** @Xingqian Xu (caption data), @Ruipu Luo, @Yatian Pang (interleaved and video caption), @Haotian Zhang (VQA), @Boxiang Wang et al. (benchmarks); full split in §5.

## 1. Motivation and Goals

The two areas of a VLM:

1. **General knowledge:** broad knowledge of the visual world, learned from large-scale captions, interleaved documents and VQA. **But our current data volume is severely insufficient.**
2. **Specialized skills:** specific abilities, taught mainly through targeted VQA data: counting, smaller regions, OCR, …, 3D and robot.

**Purpose:** fill in and expand general VLM data, set up benchmarks, verify the gains through experiments, and compare rigorously against N4-Super-VL.

## 2. Data

### 2.1 Data types and target scale

| Data type | Sources | Target scale | Owner |
|---|---|---|---|
| Interleaved image-text | webpages, arXiv papers, video | ~20T tokens | @Ruipu Luo, @Yatian Pang |
| VQA (incl. OCR) | distillation on existing images; skill-specific data (§2.2) | ~4T tokens | @Haotian Zhang |
| Captions | existing image corpus (re-captioned and resampled) | 500M + 500M pairs, ~0.3T tokens | @Xingqian Xu |

### 2.2 Specialized skills (VQA coverage)

The third column below is a **[proposal]** for where each skill's data could come from first.

| Skill | What it covers | Proposed first data route [proposal] |
|---|---|---|
| Counting | how many objects of a kind | distill counting QA on existing images, checked against detector counts |
| Smaller region | region-level understanding: a box or crop, referring expressions, small objects | region captions and QA generated from crops and boxes |
| OCR | reading scene text and documents, then reasoning over it | text-dense images found by the taxonomy's scene-text tags; rendered arXiv pages |
| 3D | depth, spatial layout, multi-view consistency | TBD |
| Robot | embodied understanding: affordances, actions, trajectories | TBD |

### 2.3 Possible data sources

This month uses only data we already have:

- **Distillation:** label images we already have with a strong teacher VLM to produce captions and VQA. The teacher's license has to allow this.
- **Resampling:** reselect from the existing corpus along these axes: category, generalization, semantics, scenes, size/quality. The existing taxonomy (`taxonomy_tag_v0_subcategory`) and quality scores (Q-Judger, aesthetic score) can drive it.
- **SOP:** use the template.

## 3. Model Study and Training

Tune on top of the C4 LLM. Choose and attach a ViT. Add a VLM training stage after the C4 LLM checkpoint, with a recipe aligned to pretraining. Use it as the proxy model for data ablations.

### 3.1 Existing work: two-stage multimodal midtraining (@Shijie Wang, @Xuan Li)

Doc: [Design Doc: Two-stage training of multi-modal midtraining](https://docs.google.com/document/d/1SSan9v7BvcFMUwHW_rUt4zYTXHbQZ7LqYhG8NJzyXFk/edit) (2026-12)

Starts from `cosmos4_super_reasoner_init`: a 1,000-step alignment stage, then a short-context and a long-context stage. Each stage inherits only the previous stage's weights. 512 nodes, 2,048 GPUs, 22,896 steps, about 1.12T tokens in total.

| Stage | What trains | Optimizer and LR | Data | Result |
|---|---|---|---|---|
| Alignment (1,000 steps) | Vision merger, deepstack mergers, audio projector only; decoder and encoders frozen | AdamW 5e-4 | 030_101 vision-audio mixture | Val 2.06 → 0.84; next stage starts at 0.62 (0.95 without alignment) |
| Short context (17,672 steps) | All parameters; 16k packs, CP1 | Decoder MuonH 1e-3; vision and audio towers AdamW 1e-4 | 240.8M conversations, 565.9B tokens; vision is 69% of tokens | No loss spikes; val 0.44 → 0.353 |
| Long context (4,224 steps) | All parameters; 256k packs, CP4 | Half the LR (5e-4 / 5e-5) | 41.9M samples, 553.8B tokens; new long data : short-context replay = 2 : 1 | Val 0.69 → 0.585, no spikes |

**Main findings:**

- **Alignment is needed.** Before training the decoder cannot read media: loss 1.27 on text-only, 3.28 on images, 6.33 on video. Training the adapters alone first puts both loss step-downs in a frozen-decoder stage, so later stages start clean.
- **The decoder needs MuonH.** The C4 decoder was pretrained norm-preserving; AdamW is stable only at 2e-5. At equal data and steps, MuonH 1e-3 is about 0.04 lower in val.
- **Stratified packing for long context.** Every step gets the same length mix: train-loss jitter drops about 4.5x, 7% fewer steps, equal or better val.
- **Benchmarks:** mean of 15 goes from 49.3 (Cosmos3.5 Super 231_lc) to 54.8 after short context and 55.2 after long context, ahead on 14 of 15. Most of the gain is already there after short context. The long-context checkpoint was released as Cosmos4-Super-Reasoner-1130.
- **Limits:** backbone, data and optimizer all differ from the baseline, so the gain is not attributed to one factor; one evaluation per cell, no noise estimate.

## 4. Benchmarks

Benchmark panels are owned by @Boxiang Wang, @Xingqian Xu, @Ruipu Luo, @Yatian Pang, with reference to the N4 test sets and harness; baseline comparison by @Ke Ding, @Shumian Xin.

### 4.1 VLM general

https://docs.google.com/spreadsheets/d/1fiHYX2My6FUG-UjUqxqY2KAJ41R55htacNoSVOfaZqs/edit

| Category | Benchmark | Description |
|---|---|---|
| General understanding | MMBench_DEV_EN_V11 `Xuan` `N4` | Shanghai AI Lab multiple-choice suite over about 20 ability dimensions (perception, reasoning, etc.), scored with CircularEval (shuffled options) to stop lucky guesses; English dev split v1.1. |
|  | RealWorldQA `Xuan` `N4` | Released by xAI: real-world photos (many from vehicle cameras), testing spatial understanding and common sense in real scenes. |
|  | CVBench `Xuan` `N4` | From Cambrian-1, built from COCO, ADE20K, Omni3D annotations: 2D (spatial relation, counting) and 3D (depth order, relative distance). |
|  | MMMU_Pro_10c `Xuan` | Harder MMMU: college-level multi-discipline questions, text-only-answerable ones removed, options expanded to 10 (10c). |
|  | HallusionBench `Xuan` `N4` | Hallucination: language-prior hallucination and visual illusion, mostly yes/no, often paired original vs edited images. |
| Math and reasoning | MathVision `Xuan` `N4` | MATH-Vision: problems with figures from real math competitions, graded by subject and difficulty. |
|  | LogicVista `Xuan` `N4` | Logical reasoning in visual contexts: inductive, deductive, numerical, spatial, mechanical, etc. |
|  | BabyVision_avg3 `Xuan` `N4` | Basic language-free visual skills (fine-grained discrimination, tracking, spatial, patterns) that young children have and models often miss; avg3 is likely a 3-run average (to confirm). |
| Counting | CountBenchQA `Xuan` | From CountBench ("Teaching CLIP to Count"): count objects in natural images, counts 2–10. |
| OCR, documents and charts | OCRBench_v2 `Xuan` `N4` | Comprehensive OCR suite, English and Chinese: text recognition, text localization, document parsing, text-centric reasoning, etc. |
|  | InfoVQA_VAL `Xuan` | InfographicVQA: QA on infographics (mixed text, charts, layout), scored with ANLS; val split. |
|  | AI2D_TEST `Xuan` | AI2 grade-school science diagrams (food chains, life cycles, etc.), multiple choice; test split. |
| Grounding and detection | gRefCOCO | Extension of RefCOCO (GRES/GREC, Henghui Ding's group at NTU): an expression may refer to several objects (output a set of boxes) or to none (output nothing, i.e. reject), testing multi-target grounding and hallucination. |
|  | ODinW13 `Xuan` | Object Detection in the Wild (from GLIP): 13 Roboflow detection datasets, mAP per dataset then averaged. |
| Perception | PerceptionBench `Xuan` | Fine-grained visual perception, grouped by tag (Grid, Table, Bar Chart, Dot, Cube Stack, Arrows, Intersection Points, etc.), with a 330-question counting subset; official judge is GPT-oss-120B. |
|  | SparBench `Xuan` | SPAR-Bench ("From Flatland to Space"): single- and multi-view spatial perception and reasoning: depth, distance, object relations, camera pose, etc. |
|  | TimeLens `Xuan` | Video temporal grounding: given a description, output its start/end time; re-annotated Charades-STA, ActivityNet Captions, QVHighlights, averaged. |
| Robotics and embodied reasoning | ERQA `Xuan` `N4` | Embodied reasoning multiple-choice set released by Google DeepMind with Gemini Robotics, about 400 questions: spatial relations, trajectory, action, state estimation, task reasoning, pointing, multi-view, etc. |

The grouping is ours, by capability; in Xuan's sheet all 23 sit under a single General category. SparBench and TimeLens were added later by Xuan; his Leaderboard puts them under Perception. ERQA sits under Robotics in Xuan's sheet. gRefCOCO is our choice: it replaces RefCOCO from Xuan's sheet and is on neither Xuan's nor the N4 list.

`Xuan` means it comes from Xuan's sheet; `N4` means it is also on the N4 list.

#### VLM general P1

| Category | Count | Benchmarks |
|---|---|---|
| Spatial, depth and 3D | 4 | BlinkSpatial `Xuan`<br>BlinkDepth `Xuan`<br>MetricDepthMini10p `Xuan`<br>WildDet3D_Bench `Xuan` |
| Video and temporal grounding | 1 | MVBench_2fps64f `Xuan` |

### 4.2 N4 eval

Nemotron keeps its own benchmark list, tiered P0 / P1. The N4 Super VL list was not found; the latest public release is Nemotron 3.5 Super VL (120B-A12B), and the table below is taken from the "P0 Benchmarks" tab of its [Nemotron 3.5 Super VL Overall Tracker](https://docs.google.com/spreadsheets/d/1i6VAaub-JSDAZvLpyI8w8kKGYM1nUNBYcl-AxcAg-Ls/edit), vision items only. For N4, what exists is the N4 Ultra P0 multimodal set in [Measuring the Right Capabilities for Nemotron](https://docs.google.com/document/d/1nXNbk_GtWdP5rmOjx2eIkQkusQmTMSGZdoFS3C-Ufrs/edit): Chart2Code, ChartQA-Pro, MMMU-Pro, OCRBenchV2, VideoMME2.

| Capability | P0 (optimized) | P1 (measured only) |
|---|---|---|
| Overall understanding | MMStar, **RealWorldQA**, **CVBench** | **MMBenchEN-DEV-v1.1**, MMMU, MMMU Pro, **HallusionBench**, CV-Bench 2D |
| Math and reasoning | **MathVision**, **LogicVista**, **BabyVision** | MathVista-Mini, DynaMath |
| Counting | — | CountBench |
| OCR and documents | **OCRBenchV2**, OCR reasoning, MMLongBench-Doc | OCRBench, CC-OCR, DocVQA, InfoVQA |
| Charts | CharXiv (RQ / DQ), ChartMuseum, ChartQA Pro | ChartQA |
| High resolution and detail | HRBench-8K, V* (without code), Dense200 | — |
| Grounding and spatial | — | RefCOCO, RefDrone, RefSpatialBench, EmbSpatialBench |
| Robotics and embodied reasoning | — | **ERQA** |
| Video | VideoMME (w/o subtitles), VideoMME2 | LVBench, MLVU, VideoMMMU |
| GUI and visual agents | OSWorld-Verified, ScreenSpot Pro, WebArena, WebVoyager | VisualWebArena, VideoWebArena, Vision2Web, SWE Bench Multimodal, ClawMultimodal-101 |
| VL safety | Dehumanization, RTVLM, VLGuard | — |

**Bold** marks benchmarks that are also in VLM general or Xuan specialized P0 (same name after normalization).

Compared with VLM general: 8 of our 23 are the same benchmark as on the Nemotron list (MMBench, MathVision, RealWorldQA, CVBench, OCRBench_v2, LogicVista, HallusionBench, BabyVision; ignoring only case, spaces and underscores). Nemotron's P0 weight is on charts, long documents, high resolution, video and GUI agents, which our VLM general barely covers.

### 4.3 Xuan general / Xuan specialized P0 / P1

Source: Cosmos 4 Experiment, maintained by @Xuan Li

https://docs.google.com/spreadsheets/d/1fiHYX2My6FUG-UjUqxqY2KAJ41R55htacNoSVOfaZqs/edit

#### Xuan general (Mid Training Ultra)

| Category | Count | Benchmarks |
|---|---|---|
| General understanding | 5 | MMBench_DEV_EN_V11<br>RealWorldQA<br>CVBench<br>MMMU_Pro_10c<br>HallusionBench |
| Math and reasoning | 3 | MathVision<br>LogicVista<br>BabyVision_avg3 |
| Counting | 1 | CountBenchQA |
| OCR, documents and charts | 3 | OCRBench_v2<br>InfoVQA_VAL<br>AI2D_TEST |
| Grounding and detection | 2 | RefCOCO<br>ODinW13 |
| Spatial, depth and 3D | 4 | BlinkSpatial<br>BlinkDepth<br>MetricDepthMini10p<br>WildDet3D_Bench |
| Video and temporal grounding | 4 | MVBench_2fps64f<br>TimeLens_Charades<br>TimeLens_ActivityNet<br>TimeLens_QVHighlights |
| Perception | 1 | PerceptionBench |

The grouping is ours, by capability; in Xuan's sheet all 23 sit under a single General category.

#### Xuan specialized P0: understanding metrics (Leaderboard)

| Category | Count | Benchmarks |
|---|---|---|
| Perception | 4 | PerceptionBench<br>WildDet3D_Bench<br>SparBench<br>TimeLens(average) |
| Robotics | 3 | ERQA<br>RoboRewardBench<br>WGO-Bench(average) |
| Smart Infrastructure | 4 | VANTAGE(average)<br>IndustrialAOI(average)<br>IndustryASM(average)<br>RoboflowDet |
| Driving | 2 | LingoQA<br>AVMVR(average) |
| Multi-view understanding | 2 | Multi-view (AllAngle)<br>Multi-view (MMSI) |

#### Xuan specialized P1: generation metrics (Leaderboard)

| Category | Count | Benchmarks |
|---|---|---|
| Multi-media gen | 18 | Open Loop Image upsampler<br>Open loop image generation with visual coding<br>Close loop image upsampler<br>video upsampler<br>Vision - semantic seg. (Cityscapes mIoU)<br>Vision - referring seg. (RefCOCOg cIoU)<br>Vision - instance seg. (SA-Co/Gold cgF1)<br>Open Loop Image Editing — PBenchEdit<br>Open Loop Image Editing — GEditBench v2<br>Open Loop Image Editing — ImgEdit<br>Close Loop Image Editing — PBenchEdit<br>Close Loop Image Editing — GEditBench v2<br>Close Loop Image Editing — ImgEdit<br>Close Loop Image Editing — Artificial Analysis v2<br>Open-loop Video Editing — Edit success<br>Open-loop Video Editing — Content preservation<br>Open-loop Video Editing — Temporal consistency<br>Open-loop Video Editing — Visual quality |
| 3D coding | 6 | AA3D Local<br>BpyBench (blender text-to-3D)<br>Video-to-3D BVB (20 videos) ↑<br>Video-to-3D BlenderWorld (15 videos) ↑<br>Video-to-3D PhysCodeGym (20 videos) ↑<br>Video-to-3D 4DCodeBench (20 videos) ↑ |
| Robotics | 5 | AA-Robotics Mockup<br>LIBERO-Pro<br>RoboLab<br>RoboDojo<br>RoboLab YAM |
| Multiview AV generation | 2 | I2V DOVER ↑<br>I2V CSE% ↓ |
| Multiview non-AV generation | 2 | I2V DOVER ↑<br>I2V CSE% ↓ |
| Multiview AV WSM transfer | 4 | WSM I2V DOVER ↑<br>WSM I2V CSE% ↓<br>WSM T2V DOVER ↑<br>WSM T2V CSE% ↓ |
| Multiview non-AV transfer | 16 | Depth I2V DOVER ↑<br>Depth I2V CSE% ↓<br>Depth T2V DOVER ↑<br>Depth T2V CSE% ↓<br>Seg I2V DOVER ↑<br>Seg I2V CSE% ↓<br>Seg T2V DOVER ↑<br>Seg T2V CSE% ↓<br>Edge I2V DOVER ↑<br>Edge I2V CSE% ↓<br>Edge T2V DOVER ↑<br>Edge T2V CSE% ↓<br>Blur I2V DOVER ↑<br>Blur I2V CSE% ↓<br>Blur T2V DOVER ↑<br>Blur T2V CSE% ↓ |

## 5. Named Owners

Per [Design Doc: Cosmos4 Multimodal VL Pre-training](https://docs.google.com/document/d/1vF4czttXE2u1CS4PsMI53j8UgLgFBjc_iPUxfkFQdSA/edit) (2026-12).

| Area | Owner |
|---|---|
| Image caption data | @Xingqian Xu |
| Interleaved image-text and video caption data | @Ruipu Luo, @Yatian Pang |
| VQA and specialized skills | @Haotian Zhang |
| Data volume and mixture | @Yatian Pang, @Ruipu Luo, @Xuan Li |
| Vision encoder selection | @Xuan Li |
| Attention and visual token efficiency | @Ruipu Luo, @Haotian Zhang |
| Training stages | @Boxiang Wang, @Runlong Liao, @Yatian Pang, @Ruipu Luo |
| Benchmark panels | @Boxiang Wang, @Xingqian Xu, @Ruipu Luo, @Yatian Pang |
| Baseline comparison | @Ke Ding, @Shumian Xin |
| Resource allocation | @Daniel Li, @Tsung-Yi Lin, @Ming-Yu Liu |


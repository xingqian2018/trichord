# cosmos 3p5 nemotron_3p5_sft_all_sources_284b 数据处理方式

2026-11-20 · 状态：处理方式已全部决定（第 7 章）。全量切词已完成并通过验收（2026-11-21 00:54，结果见 5.2 节）；teacher cache 已全部完成（2026-11-23 22:26，结果见 6.2 节）。

## 1. 数据是什么

| 项 | 内容 |
|---|---|
| 路径 | `/lustre/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/sft/nemotron_3p5_sft_all_sources_284b` |
| 来源 | Nemotron Super 3.5 SFT 的全部原始数据集，每个都完整，没有抽样、混合或加对话模板。2026-11-18 由 boxiangw 从 GCS `vlm-db-exports/nemotron-3p5-sft/` 拷来，大小和 ETag 已逐个文件核对（目录里的 `README.md`） |
| 规模 | 82 个来源、192 个文件、12,510,919 条记录、1,092.9 GB；Nemotron 表格统计 2.84e11 token；按 B 格式渲染后用 Qwen3 切出 **270,814,904,334 token**（第 5.2 节） |
| 用途（Boxiang 2026-11-20） | **不做我们的 SFT，并进预训练**；不要 chat template；teacher cache 按预训练的方式打（32K） |

| 类别 | 来源数 | 大小 | 记录数 | 典型样子 |
|---|---:|---:|---:|---|
| 推理 reasoning | 28 | 352.1 GB | 4,945,626 | 单轮：问题 + 推理 + 答案 |
| agent | 30 | 191.8 GB | 2,129,859 | 多轮：工具列表、几十次工具调用和返回 |
| 通用 general | 13 | 85.9 GB | 4,728,906 | 多轮聊天、指令遵循，带或不带推理 |
| 长上下文 LC | 11 | 463.1 GB | 706,528 | 一条几十万到上百万字符的用户消息（长文档 + 问题）+ 短答案 |

**和两份相近数据的区别：**

| 数据 | 内容 | 文字里有没有模板 | 用途 |
|---|---|---|---|
| 本数据 `sft/nemotron_3p5_sft_all_sources_284b` | Super 3.5 SFT 全部来源，结构化对话 | 没有 | 并进预训练 |
| `sft/nemotron_3p5_sft` | 从本数据抽出来的约 1,000 亿 token 训练 blend（Super 3.5 实际 SFT 用的） | 有，ChatML 写在文字里 | 不用 |
| `sft/cascade_qwen3_json` | Cascade 2 SFT，打包到 262,144 token 一行 | 有，Qwen3 模板已渲染进文字 | SFT 阶段（验证 SFT），另行处理 |

## 2. 数据格式

JSONL，一行一条记录，按来源分目录：`<来源>/part_NN.jsonl`。`long_context_pdf_translation.version.v1.0/part_00.jsonl` 里有 11 个空行，读的时候跳过。每条记录：

```json
{
  "messages": [
    {"role": "system",    "content": ""},
    {"role": "user",      "content": "What is the live temperature for Tokyo ...?"},
    {"role": "assistant", "content": "",
                          "reasoning_content": "We need to get live temperature using get_live_temp ...",
                          "tool_calls": [{"id": "call_f07d...", "type": "function",
                                          "function": {"name": "get_live_temp",
                                                       "arguments": "{\n  \"latitude\": 35.6895,\n  \"longitude\": 139.6917\n}"}}]},
    {"role": "tool",      "content": "{\"temperature\": 27.5}", "tool_call_id": "call_f07d..."},
    {"role": "assistant", "content": "The current temperature in Tokyo is **27.5 °C**.",
                          "reasoning_content": "We have returned a JSON-like text ..."}
  ],
  "tools":    [{"type": "function", "function": {"name": "get_live_temp", "description": "...", "parameters": {...}}}],
  "metadata": {"uuid": "...", "turn_token_count": [...], "all_turns_token_count": {...}},
  "processing_info": {"stages": ["reasoning_extraction", "leftover_think_tag_filter", "...", "token_counting"]},
  "filter_reason": null, "match_contexts": null, "matched_categories": null
}
```

- **完全结构化，文字里没有任何模板**：没有 `<|im_start|>` / `<|im_end|>`，也没有 `<think>`。推理在单独的 `reasoning_content` 字段里，工具调用是结构化的 `tool_calls`，参数是一段 JSON 字符串。
- 角色：system（常常是空字符串）、user、assistant、tool。工具返回是 `tool` 角色的消息，用 `tool_call_id` 指向它回答的那次调用。
- `processing_info.stages` 说明 Nemotron 已经做过：把推理从 `<think>` 里抽出来、过滤残留的 think 标签、去重、校验工具调用、检测复读等。冒烟测试的 4.76 亿 token 里，正文中出现标记字符串（`<|im_end|>`、`<think>` 之类的字面量）的只有 24 条消息。
- 部分来源的助手消息带训练用的字段（`weight`、`sft_target`、`reasoning_sft_target`），`metadata.train_turns_mask` 标出 SFT 时哪一轮算 loss。预训练每个 token 都训，这些字段不用。

## 3. 在 v3p5 计划里的位置：新品类

参照文档：[2026-10-31_dense_pretrain_teacher_cache_v3p5_final2](2026-10-31_dense_pretrain_teacher_cache_v3p5_final2.html)（下称"计划 2"）。按计划 2 的路径规则（"路径含 `sft` 即 H 类"），它会被归进 H 类（SFT / 推理 / 题库）。但它和 H 类已有数据有本质不同，**作为新品类单独处理**：

| | 计划 2 的 H 类（`ultra_v3_phase1_full` 的 117 个 SFT prefix） | 本数据 |
|---|---|---|
| 拿到时的样子 | Nemotron 已经渲染好的纯文本（N4 binidx 解码即得） | 结构化对话，要先渲染成文字 |
| 轮次 | 全部单轮："题目 → （思考）→ 答案" | 大量多轮 |
| 工具调用 | 0：全量 4,531 亿 token 里 `<tool_call>` / `<tool_response>` 一个都没有，计划 2 里工具 token 的规则是"以防万一" | agent 类 30 个来源；冒烟测试 4.76 亿 token 里有 58,216 次调用、57,605 次返回 |
| system / 工具列表 | 没有 | 有 |
| 长度 | 以短文为主 | 长上下文类占字节的 42 %，单篇最长约 130 万 token |
| 结构 token 的处理 | `Qwen3Encoder("sft")`：8 个结构 token 在文字里出现在哪里都切成单个 id | 结构由我们渲染时放进去：只有结构位置是单个 id，正文里的字面量一律当文字（第 4 章） |

计划 2 的 H 类形式（1.2 节）里，"完整思考块"（情况 2）和"纯文字版式"（情况 6）正好对应本数据单轮记录渲染出来的样子；多轮、工具调用、system 提示在已有数据里一种都没出现过。

## 4. 渲染规则：JSONL → 文本

### 4.1 原则

- **轻量的角色写法，不用对话模板的特殊 token**：每一轮标出说话人，但不放 `<|im_start|>` / `<|im_end|>`。角色名是普通文字，不是特殊 token。
- **结构 token 按位置放**（计划 2 第 2 章的原则："出现在正文里时是数据，按普通文字切；被数据格式用来表示结构时才合并成单个 id"）：

| id | token | 放在哪里 |
|---|---|---|
| 151667 / 151668 | `<think>` / `</think>` | 包住助手消息的 `reasoning_content` |
| 151657 / 151658 | `<tool_call>` / `</tool_call>` | 包住每一次工具调用 |
| 151665 / 151666 | `<tool_response>` / `</tool_response>` | 包住 `tool` 消息的内容 |
| 151643 | EOD | 每篇末尾，由代码追加；不加 BOS |

- **从字段里取出的所有文字都按计划 2 的 `general` 配置切**：26 个 added token 的字符串在正文里一律当普通文字。所以正文里引用的 `<|im_end|>`、`<think>`、`<|endoftext|>` 不会变成控制 id；而 `<|im_start|>` / `<|im_end|>` 这两个 id 在本数据里一次也不会出现。

### 4.2 每种消息怎么写

| 内容 | 写法 |
|---|---|
| 一条记录 | 一篇文档。每一轮以角色标签开头，轮与轮之间空一行（`⏎⏎`），篇尾 EOD |
| system | `System: 内容`；内容为空就不写 |
| 工具列表（记录的 `tools`） | `Tools:⏎` + 每个工具一行 JSON；放在 System 之后（没有 System 就放在最前面） |
| user | `User: 内容` |
| assistant | `Assistant: ` + `<think>⏎推理⏎</think>⏎`（有 `reasoning_content` 才写，推理首尾的空行去掉）+ 回答内容 + 每次工具调用 `⏎<tool_call>⏎{"name": …, "arguments": {…}}⏎</tool_call>` |
| tool | `Tool: <tool_response>⏎内容⏎</tool_response>` |
| 多轮 | 按消息顺序依次写；每一轮的推理都保留（预训练每个 token 都训，不看 `train_turns_mask`） |
| 丢掉的字段 | 工具调用的 `id`、`tool_call_id`（调用和返回的配对靠顺序体现）、`metadata`、`processing_info`、训练权重字段 |

### 4.3 角色写法：B（已定）

同一条记录（第 2 章的例子）的两种写法，2026-11-20 定为 **B**。

> 例子就是解码后的原样。其中 `<think>` `</think>` `<tool_call>` `</tool_call>` `<tool_response>` `</tool_response>` 各是**一个 token**（单个 id），最后的 `<|endoftext|>` 是代码追加的 EOD（151643）；角色名、`User:` 这类标签和冒号都是普通文字。

**A（未采用）：ChatML 的形状，去掉 `<|im_start|>` / `<|im_end|>`**（每轮第一行是角色名）：

```text
system
# Tools
{"type": "function", "function": {"name": "get_live_temp", ...}}
{"type": "function", "function": {"name": "get_random_joke", ...}}

user
What is the live temperature for Tokyo (using its latitude and longitude) right now?

assistant
<think>
We need to get live temperature using get_live_temp function. ...
</think>
<tool_call>
{"name": "get_live_temp", "arguments": {"latitude": 35.6895, "longitude": 139.6917}}
</tool_call>

tool
<tool_response>
{"temperature": 27.5}
</tool_response>

assistant
<think>
We have returned a JSON-like text with temperature 27.5 (presumably Celsius). Provide answer.
</think>
The current temperature in Tokyo is **27.5 °C**.<|endoftext|>
```

**B（采用）：`User:` / `Assistant:` 标签**：

```text
Tools:
{"type": "function", "function": {"name": "get_live_temp", ...}}
{"type": "function", "function": {"name": "get_random_joke", ...}}

User: What is the live temperature for Tokyo (using its latitude and longitude) right now?

Assistant: <think>
We need to get live temperature using get_live_temp function. ...
</think>
<tool_call>
{"name": "get_live_temp", "arguments": {"latitude": 35.6895, "longitude": 139.6917}}
</tool_call>

Tool: <tool_response>
{"temperature": 27.5}
</tool_response>

Assistant: <think>
We have returned a JSON-like text with temperature 27.5 (presumably Celsius). Provide answer.
</think>
The current temperature in Tokyo is **27.5 °C**.<|endoftext|>
```

| | A（ChatML 形状） | B（标签） |
|---|---|---|
| 说话人分界 | 清楚；"user"单独一行在正文里也可能出现 | 清楚；`User:` 开头很少和正文混淆 |
| 和 SFT 阶段的关系 | 角色名、换行布局和 ChatML 一一对应，SFT 时只多 `<\|im_start\|>` / `<\|im_end\|>` 两个标记 | 和 ChatML 是两套写法 |
| 常见程度 | 少见 | 开源数据转预训练时常用 |

采用 B：说话人一目了然，也是开源 SFT 数据转成预训练文本时的常见写法。

## 5. 切词

| 项 | 规则 |
|---|---|
| tokenizer | Qwen3-32B `tokenizer.json`（sha256 `aeb13307…`），自带 NFC，int32，一篇一条序列 |
| 特殊 id | 只可能出现第 4.1 节表里的 6 个结构 id（成对）和篇尾 EOD |
| 编号 | 每个源文件一个 prefix（共 192 个），输出第 i 篇 = 该文件第 i 个非空行；`data.src_offsets.npy` 记每篇在源文件里的字节偏移 |
| 输出 | 见下面 5.1 节 |
| 代码 | Dense-Pretraining-LMs `tools/data/sft_plain_tokenize/sft_plain_tokenize.py`（`plan` / `run` / `merge` / `verify` / `status`）和启动脚本 `sft_plain_tokenize.sbatch`（一个作业跑完全部步骤，CPU 节点） |
| 资源 | 约 326 个 worker 小时：8 个 CPU 节点（每个 56 个进程）约 1 小时，另加扫描、合并、验收 |

### 5.1 输出位置

全量切词：Slurm 作业 89541，2026-11-20 23:31 – 2026-11-21 00:54（1 小时 23 分），8 个 CPU 节点（cpu-short）。完成后所有 prefix 目录和顶层文件已设为只读。

| 内容 | 路径 |
|---|---|
| 根目录 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/` |
| 每个 prefix（共 192 个，一个源文件一个） | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/<来源>/<part_NN>/`：`data.bin` `data.idx`（Megatron indexed dataset，int32）、`data.src_offsets.npy`（每篇在源文件里的字节偏移）、`manifest.json`（来源、计数、各类结构 token 数、长度分布、tokenizer 和代码的 sha256） |
| 合计 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/summary.json`（全部和每个来源的文档数、token 数） |
| prefix 列表 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/blend.json`（给 teacher cache producer 读） |
| 验收结果 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/verify.json` |
| 切分计划 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/plan.json` |
| 中间文件（验收后可删） | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/_offsets/`、`/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/qwen3_tokenized/nemotron_3p5_sft_284b_plain/_parts/` |
| 日志 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/logs/sft_plain_tok/sft_plain_tok_89541.log` |
| 源数据（只读） | `/lustre/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/sft/nemotron_3p5_sft_all_sources_284b/` |

### 5.2 全量结果

| 项 | 数 |
|---|---:|
| prefix | 192 |
| 文档 | 12,510,919（= 源记录数，0 篇空文档） |
| token（含 EOD） | 270,814,904,334 |
| 带工具列表的记录 | 2,412,049 |
| 思考块 `<think>…</think>` | 27,392,141 |
| 工具调用 / 工具返回 | 24,054,195 / 23,583,839 |
| 正文里含标记字符串的消息（按规则当文字切） | 295,130 |
| 最长一篇 | 1,446,157 token |
| 验收 | 192 个 prefix 全部通过；抽样从源文件重新渲染、重新切词 8,254 篇，全部一致；解码对比 129,065 篇，0 差异 |
| 中间文件 | `_parts/` 1,010 GB、`_offsets/` 191 MB（可删，删前确认） |

按文档长度（含 EOD）：

| 长度 | 文档 | token | 占 token |
|---|---:|---:|---:|
| ≤ 8,192 | 8,756,134 | 242 亿 | 8.9 % |
| 8,193 – 32,768 | 1,899,038 | 307 亿 | 11.3 % |
| 32,769 – 131,072 | 1,337,387 | 976 亿 | 36.0 % |
| 131,073 – 262,144 | 384,807 | 686 亿 | 25.3 % |
| 262,145 – 1,048,576 | 133,371 | 495 亿 | 18.3 % |
| > 1,048,576 | 182 | 2 亿 | 0.1 % |

约 80 % 的 token 在长于 32,768 的文档里，按第 6 章会被切成多个 32K 块。

**验收（`verify`，每个 prefix 全量扫描）：**
- `.idx` 与 `.bin` 自洽，文档数 = 源文件非空行数；
- 每篇恰好一个 EOD，且在最后一位；所有 id < 151669；
- ≥ 151643 的 id 只能是 6 个结构 id 加 EOD，三对结构 id 在每篇里开闭数相等；
- 抽样从源文件重新渲染、重新切词，必须和存储的 id 完全相同；每 97 篇解码一次，必须等于渲染文本的 NFC 形式。

**冒烟测试（2026-11-20，B 格式）**：8 个来源（aceproof、chat、chat_reasoning_off、general-purpose tool-calling、agentic_code、aalcr_32k-256k、pdf_translation、afterquery_gdpval）各取前 60 MB，37 个 prefix、20,751 篇、477,003,317 token，一个 16 核 CPU 节点 185 秒；验收全部通过，解码对比 231 篇 0 差异；66,309 个思考块、58,216 次工具调用、57,605 次工具返回；最长一篇 1,290,939 token。角色标签让 token 数比不带标签时多 0.12 %。产物：`users/xingqianx/tmp/sft_plain_smoke_b/`。

## 6. teacher cache

按 Boxiang 说的预训练版本，即计划 2 第 4 章（tc_full 的做法），全部数据（包括长上下文类）一视同仁：

| 项 | 规则 |
|---|---|
| 切块 | 每篇从第 0 个 token 起每 32,768 个切一块，块与块完全隔离，每块单独打分；超过 32K 的记录（长上下文类为主）同样照切 |
| 格式 | v2.2：top-64 + 4 个 tail 采样，354 字节 / 行 |
| teacher | MiMo-V2.5-Pro-Base，与 tc_full 一致 |
| producer | `tools/distill/dense_teacher_cache_producer_3p5.py`，原样使用 |
| 存储 | 270,802,393,415 行（每篇 token 数减 1）× 354 字节 ≈ 95.9 TB |

### 6.1 运行与输出位置

Slurm array 90214：500 个 shard、并发 500 个节点、优先级 p1，2026-11-21 01:09 提交。每个 shard 约 5–6 个 unit（约 5.4 亿 token），单个节点约 8 小时。

| 内容 | 路径 |
|---|---|
| cache 根目录 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/tc_n3p5sft_284b/`（权限同 tc_full：xingqianx、boxiangw、runlongl 可写，组内只读） |
| 每个 unit | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/tc_n3p5sft_284b/mimo-v2.5-pro-base/e6d1e677a04fbc764b5e6ac8b860dbcd520dca8a1425d636054cf2f9cefd16f9/data-<sha1 前 8 位>/parts/<起始文档号>-<结束文档号>/`：8 个行文件、`docs.idx`、`meta.json`、`writer.lock`（格式同 tc_full） |
| 计划 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/tc_n3p5sft_284b/n3p5sft_284b_plan.json`（2,779 个 unit，每个约 1 亿 token） |
| `data-<哈希>` 与 prefix 的对照 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/cosmos3_llm_datasets/pretrain/tc_n3p5sft_284b/prefix_map.json`（每个 prefix 的源文件、文档数、token 数、预期行数） |
| 读的语料 | 5.1 节的 `blend.json`（blend_hash `e6d1e677…`） |
| 日志 / 报告 | `/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/data/dpl/tc_n3p5sft/logs/tc_n3p5sft_90214_<任务号>.log`、`…/reports/` |
| 启动 | Dense-Pretraining-LMs `tools/distill/lc_cache/tc_lc.sbatch`，切换到 tc_full 的 producer：`PRODUCER=tools/distill/dense_teacher_cache_producer_3p5.py K=64 M=4 BLOCK=32768 PART_TOKENS=100000000 FLUSH_EVERY=64` |


### 6.2 结果

2026-11-23 22:26 完成，按计划逐个 unit 核对：

| 项 | 数 |
|---|---:|
| unit | 2,779 / 2,779 完成 |
| 文档 | 12,510,919 / 12,510,919 |
| 行 | 270,802,393,415（= 预期，每篇 token 数减 1） |
| 大小 | 95.86 TB |

运行经过：

| 作业 | 时间 | 结果 |
|---|---|---|
| array 90214（500 个 shard） | 11-21 01:09 – 11-21 18 时 | 399 个完成；101 个失败，全部是 `OSError: [Errno 30] Read-only file system`（11-21 03:19 起 Lustre 的 MDT 9 只读，建新目录失败），发生在 03:27 – 06 时。完成 2,316 个 unit（83.4 %） |
| array 102108（上面失败的 101 个 shard，p1） | 11-23 13:13 – 22:26 | 101 个全部完成。期间有 57 次被更高优先级的作业抢占后自动重排，续写正常 |

两次运行用的 producer、plugin、计划、blend 完全相同（sha256 一致）。写了一半的 unit 由 producer 在重开时从已提交的位置续写。尚未做：`--validate` 全量校验（逐行对语料、核 sha256）和只读锁定。

## 7. 决定事项

2026-11-20 决定：

| # | 问题 | 决定 |
|---|---|---|
| 1 | 角色写法 | **B**：`System:` / `Tools:` / `User:` / `Assistant:` / `Tool:` 标签，不用 `<\|im_start\|>` / `<\|im_end\|>`（第 4.3 节） |
| 2 | 长上下文 11 个来源（463 GB）和 32K 切块 | **按预训练 32K window 照切**，和其他数据一样，不单独处理。已知后果：这类记录多是"长文档 + 末尾问题 + 短答案"，问题和答案所在的最后一块看不到前面的文档 |
| 3 | 工具调用参数 | **解析后重新写成一行 JSON**：内容不变，所有来源格式统一 |
| 4 | teacher 和 K | **MiMo-V2.5-Pro-Base，top-64 + 4**，与 tc_full 一致 |
| 5 | 多轮的推理 | 每一轮的推理都保留，不看 `train_turns_mask`（第 4.2 节） |
| 6 | 工具列表的位置 | `Tools:` 块放在 `System:` 之后，没有 System 就放在最前面（第 4.2 节） |
| 7 | rare token 过滤 | **现在不做**：计划 2 的 3.5.2 本来就不过滤 SFT。以后如果要过滤，按我们的办法另建一个新 idx（去掉被删文档的 `data.idx`，`data.bin` 链接回原数据），切词结果和 teacher cache 都不动 |

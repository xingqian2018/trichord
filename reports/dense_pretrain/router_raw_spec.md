# router 原始读数文件（router_raw）格式

2026-11-29 定。生产训练每 500 步存一份 router 的原始读数。生产进度页面（`reports_xx/gen_prod_progress.py`）的 Router health 热力图从这些文件里算出全部每层读数，不需要改 TensorBoard。

## 存什么

- **什么时候存**：每 500 步一份，也就是 `step % 500 == 0` 的那一步。
- **存在哪**：run 目录下，和 `checkpoints/` 并列：

  ```
  <run>/router_raw/iter_<step，7 位补零>.pkl
  ```

  例：`<run>/router_raw/iter_0090500.pkl`

- **内容**：一个 dict，三个键，每个值都是 `[MoE 层][expert]` 的二维 list。

  ```python
  {
      "vio":    [[...512 个 float...], ...],   # 每层一行
      "tokens": [[...512 个 int...], ...],
      "bias":   [[...512 个 float...], ...],
  }
  ```

## 三个数组的定义

| 键 | 类型 | 一个格子是什么 |
|---|---|---|
| `tokens` | int | 这一步里这一层的这个 expert 分到的 token 数。是所有 DP / CP rank、这一步所有 micro-batch 合起来的全局数，不含 padding。 |
| `vio` | float | `tokens × expert 数 ÷ 这一层的 token 总数 − 1`。0 = 正好平均，−1 = 一个 token 都没有。 |
| `bias` | float | 这一步前向路由时用的 expert bias（QBK3），即这一步更新之前的值，和 `tokens` 是同一次路由。 |

## 行和列的顺序

- **行**：MoE 层，按全局层号从小到大，一层一行，不能缺层。两个模型的第 1 层是 dense，所以第 0 行是第 2 层，最后一行是最深的那层。

  | 模型 | 行数 | 对应的层 |
  |---|---|---|
  | 461B | 93 | 第 2–94 层 |
  | 59B | 47 | 第 2–48 层 |

- **列**：expert 编号 0–511，两个模型都是 512 个 expert。

## 必须遵守

1. **数组存成普通 Python list**（`tensor.tolist()` / `array.tolist()`），不要存 numpy 或 torch 的数组。页面机器上的 Python 没有 numpy、torch，读不了它们；页面只收普通 list 和数，文件里有别的对象就整份不读。
2. **一个进程写整个模型**：所有 pipeline stage 的层都在同一个文件里。
3. **原子写**：先写 `iter_XXXXXXX.pkl.tmp`，写完再 `os.replace` 成正式名字。页面只读 `.pkl`，这样不会读到写了一半的文件。
4. **不影响训练**：在后台线程里写，写失败只打一行警告，不中断训练、不重试到卡住。
5. **文件写完不改**：页面每个文件只读一次，读完把结果缓存起来。

## 大小

- 461B：93 × 512 × 3 个数，pickle 后一份约 1–1.5 MB；全程 745,058 步约 1,490 份，合计约 2 GB。
- 59B：层数是 461B 的一半，大小也约一半。

## 页面从这里算的东西

| 热力图页签 | 左图 | 右图 |
|---|---|---|
| vio | maxvio = 每层 `vio` 的最大值 | minvio = 每层 `vio` 的最小值 |
| 过欠载 | `vio > 4` 的 expert 个数 | `vio < −0.8` 的 expert 个数 |
| bias max/min | 每层 `bias` 的最大值 | 每层 `bias` 的最小值 |
| bias mean/std | 每层 `bias` 的平均 | 每层 `bias` 的标准差 |

阈值以后要改，只改页面这边（`OVER_VIO` / `UNDER_VIO`），不用动训练。

"路由梯度减弱度"那个页签不在这份文件里，还没有数据来源。

## 训练代码里现成的东西（59B 树 b8fd221 里看到的，供改的人参考）

- **`tokens`**：`examples/hyperp_layerwise/moe_balance_logging.py` 每 `--log-memory-interval` 步已经把全模型、全局合计的计数拼在一个 rank 上了（`assemble_fragments` → `Snapshot.counts`，形状 `[层, expert]`，int64），`balance_values()` 里也已经算了相对负载。差的是：间隔改成 500，再把它存下来。
- **`bias`**：每个 router 的 `expert_bias` buffer，分散在各 pipeline stage 上，需要像 `tokens` 一样收到写文件的那个 rank 上。

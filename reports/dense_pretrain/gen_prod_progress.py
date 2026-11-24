#!/usr/bin/env python3
"""生产训练进度页（461B / 59B 两个 tab），一个简单的 HTML，中文、英文各一份（prod_progress.html / prod_progress_en.html，内容相同）。

    python3 reports_xx/gen_prod_progress.py              生成一次 reports_xx/prod_progress.html 和 prod_progress_en.html
    python3 reports_xx/gen_prod_progress.py --loop 120   每 120 秒重新生成一次（tmux prod_progress 里跑的就是这个）

数据只读地取自 461B 监控面板的目录 ~/tmp/prod461_watch（另一个会话维护，大约 10 分钟更新一次）：
    share_461b.json / share_59b.json           step、速度、预计完成时间、loss、警告数
    last_summary.txt / last_summary_59b.txt    当前 job、警告是哪几项、validation、checkpoint
    evals_export.json                          461B 各个 checkpoint 的测试结果（统一测试会话导出的汇总）
val_loss 测试里的 baseline（实验列表、图上的虚线、数据表里的参考行）直接用 eval 报告自己的那一套：gen_eval_html.load() 的结果，
prod_isodoc_section.REFS 的名单、名字、颜色、默认勾选；这两个模块读不了时退回到导出文件里的 Qwen3-30B-A3B-Base 一条。
只用标准库；Slurm 只读一次 squeue（测试 job 还在不在队列里，见 slurm_live）；不改那个目录里的任何东西。内容没变就不重写文件。
"""
import argparse
import datetime as dt
import glob
import html
import json
import math
import statistics
import struct
import os
import re
import socket
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("PROD_WATCH_DIR", "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/tmp/prod461_watch")
OUT = {"zh": os.path.join(HERE, "prod_progress.html"), "en": os.path.join(HERE, "prod_progress_en.html")}     # 中文页、英文页：同样的内容
LANG = "zh"                                                        # build(lang) 生成哪一种语言时就设成哪一种；tx(中文, 英文) 按它取
# 公开版：给 cosmos-platform 的 LLM Training 页面内嵌用（用户 11-23："在报告里面，两个，都隐藏 59B 的存在"、"不是删除，是隐藏"）。
# 只有英文一份；不出 PUBLIC_HIDE 里的 run 的主 tab，也不出 59B derisk 那条参考（实验列表、图、数据表）。上面两份页面完全不受影响。
OUT_PUBLIC = {"en": os.path.join(HERE, "prod_progress_public_en.html")}
PUBLIC_HIDE = {"59b"}
PUBLIC = False                                                     # build(lang, public=True) 生成公开版期间为 True
PUBLIC_WORD = re.compile(r"59\s?B", re.I)                          # 公开版里不许出现的字样：生成完检查一遍，有就不发布这一轮


def tx(zh, en):
    return en if LANG == "en" else zh


TOTAL, PHASE1, TOKENS_PER_STEP = 745058, 448000, 1024 * 32768     # 两个 run 共用的计划：总步数、phase 1 结束的步数、每步 token 数
STALE_S = 30 * 60                                                  # 上游超过这么久没更新，页面上提醒一句

# (key, tab 名, 摘要文件)
RUNS = [("461b", "461B", "last_summary.txt"),
        ("59b", "59B", "last_summary_59b.txt")]
# 测试 tab 的 val loss 表：和 eval 报告"59B val loss"页签的数据表同样的列（prod_isodoc_section.py 的 TABLE_COLS），同样分 8K / 32K、val_loss / bpb
ISO_COLS = [("00_overall_tsqw", "overall_tsqw"), ("00_overall_tw", "overall_tw"), ("00_overall_macro", "overall_macro"), ("01_val_v2_overall_tw", "val_v2"),
            ("02_uncheatable_tw", "uncheatable"), ("03_codefresh_tw", "codefresh"), ("04_v3small_tw", "v3small"),
            ("04_private_internal_tw", "private_internal"), ("05_pile_test_tw", "pile_test"), ("05_pile_10k_tw", "pile_10k")]
# 曲线图（用户 11-23 一步步定下来："全部tab上" → val_v2 分项"不用单列" → macro "都不要" → 最后"这几个……变成像是downstream那样，四个一排，
# 在 main chart下面"）：主图只切两个总指标 overall_tsqw / overall_tw（按钮）；7 个集合各一张小图，4 张一排，放在主图下面，
# 跟着窗口（8K / 32K）、视图（val_loss / bpb）和 baseline 勾选一起变。数据表还是上面那 10 列
ISO_MAIN = [("00_overall_tsqw", "overall_tsqw"), ("00_overall_tw", "overall_tw"), ("00_overall_macro", "overall_macro")]   # overall_macro 要留（用户 11-23："overall macro怎么被搞丢了"）
ISO_GRID = [("01_val_v2_overall_tw", "val_v2"), ("02_uncheatable_tw", "uncheatable"), ("03_codefresh_tw", "codefresh"), ("04_v3small_tw", "v3small"),
            ("04_private_internal_tw", "private_internal"), ("05_pile_test_tw", "pile_test"), ("05_pile_10k_tw", "pile_10k")]
ISO_CHART = ISO_MAIN + ISO_GRID
ISO_ALL = ISO_CHART + [c for c in ISO_COLS if c not in ISO_CHART]     # baseline 要取的全部指标（图 + 表）
ISO_BASE = ("Qwen3-30B-Base", "Qwen3-30B-A3B-Base", "QWEN3_30B_A3B_BASE")   # 报告的模块读不了时唯一留下的参考模型：(导出文件里的名字, 显示的名字, eval 报告里的代号)
# 有测试子 tab 的 run（用户 11-23："59B 把 iso和downstream页面也加进去"）：tab 的 key -> (导出文件 runs 里的名字, 图例和表里的短名,
# 实验列表第一行的 run 名, model size, vocab size)
EVAL_RUNS = {"461b": ("461B", "461B", "ULTRA461B_MUONH_KD_QBK3", "461B-A26B", 151936),
             "59b": ("59B_v2", "59B", "ULTRA59B_MUONH_KD_QBK3_V2", "58.8B-A3.8B", 151936)}
# eval 报告名单里不要的三个 ladder 参考（用户 11-22："这些不要"）；换成我们的 59B derisk（上一个 59B run，取它最后一个 checkpoint）
# 报告里默认勾选、这里不要默认勾选的 baseline（用户 11-23："MiMo-V2.5-Pro-Base（KD teacher） 不要默认"）；还在实验列表里，可以手动勾
REF_OFF = {"MIMO_V25_PRO_BASE"}
REF_DROP = {"PROD1_DPSK", "PROD1_DPSK_LATENT2_E2X", "PROD1_DPSK_LATENT2_E2X_KD_A0P8_S64Y_MIMO25_PPFULL"}
BASE_TTL = 1800                                                  # baseline 的数很少变：循环里每这么多秒重新读一次
GROUP_ZH = {"code": "代码", "math": "数学", "reasoning": "推理", "reading": "阅读", "knowledge": "知识", "aggregate": "综合"}
DS_STATE_ZH = {"running": "还在跑", "done": "跑完", "pending": "在排队", "queued": "在排队", "failed": "失败"}

# 原面板的检查项名字（英文）-> 中文
CHECK_ZH = {
    "Job": "当前 job", "Next job": "接力 job", "Last stop": "上一次中断", "Teacher signal": "Teacher 信号",
    "Numerics": "数值（NaN、跳过的更新）", "Guards": "保护检查", "Router balance": "Router 负载均衡", "Stalls": "卡顿",
    "Step time": "单步耗时", "Checkpoints": "Checkpoint 保存", "Storage reads": "存储读取", "GPU memory": "GPU 显存",
    "Disk quota": "磁盘配额", "Loss spikes": "Loss 尖峰", "Layers": "各层的均衡", "Gradient clipping": "梯度裁剪",
    "Learning rate": "学习率", "Loss trend": "Loss 趋势", "Validation": "Validation", "Data sources": "数据源（日志、TensorBoard）",
    "Phase 2 plan": "Phase 2 的数据计划", "Next job's nodes": "接力 job 的节点", "Evaluation": "评测进度",
    "Job set-up changed": "job 的配置有变化", "Priority guard": "优先级保护", "Keeper": "Keeper（换节点、重提 job）",
    "Evaluation results": "评测结果", "Evaluation summary": "评测汇总", "Both runs": "两个 run 的对比", "This page": "监控面板自己",
}
PENDING_ZH = {"Dependency": "等当前 job 结束后接上", "Priority": "在等优先级", "Resources": "在等节点", "ReqNodeNotAvail": "指定的节点现在不可用"}
PENDING_EN = {"Dependency": "starts when the current job ends", "Priority": "waiting for priority", "Resources": "waiting for nodes",
              "ReqNodeNotAvail": "its requested nodes are not available now"}
MON_EN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def pending(reason):
    return (PENDING_EN if LANG == "en" else PENDING_ZH).get(reason, reason)


def esc(s):
    return html.escape(str(s), quote=True)


def num(n):
    return f"{int(round(n)):,}"


def tokens(step):
    t = step * TOKENS_PER_STEP
    return f"{t / 1e12:.3f}T" if t < 1e12 else f"{t / 1e12:.2f}T"


def clock(sec):
    d = dt.datetime.fromtimestamp(sec)
    return tx(f"{d.month}月{d.day}日 {d:%H:%M}", f"{MON_EN[d.month - 1]} {d.day}, {d:%H:%M}")


def dur(sec):
    sec = max(0, sec)
    if sec >= 2 * 86400:
        return tx(f"{int(sec // 86400)} 天 {int(sec % 86400 // 3600)} 小时", f"{int(sec // 86400)} d {int(sec % 86400 // 3600)} h")
    if sec >= 3600:
        return tx(f"{int(sec // 3600)} 小时 {int(sec % 3600 // 60)} 分", f"{int(sec // 3600)} h {int(sec % 3600 // 60)} min")
    return tx(f"{int(sec // 60)} 分钟", f"{int(sec // 60)} min")


def slurm_seconds(s):
    """Slurm 的已运行时间：[天-]时:分:秒 或 分:秒。"""
    try:
        days, _, rest = s.rpartition("-")
        f = [int(x) for x in rest.split(":")]
        while len(f) < 3:
            f.insert(0, 0)
        return int(days or 0) * 86400 + f[0] * 3600 + f[1] * 60 + f[2]
    except ValueError:
        return None


def read_share(key):
    """一个 run 的数。状态类的几项（跑到哪一步、是不是在跑、最近 100 步的 loss、速度）直接取训练自己的原始输出（raw_status）；
    原面板的 share 文件只留下它的判断和预测（警告条数、预计时间）和 All 曲线的历史。原始输出读不到时才整份用 share 文件。"""
    try:
        d = json.load(open(f"{SRC}/share_{key}.json"))
        d = d if isinstance(d.get("it"), (int, float)) else None
    except (OSError, ValueError, AttributeError):
        d = None
    raw = raw_status(key)
    if raw.get("it") is None:
        return d
    d = dict(d) if d else {"lm": [[], []], "kd": [[], []], "bad": 0, "warn": 0, "eta1": None, "eta2": None}
    d["mon_now"] = d.get("now")                   # 原面板这份数据的时间：只用来提醒它停更了
    d.update(it=raw["it"], now=raw["t"], raw=raw)
    if raw.get("running") is not None:
        d["running"] = raw["running"]
    rows = [(k, v) for k, v in raw["steps"] if raw["it"] - 1000 < k <= raw["it"]]
    last = [v for k, v in rows if k > raw["it"] - 100]
    for f, name in (("lm", "lm100"), ("kd", "kd100")):
        vals = [v[f] for v in last if isinstance(v.get(f), float)]
        if vals:
            d[name] = sum(vals) / len(vals)
    span = [(k, v["t"]) for k, v in rows if v.get("t")]                               # 速度：最近 1,000 步按日志时间算（中间停过也算进去）
    if len(span) > 1 and span[-1][1] > span[0][1]:
        d["pace"] = (span[-1][0] - span[0][0]) / (span[-1][1] - span[0][1])
    return d


def read_summary(name):
    """从文字摘要里取：队列里的 job、不正常的检查项、最近一次 validation、最新 checkpoint。哪一项格式变了就只丢那一项。"""
    out = {"jobs": [], "flagged": [], "val": None, "ckpt": None}
    try:
        text = open(f"{SRC}/{name}", errors="replace").read()
    except OSError:
        return out
    for line in text.splitlines():
        if line.startswith("jobs: "):
            for part in line[6:].split("; "):
                f = part.split("|")
                if len(f) >= 6 and f[0].isdigit():
                    out["jobs"].append({"id": f[0], "state": f[1], "nodes": f[2], "elapsed": slurm_seconds(f[3]), "reason": f[5]})
        elif line.startswith("validation: "):
            pairs = re.findall(r"([\d,]+) (\d+\.\d+)", line)
            if pairs:
                out["val"] = (int(pairs[-1][0].replace(",", "")), float(pairs[-1][1]))
        elif line.startswith("step "):
            m = re.search(r"checkpoint ([\d,]+)", line)
            if m:
                out["ckpt"] = int(m.group(1).replace(",", ""))
        else:
            m = re.match(r"(WARN|ALERT)\s+([^:]{1,40}): (.*)$", line)
            if m:
                detail, _, do = m.group(3).partition(" | do: ")
                out["flagged"].append((m.group(1), m.group(2).strip(), detail, do))
    return out


MONTH = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
_MON = "|".join(MONTH)

# 警告的具体内容：原面板的英文按分句（"; " 隔开）译成中文。没有对应规则的分句原样留着（英文），不会丢内容。
CLAUSE_ZH = [
    (r"^(\d+) waits \((\w+)\)$", lambda m: f"{m[1]} 在排队（{PENDING_ZH.get(m[2], m[2])}）"),
    (r"^hand-over about (.+)$", lambda m: f"预计 {m[1]} 交接"),
    (r"^(\d+) of its pinned nodes cannot be used now: (.+)$", lambda m: f"它指定的节点里有 {m[1]} 个现在不能用：{m[2]}"),
    (r"^last slow read seen (.+?): slow read \((\d+)s\): (.+)$", lambda m: f"最近一次慢读在 {m[1]}，读一个数据文件用了 {m[2]} 秒（{m[3]}）"),
    (r"^(\d+) slow-read lines from (\d+) ranks? in the last 20 min(?: \((\d+) to (\d+) s each, (.+) to (.+)\))?$",
     lambda m: f"最近 20 分钟有 {m[1]} 次慢读，来自 {m[2]} 个 rank" + (f"（每次 {m[3]} 到 {m[4]} 秒，{m[5]} 到 {m[6]}）" if m[3] else "")),
    (r"^(\d+) reads? (?:was|were) out, the longest for (\d+) s on (\S+) and returned, e\.g\. (.+)$",
     lambda m: f"其中 {m[1]} 次读取一度没有返回，最长的一次在 {m[3]} 上等了 {m[2]} 秒后返回；例如 {m[4]}"),
    (r"^(\d+) slow-read lines in the last 20 min(?: \((\d+) to (\d+) s each, (.+) to (.+)\))?$",
     lambda m: f"最近 20 分钟有 {m[1]} 次慢读" + (f"（每次 {m[2]} 到 {m[3]} 秒，{m[4]} 到 {m[5]}）" if m[2] else "")),
    (r"^steps went on, e\.g\. (.+)$", lambda m: f"训练没有停，例如 {m[1]}"),
    (r"^(\d+) of the ([\d,]+) nodes job (\d+) is pinned to cannot be used \((.+?)\): the running job is on (?:it|them) too \(a GPU flagged there can end the job\)$",
     lambda m: f"job {m[3]} 指定的 {m[2]} 个节点里有 {m[1]} 个不能用（{m[4]}），当前 job 也在用，上面被标记的 GPU 可能让当前 job 挂掉"),
    (r"^(\d+) of the ([\d,]+) nodes job (\d+) is pinned to cannot be used \((.+?)\): boxiangw's keeper swaps such nodes out once no job is running$",
     lambda m: f"job {m[3]} 指定的 {m[2]} 个节点里有 {m[1]} 个不能用（{m[4]}），boxiangw 的 keeper 会在没有 job 在跑的时候把这种节点换掉"),
    (r"^(\d+) of the ([\d,]+) nodes job (\d+) is pinned to cannot be used \((.+?)\): it will not start$",
     lambda m: f"job {m[3]} 指定的 {m[2]} 个节点里有 {m[1]} 个不能用（{m[4]}），它起不来"),
    (r"^boxiangw's keeper swaps such nodes out once no job is running$", lambda m: "boxiangw 的 keeper 会在没有 job 在跑的时候把这种节点换掉"),
]
# 原面板给的建议：整句对应
DO_ZH = [
    (r"^Nothing to do to the job\. If more follow within minutes, the storage is stalling: steps go on about 3 min, then stop\. "
     r"Then tell the admins which storage target it is: (.+)$",
     lambda m: f"不需要对 job 做什么。如果几分钟内还有更多慢读，说明存储在卡：训练还能走大约 3 分钟，然后停住。那时告诉管理员是哪个存储目标：{m[1]}"),
    (r"^A burst of slow reads is the first sign of a storage stall \(steps go on about 3 min, then stop\): lfs getstripe -i <file> = the OST, "
     r"lfs getdirstripe -m <its directory> = the MDT; nothing to do to the job\.$",
     lambda m: "连续的慢读是存储要卡住的前兆（训练还能走大约 3 分钟，然后停住）。查是哪个 OST 用 lfs getstripe -i <文件>，"
               "查是哪个 MDT 用 lfs getdirstripe -m <目录>。不需要对 job 做什么。"),
    (r"^The next job is pinned to the same ([\d,]+) nodes: boxiangw takes a bad node out of its list or sends a fresh pick \((.+)\)\.$",
     lambda m: f"接力 job 指定用和现在相同的 {m[1]} 个节点：需要 boxiangw 把坏节点从列表里拿掉，或者重新选一批节点提交（{m[2]}）。"),
    (r"^Tell boxiangw before the hand-over: the pending job's node list is fixed at submission, it needs a new job on other nodes\.$",
     lambda m: "交接之前告诉 boxiangw：排队 job 的节点列表在提交时就定死了，需要在别的节点上重新提交一个 job。"),
]


def zh_dates(t):
    """Nov 22, 21:55 -> 11月22日 21:55；Nov 24 -> 11月24日。"""
    t = re.sub(rf"\b({_MON}) (\d{{1,2}}), (\d\d:\d\d)", lambda m: f"{MONTH[m[1]]}月{m[2]}日 {m[3]}", t)
    return re.sub(rf"\b({_MON}) (\d{{1,2}})\b", lambda m: f"{MONTH[m[1]]}月{m[2]}日", t)


def zh_first(rules, text):
    for pat, f in rules:
        m = re.match(pat, text)
        if m:
            return f(m)
    return text


def zh_detail(detail):
    return "；".join(zh_first(CLAUSE_ZH, c) for c in zh_dates(detail).split("; ") if c)


def warn_text(t, detail, do):
    """一条警告的（名字, 内容, 建议）。英文页直接用原面板的原文；中文页按上面的规则表译。"""
    if LANG == "en":
        return t, detail, do
    return CHECK_ZH.get(t, t), zh_detail(detail), zh_first(DO_ZH, zh_dates(do)) if do else do


# 训练 tab 最上面的 W&B 链接（用户 11-23："训练tab把wandb的连接给挂在上面"）。每个 job 是一个单独的 W&B run，名字 = 实验名_phaseN_<job>；
# 取 run 目录里最新的 wandb/*/wandb/run-<时间>-<run id>，网址从最新训练日志里 wandb 打印的那一行取（取不到就用 WANDB_BASE 拼）
WANDB_RUN_DIRS = {"461b": "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/boxiangw/runs/ultra461b_muonh_kd_qbk3",
                  "59b": "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/ultra59b_muonh_kd_qbk3_v2"}
# ---------- 状态直接读原始数据（用户 11-23 21:5x："记住，抓去状态是要抓raw data的，我不知道你抓runlong的什么"）。
# 之前页面上的进度、状态、曲线全部来自 Runlong 的监控（~/tmp/prod461_watch）处理过的文件：数字多久更新、怎么算的都由它定。
# 现在直接读训练自己写的东西：
#   训练日志 <run>/logs/phase*/*.log，从头到尾（raw_status）：每 10 步一条 iteration 行（step、时间、lm loss、kd loss、每步耗时、grad norm、
#     learning rate，loss 是这 10 步的平均）、每 100 步一条 [qbk3] 行（router 的几项）、validation loss 行。只读新增的字节，
#     读到哪里和读出来的行记在 RAW_CACHE 下的一个 JSON 里（第一次要把全部日志读一遍，461B 约 5 GB，之后每轮只读新写的那一点）。
#   <run>/checkpoints/latest_checkpointed_iteration.txt：最新 checkpoint。
#   squeue：这个 run 的作业是不是在 RUNNING。
#   TensorBoard 事件文件 <run>/tensorboard/phase*/（raw_tb，自己解析）：全部 router 的两个读数（moe/balance/max_lif、min_hard_eff_normalized），
#     日志里没有它们。
# 还留在原面板文件上的只有它自己的判断和预测：警告（内容和条数）、预计跑完时间。
RUN_DIRS = WANDB_RUN_DIRS
RAW_JOBS = {"461b": "ultra461b_muonh_kd_phase1,ultra461b_muonh_kd_phase2", "59b": "ultra59b_muonh_kd_phase1,ultra59b_muonh_kd_phase2"}
RAW_CACHE = os.path.join(os.path.dirname(SRC), "prod_progress_raw")
RAW_VER, RAW_TTL, RAW_CHUNK = 2, 30, 64 * 1024 * 1024       # 同一轮的三份页面共用一次读；大日志按 64 MB 一块读
IT_RE = re.compile(r"\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)[.\d]*\] iteration\s+(\d+)/\s*\d+ \|(.*)")
QB_RE = re.compile(r"\[qbk3\] iter (\d+) update (\d+).*?MaxVio mean ([0-9.]+) max ([0-9.]+) \(router (\d+)\), experts < 0\.1x mean (\d+), "
                   r"zero-load (\d+)(?:; new bias range mean ([0-9.]+) max ([0-9.]+))?")
VAL_RE = re.compile(r"validation loss at iteration (\d+) \| lm loss value: ([-+0-9.eE]+)")
# 存储慢读（用户 11-23："这些警告，如果能知道是哪个node，还是要说的"）：日志里卡住的读会先打 "a read has not returned for Ns on <node> pid ..."
# （带 node 名），读完再打 "slow read (Ns)"（不带）；行首的数字是打这一行的 rank，同一个 rank 之前报过的 node 就是它的 node。
# 这两种行自己没有时间，记成它前面最近一条 iteration 行的时间。只留最近 24 小时的。
RANK_RE = re.compile(r"^\s*(\d+):")
HANG_RE = re.compile(r"a read has not returned for (\d+)s on (\S+) pid")
SLOW_RE = re.compile(r"slow read \((\d+)s\)")
RAW_FIELDS = {"elapsed time per iteration (ms)": "ms", "learning rate": "lr", "lm loss": "lm", "kd loss": "kd", "grad norm": "gn"}
_RAW = {}


def _raw_lines(c, data):
    """一块日志（bytes，整行）里的三种行记进 c：iteration 行 -> c["rows"][step]、[qbk3] 行 -> c["router"][step]、validation 行 -> c["val"][step]。"""
    for raw in data.split(b"\n"):
        if b"] iteration" in raw:
            m = IT_RE.search(raw.decode("utf-8", "replace"))
            if not m:
                continue
            row = {"t": time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))}
            for part in m.group(3).split("|"):
                name, _, val = part.partition(":")
                f = RAW_FIELDS.get(name.strip())
                if f:
                    try:
                        row[f] = float(val)
                    except ValueError:
                        pass
            c["rows"][int(m.group(2))] = row
            c["last"] = [int(m.group(2)), row["t"]]              # 现在跑到哪：读到的最后一条 iteration 行（重启后步数会退回去，不取最大值）
        elif b"[qbk3] iter" in raw:
            m = QB_RE.search(raw.decode("utf-8", "replace"))
            if m:    # 和原面板 state 文件里的记录同一个顺序：[update, MaxVio mean, MaxVio max, 欠载 expert 数, 零负载 expert 数, bias range mean, bias range max, 最差的 router]
                c["router"][int(m.group(1))] = [int(m.group(2)), float(m.group(3)), float(m.group(4)), int(m.group(6)), int(m.group(7)),
                                                float(m.group(8)) if m.group(8) else None, float(m.group(9)) if m.group(9) else None, int(m.group(5))]
        elif b"validation loss at iteration" in raw:
            m = VAL_RE.search(raw.decode("utf-8", "replace"))
            if m:
                c["val"][int(m.group(1))] = float(m.group(2))
        elif b"a read has not returned" in raw or b"slow read (" in raw:
            line = raw.decode("utf-8", "replace")
            m = RANK_RE.match(line)
            rank, t = (m.group(1) if m else "?"), (c["last"][1] if c["last"] else 0)
            for m in HANG_RE.finditer(line):
                c["rn"][rank] = m.group(2)
                c["slow"].append([t, m.group(2), int(m.group(1))])
            for m in SLOW_RE.finditer(line):                      # [时间, node（这个 rank 没报过 node 就写 rank N）, 秒数]
                c["slow"].append([t, c["rn"].get(rank) or f"rank {rank}", int(m.group(1))])


def slow_nodes(raw, hours=3):
    """最近 hours 小时训练日志里的存储慢读，按 node 汇总：[(node, 行数, 最长秒数, 最近一次的时间)]，最近的在前。原面板的"存储读取"警告
    也是慢读之后挂 3 小时，所以取同样长的一段。"""
    agg = {}
    for t, node, secs in raw.get("slow") or []:
        if t >= time.time() - hours * 3600:
            a = agg.setdefault(node, [0, 0, 0])
            a[0], a[1], a[2] = a[0] + 1, max(a[1], secs), max(a[2], t)
    return sorted(((n, a[0], a[1], a[2]) for n, a in agg.items()), key=lambda x: -x[3])


def _raw_load(key):
    """这个 run 的日志缓存：{"files": {日志: 已经读到的字节}, "rows", "router", "val", "last"}；没有或版本不对就是空的。"""
    c = {"v": RAW_VER, "files": {}, "rows": {}, "router": {}, "val": {}, "last": None, "slow": [], "rn": {}}
    try:
        d = json.load(open(f"{RAW_CACHE}/{key}.json"))
        if d.get("v") == RAW_VER:
            c.update(files=d["files"], last=d.get("last"), slow=d.get("slow") or [], rn=d.get("rn") or {})
            for name in ("rows", "router", "val"):
                c[name] = {int(k): v for k, v in d[name].items()}
    except (OSError, ValueError, KeyError, AttributeError):
        pass
    return c


def raw_status(key):
    """这个 run 现在的状态，直接读它自己的原始输出；整个读不到是 {}：
    {"it": 最后一条 iteration 日志的 step, "t": 那一条的时间, "rows": {step: 日志行}, "steps": 排好序的 [(step, 日志行)], "router": {step: 记录},
     "rrec": 排好序的 [(step, 记录)], "val": {step: validation loss}, "slow": 最近 24 小时的存储慢读 [[时间, node, 秒数]],
     "ckpt": 最新 checkpoint 的 step（读不到是 None）,
     "running": squeue 里有这个 run 的作业在 RUNNING（squeue 不答是 None）}"""
    run = RUN_DIRS.get(key)
    if not run:
        return {}
    c = _RAW.get(key)
    if c and time.time() - c["at"] < RAW_TTL:
        return c["v"]
    c = c["c"] if c else _raw_load(key)
    changed = False
    try:
        logs = sorted((f for f in glob.glob(f"{run}/logs/phase*/*.log") if not f.endswith(".env.log")), key=lambda f: (os.path.getmtime(f), f))
        for path in logs:                                            # 旧的先读，新的覆盖（重启以后同一步会再出现一次）
            size, off = os.path.getsize(path), c["files"].get(path, 0)
            if size < off:
                off = 0                                              # 文件变短了（被换掉）：从头再读
            if size == off:
                continue
            if off == 0:
                c["rn"] = {}                                         # 新的作业：rank 换了 node
            with open(path, "rb") as f:
                f.seek(off)
                rest = b""
                while off < size:
                    buf = f.read(min(RAW_CHUNK, size - off))
                    if not buf:
                        break
                    off += len(buf)
                    data = rest + buf
                    cut = data.rfind(b"\n")
                    if cut < 0:
                        rest = data
                        continue
                    _raw_lines(c, data[:cut])
                    rest = data[cut + 1:]
            c["files"][path] = off - len(rest)                       # 最后半行留到下一次
            changed = True
    except OSError:
        pass
    if changed:
        newest = max([e[0] for e in c["slow"]] + [c["last"][1] if c["last"] else 0])
        c["slow"] = [e for e in c["slow"] if e[0] >= newest - 86400][-5000:]
        try:
            os.makedirs(RAW_CACHE, exist_ok=True)
            tmp = f"{RAW_CACHE}/{key}.json.{socket.gethostname()}.{os.getpid()}.tmp"
            with open(tmp, "w") as f:
                json.dump({k: c[k] for k in ("v", "files", "rows", "router", "val", "last", "slow", "rn")}, f, separators=(",", ":"))
            os.replace(tmp, f"{RAW_CACHE}/{key}.json")
        except OSError:
            pass
    v = {}
    if c["last"]:
        v = {"it": c["last"][0], "t": c["last"][1], "rows": c["rows"], "steps": sorted(c["rows"].items()), "router": c["router"],
             "rrec": sorted(c["router"].items()), "val": c["val"], "slow": c["slow"]}
        try:
            v["ckpt"] = int(open(f"{run}/checkpoints/latest_checkpointed_iteration.txt").read().strip())
        except (OSError, ValueError):
            v["ckpt"] = None
        try:
            out = subprocess.run(["squeue", "-h", "-n", RAW_JOBS.get(key, ""), "-o", "%T"], capture_output=True, text=True, timeout=15)
            v["running"] = ("RUNNING" in out.stdout.split()) if out.returncode == 0 else None
        except (OSError, subprocess.SubprocessError):
            v["running"] = None
    _RAW[key] = {"at": time.time(), "v": v, "c": c}
    return v


# TensorBoard 事件文件，自己解析（TFRecord：8 字节长度 + 4 字节校验 + 内容 + 4 字节校验；内容是 protobuf 的 Event：2 = step，5 = summary；
# summary 的 1 = 一个 value：1 = tag，2 = simple_value）。只留 TB_TAGS 里的 tag，只读新增的字节；进程里记着读到哪，重启后重读一遍（几秒）。
TB_TAGS = {b"moe/balance/max_lif": "lif", b"moe/balance/min_hard_eff_normalized": "eff"}
_TB = {}


def _pb(buf):
    """一条 protobuf 消息里的 (字段号, 类型, 值)：varint 是整数，其余是 bytes。"""
    i, n = 0, len(buf)
    while i < n:
        key = shift = 0
        while True:
            b = buf[i]
            i += 1
            key |= (b & 0x7F) << shift
            shift += 7
            if b < 0x80:
                break
        f, w = key >> 3, key & 7
        if w == 0:
            v = shift = 0
            while True:
                b = buf[i]
                i += 1
                v |= (b & 0x7F) << shift
                shift += 7
                if b < 0x80:
                    break
        elif w == 1:
            v = buf[i:i + 8]
            i += 8
        elif w == 2:
            ln = shift = 0
            while True:
                b = buf[i]
                i += 1
                ln |= (b & 0x7F) << shift
                shift += 7
                if b < 0x80:
                    break
            v = buf[i:i + ln]
            i += ln
        elif w == 5:
            v = buf[i:i + 4]
            i += 4
        else:
            return
        yield f, w, v


def raw_tb(key):
    """这个 run 的 TensorBoard 事件文件里 TB_TAGS 的几个系列：{短名: {step: 值}}；读不到的是空的。"""
    run = RUN_DIRS.get(key)
    c = _TB.setdefault(key, {"at": 0.0, "off": {}, "tags": {name: {} for name in TB_TAGS.values()}})
    if not run or time.time() - c["at"] < RAW_TTL:
        return c["tags"]
    try:
        for path in sorted(glob.glob(f"{run}/tensorboard/phase*/events.out.tfevents.*"), key=lambda f: (os.path.getmtime(f), f)):
            size, off = os.path.getsize(path), c["off"].get(path, 0)
            if size <= off:
                continue
            with open(path, "rb") as f:
                f.seek(off)
                buf = f.read(size - off)
            i = 0
            while i + 12 <= len(buf):
                (ln,) = struct.unpack_from("<Q", buf, i)
                if i + 16 + ln > len(buf):
                    break                                            # 最后一条还没写完：下一次再读
                rec = buf[i + 12:i + 12 + ln]
                i += 16 + ln
                if not any(t in rec for t in TB_TAGS):
                    continue
                step, summ = 0, None
                for f_, w, v in _pb(rec):
                    if f_ == 2 and w == 0:
                        step = v
                    elif f_ == 5 and w == 2:
                        summ = v
                for f_, w, v in _pb(summ or b""):
                    if f_ == 1 and w == 2:
                        tag = val = None
                        for f2, w2, v2 in _pb(v):
                            if f2 == 1 and w2 == 2:
                                tag = bytes(v2)
                            elif f2 == 2 and w2 == 5:
                                val = struct.unpack("<f", v2)[0]
                        if tag in TB_TAGS and val is not None:
                            c["tags"][TB_TAGS[tag]][step] = val
            c["off"][path] = off + i
    except (OSError, IndexError, struct.error):
        pass
    c["at"] = time.time()
    return c["tags"]


WANDB_BASE = "https://wandb.ai/cosmos-lab/cosmos3_transformer/runs/"
_WANDB = {}


def wandb_link(key):
    """(run id, 网址) of the run's newest W&B run, or None. Cached per run id (a new job = a new run id)."""
    d = WANDB_RUN_DIRS.get(key)
    if not d:
        return None
    runs = sorted(glob.glob(f"{d}/wandb/*/wandb/run-*-*"), key=lambda p: os.path.basename(p).split("-")[1])
    if not runs:
        return None
    rid = os.path.basename(runs[-1]).split("-", 2)[2]
    if rid in _WANDB:
        return _WANDB[rid]
    url = WANDB_BASE + rid
    logs = sorted((p for p in glob.glob(f"{d}/logs/phase*/*.log") if not p.endswith(".env.log")), key=os.path.getmtime)
    if logs:
        try:
            with open(logs[-1], "rb") as f:
                m = re.search(rb"https://wandb\.ai/[^\s/]+/[^\s/]+/runs/" + re.escape(rid.encode()), f.read(8 << 20))
            if m:
                url = m.group(0).decode()
        except OSError:
            pass
    _WANDB[rid] = (rid, url)
    return _WANDB[rid]


# 训练曲线（用户 11-23："把 loss ce和kd 和 run time per step 四张表格挂起来"）：CE loss、KD loss、每步耗时、grad norm 四张小图一排。
# 数据是原面板给别的页面准备好的 share_<run>.json：100 步平均的曲线（约 1,000 个点）和每个点的墙钟时间。
# 每步耗时 = 相邻两点的墙钟时间差 / 步数差，去掉跨 job 的间隔（> 30 秒一步），再取 7 个点的滑动中位数（存 checkpoint 的那一下不算进去）。
# 纵轴只按 5 % 步数以后的点定（最开始的 loss、grad norm 很高，超出上沿的部分剪掉）；grad norm 的上沿取 99 分位，偶尔的尖峰剪掉。
def _xrange(pts, xr):
    """一张训练曲线图的横轴范围：xr 给了就是它；否则从 0 到比最新一步多一截的整 5,000。"""
    return xr if xr else (0, max(10000, math.ceil(max(x for x, _ in pts) * 1.03 / 5000) * 5000))


def curve_svg(cid, pts, dec, top_pct=None, xr=None, dots=None, count=False, ymax=None, other=None, odots=None, oname=""):
    """xr = (起始 step, 结束 step)：只画这一段（Latest）；不给就从 0 画到最新一步（All）。dots = [(step, 值)]：另一组读数，画成圆点。
    count = 画的是个数：纵轴刻度是整数，全是 0 的时候也留出 0 - 2 一段。ymax = 这个量的上限（比如占比的 1）：纵轴不画到它以上。
    other / odots = 另一个 run（名字 oname）落在这段横轴里的线和点，用绿色画（Compare with）；纵轴容纳两个 run。"""
    w, h, ml, mr, mt, mb = 680, 300, 52, 18, 12, 26          # 每行 2 张的大小（用户 11-23："表格放大，每行2个"）
    xs = [x for x, _ in pts]
    xmin, xmax = _xrange(pts, xr)
    oth = [q for q in (other or []) if xmin <= q[0] <= xmax]
    od = [q for q in (odots or []) if xmin <= q[0] <= xmax]
    both = list(pts) + list(dots or []) + oth + od
    rng = sorted(v for x, v in both if x >= 0.05 * max(xs)) or sorted(v for _, v in both)
    lo, hi = rng[0], (rng[min(len(rng) - 1, int(len(rng) * top_pct))] if top_pct else rng[-1])
    if count:
        hi = max(hi, lo + 1)
    pad = (hi - lo) * 0.08 or abs(hi) * 0.02 or 0.01
    raw = (hi - lo + 2 * pad) / 4
    mag = 10 ** math.floor(math.log10(raw))
    if count:
        mag = max(mag, 1)
    st = next(m * mag for m in ((1, 2, 5, 10) if count else (1, 2, 2.5, 5, 10)) if m * mag >= raw * (1 - 1e-9))
    y0, y1 = math.floor((lo - pad) / st + 1e-9) * st, math.ceil((hi + pad) / st - 1e-9) * st
    if ymax is not None and hi <= ymax and y1 > ymax + 1e-9 and ymax - st > y0:
        y1 = math.floor(ymax / st + 1e-9) * st if abs(round(ymax / st) * st - ymax) < 1e-9 else ymax
    if lo >= 0:
        y0 = max(y0, 0.0)                                      # 这些量都不会是负数：纵轴不往 0 以下画
    yd = next((d for d in range(7) if abs(round(st, d) - st) < 1e-9), 6)

    def X(x):
        return ml + (x - xmin) / (xmax - xmin) * (w - ml - mr)

    def Y(v):
        return mt + (y1 - v) / (y1 - y0) * (h - mt - mb)
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img"><defs><clipPath id="{cid}"><rect x="{ml}" y="{mt}" width="{w - ml - mr}" height="{h - mt - mb}"/></clipPath></defs>']
    for i in range(int(round((y1 - y0) / st)) + 1):
        yv = y0 + st * i
        o.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(yv):.1f}" y2="{Y(yv):.1f}" stroke="var(--grid)" stroke-width="1"/>'
                 f'<text x="{ml - 6}" y="{Y(yv) + 4:.1f}" text-anchor="end" style="fill:var(--muted);font-size:11px">{yv:.{yd}f}</text>')
    tick = next(c for c in (50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000) if (xmax - xmin) / c <= (5 if xr else 8))
    for x in range(int(math.ceil(xmin / tick) * tick), int(xmax) + 1, tick):
        lab = f"{x:,}" if xr else (f"{x // 1000}k" if x else "0")           # 一小段步数时写全（30,800），全程时写 5k、10k
        o.append(f'<text x="{X(x):.1f}" y="{h - mb + 16}" text-anchor="middle" style="fill:var(--muted);font-size:11px">{lab}</text>')
    o.append(f'<line x1="{ml}" x2="{w - mr}" y1="{h - mb}" y2="{h - mb}" stroke="var(--axis)"/>')
    if len(oth) > 1:                                           # 另一个 run 的线画在下面，自己的线压在上面
        o.append(f'<path clip-path="url(#{cid})" d="M' + " L".join(f"{X(x):.1f} {Y(v):.1f}" for x, v in oth)
                 + '" fill="none" stroke="var(--live)" stroke-width="1.5" stroke-linejoin="round"/>')
    o.append(f'<path clip-path="url(#{cid})" d="M' + " L".join(f"{X(x):.1f} {Y(v):.1f}" for x, v in pts)
             + '" fill="none" stroke="var(--blue)" stroke-width="1.5" stroke-linejoin="round"/>')      # 训练曲线用蓝色（用户 11-23）
    if dots is None:
        x, v = pts[-1]
        o.append(f'<circle cx="{X(x):.1f}" cy="{min(max(Y(v), mt), h - mb):.1f}" r="3.5" fill="var(--blue)" stroke="var(--surface)" stroke-width="2"/>')
    for x, v in dots or []:
        if xmin <= x <= xmax:
            o.append(f'<circle cx="{X(x):.1f}" cy="{min(max(Y(v), mt), h - mb):.1f}" r="4" fill="var(--fg)" stroke="var(--surface)" stroke-width="2"><title>step {num(x)}{tx("：", ": ")}{v:.2f}</title></circle>')
    for x, v in od:
        o.append(f'<circle cx="{X(x):.1f}" cy="{min(max(Y(v), mt), h - mb):.1f}" r="4" fill="var(--live)" stroke="var(--surface)" stroke-width="2"><title>{esc(oname)} · step {num(x)}{tx("：", ": ")}{v:.2f}</title></circle>')
    o.append("</svg>")
    return "".join(o)


_STEPS = {}
# 训练曲线的视图（用户 11-23 先要 All + Latest 最近 1,000 步，20:15 又说"Latest1000，和latest5000，训练曲线挂两个tag"）：
# All 留着，Latest 分成最近 1,000 步和最近 5,000 步两个按钮；打开页面默认是 Latest 5000（用户 11-23 20:27："default 训练曲线，用 latest 5000"）
LATEST_VIEWS = (("l1k", 1000, "Latest 1000"), ("l5k", 5000, "Latest 5000"))
TC_DEFAULT = "l5k"
# router 那一格里切换的指标：(id, 中文按钮名, 英文按钮名)；打开页面默认是 MaxVio max
ROUTER_TABS = (("max", "MaxVio max", "MaxVio max"), ("mean", "MaxVio mean", "MaxVio mean"), ("under", "欠载 expert", "Underused experts"),
               ("zero", "零负载 expert", "Idle experts"), ("eff", "有效使用率", "Effective use"), ("bmean", "bias mean", "Bias mean"), ("bmax", "bias max", "Bias max"))
RM_DEFAULT = "max"
ROUTERS = {"461b": (23, 93), "59b": (47, 47)}       # (训练日志那一行覆盖的 router 数, router 总数)：461B 的日志只有 pipeline rank 0 上的 23 个


def log_points(key, n=None):
    """训练日志（每 10 步一条）：[(step, {"lm", "kd", "gn", "ms", …})]，取自原面板的 state 文件（按修改时间缓存）；读不到返回 []。
    n = 只要最近 n 步；None = state 文件留着的全部（原面板只留最近 30,000 步的日志行）。"""
    items = _state(key).get("steps") or []
    return [(k, v) for k, v in items if n is None or k > items[-1][0] - n] if items else []


def _state(key):
    """训练曲线的数据，直接读原始输出：steps（日志的 iteration 行）、rrec（日志的 [qbk3] 行）来自训练日志（raw_status），
    rall / reff（全部 router 的两个读数）来自 TensorBoard 事件文件（raw_tb）。哪一样读不到，那一样才用原面板 state 文件里的（_state_file）。"""
    out = dict(_state_file(key))
    raw = raw_status(key)
    if raw.get("steps"):
        out["steps"], out["rrec"] = raw["steps"], raw["rrec"]
    tb = raw_tb(key)
    if tb.get("lif"):
        out["rall"] = sorted((k, v - 1.0) for k, v in tb["lif"].items())
    if tb.get("eff"):
        out["reff"] = sorted(tb["eff"].items())
    return out


def _state_file(key):
    """原面板 state 文件里这个页面用到的几样（按修改时间缓存；读不到是 {}）：
    steps  [(step, 日志行)]                 训练日志，每 10 步一条
    rrec   [(step, 记录)]                  `[qbk3]` 日志行，每 100 步一条，只管写日志的那个进程上的 router。记录 =
                                           [update, MaxVio mean, MaxVio max, token 不到平均 0.1 倍的 expert 数, 零负载 expert 数, bias range mean, bias range max, 最差的 router]
    rall   [(step, max_lif - 1)]           TensorBoard，每 1,000 步一个读数：全部 router 里最差的一个的 MaxVio
    reff   [(step, min_hard_eff_normalized)]  TensorBoard，每 1,000 步：全部 router 里有效使用率最低的一个"""
    path = f"{SRC}/state.json" if key == "461b" else f"{SRC}/state_{key}.json"
    try:
        mt = os.path.getmtime(path)
        if _STEPS.get(key, (None, None))[0] != mt:
            st = json.load(open(path))
            steps = sorted(((int(k), v) for k, v in (st.get("steps") or {}).items() if str(k).isdigit() and isinstance(v, dict)), key=lambda x: x[0])
            rrec = sorted(((int(k), v) for k, v in (st.get("router") or {}).items() if str(k).isdigit() and isinstance(v, list) and len(v) >= 7), key=lambda x: x[0])

            def tb(name, shift=0.0):       # TensorBoard 的系列按 10 步一块存：键 = step ÷ 10，值 = [数, 个数, 时间]
                return sorted((int(k) * 10, float(v[0]) + shift) for k, v in ((st.get("tb") or {}).get(name) or {}).items()
                              if str(k).isdigit() and isinstance(v, list) and v and isinstance(v[0], (int, float)) and v[0] == v[0])
            _STEPS[key] = (mt, {"steps": steps, "rrec": rrec, "rall": tb("moe/balance/max_lif", -1.0), "reff": tb("moe/balance/min_hard_eff_normalized")})
        return _STEPS[key][1]
    except (OSError, ValueError, AttributeError, TypeError):
        return {}


SHORT = {k: t for k, t, _ in RUNS}


def compare_run(key):
    """训练曲线上可以对比的另一个 run：(key, 短名)。公开版没有（另一个 run 不出，也不能提它），返回 None。"""
    if PUBLIC:
        return None
    o = next((k for k, _, _ in RUNS if k != key), None)
    return (o, SHORT[o]) if o else None


def _curve_data(key, sh):
    """一个 run 的训练曲线数据：给它自己的图用，也给另一个 run 图上的对比线用（Compare with）。
    {"rows": 日志行, "series": [(名字, All 的点, 小数位, 上沿分位)] 四条, "all_xr": All 视图的横轴, "heads": 标题上的数, "last": 最新一步,
     "rm": router 的各个指标 {id: (线, 点)}}"""
    series = []
    rows = log_points(key)
    for name, k, dec in (("CE loss", "lm", 4), ("KD loss", "kd", 4)):
        # All 的 loss = 每 100 步的平均：日志的 iteration 行是每 10 步的平均，10 行再平均一次（横轴取这 100 步的最后一步）
        blocks = {}
        for st, v in rows:
            if isinstance(v.get(k), (int, float)) and v[k] == v[k]:
                blocks.setdefault((st - 1) // 100, []).append((st, v[k]))
        pts = [(b[-1][0], sum(y for _, y in b) / len(b)) for _, b in sorted(blocks.items())] if rows and rows[0][0] <= 200 else []
        if len(pts) < 2:                     # 日志不是从头读到的（读不到原始日志时 rows 是原面板最近 30,000 步的）：用原面板算好的那条
            xs, ys = (sh.get(k) or [[], []])[:2]
            pts = [(x, y) for x, y in zip(xs, ys) if y == y]
        series.append((name, pts, dec, None))
    # 每步耗时：训练日志里每 10 步一条的 elapsed time per iteration，原样画，不做平滑（用户 11-23："这个耗时曲线准吗"、"我记得起伏比较大啊"：
    # 之前用墙钟时间差算、再取 7 点滑动中位数，水平是对的，但把卡顿的尖峰全抹掉了）。只去掉 >= 30 秒的行（每次重启后头一两条，50 - 400 秒）。
    # 纵轴上沿取 99 分位，更高的尖峰画到顶被截掉。state 文件读不到时退回原来的算法。
    logs = [(k, v["ms"] / 1000.0) for k, v in rows if isinstance(v.get("ms"), (int, float)) and v["ms"] < 30000]
    if len(logs) > 1:
        sec, sec_xr = logs, (None if logs[0][0] <= 0.1 * logs[-1][0] else (logs[0][0], logs[-1][0]))     # 日志不是从头留着的时候，横轴从有数据的那一步开始
        sec_head = statistics.median(v for _, v in logs[-10:])                                           # 标题上的数：最近 100 步的中位数
    else:
        xs, ts = (sh.get("t") or [[], []])[:2]
        sec = [((xs[i] + xs[i - 1]) / 2, (ts[i] - ts[i - 1]) / (xs[i] - xs[i - 1])) for i in range(1, len(xs)) if xs[i] > xs[i - 1] and ts[i] > ts[i - 1]]
        sec = [p for p in sec if p[1] <= 30]
        sec = [(sec[i][0], statistics.median(v for _, v in sec[max(0, i - 3):i + 4])) for i in range(len(sec))]
        sec_xr, sec_head = None, (sec[-1][1] if sec else None)
    series.append((tx("每步耗时（秒）", "Time per step (s)"), sec, 2, 0.99))
    # grad norm：share 文件里现在没有这条曲线（All 视图那一格一直是空的），和每步耗时一样直接画 state 文件里每 10 步一条的日志
    xs, ys = (sh.get("gn") or [[], []])[:2]
    gn, gn_xr, gn_head = [(x, y) for x, y in zip(xs, ys) if y == y], None, None
    if len(gn) < 2:
        gn = [(k, v["gn"]) for k, v in rows if isinstance(v.get("gn"), (int, float)) and v["gn"] == v["gn"]]
        if len(gn) > 1:
            gn_xr = None if gn[0][0] <= 0.1 * gn[-1][0] else (gn[0][0], gn[-1][0])
            gn_head = statistics.median(v for _, v in gn[-10:])                                           # 标题上的数：最近 100 步的中位数
    series.append(("grad norm", gn, 3, 0.99))
    last = rows[-1][0] if len(rows) > 1 else max((pts[-1][0] for _, pts, _, _ in series if pts), default=0)
    stt = _state(key)
    rrec, rall, reff = stt.get("rrec") or [], stt.get("rall") or [], stt.get("reff") or []

    def rcol(i):
        return [(k, float(v[i])) for k, v in rrec if isinstance(v[i], (int, float)) and v[i] == v[i]]
    rm = {"max": (rcol(2), rall), "mean": (rcol(1), None), "under": (rcol(3), None), "zero": (rcol(4), None), "eff": (reff, reff),
          "bmean": (rcol(5), None), "bmax": (rcol(6), None)}
    return {"rows": rows, "series": series, "all_xr": {2: sec_xr, 3: gn_xr}, "last": last, "rm": rm,
            "heads": {0: sh.get("lm100"), 1: sh.get("kd100"), 2: sec_head, 3: gn_head}}          # CE / KD 标题上的数 = 最近 100 步的平均


def _win(d, lo, hi):
    """一个 run 在 (lo, hi] 这一段的四条曲线：用每 10 步一条的日志；这一段的日志已经没有了（原面板只留最近 30,000 步）或读不到，
    就退回 All 的那条（点更稀）。每步耗时和 All 一样只去掉 >= 30 秒的行。"""
    lat = [(k, v) for k, v in d["rows"] if lo < k <= hi]

    def col(f, scale=1.0):
        return [(k, v[f] * scale) for k, v in lat if isinstance(v.get(f), (int, float)) and v[f] == v[f]]
    cols = [col("lm"), col("kd"), [q for q in col("ms", 0.001) if q[1] < 30], col("gn")]
    return [c if len(c) > 1 else [q for q in d["series"][i][1] if lo < q[0] <= hi] for i, c in enumerate(cols)]


def train_curves(key, sh):
    """三个视图（LATEST_VIEWS）：All = 全程（loss 是 100 步平均），Latest 1000 / Latest 5000 = 最近 1,000 / 5,000 步（训练日志每 10 步一个点）。"""
    d = _curve_data(key, sh)
    series, all_xr, last, sec_head, gn_head = d["series"], d["all_xr"], d["last"], d["heads"][2], d["heads"][3]
    # Compare with（用户 11-23 20:4x："追加第4个，Compare with 461B / 59B 就是个checkbox，default off"、"checkbox被check了，把相同range的
    # 59B/461B，用绿色画出来"）：另一个 run 在同一段步数里的曲线。每张图平时一份（.ownv）；另一个 run 在这段横轴里有数据的，再备一份带绿线的
    # （.cmpv，纵轴容纳两条线），勾选框切换看哪一份。另一个 run 在这一段没有数据的图只有一份，勾不勾都一样。
    cmp = compare_run(key)
    osh = read_share(cmp[0]) if cmp else None
    od = _curve_data(cmp[0], osh) if osh else None
    own_short, oth_short = SHORT.get(key, key), (cmp[1] if cmp else "")

    def chart(cid, pts, dec, top, xr, dots=None, count=False, cap=None, o_pts=None, o_dots=None):
        own = curve_svg(cid, pts, dec, top, xr, dots, count, cap)
        if od is None:
            return own
        lo, hi = _xrange(pts, xr)
        o2, d2 = [q for q in (o_pts or []) if lo <= q[0] <= hi], [q for q in (o_dots or []) if lo <= q[0] <= hi]
        leg = f'<i class="k"></i>{esc(own_short)}<i class="k g"></i>{esc(oth_short)}'
        if len(o2) < 2 and not d2:       # 勾了也没有线可画（比如 461B 的最近几千步，59B 还没跑到）：写明原因，图还是那一份
            return (f'<div class="clg cmpv">{leg}{tx("：这一段步数没有数据", ": no data in this step range")}</div>' + own)
        return (f'<div class="clg cmpv">{leg}</div><div class="ownv">{own}</div><div class="cmpv">'
                + curve_svg(cid + "c", pts, dec, top, xr, dots, count, cap, o2, d2, oth_short) + "</div>")
    wins = {vid: (_win(d, last - n, last), (max(0, last - n), last)) for vid, n, _ in LATEST_VIEWS}
    owins = {vid: _win(od, last - n, last) for vid, n, _ in LATEST_VIEWS} if od else {}
    # 第五张：router（用户 11-23 20:1x："训练曲线加上 router balance"、"这个你要说下，你们是怎么做的？"；20:3x 确认图上是 MaxVio max 之后：
    # "MaxVio mean 也画上去，应该还有些别的指标，但是你可以挂tab而不是多一个图"）。还是一格，格子里一排按钮切换指标（ROUTER_TABS），
    # 每个指标一张图、一个标题上的数、一行说明。数都是训练自己打出来的，原面板读进 state 文件，这里照样画，不做平滑：
    #   日志的几项（`[qbk3]` 日志行，每 100 步，只管写日志的那个进程上的 router：461B 是 93 个里的 23 个，59B 是全部 47 个）画成线；
    #   全部 router 的读数（TensorBoard，每 1,000 步）画成点。MaxVio max 两种都有，线和点画在一张图上。
    #   标题上的数：全部 router 的读数取最近 5 次的中位数（原面板的警告也是这个口径，MaxVio 超过 5 警告）；日志的项取最近 10 条（1,000 步）
    #   的中位数；个数取最新一条。
    r_here, r_tot = ROUTERS.get(key, ("?", "?"))
    rall, reff = d["rm"]["max"][1], d["rm"]["eff"][0]

    def rcol(i):
        return d["rm"][{1: "mean", 2: "max", 3: "under", 4: "zero", 5: "bmean", 6: "bmax"}[i]][0]

    def med(pts, n):
        return statistics.median(v for _, v in pts[-n:]) if pts else None
    LN, DT, SP = '<i class="k line"></i>', '<i class="k dot"></i>', tx("　", " &nbsp; ")
    log_zh, log_en = f"训练日志里的 {r_here} 个 router，每 100 步", f"the {r_here} routers of the training log, every 100 steps"
    all_zh, all_en = f"全部 {r_tot} 个 router，每 1,000 步", f"all {r_tot} routers, every 1,000 steps"
    m10, m5, new = tx("标题上的数 = 最近 10 条的中位数", "number in the title = median of the last 10 samples"), \
        tx("标题上的数 = 最近 5 次的中位数", "number in the title = median of the last 5 readings"), tx("标题上的数 = 最新一条", "number in the title = latest sample")
    vmax, vmean, bmean, bmax = rcol(2), rcol(1), rcol(5), rcol(6)
    # id -> (线, 点, 小数位, 标题上的数, 纵轴：True = 个数（整数刻度）/ 数字 = 这个量的上限 / False = 普通, 说明)
    rdata = {
        "max": (vmax, rall, 2, med(rall, 5) if rall else med(vmax, 10), False,
                tx("MaxVio = 最忙的 expert 的 token 数 ÷ 平均 − 1（0 = 完全均匀），取最差的 router",
                   "MaxVio = tokens of the busiest expert ÷ average − 1 (0 = perfectly even), worst router")
                + f"<br>{LN}{tx(log_zh, log_en)}{SP}{DT}{tx(all_zh, all_en)}{SP}" + tx("标题上的数 = 点的最近 5 次中位数", "number in the title = median of the dots' last 5 readings")),
        "mean": (vmean, None, 2, med(vmean, 10), False,
                 tx(f"同一个 MaxVio，对{log_zh.replace('，每 100 步', '')} 取平均，每 100 步", f"The same MaxVio, averaged over {log_en}") + f"<br>{m10}"),
        "under": (rcol(3), None, 0, None, True,
                  tx(f"{log_zh.replace('，每 100 步', '')} 中，token 数不到平均 0.1 倍的 expert 个数，每 100 步",
                     f"Experts with fewer than 0.1× the average tokens, among {log_en}") + f"<br>{new}"),
        "zero": (rcol(4), None, 0, None, True,
                 tx(f"{log_zh.replace('，每 100 步', '')} 中，一个 token 都没接到的 expert 个数，每 100 步", f"Experts that got no token at all, among {log_en}") + f"<br>{new}"),
        "eff": (reff, reff, 3, med(reff, 5), 1.0,
                tx("有效使用率 = 按负载算的有效 expert 数 ÷ expert 总数（1 = 全部用上），取最低的 router",
                   "Effective use = effective number of experts by load ÷ number of experts (1 = all in use), lowest router")
                + f"<br>{DT}{tx(all_zh, all_en)}{SP}{m5}"),
        "bmean": (bmean, None, 3, med(bmean, 10), False,
                  tx(f"bias range = 一个 router 里各 expert 的 QBK3 平衡 bias 的最大值 − 最小值；对{log_zh.replace('，每 100 步', '')} 取平均，每 100 步",
                     f"Bias range = largest − smallest QBK3 balancing bias among a router's experts; averaged over {log_en}") + f"<br>{m10}"),
        "bmax": (bmax, None, 3, med(bmax, 10), False,
                 tx(f"bias range = 一个 router 里各 expert 的 QBK3 平衡 bias 的最大值 − 最小值；{log_zh.replace('，每 100 步', '')} 里最大的一个，每 100 步",
                    f"Bias range = largest − smallest QBK3 balancing bias among a router's experts; the largest among {log_en}") + f"<br>{m10}"),
    }
    for mid in ("under", "zero"):                               # 个数：标题上是最新一条
        if rdata[mid][0]:
            rdata[mid] = rdata[mid][:3] + (rdata[mid][0][-1][1],) + rdata[mid][4:]
    rtabs = [(mid, tx(zh, en)) for mid, zh, en in ROUTER_TABS if rdata[mid][0]]
    names = [("all", "All")] + [(vid, lab) for vid, _, lab in LATEST_VIEWS]
    grids = {v: [] for v, _ in names}
    router_cells = {}
    if rtabs:
        r_end = max([last] + [rdata[mid][0][-1][0] for mid, _ in rtabs])      # 和另外四张图同一段横轴
        rm0 = RM_DEFAULT if any(mid == RM_DEFAULT for mid, _ in rtabs) else rtabs[0][0]

        def hid(mid):
            return "" if mid == rm0 else " hidden"
        heads = "".join(f'<b class="rm" data-m="{mid}" style="margin-left:4px"{hid(mid)}>{rdata[mid][3]:.{rdata[mid][2]}f}</b>' for mid, _ in rtabs if rdata[mid][3] is not None)
        tabs = '<div class="tog rtabs">' + "".join(f'<button class="rmb{" on" if mid == rm0 else ""}" data-m="{mid}">{esc(lab)}</button>' for mid, lab in rtabs) + "</div>"
        notes = "".join(f'<div class="rnote rm" data-m="{mid}"{hid(mid)}>{rdata[mid][5]}</div>' for mid, _ in rtabs)
        for view, n in [("all", None)] + [(vid, n) for vid, n, _ in LATEST_VIEWS]:
            body = []
            for mid, _ in rtabs:
                line, dots, dec, _, ax, _ = rdata[mid]
                count, cap = ax is True, (ax if isinstance(ax, float) else None)
                o_line, o_dots = (od["rm"].get(mid) or (None, None)) if od else (None, None)
                if n is None:
                    svg = chart(f"tc-{key}-r{mid}", line, dec, None, None, dots, count, cap, o_line, o_dots) if len(line) > 1 else ""
                else:
                    wl, wd = [q for q in line if q[0] > r_end - n], ([q for q in dots if q[0] > r_end - n] if dots is not None else None)
                    svg = chart(f"tc-{key}-{view}-r{mid}", wl, dec, None, (max(0, r_end - n), r_end), wd, count, cap, o_line, o_dots) if wl else ""
                body.append(f'<div class="rm" data-m="{mid}"{hid(mid)}>{svg}</div>')
            router_cells[view] = (f'<div class="card vcell zoomable" title="{tx("点击放大", "click to enlarge")}"><div class="vt">Router balance{heads}</div>'
                                  f'{tabs}{notes}{"".join(body)}</div>')
    for i, (name, pts, dec, top) in enumerate(series):
        hv = d["heads"].get(i) if d["heads"].get(i) is not None else (pts[-1][1] if pts else None)
        head = f' <b style="margin-left:4px">{hv:.{dec}f}</b>' if hv is not None else ""
        svgs = {"all": chart(f"tc-{key}-{i}", pts, dec, top, all_xr.get(i), o_pts=(od["series"][i][1] if od else None)) if len(pts) > 1 else ""}
        for vid, n, _ in LATEST_VIEWS:
            wp, xr = wins[vid]
            # 每步耗时的上沿：最近 1,000 步只有 100 个点，取 98 分位（最高的一两个尖峰画到顶）；点多的时候和 All 一样取 99 分位
            ltop = (0.98 if n <= 1000 else 0.99) if i == 2 else top
            svgs[vid] = chart(f"tc-{key}-{vid}-{i}", wp[i], dec, ltop, xr, o_pts=(owins[vid][i] if od else None)) if len(wp[i]) > 1 else ""
        # zoomable：点一下，页面脚本把这一格复制到一个盖在页面上的大窗口里（用户 11-23："点击可以出一个大window"）
        for view, svg in svgs.items():
            grids[view].append(f'<div class="card vcell zoomable" title="{tx("点击放大", "click to enlarge")}"><div class="vt">{esc(name)}{head}</div>{svg}</div>')
    for view, cell in router_cells.items():
        grids[view].append(cell)
    # data-n = 这个视图的按钮名：放大窗口里的切换按钮照这个写
    return (f'<h3>{tx("训练曲线", "Training curves")}</h3>'
            '<div class="tog">' + "".join(f'<button class="sw" data-k="tc" data-x="{v}">{lab}</button>' for v, lab in names) + '</div>'
            + "".join(f'<div class="vgrid two boxes tcgrid" data-x="{v}" data-n="{lab}"{"" if v == TC_DEFAULT else " hidden"}>{"".join(grids[v])}</div>' for v, lab in names))


def run_state(sh):
    """(good / warn / bad, 一句话状态)。"""
    it = sh["it"]
    if not sh.get("running"):
        if it >= TOTAL:
            return "good", tx("已经全部跑完", "The run is finished")
        if it == PHASE1:
            return "warn", tx("Phase 1 跑完了，现在没有 job 在跑", "Phase 1 is finished; no job is running now")
        return "bad", tx("现在没有 job 在跑", "No job is running now")
    if sh.get("bad"):
        # 用户 11-23 20:15："这个换成叹号emoji吧，而且不要说严重问题，就有1个问题"：在跑但有问题 = ❗ + "有 N 个问题"（没有 job 在跑时还是 ✕）
        return "prob", tx(f"在跑，但有 {sh['bad']} 个问题" + (f"、{sh['warn']} 条警告" if sh.get("warn") else ""),
                          f"Running, but with {sh['bad']} problem(s)" + (f" and {sh['warn']} warning(s)" if sh.get("warn") else ""))
    if sh.get("warn"):
        return "warn", tx(f"在跑，有 {sh['warn']} 条警告", f"Running, with {sh['warn']} warning(s)")
    return "good", tx("在跑，没有问题", "Running, no problems")


def badge(state):
    if state == "prob":
        return '<span class="st emoji">❗</span>'
    return f'<span class="st {state}">{ {"good": "✓", "warn": "!", "bad": "✕"}[state] }</span>'


def bar(it, eta1, eta2, now, more=()):
    """一条进度条：全程的进度，条上一道竖线标出 Phase 1 结束的位置；下面一排框：Phase 1、全程各自预计什么时候跑完（用户 11-23："挂两个 box 醒目些"），
    再加 more = [(名字, 大字, 小字)]（速度、最新 checkpoint，用户 11-23："也变成可见的大box"）。"""
    p, p1 = min(100.0, 100.0 * it / TOTAL), 100.0 * PHASE1 / TOTAL

    def box(label, goal, eta):
        if it >= goal:
            value, sub = tx("已完成", "done"), ""
        elif not eta:
            value, sub = "-", tx("预计时间暂时算不出", "no estimate yet")
        else:
            value, sub = clock(eta), tx(f"还有 {dur(eta - now)}", f"{dur(eta - now)} left")
        goal_txt = tx(f"到 step {num(goal)}，{tokens(goal)} token", f"at step {num(goal)}, {tokens(goal)} tokens")
        return (f'<div class="eta"><div class="k">{label}</div><div class="v">{value}</div>'
                f'<div class="s">{sub + tx("　·　", " · ") if sub else ""}{goal_txt}</div></div>')
    return (f'<div class="bar"><div class="bh"><b>step {num(it)} / {num(TOTAL)}{tx("，", ", ")}{tokens(it)} / {tokens(TOTAL)} {tx("token", "tokens")}</b><b>{p:.2f}%</b></div>'
            f'<div class="track"><div class="fill" style="width:{p:.2f}%"></div><div class="mark" style="left:{p1:.2f}%"></div></div>'
            f'<div class="ml"><span style="left:{p1:.2f}%">'
            + tx(f"Phase 1 结束（step {num(PHASE1)}，{tokens(PHASE1)}）", f"Phase 1 ends (step {num(PHASE1)}, {tokens(PHASE1)})") + '</span></div>'
            f'<div class="etas">{box(tx("Phase 1 预计跑完", "Phase 1 expected to finish"), PHASE1, eta1)}'
            f'{box(tx("全程预计跑完", "Whole run expected to finish"), TOTAL, eta2)}'
            + "".join(f'<div class="eta"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{s_}</div></div>' for k, v, s_ in more)
            + "</div></div>")


def panel(key, summary, sh, first, extra=()):
    """一个 run 的主 tab。extra = [(子 tab 名, HTML)]：有的话，下面分成"训练"加这几个子 tab；没有就只有训练的内容。"""
    head = f'<section id="p-{key}"{"" if first else " hidden"}>'
    subbar = (f'<div class="subtabs"><button class="sub on" data-s="s-{key}-0">{tx("训练", "Training")}</button>'
              + "".join(f'<button class="sub" data-s="s-{key}-{i}">{esc(lab)}</button>' for i, (lab, _) in enumerate(extra, 1))
              + f'</div><div id="s-{key}-0">' if extra else "")
    tail = ("</div>" + "".join(f'<div id="s-{key}-{i}" hidden>{body}</div>' for i, (_, body) in enumerate(extra, 1)) if extra else "") + "</section>"
    if not sh:
        return head + subbar + tx(f"<p>读不到这个 run 的数据（{esc(SRC)}/share_{key}.json）。</p>",
                                  f"<p>Cannot read this run's data ({esc(SRC)}/share_{key}.json).</p>") + tail
    sm = read_summary(summary)
    it, now = int(sh["it"]), float(sh.get("now") or 0)
    raw = sh.get("raw") or {}
    if raw.get("ckpt") is not None:               # 最新 checkpoint：直接读 checkpoint 目录里的 latest_checkpointed_iteration.txt
        sm["ckpt"] = raw["ckpt"]
    if raw:                                       # validation loss：训练日志里最新的一条 "validation loss at iteration N"（没有就是 "-"）
        sm["val"] = (max(raw["val"]), raw["val"][max(raw["val"])]) if raw.get("val") else None
    mon_now = float(sh.get("mon_now") or now)     # 原面板那份数据的时间
    state, words = run_state(sh)
    o = [head]
    # 最上面总有一句状态：✓ 在跑，没有问题 / ! 在跑，有 N 条警告 / ❗ 在跑，但有 N 个问题 / ✕ 没有 job 在跑。
    # 用户 11-23 先让去掉过"在跑，有 3 条警告"那一行，后来看到严重问题时的 ✕ 一行，要求没问题时对应地写 ✓；具体内容在下面的"警告"一节
    o.append(f'<p class="status">{badge(state)}<b>{esc(words)}</b></p>')
    if time.time() - mon_now > STALE_S:           # 进度和最近的曲线是直接读训练日志的，不受影响；受影响的是原面板的判断和预测
        o.append('<p class="stale">' + tx(f"原面板已经 {dur(time.time() - mon_now)}没有更新，警告和预计时间可能过时了。",
                                          f"The source dashboard has not updated for {dur(time.time() - mon_now)}; the warnings and the expected finish times may be out of date.") + "</p>")
    o.append(subbar)

    wb = wandb_link(key)
    if wb:
        o.append(f'<p class="wblink"><a href="{esc(wb[1])}" target="_blank" rel="noopener">W&amp;B ↗</a>'
                 f'<span class="muted">{esc(wb[0])}</span></p>')
    o.append(f'<h3>{tx("警告", "Warnings")}</h3><div class="card">')
    n_flag = int(sh.get("warn") or 0) + int(sh.get("bad") or 0)
    if not n_flag:
        o.append(tx("<p>没有警告。</p>", "<p>No warnings.</p>"))
    elif sm["flagged"]:
        o.append('<ul class="warns">')
        for lv, t, detail, do in sorted(sm["flagged"], key=lambda x: x[0] != "ALERT"):
            name, body, act = warn_text(t, detail, do)
            if PUBLIC and PUBLIC_WORD.search(f"{name} {body} {act}"):      # 公开版：提到 59B 的那一条不出
                continue
            level = tx("🚨 问题", "🚨 Problem") if lv == "ALERT" else tx("❗ 警告", "❗ Warning")
            where = ""
            if t == "Storage reads":         # 能知道是哪个 node 的就写出来（用户 11-23）：训练日志里这 3 小时报过慢读的 node
                ns = slow_nodes(raw)
                if ns:
                    where = ("<div>" + tx("node（训练日志，最近 3 小时）：", "Nodes (training log, last 3 h): ") + tx("；", "; ").join(
                        esc(n) + tx(f"（最长 {mx} 秒，最近 {time.strftime('%H:%M', time.localtime(tl))}）", f" (longest {mx} s, latest {time.strftime('%H:%M', time.localtime(tl))})")
                        for n, _, mx, tl in ns[:6]) + (tx(f" 等 {len(ns)} 个", f" and {len(ns) - 6} more") if len(ns) > 6 else "") + "</div>")
            o.append(f'<li><b>{level}{tx("：", ": ")}{esc(name)}</b><div>{esc(body)}</div>{where}'
                     + (f'<div class="muted">{tx("建议：", "What to do: ")}{esc(act)}</div>' if act else "") + "</li>")
        o.append("</ul>")
    else:
        o.append(tx(f"<p>❗ 有 {n_flag} 条，但读不到是哪几项。</p>", f"<p>❗ {n_flag} flagged, but the list of items could not be read.</p>"))
    o.append("</div>")

    more = []
    if sh.get("pace"):
        more.append((tx("速度", "Speed"), tx(f'{num(sh["pace"] * 3600)} 步/小时', f'{num(sh["pace"] * 3600)} steps/h'),
                     tx(f'{1 / sh["pace"]:.2f} 秒一步', f'{1 / sh["pace"]:.2f} s per step')))
    if sm["ckpt"] is not None:
        # 大字 = 最新 checkpoint 的 step / 训练现在跑到的 step（用户 11-23："step 17,000 -> step 17,000 / <latest iteration>"、
        # "这个更新的时候，把last iteration也更新"）：后一个数每轮跟着进度走
        more.append((tx("最新 checkpoint / iteration", "Latest checkpoint / iteration"), f'step {num(sm["ckpt"])} / {num(it)}',     # 框名也照这个写（用户 11-23）
                     f'{tokens(sm["ckpt"])} {tx("token", "tokens")}{tx("，", ", ")}{100.0 * sm["ckpt"] / TOTAL:.2f}%'))
    o.append(f'<h3>{tx("训练进度", "Training progress")}</h3><div class="card">' + bar(it, sh.get("eta1"), sh.get("eta2"), now, more) + "</div>")

    rows = []
    if sh.get("lm100") is not None:
        rows.append((tx("CE loss（100 步平均）", "CE loss (100-step mean)"), f'{sh["lm100"]:.4f}'))
    if sh.get("kd100") is not None:
        rows.append((tx("KD loss（100 步平均）", "KD loss (100-step mean)"), f'{sh["kd100"]:.4f}'))
    rows.append(("Validation loss", (f'{sm["val"][1]:.4f}' + tx(f'（step {num(sm["val"][0])}）', f' (step {num(sm["val"][0])})')) if sm["val"] else "-"))   # 没有数就写 "-"，行照样留着
    # 速度、最新 checkpoint 在上面的大框里，表里不再重复
    # 当前 job / 接力 job 两列去掉了（用户 11-23："这个不要了吧"）
    ths, tds = "".join(f'<th class="l">{esc(a)}</th>' for a, _ in rows), "".join(f'<td class="l">{esc(b)}</td>' for _, b in rows)
    cmp = compare_run(key)
    if cmp and read_share(cmp[0]):       # 第 4 列：一个勾选框，默认不勾；勾上以后训练曲线上用绿色加画另一个 run 同一段步数的曲线（见 train_curves）
        ths += f'<th class="l">Compare with {esc(cmp[1])}</th>'
        tds += f'<td class="l"><input type="checkbox" class="cmpcb" data-run="{key}"></td>'
    o.append(f'<h3>{tx("现在的数字", "Current numbers")}</h3>' + '<div class="card"><div class="scroll"><table class="full even"><thead><tr>' + ths
             + "</tr></thead><tbody><tr>" + tds + "</tr></tbody></table></div></div>")   # 横着放：一行名字，一行数
    o.append(train_curves(key, sh))

    o.append(tail)
    return "".join(o)


_BASE = {"t": 0.0, "refs": None}


def rname(r):
    """baseline 的显示名字：每条带中文、英文两个名字，按当前语言取。"""
    return r["name"][LANG]


def baselines(ex):
    """实验列表里的 baseline，和 eval 报告"59B val loss"页签同一份名单、同一批数：
    [{"id", "code", "name"（{"zh", "en"} 两个名字）, "size", "vocab", "light", "dark"（两种模式下的颜色）, "on"（默认勾选）, "own"（自己的 tokenizer，只能比 bpb）,
      "v": {"8k" / "32k": {"loss" / "bpb": {指标: 数}}}}]。结果缓存 BASE_TTL 秒。"""
    if _BASE["refs"] is not None and time.time() - _BASE["t"] < BASE_TTL:
        return _BASE["refs"]
    refs = []
    try:
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import gen_eval_html as G
        import prod_isodoc_section as P
        R, css = G.load(), G.CSS + P.PROD_FAM_CSS

        def colour(var):        # 报告的 CSS 里这个变量的值：第一处是浅色模式的，第二处是深色模式的
            hexes = re.findall(r"(?<![\w-])" + re.escape(var) + r":(#[0-9a-fA-F]{3,8})", css)
            return (hexes[0], hexes[1] if len(hexes) > 1 else hexes[0]) if hexes else ("#898781", "#898781")
        # 我们的 59B derisk：每个窗口取它最后一个测过全套的 checkpoint；排在名单最前面，默认勾选，用报告里 ladder 那一系的青绿色
        res, v, last = P.load() or {}, {}, 0
        for wk, win in (("8k", 8192), ("32k", 32768)):
            full = {it: d for it, d in (res.get(win) or {}).items() if d.get("kind") == "full"}
            if full:
                it = max(full)
                last = max(last, it)
                v[wk] = {sec: {k: full[it]["metrics"][k][sec] for k, _ in ISO_ALL
                               if k in full[it]["metrics"] and isinstance(full[it]["metrics"][k].get(sec), (int, float))} for sec in ("loss", "bpb")}
        # 它一路上每个测过的 checkpoint（用户 11-23："59B我们有个derisk，你把那个曲线也搬进来"、"但是只展示nearby的点"）：
        # {窗口: {loss / bpb: {指标: [[step, 值]]}}}；页面只画和当前 run 的进度相近的那几个点
        curve = {}
        for wk, win in (("8k", 8192), ("32k", 32768)):
            for it, d in sorted((res.get(win) or {}).items()):
                for k, _ in ISO_CHART:
                    m = (d.get("metrics") or {}).get(k)
                    for sec in ("loss", "bpb"):
                        if isinstance(m, dict) and isinstance(m.get(sec), (int, float)):
                            curve.setdefault(wk, {}).setdefault(sec, {}).setdefault(k, []).append([it, m[sec]])
        if v:
            light, dark = colour("--c3")
            refs.append({"id": 0, "code": P.RUN, "name": {"zh": f"59B derisk（step {last:,}）", "en": f"59B derisk (step {last:,})"},
                         "curve": curve, "cname": {"zh": "59B derisk 曲线", "en": "59B derisk curve"},
                         "size": next((x for k, x in {**G.REF_SIZE, **G.DOWN_SIZE}.items() if k.startswith(P.RUN)), ""), "vocab": P.VOCAB,
                         "light": light, "dark": dark, "on": True, "own": False, "v": v, "derisk": True})
        for ch, q, key, col, on in P.REFS:
            if ch in REF_DROP:
                continue
            v = {}
            for wk, suf in (("8k", ""), ("32k", "_W32K")):
                m = R.get((ch + suf, q))
                if m:
                    v[wk] = {sec: {k: m[k][sec] for k, _ in ISO_ALL if k in m and isinstance(m[k].get(sec), (int, float))} for sec in ("loss", "bpb")}
            if not v:
                continue            # 还没有结果的不列出来，和报告一样
            tw = P.SIZE_AS.get(ch, ch)
            size = (G.REF_SIZE.get(ch) or G.DOWN_SIZE.get(ch) or ((G.ladder_size(tw, q) or ("",))[0] if q != "ref" else "") or P.SIZE_OWN.get(ch, ""))
            vocab = (G.REF_VOCAB.get(ch) if q == "ref" else G.ladder_vocab(tw, q)) or P.VOCAB_OWN.get(ch)
            light, dark = colour(col)
            refs.append({"id": len(refs), "code": ch, "name": {"zh": P.TX["zh"][key], "en": P.TX["en"][key]}, "size": size, "vocab": vocab, "light": light, "dark": dark,
                         "on": bool(on) and ch not in REF_OFF, "own": ch in P.OWN_TOK, "v": v})
    except Exception as e:      # 报告的模块读不了：只剩导出文件里的 Base 一条
        print(f"{time.strftime('%F %T')} baseline 读不了（{type(e).__name__}: {e}），只用导出文件里的 {ISO_BASE[1]}", file=sys.stderr, flush=True)
        refs = []
    if not refs:
        win = (((ex.get("references") or {}).get(ISO_BASE[0]) or {}).get("iso_doc") or {}).get("windows") or {}
        v = {wk: {"loss": w.get("metrics") or {}, "bpb": w.get("metrics_bpb") or {}} for wk, w in win.items()}
        if v:
            refs = [{"id": 0, "code": ISO_BASE[2], "name": {"zh": ISO_BASE[1], "en": ISO_BASE[1]}, "size": "30B-A3B", "vocab": 151936, "light": "#898781", "dark": "#898781",
                     "on": True, "own": False, "v": v}]
    _BASE.update(t=time.time(), refs=refs)
    return refs


# 测试 job 的实时状态（11-23：导出文件里 5 个 461B 下游 job 写着 "stopped: Error … exit=143"，其实是被抢占后 Slurm 自动重新排队了；
# 那句是被抢占那次尝试在日志里留下的最后一行）。所以 job 还在 Slurm 队列里时，页面按 Slurm 的状态显示（排队 / 在跑），导出文件的原文放在悬停里。
# 测试汇总文件（evals_export.json）之外的 iso-doc 结果（用户 11-23："iso doc测试5000 10000不是有分了吗"）：Doc-isolate测试 会话给新 59B
# 每 5,000 步测一次，job 记在 <目录>/jobs.tsv，结果是 <目录>/out/<前缀>[_W32K]_it<N>.json（8K 没有后缀，32K 是 _W32K；
# metrics = {指标: {"loss", "ppl", "bpb"}}）。读进来并成汇总文件里 checkpoint 的样子，页面其余部分不用区分来源。
EXTRA_ISO = {"59B_v2": ("/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_doc_isolate/_v2",
                        "ULTRA59B_MUONH_KD_QBK3_V2")}


def load_export():
    """evals_export.json，再并上 EXTRA_ISO 里的 iso-doc 结果：汇总文件里已经有 iso_doc 的 checkpoint 不动；没有的补上（新的 step 新建一条）。"""
    ex = json.load(open(f"{SRC}/evals_export.json"))
    for xkey, (d, prefix) in EXTRA_ISO.items():
        run = (ex.get("runs") or {}).get(xkey)
        if not isinstance(run, dict):
            continue
        cks = run.setdefault("checkpoints", {})
        jobs = {}
        try:
            for line in open(f"{d}/jobs.tsv", errors="replace"):
                f = line.rstrip("\n").split("\t")
                m = re.match(r"iter (\d+)$", f[3]) if len(f) > 3 else None
                if m and f[1].isdigit():
                    jobs[int(m.group(1))] = f[1]
        except OSError:
            pass
        found = {int(m.group(1)) for fp in glob.glob(f"{d}/out/{prefix}_it*.json") + glob.glob(f"{d}/out/{prefix}_W32K_it*.json")
                 for m in [re.search(r"_it(\d+)\.json$", fp)] if m}
        for st in sorted(found | set(jobs)):
            c = cks.setdefault(str(st), {})
            if c.get("iso_doc"):
                continue
            wins = {}
            for w, suf in (("8k", ""), ("32k", "_W32K")):
                try:
                    m = json.load(open(f"{d}/out/{prefix}{suf}_it{st}.json")).get("metrics") or {}
                except (OSError, ValueError, AttributeError):
                    continue
                wins[w] = {"metrics": {k: v["loss"] for k, v in m.items() if isinstance(v, dict) and isinstance(v.get("loss"), (int, float))},
                           "metrics_bpb": {k: v["bpb"] for k, v in m.items() if isinstance(v, dict) and isinstance(v.get("bpb"), (int, float))}}
            c["iso_doc"] = {"state": "done" if len(wins) == 2 else "submitted", "job": jobs.get(st), "windows": wins}
    return ex


_SLURM = {"t": 0.0, "ids": None, "v": {}}


def slurm_live(ex):
    """{job id: (state, reason, expected start)} of the evaluation jobs of the export that are still in Slurm's queue; one read-only squeue,
    cached 60 s (the zh and the en page of one round share it); {} when squeue does not answer."""
    ids = sorted({str(x["job"]) for r in (ex.get("runs") or {}).values() for c in (r.get("checkpoints") or {}).values()
                  for x in (c.get("iso_doc"), c.get("downstream")) if isinstance(x, dict) and str(x.get("job") or "").isdigit()})
    if _SLURM["ids"] == ids and time.time() - _SLURM["t"] < 60:
        return _SLURM["v"]
    live = {}
    if ids:
        try:
            out = subprocess.run(["squeue", "-h", "-j", ",".join(ids), "-o", "%i|%T|%r|%S"], capture_output=True, text=True, timeout=15).stdout
            for line in out.splitlines():
                f = line.split("|")
                if len(f) >= 4:
                    live[f[0]] = (f[1], f[2], f[3])
        except (OSError, subprocess.SubprocessError):
            live = {}
    _SLURM.update(t=time.time(), ids=ids, v=live)
    return live


def live_tag(x, live):
    """(css kind, short word, hover text) from Slurm for a job that is still queued or running, or None (then the export's state is shown)."""
    job = str((x or {}).get("job") or "")
    if job not in live:
        return None
    st, reason, start = live[job]
    raw = str((x or {}).get("state") or "")
    when = start.replace("T", " ")[:16] if start and start[:1].isdigit() else ""
    if st in ("PENDING", "REQUEUED", "REQUEUE_HOLD"):
        hover = f"Slurm: job {job} {st} ({reason})" + (tx(f"，预计 {when} 开始", f", expected to start {when}") if when else "")
        return "wait", tx("在排队", "queued"), hover + (tx("；导出文件：", "; export: ") + raw if raw else "")
    if st in ("RUNNING", "CONFIGURING", "COMPLETING"):
        return "run", tx("还在跑", "running"), f"Slurm: job {job} {st}" + (tx("；导出文件：", "; export: ") + raw if raw else "")
    return None


def eval_panel(key):
    """一个 run（EVAL_RUNS[key]）的测试结果，[(子 tab 名, HTML)]。"val_loss测试"照 eval 报告"59B val loss"页签：窗口 8K / 32K、视图 val_loss / bpb 两排按钮，
    下面是曲线图（再按指标切换）和数据表。"downstream测试"是下游任务表（每个任务一行，每个 checkpoint 一列），没跑完的、无效的分数都写 "-"。"""
    try:
        ex = load_export()
        xkey, short, run_name, run_size, run_vocab = EVAL_RUNS[key]
        cks = sorted(ex["runs"][xkey]["checkpoints"].items(), key=lambda kv: int(kv[0]))
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return [(tx("val_loss 测试", "val_loss eval"), tx("<p>读不到测试结果。</p>", "<p>Cannot read the evaluation results.</p>"))]
    if not cks:
        return [(tx("val_loss 测试", "val_loss eval"), tx("<p>还没有测过的 checkpoint。</p>", "<p>No checkpoint has been evaluated yet.</p>"))]
    # 版式和顺序照 eval 报告的"59B val loss"页签：最上面一排按钮（窗口、视图）管下面的图和表；图 → 实验列表（勾选哪些 baseline 画在图上）→ 数据表
    refs = [r for r in baselines(ex) if not (PUBLIC and r.get("derisk"))]        # 公开版不出 59B derisk
    # "<另一个 run> Live"（用户 11-23 20:5x："在59B derisk 下面 挂多一个 461B/59B Live 只有右面的一个checkbox，default off，如果点击了，
    # 可以把val_loss和downstream，对应区间的 461B/59B live 也画出来，颜色选用明亮的绿色"）：另一个正在训的 run 自己的 checkpoint，
    # 落在这张图横轴范围里的那些；数据就是页面里另一个 run 的那一份（脚本里的 DS[run]），不另存。公开版没有。
    okey = next((k for k in EVAL_RUNS if k != key), None) if not PUBLIC else None
    live = (okey, f"{EVAL_RUNS[okey][1]} Live", EVAL_RUNS[okey][3]) if okey else None
    o = ["<style>:root{" + "".join(f"--r{r['id']}:{r['light']};" for r in refs) + "}@media (prefers-color-scheme:dark){:root{"
         + "".join(f"--r{r['id']}:{r['dark']};" for r in refs) + "}}</style>",
         '<div class="ctl"><div class="tog"><button class="sw" data-k="w" data-x="8k">8K</button><button class="sw" data-k="w" data-x="32k">32K</button></div>'
         '<div class="tog"><button class="sw" data-k="v" data-x="loss">val_loss</button><button class="sw" data-k="v" data-x="bpb">bpb</button></div></div>']

    def metrics_of(c, w, mkey):
        return (((c.get("iso_doc") or {}).get("windows") or {}).get(w) or {}).get(mkey) or {}

    def cells(m, fmt=".4f"):
        return "".join(f"<td>{m[k]:{fmt}}</td>" if isinstance(m.get(k), (int, float)) else "<td>-</td>" for k, _ in ISO_COLS)
    # 图的数据放进页面，由页面的脚本画：换窗口 / 视图 / 指标、勾选 baseline 时重画，纵轴跟着勾选的走
    data = {"short": short, "total": TOTAL, "phase1": PHASE1, "metrics": dict(ISO_MAIN), "grid": [list(x) for x in ISO_GRID],
            "pts": {w: {v: {k: [[int(st), metrics_of(c, w, mkey)[k]] for st, c in cks if isinstance(metrics_of(c, w, mkey).get(k), (int, float))]
                            for k, _ in ISO_CHART} for v, mkey in (("loss", "metrics"), ("bpb", "metrics_bpb"))} for w in ("8k", "32k")},
            "live": ({"run": live[0], "name": live[1]} if live else None),
            "refs": [{"id": r["id"], "name": rname(r), "on": r["on"], "own": r["own"],
                      "curve": r.get("curve") or None, "cname": (r.get("cname") or {}).get(LANG),
                      "v": {w: {sec: {k: x for k, x in m.items() if k in dict(ISO_CHART)} for sec, m in d.items()} for w, d in r["v"].items()}} for r in refs]}
    o.append(f'<h3>{tx("val loss / bpb 随训练步数的变化", "val loss / bpb over training steps")}</h3>' + '<div class="tog">'
             + "".join(f'<button class="sw" data-k="m" data-x="{k}">{lab}</button>' for k, lab in ISO_MAIN)
             # 大图、小图各一个框（用户 11-23："这个 val_loss 大图和小图 两个box吧"）
             + f'</div><div class="card"><div class="chart isochart" data-run="{key}"></div></div><div class="card"><div class="vgrid isogrid" data-run="{key}"></div></div>'
             + f'<script type="application/json" class="isodata" data-run="{key}">{json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")}</script>')
    # 实验列表：第一行是这个 run 自己（总是画），下面每个 baseline 一个勾选框
    sq = '<i class="sq" style="background:var({})"></i>'
    both = tx("val_loss、bpb", "val_loss, bpb")
    # 分成左右两张表（用户 11-23："这个表格挂两列吧，就是分成左右两个表格"）：前一半在左，后一半在右
    rows = ([f'<tr><td class="l"><input type="checkbox" checked disabled></td><td class="l">{sq.format("--fg")}</td><td class="l">{run_name}</td>'
             f'<td class="l">{run_size}</td><td class="l">{both}</td></tr>']
            + [f'<tr{" class=own" if r["own"] else ""}><td class="l"><input type="checkbox" class="rcb" value="{r["id"]}"{" checked" if r["on"] else ""}>'
               + (f' <input type="checkbox" class="ccb" value="{r["id"]}">' if r.get("curve") else "") + '</td>'
               f'<td class="l">{sq.format("--r" + str(r["id"]))}</td><td class="l">{esc(rname(r))}</td><td class="l">{esc(r["size"] or "-")}</td>'
               f'<td class="l">{"bpb" if r["own"] else both}</td></tr>' for r in refs])
    if live:        # 排在 59B derisk 那一行下面；只有右边那个勾选框（左边留一个看不见的占位，和上一行对齐）
        at = 1 + next((i + 1 for i, r in enumerate(refs) if r.get("derisk")), 0)
        rows.insert(at, '<tr><td class="l"><input type="checkbox" disabled style="visibility:hidden"> <input type="checkbox" class="ccb" value="live"></td>'
                        f'<td class="l">{sq.format("--live")}</td><td class="l">{esc(live[1])}</td><td class="l">{esc(live[2])}</td><td class="l">{both}</td></tr>')
    head = "".join(f'<th class="l">{x}</th>' for x in tx(("显示", "颜色", "模型", "大小", "可比的指标"), ("Show", "Colour", "Model", "Size", "Comparable metrics")))
    half = (len(rows) + 1) // 2
    o.append(f'<h3>{tx("实验列表", "Experiment list")}</h3>' + '<div class="card"><div class="cols2">'
             + "".join(f'<div class="scroll"><table class="full reflist"><thead><tr>{head}</tr></thead><tbody>{"".join(part)}</tbody></table></div>'
                       for part in (rows[:half], rows[half:]) if part)
             + "</div></div>")
    # 数据表：这个 run 的 checkpoint（最新在上），然后是全部 baseline；不跟着勾选变。整个页面都不放 Δ（用户 11-23："全程不要delta"）
    o.append(f'<h3>{tx("数据表（最新在上）", "Data table (newest first)")}</h3>' + '<div class="card">')
    for w in ("8k", "32k"):
        for v, mkey in (("loss", "metrics"), ("bpb", "metrics_bpb")):
            o.append(f'<div class="iso scroll" data-w="{w}" data-v="{v}"{"" if (w, v) == ("32k", "loss") else " hidden"}><table class="full"><thead><tr>'
                     f'<th class="l">checkpoint</th><th>{tx("训练进度", "training progress")}</th><th>model size</th><th>vocab size</th>'
                     + "".join(f"<th>{lab}</th>" for _, lab in ISO_COLS) + "</tr></thead><tbody>")
            for step, c in reversed(cks):
                m = metrics_of(c, w, mkey)
                first = step == cks[-1][0]
                o.append(f'<tr><td class="l">{short} · step {num(int(step))}</td><td>{100.0 * int(step) / TOTAL:.2f} %</td>'
                         f'<td>{run_size if first else "-"}</td><td>{num(run_vocab) if first else "-"}</td>{cells(m)}</tr>')
            for i, r in enumerate(refs):
                o.append(f'<tr{" class=sep" if i == 0 else ""}><td class="l">{esc(rname(r))}</td><td>{tx("参考", "reference") if i == 0 else ""}</td><td>{esc(r["size"] or "-")}</td>'
                         f'<td>{num(r["vocab"]) if r["vocab"] else "-"}</td>{cells(r["v"].get(w, {}).get(v) or {})}</tr>')
            o.append("</tbody></table></div>")
    o.append("</div>")

    out = [(tx("val_loss 测试", "val_loss eval"), "".join(o))]
    # downstream 测试：照 eval 报告"各任务随训练步数的变化"（每个任务一张小图，4 张一排，按类别切换）+ 实验列表 + 数据表；
    # 代码在 prod_downstream_charts.py（用户 11-23："downstream的分数表格能否仿造 …qwen3_scaling_ladder_eval.html"、"就是 4 个 chart 一排"）
    try:
        import prod_downstream_charts
        ds_html = prod_downstream_charts.downstream_tab(key, short, cks, LANG, TOTAL, derisk=not PUBLIC, live=live, extra=prod_downstream_charts.extra_tasks(ex))
    except Exception as e:      # 出错时这个子 tab 不出，不影响别的
        print(f"{time.strftime('%F %T')} downstream 测试没生成（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)
        ds_html = ""
    if ds_html:
        out.append((tx("downstream 测试", "downstream eval"), ds_html))
    return out



# "测试进度"子 tab（用户 11-23："这个测试进度，能否合并进入生产报告，做个tab … 先去做461B然后59B，iso测试进度和downstream都要"；Downstream测试
# 会话写的）：iso 和 downstream 两张表，每个 checkpoint 一行（步数从小到大），再加计划里还没存下 checkpoint 的步数。只写进度（状态、已出任务），
# 不写具体分数和参考行（用户 11-23："这些具体数字，不用放在进度这里"；分数在 val_loss 测试 / downstream 测试两个子 tab 里）。数据来自 evals_export.json。
PROG_STATE = {"done": ("跑完", "done"), "running": ("还在跑", "running"), "queued": ("在排队", "queued"), "pending": ("在排队", "queued"),
              "failed": ("失败", "failed"), "stopped": ("停了", "stopped"), "incomplete": ("不完整", "incomplete"), "submitted": ("已提交", "submitted")}


# 测试进度里另外要跟踪的 checkpoint（用户 11-23："测试进度5000 和 10000 59B的要跟踪"）：导出文件里没有也列出来；
# checkpoint 已经存下但没有人提交测试时写"没提交测试"（这里不提交测试）
PROG_TRACK = {"59b": [5000, 10000]}


def progress_panel(key):
    """一个 run（EVAL_RUNS[key]）的"测试进度"子 tab，[(子 tab 名, HTML)]；读不到数据时返回空列表（不出这个子 tab）。"""
    try:
        ex = load_export()
        xkey, short = EVAL_RUNS[key][:2]
        run = ex["runs"][xkey]
        cks = sorted(((int(st), c) for st, c in run["checkpoints"].items()), key=lambda x: x[0])
    except (OSError, ValueError, KeyError, AttributeError, TypeError):
        return []
    planned = [int(x) for x in run.get("planned_steps") or [] if str(x).isdigit() or isinstance(x, int)]
    planned = [st for st in planned if st not in {s for s, _ in cks}]
    track = [st for st in PROG_TRACK.get(key, []) if st not in {s for s, _ in cks} and st not in planned]
    total = run.get("total_steps") or TOTAL
    # 下游一个 checkpoint 测全了有多少个分数，按 checkpoint 算：36 个任务是 66 个分数（有的任务报 2 - 3 个指标）；这个 checkpoint 另外还测
    # GAOKAO 的（导出文件里它有 GAOKAO 的 job 或分数；461B 从 11-24 起）再加 GAOKAO 两个任务的 7 个，一共 73。不能取参考模型的个数，也不能
    # 整个 run 用一个数（用户 11-23："那你测试进度里面是73?"：当时 checkpoint 还不测 GAOKAO，分母被三个参考模型带成了 73）。
    try:
        import prod_downstream_charts as pdc
        _extra, _base = pdc.extra_tasks(ex), pdc.n_base()

        def n_scores(c):
            return pdc.n_expected(c, _base, _extra)
    except Exception as e:
        print(f"{time.strftime('%F %T')} 测试进度：算不出分数个数，按 66 写（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)

        def n_scores(c):
            return 66

    live = slurm_live(ex)

    def state(x):
        """导出文件里的状态（"queued (…)"、"running"、"done, not merged yet (…)" …）-> 页面上的词；没有这一项时是空的。
        job 还在 Slurm 队列里（排队 / 在跑）时按 Slurm 的状态显示，导出文件的原文放在悬停里（见 live_tag）。"""
        raw = str((x or {}).get("state") or "")
        w = (re.match(r"[a-z]+", raw) or [""])[0]
        lt = live_tag(x, live) if w != "done" else None
        if lt:
            return f'<span class="pill {lt[0]}" title="{esc(lt[2])}">{lt[1]}</span>'
        # 状态都写成彩色标签（用户 11-23："测试进度 跑完的放个醒目的green tab"，接着"在排队，在执行，也挂个tag，颜色你选择"）：
        # 跑完 = 绿，还在跑 = 蓝，在排队 = 琥珀色，失败 = 红；跑完但数还没汇进导出文件的 = 绿色描边
        if w == "done" and "not merged" in raw:              # job 跑完了，数还没汇进导出文件
            return f'<span class="pill ok soft">✓ {tx("跑完，待汇总", "done, not merged yet")}</span>'
        if w in PROG_STATE:
            kind = {"done": "ok", "running": "run", "queued": "wait", "pending": "wait", "failed": "bad", "stopped": "bad"}.get(w, "idle")
            return f'<span class="pill {kind}" title="{esc(raw)}">{"✓ " if w == "done" else ""}{tx(*PROG_STATE[w])}</span>'
        return esc(raw.split(" ")[0])

    def lead(st):
        return f'<td class="l">{short} · step {num(st)}</td><td>{100.0 * st / total:.2f} %</td>'
    wait = f'<td class="l"><span class="pill idle">{tx("等 checkpoint", "waiting for the checkpoint")}</span></td>'

    def no_eval(st, what):
        """这一步的这项测试（what = "iso" / "downstream"）还没有 job：checkpoint 已经存下的写"没提交 <哪一项>"，否则是"等 checkpoint"。
        标签写明是哪一项（用户 11-23 把 downstream 表里的"没提交测试"看成了 iso 没提交：那一步的 iso 是提交过并跑完的）。"""
        if os.path.isdir(f"{WANDB_RUN_DIRS.get(key, '')}/checkpoints/iter_{st:07d}"):
            hover = tx(f"checkpoint 已经存下；队列、作业记录和结果目录里都没有这一步的 {what} 测试 job",
                       f"the checkpoint is saved; no {what} evaluation job for this step in the queue, the job records or the result folders")
            return f'<td class="l"><span class="pill idle" title="{hover}">{tx(f"没提交 {what}", f"{what} not submitted")}</span></td>'
        return wait
    steps = sorted([(st, c) for st, c in cks] + [(st, None) for st in track + planned], key=lambda x: x[0])

    def table(title, heads, rows):
        return (f"<h3>{title}</h3>" + '<div class="card"><div class="scroll"><table class="full even"><thead><tr>'      # even：各列等宽（用户 11-23）
                + "".join(f'<th{"" if h == tx("训练进度", "training progress") else " class=l"}>{h}</th>' for h in heads)
                + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div></div>")
    heads = tx(["checkpoint", "训练进度", "状态"], ["checkpoint", "training progress", "state"])
    iso_rows = [f'<tr>{lead(st)}<td class="l">{state(c.get("iso_doc")) or "-"}</td></tr>' if c is not None and c.get("iso_doc") else f"<tr>{lead(st)}{no_eval(st, 'iso')}</tr>"
                for st, c in steps]
    ds_rows = []
    for st, c in steps:
        if c is None or not c.get("downstream"):
            ds_rows.append(f'<tr>{lead(st)}{no_eval(st, "downstream")}<td class="l">-</td></tr>')
            continue
        ds = c.get("downstream") or {}
        n = sum(len(t.get("report_metrics") or {}) for t in ds.get("tasks") or [])      # 已出的分数个数（用户 11-23："我们downstream不是66个分数吗？为什么36?"）
        # GAOKAO 是单独的 job：它还没跑完时在状态后面另挂一个标签，不然会出现"跑完"却是 66 / 73
        gk = c.get("gaokao") or {}
        gk_tag = f' <span class="muted small">GAOKAO</span> {state(gk)}' if gk and not str(gk.get("state") or "").startswith("done") else ""
        ds_rows.append(f'<tr>{lead(st)}<td class="l">{state(ds) or "-"}{gk_tag}</td><td class="l">{f"{n} / {n_scores(c)}" if ds else "-"}</td></tr>')
    return [(tx("测试进度", "Eval progress"),
             table(tx("iso 测试进度", "iso eval progress"), heads, iso_rows)
             + table(tx("downstream 测试进度", "downstream eval progress"), heads + [tx("已出分数", "scores done")], ds_rows))]


CSS = """
:root { color-scheme:light; --page:#f9f9f7; --surface:#fcfcfb; --fg:#0b0b0b; --fg2:#52514e; --muted:#898781; --grid:#e1e0d9; --axis:#c3c2b7;
        --border:rgba(11,11,11,.10); --blue:#2a78d6; --live:#00c853; --track:#cde2fb; --seg:#eceae4; --chip:#fcfcfb; }
@media (prefers-color-scheme: dark) {
  :root { color-scheme:dark; --page:#0d0d0d; --surface:#1a1a19; --fg:#f0efec; --fg2:#c3c2b7; --grid:#2c2c2a; --axis:#383835;
          --border:rgba(255,255,255,.10); --blue:#3987e5; --live:#39e079; --track:#184f95; --seg:#1a1a19; --chip:#383835; }
}
/* hidden 属性必须盖过各个 class 自己的 display（11-23：downstream 测试的 6 个类别的图是 display:grid，hidden 不起作用，全部一起显示，类别按钮像是坏的） */
[hidden] { display:none !important; }
body { margin:0; background:var(--page); color:var(--fg); font:13px/1.55 system-ui,-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif; }
main { max-width:1500px; margin:0 auto; padding:16px 28px 56px; }
h1 { font-size:20px; margin:6px 0 10px; } h3 { font-size:15px; margin:26px 0 6px; }
.muted { color:var(--fg2); font-weight:400; } .small { font-size:12px; }
/* 主 tab：和 eval 报告顶上那排一样，圆角按钮，选中的黑底 */
.tabs { display:flex; gap:6px; padding:0 0 10px; margin:0 0 14px; border-bottom:1px solid var(--border); }
.tab { font:inherit; padding:5px 14px; border-radius:999px; border:1px solid var(--border); background:var(--surface); color:var(--fg2); cursor:pointer; }
.tab.on { background:var(--fg); color:var(--surface); } .tab.on .muted { color:inherit; opacity:.75; }
/* 子 tab：一个圆角的槽，选中的那格是一块浮起来的小片，带一圈蓝边 */
.subtabs { display:inline-flex; gap:2px; padding:3px; margin:0 0 4px; background:var(--seg); border-radius:9px; }
.sub { border:1px solid transparent; background:none; color:var(--fg2); font:inherit; font-weight:500; padding:5px 18px; border-radius:7px; cursor:pointer; transition:background .12s, color .12s; }
.sub:hover { color:var(--fg); }
.sub.on { background:var(--chip); color:var(--fg); border-color:var(--blue); box-shadow:0 1px 3px rgba(0,0,0,.16); }
.sub:focus-visible, .tab:focus-visible, .sw:focus-visible { outline:2px solid var(--blue); outline-offset:1px; }
/* 一节 = 标题 + 卡片 */
.card { background:var(--surface); border:1px solid var(--border); border-radius:10px; padding:14px 16px; margin:8px 0; } .card p { margin:0; }
/* 切换按钮（窗口、视图、指标）：圆角按钮，选中的黑底 */
.ctl { display:flex; flex-wrap:wrap; gap:6px 18px; margin:10px 0 0; } .tog { display:flex; flex-wrap:wrap; gap:6px; margin:0 0 8px; } .ctl .tog { margin:0; }
.sw, .zw { font:inherit; padding:4px 12px; border-radius:999px; border:1px solid var(--border); background:var(--surface); color:var(--fg2); cursor:pointer; }
.sw.on, .zw.on { background:var(--fg); color:var(--surface); }
/* 图：在卡片里居中 */
.chart { max-width:960px; margin:0 auto; } .ct { font-weight:600; margin-bottom:2px; } .chart svg { display:block; }
.chart svg text { fill:var(--fg2); font-size:11px; font-variant-numeric:tabular-nums; } .chart svg text.lbl { fill:var(--fg); font-size:12px; }
.legend { display:flex; justify-content:center; flex-wrap:wrap; gap:16px; font-size:12px; color:var(--fg2); margin:2px 0 6px; }
.legend i { display:inline-block; width:14px; height:3px; border-radius:2px; vertical-align:middle; margin-right:6px; }
.sq { display:inline-block; width:12px; height:12px; border-radius:2px; vertical-align:-1px; } .reflist.lossview tr.own td { color:var(--muted); font-style:italic; }
/* 表：只有横线，数字靠右 */
.scroll { overflow-x:auto; } table { border-collapse:collapse; font-size:12.5px; } table.full { width:100%; }
th, td { border-bottom:1px solid var(--grid); padding:5px 9px; white-space:nowrap; text-align:right; font-variant-numeric:tabular-nums; }
th { color:var(--fg2); font-weight:600; border-bottom:1px solid var(--axis); vertical-align:bottom; } td.l, th.l { text-align:left; }
tr.sep td { border-top:1px solid var(--axis); } tbody tr:last-child td { border-bottom:0; }
/* 状态、警告、进度条 */
.st { display:inline-block; width:16px; height:16px; line-height:16px; border-radius:50%; text-align:center; font-size:11px; font-weight:700; color:#fff; margin-right:8px; }
.st.emoji { width:auto; height:auto; line-height:inherit; border-radius:0; background:none; font-size:14px; margin-right:6px; }
.st.good { background:#0ca30c; } .st.warn { background:#fab219; color:#0b0b0b; } .st.bad { background:#d03b3b; }
.stale { border-left:4px solid #d03b3b; padding-left:12px; }
/* 测试进度的状态标签：ok 跑完（绿）、run 还在跑（蓝）、wait 在排队（琥珀）、bad 失败（红）、idle 等 checkpoint（灰描边）；ok soft = 跑完但还没汇总 */
.pill { display:inline-block; padding:1px 10px; border-radius:999px; border:1px solid transparent; font-weight:600; font-size:12px; white-space:nowrap; }
.pill.ok { background:#0ca30c; border-color:#0ca30c; color:#fff; } .pill.ok.soft { background:transparent; color:var(--fg); }
.pill.run { background:var(--blue); border-color:var(--blue); color:#fff; }
.pill.wait { background:#fab219; border-color:#fab219; color:#0b0b0b; }
.pill.bad { background:#d03b3b; border-color:#d03b3b; color:#fff; }
.pill.idle { border-color:var(--axis); color:var(--fg2); font-weight:500; }
/* val_loss 测试：主图下面 7 个集合的小图，4 张一排 */
.vgrid { display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:14px 18px; }
@media (max-width:900px) { .vgrid { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
@media (max-width:560px) { .vgrid { grid-template-columns:1fr; } }
.vgrid.two { grid-template-columns:repeat(2, minmax(0, 1fr)); gap:18px 26px; } .vgrid.boxes { gap:12px; margin:8px 0; } .vgrid.boxes .card { margin:0; } @media (max-width:900px) { .vgrid.two { grid-template-columns:1fr; } }
/* 点击放大：盖在页面上的大窗口 */
.zoomable { cursor:zoom-in; }
.zoom { position:fixed; inset:0; z-index:20; background:rgba(0,0,0,.5); display:flex; align-items:center; justify-content:center; padding:20px; }
.zoombox { position:relative; background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:18px 24px 12px; width:min(1400px, 96vw);
           max-height:94vh; overflow:auto; box-shadow:0 10px 40px rgba(0,0,0,.35); }
.zoombox .vt { font-size:14px; margin-bottom:6px; }
/* 放大窗口里图被拉大了一倍多，字和线跟着变粗：压回接近正文的大小 */
.zoombox svg text { font-size:5.5px !important; } .zoombox svg path { stroke-width:1px; } .zoombox svg line { stroke-width:.5px; }
.zoomx { position:absolute; top:6px; right:12px; border:0; background:none; color:var(--fg2); font-size:26px; line-height:1; cursor:pointer; }
.rnote { color:var(--fg2); font-size:11.5px; line-height:1.5; margin:2px 0 4px; }
.rnote .k { display:inline-block; vertical-align:middle; margin-right:5px; } .rnote .k.line { width:16px; border-top:2px solid var(--blue); }
.rnote .k.dot { width:8px; height:8px; border-radius:50%; background:var(--fg); }
.zoombox .rnote { font-size:12.5px; }
.cmpv { display:none; } .cmpon .cmpv { display:block; } .cmpon .ownv { display:none; }
.clg { color:var(--fg2); font-size:11.5px; margin:2px 0; }
.clg .k { display:inline-block; width:16px; border-top:2px solid var(--blue); vertical-align:middle; margin-right:5px; } .clg .k.g { border-top-color:var(--live); margin-left:14px; }
.zoombox .clg { font-size:12.5px; }
.rtabs { gap:4px; margin:6px 0 4px; }
.rmb { font:inherit; font-size:11.5px; padding:2px 9px; border-radius:999px; border:1px solid var(--border); background:var(--surface); color:var(--fg2); cursor:pointer; }
.rmb.on { background:var(--fg); color:var(--surface); }
.zoombox .rmb { font-size:12.5px; padding:3px 11px; }
.vt { font-size:12.5px; font-weight:600; line-height:1.3; } .vt span { font-weight:400; color:var(--fg2); } .vcell svg { display:block; }
/* 左右两栏（实验列表分成两张表）；窄屏时上下排 */
.cols2 { display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:0 28px; align-items:start; }
@media (max-width:900px) { .cols2 { grid-template-columns:1fr; } }
/* 训练 tab 最上面的 W&B 链接 */
.wblink { display:flex; align-items:center; gap:10px; margin:10px 0 0; }
.wblink a { display:inline-block; padding:3px 12px; border-radius:999px; background:var(--fg); color:var(--surface); font-weight:600; text-decoration:none; }
.wblink a:hover { opacity:.85; }
/* 各列等宽的表（测试进度；用户 11-23："表格column能否平均分配"），都靠左 */
table.even { table-layout:fixed; } table.even th, table.even td { text-align:left; overflow:hidden; text-overflow:ellipsis; }
.warns { list-style:none; padding:0; margin:0; } .warns li + li { margin-top:10px; } .warns div { overflow-wrap:anywhere; }
.bh { display:flex; justify-content:space-between; }
.track { height:12px; border-radius:6px; background:var(--track); overflow:hidden; margin:4px 0 0; position:relative; }
.mark { position:absolute; top:0; bottom:0; width:2px; background:var(--fg); }
.ml { position:relative; height:18px; font-size:11px; color:var(--muted); } .ml span { position:absolute; top:1px; transform:translateX(-50%); white-space:nowrap; }
.fill { height:100%; min-width:4px; border-radius:6px; background:var(--blue); }
/* 进度条下面的两个预计时间框：左边一道蓝色粗边，日期大字 */
.etas { display:grid; grid-template-columns:repeat(auto-fit, minmax(260px, 1fr)); gap:12px; margin-top:12px; }
.eta { background:var(--page); border:1px solid var(--border); border-left:4px solid var(--blue); border-radius:10px; padding:12px 16px; }
.eta .k { color:var(--fg2); font-size:12.5px; } .eta .v { font-size:24px; font-weight:600; margin:2px 0; } .eta .s { color:var(--fg2); font-size:12px; }
"""

JS = """
var tabs = document.querySelectorAll('.tab');
function show(id) {
  tabs.forEach(function (b) { var on = b.dataset.t === id; b.classList.toggle('on', on); document.getElementById(b.dataset.t).hidden = !on; });
}
tabs.forEach(function (b) { b.onclick = function () { show(b.dataset.t); location.hash = b.dataset.t.slice(2); }; });
if (document.getElementById('p-' + location.hash.slice(1))) show('p-' + location.hash.slice(1));
// 子 tab（训练 / 测试）；选的是哪个记在浏览器里，页面自动刷新后不会跳回去
var subsel = {};
try { subsel = JSON.parse(sessionStorage.getItem('sub')) || {}; } catch (e) {}
function showsub(b) {
  b.parentNode.querySelectorAll('.sub').forEach(function (x) { x.classList.toggle('on', x === b); document.getElementById(x.dataset.s).hidden = x !== b; });
}
document.querySelectorAll('.sub').forEach(function (b) {
  var run = b.parentNode.parentNode.id;
  b.onclick = function () { showsub(b); subsel[run] = b.dataset.s; try { sessionStorage.setItem('sub', JSON.stringify(subsel)); } catch (e) {} };
  if (subsel[run] === b.dataset.s) showsub(b);
});
// ---- val_loss 测试：窗口（8K / 32K）、视图（val_loss / bpb）、图的指标（默认 overall_tsqw）、实验列表的勾选，都记在浏览器里
// 默认 32K、val_loss、overall_tsqw（用户 11-23："32K 是 default 选项"）。记选择的键名从 iso 换成 iso32：之前存下的 8K 选择作废，打开就是 32K
// 每个有测试的 run 一份图的数据（DS[run]）；按钮和勾选两个 run 共用：在 461B 选了 8K，切到 59B 也是 8K
var DS = {}, D = null, sel = {w: '32k', v: 'loss', m: '00_overall_tsqw', tc: 'l5k', rm: 'max', cmp: {}}, on = {};      // tc = 训练曲线看哪个视图：all / l1k（Latest 1000）/ l5k（Latest 5000，默认）
document.querySelectorAll('.isodata').forEach(function (x) { try { DS[x.dataset.run] = JSON.parse(x.textContent); D = D || DS[x.dataset.run]; } catch (e) {} });
// 页面每 2 分钟自己重新加载一次（下面的定时器）。只有这种自动刷新才恢复刚才选的窗口 / 视图 / 指标；手动打开或刷新一律回到默认
// （用户 11-23 两次说"32K 是默认选项"：点过一次 8K 之后，刷新还是 8K，看起来像默认不是 32K）
var AUTO = false;
try { AUTO = sessionStorage.getItem('auto') === '1'; sessionStorage.removeItem('auto'); } catch (e) {}
function autoReload() {
  if (document.querySelector('.zoom')) { setTimeout(autoReload, 15000); return; }      // 放大窗口开着的时候不刷新，关掉以后再刷
  try { sessionStorage.setItem('auto', '1'); } catch (e) {}
  location.reload();
}
setTimeout(autoReload, 120000);
// 点击放大（训练曲线）：把点到的那一格（标题 + 图）复制到一个盖在页面上的大窗口里；点窗口外面、右上角的 ×，或按 Esc 关掉
function closeZoom() { var z = document.querySelector('.zoom'); if (z) z.parentNode.removeChild(z); }
document.addEventListener('click', function (ev) {
  if (!ev.target.closest) return;
  // router 那一格里的指标按钮：页面上和放大窗口里都是这一处管（先于下面的放大逻辑，点按钮不开窗口、不关窗口）
  var rb = ev.target.closest('.rmb');
  if (rb) { sel.rm = rb.dataset.m; applyRm(); try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {} return; }
  var z = ev.target.closest('.zoom');
  if (z) { if (ev.target === z || ev.target.closest('.zoomx')) closeZoom(); return; }
  var cell = ev.target.closest('.zoomable');
  if (!cell) return;
  // 同一张图在每个视图（All / Latest 1000 / Latest 5000）里各有一格（几个 .tcgrid 里同一个位置）：放大窗口里可以切换，打开时是页面上正在看的那个
  var grid = cell.parentNode, idx = Array.prototype.indexOf.call(grid.children, cell), views = {}, names = [], n = 0;
  if (grid.classList.contains('tcgrid')) {
    Array.prototype.forEach.call(grid.parentNode.querySelectorAll('.tcgrid'), function (g) {
      if (g.children[idx]) { views[g.dataset.x] = g.children[idx]; names.push([g.dataset.x, g.dataset.n || g.dataset.x]); n++; }
    });
  }
  var box = document.createElement('div');
  box.className = 'zoom' + (cell.closest('.cmpon') ? ' cmpon' : '');      // 这个 run 勾了 Compare with：放大窗口里也是带对比线的那一份
  box.innerHTML = '<div class="zoombox"><button class="zoomx" aria-label="close">×</button>'
    + (n > 1 ? '<div class="tog">' + names.map(function (v) { return '<button class="zw" data-x="' + v[0] + '">' + escH(v[1]) + '</button>'; }).join('') + '</div>' : '')
    + '<div class="zoombody"></div></div>';
  document.body.appendChild(box);
  function showView(v) {
    box.querySelector('.zoombody').innerHTML = (views[v] || cell).innerHTML;
    Array.prototype.forEach.call(box.querySelectorAll('.zw'), function (b) { b.classList.toggle('on', b.dataset.x === v); });
  }
  Array.prototype.forEach.call(box.querySelectorAll('.zw'), function (b) { b.onclick = function () { showView(b.dataset.x); }; });
  showView(grid.dataset.x || 'all');
});
document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closeZoom(); });
try { var old = AUTO ? (JSON.parse(sessionStorage.getItem('iso32')) || {}) : {}; for (var k in old) sel[k] = old[k]; } catch (e) {}
if (!sel.cmp || typeof sel.cmp !== 'object') sel.cmp = {};
// "Compare with …" 勾选框（"现在的数字"那张表的第 4 列，默认不勾）：这个 run 的训练曲线换成带绿色对比线的那一份。每个 run 各记各的
function applyCmp() {
  document.querySelectorAll('.cmpcb').forEach(function (c) {
    var onc = !!sel.cmp[c.dataset.run], sec = document.getElementById('p-' + c.dataset.run);
    c.checked = onc;
    if (sec) sec.classList.toggle('cmpon', onc);
  });
}
document.querySelectorAll('.cmpcb').forEach(function (c) {
  c.onchange = function () { sel.cmp[c.dataset.run] = c.checked; applyCmp(); try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {} };
});
var rms = []; document.querySelectorAll('.rmb').forEach(function (b) { rms.push(b.dataset.m); });
if (rms.length && rms.indexOf(sel.rm) < 0) sel.rm = 'max';       // 记住的 router 指标已经没有了：回到默认
// router 那一格：只显示选中的指标（图、标题上的数、说明各一份，class rm + data-m）；两个 run、三个视图、放大窗口一起跟
function applyRm() {
  document.querySelectorAll('.rm').forEach(function (e) { e.hidden = e.dataset.m !== sel.rm; });
  document.querySelectorAll('.rmb').forEach(function (b) { b.classList.toggle('on', b.dataset.m === sel.rm); });
}
var tcs = []; document.querySelectorAll('.tcgrid').forEach(function (g) { tcs.push(g.dataset.x); });
if (tcs.length && tcs.indexOf(sel.tc) < 0) sel.tc = 'l5k';       // 记住的视图已经没有了（原来的 latest）：回到默认
if (D && !(sel.m in D.metrics)) sel.m = '00_overall_tsqw';      // 记住的指标已经不在按钮里（比如去掉的 val_v2 分项）：回到默认
if (D) D.refs.forEach(function (r) { on[r.id] = r.on; });
try { var oldon = JSON.parse(sessionStorage.getItem('refs2')) || {}; for (var k2 in oldon) if (k2 in on) on[k2] = oldon[k2]; } catch (e) {}
function escH(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
// 另一个 run 的曲线（59B derisk）只画和当前进度相近的点 = 落在这张图横轴范围里的点。横轴本来就比当前 run 的最新一步多留一截
// （用户 11-23："我们不是有个range吗.... 就是图本身并不是exactly fit"），不为了曲线去放宽横轴。返回 {pts, xmax}
function nearCurve(cpts, last, xmax) {
  return {pts: cpts.filter(function (p) { return p[0] <= xmax; }), xmax: xmax};
}
// 一张图：pts = [[step, 值]]（这个 run 的各个 checkpoint），refs = [{name, col, v}]（画成水平虚线的 baseline），
// curves = [{name, col, pts}]（另一个 run 相近步数的 checkpoint，画成细线 + 小点）；纵轴的范围容纳这些点和线
function chartSVG(pts, refs, ylab, total, phase1, curves) {
  var w = 872, h = 320, ml = 58, mr = 20, mt = 16, mb = 44, i, s, o = [];
  var lastStep = Math.max.apply(null, pts.map(function (p) { return p[0]; }));
  var xmax = Math.max(10000, Math.ceil(lastStep * 1.06 / 5000) * 5000);
  curves = (curves || []).map(function (c) { var n = nearCurve(c.pts, lastStep, xmax); return {name: c.name, col: c.col, pts: n.pts, xmax: n.xmax}; });
  curves.forEach(function (c) { xmax = Math.max(xmax, c.xmax); });
  var tick = [1000, 2000, 5000, 10000, 20000, 50000, 100000].filter(function (t) { return xmax / t <= 10; })[0];
  var ys = pts.map(function (p) { return p[1]; }).concat(refs.map(function (r) { return r.v; }));
  curves.forEach(function (c) { c.pts.forEach(function (p) { ys.push(p[1]); }); });
  var lo = Math.min.apply(null, ys), hi = Math.max.apply(null, ys), pad = (hi - lo) * 0.06 || 0.01;
  var raw = (hi - lo + 2 * pad) / 5, mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10 + 1e-12));
  var step = [1, 2, 2.5, 5, 10].map(function (m) { return m * mag; }).filter(function (x) { return x >= raw * (1 - 1e-9); })[0];
  var a = Math.floor((lo - pad) / step + 1e-9) * step, b = Math.ceil((hi + pad) / step - 1e-9) * step, dec = 0;
  while (dec < 6 && Math.abs(Number(step.toFixed(dec)) - step) > 1e-9) dec++;
  function X(x) { return ml + x / xmax * (w - ml - mr); }
  function Y(v) { return mt + (b - v) / (b - a) * (h - mt - mb); }
  o.push('<svg viewBox="0 0 ' + w + ' ' + h + '" width="100%" role="img">');
  for (i = 0; i <= Math.round((b - a) / step); i++) {
    var yv = a + i * step, y = Y(yv).toFixed(1);
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + y + '" y2="' + y + '" stroke="var(--grid)" stroke-width="1"/>'
           + '<text x="' + (ml - 6) + '" y="' + (Y(yv) + 4).toFixed(1) + '" text-anchor="end">' + yv.toFixed(dec) + '</text>');
  }
  for (s = 0; s <= xmax; s += tick) {
    o.push('<text x="' + X(s).toFixed(1) + '" y="' + (h - mb + 16) + '" text-anchor="middle">' + (s / 1000) + 'k</text>');
    if (s) o.push('<text x="' + X(s).toFixed(1) + '" y="' + (h - mb + 29) + '" text-anchor="middle" style="fill:var(--muted)">' + (100 * s / total).toFixed(1) + ' %</text>');
  }
  var cy = ((h - mb + mt) / 2).toFixed(0);
  o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + (h - mb) + '" y2="' + (h - mb) + '" stroke="var(--axis)"/>'
         + '<text x="12" y="' + cy + '" transform="rotate(-90 12 ' + cy + ')" text-anchor="middle">' + escH(ylab) + '</text>');
  if (phase1 < xmax) {
    o.push('<line x1="' + X(phase1).toFixed(1) + '" x2="' + X(phase1).toFixed(1) + '" y1="' + mt + '" y2="' + (h - mb) + '" stroke="var(--muted)" stroke-dasharray="2 3"/>'
           + '<text x="' + (X(phase1) + 5).toFixed(1) + '" y="' + (mt + 10) + '" style="fill:var(--muted);font-size:10.5px">' + escH(TXT.p1) + '</text>');
  }
  refs.forEach(function (r) {
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(r.v).toFixed(1) + '" y2="' + Y(r.v).toFixed(1) + '" stroke="var(' + r.col + ')" stroke-width="1.6" stroke-dasharray="5 4"/>');
  });
  curves.forEach(function (c) {
    if (c.pts.length > 1) {
      o.push('<path d="' + c.pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' ')
             + '" fill="none" stroke="var(' + c.col + ')" stroke-width="1.6" stroke-linejoin="round"/>');
    }
    c.pts.forEach(function (p) {
      o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="3.5" fill="var(' + c.col + ')" stroke="var(--surface)" stroke-width="1.5"><title>'
             + escH(c.name) + ' · step ' + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
    });
  });
  o.push('<path d="' + pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' ')
         + '" fill="none" stroke="var(--fg)" stroke-width="2" stroke-linejoin="round"/>');
  pts.forEach(function (p) {
    o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="4" fill="var(--fg)" stroke="var(--surface)" stroke-width="2"><title>step '
           + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
  });
  var last = pts[pts.length - 1];
  o.push('<text class="lbl" x="' + X(last[0]).toFixed(1) + '" y="' + (Y(last[1]) - 10).toFixed(1) + '" text-anchor="middle">' + last[1].toFixed(4) + '</text></svg>');
  return o.join('');
}
// 现在该画哪些 baseline：勾选了、这个窗口 / 视图 / 指标下有数、而且可比（自己 tokenizer 的模型只在 bpb 下画）
function shownRefs(D, m) {
  m = m || sel.m;
  return D.refs.filter(function (r) {
    var v = ((r.v[sel.w] || {})[sel.v] || {})[m];
    return on[r.id] && typeof v === 'number' && !(r.own && sel.v === 'loss');
  }).map(function (r) { return {name: r.name, col: '--r' + r.id, v: r.v[sel.w][sel.v][m]}; });
}
// 第二个勾选框（.ccb，默认不勾）勾上的 baseline（59B derisk）：这个窗口 / 视图 / 指标下它一路的全部 checkpoint（画的时候再挑相近的）。
// 用户 11-23："59B derisk还有一个 checkbox，就放在现在checkbox旁边，不做说明"、"defaultly off，是看当时derisk的测试曲线的"
var con = {};
try { var oldc = JSON.parse(sessionStorage.getItem('crefs')) || {}; for (var k3 in oldc) con[k3] = !!oldc[k3]; } catch (e) {}
function shownCurves(D, m) {
  m = m || sel.m;
  var out = D.refs.filter(function (r) { return con[r.id] && r.curve && ((((r.curve[sel.w] || {})[sel.v] || {})[m]) || []).length; })
    .map(function (r) { return {name: r.cname || r.name, col: '--r' + r.id, pts: r.curve[sel.w][sel.v][m]}; });
  // "<另一个 run> Live" 那一行勾上了：另一个 run 自己的 checkpoint（页面里它那一份数据），画的时候同样只留落在横轴范围里的
  var L = D.live && con.live ? DS[D.live.run] : null, lp = L ? ((((L.pts || {})[sel.w] || {})[sel.v] || {})[m] || []) : [];
  if (lp.length) out.push({name: D.live.name, col: '--live', pts: lp});
  return out;
}
// Live 那个勾选框 val_loss 测试和 downstream 测试各有一个，是同一个开关：这边勾了那边也勾（downstream 那边的脚本调这个函数）
window.__isoLive = function (v) {
  con.live = !!v;
  document.querySelectorAll('.ccb').forEach(function (x) { if (x.value === 'live') x.checked = con.live; });
  try { sessionStorage.setItem('crefs', JSON.stringify(con)); } catch (e) {}
  redraw();
};
function redraw() {
  document.querySelectorAll('.isochart').forEach(function (box) { var D = DS[box.dataset.run]; if (D) drawOne(box, D); });
  document.querySelectorAll('.isogrid').forEach(function (g) { var D = DS[g.dataset.run]; if (D) drawGrid(g, D); });
}
// 主图下面的小图：7 个集合各一张，4 张一排（照 downstream 测试的小图）；标题 = 集合名、最新值
function miniSVG(pts, refs, xmax, curves) {
  var w = 300, h = 178, ml = 40, mr = 14, mt = 10, mb = 22, o = [], i, x;
  var vals = pts.map(function (p) { return p[1]; }).concat(refs.map(function (r) { return r.v; }));
  curves = curves || [];
  curves.forEach(function (c) { c.pts.forEach(function (p) { vals.push(p[1]); }); });
  var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals), pad = (hi - lo) * 0.12 || 0.005;
  var raw = (hi - lo + 2 * pad) / 3, mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10 + 1e-12));
  var st = [1, 2, 2.5, 5, 10].map(function (m) { return m * mag; }).filter(function (c) { return c >= raw * (1 - 1e-9); })[0];
  var y0 = Math.floor((lo - pad) / st + 1e-9) * st, y1 = Math.ceil((hi + pad) / st - 1e-9) * st, dec = 0;
  while (dec < 6 && Math.abs(Number(st.toFixed(dec)) - st) > 1e-9) dec++;
  function X(v) { return ml + v / xmax * (w - ml - mr); }
  function Y(v) { return mt + (y1 - v) / (y1 - y0) * (h - mt - mb); }
  o.push('<svg viewBox="0 0 ' + w + ' ' + h + '" width="100%" role="img">');
  for (i = 0; i <= Math.round((y1 - y0) / st); i++) {
    var yv = y0 + st * i;
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(yv).toFixed(1) + '" y2="' + Y(yv).toFixed(1) + '" stroke="var(--grid)" stroke-width="1"/>'
           + '<text x="' + (ml - 5) + '" y="' + (Y(yv) + 3.5).toFixed(1) + '" text-anchor="end" style="fill:var(--muted);font-size:10px">' + yv.toFixed(dec) + '</text>');
  }
  var tick = [1000, 2000, 5000, 10000, 20000, 50000, 100000].filter(function (c) { return xmax / c <= 5; })[0];
  for (x = 0; x <= xmax; x += tick) {
    o.push('<text x="' + X(x).toFixed(1) + '" y="' + (h - mb + 14) + '" text-anchor="middle" style="fill:var(--muted);font-size:10px">' + (x ? x / 1000 + 'k' : '0') + '</text>');
  }
  o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + (h - mb) + '" y2="' + (h - mb) + '" stroke="var(--axis)"/>');
  refs.forEach(function (r) {
    o.push('<line x1="' + ml + '" x2="' + (w - mr) + '" y1="' + Y(r.v).toFixed(1) + '" y2="' + Y(r.v).toFixed(1) + '" stroke="var(' + r.col + ')" stroke-width="1.6" stroke-dasharray="5 4"><title>'
           + escH(r.name) + TXT.colon + r.v.toFixed(4) + '</title></line>');
  });
  curves.forEach(function (c) {
    if (c.pts.length > 1) {
      o.push('<path d="' + c.pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
             + '" fill="none" stroke="var(' + c.col + ')" stroke-width="1.6" stroke-linejoin="round"/>');
    }
    c.pts.forEach(function (p) {
      o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="3.2" fill="var(' + c.col + ')" stroke="var(--surface)" stroke-width="1.5"><title>'
             + escH(c.name) + ' · step ' + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
    });
  });
  if (pts.length > 1) {
    o.push('<path d="' + pts.map(function (p, j) { return (j ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); }).join(' ')
           + '" fill="none" stroke="var(--muted)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>');
  }
  pts.forEach(function (p, j) {                 // 新的点更深，和 downstream 的小图一样
    var pc = pts.length > 1 ? 30 + 70 * j / (pts.length - 1) : 100;
    o.push('<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="4.5" style="fill:color-mix(in oklab, var(--fg) ' + pc.toFixed(0)
           + '%, var(--surface))" stroke="var(--surface)" stroke-width="2"><title>step ' + p[0].toLocaleString('en-US') + TXT.colon + p[1].toFixed(4) + '</title></circle>');
  });
  var lp = pts[pts.length - 1], left = X(lp[0]) > w - mr - 44;
  o.push('<text x="' + (X(lp[0]) + (left ? -8 : 8)).toFixed(1) + '" y="' + (Y(lp[1]) + (left ? -8 : 4)).toFixed(1) + '" text-anchor="' + (left ? 'end' : 'start')
         + '" style="fill:var(--fg);font-size:11.5px;font-weight:600">' + lp[1].toFixed(4) + '</text></svg>');
  return o.join('');
}
function drawGrid(g, D) {
  var all = [], xmax;
  D.grid.forEach(function (gm) { (((D.pts[sel.w] || {})[sel.v] || {})[gm[0]] || []).forEach(function (p) { all.push(p[0]); }); });
  var lastStep = Math.max.apply(null, all.length ? all : [0]);
  xmax = Math.max(10000, Math.ceil(lastStep * 1.06 / 5000) * 5000);
  var near = {};                                 // 每个集合：另一个 run 相近步数的点；7 张小图用同一个横轴
  D.grid.forEach(function (gm) {
    near[gm[0]] = shownCurves(D, gm[0]).map(function (c) { var n = nearCurve(c.pts, lastStep, xmax); return {name: c.name, col: c.col, pts: n.pts, xmax: n.xmax}; });
  });
  D.grid.forEach(function (gm) { near[gm[0]].forEach(function (c) { xmax = Math.max(xmax, c.xmax); }); });
  g.innerHTML = D.grid.map(function (gm) {
    var pts = ((D.pts[sel.w] || {})[sel.v] || {})[gm[0]] || [], head = '';
    if (pts.length) head = ' <b style="margin-left:4px">' + pts[pts.length - 1][1].toFixed(4) + '</b>';      // 标题只写最新值，不写和别的模型的差
    return '<div class="vcell"><div class="vt">' + escH(gm[1]) + head + '</div>' + (pts.length ? miniSVG(pts, shownRefs(D, gm[0]), xmax, near[gm[0]]) : '') + '</div>';
  }).join('');
}
function drawOne(box, D) {
  var pts = ((D.pts[sel.w] || {})[sel.v] || {})[sel.m] || [], title = '<div class="ct">' + escH(D.metrics[sel.m] || sel.m) + ' · ' + sel.w.toUpperCase() + '</div>';
  if (!pts.length) { box.innerHTML = title + '<p>' + escH(TXT.nodata) + '</p>'; return; }
  var refs = shownRefs(D), curves = shownCurves(D);
  box.innerHTML = title + '<div class="legend"><span><i style="background:var(--fg)"></i>' + escH(D.short) + '</span>' + curves.map(function (c) {
    return '<span><i style="background:var(' + c.col + ')"></i>' + escH(c.name) + '</span>';
  }).join('') + refs.map(function (r) {
    return '<span><i style="background:repeating-linear-gradient(90deg,var(' + r.col + ') 0 4px,transparent 4px 7px)"></i>' + escH(r.name) + ' ' + r.v.toFixed(4) + '</span>';
  }).join('') + '</div>' + chartSVG(pts, refs, sel.v === 'loss' ? 'val loss' : TXT.bpb, D.total, D.phase1, curves);
}
function pick() {
  document.querySelectorAll('.iso').forEach(function (t) { t.hidden = t.dataset.w !== sel.w || t.dataset.v !== sel.v; });
  document.querySelectorAll('.tcgrid').forEach(function (g) { g.hidden = g.dataset.x !== sel.tc; });
  applyRm();
  applyCmp();
  document.querySelectorAll('.sw').forEach(function (b) { b.classList.toggle('on', sel[b.dataset.k] === b.dataset.x); });
  document.querySelectorAll('.reflist').forEach(function (list) { list.classList.toggle('lossview', sel.v === 'loss'); });
  try { sessionStorage.setItem('iso32', JSON.stringify(sel)); } catch (e) {}
  redraw();
}
document.querySelectorAll('.ccb').forEach(function (c) {
  c.checked = !!con[c.value];
  c.onchange = function () {
    con[c.value] = c.checked;
    document.querySelectorAll('.ccb').forEach(function (x) { if (x.value === c.value) x.checked = c.checked; });   // 另一个 run 的同一个框也跟着
    try { sessionStorage.setItem('crefs', JSON.stringify(con)); } catch (e) {}
    if (c.value === 'live' && window.__ds && window.__ds.setLive) window.__ds.setLive(c.checked);      // downstream 测试那边的 Live 一起开关
    redraw();
  };
});
document.querySelectorAll('.rcb').forEach(function (c) {
  c.checked = !!on[c.value];
  c.onchange = function () {
    on[c.value] = c.checked;
    document.querySelectorAll('.rcb').forEach(function (x) { if (x.value === c.value) x.checked = c.checked; });   // 另一个 run 的同一行也跟着勾
    try { sessionStorage.setItem('refs2', JSON.stringify(on)); } catch (e) {}
    redraw();
  };
});
document.querySelectorAll('.sw').forEach(function (b) { b.onclick = function () { sel[b.dataset.k] = b.dataset.x; pick(); }; });
pick();
"""


JS_TXT = {"zh": {"p1": "Phase 1 结束", "colon": "：", "nodata": "这个窗口还没有数据。", "bpb": "bpb（bits / byte）"},
          "en": {"p1": "Phase 1 ends", "colon": ": ", "nodata": "No data for this window yet.", "bpb": "bpb (bits / byte)"}}


def _no_comment_lines(page):
    """页面里的脚本去掉整行的 // 注释（公开版用：注释里写着 59B）。JSON 数据块（<script type=...>）不动。"""
    def strip(m):
        return m.group(1) + "\n".join(ln for ln in m.group(2).split("\n") if not ln.lstrip().startswith("//")) + m.group(3)
    return re.sub(r"(<script>)(.*?)(</script>)", strip, page, flags=re.S)


def build(lang="zh", public=False):
    """一页 HTML。public=True：公开版（见 OUT_PUBLIC），不出 PUBLIC_HIDE 里的 run 和 59B derisk。"""
    global LANG, PUBLIC
    LANG, PUBLIC = lang, public
    try:
        page = _build()
    finally:
        PUBLIC = False
    if not public:
        return page
    # 公开版是被 cosmos-platform 的 LLM Training 页面内嵌的：加载好以后向父页面报到一句，那边据此确认框里真的是这一页
    # （那边看不到跨域框里的内容，服务器的 404 页面在框里也算"加载完成"）。单独打开时没有父页面，什么都不做。
    hello = ('<script>try{if(window.parent!==window)window.parent.postMessage({type:"llm-training-frame",page:"report"},"*")}'
             'catch(e){}</script>')
    head, sep, tail = _no_comment_lines(page).rpartition("</body>")
    return head + hello + sep + tail


def _build():
    lang = LANG
    title = tx("生产训练进度", "Production training progress")
    tabs, panels = [], []
    for key, tab, summary in RUNS:
        if PUBLIC and key in PUBLIC_HIDE:
            continue
        sh = read_share(key)
        pct = f' <span class="muted small">{100.0 * sh["it"] / TOTAL:.2f}%</span>' if sh else ""
        tabs.append((f"p-{key}", f"{tab}{pct}"))
        extra = (list(eval_panel(key)) + progress_panel(key)) if key in EVAL_RUNS else ()                     # 测试是 run 的子 tab；最后一个是"测试进度"
        panels.append(panel(key, summary, sh, not panels, extra=extra))
    buttons = "".join(f'<button class="tab{"" if i else " on"}" data-t="{t}">{lab}</button>' for i, (t, lab) in enumerate(tabs))
    return (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<noscript><meta http-equiv="refresh" content="150"></noscript><title>{title}</title><style>{CSS}</style></head>\n<body><main>\n'
            f'<h1>{title}</h1>\n<div class="tabs">{buttons}</div>\n' + "\n".join(panels) +
            f"\n</main><script>var TXT = {json.dumps(JS_TXT[lang], ensure_ascii=False)};{JS}</script></body></html>\n")


def write_once():
    """中文页、英文页各生成一次；返回这一轮重写了的文件。"""
    done = []
    pages = [(out, build(lang)) for lang, out in OUT.items()]
    for lang, out in OUT_PUBLIC.items():
        page = build(lang, public=True)
        leak = PUBLIC_WORD.search(page)
        if leak:        # 宁可这一轮不更新公开版，也不把 59B 放出去
            print(f"{time.strftime('%F %T')} 公开版里还有 59B 字样（…{page[max(0, leak.start() - 60):leak.end() + 60]!r}…），这一轮不发布 {out}",
                  file=sys.stderr, flush=True)
            continue
        pages.append((out, page))
    for out, page in pages:
        try:
            if open(out, encoding="utf-8").read() == page:
                continue
        except OSError:
            pass
        # 临时文件名带机器名和进程号：两台机器上的刷新进程不会写到同一个临时文件。
        # 11-23 起 prod_progress.html.tmp / prod_progress_en.html.tmp 是两个空目录：vscode-01 上那个旧版刷新进程（ssh 不过去，停不掉）
        # 写它们会失败，从而不再覆盖页面。那个进程停掉以后可以删掉这两个目录。
        tmp = f"{out}.{socket.gethostname()}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(page)
        os.replace(tmp, out)
        done.append(out)
    return done


def main():
    ap = argparse.ArgumentParser(description="生产训练进度页（461B / 59B）")
    ap.add_argument("--loop", type=int, metavar="秒", help="每隔这么多秒重新生成一次，直到手动停掉")
    a = ap.parse_args()
    me = os.path.abspath(__file__)
    # 这些文件一改，刷新进程就用新代码重启：本脚本，和它 import 的、这个页面自己的模块（别的会话的报告模块不在里面）
    watch = [me] + [os.path.join(HERE, f) for f in ("prod_downstream_charts.py",)]

    def stamp():
        return tuple(os.path.getmtime(f) if os.path.exists(f) else 0 for f in watch)
    born = stamp()
    while True:
        try:
            for out in write_once():
                print(f"{time.strftime('%F %T')} 已更新 {out}", flush=True)
        except Exception as e:      # 循环不能因为一次读到半截文件就退出
            print(f"{time.strftime('%F %T')} 失败 {type(e).__name__}: {e}", file=sys.stderr, flush=True)
            if not a.loop:
                raise
        if not a.loop:
            return
        time.sleep(max(10, a.loop))
        # 脚本改过了：能编译就用新代码重启自己（不管在哪台机器上跑，改完代码不用再手动重启）；编译不过就接着用旧代码，并说一声
        try:
            if stamp() != born:
                for f in watch:
                    if os.path.exists(f):
                        compile(open(f, encoding="utf-8").read(), f, "exec")
                print(f"{time.strftime('%F %T')} 脚本有更新，用新代码重启", flush=True)
                os.execv(sys.executable, [sys.executable, me] + sys.argv[1:])
        except SyntaxError as e:
            print(f"{time.strftime('%F %T')} 脚本有更新但编译不过（{e}），继续用旧代码", file=sys.stderr, flush=True)
            born = stamp()
        except OSError:
            pass


if __name__ == "__main__":
    main()

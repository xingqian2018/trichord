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
import threading
import argparse
import array
import base64
import collections
import datetime as dt
import glob
import html
import io
import json
import math
import statistics
import struct
import os
import pickle
import re
import socket
import subprocess
import sys
import time
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("PROD_WATCH_DIR", "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/tmp/prod461_watch")
OUT = {"zh": os.path.join(HERE, "prod_progress.html"), "en": os.path.join(HERE, "prod_progress_en.html")}     # 中文页、英文页：同样的内容
LANG = "zh"                                                        # build(lang) 生成哪一种语言时就设成哪一种；tx(中文, 英文) 按它取
# 公开版：给 cosmos-platform 的 LLM Training 页面内嵌用（用户 11-23："在报告里面，两个，都隐藏 59B 的存在"、"不是删除，是隐藏"）。
# 只有英文一份；不出 PUBLIC_HIDE 里的 run 的主 tab，也不出 59B derisk 那条参考（实验列表、图、数据表）。上面两份页面完全不受影响。
OUT_PUBLIC = {"en": os.path.join(HERE, "prod_progress_public_en.html")}
# 12-04 起拆成"外壳 + 数据"（用户："页面是reflect模型已经收集好的数据，而不是反复的生成"）：上面三个 .html 只是外壳（固定，SHELL），
# 打开时取 prod_data/ 里对应的数据片段放进页面，再加载 prod_shell/ 的 CSS / JS；这个脚本每轮只重写数据片段（DATA_OUT）
SHELL_DIR, DATA_DIR = os.path.join(HERE, "prod_shell"), os.path.join(HERE, "prod_data")
DATA_OUT = {OUT["zh"]: "zh.html", OUT["en"]: "en.html", OUT_PUBLIC["en"]: "public_en.html"}
PUBLIC_JS = ("prod.js", "prod_public.js")          # 公开版的脚本 = prod.js 去掉整行注释（注释里写着 59B），自动生成
PUBLIC_HIDE = {"59b"}
PUBLIC = False                                                     # build(lang, public=True) 生成公开版期间为 True
PUBLIC_HIDE_REF = re.compile(r"(Mimi|Momo)\b")                     # 公开版不出的参考模型（用户 12-17："把mimi和momo给取消了"）
PUBLIC_WORD = re.compile(r"59\s?B", re.I)                          # 公开版里不许出现的字样：生成完检查一遍，有就不发布这一轮
PUBLIC_B64 = re.compile(r'(data:image/png;base64,|data-v="|"b64:)[A-Za-z0-9+/=]+')   # 检查前剔掉 base64（热力图 PNG、悬停数值）：随机字符里会冒出 "59b"（11-27 21:27 起拦了公开版）


def tx(zh, en):
    return en if LANG == "en" else zh


TOTAL, PHASE1, TOKENS_PER_STEP = 745058, 448000, 1024 * 32768     # 两个 run 共用的计划：总步数、phase 1 结束的步数、每步 token 数
STALE_S = 30 * 60                                                  # 上游超过这么久没更新，页面上提醒一句

# (key, tab 名, 摘要文件)
RUNS = [("461b", "461B", "last_summary.txt"),
        ("59b", "59B", "last_summary_59b.txt")]
# 测试 tab 的 val loss 表：和 eval 报告"59B val loss"页签的数据表同样的列（prod_isodoc_section.py 的 TABLE_COLS），同样分 8K / 32K、val_loss / bpb
ISO_COLS = [("00_overall_tsqw", "overall_tsqw"), ("00_overall_tw", "overall_tw"), ("00_overall_macro", "overall_macro"), ("01_val_v2_overall_tw", "val_v2"),
            ("01_val_v2_cc", "val_v2 cc"), ("01_val_v2_python", "val_v2 python"), ("01_val_v2_arxiv", "val_v2 arxiv"),   # 12-02 用户："子集 把 python arxiv的分开列"，随后"val_v2 cc也可能"
            ("02_uncheatable_tw", "uncheatable"), ("03_codefresh_tw", "codefresh"), ("04_v3small_tw", "v3small"),
            ("04_private_internal_tw", "private_internal"), ("05_pile_test_tw", "pile_test"), ("05_pile_10k_tw", "pile_10k")]
# 曲线图（用户 11-23 一步步定下来："全部tab上" → val_v2 分项"不用单列" → macro "都不要" → 最后"这几个……变成像是downstream那样，四个一排，
# 在 main chart下面"）：主图只切两个总指标 overall_tsqw / overall_tw（按钮）；7 个集合各一张小图，3 张一排（11-24 起，原来 4 张），放在主图下面，
# 跟着窗口（8K / 32K）、视图（val_loss / bpb）和 baseline 勾选一起变。数据表还是上面那 10 列
ISO_BASE_DEFAULT = "QWEN3_30B_A3B_BASE"      # val_loss 数据表默认比的 baseline（= prod_downstream_charts.BASE，downstream 测试的表默认的那个）
ISO_MAIN = [("00_overall_tsqw", "overall_tsqw"), ("00_overall_tw", "overall_tw"), ("00_overall_macro", "overall_macro")]   # overall_macro 要留（用户 11-23："overall macro怎么被搞丢了"）
ISO_GRID = [("01_val_v2_overall_tw", "val_v2"), ("01_val_v2_cc", "val_v2 cc"), ("01_val_v2_python", "val_v2 python"), ("01_val_v2_arxiv", "val_v2 arxiv"),   # cc / python / arxiv：12-02 用户要分开列
            ("02_uncheatable_tw", "uncheatable"), ("03_codefresh_tw", "codefresh"), ("04_v3small_tw", "v3small"),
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
RAW_VER, RAW_TTL, RAW_CHUNK = 3, 30, 64 * 1024 * 1024       # 同一轮的三份页面共用一次读；大日志按 64 MB 一块读
# 缓存文件名带版本号（<run>.v3.json）：版本 3 多记了 throughput per GPU（MFU 那张图，11-26），要从头把日志读一遍；文件名不同，换版本时
# 新旧两个版本的页面（比如试建的和正在刷新的）不会互相把对方的缓存当成过期的覆盖掉。v2 的缓存叫 <run>.json。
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
RAW_FIELDS = {"elapsed time per iteration (ms)": "ms", "learning rate": "lr", "lm loss": "lm", "kd loss": "kd", "grad norm": "gn",
              "throughput per GPU (TFLOP/s/GPU)": "tf"}
# MFU 的分母：GB300（NVL72）一块 GPU 的 BF16 dense 峰值，TFLOP/s（NVIDIA 的规格 360 PFLOPS 是带稀疏的 72 块 GPU 合计：÷ 72 ÷ 2 = 2,500）。
# 两个 run 都是 BF16 训练（训练日志的参数 bf16 True、fp8 None），所以用 BF16 的峰值。
PEAK_TFLOPS = 2500.0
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
        d = json.load(open(f"{RAW_CACHE}/{key}.v{RAW_VER}.json"))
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
            tmp = f"{RAW_CACHE}/{key}.v{RAW_VER}.json.{socket.gethostname()}.{os.getpid()}.tmp"
            with open(tmp, "w") as f:
                json.dump({k: c[k] for k in ("v", "files", "rows", "router", "val", "last", "slow", "rn")}, f, separators=(",", ":"))
            os.replace(tmp, f"{RAW_CACHE}/{key}.v{RAW_VER}.json")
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
# 每一层自己的读数：<前缀><层号>，每 1,000 步一个 -> tags["lay"][短名][层号][step]（Router health 热力图，见 HEAT_PANELS）。
# lif = 最忙的 expert ÷ 平均；bmean / bstd = 这一层各 expert 的 QBK3 bias 的平均 / 标准差。别的每层读数来自训练写的原始文件（见 ROUTER_RAW_DIR）
LAYER_TAGS = {b"moe/balance/lif/layer_": "lif", b"moe/router_bias/bias_mean/layer_": "bmean", b"moe/router_bias/bias_std/layer_": "bstd"}
_TB_WANT = tuple(TB_TAGS) + tuple(LAYER_TAGS)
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
    c = _TB.setdefault(key, {"at": 0.0, "off": {}, "tags": {**{name: {} for name in TB_TAGS.values()}, "lay": {}}})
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
                if not any(t in rec for t in _TB_WANT):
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
                        elif tag and val is not None:
                            pre, _, layer = tag.rpartition(b"_")
                            name = LAYER_TAGS.get(pre + b"_")
                            if name and layer.isdigit():
                                c["tags"]["lay"].setdefault(name, {}).setdefault(int(layer), {})[step] = val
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


# 放大窗口里的悬停读数（用户 11-29："放大图hover能否给个hover pin pointer然后window告诉数值"）：每张训练曲线图的每条线 / 每组点
# 登记一份 (step, 值)，页面最后放一个 JSON 块（hvdata，hv_script），图的 svg 上只写编号（data-hs）。同样的数据只存一份
# （Compare with 的那份图里自己的线和平时那份一样）。点多于 HV_MAX 个的线（全程每 10 步一个点，1.6 万个）等距取 HV_MAX 个：
# 放大窗口一个像素就有十几个点，取出来的每个都是线上真实的点。编码：uint32 个数 n、n 个 uint32 step、n 个 float32 值，base64 前面加 "b64:"
# （公开版检查 59B 时按这个前缀剔掉，见 PUBLIC_B64）。每次 _build 开头清空
_HV = {}
HV_MAX = 1500


def hv_ref(pts):
    """一条线 / 一组点的悬停数据登记进 _HV，返回编号（h0、h1 …）；没有点返回 None。"""
    pts = [(x, v) for x, v in pts if v == v]
    if not pts:
        return None
    if len(pts) > HV_MAX:
        k = math.ceil(len(pts) / HV_MAX)
        pts = pts[::k] + ([pts[-1]] if (len(pts) - 1) % k else [])
    n = len(pts)
    b = struct.pack(f"<I{n}I{n}f", n, *[int(round(x)) for x, _ in pts], *[float(v) for _, v in pts])
    return _HV.setdefault(b, f"h{len(_HV)}")


def hv_script():
    return ('<script type="application/json" id="hvdata">'
            + json.dumps({k: "b64:" + base64.b64encode(b).decode() for b, k in _HV.items()}, separators=(",", ":")) + "</script>")


def curve_svg(cid, pts, dec, top_pct=None, xr=None, dots=None, count=False, ymax=None, other=None, odots=None, oname="", bot_pct=None, labs=None):
    """xr = (起始 step, 结束 step)：只画这一段（Latest）；不给就从 0 画到最新一步（All）。dots = [(step, 值)]：另一组读数，画成圆点。
    count = 画的是个数：纵轴刻度是整数，全是 0 的时候也留出 0 - 2 一段。ymax = 这个量的上限（比如占比的 1）：纵轴不画到它以上。
    other / odots = 另一个 run（名字 oname）落在这段横轴里的线和点，用绿色画（Compare with）；纵轴容纳两个 run。
    bot_pct = 纵轴下沿取的分位（MFU：重启、卡顿那几条的低谷画到底被截掉，和每步耗时的尖峰在上沿截掉一样）；不给就是最小值。
    labs = 放大窗口悬停小窗口里四样东西的名字（自己的线、自己的点、另一个 run 的线、另一个 run 的点）；给了才登记悬停数据（hv_ref）。"""
    w, h, ml, mr, mt, mb = 680, 300, 52, 18, 12, 26          # 每行 2 张的大小（用户 11-23："表格放大，每行2个"）
    xs = [x for x, _ in pts]
    xmin, xmax = _xrange(pts, xr)
    oth = [q for q in (other or []) if xmin <= q[0] <= xmax]
    od = [q for q in (odots or []) if xmin <= q[0] <= xmax]
    both = list(pts) + list(dots or []) + oth + od
    rng = sorted(v for x, v in both if x >= 0.05 * max(xs)) or sorted(v for _, v in both)
    lo, hi = (rng[int(len(rng) * bot_pct)] if bot_pct else rng[0]), (rng[min(len(rng) - 1, int(len(rng) * top_pct))] if top_pct else rng[-1])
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
    hv = ""
    if labs:
        hs = [[hv_ref(q), lab, col] for q, lab, col in ((pts, labs[0], "blue"), ([q for q in dots or [] if xmin <= q[0] <= xmax], labs[1], "fg"),
                                                         (oth, labs[2], "live"), (od, labs[3], "live")) if q]
        hs = [q for q in hs if q[0]]
        # 线和点是同一份数据（有效使用率：TensorBoard 的读数既画线又画点）：只留一条，名字用点的（全部 router）
        hs = [q for i, q in enumerate(hs) if not (i + 1 < len(hs) and hs[i + 1][0] == q[0])]
        if hs:
            hv = (f' data-hs="{esc(json.dumps(hs, ensure_ascii=False, separators=(",", ":")))}" data-plot="{ml},{mt},{w - ml - mr},{h - mt - mb}" '
                  f'data-xr="{xmin},{xmax}" data-yr="{y0!r},{y1!r}" data-dec="{dec}"')
    o = [f'<svg viewBox="0 0 {w} {h}" width="100%" role="img"{hv}><defs><clipPath id="{cid}"><rect x="{ml}" y="{mt}" width="{w - ml - mr}" height="{h - mt - mb}"/></clipPath></defs>']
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
        o.append(f'<circle cx="{X(x):.1f}" cy="{min(max(Y(v), mt), h - mb):.1f}" r="2" fill="var(--blue)" stroke="var(--surface)" stroke-width="1"/>')
    for x, v in dots or []:
        if xmin <= x <= xmax:
            o.append(f'<circle cx="{X(x):.1f}" cy="{min(max(Y(v), mt), h - mb):.1f}" r="2" fill="var(--fg)" stroke="var(--surface)" stroke-width="0.8"><title>step {num(x)}{tx("：", ": ")}{v:.2f}</title></circle>')
    for x, v in od:
        o.append(f'<circle cx="{X(x):.1f}" cy="{min(max(Y(v), mt), h - mb):.1f}" r="2" fill="var(--live)" stroke="var(--surface)" stroke-width="0.8"><title>{esc(oname)} · step {num(x)}{tx("：", ": ")}{v:.2f}</title></circle>')
    o.append("</svg>")
    return "".join(o)


_STEPS = {}
# 训练曲线的视图（用户 11-23 先要 All + Latest 最近 1,000 步，20:15 又说"Latest1000，和latest5000，训练曲线挂两个tag"）：
# All 留着，Latest 分成最近 1,000 步和最近 5,000 步两个按钮；打开页面默认是 Latest 5000（用户 11-23 20:27："default 训练曲线，用 latest 5000"）
LATEST_VIEWS = (("l1k", 1000, "Latest 1000"), ("l5k", 5000, "Latest 5000"))
TC_DEFAULT = "l5k"
# router 那一格里切换的指标：(id, 中文按钮名, 英文按钮名)；打开页面默认是 MaxVio max。各层热力图是单独的一张图（Router health 热力图，见 train_curves）
ROUTER_TABS = (("max", "MaxVio max", "MaxVio max"), ("mean", "MaxVio mean", "MaxVio mean"), ("under", "欠载 expert", "Underused experts"),
               ("zero", "零负载 expert", "Idle experts"), ("eff", "有效使用率", "Effective use"), ("bmean", "bias mean", "Bias mean"), ("bmax", "bias max", "Bias max"))
RM_DEFAULT = "max"
# Router health 热力图（用户 11-27："做个额外的热力图吧，这样我们能看到每层的情况"，随后"麻烦单独开一个chart 叫做 router health 热力图"；
# 起因：Router balance 那一格只有日志行的 23 个 router 的线 + 93 层里最差一层的点，看不到 461B 78–94 层一直在变差，用户从那张图读出了"变好"）。
# 11-29 用户："我们要针对router health进行升级改造"：热力图里放五个页签，每个页签左右两张图 ——
#   vio（maxvio 0~inf、minvio −1~0）、过欠载（vio > 4 的 expert 个数、vio < −0.8 的个数）、bias max/min、bias mean/std、
#   路由梯度减弱度（每层 router 反向时 input grad ÷ output grad）。
# TensorBoard 里每层只有 lif、bias mean、bias std（LAYER_TAGS）；别的图的数来自训练每 500 步写的原始文件（ROUTER_RAW_DIR），
# 梯度那张来自 .pt 文件的 sigmoid_grad_ratio（11-30 起：选中的 (token, expert) 上 s(1−s) 的平均，每层按 tokens 加权）。没有数据的图：
# 两张图都没有数据的页签，按钮是灰的、点不了；只有一张图有数据的页签，那张图占满整行（MaxVio 现在就是这样，和升级前一样宽）。
# 颜色：正的值蓝色、负的值橙色，透明度 = |值| ÷ cap（超过同色）；两个 run 同一把尺子，颜色能直接比。
# 浅色模式用色板蓝 600 / 橙 700，深色模式用蓝 300 / 橙 300（深色底上，接近 0 的格子沉到底色里，越大越亮）
HEAT_CAP = 5.0
HEAT_RGB = {"hl": ((0x17, 0x57, 0xAC), (0xB4, 0x53, 0x09)), "hd": ((0x6A, 0xAB, 0xF1), (0xF5, 0xA6, 0x4B))}      # 模式 -> (正的, 负的)
# 一张图：src = 数据的短名（LAYER_TAGS），画的值 = 读数 + off，cap = 色阶上限，dec = 悬停的小数位，
# kind = 图例的样子（pos：0 → cap，neg：−cap → 0，div：−cap → +cap），tzh / ten = 鼠标停在图名上的解释。
# bias mean 的 cap 取得很小：QBK3 每次更新都把 bias 减掉平均，读数一直是 0（1e-9 以内），真偏了才会有颜色
HEAT_PANELS = {
    "maxvio": dict(src="lif", off=-1.0, cap=HEAT_CAP, dec=2, kind="pos", zh="MaxVio", en="MaxVio",
                   tzh="最忙的 expert 的 token 数 ÷ 理论平均 − 1（0 = 完全均匀）", ten="Tokens of the busiest expert ÷ the even share − 1 (0 = perfectly even)"),
    "minvio": dict(src="minrel", off=-1.0, cap=1.0, dec=2, kind="neg", zh="MinVio", en="MinVio",
                   tzh="最闲的 expert 的 token 数 ÷ 理论平均 − 1（−1 = 一个 token 都没有）", ten="Tokens of the least used expert ÷ the even share − 1 (−1 = no token at all)"),
    "over": dict(src="over", off=0.0, cap=8.0, dec=0, kind="pos", zh="过载 expert 数（vio > 4）", en="Overloaded experts (vio > 4)",
                 tzh="这一层里 token 数超过理论平均 5 倍的 expert 个数", ten="Experts of the layer with more than 5 times the even share of tokens"),
    "under": dict(src="under", off=0.0, cap=8.0, dec=0, kind="pos", zh="欠载 expert 数（vio < −0.8）", en="Underloaded experts (vio < −0.8)",
                  tzh="这一层里 token 数不到理论平均 0.2 倍的 expert 个数", ten="Experts of the layer with less than 0.2 times the even share of tokens"),
    "bmax": dict(src="bmax", off=0.0, cap=1.0, dec=3, kind="pos", zh="bias max", en="Bias max",
                 tzh="这一层各 expert 的 QBK3 bias 里最大的", ten="Largest QBK3 bias among the layer's experts"),
    "bmin": dict(src="bmin", off=0.0, cap=1.0, dec=3, kind="neg", zh="bias min", en="Bias min",
                 tzh="这一层各 expert 的 QBK3 bias 里最小的", ten="Smallest QBK3 bias among the layer's experts"),
    "bmean": dict(src="bmean", off=0.0, cap=0.05, dec=3, kind="div", zh="bias mean", en="Bias mean",
                  tzh="这一层各 expert 的 QBK3 bias 的平均", ten="Mean of the QBK3 biases of the layer's experts"),
    "bstd": dict(src="bstd", off=0.0, cap=0.3, dec=3, kind="pos", zh="bias std", en="Bias std",
                 tzh="这一层各 expert 的 QBK3 bias 的标准差", ten="Standard deviation of the QBK3 biases of the layer's experts"),
    "grad": dict(src="grad", off=0.0, cap=0.25, dec=3, kind="pos", zh="s(1−s)", en="s(1−s)",
                 tzh="router 反向时梯度过 sigmoid 乘的系数 ds/dlogit = s(1−s)，这一层所有被选中的 (token, expert) 的平均；0.25 = 线性区，接近 0 = 饱和",
                 ten="The factor ds/dlogit = s(1−s) the router's sigmoid passes the gradient on with, averaged over the layer's selected (token, expert) pairs; 0.25 = linear range, near 0 = saturated"),
    # 冷 expert 页签（用户 12-01："冷 expert 加个热力图页签吧"；随后"这个不是冷选中，是 overlap"、"就是bias硬塞过来的比例 1 - unbiased_topk_agreement（层）"、
    # 右图"要看百分比"，随后"占比 用小数"）。左 = .pt 的 unbiased_topk_agreement 的补数；右 = cold_expert（选中了、不加 bias 的 top-k 不会选、且 s < 0.01）过半的 expert 占比
    "forced": dict(src="forced", off=0.0, cap=0.4, dec=3, kind="pos", zh="bias 硬塞的比例", en="Bias-forced share",
                   tzh="这一层所有选中里，不加 bias 的 top-k 不会选的占多少（1 − unbiased_topk_agreement）",
                   ten="Share of the layer's selections that the bias-free top-k would not make (1 − unbiased_topk_agreement)"),
    "ccnt": dict(src="ccnt", off=0.0, cap=0.2, dec=3, kind="pos", zh="冷专家占比", en="Cold expert share",
                 tzh="这一层的 expert 里，一半以上的选中是冷选中（不加 bias 的 top-k 不会选、且 s < 0.01）的占多少",
                 ten="Share of the layer's experts of which more than half of the selections are cold (not in the bias-free top-k, and s < 0.01)"),
}
# 页签：(id, 中文按钮名, 英文按钮名, 左右两张图)；打开页面默认是 vio
HEAT_PANELS["maxvio"]["warn"] = 4.0               # 警戒平面（用户 12-01："vio 的 3D 图 maxvio = 4 画一个警戒平面"）
HEAT_TABS = (("vio", "vio", "vio", ("maxvio", "minvio")), ("load", "过欠载", "Over / underloaded", ("over", "under")),
             # bias max/min、bias mean/std 两个页签 12-01 去掉（用户："bias mean/std 还有 max min我们不看了"）；HEAT_PANELS 里的定义留着
             ("grad", "路由梯度减弱乘数", "Router gradient attenuation factor", ("gdist",)), ("cold", "冷专家", "Cold experts", ("forced", "ccnt")))
HEAT_PANELS["bdist"] = dict(src="bp98", zh="bias 分布", en="Bias distribution")
HEAT_PANELS["agree"] = dict(src="agree", off=0.0, cap=1.0, dec=3, kind="pos", zh="topk 不变率", en="Top-k agreement",
                            tzh="这一层所有选中里，不加 bias 的 top-k 也会选的比例（unbiased_topk_agreement；1 = bias 没改变任何选择）",
                            ten="Share of the layer's selections that the bias-free top-k would also make (unbiased_topk_agreement; 1 = the bias changed no choice)")
# 死通道 = gate / up / down 三个范数里至少两个 < ZOMBIE_REL × 这一层同一项范数的 p90；弱通道 = 同样用 WEAK_REL（死的也算）（见 _pt_zombie）
# 用户 12-14：两个小就死了（两个为 0 时三条梯度全为 0，回不来），门槛和 461B 一致（p90 × 0.05 死，p90 × 0.5 弱）
ZOMBIE_REL = 0.05
WEAK_REL = 0.5
ZOMBIE_K = 2                                     # 三个范数里至少这么多个低于门槛
ZOMBIE_EXP = (10, 20, 30, 40, 50)                # 门槛（%）：死 / 弱通道超过它的 expert 才算进"超过门槛的专家比例"（用户 12-01："这个门槛是 分为 10% ... 50%"）
# 12-14 用户："可以选择看 弱神经元/死神经元，两个统计口径"（僵尸神经元页签下两个子页签，ZSUB）、"专家数/层总专家数，直接看比例"、"各层变弱通道比例（含僵尸）这个不要"
for _k, _zh, _en, _rel, _tz, _te in (("z", "死", "dead", ZOMBIE_REL, "", ""), ("w", "弱", "weak", WEAK_REL, "（死的也算在内）", " (dead ones included)")):
    HEAT_PANELS[f"{_k}frac"] = dict(src=f"{_k}frac", off=0.0, cap=0.01, dec=4, kind="pos", zh=f"各层{_zh}通道比例", en=f"{_en.capitalize()} channel share",
                                    tzh=f"这一层路由 expert 的中间通道里，gate、up、down 三个范数至少两个不到这一层同一项 p90 × {_rel:g} 的占多少{_tz}",
                                    ten=f"Share of the layer's routed-expert channels with at least two of the gate, up and down norms below {_rel:g} × the layer's p90 of that norm{_te}")
    for _p in ZOMBIE_EXP:
        HEAT_PANELS[f"{_k}ef{_p}"] = dict(src=f"{_k}ef{_p}", off=0.0, cap=0.03, dec=4, kind="pos", zh=f"{_zh}通道 > {_p}% 的专家比例", en=f"Experts with > {_p}% {_en} channels",
                                          tzh=f"这一层里{_zh}通道超过 {_p}% 的路由 expert 个数 ÷ 这一层的路由 expert 数",
                                          ten=f"Routed experts of the layer with more than {_p}% {_en} channels ÷ routed experts of the layer")
# 悬停写成 N / 分母，y 轴还是比例（用户 12-14："hover上去的分数 能否用 N/512 来表示 (y-轴还是比例)"）：sp["den"] = 分母（见 heat_svg）。
# 59B：每层 512 个路由 expert × 768 个中间通道（expert_weight_frobenius_norm 的形状 [47, 513, 768, 3]）；461B 没有这个文件
ZOMBIE_E, ZOMBIE_I = 512, 768
for _k in ("z", "w"):
    HEAT_PANELS[f"{_k}frac"]["den"] = ZOMBIE_E * ZOMBIE_I
    for _p in ZOMBIE_EXP:
        HEAT_PANELS[f"{_k}ef{_p}"]["den"] = ZOMBIE_E
ZSUB = {"zombie": (("dead", "死神经元", "Dead neurons", ("zfrac",) + tuple(f"zef{p}" for p in ZOMBIE_EXP)),
                   ("weak", "弱神经元", "Weak neurons", ("wfrac",) + tuple(f"wef{p}" for p in ZOMBIE_EXP)))}
# topk 不变率页签 12-01 去掉（用户："topk不变率估计不用了，和冷专家硬塞是一个东西"）；HEAT_PANELS["agree"] 留着
HEAT_PANELS["gdist"] = dict(src="gp98", zh="路由梯度减弱乘数", en="Router gradient attenuation factor")
# router 权重页签（用户 12-02："router weight范数检查"、"要查这个"，给了一张"路由器行的几何对比"的表）：每层 router.weight [E, H] 的几何。
# 数据：checkpoint 补算的 JSON（GEOM_DIR，tmp/router_geom/router_geom.py）+ 训练写进 .pt 的 router_* 键（同一步以 .pt 为准）。
# 有效秩 = exp(σ² 能量分布的熵) ÷ E：和那张表对过，461B 232k 中位 0.513 / 最差 0.127、公共方向份额 0.093 / 0.304、余弦 > 0.5 最差 26.8 % 都一致
HEAT_PANELS.update({
    # 12-03 用户："行范数（就不用偏离1了）"：直接画行范数（之前是"行范数偏离 1" = max|行范数 − 1|）。--hyperp-router-rows 之前行范数是放开的
    # （59B 103,000 步前 0.27–2.5，461B 196,000 步前到 4.5），所以刻度 0–3；pin 住以后线贴在 1，细的差看悬停的数
    "rg_nmax": dict(src="rg_nmax", off=0.0, cap=3.0, dec=4, kind="pos", zh="行范数 最大", en="Row norm max",
                    tzh="这一层各专家 router 行范数的最大值（--hyperp-router-rows 把行范数 pin 在 1.0）",
                    ten="The largest router row norm of the layer's experts (pinned to 1.0 by --hyperp-router-rows)"),
    "rg_nmin": dict(src="rg_nmin", off=0.0, cap=3.0, dec=4, kind="pos", zh="行范数 最小", en="Row norm min",
                    tzh="这一层各专家 router 行范数的最小值（--hyperp-router-rows 把行范数 pin 在 1.0）",
                    ten="The smallest router row norm of the layer's experts (pinned to 1.0 by --hyperp-router-rows)"),
    "rg_ncv": dict(src="rg_ncv", off=0.0, cap=0.2, dec=4, kind="pos", zh="行范数离散度", en="Row norm dispersion",
                   tzh="这一层各专家 router 行范数的标准差 ÷ 平均", ten="Standard deviation ÷ mean of the layer's router row norms"),
    "rg_common": dict(src="rg_common", off=0.0, cap=0.5, dec=3, kind="pos", zh="公共方向份额", en="Common direction share",
                      tzh="平均行向量的能量 ÷ 各行能量的平均（0 = 没有公共分量，1 = 所有行一样）",
                      ten="Energy of the mean row ÷ the mean energy of the rows (0 = no common part, 1 = all rows the same)"),
    "rg_erank": dict(src="rg_erank", off=0.0, cap=1.0, dec=3, kind="pos", zh="有效秩 / 专家数", en="Effective rank / experts",
                     tzh="exp(σ² 能量分布的熵) ÷ 专家数（σ = router 权重的奇异值）", ten="exp(entropy of the σ² energy distribution) ÷ experts (σ = singular values of the router weight)"),
    "rg_cos05": dict(src="rg_cos05", off=0.0, cap=0.3, dec=3, kind="pos", zh="余弦 > 0.5 的行对比例", en="Row pairs with cosine > 0.5",
                     tzh="这一层两两 router 行之间余弦 > 0.5 的比例", ten="Share of the layer's pairs of router rows with cosine > 0.5"),
})
HEAT_TABS += (("rgeom", "router 权重", "Router weights", ("rg_nmax", "rg_nmin", "rg_ncv", "rg_common", "rg_erank", "rg_cos05")),)
HEAT_TABS += (("zombie", "僵尸神经元", "Zombie neurons", tuple(p for _, _, _, ps in ZSUB["zombie"] for p in ps)),
              ("bdist", "bias 分布", "Bias distribution", ("bdist",)))
# 这些页签只有一张满行的图，图上方的选项切换画哪一个（用户 12-01："MaxVio MinVio 变成个选项，所以这一列就只有一张图"、"过载欠载也一样"）
OPT_TABS = {"vio", "load"}
HM_DEFAULT = "vio"


# 分布图页签：每层各 expert 的分布（分位数带 + mean + min），下拉框选 checkpoint。键：q = 四个分位（2.28 / 15.87 / 84.13 / 97.72 %）、mean、mn
DIST = {"bdist": dict(q=("bp02", "bp16", "bp84", "bp98"), mean="bmean", mn="bmin", mx="bmax", dec=4),   # mx：12-02 用户"bias 分布，最大最小都要看"          # 键名同 BD_Q / GD_Q（那两个定义在后面）
        "grad": dict(q=("gp02", "gp16", "gp84", "gp98"), mean="gmean", mn="gmin", mx="gmax", dec=4)}     # mx：12-01 用户"这个梯度乘数减弱，也给个最大值的"


def dist_html(hd, spec, tid, shown):
    """分布图页签（bias 分布、路由梯度减弱乘数）：下拉框选 checkpoint（最近 BD_LAST 步里的原始文件，默认最新），每个 checkpoint 一张图（只显示选中的那张）。
    图：横轴层号，每层一根竖条 = ±2σ 对应的分位数带（2.28 %–97.72 %），里面深一点的 = ±1σ（15.87 %–84.13 %），横线 = mean，
    圈 = min / max，各自从 mean 画一条竖的虚线到圈、穿过分位数带画在它前面（12-02 用户"用vertical dashline，不用折线"：层与层之间不连线）。
    纵轴：这几个 checkpoint 的分位数带、min、max 的范围（12-02 起 min 也算进去，不再截在下沿），所有 checkpoint 同一把尺子。
    悬停（用户 12-01："bias 分布holver 要有数值"）：页面脚本按 data-q（每层 [层号, min, 四个分位, mean] 插在中间）框出那一层、小窗口写数。颜色全是蓝（12-01）"""
    qk, top = spec["q"], spec["q"][3]
    layers = sorted(hd[top])
    steps = sorted({s for d in hd[top].values() for s in d})
    if not layers or not steps:
        return ""
    steps = [s for s in steps if s >= steps[-1] - BD_LAST][::-1]

    def g(k, l, s):
        v = hd.get(k, {}).get(l, {}).get(s)
        return v if v is not None and v == v else None
    lo = min([g(qk[0], l, s) for l in layers for s in steps if g(qk[0], l, s) is not None] + [0.0]
             + [g(spec["mn"], l, s) for l in layers for s in steps if g(spec["mn"], l, s) is not None])
    hi = max([g(qk[3], l, s) for l in layers for s in steps if g(qk[3], l, s) is not None] + [0.0]
             + [g(spec["mx"], l, s) for l in layers for s in steps if spec.get("mx") and g(spec["mx"], l, s) is not None])
    pad = 0.15 * (hi - lo or 1.0)
    lo, hi = lo - pad, hi + pad
    w, h, ml, mr, mt, mb = 1360, 460, 56, 14, 12, 26
    pw, ph, n = w - ml - mr, h - mt - mb, len(layers)
    bw = pw / n

    def Y(v):
        return mt + (hi - max(lo, min(hi, v))) / (hi - lo) * ph
    step = next(c for c in (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0) if (hi - lo) / c <= 6)
    grid = []
    t = math.ceil(lo / step) * step
    while t <= hi + 1e-12:
        lab = f"{t:.{max(0, -math.floor(math.log10(step)))}f}".replace("-", "−")
        grid.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="var(--grid)"/>'
                    f'<text x="{ml - 6}" y="{Y(t) + 4:.1f}" text-anchor="end" style="fill:var(--muted);font-size:11px">{lab}</text>')
        t += step
    xl = "".join(f'<text x="{ml + (i + 0.5) * bw:.1f}" y="{h - mb + 16}" text-anchor="middle" style="fill:var(--muted);font-size:11px">{l}</text>'
                 for i, l in enumerate(layers) if l % 10 == 0)
    svgs = []
    for k, s in enumerate(steps):
        rows, mins, maxs, o = [], [], [], []
        for i, l in enumerate(layers):
            q = [g(kk, l, s) for kk in qk]
            mn, mean = g(spec["mn"], l, s), g(spec["mean"], l, s)
            mx = g(spec["mx"], l, s) if spec.get("mx") else None
            rows.append([l] + [None if v is None else round(v, 6) for v in (mn, q[0], q[1], mean, q[2], q[3])]
                        + ([None if mx is None else round(mx, 6)] if spec.get("mx") else []))
            x = ml + i * bw
            if mx is not None:
                maxs.append((x + 0.5 * bw, mx, mean if mean is not None else q[3]))
            if None not in q:
                o.append(f'<rect x="{x + 0.15 * bw:.1f}" y="{Y(q[3]):.1f}" width="{0.7 * bw:.1f}" height="{max(0.5, Y(q[0]) - Y(q[3])):.1f}" class="bd2"/>'
                         f'<rect x="{x + 0.15 * bw:.1f}" y="{Y(q[2]):.1f}" width="{0.7 * bw:.1f}" height="{max(0.5, Y(q[1]) - Y(q[2])):.1f}" class="bd1"/>')
            if mean is not None:
                o.append(f'<line x1="{x + 0.1 * bw:.1f}" x2="{x + 0.9 * bw:.1f}" y1="{Y(mean):.1f}" y2="{Y(mean):.1f}" class="bdm"/>')
            if mn is not None:
                mins.append((x + 0.5 * bw, mn, mean if mean is not None else q[0]))
        for pts, cl in ((mins, ""), (maxs, " bdx")):      # 每层竖虚线：mean（没有就带边）→ min / max 的圈，压在 bar 上面（12-02 用户"线可以放在bar前面"）
            o += [f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{Y(e):.1f}" y2="{Y(v):.1f}" class="bdl{cl}"/>' for x, v, e in pts if e is not None]
            o += [f'<circle cx="{x:.1f}" cy="{Y(v):.1f}" r="2" class="bdc{cl}{" out" if not lo <= v <= hi else ""}"/>' for x, v, e in pts]
        head = (f'<svg class="bdv" data-st="{s}" data-plot="{ml},{mt},{pw},{ph}" data-dec="{spec["dec"]}" data-lw="{tx("层", "layer")}" '
                f'data-q="{esc(json.dumps(rows, separators=(",", ":")))}" viewBox="0 0 {w} {h}" width="100%" role="img"{"" if k == 0 else " hidden"}>')
        svgs.append(head + "".join(grid) + xl + "".join(o) + f'<line x1="{ml}" x2="{w - mr}" y1="{h - mb}" y2="{h - mb}" stroke="var(--axis)"/></svg>')
    opts = "".join(f'<option value="{s}">step {s:,}</option>' for s in steps)
    leg = (f'<span class="bdleg"><i class="bd2"></i>±2σ {tx("分位", "quantiles")}（2.28%–97.72%）<i class="bd1"></i>±1σ {tx("分位", "quantiles")}（15.87%–84.13%）'
           f'<i class="bdm"></i>mean<i class="bdc"></i>min' + ('<i class="bdc bdx"></i>max' if spec.get("mx") else "") + '</span>')
    return (f'<div class="hm bdist" data-h="{tid}"{"" if shown else " hidden"}><div class="hpt"><span>checkpoint <select class="bdsel">{opts}</select></span>{leg}</div>'
            f'{"".join(svgs)}</div>')


def _png(w, h, rows):
    """RGBA 的 PNG（rows = 每行 w × 4 个字节，从上到下），只用标准库。"""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + r for r in rows), 9)) + chunk(b"IEND", b""))


def heat_legend(sp, side=0):
    """一张图的图例：色条两端的数（pos：0 … cap+，neg：−cap … 0，div：−cap … +cap）；side = 左图（蓝）/ 右图（绿）。"""
    cap = f'{sp["cap"]:g}'
    lo, hi = {"pos": ("0", cap + "+"), "neg": ("−" + cap, "0"), "div": ("−" + cap, "+" + cap)}[sp["kind"]]
    return f'<span class="hleg">{lo}<i class="hgrad {sp["kind"]} s{side}"></i>{hi}</span>'


def heat_svg(lay, sp, lo=None, latest=False, w=680, mod=None, side=0):
    """Router health 的一张三维图（用户 12-01："不看热力图了，全部改成三维图，surface稍稍smooth下"；之前是热力图）：
    x = step、y = 层号、高度和颜色 = 那一层那一步的值（读数 + sp["off"]，÷ sp["cap"]，超过的截平）。页面脚本（H3）用 canvas 画，
    这里只出数据：data-v = uint16（值 × 10^dec + 32768，65535 = 没有读数），一行一层（浅的在前），一列一个 step。
    lay = {层号: {step: 读数}}；lo = 只要 step > lo 的（Latest 视图）；mod = 只要 step 是它整数倍的（All 视图 1,000）；side = 0 左图（蓝）/ 1 右图（绿）。"""
    def keep(s):
        return (lo is None or s > lo) and (mod is None or s % mod == 0)
    layers = sorted(lay)
    steps = sorted({s for d in lay.values() for s in d if keep(s)})
    if not layers or not steps:
        return ""
    gaps = [b - a for a, b in zip(steps, steps[1:])]
    stride = min(gaps) if gaps else 1000
    first, ncol, nrow = steps[0], (steps[-1] - steps[0]) // stride + 1, len(layers)
    xmax = first + (ncol - 1) * stride
    off, sc = sp["off"], 10 ** sp["dec"]
    den = sp.get("den")
    if den:                                        # 有分母的比例：存个数（比例 × 分母），sc = 分母 -> 页面读回来还是比例，悬停写 N / 分母
        off, sc = 0.0, den
    vals = [[None] * ncol for _ in range(nrow)]
    for i, l in enumerate(layers):
        for s, v in lay[l].items():
            if keep(s) and first <= s <= xmax and v == v and (s - first) % stride == 0:
                vals[i][(s - first) // stride] = v + off
    data = base64.b64encode(struct.pack(f"<{nrow * ncol}H", *[65535 if v is None else min(65534, max(0, round(v * sc) + 32768)) for row in vals for v in row])).decode()
    h = 480 if w <= 680 else 620                 # 12-01 用户："图稍微搞大些（就是长一点）"
    return (f'<div class="h3" style="aspect-ratio:{w}/{h}" data-x0="{first - stride}" data-stride="{stride}" data-ncol="{ncol}" '
            f'data-layers="{",".join(map(str, layers))}" data-lw="{tx("层", "layer")}" data-nm="{esc(tx(sp["zh"], sp["en"]))}" data-sc="{sc}" '
            f'data-dec="{sp["dec"]}" data-cap="{sp["cap"]:g}" data-kind="{sp["kind"]}" data-side="{side}" data-latest="{1 if latest else 0}" '
            + (f'data-warn="{sp["warn"]:g}" ' if sp.get("warn") is not None else "")
            + (f'data-den="{den}" ' if den else "")
            + f'data-v="{data}"><canvas></canvas></div>')


ROUTERS = {"461b": (23, 93), "59b": (47, 47)}       # (训练日志那一行覆盖的 router 数, router 总数)：461B 的日志只有 pipeline rank 0 上的 23 个


def log_points(key, n=None):
    """训练日志（每 10 步一条）：[(step, {"lm", "kd", "gn", "ms", …})]，取自原面板的 state 文件（按修改时间缓存）；读不到返回 []。
    n = 只要最近 n 步；None = state 文件留着的全部（原面板只留最近 30,000 步的日志行）。"""
    items = _state(key).get("steps") or []
    return [(k, v) for k, v in items if n is None or k > items[-1][0] - n] if items else []


# 原始 router 读数（用户 11-29："我们就是要存一个raw数据"、"存在run folder, 就像checkpoint一样"、"不用动什么tensorboard"，
# 随后"决定了，写pickle {"vio", "tokens", "bias": [layer x expert_n]} 每500步一次"）：训练每 500 步在 run 目录下写一个
# router_raw/iter_<7 位 step>.pkl，一个 dict，三个键 vio / tokens / bias，每个都是 [MoE 层（层号从小到大）][expert] 的普通 Python list
# （页面这边的 Python 没有 numpy、torch，存成它们的数组读不了；格式说明见 reports_xx/router_raw_spec.md）。
# 热力图的每层读数（maxvio、minvio、过 / 欠载个数、bias max / min / mean / std）全从这里算（_rr_summary），阈值改了只改这边；
# 和 TensorBoard 同一步都有的以这里为准，TensorBoard 只有 lif、bias mean / std 的那段历史照旧画。
# 每个文件只读一次：算完的每层几个数记进 RAW_CACHE 下的 <run>.router_raw.json，原始的大数组不留在内存里。
# 读 pickle 只收普通 list / 数（_ListsOnly），文件里要是有别的对象（numpy、torch……）就不读、日志里记一句。
# 11-30 起训练改写 torch.save 的 iter_<step>.pt（用户定的格式，键见 Project/megatron-lm 的 examples/hyperp_layerwise/router_raw_dump.py：
# tokens / vio / bias，加上 probe 的 unbiased_topk_agreement、sigmoid_grad_ratio、sigmoid_logit_histogram、cold_expert，
# 1,000 的整数倍步还有 expert_weight_frobenius_norm）。页面这边没有 torch：.pt 是个 zip，data.pkl 是 pickle，张量的数据在 data/<编号>；
# _load_pt 只认重建张量要的几个名字（_PtUnpickler），张量的数据用到才读（histogram 和上百 MB 的 norm 不读）。旧的 .pkl 照读。
ROUTER_RAW_DIR = "router_raw"
RR_KEYS = ("tokens", "vio", "bias", "sigmoid_grad_ratio", "cold_expert", "unbiased_topk_agreement",
           "router_row_norm", "router_singular_values", "router_common_share", "router_cos_over_half")      # 页面要的键
RR_VER = 14                                       # 摘要的版本：比它旧就重读一次（2 = 加了冷 expert，3 = bias 硬塞的比例，4 = 占比用小数，5 = bias 分位数（.pkl 也重读），6 = topk 不变率，7 = 僵尸神经元，8 = 僵尸门槛 10–50%，9 = 梯度乘数的分位数，10 = 梯度乘数的 max，12-01；11 = router 权重，12-02；12 = 行范数最大 / 最小，12-03；13 = 僵尸改成三个里两个小 + 层 p90 × 0.05 / 0.5（和 461B 一致），12-14；14 = 死 / 弱两套 + 专家比例，12-14）
# bias 分布页签（用户 12-01，给了一张"每层 bias 分布：±2σ / ±1σ 对应的分位数带，mean 与 min"的图）：每层各 expert 的 bias 的这四个分位数
BD_Q = (("bp02", 0.02275), ("bp16", 0.15866), ("bp84", 0.84134), ("bp98", 0.97725))
GD_Q = tuple(("g" + k[1:], q) for k, q in BD_Q)   # 路由梯度减弱乘数页签（12-01："路由减弱乘数要和bias分布一样"）：每层各 expert 的 sigmoid_grad_ratio 的同样四个分位
BD_LAST = 5000                                   # 下拉框里的 checkpoint：最近这么多步里的原始文件


def _quantile(sb, q):
    """排好序的 sb 的 q 分位（线性插值）。"""
    x = q * (len(sb) - 1)
    i = int(x)
    return sb[i] if i + 1 >= len(sb) else sb[i] + (sb[i + 1] - sb[i]) * (x - i)
_PT_CODES = {"FloatStorage": "f", "DoubleStorage": "d", "LongStorage": "q", "IntStorage": "i", "ShortStorage": "h",
             "CharStorage": "b", "ByteStorage": "B", "BoolStorage": "B"}     # torch 的 storage 类型 -> array 的类型码（little-endian）
OVER_VIO, UNDER_VIO = 4.0, -0.8                  # 过载 = vio > 4，欠载 = vio < −0.8（用户 11-29）
FIRST_MOE_LAYER = 2                              # 两个模型的第 1 层是 dense，MoE 从第 2 层起（TensorBoard 的层号）；行号 -> 层号的后备
_RR = {}


class _ListsOnly(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"不收 {module}.{name}：只收普通 list / 数")


class _PtStorage:
    """.pt 里的一块张量数据：用到才从 zip 里读（array，little-endian）。"""

    def __init__(self, zf, member, code, numel):
        self.zf, self.member, self.code, self.numel, self.a = zf, member, code, numel, None

    def values(self):
        if self.a is None:
            a = array.array(self.code)
            a.frombytes(self.zf.read(self.member))
            if len(a) != self.numel:
                raise ValueError(f"{self.member}: {len(a)} 个数，应为 {self.numel}")
            self.a = a
        return self.a


class _PtTensor:
    def __init__(self, storage, offset, size, stride):
        self.storage, self.offset, self.size, self.stride = storage, int(offset), tuple(size), tuple(stride)

    def rows(self):
        """1 维 -> [数]，2 维 -> [[数]]（只收连续存放的）。"""
        if len(self.size) not in (1, 2) or self.stride != ((1,) if len(self.size) == 1 else (self.size[1], 1)):
            raise ValueError(f"张量形状 {self.size} / stride {self.stride} 不收")
        n = math.prod(self.size)
        flat = self.storage.values()[self.offset:self.offset + n].tolist()
        if len(self.size) == 1:
            return flat
        w = self.size[1]
        return [flat[i * w:(i + 1) * w] for i in range(self.size[0])]


def _pt_tensor(storage, offset, size, stride, *rest):
    return _PtTensor(storage, offset, size, stride)


class _PtUnpickler(pickle.Unpickler):
    """torch.save 的 data.pkl：只认 dict、张量（torch._utils._rebuild_tensor_v2）、storage 类型、OrderedDict（张量的 hooks）。"""

    def __init__(self, f, zf, prefix):
        super().__init__(f)
        self.zf, self.prefix = zf, prefix

    def find_class(self, module, name):
        if (module, name) == ("torch._utils", "_rebuild_tensor_v2"):
            return _pt_tensor
        if module == "torch" and name in _PT_CODES:
            return name
        if (module, name) == ("collections", "OrderedDict"):
            return collections.OrderedDict
        raise pickle.UnpicklingError(f"不收 {module}.{name}")

    def persistent_load(self, pid):
        if not (isinstance(pid, tuple) and len(pid) == 5 and pid[0] == "storage" and pid[1] in _PT_CODES):
            raise pickle.UnpicklingError(f"不收 {pid!r}"[:120])
        return _PtStorage(self.zf, f"{self.prefix}data/{pid[2]}", _PT_CODES[pid[1]], int(pid[4]))


def _load_pt(path, keys=RR_KEYS):
    """torch.save 的 .pt -> {键: 普通 list}，只取 keys 里有的张量。"""
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        pkl = next(n for n in names if n == "data.pkl" or n.endswith("/data.pkl"))
        prefix = pkl[: -len("data.pkl")]
        if f"{prefix}byteorder" in names and zf.read(f"{prefix}byteorder").strip() != b"little":
            raise ValueError("不是 little-endian")
        d = _PtUnpickler(io.BytesIO(zf.read(pkl)), zf, prefix).load()
        if not isinstance(d, dict):
            raise ValueError(f"不是 dict：{type(d).__name__}")
        return {k: d[k].rows() for k in keys if isinstance(d.get(k), _PtTensor)}


# 僵尸神经元（用户 12-01："僵尸神经元 / 各层僵尸通道比例 / 僵尸通道超过门槛的 expert 数"）：来自 .pt 的 expert_weight_frobenius_norm
# [L, E+1, I, 3]（每个中间通道的 gate 行、up 行、down 列的 L2 范数，最后一个 expert 是 shared）。59B 上这些范数是两团：~0.5 和 ~1e-7，中间几乎没有。
# 死通道 = 三个范数至少 ZOMBIE_K 个 < ZOMBIE_REL × 这一层同一项的 p90；弱通道用 WEAK_REL（死的也算）；只算路由 expert（不算 shared）
# ZOMBIE_REL / WEAK_REL / ZOMBIE_K / ZOMBIE_EXP 定义在 HEAT_PANELS 那边（僵尸神经元的图要用）


def _pt_zombie(path):
    """.pt 的 expert_weight_frobenius_norm -> {"zfrac" / "wfrac": [每层死 / 弱通道比例], "zef<p>" / "wef<p>": [每层死 / 弱通道超过 p% 的 expert ÷ 路由 expert 数]（p 取 ZOMBIE_EXP）}；没有这个键返回 {}。"""
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        pkl = next(n for n in names if n == "data.pkl" or n.endswith("/data.pkl"))
        prefix = pkl[: -len("data.pkl")]
        d = _PtUnpickler(io.BytesIO(zf.read(pkl)), zf, prefix).load()
        t = d.get("expert_weight_frobenius_norm") if isinstance(d, dict) else None
        if not isinstance(t, _PtTensor) or len(t.size) != 4 or t.size[3] != 3:
            return {}
        L, E1, I, _ = t.size
        if t.stride != (E1 * I * 3, I * 3, 3, 1):
            return {}
        a = t.storage.values()
    out = {k: [] for k in ("zfrac", "wfrac")}
    for p in ZOMBIE_EXP:
        out[f"zef{p}"], out[f"wef{p}"] = [], []
    E, n3 = E1 - 1, I * 3
    for l in range(L):
        o0 = t.offset + l * E1 * n3
        blk = a[o0:o0 + E * n3]                                  # 这一层的路由 expert（不含 shared）
        p90 = [sorted(blk[k::3])[int(0.9 * (E * I - 1))] for k in range(3)]
        zc, wc = [ZOMBIE_REL * v for v in p90], [WEAK_REL * v for v in p90]
        nz = nw = 0
        ez, ew = {p: 0 for p in ZOMBIE_EXP}, {p: 0 for p in ZOMBIE_EXP}
        for e in range(E):
            g, u, dn = (blk[e * n3 + k:(e + 1) * n3:3] for k in range(3))
            z = w = 0
            for x, y, v in zip(g, u, dn):
                if (x < wc[0]) + (y < wc[1]) + (v < wc[2]) >= ZOMBIE_K:
                    w += 1
                    if (x < zc[0]) + (y < zc[1]) + (v < zc[2]) >= ZOMBIE_K:
                        z += 1
            nz += z
            nw += w
            for p in ZOMBIE_EXP:
                ez[p] += z > p / 100 * I
                ew[p] += w > p / 100 * I
        out["zfrac"].append(nz / (E * I))
        out["wfrac"].append(nw / (E * I))
        for p in ZOMBIE_EXP:
            out[f"zef{p}"].append(ez[p] / E)
            out[f"wef{p}"].append(ew[p] / E)
    return out


RG_KEYS = ("rg_nmax", "rg_nmin", "rg_ncv", "rg_common", "rg_erank", "rg_cos05")
GEOM_DIR = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/tmp/router_geom"     # out_<run>/iter_*.json（补算）


def _erank_e(sv):
    """exp(σ² 能量分布的熵) ÷ 个数。"""
    e = [float(x) ** 2 for x in sv if x == x]
    tot = sum(e)
    if not tot:
        return float("nan")
    return math.exp(-sum(p * math.log(p) for p in (x / tot for x in e) if p > 0)) / len(sv)


def _rg_layers(rn, sv, common, cos05):
    """.pt 的 router_* 键（每层）-> {RG_KEYS: [每层一个数]}。"""
    out = {k: [] for k in RG_KEYS}
    for i, (row, s) in enumerate(zip(rn, sv)):
        n = [float(x) for x in row]
        m = sum(n) / len(n)
        out["rg_nmax"].append(max(n))
        out["rg_nmin"].append(min(n))
        out["rg_ncv"].append(math.sqrt(sum((x - m) ** 2 for x in n) / len(n)) / m if m else float("nan"))
        out["rg_erank"].append(_erank_e(s))
        out["rg_common"].append(float(common[i]) if common else float("nan"))
        out["rg_cos05"].append(float(cos05[i]) if cos05 else float("nan"))
    return out


_RG = {}


def raw_geom(key):
    """checkpoint 补算的 router 几何：{step: (层号列表, {RG_KEYS: [每层]})}；文件按修改时间缓存。"""
    c = _RG.setdefault(key, {})
    for path in glob.glob(f"{GEOM_DIR}/out_{key}/iter_*.json"):
        try:
            mt = os.stat(path).st_mtime
            if c.get(path, (None,))[0] == mt:
                continue
            d = json.load(open(path))
            sm = {"rg_nmax": d["nmax"], "rg_nmin": d["nmin"], "rg_ncv": d["ncv"],
                  "rg_common": d["common"], "rg_erank": d["erank_e"], "rg_cos05": d["cos05"]}
            c[path] = (mt, int(d["step"]), d["layers"], sm)
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return {v[1]: (v[2], v[3]) for v in c.values()}


def _rr_summary(d):
    """一个原始文件 -> {短名: [每层一个数]}（短名同 HEAT_PANELS 的 src：lif、minrel、over、under、bmax、bmin、bmean、bstd、grad、forced、ccnt）。
    forced = 1 − unbiased_topk_agreement；ccnt = 冷选中超过自己选中一半的 expert 占这一层 expert 的比例（cold_expert）。两个都是 .pt 才有。
    vio 没有的话从 tokens 算（tokens × expert 数 ÷ 这一层的总数 − 1）。grad = 这一层的 sigmoid_grad_ratio 按 tokens 加权的平均
    （= 所有选中的 (token, expert) 上 s(1−s) 的平均；没有选中的 expert 的值是 NaN，不算）。"""
    vio = d.get("vio")
    if vio is None:
        vio = [[x * len(r) / sum(r) - 1.0 for x in r] for r in d["tokens"]]
    out = {k: [] for k in ("lif", "minrel", "over", "under", "bmax", "bmin", "bmean", "bstd", "grad", "forced", "ccnt", "agree", "gmean", "gmin", "gmax") + RG_KEYS + tuple(k for k, _ in BD_Q + GD_Q)}
    for row in vio:
        v = [float(x) for x in row]
        out["lif"].append(max(v) + 1.0)
        out["minrel"].append(min(v) + 1.0)
        out["over"].append(float(sum(x > OVER_VIO for x in v)))
        out["under"].append(float(sum(x < UNDER_VIO for x in v)))
    for row in d.get("bias") or []:
        b = [float(x) for x in row]
        m = sum(b) / len(b)
        out["bmax"].append(max(b))
        out["bmin"].append(min(b))
        out["bmean"].append(m)
        out["bstd"].append(math.sqrt(sum((x - m) ** 2 for x in b) / len(b)))
        sb = sorted(b)
        for k, q in BD_Q:
            out[k].append(_quantile(sb, q))
    ratio, tokens = d.get("sigmoid_grad_ratio"), d.get("tokens")
    if ratio and tokens and len(ratio) == len(tokens):
        for rr, tt in zip(ratio, tokens):
            pairs = [(float(r), t) for r, t in zip(rr, tt) if t > 0 and r == r]
            den = sum(t for _, t in pairs)
            out["grad"].append(sum(r * t for r, t in pairs) / den if den else float("nan"))
            vals = sorted(r for r, _ in pairs)
            for k, q in GD_Q:
                out[k].append(_quantile(vals, q) if vals else float("nan"))
            out["gmean"].append(sum(vals) / len(vals) if vals else float("nan"))
            out["gmin"].append(vals[0] if vals else float("nan"))
            out["gmax"].append(vals[-1] if vals else float("nan"))
    cold = d.get("cold_expert")
    if cold and tokens and len(cold) == len(tokens):
        for cc, tt in zip(cold, tokens):
            den = sum(tt)
            out["ccnt"].append(sum(c > 0.5 * t for c, t in zip(cc, tt) if t > 0) / len(tt))
    ag = d.get("unbiased_topk_agreement")
    if ag and tokens and len(ag) == len(tokens):
        out["forced"] = [1.0 - float(x) for x in ag]
        out["agree"] = [float(x) for x in ag]
    rn, sv = d.get("router_row_norm"), d.get("router_singular_values")
    if rn and sv and len(rn) == len(sv):
        for k, v in _rg_layers(rn, sv, d.get("router_common_share"), d.get("router_cos_over_half")).items():
            out[k] = v
    return {k: v for k, v in out.items() if v}


def raw_router(key):
    """这个 run 的原始 router 文件：{文件名: {"step", "sum": _rr_summary 的结果} 或 {"step", "bad": 原因}}；新文件读一次记进缓存。"""
    run = RUN_DIRS.get(key)
    c = _RR.get(key)
    cache = f"{RAW_CACHE}/{key}.router_raw.json"
    if c is None:
        c = _RR[key] = {"at": 0.0, "files": {}}
        try:
            c["files"] = json.load(open(cache)).get("files", {})
        except (OSError, ValueError):
            pass
    if not run or time.time() - c["at"] < RAW_TTL:
        return c["files"]
    new = 0
    for path in sorted(glob.glob(f"{run}/{ROUTER_RAW_DIR}/iter_*.pkl") + glob.glob(f"{run}/{ROUTER_RAW_DIR}/iter_*.pt")):
        name = os.path.basename(path)
        m = re.fullmatch(r"iter_(\d+)\.(pkl|pt)", name)
        if not m:
            continue
        try:
            st = os.stat(path)
        except OSError:
            continue
        old = c["files"].get(name)
        if old and (("sum" in old and old.get("v", 1) >= RR_VER) or old.get("sig") == [st.st_mtime, st.st_size]):
            continue                               # 读过了；读不了的那个文件后来又改过（重写了）才再读
        try:
            if m.group(2) == "pt":
                d = _load_pt(path)
            else:
                with open(path, "rb") as f:
                    d = _ListsOnly(f).load()
            sm = _rr_summary(d)
            if m.group(2) == "pt":
                sm.update(_pt_zombie(path))
            c["files"][name] = {"step": int(m.group(1)), "sum": sm, "v": RR_VER}
        except Exception as e:                     # noqa: BLE001  坏文件不能让整页挂掉
            if time.time() - st.st_mtime < 120:     # 可能还在写：下一轮再读
                continue
            c["files"][name] = {"step": int(m.group(1)), "bad": f"{type(e).__name__}: {e}"[:200], "sig": [st.st_mtime, st.st_size]}
            print(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} router_raw 读不了 {path}: {c['files'][name]['bad']}", flush=True)
        new += 1
    if new:
        try:
            os.makedirs(RAW_CACHE, exist_ok=True)
            tmp = f"{cache}.{socket.gethostname()}.{os.getpid()}.tmp"
            with open(tmp, "w") as f:
                json.dump({"files": c["files"]}, f, separators=(",", ":"))
            os.replace(tmp, cache)
        except OSError:
            pass
    c["at"] = time.time()
    return c["files"]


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
    # 每层读数 {短名: {层号: {step: 读数}}}：TensorBoard 的（LAYER_TAGS）+ 原始文件算出来的（raw_router，同一步以它为准）
    lay = {k: {l: dict(v) for l, v in d.items()} for k, d in (tb.get("lay") or {}).items()}
    ids = sorted(lay.get("lif") or {})
    for st, (layers, sm) in raw_geom(key).items():              # checkpoint 补算的 router 几何（同一步 .pt 有的话下面会覆盖）
        for name, vals in sm.items():
            dst = lay.setdefault(name, {})
            for l, v in zip(layers, vals):
                if v is not None and v == v:
                    dst.setdefault(l, {})[st] = v
    for ent in raw_router(key).values():
        for name, vals in (ent.get("sum") or {}).items():
            layers = ids if len(ids) == len(vals) else list(range(FIRST_MOE_LAYER, FIRST_MOE_LAYER + len(vals)))
            dst = lay.setdefault(name, {})
            for l, v in zip(layers, vals):
                dst.setdefault(l, {})[ent["step"]] = v
    if lay:
        out["rlayers"] = lay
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
    # MFU（用户 11-26："加多一个chart，在训练里，MFU"）：训练日志每 10 步一条的 throughput per GPU (TFLOP/s/GPU) ÷ PEAK_TFLOPS，写成 %。
    # 和每步耗时一样原样画，只去掉 >= 30 秒的行（重启后头一两条）；纵轴下沿取 1 分位（卡顿的低谷画到底被截掉）；标题上的数 = 最近 100 步的中位数
    mfu = _mfu(rows)
    mfu_xr = None if not mfu or mfu[0][0] <= 0.1 * mfu[-1][0] else (mfu[0][0], mfu[-1][0])
    series.append(("MFU (%)", mfu, 1, None))
    last = rows[-1][0] if len(rows) > 1 else max((pts[-1][0] for _, pts, _, _ in series if pts), default=0)
    stt = _state(key)
    rrec, rall, reff = stt.get("rrec") or [], stt.get("rall") or [], stt.get("reff") or []

    def rcol(i):
        return [(k, float(v[i])) for k, v in rrec if isinstance(v[i], (int, float)) and v[i] == v[i]]
    rm = {"max": (rcol(2), rall), "mean": (rcol(1), None), "under": (rcol(3), None), "zero": (rcol(4), None), "eff": (reff, reff),
          "bmean": (rcol(5), None), "bmax": (rcol(6), None)}
    return {"rows": rows, "series": series, "all_xr": {2: sec_xr, 3: gn_xr, 4: mfu_xr}, "last": last, "rm": rm, "heat": stt.get("rlayers") or {},
            "heads": {0: sh.get("lm100"), 1: sh.get("kd100"), 2: sec_head, 3: gn_head,              # CE / KD 标题上的数 = 最近 100 步的平均
                      4: statistics.median(v for _, v in mfu[-10:]) if mfu else None}}


def _mfu(rows):
    """[(step, MFU %)]：日志行的 throughput per GPU ÷ PEAK_TFLOPS；去掉每步 >= 30 秒的行（和每步耗时那张图一样）。"""
    return [(k, 100.0 * v["tf"] / PEAK_TFLOPS) for k, v in rows
            if isinstance(v.get("tf"), (int, float)) and v["tf"] == v["tf"] and isinstance(v.get("ms"), (int, float)) and v["ms"] < 30000]


def _win(d, lo, hi):
    """一个 run 在 (lo, hi] 这一段的四条曲线：用每 10 步一条的日志；这一段的日志已经没有了（原面板只留最近 30,000 步）或读不到，
    就退回 All 的那条（点更稀）。每步耗时和 All 一样只去掉 >= 30 秒的行。"""
    lat = [(k, v) for k, v in d["rows"] if lo < k <= hi]

    def col(f, scale=1.0):
        return [(k, v[f] * scale) for k, v in lat if isinstance(v.get(f), (int, float)) and v[f] == v[f]]
    cols = [col("lm"), col("kd"), [q for q in col("ms", 0.001) if q[1] < 30], col("gn"), _mfu(lat)]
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

    def chart(cid, pts, dec, top, xr, dots=None, count=False, cap=None, o_pts=None, o_dots=None, bot=None, rl=False):
        # 悬停小窗口里的名字：run 的短名；router 那一格有点的（MaxVio max）再分"日志里的 router"（线）和"全部 router"（点）
        a, b = (tx(" · 日志里的 router", " · log routers"), tx(" · 全部 router", " · all routers")) if rl and dots else ("", "")
        labs = (own_short + a, own_short + b, oth_short + a, oth_short + b)
        own = curve_svg(cid, pts, dec, top, xr, dots, count, cap, bot_pct=bot, labs=labs)
        if od is None:
            return own
        lo, hi = _xrange(pts, xr)
        o2, d2 = [q for q in (o_pts or []) if lo <= q[0] <= hi], [q for q in (o_dots or []) if lo <= q[0] <= hi]
        leg = f'<i class="k"></i>{esc(own_short)}<i class="k g"></i>{esc(oth_short)}'
        if len(o2) < 2 and not d2:       # 勾了也没有线可画（比如 461B 的最近几千步，59B 还没跑到）：写明原因，图还是那一份
            return (f'<div class="clg cmpv">{leg}{tx("：这一段步数没有数据", ": no data in this step range")}</div>' + own)
        return (f'<div class="clg cmpv">{leg}</div><div class="ownv">{own}</div><div class="cmpv">'
                + curve_svg(cid + "c", pts, dec, top, xr, dots, count, cap, o2, d2, oth_short, bot_pct=bot, labs=labs) + "</div>")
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
                    svg = chart(f"tc-{key}-r{mid}", line, dec, None, None, dots, count, cap, o_line, o_dots, rl=True) if len(line) > 1 else ""
                else:
                    wl, wd = [q for q in line if q[0] > r_end - n], ([q for q in dots if q[0] > r_end - n] if dots is not None else None)
                    svg = chart(f"tc-{key}-{view}-r{mid}", wl, dec, None, (max(0, r_end - n), r_end), wd, count, cap, o_line, o_dots, rl=True) if wl else ""
                body.append(f'<div class="rm" data-m="{mid}"{hid(mid)}>{svg}</div>')
            router_cells[view] = (f'<div class="card vcell zoomable" title="{tx("点击放大", "click to enlarge")}"><div class="vt">Router balance{heads}</div>'
                                  f'{tabs}{notes}{"".join(body)}</div>')
    for i, (name, pts, dec, top) in enumerate(series):
        if PUBLIC and name == "KD loss":                 # 公开版不出 KD loss 曲线（用户 12-17）
            continue
        hv = d["heads"].get(i) if d["heads"].get(i) is not None else (pts[-1][1] if pts else None)
        head = f' <b style="margin-left:4px">{hv:.{dec}f}</b>' if hv is not None else ""
        svgs = {"all": chart(f"tc-{key}-{i}", pts, dec, top, all_xr.get(i), o_pts=(od["series"][i][1] if od else None),
                             bot=0.01 if i == 4 else None) if len(pts) > 1 else ""}
        for vid, n, _ in LATEST_VIEWS:
            wp, xr = wins[vid]
            # 每步耗时的上沿：最近 1,000 步只有 100 个点，取 98 分位（最高的一两个尖峰画到顶）；点多的时候和 All 一样取 99 分位。MFU 的下沿同理（2 / 1 分位）
            ltop = (0.98 if n <= 1000 else 0.99) if i == 2 else top
            lbot = (0.02 if n <= 1000 else 0.01) if i == 4 else None
            svgs[vid] = chart(f"tc-{key}-{vid}-{i}", wp[i], dec, ltop, xr, o_pts=(owins[vid][i] if od else None), bot=lbot) if len(wp[i]) > 1 else ""
        # zoomable：点一下，页面脚本把这一格复制到一个盖在页面上的大窗口里（用户 11-23："点击可以出一个大window"）
        tip = (' title="' + tx(f"训练日志的 throughput per GPU（TFLOP/s/GPU）÷ {num(PEAK_TFLOPS)}（GB300 的 BF16 dense 峰值）",
                               f"throughput per GPU (TFLOP/s/GPU) of the training log ÷ {num(PEAK_TFLOPS)} (the GB300's BF16 dense peak)") + '"') if i == 4 else ""
        for view, svg in svgs.items():
            grids[view].append(f'<div class="card vcell zoomable" title="{tx("点击放大", "click to enlarge")}"><div class="vt"{tip}>{esc(name)}{head}</div>{svg}</div>')
    for view, cell in ({} if PUBLIC else router_cells).items():       # 公开版不出 Router balance（用户 12-17）
        grids[view].append(cell)
    # Router health 热力图：单独一张，占满一行（横向 160 多个 1,000 步、纵向 93 层，宽一点才看得清），排在 Router balance 后面；
    # 和别的图同样有 All / Latest 1000 / Latest 5000 三个视图，横轴的终点和别的图一致。卡片里一排页签（HEAT_TABS），每个页签左右两张图
    hd = d.get("heat") or {}
    htabs = [(tid, tx(zh, en), [p for p in panels if hd.get(HEAT_PANELS[p]["src"])]) for tid, zh, en, panels in HEAT_TABS]
    if not PUBLIC and any(ps for _, _, ps in htabs):         # 公开版不出路由健康（用户 12-17）
        hsrc = [hd[HEAT_PANELS[p]["src"]] for _, _, ps in htabs for p in ps]
        hm0 = HM_DEFAULT if any(tid == HM_DEFAULT and ps for tid, _, ps in htabs) else next(tid for tid, _, ps in htabs if ps)
        h_end = max([last] + [max(st) for lay in hsrc for st in lay.values() if st])
        hbtn = '<div class="tog rtabs">' + "".join(f'<button class="hmb{" on" if tid == hm0 else ""}" data-h="{tid}"{"" if ps else " disabled"}>{esc(lab)}</button>'
                                                   for tid, lab, ps in htabs) + "</div>"
        nlay = max(len(lay) for lay in hsrc)
        hnote = tx(f"每条线 = 一个 step 的各层读数（横轴 = 层，全部 {nlay} 层；最新的 step 在最前面），高度和颜色 = 读数；轻微平滑。可拖动旋转、悬停看原始读数",
                   f"Each line = one step's readings across the layers (x = layer, all {nlay} layers; newest step in front), height and colour = reading; lightly smoothed. Drag to rotate, hover for raw readings")
        for view, n in [("all", None)] + [(vid, n) for vid, n, _ in LATEST_VIEWS]:
            body = []
            for tid, _, ps in htabs:
                if tid in DIST:
                    if ps:
                        body.append(dist_html(hd, DIST[tid], tid, tid == hm0))
                    continue
                def group(gps):                                 # 一张图 + 选项按钮（12-01："把左右两张图，变成可以点的tab"：凡是有两张图的页签都是一张图 + 选项）
                    cells, opt = [], len(gps) > 1
                    for side, p in enumerate(gps):
                        sp = HEAT_PANELS[p]
                        svg = heat_svg(hd[sp["src"]], sp, None if n is None else h_end - n, n is not None, w=1360,
                                       mod=1000 if n is None else None, side=side)
                        oa = f' hopt" data-o="{p}"{"" if side == 0 else " hidden"}' if opt else '"'
                        cells.append(f'<div class="hp{oa}><div class="hpt"><b title="{esc(tx(sp["tzh"], sp["ten"]))}">{esc(tx(sp["zh"], sp["en"]))}</b>{heat_legend(sp, side)}</div>{svg}</div>')
                    obtn = ('<div class="tog rtabs">' + "".join(f'<button class="hob{" on" if i == 0 else ""}" data-o="{p}">{esc(tx(HEAT_PANELS[p]["zh"], HEAT_PANELS[p]["en"]))}</button>'
                                                               for i, p in enumerate(gps)) + '</div>') if opt else ""
                    return obtn + "".join(cells)
                if tid in ZSUB:                                 # 子页签（12-14：死神经元 / 弱神经元），每个子页签自己一排选项
                    subs = [(z, tx(zh, en), [p for p in sps if p in ps]) for z, zh, en, sps in ZSUB[tid]]
                    subs = [x for x in subs if x[2]]
                    if not subs:
                        continue
                    zbtn = '<div class="tog rtabs">' + "".join(f'<button class="hzb{" on" if i == 0 else ""}" data-z="{z}">{esc(lab)}</button>'
                                                               for i, (z, lab, _) in enumerate(subs)) + '</div>'
                    inner = zbtn + "".join(f'<div class="hzs" data-z="{z}"{"" if i == 0 else " hidden"}>{group(gps)}</div>' for i, (z, _, gps) in enumerate(subs))
                elif ps:
                    inner = group(ps)
                else:
                    continue
                body.append(f'<div class="hm" data-h="{tid}"{"" if tid == hm0 else " hidden"}><div class="rnote">{hnote}</div>{inner}</div>')
            # 不能点击放大（用户 12-01："router healter click放大的功能取消吧，直接front page就能转"）：页面上的图直接拖动旋转、悬停看数
            grids[view].append(f'<div class="card vcell wide rhcard"><div class="vt">{tx("路由健康", "Router health")}</div>'
                               f'{hbtn}{"".join(body)}</div>')
    # data-n = 这个视图的按钮名：放大窗口里的切换按钮照这个写
    # 训练 | 路由健康 两个页签（用户 12-01："算了路由健康，变成一个tab"）：同一组视图按钮，"训练"只显示训练曲线，"路由健康"只显示 rhcard
    sect = "" if PUBLIC else ('<div class="tog sect">' + "".join(f'<button class="sw" data-k="sec" data-x="{k}">{lab}</button>'      # 公开版没有路由健康：这排页签也不出（用户 12-17）
                                                          for k, lab in (("train", tx("训练", "Training")), ("rh", tx("路由健康", "Router health")))) + '</div>')
    return ('<div class="tcwrap">' + sect +
            '<div class="tog">' + "".join(f'<button class="sw" data-k="tc" data-x="{v}">{lab}</button>' for v, lab in names) + '</div>'
            + "".join(f'<div class="vgrid two boxes tcgrid" data-x="{v}" data-n="{lab}"{"" if v == TC_DEFAULT else " hidden"}>{"".join(grids[v])}</div>' for v, lab in names)
            + '</div>')


# 训练已经结束的 run（用户 12-25："我们461B其实训练已经结束了，你把 状态改成 green checkmark, 训练结束"）：日志最后一条是 745,050 步
# （每 10 步记一次，计划 745,058），按步数判断会落到"没有 job 在跑"的 ✕。
FINISHED_RUNS = {"461b"}


def run_state(sh, key=None):
    """(good / warn / bad, 一句话状态)。"""
    it = sh["it"]
    if key in FINISHED_RUNS:
        return "good", tx("训练结束", "Training finished")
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
    state, words = run_state(sh, key)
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
    if sh.get("kd100") is not None and not PUBLIC:      # 公开版不出 KD loss（用户 12-17）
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


# overall_tsqw 的外推（用户 11-25："一个问题是，我们现在训练的 overall_tsqw外推，大概训练完到多少, phase1 phase2"，随后 "你把这个外推的点
# 画在 overall_tsqw (就这个有外推就行了)"、"就画个空心圆"、"算了挂最右"）：val_loss 主图在指标是 overall_tsqw、视图是 val_loss 时，在图的
# 最右边画两个空心圆 = Phase 1 结束（step 448,000）和训练结束（step 745,058）时的外推值，数和范围只在悬停里。别的指标、bpb 视图、小图都没有。
# 只画圆：不加图例、不加文字（用户要的就是一个空心圆）。公开版没有（forecast() 里挡掉）。
# Phase 1 结束那个圆的线条淡一些（文字色掺一半底色），训练结束那个用文字色：两个圆一样的话分不出哪个是哪个
# （用户 11-25："而且phase1的哪个稍微暗一点，不然分辨不出来"）。
# 这是 11-25 01:2x 算的一组固定的数，不随新的测试点自动更新（要重算：reports_xx/prod_forecast_fit.py，改完数再换这里）。算法：
#   loss(step) = 终值 + A × τ^(−b) + c × 当前学习率，τ = 学习率从 0 到这一步的累积；学习率从峰值线性降到 1 %，所以最后一项逐渐消失。
#   59B：第一次 59B（同一个模型，97,330 步跑完全程）的 17 个点和新 59B 的 9 个点一起拟合（rms 0.003，新 59B 的 9 个点最大误差 0.004）；
#        结束值的范围 = Phase 2 不跳 … 和第一次 59B 一样跳 +0.02（它换 Phase 2 数据时 val_loss 当场高了 0.014），圆画在中间。
#   461B：没有跑完全程的同款，c 借 59B 的（按单位学习率），范围 = c 取 0.5 到 1.5 倍；上限是学习率下降完全不带来收益（c = 0）。
# run 的页签 key -> 窗口 -> [(step, 画的值, 范围)]
FORECAST = {"461b": {"32k": [(448000, 1.150, "1.13–1.19"), (745058, 1.115, "1.08–1.19")],
                     "8k": [(448000, 1.174, "1.15–1.22"), (745058, 1.138, "1.10–1.22")]},
            "59b": {"32k": [(448000, 1.242, "1.23–1.24"), (745058, 1.204, "1.19–1.21")],
                    "8k": [(448000, 1.267, "1.25–1.27"), (745058, 1.228, "1.22–1.24")]}}
FORECAST_TXT = {"zh": ("外推（11-25 算的）：Phase 1 结束，step {s}，约 {v}（范围 {r}）", "外推（11-25 算的）：训练结束，step {s}，约 {v}（范围 {r}）"),
                "en": ("Extrapolated (computed 11-25): end of phase 1, step {s}, about {v} (range {r})",
                       "Extrapolated (computed 11-25): end of training, step {s}, about {v} (range {r})")}


FORECAST_FILE = os.path.join(HERE, "prod_forecast.json")     # 12-02 起：prod_forecast_fit_all.py 写的，每张图都有（用户："外推全部都做，子集也要做"）
FORECAST_TXT2 = {"zh": ("外推（{d} 算的）：Phase 1 结束，step {s}，约 {v}（范围 {lo}–{hi}）", "外推（{d} 算的）：训练结束，step {s}，约 {v}（范围 {lo}–{hi}）"),
                 "en": ("Extrapolated (computed {d}): end of phase 1, step {s}, about {v} (range {lo}–{hi})",
                        "Extrapolated (computed {d}): end of training, step {s}, about {v} (range {lo}–{hi})")}


def forecast(key):
    """这个 run 的外推点给页面：{视图 loss / bpb: {指标: {窗口: [[值, 悬停文字, 是不是 Phase 1 结束那个（1 / 0）]]}}}，没有就是 None。
    12-02 起读 prod_forecast.json（全部图，prod_forecast_fit_all.py 算的，不会自己重算）；读不到时退回 11-25 那组（只有 overall_tsqw 的 val_loss）。"""
    if PUBLIC:                  # 公开版不放：粗略外推，用户没说要给外面的人看
        return None
    if key in FINISHED_RUNS:    # 训练已结束的 run 不放外推（用户 12-25："外推直接拿下来吧"；461B 最终值比 12-10 的外推高约 0.019，超出范围）
        return None
    try:
        d = json.load(open(FORECAST_FILE))
        run = (d.get("forecast") or {}).get(key) or {}
        day = str(d.get("computed") or "")[5:]
        out = {}
        for sec, ms in run.items():
            for m, ws in ms.items():
                for w, rows in ws.items():
                    out.setdefault(sec, {}).setdefault(m, {})[w] = [
                        [v, FORECAST_TXT2[LANG][0 if st == PHASE1 else 1].format(d=day, s=f"{st:,}", v=f"{v:.3f}", lo=f"{lo:.3f}", hi=f"{hi:.3f}"),
                         1 if st == PHASE1 else 0] for st, v, lo, hi in rows]
        if out:
            return out
    except (OSError, ValueError, TypeError, KeyError):
        pass
    fc = FORECAST.get(key)
    if not fc:
        return None
    return {"loss": {"00_overall_tsqw": {w: [[v, FORECAST_TXT[LANG][0 if st == PHASE1 else 1].format(s=f"{st:,}", v=f"{v + 1e-9:.2f}", r=r), 1 if st == PHASE1 else 0]
                                             for st, v, r in rows] for w, rows in fc.items()}}}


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
            if isinstance(var, tuple):      # PAGE_BASE 直接给两种模式的颜色
                return var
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
        # 只在这个页面上有的 baseline（报告的名单 P.REFS 里没有）：和 downstream 测试用同一份 prod_downstream_charts.PAGE_BASE，名字、颜色、
        # 排的位置都一样，默认不勾。Qwen3-235B：用户 11-25 "另外qwen3-235B的分数，我们要作为baseline +到里面"，先加进了 downstream，随后
        # "qwen3-235B分数没有进入val loss"；同一天又要把 5 个 235B 版本都放进来（"放进去"；后两句是对 Downstream测试 说的）。
        # 报告"59B val loss"页签不放 235B 是用户 11-17 对那个页签定的，那边不动。
        # id 用新的号、不重排已有的：浏览器里记着的勾选是按 id 存的，中间插一条不能让别人的勾错位。
        import prod_downstream_charts as _pdc
        _at = {}                # 排在哪个 code 后面 -> PAGE_BASE 的下一条放哪儿（它们之间保持名单里的顺序）
        for ch, name, col, after in _pdc.PAGE_BASE:
            if any(r["code"] == ch for r in refs):
                continue
            v = {}
            for wk, suf in (("8k", ""), ("32k", "_W32K")):
                m = R.get((ch + suf, "ref"))
                if m:
                    v[wk] = {sec: {k: m[k][sec] for k, _ in ISO_ALL if k in m and isinstance(m[k].get(sec), (int, float))} for sec in ("loss", "bpb")}
            if not v:
                continue
            light, dark = colour(col)
            at = _at.get(after)
            if at is None:
                at = next((i + 1 for i, r in enumerate(refs) if r["code"] == after), len(refs))
            _at[after] = at + 1
            refs.insert(at, {"id": max([r["id"] for r in refs] or [-1]) + 1, "code": ch, "name": {"zh": name, "en": name},
                             "size": G.REF_SIZE.get(ch) or G.DOWN_SIZE.get(ch, ""), "vocab": G.REF_VOCAB.get(ch) or P.VOCAB_OWN.get(ch),
                             "light": light, "dark": dark, "on": False,
                             # 自己的 tokenizer：P.OWN_TOK 里有的，或者词表不是 Qwen3 那个（12-02：Mimi M VL = Nemotron-3.5-Super，131,072）
                             "own": ch in P.OWN_TOK or (G.REF_VOCAB.get(ch) or P.VOCAB) != P.VOCAB, "v": v})
        # 导出文件里才有的 baseline（prod_downstream_charts.EXPORT_BASE，12-02：Momo M = Nemotron-4-Super 423B pretrain）：iso-doc 也取导出文件的
        # （用户 12-02 "Momo M iso-doc你好好找找"：统一测试会话测过，作业 131421 / 131723；报告的结果目录里没有）。导出文件里 Mimi S 的数和报告的逐位相同
        _refs_ex = (ex.get("references") or {})
        for ename, ch, name, col, after in _pdc.EXPORT_BASE:
            rec = _refs_ex.get(ename) or {}
            win = (rec.get("iso_doc") or {}).get("windows") or {}
            v = {wk: {"loss": {k: x for k, x in (w.get("metrics") or {}).items() if isinstance(x, (int, float))},
                      "bpb": {k: x for k, x in (w.get("metrics_bpb") or {}).items() if isinstance(x, (int, float))}}
                 for wk, w in win.items() if wk in ("8k", "32k")}
            if not v or any(r["code"] == ch for r in refs):
                continue
            light, dark = colour(col)
            at = _at.get(after)
            if at is None:
                at = next((i + 1 for i, r in enumerate(refs) if r["code"] == after), len(refs))
            _at[after] = at + 1
            vocab = rec.get("vocab_size")
            refs.insert(at, {"id": max([r["id"] for r in refs] or [-1]) + 1, "code": ch, "name": {"zh": name, "en": name},
                             "size": rec.get("model_size") or "", "vocab": vocab, "light": light, "dark": dark, "on": False,
                             "own": bool(rec.get("own_tokenizer")) or (vocab or P.VOCAB) != P.VOCAB, "v": v})
    except Exception as e:      # 报告的模块读不了：只剩导出文件里的 Base 一条
        print(f"{time.strftime('%F %T')} baseline 读不了（{type(e).__name__}: {e}），只用导出文件里的 {ISO_BASE[1]}", file=sys.stderr, flush=True)
        refs = []
    if not refs:
        win = (((ex.get("references") or {}).get(ISO_BASE[0]) or {}).get("iso_doc") or {}).get("windows") or {}
        v = {wk: {"loss": w.get("metrics") or {}, "bpb": w.get("metrics_bpb") or {}} for wk, w in win.items()}
        if v:
            refs = [{"id": 0, "code": ISO_BASE[2], "name": {"zh": ISO_BASE[1], "en": ISO_BASE[1]}, "size": "30B-A3B", "vocab": 151936, "light": "#898781", "dark": "#898781",
                     "on": True, "own": False, "v": v}]
    # MiMo-V2.5-Pro-Base 排在 Qwen3-VL 下面、Qwen3.5 上面（用户 12-17）；只挪位置，id 不变（浏览器记着的勾选按 id 存）
    _ti = next((i for i, r in enumerate(refs) if r["code"] == "MIMO_V25_PRO_BASE"), None)
    if _ti is not None and any(r["code"] == "QWEN35_397B_A17B" for r in refs):
        _t = refs.pop(_ti)
        refs.insert(next(i for i, r in enumerate(refs) if r["code"] == "QWEN35_397B_A17B"), _t)
    _BASE.update(t=time.time(), refs=refs)
    return refs


# 测试 job 的实时状态（11-23：导出文件里 5 个 461B 下游 job 写着 "stopped: Error … exit=143"，其实是被抢占后 Slurm 自动重新排队了；
# 那句是被抢占那次尝试在日志里留下的最后一行）。所以 job 还在 Slurm 队列里时，页面按 Slurm 的状态显示（排队 / 在跑），导出文件的原文放在悬停里。
# Code BPB 2026-07（用户 12-25「Code BPB 2026-10 / 2026-07 这个分数放在 新指标里面」）：导出文件给 461B 和参考模型的 iso_doc 窗口带 code_bpb，
# 59B 没有；这里从同一个 iso 结果文件的 uncheatable 套件两个 split 现算，公式和 export_summary.py 的 code_bpb 一样
# （loss × tokens / (bytes × ln 2)，bytes = 导出文件 code_bpb.bytes），对 461B step 400,000 / 745,058 两个窗口核过，差 ≤ 1e-6。
CODE_BPB_BYTES = {"cpp": 4072286, "python": 4951373}


def code_bpb_2607(jd):
    sp = (((jd.get("suites") or {}).get("uncheatable_decon_qwen3") or {}).get("splits")) or {}
    out = {}
    for k, b in CODE_BPB_BYTES.items():
        v = sp.get(f"2026_07_github_{k}") or {}
        if not isinstance(v.get("loss"), (int, float)) or not isinstance(v.get("tokens"), int) or v["tokens"] <= 0:
            return None
        out[k] = round(v["loss"] * v["tokens"] / (b * math.log(2)), 6)
    out["mean"] = round((out["cpp"] + out["python"]) / 2, 6)
    return out


# Code BPB 2026-10 of the 59B v2（用户 12-25 方案 A：每 20,000 步一个）：runs/ladder_doc_eval/sbatch/v2_unch.sh 的作业，收集脚本
# _v2/unch/collect_unch_59v2.py（Runlong unch/collect_unch.py 的副本）写 _v2/unch/out/UNCH2610_59BV2_it<N>.json，同 461B 的格式。
UNCH59 = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_doc_isolate/_v2/unch"
_UNCH59_T = [0.0]


def unch_59(st):
    if time.time() - _UNCH59_T[0] > 300:
        _UNCH59_T[0] = time.time()
        try:
            subprocess.run([sys.executable, "-I", f"{UNCH59}/collect_unch_59v2.py"], capture_output=True, timeout=300)
        except Exception as e:
            print(f"{time.strftime('%F %T')} 59B 2026-10 收集失败（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)
    try:
        return json.load(open(f"{UNCH59}/out/UNCH2610_59BV2_it{st}.json")).get("windows")
    except (OSError, ValueError, AttributeError):
        return None


# 测试汇总文件（evals_export.json）之外的 iso-doc 结果（用户 11-23："iso doc测试5000 10000不是有分了吗"）：Doc-isolate测试 会话给新 59B
# 每 5,000 步测一次，job 记在 <目录>/jobs.tsv，结果是 <目录>/out/<前缀>[_W32K]_it<N>.json（8K 没有后缀，32K 是 _W32K；
# metrics = {指标: {"loss", "ppl", "bpb"}}）。读进来并成汇总文件里 checkpoint 的样子，页面其余部分不用区分来源。
EXTRA_ISO = {"59B_v2": ("/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_doc_isolate/_v2",
                        "ULTRA59B_MUONH_KD_QBK3_V2")}


# 59B v2 的 GAOKAO（用户 11-24 15:0x："我们现在有GaoKao bench的分数了，你是不是要更新prod_progress"）：导出文件只给 461B 并 GAOKAO 的行
# （export_summary.py 里 `if key == "461B"`）。59B v2 的 GAOKAO 是另一组单独的 job（tmp/nemo6_ladder/tools/submit_gaokao_59v2.sh，
# Downstream测试 会话 11-24 写的；job 记在 gaokao_59v2_jobs.tsv，结果在 _runs/GAOKAO_<run>_iter<7 位>），这里直接读原始结果并进去：
# run 在导出文件里的名字 -> (结果根目录, 结果目录名的格式, job 清单)。算法和导出文件一样（对 461B step 48,000 核过，7 个分数和两个比例逐项相同）：
# 分数 = results_*.json 里的值 × 100；没读出答案的比例 = 100 −"answered,official-extract"；空回答比例来自 gen_health.json；
# validity 一栏照导出文件的算法填（空回答 ≥ 20 % 或没读出答案 ≥ 20 % 是 invalid，≥ 5 % / ≥ 10 % 是 flag），但页面从 11-25 起不看它：算出来的
# 分数全部显示，两个比例只做成分数旁的 * 和悬停文字（prod_downstream_charts 的 SHOW ALL，用户 11-25："分数就是分数，显示要显示，结果是不是代表
# 模型，由我决定"）。导出文件以后自己并了（任务行已经在）就不再动。
_UX = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx"
# 主观题（用户 11-25 对 Downstream测试："59B 补上主观题"、"随后并入自动测试里"；在这里问 "GAOKAO-Bench 主观题 有补充吗"）是又一组单独的 job
# （tools/submit_gaokao_subj_59v2.sh，清单 gaokao_subj_59v2_jobs.tsv，结果 _runs/GAOKAOSUBJ_<run>_iter<7 位>）。算法照导出文件的
# gaokao_subj_rows（对 461B 的 15 个 checkpoint 核过，三个分数和比例逐项相同）：空回答比例 = 没读出答案的比例 = 100 −"answered,judge"。
# run -> (结果根目录, [(checkpoint 上的键 = pdc.JOB_TASKS 的键, 结果目录名的格式, job 清单, 清单里的类别, 作业名), …])
EXTRA_GAOKAO = {"59B_v2": (f"{_UX}/runs/cosmos_eval_downstream/_runs",
                           [("gaokao", "GAOKAO_ULTRA59B_MUONH_KD_QBK3_V2_iter{:07d}", f"{_UX}/tmp/nemo6_ladder/gaokao_59v2_jobs.tsv", "gaokao", "eval59v2_gk"),
                            ("gaokao_subjective", "GAOKAOSUBJ_ULTRA59B_MUONH_KD_QBK3_V2_iter{:07d}", f"{_UX}/tmp/nemo6_ladder/gaokao_subj_59v2_jobs.tsv",
                             "gaokao_subj", "eval59v2_gs")])}
# GAOKAO 客观题的 careful 读法（12-04 起导出文件的主分数）：59B 和 Mimi S 的结果里没有（59B 的 harness 树不写；导出文件不给它们重读）。
# 用户 12-10 "按第一个方案，careful 交给 AIME chat 补算"：那边用存下的答案在 CPU 上重读，每个结果目录写一个
# <GK_CAREFUL>/<结果目录名>.json = {"reader_commit", "tasks": {任务: {"score_rate,careful": 0-1, "answered,careful": 0-1}}}；
# 页面读结果时把它补进去（gaokao_raw_rows；结果文件自己有这个指标时用结果文件的）。交接说明：tmp/nemo6_ladder/handoff_gaokao_careful_1210.md
GK_CAREFUL = f"{_UX}/runs/cosmos_eval_downstream/_gaokao_careful"
_GK_LOGS = f"{_UX}/runs/cosmos_eval_downstream/_slurm"            # 这些 job 的日志：<作业名>_<job>.log
_GK_CHAIN = {}                                                   # (作业名, job) -> (日志的修改时间, 它自己再提交的那一份)
_GK_ALT = ("eval59v2_ds", "eval59v2_gk", "eval59v2_gs")           # 合并 job 的日志可能用的作业名（见 newest_copy）
_GK_ROWS = {}                                                    # 结果目录 -> (文件和修改时间, 任务行)
_GK_QUEUE = {"t": 0.0, "ids": None, "v": None}


def gaokao_raw_rows(root, name, tasks):
    """一个 GAOKAO 结果目录（root/name）的任务行，样子和导出文件 downstream.tasks 里的一样；tasks = {任务: [指标, …]}（第一个是主指标）。
    只有出了结果的任务才有行；文件没变时用上次读的。"""
    d = f"{root}/{name}"
    files = sorted(glob.glob(f"{d}/{name}/results_*.json"), key=os.path.getmtime)
    gh_p = f"{d}/gen_health.json"
    ov_p = f"{GK_CAREFUL}/{name}.json"
    sig = tuple((f, os.path.getmtime(f)) for f in files + [p for p in (gh_p, ov_p) if os.path.exists(p)])
    if _GK_ROWS.get(d, (None, None))[0] == sig:
        return _GK_ROWS[d][1]
    best, gh = {}, {}
    for f in files:                                              # 后写的文件盖掉先写的（一个任务一个文件；重跑时新的在后）
        best.update((json.load(open(f)) or {}).get("results") or {})
    if os.path.exists(ov_p):                                     # careful 读法（GK_CAREFUL）：结果文件里没有的指标补进去，有的不动
        for alias, ms in ((json.load(open(ov_p)) or {}).get("tasks") or {}).items():
            if isinstance(best.get(alias), dict) and isinstance(ms, dict):
                for m, v in ms.items():
                    if isinstance(v, (int, float)) and m not in best[alias]:
                        best[alias][m] = v
    if os.path.exists(gh_p):
        gh = json.load(open(gh_p)) or {}
    rows = []
    for alias, ms in tasks.items():
        r = best.get(alias)
        rm = {f"{alias}:{m}": 100.0 * r[m] for m in ms if isinstance(r, dict) and isinstance(r.get(m), (int, float))}
        if not rm:
            continue
        a, aj, e = r.get("answered,official-extract"), r.get("answered,judge"), (gh.get(alias) or {}).get("empty")
        if isinstance(aj, (int, float)) and not isinstance(a, (int, float)):
            # 主观题：空回答不送裁判、记 0 分；导出文件把 100 − answered,judge 同时当空回答比例和没读出答案的比例
            empty = na = round(100 * (1 - aj), 2)
        else:
            na = round(100 * (1 - a), 2) if isinstance(a, (int, float)) else None
            empty = 100.0 * e if isinstance(e, (int, float)) else 0.0
        rows.append({"task": alias, "group": "aggregate", "metric": ms[0], "value": rm.get(f"{alias}:{ms[0]}"), "report_metrics": rm,
                     "empty": empty, "no_answer": na, "responses": (gh.get(alias) or {}).get("responses"),
                     "validity": "invalid" if (empty >= 20 or (na or 0) >= 20) else "flag" if (empty >= 5 or (na or 0) >= 10) else "ok",
                     "from_run": name, "from_dir": root, "source": "raw run directory, read by the page"})
    _GK_ROWS[d] = (sig, rows)
    return rows


def _queue_states(ids):
    """{job id: Slurm 的状态} of the given jobs that are still in the queue，一次只读的 squeue，缓存 60 秒；squeue 没答复时是 None。"""
    ids = sorted(str(i) for i in ids)
    if _GK_QUEUE["ids"] == ids and time.time() - _GK_QUEUE["t"] < 60:
        return _GK_QUEUE["v"]
    v = {}
    if ids:
        try:
            out = subprocess.run(["squeue", "-h", "-j", ",".join(ids), "-o", "%i|%T"], capture_output=True, text=True, timeout=15)
            v = dict(l.strip().split("|")[:2] for l in out.stdout.splitlines() if "|" in l) if out.returncode == 0 else None
        except (OSError, subprocess.SubprocessError):
            v = None
    _GK_QUEUE.update(t=time.time(), ids=ids, v=v)
    return v


def newest_copy(jn, job):
    """job 清单里的 job 撞上连不到 Lustre 的节点时不跑，自己再提交一份（日志末尾 "=== resubmitted as job N"），那一份不在清单里
    （11-25：35,000 步的 GAOKAO 连着换了 5 次）。顺着日志找到最新的一份；没有日志或没再提交时就是它自己。"""
    job = str(job)
    for _ in range(12):
        # 11-25 起一个 checkpoint 的 36 项 + GAOKAO 客观题 + 主观题是同一个 job（一次加载模型，tools/submit_all_59v2.sh），
        # 日志按 job 里第一组任务的名字起（eval59v2_ds_<job>.log），所以这里几个名字都试
        p = next((q for q in (f"{_GK_LOGS}/{n}_{job}.log" for n in dict.fromkeys((jn,) + _GK_ALT)) if os.path.exists(q)), None)
        if not p:
            break
        try:
            mt = os.path.getmtime(p)
            hit = _GK_CHAIN.get((jn, job))
            if not hit or hit[0] != mt:
                with open(p, "rb") as f:
                    f.seek(max(0, os.path.getsize(p) - 4000))
                    m = re.findall(r"resubmitted as job (\d+)", f.read().decode("utf-8", "replace"))
                hit = _GK_CHAIN[(jn, job)] = (mt, m[-1] if m else None)
        except OSError:
            break
        if not hit[1] or hit[1] == job:
            break
        job = hit[1]
    return job


def add_gaokao(ex):
    """把 EXTRA_GAOKAO 里的 GAOKAO 结果并进 ex：checkpoint 的 downstream.tasks 后面加任务行，checkpoint 上加 "gaokao" / "gaokao_subjective" =
    {"job", "submissions", "run", "state"}（和导出文件给 461B 的一样；state：done / running / queued / stopped without a result /
    submitted = 读不到队列）。job = 清单里最新的那个，它自己又提交过的话是最新的那一份（newest_copy）。"""
    try:
        import prod_downstream_charts as pdc
        metrics = {e["alias"]: e["metrics"] for e in pdc.extra_tasks(ex)}
    except Exception as e:
        print(f"{time.strftime('%F %T')} GAOKAO 原始结果没并进来（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)
        return
    todo = []                                                    # (checkpoints, 根目录, 键, 目录名格式, {任务: 指标}, {step: (job, 次数)}, {step: 跑完没有})
    for xkey, (root, packs) in EXTRA_GAOKAO.items():
        run = (ex.get("runs") or {}).get(xkey)
        if not isinstance(run, dict):
            continue
        for ckey, pat, tsv, kind, jn in packs:
            tasks = {a: metrics[a] for a in pdc.JOB_TASKS.get(ckey, ()) if a in metrics}
            if not tasks:
                continue
            jobs = {}                                            # step -> (最新的 job, 提交过几次)
            try:
                for line in open(tsv, errors="replace"):
                    f = line.rstrip("\n").split("\t")
                    m = re.match(r"iter (\d+)$", f[3]) if len(f) > 3 else None
                    if m and f[1].isdigit() and f[2] == kind:
                        jobs[int(m.group(1))] = (f[1], jobs.get(int(m.group(1)), (None, 0))[1] + 1)
            except OSError:
                pass
            done = {st: os.path.exists(f"{root}/{pat.format(st)}/gen_health.json") for st in jobs}
            jobs = {st: (j if done[st] else newest_copy(jn, j), n) for st, (j, n) in jobs.items()}
            todo.append((run.get("checkpoints") or {}, root, ckey, pat, tasks, jobs, done))
    queue = _queue_states([j for _, _, _, _, _, jobs, done in todo for st, (j, _) in jobs.items() if not done[st]])    # 两个包一次 squeue
    for cks, root, ckey, pat, tasks, jobs, done in todo:
        for st_s, c in cks.items():
            if not str(st_s).isdigit() or not isinstance(c, dict):
                continue
            st, name = int(st_s), pat.format(int(st_s))
            ds = c.get("downstream")
            if isinstance(ds, dict) and not any(t.get("task") in tasks for t in ds.get("tasks") or []):
                try:
                    rows = gaokao_raw_rows(root, name, tasks)
                except (OSError, ValueError, TypeError, AttributeError) as e:
                    print(f"{time.strftime('%F %T')} {name} 的 GAOKAO 结果读不了（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)
                    rows = []
                if rows:
                    ds["tasks"] = list(ds.get("tasks") or []) + rows
            if st in jobs and not c.get(ckey):
                q = None if queue is None else queue.get(jobs[st][0])
                c[ckey] = {"job": int(jobs[st][0]), "submissions": jobs[st][1], "run": name,
                           "state": "done" if done[st] else "submitted" if queue is None else
                                    "running" if q in ("RUNNING", "COMPLETING", "CONFIGURING") else "queued" if q else "stopped without a result"}


def load_export():
    """evals_export.json，再并上 EXTRA_ISO 里的 iso-doc 结果：汇总文件里已经有 iso_doc 的 checkpoint 不动；没有的补上（新的 step 新建一条）；
    最后并上 EXTRA_GAOKAO 里的 GAOKAO 结果（add_gaokao）。"""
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
                # 12-26 fix (user "看板上怎么一个分都没有"): the export already has iso_doc for every 59B step, so the Code BPB keys
                # (code_bpb = 2026-07 from our own iso output, unch2610 = 2026-10) are added to its windows here instead of being skipped
                ew = c["iso_doc"].get("windows") or {}
                for w, suf in (("8k", ""), ("32k", "_W32K")):
                    if not isinstance(ew.get(w), dict):
                        continue
                    if "code_bpb" not in ew[w]:
                        try:
                            cb = code_bpb_2607(json.load(open(f"{d}/out/{prefix}{suf}_it{st}.json")))
                        except (OSError, ValueError, AttributeError):
                            cb = None
                        if cb:
                            ew[w]["code_bpb"] = cb
                    uw = (unch_59(st) or {}).get(w)
                    if uw and "unch2610" not in ew[w]:
                        ew[w]["unch2610"] = {"cats": uw.get("cats"), "all": uw.get("all"), "code_mean": uw.get("code_mean")}
                continue
            wins = {}
            for w, suf in (("8k", ""), ("32k", "_W32K")):
                try:
                    jd = json.load(open(f"{d}/out/{prefix}{suf}_it{st}.json"))
                    m = jd.get("metrics") or {}
                except (OSError, ValueError, AttributeError):
                    continue
                wins[w] = {"metrics": {k: v["loss"] for k, v in m.items() if isinstance(v, dict) and isinstance(v.get("loss"), (int, float))},
                           "metrics_bpb": {k: v["bpb"] for k, v in m.items() if isinstance(v, dict) and isinstance(v.get("bpb"), (int, float))}}
                cb = code_bpb_2607(jd)
                if cb:
                    wins[w]["code_bpb"] = cb
                uw = (unch_59(st) or {}).get(w)
                if uw:
                    wins[w]["unch2610"] = {"cats": uw.get("cats"), "all": uw.get("all"), "code_mean": uw.get("code_mean")}
            c["iso_doc"] = {"state": "done" if len(wins) == 2 else "submitted", "job": jobs.get(st), "windows": wins}
    # 12-26（用户 "59B · step 370,000 … 停了 0 / 76 / 跑起来"）：导出文件更新慢，重提的 downstream 作业（submit_all_59v2.sh 记在
    # tmp/eval461/jobs_59v2.tsv）还没进导出文件时，页面按旧作业的 sacct 写"停了"。这里取每一步最新的 downstream 作业号（比导出文件的新才换）。
    try:
        newest = {}
        for line in open("/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/tmp/eval461/jobs_59v2.tsv", errors="replace"):
            f = line.rstrip("\n").split("\t")
            m = re.match(r"iter (\d+)$", f[3]) if len(f) > 3 else None
            if m and f[2] == "downstream" and f[1].isdigit():
                newest[m.group(1)] = max(int(f[1]), newest.get(m.group(1), 0))
        for st, c in (((ex.get("runs") or {}).get("59B_v2") or {}).get("checkpoints") or {}).items():
            ds = c.get("downstream")
            if isinstance(ds, dict) and str(ds.get("job") or "").isdigit() and newest.get(str(st), 0) > int(ds["job"]):
                ds["job"] = str(newest[str(st)])
                if not str(ds.get("state") or "").startswith("done"):
                    ds["state"] = "queued or starting (no task finished)"
    except (OSError, ValueError, IndexError):
        pass
    add_disk_refs(ex)
    add_ref_gaokao_disk(ex)
    add_gaokao(ex)
    add_z0_disk(ex)
    add_ap_disk(ex)
    for xkey, sts in HIDE_CKPTS.items():                  # 页面整个不显示这几步（分数、进度行都不出；导出文件不动）
        run = (ex.get("runs") or {}).get(xkey)
        if isinstance(run, dict):
            for st in sts:
                (run.get("checkpoints") or {}).pop(str(st), None)
            if isinstance(run.get("planned_steps"), list):
                run["planned_steps"] = [x for x in run["planned_steps"] if str(x) not in {str(t) for t in sts}]
    return ex


# 用户 12-10："59B · step 8,000 / 59B · step 14,000 这个分数就不显示了吧"（导出文件里这两步有 iso / doc / downstream，不在每 5,000 步的测试里）
HIDE_CKPTS = {"59B_v2": (8000, 14000)}


# 参考模型的 GAOKAO：结果在盘上、导出文件没并进来的（12-10 用户 "mimi momo 是不是都测试了，或者别人测试过，分数要放在report里"：Mimi S 的 GAOKAO
# 客观题 + 主观题 12-03 跑完（job 132234 / 132398，统一测试 会话提交的），导出文件里的 Mimi S 只有 36 项 + zero-shot AIME）。
# 导出文件里的参考模型名 -> 结果目录名（不带 GAOKAO_ / GAOKAOSUBJ_ 前缀）。导出文件以后自己并了（任务行已经在）就不再动。算法同 59B（gaokao_raw_rows）。
REF_GAOKAO_DISK = {"Mimi S": "NEMOTRON35_LIGHTNING_30B_A3B_BASE",
                   "Inkling 2 Mini Base": "INKLING2_MINI_BASE",
                   "HY4_BASE": "HY4_BASE", "HY4_FLASH_BASE": "HY4_FLASH_BASE",
                   "NEMOTRON4_SUPER_MID_1M_ITER2000": "NEMOTRON4_SUPER_MID_1M_ITER2000", "NEMOTRON4_SUPER_SFT_V11_STEP50000": "NEMOTRON4_SUPER_SFT_V11_STEP50000",
                   "NEMOTRON4_SUPER_VISION_RL_V18DSS_STEP50": "NEMOTRON4_SUPER_VISION_RL_V18DSS_STEP50", "GLM54": "GLM54"}   # 12-26 Momo post-pretraining + GLM-5.4     # 12-25 用户 "把 Hy4-base 和 Hy4-flash-base 都加上"       # 12-11 用户 "好了把分数加到页面上"（prod_downstream_charts.DISK_REFS）


def add_disk_refs(ex):
    """导出文件里没有的参考模型（prod_downstream_charts.DISK_REFS，盘上读的）并进 ex["references"]；导出文件自己有的不动。"""
    try:
        import prod_downstream_charts as pdc
        ex["references"] = pdc.merge_disk_refs(ex.get("references") or {})     # 12-25: also fills a record without downstream (HY4_FLASH_BASE)
    except Exception as e:
        print(f"{time.strftime('%F %T')} 盘上的参考模型没并进来（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)


def add_ref_gaokao_disk(ex):
    try:
        import prod_downstream_charts as pdc
        metrics = {e["alias"]: e["metrics"] for e in pdc.extra_tasks(ex)}
    except Exception as e:
        print(f"{time.strftime('%F %T')} 参考模型的 GAOKAO 原始结果没并进来（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)
        return
    root = f"{_UX}/runs/cosmos_eval_downstream/_runs"
    for rk, folder in REF_GAOKAO_DISK.items():
        r = (ex.get("references") or {}).get(rk)
        if not isinstance(r, dict):
            continue
        ds = r.setdefault("downstream", {})
        have = {t.get("task") for t in ds.get("tasks") or []}
        for ckey, pre in (("gaokao", "GAOKAO_"), ("gaokao_subjective", "GAOKAOSUBJ_")):
            tasks = {a: metrics[a] for a in pdc.JOB_TASKS.get(ckey, ()) if a in metrics and a not in have}
            if not tasks or not os.path.exists(f"{root}/{pre}{folder}/gen_health.json"):
                continue
            try:
                rows = gaokao_raw_rows(root, pre + folder, tasks)
            except (OSError, ValueError, TypeError, AttributeError) as e:
                print(f"{time.strftime('%F %T')} {pre}{folder} 读不了（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)
                rows = []
            ds["tasks"] = list(ds.get("tasks") or []) + rows


def add_ap_disk(ex):
    """AgenticPPL / ANPI white-box of our 59B checkpoints from their result files (12-10: the one-load jobs of submit_all_59v2.sh
    write them; the export has these blocks only for the references and the 461B): _agppl/<model>_iter<step>/result.json and
    _anpi/..., the "headline" block as the export carries it. V2 -> 59B_v2, the others -> 59B_first. A checkpoint whose export
    entry already has the block keeps it."""
    root = os.path.dirname(Z0_RUNS)
    for key, sub in (("agentic_ppl", "_agppl"), ("anpi_bpb", "_anpi")):
        for d in glob.glob(f"{root}/{sub}/ULTRA59B_MUONH_KD_QBK3*_iter*"):
            m = re.search(r"/ULTRA59B_MUONH_KD_QBK3(_V2)?_iter(\d+)$", d)
            run = m and (ex.get("runs") or {}).get("59B_v2" if m.group(1) else "59B_first")
            if not isinstance(run, dict):
                continue
            try:
                h = (json.load(open(f"{d}/result.json")) or {}).get("headline")
            except (OSError, ValueError, AttributeError):
                continue
            if isinstance(h, dict):
                c = run.setdefault("checkpoints", {}).setdefault(str(int(m.group(2))), {})
                c.setdefault(key, {"headline": h})


Z0_RUNS = "/scratch/fsw/portfolios/cosmos/projects/cosmos_base_training/users/xingqianx/runs/cosmos_eval_downstream/_runs"


def add_z0_disk(ex):
    """Zero-shot AIME of our 59B checkpoints straight from the result files (12-07, user: "我看我们测试checkpoint，一个 AIME zeroshot 分数
    都没有"; the export has z0 only for the references and the 461B): _runs/AIMEZ0_<model>_iter<step>/AIMEZ0_*/results_*.json, the newest
    file per task (each year can sit in its own file), strict@1[32],math_verify (the AIME chat's tree of record, no rescore). V2 runs go
    to 59B_v2, the others to 59B_first (97,330 = the derisk). A checkpoint that already has the task's record keeps it."""
    for d in glob.glob(f"{Z0_RUNS}/AIMEZ0_ULTRA59B_MUONH_KD_QBK3*_iter*"):
        m = re.search(r"AIMEZ0_ULTRA59B_MUONH_KD_QBK3(_V2)?_iter(\d+)$", d)
        if not m:
            continue
        run = ((ex.get("runs") or {}).get("59B_v2" if m.group(1) else "59B_first"))
        if not isinstance(run, dict):
            continue
        got = {}
        for fp in sorted(glob.glob(f"{d}/AIMEZ0_*/results_*.json")):      # sorted by the time stamp in the name: newer ones win
            try:
                res = json.load(open(fp)).get("results") or {}
            except (OSError, ValueError, AttributeError):
                continue
            for a in ("aime24_z0", "aime25_z0"):
                v = (res.get(a) or {}).get("strict@1[32],math_verify")
                if isinstance(v, (int, float)):
                    got[a] = 100.0 * v
        if not got:
            continue
        c = run.setdefault("checkpoints", {}).setdefault(str(int(m.group(2))), {})
        ds = c.setdefault("downstream", {})
        tasks = ds.setdefault("tasks", [])
        have = {t.get("task") for t in tasks}
        for a, v in got.items():
            if a not in have:
                tasks.append({"task": a, "metric": "strict@1[32],math_verify", "strict": v, "report_metrics": {}})


_SLURM = {"t": 0.0, "ids": None, "v": {}, "ok": False}


def slurm_live(ex):
    """{job id: (state, reason, expected start)} of the evaluation jobs of the export that are still in Slurm's queue; one read-only squeue,
    cached 60 s (the zh and the en page of one round share it); {} when squeue does not answer."""
    ids = sorted({str(x["job"]) for r in (ex.get("runs") or {}).values() for c in (r.get("checkpoints") or {}).values()
                  for x in (c.get("iso_doc"), c.get("downstream"), c.get("gaokao"), c.get("gaokao_subjective")) if isinstance(x, dict) and str(x.get("job") or "").isdigit()})
    if _SLURM["ids"] == ids and time.time() - _SLURM["t"] < 60:
        return _SLURM["v"]
    live, ok = {}, False
    if ids:
        try:
            # squeue -j with a job id it no longer knows answers with an error for the whole list: ask for this user's jobs and filter
            pr = subprocess.run(["squeue", "-h", "-u", os.environ.get("USER", ""), "-o", "%i|%T|%r|%S"], capture_output=True, text=True, timeout=15)
            ok = pr.returncode == 0
            want = set(ids)
            for line in pr.stdout.splitlines():
                f = line.split("|")
                if len(f) >= 4 and f[0] in want:
                    live[f[0]] = (f[1], f[2], f[3])
        except (OSError, subprocess.SubprocessError):
            live, ok = {}, False
    _SLURM.update(t=time.time(), ids=ids, v=live, ok=ok)
    return live


_SACCT = {}


def sacct_state(job):
    """Slurm's final state of a job that left the queue (FAILED, CANCELLED, TIMEOUT, ...), or ""; cached."""
    if job not in _SACCT:
        try:
            out = subprocess.run(["sacct", "-X", "-n", "-P", "-j", job, "-o", "State"], capture_output=True, text=True, timeout=15).stdout
            _SACCT[job] = (out.split() or [""])[0]
        except (OSError, subprocess.SubprocessError):
            return ""
    return _SACCT[job]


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
    refs = [r for r in baselines(ex) if not (PUBLIC and (r.get("derisk") or PUBLIC_HIDE_REF.match((r.get("name") or {}).get("en", ""))))]   # 公开版不出 59B derisk、Mimi / Momo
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

    def vcells(m, cls=""):
        """数据表一行的指标格子，每格带 data-v（页面脚本拿它算差）；cls = ' class="iv"'：checkpoint 的格子（脚本在数后面写出和选中的 baseline 的差、上色）。"""
        return "".join(f'<td{cls} data-v="{m[k]:.6f}">{m[k]:.4f}</td>' if isinstance(m.get(k), (int, float)) else "<td>-</td>" for k, _ in ISO_COLS)
    # 图的数据放进页面，由页面的脚本画：换窗口 / 视图 / 指标、勾选 baseline 时重画，纵轴跟着勾选的走
    data = {"short": short, "total": TOTAL, "phase1": PHASE1, "fc": forecast(key), "metrics": dict(ISO_CHART), "grid": [],
            "pts": {w: {v: {k: [[int(st), metrics_of(c, w, mkey)[k]] for st, c in cks if isinstance(metrics_of(c, w, mkey).get(k), (int, float))]
                            for k, _ in ISO_CHART} for v, mkey in (("loss", "metrics"), ("bpb", "metrics_bpb"))} for w in ("8k", "32k")},
            "live": ({"run": live[0], "name": live[1]} if live else None),
            "refs": [{"id": r["id"], "name": rname(r), "on": r["on"], "own": r["own"],
                      "curve": r.get("curve") or None, "cname": (r.get("cname") or {}).get(LANG),
                      "v": {w: {sec: {k: x for k, x in m.items() if k in dict(ISO_CHART)} for sec, m in d.items()} for w, d in r["v"].items()}} for r in refs]}
    o.append(f'<h3>{tx("val loss / bpb 随训练步数的变化", "val loss / bpb over training steps")}</h3>' + '<div class="tog">'
             # 12-04 用户："val loss的不放小图了，全部放在tab里"：全部指标（3 个总指标 + 10 个集合）都是主图上面的按钮，没有小图了
             + "".join(f'<button class="sw" data-k="m" data-x="{k}">{lab}</button>' for k, lab in ISO_CHART)
             + f'</div><div class="card"><div class="chart isochart" data-run="{key}"></div></div>'
             + f'<script type="application/json" class="isodata" data-run="{key}">{json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")}</script>')
    # 实验列表：第一行是这个 run 自己（总是画），下面每个 baseline 一个勾选框
    sq = '<i class="sq" style="background:var({})"></i>'
    both = tx("val_loss、bpb", "val_loss, bpb")
    # 分成左右两张表（用户 11-23："这个表格挂两列吧，就是分成左右两个表格"）：前一半在左，后一半在右
    rows = ([f'<tr><td class="l"><input type="checkbox" checked disabled></td><td class="l">{sq.format("--fg")}</td><td class="l">{run_name}</td>'
             f'<td class="l">{run_size}</td></tr>']
            + [f'<tr{" class=own" if r["own"] else ""}><td class="l"><input type="checkbox" class="rcb" value="{r["id"]}"{" checked" if r["on"] else ""}>'
               + (f' <input type="checkbox" class="ccb" value="{r["id"]}">' if r.get("curve") else "") + '</td>'
               f'<td class="l">{sq.format("--r" + str(r["id"]))}</td><td class="l">{esc(rname(r))}</td><td class="l">{esc(r["size"] or "-")}</td></tr>' for r in refs])
    if live:        # 排在 59B derisk 那一行下面；只有右边那个勾选框（左边留一个看不见的占位，和上一行对齐）
        at = 1 + next((i + 1 for i, r in enumerate(refs) if r.get("derisk")), 0)
        rows.insert(at, '<tr><td class="l"><input type="checkbox" disabled style="visibility:hidden"> <input type="checkbox" class="ccb" value="live"></td>'
                        f'<td class="l">{sq.format("--live")}</td><td class="l">{esc(live[1])}</td><td class="l">{esc(live[2])}</td></tr>')
    head = "".join(f'<th class="l">{x}</th>' for x in tx(("显示", "颜色", "模型", "大小"), ("Show", "Colour", "Model", "Size")))   # "可比的指标"一列 12-04 用户要去掉
    q = (len(rows) + 3) // 4      # 12-04 用户："实验列表 变4列，字体变小"：四张表并排（.cols4，字小一号）
    o.append(f'<h3>{tx("实验列表", "Experiment list")}</h3>' + '<div class="card"><div class="cols4">'
             + "".join(f'<div class="scroll"><table class="full reflist"><thead><tr>{head}</tr></thead><tbody>{"".join(rows[k * q:(k + 1) * q])}</tbody></table></div>'
                       for k in range(4) if rows[k * q:(k + 1) * q])
             + "</div></div>")
    # 数据表：这个 run 的 checkpoint（最新在上），然后是一个 baseline（下拉框选）；不跟着实验列表的勾选变。
    # 11-23 用户说过"全程不要delta"；11-26 对这张表改了口："val loss 数据表格，baseline 也折叠把，然后也像上张表格一样，搞个颜色和delta"
    o.append(f'<h3>{tx("数据表（最新在上）", "Data table (newest first)")}</h3>' + '<div class="card">')
    for w in ("8k", "32k"):
        for v, mkey in (("loss", "metrics"), ("bpb", "metrics_bpb")):
            o.append(f'<div class="iso scroll" data-w="{w}" data-v="{v}"{"" if (w, v) == ("32k", "loss") else " hidden"}><table class="full"><thead><tr>'
                     f'<th class="l">checkpoint</th><th>{tx("训练进度", "training progress")}</th><th>model size</th><th>vocab size</th>'
                     + "".join(f"<th>{lab}</th>" for _, lab in ISO_COLS) + "</tr></thead><tbody>")
            # 只出最近 4 个有数的 checkpoint（最新在上），更早的放进一个下拉框（用户 11-26："数据表格 只是展示最近的4个，其他的非baseline放在dropdown里"）：
            # 下拉框那一行在这 4 行下面、参考行上面，默认是刚掉出这 4 个的那个；每个更早的 checkpoint 一行（tr.isopast[data-st]），只显示选中的
            # 那一行。每张表只有一个下拉框，放在显示的那一行的第一格，换的时候页面脚本把它挪到新的那一行（别的行第一格是名字，data-lab）；
            # 同一个 run 的 4 张表（8K / 32K × val_loss / bpb）一起换。
            scored = [(step, c) for step, c in cks if any(isinstance(metrics_of(c, w, mkey).get(k), (int, float)) for k, _ in ISO_COLS)]
            latest, past = scored[-4:], scored[:-4]
            for n, (step, c) in enumerate(reversed(latest)):
                o.append(f'<tr><td class="l">{short} · step {num(int(step))}</td><td>{100.0 * int(step) / TOTAL:.2f} %</td>'
                         f'<td>{run_size if n == 0 else "-"}</td><td>{num(run_vocab) if n == 0 else "-"}</td>{vcells(metrics_of(c, w, mkey), ' class="iv"')}</tr>')
            dsel = (f'<select class="isopast">' + "".join(f'<option value="{int(s2)}"{" selected" if s2 == past[-1][0] else ""}>{short} · step {num(int(s2))}</option>'
                                                         for s2, _ in reversed(past)) + "</select>") if past else ""
            for step, c in reversed(past):
                lab, on = f"{short} · step {num(int(step))}", step == past[-1][0]
                o.append(f'<tr class="isopast" data-st="{int(step)}"{"" if on else " hidden"}><td class="l" data-lab="{lab}">{dsel if on else lab}</td>'
                         f'<td>{100.0 * int(step) / TOTAL:.2f} %</td><td>-</td><td>-</td>{vcells(metrics_of(c, w, mkey), ' class="iv"')}</tr>')
            # baseline 也折叠成一行（用户 11-26，见上）：和更早的 checkpoint 那一行同样的做法，每个 baseline 一行（tr.isobase[data-b=code]），只显示
            # 选中的那一行，下拉框在它的第一格；默认 Qwen3-30B-A3B-Base（和 downstream 测试的表默认的一样）。val_loss 视图不列自己 tokenizer 的
            # baseline：它们的 loss 和我们的不能比（实验列表"可比的指标"那一列也只写 bpb）。checkpoint 的每一格：数后面括号里是和这一行的差；
            # 越低越好，低了绿、高了红，相对差 10 % 时颜色最深（页面脚本 isoPaint，颜色和 downstream 测试的表一样；5 % 的话现在 +0.06 / 1.28 就已经快到最深，看不出差距在缩小）。
            brefs = [r for r in refs if (r["v"].get(w) or {}).get(v) and not (v == "loss" and r["own"])]
            bdef = next((r["code"] for r in brefs if r["code"] == ISO_BASE_DEFAULT), brefs[0]["code"] if brefs else None)
            bsel = ('<select class="isobase">' + "".join(f'<option value="{esc(r["code"])}"{" selected" if r["code"] == bdef else ""}>{esc(rname(r))}</option>'
                                                         for r in brefs) + "</select>")
            for r in brefs:
                on = r["code"] == bdef
                o.append(f'<tr class="isobase sep" data-b="{esc(r["code"])}"{"" if on else " hidden"}><td class="l" data-lab="{esc(rname(r))}">{bsel if on else esc(rname(r))}</td>'
                         f'<td>{tx("参考", "reference")}</td><td>{esc(r["size"] or "-")}</td><td>{num(r["vocab"]) if r["vocab"] else "-"}</td>{vcells(r["v"][w][v])}</tr>')
            o.append("</tbody></table></div>")
    o.append("</div>")
    # 代码细分（用户 12-12："就叫做代码细分，平常的是fold的，unfold就是个表格"，照 Runlong 比 MiMo-2.5 / 2.6 的表）：prod_code_breakdown.py；出错时不出，不影响别的
    try:
        import prod_code_breakdown
        o.append(prod_code_breakdown.section(key, short, tx, esc, public=PUBLIC, hide=set(HIDE_CKPTS.get(xkey, ()))))
    except Exception as e:
        print(f"{time.strftime('%F %T')} 代码细分出错（{type(e).__name__}: {e}），这一块不出", file=sys.stderr, flush=True)

    out = [(tx("val_loss 测试", "val_loss eval"), "".join(o))]
    # downstream 测试：照 eval 报告"各任务随训练步数的变化"（每个任务一张小图，按类别切换；11-24 起 3 张一排，原来 4 张）+ 实验列表 + 数据表；
    # 代码在 prod_downstream_charts.py（用户 11-23："downstream的分数表格能否仿造 …qwen3_scaling_ladder_eval.html"、"就是 4 个 chart 一排"）
    try:
        import prod_downstream_charts
        ds_html = prod_downstream_charts.downstream_tab(key, short, cks, LANG, TOTAL, derisk=not PUBLIC, live=live, ex=ex, extra=prod_downstream_charts.extra_tasks(ex),
                                                         facts=prod_downstream_charts.ref_facts(ex), on_disk=lambda s: ckpt_on_disk(key, s))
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
              "failed": ("失败", "failed"), "stopped": ("停了", "stopped"), "ended": ("没出结果", "ended without a result"), "incomplete": ("不完整", "incomplete"), "submitted": ("已提交", "submitted"),
              "requeued": ("在排队", "queued")}


# 测试进度里另外要跟踪的 checkpoint（用户 11-23："测试进度5000 和 10000 59B的要跟踪"）：导出文件里没有也列出来；
# checkpoint 已经存下但没有人提交测试时写"没提交测试"（这里不提交测试）
PROG_TRACK = {"59b": [5000, 10000]}


def samples_panel(key):
    """"downstream 测试样本"子 tab，[(子 tab 名, HTML)]（用户 11-24："另外downstream测试样本，准备一个新的tab … 几个dropdown，让我们选择哪个benchmark
    哪个题，然后回答是什么 … 两列的形式，展示我们和baseline回答的区别"）。内容和脚本在 prod_samples_tab.py，样本文件由 gen_prod_samples.py 写到
    reports_xx/prod_samples/（页面按当前选择去取）。样本文件还没有、或者这个 run 没有样本时不出这个子 tab；公开版不出。"""
    if PUBLIC or key not in EVAL_RUNS:
        return []
    try:
        import prod_samples_tab
        body = prod_samples_tab.samples_tab(key, EVAL_RUNS[key][1], LANG)
    except Exception as e:      # 出错时这个子 tab 不出，不影响别的
        print(f"{time.strftime('%F %T')} downstream 测试样本没生成（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)
        body = ""
    return [(tx("downstream 测试样本", "downstream samples"), body)] if body else []


def ckpt_on_disk(key, st):
    """这个 run 的 step st 的 checkpoint 还在不在盘上（分母 76 还是"测了多少算多少"，见 progress_panel）。"""
    return os.path.isdir(f"{WANDB_RUN_DIRS.get(key, '')}/checkpoints/iter_{int(st):07d}")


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
    # 分母（用户 11-26："所以到底全部测完，是多少，66 73 还是 76"，接着"有些checkpoint已经删除了，就测了66分母就是66 / 其他的要补齐76"）：
    # checkpoint 还在盘上的一律 76（36 项 66 + GAOKAO 客观题 7 + 主观题 3，缺的去补测）；已经删掉的按它测了的算（下面这段原来的规则）。
    # 下游一个 checkpoint 测全了有多少个分数，按 checkpoint 算：36 个任务是 66 个分数（有的任务报 2 - 3 个指标）；这个 checkpoint 另外还测
    # GAOKAO 的（导出文件里它有 GAOKAO 的 job 或分数；461B 从 11-24 起）再加 GAOKAO 两个任务的 7 个，一共 73。不能取参考模型的个数，也不能
    # 整个 run 用一个数（用户 11-23："那你测试进度里面是73?"：当时 checkpoint 还不测 GAOKAO，分母被三个参考模型带成了 73）。
    try:
        import prod_downstream_charts as pdc
        _extra, _base = pdc.extra_tasks(ex), pdc.n_base()

        def n_scores(c, st):
            return pdc.n_expected(c, _base, _extra, full=ckpt_on_disk(key, st))
    except Exception as e:
        print(f"{time.strftime('%F %T')} 测试进度：算不出分数个数，按 66 写（{type(e).__name__}: {e}）", file=sys.stderr, flush=True)

        def n_scores(c, st):
            return 66
    try:
        n_full = pdc.n_base()                                    # 36 个任务全出时的分数个数（66）
    except Exception:
        n_full = 66

    live = slurm_live(ex)

    def missing_scores(c):
        """一个 checkpoint 还缺的分数（"任务（指标, …）"的列表）：36 项按个数，额外任务（GAOKAO、zero-shot AIME）按指标。"""
        try:
            tasks = {t.get("task"): t for t in (c.get("downstream") or {}).get("tasks") or []}
            ex_alias = {e["alias"] for e in _extra}
            nb = sum(pdc.n_scores_of(t) for a, t in tasks.items() if a not in ex_alias)
            out = [tx(f"36 项里 {n_full - nb} 个", f"{n_full - nb} of the 36 tasks")] if nb < n_full else []
            for e in _extra:
                t = tasks.get(e["alias"]) or {}
                rm = t.get("report_metrics") or {}
                if e["alias"].endswith("_z0"):
                    miss = [] if (t and pdc.n_scores_of(t)) else e["metrics"]
                else:
                    miss = [m for m in e["metrics"] if f'{e["alias"]}:{m}' not in rm]
                if miss:
                    out.append(f'{e["alias"]}（{", ".join(miss)}）' if LANG == "zh" else f'{e["alias"]} ({", ".join(miss)})')
            out += pdc.new_missing(pdc._new_recs(c))          # 12-26：新指标里算进分母的
            return out
        except Exception:
            return []

    def state(x, complete=True):
        """导出文件里的状态（"queued (…)"、"running"、"done, not merged yet (…)" …）-> 页面上的词；没有这一项时是空的。
        job 还在 Slurm 队列里（排队 / 在跑）时按 Slurm 的状态显示，导出文件的原文放在悬停里（见 live_tag）。
        导出文件写 "done" 时一般不看 Slurm（一个 job 测几包，跑完的那包在 job 结束前就是 done）；但 complete=False（这包的分数没出全）而 job
        还在队列里时按 Slurm 显示：11-26 19:4x 59B 60,000 写成了"✓ 跑完 37 / 76"，其实 job 112643 被抢占后在排队（被打断的那次留下了 gen_health.json，导出文件当成了跑完）。"""
        raw = str((x or {}).get("state") or "")
        w = (re.match(r"[a-z]+", raw) or [""])[0]
        if raw.startswith("not planned"):                    # 导出文件：这一步不测这一项（原因在悬停里）；11-25 之前页面不认识，显示成了 "not"
            return f'<span class="pill idle" title="{esc(raw)}">{tx("不测", "not planned")}</span>'
        lt = live_tag(x, live) if (w != "done" or not complete) else None
        if lt:
            return f'<span class="pill {lt[0]}" title="{esc(lt[2])}">{lt[1]}</span>'
        # 导出文件还写着排队 / 在跑，可 job 已经不在 Slurm 队列里了（squeue 答了话）：job 已经结束，没出结果。12-05 59B 125000：一个 job（130438，
        # downstream + GAOKAO 两项）启动 30 分钟就失败了，GAOKAO 两列写"停了"、downstream 却还写"在排队"（导出文件没更新）。同一个 job 的几项写同一个状态
        job = str((x or {}).get("job") or "")
        if w in ("queued", "running", "pending", "requeued") and job.isdigit() and _SLURM.get("ok") and job not in live:
            fin = sacct_state(job)
            if fin == "COMPLETED":                     # 跑完了，导出文件还没跟上
                return f'<span class="pill ok soft" title="sacct: COMPLETED; {esc(raw)}">✓ {tx("跑完，待汇总", "done, not merged yet")}</span>'
            hover = tx(f"Slurm 队列里已经没有 job {job}", f"job {job} is no longer in Slurm's queue") + (f" (sacct: {fin})" if fin else "") + tx("；导出文件：", "; export: ") + raw
            return f'<span class="pill bad" title="{esc(hover)}">{tx(*PROG_STATE["stopped"])}</span>'
        # 状态都写成彩色标签（用户 11-23："测试进度 跑完的放个醒目的green tab"，接着"在排队，在执行，也挂个tag，颜色你选择"）：
        # 跑完 = 绿，还在跑 = 蓝，在排队 = 琥珀色，失败 = 红；跑完但数还没汇进导出文件的 = 绿色描边
        if w == "done" and "not merged" in raw:              # job 跑完了，数还没汇进导出文件
            return f'<span class="pill ok soft">✓ {tx("跑完，待汇总", "done, not merged yet")}</span>'
        if w in PROG_STATE:
            kind = {"done": "ok", "running": "run", "queued": "wait", "pending": "wait", "requeued": "wait", "failed": "bad", "stopped": "bad", "ended": "bad"}.get(w, "idle")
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

    def done_ok(x):
        """导出文件的这一项跑完了、数也汇进来了（或者这一步本来就不测这一项）。"""
        raw = str((x or {}).get("state") or "")
        return (raw.startswith("done") and "not merged" not in raw) or raw.startswith("not planned")

    def table(title, heads, rows, ok=None):
        """ok[i] = 第 i 行（step 从小到大）全部测完。从最早一步起连续测完的那一段收成一行（用户 12-04："测试进度，如果upto a number都测试了，那就folder"），
        点它展开 / 收起；后面没测完的照常一行一行列出。"""
        k = 0
        while ok and k < len(ok) and ok[k]:
            k += 1
        if k >= 2:
            first, last = steps[0][0], steps[k - 1][0]
            head = (f'<tbody><tr class="fold" style="cursor:pointer" onclick="var b=this.parentNode.nextElementSibling;b.hidden=!b.hidden;'
                    f'this.querySelector(\'.arr\').textContent=b.hidden?\'▸\':\'▾\'"><td class="l" colspan="{len(heads)}"><span class="arr">▸</span> '
                    f'<span class="pill ok">✓ {tx("全部测完", "all done")}</span> {short} · step {num(first)} – {num(last)} '
                    f'<span class="muted small">（{k} {tx("个 checkpoint，点开看每一个", "checkpoints, click to list them")}）</span></td></tr></tbody>')
            body = head + '<tbody hidden>' + "".join(rows[:k]) + "</tbody><tbody>" + "".join(rows[k:]) + "</tbody>"
        else:
            body = "<tbody>" + "".join(rows) + "</tbody>"
        return (f"<h3>{title}</h3>" + '<div class="card"><div class="scroll"><table class="full even"><thead><tr>'      # even：各列等宽（用户 11-23）
                + "".join(f'<th{"" if h == tx("训练进度", "training progress") else " class=l"}>{h}</th>' for h in heads)
                + "</tr></thead>" + body + "</table></div></div>")
    heads = tx(["checkpoint", "训练进度", "状态"], ["checkpoint", "training progress", "state"])
    iso_rows = [f'<tr>{lead(st)}<td class="l">{state(c.get("iso_doc")) or "-"}</td></tr>' if c is not None and c.get("iso_doc") else f"<tr>{lead(st)}{no_eval(st, 'iso')}</tr>"
                for st, c in steps]
    iso_ok = [c is not None and done_ok(c.get("iso_doc")) for st, c in steps]
    ds_rows, ds_ok = [], []
    for st, c in steps:
        if c is None or not c.get("downstream"):
            ds_rows.append(f'<tr>{lead(st)}{no_eval(st, "downstream")}<td class="l">-</td></tr>')
            ds_ok.append(False)
            continue
        ds = c.get("downstream") or {}
        n = sum(pdc.n_scores_of(t) for t in ds.get("tasks") or []) + pdc.n_new(pdc._new_recs(c))      # 12-26 起加上新指标里算数的 4 个（AgenticPPL / ANPI / Code BPB 2026-10 8K+32K，分母 80）；已出的分数个数（12-05 起不算 4-shot AIME）（用户 11-23："我们downstream不是66个分数吗？为什么36?"）
        # GAOKAO（客观题）和 GAOKAO 主观题：11-25 起和 36 项是同一个 job，状态只写一个（用户 12-10："GAOKAO 在排队 GAOKAO 主观题 在排队 / 这个不用单独列了"）。
        # 36 项跑完了、GAOKAO 还在单独的 job 里排队 / 在跑（老 checkpoint）时，这一格写 GAOKAO 那个 job 的状态
        gk_pending, gk_live, off = False, None, str(ds.get("state") or "").startswith("not planned")      # off：这一步的 downstream 整个不测
        for gkey in ("gaokao", "gaokao_subjective"):
            gk = c.get(gkey) or {}
            gst = str(gk.get("state") or "")
            if gk and not gst.startswith("done") and not gst.startswith("not planned"):
                gk_pending = True                                 # 没测完（折叠用）
                gk_live = gk_live or gk
        need = n_scores(c, st)
        cell = state(ds, complete=n >= n_full) or "-"
        if done_ok(ds) and gk_live:
            cell = state(gk_live) or cell
        elif done_ok(ds) and not off and n < need:
            # 跑完了但分数不全（用户 12-10："70/76代表 "要补充"，tag下"）：悬停里写缺哪些
            miss = missing_scores(c)
            cell = (f'<span class="pill todo" title="{esc(tx("缺 ", "missing ") + str(need - n) + tx(" 个分数：", " scores: ") + "; ".join(miss))}">'
                    f'{tx("要补充", "needs backfill")}</span>')
        ds_rows.append(f'<tr>{lead(st)}<td class="l">{cell}</td><td class="l">{f"{n} / {need}" if ds and not (off and not n) else "-"}</td></tr>')
        ds_ok.append(off or (done_ok(ds) and not gk_pending and n >= need))
    return [(tx("测试进度", "Eval progress"),
             table(tx("iso 测试进度", "iso eval progress"), heads, iso_rows, iso_ok)
             + table(tx("downstream 测试进度", "downstream eval progress"), heads + [tx("已出分数", "scores done")], ds_rows, ds_ok))]


# 页面的 CSS / JS 12-04 起是固定文件 prod_shell/prod.css、prod_shell/prod.js（用户："页面是reflect模型已经收集好的数据，而不是反复的生成"），
# 直接改那两个文件，按 F5 就生效；这里只生成数据片段 prod_data/*.html。拆之前的整页版本：gen_prod_progress_monolithic_1204.py.bak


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
    # （父页面那句报到 12-04 起在公开版外壳里，见 SHELL）
    return _no_comment_lines(page)


def _build():
    lang = LANG
    title = tx("生产训练进度", "Production training progress")
    tabs, panels = [], []
    _HV.clear()
    for key, tab, summary in RUNS:
        if PUBLIC and key in PUBLIC_HIDE:
            continue
        sh = read_share(key)
        pct = f' <span class="muted small">{100.0 * sh["it"] / TOTAL:.2f}%</span>' if sh else ""
        tabs.append((f"p-{key}", f"{tab}{pct}"))
        extra = (list(eval_panel(key)) + samples_panel(key) + progress_panel(key)) if key in EVAL_RUNS else ()   # 测试是 run 的子 tab；最后一个是"测试进度"
        panels.append(panel(key, summary, sh, not panels, extra=extra))
    buttons = "".join(f'<button class="tab{"" if i else " on"}" data-t="{t}">{lab}</button>' for i, (t, lab) in enumerate(tabs))
    # 数据片段（外壳把它放进 <main>）：标题、run 的 tab、各个面板、悬停数据，和脚本要的几句界面文字（#txt）
    return (f'<h1>{title}</h1>\n<div class="tabs">{buttons}</div>\n' + "\n".join(panels) + hv_script()
            + f'\n<script type="application/json" id="txt">{json.dumps(JS_TXT[lang], ensure_ascii=False)}</script>\n')


def write_once():
    """中文页、英文页各生成一次；返回这一轮重写了的文件。"""
    done = []
    pages = [(out, build(lang)) for lang, out in OUT.items()]
    for lang, out in OUT_PUBLIC.items():
        page = build(lang, public=True)
        scan = PUBLIC_B64.sub(r"\1", page)                         # 只查人能读到的文字
        leak = PUBLIC_WORD.search(scan)
        if leak:        # 宁可这一轮不更新公开版，也不把 59B 放出去
            print(f"{time.strftime('%F %T')} 公开版里还有 59B 字样（…{scan[max(0, leak.start() - 60):leak.end() + 60]!r}…），这一轮不发布 {out}",
                  file=sys.stderr, flush=True)
            continue
        pages.append((out, page))
    sync_public_js()
    for shell, page in pages:
        out = os.path.join(DATA_DIR, DATA_OUT[shell])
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
    write_shells()
    return done


SHELL = """<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style id="prodcss"></style></head>
<body><main id="main"><h1>{title}</h1><p class="muted">{loading}</p></main>
<script>
// 页面外壳（固定）：取后台收集好的数据片段放进 <main>，运行片段里的脚本，再加载页面脚本。样式 / 脚本改 prod_shell/ 里的文件
window.__DATA = 'prod_data/{data}';{hello}
(function () {{
  // 样式用 fetch 取来放进 <style>：报告服务器给 .css 的 Content-Type 是 application/octet-stream，浏览器不认 <link>
  fetch('prod_shell/prod.css', {{cache: 'no-cache'}}).then(function (r) {{ return r.text(); }}).then(function (t) {{ document.getElementById('prodcss').textContent = t; }});
  var m = document.getElementById('main');
  fetch(window.__DATA, {{cache: 'no-cache'}}).then(function (r) {{
    if (!r.ok) throw new Error('HTTP ' + r.status);
    window.__LM = r.headers.get('Last-Modified');
    return r.text();
  }}).then(function (t) {{
    m.innerHTML = t;
    Array.prototype.forEach.call(m.querySelectorAll('script'), function (s) {{
      if (s.type && s.type !== 'text/javascript') return;
      var n = document.createElement('script'); n.textContent = s.textContent; s.parentNode.replaceChild(n, s);
    }});
    var j = document.createElement('script'); j.src = 'prod_shell/{js}'; document.body.appendChild(j);
  }}).catch(function (e) {{ m.innerHTML = '<h1>{title}</h1><p>{fail} (' + e.message + ')</p>'; }});
}})();
</script></body></html>
"""
HELLO = ("\ntry{if(window.parent!==window)window.parent.postMessage({type:\"llm-training-frame\",page:\"report\"},\"*\")}catch(e){}"
         "   // 公开版被 cosmos-platform 内嵌：向父页面报到一句")


def write_shells():
    """三个外壳：没有、或者还是拆分以前的整页（大文件）时才写；之后不再动（要改就直接改文件）。"""
    for shell, data in DATA_OUT.items():
        try:
            if os.path.getsize(shell) < 100_000:
                continue
        except OSError:
            pass
        public = data.startswith("public")
        zh = data == "zh.html"
        page = SHELL.format(lang="zh" if zh else "en", title="生产训练进度" if zh else "Production training progress", data=data,
                            loading="加载中…" if zh else "Loading…", fail="数据读不到，过一会儿再刷新" if zh else "Could not load the data, try again shortly",
                            js=PUBLIC_JS[1] if public else PUBLIC_JS[0], hello=HELLO if public else "")
        tmp = f"{shell}.{socket.gethostname()}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(page)
        os.replace(tmp, shell)
        print(f"{time.strftime('%F %T')} 写了外壳 {shell}", flush=True)


def sync_public_js():
    """prod_shell/prod_public.js = prod.js 去掉整行 // 注释；prod.js 比它新时重写。去掉注释后还有 59B 字样就不写（并说一声）。"""
    src, dst = (os.path.join(SHELL_DIR, f) for f in PUBLIC_JS)
    try:
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            return
        js = "\n".join(ln for ln in open(src, encoding="utf-8").read().split("\n") if not ln.lstrip().startswith("//"))
    except OSError:
        return
    leak = PUBLIC_WORD.search(js)
    if leak:
        print(f"{time.strftime('%F %T')} prod.js 去掉注释后还有 59B 字样（…{js[max(0, leak.start() - 60):leak.end() + 60]!r}…），公开版脚本不更新",
              file=sys.stderr, flush=True)
        return
    tmp = f"{dst}.{socket.gethostname()}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(js)
    os.replace(tmp, dst)
    print(f"{time.strftime('%F %T')} 更新了公开版脚本 {dst}", flush=True)


def main():
    ap = argparse.ArgumentParser(description="生产训练进度页（461B / 59B）")
    ap.add_argument("--loop", type=int, metavar="秒", help="每隔这么多秒重新生成一次，直到手动停掉")
    a = ap.parse_args()
    me = os.path.abspath(__file__)
    # 这些文件一改，刷新进程就用新代码重启：本脚本，和它 import 的、这个页面自己的模块（别的会话的报告模块不在里面）
    watch = [me] + [os.path.join(HERE, f) for f in ("prod_downstream_charts.py", "prod_samples_tab.py", "prod_code_breakdown.py")]

    def stamp():
        return tuple(os.path.getmtime(f) if os.path.exists(f) else 0 for f in watch)
    born = stamp()
    if a.loop:
        # 改了代码立刻换新代码（用户 12-01："你能让页面立刻更新吗"）：一个后台线程每 5 秒看一次这些文件，变了、能编译就马上用新代码重启自己，
        # 不等手上这一轮生成完（页面是写临时文件再换名，半路重启不会留下半截页面）。编译不过就接着用旧代码，并说一声
        def watch_code():
            seen = born
            while True:
                time.sleep(5)
                try:
                    sync_public_js()           # prod.js 改了，公开版脚本 5 秒内跟上
                except Exception:
                    pass
                try:
                    now = stamp()
                    if now == seen:
                        continue
                    seen = now
                    for f in watch:
                        if os.path.exists(f):
                            compile(open(f, encoding="utf-8").read(), f, "exec")
                    print(f"{time.strftime('%F %T')} 脚本有更新，立刻用新代码重启", flush=True)
                    os.execv(sys.executable, [sys.executable, me] + sys.argv[1:])
                except SyntaxError as e:
                    print(f"{time.strftime('%F %T')} 脚本有更新但编译不过（{e}），继续用旧代码", file=sys.stderr, flush=True)
                except OSError:
                    pass
        threading.Thread(target=watch_code, daemon=True).start()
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

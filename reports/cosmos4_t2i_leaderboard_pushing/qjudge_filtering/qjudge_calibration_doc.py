import html

K_EXAMPLE = 2

CALIB_CSS = """
.calib{display:grid;gap:22px;max-width:980px}
.calib h3{font-family:var(--f-display);font-weight:600;font-size:17px;margin:0}
.calib h4{font-size:15px;margin:6px 0 0;color:var(--ink)}
.calib p{margin:0;color:var(--ink-2);max-width:80ch}
.calib .step{display:grid;gap:10px;padding-top:18px;border-top:1px solid var(--rule)}
.calib .num{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:999px;background:var(--s1);color:#fff;font-size:13px;font-weight:700;margin-right:8px;vertical-align:1px}
.calib .tldr{background:color-mix(in srgb,var(--s1) 9%,var(--surface));border:1px solid color-mix(in srgb,var(--s1) 30%,var(--rule));border-radius:10px;padding:14px 16px;display:grid;gap:6px}
.calib .tldr b{color:var(--ink)}
.calib table{border-collapse:collapse;font-size:13.5px;width:100%}
.calib th,.calib td{border-bottom:1px solid var(--rule);padding:6px 10px;text-align:left;vertical-align:top}
.calib th{color:var(--muted);font-weight:500;font-size:12.5px}
.calib td.n{font-family:var(--f-mono);text-align:right;white-space:nowrap}
.calib td.hl{font-weight:700;color:var(--ink)}
.calib .meanbar{display:inline-block;height:8px;border-radius:2px;background:var(--s1);vertical-align:middle;margin-right:6px}
.calib .diagram{background:var(--bg);border:1px solid var(--rule);border-radius:10px;padding:12px}
.calib .diaglegend{list-style:none;padding-left:0}
.calib .diaglegend li{display:flex;gap:8px;align-items:baseline}
.calib .diaglegend .sw{flex:none;width:12px;height:12px;border-radius:3px;display:inline-block;transform:translateY(1px)}
.calib .formula.math{font-family:inherit;white-space:normal;overflow-x:auto;font-size:15px;padding:4px 14px}
.calib .formula{font-family:var(--f-mono);font-size:13.5px;background:var(--bg);border:1px solid var(--rule);border-radius:8px;padding:10px 14px;white-space:pre-wrap;color:var(--ink)}
.calib ol,.calib ul{margin:0;padding-left:22px;color:var(--ink-2);display:grid;gap:4px;max-width:80ch}
"""

CALIB_HEAD = """<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js"></script>"""

CALIB_JS = r"""
if (window.renderMathInElement) {
  document.querySelectorAll(".calib").forEach(el => renderMathInElement(el, {
    delimiters: [{ left: "\\[", right: "\\]", display: true }, { left: "\\(", right: "\\)", display: false }],
    throwOnError: false,
  }));
}
"""

DOC = {
    "zh": {
        "tab": "经验贝叶斯收缩",
        "h2": "经验贝叶斯收缩：题目少的高分为什么要打折",
        "intro": "这一页只解释我们准备怎么校准 QJudge 的分数，不放新的统计结果。",
        "tldr": [
            "<b>问题：</b>原算法里，如果一组题只有 1 道有分，这 1 道题就决定了整组的分数。它碰巧给了 100 分，整组就是 100 分，这不可信。",
            "<b>做法：</b>每一组题在求平均时，除了真实有分的题，再额外放进 k 道“刚好拿平均分”的虚拟题。真题多，虚拟题几乎不起作用；真题少，结果就被拉向平均分。",
            "<b>k 怎么来：</b>不是拍脑袋定的，而是从 1,500 万张图的打分数据里算出来的。",
        ],
        "s1_title": "原来的算法，问题在哪",
        "s1_body": [
            "QJudge 对每张图有一棵三层的打分树：3 个 L1（Quality、Aesthetics、Creative Generation），下面一共 10 个 L2 组，再下面一共 17 道 L3 小题。每道小题只给 0 分（不合格）、60 分（合格）或 100 分（优秀）。如果这道题对这张图不适用，比如图里没有人、没有文字，就是空的。",
            "原来的算法：L2 = 它下面有分的 L3 求平均，L1 = 它下面有分的 L2 求平均，总分 = 3 个 L1 求平均。空的题直接跳过。",
        ],
        "s1_problem": "问题出在“跳过”。被跳过的题越多，剩下一两道题的分量就越大。看一个真实会发生的例子，Creative Generation 这个 L1：",
        "s1_example_head": ["L2 组", "下面的 L3", "这张图的分", "原算法的 L2"],
        "s1_conclude": "这张图在 Creative Generation 下只有 2 道题有分，其中 Graphic Design 碰巧给了 100 分，Design Applications 这一组就直接是 100 分，L1 被抬到 80 分。而一张 6 道题都有分的图，想拿 80 分几乎不可能。题越少越容易拿高分，这显然不对。",
        "s2_title": "准备工作：每道题的平均分",
        "s2_body": "校准要用到每道小题在全部 midtrain 图片上的平均分，下表是主表现有数据算出来的。它告诉我们每道题“通常给多少分”：",
        "s2_head": ["L3 小题", "有分的图占比", "平均分", "0 分占比", "100 分占比"],
        "s2_after": [
            "为什么需要它：<b>同样是 60 分，含金量不一样。</b>Composition 的平均分只有 {comp}，拿 60 分已经比一般图好；Feature Matching 的平均分是 {fm}，拿 60 分就是普通水平。所以下面计算时，每道题看的不是它的原始分，而是“比这道题的平均分高多少”。",
            "另外，缺分的大多是“不适用”的题：Anatomical Fidelity（人体）、Text（文字）、Design（设计类）只有一部分图有分。缺分本身不说明图好或坏，只说明这道题没考。",
        ],
        "s3_title": "校准方法：每组加 k 道“拿平均分的虚拟题”",
        "s3a_title": "先看最简单的情况",
        "s3a_body": [
            "假设一组题每道的平均分都是 60，取 k = 2，也就是每组额外放 2 道“刚好 60 分”的虚拟题：",
        ],
        "s3a_head": ["情况", "真题", "+ 虚拟题", "一起求平均", "原算法", "校准后"],
        "s3a_rows": [
            ["只有 1 道题有分，得 100", "100", "60, 60", "(100 + 60 + 60) ÷ 3", "100", "73.3"],
            ["3 道题有分，都得 100", "100, 100, 100", "60, 60", "(300 + 120) ÷ 5", "100", "84.0"],
            ["6 道题有分，都得 100", "100 × 6", "60, 60", "(600 + 120) ÷ 8", "100", "90.0"],
        ],
        "s3a_after": "同样都是“全拿 100 分”，原算法都给 100；校准后，证据越多（真题越多）分数越高。只有 1 道题的 100 分被打得最狠，因为它最可能是碰巧。题足够多时，虚拟题几乎不起作用，分数就接近它本来的分数。",
        "s3b_title": "再把“每道题难度不同”考虑进去",
        "s3b_body": "真实情况下每道题的平均分不一样（上一步的表）。所以实际计算时，每道真题用“比这道题的平均分高多少”来算，虚拟题则正好高 0 分。具体分四步：",
        "s3b_steps": [
            "每道有分的题：算 <b>高出 = 得分 − 这道题的平均分</b>。",
            "把这一组所有真题的“高出”加起来。",
            "除以 <b>（有分的题数 + k）</b>。分母里的 k 就是 k 道虚拟题，它们每道“高出 0 分”，只占名额、不加分。",
            "加回这一组的平均水平（这组所有题平均分的平均），得到校准后的 L2 分数。",
        ],
        "s3b_formula": r"\[ \text{校准后的 L2} = m_g + \frac{\sum \text{真题的“高出”}}{\text{有分的题数} + k} \qquad\qquad \text{原算法的 L2} = \frac{\sum \text{真题得分}}{\text{有分的题数}} \]",
        "s3b_after": "一组题全部缺分时，“高出”之和是 0，结果就是这组的平均水平，相当于“没考，就当普通”。L2 算好后，L1 = L2 求平均，总分 = L1 求平均，和原来一样。",
        "s3c_title": "用开头那张图走一遍（取 k = {k}）",
        "s3c_head": ["L2 组", "有分的题 → 高出", "÷ (题数 + k)", "+ 组平均", "校准后", "原算法"],
        "s3c_after": "Creative Generation 从 {raw} 降到 {cal}。Graphic Design 的 100 分仍然有作用，但只把这一组从平均抬高了 {lift} 分，而不是 40 分。",
        "s3d_title": "同一组里，题目多和题目少的对比（Quality / Detail，k = {k}）",
        "s3d_head": ["情况", "高出之和", "÷ (题数 + k)", "+ 组平均", "校准后", "原算法"],
        "s3d_after": "原算法下这两张图都是 100 分。校准后，3 道题都优秀的图明显高于只有 1 道题优秀的图，这正是我们想要的。",
        "s4_title": "k 怎么定",
        "s4_intro": "k 越大，越不相信单道题；k 越小，越相信单道题。两个极端：",
        "s4_extremes": [
            "<b>k = 0：</b>没有虚拟题，就是原算法。",
            "<b>k 非常大：</b>虚拟题淹没真题，所有图都接近平均分，分不出好坏。",
            "合适的 k 在中间，取决于 QJudge 单道题打得有多准。",
        ],
        "s4_formula": r"\[ k = \frac{\sigma^2}{\tau^2} \qquad \sigma^2 = \text{单道题的抖动}, \quad \tau^2 = \text{图片之间的真实差距} \]",
        "s4_data_title": "σ² 和 τ² 看的是什么",
        "s4_math": [
            ("p", r"<b>符号。</b>对第 \(i\) 张图、第 \(g\) 个 L2 组、组里的第 \(j\) 道题："),
            ("ul", [
                r"\(x_{ij}\)：这张图在题 \(j\) 上的得分（0 / 60 / 100）",
                r"\(\mu_j\)：题 \(j\) 在全部图片上的平均分（第 2 段的表）",
                r"\(d_{ij} = x_{ij} - \mu_j\)：这道题的“高出”",
                r"\(n_{ig}\)：第 \(i\) 张图在第 \(g\) 组里，有几道题打了分（不是空的）。下标 \(i\) 指哪张图，\(g\) 指哪个 L2 组，所以同一张图在不同组里的 \(n_{ig}\) 不一样",
                r"\(\bar d_{ig} = \dfrac{1}{n_{ig}} \sum_{j \in g} d_{ij}\)：这张图在组 \(g\) 里的平均“高出”",
                r"\(m_g = \dfrac{1}{|g|} \sum_{j \in g} \mu_j\)：组 \(g\) 的平均水平，\(|g|\) 是组里的题目总数",
            ]),
        ],
        "s6_title": "总结",
        "s6_head": ["", "原算法", "校准后"],
        "s6_rows": [
            ["缺分的题", "跳过", "跳过，但这组会多出 k 道虚拟题"],
            ["一组只有 1 道题有分", "这 1 道题说了算", "被明显拉向平均"],
            ["一组题全都有分", "直接平均", "也会往平均拉一点，题越多拉得越少"],
            ["整组都没分", "这组不参与平均", "这组按平均水平算"],
            ["需要的参数", "无", "17 道题的平均分 + 一个 k"],
        ],
        "s6_conclude": "下一步：从数据里算出真实的 k，再用校准后的总分重画分布曲线和样例图，看在 60.5 分、65 分这些阈值下，筛出的图和原算法有多少不同。",
    },
    "en": {
        "tab": "Empirical Bayes shrinkage",
        "h2": "Empirical Bayes shrinkage: why a high score from few items gets discounted",
        "intro": "This page only explains how we plan to calibrate QJudge scores. It adds no new statistics.",
        "tldr": [
            "<b>Problem:</b> in the current formula, if only 1 item in a group is scored, that one item decides the whole group. If it happens to be 100, the group is 100, which is not trustworthy.",
            "<b>Fix:</b> when averaging a group, add k virtual items that score exactly average next to the real scored items. With many real items the virtual ones barely matter; with few, the result is pulled toward average.",
            "<b>Where k comes from:</b> it is not guessed; it is computed from the 15 million scored images.",
        ],
        "s1_title": "The current formula and its problem",
        "s1_body": [
            "QJudge scores each image on a three-level tree: 3 L1s (Quality, Aesthetics, Creative Generation), 10 L2 groups under them and 17 L3 items at the bottom. Each item gets 0 (fail), 60 (pass) or 100 (excellent), or is left empty when it does not apply, for example when the image has no person or no text.",
            "Current formula: L2 = mean of its scored L3s, L1 = mean of its scored L2s, total = mean of the 3 L1s. Empty items are skipped.",
        ],
        "s1_problem": "Skipping is the problem. The more items are skipped, the more weight the one or two remaining items carry. A real case under the Creative Generation L1:",
        "s1_example_head": ["L2 group", "L3 items", "This image", "Current L2"],
        "s1_conclude": "Only 2 items under Creative Generation have a score. Graphic Design happens to be 100, so Design Applications is 100 and the L1 jumps to 80. An image scored on all 6 items would almost never reach 80. Fewer items making high scores easier is clearly wrong.",
        "s2_title": "Preparation: each item's average score",
        "s2_body": "Calibration uses each item's average over all midtrain images, computed from the data currently in the main table. It tells us what each item “usually gives”:",
        "s2_head": ["L3 item", "Images scored", "Average", "Share of 0", "Share of 100"],
        "s2_after": [
            "Why we need it: <b>a 60 is not always worth the same.</b> Composition averages only {comp}, so a 60 is already better than typical; Feature Matching averages {fm}, so a 60 is just typical. So below, each item counts by “how far above its own average” it is, not by its raw score.",
            "Also, most missing items simply do not apply: Anatomical Fidelity (people), Text and Design items are scored on only part of the images. A missing item says nothing about quality; it just was not tested.",
        ],
        "s3_title": "The method: add k “average virtual items” to every group",
        "s3a_title": "The simplest case first",
        "s3a_body": [
            "Say every item in a group averages 60 and k = 2, so each group gets 2 extra virtual items scoring exactly 60:",
        ],
        "s3a_head": ["Case", "Real items", "+ virtual", "Average together", "Current", "Calibrated"],
        "s3a_rows": [
            ["Only 1 item scored, 100", "100", "60, 60", "(100 + 60 + 60) ÷ 3", "100", "73.3"],
            ["3 items scored, all 100", "100, 100, 100", "60, 60", "(300 + 120) ÷ 5", "100", "84.0"],
            ["6 items scored, all 100", "100 × 6", "60, 60", "(600 + 120) ÷ 8", "100", "90.0"],
        ],
        "s3a_after": "All three are “all 100”, and the current formula gives each 100. After calibration, more evidence (more real items) means a higher score. The single 100 is discounted most because it is most likely luck. With enough items the virtual ones barely matter and the score approaches its own value.",
        "s3b_title": "Now account for items having different difficulty",
        "s3b_body": "In reality items have different averages (table above). So each real item counts as “points above its own average”, and each virtual item counts as exactly 0 above. Four steps:",
        "s3b_steps": [
            "For each scored item: <b>above = score − that item's average</b>.",
            "Add up “above” over the group's real items.",
            "Divide by <b>(scored items + k)</b>. The k in the divisor are the virtual items: each is 0 above, so they take seats but add nothing.",
            "Add back the group's average level (the mean of its items' averages). That is the calibrated L2.",
        ],
        "s3b_formula": r"\[ \text{Calibrated L2} = m_g + \frac{\sum \text{real items' “above”}}{\text{scored items} + k} \qquad\qquad \text{Current L2} = \frac{\sum \text{real item scores}}{\text{scored items}} \]",
        "s3b_after": "If a whole group is missing, the sum is 0 and the result is the group average: “not tested, treat as typical”. After the L2s, L1 = mean of L2s and total = mean of L1s, as before.",
        "s3c_title": "The opening example, step by step (k = {k})",
        "s3c_head": ["L2 group", "Scored items → above", "÷ (items + k)", "+ group avg", "Calibrated", "Current"],
        "s3c_after": "Creative Generation drops from {raw} to {cal}. Graphic Design's 100 still counts, but it lifts the group only {lift} above average instead of 40.",
        "s3d_title": "Same group, many items vs one item (Quality / Detail, k = {k})",
        "s3d_head": ["Case", "Sum of above", "÷ (items + k)", "+ group avg", "Calibrated", "Current"],
        "s3d_after": "Both images are 100 under the current formula. After calibration the image excellent on all 3 items clearly beats the one excellent on only 1, which is what we want.",
        "s4_title": "How k is chosen",
        "s4_intro": "Larger k means less trust in single items; smaller k means more. Two extremes:",
        "s4_extremes": [
            "<b>k = 0:</b> no virtual items, the current formula.",
            "<b>Huge k:</b> virtual items drown the real ones, every image sits near average and nothing can be told apart.",
            "The right k is in between and depends on how reliable a single QJudge item is.",
        ],
        "s4_formula": r"\[ k = \frac{\sigma^2}{\tau^2} \qquad \sigma^2 = \text{noise of a single item}, \quad \tau^2 = \text{real spread between images} \]",
        "s4_data_title": "What σ² and τ² look at",
        "s4_math": [
            ("p", r"<b>Notation.</b> For image \(i\), L2 group \(g\) and item \(j\) in that group:"),
            ("ul", [
                r"\(x_{ij}\): the image's score on item \(j\) (0 / 60 / 100)",
                r"\(\mu_j\): item \(j\)'s average over all images (table in part 2)",
                r"\(d_{ij} = x_{ij} - \mu_j\): the item's “above”",
                r"\(n_{ig}\): how many items of image \(i\) in group \(g\) have a score (are not empty). Subscript \(i\) picks the image and \(g\) the L2 group, so one image has a different \(n_{ig}\) in each group",
                r"\(\bar d_{ig} = \dfrac{1}{n_{ig}} \sum_{j \in g} d_{ij}\): the image's mean “above” in group \(g\)",
                r"\(m_g = \dfrac{1}{|g|} \sum_{j \in g} \mu_j\): group \(g\)'s average level; \(|g|\) is the group's item count",
            ]),
        ],
        "s6_title": "Summary",
        "s6_head": ["", "Current", "Calibrated"],
        "s6_rows": [
            ["Missing items", "Skipped", "Skipped, but the group gets k virtual items"],
            ["Only 1 scored item in a group", "That item decides", "Pulled clearly toward average"],
            ["All items in a group scored", "Plain mean", "Pulled slightly toward average; less with more items"],
            ["Whole group missing", "Group left out", "Group counts at its average"],
            ["Parameters", "None", "17 item averages + one k"],
        ],
        "s6_conclude": "Next: compute the real k from the data, then redraw the curves and sample images with the calibrated total and compare which images pass at thresholds such as 60.5 and 65.",
    },
}

TREE = [
    ("Quality", "Realism", ["Physical Logic", "Material Texture"]),
    ("Quality", "Detail", ["Noise", "Edge Clarity", "Naturalness"]),
    ("Quality", "Resolution", ["Resolution"]),
    ("Aesthetics", "Composition", ["Composition"]),
    ("Aesthetics", "Color Harmony", ["Color Harmony"]),
    ("Aesthetics", "Lighting", ["Lighting & Atmosphere"]),
    ("Aesthetics", "Anatomical Portraiture", ["Anatomical Fidelity"]),
    ("Creative Generation", "Feature Matching", ["Feature Matching"]),
    ("Creative Generation", "Text Rendering", ["Text Accuracy", "Text Layout"]),
    ("Creative Generation", "Design Applications", ["Graphic Design", "Product Design", "Spatial Design", "Game Design"]),
]


def item_stats(nodes, images):
    stats = {}
    for path, v in nodes.items():
        if path.count("/") != 2 or not v["n"]:
            continue
        n = v["n"]
        mean = (60 * v["pass"] + 100 * v["excel"]) / n
        stats[path] = {"n": n, "share": n / images, "mean": mean, "fail": v["fail"] / n, "excel": v["excel"] / n}
    return stats


def fmt(v):
    return f"{v:.1f}"


def signed(v):
    return f"{v:+.1f}"


def group_calc(l1, l2, l3s, scores, means, k):
    group_avg = sum(means[f"{l1}/{l2}/{x}"] for x in l3s) / len(l3s)
    above = {x: s - means[f"{l1}/{l2}/{x}"] for x, s in scores.items()}
    total = sum(above.values())
    shift = total / (len(scores) + k)
    raw = sum(scores.values()) / len(scores) if scores else None
    return {"avg": group_avg, "above": above, "sum": total, "n": len(scores), "shift": shift, "cal": group_avg + shift, "raw": raw}


DIAGRAM_TEXT = {
    "zh": {
        "title": "示意图：一个 L2 组 × N 张图",
        "group": "组 g = Quality / Detail（|g| = 3 道题）",
        "image": "图 {i}",
        "imageN": "图 N",
        "mu_head": "μⱼ：这一行的平均",
        "empty": "空",
        "n_row": "nᵢg：有分的题数",
        "d_row": "d̄ᵢg：组分数（平均高出）",
        "mg": "m_g = μⱼ 的平均 = {v}",
        "axis": "共 N 张图（i = 1 … N）",
        "rows": "每一行 = 组里的一道题 j",
        "leg_cell": "格子：得分 xᵢⱼ，下面小字是高出 dᵢⱼ = xᵢⱼ − μⱼ",
        "leg_sigma": "σ²（单道题的抖动）：看每一列内部，同一张图的几道题，高出值上下差多少。所有 nᵢg ≥ 2 的列合起来算",
        "leg_tau": "τ²（图片之间的真实差距）：看组分数这一行，各张图的 d̄ᵢg 左右差多少，再扣掉噪声",
        "leg_mu": "μⱼ、m_g：横着看一整行，N 张图的平均分；m_g 是本组各题 μⱼ 的平均",
        "note": "图中得分是示意，μⱼ 用的是主表真实平均分。",
    },
    "en": {
        "title": "Diagram: one L2 group × N images",
        "group": "Group g = Quality / Detail (|g| = 3 items)",
        "image": "Image {i}",
        "imageN": "Image N",
        "mu_head": "μⱼ: row average",
        "empty": "empty",
        "n_row": "nᵢg: scored items",
        "d_row": "d̄ᵢg: group score (mean above)",
        "mg": "m_g = mean of μⱼ = {v}",
        "axis": "N images in total (i = 1 … N)",
        "rows": "each row = one item j of the group",
        "leg_cell": "Cell: score xᵢⱼ; the small number is above dᵢⱼ = xᵢⱼ − μⱼ",
        "leg_sigma": "σ² (single-item noise): inside each column, how much one image's items differ from each other. Pooled over all columns with nᵢg ≥ 2",
        "leg_tau": "τ² (real spread between images): along the group-score row, how much d̄ᵢg varies across images, minus the noise",
        "leg_mu": "μⱼ, m_g: read a whole row across N images to get its average; m_g is the mean of the group's μⱼ",
        "note": "Scores in the diagram are illustrative; μⱼ are the real averages from the main table.",
    },
}

DIAGRAM_SCORES = [
    [60, 60, 60],
    [100, 60, 60],
    [0, 0, 60],
    [60, None, 100],
    [None, None, 60],
    [100, 100, 100],
]


def diagram_svg(lang, means):
    t = DIAGRAM_TEXT[lang]
    esc = html.escape
    items = ["Noise", "Edge Clarity", "Naturalness"]
    mu = [means[f"Quality/Detail/{x}"] for x in items]
    mg = sum(mu) / len(mu)
    label_w, col_w, gap_w, mu_w = 200, 88, 46, 150
    head_h, row_h = 62, 50
    x0 = label_w
    cols = [x0 + c * col_w for c in range(len(DIAGRAM_SCORES))]
    gap_x = x0 + len(DIAGRAM_SCORES) * col_w
    n_x = gap_x + gap_w
    mu_x = n_x + col_w + 12
    width = mu_x + mu_w
    rows_y = [head_h + r * row_h for r in range(len(items))]
    grid_bottom = head_h + len(items) * row_h
    n_y = grid_bottom + 10
    d_y = n_y + 34
    axis_y = d_y + 58
    height = axis_y + 22
    out = []
    add = out.append
    add(f'<svg viewBox="0 0 {width} {height}" width="100%" style="max-width:{width}px;display:block" role="img" aria-label="{esc(t["title"])}" font-family="var(--f-body)">')
    add(f'<text x="8" y="18" style="fill:var(--ink);font-size:13px;font-weight:700">{esc(t["group"])}</text>')
    add(f'<text x="8" y="36" style="fill:var(--muted);font-size:12px">{esc(t["rows"])}</text>')
    for c, x in enumerate(cols):
        add(f'<text x="{x + col_w / 2}" y="34" text-anchor="middle" style="fill:var(--ink-2);font-size:12.5px">{esc(t["image"].format(i=c + 1))}</text>')
    add(f'<text x="{gap_x + gap_w / 2}" y="34" text-anchor="middle" style="fill:var(--muted);font-size:14px">…</text>')
    add(f'<text x="{n_x + col_w / 2}" y="34" text-anchor="middle" style="fill:var(--ink-2);font-size:12.5px">{esc(t["imageN"])}</text>')
    add(f'<text x="{mu_x + mu_w / 2}" y="34" text-anchor="middle" style="fill:var(--c1);font-size:12.5px;font-weight:700">{esc(t["mu_head"])}</text>')
    add(f'<rect x="{x0 - 6}" y="{head_h}" width="4" height="{grid_bottom - head_h}" rx="2" style="fill:var(--s1)"/>')
    for r, (y, name) in enumerate(zip(rows_y, items)):
        add(f'<text x="{x0 - 14}" y="{y + row_h / 2 + 4}" text-anchor="end" style="fill:var(--ink);font-size:13px">j = {r + 1}  {esc(name)}</text>')
        for c, x in enumerate(cols):
            v = DIAGRAM_SCORES[c][r]
            if v is None:
                add(f'<rect x="{x + 4}" y="{y + 4}" width="{col_w - 8}" height="{row_h - 8}" rx="5" style="fill:none;stroke:var(--rule);stroke-width:1.5;stroke-dasharray:4 3"/>')
                add(f'<text x="{x + col_w / 2}" y="{y + row_h / 2 + 4}" text-anchor="middle" style="fill:var(--muted);font-size:12px">{esc(t["empty"])}</text>')
            else:
                add(f'<rect x="{x + 4}" y="{y + 4}" width="{col_w - 8}" height="{row_h - 8}" rx="5" style="fill:var(--surface);stroke:var(--rule);stroke-width:1"/>')
                add(f'<text x="{x + col_w / 2}" y="{y + 23}" text-anchor="middle" style="fill:var(--ink);font-size:14px;font-weight:700;font-family:var(--f-mono)">{v}</text>')
                add(f'<text x="{x + col_w / 2}" y="{y + 38}" text-anchor="middle" style="fill:var(--muted);font-size:11px;font-family:var(--f-mono)">{v - mu[r]:+.1f}</text>')
        add(f'<text x="{gap_x + gap_w / 2}" y="{y + row_h / 2 + 4}" text-anchor="middle" style="fill:var(--muted);font-size:14px">…</text>')
        add(f'<rect x="{n_x + 4}" y="{y + 4}" width="{col_w - 8}" height="{row_h - 8}" rx="5" style="fill:var(--surface);stroke:var(--rule);stroke-width:1"/>')
        add(f'<text x="{n_x + col_w / 2}" y="{y + row_h / 2 + 5}" text-anchor="middle" style="fill:var(--muted);font-size:13px">…</text>')
        add(f'<text x="{mu_x + mu_w / 2}" y="{y + row_h / 2 + 5}" text-anchor="middle" style="fill:var(--c1);font-size:14px;font-weight:700;font-family:var(--f-mono)">μ{"₁₂₃"[r]} = {mu[r]:.1f}</text>')
    sx = cols[1]
    add(f'<rect x="{sx + 1}" y="{head_h + 1}" width="{col_w - 2}" height="{grid_bottom - head_h - 2}" rx="7" style="fill:none;stroke:var(--c2);stroke-width:2.5"/>')
    add(f'<text x="{sx + col_w / 2}" y="{head_h - 6}" text-anchor="middle" style="fill:var(--c2);font-size:12.5px;font-weight:700">↕ σ²</text>')
    add(f'<text x="{x0 - 14}" y="{n_y + 20}" text-anchor="end" style="fill:var(--ink-2);font-size:12.5px">{esc(t["n_row"])}</text>')
    add(f'<text x="{x0 - 14}" y="{d_y + 24}" text-anchor="end" style="fill:var(--c3);font-size:12.5px;font-weight:700">{esc(t["d_row"])}</text>')
    add(f'<rect x="{x0 + 1}" y="{d_y + 1}" width="{n_x + col_w - x0 - 2}" height="38" rx="7" style="fill:none;stroke:var(--c3);stroke-width:2.5"/>')
    for c, x in enumerate(cols):
        vals = [(DIAGRAM_SCORES[c][r], mu[r]) for r in range(len(items)) if DIAGRAM_SCORES[c][r] is not None]
        n = len(vals)
        dbar = sum(v - m for v, m in vals) / n
        add(f'<text x="{x + col_w / 2}" y="{n_y + 20}" text-anchor="middle" style="fill:var(--ink);font-size:13px;font-family:var(--f-mono)">{n}</text>')
        add(f'<text x="{x + col_w / 2}" y="{d_y + 25}" text-anchor="middle" style="fill:var(--c3);font-size:14px;font-weight:700;font-family:var(--f-mono)">{dbar:+.1f}</text>')
    add(f'<text x="{gap_x + gap_w / 2}" y="{d_y + 25}" text-anchor="middle" style="fill:var(--muted);font-size:14px">…</text>')
    add(f'<text x="{n_x + col_w / 2}" y="{d_y + 25}" text-anchor="middle" style="fill:var(--muted);font-size:13px">…</text>')
    add(f'<text x="{(x0 + n_x + col_w) / 2}" y="{d_y + 56}" text-anchor="middle" style="fill:var(--c3);font-size:12px;font-weight:700">⟵  τ²  ⟶</text>')
    add(f'<text x="{mu_x + mu_w / 2}" y="{d_y + 25}" text-anchor="middle" style="fill:var(--c1);font-size:12.5px;font-weight:700">{esc(t["mg"].format(v=f"{mg:.1f}"))}</text>')
    add(f'<line x1="{x0}" x2="{n_x + col_w}" y1="{axis_y}" y2="{axis_y}" style="stroke:var(--muted);stroke-width:1.2" marker-end="url(#calibArrow)"/>')
    add('<defs><marker id="calibArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" style="fill:var(--muted)"/></marker></defs>')
    add(f'<text x="{(x0 + n_x + col_w) / 2}" y="{axis_y + 17}" text-anchor="middle" style="fill:var(--muted);font-size:12px">{esc(t["axis"])}</text>')
    add("</svg>")
    legend = (
        "<ul class='diaglegend'>"
        f"<li><span class='sw' style='background:var(--muted)'></span>{esc(t['leg_cell'])}</li>"
        f"<li><span class='sw' style='background:var(--c2)'></span>{esc(t['leg_sigma'])}</li>"
        f"<li><span class='sw' style='background:var(--c3)'></span>{esc(t['leg_tau'])}</li>"
        f"<li><span class='sw' style='background:var(--c1)'></span>{esc(t['leg_mu'])}</li>"
        "</ul>"
    )
    return f"<h4>{esc(t['title'])}</h4><div class='diagram scroll'>{''.join(out)}</div>{legend}<p class='note'>{esc(t['note'])}</p>"


def calibration_section(lang, nodes, images):
    d = DOC[lang]
    k = K_EXAMPLE
    stats = item_stats(nodes, images)
    means = {p: s["mean"] for p, s in stats.items()}
    esc = html.escape
    na = "空" if lang == "zh" else "empty"
    none = "无" if lang == "zh" else "none"
    cg = "Creative Generation"
    groups = [
        ("Feature Matching", ["Feature Matching"], {"Feature Matching": 60.0}),
        ("Text Rendering", ["Text Accuracy", "Text Layout"], {}),
        ("Design Applications", ["Graphic Design", "Product Design", "Spatial Design", "Game Design"], {"Graphic Design": 100.0}),
    ]
    calcs = [(name, group_calc(cg, name, l3s, sc, means, k)) for name, l3s, sc in groups]
    scored = {name: sc for name, unused, sc in groups}
    raw_l1 = sum(c["raw"] for unused, c in calcs if c["raw"] is not None) / sum(1 for unused, c in calcs if c["raw"] is not None)
    cal_l1 = sum(c["cal"] for unused, c in calcs) / len(calcs)

    tldr = "".join(f"<p>{x}</p>" for x in d["tldr"])
    s1 = "".join(f"<p>{x}</p>" for x in d["s1_body"])
    ex1 = (
        "<tr><td>Feature Matching</td><td>Feature Matching</td><td class='n'>60</td><td class='n'>60</td></tr>"
        f"<tr><td>Text Rendering</td><td>Text Accuracy, Text Layout</td><td class='n'>{na}, {na}</td><td class='n'>—</td></tr>"
        f"<tr><td>Design Applications</td><td>Graphic / Product / Spatial / Game Design</td><td class='n'>100, {na}, {na}, {na}</td><td class='n'>100</td></tr>"
        f"<tr><td class='hl'>Creative Generation (L1)</td><td></td><td></td><td class='n hl'>(60 + 100) ÷ 2 = {fmt(raw_l1)}</td></tr>"
    )
    head1 = "".join(f"<th>{esc(h)}</th>" for h in d["s1_example_head"])

    rows2 = []
    for l1, l2, l3s in TREE:
        for l3 in l3s:
            s = stats.get(f"{l1}/{l2}/{l3}")
            if not s:
                continue
            label = l3 if l3 == l2 else f"{l2} / {l3}"
            rows2.append(
                f"<tr><td>{esc(l1)} / {esc(label)}</td><td class='n'>{s['share']:.1%}</td>"
                f"<td class='n'><span class='meanbar' style='width:{max(s['mean'] - 40, 1) * 2:.0f}px'></span>{fmt(s['mean'])}</td>"
                f"<td class='n'>{s['fail']:.1%}</td><td class='n'>{s['excel']:.1%}</td></tr>"
            )
    head2 = "".join(f"<th>{esc(h)}</th>" for h in d["s2_head"])
    comp = means["Aesthetics/Composition/Composition"]
    fmm = means["Creative Generation/Feature Matching/Feature Matching"]
    s2_after = "".join(f"<p>{x.format(comp=fmt(comp), fm=fmt(fmm))}</p>" for x in d["s2_after"])

    head3a = "".join(f"<th>{esc(h)}</th>" for h in d["s3a_head"])
    rows3a = "".join(
        "<tr>" + f"<td>{esc(r[0])}</td>" + "".join(f"<td class='n'>{esc(c)}</td>" for c in r[1:-1]) + f"<td class='n hl'>{esc(r[-1])}</td></tr>"
        for r in d["s3a_rows"]
    )
    s3a_body = "".join(f"<p>{x}</p>" for x in d["s3a_body"])
    steps = "".join(f"<li>{x}</li>" for x in d["s3b_steps"])

    rows3c = []
    for name, c in calcs:
        if c["above"]:
            parts = ", ".join(f"{x} {s:.0f} − {fmt(means[f'{cg}/{name}/{x}'])} = {signed(c['above'][x])}" for x, s in scored[name].items())
        else:
            parts = none
        rows3c.append(
            f"<tr><td>{esc(name)}</td><td>{esc(parts)}</td><td class='n'>{signed(c['sum'])} ÷ ({c['n']} + {k}) = {signed(c['shift'])}</td>"
            f"<td class='n'>{fmt(c['avg'])}</td><td class='n hl'>{fmt(c['cal'])}</td><td class='n'>{fmt(c['raw']) if c['raw'] is not None else '—'}</td></tr>"
        )
    rows3c.append(
        f"<tr><td class='hl'>Creative Generation (L1)</td><td></td><td></td><td></td>"
        f"<td class='n hl'>{fmt(cal_l1)}</td><td class='n'>{fmt(raw_l1)}</td></tr>"
    )
    head3c = "".join(f"<th>{esc(h)}</th>" for h in d["s3c_head"])
    lift = calcs[2][1]["shift"]

    det = ["Noise", "Edge Clarity", "Naturalness"]
    full = group_calc("Quality", "Detail", det, {x: 100.0 for x in det}, means, k)
    one = group_calc("Quality", "Detail", det, {"Noise": 100.0}, means, k)
    case_all = "3 道题都 100" if lang == "zh" else "All 3 items 100"
    case_one = "只有 Noise 有分，100" if lang == "zh" else "Only Noise scored, 100"
    rows3d = "".join(
        f"<tr><td>{esc(label)}</td><td class='n'>{signed(c['sum'])}</td><td class='n'>÷ ({c['n']} + {k}) = {signed(c['shift'])}</td>"
        f"<td class='n'>{fmt(c['avg'])}</td><td class='n hl'>{fmt(c['cal'])}</td><td class='n'>{fmt(c['raw'])}</td></tr>"
        for label, c in ((case_all, full), (case_one, one))
    )
    head3d = "".join(f"<th>{esc(h)}</th>" for h in d["s3d_head"])

    extremes = "".join(f"<li>{x}</li>" for x in d["s4_extremes"])
    math_parts = []
    for kind, body in d["s4_math"]:
        if kind == "ul":
            math_parts.append("<ul>" + "".join(f"<li>{x}</li>" for x in body) + "</ul>" + diagram_svg(lang, means))
        elif kind == "h":
            math_parts.append(f"<h4>{body}</h4>")
        elif kind == "f":
            math_parts.append(f"<div class='formula math'>{body}</div>")
        else:
            math_parts.append(f"<p>{body}</p>")
    math_html = "".join(math_parts)
    head6 = "".join(f"<th>{esc(h)}</th>" for h in d["s6_head"])
    rows6 = "".join("<tr>" + f"<td class='hl'>{esc(r[0])}</td>" + "".join(f"<td>{esc(c)}</td>" for c in r[1:]) + "</tr>" for r in d["s6_rows"])

    return f"""<section class="card" data-pagebody="calib" hidden><h2>{esc(d['h2'])}</h2><p class="note">{esc(d['intro'])}</p>
<div class="calib">
<div class="tldr">{tldr}</div>
<div class="step"><h3><span class="num">1</span>{esc(d['s1_title'])}</h3>{s1}<p>{esc(d['s1_problem'])}</p>
<div class="scroll"><table><thead><tr>{head1}</tr></thead><tbody>{ex1}</tbody></table></div><p>{esc(d['s1_conclude'])}</p></div>
<div class="step"><h3><span class="num">2</span>{esc(d['s2_title'])}</h3><p>{esc(d['s2_body'])}</p>
<div class="scroll"><table><thead><tr>{head2}</tr></thead><tbody>{''.join(rows2)}</tbody></table></div>{s2_after}</div>
<div class="step"><h3><span class="num">3</span>{esc(d['s3_title'])}</h3>
<h4>{esc(d['s3a_title'])}</h4>{s3a_body}
<div class="scroll"><table><thead><tr>{head3a}</tr></thead><tbody>{rows3a}</tbody></table></div><p>{esc(d['s3a_after'])}</p>
<h4>{esc(d['s3b_title'])}</h4><p>{esc(d['s3b_body'])}</p><ol>{steps}</ol>
<div class="formula math">{esc(d['s3b_formula'])}</div><p>{esc(d['s3b_after'])}</p>
<h4>{esc(d['s3c_title'].format(k=k))}</h4>
<div class="scroll"><table><thead><tr>{head3c}</tr></thead><tbody>{''.join(rows3c)}</tbody></table></div>
<p>{esc(d['s3c_after'].format(raw=fmt(raw_l1), cal=fmt(cal_l1), lift=fmt(lift)))}</p>
<h4>{esc(d['s3d_title'].format(k=k))}</h4>
<div class="scroll"><table><thead><tr>{head3d}</tr></thead><tbody>{rows3d}</tbody></table></div><p>{esc(d['s3d_after'])}</p></div>
<div class="step"><h3><span class="num">4</span>{esc(d['s4_title'])}</h3><p>{esc(d['s4_intro'])}</p><ul>{extremes}</ul>
<div class="formula math">{esc(d['s4_formula'])}</div>
<h4>{esc(d['s4_data_title'])}</h4>{math_html}</div>
<div class="step"><h3><span class="num">5</span>{esc(d['s6_title'])}</h3>
<div class="scroll"><table><thead><tr>{head6}</tr></thead><tbody>{rows6}</tbody></table></div><p>{esc(d['s6_conclude'])}</p></div>
</div></section>"""

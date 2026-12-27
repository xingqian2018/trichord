import html

from svgkit import hit, tip, wrap

PASS = ("c1", "c2", "c3")
SUB = "₀₁₂₃₄₅₆₇₈₉"
ANCHOR = {"start": "start", "middle": "middle", "end": "end"}
HEADS = (("ink", 7), ("c1", 8), ("c2", 8), ("c3", 8), ("ref", 7))
WIDTH = 1000

CSS = (
    "svg.diagram .wire{fill:none;stroke-linejoin:round;stroke-linecap:round}"
    "svg.diagram .wire.dash{stroke-dasharray:5 4}"
    "svg.diagram .jn{fill:var(--ink2)}"
    "svg.diagram .ghost{opacity:.4}"
    "svg.diagram .bx.dash{stroke-dasharray:5 4}"
    "svg.diagram .chip{fill:var(--soft);stroke:var(--rule);stroke-width:1}"
    "svg.diagram .chip.out{fill:none;stroke:var(--ref);stroke-dasharray:4 3}"
    "svg.diagram .chip.on{stroke:var(--ink2);stroke-width:1.6}"
    "svg.diagram .zoom{fill:none;stroke:var(--rule);stroke-width:1}"
    ".subpanel > figure.gain.diag{margin:6px auto 12px}"
    ".subpanel > ul.ps{margin:0 auto 30px;padding-left:22px;font-size:15px}"
    ".subpanel > ul.ps li{margin:3px 0}"
)


def sub(n):
    return "".join(SUB[int(ch)] for ch in str(n))


class Board:
    def __init__(self, key, height, label):
        self.key = key
        self.height = height
        self.label = label
        self.marks = []
        self.hits = []
        self.bullets = []

    def add(self, mark):
        self.marks.append(mark)

    def text(self, x, y, s, anchor="start", cls="tk"):
        self.add('<text class="t %s" x="%g" y="%g" text-anchor="%s">%s</text>' % (cls, x, y, ANCHOR[anchor], html.escape(s)))

    def lines(self, x, y, rows, anchor="start", step=15):
        for i, (s, cls) in enumerate(rows):
            self.text(x, y + i * step, s, anchor, cls)

    def wire(self, pts, color="ink", width=1.4, dash=False, head=True):
        cls = "wire s-%s%s" % (color, " dash" if dash else "")
        end = ' marker-end="url(#%s-%s)"' % (self.key, color) if head else ""
        points = " ".join("%g,%g" % p for p in pts)
        self.add('<polyline class="%s" stroke-width="%g" points="%s"%s/>' % (cls, width, points, end))

    def node(self, x, y, r, label, color="", cls="lab b"):
        ring = "node g-%s" % color if color else "node"
        self.add('<circle class="%s" cx="%g" cy="%g" r="%g"/>' % (ring, x, y, r))
        self.text(x, y + 4.5, label, "middle", cls)

    def joint(self, x, y):
        self.add('<circle class="jn" cx="%g" cy="%g" r="2.6"/>' % (x, y))

    def rect(self, x, y, w, h, cls, rx=5):
        self.add('<rect class="%s" x="%g" y="%g" width="%g" height="%g" rx="%g"/>' % (cls, x, y, w, h, rx))

    def cell(self, cx, cy, w, color, top="attention", bottom="MLP / MoE", h=56):
        x = cx - w / 2
        self.rect(x, cy - h / 2, w, h, "f-%s soft" % color)
        self.rect(x, cy - h / 2, w, h, "bx")
        self.wire([(x, cy), (x + w, cy)], "ref", 0.8, head=False)
        self.text(cx, cy - 9, top, "middle", "lab sm")
        self.text(cx, cy + 18, bottom, "middle", "lab sm")

    def block(self, cx, cy, w, color, title, detail, h=56, dashed=False):
        x = cx - w / 2
        self.rect(x, cy - h / 2, w, h, "f-%s soft" % color)
        self.rect(x, cy - h / 2, w, h, "bx dash" if dashed else "bx")
        self.text(cx, cy - 4, title, "middle", "lab b")
        self.text(cx, cy + 14, detail, "middle", "tk sm")

    def bracket(self, x1, x2, y, label):
        self.wire([(x1, y + 7), (x1, y), (x2, y), (x2, y + 7)], "ink", 1, head=False)
        self.text((x1 + x2) / 2, y - 9, label, "middle", "lab")

    def hover(self, x, y, w, h, title, rows, note=""):
        self.hits.append(hit(x, y, w, h, title, tip(title, rows, note)))

    def legend(self, top, items):
        y = top
        for kind, colors, label in items:
            x = 14
            if kind == "fill":
                for color in colors:
                    self.rect(x, y - 10, 13, 11, "f-%s soft" % color, 2)
                    x += 18
            else:
                self.wire([(14, y - 4), (40, y - 4)], colors[0], 1.6, kind == "dash", False)
                x = 46
            self.text(x + 2, y, label)
            y += 18
        self.height = y - 2
        return y

    def notes(self, top, rows):
        for i, row in enumerate(rows):
            self.text(14, top + i * 18, row, "start", "lab" if i == 0 else "tk")
        return top + len(rows) * 18

    def svg(self):
        defs = "".join(
            '<marker id="%s-%s" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="%d" '
            'markerHeight="%d" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="f-%s"/></marker>' % (self.key, color, size, size, color)
            for color, size in HEADS)
        return '<svg class="chart diagram" viewBox="0 0 %d %d" role="img" aria-label="%s"><defs>%s</defs>%s%s</svg>' % (
            WIDTH, self.height, html.escape(self.label), defs, "".join(self.marks), "".join(self.hits))


def left(board, y, rows):
    board.lines(14, y - 12, rows)
    board.wire([(78, y), (131, y)])


def glm():
    b = Board("glm", 470, "GLM-5.4：两轮各一个门")
    rows = (124, 284)
    b.bracket(235, 625, 34, "循环块 L27–54（28 层），两轮共用同一套权重")
    for cx, label in ((290, "L27"), (430, "L28 … L53"), (570, "L54")):
        b.text(cx, 58, label, "middle")
    left(b, rows[0], (("前段", "tk"), ("L1–26", "tk"), ("（一次）", "tk sm")))
    for i, y in enumerate(rows):
        c = PASS[i]
        n = sub(i + 1)
        state = "x" + sub(i)
        b.node(150, y, 17, state)
        b.text(140, y + 42, "第 %d 轮" % (i + 1), "end", "lab b")
        b.joint(195, y)
        b.wire([(167, y), (233, y)])
        b.wire([(195, y), (195, y - 44), (700, y - 44), (700, y - 21)], "ink", 1.2)
        b.text(205, y - 50, "%s：不进循环块，直接到门" % state, "start", "tk sm")
        for cx in (290, 430, 570):
            b.cell(cx, y, 110, c)
        b.wire([(345, y), (373, y)])
        b.wire([(485, y), (513, y)])
        b.wire([(625, y), (679, y)])
        b.text(652, y - 8, "h" + n, "middle", "tk sm")
        b.rect(680, y - 20, 150, 40, "node g-%s" % c, 6)
        b.text(755, y - 4, "门 %d" % (i + 1), "middle", "lab b sm")
        b.text(755, y + 12, "x%s = %s + β%s·(h%s − %s)" % (n, state, n, n, state), "middle", "lab sm")
        b.wire([(195, y + 10), (195, y + 46), (591, y + 46)], "ink", 1.2)
        b.rect(592, y + 36, 72, 20, "bx", 4)
        b.text(628, y + 50, "RMSNorm", "middle", "lab sm")
        b.wire([(664, y + 46), (685, y + 46)], "ink", 1.2)
        b.rect(686, y + 36, 56, 20, "bx", 4)
        b.text(714, y + 50, "Linear", "middle", "lab sm")
        b.wire([(742, y + 46), (763, y + 46)], "ink", 1.2)
        b.rect(764, y + 36, 60, 20, "bx", 4)
        b.text(794, y + 50, "Sigmoid", "middle", "lab sm")
        b.wire([(794, y + 36), (794, y + 21)], c, 1.4)
        b.text(800, y + 32, "β" + n, "start", "tk sm")
        b.hover(132, y - 18, 36, 36, state, [
            ("前段 L1–26 的输出" if i == 0 else "第 1 轮写回后的状态", ""),
            ("三路：进循环块；直接到门；经 RMSNorm、Linear、Sigmoid 算出 β%s" % n, "")])
        if i == 0:
            cells = [(c, "输入 x₀", ""), ("attention：带 indexer 的稀疏 MLA，照常跑", ""),
                     ("每层把 KV 和 top-k 索引（k = 2048）存下，整段上下文都留", "")]
        else:
            cells = [(c, "输入 x₁", ""), ("indexer 都不跑，沿用第 1 轮的索引", ""),
                     ("attention 一个 softmax 读两路：第 1 轮在 2,048 个位置上的 KV，加本轮最近 128 个 token 的 KV", ""),
                     ("本轮每层只多存 128 个 token 的 KV", "")]
        b.hover(235, y - 28, 390, 56, "第 %d 轮：循环块 L27–54" % (i + 1), cells)
        b.hover(590, y + 34, 236, 24, "β%s 怎么算" % n, [
            ("β%s = Sigmoid(Linear(RMSNorm(%s)))" % (n, state), ""),
            ("输入是这一轮的输入状态 %s，不是循环块的输出 h%s" % (state, n), ""),
            ("每轮一个独立的 Linear；每个 token 一个 β（逐通道与否没写）", ""),
            ("Linear 的初始化没公开", "")])
        b.hover(680, y - 20, 150, 40, "门 %d（Damp Gate %d）" % (i + 1, i + 1), [
            ("x%s = %s + β%s·(h%s − %s) = (1 − β%s)·%s + β%s·h%s" % (n, state, n, n, state, n, state, n, n), ""),
            ("β = 0 保留输入，β = 1 直接换成 h", ""),
            ("训练后 β₁ 小：x₁ 基本还是 x₀；难的 token 上 β₁ 更大" if i == 0 else "训练后 β₂ 接近 1：x₂ 基本就是 h₂", "")])
        if i == 0:
            b.wire([(830, y), (860, y), (860, y + 80), (150, y + 80), (150, rows[1] - 19)], c, 1.6)
            b.text(200, y + 74, "x₁：第 2 轮从这里开始", "start", "tk sm")
        else:
            b.wire([(830, y), (851, y)])
            b.node(870, y, 17, "x₂")
            b.wire([(887, y), (909, y)])
            b.lines(914, y - 6, (("后段", "tk"), ("L55–78", "tk"), ("（一次）", "tk sm")))
    b.wire([(430, rows[0] + 28), (430, rows[1] - 29)], "c1", 1.4, True)
    b.text(438, rows[0] + 106, "第 2 轮读第 1 轮的稀疏 KV 和索引，另加本轮 128 个 token 的窗口", "start", "tk sm")
    y = rows[1] + 86
    b.bullets = [
        "训练后发现：β₁ 小，x₁ 基本还是 x₀；β₂ 接近 1，x₂ 基本就是 h₂；难的 token 上 β₁ 更大（GLM 文档原话，没给数字）。",
        "循环新加的可训练参数只有两个门：门 1、门 2 各一套 RMSNorm + Linear（Linear 对每个 token 输出一个值还是每个通道一个值，文档没写）。"
        "循环块 L27–54 两轮共用原来的权重；第 2 轮复用第 1 轮的 KV 和 indexer 索引，也不新增参数。",
    ]
    b.legend(y + 10, (("fill", PASS[:2], "第 1、2 轮（颜色只分轮次，循环块权重两轮共用）"),
                      ("dash", ("c1",), "第 2 轮的 attention 读第 1 轮的 KV")))
    return b


def elr():
    b = Board("elr", 640, "ELR：每轮再加一次 x₀，门各轮共用")
    rows = (124, 284, 444)
    b.bracket(268, 624, 34, "循环块 L15–38（24 层），各轮共用权重")
    for cx, label in ((318, "L15"), (446, "L16 … L37"), (574, "L38")):
        b.text(cx, 58, label, "middle")
    b.lines(14, rows[0] - 12, (("输入块", "tk"), ("L1–14", "tk"), ("（一次）", "tk sm")))
    b.wire([(70, rows[0]), (131, rows[0])])
    b.joint(110, rows[0])
    b.wire([(110, rows[0]), (110, rows[-1] + 28)], "ink", 1.2, head=False)
    for i, y in enumerate(rows):
        c = PASS[i]
        n = sub(i + 1)
        state = "x" + sub(i)
        b.node(150, y, 17, state)
        b.text(150, y + 48, "第 %d 轮" % (i + 1), "middle", "lab b")
        b.joint(180, y)
        b.wire([(167, y), (203, y)])
        b.node(215, y, 11, "+")
        if i < len(rows) - 1:
            b.joint(110, y + 28)
        b.wire([(110, y + 28), (215, y + 28), (215, y + 12)], "ink", 1.2)
        b.text(182, y + 42, "加 x₀", "start", "tk sm")
        b.wire([(180, y), (180, y - 44), (700, y - 44), (700, y - 21)], "ink", 1.2)
        b.text(190, y - 50, "%s：不进循环块，直接到门" % state, "start", "tk sm")
        b.joint(240, y)
        b.wire([(226, y), (267, y)])
        for cx in (318, 446, 574):
            b.cell(cx, y, 100, c)
        b.wire([(368, y), (395, y)])
        b.wire([(496, y), (523, y)])
        b.wire([(624, y), (679, y)])
        b.text(652, y - 8, "h" + n, "middle", "tk sm")
        b.rect(680, y - 20, 150, 40, "node g-%s" % c, 6)
        b.text(755, y - 4, "门（各轮共用）", "middle", "lab b sm")
        b.text(755, y + 12, "x%s = %s + β%s·(h%s − %s)" % (n, state, n, n, state), "middle", "lab sm")
        b.wire([(240, y), (240, y + 46), (559, y + 46)], "ink", 1.2)
        b.rect(560, y + 36, 56, 20, "bx", 4)
        b.text(588, y + 50, "Linear", "middle", "lab sm")
        b.wire([(616, y + 46), (633, y + 46)], "ink", 1.2)
        b.rect(634, y + 36, 60, 20, "bx", 4)
        b.text(664, y + 50, "Sigmoid", "middle", "lab sm")
        b.wire([(694, y + 46), (711, y + 46)], "ink", 1.2)
        b.rect(712, y + 36, 96, 20, "bx", 4)
        b.text(760, y + 50, "× softplus(γ)", "middle", "lab sm")
        b.wire([(760, y + 36), (760, y + 21)], c, 1.4)
        b.text(766, y + 32, "β" + n, "start", "tk sm")
        b.hover(132, y - 18, 36, 36, state, [
            ("输入块 L1–14 的输出（论文记作 hᵢₙ）" if i == 0 else "第 %d 轮写回后的状态" % i, ""),
            ("直接到门；加上 x₀ 后进循环块", "")])
        b.hover(204, y - 11, 22, 22, "%s + x₀" % state, [
            ("每轮进循环块前都再加一次 x₀", ""), ("第 1 轮是 x₀ + x₀ = 2x₀" if i == 0 else "同一个和也用来算 β%s" % n, "")])
        b.hover(268, y - 28, 356, 56, "第 %d 轮：循环块 L15–38" % (i + 1), [
            (c, "输入 %s + x₀，输出 h%s" % (state, n), ""), ("权重各轮共用", "")])
        b.hover(558, y + 34, 252, 24, "β%s 怎么算" % n, [
            ("β%s = Sigmoid(Linear(%s + x₀)) × softplus(γ)" % (n, state), ""),
            ("输入就是进循环块的那个和，没有 RMSNorm", ""),
            ("每个 token、每个通道一个值", ""),
            ("softplus(γ)：每个通道一个可学的上限", ""),
            ("Linear 和 γ 各轮共用；初值 Linear = 0、γ = 0，所以 β = 0.5 × ln 2 ≈ 0.35", "")])
        b.hover(680, y - 20, 150, 40, "门（各轮共用）", [
            ("x%s = %s + β%s·(h%s − %s)" % (n, state, n, n, state), ""),
            ("β = 0 保留输入，β = 1 直接换成 h", "")])
        if i < len(rows) - 1:
            b.wire([(830, y), (860, y), (860, y + 80), (150, y + 80), (150, rows[i + 1] - 19)], c, 1.6)
            b.text(270, y + 76, "x%s：第 %d 轮从这里开始" % (n, i + 2), "start", "tk sm")
        else:
            b.wire([(830, y), (851, y)])
            b.node(870, y, 17, "x" + n)
            b.wire([(887, y), (909, y)])
            b.lines(914, y - 6, (("输出块", "tk"), ("L39–52", "tk"), ("（一次）", "tk sm")))
    y = rows[-1] + 86
    b.bullets = [
        "x₀ 就是论文里的 hᵢₙ（输入块的输出）。每轮进循环块的是 xᵢ₋₁ + x₀，所以第 1 轮是 2x₀。",
        "softplus(γ)：γ 是长 d 的向量，每个通道一个数，所有 token、所有轮共用；它是每个通道的步长上限，× 是逐通道相乘。",
        "循环新加的可训练参数只有一个门：Linear 的 W（d × d）和 b（d），加 γ（d），共 d² + 2d 个，全模型一套、各轮共用。"
        "循环块 L15–38 各轮共用权重。论文另有一个可选的轮数调制（按轮数调 norm，零初始化），开了会再多一点参数。",
        "β 的初值：W、b 置 0，γ = 0，所以 β = Sigmoid(0) × softplus(0) = 0.5 × ln 2 ≈ 0.35。",
    ]
    b.legend(y + 10, (("fill", PASS, "第 1、2、3 轮（论文跑到 4–5 轮，规则相同）"),))
    return b


def inkling():
    b = Board("ink", 600, "Inkling 2 Mini：每轮从 x₀ 重新开始，上一轮经门并入；块 3 的输入由 attention residuals 混合")
    rows = (124, 264, 404)
    b.bracket(325, 700, 34, "循环段 L7–18：块 2 + 块 3（各 6 层），每轮依次走一遍，跑 3 轮，各轮共用权重")
    left(b, rows[0], (("前段", "tk"), ("L1–6", "tk"), ("（一次）", "tk sm")))
    b.node(150, rows[0], 17, "x₀")
    b.wire([(150, rows[0] + 17), (150, rows[-1] + 46)], "ink", 1.4, head=False)
    for i, y in enumerate(rows):
        c = PASS[i]
        n = sub(i + 1)
        b.text(175 if i == 0 else 160, y + 22 if i == 0 else y - 30, "第 %d 轮" % (i + 1), "start", "lab b")
        if i == 0:
            b.wire([(167, y), (324, y)])
        else:
            b.joint(150, y)
            b.wire([(150, y), (231, y)])
            b.node(250, y, 18, "g", c)
            b.text(258, y - 26, "门：初值完全挡住", "start", "tk sm")
            b.wire([(268, y), (324, y)])
            b.hover(232, y - 18, 36, 36, "第 %d 轮的门" % (i + 1), [
                ("把上一轮的 message x%s（块 2、块 3 的输出）并进 x₀" % sub(i), ""),
                ("初值完全挡住：每轮的输入就是 x₀，和不循环模型相同", ""),
                ("训练中增益逐渐变大，原文没给数字", ""),
                ("粒度（标量、逐 token 还是逐通道）原文没写", "")])
        b.block(400, y, 150, c, "块 2", "L7–12")
        b.joint(488, y)
        b.wire([(475, y), (500, y)])
        b.node(515, y, 15, "Σ", c)
        b.wire([(530, y), (549, y)])
        b.block(625, y, 150, c, "块 3", "L13–18")
        b.joint(150, y + 46)
        b.wire([(150, y + 46), (515, y + 46), (515, y + 16)], "ink", 1.2, True)
        b.text(163, y + 41, "x₀ 直接送进 Σ（attention residuals）", "start", "tk sm")
        source = "x₀" if i == 0 else "x₀ 和门控后的 x%s" % sub(i)
        b.hover(325, y - 28, 150, 56, "第 %d 轮：块 2（L7–12）" % (i + 1), [
            (c, "每层的输入：%s" % source, ""), ("块 2 前面只有块 1（x₀）这一个块，所以混合的来源只有 x₀", "")])
        b.hover(500, y - 15, 30, 30, "Σ：块 3 每层的输入怎么来（attention residuals）", [
            (c, "来源：x₀（块 1 的输出）、本轮块 2 的输出%s" % ("" if i == 0 else "，以及门控后的 x%s" % sub(i)), ""),
            ("块 3 的每一层各学一组权重，把这些来源加权混合，作为自己的输入", ""),
            ("代替普通残差：普通残差是把各层输出累加成一条流，权重固定为 1", ""),
            ("权重怎么算、初值多少：原文没写", "")])
        b.hover(550, y - 28, 150, 56, "第 %d 轮：块 3（L13–18）" % (i + 1), [
            (c, "每层的输入：Σ 混合的结果", ""), ("各轮的 KV 怎么处理：原文没写", "")])
        if i < len(rows) - 1:
            b.wire([(488, y), (488, y + 75)], c, 1.6, head=False)
            b.joint(488, y + 75)
            b.wire([(700, y), (735, y), (735, y + 75), (250, y + 75), (250, rows[i + 1] - 19)], c, 1.6)
            b.text(480, y + 92, "x%s = 第 %d 轮块 2、块 3 的输出（message），经门并入第 %d 轮" % (n, i + 1, i + 2), "middle", "tk sm")
        else:
            b.wire([(700, y), (764, y)], "ref", 1.4, True)
            b.text(732, y - 8, "？", "middle", "tk")
            b.block(830, y, 130, "ref", "末块 L19–24", "（一次）", dashed=True)
            b.wire([(895, y), (921, y)])
            b.text(926, y + 4, "输出")
            b.text(830, y - 40, "末块读什么：原文没写", "middle", "tk sm")
            b.hover(765, y - 28, 130, 56, "末块 L19–24", [("只跑一次", ""), ("读第 3 轮的输出，还是也读更早的块：原文没写", "")])
    b.hover(132, rows[0] - 18, 36, 36, "x₀：前段 L1–6（块 1）的输出", [("每一轮都从 x₀ 开始", "")])
    b.bullets = [
        "每轮都从 x₀ 开始，上一轮只经门控的 message 进来；门初值完全挡住 message，所以刚打开循环时每轮都等于不循环模型；训练中门的增益逐渐变大（原文没给数字）。",
        "attention residuals：不把各层输出累加成一条残差流，而是每一层用自己学的权重，混合前面各块的输出作为输入。"
        "块 2 前面只有块 1，所以块 2 的输入就是 x₀（第 2、3 轮再加门控后的 message）；"
        "块 3 每一层的输入是 x₀ 和本轮块 2 输出的加权混合（图中的 Σ）；末块读哪些，原文没写。",
        "为什么分块：24 层分 4 块、每块 6 层，块是 attention residuals 的来源单位。",
        "循环新加的可训练参数：message 的门（形式和粒度原文没写）。循环段 L7–18 各轮共用权重；"
        "attention residuals 每层有一组混合权重，是打开循环前就有还是循环才加的，原文没写。",
        "原文没写：门的粒度、各轮的 KV、末块读哪一轮。",
    ]
    b.legend(rows[-1] + 80, (("fill", PASS, "第 1、2、3 轮（权重各轮共用）"),
                             ("line", ("c1",), "xᵢ（message）：本轮块 2、块 3 的输出，经门并入下一轮"),
                             ("dash", ("ink",), "attention residuals：x₀ 跨块直接送进块 3 的混合"),
                             ("dash", ("ref",), "原文没写的连接")))
    return b


def uploop():
    b = Board("up", 600, "UpLoop（蚂蚁）：每层就地连跑 3 次，第 2 次起乘门")
    b.text(14, 46, "36 层：", "start", "lab")
    chips = (("L1–3 ×1", "chip out"), ("L4 ×3", "chip on"), ("L5 ×3", "chip"), ("…", ""), ("L33 ×3", "chip"), ("L34–36 ×1", "chip out"))
    x = 70
    zoom = None
    for label, cls in chips:
        w = 30 if not cls else 92
        if cls:
            b.rect(x, 28, w, 26, cls, 6)
        b.text(x + w / 2, 46, label, "middle", "lab" if cls == "chip on" else "tk")
        if cls == "chip on":
            zoom = x + w / 2
        x += w + 10
    b.text(x + 6, 46, "首尾各 3 层不循环；中间每层就地连跑 3 次，再交给下一层", "start", "tk")
    b.rect(10, 92, 980, 345, "zoom", 8)
    b.wire([(zoom, 54), (zoom, 92)], "ref", 1, head=False)
    b.text(22, 110, "放大 L4", "start", "lab b")
    rows = (170, 280, 390)
    for i, y in enumerate(rows):
        c = PASS[i]
        h = "x" + sub(i)
        b.text(24, y + 4, "第 %d 次" % (i + 1), "start", "lab b")
        b.node(120, y, 17, h)
        b.joint(160, y)
        b.wire([(137, y), (189, y)])
        b.wire([(160, y), (160, y - 40), (430, y - 40), (430, y - 12)], "ink", 1.2)
        b.rect(190, y - 20, 120, 40, "f-%s soft" % c)
        b.rect(190, y - 20, 120, 40, "bx")
        b.text(250, y + 4, "Norm → Attn", "middle", "lab sm")
        b.joint(465, y)
        b.wire([(465, y), (465, y - 40), (730, y - 40), (730, y - 12)], "ink", 1.2)
        b.rect(490, y - 20, 120, 40, "f-%s soft" % c)
        b.rect(490, y - 20, 120, 40, "bx")
        b.text(550, y + 4, "Norm′ → MLP", "middle", "lab sm")
        for gx, plus, start in ((360, 430, 310), (660, 730, 610)):
            if i:
                b.wire([(start, y), (gx - 16, y)])
                b.node(gx, y, 15, "g", c)
                b.text(gx, y + 33, "初值 0.3", "middle", "tk sm")
                b.wire([(gx + 15, y), (plus - 12, y)])
                b.hover(gx - 16, y - 16, 32, 32, "第 %d 次的门（%s）" % (i + 1, "attention" if gx < 500 else "MLP"), [
                    ("g = sigmoid(8·θ)，θ 逐通道", ""), ("每层、每次、attention 和 MLP 各一份 θ", ""), ("初值 g = 0.3", "")])
            else:
                b.wire([(start, y), (plus - 12, y)])
                b.text(gx, y + 33, "不乘门", "middle", "tk sm")
            b.node(plus, y, 11, "+")
        b.wire([(441, y), (489, y)])
        b.hover(190, y - 20, 120, 40, "第 %d 次：L4 的 attention" % (i + 1), [
            (c, "权重和其他各次共用", ""), ("KV：每次各存一份", "")])
        b.hover(490, y - 20, 120, 40, "第 %d 次：L4 的 MLP" % (i + 1), [(c, "权重和其他各次共用", "")])
        if i < len(rows) - 1:
            b.wire([(741, y), (780, y), (780, y + 55), (120, y + 55), (120, rows[i + 1] - 18)], c, 1.6)
            b.text(450, y + 49, "x%s：第 %d 次的输出，再进一次 L4" % (sub(i + 1), i + 1), "middle", "tk sm")
        else:
            b.wire([(741, y), (800, y)])
            b.text(808, y + 4, "x₃ → L5（同样连跑 3 次）", "start", "lab")
    y = b.notes(462, (
        "第 r 次（r ≥ 2）：x̃ = x + g(attn) ⊙ Attn(Norm(x))，x′ = x̃ + g(mlp) ⊙ MLP(Norm′(x̃))；第 1 次就是原层，不乘门",
        "g = sigmoid(8·θ)，θ 逐通道，每层、每次、attention 和 MLP 各一份；初值 g = 0.3",
        "KV 每次各存一份；推理时改成第 3 次读第 2 次的 KV，20 项平均 58.07 → 58.04；第 2、3 次都读第 1 次的，55.50",
        "不加门 54.60，加门 58.07（不循环 51.90）"))
    b.legend(y + 10, (("fill", PASS, "L4 的第 1、2、3 次（同一套权重）"),
                      ("line", ("c1",), "交给下一次的状态")))
    return b


def closing():
    b = Board("ctl", 548, "Closing the Loop：一个混合标量")
    rows = (124, 254, 384)
    b.bracket(300, 720, 34, "整个 decoder（28 层）都循环，各步共用权重")
    for cx, label in ((360, "L1"), (510, "L2 … L27"), (660, "L28")):
        b.text(cx, 58, label, "middle")
    b.text(14, rows[0] + 4, "embedding")
    b.wire([(84, rows[0]), (131, rows[0])])
    b.node(150, rows[0], 17, "x₀")
    b.wire([(150, rows[0] + 17), (150, rows[1])], "ink", 1.4, head=False)
    b.wire([(150, rows[1]), (150, rows[2])], "ink", 1.4, head=False)
    for i, y in enumerate(rows):
        c = PASS[i]
        n = sub(i + 1)
        if i == 2:
            b.add('<g class="ghost">')
        b.text(172 if i == 0 else 160, y - 30 if i else y + 20, "第 %d 步" % (i + 1), "start", "lab b")
        if i == 0:
            b.wire([(167, y), (299, y)], "ref", 1.4, True)
            b.text(233, y - 8, "第 1 步的输入没写明", "middle", "tk sm")
        else:
            b.joint(150, y)
            b.wire([(150, y), (231, y)])
            b.node(250, y, 18, "x̃", c)
            b.text(258, y - 26, "w 初值 0.99", "start", "tk sm")
            b.wire([(268, y), (299, y)])
            b.hover(232, y - 18, 36, 36, "x̃%s：第 %d 步的输入" % (n, i + 1), [
                ("x̃%s = w·x₀ + (1 − w)·x%s（论文记作 z、e、h）" % (n, sub(i)), ""), ("w = sigmoid(a)，整个模型只有这一个标量", ""),
                ("初值 0.99：几乎只看 x₀，近似把原模型再算一遍", "")])
        for cx in (360, 510, 660):
            b.cell(cx, y, 120, c)
        b.wire([(420, y), (449, y)])
        b.wire([(570, y), (599, y)])
        b.hover(300, y - 28, 420, 56, "第 %d 步：L1–28" % (i + 1), [
            (c, "整个 decoder，各步共用权重", ""), ("只在训练时跑" if i == 2 else "评测时也跑", "")])
        if i < 2:
            b.wire([(720, y), (760, y)], "ink", 1.4, head=False)
            b.text(740, y - 7, "x" + n, "middle", "tk sm")
            b.wire([(760, y), (760, y + 62), (250, y + 62), (250, rows[i + 1] - 19)], c, 1.6)
            b.text(505, y + 56, "x%s：第 %d 步的输出，下一步再和 x₀ 混合" % (n, i + 1), "middle", "tk sm")
        if i == 1:
            b.joint(760, y)
            b.wire([(760, y), (880, y), (880, rows[2] - 23)], "ink", 1.2)
            b.text(820, y - 8, "评测：第 2 步后输出", "middle", "tk sm")
        if i == 2:
            b.wire([(720, y), (849, y)])
            b.text(785, y - 8, "x₃", "middle", "tk sm")
            b.add("</g>")
            b.text(510, y + 50, "第 3 步只在训练时跑", "middle", "tk sm")
    b.rect(850, rows[2] - 22, 130, 44, "bx", 5)
    b.text(915, rows[2] - 3, "LM head", "middle", "lab b")
    b.text(915, rows[2] + 13, "不与 embedding 共享", "middle", "tk sm")
    b.hover(132, rows[0] - 18, 36, 36, "x₀：token embedding（论文记作 e）", [("每一步都再混进来", "")])
    y = b.notes(rows[-1] + 86, (
        "x̃ₜ = w·x₀ + (1 − w)·xₜ₋₁（论文记作 zₜ、e、hₜ₋₁），w = sigmoid(a)：整个模型只有这一个标量，初值 0.99",
        "训练跑 3 步，评测在第 2 步后就输出；LM head 不与 embedding 共享"))
    b.legend(y + 10, (("fill", PASS, "第 1、2、3 步（第 3 步淡色：只在训练时跑）"),
                      ("dash", ("ref",), "原文没写明的连接")))
    return b


def loopres():
    b = Board("lr", 600, "LoopRes：不写回，每个子层做 softmax 读")
    rows = (124, 264, 404)
    b.bracket(305, 735, 34, "循环段（中间 1/2 的层）切成块 A、块 B，跑 3 轮；层权重各轮共用，读的 query 每轮一套")
    left(b, rows[0], (("前段", "tk"), ("前 1/4 层", "tk"), ("（一次）", "tk sm")))
    b.node(150, rows[0], 17, "x₀")
    b.wire([(150, rows[0] + 17), (150, rows[-1] + 50), (800, rows[-1] + 50), (800, rows[-1] + 19)], "ink", 1.4)
    for i, y in enumerate(rows):
        c = PASS[i]
        n = sub(i + 1)
        b.text(172, y + 20, "第 %d 轮" % (i + 1), "start", "lab b")
        if i:
            b.joint(150, y)
            b.joint(150, y - 44)
            b.wire([(150, y - 44), (520, y - 44), (520, y - 13)], "ink", 1.1)
        else:
            b.wire([(150, y - 17), (150, y - 44), (520, y - 44), (520, y - 13)], "ink", 1.1)
        b.text(300, y - 50, "x₀ 每次读都在", "start", "tk sm")
        b.wire([(150 if i else 167, y), (233, y)])
        b.node(250, y, 16, "读", c, "lab b sm")
        b.wire([(266, y), (304, y)])
        b.block(380, y, 150, c, "块 A", "前一半层")
        b.wire([(455, y), (513, y)])
        b.text(484, y - 7, "x" + n + "ᴬ", "middle", "tk sm")
        b.node(530, y, 16, "读", c, "lab b sm")
        b.wire([(546, y), (584, y)])
        b.block(660, y, 150, c, "块 B", "后一半层")
        prev = "" if i == 0 else "、x%sᴬ、x%sᴮ" % (sub(i), sub(i))
        b.hover(234, y - 16, 32, 32, "第 %d 轮块 A 的读" % (i + 1), [
            (c, "读：x₀%s，加本块已累计的更新" % prev, ""),
            ("softmax 加权：logit = 位置键·query + RMSNorm(来源)·query′", ""),
            ("块内每个子层（attention、MLP）都各读一次", "")])
        b.hover(514, y - 16, 32, 32, "第 %d 轮块 B 的读" % (i + 1), [
            (c, "读：x₀%s、x%sᴬ，加本块已累计的更新" % (prev, n), ""),
            ("query 初值 0：一开始各来源等权；位置键 N(0, 1)", "")])
        b.hover(305, y - 28, 150, 56, "第 %d 轮块 A" % (i + 1), [
            (c, "输出 x%sᴬ = 块内各子层更新的累加（从 0 开始）" % n, ""), ("没有贯穿的残差流；每轮各存一份 KV", "")])
        b.hover(585, y - 28, 150, 56, "第 %d 轮块 B" % (i + 1), [(c, "输出 x%sᴮ = 块内各子层更新的累加（从 0 开始）" % n, "")])
        if i < len(rows) - 1:
            b.wire([(380, y + 28), (380, y + 62)], c, 1.6, head=False)
            b.wire([(660, y + 28), (660, y + 62)], c, 1.6, head=False)
            b.wire([(250, y + 62), (800 if i == 1 else 660, y + 62)], c, 1.6, head=False)
            b.wire([(250, y + 62), (250, rows[i + 1] - 17)], c, 1.6)
            b.wire([(540, y + 62), (540, rows[i + 1] - 13)], c, 1.6)
            if i == 1:
                b.wire([(800, y + 62), (800, rows[i + 1] - 19)], c, 1.6)
            b.text(520, y + 56, "x%sᴬ、x%sᴮ：只给第 %d 轮读（窗口 1）" % (n, n, i + 2) if i == 0 else
                   "x₂ᴬ、x₂ᴮ：给第 3 轮读，也给最后一次读", "middle", "tk sm")
        else:
            b.wire([(735, y), (781, y)])
            b.text(758, y - 7, "x" + n + "ᴮ", "middle", "tk sm")
            b.node(800, y, 18, "读")
            b.wire([(818, y), (848, y)])
            b.lines(856, y - 12, (("后段", "tk"), ("后 1/4 层", "tk"), ("（一次）", "tk sm")))
            b.hover(782, y - 18, 36, 36, "最后一次读", [
                ("读：x₀、x₂ᴬ、x₂ᴮ、x₃ᴬ、x₃ᴮ，同样是 softmax 加权", ""), ("结果交给后段（据 LoopRes 代码）", "")])
    b.hover(132, rows[0] - 18, 36, 36, "x₀：前段的输出", [("每一轮的每次读都能读到", "")])
    y = b.notes(rows[-1] + 86, (
        "读 = softmax 加权：logit = 位置键·query + RMSNorm(来源)·query′；query 初值 0（各来源等权），位置键 N(0, 1)",
        "块 A 读 x₀、上一轮的 A、B 和本块已累计的更新；块 B 再加本轮的 A。块内每个子层都各读一次",
        "块的输出是块内各子层更新的累加（每块从 0 开始），没有贯穿的残差流；更早的轮不再读（窗口 1）",
        "最后一轮之后再读一次交给后段：调研里没写，据 LoopRes 代码（loopres_model.py）"))
    b.legend(y + 10, (("fill", PASS, "第 1、2、3 轮"), ("line", ("c1",), "本轮的块输出，只给下一轮读")))
    return b


FIGURES = (
    ("GLM-5.4", "", glm, "依据 Z.ai 的 GLM-5.4 文档和架构图（refs/glm54/）。门的初值、继续训练的 token 数和学习率、是否蒸馏、3 轮以上的结果都没公开。"),
    ("Inkling 2 Mini", "", inkling, "依据 Thinking Machines 的发布文。灰色虚线是原文没写的部分。"),
    ("ELR", "2610.12582", elr, "依据 ELR 论文第 3.1 节。论文的 hᵢₙ、sᵢ、rᵢ 在图里记成 x₀、xᵢ、hᵢ，和 GLM 的图对齐。"),
    ("UpLoop（蚂蚁）", "2610.25004", uploop, "依据 UpLoop（Gated Loop）论文的公式和 6.2 节。和其他几家不同，它循环的是单层，不是一段。"),
    ("Closing the Loop", "2610.00673", closing, "依据 Closing the Loop v2。灰色虚线：第 1 步的输入原文没写明，图里按 x₀（embedding）画。"),
    ("LoopRes", "2611.31094", loopres, "依据 LoopRes 论文和代码（gb300 share/loop_xx/refs/loopres/）。"),
)


def figures():
    out = []
    for name, arxiv, build, caption in FIGURES:
        board = build()
        figure = wrap(board.svg(), WIDTH, caption).replace('<figure class="gain">', '<figure class="gain diag">', 1)
        if board.bullets:
            figure += '<ul class="ps">%s</ul>\n' % "".join("<li>%s</li>" % html.escape(item) for item in board.bullets)
        link = ' <a target="_blank" rel="noopener noreferrer" href="https://arxiv.org/abs/%s">arXiv %s</a>' % (arxiv, arxiv) if arxiv else ""
        out.append("<h4>%s%s</h4>\n%s" % (html.escape(name), link, figure))
    return "".join(out)

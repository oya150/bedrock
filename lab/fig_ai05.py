"""AI 5편 그림 만들기. 실행: python lab/fig_ai05.py  → docs/ai/img/05/*.svg

예시는 1·2편의 보낸 메시지 일곱 개와 "오늘" 다음 점심 몫 하나를 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
점심 몫, 당긴 힘, 틀린 정도는 아래에서 직접 구한다. 그림 1·7의 처음 자리(아무 숫자)는 같은 START 값이고 그림 8의 끝 자리는 3편 임베딩 표의 숫자다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

OUT = outdir("05", "ai")

MSGS = [["오늘", "점심", "뭐", "먹지"], ["오늘", "날씨", "좋다"], ["내일", "점심", "같이", "먹자"],
        ["오늘", "저녁", "뭐", "먹을까"], ["날씨", "뭐", "이래"], ["어제", "뭐", "먹었어"], ["점심", "먹었지"]]
assert sum(len(m) for m in MSGS) == 23  # 낱말마다 문제 하나 (마지막은 (끝))

TARGETS = [100, 0, 0]  # "오늘" 다음 문제 셋(1·2·4번 메시지)에서 점심 몫이 됐어야 할 값


def pulls(w):
    return [t - w for t in TARGETS]


def lost(w):
    """틀린 정도: 문제마다 차이에 차이를 곱해 더한다."""
    return sum(d * d for d in pulls(w))


def walk(rate, n):
    w, out = 0.0, [0.0]
    for _ in range(n):
        w += rate * sum(pulls(w))
        out.append(round(w, 2))
    return out


SMALL = walk(0.2, 4)
BIG = walk(0.6, 3)
assert SMALL == [0, 20, 28, 31.2, 32.48]
assert BIG == [0, 60, 12, 50.4]
assert sum(pulls(20)) == 40 and lost(20) == 7200 and lost(20) - lost(21) == 77
assert lost(28) - lost(29) == 29 and lost(0) == 10000 and lost(28) == 6752


def make(draw, name, y0, y1, x1=12):
    """가로 0~x1, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(0.6 * x1, 0.6 * (y1 - y0), x1, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), x1, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# ── 그림 1: 횟수표 숫자는 세어서, 모델 숫자는 아무 숫자로 ─────────────
START = {"점심": (1, 1), "저녁": (6, 2), "날씨": (8, 4)}  # 아무 숫자로 둔 처음 자리 (그림 1·7 공통, 설명용)
VEC = [("오늘", [3, 8])] + [(wd, list(xy)) for wd, xy in START.items()]


def knobs(ax):
    label(ax, 0.4, 5.6, "횟수표", fs=11.5, ha="left", bold=True)
    cell(ax, 0.4, 4.4, 1.0, 0.5, "오늘", fs=10.5)
    arrow(ax, (1.45, 4.65), (1.8, 4.65), color=GREY, ms=9, lw=1.2)
    for k, (wd, n) in enumerate([("점심", 1), ("날씨", 1), ("저녁", 1)]):
        cell(ax, 1.9 + k * 1.05, 4.4, 0.98, 0.5, f"{wd} {n}", fs=10)
    label(ax, 2.6, 3.6, "세기", fs=11, color=INK)
    ax.plot([5.3, 5.3], [1.4, 5.8], color=GREY, lw=1.0)
    label(ax, 5.8, 5.6, "언어 모델 숫자", fs=11.5, ha="left", bold=True)
    for r, (wd, v) in enumerate(VEC):
        y = 4.8 - r * 0.62
        cell(ax, 5.8, y, 1.0, 0.5, wd, fs=10.5)
        for j, n in enumerate(v):
            cell(ax, 6.95 + j * 0.62, y, 0.55, 0.5, n, hot=True, fs=10.5)
    for r, (wd, v) in enumerate([("물음", [5, 2]), ("이름표", [1, 9])]):
        y = 4.8 - (4 + r) * 0.62 - 0.2
        cell(ax, 5.8, y, 1.0, 0.5, wd, fs=10.5)
        for j, n in enumerate(v):
            cell(ax, 6.95 + j * 0.62, y, 0.55, 0.5, n, hot=True, fs=10.5)
    label(ax, 7.3, y - 0.55, "아무 숫자", fs=11, color=RED, bold=True)


# ── 그림 2: 메시지 한 줄이 문제 네 개 ───────────────────────────────
def quiz(ax):
    m = MSGS[0]
    label(ax, 0.4, 5.75, "문제", fs=11.5, ha="left", bold=True)
    label(ax, 8.6, 5.75, "정답", fs=11.5, ha="left", bold=True)
    for r in range(4):
        y = 4.9 - r * 0.75
        for k in range(r + 1):
            cell(ax, 0.4 + k * 1.15, y, 1.05, 0.55, m[k], fs=11)
        x = 0.4 + (r + 1) * 1.15
        ax.add_patch(Rectangle((x, y), 1.05, 0.55, fc="white", ec=GREY, lw=1.2, ls="--"))
        label(ax, x + 0.52, y + 0.27, "?", fs=11, color=INK)
        ans = m[r + 1] if r < 3 else "(끝)"
        cell(ax, 8.6, y, 1.15, 0.55, ans, hot=True, fs=11)
    label(ax, 6.0, 1.45, "메시지 7개 → 문제 23개", fs=12, color=INK)


# ── 그림 3: 점심 몫 20을 세 문제가 당겨요 ───────────────────────────
BX, BW, B0, B1 = 1.0, 0.7, 1.0, 6.0  # 막대 왼쪽, 너비, 0과 100의 높이


def by(v):
    return B0 + (B1 - B0) * v / 100


def pull(ax):
    label(ax, BX + BW / 2, B1 + 0.75, "점심 몫", fs=11, bold=True)
    ax.add_patch(Rectangle((BX, B0), BW, B1 - B0, fc=NOTE, ec=INK, lw=1.2))
    for v in (0, 100):
        label(ax, BX - 0.15, by(v), str(v), fs=10, ha="right", color=INK)
    ax.add_patch(Rectangle((BX, B0), BW, by(20) - B0, fc=PINK, ec=RED, lw=2))
    label(ax, BX - 0.15, by(20), "20", fs=11, ha="right", color=RED, bold=True)
    rows = [("1번", "점심", 100, "+80", True), ("2번", "날씨", 0, "−20", False), ("4번", "저녁", 0, "−20", False)]
    for k, (no, ans, t, d, up) in enumerate(rows):
        x = 2.9 + k * 1.85
        label(ax, x + 0.6, B1 + 0.75, no, fs=10.5, color=INK)
        cell(ax, x + 0.1, B1 - 0.05, 1.0, 0.5, ans, fs=10.5)
        label(ax, x + 0.6, B1 - 0.35, str(t), fs=10, color=INK)
        col = RED if up else INK
        if up:
            arrow(ax, (x + 0.6, by(20) + 0.05), (x + 0.6, by(100) - 0.7), color=col, ms=14, lw=2.2)
        else:
            arrow(ax, (x + 0.6, by(20) + 0.25), (x + 0.6, by(0) - 0.05), color=col, ms=12, lw=1.6)
        label(ax, x + 1.05, by(20) + (1.2 if up else -0.35), d, fs=11.5, ha="left", color=col, bold=up)
    ax.plot([BX + BW, 8.6], [by(20), by(20)], color=RED, lw=1.0, ls=":")
    label(ax, 9.0, 4.4, "합 +40", fs=12, ha="left")
    label(ax, 9.0, 3.6, "× 0.2 = +8", fs=12, ha="left")
    label(ax, 9.0, 2.8, "20 → 28", fs=13, ha="left", color=RED, bold=True)


# ── 그림 4: 되풀이하면 33 근처에서 멈춰요 ──────────────────────────
def rounds(ax):
    heads = ["차례", "점심 몫", "당긴 힘 합", "고칠 양"]
    xs = [0.4, 1.6, 3.1, 4.9]
    ws = [1.1, 1.4, 1.7, 1.4]
    top = 5.6
    for x, w, h in zip(xs, ws, heads):
        label(ax, x + w / 2, top + 0.3, h, fs=10.5, bold=True)
    for k in range(5):
        w = SMALL[k]
        s = sum(pulls(w))
        y = top - 0.65 * (k + 1)
        vals = [str(k + 1), f"{w:g}" if k < 4 else f"{w:.1f}", f"{s:.1f}".rstrip("0").rstrip("."),
                f"+{0.2 * s:.1f}".rstrip("0").rstrip(".")]
        for x, cw, v in zip(xs, ws, vals):
            cell(ax, x, y, cw, 0.52, v, fs=10.5)
    label(ax, xs[1] + ws[1] / 2, top - 0.65 * 6 + 0.1, "⋮", fs=12, color=INK)
    cell(ax, xs[1], top - 0.65 * 7 + 0.15, ws[1], 0.52, "33 근처", hot=True, fs=10.5)
    # 오른쪽: 횟수표 오늘 줄
    label(ax, 7.3, top + 0.3, "횟수표", fs=10.5, ha="left", bold=True)
    cell(ax, 7.3, 4.6, 1.0, 0.5, "오늘", fs=10.5)
    for k, wd in enumerate(["점심 1", "날씨 1", "저녁 1"]):
        cell(ax, 8.45, 4.6 - k * 0.6, 1.1, 0.5, wd, hot=k == 0, fs=10)
    label(ax, 8.95, 2.35, "3장 중 1장 = 33", fs=11.5, color=RED, bold=True)


# ── 그림 5·6: 틀린 정도의 골짜기 ────────────────────────────────────
def curve_axes(ax, x0, y0, w, h):
    """가로 점심 몫 0~100, 세로 틀린 정도 6000~10000 을 (x0, y0, w, h) 칸에 그린다. 좌표 변환 함수를 돌려준다."""
    lo, hi = 6000, 10400

    def pt(v):
        return x0 + w * v / 100, y0 + h * (lost(v) - lo) / (hi - lo)
    ax.plot([x0, x0 + w], [y0, y0], color=INK, lw=1.2)
    ax.plot([x0, x0], [y0, y0 + h], color=INK, lw=1.2)
    xs = [i / 2 for i in range(0, 141)]
    ax.plot([pt(v)[0] for v in xs], [pt(v)[1] for v in xs], color=GREY, lw=2.2)
    for v in (0, 33, 100):
        label(ax, x0 + w * v / 100, y0 - 0.3, str(v), fs=10, color=INK)
    label(ax, x0 + w / 2, y0 - 0.75, "점심 몫", fs=10.5, color=INK)
    label(ax, x0 - 0.2, y0 + h / 2, "틀린 정도", fs=10.5, color=INK, rotation=90, ha="right")
    return pt


def walk_on(ax, pt, path, numbers=False):
    for a, b in zip(path, path[1:]):
        (xa, ya), (xb, yb) = pt(a), pt(b)
        arrow(ax, (xa, ya + 0.12), (xb, yb + 0.12), color=RED, ms=11, lw=1.5, rad=-0.25)
    for k, v in enumerate(path):
        x, y = pt(v)
        ax.add_patch(Circle((x, y), 0.11, fc=RED, ec=RED, zorder=5))
        if numbers:
            label(ax, x + 0.15, y - 0.3, f"{v:g}", fs=9.5, ha="left", color=RED)


def valley(ax):
    pt = curve_axes(ax, 1.2, 1.0, 9.0, 4.6)
    walk_on(ax, pt, SMALL[:4])
    for v, s in [(0, "10000"), (20, "7200"), (28, "6752")]:
        x, y = pt(v)
        label(ax, x + 0.15, y + 0.35, s, fs=9.5, ha="left", color=INK)
    for v, dx in zip(SMALL[1:4], (0, -0.2, 0.35)):
        x, y = pt(v)
        label(ax, x + dx, y - 0.34, f"{v:g}", fs=9.5, color=RED)


def step(ax):
    label(ax, 3.3, 6.2, "× 0.2", fs=12, bold=True)
    pt = curve_axes(ax, 0.9, 1.0, 4.8, 4.3)
    walk_on(ax, pt, SMALL[:4], numbers=False)
    label(ax, 9.4, 6.2, "× 0.6", fs=12, bold=True, color=RED)
    pt2 = curve_axes(ax, 7.0, 1.0, 4.8, 4.3)
    walk_on(ax, pt2, BIG, numbers=False)
    for v in BIG[1:]:
        x, y = pt2(v)
        label(ax, x, y + 0.35, f"{v:g}", fs=9.5, color=RED)


# ── 그림 7·8: 3편과 같은 모눈 지도에서 임베딩이 당겨지는 쪽 ─────────────
END = {"점심": (2, 6), "저녁": (3, 6), "날씨": (6, 7)}  # 3편 임베딩 표의 숫자
GX0, GY0, GS = 0.9, 0.5, 0.62  # 모눈 원점과 한 칸 크기


def gp(xy):
    return GX0 + xy[0] * GS, GY0 + xy[1] * GS


def grid_map(ax):
    for i in range(10):
        ax.plot([gp((i, 0))[0]] * 2, [gp((0, 0))[1], gp((0, 8))[1]], color=GREY, lw=0.6)
        label(ax, gp((i, 0))[0], GY0 - 0.3, str(i), fs=9, color=INK)
    for j in range(9):
        ax.plot([gp((0, j))[0], gp((9, j))[0]], [gp((0, j))[1]] * 2, color=GREY, lw=0.6)
        label(ax, GX0 - 0.3, gp((0, j))[1], str(j), fs=9, color=INK)


def dot(ax, xy, wd, hot, side="up", dim=False):
    """side: up, down, left, right 쪽에 이름."""
    c = RED if hot else (GREY if dim else INK)
    x, y = gp(xy)
    if dim:
        ax.add_patch(Circle((x, y), 0.16, fc="white", ec=GREY, lw=1.2, ls="--", zorder=5))
    else:
        ax.add_patch(Circle((x, y), 0.13, fc=c, ec=c, zorder=5))
    dx, dy, ha = {"up": (0, 0.36, "center"), "down": (0, -0.36, "center"),
                  "left": (-0.25, 0, "right"), "right": (0.25, 0, "left")}[side]
    label(ax, x + dx, y + dy, wd, fs=11, color=c, bold=hot, ha=ha)


def space1(ax):
    grid_map(ax)
    tags = {"점심": "뭐", "저녁": "뭐", "날씨": "좋다"}
    for wd, xy in START.items():
        hot = wd != "날씨"
        (sx, sy), (tx, ty) = gp(xy), gp(END[wd])
        ex, ey = sx + (tx - sx) * 0.75, sy + (ty - sy) * 0.75
        arrow(ax, (sx, sy), (ex, ey), color=RED if hot else INK, ms=12, lw=1.8 if hot else 1.4)
        tx_, ha = ((sx + ex) / 2 - 0.25, "right") if wd == "점심" else ((sx + ex) / 2 + 0.25, "left")
        label(ax, tx_, (sy + ey) / 2, tags[wd], fs=10.5, ha=ha, color=RED if hot else INK)
        dot(ax, xy, wd, hot, side="right" if wd != "날씨" else "down")


def space2(ax):
    grid_map(ax)
    for wd, xy in START.items():
        dot(ax, xy, "", False, side="up", dim=True)
    for wd, xy in END.items():
        tag = f"{wd} ({xy[0]}, {xy[1]})"
        dot(ax, xy, tag, wd != "날씨", side={"점심": "down", "저녁": "up"}.get(wd, "up"))


# ── 그림 9: 바깥은 비, 모델은 좋다 ──────────────────────────────────
def weather(ax):
    box(ax, 0.4, 2.6, 2.2, 2.4, fc="white", round_=False)
    ax.plot([1.5, 1.5], [2.6, 5.0], color=INK, lw=1.0)
    ax.plot([0.4, 2.6], [3.8, 3.8], color=INK, lw=1.0)
    for x, y in [(0.75, 4.6), (1.2, 4.2), (1.9, 4.65), (2.3, 4.15), (0.8, 3.4), (1.25, 2.95), (1.85, 3.35), (2.25, 2.9)]:
        ax.plot([x, x - 0.12], [y, y - 0.3], color=INK, lw=1.2)
    label(ax, 1.5, 5.4, "바깥", fs=11, bold=True)
    label(ax, 1.5, 2.25, "비", fs=12, color=INK)
    label(ax, 3.3, 5.4, "질문", fs=11, ha="left", bold=True)
    cell(ax, 3.3, 4.3, 3.1, 0.6, "오늘 날씨 어때?", fs=11.5)
    arrow(ax, (6.55, 4.6), (7.2, 4.6), color=GREY, ms=11, lw=1.3)
    label(ax, 7.35, 5.4, "모델의 답", fs=11, ha="left", bold=True)
    for k, wd in enumerate(["오늘", "날씨", "좋다"]):
        cell(ax, 7.35 + k * 1.15, 4.3, 1.05, 0.6, wd, hot=k == 2, fs=11.5)
    label(ax, 3.3, 3.3, "2번 메시지", fs=10.5, ha="left", color=INK)
    for k, wd in enumerate(MSGS[1]):
        cell(ax, 3.3 + k * 1.1, 2.55, 1.0, 0.55, wd, hot=k == 2, fs=11)


if __name__ == "__main__":
    make(knobs, "ai05-knobs-1.svg", 0.7, 6.0)
    make(quiz, "ai05-quiz-1.svg", 1.0, 6.1)
    make(pull, "ai05-pull-1.svg", 0.5, 7.0)
    make(rounds, "ai05-rounds-1.svg", 0.9, 6.2, x1=10.5)
    make(valley, "ai05-valley-1.svg", -0.1, 6.0, x1=11)
    make(step, "ai05-step-1.svg", -0.1, 6.6)
    make(space1, "ai05-space-1.svg", 0.0, 6.0, x1=8)
    make(space2, "ai05-space-2.svg", 0.0, 6.0, x1=8)
    make(weather, "ai05-weather-1.svg", 1.9, 5.8)

"""AI 4편 그림 만들기. 실행: python lab/fig_ai04.py  → docs/ai/img/04/*.svg

예시는 1편의 "내일 점심 뭐" 다음 낱말 맞히기를 편 끝까지 잇는다. 비교 예시는 5번 메시지 "날씨 뭐".
섞는 숫자(내용)는 3편 임베딩 표의 값을 그대로 쓴다. 지도도 3편 지도(가로 0~9, 세로 0~8)와 같다.
물음·이름표 숫자는 이 편에서 정한 값이고 본문과 같다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

OUT = outdir("04", "ai")

WORDS = ["내일", "점심", "뭐"]
QUERY = (1, 1)                                                         # "뭐"의 물음 숫자
KEY = {"내일": (0, 1), "점심": (3, 0), "뭐": (1, 0), "날씨": (3, 0)}     # 이름표 숫자
VAL = {"내일": (2, 2), "점심": (2, 6), "뭐": (6, 3), "날씨": (6, 7)}     # 내용 숫자 = 3편 임베딩
EMB3 = {"오늘": (1, 2), "점심": (2, 6), "뭐": (6, 3), "먹지": (8, 2), "날씨": (6, 7), "내일": (2, 2),
        "같이": (4, 2), "먹자": (8, 1), "저녁": (3, 6)}                    # 3편 지도의 점 아홉 개


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def weights(q, words):
    s = [dot(q, KEY[w]) for w in words]
    return s, [x / sum(s) for x in s]


def mix(words, ws):
    return tuple(round(sum(w * VAL[x][i] for x, w in zip(words, ws)), 2) for i in range(2))


SCORES, W = weights(QUERY, WORDS)
assert SCORES == [1, 3, 1] and W == [0.2, 0.6, 0.2]
MIX_A = mix(WORDS, W)
_, W_B = weights(QUERY, ["날씨", "뭐"])
MIX_B = mix(["날씨", "뭐"], W_B)
assert MIX_A == (2.8, 4.6) and W_B == [0.75, 0.25] and MIX_B == (6.0, 6.0)
_, W_H2 = weights((0, 1), WORDS)
assert W_H2 == [1.0, 0.0, 0.0]


def fmt(v):
    """0.2 → "0.2", 1.0 → "1", 0.0 → "0"."""
    return f"{v:g}"


def vec(v):
    return f"({fmt(v[0])}, {fmt(v[1])})"


def make(draw, name, y0, y1, w=12):
    """가로 0~w, 세로 y0~y1 만 남겨 그린다. 빈 아래쪽이 남지 않게."""
    fig, ax = canvas(7.2 * w / 12, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# ── 그림 1: 앞 낱말 하나만 보기 → 앞 글 다 보기 ─────────────────────
def look(ax):
    for row, (y, all_) in enumerate([(4.2, False), (1.6, True)]):
        label(ax, 0.3, y + 1.15, "1편" if not all_ else "이 글", fs=11, ha="left", bold=True)
        for k, wd in enumerate(WORDS):
            cell(ax, 0.5 + k * 1.6, y, 1.3, 0.6, wd, dim=not all_ and k < 2, fs=12)
        qx = 0.5 + 3 * 1.6 + 1.0
        ax.add_patch(Rectangle((qx, y), 1.3, 0.6, fc="white", ec=RED if all_ else INK, lw=1.8, ls="--"))
        label(ax, qx + 0.65, y + 0.3, "?", fs=13, color=RED if all_ else INK, bold=True)
        for k in range(3):
            if not all_ and k < 2:
                continue
            sx = 0.5 + k * 1.6 + 0.65
            arrow(ax, (sx, y + 0.65), (qx + 0.65, y + 0.68), color=RED if all_ else INK,
                  rad=-0.35 if k < 2 else -0.3, ms=12, lw=1.6)


# ── 그림 2: 1을 나누는 세 가지 ─────────────────────────────────────
def bars(ax, x0, y, ws, hot_k=None, bw=1.6, gap=0.35, hmax=1.3):
    """낱말마다 무게 막대. 막대 아래 낱말, 위에 숫자."""
    for k, (wd, v) in enumerate(zip(WORDS, ws)):
        x = x0 + k * (bw + gap)
        hot = k == hot_k
        ax.plot([x - 0.05, x + bw + 0.05], [y, y], color=INK, lw=1.0)
        if v > 0:
            ax.add_patch(Rectangle((x + 0.25, y), bw - 0.5, v * hmax, fc=RED if hot else PAPER,
                                   ec=RED if hot else INK, lw=1.4))
        label(ax, x + bw / 2, y + v * hmax + 0.2, fmt(round(v, 2)), fs=11, color=RED if hot else "#222", bold=hot)
        label(ax, x + bw / 2, y - 0.25, wd, fs=11, color=RED if hot else "#222")


def weight(ax):
    rows = [("하나만", [0, 0, 1], None), ("똑같이", [1 / 3] * 3, None), ("어텐션", W, 1)]
    for r, (name, ws, hot) in enumerate(rows):
        y = 5.4 - r * 2.35
        label(ax, 1.6, y + 0.5, name, fs=12, ha="right", bold=True, color=RED if hot is not None else "#222")
        bars(ax, 2.1, y, ws, hot)


# ── 그림 3: 무게 × 숫자를 더하기 ───────────────────────────────────
def mixtable(ax):
    cols = [("낱말", 0.4, 1.6), ("무게", 2.1, 1.5), ("임베딩", 3.7, 2.0), ("무게 × 임베딩", 5.8, 2.6)]
    top = 5.0
    for name, x, w in cols:
        label(ax, x + w / 2, top + 0.35, name, fs=11, color=INK, bold=True)
    for r, (wd, w) in enumerate(zip(WORDS, W)):
        y = top - 0.7 - r * 0.7
        prod = (round(w * VAL[wd][0], 2), round(w * VAL[wd][1], 2))
        hot = wd == "점심"
        for (name, x, cw), s in zip(cols, [wd, fmt(w), vec(VAL[wd]), vec(prod)]):
            cell(ax, x, y, cw, 0.6, s, hot=hot, fs=11.5)
    y = top - 0.7 - 3 * 0.7 - 0.2
    ax.plot([0.4, 8.4], [y + 0.72, y + 0.72], color=INK, lw=1.6)
    label(ax, 0.4 + 0.8, y + 0.3, "합", fs=12, bold=True)
    cell(ax, 5.8, y, 2.6, 0.6, vec(MIX_A), hot=True, fs=12.5)


# ── 그림 4: 섞은 숫자를 3편 지도에 찍기 ────────────────────────────
MX, MY, MS = 0.8, 0.8, 0.85  # 원점 자리와 한 칸 길이


def pt(v):
    return MX + v[0] * MS, MY + v[1] * MS


def word_map(ax):
    for t in range(10):
        ax.plot([MX + t * MS] * 2, [MY, MY + 8 * MS], color="#eceef1", lw=0.8, zorder=0)
    for t in range(9):
        ax.plot([MX, MX + 9 * MS], [MY + t * MS] * 2, color="#eceef1", lw=0.8, zorder=0)
    ax.plot([MX, MX + 9 * MS], [MY, MY], color=INK, lw=1.2)
    ax.plot([MX, MX], [MY, MY + 8 * MS], color=INK, lw=1.2)
    for t in range(0, 10):
        label(ax, MX + t * MS, MY - 0.28, str(t), fs=9, color=INK)
    for t in range(1, 9):
        label(ax, MX - 0.25, MY + t * MS, str(t), fs=9, color=INK)
    for wd, v in EMB3.items():
        x, y = pt(v)
        ax.add_patch(Circle((x, y), 0.09, fc="#9aa0a6" if wd != "뭐" else INK, ec="none", zorder=3))
        label(ax, x + 0.15, y + 0.2, wd, fs=10.5 if wd != "뭐" else 11.5, ha="left",
              color="#8a8f95" if wd != "뭐" else "#222", bold=wd == "뭐")
    sx, sy = pt(VAL["뭐"])
    for name, v, dx, dy, ha in [("내일 점심 뭐", MIX_A, 0.0, 0.42, "center"),
                                ("날씨 뭐", MIX_B, 0.25, -0.05, "left")]:
        x, y = pt(v)
        arrow(ax, (sx, sy), (x, y), color=RED, ms=13, lw=1.8, rad=-0.15 if v == MIX_A else 0.0)
        ax.add_patch(Circle((x, y), 0.13, fc=RED, ec=RED, zorder=4))
        label(ax, x + dx, y + dy, f"{name} {vec(v)}", fs=11, ha=ha, color=RED, bold=True)


# ── 그림 5: 낱말마다 숫자 세 벌 ────────────────────────────────────
CARD = ["내일", "점심", "뭐", "날씨"]
QUERIES = {"뭐": QUERY}


def card(ax):
    for k, wd in enumerate(CARD):
        x = 0.4 + k * 2.9
        box(ax, x, 0.6, 2.6, 3.4, fc=PAPER)
        label(ax, x + 1.3, 3.6, wd, fs=13, bold=True)
        rows = [("물음", vec(QUERIES[wd]) if wd in QUERIES else "…"), ("이름표", vec(KEY[wd])), ("내용", vec(VAL[wd]))]
        for r, (name, s) in enumerate(rows):
            y = 2.65 - r * 0.85
            label(ax, x + 0.15, y + 0.28, name, fs=9.5, ha="left", color=INK)
            cell(ax, x + 1.05, y, 1.4, 0.56, s, hot=wd == "뭐" and r == 0, fs=11)


# ── 그림 6: 물음 × 이름표 → 점수 → 무게 ────────────────────────────
def score(ax):
    cell(ax, 0.3, 3.0, 1.6, 0.6, "뭐 " + vec(QUERY), hot=True, fs=11.5)
    label(ax, 1.1, 3.95, "물음", fs=10.5, color=INK)
    label(ax, 4.0, 5.25, "이름표", fs=10.5, color=INK)
    label(ax, 6.6, 5.25, "점수", fs=10.5, color=INK)
    label(ax, 9.9, 5.25, "무게", fs=10.5, color=INK)
    for r, (wd, s, w) in enumerate(zip(WORDS, SCORES, W)):
        y = 4.4 - r * 1.4
        hot = wd == "점심"
        arrow(ax, (1.95, 3.3), (2.95, y + 0.3), color=RED if hot else GREY, ms=11, lw=1.5)
        cell(ax, 3.0, y, 2.0, 0.6, f"{wd} {vec(KEY[wd])}", hot=hot, fs=11.5)
        arrow(ax, (5.05, y + 0.3), (6.05, y + 0.3), color=GREY, ms=10, lw=1.3)
        cell(ax, 6.1, y, 1.0, 0.6, str(s), hot=hot, fs=12)
        arrow(ax, (7.15, y + 0.3), (9.35, y + 0.3), color=GREY, ms=10, lw=1.3)
        label(ax, 8.25, y + 0.55, "÷ 5", fs=10.5, color=INK)
        cell(ax, 9.4, y, 1.0, 0.6, fmt(w), hot=hot, fs=12)
    label(ax, 6.6, 1.25, "1 + 3 + 1 = 5", fs=11.5, color=INK)


# ── 그림 7: 물음 두 개 ─────────────────────────────────────────────
def head(ax):
    for r, (name, ws, hot) in enumerate([(f"물음 1 {vec(QUERY)}", W, 1), (f"물음 2 {vec((0, 1))}", W_H2, 0)]):
        y = 3.2 - r * 2.5
        label(ax, 2.5, y + 0.5, name, fs=11.5, ha="right", bold=True)
        bars(ax, 3.0, y, ws, hot)


# ── 그림 8: 트랜스포머 겹 쌓기 → 제비 통 ───────────────────────────
def stack(ax):
    xs = [0.6 + k * 1.55 for k in range(3)]
    for x, wd in zip(xs, WORDS):
        cell(ax, x, 0.5, 1.3, 0.6, wd, fs=12)
    y = 1.5
    for layer in range(3):
        if layer == 2:
            label(ax, 2.7, y + 0.1, "⋮", fs=15, color=INK)
            y += 0.7
        box(ax, 0.5, y, 4.4, 0.6, fc=PAPER)
        label(ax, 2.7, y + 0.3, "어텐션", fs=11)
        box(ax, 0.5, y + 0.72, 4.4, 0.6, fc="white")
        label(ax, 2.7, y + 1.02, "다듬기", fs=11)
        ax.add_patch(Rectangle((0.3, y - 0.18), 4.8, 1.68, fill=False, ec=GREY, lw=1.0, ls="--"))
        y += 2.0
    top = y - 0.25
    for x in xs:
        cell(ax, x, top, 1.3, 0.6, "", dim=x != xs[2], fs=11)
    cell(ax, xs[2], top, 1.3, 0.6, "뭐", hot=True, fs=12)
    # 제비 통: 가까운 낱말일수록 쪽지가 많다
    bx, by = 6.6, top - 2.6
    box(ax, bx, by, 4.9, 2.2, fc=PAPER)
    label(ax, bx + 2.45, by - 0.35, "제비 통", fs=10.5, color=INK)
    tickets = ["먹지"] * 4 + ["먹을까"] * 3 + ["이래"]
    for i, t in enumerate(tickets):
        tx = bx + 0.25 + (i % 4) * 1.15
        ty = by + 1.25 - (i // 4) * 0.85
        cell(ax, tx, ty, 1.05, 0.55, t, hot=t == "먹지", fs=10.5)
    arrow(ax, (xs[2] + 1.35, top + 0.3), (bx + 0.1, by + 1.7), color=RED, ms=14, lw=2, rad=-0.25)


# ── 그림 9: 낱말마다 앞 낱말을 모두 본다 ───────────────────────────
SEN = ["내일", "점심", "뭐", "먹지"]


def cost(ax):
    gx, gtop, gc = 1.7, 5.0, 0.75
    label(ax, gx + 2 * gc, gtop + 0.95, "보는 낱말 →", fs=10, color=INK)
    for i, wd in enumerate(SEN):
        label(ax, gx - 0.12, gtop - (i + 1) * gc + gc / 2, wd, fs=11, ha="right")
        label(ax, gx + i * gc + gc / 2, gtop + 0.3, wd, fs=10.5)
        label(ax, gx + 4 * gc + 0.25, gtop - (i + 1) * gc + gc / 2, str(i + 1), fs=11, ha="left", color=RED, bold=True)
    for i in range(4):
        for j in range(4):
            on = j <= i
            ax.add_patch(Rectangle((gx + j * gc, gtop - (i + 1) * gc), gc, gc, fc=RED if on else "white",
                                   ec="white" if on else GREY, lw=1.5 if on else 1.0))
    label(ax, gx + 2 * gc, gtop - 4 * gc - 0.5, "1 + 2 + 3 + 4 = 10", fs=12, color=RED, bold=True)
    label(ax, 6.4, 3.1, "8 낱말", fs=12, ha="left", color=INK, bold=True)
    label(ax, 6.4, 2.4, "1 + 2 + … + 8 = 36", fs=12, ha="left", color=INK)


if __name__ == "__main__":
    make(look, "ai04-look-1.svg", 1.2, 6.2, w=9.5)
    make(weight, "ai04-weight-1.svg", 0.4, 7.2, w=8.5)
    make(mixtable, "ai04-mix-1.svg", 1.6, 5.7, w=9)
    make(word_map, "ai04-map-1.svg", 0.2, 8.0, w=9.4)
    make(card, "ai04-card-1.svg", 0.4, 4.2)
    make(score, "ai04-score-1.svg", 0.9, 5.6, w=11)
    make(head, "ai04-head-1.svg", 0.3, 5.0, w=9.2)
    make(stack, "ai04-stack-1.svg", 0.2, 9.0)
    make(cost, "ai04-cost-1.svg", 1.3, 6.4, w=10)

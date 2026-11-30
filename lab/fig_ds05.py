"""분산 시스템 5편 그림 만들기. 실행: python lab/fig_ds05.py  → docs/distributed/img/05/*.svg

예시는 갈래 공통 빵집 주문 앱. 민지(1)가 단팥빵 1개를 주문하고 1초 뒤 식빵 1개로 바꾼다.
두 요청은 주문 처리(102)를 돌리는 두 컴퓨터 처리1·처리2가 나눠 받고 처리2의 시계는 2초 늦다.
그림 안 글씨는 낱말과 숫자만 둔다. 화살표는 요청·답이 어디로 가는지만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("05", "distributed")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.25, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def lane(ax, y, name, x0=2.2, x1=13.2, hot=False):
    """컴퓨터 하나의 시간 줄. 왼쪽에서 오른쪽으로 시간이 흐른다."""
    label(ax, x0 - 0.2, y, name, fs=11.5, ha="right", bold=True, color=RED if hot else "#222")
    ax.plot([x0, x1], [y, y], color=GREY, lw=2)


def dot(ax, x, y, n, hot=False, r=0.34):
    """시간 줄 위의 일 하나와 그 번호."""
    ax.add_patch(Circle((x, y), r, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.2 if hot else 1.6,
                        zorder=5))
    label(ax, x, y, str(n), fs=11.5, color=RED if hot else "#222", bold=True, zorder=6)


def msg(ax, a, b, color=INK, lw=1.8):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=color, lw=lw, zorder=4,
                                 shrinkA=12, shrinkB=12))


# ── 그림 1: 도착한 차례로 정하면 나중에 고친 것이 지워져요 ─────────────
def arrive(ax):
    label(ax, 3.0, 5.35, "장부1에 도착한 차례", fs=11.5, bold=True)
    cell(ax, 0.6, 4.2, 0.7, 0.7, "1", fs=11)
    cell(ax, 1.4, 4.2, 4.0, 0.7, "식빵", fs=11)
    cell(ax, 0.6, 3.4, 0.7, 0.7, "2", fs=11)
    cell(ax, 1.4, 3.4, 4.0, 0.7, "단팥빵", fs=11)
    # 아래: 도착 차례로 정하면
    label(ax, 3.25, 2.65, "도착 차례로", fs=11, color=INK, ha="left")
    cell(ax, 1.6, 1.1, 2.8, 0.85, "단팥빵", hot=True, fs=12)
    cross(ax, 4.65, 1.52, r=0.22)
    arrow(ax, (3.0, 3.3), (3.0, 2.05), ms=13)
    # 오른쪽: 실제 차례
    box(ax, 7.6, 1.1, 4.0, 3.8, fc=NOTE)
    label(ax, 9.6, 4.45, "민지가 한 일", fs=11.5, bold=True)
    cell(ax, 7.9, 3.15, 3.4, 0.75, "13:00:03  단팥빵 주문", fs=10.5)
    cell(ax, 7.9, 2.15, 3.4, 0.75, "13:00:04  식빵으로 바꿈", fs=10.5)
    label(ax, 9.6, 1.5, "남아야 할 것  식빵", fs=10.5, color=INK)


# ── 그림 2: 같은 순간에도 시계는 서로 달라요 ──────────────────────────
def clocks(ax):
    names = [("처리1", "13:00:04", False), ("처리2", "13:00:02", True), ("장부1", "13:00:05", False)]
    for k, (s, t, hot) in enumerate(names):
        x = 0.5 + k * 3.7
        box(ax, x, 0.9, 3.1, 2.3, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2.2 if hot else 1.8)
        label(ax, x + 1.55, 2.65, s, fs=12, bold=True, color=RED if hot else "#222")
        cell(ax, x + 0.35, 1.25, 2.4, 0.8, t, hot=hot, fs=13)
    ax.plot([0.3, 11.4], [3.75, 3.75], color=INK, lw=1.4, ls="--")
    label(ax, 5.85, 4.15, "실제로는 모두 13:00:04", fs=11.5, color=INK)


# ── 그림 3: 시각 서버에 물어도 답은 오는 동안 낡아요 ─────────────────
def sync(ax):
    lane(ax, 3.6, "처리2", x1=11.5)
    lane(ax, 1.0, "시각 서버", x1=11.5)
    x_ask, x_ans = 3.2, 9.2
    ax.plot([x_ask, x_ask], [3.6, 4.4], color=INK, lw=1.2)
    ax.plot([x_ans, x_ans], [3.6, 4.4], color=INK, lw=1.2)
    arrow(ax, (x_ask, 4.25), (x_ans, 4.25), ms=12, lw=1.2, style="<|-|>")
    label(ax, (x_ask + x_ans) / 2, 4.65, "0.5초", fs=11.5, bold=True)
    msg(ax, (x_ask, 3.6), (6.2, 1.0))
    msg(ax, (6.2, 1.0), (x_ans, 3.6))
    label(ax, 4.0, 2.3, "몇 시?", fs=11, color=INK)
    label(ax, 8.6, 2.3, "13:00:04", fs=11.5, color=INK, bold=True)
    # 서버가 답을 적은 때는 이 사이 어딘가
    ax.add_patch(Rectangle((x_ask, 0.55), x_ans - x_ask, 0.9, fc=PINK, ec=RED, lw=1.8, ls="--", zorder=1, alpha=0.6))
    label(ax, 10.1, 0.45, "이 사이 어디쯤?", fs=11, color=RED, bold=True, ha="left")


# ── 그림 4: 늦게 고친 쪽이 더 이른 시각을 받아요 ──────────────────────
def lww(ax):
    lane(ax, 4.6, "민지 휴대폰")
    lane(ax, 2.9, "처리1")
    lane(ax, 1.2, "처리2", hot=True)
    # 실제 시각 눈금
    ax.plot([2.2, 13.2], [0.1, 0.1], color=INK, lw=1.4)
    for x, t in [(4.5, "13:00:03"), (9.5, "13:00:04")]:
        ax.plot([x, x], [0.0, 0.2], color=INK, lw=1.4)
        label(ax, x, -0.35, t, fs=10.5, color=INK)
        ax.plot([x, x], [0.2, 4.6], color=GREY, lw=1.0, ls=":")
    label(ax, 2.0, -0.35, "실제 시각", fs=10.5, color=INK, ha="right")
    msg(ax, (4.5, 4.6), (5.2, 2.9))
    label(ax, 3.9, 3.9, "단팥빵 주문", fs=10.5, color=INK)
    msg(ax, (9.5, 4.6), (10.2, 1.2), color=RED, lw=2.2)
    label(ax, 8.6, 3.9, "식빵으로 바꿈", fs=10.5, color=RED)
    cell(ax, 5.5, 2.25, 3.2, 0.6, "단팥빵 13:00:03", fs=10.5)
    cell(ax, 10.5, 0.55, 3.2, 0.6, "식빵 13:00:02", hot=True, fs=10.5)


# ── 그림 5: 장부는 더 늦은 시각을 남겨서 바꾼 주문이 사라져요 ─────────
def lost(ax):
    label(ax, 2.6, 4.8, "같은 칸에 온 두 쓰기", fs=11.5, bold=True)
    cell(ax, 0.6, 3.6, 4.0, 0.75, "단팥빵 13:00:03", fs=11)
    cell(ax, 0.6, 2.6, 4.0, 0.75, "식빵 13:00:02", hot=True, fs=11)
    ax.plot([0.75, 4.45], [2.97, 2.97], color=RED, lw=2.2)
    label(ax, 4.95, 2.97, "버림", fs=11, color=RED, bold=True, ha="left")
    label(ax, 4.95, 3.97, "남김", fs=11, color=INK, ha="left")
    arrow(ax, (6.0, 3.3), (7.0, 3.3), ms=15)
    for k, s in enumerate(["장부1", "장부2", "장부3"]):
        y = 4.2 - k * 1.25
        label(ax, 7.85, y + 0.37, s, fs=11, bold=True, ha="right")
        cell(ax, 8.05, y, 3.7, 0.75, "민지  단팥빵 1", hot=True, fs=11)
    label(ax, 9.9, 0.75, "식빵은 어디에도 없음", fs=11, color=RED, bold=True)


# ── 그림 6: 컴퓨터마다 번호만 올리면 둘 사이 차례는 몰라요 ──────────────
def counter(ax):
    lane(ax, 3.4, "처리1")
    lane(ax, 1.2, "처리2", hot=True)
    for k in range(1, 6):
        dot(ax, 2.2 + k * 1.5, 3.4, k)
    label(ax, 2.2 + 5 * 1.5, 4.25, "민지 단팥빵", fs=10.5, color=INK)
    dot(ax, 3.7, 1.2, 1)
    dot(ax, 2.2 + 6.5 * 1.5, 1.2, 2, hot=True)
    label(ax, 2.2 + 6.5 * 1.5, 0.35, "민지 식빵", fs=10.5, color=RED)
    label(ax, 12.4, 2.3, "2 < 5", fs=14, color=RED, bold=True)


# ── 그림 7: 받은 번호보다 크게 올리면 바꾼 주문이 더 큰 번호를 받아요 ──
def lamport(ax):
    lane(ax, 4.4, "처리1")
    lane(ax, 2.6, "민지 휴대폰")
    lane(ax, 0.8, "처리2")
    for k in range(1, 6):
        dot(ax, 1.9 + k * 1.1, 4.4, k)
    dot(ax, 3.7, 0.8, 1)
    # 처리1의 5 → 휴대폰 → 처리2
    x5 = 1.9 + 5 * 1.1
    msg(ax, (x5, 4.4), (x5 + 1.6, 2.6), color=RED, lw=2.2)
    label(ax, x5 + 1.25, 3.75, "5", fs=12, color=RED, bold=True, ha="left")
    ax.add_patch(Rectangle((x5 + 1.45, 2.45), 0.3, 0.3, fc=RED, ec=RED, zorder=5))
    msg(ax, (x5 + 2.4, 2.6), (x5 + 4.0, 0.8), color=RED, lw=2.2)
    label(ax, x5 + 3.65, 1.95, "5", fs=12, color=RED, bold=True, ha="left")
    dot(ax, x5 + 4.0, 0.8, 6, hot=True)
    label(ax, x5 + 4.0, 0.0, "민지 식빵", fs=10.5, color=RED)
    label(ax, 6.7, -0.05, "큰 쪽 5 + 1", fs=11, color=RED, bold=True)
    arrow(ax, (7.85, -0.05), (x5 + 3.55, 0.6), color=RED, ms=11, lw=1.2, rad=0.15)
    label(ax, x5, 5.2, "민지 단팥빵", fs=10.5, color=INK)


# ── 그림 8: 이어진 길이 없는 두 일은 번호 차례가 실제 차례와 달라요 ─────
def unrelated(ax):
    lane(ax, 3.2, "처리1")
    lane(ax, 1.4, "처리2")
    ax.plot([2.2, 13.2], [0.3, 0.3], color=INK, lw=1.4)
    for x, t in [(4.5, "13:20:03"), (10.0, "13:20:05")]:
        ax.plot([x, x], [0.2, 0.4], color=INK, lw=1.4)
        label(ax, x, -0.15, t, fs=10.5, color=INK)
        ax.plot([x, x], [0.4, 3.2], color=GREY, lw=1.0, ls=":")
    label(ax, 2.0, -0.15, "실제 시각", fs=10.5, color=INK, ha="right")
    dot(ax, 4.5, 3.2, 12, hot=True)
    label(ax, 4.5, 4.0, "준호 주문", fs=10.5, color=INK)
    dot(ax, 10.0, 1.4, 8, hot=True)
    label(ax, 10.0, 2.2, "서연 주문", fs=10.5, color=INK)
    label(ax, 7.25, 2.3, "주고받은 것 없음", fs=11, color=INK)


# ── 그림 9: 시계와 번호가 알려 주는 것 ───────────────────────────────
ROWS = [("알려 주는 것", "몇 시 몇 분", "무엇이 먼저"),
        ("컴퓨터마다", "조금씩 어긋남", "받을 때 맞춰 올림"),
        ("쓰는 곳", "손님 화면의 시각", "쓰기의 차례")]
COLS = [(0.3, 2.9), (3.35, 3.5), (7.0, 3.7)]


def versus(ax):
    for (x, w), s in zip(COLS, ["", "시계", "논리 시계"]):
        cell(ax, x, 3.3, w, 0.7, s, fc=LIGHT, fs=11.5)
    for r, row in enumerate(ROWS):
        y = 2.5 - r * 0.85
        for (x, w), s in zip(COLS, row):
            cell(ax, x, y, w, 0.75, s, hot=r == 0, fs=10.5)


if __name__ == "__main__":
    make(arrive, "ds05-arrive.svg", 12.0, 5.7, 0.8)
    make(clocks, "ds05-clocks.svg", 11.6, 4.5, 0.6)
    make(sync, "ds05-sync.svg", 12.6, 5.0, 0.1)
    make(lww, "ds05-lww.svg", 13.9, 5.0, -0.7)
    make(lost, "ds05-lost.svg", 12.0, 5.2, 0.4)
    make(counter, "ds05-counter.svg", 13.4, 4.3, 0.0)
    make(lamport, "ds05-lamport.svg", 13.0, 5.6, -0.4)
    make(unrelated, "ds05-unrelated.svg", 13.4, 4.4, -0.5)
    make(versus, "ds05-vs.svg", 10.9, 4.2, 0.6)

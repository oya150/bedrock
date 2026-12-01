"""동시성 6편 그림 만들기. 실행: python lab/fig_cc06.py  → docs/concurrency/img/06/*.svg

예시는 주문 처리(102) 안의 일꾼 1·2와 같이 쓰는 값 "매출"과 표시 "다 씀"이다.
일꾼 1이 매출을 적고 다 씀을 켜면 일꾼 2가 다 씀을 보고 매출을 읽는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "값이 옮겨 가는 길" 하나로만 쓴다. 그림 8의 빨간 화살표는 락을 거쳐 값이 건너가는 길이다.
여기 그린 늦게 보임과 순서 바뀜은 파이썬에서 재현한 것이 아니다. 일반 원리를 걸음 표로 그린 것이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("06", "concurrency")


def make(draw, name, y0, y1, xmax=12):
    """가로 0~xmax, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(0.6 * xmax, 0.6 * (y1 - y0), xmax, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), xmax, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.22, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


# ── 걸음 표: 걸음, 일꾼 1, 일꾼 2, 매출, 다 씀 ──────────────────────────
TX = [0.3, 1.3, 4.4, 7.5, 9.5]
TW = [0.9, 3.0, 3.0, 1.9, 1.9]
HEAD = ["걸음", "일꾼 1", "일꾼 2", "매출", "다 씀"]
ROW_H, ROW_GAP = 0.65, 0.2


def steps(ax, rows, hot=(), top=None):
    """rows=[(일꾼1, 일꾼2, 매출, 다 씀)]. 걸음 번호는 1부터 붙인다. hot={(줄, 칸)} 칸은 0=걸음."""
    n = len(rows)
    top = top if top is not None else n * (ROW_H + ROW_GAP) + 0.3
    for c in range(5):
        label(ax, TX[c] + TW[c] / 2, top + 0.35, HEAD[c], fs=11, color=INK, bold=True)
    for r, row in enumerate(rows):
        y = top - (r + 1) * (ROW_H + ROW_GAP) + ROW_GAP
        for c, s in enumerate((str(r + 1),) + tuple(row)):
            if s == "":
                ax.add_patch(Rectangle((TX[c], y), TW[c], ROW_H, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, TX[c], y, TW[c], ROW_H, s, hot=(r, c) in hot, fs=11)
    return top


def rows_top(n):
    return n * (ROW_H + ROW_GAP) + 0.3


# ── 그림 1: 적은 차례대로 보일 때 ─────────────────────────────────────
PLAN = [("매출 14000 쓰기", "", "14000", "꺼짐"),
        ("다 씀 켜기", "", "14000", "켜짐"),
        ("", "다 씀 읽기 켜짐", "14000", "켜짐"),
        ("", "매출 읽기 14000", "14000", "켜짐")]


def plan(ax):
    steps(ax, PLAN, hot={(3, 2)})


# ── 그림 3: 코어 옆 임시 자리와 캐시 ──────────────────────────────────
def cache(ax):
    for k, (x, name) in enumerate([(0.6, "코어 1"), (6.6, "코어 2")]):
        box(ax, x, 3.6, 4.8, 1.5, fc=PAPER, round_=False)
        label(ax, x + 0.2, 4.8, name, fs=11.5, ha="left", bold=True)
        label(ax, x + 1.2, 4.2, f"일꾼 {k + 1}", fs=11, color=INK)
    # 쓴 값이 줄 서는 임시 자리는 코어 1에만 그린다. 코어 2에 옛 사본은 두지 않는다.
    label(ax, 3.9, 4.85, "임시 자리", fs=10, color=RED)
    cell(ax, 3.0, 3.9, 1.8, 0.6, "켜짐", hot=True, fs=11)
    # 코어마다 있는 캐시는 서로 값을 맞추므로 상자 하나로 줄여 그린다.
    box(ax, 0.6, 0.5, 10.8, 1.4, fc=NOTE, round_=False)
    label(ax, 0.8, 1.6, "캐시", fs=11.5, ha="left", bold=True)
    label(ax, 4.9, 1.05, "다 씀", fs=11, color=INK, ha="right")
    cell(ax, 5.1, 0.75, 1.8, 0.6, "꺼짐", fs=11)
    arrow(ax, (3.9, 3.8), (5.3, 1.45), color=GREY, ms=12, lw=1.4, style="-|>")
    label(ax, 3.9, 2.55, "나중에", fs=10, color=GREY)
    arrow(ax, (6.7, 1.45), (9.4, 3.8), color=INK, ms=12, lw=1.4)
    label(ax, 8.55, 2.55, "읽기", fs=10, color=INK)


# ── 그림 2: 켜 두었는데 계속 꺼짐으로 읽어요 ──────────────────────────
STALE = [("매출 14000 쓰기", "", "14000", "꺼짐"),
         ("다 씀 켜기", "", "14000", "켜짐"),
         ("", "다 씀 읽기 꺼짐", "14000", "켜짐"),
         ("", "다 씀 읽기 꺼짐", "14000", "켜짐"),
         ("", "다 씀 읽기 꺼짐", "14000", "켜짐")]


def stale(ax):
    steps(ax, STALE, hot={(2, 2), (3, 2), (4, 2)})


# ── 그림 4: 한 번만 읽도록 바뀐 기다림 ───────────────────────────────
def hoist(ax):
    label(ax, 2.9, 4.6, "짠 코드", fs=11.5, color=INK, bold=True)
    label(ax, 9.1, 4.6, "바뀐 코드", fs=11.5, color=RED, bold=True)
    # 왼쪽: 반복 안에서 읽기
    box(ax, 0.6, 1.2, 4.6, 2.9, fc=PAPER, round_=False)
    label(ax, 0.85, 3.75, "반복", fs=11, ha="left", bold=True)
    cell(ax, 1.4, 2.6, 3.4, 0.65, "다 씀 읽기", fs=11)
    cell(ax, 1.4, 1.6, 3.4, 0.65, "꺼짐이면 다시", fs=11)
    arrow(ax, (5.6, 2.65), (6.4, 2.65), color=GREY, ms=12, lw=1.5)
    # 오른쪽: 반복 밖으로 나간 읽기
    cell(ax, 7.2, 3.35, 3.8, 0.65, "다 씀 읽기 한 번", hot=True, fs=11)
    box(ax, 6.8, 0.4, 4.6, 2.6, fc=PAPER, round_=False)
    label(ax, 7.05, 2.65, "반복", fs=11, ha="left", bold=True)
    cell(ax, 7.6, 1.6, 3.4, 0.65, "꺼짐이면 다시", fs=11)
    label(ax, 9.3, 0.95, "다시 안 읽음", fs=10.5, color=RED)


# ── 그림 5: 일꾼 1 혼자 보면 차례를 바꿔도 결과가 같아요 ───────────────
def swap(ax):
    label(ax, 2.9, 4.5, "적은 차례", fs=11.5, color=INK, bold=True)
    label(ax, 9.1, 4.5, "바꾼 차례", fs=11.5, color=RED, bold=True)
    cell(ax, 0.9, 3.3, 4.0, 0.65, "1  매출 14000 쓰기", fs=11)
    cell(ax, 0.9, 2.4, 4.0, 0.65, "2  다 씀 켜기", fs=11)
    cell(ax, 7.1, 3.3, 4.0, 0.65, "1  다 씀 켜기", hot=True, fs=11)
    cell(ax, 7.1, 2.4, 4.0, 0.65, "2  매출 14000 쓰기", hot=True, fs=11)
    arrow(ax, (5.3, 2.95), (6.7, 2.95), color=GREY, ms=12, lw=1.5)
    for x in (0.9, 7.1):
        label(ax, x + 0.1, 1.55, "끝난 다음", fs=10, ha="left", color=INK)
        cell(ax, x, 0.6, 1.95, 0.65, "14000", fs=11)
        cell(ax, x + 2.05, 0.6, 1.95, 0.65, "켜짐", fs=11)
        label(ax, x + 0.97, 0.35, "매출", fs=9.5, color=INK)
        label(ax, x + 3.02, 0.35, "다 씀", fs=9.5, color=INK)


# ── 그림 6: 다른 스레드 눈에는 순서가 바뀌어 보여요 ────────────────────
REORDER = [("다 씀 켜기", "", "10000", "켜짐"),
           ("", "다 씀 읽기 켜짐", "10000", "켜짐"),
           ("", "매출 읽기 10000", "10000", "켜짐"),
           ("매출 14000 쓰기", "", "14000", "켜짐")]


def reorder(ax):
    steps(ax, REORDER, hot={(0, 1), (2, 2)})


# ── 그림 7: 락을 풀고 잡으면 앞에 쓴 것이 보여요 ──────────────────────
LOCKED = [("락 잡기", "", "10000", "꺼짐"),
          ("매출 14000 쓰기", "", "14000", "꺼짐"),
          ("다 씀 켜기", "", "14000", "켜짐"),
          ("락 풀기", "", "14000", "켜짐"),
          ("", "락 잡기", "14000", "켜짐"),
          ("", "다 씀 읽기 켜짐", "14000", "켜짐"),
          ("", "매출 읽기 14000", "14000", "켜짐")]


def locked(ax):
    steps(ax, LOCKED, hot={(3, 1), (4, 2), (6, 2)})


# ── 그림 8: 읽는 쪽도 락을 잡아야 약속이 이어져요 ──────────────────────
def column(ax, x, first, items, hot=()):
    """걸음 first 부터 아래로 칸을 쌓는다. 걸음 k 의 칸 아래 y 는 4.0 - k*0.8."""
    for k, s in enumerate(items):
        cell(ax, x, 4.0 - (first + k) * 0.8, 2.6, 0.6, s, hot=(first + k) in hot, fs=10.5)


def reader(ax):
    label(ax, 3.0, 5.25, "읽는 쪽도 락", fs=11.5, color=INK, bold=True)
    label(ax, 9.1, 5.25, "읽는 쪽은 락 없이", fs=11.5, color=INK, bold=True)
    ax.plot([6.15, 6.15], [-0.9, 5.4], color=GREY, lw=1.0, ls="--")
    for x0 in (0.3, 6.4):
        label(ax, x0 + 1.3, 4.85, "일꾼 1", fs=10.5, color=INK)
        label(ax, x0 + 4.3, 4.85, "일꾼 2", fs=10.5, color=INK)
    column(ax, 0.3, 0, ["락 잡기", "매출 쓰기", "다 씀 켜기", "락 풀기"], hot=(3,))
    column(ax, 3.3, 4, ["락 잡기", "다 씀 읽기", "매출 읽기"], hot=(4,))
    arrow(ax, (2.95, 1.75), (3.25, 1.15), color=RED, ms=13, lw=1.8)
    column(ax, 6.4, 0, ["락 잡기", "매출 쓰기", "다 씀 켜기", "락 풀기"])
    column(ax, 9.4, 4, ["다 씀 읽기", "매출 읽기"])
    ax.plot([9.05, 9.35], [1.75, 1.15], color=GREY, lw=1.5, ls="--")
    cross(ax, 9.75, 1.85)


if __name__ == "__main__":
    make(plan, "cc06-plan.svg", 0.0, rows_top(len(PLAN)) + 0.7)
    make(cache, "cc06-cache.svg", 0.2, 5.4)
    make(stale, "cc06-stale.svg", 0.0, rows_top(len(STALE)) + 0.7)
    make(hoist, "cc06-hoist.svg", 0.1, 5.0)
    make(swap, "cc06-swap.svg", 0.0, 4.9)
    make(reorder, "cc06-reorder.svg", 0.0, rows_top(len(REORDER)) + 0.7)
    make(locked, "cc06-lock.svg", 0.0, rows_top(len(LOCKED)) + 0.7)
    make(reader, "cc06-reader.svg", -1.0, 5.6)

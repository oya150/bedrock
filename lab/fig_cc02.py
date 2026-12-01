"""동시성 2편 그림 만들기. 실행: python lab/fig_cc02.py  → docs/concurrency/img/02/*.svg

예시는 주문 처리(102) 안의 일꾼 스레드 셋과 같이 쓰는 칸 "오늘 주문 수", "식빵 재고"를 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "일꾼이 움직이는 길" 하나로만 쓴다.
걸음 표는 운영체제 4편 그림 7·8과 같은 꼴(걸음, 일꾼 1, 일꾼 2, 칸 값)로 그린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("02", "concurrency")


def make(draw, name, y0, y1):
    """가로 0~12, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(7.2, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def worker(ax, x, y, name, hot=False, off=False, fs=10.5):
    """일꾼 한 명. (x, y)는 몸통 아래 가운데."""
    ec = RED if hot else (GREY if off else INK)
    fc = PINK if hot else (LIGHT if off else "white")
    ax.add_patch(FancyBboxPatch((x - 0.32, y), 0.64, 0.5, boxstyle="round,pad=0.05", fc=fc, ec=ec, lw=1.6))
    ax.add_patch(Circle((x, y + 0.8), 0.22, fc=fc, ec=ec, lw=1.6))
    label(ax, x, y - 0.3, name, fs=fs, color=RED if hot else (GREY if off else "#222"), bold=hot)


def key(ax, x, y, color=INK, s=1.0):
    """열쇠 하나. (x, y)는 고리 가운데."""
    ax.add_patch(Circle((x, y), 0.17 * s, fc="white", ec=color, lw=2.0))
    ax.plot([x + 0.17 * s, x + 0.75 * s], [y, y], color=color, lw=2.4)
    for dx in (0.5, 0.68):
        ax.plot([x + dx * s, x + dx * s], [y, y - 0.15 * s], color=color, lw=2.4)


def proc(ax, x, y, w, h, title):
    ax.add_patch(Rectangle((x, y), w, h, fc=PAPER, ec=INK, lw=1.8))
    label(ax, x + 0.2, y + h - 0.3, title, fs=11.5, ha="left", bold=True)


def room(ax, x, y, w, h, hot=True):
    """임계 구역 방. 왼쪽 벽 가운데에 문 자리를 비운다."""
    ec = RED if hot else INK
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else NOTE, ec="none"))
    ax.plot([x, x, x + w, x + w, x], [y + h * 0.18, y, y, y + h, y + h], color=ec, lw=2.2)
    ax.plot([x, x], [y + h, y + h * 0.62], color=ec, lw=2.2)
    label(ax, x + w / 2, y + h + 0.3, "임계 구역", fs=11, color=ec, bold=True)


# ── 그림 1: 열쇠를 쥔 일꾼만 임계 구역에 ─────────────────────────────
def keyscene(ax):
    proc(ax, 0.3, 0.3, 11.4, 5.0, "102 주문 처리")
    room(ax, 5.6, 0.9, 5.6, 3.2, hot=False)
    cell(ax, 8.2, 2.9, 2.7, 0.6, "오늘 주문 수  5", fs=10.5)
    worker(ax, 6.9, 1.7, "일꾼 1")
    key(ax, 7.45, 2.05, color=RED, s=0.8)
    label(ax, 7.85, 2.5, "열쇠", fs=10.5, color=RED, bold=True)
    for k, x in enumerate((1.4, 3.3)):
        worker(ax, x, 1.7, f"일꾼 {k + 2}")
    label(ax, 2.35, 3.55, "기다림", fs=11, color=INK)
    arrow(ax, (4.0, 2.2), (5.45, 2.2), color=GREY, ms=12, lw=1.4)


# ── 걸음 표 ─────────────────────────────────────────────────────────
RX = [0.3, 1.5, 4.6, 7.7]  # 걸음, 일꾼 1, 일꾼 2, 칸 값
RW = [1.0, 2.9, 2.9, 3.2]


def step_table(ax, head, steps, hot, top=5.25):
    """steps=[(걸음, 일꾼1, 일꾼2, 칸 값)]. hot={(줄, 칸)}. dim={(줄, 칸)}은 회색."""
    for c in range(4):
        label(ax, RX[c] + RW[c] / 2, top, head[c], fs=11, color=INK, bold=True)
    for r, row in enumerate(steps):
        y = top - 0.95 - r * 0.85
        for c in range(4):
            s = row[c]
            if s == "":
                ax.add_patch(Rectangle((RX[c], y), RW[c], 0.65, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, RX[c], y, RW[c], 0.65, s, hot=(r, c) in hot, dim=s == "기다림" and (r, c) not in hot, fs=11)


HEAD_COUNT = ["걸음", "일꾼 1", "일꾼 2", "오늘 주문 수"]
HEAD_STOCK = ["걸음", "일꾼 1", "일꾼 2", "식빵 재고"]


def steps_lock(ax):
    step_table(ax, HEAD_COUNT, [("1", "락 잡기", "", "5"),
                                ("2", "읽기 5", "락 잡기", "5"),
                                ("3", "6 쓰기", "기다림", "6"),
                                ("4", "락 풀기", "기다림", "6"),
                                ("5", "", "읽기 6", "6"),
                                ("6", "", "7 쓰기", "7"),
                                ("7", "", "락 풀기", "7")], {(1, 2), (5, 2), (5, 3), (6, 3)}, top=7.0)


# ── 그림 3: 풀기를 빼먹으면 ─────────────────────────────────────────
def forget(ax):
    for side, x0 in (("풀기 빠짐", 0.2), ("with lock:", 6.2)):
        bad = x0 < 1
        label(ax, x0 + 2.8, 5.1, side, fs=11.5, color=RED if bad else INK, bold=True)
        ax.add_patch(Rectangle((x0, 0.3), 5.6, 4.4, fc=PAPER, ec=INK, lw=1.4))
        room(ax, x0 + 2.7, 1.0, 2.6, 2.4, hot=bad)
        if bad:
            worker(ax, x0 + 3.6, 1.6, "일꾼 1", off=True)
            label(ax, x0 + 3.6, 2.4, "✗", fs=18, color=RED, bold=True)
            key(ax, x0 + 4.2, 3.0, color=RED, s=0.7)
            worker(ax, x0 + 1.2, 1.6, "일꾼 2", hot=True)
            label(ax, x0 + 1.2, 3.95, "계속 기다림", fs=10.5, color=RED, bold=True)
        else:
            worker(ax, x0 + 1.0, 1.6, "일꾼 1", off=True)
            label(ax, x0 + 1.0, 3.95, "끝남", fs=10.5, color=GREY)
            worker(ax, x0 + 3.8, 1.6, "일꾼 2")
            key(ax, x0 + 4.35, 1.95, color=INK, s=0.7)
            arrow(ax, (x0 + 1.9, 1.95), (x0 + 3.1, 1.95), color=GREY, ms=12, lw=1.4)


# ── 그림 4: 넓게 잡기와 좁게 잡기의 시간 ─────────────────────────────
def timeline(ax):
    X0, SC = 2.0, 30.0  # 0초 자리, 1초 = 30 (0.3초 = 9)
    tx = lambda t: X0 + t * SC  # noqa: E731
    ax.add_patch(Rectangle((tx(0.0), 7.55), 0.5, 0.35, fc=PINK, ec=RED, lw=1.8))
    label(ax, tx(0.0) + 0.65, 7.72, "락 쥠", fs=10, ha="left")
    ax.add_patch(Rectangle((tx(0.0) + 2.4, 7.55), 0.5, 0.35, fc=LIGHT, ec=GREY, lw=1.0, hatch="///"))
    label(ax, tx(0.0) + 3.05, 7.72, "락 기다림", fs=10, ha="left")
    ax.add_patch(Rectangle((tx(0.0) + 5.4, 7.55), 0.5, 0.35, fc=NOTE, ec=INK, lw=1.2))
    label(ax, tx(0.0) + 6.05, 7.72, "장부 답 기다림", fs=10, ha="left")

    def row(y, name, parts):
        label(ax, 0.3, y + 0.25, name, fs=10.5, ha="left")
        for t0, t1, kind in parts:
            if kind == "hold":
                ax.add_patch(Rectangle((tx(t0), y), (t1 - t0) * SC, 0.5, fc=PINK, ec=RED, lw=1.8))
            elif kind == "wait":
                ax.add_patch(Rectangle((tx(t0), y), (t1 - t0) * SC, 0.5, fc=LIGHT, ec=GREY, lw=1.0, hatch="///"))
            else:
                ax.add_patch(Rectangle((tx(t0), y), (t1 - t0) * SC, 0.5, fc=NOTE, ec=INK, lw=1.2))

    label(ax, 0.3, 6.85, "넓게", fs=11.5, ha="left", color=RED, bold=True)
    row(6.0, "일꾼 1", [(0.0, 0.1, "hold")])
    row(5.3, "일꾼 2", [(0.0, 0.1, "wait"), (0.1, 0.2, "hold")])
    row(4.6, "일꾼 3", [(0.0, 0.2, "wait"), (0.2, 0.3, "hold")])
    label(ax, 0.3, 3.65, "좁게", fs=11.5, ha="left", bold=True)
    row(2.8, "일꾼 1", [(0.0, 0.1, "io"), (0.1, 0.006 + 0.1, "hold")])
    row(2.1, "일꾼 2", [(0.0, 0.1, "io"), (0.1, 0.106, "wait"), (0.106, 0.112, "hold")])
    row(1.4, "일꾼 3", [(0.0, 0.1, "io"), (0.1, 0.112, "wait"), (0.112, 0.118, "hold")])
    for t in (0.0, 0.1, 0.2, 0.3):
        ax.plot([tx(t), tx(t)], [0.95, 7.2], color=GREY, lw=0.8, ls=":")
        label(ax, tx(t), 0.7, f"{t:g}초", fs=10, color=INK)
    ax.plot([tx(0.3), tx(0.3)], [4.5, 6.6], color=RED, lw=2.0)
    ax.plot([tx(0.118), tx(0.118)], [1.3, 3.4], color=INK, lw=2.0)


# ── 그림 5·6: 식빵 재고 보기와 빼기 ──────────────────────────────────
def split_bad(ax):
    step_table(ax, HEAD_STOCK, [("1", "락 · 보기 1", "", "1"),
                                ("2", "", "락 · 보기 1", "1"),
                                ("3", "락 · 빼기", "", "0"),
                                ("4", "", "락 · 빼기", "-1")], {(1, 2), (3, 3)})


def split_good(ax):
    step_table(ax, HEAD_STOCK, [("1", "락 잡기", "", "1"),
                                ("2", "보기 1", "락 잡기", "1"),
                                ("3", "빼기", "기다림", "0"),
                                ("4", "락 풀기", "기다림", "0"),
                                ("5", "", "보기 0", "0"),
                                ("6", "", "다 팔림", "0")], {(4, 2), (5, 2)}, top=6.15)


# ── 그림 7: 락 하나만 빠져도 ─────────────────────────────────────────
def bypass(ax):
    proc(ax, 0.3, 0.3, 11.4, 5.0, "102 주문 처리")
    room(ax, 4.6, 0.9, 4.0, 3.2, hot=False)
    cell(ax, 5.9, 2.9, 2.5, 0.6, "오늘 주문 수", hot=True, fs=10.5)
    worker(ax, 5.6, 1.5, "일꾼 1")
    key(ax, 6.15, 1.85, color=INK, s=0.8)
    worker(ax, 2.0, 1.5, "일꾼 2")
    label(ax, 2.0, 2.85, "기다림", fs=10.5, color=INK)
    worker(ax, 10.3, 1.5, "일꾼 3", hot=True)
    label(ax, 10.3, 2.85, "취소", fs=10.5, color=RED, bold=True)
    arrow(ax, (10.1, 3.0), (8.5, 3.2), color=RED, ms=13, lw=1.8, rad=0.25)


# ── 그림 8: 주문 하나의 걸음과 락 범위 ───────────────────────────────
def scope(ax):
    steps = ["값 매기기", "재고 보고 빼기", "주문 수 올리기", "장부에 적고 답 기다리기"]
    xs = [0.3, 2.6, 5.4, 8.2]
    ws = [2.1, 2.6, 2.6, 3.5]
    for k, (x, w, s) in enumerate(zip(xs, ws, steps)):
        cell(ax, x, 1.0, w, 0.8, s, hot=k in (1, 2), fs=10.5)
    ax.plot([2.6, 2.6, 8.0, 8.0], [2.05, 2.3, 2.3, 2.05], color=RED, lw=2.2)
    label(ax, 5.3, 2.65, "락", fs=11.5, color=RED, bold=True)
    label(ax, 1.35, 0.55, "맡은 주문만", fs=10, color=INK)
    label(ax, 9.95, 0.55, "0.1초", fs=10, color=INK)


if __name__ == "__main__":
    make(keyscene, "cc02-key.svg", 0.1, 5.5)
    make(steps_lock, "cc02-steps-lock.svg", 0.7, 7.4)
    make(forget, "cc02-forget.svg", 0.1, 5.5)
    make(timeline, "cc02-time.svg", 0.4, 8.1)
    make(split_bad, "cc02-split-bad.svg", 1.0, 5.6)
    make(split_good, "cc02-split-good.svg", 0.7, 6.5)
    make(bypass, "cc02-bypass.svg", 0.1, 5.5)
    make(scope, "cc02-scope.svg", 0.2, 3.0)

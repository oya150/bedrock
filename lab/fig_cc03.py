"""동시성 3편 그림 만들기. 실행: python lab/fig_cc03.py  → docs/concurrency/img/03/*.svg

예시는 계좌 이체다. 스레드 A는 a→b, 스레드 B는 b→a로 보내며 a 락과 b 락을 반대 순서로 잡는다.
스레드는 이름을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다.
화살표는 이 편에서 "무엇을 기다리는지" 하나로만 쓴다. 락을 쥐고 있는 것은 머리 없는 굵은 선이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Arc, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("03", "concurrency")


def make(draw, name, w, y0, y1):
    """가로 0~w, 세로 y0~y1 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thread(ax, cx, cy, name, hot=False, off=False, w=2.0, h=0.8):
    """스레드 하나: 이름을 단 둥근 네모. (cx, cy)는 가운데."""
    ec = RED if hot else (GREY if off else INK)
    fc = PINK if hot else (LIGHT if off else "white")
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.08", fc=fc, ec=ec, lw=1.8))
    label(ax, cx, cy, name, fs=12, color=ec if (hot or off) else "#222", bold=hot)


def padlock(ax, x, y, color=INK):
    """자물쇠 표시. (x, y)는 몸통 아래 가운데."""
    ax.add_patch(Arc((x, y + 0.3), 0.3, 0.42, theta1=0, theta2=180, color=color, lw=1.8))
    ax.add_patch(Rectangle((x - 0.21, y), 0.42, 0.32, fc="white", ec=color, lw=1.6))


# 가운데 락 둘
LX, LW, LH = 4.6, 2.8, 0.9
LOCK_Y = {"a": 3.4, "b": 1.4}


def lock(ax, k, hot=False, dim=False):
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else NOTE)
    y = LOCK_Y[k]
    ax.add_patch(Rectangle((LX, y), LW, LH, fc=fc, ec=ec, lw=2.2 if hot else 1.2))
    padlock(ax, LX + 0.6, y + LH / 2 - 0.2, color=ec)
    label(ax, LX + 1.1, y + LH / 2, f"{k} 락", fs=12.5, ha="left", color=ec if (hot or dim) else "#222", bold=hot)


def edge_pt(k, side):
    return (LX - 0.08 if side == "L" else LX + LW + 0.08, LOCK_Y[k] + LH / 2)


def hold(ax, src, k, side, color=INK):
    """쥐고 있음: 머리 없는 굵은 선."""
    end = edge_pt(k, side)
    ax.plot([src[0], end[0]], [src[1], end[1]], color=color, lw=3.4, solid_capstyle="round")


def wait(ax, src, k, side, color=RED):
    """기다림: 화살표."""
    arrow(ax, src, edge_pt(k, side), color=color, lw=2.4, ms=16)


A_XY, B_XY = (1.4, 2.85), (10.6, 2.85)   # 스레드 A, B 가운데
A_EDGE, B_EDGE = (2.5, 2.85), (9.5, 2.85)


# ── 그림 1: 서로가 쥔 락을 기다리는 고리 ─────────────────────────────
def cycle(ax):
    lock(ax, "a", hot=True)
    lock(ax, "b", hot=True)
    thread(ax, *A_XY, "스레드 A")
    thread(ax, *B_XY, "스레드 B")
    hold(ax, A_EDGE, "a", "L")
    wait(ax, A_EDGE, "b", "L")
    hold(ax, B_EDGE, "b", "R")
    wait(ax, B_EDGE, "a", "R")
    label(ax, 3.3, 4.1, "쥠", fs=11, color=INK)
    label(ax, 3.3, 1.55, "기다림", fs=11, color=RED, bold=True)
    label(ax, 8.7, 4.1, "기다림", fs=11, color=RED, bold=True)
    label(ax, 8.7, 1.55, "쥠", fs=11, color=INK)


# ── 그림 2: 고리 밖의 스레드 C도 멈춰요 ──────────────────────────────
def spread(ax):
    lock(ax, "a", hot=True)
    lock(ax, "b", dim=True)
    thread(ax, *A_XY, "스레드 A", off=True)
    thread(ax, *B_XY, "스레드 B", off=True)
    hold(ax, A_EDGE, "a", "L", color=GREY)
    wait(ax, A_EDGE, "b", "L", color=GREY)
    hold(ax, B_EDGE, "b", "R", color=GREY)
    wait(ax, B_EDGE, "a", "R", color=GREY)
    cx = LX + LW / 2
    thread(ax, cx, 5.6, "스레드 C", hot=True)
    arrow(ax, (cx, 5.12), (cx, LOCK_Y["a"] + LH + 0.08), color=RED, lw=2.4, ms=16)
    label(ax, cx + 0.3, 4.75, "기다림", fs=11, color=RED, bold=True, ha="left")
    label(ax, 13.6, 4.9, "기다리는 이체", fs=11.5, color=RED, bold=True)
    for k, s in enumerate(["a → c", "b → d", "a → d"]):
        cell(ax, 12.6, 3.9 - k * 0.8, 2.0, 0.65, s, hot=True, fs=11)
    label(ax, 13.6, 1.4, "⋮", fs=14, color=RED)


# ── 그림 3: 모두 a 락부터 잡아요 ─────────────────────────────────────
def same_order(ax):
    lock(ax, "a", hot=True)
    lock(ax, "b", dim=True)
    thread(ax, 1.4, 3.85, "스레드 A")
    thread(ax, 10.6, 3.85, "스레드 B", hot=True)
    hold(ax, (2.5, 3.85), "a", "L")
    wait(ax, (9.5, 3.85), "a", "R")
    label(ax, 3.3, 4.45, "쥠", fs=11, color=INK)
    label(ax, 8.7, 4.45, "기다림", fs=11, color=RED, bold=True)
    label(ax, 10.6, 3.05, "쥔 것 없음", fs=10.5, color=RED)
    label(ax, LX + LW / 2, 0.75, "a 락 먼저 · b 락 다음", fs=12, color=INK)


if __name__ == "__main__":
    make(cycle, "cc03-cycle.svg", 12.0, 1.0, 4.7)
    make(spread, "cc03-spread.svg", 14.8, 1.0, 6.3)
    make(same_order, "cc03-same-order.svg", 12.0, 0.3, 4.7)

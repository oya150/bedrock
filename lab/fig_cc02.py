"""동시성 2편 그림 만들기. 실행: python lab/fig_cc02.py  → docs/concurrency/img/02/*.svg

스레드는 "스레드 A" 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 본문과 같은 이름(락, 임계 구역, count)을 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "스레드가 움직이는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

OUT = outdir("02", "concurrency")


def make(draw, name, y0, y1):
    fig, ax = canvas(7.2, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thread(ax, x, y, name, w=2.0, h=0.8):
    box(ax, x, y, w, h, fc="white", ec=INK, lw=1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True)


def key(ax, x, y, color=RED, s=1.0):
    """열쇠 하나. (x, y)는 고리 가운데."""
    ax.add_patch(Circle((x, y), 0.17 * s, fc="white", ec=color, lw=2.0))
    ax.plot([x + 0.17 * s, x + 0.75 * s], [y, y], color=color, lw=2.4)
    for dx in (0.5, 0.68):
        ax.plot([x + dx * s, x + dx * s], [y, y - 0.15 * s], color=color, lw=2.4)


# ── 그림 1: 락을 쥔 스레드만 임계 구역에 ───────────────────────────────
def keyscene(ax):
    x, y, w, h = 5.0, 0.4, 6.6, 3.6
    ax.add_patch(Rectangle((x, y), w, h, fc=NOTE, ec="none"))
    ax.plot([x, x, x + w, x + w, x], [y + h * 0.25, y, y, y + h, y + h], color=INK, lw=2.2)
    ax.plot([x, x], [y + h, y + h * 0.7], color=INK, lw=2.2)
    label(ax, x + w / 2, y + h + 0.35, "임계 구역", fs=12, color=INK, bold=True)
    cell(ax, 9.0, 2.6, 2.2, 0.7, "count", fs=12)
    thread(ax, 6.0, 1.4, "스레드 A")
    key(ax, 6.4, 2.65)
    label(ax, 7.55, 2.65, "락", fs=12, color=RED, bold=True, ha="left")
    thread(ax, 0.6, 1.4, "스레드 B", w=2.2)
    label(ax, 1.7, 2.65, "기다림", fs=11, color=INK)
    arrow(ax, (2.95, 1.8), (4.75, 1.8), color=GREY, ms=13, lw=1.5)


# ── 그림 2: 넓게 잡기와 좁게 잡기의 시간 ───────────────────────────────
def scope(ax):
    X0, SC = 2.2, 30.0  # 0초 자리, 1초 = 30 (0.3초 = 9)
    tx = lambda t: X0 + t * SC  # noqa: E731

    def bar(x0, x1, y, kind):
        if kind == "hold":
            ax.add_patch(Rectangle((x0, y), x1 - x0, 0.5, fc=PINK, ec=RED, lw=1.8))
        elif kind == "wait":
            ax.add_patch(Rectangle((x0, y), x1 - x0, 0.5, fc=LIGHT, ec=GREY, lw=1.0, hatch="///"))
        else:
            ax.add_patch(Rectangle((x0, y), x1 - x0, 0.5, fc=NOTE, ec=INK, lw=1.2))

    for k, (kind, name) in enumerate((("hold", "락 쥠"), ("wait", "락 기다림"), ("io", "응답 기다림"))):
        lx = 2.2 + k * 3.2
        bar(lx, lx + 0.5, 7.55, kind)
        label(ax, lx + 0.65, 7.8, name, fs=10, ha="left")

    def row(y, name, parts):
        label(ax, 0.3, y + 0.25, name, fs=10.5, ha="left")
        for t0, t1, kind in parts:
            bar(tx(t0), tx(t1), y, kind)

    label(ax, 0.3, 6.85, "넓게", fs=11.5, ha="left", color=RED, bold=True)
    row(6.0, "스레드 A", [(0.0, 0.1, "hold")])
    row(5.3, "스레드 B", [(0.0, 0.1, "wait"), (0.1, 0.2, "hold")])
    row(4.6, "스레드 C", [(0.0, 0.2, "wait"), (0.2, 0.3, "hold")])
    label(ax, 0.3, 3.65, "좁게", fs=11.5, ha="left", bold=True)
    row(2.8, "스레드 A", [(0.0, 0.1, "io"), (0.1, 0.106, "hold")])
    row(2.1, "스레드 B", [(0.0, 0.1, "io"), (0.1, 0.106, "wait"), (0.106, 0.112, "hold")])
    row(1.4, "스레드 C", [(0.0, 0.1, "io"), (0.1, 0.112, "wait"), (0.112, 0.118, "hold")])
    for t in (0.0, 0.1, 0.2, 0.3):
        ax.plot([tx(t), tx(t)], [0.95, 7.2], color=GREY, lw=0.8, ls=":")
        label(ax, tx(t), 0.7, f"{t:g}초", fs=10, color=INK)
    ax.plot([tx(0.3), tx(0.3)], [4.5, 6.6], color=RED, lw=2.0)
    ax.plot([tx(0.118), tx(0.118)], [1.3, 3.4], color=INK, lw=2.0)


if __name__ == "__main__":
    make(keyscene, "cc02-key.svg", 0.2, 4.5)
    make(scope, "cc02-scope.svg", 0.4, 8.1)

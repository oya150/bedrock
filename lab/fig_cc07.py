"""동시성 7편 그림 만들기. 실행: python lab/fig_cc07.py  → docs/concurrency/img/07/*.svg

예시는 이 편 안에서 세운 "요청 12개"와 스레드 3개짜리 풀이다.
스레드는 "스레드 A" 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다.
화살표는 이 편에서 "요청이 옮겨 가는 길" 하나로만 쓴다. 강조색은 빨강 하나.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("07", "concurrency")


def make(draw, name, y0, y1, w=12, inch=7.2):
    """가로 0~w, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(inch, inch / w * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thread(ax, x, y, s, w=1.3, h=0.55, hot=False, fs=10):
    """스레드 하나: 라벨 단 둥근 네모."""
    box(ax, x, y, w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.6)
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else "#222", bold=hot)


def queue_row(ax, x, y, items, w=0.75, h=0.55, fs=10):
    """큐: 요청 상자를 가로로 늘어놓는다."""
    for k, s in enumerate(items):
        cell(ax, x + k * w, y, w, h, s, fs=fs)
    return x + len(items) * w


# ── 그림 1: 요청마다 만들기 vs 스레드 풀 ─────────────────────────────
def pool(ax):
    label(ax, 2.7, 6.0, "요청마다 만들기", fs=11.5, bold=True)
    label(ax, 8.9, 6.0, "스레드 풀", fs=11.5, color=RED, bold=True)
    for k in range(12):
        r, c = divmod(k, 3)
        thread(ax, 0.6 + c * 1.45, 4.85 - r * 0.85, "스레드", w=1.25, fs=9)
    label(ax, 2.7, 1.0, "요청 12  →  스레드 12", fs=11)
    ax.plot([5.6, 5.6], [0.7, 6.2], color=GREY, lw=1.0, ls=":")
    ax.add_patch(Rectangle((6.0, 1.55), 5.8, 3.95, fc=PAPER, ec=RED, lw=1.8))
    label(ax, 6.2, 5.2, "풀", fs=10.5, ha="left", color=RED, bold=True)
    label(ax, 7.5, 4.4, "큐", fs=10.5)
    queue_row(ax, 6.3, 3.6, ["7", "6", "5", "4"], w=0.6, fs=9.5)
    for k, s in enumerate(["스레드 A", "스레드 B", "스레드 C"]):
        y = 4.5 - k * 1.1
        thread(ax, 9.9, y, s, w=1.6, hot=True)
        arrow(ax, (8.75, 3.88), (9.85, y + 0.28), color=RED, ms=12, lw=1.6)
    label(ax, 8.9, 1.0, "요청 12  →  스레드 3", fs=11, color=RED)


# ── 그림 2: 계산 0.1초 + 기다림 0.3초면 스레드 넷이 코어 하나를 채워요 ──
def size(ax):
    x0, u = 2.0, 1.15            # 0.1초 = u
    for r, s in enumerate(["스레드 A", "스레드 B", "스레드 C", "스레드 D"]):
        y = 4.6 - r * 0.8
        label(ax, x0 - 0.2, y + 0.27, s, fs=10, ha="right")
        for k in range(8):
            if k % 4 == r:
                cell(ax, x0 + k * u, y, u, 0.55, "계산", fs=9)
            else:
                ax.add_patch(Rectangle((x0 + k * u, y), u, 0.55, fc=LIGHT, ec=GREY, lw=0.8))
    ax.add_patch(Rectangle((x0 + 5.6 * u, 5.35), 0.45, 0.3, fc=LIGHT, ec=GREY, lw=0.8))
    label(ax, x0 + 5.6 * u + 0.6, 5.5, "기다림", fs=9.5, ha="left", color=INK)
    ax.plot([x0, x0 + 8 * u], [1.95, 1.95], color=GREY, lw=1.0, ls=":")
    label(ax, x0 - 0.2, 1.27, "코어 1", fs=10.5, ha="right", color=RED, bold=True)
    for k in range(8):
        cell(ax, x0 + k * u, 1.0, u, 0.55, "ABCD"[k % 4], hot=True, fs=10)
    for k, s in [(0, "0"), (4, "0.4초"), (8, "0.8초")]:
        ax.plot([x0 + k * u] * 2, [0.75, 0.9], color=GREY, lw=1.0)
        label(ax, x0 + k * u, 0.5, s, fs=9, color=INK)


# ── 그림 3: 큐가 꽉 차면 늦추기 / 거절 ────────────────────────────────
def full(ax):
    for x0, title, result, call in [(0.3, "늦추기", "기다림", "put"),
                                    (6.3, "거절", "queue.Full", "put_nowait")]:
        label(ax, x0 + 2.6, 5.3, title, fs=11.5, bold=True)
        label(ax, x0 + 0.2, 4.3, "큐 (3자리)", fs=9.5, ha="left", color=INK)
        queue_row(ax, x0 + 0.2, 3.4, ["3", "4", "5"], w=0.8, fs=10)
        ax.add_patch(Rectangle((x0 + 3.7, 3.4), 0.95, 0.55, fc=PINK, ec=RED, lw=2.0, ls="--"))
        label(ax, x0 + 4.17, 3.67, "6", fs=10.5, color=RED, bold=True)
        arrow(ax, (x0 + 4.17, 3.35), (x0 + 4.17, 2.4), color=RED, ms=12, lw=1.6)
        box(ax, x0 + 3.07, 1.6, 2.2, 0.7, fc="white", ec=RED, lw=1.5)
        label(ax, x0 + 4.17, 1.95, result, fs=9.5, color=RED)
        label(ax, x0 + 1.4, 1.95, call, fs=10.5, color=INK)
    ax.plot([6.0, 6.0], [1.2, 5.6], color=GREY, lw=1.0, ls=":")


if __name__ == "__main__":
    make(pool, "cc07-pool.svg", 0.6, 6.4)
    make(size, "cc07-size.svg", 0.2, 5.8)
    make(full, "cc07-full.svg", 1.2, 5.7)

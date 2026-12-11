"""동시성 5편 그림 만들기. 실행: python lab/fig_cc05.py  → docs/concurrency/img/05/*.svg

예시는 이 편 안에서 세운 공유 변수 count 하나와 스레드 A·B·C다.
스레드는 "스레드 A" 라벨을 단 둥근 네모로 그린다. 사람 모양은 그리지 않는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다.
화살표는 이 편에서 "다음에 일어나는 일" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("05", "concurrency")


def make(draw, name, y0, y1, xmax=12):
    """가로 0~xmax, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(0.6 * xmax, 0.6 * (y1 - y0), xmax, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), xmax, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thread(ax, x, y, name, hot=False, off=False, w=1.4, h=0.7):
    """스레드 하나. (x, y)는 왼쪽 아래."""
    ec = RED if hot else (GREY if off else INK)
    fc = PINK if hot else (LIGHT if off else "white")
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.25", fc=fc, ec=ec, lw=1.6))
    label(ax, x + w / 2, y + h / 2, name, fs=10.5, color=RED if hot else (GREY if off else "#222"), bold=hot)


# ── 그림 1: CAS 한 번, 값이 그대로일 때와 이미 바뀌었을 때 ──────────────
def cas_once(ax):
    label(ax, 1.4, 4.35, "보내기 전", fs=11, color=INK, bold=True)
    label(ax, 5.1, 4.35, "CAS 한 번", fs=11, color=INK, bold=True)
    label(ax, 8.8, 4.35, "보낸 뒤", fs=11, color=INK, bold=True)
    rows = [("count 5", "5이면 6으로", "count 6", "바꿈", False),
            ("count 6", "5이면 6으로", "count 6", "실패", True)]
    for r, (a, cmd, b, res, hot) in enumerate(rows):
        y = 3.0 - r * 1.6
        cell(ax, 0.4, y, 2.0, 0.8, a, hot=hot, fs=12)
        arrow(ax, (2.5, y + 0.4), (3.1, y + 0.4), color=GREY, ms=12, lw=1.5)
        cell(ax, 3.2, y, 3.8, 0.8, cmd, fs=12)
        arrow(ax, (7.1, y + 0.4), (7.7, y + 0.4), color=GREY, ms=12, lw=1.5)
        cell(ax, 7.8, y, 2.0, 0.8, b, fs=12)
        label(ax, 10.8, y + 0.4, res, fs=12, color=RED if hot else INK, bold=True)


# ── 그림 2: 실패하면 다시 하는 고리 ──────────────────────────────────
def loop(ax):
    ys = 2.4
    cell(ax, 0.4, ys, 2.2, 0.8, "읽기", fs=12)
    cell(ax, 3.4, ys, 2.2, 0.8, "1 더하기", fs=12)
    cell(ax, 6.4, ys, 2.4, 0.8, "CAS", fs=12)
    cell(ax, 9.9, ys, 1.6, 0.8, "끝", fs=12)
    arrow(ax, (2.65, ys + 0.4), (3.35, ys + 0.4), color=INK, ms=13, lw=1.6)
    arrow(ax, (5.65, ys + 0.4), (6.35, ys + 0.4), color=INK, ms=13, lw=1.6)
    arrow(ax, (8.85, ys + 0.4), (9.85, ys + 0.4), color=INK, ms=13, lw=1.6)
    label(ax, 9.35, ys + 0.95, "바꿈", fs=10.5, color=INK)
    ax.plot([7.6, 7.6], [ys - 0.05, 1.1], color=RED, lw=1.9)
    ax.plot([7.6, 1.5], [1.1, 1.1], color=RED, lw=1.9)
    arrow(ax, (1.5, 1.1), (1.5, ys - 0.05), color=RED, ms=14, lw=1.9)
    label(ax, 4.6, 0.75, "실패 · 다시", fs=11, color=RED, bold=True)


# ── 그림 3: 락은 재우고 CAS는 다시 해요 ──────────────────────────────
def side(ax):
    for x0, title in [(0.2, "락"), (6.2, "CAS")]:
        box(ax, x0, 1.2, 5.6, 3.0, fc=PAPER, round_=False)
        label(ax, x0 + 0.25, 3.85, title, fs=11.5, ha="left", bold=True)
    # 왼쪽: 락
    thread(ax, 0.5, 2.3, "스레드 A")
    label(ax, 1.2, 1.75, "들어감", fs=10.5, color=INK)
    for x, n in [(2.3, "B"), (4.1, "C")]:
        thread(ax, x, 2.3, f"스레드 {n}", off=True)
        label(ax, x + 0.7, 1.75, "잠듦", fs=10.5, color=GREY)
        label(ax, x + 1.2, 3.3, "z z", fs=11, color=GREY, bold=True)
    # 오른쪽: CAS
    thread(ax, 6.5, 2.3, "스레드 A")
    label(ax, 7.2, 1.75, "바꿈", fs=10.5, color=INK)
    for x, n in [(8.3, "B"), (10.1, "C")]:
        thread(ax, x, 2.3, f"스레드 {n}", hot=True)
        label(ax, x + 0.7, 1.75, "다시", fs=10.5, color=RED, bold=True)
        arrow(ax, (x + 1.1, 3.35), (x + 0.3, 3.35), color=RED, ms=11, lw=1.5, rad=0.9)


# ── 그림 4: 함께 덤비는 스레드가 늘면 CAS가 늘어요 ────────────────────
def tries(ax):
    data = [("스레드 1개", 1, 1), ("스레드 2개", 2, 3), ("스레드 3개", 3, 6)]
    label(ax, 3.0, 5.55, "올린 수", fs=11, color=INK, bold=True)
    label(ax, 8.4, 5.55, "보낸 CAS", fs=11, color=INK, bold=True)
    for r, (name, up, tr) in enumerate(data):
        y = 4.4 - r * 1.5
        label(ax, 0.2, y + 0.35, name, fs=11, ha="left", bold=True)
        hot = r == 2
        for k in range(up):
            cell(ax, 2.0 + k * 0.7, y, 0.6, 0.7, "", fs=10)
        label(ax, 2.0 + up * 0.7 + 0.15, y + 0.35, str(up), fs=11.5, ha="left", color=INK)
        for k in range(tr):
            cell(ax, 5.8 + k * 0.7, y, 0.6, 0.7, "", hot=k >= up, fs=10)
        label(ax, 5.8 + tr * 0.7 + 0.15, y + 0.35, str(tr), fs=11.5, ha="left",
              color=RED if hot else INK, bold=hot)


if __name__ == "__main__":
    make(cas_once, "cc05-cas.svg", 1.1, 4.7)
    make(loop, "cc05-loop.svg", 0.4, 3.6)
    make(side, "cc05-side.svg", 1.0, 4.4)
    make(tries, "cc05-tries.svg", 1.0, 5.9)

"""분산 시스템 6편 그림 만들기. 실행: python lab/fig_ds06.py  → docs/distributed/img/06/*.svg

예시는 이 편 안에서만 쓴다. 노드 세 대 node1(주 서버)·node2·node3(복제본)과
다른 컴퓨터에서 node1을 지켜보는 프로그램 monitor.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 신호·쓰기가 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("06", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.22, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def node(ax, x, y, w, h, name, sub="", hot=False, dim=False, code=False):
    """노드 한 대. 이름은 위 줄, 아래 줄은 상태나 값(code=True면 고정폭)."""
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else PAPER)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.6)
    c = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + h * (0.66 if sub else 0.5), name, fs=11.5, color=c, bold=True,
          family=MONO if name.startswith("node") or name == "monitor" else None)
    if sub:
        label(ax, x + w / 2, y + h * 0.3, sub, fs=10.5, color=c, family=MONO if code else None)


# ── 그림 1: 3초에 온 신호를 마지막으로 끊기고 3초 기다린 뒤 죽었다고 본다 ──
def beat(ax):
    x0, dx = 2.9, 1.35
    node(ax, 0.2, 3.25, 2.3, 0.75, "node1")
    node(ax, 0.2, 1.25, 2.3, 0.75, "monitor")
    ax.plot([x0 - 0.2, x0 + 7 * dx + 0.3], [3.62, 3.62], color=GREY, lw=2)
    ax.plot([x0 - 0.2, x0 + 7 * dx + 0.3], [1.62, 1.62], color=GREY, lw=2)
    ax.plot([x0 - 0.2, x0 + 7 * dx + 0.3], [0.7, 0.7], color=INK, lw=1.4)
    for s in range(8):
        x = x0 + s * dx
        ax.plot([x, x], [0.6, 0.8], color=INK, lw=1.2)
        label(ax, x, 0.3, f"{s}초", fs=10, color=INK)
        if s <= 3:
            ax.add_patch(FancyArrowPatch((x, 3.62), (x, 1.62), arrowstyle="-|>", mutation_scale=12, color=INK,
                                         lw=1.5, shrinkA=2, shrinkB=2))
        elif s in (4, 5):
            ax.add_patch(Circle((x, 3.62), 0.18, fc="white", ec=GREY, lw=1.4, ls="--", zorder=4))
    a, b = x0 + 3 * dx, x0 + 6 * dx
    ax.plot([a, a, b, b], [4.15, 4.35, 4.35, 4.15], color=RED, lw=2.2)
    label(ax, (a + b) / 2, 4.65, "3초", fs=11, color=RED, bold=True)
    ax.plot([b, b], [0.9, 3.9], color=RED, lw=2.4)
    label(ax, b + 0.2, 2.6, "죽었다고 봄", fs=11, color=RED, bold=True, ha="left")


# ── 그림 2: 신호가 끊긴 까닭 넷은 monitor 눈에 같다 ──────────────────
def four(ax):
    cases = [("꺼짐", False), ("멈춤", True), ("끊김", True), ("느림", True)]
    for k, (name, alive) in enumerate(cases):
        x = 0.3 + k * 3.5
        box(ax, x, 0.5, 3.2, 5.6, fc="white", ec=GREY, lw=1.2, round_=False)
        node(ax, x + 0.3, 4.55, 2.6, 1.2, "monitor", "신호 없음")
        if alive:
            node(ax, x + 0.4, 1.3, 2.4, 1.4, "node1", "살아 있음", hot=True)
        else:
            node(ax, x + 0.4, 1.3, 2.4, 1.4, "node1", "꺼짐", dim=True)
        label(ax, x + 1.6, 0.85, name, fs=11.5, color=RED if alive else INK, bold=True)
        mx = x + 1.6
        if name == "끊김":
            ax.plot([mx, mx], [2.85, 4.4], color=INK, lw=1.6)
            cross(ax, mx, 3.62)
        elif name == "느림":
            ax.add_patch(FancyArrowPatch((mx, 2.85), (mx, 4.4), arrowstyle="-|>", mutation_scale=13, color=RED,
                                         lw=2, ls="--"))
            ax.add_patch(Circle((mx, 3.3), 0.16, fc=RED, ec=RED))
        elif name == "멈춤":
            label(ax, mx, 3.62, "· · ·", fs=13, color=RED, bold=True)


# ── 그림 3: 깨어난 node1과 새 주 서버 node2가 둘 다 쓰기를 받는다 ──────
def split(ax):
    label(ax, 2.0, 4.75, "깨어남", fs=10.5, color=GREY)
    node(ax, 0.4, 2.6, 3.2, 1.8, "node1", "주 서버라 믿음", hot=True)
    node(ax, 8.4, 2.6, 3.2, 1.8, "node2", "새 주 서버", hot=True)
    label(ax, 2.0, 2.2, "x = 1", fs=11.5, color=RED, bold=True, family=MONO)
    label(ax, 10.0, 2.2, "x = 2", fs=11.5, color=RED, bold=True, family=MONO)
    node(ax, 4.5, 0.2, 3.0, 1.5, "node3", "x = ?", code=True)
    arrow(ax, (2.6, 1.85), (4.4, 1.1), color=RED, ms=15, lw=2.2)
    arrow(ax, (9.4, 1.85), (7.6, 1.1), color=RED, ms=15, lw=2.2)


# ── 그림 4: 토큰 2를 본 node3이 토큰 1이 붙은 쓰기를 거절한다 ───────────
def fence(ax):
    node(ax, 0.4, 3.6, 3.0, 1.6, "node1", "토큰 1")
    node(ax, 0.4, 0.6, 3.0, 1.6, "node2", "토큰 2")
    box(ax, 9.0, 1.6, 3.4, 2.6, fc=PAPER)
    label(ax, 10.7, 3.6, "node3", fs=12, bold=True, family=MONO)
    box(ax, 9.35, 2.0, 2.7, 0.8, fc="white", round_=False, lw=1.2)
    label(ax, 10.7, 2.4, "본 토큰 2", fs=10.5)
    arrow(ax, (3.55, 4.4), (8.9, 3.6), color=RED, ms=16, lw=2.4)
    label(ax, 6.0, 4.75, "토큰 1, x = 1", fs=10.5, color=RED, bold=True)
    cross(ax, 8.4, 3.68)
    label(ax, 7.95, 3.15, "거절", fs=11, color=RED, bold=True)
    arrow(ax, (3.55, 1.4), (8.9, 2.2), ms=16, lw=2)
    label(ax, 6.0, 1.15, "토큰 2, x = 2", fs=10.5, color=INK)
    label(ax, 8.1, 1.65, "받음", fs=11, color=INK, bold=True)


if __name__ == "__main__":
    make(beat, "ds06-beat.svg", 13.4, 5.0, 0.0)
    make(four, "ds06-four.svg", 14.2, 6.3, 0.4)
    make(split, "ds06-split.svg", 12.0, 5.1, 0.0)
    make(fence, "ds06-fence.svg", 12.7, 5.6, 0.4)

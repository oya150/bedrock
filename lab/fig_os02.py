"""운영체제 2편 그림 만들기. 실행: python lab/fig_os02.py  → docs/os/img/02/*.svg

예시는 이 편 안에서만 쓰는 write.py(note.txt에 hello 한 줄 쓰기)와 hello 100줄 쓰기다.
프로세스는 이름 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 "부탁이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("02", "os")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def process(ax, x, y, w, h, name, sub=None):
    """프로세스 하나: 라벨을 단 둥근 네모. sub는 아래 줄에 고정폭 글꼴로."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", fc=PAPER, ec=INK, lw=1.5))
    if sub:
        label(ax, x + w / 2, y + h * 0.68, name, fs=11, bold=True)
        ax.text(x + w / 2, y + h * 0.3, sub, fontsize=10.5, family=MONO, ha="center", va="center", color="#222")
    else:
        label(ax, x + w / 2, y + h / 2, name, fs=11, bold=True)


# ── 그림 1: 프로세스 → 커널 → 하드웨어 세 층 ─────────────────────────────
def layers(ax):
    procs = [(0.6, "프로세스", "write.py"), (4.5, "프로세스", None), (8.4, "프로세스", None)]
    for x, name, sub in procs:
        process(ax, x, 4.3, 3.0, 1.1, name, sub)
        arrow(ax, (x + 1.5, 4.2), (x + 1.5, 3.25), color=INK, ms=14, lw=1.6)
    ax.add_patch(Rectangle((0.4, 2.2), 11.2, 1.0, fc=PINK, ec=RED, lw=2.2))
    label(ax, 6.0, 2.7, "커널", fs=13, color=RED, bold=True)
    for k, s in enumerate(["디스크", "화면", "네트워크 카드"]):
        x = 0.6 + k * 3.9
        arrow(ax, (x + 1.5, 2.15), (x + 1.5, 1.25), color=INK, ms=14, lw=1.6)
        cell(ax, x, 0.3, 3.0, 0.9, s, fs=11.5, fc=LIGHT)


# ── 그림 2: 사용자 모드에서 커널 모드로 가는 입구는 하나 ───────────────────
def gate(ax):
    ax.add_patch(Rectangle((0.3, 2.9), 8.2, 2.4, fc=PAPER, ec=GREY, lw=1.0))
    ax.add_patch(Rectangle((0.3, 0.3), 8.2, 2.4, fc="white", ec=GREY, lw=1.0))
    label(ax, 0.5, 4.95, "사용자 모드", fs=11.5, ha="left", bold=True)
    label(ax, 0.5, 0.65, "커널 모드", fs=11.5, ha="left", bold=True)
    process(ax, 1.6, 3.4, 2.8, 1.1, "프로세스", "write.py")
    box(ax, 1.6, 1.0, 2.8, 1.0, fc=NOTE, ec=INK, lw=1.5)
    label(ax, 3.0, 1.5, "커널", fs=12, bold=True)
    # 입구: 두 모드 경계에 하나뿐인 문. 부탁은 이 문을 지나 커널로 간다
    arrow(ax, (3.0, 3.33), (3.0, 2.08), color=RED, ms=14, lw=2.2)
    ax.add_patch(Rectangle((2.4, 2.5), 1.2, 0.6, fc="none", ec=RED, lw=2.4))
    label(ax, 3.95, 2.8, "시스템 호출", fs=11.5, color=RED, bold=True, ha="left")
    # 하드웨어
    cell(ax, 9.6, 2.3, 2.0, 1.0, "디스크", fs=11.5, fc=LIGHT)
    arrow(ax, (4.55, 1.5), (9.5, 2.5), color=INK, ms=14, lw=1.6, rad=0.1)
    # 막힌 길
    ax.plot([4.55, 9.5], [4.0, 3.15], color=GREY, lw=1.6, ls="--")
    mx, my = 7.0, 3.58
    ax.plot([mx - 0.25, mx + 0.25], [my - 0.25, my + 0.25], color=INK, lw=2.4)
    ax.plot([mx - 0.25, mx + 0.25], [my + 0.25, my - 0.25], color=INK, lw=2.4)


# ── 그림 3: 줄마다 부탁하면 100번, 모아서 부탁하면 1번 ───────────────────
def batch(ax):
    def row(y, title, chunks, wide, count):
        ax.text(0.3, y + 1.7, title, fontsize=11, family=MONO, ha="left", va="center", color="#222")
        x = 0.3
        for k in range(chunks):
            cell(ax, x, y + 0.75, wide, 0.6, "hello", fs=10)
            arrow(ax, (x + wide / 2, y + 0.7), (x + wide / 2, y + 0.15), color=RED, ms=11, lw=1.8)
            x += wide + 0.12
        if chunks > 1:
            label(ax, x + 0.35, y + 1.05, "…", fs=14)
        ax.plot([0.3, 9.0], [y + 0.1, y + 0.1], color=INK, lw=1.4)
        label(ax, 9.3, y + 0.1, "커널", fs=11, ha="left")
        label(ax, 9.3, y + 1.05, count, fs=12, color=RED, bold=True, ha="left")

    row(2.3, "buffering=1", 7, 1.0, "write 100번")
    # 모아서: 넓은 상자 하나에 hello 여럿
    y = 0.0
    ax.text(0.3, y + 1.7, "기본값", fontsize=11, ha="left", va="center", color="#222")
    cell(ax, 0.3, y + 0.75, 8.0, 0.6, "hello hello hello hello … (100줄)", fs=10)
    arrow(ax, (4.3, y + 0.7), (4.3, y + 0.15), color=RED, ms=11, lw=1.8)
    ax.plot([0.3, 9.0], [y + 0.1, y + 0.1], color=INK, lw=1.4)
    label(ax, 9.3, y + 0.1, "커널", fs=11, ha="left")
    label(ax, 9.3, y + 1.05, "write 1번", fs=12, color=RED, bold=True, ha="left")


if __name__ == "__main__":
    make(layers, "os02-layers.svg", 0.0, 5.7)
    make(gate, "os02-gate.svg", 0.0, 5.6)
    make(batch, "os02-batch.svg", -0.3, 4.3)

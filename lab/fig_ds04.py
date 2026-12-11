"""분산 시스템 4편 그림 만들기. 실행: python lab/fig_ds04.py  → docs/distributed/img/04/*.svg

예시는 이 편 안에서만 쓴다: 노드 A·B·C가 같은 키 price를 들고 있다.
값은 본문 코드처럼 (버전, 값) 짝으로 적는다. 새 값 (2, 1200)은 A·B에만 닿았고 C는 옛 값 (1, 1000)이다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "요청이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("04", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
NEW, OLD = "(2, 1200)", "(1, 1000)"
VAL = {"A": NEW, "B": NEW, "C": OLD}


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, hot=False, dim=False, w=2.6, h=1.3):
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else PAPER), ec=ec, lw=2.2 if hot else 1.5)
    c = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + h - 0.38, "노드 " + name, fs=11.5, bold=True, color=c)
    label(ax, x + w / 2, y + 0.38, VAL[name], fs=10.5, family=MONO, color=c)


def program(ax, x, y, w=2.6):
    box(ax, x, y, w, 0.75, fc="white")
    label(ax, x + w / 2, y + 0.375, "프로그램", fs=11.5, bold=True)


# ── 그림 1: 새 값을 못 받은 C에 물으면 옛 값이 나온다 ───────────────────
def stale(ax):
    program(ax, 4.7, 3.4)
    for k, name in enumerate("ABC"):
        node(ax, 0.6 + k * 4.0, 0.4, name, hot=name == "C")
    arrow(ax, (7.3, 3.35), (8.9, 1.85), color=RED, lw=2.2, ms=14)
    label(ax, 8.75, 2.85, "읽기", fs=10.5, color=RED, bold=True)
    label(ax, 9.9, -0.1, "1000", fs=11, color=RED, bold=True)


# ── 그림 2: 세 노드에 쓰기를 보내고 W = 2대가 적으면 성공 ────────────────
def write(ax):
    program(ax, 4.7, 3.4)
    for k, name in enumerate("ABC"):
        node(ax, 0.6 + k * 4.0, 0.4, name, dim=name == "C")
    arrow(ax, (5.2, 3.35), (2.3, 1.85), color=RED, lw=2.0, ms=14)
    arrow(ax, (6.0, 3.35), (6.0, 1.85), color=RED, lw=2.0, ms=14)
    ax.plot([6.8, 8.4], [3.35, 2.6], color=GREY, lw=1.6, ls="--")
    label(ax, 2.0, -0.1, "적음", fs=10.5, color=RED, bold=True)
    label(ax, 6.0, -0.1, "적음", fs=10.5, color=RED, bold=True)
    label(ax, 9.9, -0.1, "아직", fs=10.5, color=GREY)
    label(ax, 9.9, 3.75, "W = 2 → 성공", fs=11.5, color=RED, bold=True)


# ── 그림 3: W = 2, R = 2면 어느 두 대에 물어도 새 값이 한 대는 있다 ───────
def overlap(ax):
    def cellrow(x, y, asked):
        for k, name in enumerate("ABC"):
            xx = x + k * 1.25
            on = name in asked
            hot = on and VAL[name] == NEW
            ec = RED if hot else (INK if on else GREY)
            fc = PINK if hot else ("white" if on else LIGHT)
            ax.add_patch(Rectangle((xx, y), 1.15, 0.9, fc=fc, ec=ec, lw=2.4 if on else 1.0))
            c = RED if hot else ("#222" if on else GREY)
            label(ax, xx + 0.575, y + 0.62, name, fs=11, bold=True, color=c)
            label(ax, xx + 0.575, y + 0.25, "v2" if VAL[name] == NEW else "v1", fs=9.5, family=MONO, color=c)
        best = max(VAL[n] for n in asked)
        label(ax, x + 1.825, y - 0.35, best.split(", ")[1].rstrip(")"), fs=10.5,
              color=RED if best == OLD else "#222", bold=best == OLD, family=MONO)

    label(ax, 1.6, 4.05, "W = 2   v2: A, B", fs=11, color=INK, ha="left")
    label(ax, 0.6, 3.05, "R = 2", fs=11.5, bold=True)
    label(ax, 0.6, 0.95, "R = 1", fs=11.5, bold=True)
    for j, asked in enumerate(["AB", "AC", "BC"]):
        cellrow(1.6 + j * 4.3, 2.6, asked)
    for j, asked in enumerate(["A", "B", "C"]):
        cellrow(1.6 + j * 4.3, 0.5, asked)


if __name__ == "__main__":
    make(stale, "ds04-stale.svg", 12.4, -0.4, 4.3)
    make(write, "ds04-write.svg", 12.4, -0.4, 4.3)
    make(overlap, "ds04-overlap.svg", 14.2, -0.1, 4.4)

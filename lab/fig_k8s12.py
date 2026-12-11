"""쿠버네티스 12편 그림 만들기. 실행: python lab/fig_k8s12.py  → docs/kubernetes/img/12/*.svg

예시는 데이터베이스 파드 db가 쓰는 Longhorn 볼륨 하나와 노드 A·B·C(·D)다. 이 편 안에서만 쓴다.
레플리카 안은 번호 붙은 블록 칸으로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "쓰기·블록이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402

OUT = outdir("12", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
NW, NH = 3.2, 4.0  # 노드 상자 크기


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, name, dim=False):
    box(ax, x, 0, NW, NH, fc=LIGHT if dim else "white", ec=GREY if dim else INK, lw=1.4)
    label(ax, x + NW / 2, NH - 0.3, name, fs=11, bold=True, color=GREY if dim else "#222")


def thing(ax, x, y, s, hot=False, dim=False, w=2.2, h=0.6):
    """파드나 엔진 같은 작은 상자."""
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else PAPER), ec=RED if hot else (GREY if dim else INK),
        lw=2.0 if hot else 1.4)
    label(ax, x + w / 2, y + h / 2, s, fs=10.5, bold=True, family=MONO if s.isascii() else None,
          color=RED if hot else (GREY if dim else "#222"))


def replica(ax, x, y, n, hot=(), dim=False, blank=(), w=0.5):
    """블록 칸 n개. 아래에 '레플리카'."""
    label(ax, x + n * w / 2, y - 0.3, "레플리카", fs=9.5, color=GREY if dim else INK)
    for k in range(n):
        if k + 1 in blank:
            cell(ax, x + k * w, y, w, 0.5, "", dim=True, fs=9)
        else:
            cell(ax, x + k * w, y, w, 0.5, k + 1, hot=(k + 1) in hot, dim=dim, fs=9)


def cross(ax, x, y, color=RED, fs=30):
    label(ax, x, y, "✕", fs=fs, bold=True, color=color)


# ── 그림 1: 노드에 꽂힌 디스크는 그 노드와 함께 멈춘다 ──────────────────
def local(ax):
    for k, name in enumerate(["노드 A", "노드 B", "노드 C"]):
        node(ax, k * 3.6, name, dim=k == 0)
    thing(ax, 0.5, 2.75, "db", dim=True)
    for k in range(3):
        cell(ax, 0.85 + k * 0.5, 0.6, 0.5, 0.5, k + 1, dim=True, fs=9)
    label(ax, 1.6, 0.3, "디스크", fs=9.5, color=GREY)
    cross(ax, 1.6, 1.95, fs=40)
    thing(ax, 4.1, 2.75, "새 db", hot=True)
    label(ax, 5.2, 1.3, "디스크 없음", fs=11, bold=True, color=RED)


# ── 그림 2: 엔진이 쓰기를 레플리카 셋에 보낸다 ──────────────────────────
def engine(ax):
    for k, name in enumerate(["노드 A", "노드 B", "노드 C"]):
        node(ax, k * 3.6, name)
        replica(ax, k * 3.6 + 0.6, 0.6, 4, hot=(4,))
    thing(ax, 0.5, 2.75, "db")
    thing(ax, 0.5, 1.75, "엔진", hot=True)
    arrow(ax, (1.6, 2.7), (1.6, 2.4), color=INK, lw=1.6, ms=10)
    arrow(ax, (2.2, 1.7), (2.35, 1.15), color=RED, lw=2.0, ms=13)
    arrow(ax, (2.75, 2.0), (5.95, 1.15), color=RED, lw=2.0, ms=13)
    arrow(ax, (2.75, 2.2), (9.55, 1.15), color=RED, lw=2.0, ms=13)


# ── 그림 3: 레플리카를 잃으면 다른 노드에 새로 채운다 ────────────────────
def rebuild(ax):
    def scene(x0, after):
        label(ax, x0 + 7.4, 4.55, "뒤" if after else "앞", fs=12, bold=True, color=RED if after else "#222")
        for k, name in enumerate(["노드 A", "노드 B", "노드 C", "노드 D"]):
            node(ax, x0 + k * 3.7, name, dim=k == 2)
        thing(ax, x0 + 0.5, 2.75, "db")
        thing(ax, x0 + 0.5, 1.75, "엔진")
        replica(ax, x0 + 0.35, 0.6, 5)
        replica(ax, x0 + 3.7 + 0.35, 0.6, 5)
        replica(ax, x0 + 7.4 + 0.35, 0.6, 4, dim=True)
        cross(ax, x0 + 7.4 + 1.6, 2.6)
        label(ax, x0 + 7.4 + 1.6, 1.8, "오류", fs=10.5, bold=True, color=RED)
        if after:
            replica(ax, x0 + 11.1 + 0.35, 0.6, 5, hot=(1, 2, 3, 4, 5))
            arrow(ax, (x0 + 3.7 + 2.6, 1.2), (x0 + 11.1 + 0.6, 1.2), color=RED, lw=2.2, ms=14, rad=-0.3)
            label(ax, x0 + 12.65, 2.45, "채우기", fs=10.5, bold=True, color=RED)

    scene(0.0, False)
    scene(15.6, True)
    ax.plot([15.15, 15.15], [0, 4.8], color=GREY, lw=1.2, ls="--")


# ── 그림 4: 엔진이 있던 노드가 죽으면 새 엔진이 남은 레플리카로 잇는다 ──
def move(ax):
    for k, name in enumerate(["노드 A", "노드 B", "노드 C"]):
        node(ax, k * 3.6, name, dim=k == 0)
    thing(ax, 0.5, 2.75, "db", dim=True)
    thing(ax, 0.5, 1.75, "엔진", dim=True)
    replica(ax, 0.85, 0.6, 3, dim=True)
    cross(ax, 1.6, 2.35, color=GREY, fs=48)
    thing(ax, 4.1, 2.75, "새 db", hot=True)
    thing(ax, 4.1, 1.75, "새 엔진", hot=True)
    replica(ax, 3.6 + 0.85, 0.6, 3)
    replica(ax, 7.2 + 0.85, 0.6, 3)
    arrow(ax, (5.2, 1.7), (5.2, 1.15), color=RED, lw=2.0, ms=13)
    arrow(ax, (6.35, 1.95), (8.8, 1.15), color=RED, lw=2.0, ms=13)


if __name__ == "__main__":
    make(local, "k8s12-local.svg", -0.2, 10.6, -0.2, 4.2)
    make(engine, "k8s12-engine.svg", -0.2, 10.6, -0.2, 4.2)
    make(rebuild, "k8s12-rebuild.svg", -0.2, 30.6, -0.2, 4.9)
    make(move, "k8s12-move.svg", -0.2, 10.6, -0.2, 4.2)

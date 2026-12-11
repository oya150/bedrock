"""쿠버네티스 11편 그림 만들기. 실행: python lab/fig_k8s11.py  → docs/kubernetes/img/11/*.svg

예시는 PostgreSQL을 띄운 데이터베이스 파드 db와 PVC db-data(10Gi)다. 이 편 안에서만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "일이 넘어가는 차례" 하나로만 쓴다. 디스크가 붙은 것은 굵은 선(화살표 아님)으로 그린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cell, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("11", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def pod(ax, x, y, w=3.0, h=1.0, name="db", hot=False, dim=False):
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else PAPER), ec=ec, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True, family=MONO if name.isascii() else None,
          color=RED if hot else (GREY if dim else "#222"))


def rows(ax, x, y, hot=False, blank=False, dim=False):
    for k in range(3):
        if blank:
            ax.add_patch(Rectangle((x, y - k * 0.45), 2.4, 0.4, fc="white", ec=RED, lw=1.5, ls="--"))
        else:
            cell(ax, x, y - k * 0.45, 2.4, 0.4, f"notes 행 {k + 1}", hot=hot, dim=dim, fs=9.5)


# ── 그림 1: 새 파드의 폴더는 비어 있다 ────────────────────────────────────
def lost(ax):
    for x, hot in [(0.2, False), (7.4, True)]:
        box(ax, x, 0.1, 4.0, 3.0, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
        label(ax, x + 2.0, 2.75, "새 파드 db" if hot else "파드 db", fs=11.5, bold=True, color=RED if hot else "#222")
        label(ax, x + 2.0, 2.2, "/var/lib/postgresql/data", fs=8.5, family=MONO, color=INK)
        rows(ax, x + 0.8, 1.45, blank=hot)
    arrow(ax, (4.45, 1.6), (7.2, 1.6), color=RED, lw=2.2, ms=16)
    label(ax, 5.6, 2.0, "지우고 새로 뜸", fs=10.5, color=RED, bold=True)


# ── 그림 2: 바깥 디스크는 남고 새 파드가 다시 붙인다 ─────────────────────
def outside(ax):
    pod(ax, 0.3, 3.2, dim=True)
    label(ax, 1.8, 4.55, "지운 파드", fs=10, color=GREY)
    pod(ax, 7.7, 3.2, name="새 db", hot=True)
    cylinder(ax, 3.9, 0.2, 3.2, 1.6, "")
    label(ax, 5.5, -0.35, "디스크 (파드 바깥)", fs=11, bold=True)
    rows(ax, 4.3, 1.45)
    ax.plot([1.8, 3.85], [3.15, 1.2], color=GREY, lw=1.8, ls="--")
    ax.plot([9.2, 7.15], [3.15, 1.2], color=RED, lw=3.2)
    label(ax, 9.3, 2.45, "다시 붙임", fs=10.5, color=RED, bold=True)


# ── 그림 3: 신청서에서 새 PV가 생기기까지 ────────────────────────────────
def dynamic(ax):
    def card(x, y, w, h, top, sub, hot=False):
        box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
        label(ax, x + w / 2, y + h - 0.35, top, fs=11, bold=True, color=RED if hot else "#222")
        if sub:
            label(ax, x + w / 2, y + 0.35, sub, fs=9.5, family=MONO, color=RED if hot else INK)

    card(0.2, 3.6, 2.8, 1.2, "PVC", "db-data 10Gi")
    card(0.2, 1.6, 2.8, 1.2, "StorageClass", "standard")
    card(4.4, 1.6, 2.8, 1.2, "CSI 드라이버", None)
    box(ax, 8.4, -0.3, 3.4, 2.7, fc=LIGHT, ec=INK, lw=1.4)
    label(ax, 10.1, 2.1, "저장 장치", fs=10, color=INK)
    cylinder(ax, 9.3, 0.7, 1.6, 0.8, "", fc=PINK, ec=RED, color=RED)
    label(ax, 10.1, 0.05, "새 디스크", fs=10.5, bold=True, color=RED)
    card(8.6, 3.6, 3.0, 1.2, "PV 10Gi", None, hot=True)

    def step(a, b, n, at):
        arrow(ax, a, b, color=INK, lw=1.8, ms=14)
        label(ax, at[0], at[1], n, fs=12, bold=True, color=RED)

    step((1.6, 3.55), (1.6, 2.85), "①", (1.15, 3.2))
    step((3.05, 2.2), (4.35, 2.2), "②", (3.7, 2.55))
    step((7.25, 2.0), (9.2, 1.1), "③", (8.1, 1.95))
    step((10.1, 2.45), (10.1, 3.55), "④", (10.55, 3.0))
    ax.plot([3.05, 8.55], [4.2, 4.2], color=RED, lw=3.2)
    label(ax, 5.8, 4.5, "짝", fs=10.5, color=RED, bold=True)


# ── 그림 4: 노드를 비우면 디스크를 떼어 옮겨 붙인다 ─────────────────────
def move(ax):
    def scene(x0, after):
        label(ax, x0 + 2.9, 5.15, "뒤" if after else "앞", fs=11.5, bold=True, color=RED if after else "#222")
        for k, name in enumerate(["노드 A", "노드 B"]):
            nx = x0 + k * 3.0
            dim = after and k == 0
            box(ax, nx, 2.4, 2.7, 2.3, fc=LIGHT if dim else "white", ec=GREY if dim else INK, lw=1.4)
            label(ax, nx + 1.35, 4.4, name, fs=11, bold=True, color=GREY if dim else "#222")
        cylinder(ax, x0 + 2.0, 0.1, 1.7, 0.9, "")
        label(ax, x0 + 2.85, -0.4, "db-data", fs=10.5, family=MONO)
        if not after:
            pod(ax, x0 + 0.35, 2.8, w=2.0, h=0.9)
            ax.plot([x0 + 1.35, x0 + 2.6], [2.75, 1.3], color=INK, lw=3.2)
        else:
            pod(ax, x0 + 0.35, 2.8, w=2.0, h=0.9, dim=True)
            label(ax, x0 + 1.35, 4.0, "비움", fs=10, color=RED)
            pod(ax, x0 + 3.35, 2.8, w=2.0, h=0.9, name="새 db", hot=True)
            ax.plot([x0 + 1.35, x0 + 2.6], [2.75, 1.35], color=GREY, lw=1.8, ls="--")
            ax.plot([x0 + 4.35, x0 + 3.1], [2.75, 1.35], color=RED, lw=3.2)

    scene(0.0, False)
    ax.plot([6.15, 6.15], [0.0, 5.0], color=GREY, lw=1.2, ls="--")
    scene(6.5, True)
    label(ax, 9.4, -0.95, "A에서 떼고 B에 붙임", fs=10.5, color=RED, bold=True)


if __name__ == "__main__":
    make(lost, "k8s11-lost.svg", 0, 11.6, 0, 3.3)
    make(outside, "k8s11-outside.svg", 0, 11.6, -0.7, 4.8)
    make(dynamic, "k8s11-dynamic.svg", 0, 12, -0.5, 5.0)
    make(move, "k8s11-move.svg", -0.3, 12.4, -1.3, 5.5)

"""쿠버네티스 22편 그림 만들기. 실행: python lab/fig_k8s22.py  → docs/kubernetes/img/22/*.svg

예시는 이 편 안에서만 쓴다. 데이터베이스 파드 db(CPU 1.5 예약), 웹 서버 파드 web,
노드 A·B·C(남은 CPU 1.0·2.0·3.0, 디스크 SSD·SSD·HDD), 노드 B의 테인트 dedicated=db:NoSchedule.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "파드가 노드로 놓이려는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("22", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
NODES = ["노드 A", "노드 B", "노드 C"]
CW, HW, RH = 1.9, 2.6, 0.62  # 열 너비, 줄 이름 너비, 줄 높이


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def table(ax, ytop, rows, hot=(), dim_col=None):
    """rows: [(줄 이름, [A 값, B 값, C 값]), ...]. hot: {(줄 번호, 열 번호)}. dim_col: 흐리게 둘 열."""
    for c, name in enumerate(NODES):
        label(ax, HW + c * CW + CW / 2, ytop + 0.32, name, fs=11, bold=True)
    for r, (head, vals) in enumerate(rows):
        y = ytop - (r + 1) * RH
        label(ax, HW - 0.15, y + RH / 2, head, fs=10.5, ha="right", color=INK)
        for c, v in enumerate(vals):
            on = (r, c) in hot
            cell(ax, HW + c * CW, y, CW, RH, v, hot=on, dim=(c == dim_col and not on), fs=11)


def pick(ax, ytop, nrows, s):
    label(ax, HW + 3 * CW + 0.35, ytop - (nrows - 0.5) * RH, s, fs=13, bold=True, color=RED, ha="left")


# ── 그림 1: 거르고 점수를 매겨 C를 고른다 ─────────────────────────────────
def filter_score(ax):
    rows = [
        ("디스크", ["SSD", "SSD", "HDD"]),
        ("남은 CPU", ["1.0", "2.0", "3.0"]),
        ("거르기", ["✗", "✓", "✓"]),
        ("점수", ["", "0.5", "1.5"]),
    ]
    table(ax, 3.0, rows, hot={(0, 2), (3, 2)}, dim_col=0)
    pick(ax, 3.0, 4, "→ C")


# ── 그림 2: nodeSelector disk: ssd 로 C가 걸러진다 ────────────────────────
def selector(ax):
    rows = [
        ("disk=ssd", ["✓", "✓", "✗"]),
        ("남은 CPU", ["1.0", "2.0", "3.0"]),
        ("거르기", ["✗", "✓", "✗"]),
        ("점수", ["", "0.5", ""]),
    ]
    table(ax, 3.0, rows, hot={(0, 2), (2, 2), (3, 1)}, dim_col=0)
    pick(ax, 3.0, 4, "→ B")


def cross(ax, x, y, r=0.17):
    ax.plot([x - r, x + r], [y - r, y + r], color=RED, lw=2.6)
    ax.plot([x - r, x + r], [y + r, y - r], color=RED, lw=2.6)


def pod(ax, x, y, name, sub=None, w=3.0, h=1.0):
    box(ax, x, y, w, h, fc=NOTE, ec=INK, lw=1.5)
    if sub:
        label(ax, x + w / 2, y + h - 0.3, name, fs=12, bold=True, family=MONO)
        label(ax, x + w / 2, y + 0.28, sub, fs=7.5, family=MONO, color=INK)
    else:
        label(ax, x + w / 2, y + h / 2, name, fs=12, bold=True, family=MONO)


# ── 그림 3: 노드 B의 테인트가 web과 db를 밀어낸다 ─────────────────────────
def taint(ax):
    box(ax, 6.4, 0.6, 4.2, 2.6, fc=PAPER, ec=INK, lw=1.8)
    label(ax, 8.5, 2.75, "노드 B", fs=12.5, bold=True)
    box(ax, 6.6, 1.0, 3.8, 0.85, fc=PINK, ec=RED, lw=2.0)
    label(ax, 8.5, 1.62, "테인트", fs=9.5, color=RED, bold=True)
    label(ax, 8.5, 1.25, "dedicated=db:NoSchedule", fs=8.5, color=RED, family=MONO)
    pod(ax, 0.2, 2.5, "web")
    pod(ax, 0.2, 0.3, "db", sub="nodeSelector: disk=ssd")
    arrow(ax, (3.25, 3.0), (5.85, 2.3), color=INK, lw=1.6, ms=14)
    arrow(ax, (3.25, 0.8), (5.85, 1.5), color=INK, lw=1.6, ms=14)
    cross(ax, 6.05, 2.25)
    cross(ax, 6.05, 1.55)
    label(ax, 1.65, 2.15, "→ 노드 C", fs=10.5, color=INK)
    label(ax, 1.65, -0.05, "→ Pending", fs=10.5, color=RED, bold=True)


# ── 그림 4: 톨러레이션만 적으면 C로, nodeSelector를 더하면 B로 ─────────────
def both(ax):
    def panel(x, title, marks, hot_col, to, note):
        label(ax, x + 2.5, 3.0, title, fs=11, bold=True)
        for c, (name, mark) in enumerate(zip(NODES, marks)):
            cell(ax, x + c * 1.7, 1.85, 1.6, 0.6, name, dim=mark == "✗", fs=10.5)
            cell(ax, x + c * 1.7, 1.25, 1.6, 0.6, mark, hot=c == hot_col, dim=mark == "✗", fs=12)
        label(ax, x + 2.5, 0.7, f"→ {to}", fs=13, bold=True, color=RED)
        label(ax, x + 2.5, 0.2, note, fs=10, color=INK)

    panel(0.0, "톨러레이션만", ["✗", "✓", "✓"], 2, "C", "HDD")
    ax.plot([5.55, 5.55], [-0.1, 3.3], color=GREY, lw=1.2, ls="--")
    panel(6.1, "톨러레이션 + nodeSelector", ["✗", "✓", "✗"], 1, "B", "SSD")


if __name__ == "__main__":
    make(filter_score, "k8s22-filter-score.svg", 0.4, 10.6, 0.3, 3.6)
    make(selector, "k8s22-selector.svg", 0.4, 10.6, 0.3, 3.6)
    make(taint, "k8s22-taint.svg", 0.0, 10.8, -0.3, 3.7)
    make(both, "k8s22-taint-both.svg", -0.2, 11.3, -0.1, 3.4)

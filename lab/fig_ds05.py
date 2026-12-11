"""분산 시스템 5편 그림 만들기. 실행: python lab/fig_ds05.py  → docs/distributed/img/05/*.svg

예시는 이 편 안에서만 쓴다. 키-값 저장소의 키 nickname을 노드 A가 kim으로 쓰고
1초 뒤 노드 B가 lee로 고친다. 노드 B의 시계는 2초 늦다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 메시지가 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("05", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def lane(ax, y, name, x1=12.8, hot=False):
    """노드 하나의 시간 줄. 왼쪽 둥근 네모가 노드, 오른쪽으로 시간이 흐른다."""
    ec = RED if hot else INK
    box(ax, 0.2, y - 0.35, 2.2, 0.7, fc=PINK if hot else PAPER, ec=ec, lw=2.0 if hot else 1.6)
    label(ax, 1.3, y, name, fs=11, bold=True, color=RED if hot else "#222")
    ax.plot([2.6, x1], [y, y], color=GREY, lw=2)


def dot(ax, x, y, n, hot=False, r=0.32):
    """시간 줄 위의 일 하나와 그 번호."""
    ax.add_patch(Circle((x, y), r, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.2 if hot else 1.6,
                        zorder=5))
    label(ax, x, y, str(n), fs=11, color=RED if hot else "#222", bold=True, zorder=6)


def msg(ax, a, b, color=INK, lw=1.8):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=color, lw=lw, zorder=4,
                                 shrinkA=10, shrinkB=10))


# ── 그림 1: 시각 서버에 물어도 서버가 언제 읽었는지는 0.4초 안쪽까지만 안다 ──
def sync(ax):
    lane(ax, 3.6, "노드 B", x1=11.8)
    lane(ax, 1.0, "시각 서버", x1=11.8)
    x_ask, x_ans = 3.6, 9.4
    ax.plot([x_ask, x_ask], [3.6, 4.4], color=INK, lw=1.2)
    ax.plot([x_ans, x_ans], [3.6, 4.4], color=INK, lw=1.2)
    arrow(ax, (x_ask, 4.25), (x_ans, 4.25), ms=12, lw=1.2, style="<|-|>")
    label(ax, (x_ask + x_ans) / 2, 4.65, "0.4초", fs=11.5, bold=True)
    msg(ax, (x_ask, 3.6), (6.5, 1.0))
    msg(ax, (6.5, 1.0), (x_ans, 3.6))
    label(ax, 4.4, 2.3, "몇 시?", fs=11, color=INK)
    label(ax, 8.8, 2.3, "10.0초", fs=11.5, color=INK, bold=True)
    ax.add_patch(Rectangle((x_ask, 0.55), x_ans - x_ask, 0.9, fc=PINK, ec=RED, lw=1.8, ls="--", zorder=1, alpha=0.6))
    label(ax, 10.1, 1.0, "?", fs=18, color=RED, bold=True)


# ── 그림 2: 늦게 고친 lee가 노드 B의 늦은 시계 때문에 더 이른 시각을 받는다 ──
def lww(ax):
    lane(ax, 4.6, "사용자")
    lane(ax, 2.9, "노드 A")
    lane(ax, 1.2, "노드 B", hot=True)
    ax.plot([2.6, 12.8], [0.1, 0.1], color=INK, lw=1.4)
    for x, t in [(4.5, "10초"), (8.5, "11초")]:
        ax.plot([x, x], [0.0, 0.2], color=INK, lw=1.4)
        label(ax, x, -0.35, t, fs=10.5, color=INK)
        ax.plot([x, x], [0.2, 4.6], color=GREY, lw=1.0, ls=":")
    label(ax, 2.4, -0.35, "실제 시각", fs=10.5, color=INK, ha="right")
    msg(ax, (4.5, 4.6), (4.5, 2.9))
    label(ax, 4.75, 3.75, "kim", fs=11, color=INK, ha="left", family=MONO)
    label(ax, 6.6, 2.9, "10.0", fs=12, color=INK, bold=True, family=MONO,
          bbox=dict(boxstyle="square,pad=0.3", fc="white", ec=INK, lw=1.2))
    msg(ax, (8.5, 4.6), (8.5, 1.2), color=RED, lw=2.2)
    label(ax, 8.75, 3.75, "lee", fs=11, color=RED, ha="left", family=MONO, bold=True)
    label(ax, 10.6, 1.2, "9.0", fs=12, color=RED, bold=True, family=MONO,
          bbox=dict(boxstyle="square,pad=0.3", fc=PINK, ec=RED, lw=1.8))
    label(ax, 10.6, 0.55, "2초 늦음", fs=10.5, color=RED)


# ── 그림 3: 노드 A의 5가 사용자 프로그램을 거쳐 노드 B에 닿고 노드 B는 6을 붙인다 ──
def lamport(ax):
    lane(ax, 4.4, "노드 A")
    lane(ax, 2.6, "사용자 프로그램")
    lane(ax, 0.8, "노드 B")
    for k in range(1, 6):
        dot(ax, 2.6 + k * 0.95, 4.4, k)
    dot(ax, 4.0, 0.8, 1)
    x5 = 2.6 + 5 * 0.95
    label(ax, x5, 5.1, "kim", fs=11, color=INK, family=MONO)
    msg(ax, (x5, 4.4), (x5 + 1.6, 2.6), color=RED, lw=2.2)
    label(ax, x5 + 1.15, 3.7, "5", fs=12, color=RED, bold=True, ha="left")
    ax.add_patch(Rectangle((x5 + 1.45, 2.45), 0.3, 0.3, fc=RED, ec=RED, zorder=5))
    msg(ax, (x5 + 2.4, 2.6), (x5 + 4.0, 0.8), color=RED, lw=2.2)
    label(ax, x5 + 3.55, 1.9, "5", fs=12, color=RED, bold=True, ha="left")
    dot(ax, x5 + 4.0, 0.8, 6, hot=True)
    label(ax, x5 + 4.0, 0.05, "lee", fs=11, color=RED, family=MONO, bold=True)


if __name__ == "__main__":
    make(sync, "ds05-sync.svg", 12.0, 5.0, 0.3)
    make(lww, "ds05-lww.svg", 12.9, 5.3, -0.7)
    make(lamport, "ds05-lamport.svg", 12.0, 5.5, -0.3)

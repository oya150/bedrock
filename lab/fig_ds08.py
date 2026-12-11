"""분산 시스템 8편 그림 만들기. 실행: python lab/fig_ds08.py  → docs/distributed/img/08/*.svg

예시는 이 편 안에서만 쓴다. 노드 A·B·C가 상품 재고(stock)와 좋아요를 한 벌씩 들고 있고 A가 B·C와 끊긴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "사용자 요청이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("08", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, value, hot=False, mono=True, w=2.4, h=1.4, hot_value=False):
    """노드 하나: 둥근 네모 + 이름 + 값 한 줄."""
    ec = RED if hot else INK
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=ec, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h - 0.38, name, fs=11.5, bold=True, color=RED if hot else "#222")
    vc = RED if (hot or hot_value) else "#222"
    if mono:
        label(ax, x + w / 2, y + 0.4, value, fs=10.5, family=MONO, color=vc, bold=hot_value)
    else:
        label(ax, x + w / 2, y + 0.4, value, fs=10.5, color=vc, bold=hot_value)


def group(ax, x, y, w, h, title, hot=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", fill=False,
                                ec=RED if hot else GREY, lw=1.8 if hot else 1.4, ls="-" if hot else "--"))
    label(ax, x + 0.15, y + h - 0.25, title, fs=10, ha="left", color=RED if hot else INK, bold=hot)


def cut(ax, x, y0, y1):
    ax.plot([x, x], [y0, y1], color=RED, lw=2.0, ls="--")
    label(ax, x, y1 + 0.3, "끊김", fs=11, color=RED, bold=True)


def request(ax, x, ytop, ybot, hot=False):
    arrow(ax, (x, ytop), (x, ybot), color=RED if hot else INK, lw=2.0 if hot else 1.6, ms=14)


# ── 그림 1: 네트워크가 끊겨 A 혼자인 쪽과 B·C인 쪽으로 갈린다 ────────────────
def split(ax):
    group(ax, 0.2, 0.2, 3.4, 2.6, "1대")
    node(ax, 0.7, 0.5, "노드 A", "stock 1")
    request(ax, 2.7, 3.6, 2.0)
    cut(ax, 4.4, 0.1, 3.4)
    ax.plot([3.15, 6.0], [1.2, 1.2], color=RED, lw=1.4, ls=":")
    label(ax, 4.4, 1.2, "✕", fs=16, color=RED, bold=True)
    group(ax, 5.2, 0.2, 6.6, 2.6, "2대")
    node(ax, 6.0, 0.5, "노드 B", "stock 1")
    node(ax, 9.0, 0.5, "노드 C", "stock 1")
    ax.plot([8.45, 8.95], [1.2, 1.2], color=GREY, lw=1.6)
    request(ax, 7.6, 3.6, 2.0)
    label(ax, 2.9, 3.35, "요청", fs=9.5, color=INK, ha="left")
    label(ax, 7.8, 3.35, "요청", fs=9.5, color=INK, ha="left")


# ── 그림 2: 과반이 없는 A 쪽은 거절하고 B·C 쪽만 판다 ──────────────────────
def consistent(ax):
    group(ax, 0.2, 0.2, 3.4, 2.6, "1대 · 과반 아님", hot=True)
    node(ax, 0.7, 0.5, "노드 A", "stock 1", hot=True)
    request(ax, 2.7, 3.6, 2.0, hot=True)
    label(ax, 1.9, -0.3, "거절", fs=12, color=RED, bold=True)
    cut(ax, 4.4, 0.1, 3.4)
    group(ax, 5.2, 0.2, 6.6, 2.6, "2대 · 과반")
    node(ax, 6.0, 0.5, "노드 B", "stock 0")
    node(ax, 9.0, 0.5, "노드 C", "stock 0")
    ax.plot([8.45, 8.95], [1.2, 1.2], color=GREY, lw=1.6)
    request(ax, 7.6, 3.6, 2.0)
    label(ax, 8.5, -0.3, "판매", fs=12, color="#222", bold=True)


# ── 그림 3: 끊긴 동안 2와 3으로 달랐다가 다시 이어지면 모두 4가 된다 ──────────
def available(ax):
    label(ax, 3.4, 3.2, "끊긴 동안", fs=11.5, bold=True)
    node(ax, 0.1, 1.3, "노드 A", "좋아요 2", mono=False, w=2.0, hot_value=True)
    ax.plot([2.45, 2.45], [0.9, 3.0], color=RED, lw=2.0, ls="--")
    node(ax, 2.8, 1.3, "노드 B", "좋아요 3", mono=False, w=2.0, hot_value=True)
    node(ax, 5.0, 1.3, "노드 C", "좋아요 3", mono=False, w=2.0, hot_value=True)
    ax.plot([7.6, 7.6], [0.6, 3.4], color=GREY, lw=1.4)
    label(ax, 7.6, 0.35, "다시 이어짐", fs=10, color=INK)
    label(ax, 10.9, 3.2, "이어진 뒤", fs=11.5, bold=True)
    node(ax, 8.2, 1.3, "노드 A", "좋아요 4", mono=False, w=1.75)
    node(ax, 10.15, 1.3, "노드 B", "좋아요 4", mono=False, w=1.75)
    node(ax, 12.1, 1.3, "노드 C", "좋아요 4", mono=False, w=1.75)


if __name__ == "__main__":
    make(split, "ds08-split.svg", -0.2, 4.0)
    make(consistent, "ds08-consistent.svg", -0.7, 4.0)
    make(available, "ds08-available.svg", 0.0, 3.6, w=14)

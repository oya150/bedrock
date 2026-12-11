"""쿠버네티스 13편 그림 만들기. 실행: python lab/fig_k8s13.py  → docs/kubernetes/img/13/*.svg

예시는 데이터베이스 파드 db의 디스크. 블록 0~4, 스냅샷 층에 a, b, c, d(블록 4는 빈 자리).
스냅샷을 찍은 다음 블록 2를 X로 덮어쓰고 블록 4에 e를 쓴다. 5절은 db와 검색 저장소 search.
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강. 화살표는 "읽기나 변경이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("13", topic="kubernetes")
FILM = "#eaf2fb"
BASE = ["a", "b", "c", "d", ""]
TOP = ["", "", "X", "", "e"]
X0, W, GAP, H = 2.8, 1.0, 0.12, 0.75
ROW_W = 5 * (W + GAP) - GAP


def bx(i):
    return X0 + i * (W + GAP)


def make(draw, name, y0, y1, w=10.5):
    fig, ax = canvas(0.62 * w, 0.62 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def row(ax, y, items, name, film=False, hot=(), dim=(), name_hot=False, nums=False):
    """블록 다섯 자리 한 줄. film=위에 덮은 층(빈 자리는 점선)."""
    label(ax, 0.2, y + H / 2, name, fs=11, ha="left", color=RED if name_hot else INK, bold=name_hot)
    for i, s in enumerate(items):
        x = bx(i)
        if nums:
            label(ax, x + W / 2, y + H + 0.35, f"블록 {i}", fs=9.5, color=INK)
        if not s:
            ax.add_patch(Rectangle((x, y), W, H, fc=FILM if film else "white",
                                   ec=GREY, lw=1.0, ls="--" if film else "-"))
        else:
            cell(ax, x, y, W, H, s, hot=i in hot, dim=i in dim, fs=12,
                 fc=PINK if i in hot else (FILM if film else None))


def frame(ax, y, color=RED, ls="--", lw=1.6):
    ax.add_patch(Rectangle((X0 - 0.15, y - 0.15), ROW_W + 0.3, H + 0.3, fill=False, ec=color, lw=lw, ls=ls))


# 그림 1: 지금 층을 잠그고 빈 층을 덮는다
def layers(ax):
    row(ax, 2.0, [""] * 5, "새 층", film=True, name_hot=True, nums=True)
    frame(ax, 2.0)
    row(ax, 0.4, BASE, "스냅샷 층")
    label(ax, X0 + ROW_W + 0.25, 0.4 + H / 2, "잠금", fs=11, ha="left", color=INK, bold=True)


# 그림 2: 바뀐 블록은 위층에만, 읽기는 위층부터
def read(ax):
    row(ax, 1.6, TOP, "새 층", film=True, hot=(2,), nums=True)
    row(ax, 0.0, BASE, "스냅샷 층", dim=(2,))
    x2 = bx(2) + W / 2
    arrow(ax, (x2, 3.55), (x2, 1.6 + H + 0.05), color=RED, ms=13, lw=2)
    label(ax, x2, 3.8, "블록 2 읽기", fs=10.5, color=RED, bold=True)
    x0 = bx(0) + W / 2
    arrow(ax, (x0, 3.55), (x0, H + 0.05), color=RED, ms=13, lw=2)
    label(ax, x0, 3.8, "블록 0 읽기", fs=10.5, color=RED, bold=True)
    cell(ax, bx(0), 0.0, W, H, "a", hot=True, fs=12)


# 그림 3: 위층을 떼어 낸다
def revert(ax):
    row(ax, 1.8, TOP, "새 층", film=True, dim=(2, 4))
    frame(ax, 1.8)
    ax.plot([X0 - 0.15, X0 + ROW_W + 0.15], [1.65, 1.8 + H + 0.15], color=RED, lw=2.2)
    label(ax, X0 + ROW_W / 2, 3.15, "떼어 냄", fs=11.5, color=RED, bold=True)
    row(ax, 0.2, BASE, "스냅샷 층", hot=(0, 1, 2, 3), name_hot=True)


# 그림 4: 찍는 순서. 위는 db 먼저(앞서 나감), 아래는 search 먼저(따라잡음)
def order(ax):
    def store(x, y, name, rows, hot=(), missing=False):
        label(ax, x + 1.25, y + 1.15, name, fs=10.5, color=INK, bold=True)
        for k, r in enumerate(rows):
            cell(ax, x + k * 0.42, y, 0.42, 0.7, r, hot=(r in hot), fs=10)
        if missing:
            ax.add_patch(Rectangle((x + len(rows) * 0.42, y), 0.42, 0.7, fc="white", ec=GREY, lw=1.0, ls="--"))

    def line(y, title, db_first):
        label(ax, 0.1, y + 0.35, title, fs=11, ha="left", color=INK, bold=True)
        if db_first:
            store(2.4, y, "되돌린 db", list("12345"), missing=True)
            store(6.0, y, "되돌린 search", list("123456"), hot=("6",))
            label(ax, 8.7, y + 0.35, "db에 없음", fs=10.5, ha="left", color=RED, bold=True)
        else:
            store(2.4, y, "되돌린 db", list("123456"), hot=("6",))
            store(6.0, y, "되돌린 search", list("12345"), missing=True)
            arrow(ax, (2.4 + 5 * 0.42 + 0.21, y - 0.05), (6.0 + 5 * 0.42 + 0.21, y - 0.05),
                  color=RED, ms=13, lw=2, rad=0.3)
            label(ax, 8.7, y + 0.35, "따라잡기", fs=10.5, ha="left", color=RED, bold=True)

    line(2.6, "db 먼저", True)
    line(0.0, "search 먼저", False)


if __name__ == "__main__":
    make(layers, "k8s13-layers.svg", 0.1, 3.4)
    make(read, "k8s13-read.svg", -0.3, 4.1)
    make(revert, "k8s13-revert.svg", 0.0, 3.5)
    make(order, "k8s13-order.svg", -0.9, 4.1, w=11)

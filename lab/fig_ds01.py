"""분산 시스템 1편 그림 만들기. 실행: python lab/fig_ds01.py  → docs/distributed/img/01/*.svg

예시는 이 편 안에서만 쓴다. 노드 A가 결제를 맡은 노드 B에 결제 p-7을 부탁한다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "요청과 답이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("01", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, w=1.9, h=0.8, hot=False):
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.0 if hot else 1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True, color=RED if hot else "#222")


def result(ax, x, y, s, hot=False, w=1.5, h=0.65):
    box(ax, x, y, w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.0 if hot else 1.3)
    label(ax, x + w / 2, y + h / 2, s, fs=11, color=RED if hot else "#222", bold=hot)


def cross(ax, x, y, r=0.2, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def dashed(ax, a, b, color=GREY, ms=13):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=color, lw=1.6, ls="--"))


# ── 그림 1: 함수 호출은 결과가 둘, 네트워크 너머 호출은 셋 ─────────────
def results(ax):
    # 왼쪽: 프로세스 하나 안의 함수 호출
    box(ax, 0.2, 1.7, 5.6, 2.5, fc="white", ec=GREY, lw=1.3)
    label(ax, 3.0, 3.85, "프로세스 하나", fs=11, color=INK)
    node(ax, 0.5, 2.0, "호출한 코드", w=2.3)
    box(ax, 3.9, 2.0, 1.6, 0.8, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 4.7, 2.4, "charge()", fs=11, family=MONO)
    arrow(ax, (2.95, 2.6), (3.8, 2.6), ms=12, lw=1.6)
    arrow(ax, (3.8, 2.2), (2.95, 2.2), ms=12, lw=1.6)
    result(ax, 1.3, 0.6, "값")
    result(ax, 3.2, 0.6, "오류")
    label(ax, 3.0, 0.15, "결과 둘", fs=11, color=INK)
    # 가운데 세로선
    ax.plot([6.4, 6.4], [0.1, 4.2], color=GREY, lw=1.2, ls="--")
    # 오른쪽: 네트워크 너머 호출
    node(ax, 6.9, 2.4, "노드 A")
    node(ax, 10.8, 2.4, "노드 B")
    ax.plot([9.85, 9.85], [2.0, 3.6], color=GREY, lw=6, alpha=0.5)
    label(ax, 9.85, 3.85, "네트워크", fs=10, color=INK)
    arrow(ax, (8.9, 3.0), (10.7, 3.0), ms=12, lw=1.6)
    arrow(ax, (10.7, 2.6), (8.9, 2.6), ms=12, lw=1.6)
    result(ax, 7.3, 0.6, "값")
    result(ax, 9.1, 0.6, "오류")
    result(ax, 10.9, 0.6, "모름", hot=True)
    label(ax, 9.85, 0.15, "결과 셋", fs=11, color=RED, bold=True)


# ── 그림 2: 답이 없는 까닭 셋은 노드 A에서 똑같아 보인다 ──────────────
def why(ax):
    rows = [
        ("요청 사라짐", "결제 안 함"),
        ("답 사라짐", "결제함"),
        ("아직 처리 중", "처리 중"),
    ]
    for k, (title, state) in enumerate(rows):
        y = 4.6 - k * 2.0
        label(ax, 0.1, y + 0.4, title, fs=11, ha="left", bold=True)
        node(ax, 2.4, y, "노드 A")
        node(ax, 8.6, y, "노드 B")
        label(ax, 3.35, y - 0.35, "답 없음", fs=10.5, color=RED, bold=True)
        label(ax, 10.8, y + 0.4, state, fs=11, ha="left")
        up, down = y + 0.6, y + 0.2
        if k == 0:
            ax.plot([4.4, 6.3], [up, up], color=INK, lw=1.8)
            cross(ax, 6.55, up)
        else:
            arrow(ax, (4.4, up), (8.5, up), ms=12, lw=1.6)
        if k == 1:
            ax.plot([8.5, 6.7], [down, down], color=INK, lw=1.8)
            cross(ax, 6.45, down)
        if k == 2:
            label(ax, 6.45, down, "…", fs=14, color=INK, bold=True)


# ── 그림 3: 노드 A는 0.5초에 그만두고 노드 B는 0.8초에 결제를 마친다 ──
def timeline(ax):
    def tx(t):
        return 2.6 + t * 8.0

    node(ax, 0.2, 2.6, "노드 A")
    node(ax, 0.2, 0.9, "노드 B")
    # 노드 A: 0~0.5초 기다림
    ax.add_patch(Rectangle((tx(0), 2.8), tx(0.5) - tx(0), 0.4, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, (tx(0) + tx(0.5)) / 2, 3.45, "기다림", fs=10, color=INK)
    # 노드 B: 0~0.8초 결제 처리
    ax.add_patch(Rectangle((tx(0.02), 1.1), tx(0.8) - tx(0.02), 0.4, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, (tx(0) + tx(0.8)) / 2, 0.8, "결제 처리", fs=10, color=INK)
    label(ax, tx(0.8) + 0.15, 1.3, "paid", fs=11, ha="left", family=MONO, color=RED, bold=True)
    # 요청
    arrow(ax, (tx(0), 2.75), (tx(0.02), 1.55), ms=11, lw=1.4)
    # 늦은 답: 노드 A는 이미 기다리기를 그만뒀다
    dashed(ax, (tx(0.8), 1.55), (tx(0.9), 2.6))
    # 타임아웃 선
    ax.plot([tx(0.5), tx(0.5)], [0.4, 3.9], color=RED, lw=1.8, ls="--")
    label(ax, tx(0.5), 4.1, "타임아웃 0.5초", fs=10.5, color=RED, bold=True)
    label(ax, tx(0.5) + 0.15, 3.0, "unknown", fs=11, ha="left", family=MONO, color=RED, bold=True)
    # 시간 눈금
    ax.plot([tx(0), tx(1.1)], [0.25, 0.25], color=INK, lw=1.2)
    for t, s in [(0, "0초"), (0.5, "0.5초"), (0.8, "0.8초"), (1.0, "1초")]:
        ax.plot([tx(t), tx(t)], [0.18, 0.32], color=INK, lw=1.2)
        label(ax, tx(t), -0.05, s, fs=9.5, color=INK)


if __name__ == "__main__":
    make(results, "ds01-results.svg", 13.0, -0.1, 4.4)
    make(why, "ds01-why.svg", 13.0, 0.1, 5.7)
    make(timeline, "ds01-timeout.svg", 12.4, -0.35, 4.4)

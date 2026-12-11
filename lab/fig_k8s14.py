"""쿠버네티스 14편 그림 만들기. 실행: python lab/fig_k8s14.py  → docs/kubernetes/img/14/*.svg

예시는 Longhorn 엔진이 디스크에서 블록 6을 읽는 일. 1~5절은 인터럽트와 폴링, 커널을 비켜 가는 길, 코어 하나.
6절 막대는 디스크를 많이 읽는 db와 계산이 대부분인 web. 막대 길이는 알아보기 쉽게 고른 예시다.
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강. 화살표는 "신호나 부탁이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("14", topic="kubernetes")


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, w, h, name, hot=False, dim=False, sub=None, fs=11):
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else PAPER), ec=ec, lw=2.2 if hot else 1.6)
    c = RED if hot else (GREY if dim else "#222")
    if sub:
        label(ax, x + w / 2, y + h * 0.65, name, fs=fs, bold=True, color=c)
        label(ax, x + w / 2, y + h * 0.3, sub, fs=9.5, color=c)
    else:
        label(ax, x + w / 2, y + h / 2, name, fs=fs, bold=True, color=c)


# 그림 1: 인터럽트(왼쪽)와 폴링(오른쪽)
def wait(ax):
    label(ax, 2.9, 4.6, "인터럽트", fs=12, bold=True)
    node(ax, 0.2, 2.8, 2.2, 1.1, "CPU", hot=True, sub="하던 일 멈춤")
    node(ax, 3.6, 2.8, 2.0, 1.1, "디스크", sub="블록 6 끝")
    node(ax, 0.2, 0.3, 2.2, 1.1, "엔진", sub="잠듦")
    arrow(ax, (3.5, 3.35), (2.55, 3.35), color=RED, lw=2.2, ms=14)
    arrow(ax, (1.3, 2.7), (1.3, 1.5), lw=1.6, ms=12)
    label(ax, 1.5, 2.1, "깨우기", fs=10, ha="left", color=INK)
    ax.plot([6.15, 6.15], [0.1, 4.8], color=GREY, lw=1.2, ls="--")
    label(ax, 9.1, 4.6, "폴링", fs=12, bold=True)
    node(ax, 6.6, 2.8, 2.0, 1.1, "엔진", hot=True)
    box(ax, 9.3, 2.6, 2.5, 1.5, fc=NOTE)
    label(ax, 10.55, 3.8, "끝난 일 목록", fs=10, color=INK)
    cell(ax, 9.55, 2.8, 2.0, 0.55, "블록 6 끝", fs=10)
    ax.add_patch(FancyArrowPatch((8.7, 3.55), (9.2, 3.55), arrowstyle="-|>", mutation_scale=12, color=RED, lw=2))
    ax.add_patch(FancyArrowPatch((9.2, 3.05), (8.7, 3.05), arrowstyle="-|>", mutation_scale=12, color=RED, lw=2))
    label(ax, 7.6, 2.3, "아직? 아직?", fs=10.5, color=RED, bold=True)
    node(ax, 9.55, 0.3, 2.0, 1.0, "디스크")
    arrow(ax, (10.55, 1.4), (10.55, 2.5), lw=1.6, ms=12)
    label(ax, 10.75, 1.95, "적기", fs=10, ha="left", color=INK)


# 그림 2: 보통 길(왼쪽)과 SPDK 엔진의 길(오른쪽)
def path(ax):
    for y in (3.0, 1.5):
        ax.plot([0.2, 11.8], [y, y], color=GREY, lw=1.0, ls="--")
    label(ax, 0.25, 3.75, "프로그램", fs=10, ha="left", color=INK)
    label(ax, 0.25, 2.25, "커널", fs=10, ha="left", color=INK)
    label(ax, 0.25, 0.75, "장치", fs=10, ha="left", color=INK)
    label(ax, 4.0, 4.75, "보통 길", fs=12, bold=True)
    label(ax, 9.3, 4.75, "v2 엔진", fs=12, bold=True, color=RED)
    # 보통 길
    node(ax, 3.0, 3.35, 2.0, 0.85, "엔진")
    node(ax, 3.0, 1.85, 2.0, 0.85, "드라이버")
    node(ax, 3.0, 0.35, 2.0, 0.85, "디스크")
    arrow(ax, (3.7, 3.3), (3.7, 2.8), lw=1.6, ms=12)
    label(ax, 2.85, 3.05, "시스템 호출", fs=9.5, ha="right", color=INK)
    arrow(ax, (3.7, 1.8), (3.7, 1.3), lw=1.6, ms=12)
    arrow(ax, (4.3, 1.3), (4.3, 1.8), lw=1.6, ms=12)
    label(ax, 5.15, 1.55, "인터럽트", fs=9.5, ha="left", color=INK)
    # v2 엔진
    node(ax, 8.3, 3.35, 2.0, 0.85, "SPDK 엔진", hot=True, fs=10.5)
    node(ax, 8.3, 1.85, 2.0, 0.85, "드라이버", dim=True)
    label(ax, 10.45, 2.27, "손 뗌", fs=9.5, ha="left", color=GREY)
    node(ax, 8.3, 0.35, 2.0, 0.85, "디스크")
    ax.add_patch(FancyArrowPatch((8.25, 3.6), (8.25, 0.95), arrowstyle="-|>", mutation_scale=14, color=RED, lw=2.2,
                                 connectionstyle="arc3,rad=0.55"))
    label(ax, 6.75, 2.3, "직접", fs=10.5, color=RED, bold=True)
    label(ax, 6.75, 1.9, "폴링", fs=10.5, color=RED, bold=True)


# 그림 3: 일이 없는 밤에도 코어 1은 꽉 찬다
def core(ax):
    label(ax, 6.0, 4.2, "일이 없는 밤", fs=12, bold=True)
    for k in range(4):
        x = 0.8 + k * 2.8
        ax.add_patch(Rectangle((x, 0.6), 2.2, 2.9, fc="white", ec=INK, lw=1.5))
        label(ax, x + 1.1, 0.25, f"코어 {k + 1}", fs=10.5, color=INK)
        if k == 0:
            ax.add_patch(Rectangle((x, 0.6), 2.2, 2.9, fc=PINK, ec=RED, lw=2.2))
            label(ax, x + 1.1, 2.05, "폴링", fs=11.5, color=RED, bold=True)
        else:
            ax.add_patch(Rectangle((x, 0.6), 2.2, 0.35, fc=LIGHT, ec=GREY, lw=1.0))
            label(ax, x + 1.1, 1.25, "앱", fs=10, color=GREY)


# 그림 4: 디스크 몫이 큰 db와 계산 몫이 큰 web
def bars(ax):
    def bar(y, name, disk, calc, hot=False):
        label(ax, 1.3, y + 0.25, name, fs=10.5, ha="right", color=INK)
        ax.add_patch(Rectangle((1.6, y), disk, 0.5, fc=PINK if hot else LIGHT, ec=RED if hot else INK, lw=1.8 if hot else 1.2))
        ax.add_patch(Rectangle((1.6 + disk, y), calc, 0.5, fc="white", ec=INK, lw=1.2))

    label(ax, 0.2, 4.35, "db", fs=12, ha="left", bold=True)
    bar(3.6, "v1", 6.5, 1.5)
    bar(2.9, "v2", 2.0, 1.5, hot=True)
    label(ax, 0.2, 2.05, "web", fs=12, ha="left", bold=True)
    bar(1.3, "v1", 1.2, 6.8)
    bar(0.6, "v2", 0.6, 6.8, hot=True)
    ax.add_patch(Rectangle((8.9, 4.75), 0.4, 0.3, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, 9.45, 4.9, "디스크", fs=10, ha="left", color=INK)
    ax.add_patch(Rectangle((10.5, 4.75), 0.4, 0.3, fc="white", ec=INK, lw=1.2))
    label(ax, 11.05, 4.9, "계산", fs=10, ha="left", color=INK)


if __name__ == "__main__":
    make(wait, "k8s14-wait.svg", 0.0, 5.0)
    make(path, "k8s14-path.svg", 0.1, 5.1)
    make(core, "k8s14-core.svg", -0.1, 4.6)
    make(bars, "k8s14-bars.svg", 0.3, 5.2)

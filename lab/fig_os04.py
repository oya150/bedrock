"""운영체제 4편 그림 만들기. 실행: python lab/fig_os04.py  → docs/os/img/04/*.svg

예시는 이 편 안에서만 쓴다. 요청 셋(req1~req3)을 처리하는 handle 함수가 저마다 1초씩 다른 서버의 답을 기다린다.
스레드와 프로세스는 이름 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
이 편 그림에는 화살표를 쓰지 않는다. 시간 축은 선과 눈금으로, 같이 쓰는 메모리는 선으로 잇는다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("04", "os")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, xmax=12):
    fig, ax = canvas(0.6 * xmax, 0.6 * (y1 - y0), xmax, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), xmax, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def rbox(ax, x, y, w, h, fc=NOTE, ec=INK, lw=1.2, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.14",
                                fc=fc, ec=ec, lw=lw, ls=ls))


def mono(ax, x, y, s, color="#222", fs=11):
    ax.text(x, y, s, fontsize=fs, family=MONO, ha="center", va="center", color=color)


# ── 그림 1: 하나씩 하면 3초, 스레드 셋이면 기다림이 겹쳐 1초 남짓 ─────────
def overlap(ax):
    X0, U = 2.4, 2.8  # 0초 자리, 1초 폭

    def bar(y, t0, name):
        rbox(ax, X0 + t0 * U + 0.03, y, U - 0.06, 0.55, fc=LIGHT, ec=INK)
        mono(ax, X0 + t0 * U + U / 2, y + 0.275, name, fs=10.5)

    label(ax, 0.3, 5.15, "하나씩", fs=11.5, ha="left", bold=True)
    label(ax, 0.3, 4.45, "스레드 1", fs=10.5, ha="left", color=INK)
    for k, name in enumerate(["req1", "req2", "req3"]):
        bar(4.17, k, name)
    ax.plot([X0 + 3 * U] * 2, [4.0, 4.95], color=RED, lw=2.4)
    label(ax, X0 + 3 * U + 0.15, 4.75, "3초", fs=11, color=RED, bold=True, ha="left")

    label(ax, 0.3, 3.35, "스레드 셋", fs=11.5, ha="left", bold=True)
    for k, name in enumerate(["req1", "req2", "req3"]):
        y = 2.6 - k * 0.75
        label(ax, 0.3, y + 0.275, f"스레드 {k + 1}", fs=10.5, ha="left", color=INK)
        bar(y, 0, name)
    ax.plot([X0 + U + 0.06] * 2, [1.0, 3.3], color=RED, lw=2.4)
    label(ax, X0 + U + 0.2, 3.1, "1초 남짓", fs=11, color=RED, bold=True, ha="left")

    ax.plot([X0, X0 + 3 * U], [0.7, 0.7], color=INK, lw=1.2)
    for t in range(4):
        ax.plot([X0 + t * U] * 2, [0.62, 0.78], color=INK, lw=1.2)
        label(ax, X0 + t * U, 0.35, f"{t}초", fs=10, color=INK)


# ── 그림 2: 프로세스 하나 안에서 메모리는 같이, 하던 자리는 따로 ──────────
def inside(ax):
    rbox(ax, 0.3, 0.3, 11.4, 5.0, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 0.65, 4.95, "프로세스", fs=11.5, ha="left", bold=True)
    rbox(ax, 2.0, 3.35, 8.0, 1.25, fc=PINK, ec=RED, lw=2.0)
    label(ax, 6.0, 4.85, "같이 쓰는 메모리", fs=11, color=RED, bold=True)
    for x, s in [(3.5, "코드"), (6.0, "results"), (8.5, "count")]:
        mono(ax, x, 3.98, s) if s != "코드" else label(ax, x, 3.98, s, fs=11)
    for k in range(3):
        x = 0.9 + k * 3.7
        ax.plot([x + 1.6, x + 1.6], [2.55, 3.33], color=RED, lw=1.4)
        rbox(ax, x, 0.6, 3.2, 1.95, fc=NOTE, ec=INK, lw=1.4)
        label(ax, x + 1.6, 2.2, f"스레드 {k + 1}", fs=11, bold=True)
        ax.add_patch(Rectangle((x + 0.25, 1.35), 2.7, 0.5, fc="white", ec=GREY, lw=1.0))
        label(ax, x + 1.6, 1.6, "하던 자리", fs=10, color=INK)
        ax.add_patch(Rectangle((x + 0.25, 0.75), 2.7, 0.5, fc="white", ec=GREY, lw=1.0))
        mono(ax, x + 1.6, 1.0, f"name = req{k + 1}", fs=9.5, color=INK)


# ── 그림 3: 스레드 하나가 망가지면 모두, 프로세스 하나가 망가지면 하나만 ────
def crash(ax):
    def cross(x, y, r=0.3):
        ax.plot([x - r, x + r], [y - r, y + r], color=RED, lw=2.6)
        ax.plot([x - r, x + r], [y + r, y - r], color=RED, lw=2.6)

    # 왼쪽: 프로세스 하나 안에 스레드 셋
    label(ax, 2.8, 4.05, "프로세스 하나, 스레드 셋", fs=11, bold=True)
    rbox(ax, 0.3, 1.0, 5.0, 2.6, fc="white", ec=RED, lw=1.6, ls="--")
    for k in range(3):
        x = 0.6 + k * 1.55
        bad = k == 1
        rbox(ax, x, 1.5, 1.3, 1.3, fc=PINK if bad else LIGHT, ec=RED if bad else GREY)
        label(ax, x + 0.65, 2.15, f"스레드\n{k + 1}", fs=10, color=RED if bad else GREY)
        if bad:
            cross(x + 0.65, 3.15, 0.2)
    label(ax, 2.8, 0.55, "모두 끝남", fs=11, color=RED, bold=True)

    # 오른쪽: 프로세스 셋
    label(ax, 9.2, 4.05, "프로세스 셋", fs=11, bold=True)
    for k in range(3):
        x = 6.7 + k * 1.75
        bad = k == 1
        rbox(ax, x, 1.0, 1.5, 2.6, fc="white" if bad else PAPER, ec=RED if bad else INK, lw=1.6, ls="--" if bad else "-")
        rbox(ax, x + 0.1, 1.5, 1.3, 1.3, fc=PINK if bad else NOTE, ec=RED if bad else INK)
        label(ax, x + 0.75, 2.15, "스레드", fs=10, color=RED if bad else "#222")
        if bad:
            cross(x + 0.75, 3.15, 0.2)
    label(ax, 9.2, 0.55, "하나만 끝남", fs=11, color=INK, bold=True)


if __name__ == "__main__":
    make(overlap, "os04-overlap.svg", 0.0, 5.5)
    make(inside, "os04-inside.svg", 0.1, 5.5)
    make(crash, "os04-crash.svg", 0.2, 4.4)

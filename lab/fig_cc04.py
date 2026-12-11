"""동시성 4편 그림 만들기. 실행: python lab/fig_cc04.py  → docs/concurrency/img/04/*.svg

예시는 사진 줄이기다. 생산자 스레드 A가 사진 이름을 큐에 넣고 소비자 스레드 B, C가 꺼낸다.
스레드는 이름을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다.
화살표는 이 편에서 "일이 옮겨 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("04", "concurrency")


def make(draw, name, y0, y1, w=12.0):
    """가로 0~w, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thread(ax, cx, cy, name, hot=False, w=1.8, h=0.75, fs=11.5):
    """스레드 하나: 이름을 단 둥근 네모. (cx, cy)는 가운데."""
    ec = RED if hot else INK
    fc = PINK if hot else "white"
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.08", fc=fc, ec=ec, lw=1.8))
    label(ax, cx, cy, name, fs=fs, color=RED if hot else "#222", bold=hot)


# ── 그림 1: 한쪽은 넣고 다른 쪽은 꺼내요 ─────────────────────────────
def handoff(ax):
    thread(ax, 1.1, 2.0, "스레드 A")
    label(ax, 1.1, 1.2, "생산자", fs=10.5, color=INK)
    arrow(ax, (2.15, 2.0), (3.15, 2.0), color=RED, ms=14, lw=1.9)
    label(ax, 2.65, 2.4, "넣기", fs=10.5, color=RED)
    ax.add_patch(Rectangle((3.2, 1.55), 4.6, 0.9, fc=PINK, ec=RED, lw=2.0))
    label(ax, 5.5, 2.85, "큐", fs=12, color=RED, bold=True)
    for k, s in enumerate(["c.jpg", "b.jpg", "a.jpg"]):
        cell(ax, 3.35 + k * 1.45, 1.7, 1.35, 0.6, s, fs=10.5)
    label(ax, 3.5, 1.2, "끝", fs=10, color=INK)
    label(ax, 7.5, 1.2, "앞", fs=10, color=INK)
    for cy, name in [(3.0, "스레드 B"), (1.0, "스레드 C")]:
        arrow(ax, (7.9, 2.0), (9.6, cy), color=RED, ms=13, lw=1.6)
        thread(ax, 10.6, cy, name)
    label(ax, 8.5, 2.95, "꺼내기", fs=10.5, color=RED)
    label(ax, 10.6, 0.2, "소비자", fs=10.5, color=INK)


# ── 그림 2: 쉬지 않고 확인하기와 0.1초씩 자며 확인하기 ───────────────
def busy(ax):
    x0, xa = 2.9, 9.0  # 줄 시작, 일 도착
    for y, name in [(3.4, "쉬지 않고 확인"), (1.4, "0.1초씩 자며 확인")]:
        label(ax, 0.1, y + 0.3, name, fs=10.5, ha="left", bold=True)
        label(ax, 0.1, y - 0.2, "CPU", fs=9.5, ha="left", color=INK)
    # 위: 확인이 CPU를 꽉 채워요
    n = 14
    w = (xa - x0) / n
    for k in range(n):
        ax.add_patch(Rectangle((x0 + k * w, 3.1), w - 0.05, 0.6, fc=PINK, ec=RED, lw=1.0))
    label(ax, (x0 + xa) / 2, 3.95, "확인 확인 확인 ⋯", fs=10, color=RED, bold=True)
    cell(ax, xa + 0.05, 3.1, 1.4, 0.6, "처리", fs=10.5)
    # 아래: 가끔 확인하고 늦게 알아차려요
    for k in range(4):
        x = x0 + k * 1.75
        cell(ax, x, 1.1, 0.35, 0.6, "", fs=9)
        if k < 3:
            ax.plot([x + 0.4, x + 1.7], [1.4, 1.4], color=GREY, lw=1.2, ls="--")
    label(ax, x0 + 1.05, 1.95, "잠", fs=10, color=INK)
    xc = x0 + 4 * 1.75 + 0.4  # 도착 다음 확인
    ax.add_patch(Rectangle((xa, 1.1), xc - xa, 0.6, fc="white", ec=RED, lw=1.6, ls="--"))
    label(ax, (xa + xc) / 2, 0.75, "늦음", fs=10, color=RED, bold=True)
    cell(ax, xc, 1.1, 0.35, 0.6, "", fs=9)
    cell(ax, xc + 0.4, 1.1, 1.4, 0.6, "처리", fs=10.5)
    ax.plot([xa, xa], [0.6, 4.4], color=INK, lw=1.2, ls=":")
    label(ax, xa, 4.65, "일 도착", fs=10, color="#222")


# ── 그림 3: queue.Queue 속 ─────────────────────────────────────────
def queue_inside(ax):
    thread(ax, 0.95, 2.25, "스레드 A", w=1.5, fs=10.5)
    thread(ax, 11.05, 2.25, "스레드 B", w=1.5, fs=10.5)
    ax.add_patch(Rectangle((2.6, 0.6), 6.8, 3.7, fc=PAPER, ec=INK, lw=1.8))
    label(ax, 2.8, 3.95, "queue.Queue", fs=11.5, ha="left", bold=True)
    cell(ax, 3.6, 2.85, 1.6, 0.6, "락", fs=10.5)
    cell(ax, 5.6, 2.85, 2.8, 0.6, "조건 변수", fs=10.5)
    label(ax, 6.0, 2.25, "일 목록", fs=10, color=INK)
    for k, s in enumerate(["b.jpg", "a.jpg"]):
        cell(ax, 4.4 + k * 1.75, 1.2, 1.6, 0.6, s, fs=10)
    cell(ax, 2.2, 1.95, 0.8, 0.6, "put", hot=True, fs=10.5)
    cell(ax, 9.0, 1.95, 0.8, 0.6, "get", hot=True, fs=10.5)
    arrow(ax, (1.75, 2.25), (2.15, 2.25), color=RED, ms=12, lw=1.6)
    arrow(ax, (9.85, 2.25), (10.25, 2.25), color=RED, ms=12, lw=1.6)


# ── 그림 4: 한도가 없을 때와 있을 때 ────────────────────────────────
def bounded(ax):
    for y, name in [(3.6, "한도 없음"), (1.0, "한도 2")]:
        label(ax, 0.1, y + 1.0, name, fs=11, ha="left", bold=True)
    # 위: 큐가 끝없이 길어져요
    thread(ax, 0.85, 3.75, "스레드 A", w=1.4, fs=10)
    arrow(ax, (1.65, 3.75), (1.95, 3.75), color=GREY, ms=11, lw=1.4)
    for k in range(7):
        cell(ax, 2.0 + k * 0.95, 3.45, 0.85, 0.6, "일", hot=True, fs=10)
    label(ax, 8.85, 3.75, "⋯", fs=16, color=RED, bold=True)
    arrow(ax, (9.3, 3.75), (10.25, 3.75), color=GREY, ms=11, lw=1.4)
    thread(ax, 11.05, 3.75, "스레드 B", w=1.4, fs=10)
    # 아래: 꽉 차면 넣는 쪽이 기다려요
    thread(ax, 0.85, 1.15, "스레드 A", hot=True, w=1.4, fs=10)
    label(ax, 0.85, 0.4, "기다림", fs=10.5, color=RED, bold=True)
    ax.plot([1.65, 1.95], [1.15, 1.15], color=RED, lw=1.4, ls="--")
    ax.add_patch(Rectangle((2.0, 0.75), 2.0, 0.8, fc="white", ec=INK, lw=1.6))
    for k in range(2):
        cell(ax, 2.05 + k * 1.0, 0.85, 0.9, 0.6, "일", fs=10)
    label(ax, 3.0, 1.85, "꽉 참", fs=10, color=INK)
    arrow(ax, (4.1, 1.15), (10.25, 1.15), color=GREY, ms=11, lw=1.4)
    thread(ax, 11.05, 1.15, "스레드 B", w=1.4, fs=10)


if __name__ == "__main__":
    make(handoff, "cc04-handoff.svg", -0.1, 3.6)
    make(busy, "cc04-busy.svg", 0.4, 4.9)
    make(queue_inside, "cc04-queue-inside.svg", 0.4, 4.5)
    make(bounded, "cc04-bounded.svg", 0.1, 4.9)

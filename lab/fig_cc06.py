"""동시성 6편 그림 만들기. 실행: python lab/fig_cc06.py  → docs/concurrency/img/06/*.svg

예시는 이 편 안에서 세운 스레드 A·B와 공유 변수 data, ready다.
A가 data를 쓰고 ready를 켜면 B가 ready를 보고 data를 읽는다.
스레드는 "스레드 A" 라벨을 단 둥근 네모로 그린다. 사람 모양은 그리지 않는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다.
화살표는 이 편에서 "값이 건너가는 길" 하나로만 쓴다.
여기 그린 늦게 보임과 순서 바뀜은 파이썬에서 재현한 것이 아니다. 일반 원리를 줄여 그린 것이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("06", "concurrency")


def make(draw, name, y0, y1, xmax=12):
    """가로 0~xmax, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(0.6 * xmax, 0.6 * (y1 - y0), xmax, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), xmax, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thread(ax, x, y, name, w=1.8, h=0.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.25",
                                fc="white", ec=INK, lw=1.6))
    label(ax, x + w / 2, y + h / 2, name, fs=10.5)


def cross(ax, x, y, r=0.22, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


# ── 그림 1: 코어마다 있는 캐시 사본 ──────────────────────────────────
def cache(ax):
    for k, (x, val, dat) in enumerate([(0.5, "True", "42"), (6.5, "False", "0")]):
        box(ax, x, 2.2, 5.0, 2.9, fc=PAPER, round_=False)
        label(ax, x + 0.2, 4.8, f"코어 {k + 1}", fs=11.5, ha="left", bold=True)
        thread(ax, x + 0.3, 3.3, "스레드 " + "AB"[k])
        label(ax, x + 3.65, 4.75, "캐시", fs=10.5, color=INK)
        ax.add_patch(Rectangle((x + 2.45, 2.4), 2.4, 2.1, fc="white", ec=INK, lw=1.0, ls="--"))
        cell(ax, x + 2.6, 3.55, 2.1, 0.65, f"ready {val}", fs=11, hot=(k == 1))
        cell(ax, x + 2.6, 2.65, 2.1, 0.65, f"data {dat}", fs=11, hot=(k == 1))
    box(ax, 0.5, 0.3, 11.0, 1.2, fc=LIGHT, round_=False)
    label(ax, 6.0, 0.9, "메모리", fs=11.5, bold=True)
    for x in (3.65, 9.65):
        ax.plot([x, x], [1.5, 2.4], color=GREY, lw=1.4, ls="--")


# ── 그림 2: 순서를 바꿔도 A 혼자는 같아요 ─────────────────────────────
def swap(ax):
    for x0, title, lines, hot in [(0.3, "쓴 순서", ["data = 42", "ready = True"], False),
                                  (6.3, "바뀐 순서", ["ready = True", "data = 42"], True)]:
        label(ax, x0 + 2.9, 5.2, title, fs=11.5, color=RED if hot else INK, bold=True)
        for k, s in enumerate(lines):
            y = 4.1 - k * 0.85
            label(ax, x0 + 0.3, y + 0.32, str(k + 1), fs=11, color=INK, bold=True)
            cell(ax, x0 + 0.7, y, 4.4, 0.65, s, hot=hot, fs=11.5)
        label(ax, x0 + 2.9, 2.2, "끝난 뒤", fs=10.5, color=INK)
        cell(ax, x0 + 0.7, 1.2, 2.15, 0.65, "data 42", fs=11)
        cell(ax, x0 + 2.95, 1.2, 2.15, 0.65, "ready True", fs=11)
    ax.plot([6.0, 6.0], [1.0, 5.5], color=GREY, lw=1.0, ls=":")


# ── 그림 3: 약속은 같은 락을 잡는 쪽에만 이어져요 ───────────────────
def reader(ax):
    def col(x, top, items, hot=()):
        for k, s in enumerate(items):
            cell(ax, x, top - k * 0.8, 2.3, 0.6, s, hot=k in hot, fs=10.5)
        return [top - k * 0.8 for k in range(len(items))]

    for x0, title in [(0.2, "읽는 쪽도 락"), (6.2, "읽는 쪽은 락 없이")]:
        label(ax, x0 + 2.8, 5.7, title, fs=11.5, bold=True)
        label(ax, x0 + 1.25, 5.1, "스레드 A", fs=10.5, color=INK)
        label(ax, x0 + 4.25, 5.1, "스레드 B", fs=10.5, color=INK)
    ax.plot([6.0, 6.0], [-0.7, 5.9], color=GREY, lw=1.0, ls=":")
    a_items = ["락 잡기", "data = 42", "ready = True", "락 풀기"]
    b_top = 4.2 - 4 * 0.8
    # 왼쪽: 푼 쪽에서 잡은 쪽으로 값이 건너가요
    ya = col(0.3, 4.2, a_items, hot={3})
    yb = col(3.3, b_top, ["락 잡기", "ready 읽기", "data 읽기"], hot={0})
    arrow(ax, (2.65, ya[3] + 0.3), (3.25, yb[0] + 0.3), color=RED, ms=13, lw=1.8)
    # 오른쪽: 락 없이 읽으면 길이 없어요
    ya2 = col(6.3, 4.2, a_items)
    yb2 = col(9.3, b_top, ["ready 읽기", "data 읽기"])
    ax.plot([8.65, 9.25], [ya2[3] + 0.3, yb2[0] + 0.3], color=GREY, lw=1.5, ls="--")
    cross(ax, 8.95, (ya2[3] + yb2[0]) / 2 + 0.3)


if __name__ == "__main__":
    make(cache, "cc06-cache.svg", 0.1, 5.3)
    make(swap, "cc06-swap.svg", 0.9, 5.6)
    make(reader, "cc06-reader.svg", -0.9, 6.0)

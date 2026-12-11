"""동시성 8편 그림 만들기. 실행: python lab/fig_cc08.py  → docs/concurrency/img/08/*.svg

예시는 이 편 안에서 세운 코루틴 A·B·C(다른 서버의 답을 0.1초 기다리는 일)다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 쓰지 않는다. 시간은 왼쪽에서 오른쪽으로 흐른다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

OUT = outdir("08", "concurrency")


def make(draw, name, y0, y1, w=12, inch=7.2):
    """가로 0~w, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(inch, inch / w * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def seg(ax, x0, x1, y, s="", kind="work", h=0.5, fs=9.5):
    """시간 줄의 한 토막. kind: work(흰), hot(빨강), wait(회색 기다림)."""
    if kind == "wait":
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=LIGHT, ec=GREY, lw=0.8))
        color = INK
    elif kind == "hot":
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=PINK, ec=RED, lw=1.8))
        color = RED
    else:
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=NOTE, ec=INK, lw=1.1))
        color = "#222"
    if s:
        label(ax, (x0 + x1) / 2, y + h / 2, s, fs=fs, color=color, bold=kind == "hot")


def ticks(ax, x0, u, y, marks):
    for k, s in marks:
        ax.plot([x0 + k * u] * 2, [y + 0.1, y + 0.25], color=GREY, lw=1.0)
        label(ax, x0 + k * u, y - 0.1, s, fs=9, color=INK)


# ── 그림 1: 코루틴 셋을 스레드 하나가 번갈아 돌려요 ─────────────────────
def one_thread(ax):
    x0, d, wait = 2.3, 0.45, 6.0     # 짧은 일 폭 d, 기다림 폭
    for r, s in enumerate("ABC"):
        y = 4.2 - r * 0.75
        label(ax, x0 - 0.2, y + 0.25, f"코루틴 {s}", fs=10, ha="right")
        a = x0 + r * d                    # 처음 짧은 일
        b = x0 + 3 * d + wait + r * d     # 기다림이 끝나고 이어 가는 자리
        seg(ax, a, a + d, y, "")
        seg(ax, a + d, b, y, "기다림", kind="wait")
        seg(ax, b, b + d, y, "")
    ax.plot([x0, x0 + 6 * d + wait + 0.3], [2.05, 2.05], color=GREY, lw=1.0, ls=":")
    y = 1.2
    label(ax, x0 - 0.2, y + 0.25, "스레드 하나", fs=10.5, ha="right", color=RED, bold=True)
    for r, s in enumerate("ABC"):
        seg(ax, x0 + r * d, x0 + (r + 1) * d, y, s, kind="hot")
        b = x0 + 3 * d + wait + r * d
        seg(ax, b, b + d, y, s, kind="hot")


# ── 그림 2: 바뀔 수 있는 자리 ─────────────────────────────────────────
def mark(ax, x, y):
    ax.add_patch(Polygon([(x - 0.14, y + 0.25), (x + 0.14, y + 0.25), (x, y)], closed=True, fc=RED, ec=RED))


def switch_points(ax):
    x0 = 2.6
    y = 3.2
    label(ax, x0 - 0.3, y + 0.25, "스레드", fs=10.5, ha="right")
    xs = [x0, x0 + 2.0, x0 + 4.0, x0 + 6.0]
    for a, b, s in zip(xs, xs[1:], ["읽기", "더하기", "쓰기"]):
        seg(ax, a, b, y, s, fs=10)
    for x in xs:
        mark(ax, x, y + 0.6)
    y = 1.3
    label(ax, x0 - 0.3, y + 0.25, "코루틴", fs=10.5, ha="right")
    seg(ax, x0, x0 + 2.0, y, "await", kind="wait", fs=10)
    seg(ax, x0 + 2.0, x0 + 4.0, y, "읽기", fs=10)
    seg(ax, x0 + 4.0, x0 + 6.0, y, "더하기", fs=10)
    seg(ax, x0 + 6.0, x0 + 8.0, y, "쓰기", fs=10)
    for x in (x0, x0 + 2.0):
        mark(ax, x, y + 0.6)
    ax.add_patch(Polygon([(x0 + 8.6, 4.55), (x0 + 8.88, 4.55), (x0 + 8.74, 4.3)], closed=True, fc=RED, ec=RED))
    label(ax, x0 + 9.0, 4.42, "바뀔 수 있는 자리", fs=9.5, ha="left", color=RED)


# ── 그림 3: await asyncio.sleep vs time.sleep ──────────────────────────
def block(ax):
    x0, u, d = 2.6, 2.6, 0.3          # 0.1초 = u, 짧은 일 폭 d
    y = 3.3
    label(ax, x0 - 0.2, y + 0.25, "asyncio.sleep", fs=10, ha="right")
    for r, s in enumerate("ABC"):
        seg(ax, x0 + r * d, x0 + (r + 1) * d, y, s, fs=9)
    seg(ax, x0 + 3 * d, x0 + u, y, "기다림", kind="wait", fs=9)
    for r, s in enumerate("ABC"):
        seg(ax, x0 + u + r * d, x0 + u + (r + 1) * d, y, s, fs=9)
    y = 2.1
    label(ax, x0 - 0.2, y + 0.25, "time.sleep", fs=10, ha="right", color=RED, bold=True)
    for r, s in enumerate("ABC"):
        a = x0 + r * u
        seg(ax, a, a + d, y, s, fs=9)
        seg(ax, a + d, a + u, y, "스레드 잠", kind="hot", fs=9)
    ticks(ax, x0, u, 1.4, [(0, "0"), (1, "0.1초"), (2, "0.2초"), (3, "0.3초")])


if __name__ == "__main__":
    make(one_thread, "cc08-one-thread.svg", 0.9, 4.9)
    make(switch_points, "cc08-switch-points.svg", 1.0, 4.9)
    make(block, "cc08-block.svg", 1.0, 4.0)

"""동시성 1편 그림 만들기. 실행: python lab/fig_cc01.py  → docs/concurrency/img/01/*.svg

스레드는 "스레드 A" 라벨을 단 둥근 네모로 그린다. 값은 본문 코드와 같은 이름(count, value)으로 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "값을 읽고 쓰는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("01", "concurrency")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thread(ax, x, y, w, h, name):
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + w / 2, y + h - 0.35, name, fs=11.5, bold=True)


# ── 그림 1: 공유 변수 count 하나를 두 스레드가 같이 쓴다 ─────────────────
def shared(ax):
    thread(ax, 0.3, 0.6, 3.0, 2.2, "스레드 A")
    cell(ax, 0.8, 0.95, 2.0, 0.7, "value", fs=11.5)
    thread(ax, 8.7, 0.6, 3.0, 2.2, "스레드 B")
    cell(ax, 9.2, 0.95, 2.0, 0.7, "value", fs=11.5)
    cell(ax, 4.9, 1.4, 2.2, 0.9, "count  5", hot=True, fs=12.5)
    label(ax, 6.0, 2.75, "공유 변수", fs=11.5, color=RED, bold=True)
    arrow(ax, (3.45, 1.85), (4.75, 1.85), color=INK, ms=14, lw=1.6, style="<|-|>")
    arrow(ax, (8.55, 1.85), (7.25, 1.85), color=INK, ms=14, lw=1.6, style="<|-|>")
    label(ax, 4.1, 1.35, "읽기·쓰기", fs=10, color=INK)
    label(ax, 7.9, 1.35, "읽기·쓰기", fs=10, color=INK)


# ── 그림 2: 임계 구역은 읽기부터 쓰기까지 ───────────────────────────────
def section(ax):
    lines = ["def work():", "    global count", "    value = count", "    time.sleep(0.001)", "    count = value + 1"]
    ax.add_patch(Rectangle((0.3, 0.2), 6.6, 4.4, fc=PAPER, ec=INK, lw=1.2))
    for k, s in enumerate(lines):
        y = 4.05 - k * 0.8
        indent = (len(s) - len(s.lstrip())) // 4  # SVG는 앞 빈칸을 지우므로 들여쓰기는 위치로
        ax.text(0.7 + indent * 0.9, y, s.lstrip(), fontsize=12.5, family=MONO, ha="left", va="center", color="#222")
    ax.add_patch(FancyBboxPatch((1.4, 0.5), 4.5, 2.3, boxstyle="round,pad=0.05", fc="none", ec=RED, lw=2.4))
    label(ax, 7.3, 1.65, "임계 구역", fs=12, color=RED, bold=True, ha="left")
    label(ax, 7.3, 2.45, "읽기", fs=10.5, color=INK, ha="left")
    label(ax, 7.3, 0.85, "쓰기", fs=10.5, color=INK, ha="left")


# ── 그림 3: 세 단계가 덩어리째면 7, 섞이면 6 ───────────────────────────
def atomic(ax):
    rows = [("A 먼저", "AAABBB", "7"), ("B 먼저", "BBBAAA", "7"), ("섞임", "ABABAB", "6")]
    W, G = 0.95, 0.1
    X0 = 2.2
    label(ax, X0 + 3 * (W + G) + 0.15, 4.55, "단계 차례", fs=11, color=INK, bold=True)
    label(ax, 10.6, 4.55, "count", fs=11, color=INK, bold=True)
    for r, (name, seq, res) in enumerate(rows):
        y = 3.3 - r * 1.25
        bad = res == "6"
        label(ax, 0.3, y + 0.35, name, fs=11.5, ha="left", color=RED if bad else "#222", bold=bad)
        cx = lambda k: X0 + k * (W + G) + (0.3 if k >= 3 else 0)  # noqa: E731
        for k, ch in enumerate(seq):
            cell(ax, cx(k), y, W, 0.7, ch, fs=12, hot=bad, fc=None if bad else (NOTE if ch == "A" else LIGHT))
        if not bad:
            for g in (0, 3):
                ax.add_patch(FancyBboxPatch((cx(g) - 0.08, y - 0.08), 3 * W + 2 * G + 0.16, 0.86,
                                            boxstyle="round,pad=0.02", fc="none", ec=INK, lw=1.8))
        cell(ax, 10.1, y, 1.0, 0.7, res, hot=bad, fs=13)


# ── 그림 4: 틈이 좁으면 비껴가고 넓으면 걸린다 ──────────────────────────
def window(ax):
    def row(y, title, gap, bad):
        label(ax, 0.3, y + 1.55, title, fs=11.5, ha="left", color=RED if bad else "#222", bold=True)
        label(ax, 0.3, y + 0.75, "스레드 A", fs=10.5, ha="left")
        label(ax, 0.3, y - 0.05, "스레드 B", fs=10.5, ha="left")
        x = 2.2
        cell(ax, x, y + 0.45, 1.3, 0.6, "읽기", fs=10.5)
        ax.add_patch(Rectangle((x + 1.35, y + 0.45), gap, 0.6, fc=PINK if bad else "white", ec=RED, lw=1.6, ls="--"))
        cell(ax, x + 1.4 + gap, y + 0.45, 1.3, 0.6, "쓰기", fs=10.5)
        bx = 4.6
        cell(ax, bx, y - 0.35, 1.3, 0.6, "읽기", hot=bad, fs=10.5)
        ax.plot([bx + 0.65, bx + 0.65], [y + 0.3, y + 1.2], color=GREY, lw=1.0, ls=":")
        cell(ax, 10.4, y + 0.05, 1.0, 0.7, "6" if bad else "7", hot=bad, fs=13)

    label(ax, 10.9, 5.3, "count", fs=11, color=INK, bold=True)
    row(3.3, "sleep 없음", 0.3, False)
    row(0.6, "sleep 있음", 4.4, True)


if __name__ == "__main__":
    make(shared, "cc01-shared.svg", 0.3, 3.2)
    make(section, "cc01-section.svg", 0.0, 4.9)
    make(atomic, "cc01-atomic.svg", 0.6, 4.9)
    make(window, "cc01-window.svg", 0.0, 5.6)

"""운영체제 3편 그림 만들기. 실행: python lab/fig_os03.py  → docs/os/img/03/*.svg

예시는 이 편 안에서만 쓴다. 코어 둘인 컴퓨터에 spin.py 프로세스 열 개(A~J)가 돈다.
프로세스는 이름 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편 내내 "옮겨 감"(프로세스가 줄로, 하던 자리가 보관함으로)만 뜻한다.
시간 축은 화살표 대신 선과 "시간" 글자로 그린다. 조각 길이는 잰 값이 아니다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("03", "os")


def make(draw, name, y0, y1, xmax=12):
    fig, ax = canvas(0.6 * xmax, 0.6 * (y1 - y0), xmax, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), xmax, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def proc(ax, x, y, w, h, name, hot=False, dim=False, dashed=False, fs=11.5):
    """프로세스 하나 = 이름 라벨을 단 둥근 네모."""
    fc = PINK if hot else (LIGHT if dim else NOTE)
    ec = RED if hot else (GREY if dim else INK)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.12",
                                fc="white" if dashed else fc, ec=ec, lw=2.0 if hot else 1.2,
                                ls="--" if dashed else "-"))
    if name:
        label(ax, x + w / 2, y + h / 2, name, fs=fs, color=RED if hot else (GREY if dim else "#222"), bold=hot)


def time_line(ax, x0, x1, y):
    ax.plot([x0, x1], [y, y], color=INK, lw=1.2)
    label(ax, x1 + 0.15, y, "시간", fs=10.5, color=INK, ha="left")


# ── 그림 1: 코어 둘이 열 개를 시간 조각으로 번갈아 돌린다 ───────────────
def slices(ax):
    rows = [("코어 1", "ABCDEABCDE"), ("코어 2", "FGHIJFGHIJ")]
    W, G, X0 = 0.88, 0.06, 1.6
    for r, (name, seq) in enumerate(rows):
        y = 2.0 - r * 1.0
        label(ax, 0.75, y + 0.32, name, fs=11, color=INK)
        for k, ch in enumerate(seq):
            proc(ax, X0 + k * (W + G), y, W, 0.64, ch, hot=(ch == "A"), fs=11.5)
    time_line(ax, X0, X0 + 10 * (W + G) - G, 0.6)


# ── 그림 2: 조각을 다 쓴 A는 줄 끝으로, 줄 맨 앞 B가 코어 1로 ───────────
def queue(ax):
    for name, p, hot, x in [("코어 1", "A", True, 0.3), ("코어 2", "F", False, 8.7)]:
        y = 2.4
        box(ax, x, y, 3.0, 1.35, fc=PAPER, ec=INK, lw=1.5)
        label(ax, x + 1.5, y + 1.08, name, fs=10.5, color=INK)
        proc(ax, x + 0.95, y + 0.15, 1.1, 0.62, p, hot=hot)
    W, G, X0, Y = 0.78, 0.08, 0.3, 0.6
    label(ax, X0, Y - 0.35, "기다리는 줄", fs=11, ha="left", color=INK, bold=True)
    seq = "BCDEGHIJ"
    for k, ch in enumerate(seq):
        proc(ax, X0 + k * (W + G), Y, W, 0.62, ch, fs=11)
    xe = X0 + len(seq) * (W + G)
    proc(ax, xe, Y, W, 0.62, "", hot=True, dashed=True)
    arrow(ax, (3.35, 2.75), (xe + W / 2, Y + 0.72), color=RED, lw=2.0, ms=15, rad=-0.3)
    label(ax, 6.0, 3.05, "A는 줄 끝으로", fs=10.5, color=RED, bold=True)
    arrow(ax, (X0 + W / 2, Y + 0.7), (X0 + W / 2, 2.3), color=INK, lw=1.5, ms=13)
    label(ax, X0 + W / 2 + 0.2, 1.75, "B가 코어 1로", fs=10.5, color=INK, ha="left")


# ── 그림 3: 하던 자리를 적고 꺼낸다 (문맥 교환) ─────────────────────────
def switch(ax):
    box(ax, 0.3, 0.6, 3.6, 2.6, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 2.1, 2.85, "코어 1", fs=11, color=INK, bold=True)
    for k, s in enumerate(["다음 명령 자리", "중간 값"]):
        ax.add_patch(Rectangle((0.6, 1.75 - k * 0.85), 3.0, 0.62, fc="white", ec=INK, lw=1.0))
        label(ax, 2.1, 2.06 - k * 0.85, s, fs=10.5, color=INK)
    box(ax, 7.6, 0.3, 4.1, 3.3, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 9.65, 3.25, "커널 보관함", fs=11, color=INK, bold=True)
    proc(ax, 7.9, 1.95, 3.5, 0.9, "A  다음 명령 · 42", hot=True, fs=11)
    proc(ax, 7.9, 0.6, 3.5, 0.9, "B  다음 명령 · 7", fs=11)
    arrow(ax, (4.05, 2.4), (7.75, 2.4), color=RED, lw=2.2, ms=16)
    label(ax, 5.9, 2.75, "A의 것 적기", fs=10.5, color=RED, bold=True)
    arrow(ax, (7.75, 1.05), (4.05, 1.05), color=INK, lw=1.6, ms=14)
    label(ax, 5.9, 1.4, "B의 것 꺼내기", fs=10.5, color=INK)


# ── 그림 4: 하나만 돌릴 때와 다섯을 번갈아 돌릴 때 ───────────────────────
def cost(ax):
    X0, X1 = 2.6, 11.0
    label(ax, 0.3, 3.05, "프로세스 하나", fs=11, ha="left", color=INK, bold=True)
    proc(ax, X0, 2.75, X1 - X0, 0.62, "A", fs=11.5)
    label(ax, 0.3, 1.65, "프로세스 다섯", fs=11, ha="left", color=INK, bold=True)
    n, gap = 10, 0.16
    w = (X1 - X0 - (n - 1) * gap) / n
    for k, ch in enumerate("ABCDEABCDE"):
        x = X0 + k * (w + gap)
        proc(ax, x, 1.35, w, 0.62, ch, fs=11)
        if k < n - 1:
            ax.add_patch(Rectangle((x + w + 0.02, 1.3), gap - 0.04, 0.72, fc=RED, ec="none"))
    label(ax, X0 + 4.5 * (w + gap) + w / 2 + gap / 2, 2.25, "바꾸는 틈", fs=10.5, color=RED, bold=True)
    time_line(ax, X0, X1, 0.8)


if __name__ == "__main__":
    make(slices, "os03-slices.svg", 0.3, 2.9)
    make(queue, "os03-queue.svg", 0.0, 3.9)
    make(switch, "os03-switch.svg", 0.0, 3.8)
    make(cost, "os03-cost.svg", 0.4, 3.6)

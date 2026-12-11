"""운영체제 1편 그림 만들기. 실행: python lab/fig_os01.py  → docs/os/img/01/*.svg

예시는 이 편 안에서만 쓰는 count.py 하나다. 두 번 실행해서 PID 4120·4121 프로세스가 생긴다.
프로세스는 이름 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 "파일의 코드가 메모리로 올라간다"는 뜻 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle  # noqa: E402

OUT = outdir("01", "os")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def file_icon(ax, x, y, name, w=1.5, h=1.8):
    """귀퉁이가 접힌 종이 한 장 = 파일. 이름은 아래에 고정폭 글꼴로 쓴다."""
    f = 0.35
    ax.add_patch(Polygon([(x, y), (x + w, y), (x + w, y + h - f), (x + w - f, y + h), (x, y + h)],
                         closed=True, fc=NOTE, ec=INK, lw=1.4))
    ax.add_patch(Polygon([(x + w - f, y + h), (x + w - f, y + h - f), (x + w, y + h - f)],
                         closed=True, fc="white", ec=INK, lw=1.2))
    for k in range(3):
        yy = y + h - 0.65 - k * 0.32
        ax.plot([x + 0.25, x + w - 0.3], [yy, yy], color=GREY, lw=1.2)
    ax.text(x + w / 2, y - 0.35, name, fontsize=11.5, family=MONO, ha="center", va="center", color="#222")


def process(ax, x, y, pid, n, hot=False, w=3.6, h=1.75):
    """프로세스 하나: 라벨을 단 둥근 네모 + 코드 상자 + 값 n 상자."""
    ec = RED if hot else INK
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", fc=PINK if hot else PAPER, ec=ec,
                                lw=2.2 if hot else 1.5))
    label(ax, x + w / 2, y + h - 0.35, f"프로세스 {pid}", fs=11.5, color=RED if hot else "#222", bold=True)
    cell(ax, x + 0.2, y + 0.2, 1.5, 0.75, "코드", fs=10.5, fc="white")
    cell(ax, x + 1.9, y + 0.2, w - 2.1, 0.75, f"n = {n}", fs=11.5, hot=hot, fc=None if hot else "white")


# ── 그림 1: 파일 하나를 두 번 실행하면 프로세스가 둘 ─────────────────────
def run(ax):
    box(ax, 0.3, 0.3, 3.4, 4.6, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 0.5, 4.5, "저장 장치", fs=11.5, ha="left", bold=True)
    file_icon(ax, 1.25, 1.9, "count.py")
    box(ax, 5.6, 0.3, 6.1, 4.6, fc="white", ec=INK, lw=1.6)
    label(ax, 5.8, 4.5, "메모리", fs=11.5, ha="left", bold=True)
    process(ax, 7.6, 2.6, 4120, 3)
    process(ax, 7.6, 0.55, 4121, 1, hot=True)
    arrow(ax, (2.95, 3.25), (7.45, 3.45), color=INK, ms=15, lw=1.8, rad=-0.08)
    arrow(ax, (2.95, 2.4), (7.45, 1.4), color=RED, ms=16, lw=2.2, rad=0.08)
    label(ax, 5.0, 3.85, "실행 1", fs=11, color=INK)
    label(ax, 5.0, 1.45, "실행 2", fs=11.5, color=RED, bold=True)


# ── 그림 2: 4121이 끝나면 그 자리를 운영체제가 돌려받는다 ────────────────
SEGS = [("운영체제", 1.9), ("다른 프로세스", 2.6), ("4120", 1.8), ("4121", 1.8), ("빈 자리", 2.3)]


def mem_bar(ax, y, title, freed):
    label(ax, 0.4, y + 1.35, title, fs=11.5, ha="left", bold=True)
    x = 0.4
    for s, w in SEGS:
        if s == "4121" and freed:
            ax.add_patch(Rectangle((x, y), w, 1.0, fc="white", ec=RED, lw=2.2, ls="--"))
            label(ax, x + w / 2, y + 0.5, "빈 자리", fs=11, color=RED, bold=True)
        elif s == "빈 자리":
            ax.add_patch(Rectangle((x, y), w, 1.0, fc="white", ec=GREY, lw=1.2, ls="--"))
            label(ax, x + w / 2, y + 0.5, s, fs=11, color=INK)
        else:
            hot = s == "4121"
            fc = LIGHT if s in ("운영체제", "다른 프로세스") else (PINK if hot else NOTE)
            ax.add_patch(Rectangle((x, y), w, 1.0, fc=fc, ec=RED if hot else INK, lw=2.2 if hot else 1.2))
            label(ax, x + w / 2, y + 0.5, s, fs=11, color=RED if hot else "#222", bold=hot)
        x += w


def free(ax):
    mem_bar(ax, 2.3, "kill 4121 전", freed=False)
    mem_bar(ax, 0.2, "kill 4121 뒤", freed=True)


if __name__ == "__main__":
    make(run, "os01-run.svg", 0.0, 5.2)
    make(free, "os01-free.svg", 0.0, 3.9)

"""운영체제 6편 그림 만들기. 실행: python lab/fig_os06.py  → docs/os/img/06/*.svg

예시는 이 편 안에서만 쓴다: 메모리 8GB 컴퓨터에서 브라우저, 편집기, 큰 로그 파일을 통째로 읽는 python3가 돈다.
페이지는 이름을 적은 네모로, 프로세스는 이름 라벨을 단 둥근 네모로 그린다.
화살표는 이 편에서 "페이지가 옮겨 가는 길" 하나로만 쓴다. 강조색은 빨강 하나.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("06", "os")


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# ── 그림 1: 오래 안 쓴 페이지를 스왑 영역으로 내보내고 비운 자리를 준다 ───────
def swap_out(ax):
    W, X0 = 1.15, 2.3
    label(ax, 0.2, 3.45, "메모리", fs=11.5, ha="left", bold=True)
    mem = ["python3", "python3", "편집기", "편집기", "python3", "python3", "python3", "python3"]
    for k, s in enumerate(mem):
        cell(ax, X0 + k * W, 3.05, W, 0.8, s, hot=k < 2, fs=9.5)
    label(ax, 0.2, 0.95, "스왑 영역", fs=11.5, ha="left", bold=True)
    label(ax, 0.2, 0.5, "(디스크)", fs=10, ha="left", color=INK)
    swap = ["브라우저", "브라우저", "", ""]
    for k, s in enumerate(swap):
        if s:
            cell(ax, X0 + k * W, 0.55, W, 0.8, s, fs=9.5)
        else:
            ax.add_patch(Rectangle((X0 + k * W, 0.55), W, 0.8, fc="white", ec=GREY, lw=1.0, ls="--"))
    for k in range(2):
        x = X0 + k * W + W / 2
        arrow(ax, (x, 3.0), (x, 1.4), color=RED, ms=13, lw=2.0)
    label(ax, X0 + 2 * W + 0.15, 2.2, "내보냄", fs=11, color=RED, bold=True, ha="left")


# ── 그림 2: 평소와 서로 밀어낼 때, 시간을 어디에 쓰나 ─────────────────────
def thrash(ax):
    X0, X1 = 2.6, 11.6

    def row(y, title, parts):
        label(ax, 0.2, y + 0.35, title, fs=11.5, ha="left", bold=True)
        x = X0
        for kind, w in parts:
            wait = kind == "wait"
            ax.add_patch(Rectangle((x, y), w, 0.7, fc=PINK if wait else NOTE, ec=RED if wait else INK,
                                   lw=1.6 if wait else 1.2))
            if w > 1.0:
                label(ax, x + w / 2, y + 0.35, "기다림" if wait else "일", fs=10.5, color=RED if wait else "#222")
            x += w

    row(2.4, "평소", [("work", 2.8), ("wait", 0.15), ("work", 3.0), ("wait", 0.15), ("work", 2.9)])
    row(1.0, "밀어낼 때", [("work", 0.4), ("wait", 2.5), ("work", 0.4), ("wait", 2.6), ("work", 0.4), ("wait", 2.7)])
    ax.plot([X0, X1], [0.55, 0.55], color=INK, lw=1.2)
    label(ax, X1, 0.25, "시간", fs=10.5, ha="right", color=INK)


# ── 그림 3: 메모리와 스왑 영역을 가장 많이 차지한 프로세스가 골라진다 ──────────
def pick(ax):
    rows = [("브라우저", 2, False), ("편집기", 1, False), ("python3", 7, True)]
    X0, UNIT = 3.0, 1.0
    label(ax, X0 + 3.5, 3.95, "차지한 메모리 + 스왑 영역", fs=10.5, color=INK)
    for r, (name, gb, hot) in enumerate(rows):
        y = 2.75 - r * 1.15
        box(ax, 0.3, y, 2.3, 0.75, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=1.6)
        label(ax, 1.45, y + 0.37, name, fs=11.5, bold=True, color=RED if hot else "#222")
        for k in range(gb):
            cell(ax, X0 + k * UNIT + 0.05, y + 0.05, UNIT - 0.1, 0.65, "", hot=hot)
        label(ax, X0 + gb * UNIT + 0.2, y + 0.37, f"{gb}GB  끝냄" if hot else f"{gb}GB", fs=11, ha="left",
              color=RED if hot else "#222", bold=hot)


if __name__ == "__main__":
    make(swap_out, "os06-swap-out.svg", 0.3, 4.0)
    make(thrash, "os06-thrash.svg", 0.05, 3.4)
    make(pick, "os06-pick.svg", 0.3, 4.25)

"""운영체제 7편 그림 만들기. 실행: python lab/fig_os07.py  → docs/os/img/07/*.svg

예시는 save.py 가 todo.txt 에 "우유 사기" 한 줄을 쓰는 장면이다. 이 편 안에서만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 글 한 줄이 옮겨 가는 길(과 그 답)만 뜻한다.
막대 길이는 횟수만 보이려고 고른 길이다. 잰 값이 아니다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, save  # noqa: E402
from figkit import outdir  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("07", "os")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def line(ax, x, y, w, s, hot=False, dim=False):
    cell(ax, x, y, w, 0.55, s, hot=hot, dim=dim, fs=10.5)


# ── 그림 1: 글은 페이지 캐시에서 멈추고 커널은 곧장 답한다 ─────────────────
def cache(ax):
    # 파이썬 안
    box(ax, 0.3, 1.0, 2.8, 2.0, fc=PAPER)
    label(ax, 1.7, 2.6, "파이썬 안", fs=11.5, bold=True)
    line(ax, 0.6, 1.4, 2.2, "우유 사기")
    # 페이지 캐시
    box(ax, 4.6, 1.0, 2.8, 2.0, fc=PINK, ec=RED, lw=2.4)
    label(ax, 6.0, 2.6, "페이지 캐시", fs=11.5, bold=True, color=RED)
    line(ax, 4.9, 1.4, 2.2, "우유 사기", hot=True)
    label(ax, 6.0, 0.6, "메모리", fs=10.5, color=INK)
    # 디스크
    box(ax, 8.9, 1.0, 2.8, 2.0, fc=PAPER)
    label(ax, 10.3, 2.6, "디스크", fs=11.5, bold=True)
    ax.add_patch(Rectangle((9.2, 1.4), 2.2, 0.55, fc="white", ec=GREY, lw=1.0, ls="--"))
    # 화살표
    arrow(ax, (3.25, 2.15), (4.45, 2.15), color=RED, lw=2.2, ms=14)
    label(ax, 3.85, 2.5, "flush", fs=10.5, color=RED, family=MONO)
    arrow(ax, (4.45, 1.35), (3.25, 1.35), color=INK, lw=1.4, ms=12)
    label(ax, 3.85, 0.95, "다 썼어요", fs=10, color=INK)
    ax.plot([7.55, 8.75], [2.0, 2.0], color=GREY, lw=1.6, ls="--")
    label(ax, 8.15, 2.35, "나중에", fs=10, color=INK)


# ── 그림 2: 프로그램만 멈추면 남고 전원이 꺼지면 사라진다 ─────────────────
def crash(ax):
    def scene(x0, title, power):
        label(ax, x0 + 2.6, 5.15, title, fs=12, bold=True, color=RED if power else "#222")
        # 프로그램
        box(ax, x0 + 0.6, 4.0, 4.0, 0.7, fc=LIGHT, ec=GREY)
        label(ax, x0 + 2.6, 4.35, "save.py", fs=11, color=GREY, family=MONO)
        label(ax, x0 + 4.95, 4.35, "✕", fs=14, color=INK)
        # 커널 + 페이지 캐시
        box(ax, x0 + 0.3, 2.0, 4.6, 1.6, fc=LIGHT if power else PAPER, ec=GREY if power else INK)
        label(ax, x0 + 0.6, 3.3, "커널", fs=10.5, color=GREY if power else INK, ha="left")
        label(ax, x0 + 2.6, 2.95, "페이지 캐시", fs=10, color=GREY if power else INK)
        line(ax, x0 + 1.5, 2.2, 2.2, "우유 사기", hot=power)
        if power:
            label(ax, x0 + 4.1, 2.47, "✕", fs=15, color=RED, bold=True)
        # 디스크
        box(ax, x0 + 0.3, 0.1, 4.6, 1.4, fc=PAPER)
        label(ax, x0 + 0.6, 1.2, "디스크", fs=10.5, color=INK, ha="left")
        if power:
            ax.add_patch(Rectangle((x0 + 1.5, 0.3), 2.2, 0.55, fc="white", ec=RED, lw=1.6, ls="--"))
            label(ax, x0 + 2.6, 0.57, "?", fs=12, color=RED, bold=True)
        else:
            line(ax, x0 + 1.5, 0.3, 2.2, "우유 사기")
            arrow(ax, (x0 + 2.6, 2.15), (x0 + 2.6, 0.92), color=INK, lw=1.6, ms=12)

    scene(0.2, "프로그램만 멈춤", False)
    scene(6.4, "전원 꺼짐", True)


# ── 그림 3: 6줄을 하나씩 fsync하면 6번, 3줄씩 모으면 2번 ───────────────────
def group(ax):
    U = 1.15
    rows = [("줄마다 fsync", 6, True, 2.0), ("3줄씩 모아 fsync", 2, False, 0.4)]
    label(ax, 3.0 + 3 * U, 3.45, "디스크 기다림", fs=10.5, color=INK)
    for name, n, hot, y in rows:
        label(ax, 0.3, y + 0.35, name, fs=11, ha="left", color=RED if hot else "#222", bold=True)
        for k in range(n):
            ax.add_patch(Rectangle((3.0 + k * U, y), U - 0.08, 0.7, fc=PINK if hot else NOTE,
                                   ec=RED if hot else INK, lw=1.8 if hot else 1.2))
        label(ax, 3.0 + n * U + 0.3, y + 0.35, f"{n}번", fs=12, ha="left", color=RED if hot else "#222", bold=True)


if __name__ == "__main__":
    make(cache, "os07-cache.svg", 0.5, 3.2)
    make(crash, "os07-crash.svg", 0.0, 5.5)
    make(group, "os07-group.svg", 0.2, 3.7)

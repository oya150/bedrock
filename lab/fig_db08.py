"""데이터베이스 8편 그림 만들기. 실행: python lab/fig_db08.py  → docs/database/img/08/*.svg

예시는 도서 대출 테이블 loans(id, book, member)다. 이 편 안에서만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "로그나 요청이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("08", "database")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
ROWS = [("1", "Dune", "kim"), ("2", "Emma", "lee"), ("3", "Ulysses", "park"), ("4", "Hamlet", "choi")]
WIDTHS = (0.45, 1.25, 0.85)  # id, book, member
RH = 0.5  # 행 높이


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def table(ax, x, ytop, n, hot=(), dim=False, missing=()):
    """loans 테이블 n행. ytop은 첫 행의 위 끝. missing은 빈 자리로 그릴 행 번호."""
    for k in range(n):
        y = ytop - (k + 1) * RH
        if k in missing:
            ax.add_patch(Rectangle((x, y), sum(WIDTHS), RH, fc="white", ec=RED, lw=1.6, ls="--"))
            label(ax, x + sum(WIDTHS) / 2, y + RH / 2, "?", fs=11, color=RED, bold=True)
            continue
        xx = x
        for v, w in zip(ROWS[k], WIDTHS):
            cell(ax, xx, y, w, RH, v, hot=k in hot, dim=dim, fs=9.5)
            xx += w


def server(ax, x, y, w, h, name, hot=False, off=False):
    ec = RED if hot else (GREY if off else INK)
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if off else PAPER), ec=ec, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h - 0.3, name, fs=11.5, bold=True, color=RED if hot else (GREY if off else "#222"))


def go(ax, a, b, hot=True, dashed=False):
    if dashed:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=GREY, lw=1.6, ls="--")
        return
    arrow(ax, a, b, color=RED if hot else INK, lw=2.2 if hot else 1.6, ms=14)


# ── 그림 1: 주 서버의 로그를 복제본이 받아 같은 일을 따라 한다 ─────────────
def copy(ax):
    server(ax, 0.2, 0.4, 3.0, 2.6, "주 서버")
    table(ax, 0.42, 2.45, 3)
    server(ax, 8.8, 0.4, 3.0, 2.6, "복제본")
    table(ax, 9.02, 2.45, 3)
    # 로그
    box(ax, 4.55, 0.75, 2.9, 1.9, fc=PAPER, ec=RED, lw=2.0)
    label(ax, 6.0, 2.35, "로그", fs=11.5, bold=True, color=RED)
    cell(ax, 4.75, 1.45, 2.5, 0.5, "CREATE TABLE", hot=True, fs=9.5)
    cell(ax, 4.75, 0.95, 2.5, 0.5, "INSERT 1~3", hot=True, fs=9.5)
    go(ax, (3.35, 1.7), (4.4, 1.7))
    go(ax, (7.6, 1.7), (8.65, 1.7))
    label(ax, 3.87, 1.35, "적기", fs=9.5, color=RED)
    label(ax, 8.12, 1.35, "따라 하기", fs=9.5, color=RED)


# ── 그림 2: 주 서버가 멈추면 복제본이 쓰기를 넘겨받는다 ───────────────────
def takeover(ax):
    box(ax, 4.4, 3.2, 3.2, 0.8, fc=PAPER)
    label(ax, 6.0, 3.6, "프로그램", fs=11.5, bold=True)
    server(ax, 0.6, 0.3, 3.0, 2.2, "주 서버", off=True)
    table(ax, 0.82, 1.85, 3, dim=True)
    label(ax, 3.3, 2.15, "✕", fs=18, color=RED, bold=True)
    server(ax, 8.4, 0.3, 3.0, 2.2, "새 주 서버", hot=True)
    table(ax, 8.62, 1.85, 3)
    go(ax, (4.6, 3.15), (3.0, 2.6), dashed=True)
    label(ax, 3.4, 3.1, "전", fs=10.5, color=GREY)
    go(ax, (7.4, 3.15), (9.0, 2.65))
    label(ax, 8.6, 3.15, "이제 쓰기", fs=10.5, color=RED, bold=True)


# ── 그림 3: 읽기를 복제본에 보내면 방금 쓴 행이 아직 없다 ─────────────────
def lag(ax):
    box(ax, 4.4, 4.0, 3.2, 0.8, fc=PAPER)
    label(ax, 6.0, 4.4, "프로그램", fs=11.5, bold=True)
    server(ax, 0.6, -0.3, 3.0, 3.6, "주 서버")
    table(ax, 0.82, 2.65, 4, hot=(3,))
    server(ax, 8.4, -0.3, 3.0, 3.6, "복제본")
    table(ax, 8.62, 2.65, 4, missing=(3,))
    go(ax, (4.6, 3.95), (3.0, 3.4), hot=False)
    label(ax, 3.5, 3.95, "쓰기", fs=10.5, color=INK)
    go(ax, (7.4, 3.95), (9.0, 3.4))
    label(ax, 8.5, 3.95, "읽기", fs=10.5, color=RED, bold=True)
    go(ax, (3.75, 1.1), (8.25, 1.1), hot=False)
    label(ax, 6.0, 1.45, "로그 4 가는 중", fs=10, color=INK)
    label(ax, 2.1, 0.0, "COUNT 4", fs=10.5, family=MONO)
    label(ax, 9.9, 0.0, "COUNT 3", fs=10.5, family=MONO, color=RED)


# ── 그림 4: 지운 것도 복제본은 따라 지우고 백업에는 남는다 ────────────────
def delete(ax):
    def empty(x):
        ax.add_patch(Rectangle((x, 0.95), sum(WIDTHS), 1.0, fc="white", ec=GREY, lw=1.2, ls="--"))

    server(ax, 0.2, -0.2, 3.0, 3.4, "주 서버")
    empty(0.42)
    label(ax, 1.7, 0.15, "COUNT 0", fs=10.5, family=MONO)
    server(ax, 4.5, -0.2, 3.0, 3.4, "복제본", hot=True)
    empty(4.72)
    label(ax, 6.0, 0.15, "COUNT 0", fs=10.5, family=MONO, color=RED)
    go(ax, (3.35, 2.15), (4.35, 2.15))
    label(ax, 3.85, 3.55, "DELETE FROM loans", fs=10, family=MONO, color=RED)
    ax.plot([3.85, 3.85], [3.35, 2.3], color=RED, lw=1.0, ls=":")
    ax.plot([8.25, 8.25], [-0.2, 3.4], color=GREY, lw=1.2, ls="--")
    server(ax, 8.8, -0.2, 3.0, 3.4, "백업")
    table(ax, 9.02, 2.65, 4)
    label(ax, 10.3, 0.15, "COUNT 4", fs=10.5, family=MONO)


if __name__ == "__main__":
    make(copy, "db08-copy.svg", 0.2, 3.2)
    make(takeover, "db08-takeover.svg", 0.1, 4.2)
    make(lag, "db08-lag.svg", -0.5, 5.0)
    make(delete, "db08-delete.svg", -0.4, 3.9)

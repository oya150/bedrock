"""데이터베이스 7편 그림 만들기. 실행: python lab/fig_db07.py  → docs/database/img/07/*.svg

예시는 상품 재고 테이블 products(id, name, stock)다. 이 편 안에서만 쓴다.
트랜잭션은 "트랜잭션 A" 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다.
화살표는 이 편에서 "무엇을 기다리는지" 하나로만 쓴다. 잠금을 쥐고 있는 것은 머리 없는 굵은 선이다.
강조색은 빨강 하나.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("07", "database")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
WIDTHS = (0.6, 1.0, 1.0)  # id, name, stock 열 너비


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def row(ax, x, y, vals, hot=False, dim=False, h=0.65):
    """테이블 한 행. 왼쪽 아래가 (x, y). 오른쪽 끝 x를 돌려준다."""
    for v, w in zip(vals, WIDTHS):
        cell(ax, x, y, w, h, v, hot=hot, dim=dim, fs=11)
        x += w
    return x


def head(ax, x, y):
    for v, w in zip(("id", "name", "stock"), WIDTHS):
        label(ax, x + w / 2, y, v, fs=10, color=INK, family=MONO)
        x += w


def txn(ax, cx, cy, name, hot=False, off=False, w=2.3, h=0.75):
    ec = RED if hot else (GREY if off else INK)
    box(ax, cx - w / 2, cy - h / 2, w, h, fc=PINK if hot else (LIGHT if off else PAPER), ec=ec, lw=2.0 if hot else 1.6)
    label(ax, cx, cy, name, fs=11, bold=True, color=RED if hot else (GREY if off else "#222"))


def hold(ax, a, b, color=INK):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=3.4, solid_capstyle="round")


def wait(ax, a, b, color=RED):
    arrow(ax, a, b, color=color, lw=2.0, ms=14)


# ── 그림 1: A가 펜 행을 잠근 동안 B는 기다리고 C는 컵 행을 잠근다 ─────────
def rowlock(ax):
    x0 = 4.7
    head(ax, x0, 3.55)
    xr = row(ax, x0, 2.6, ("1", "pen", "1"), hot=True)
    row(ax, x0, 1.95, ("2", "cup", "5"))
    # A: 펜 행을 잠금
    txn(ax, 1.5, 2.93, "트랜잭션 A")
    hold(ax, (2.7, 2.93), (x0 - 0.05, 2.93))
    label(ax, 3.7, 3.25, "잠금", fs=10.5, color=INK)
    # C: 컵 행을 잠금
    txn(ax, 1.5, 1.2, "트랜잭션 C")
    hold(ax, (2.7, 1.3), (x0 - 0.05, 2.2))
    label(ax, 3.55, 1.45, "잠금", fs=10.5, color=INK)
    # B: 펜 행을 기다림
    txn(ax, 10.3, 2.93, "트랜잭션 B", hot=True)
    wait(ax, (9.1, 2.93), (xr + 0.08, 2.93))
    label(ax, 8.55, 3.3, "기다림", fs=10.5, color=RED, bold=True)


# ── 그림 2·3에서 같이 쓰는 고리 장면 ─────────────────────────────────────
def ring(ax, cx, half, tw, names, after=False):
    """테이블 가운데가 cx. 트랜잭션은 가운데에서 half만큼 떨어진다. after=True면 A를 롤백한 뒤."""
    widths = (0.6, 1.0)
    tx = cx - sum(widths) / 2
    xr = tx + sum(widths)
    for k, (vals, y) in enumerate(((("1", "pen"), 2.95), (("2", "cup"), 1.15))):
        x = tx
        for v, w in zip(vals, widths):
            cell(ax, x, y, w, 0.65, v, hot=not after, fs=11)
            x += w
    pen, cup = 3.27, 1.47
    ax_, bx = cx - half, cx + half
    a_edge, b_edge = ax_ + tw / 2, bx - tw / 2
    txn(ax, ax_, 2.2, names[0], w=tw, off=after)
    txn(ax, bx, 2.2, names[1], w=tw)
    hold(ax, (b_edge, 2.0), (xr + 0.05, cup))
    if not after:
        hold(ax, (a_edge, 2.4), (tx - 0.05, pen))
        wait(ax, (a_edge, 2.0), (tx - 0.08, cup))
        wait(ax, (b_edge, 2.4), (xr + 0.08, pen))
    else:
        hold(ax, (b_edge, 2.4), (xr + 0.05, pen))
        label(ax, ax_, 2.95, "✕", fs=16, color=RED, bold=True)
        label(ax, ax_, 1.5, "롤백", fs=11, color=RED, bold=True)
    return tx, xr


# ── 그림 2: A는 컵 행을, B는 펜 행을 기다려 고리가 생긴다 ──────────────────
def deadlock(ax):
    tx, xr = ring(ax, 6.0, 4.3, 2.3, ("트랜잭션 A", "트랜잭션 B"))
    label(ax, 3.6, 3.15, "잠금", fs=10.5, color=INK)
    label(ax, 3.6, 1.25, "기다림", fs=10.5, color=RED, bold=True)
    label(ax, 8.4, 1.25, "잠금", fs=10.5, color=INK)
    label(ax, 8.4, 3.15, "기다림", fs=10.5, color=RED, bold=True)


# ── 그림 3: A를 롤백하면 B가 두 행을 다 잠근다 ───────────────────────────
def victim(ax):
    label(ax, 3.0, 4.25, "롤백 전", fs=12, bold=True)
    ring(ax, 3.0, 2.3, 1.1, ("A", "B"))
    ax.plot([6.0, 6.0], [0.9, 4.3], color=GREY, lw=1.2, ls="--")
    label(ax, 9.0, 4.25, "롤백 뒤", fs=12, bold=True)
    ring(ax, 9.0, 2.3, 1.1, ("A", "B"), after=True)


if __name__ == "__main__":
    make(rowlock, "db07-rowlock.svg", 0.6, 3.9)
    make(deadlock, "db07-deadlock.svg", 0.9, 3.85)
    make(victim, "db07-victim.svg", 0.9, 4.6)

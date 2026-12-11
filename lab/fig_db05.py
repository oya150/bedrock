"""데이터베이스 5편 그림 만들기. 실행: python lab/fig_db05.py  → docs/database/img/05/*.svg

예시는 계좌 테이블 accounts 에서 1번 계좌의 10000원을 2번 계좌로 옮기는 이체다. 이 편 안에서만 쓴다.
트랜잭션은 "트랜잭션" 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 "앞 상태에서 뒤 상태로 바뀜" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import INK, PAPER, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("05", "database")


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def table(ax, x, y, title, rows, hot=(), total=None, total_hot=False):
    """accounts 테이블 하나. rows=[(id, balance)], hot=빨강 행 번호(0부터)."""
    label(ax, x + 1.6, y + 2.55, title, fs=11.5, bold=True)
    cell(ax, x, y + 1.6, 1.2, 0.6, "id", fs=10.5, fc=PAPER)
    cell(ax, x + 1.2, y + 1.6, 2.0, 0.6, "balance", fs=10.5, fc=PAPER)
    for k, (i, b) in enumerate(rows):
        yy = y + 1.0 - k * 0.6
        cell(ax, x, yy, 1.2, 0.6, i, fs=11)
        cell(ax, x + 1.2, yy, 2.0, 0.6, b, hot=(k in hot), fs=11)
    if total:
        label(ax, x + 1.6, y - 0.05, total, fs=11, color=RED if total_hot else "#222", bold=total_hot)


# ── 그림 1: 빼기만 하고 멈추면 10000원이 사라진다 ─────────────────────────
def half(ax):
    table(ax, 0.6, 0.6, "이체 전", [(1, 50000), (2, 30000)], total="합 80000")
    arrow(ax, (4.3, 1.9), (7.5, 1.9), color=INK, lw=1.6, ms=14)
    label(ax, 5.9, 2.35, "1번에서 빼기", fs=10.5, color=INK)
    label(ax, 5.9, 1.45, "멈춤", fs=11, color=RED, bold=True)
    table(ax, 8.2, 0.6, "멈춘 뒤", [(1, 40000), (2, 30000)], hot=(0,), total="합 70000", total_hot=True)


# ── 그림 2: 묶지 않으면 반만 남고 트랜잭션이면 처음 그대로 ─────────────────
def compare(ax):
    def step(x, y, w, s, dim=False):
        cell(ax, x, y, w, 0.6, s, dim=dim, fs=10)

    def stop(x, y):
        label(ax, x, y + 0.3, "✕", fs=16, color=RED, bold=True)
        label(ax, x, y - 0.25, "멈춤", fs=10, color=RED)

    def result(y, a, b, bad, note):
        cell(ax, 9.9, y + 0.3, 1.5, 0.5, a, hot=bad, fs=10.5)
        cell(ax, 9.9, y - 0.2, 1.5, 0.5, b, fs=10.5)
        label(ax, 11.75, y + 0.55, "1번", fs=9.5, color=INK)
        label(ax, 11.75, y + 0.05, "2번", fs=9.5, color=INK)
        label(ax, 10.65, y - 0.6, note, fs=10, color=RED if bad else INK, bold=bad)

    label(ax, 10.65, 4.35, "결과", fs=10.5, color=INK, bold=True)

    # 위: 묶지 않음
    y = 3.0
    label(ax, 0.3, y + 1.0, "묶지 않음", fs=11.5, ha="left", bold=True)
    step(0.9, y, 2.3, "1번 −10000")
    stop(3.75, y)
    step(4.3, y, 2.3, "2번 +10000", dim=True)
    arrow(ax, (8.4, y + 0.3), (9.7, y + 0.3), color=INK, lw=1.4, ms=12)
    result(y, 40000, 30000, True, "반만 됨")

    # 아래: 트랜잭션
    y = 0.6
    ax.add_patch(FancyBboxPatch((0.75, y - 0.55), 7.4, 1.4, boxstyle="round,pad=0.08", fc="none", ec=INK, lw=1.8))
    label(ax, 0.3, y + 1.3, "트랜잭션", fs=11.5, ha="left", bold=True)
    step(0.9, y, 1.2, "BEGIN")
    step(2.25, y, 2.0, "1번 −10000")
    stop(4.7, y)
    step(5.15, y, 1.6, "2번 +10000", dim=True)
    step(6.85, y, 1.2, "COMMIT", dim=True)
    arrow(ax, (8.4, y + 0.3), (9.7, y + 0.3), color=INK, lw=1.4, ms=12)
    result(y, 50000, 30000, False, "처음 그대로")


if __name__ == "__main__":
    make(half, "db05-half.svg", 0.2, 3.4)
    make(compare, "db05-compare.svg", -0.3, 4.6)

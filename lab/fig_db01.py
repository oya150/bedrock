"""데이터베이스 1편 그림 만들기. 실행: python lab/fig_db01.py  → docs/database/img/01/*.svg

예시는 지출 테이블 expenses(id, day, category, amount) 여섯 행이다. 이 편 안에서만 쓴다.
값은 본문 코드와 같다. 합: 식비 29000, 교통 3000, 책 15000.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 값이나 SQL 문장이 옮겨 가는 길만 뜻한다.
그림 안 코드 글씨는 앞 공백으로 들여쓰지 않는다(SVG가 지운다). 자리는 x 위치로 잡는다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, RED, arrow, box, canvas, cell, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("01", "database")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]

ROWS = [(1, "12-01", "식비", 8000), (2, "12-01", "교통", 1500), (3, "12-02", "식비", 12000),
        (4, "12-02", "책", 15000), (5, "12-03", "교통", 1500), (6, "12-03", "식비", 9000)]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def head(ax, x, y, w, h, s, fs=10.5):
    """열 이름 머리. 이름은 고정폭 글꼴로 쓴다."""
    ax.add_patch(Rectangle((x, y), w, h, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color="#222", family=MONO)


def table(ax, x0, ytop, cols, widths, rows, rh=0.55, hot_rows=(), fs=10.5):
    """머리 한 줄과 행 여러 줄. ytop은 머리 줄의 아래 끝. 행 k의 아래 끝은 ytop-(k+1)*rh."""
    x = x0
    for c, w in zip(cols, widths):
        head(ax, x, ytop, w, rh, c, fs=fs)
        x += w
    for k, row in enumerate(rows):
        x = x0
        for v, w in zip(row, widths):
            cell(ax, x, ytop - (k + 1) * rh, w, rh, v, hot=(k in hot_rows), fs=fs)
            x += w


# ── 그림 1: 가로 한 줄이 행, 세로 줄이 열 ───────────────────────────────
def rowcol(ax):
    cols = ["id", "day", "category", "amount"]
    widths = [1.0, 1.6, 2.0, 1.8]
    x0, ytop, rh = 2.4, 4.0, 0.55
    table(ax, x0, ytop, cols, widths, ROWS, rh=rh, hot_rows=(2,))
    label(ax, x0 - 0.35, ytop - 3 * rh + rh / 2, "행", fs=13, color=RED, bold=True, ha="right")
    ax_x = x0 + sum(widths[:3])
    ax.add_patch(Rectangle((ax_x - 0.06, ytop - 6 * rh - 0.06), widths[3] + 0.12, 7 * rh + 0.12,
                           fill=False, ec=RED, lw=2.6))
    label(ax, ax_x + widths[3] / 2, ytop + rh + 0.4, "열", fs=13, color=RED, bold=True)
    label(ax, x0 + sum(widths[:3]) / 2, ytop + rh + 0.4, "expenses", fs=11.5, bold=True, family=MONO)


# ── 그림 2: 파이썬은 차례를 내가 적고 SQL은 원하는 것만 적는다 ────────────
def howwhat(ax):
    # 왼쪽: 파이썬
    label(ax, 2.75, 5.1, "파이썬", fs=12.5, bold=True)
    steps = ["파일 열기", "한 줄 읽기", "셋으로 나누기", "식비인가?", "다음 줄로"]
    for k, s in enumerate(steps):
        y = 4.1 - k * 0.72
        cell(ax, 0.9, y, 3.7, 0.58, f"{k + 1}. {s}", fs=10.5)
    label(ax, 2.75, 0.45, "차례를 내가 적어요", fs=11, color=INK)
    ax.plot([5.9, 5.9], [0.3, 5.3], color=GREY, lw=1.2, ls="--")
    # 오른쪽: SQL
    label(ax, 9.0, 5.1, "SQL", fs=12.5, bold=True, color=RED)
    box(ax, 6.7, 3.25, 4.6, 1.45, fc=PAPER, ec=RED, lw=2.2)
    for k, s in enumerate(["SELECT day, amount", "FROM expenses", "WHERE category = '식비'"]):
        label(ax, 6.95, 4.45 - k * 0.42, s, fs=10, ha="left", family=MONO, color="#222")
    arrow(ax, (9.0, 3.1), (9.0, 2.15), color=RED, lw=2.0, ms=14)
    cylinder(ax, 8.1, 1.0, 1.8, 0.9, "")
    label(ax, 9.0, 1.4, "데이터베이스", fs=10, color="#222")
    label(ax, 9.0, 0.45, "차례는 데이터베이스가", fs=11, color=RED, bold=True)


# ── 그림 3: category가 같은 행끼리 묶고 묶음마다 더한다 ─────────────────
def group(ax):
    cols = ["id", "category", "amount"]
    widths = [0.8, 1.8, 1.6]
    x0, ytop, rh = 0.3, 4.0, 0.55
    rows = [(i, c, a) for i, _, c, a in ROWS]
    table(ax, x0, ytop, cols, widths, rows, rh=rh, hot_rows=(0, 2, 5))
    groups = [("식비", [8000, 12000, 9000], 29000, True, 3.55),
              ("교통", [1500, 1500], 3000, False, 2.15),
              ("책", [15000], 15000, False, 0.75)]
    gx = 4.95
    for name, vals, total, hot, y in groups:
        label(ax, gx, y + 0.27, name, fs=11, ha="left", color=RED if hot else "#222", bold=hot)
        for k, v in enumerate(vals):
            cell(ax, gx + 0.85 + k * 1.2, y, 1.1, 0.55, v, fs=10, hot=hot)
        arrow(ax, (gx + 0.9 + len(vals) * 1.2, y + 0.27), (9.95, y + 0.27), color=RED if hot else INK, lw=1.6, ms=12)
        cell(ax, 10.1, y, 1.5, 0.55, total, fs=11, hot=hot, fc=None if hot else NOTE)
    label(ax, 10.85, 4.55, "SUM(amount)", fs=10, color=INK, family=MONO)


if __name__ == "__main__":
    make(rowcol, "db01-table.svg", 0.4, 5.3)
    make(howwhat, "db01-how-what.svg", 0.1, 5.5)
    make(group, "db01-group.svg", 0.4, 5.0)

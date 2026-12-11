"""데이터베이스 3편 그림 만들기. 실행: python lab/fig_db03.py  → docs/database/img/03/*.svg

예시는 회원 100만 명이 든 members 테이블에서 전화번호로 한 행을 찾는 장면이다. 이 편 안에서만 쓴다.
수는 지어낸 둥근 값이다: 페이지 하나에 행 100개 → 테이블 1만 페이지,
인덱스 페이지 하나에 항목 500개 → 맨 아래 2000페이지 · 가운데 4페이지 · 맨 위 1페이지.
화살표는 데이터베이스가 읽어 가는 길만 뜻한다. 강조색은 빨강 하나.
그림 안 코드·번호 글씨는 앞 공백으로 들여쓰지 않는다(브라우저가 지운다). 자리는 x로 옮긴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "database")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def mono(ax, x, y, s, hot=False, fs=10.5, ha="left"):
    ax.text(x, y, s, family=MONO, fontsize=fs, ha=ha, va="center",
            color=RED if hot else "#222", fontweight="bold" if hot else "normal")


def page(ax, x, y, name, hot_row=None, w=1.35, h=1.5):
    """페이지 하나: 회색 행 다섯 줄. hot_row 번째 줄만 빨갛다."""
    box(ax, x, y, w, h, fc=PAPER, round_=False)
    for k in range(5):
        yy = y + h - 0.3 - k * 0.24
        hot = k == hot_row
        ax.plot([x + 0.15, x + w - 0.15], [yy, yy], color=RED if hot else GREY, lw=4 if hot else 3,
                solid_capstyle="butt")
    label(ax, x + w / 2, y - 0.3, name, fs=10, color=INK)


# ── 그림 1: 전체 훑기는 1만 페이지를 다 읽는다 ─────────────────────────────
def scan(ax):
    for k, x in enumerate([0.3, 1.95, 3.6, 5.25]):
        page(ax, x, 1.4, f"{k + 1}페이지")
    label(ax, 7.3, 2.15, "⋯", fs=18, color=INK)
    page(ax, 8.0, 1.4, "1235페이지", hot_row=2)
    label(ax, 7.0 + 1.0 + 0.675, 3.2, "찾는 행", fs=10.5, color=RED)
    label(ax, 9.95, 2.15, "⋯", fs=18, color=INK)
    page(ax, 10.45, 1.4, "1만페이지")
    arrow(ax, (0.3, 0.55), (11.8, 0.55), color=RED, lw=2.4, ms=16)
    label(ax, 6.0, 0.12, "1만 페이지를 모두 읽음", fs=11, color=RED, bold=True)


# ── 그림 2: 테이블은 id 순, 인덱스는 phone 순 ───────────────────────────────
TABLE = [(1, "010-6120-4471"), (2, "010-0384-9952"), (3, "010-8803-1207"),
         (4, "010-2851-0346"), (5, "010-4417-6630")]


def side(ax):
    rh, top = 0.55, 3.6
    label(ax, 0.3, top + 0.75, "members 테이블 (id 순)", fs=11.5, ha="left", bold=True)
    cell(ax, 0.3, top, 0.9, rh, "id", fc=LIGHT, fs=10.5)
    cell(ax, 1.2, top, 2.9, rh, "phone", fc=LIGHT, fs=10.5)
    target_y = 0
    for k, (i, p) in enumerate(TABLE):
        y = top - (k + 1) * rh
        hot = i == 4
        cell(ax, 0.3, y, 0.9, rh, i, hot=hot, fs=10.5)
        cell(ax, 1.2, y, 2.9, rh, "", hot=hot)
        mono(ax, 1.35, y + rh / 2, p, hot=hot)
        if hot:
            target_y = y + rh / 2
    label(ax, 7.0, top + 0.75, "인덱스 (phone 순)", fs=11.5, ha="left", bold=True, color=RED)
    cell(ax, 7.0, top, 2.9, rh, "phone", fc=LIGHT, fs=10.5)
    cell(ax, 9.9, top, 1.8, rh, "행 자리", fc=LIGHT, fs=10.5)
    for k, (i, p) in enumerate(sorted(TABLE, key=lambda r: r[1])):
        y = top - (k + 1) * rh
        hot = i == 4
        cell(ax, 7.0, y, 2.9, rh, "", hot=hot)
        mono(ax, 7.15, y + rh / 2, p, hot=hot)
        cell(ax, 9.9, y, 1.8, rh, f"{i}번 행", hot=hot, fs=10.5)
        if hot:
            arrow(ax, (6.9, y + rh / 2), (4.2, target_y), color=RED, lw=2.2, ms=14)


# ── 그림 3: B-트리 세 층을 내려가 한 행에 닿는다 ────────────────────────────
def tree(ax):
    def node(x, y, items, hot=None, w=0.95):
        for k, s in enumerate(items):
            h = k == hot
            ax.add_patch(Rectangle((x + k * w, y), w, 0.55, fc=PINK if h else NOTE,
                                   ec=RED if h else INK, lw=2.2 if h else 1.2))
            mono(ax, x + k * w + w / 2, y + 0.275, s, hot=h, fs=10, ha="center")

    label(ax, 0.2, 4.575, "맨 위 1페이지", fs=10.5, ha="left", color=INK)
    label(ax, 0.2, 2.875, "가운데 4페이지", fs=10.5, ha="left", color=INK)
    label(ax, 0.2, 1.175, "맨 아래 2000페이지", fs=10.5, ha="left", color=INK)
    # 맨 위: 가운데 페이지마다 첫 번호
    node(5.6, 4.3, ["0000", "2500", "5000", "7500"], hot=3)
    # 가운데: 앞 셋은 줄여 그리고 넷째만 자세히
    for x, s in [(2.6, "0000"), (4.4, "2500"), (6.2, "5000")]:
        node(x, 2.6, [s])
        label(ax, x + 1.25, 2.875, "⋯", fs=12, color=INK)
    node(8.0, 2.6, ["7500", "7762", "7887"], hot=1)
    ax.plot([9.0, 9.2], [4.3, 3.15], color=RED, lw=2.2)
    # 맨 아래: 번호와 행 자리
    ax.add_patch(Rectangle((7.4, 0.9), 0.6, 0.55, fc=NOTE, ec=INK, lw=1.2))
    label(ax, 7.7, 1.175, "⋯", fs=11)
    ax.add_patch(Rectangle((8.0, 0.9), 3.4, 0.55, fc=PINK, ec=RED, lw=2.2))
    mono(ax, 8.15, 1.175, "7764-8064", hot=True, fs=10)
    label(ax, 10.75, 1.175, "→ 행", fs=10.5, color=RED, bold=True)
    ax.plot([9.4, 9.4], [2.6, 1.45], color=RED, lw=2.2)
    label(ax, 6.0, 0.3, "읽은 페이지: 인덱스 3 + 테이블 1", fs=11.5, color=RED, bold=True)


# ── 그림 4: 인덱스가 많을수록 행 하나를 넣을 때 고치는 곳이 는다 ──────────────
def writes(ax):
    for name, n, y in [("인덱스 0개", 0, 3.0), ("인덱스 1개", 1, 1.9), ("인덱스 3개", 3, 0.8)]:
        hot = n == 3
        label(ax, 0.3, y + 0.3, name, fs=11, ha="left", bold=True, color=RED if hot else "#222")
        cell(ax, 2.6, y, 1.7, 0.6, "테이블", fs=10.5)
        for k in range(n):
            cell(ax, 4.5 + k * 1.9, y, 1.7, 0.6, "인덱스", hot=hot, fs=10.5)
        label(ax, 11.3, y + 0.3, f"{n + 1}곳", fs=12, bold=True, color=RED if hot else "#222")


if __name__ == "__main__":
    make(scan, "db03-scan.svg", -0.15, 3.5)
    make(side, "db03-index.svg", 0.6, 4.6)
    make(tree, "db03-btree.svg", 0.0, 5.0)
    make(writes, "db03-write.svg", 0.6, 3.8)

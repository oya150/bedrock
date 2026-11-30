"""데이터베이스 5편 그림 만들기. 실행: python lab/fig_db05.py  → docs/database/img/05/*.svg

예시는 식빵이 1개 남은 날 서연의 식빵 1개 주문(8번)을 편 끝까지 잇는다.
주문 하나는 orders 에 한 줄 넣기와 breads 의 식빵 재고 1 줄이기, 두 일이다.
그림 안 글씨는 낱말과 숫자만 둔다. 화살표는 그림 2에서만 쓰고 "주문 장부가 고치는 곳"을 뜻한다.
차례는 왼쪽에서 오른쪽으로 놓인 칸으로 보인다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("05", "database")


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def table(ax, x, top, title, cols, rows, hot=(), dim=(), h=0.5, fs=10.5):
    """표 하나. cols=[(이름, 너비)], rows=[[값…] 또는 None(⋮ 줄)], hot·dim=(행, 열) 모음. 행 번호는 0부터."""
    W = sum(w for _, w in cols)
    label(ax, x + W / 2, top + 0.35, title, fs=11.5, bold=True)
    cx = x
    for name, w in cols:
        cell(ax, cx, top - h, w, h, name, fc=LIGHT, fs=fs - 0.5)
        cx += w
    for r, row in enumerate(rows):
        y = top - (r + 2) * h
        if row is None:
            label(ax, x + W / 2, y + h / 2, "⋮", fs=12, color=INK)
            continue
        cx = x
        for c, ((_, w), s) in enumerate(zip(cols, row)):
            cell(ax, cx, y, w, h, s, hot=(r, c) in hot, dim=(r, c) in dim, fs=fs)
            cx += w
    return x + W


CUST = [("id", 0.7), ("name", 1.2)]
BREAD = [("id", 0.7), ("name", 1.3), ("price", 1.2), ("stock", 1.1)]
ORD = [("id", 0.7), ("customer_id", 2.0), ("bread_id", 1.5), ("qty", 0.9)]
ORDERS7 = [[1, 1, 2, 1], [2, 2, 1, 3], [3, 3, 1, 1], [4, 1, 2, 2], [5, 2, 1, 4], [6, 3, 2, 1], [7, 1, 1, 2]]


def breads(stock):
    return [[1, "단팥빵", 2000, 5], [2, "식빵", 4000, stock]]


# ── 그림 1: 오늘 아침 장부의 세 표 ─────────────────────────────────
def start(ax):
    table(ax, 0.3, 5.0, "customers", CUST, [[1, "민지"], [2, "준호"], [3, "서연"]])
    table(ax, 2.9, 5.0, "breads", BREAD, breads(1), hot={(1, 3)})
    table(ax, 8.9, 5.0, "orders", ORD, ORDERS7)


# ── 그림 2: 주문 하나에 고칠 곳 둘 ─────────────────────────────────
def two(ax):
    cell(ax, 0.3, 2.6, 2.8, 0.8, "서연 · 식빵 1개", fs=11.5)
    table(ax, 5.0, 5.2, "orders", ORD, [None, [6, 3, 2, 1], [7, 1, 1, 2], [8, 3, 2, 1]],
          hot={(3, c) for c in range(4)})
    table(ax, 5.0, 1.3, "breads", BREAD, [[2, "식빵", 4000, "1 → 0"]], hot={(0, 3)})
    arrow(ax, (3.2, 3.2), (4.9, 3.45), color=RED, ms=16, lw=2.2)
    arrow(ax, (3.2, 2.8), (4.9, 0.55), color=RED, ms=16, lw=2.2)
    label(ax, 3.9, 3.75, "적기", fs=10.5, color=INK)
    label(ax, 3.55, 1.55, "줄이기", fs=10.5, color=INK)


# ── 그림 3: 다시 켠 뒤 어긋난 장부 ─────────────────────────────────
def broken(ax):
    table(ax, 0.3, 4.2, "orders", ORD, [None, [7, 1, 1, 2], [8, 3, 2, 1]])
    table(ax, 6.0, 4.2, "breads", BREAD, [[2, "식빵", 4000, 1]], hot={(0, 3)})
    box(ax, 11.0, 2.4, 2.9, 1.8, fc="white")
    label(ax, 12.45, 3.75, "주문 화면", fs=10.5, color=INK)
    cell(ax, 11.25, 2.65, 2.4, 0.7, "식빵 1개 남음", hot=True, fs=10.5)


# ── 그림 4: 순서를 바꿔도 어긋나요 ─────────────────────────────────
def line(ax, y, title, steps, results, w=2.3):
    """steps=[(글, 'cut'|'dim'|'')]. results=[(글, hot)]."""
    label(ax, 0.3, y + 1.05, title, fs=11.5, ha="left", bold=True)
    x = 0.3
    for s, kind in steps:
        cell(ax, x, y, w, 0.75, s, hot=kind == "cut", dim=kind == "dim", fs=10.5)
        x += w + 0.2
    x += 0.4
    ax.plot([x - 0.3, x - 0.3], [y - 0.1, y + 0.85], color=GREY, lw=1.2, ls=":")
    for s, hot in results:
        cell(ax, x, y, 2.1, 0.75, s, hot=hot, fs=10.5)
        x += 2.2
    return x


def swap(ax):
    line(ax, 3.0, "주문 먼저", [("주문 적기", ""), ("정전", "cut"), ("재고 줄이기", "dim")],
         [("주문 8 있음", False), ("재고 1", True)])
    line(ax, 0.5, "재고 먼저", [("재고 줄이기", ""), ("정전", "cut"), ("주문 적기", "dim")],
         [("주문 8 없음", True), ("재고 0", False)])


# ── 그림 5: BEGIN 과 COMMIT 사이를 한 묶음으로 ────────────────────
def bundle(ax):
    cell(ax, 0.3, 3.2, 1.6, 0.8, "BEGIN", fc=LIGHT, fs=11)
    box(ax, 2.1, 2.95, 5.3, 1.3, fc="#fbe3dc", ec=RED, lw=2.4)
    cell(ax, 2.35, 3.2, 2.3, 0.8, "주문 적기", fs=11)
    cell(ax, 4.85, 3.2, 2.3, 0.8, "재고 줄이기", fs=11)
    cell(ax, 7.6, 3.2, 1.7, 0.8, "COMMIT", fc=LIGHT, fs=11)
    label(ax, 4.75, 4.7, "한 묶음", fs=12, color=RED, bold=True)
    label(ax, 0.3, 1.65, "끝까지 감", fs=11, ha="left")
    cell(ax, 3.2, 1.3, 2.6, 0.7, "둘 다 됨", fs=11)
    label(ax, 0.3, 0.55, "중간에 꺼짐", fs=11, ha="left")
    cell(ax, 3.2, 0.2, 2.6, 0.7, "둘 다 없음", hot=True, fs=11)


# ── 그림 6: COMMIT 앞에서 꺼짐 · 뒤에서 꺼짐 ───────────────────────
def commit(ax):
    line(ax, 3.0, "COMMIT 전에 꺼짐",
         [("BEGIN", ""), ("주문 적기", ""), ("재고 줄이기", ""), ("정전", "cut"), ("COMMIT", "dim")],
         [("주문 7줄", False), ("재고 1", False)], w=1.9)
    line(ax, 0.5, "COMMIT 뒤에 꺼짐",
         [("BEGIN", ""), ("주문 적기", ""), ("재고 줄이기", ""), ("COMMIT", ""), ("정전", "cut")],
         [("주문 8줄", False), ("재고 0", False)], w=1.9)


# ── 그림 7: 재고가 모자라면 ROLLBACK ──────────────────────────────
def rollback(ax):
    label(ax, 0.3, 4.35, "민지 · 식빵 1개", fs=11.5, ha="left", bold=True)
    steps = [("BEGIN", ""), ("주문 9 적기", ""), ("재고 0 → -1", "hot"), ("ROLLBACK", "hot")]
    x = 0.3
    for s, kind in steps:
        cell(ax, x, 3.0, 2.3, 0.8, s, hot=kind == "hot", fs=11)
        x += 2.5
    label(ax, 0.3, 1.75, "되돌린 뒤", fs=11, ha="left")
    cell(ax, 3.0, 1.4, 2.3, 0.75, "주문 8줄", fs=11)
    cell(ax, 5.5, 1.4, 2.3, 0.75, "재고 0", fs=11)


# ── 그림 8: ACID 네 글자 ──────────────────────────────────────────
def acid(ax):
    cards = [("A", "원자성", "이 편", True), ("C", "일관성", "이 편", False),
             ("I", "격리성", "7편", False), ("D", "지속성", "6편", False)]
    for k, (ch, name, where, hot) in enumerate(cards):
        x = 0.3 + k * 3.1
        box(ax, x, 0.5, 2.7, 3.2, fc="#fbe3dc" if hot else "white", ec=RED if hot else INK, lw=2.2 if hot else 1.6)
        label(ax, x + 1.35, 2.75, ch, fs=26, color=RED if hot else "#222", bold=True)
        label(ax, x + 1.35, 1.65, name, fs=12.5, color=RED if hot else "#222", bold=hot)
        label(ax, x + 1.35, 0.95, where, fs=10.5, color=INK)


if __name__ == "__main__":
    make(start, "db05-start.svg", 14.6, 5.8, 0.6)
    make(two, "db05-two.svg", 11.6, 6.0, -0.3)
    make(broken, "db05-broken.svg", 14.2, 4.9, 2.0)
    make(swap, "db05-swap.svg", 12.6, 4.5, 0.2)
    make(bundle, "db05-bundle.svg", 9.6, 5.1, 0.0)
    make(commit, "db05-commit.svg", 15.9, 4.5, 0.2)
    make(rollback, "db05-rollback.svg", 10.4, 4.8, 1.1)
    make(acid, "db05-acid.svg", 12.6, 4.0, 0.3)

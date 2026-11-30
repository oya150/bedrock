"""데이터베이스 3편 그림 만들기. 실행: python lab/fig_db03.py  → docs/database/img/03/*.svg

예시는 빵집 주문 장부의 orders 표에서 민지(손님 번호 1)의 주문을 찾는 장면을 편 끝까지 잇는다.
오늘 주문 일곱 줄(갈래 공통 표)과 몇 년 치가 쌓인 100만 줄(지어낸 둥근 수)을 쓴다.
100만 줄 장면의 수: 손님 1만 명, 민지 주문 100줄, 표 한 쪽에 주문 100줄 → 1만 쪽,
인덱스 한 쪽에 항목 500개 → 맨 아래 2000쪽 · 가운데 4쪽 · 맨 위 1쪽.
화살표는 데이터베이스가 읽어 가는 길만 뜻한다.
그림 안 글씨는 낱말과 숫자만 둔다(쉬운글-정책 5장).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "database")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# 오늘 주문 일곱 줄: (id, customer_id, bread_id, qty). 단팥빵 1, 식빵 2.
TODAY = [(1, 1, 2, 1), (2, 2, 1, 3), (3, 3, 1, 1), (4, 1, 2, 2), (5, 2, 1, 4), (6, 3, 2, 1), (7, 1, 1, 2)]
HEAD = ["id", "customer_id", "bread_id", "qty"]
WID = [1.1, 2.4, 2.1, 1.2]


def table(ax, x, top, rows, hot_rows=(), hot_col=None, h=0.55, title=None, fs=10.5, extra=None):
    """orders 표. hot_rows 는 빨갛게 칠할 줄의 id. extra=(id, 칸들) 을 맨 아래 빨간 줄로 붙인다."""
    if title:
        label(ax, x, top + 0.95, title, fs=11.5, ha="left", bold=True)
    cx = x
    for s, w in zip(HEAD, WID):
        cell(ax, cx, top, w, h, s, fc=LIGHT, fs=fs, hot=False)
        cx += w
    for r, row in enumerate(rows):
        y = top - (r + 1) * h
        cx = x
        for c, (v, w) in enumerate(zip(row, WID)):
            hot = row[0] in hot_rows and (hot_col is None or c == hot_col)
            cell(ax, cx, y, w, h, v, hot=hot, fs=fs)
            cx += w
    return top - len(rows) * h


# ── 그림 1: 오늘 주문 일곱 줄에서 민지 주문 ───────────────────────────
def today(ax):
    table(ax, 0.3, 4.6, TODAY, hot_rows=(1, 4, 7))
    label(ax, 7.6, 4.6 - 0.55 * 1 + 0.27, "민지", fs=11, ha="left", color=RED, bold=True)
    label(ax, 7.6, 4.6 - 0.55 * 4 + 0.27, "민지", fs=11, ha="left", color=RED, bold=True)
    label(ax, 7.6, 4.6 - 0.55 * 7 + 0.27, "민지", fs=11, ha="left", color=RED, bold=True)


# ── 그림 2: 100만 줄 표는 1만 쪽, 민지 줄은 여기저기 ────────────────────
# 쪽마다 줄 다섯 개만 그린다. 빨간 줄이 민지(손님 1)의 주문.
PAGES = [("1쪽", [0, 1, 0, 0, 0]), ("2쪽", [0, 0, 0, 0, 0]), ("3쪽", [0, 0, 0, 1, 0]),
         ("4쪽", [0, 0, 0, 0, 0]), ("5쪽", [1, 0, 0, 0, 0])]


def page(ax, x, y, name, marks, w=1.7, read=False):
    box(ax, x, y, w, 2.3, fc="white", ec=RED if read else INK, lw=2.2 if read else 1.6, round_=False)
    label(ax, x + w / 2, y + 2.6, name, fs=10.5, color=INK)
    for k, m in enumerate(marks):
        yy = y + 1.95 - k * 0.4
        ax.add_patch(Rectangle((x + 0.2, yy - 0.1), w - 0.4, 0.2, fc=RED if m else GREY, ec="none"))


def pages(ax):
    label(ax, 0.3, 4.9, "orders  100만 줄", fs=12, ha="left", bold=True)
    x = 0.3
    for name, marks in PAGES:
        page(ax, x, 1.2, name, marks)
        x += 2.0
    label(ax, x + 0.35, 2.35, "…", fs=18, color=INK)
    page(ax, x + 1.0, 1.2, "1만 쪽", [0, 0, 1, 0, 0])
    arrow(ax, (0.3, 0.75), (x + 2.7, 0.75), color=RED, ms=16, lw=2.4)
    label(ax, (x + 3.0) / 2, 0.3, "다 훑기  1만 쪽", fs=11.5, color=RED, bold=True)


# ── 그림 3: 표와 인덱스를 나란히 ───────────────────────────────────
INDEX = sorted((c, i) for i, c, _, _ in TODAY)   # (customer_id, id)


def side(ax):
    top = 4.6
    h = 0.55
    label(ax, 0.3, top + 0.95, "orders 표 · id 순", fs=11.5, ha="left", bold=True)
    cx = 0.3
    for s, w in zip(["id", "customer_id"], [1.1, 2.4]):
        cell(ax, cx, top, w, h, s, fc=LIGHT, fs=10.5)
        cx += w
    for r, (i, c, _, _) in enumerate(TODAY):
        y = top - (r + 1) * h
        cell(ax, 0.3, y, 1.1, h, i, hot=c == 1, fs=10.5)
        cell(ax, 1.4, y, 2.4, h, c, hot=c == 1, fs=10.5)

    ix = 8.0
    label(ax, ix, top + 0.95, "인덱스 · customer_id 순", fs=11.5, ha="left", bold=True)
    cx = ix
    for s, w in zip(["customer_id", "id"], [2.4, 1.1]):
        cell(ax, cx, top, w, h, s, fc=LIGHT, fs=10.5)
        cx += w
    for r, (c, i) in enumerate(INDEX):
        y = top - (r + 1) * h
        cell(ax, ix, y, 2.4, h, c, hot=c == 1, fs=10.5)
        cell(ax, ix + 2.4, y, 1.1, h, i, hot=c == 1, fs=10.5)
    # 민지 항목 셋에서 표의 줄로 가는 길
    for r, (c, i) in enumerate(INDEX):
        if c != 1:
            continue
        y_ix = top - (r + 1) * h + h / 2
        y_tb = top - i * h + h / 2
        arrow(ax, (ix - 0.1, y_ix), (3.95, y_tb), color=RED, ms=12, lw=1.6)


# ── 그림 4: 100만 줄 인덱스의 세 층 ─────────────────────────────────
def tree(ax):
    # 맨 위 1쪽
    label(ax, 0.3, 7.1, "맨 위  1쪽", fs=11, ha="left", bold=True)
    xs = [3.6, 4.8, 6.0, 7.2]
    for k, s in enumerate(["1", "2501", "5001", "7501"]):
        cell(ax, xs[k], 6.75, 1.2, 0.65, s, hot=k == 0, fs=10.5)
    # 가운데 4쪽
    label(ax, 0.3, 4.95, "가운데  4쪽", fs=11, ha="left", bold=True)
    mid_x = [3.0, 5.5, 8.0, 10.5]
    for k, x in enumerate(mid_x):
        box(ax, x, 4.55, 2.1, 0.75, fc=PINK if k == 0 else NOTE, ec=RED if k == 0 else INK,
            lw=2.2 if k == 0 else 1.4, round_=False)
    label(ax, 4.05, 4.92, "1  6  11  …", fs=10.5, color=RED, bold=True)
    for k, x in enumerate(mid_x[1:], start=1):
        label(ax, x + 1.05, 4.92, ["2501 …", "5001 …", "7501 …"][k - 1], fs=10, color=INK)
    for k, x in enumerate(mid_x):
        ax.plot([xs[k] + 0.6, x + 1.05], [6.75, 5.33], color=RED if k == 0 else GREY, lw=2 if k == 0 else 1.2)
    # 맨 아래 2,000쪽
    label(ax, 0.3, 2.75, "맨 아래  2000쪽", fs=11, ha="left", bold=True)
    leaf = ["1 · 1", "1 · 4", "1 · 7", "…"]
    for k, s in enumerate(leaf):
        cell(ax, 3.0 + k * 1.0, 2.3, 1.0, 0.7, s, hot=k < 3, fs=10)
    for k in range(5):
        box(ax, 7.6 + k * 1.15, 2.3, 0.9, 0.7, fc=NOTE, ec=INK, lw=1.2, round_=False)
    label(ax, 13.6, 2.65, "…", fs=14, color=INK)
    label(ax, 5.0, 1.85, "customer_id · id", fs=9.5, color=INK)
    ax.plot([4.05, 5.0], [4.53, 3.03], color=RED, lw=2)
    for x in (7.6, 8.75, 9.9):
        ax.plot([4.05, x + 0.45], [4.53, 3.03], color=GREY, lw=1.1)
    # 읽어 가는 길
    arrow(ax, (1.6, 6.55), (1.6, 5.35), color=RED, ms=14, lw=2.2)
    arrow(ax, (1.6, 4.45), (1.6, 3.15), color=RED, ms=14, lw=2.2)
    label(ax, 0.3, 1.5, "읽은 쪽  3", fs=12, ha="left", color=RED, bold=True)


# ── 그림 5: 읽는 쪽 수 막대 ────────────────────────────────────────
def bars(ax):
    label(ax, 0.3, 3.9, "민지 주문 찾기 · 읽는 쪽 수", fs=11.5, ha="left", bold=True)
    label(ax, 0.3, 2.75, "다 훑기", fs=11, ha="left")
    ax.add_patch(Rectangle((3.0, 2.45), 9.0, 0.6, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, 12.2, 2.75, "1만", fs=12, ha="left", bold=True)
    label(ax, 0.3, 1.35, "인덱스", fs=11, ha="left")
    ax.add_patch(Rectangle((3.0, 1.05), 9.0 * 103 / 10000, 0.6, fc=PINK, ec=RED, lw=2))
    label(ax, 3.35, 1.35, "103  (인덱스 3 + 표 100)", fs=12, ha="left", color=RED, bold=True)


# ── 그림 6: 주문 하나를 적으면 표와 인덱스를 함께 고쳐요 ───────────────
def insert(ax):
    top = 4.9
    h = 0.5
    label(ax, 0.3, top + 0.9, "orders 표", fs=11.5, ha="left", bold=True)
    cell(ax, 0.3, top, 1.1, h, "id", fc=LIGHT, fs=10)
    cell(ax, 1.4, top, 1.4, h, "customer_id", fc=LIGHT, fs=9)
    for r, (i, c, _, _) in enumerate(TODAY):
        y = top - (r + 1) * h
        cell(ax, 0.3, y, 1.1, h, i, fs=10.5)
        cell(ax, 1.4, y, 1.4, h, c, fs=10.5)
    y = top - 8 * h
    cell(ax, 0.3, y, 1.1, h, "새", hot=True, fs=10.5)
    cell(ax, 1.4, y, 1.4, h, 1, hot=True, fs=10.5)
    label(ax, 3.0, y + h / 2, "끝에 덧붙임", fs=10.5, ha="left", color=RED, bold=True)

    ix = 7.6
    label(ax, ix, top + 0.9, "인덱스", fs=11.5, ha="left", bold=True)
    cell(ax, ix, top, 1.4, h, "customer_id", fc=LIGHT, fs=9)
    cell(ax, ix + 1.4, top, 1.1, h, "id", fc=LIGHT, fs=10)
    # 민지의 새 주문은 번호를 붙이지 않고 "새"로 둔다. 민지 항목 셋 바로 뒤에 끼운다.
    new_index = INDEX[:3] + [(1, "새")] + INDEX[3:]
    for r, (c, i) in enumerate(new_index):
        y = top - (r + 1) * h
        hot = i == "새"
        cell(ax, ix, y, 1.4, h, c, hot=hot, fs=10.5)
        cell(ax, ix + 1.4, y, 1.1, h, i, hot=hot, fs=10.5)
        if hot:
            label(ax, ix + 2.7, y + h / 2, "사이에 끼움", fs=10.5, ha="left", color=RED, bold=True)


# ── 그림 7: 인덱스 수와 주문 하나에 고치는 곳 ─────────────────────────
def writes(ax):
    label(ax, 0.3, 4.3, "주문 하나 적기 · 고치는 곳", fs=11.5, ha="left", bold=True)
    rows = [("인덱스 0개", 1), ("인덱스 1개", 2), ("인덱스 3개", 4)]
    for r, (name, n) in enumerate(rows):
        y = 3.0 - r * 1.05
        label(ax, 0.3, y + 0.35, name, fs=11, ha="left")
        for k in range(n):
            s = "표" if k == 0 else "인덱스"
            cell(ax, 3.0 + k * 1.75, y, 1.65, 0.7, s, hot=(r == 2 and k > 0), fs=10.5)
        label(ax, 3.0 + n * 1.75 + 0.25, y + 0.35, str(n), fs=13, ha="left", color=RED if r == 2 else "#222",
              bold=True)


# ── 그림 8: 자리 ─────────────────────────────────────────────────
def space(ax):
    label(ax, 0.3, 3.9, "디스크 · 쪽 수", fs=11.5, ha="left", bold=True)
    label(ax, 0.3, 2.75, "orders 표", fs=11, ha="left")
    ax.add_patch(Rectangle((3.4, 2.45), 8.0, 0.6, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, 11.6, 2.75, "1만", fs=12, ha="left", bold=True)
    label(ax, 0.3, 1.35, "customer_id 인덱스", fs=11, ha="left")
    ax.add_patch(Rectangle((3.4, 1.05), 8.0 * 2005 / 10000, 0.6, fc=PINK, ec=RED, lw=2))
    label(ax, 3.4 + 8.0 * 2005 / 10000 + 0.25, 1.35, "2005", fs=12, ha="left", color=RED, bold=True)


# ── 그림 9: 어느 열에 인덱스를 만들까 ───────────────────────────────
ROWS = [("id", "100만 가지", "1줄", "처음부터 있음"),
        ("customer_id", "1만 가지", "100줄", "만듦"),
        ("bread_id", "2가지", "50만 줄", "도움 적음")]
COLS = [(0.3, 2.6), (2.95, 2.2), (5.2, 2.6), (7.85, 2.4)]


def which(ax):
    for (x, w), s in zip(COLS, ["열", "값 종류", "값 하나에 줄", "인덱스"]):
        cell(ax, x, 3.3, w, 0.7, s, fc=LIGHT, fs=11)
    for r, row in enumerate(ROWS):
        y = 2.5 - r * 0.85
        for (x, w), s in zip(COLS, row):
            cell(ax, x, y, w, 0.75, s, hot=r == 1, fs=10.5)


if __name__ == "__main__":
    make(today, "db03-today.svg", 9.0, 5.4, 0.4)
    make(pages, "db03-pages.svg", 14.5, 5.3, 0.0)
    make(side, "db03-side.svg", 11.8, 5.8, 0.4)
    make(tree, "db03-tree.svg", 14.2, 7.6, 1.1)
    make(bars, "db03-bars.svg", 13.6, 4.3, 0.8)
    make(insert, "db03-insert.svg", 11.8, 6.3, 0.6)
    make(writes, "db03-writes.svg", 11.0, 4.7, 0.7)
    make(space, "db03-space.svg", 13.0, 4.3, 0.8)
    make(which, "db03-which.svg", 10.5, 4.2, 0.6)

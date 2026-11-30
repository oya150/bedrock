"""데이터베이스 1편 그림 만들기. 실행: python lab/fig_db01.py  → docs/database/img/01/*.svg

예시는 갈래 공통 빵집 주문 일곱 건(민지·준호·서연, 단팥빵·식빵)을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 무언가(줄, SQL 문장, 결과)가 옮겨 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PINK, RED, arrow, box, canvas, cell, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("01", "database")

# 오늘 주문 일곱 건. 합: 단팥빵 10개, 식빵 4개.
ORDERS = [(1, "민지", "식빵", 1), (2, "준호", "단팥빵", 3), (3, "서연", "단팥빵", 1), (4, "민지", "식빵", 2),
          (5, "준호", "단팥빵", 4), (6, "서연", "식빵", 1), (7, "민지", "단팥빵", 2)]
COLS = ["id", "customer", "bread", "qty"]
WIDTH = {"id": 0.9, "customer": 1.8, "bread": 1.8, "qty": 1.0}
RH = 0.55  # 행 높이


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def table(ax, x, top, rows, cols=COLS, hot=(), dim=(), fs=10.5, name="orders"):
    """표 하나. rows 는 ORDERS 꼴, cols 는 보일 열 이름. hot·dim 은 id 집합. 끝 x 와 바닥 y 를 돌려준다."""
    if name:
        label(ax, x, top + 0.45, name, fs=11.5, ha="left", bold=True)
    cx = x
    for c in cols:
        cell(ax, cx, top - RH, WIDTH[c], RH, c, fc=LIGHT, fs=fs)
        cx += WIDTH[c]
    for r, row in enumerate(rows):
        y = top - (r + 2) * RH
        cx = x
        for c in cols:
            v = row[COLS.index(c)]
            cell(ax, cx, y, WIDTH[c], RH, v, hot=row[0] in hot, dim=row[0] in dim, fs=fs)
            cx += WIDTH[c]
    return cx, top - (len(rows) + 1) * RH


# ── 그림 1: orders.txt 를 처음부터 끝까지 읽어요 ───────────────────────
def file_scan(ax):
    label(ax, 1.0, 5.25, "orders.txt", fs=11.5, ha="left", bold=True)
    box(ax, 0.85, 1.05, 3.5, 3.9, fc="white", round_=False)
    for k, (i, who, bread, qty) in enumerate(ORDERS):
        cell(ax, 1.0, 4.35 - k * 0.52, 3.2, 0.45, f"{who} {bread} {qty}개", hot=who == "민지", fs=10.5)
    arrow(ax, (0.45, 4.6), (0.45, 1.2), color=RED, ms=16, lw=2.2)
    label(ax, 0.15, 2.75, "한 줄씩", fs=10.5, color=RED, rotation=90)
    box(ax, 5.3, 3.3, 2.4, 0.9, fc=PINK, ec=RED)
    label(ax, 6.5, 3.75, "민지?", fs=13, color=RED, bold=True)
    label(ax, 6.5, 2.4, "7줄 모두 읽기", fs=11, color=INK)


# ── 그림 2: 글 한 줄과 칸이 나뉜 줄 ─────────────────────────────────
def split(ax):
    label(ax, 0.3, 3.55, "글 한 줄", fs=11.5, ha="left", bold=True)
    cell(ax, 3.0, 3.2, 4.6, 0.7, "민지 식빵 1개", fs=12)
    label(ax, 0.3, 1.65, "칸 나뉜 줄", fs=11.5, ha="left", bold=True, color=RED)
    for k, (s, w) in enumerate([("민지", 1.6), ("식빵", 1.6), ("1", 1.4)]):
        cell(ax, 3.0 + sum([1.6, 1.6, 1.4][:k]), 1.3, w, 0.7, s, hot=True, fs=12)
    for k, (s, w) in enumerate([("customer", 1.6), ("bread", 1.6), ("qty", 1.4)]):
        label(ax, 3.0 + sum([1.6, 1.6, 1.4][:k]) + w / 2, 0.85, s, fs=10, color=INK)


# ── 그림 3: 테이블의 행과 열 ─────────────────────────────────────────
def rows_cols(ax):
    x0, top = 1.2, 5.0
    xe, ybot = table(ax, x0, top, ORDERS, hot={4})
    # 열 하나(bread)를 빨간 테두리로 감싼다
    bx = x0 + WIDTH["id"] + WIDTH["customer"]
    ax.add_patch(Rectangle((bx - 0.06, ybot - 0.06), WIDTH["bread"] + 0.12, top - ybot + 0.12,
                           fill=False, ec=RED, lw=2.4))
    label(ax, bx + WIDTH["bread"] / 2, top + 0.45, "열", fs=13, color=RED, bold=True)
    label(ax, xe + 0.45, top - 5 * RH + RH / 2, "행", fs=13, color=RED, bold=True)


# ── 그림 4: 어떻게를 내가 짜기 vs 무엇을만 말하기 ───────────────────────
def how_what(ax):
    label(ax, 2.2, 5.6, "파일", fs=12, bold=True)
    for k, s in enumerate(["파일 열기", "한 줄 읽기", "칸 나누기", "민지인가?", "다음 줄"]):
        cell(ax, 0.9, 4.5 - k * 0.85, 2.6, 0.65, f"{k + 1}  {s}", fs=11)
    label(ax, 2.2, 0.35, "내가 짜요", fs=11, color=INK)
    ax.plot([4.6, 4.6], [0.2, 5.8], color=GREY, lw=1, ls=":")
    label(ax, 7.6, 5.6, "SQL", fs=12, bold=True, color=RED)
    cell(ax, 6.2, 4.5, 2.8, 0.65, "민지 주문", hot=True, fs=12)
    arrow(ax, (7.6, 4.4), (7.6, 3.25), color=RED, ms=15, lw=2.2)
    cylinder(ax, 6.5, 1.2, 2.2, 1.6, "")
    label(ax, 7.6, 2.0, "데이터베이스", fs=10.5)
    label(ax, 7.6, 0.35, "길은 데이터베이스가", fs=11, color=INK)


# ── 그림 5: WHERE 로 민지 줄만 골라요 ───────────────────────────────
def where(ax):
    minji = {1, 4, 7}
    table(ax, 0.3, 5.0, ORDERS, hot=minji, dim={r[0] for r in ORDERS} - minji)
    arrow(ax, (6.0, 3.0), (7.2, 3.0), color=RED, ms=16, lw=2.2)
    res = [r for r in ORDERS if r[0] in minji]
    table(ax, 7.5, 5.0, res, cols=["bread", "qty"], name="결과")


# ── 그림 6: SUM 으로 단팥빵 개수를 더해요 ───────────────────────────
def sums(ax):
    red = {r[0] for r in ORDERS if r[2] == "단팥빵"}
    table(ax, 0.3, 5.0, ORDERS, cols=["id", "bread", "qty"], hot=red, dim={r[0] for r in ORDERS} - red)
    label(ax, 6.6, 3.2, "3 + 1 + 4 + 2", fs=13)
    cell(ax, 6.0, 1.8, 1.2, 0.75, "10", hot=True, fs=14)
    label(ax, 7.4, 2.17, "SUM(qty)", fs=11, ha="left", color=INK)


# ── 그림 7: GROUP BY 로 빵마다 묶어 더해요 ──────────────────────────
def group(ax):
    table(ax, 0.3, 5.0, ORDERS, cols=["id", "bread", "qty"])
    for k, (bread, top) in enumerate([("단팥빵", 5.0), ("식빵", 2.2)]):
        qs = [r[3] for r in ORDERS if r[2] == bread]
        label(ax, 6.0, top + 0.05, bread, fs=12, ha="left", bold=True)
        for j, q in enumerate(qs):
            cell(ax, 6.0 + j * 0.75, top - 0.9, 0.65, 0.6, q, fs=11)
        x_end = 6.0 + len(qs) * 0.75
        arrow(ax, (x_end + 0.05, top - 0.6), (x_end + 0.75, top - 0.6), color=RED, ms=14, lw=2)
        cell(ax, x_end + 0.85, top - 0.95, 0.9, 0.7, sum(qs), hot=True, fs=13)
    arrow(ax, (4.25, 3.6), (5.75, 4.3), color=GREY, ms=13, lw=1.6)
    arrow(ax, (4.25, 2.6), (5.75, 1.6), color=GREY, ms=13, lw=1.6)


# ── 그림 8: INSERT 로 일곱째 주문을 넣어요 ───────────────────────────
def insert(ax):
    table(ax, 0.3, 5.0, ORDERS, hot={7})
    label(ax, 6.2, 5.0 - 8 * RH + RH / 2, "INSERT", fs=12, ha="left", color=RED, bold=True)
    arrow(ax, (6.1, 5.0 - 8 * RH + RH / 2), (5.75, 5.0 - 8 * RH + RH / 2), color=RED, ms=14, lw=2)


# ── 그림 9: 주문 처리(102)가 SQL 을 보내고 주문 장부(103)가 답해요 ─────
def path(ax):
    box(ax, 0.3, 1.4, 2.8, 1.6)
    label(ax, 1.7, 2.45, "주문 처리", fs=12, bold=True)
    label(ax, 1.7, 1.85, "(102)", fs=11, color=INK)
    cylinder(ax, 8.2, 1.2, 2.6, 1.7, "주문 장부(103)")
    label(ax, 9.5, 2.05, "포트 5432", fs=10.5, color=INK)
    arrow(ax, (3.3, 2.75), (8.0, 2.75), color=RED, ms=17, lw=2.4)
    label(ax, 5.65, 3.2, "SQL", fs=12, color=RED, bold=True)
    arrow(ax, (8.0, 1.6), (3.3, 1.6), color=INK, ms=15, lw=1.8)
    label(ax, 5.65, 1.15, "결과 표", fs=11, color=INK)


if __name__ == "__main__":
    make(file_scan, "db01-file.svg", 8.2, 5.7, 0.8)
    make(split, "db01-split.svg", 8.0, 4.1, 0.5)
    make(rows_cols, "db01-table.svg", 8.0, 5.8, 0.3)
    make(how_what, "db01-how-what.svg", 9.5, 6.0, 0.0)
    make(where, "db01-where.svg", 10.8, 5.8, 0.3)
    make(sums, "db01-sum.svg", 9.0, 5.8, 0.3)
    make(group, "db01-group.svg", 11.2, 5.8, 0.3)
    make(insert, "db01-insert.svg", 7.4, 5.8, 0.3)
    make(path, "db01-path.svg", 11.2, 3.9, 0.7)

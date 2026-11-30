"""데이터베이스 2편 그림 만들기. 실행: python lab/fig_db02.py  → docs/database/img/02/*.svg

예시는 빵집 오늘 주문 일곱 건(민지·준호·서연, 단팥빵 2000원·식빵 4000원)을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "번호가 가리키는 줄" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, RED, arrow, cell, label, outdir, save, canvas  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("02", "database")

# 오늘 주문 일곱 건 (갈래 공통 예시)
CUST = {1: "민지", 2: "준호", 3: "서연"}
BREAD = {1: ("단팥빵", 2000), 2: ("식빵", 4000)}
ORDERS = [(1, 1, 2, 1), (2, 2, 1, 3), (3, 3, 1, 1), (4, 1, 2, 2), (5, 2, 1, 4), (6, 3, 2, 1), (7, 1, 1, 2)]
ONE = [(i, CUST[c], BREAD[b][0], q, BREAD[b][1]) for i, c, b, q in ORDERS]  # 한 표에 다 적은 꼴


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def blank(ax, x, y, w, h, s="", color=RED):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=color, lw=1.6, ls="--"))
    if s:
        label(ax, x + w / 2, y + h / 2, s, fs=11, color=color, bold=True)


def cross(ax, x, y, r=0.25, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def table(ax, x, top, name, heads, widths, rows, hot=(), dim=(), h=0.55, fs=10.5, title=True):
    """표 한 장. hot·dim 은 (줄 번호 0부터, 열 번호) 모음. 줄 아래쪽 y 목록을 돌려준다."""
    if title:
        label(ax, x, top + 0.45, name, fs=11.5, ha="left", bold=True)
    cx = x
    for s, w in zip(heads, widths):
        cell(ax, cx, top - h, w, h, s, fc=LIGHT, fs=fs)
        cx += w
    ys = []
    for r, row in enumerate(rows):
        y = top - (r + 2) * h
        ys.append(y)
        cx = x
        for c, (s, w) in enumerate(zip(row, widths)):
            cell(ax, cx, y, w, h, s, hot=(r, c) in hot, dim=(r, c) in dim, fs=fs)
            cx += w
    return ys


# ── 그림 1: 한 표에 값까지 적은 주문 ─────────────────────────────────
W1 = [0.7, 1.4, 1.5, 0.9, 1.3]


def one_table(ax):
    hot = {(r, 4) for r, row in enumerate(ONE) if row[2] == "단팥빵"}
    table(ax, 0.3, 5.0, "orders", ["id", "customer", "bread", "qty", "price"], W1, ONE, hot=hot)


# ── 그림 2: 값을 고치다 한 줄을 빠뜨림 ───────────────────────────────
def missed(ax):
    rows = []
    for i, c, b, q, p in ONE:
        rows.append((i, b, 2500 if (b == "단팥빵" and i != 7) else p))
    table(ax, 0.3, 5.0, "orders", ["id", "bread", "price"], [0.7, 1.5, 1.3], rows, hot={(6, 2)})
    label(ax, 4.1, 5.0 - 8 * 0.55 + 0.27, "그대로", fs=11.5, ha="left", color=RED, bold=True)
    for r in (1, 2, 4):
        label(ax, 4.1, 5.0 - (r + 2) * 0.55 + 0.27, "고침", fs=10.5, ha="left", color=INK)


# ── 그림 3: 이름 오타로 서연 주문 하나가 안 나옴 ──────────────────────
def typo(ax):
    rows = [(i, "서현" if i == 6 else c) for i, c, b, q, p in ONE]
    table(ax, 0.3, 5.0, "orders", ["id", "customer"], [0.7, 1.4], rows, hot={(5, 1)})
    label(ax, 3.4, 5.45, "customer = '서연'", fs=11.5, ha="left", bold=True)
    cell(ax, 3.4, 4.45, 0.7, 0.55, "id", fc=LIGHT, fs=10.5)
    cell(ax, 4.1, 4.45, 1.4, 0.55, "customer", fc=LIGHT, fs=10.5)
    cell(ax, 3.4, 3.9, 0.7, 0.55, 3, fs=10.5)
    cell(ax, 4.1, 3.9, 1.4, 0.55, "서연", fs=10.5)
    blank(ax, 3.4, 3.35, 2.1, 0.55, "6 없음")
    label(ax, 4.45, 2.75, "결과 1줄", fs=11.5, color=INK)


# ── 그림 4: 표 셋으로 나눔 ───────────────────────────────────────────
def three(ax):
    table(ax, 0.3, 5.0, "customers", ["id", "name"], [0.7, 1.1], [(k, v) for k, v in CUST.items()])
    table(ax, 0.3, 1.8, "breads", ["id", "name", "price"], [0.7, 1.3, 1.1],
          [(k, n, p) for k, (n, p) in BREAD.items()], hot={(0, 2)})
    table(ax, 4.0, 5.0, "orders", ["id", "customer_id", "bread_id", "qty"], [0.7, 1.7, 1.4, 0.8], ORDERS)


# ── 그림 5: 기본 키와 외래 키 ─────────────────────────────────────────
def keys(ax):
    ys_c = table(ax, 0.3, 5.0, "customers", ["id", "name"], [0.7, 1.1], [(k, v) for k, v in CUST.items()],
                 hot={(1, 0)})
    ys_b = table(ax, 0.3, 1.8, "breads", ["id", "name", "price"], [0.7, 1.3, 1.1],
                 [(k, n, p) for k, (n, p) in BREAD.items()], hot={(0, 0)})
    ys_o = table(ax, 5.2, 5.0, "orders", ["id", "customer_id", "bread_id", "qty"], [0.7, 1.7, 1.4, 0.8], ORDERS,
                 hot={(1, 1), (1, 2)})
    # 열 이름 위 꼬리표
    label(ax, 5.55, 5.85, "기본 키", fs=10, color=INK)
    label(ax, 6.75, 5.85, "외래 키", fs=10, color=INK)
    label(ax, 8.3, 5.85, "외래 키", fs=10, color=INK)
    arrow(ax, (5.85, ys_o[1] + 0.27), (2.15, ys_c[1] + 0.27), color=RED, lw=2.2, ms=15)
    arrow(ax, (8.3, ys_o[1] - 0.02), (3.45, ys_b[0] + 0.27), color=RED, lw=2.2, ms=15, rad=-0.15)


# ── 그림 6: 막히는 두 경우 ───────────────────────────────────────────
def reject(ax):
    label(ax, 0.3, 5.5, "같은 번호", fs=12, ha="left", bold=True)
    table(ax, 0.3, 5.0, "breads", ["id", "name", "price"], [0.7, 1.3, 1.1],
          [(k, n, p) for k, (n, p) in BREAD.items()], hot={(0, 0)}, title=False)
    y = 5.0 - 4 * 0.55 - 0.5
    cell(ax, 0.3, y, 0.7, 0.55, 1, hot=True, fs=10.5)
    cell(ax, 1.0, y, 1.3, 0.55, "식빵", dim=True, fs=10.5)
    cell(ax, 2.3, y, 1.1, 0.55, 4000, dim=True, fs=10.5)
    cross(ax, 3.8, y + 0.27)
    label(ax, 1.85, y - 0.45, "거부", fs=12, color=RED, bold=True)

    ax.plot([4.6, 4.6], [0.6, 5.8], color=GREY, lw=1, ls=":")
    label(ax, 5.0, 5.5, "없는 번호", fs=12, ha="left", bold=True)
    table(ax, 5.0, 5.0, "orders", ["id", "customer_id", "bread_id", "qty"], [0.7, 1.7, 1.4, 0.8],
          [(99, 2, 3, 1)], hot={(0, 2)}, title=False)
    label(ax, 5.0, 3.0, "breads.id", fs=10.5, ha="left", color=INK)
    cell(ax, 6.3, 2.75, 0.6, 0.5, 1, fs=10.5)
    cell(ax, 6.9, 2.75, 0.6, 0.5, 2, fs=10.5)
    blank(ax, 7.5, 2.75, 0.6, 0.5, "3")
    cross(ax, 8.6, 3.0)
    label(ax, 7.2, 1.95, "거부", fs=12, color=RED, bold=True)


# ── 그림 7: 값이 바뀔 때 고칠 곳 ─────────────────────────────────────
def update(ax):
    label(ax, 0.3, 5.5, "표 하나", fs=12, ha="left", bold=True)
    rows = [(i, b, p) for i, c, b, q, p in ONE]
    hot = {(r, 2) for r, row in enumerate(rows) if row[1] == "단팥빵"}
    table(ax, 0.3, 5.0, "", ["id", "bread", "price"], [0.7, 1.5, 1.3], rows, hot=hot, title=False)
    label(ax, 1.75, -0.05, "4곳", fs=14, color=RED, bold=True)

    ax.plot([4.2, 4.2], [0.3, 5.8], color=GREY, lw=1, ls=":")
    label(ax, 4.7, 5.5, "표 셋", fs=12, ha="left", bold=True)
    table(ax, 4.7, 5.0, "", ["id", "name", "price"], [0.7, 1.3, 1.1],
          [(k, n, p) for k, (n, p) in BREAD.items()], hot={(0, 2)}, title=False)
    label(ax, 6.25, 3.0, "1곳", fs=14, color=RED, bold=True)


# ── 그림 8: JOIN 이 주문 한 줄에 이름을 붙임 ──────────────────────────
def join(ax):
    ys_o = table(ax, 3.4, 5.0, "orders", ["id", "customer_id", "bread_id", "qty"], [0.7, 1.7, 1.4, 0.8],
                 [ORDERS[1]], hot={(0, 1), (0, 2)})
    ys_c = table(ax, 0.3, 3.0, "customers", ["id", "name"], [0.7, 1.1], [(2, "준호")])
    ys_b = table(ax, 8.4, 3.0, "breads", ["id", "name", "price"], [0.7, 1.3, 1.1], [(1, "단팥빵", 2000)])
    arrow(ax, (4.95, ys_o[0]), (2.15, ys_c[0] + 0.27), color=RED, lw=2.2, ms=15)
    arrow(ax, (7.25, ys_o[0]), (8.35, ys_b[0] + 0.27), color=RED, lw=2.2, ms=15)
    label(ax, 3.6, 0.55, "결과", fs=11.5, ha="left", bold=True)
    x = 5.0
    for s, w in zip([2, "준호", "단팥빵", 3], [0.7, 1.1, 1.3, 0.8]):
        cell(ax, x, 0.25, w, 0.6, s, hot=True, fs=11)
        x += w


# ── 그림 9: 손님별 매출 ──────────────────────────────────────────────
def per_customer(ax):
    totals = [("민지", 16000), ("준호", 14000), ("서연", 6000)]
    for k, (n, t) in enumerate(totals):
        y = 3.2 - k * 0.9
        label(ax, 0.9, y + 0.3, n, fs=12)
        w = t / 2000 * 0.6
        ax.add_patch(Rectangle((1.6, y), w, 0.6, fc=LIGHT, ec=INK, lw=1.2))
        label(ax, 1.6 + w + 0.2, y + 0.3, f"{t}", fs=11.5, ha="left")
    ax.plot([1.6, 9.4], [0.95, 0.95], color=GREY, lw=1)
    label(ax, 0.9, 0.5, "합", fs=12, color=RED, bold=True)
    label(ax, 1.8, 0.5, "36000", fs=13, ha="left", color=RED, bold=True)


if __name__ == "__main__":
    make(one_table, "db02-one-table.svg", 6.2, 5.6, 0.3)
    make(missed, "db02-missed.svg", 5.6, 5.6, 0.3)
    make(typo, "db02-typo.svg", 6.0, 5.8, 0.3)
    make(three, "db02-three.svg", 9.0, 5.6, -0.1)
    make(keys, "db02-keys.svg", 10.2, 6.1, -0.1)
    make(reject, "db02-reject.svg", 10.0, 5.8, 1.6)
    make(update, "db02-update.svg", 8.6, 5.8, -0.5)
    make(join, "db02-join.svg", 11.9, 5.6, 0.0)
    make(per_customer, "db02-sum.svg", 9.8, 3.9, 0.1)

"""데이터베이스 4편 그림 만들기. 실행: python lab/fig_db04.py  → docs/database/img/04/*.svg

예시는 몇 년 치가 쌓인 주문 장부다. orders 100만 줄, 손님 1만 명, 민지는 손님 번호 1번.
수는 글에서 지어낸 둥근 어림이다(3편과 같이 쪽 하나에 줄 100개라 표는 1만 쪽, 인덱스 쪽 하나에 항목 500개).
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 데이터베이스가 읽어 가는 차례만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("04", "database")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# ── 그림 1: 같은 SQL, 두 길 ───────────────────────────────────────
N = 24                 # 표 줄을 칸 24개로 줄여 그린다
MINJI = (3, 11, 19)    # 민지 줄이 흩어진 자리


def strip(ax, x, y, read_all, hot=()):
    w = 0.36
    for k in range(N):
        if read_all:
            face, ec = PAPER, INK
        elif k in hot:
            face, ec = PINK, RED
        else:
            face, ec = "white", GREY
        ax.add_patch(Rectangle((x + k * w, y), w, 0.7, fc=face, ec=ec, lw=2.0 if k in hot else 1.0))
    return x + N * w


def two_paths(ax):
    label(ax, 7.0, 6.55, "SELECT * FROM orders WHERE customer_id = 1", fs=11.5, color=INK)
    # 위 길: 다 훑기
    label(ax, 0.3, 4.95, "다 훑기", fs=12, ha="left", bold=True)
    end = strip(ax, 3.2, 4.6, read_all=True)
    arrow(ax, (3.2, 4.35), (end, 4.35), color=INK, ms=14, lw=1.8)
    label(ax, 3.2 + (end - 3.2) / 2, 3.95, "orders 1만 쪽", fs=10.5, color=INK)
    label(ax, end + 0.4, 4.95, "1만 쪽", fs=12.5, ha="left", bold=True)
    # 아래 길: 인덱스
    label(ax, 0.3, 2.3, "인덱스", fs=12, ha="left", bold=True, color=RED)
    box(ax, 0.3, 0.55, 2.3, 1.2, fc=NOTE)
    label(ax, 1.45, 1.35, "손님 번호", fs=10.5)
    label(ax, 1.45, 0.9, "인덱스", fs=10.5)
    end = strip(ax, 3.2, 1.6, read_all=False, hot=MINJI)
    for k in MINJI:
        arrow(ax, (2.7, 1.15), (3.2 + k * 0.36 + 0.18, 1.55), color=RED, ms=11, lw=1.5)
    label(ax, 3.2 + (end - 3.2) / 2, 2.6, "민지 줄이 든 쪽만", fs=10.5, color=RED)
    label(ax, end + 0.4, 1.95, "103쪽", fs=12.5, ha="left", color=RED, bold=True)


# ── 그림 2: 단팥빵 주문은 빵 번호 인덱스로 가도 거의 다 읽는다 ───────────
def bread(ax):
    label(ax, 0.3, 3.55, "bread_id = 1  (단팥빵 50만 줄)", fs=12, ha="left", bold=True)
    label(ax, 12.6, 3.55, "읽는 쪽 수", fs=10.5, ha="right", color=INK)
    scale = 8.0 / 11_000
    # 다 훑기: 표 1만 쪽
    y = 2.15
    label(ax, 0.3, y + 0.32, "다 훑기", fs=11.5, ha="left", color=RED, bold=True)
    ax.add_patch(Rectangle((2.2, y), 10_000 * scale, 0.64, fc=PINK, ec=RED, lw=2.0))
    label(ax, 2.2 + 10_000 * scale + 0.25, y + 0.32, "1만", fs=12, ha="left", color=RED, bold=True)
    # 인덱스: 인덱스 1000쪽 + 표 거의 1만 쪽
    y = 0.95
    label(ax, 0.3, y + 0.32, "인덱스", fs=11.5, ha="left")
    ax.add_patch(Rectangle((2.2, y), 1_000 * scale, 0.64, fc=NOTE, ec=INK, lw=1.2))
    ax.add_patch(Rectangle((2.2 + 1_000 * scale, y), 10_000 * scale, 0.64, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, 2.2 + 500 * scale, y - 0.3, "인덱스", fs=9.5, color=INK)
    label(ax, 2.2 + 6_000 * scale, y + 0.32, "표", fs=10.5, color=INK)
    label(ax, 2.2 + 11_000 * scale + 0.25, y + 0.32, "1만 1천", fs=12, ha="left")


# ── 그림 4: 옵티마이저 안 ──────────────────────────────────────────
def optimizer(ax):
    cell(ax, 0.3, 3.0, 1.6, 0.9, "SQL", fs=12)
    arrow(ax, (2.0, 3.45), (2.9, 3.45), ms=14)
    box(ax, 3.0, 1.95, 5.6, 3.1, fc=PAPER)
    label(ax, 5.8, 4.65, "옵티마이저", fs=12.5, bold=True)
    cell(ax, 3.35, 3.35, 3.0, 0.75, "다 훑기", fs=11)
    label(ax, 6.65, 3.72, "1만 쪽", fs=11.5, ha="left")
    cell(ax, 3.35, 2.3, 3.0, 0.75, "인덱스", hot=True, fs=11)
    label(ax, 6.65, 2.67, "103쪽", fs=11.5, ha="left", color=RED, bold=True)
    # 아래 통계
    box(ax, 3.4, 0.2, 4.8, 1.0, fc=NOTE)
    label(ax, 5.8, 0.88, "통계", fs=11, bold=True)
    label(ax, 5.8, 0.45, "100만 줄 · 손님 번호 1만 가지", fs=10)
    arrow(ax, (5.8, 1.3), (5.8, 1.9), ms=12)
    # 오른쪽 실행 계획
    arrow(ax, (8.75, 2.67), (9.6, 2.67), color=RED, ms=14, lw=2.2)
    box(ax, 9.7, 2.1, 2.5, 1.15, fc=PINK, ec=RED, lw=2.0)
    label(ax, 10.95, 2.9, "실행 계획", fs=11, color=RED, bold=True)
    label(ax, 10.95, 2.42, "인덱스", fs=11, color=RED)
    arrow(ax, (12.3, 2.67), (13.1, 2.67), ms=14)
    label(ax, 13.2, 2.67, "실행", fs=12, ha="left")


# ── 그림 4b: 통계가 없을 때와 모은 뒤 ────────────────────────────────
def stats_side(ax, x, title, rows, chosen, hot):
    label(ax, x + 2.6, 4.6, title, fs=12, bold=True, color=RED if hot else "#222")
    for r, (name, n) in enumerate(rows):
        y = 3.2 - r * 1.25
        on = r == chosen
        red = on and hot
        box(ax, x + 0.6, y, 3.0, 0.85, fc=PINK if red else (NOTE if on else "white"),
            ec=RED if red else (INK if on else GREY), lw=2.0 if on else 1.2)
        label(ax, x + 2.1, y + 0.43, name, fs=11, color=RED if red else ("#222" if on else GREY), bold=on)
        label(ax, x + 3.85, y + 0.43, n, fs=11.5, ha="left", color=RED if red else ("#222" if on else GREY),
              bold=red)
        if on:
            arrow(ax, (x - 0.2, y + 0.43), (x + 0.5, y + 0.43), color=RED if hot else INK, ms=13)


def stats(ax):
    label(ax, 6.2, 5.45, "customer_id = 1 AND bread_id = 1", fs=11.5, color=INK)
    stats_side(ax, 0.3, "통계 없음", [("손님 번호 인덱스", "?"), ("빵 번호 인덱스", "?")], 1, False)
    ax.plot([6.0, 6.0], [1.6, 5.0], color=GREY, lw=1, ls=":")
    stats_side(ax, 6.6, "ANALYZE 뒤", [("손님 번호 인덱스", "100줄"), ("빵 번호 인덱스", "50만 줄")], 0, True)


# ── 그림 5: 어느 표부터 합칠까 ─────────────────────────────────────
def join_row(ax, y, title, steps, total, hot):
    c = RED if hot else "#222"
    label(ax, 0.3, y + 1.2, title, fs=12, ha="left", bold=True, color=c)
    x = 0.3
    for k, (name, n) in enumerate(steps):
        box(ax, x, y, 2.9, 0.85, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=1.8)
        label(ax, x + 1.45, y + 0.6, name, fs=11, color=c, bold=hot)
        label(ax, x + 1.45, y + 0.23, n, fs=10.5, color=c)
        if k < len(steps) - 1:
            arrow(ax, (x + 3.0, y + 0.43), (x + 3.55, y + 0.43), color=RED if hot else INK, ms=13)
        x += 3.65
    label(ax, x + 0.1, y + 0.43, total, fs=12.5, ha="left", color=c, bold=True)


def join_order(ax):
    label(ax, 11.4, 4.2, "읽는 줄 + 찾는 횟수", fs=10.5, ha="left", color=INK)
    join_row(ax, 3.0, "손님부터", [("customers", "1만 줄 훑기"), ("orders", "100줄"), ("breads", "100번")],
             "약 1만", True)
    join_row(ax, 0.4, "주문부터", [("orders", "100만 줄 훑기"), ("customers", "100만 번"), ("breads", "100번")],
             "약 200만", False)


# ── 그림 6: 이름 인덱스와 trim ─────────────────────────────────────
SORTED = ["민지", "서연", "손님10", "손님100", "⋮", "준호"]
BY_ID = ["민지", "준호", "서연", "손님4", "손님5", "⋮"]


def trim_side(ax):
    # 왼쪽: name = '민지' → 인덱스에서 곧장
    label(ax, 2.3, 6.2, "name = '민지'", fs=11.5)
    label(ax, 2.3, 5.55, "이름 인덱스 (가나다순)", fs=10, color=INK)
    for k, s in enumerate(SORTED):
        y = 4.6 - k * 0.72
        if s == "⋮":
            label(ax, 2.3, y + 0.3, s, fs=12, color=INK)
            continue
        cell(ax, 1.3, y, 2.0, 0.6, s, hot=(k == 0), dim=(k != 0), fs=10.5)
    arrow(ax, (0.3, 4.9), (1.2, 4.9), color=RED, ms=14, lw=2.2)
    label(ax, 2.3, 0.35, "1줄", fs=12.5, color=RED, bold=True)
    ax.plot([5.0, 5.0], [0.2, 6.5], color=GREY, lw=1, ls=":")
    # 오른쪽: trim(name) = '민지' → 줄마다 계산
    label(ax, 8.6, 6.2, "trim(name) = '민지'", fs=11.5)
    label(ax, 8.6, 5.55, "customers 표", fs=10, color=INK)
    for k, s in enumerate(BY_ID):
        y = 4.6 - k * 0.72
        if s == "⋮":
            label(ax, 7.0, y + 0.3, s, fs=12, color=INK)
            label(ax, 10.2, y + 0.3, "⋮", fs=12, color=INK)
            continue
        cell(ax, 6.0, y, 2.0, 0.6, s, fs=10.5)
        arrow(ax, (8.1, y + 0.3), (8.9, y + 0.3), color=RED, ms=11, lw=1.5)
        cell(ax, 9.0, y, 2.4, 0.6, "trim → " + s, hot=True, fs=10)
    label(ax, 8.6, 0.35, "1만 줄 모두", fs=12.5, color=RED, bold=True)


# ── 그림 7: 계산을 어디에 씌우나 ───────────────────────────────────
def fix(ax):
    for (x, w), s in zip([(0.3, 5.6), (6.0, 2.6), (8.7, 2.4)], ["WHERE", "고른 길", "읽는 줄"]):
        cell(ax, x, 2.6, w, 0.7, s, fc=LIGHT, fs=11)
    rows = [("trim(name)", " = '민지'", "SCAN", "1만 줄"),
            ("name = ", "trim(' 민지 ')", "SEARCH", "1줄")]
    for r, (a, b, path, n) in enumerate(rows):
        y = 1.75 - r * 0.85
        cell(ax, 0.3, y, 5.6, 0.75, "", fs=10.5)
        red_first = r == 0
        if red_first:
            label(ax, 0.6, y + 0.375, a, fs=11, ha="left", color=RED, bold=True)
            label(ax, 0.6 + 1.6, y + 0.375, b, fs=11, ha="left")
        else:
            label(ax, 0.6, y + 0.375, a, fs=11, ha="left")
            label(ax, 0.6 + 1.18, y + 0.375, b, fs=11, ha="left", color=RED, bold=True)
        cell(ax, 6.0, y, 2.6, 0.75, path, fs=11)
        cell(ax, 8.7, y, 2.4, 0.75, n, fs=11)


if __name__ == "__main__":
    make(two_paths, "db04-two-paths.svg", 14, 7.0, 0.3)
    make(bread, "db04-bread.svg", 13, 4.0, 0.3)
    make(optimizer, "db04-optimizer.svg", 14.2, 5.3)
    make(stats, "db04-stats.svg", 12.6, 5.8, 1.5)
    make(join_order, "db04-join-order.svg", 15.2, 4.6, 0.2)
    make(trim_side, "db04-trim.svg", 11.8, 6.6)
    make(fix, "db04-fix.svg", 11.3, 3.5, 0.7)

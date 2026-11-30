"""분산 시스템 3편 그림 만들기. 실행: python lab/fig_ds03.py  → docs/distributed/img/03/*.svg

예시는 갈래 공통 빵집: 손님 1~9를 장부 컴퓨터 여러 대에 나눠 담는다.
나머지 계산은 손님 번호 % 대수, 고리는 0~99 자리(손으로 셀 수 있게 정해 둔 자리)를 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 화살표는 주문이 가는 길이나 손님이 맡겨지는 쪽만 뜻한다.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Arc, Circle, Rectangle  # noqa: E402

OUT = outdir("03", "distributed")

CUSTOMERS = range(1, 10)
NAMES = {1: "민지", 2: "준호", 3: "서연"}
SPOT = {1: 62, 2: 15, 3: 41, 4: 88, 5: 33, 6: 71, 7: 5, 8: 46, 9: 57}   # 손님 고리 자리
LEDGER3 = {20: "장부1", 50: "장부2", 80: "장부3"}
LEDGER4 = {20: "장부1", 50: "장부2", 80: "장부3", 65: "장부4"}


def by_mod(c, n):
    return "장부%d" % (c % n + 1)


def by_ring(c, spots):
    p = SPOT[c]
    for step in range(1, 101):
        q = (p + step) % 100
        if q in spots:
            return spots[q]


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def who(c):
    return f"{c} {NAMES[c]}" if c in NAMES else str(c)


# ── 그림 1: 장부 한 대가 가득 찼어요 ─────────────────────────────
def full(ax):
    cell(ax, 0.3, 2.3, 2.8, 0.9, "주문 처리 102", fs=11.5)
    arrow(ax, (3.2, 2.75), (4.7, 2.75), ms=15)
    box(ax, 4.8, 0.6, 3.6, 3.6, fc=NOTE)
    label(ax, 6.6, 3.75, "주문 장부 103", fs=11.5, bold=True)
    # 디스크 막대: 가득
    ax.add_patch(Rectangle((5.3, 1.0), 2.6, 2.2, fc="white", ec=INK, lw=1.4))
    ax.add_patch(Rectangle((5.3, 1.0), 2.6, 2.2, fc=PINK, ec=RED, lw=2.2))
    label(ax, 6.6, 2.35, "디스크", fs=11, color=RED, bold=True)
    label(ax, 6.6, 1.65, "100%", fs=12, color=RED, bold=True)
    label(ax, 10.1, 2.75, "손님 수만 명", fs=11, color=INK)
    label(ax, 10.1, 2.15, "주문 수백만 줄", fs=11, color=INK)


# ── 그림 2: 나머지로 장부를 골라요 ───────────────────────────────
def modulo(ax):
    groups = [("장부1", "나머지 0", [3, 6, 9]), ("장부2", "나머지 1", [1, 4, 7]), ("장부3", "나머지 2", [2, 5, 8])]
    cell(ax, 4.3, 5.2, 3.4, 0.85, "주문 처리 102", fs=11.5)
    label(ax, 9.9, 5.62, "1 ÷ 3 나머지 1", fs=11.5, color=RED, bold=True)
    for k, (name, rem, cs) in enumerate(groups):
        x = 0.4 + k * 4.0
        hot = name == "장부2"
        box(ax, x, 0.5, 3.4, 2.9, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2.2 if hot else 1.8)
        label(ax, x + 1.7, 3.05, name, fs=12, color=RED if hot else "#222", bold=True)
        label(ax, x + 1.7, 2.55, rem, fs=10, color=INK)
        for j, c in enumerate(cs):
            cell(ax, x + 0.15 + j * 1.05, 1.0, 1.0, 0.8, who(c), hot=(c == 1), fs=10)
        if hot:
            arrow(ax, (6.0, 5.1), (x + 1.7, 3.55), color=RED, ms=17, lw=2.4)
        else:
            arrow(ax, (6.0, 5.1), (x + 1.7, 3.55), color=GREY, ms=13, lw=1.4)


# ── 그림 3: 4대로 늘리면 일곱 명이 옮겨요 ───────────────────────────
def remap(ax):
    x0 = 2.4
    w = 1.15
    label(ax, 0.3, 3.95, "손님", fs=11, ha="left", bold=True)
    label(ax, 0.3, 2.85, "3대", fs=11, ha="left", bold=True)
    label(ax, 0.3, 1.65, "4대", fs=11, ha="left", bold=True)
    for k, c in enumerate(CUSTOMERS):
        x = x0 + k * (w + 0.1)
        label(ax, x + w / 2, 3.95, str(c), fs=12, bold=True)
        a, b = by_mod(c, 3), by_mod(c, 4)
        cell(ax, x, 2.5, w, 0.7, a, fs=10)
        cell(ax, x, 1.3, w, 0.7, b, hot=a != b, fs=10)
    moved = sum(by_mod(c, 3) != by_mod(c, 4) for c in CUSTOMERS)
    label(ax, x0 + 4.5 * (w + 0.1), 0.65, f"옮김 {moved} / 9", fs=12.5, color=RED, bold=True)


# ── 고리 그리기 도구 ───────────────────────────────────────────
CX, CY, R = 5.0, 4.6, 3.0


def at(p, r=R):
    a = math.radians(90 - 3.6 * p)
    return CX + r * math.cos(a), CY + r * math.sin(a)


def ring(ax, spots, hot_c=(), hot_l=(), arcs=()):
    ax.add_patch(Circle((CX, CY), R, fill=False, ec=GREY, lw=2.2))
    x, y = at(0)
    ax.plot([x, x], [y - 0.25, y + 0.25], color=INK, lw=1.6)
    label(ax, x, y + 0.5, "0", fs=10, color=INK)
    # 도는 방향: 고리 안쪽의 작은 시계 방향 화살표
    ax.add_patch(Arc((CX, CY), 1.6, 1.6, theta1=-40, theta2=130, color=INK, lw=1.6))
    a = math.radians(-40)
    ex, ey = CX + 0.8 * math.cos(a), CY + 0.8 * math.sin(a)
    dx, dy = math.sin(a), -math.cos(a)          # 시계 방향으로 도는 쪽
    arrow(ax, (ex - 0.2 * dx, ey - 0.2 * dy), (ex + 0.05 * dx, ey + 0.05 * dy), ms=13, lw=1.6)
    label(ax, CX, CY - 1.15, "시계 방향", fs=10.5, color=INK)
    # 빨간 호: (시작 자리, 끝 자리)
    for a, b in arcs:
        t1, t2 = 90 - 3.6 * b, 90 - 3.6 * a
        ax.add_patch(Arc((CX, CY), 2 * R, 2 * R, theta1=t1, theta2=t2, color=RED, lw=5, zorder=2))
    for p, name in spots.items():
        x, y = at(p)
        hot = name in hot_l
        ax.add_patch(Rectangle((x - 0.16, y - 0.16), 0.32, 0.32, fc=RED if hot else INK, ec="none", zorder=4))
        lx, ly = at(p, R + 1.25)
        box(ax, lx - 0.75, ly - 0.3, 1.5, 0.6, fc=PINK if hot else "white", ec=RED if hot else INK,
            lw=2.0 if hot else 1.4)
        label(ax, lx, ly + 0.0, name, fs=10.5, color=RED if hot else "#222", bold=True)
        label(ax, lx, ly - 0.55, str(p), fs=9, color=RED if hot else INK)
    for c, p in SPOT.items():
        x, y = at(p)
        hot = c in hot_c
        ax.add_patch(Circle((x, y), 0.3, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2 if hot else 1.3,
                            zorder=5))
        label(ax, x, y, str(c), fs=10.5, color=RED if hot else "#222", bold=True, zorder=6)
        lx, ly = at(p, R - 0.75)
        label(ax, lx, ly, str(p), fs=8.5, color=RED if hot else INK)


def ring3(ax):
    ring(ax, LEDGER3, hot_c=(1,), hot_l=("장부3",), arcs=((62, 80),))


def ring4(ax):
    ring(ax, LEDGER4, hot_c=(1, 9), hot_l=("장부4",), arcs=((50, 65),))


# ── 그림 6: 옮기는 손님 수 비교 ───────────────────────────────────
def compare(ax):
    moved_mod = sum(by_mod(c, 3) != by_mod(c, 4) for c in CUSTOMERS)
    moved_ring = sum(by_ring(c, LEDGER3) != by_ring(c, LEDGER4) for c in CUSTOMERS)
    unit = 0.85
    for k, (name, n, hot) in enumerate([("나머지", moved_mod, False), ("고리", moved_ring, True)]):
        y = 2.2 - k * 1.3
        label(ax, 1.4, y + 0.35, name, fs=12, bold=True, ha="right")
        for j in range(9):
            on = j < n
            ax.add_patch(Rectangle((1.7 + j * unit, y), unit - 0.1, 0.7,
                                   fc=(PINK if hot else LIGHT) if on else "white",
                                   ec=(RED if hot else INK) if on else GREY, lw=2 if (on and hot) else 1.2))
        label(ax, 1.7 + 9 * unit + 0.3, y + 0.35, f"{n} / 9", fs=12, color=RED if hot else "#222", bold=True,
              ha="left")
    label(ax, 1.7 + 4.5 * unit, 3.4, "자리를 옮기는 손님", fs=11.5, color=INK)


# ── 그림 7: 한 손님에게 주문이 몰려요 ───────────────────────────────
def hot(ax):
    per = {c: 2 for c in CUSTOMERS}
    per[7] = 100
    load = {}
    for c in CUSTOMERS:
        k = by_ring(c, LEDGER4)
        load[k] = load.get(k, 0) + per[c]
    names = ["장부1", "장부2", "장부3", "장부4"]
    scale = 0.04
    for k, name in enumerate(names):
        x = 0.8 + k * 2.4
        v = load[name]
        on = name == "장부1"
        ax.add_patch(Rectangle((x, 0.9), 1.5, v * scale, fc=PINK if on else LIGHT, ec=RED if on else INK,
                               lw=2.2 if on else 1.2))
        label(ax, x + 0.75, 0.9 + v * scale + 0.3, str(v), fs=12, color=RED if on else "#222", bold=True)
        label(ax, x + 0.75, 0.45, name, fs=11, color=RED if on else "#222", bold=on)
    ax.plot([0.5, 10.0], [0.9, 0.9], color=INK, lw=1.2)
    label(ax, 3.0, 4.6, "7번 손님 100", fs=11, color=RED, ha="left")
    label(ax, 3.0, 4.1, "다른 손님 2씩", fs=11, color=INK, ha="left")
    label(ax, 3.0, 5.15, "하루 주문 수", fs=11.5, bold=True, ha="left")


if __name__ == "__main__":
    make(full, "ds03-full.svg", 11.6, 4.6, 0.3)
    make(modulo, "ds03-mod.svg", 12.3, 6.3, 0.2)
    make(remap, "ds03-remap.svg", 13.8, 4.4, 0.2)
    make(ring3, "ds03-ring.svg", 10.0, 9.5, -0.3)
    make(ring4, "ds03-ring-add.svg", 10.0, 9.5, -0.3)
    make(compare, "ds03-compare.svg", 11.0, 3.9, 0.6)
    make(hot, "ds03-hot.svg", 10.3, 5.6, 0.1)

"""데이터베이스 7편 그림 만들기. 실행: python lab/fig_db07.py  → docs/database/img/07/*.svg

예시는 5편에서 서연이 마지막 식빵을 주문하던 그때 준호도 주문하는 장면이다. 서연이 먼저 잡고 준호가 기다린다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 "누가 무엇을 기다리는지"만 뜻한다. 줄을 잡고 있는 것은 머리 없는 선으로 그린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("07", "database")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대. 빈 아래쪽이 남지 않게 y0 위만 남긴다."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.3, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def steps_table(ax, head, rows, widths, top, hot=(), h=0.72):
    """걸음 표. rows 의 칸이 (글, 빨강?) 이면 그 칸만 칠한다. hot 은 빨강으로 칠할 (줄, 칸) 모음."""
    xs = [0.3]
    for w in widths[:-1]:
        xs.append(xs[-1] + w + 0.1)
    for x, w, s in zip(xs, widths, head):
        cell(ax, x, top, w, h, s, fc=LIGHT, fs=11)
    for r, row in enumerate(rows):
        y = top - (r + 1) * (h + 0.1)
        for c, (x, w, s) in enumerate(zip(xs, widths, row)):
            if s == "":
                ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=GREY, lw=1.0))
            else:
                cell(ax, x, y, w, h, s, hot=(r, c) in hot, dim=s in ("기다림…",) and (r, c) not in hot, fs=11)


# ── 그림 1: 둘 다 1을 읽고 둘 다 팔아요 ─────────────────────────────
def race(ax):
    rows = [("1", "읽기 1", "", "1"),
            ("2", "", "읽기 1", "1"),
            ("3", "주문 · 0 쓰기", "", "0"),
            ("4", "COMMIT", "", "0"),
            ("5", "", "주문 · 0 쓰기", "0"),
            ("6", "", "COMMIT", "0")]
    steps_table(ax, ("걸음", "서연", "준호", "식빵 재고"), rows, (1.2, 3.2, 3.2, 2.2), 5.8,
                hot={(1, 2), (4, 2), (5, 2), (4, 3)})


# ── 그림 2: 표에 남은 모습 ──────────────────────────────────────────
def result(ax):
    label(ax, 0.3, 6.3, "breads", fs=12, ha="left", bold=True)
    for (x, w), s in zip([(0.3, 1.0), (1.4, 2.0), (3.5, 1.6), (5.2, 1.4)], ["id", "name", "price", "stock"]):
        cell(ax, x, 5.4, w, 0.65, s, fc=LIGHT, fs=10.5)
    for (x, w), s in zip([(0.3, 1.0), (1.4, 2.0), (3.5, 1.6), (5.2, 1.4)], ["2", "식빵", "4000", "0"]):
        cell(ax, x, 4.65, w, 0.65, s, fs=11)
    label(ax, 0.3, 3.6, "orders", fs=12, ha="left", bold=True)
    cols = [(0.3, 2.2), (2.6, 1.9), (4.6, 1.0)]
    for (x, w), s in zip(cols, ["customer_id", "bread_id", "qty"]):
        cell(ax, x, 2.7, w, 0.65, s, fc=LIGHT, fs=10.5)
    for r, (row, who) in enumerate([(("3", "2", "1"), "서연"), (("2", "2", "1"), "준호")]):
        y = 1.95 - r * 0.75
        for (x, w), s in zip(cols, row):
            cell(ax, x, y, w, 0.65, s, hot=True, fs=11)
        label(ax, 5.9, y + 0.33, who, fs=11, ha="left", color=RED, bold=True)
    box(ax, 8.6, 1.3, 3.1, 4.6, fc=PAPER)
    label(ax, 10.15, 5.25, "있던 식빵", fs=11, color=INK)
    label(ax, 10.15, 4.45, "1", fs=20, bold=True)
    label(ax, 10.15, 3.2, "팔린 식빵", fs=11, color=RED)
    label(ax, 10.15, 2.4, "2", fs=20, color=RED, bold=True)


# ── 줄 잠금 무대: breads 표 두 줄과 손님 ─────────────────────────────
ROW_Y = {1: 3.6, 2: 1.4}            # 단팥빵 줄, 식빵 줄의 아래쪽 y
ROW_X, ROW_W, ROW_H = 4.6, 3.4, 0.9


def bread_rows(ax, hot=(), dim=()):
    label(ax, ROW_X + ROW_W / 2, 5.25, "breads", fs=12, bold=True)
    for k, s in ((1, "1 단팥빵"), (2, "2 식빵")):
        cell(ax, ROW_X, ROW_Y[k], ROW_W, ROW_H, s, hot=k in hot, dim=k in dim, fs=12)


def person(ax, x, y, name, hot=False, dim=False):
    color = RED if hot else (GREY if dim else "#222")
    box(ax, x, y, 1.9, 0.8, fc=PINK if hot else (LIGHT if dim else "white"), ec=RED if hot else (GREY if dim else INK))
    label(ax, x + 0.95, y + 0.4, name, fs=12, color=color, bold=hot)


def hold(ax, who_xy, row, side, tag=None, color=INK):
    """잡고 있음: 머리 없는 굵은 선. side='L' 이면 줄 왼쪽 끝, 'R' 이면 오른쪽 끝으로."""
    x = ROW_X if side == "L" else ROW_X + ROW_W
    y = ROW_Y[row] + ROW_H / 2
    ax.plot([who_xy[0], x], [who_xy[1], y], color=color, lw=3.2, solid_capstyle="round")
    if tag:
        label(ax, (who_xy[0] + x) / 2, (who_xy[1] + y) / 2 + 0.3, tag, fs=10.5, color=color)


def wait(ax, who_xy, row, side, tag="기다림", color=RED, rad=0.0):
    x = ROW_X if side == "L" else ROW_X + ROW_W
    y = ROW_Y[row] + ROW_H / 2
    arrow(ax, who_xy, (x - 0.08 if side == "L" else x + 0.08, y), color=color, lw=2.4, ms=16, rad=rad)
    if tag:
        label(ax, (who_xy[0] + x) / 2, (who_xy[1] + y) / 2 - 0.35, tag, fs=10.5, color=color, bold=True)


# ── 그림 3: 고치는 줄만 잠가요 ──────────────────────────────────────
def rowlock(ax):
    bread_rows(ax, hot={2})
    person(ax, 0.3, 1.45, "서연")
    hold(ax, (2.2, 1.85), 2, "L", "잠금")
    person(ax, 10.1, 1.45, "준호", hot=True)
    wait(ax, (10.1, 1.85), 2, "R")
    person(ax, 0.3, 3.65, "민지")
    hold(ax, (2.2, 4.05), 1, "L", None, color=GREY)
    label(ax, 3.4, 4.35, "잠금", fs=10.5, color=INK)


# ── 그림 4: 잠금으로 기다리는 차례 ──────────────────────────────────
def waitsteps(ax):
    rows = [("1", "UPDATE · 잠금", "", "0"),
            ("2", "", "UPDATE · 기다림", "0"),
            ("3", "주문 · COMMIT", "", "0"),
            ("4", "", "0줄 바뀜", "0"),
            ("5", "", "ROLLBACK", "0")]
    steps_table(ax, ("걸음", "서연", "준호", "식빵 재고"), rows, (1.2, 3.3, 3.3, 2.2), 4.9,
                hot={(1, 2), (3, 2)})


# ── 그림 5: 서로가 잡은 줄을 기다려요 (교착) ─────────────────────────
def deadlock(ax):
    bread_rows(ax, hot={1, 2})
    person(ax, 0.3, 2.55, "준호")
    hold(ax, (2.2, 2.95), 2, "L", None)
    wait(ax, (2.2, 2.95), 1, "L", None)
    person(ax, 10.1, 2.55, "서연")
    hold(ax, (10.1, 2.95), 1, "R", None)
    wait(ax, (10.1, 2.95), 2, "R", None)
    label(ax, 3.0, 4.35, "기다림", fs=10.5, color=RED, bold=True)
    label(ax, 3.0, 1.55, "잡음", fs=10.5, color=INK)
    label(ax, 9.3, 1.55, "기다림", fs=10.5, color=RED, bold=True)
    label(ax, 9.3, 4.35, "잡음", fs=10.5, color=INK)


# ── 그림 6: 하나를 되돌려 풀어요 (앞 · 뒤) ───────────────────────────
def victim_side(ax, dx, after):
    def sx(x):
        return x + dx
    label(ax, sx(3.1), 5.3, "뒤" if after else "앞", fs=13, bold=True)
    for k, s in ((1, "1 단팥빵"), (2, "2 식빵")):
        cell(ax, sx(2.0), ROW_Y[k], 2.2, ROW_H, s, hot=not after, fs=11)
    box(ax, sx(0.0), 2.55, 1.3, 0.8, fc="white")
    label(ax, sx(0.65), 2.95, "준호", fs=11.5)
    if after:
        box(ax, sx(4.9), 2.55, 1.3, 0.8, fc=LIGHT, ec=GREY)
        label(ax, sx(5.55), 2.95, "서연", fs=11.5, color=GREY)
        cross(ax, sx(6.55), 2.95, r=0.25)
        label(ax, sx(5.55), 2.0, "되돌림", fs=10.5, color=RED, bold=True)
        for k in (1, 2):
            ax.plot([sx(1.3), sx(2.0)], [2.95, ROW_Y[k] + ROW_H / 2], color=INK, lw=3.2, solid_capstyle="round")
    else:
        box(ax, sx(4.9), 2.55, 1.3, 0.8, fc="white")
        label(ax, sx(5.55), 2.95, "서연", fs=11.5)
        ax.plot([sx(1.3), sx(2.0)], [2.95, ROW_Y[2] + ROW_H / 2], color=INK, lw=3.2, solid_capstyle="round")
        arrow(ax, (sx(1.3), 2.95), (sx(1.92), ROW_Y[1] + ROW_H / 2), color=RED, lw=2.2, ms=14)
        ax.plot([sx(4.9), sx(4.2)], [2.95, ROW_Y[1] + ROW_H / 2], color=INK, lw=3.2, solid_capstyle="round")
        arrow(ax, (sx(4.9), 2.95), (sx(4.28), ROW_Y[2] + ROW_H / 2), color=RED, lw=2.2, ms=14)


def victim(ax):
    victim_side(ax, 0.3, False)
    ax.plot([6.95, 6.95], [1.0, 5.6], color=GREY, lw=1, ls=":")
    victim_side(ax, 7.4, True)


# ── 그림 7: 같은 차례로 잡으면 원이 생기지 않아요 ────────────────────
def sameorder(ax):
    bread_rows(ax, hot={1}, dim={2})
    person(ax, 0.3, 3.65, "준호")
    hold(ax, (2.2, 4.05), 1, "L", "잡음")
    person(ax, 10.1, 3.65, "서연", hot=True)
    wait(ax, (10.1, 4.05), 1, "R")
    label(ax, ROW_X + ROW_W / 2, 0.75, "1번 먼저 · 2번 다음", fs=11.5, color=INK)


# ── 그림 8: 커밋 전 값을 읽으면 ─────────────────────────────────────
def dirty(ax):
    label(ax, 0.3, 5.0, "서연", fs=12, ha="left", bold=True)
    cell(ax, 1.6, 4.6, 2.6, 0.75, "재고 0 쓰기", fs=11)
    cell(ax, 4.4, 4.6, 2.2, 0.75, "커밋 전", dim=True, fs=11)
    cell(ax, 9.0, 4.6, 2.6, 0.75, "ROLLBACK", fs=11)
    label(ax, 0.3, 3.1, "준호가 읽은 값", fs=11.5, ha="left", bold=True)
    label(ax, 0.3, 2.1, "커밋 전 값도", fs=11, ha="left")
    cell(ax, 4.4, 1.75, 2.2, 0.7, "0", hot=True, fs=13)
    label(ax, 0.3, 1.0, "커밋된 값만", fs=11, ha="left")
    cell(ax, 4.4, 0.65, 2.2, 0.7, "1", fs=13)
    label(ax, 10.3, 3.1, "진짜 재고", fs=11.5, bold=True)
    cell(ax, 9.0, 1.75, 2.6, 0.7, "1", fs=13)
    ax.plot([7.6, 7.6], [0.5, 5.6], color=GREY, lw=1, ls=":")


# ── 그림 9: 격리 수준 네 칸 ─────────────────────────────────────────
LEVELS = ["READ UNCOMMITTED", "READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE"]


def levels(ax):
    label(ax, 0.3, 4.75, "격리 수준", fs=11.5, ha="left", bold=True)
    label(ax, 5.6, 4.75, "기다림 · 되돌림", fs=11.5, ha="left", bold=True)
    for k, s in enumerate(LEVELS):
        y = 0.4 + (3 - k) * 1.0
        cell(ax, 0.3, y, 4.8, 0.75, s, hot=k == 3, fs=11)
        for j in range(k + 1):
            cell(ax, 5.6 + j * 0.9, y, 0.8, 0.75, "", hot=k == 3, fs=10)
    label(ax, 9.6, 3.77, "적음", fs=11, ha="left", color=INK)
    label(ax, 9.6, 0.77, "많음", fs=11, ha="left", color=RED, bold=True)


if __name__ == "__main__":
    make(race, "db07-race.svg", 10.6, 6.6, 0.75)
    make(result, "db07-result.svg", 12, 6.8, 0.9)
    make(rowlock, "db07-rowlock.svg", 12.3, 5.6, 0.9)
    make(waitsteps, "db07-wait.svg", 10.7, 5.7, 0.4)
    make(deadlock, "db07-deadlock.svg", 12.3, 5.6, 0.9)
    make(victim, "db07-victim.svg", 14.5, 5.7, 1.0)
    make(sameorder, "db07-sameorder.svg", 12.3, 5.6, 0.4)
    make(dirty, "db07-dirty.svg", 12, 5.6, 0.3)
    make(levels, "db07-levels.svg", 10.8, 5.1, 0.2)

"""동시성 3편 그림 만들기. 실행: python lab/fig_cc03.py  → docs/concurrency/img/03/*.svg

예시는 주문 처리(102) 안의 일꾼 스레드 둘이 재고 락과 매출 락을 반대 순서로 잡는 장면이다.
일꾼 1은 서연에게 식빵을 팔고(재고 락 → 매출 락), 일꾼 2는 준호의 식빵을 환불한다(매출 락 → 재고 락).
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "누가 무엇을 기다리는지" 하나로만 쓴다. 락을 쥐고 있는 것은 머리 없는 굵은 선이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("03", "concurrency")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대. 빈 아래쪽이 남지 않게 y0 위만 남긴다."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def worker(ax, x, y, name, hot=False, off=False):
    """일꾼 한 명(운영체제 4편과 같은 모양). (x, y)는 몸통 아래 가운데."""
    ec = RED if hot else (GREY if off else INK)
    fc = PINK if hot else (LIGHT if off else "white")
    ax.add_patch(FancyBboxPatch((x - 0.32, y), 0.64, 0.5, boxstyle="round,pad=0.05", fc=fc, ec=ec, lw=1.6))
    ax.add_patch(Circle((x, y + 0.8), 0.22, fc=fc, ec=ec, lw=1.6))
    label(ax, x, y - 0.3, name, fs=10.5, color=RED if hot else (GREY if off else "#222"), bold=hot)


def padlock(ax, x, y, color=INK, fc="white", s=1.0):
    """자물쇠 표시. (x, y)는 몸통 아래 가운데."""
    ax.add_patch(Arc((x, y + 0.3 * s), 0.3 * s, 0.42 * s, theta1=0, theta2=180, color=color, lw=1.8))
    ax.add_patch(Rectangle((x - 0.21 * s, y), 0.42 * s, 0.32 * s, fc=fc, ec=color, lw=1.6))


def lock(ax, x, y, name, hot=False, dim=False, w=2.6, h=0.9):
    """락 하나: 자물쇠 표시 + 이름 칸. (x, y)는 칸 왼쪽 아래."""
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else NOTE)
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.2))
    padlock(ax, x + 0.45, y + h / 2 - 0.2, color=ec, fc="white")
    label(ax, x + 0.85, y + h / 2, name, fs=12, ha="left", color=RED if hot else (GREY if dim else "#222"), bold=hot)


def cross(ax, x, y, r=0.25, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


# ── 그림 1: 값 둘, 락 둘 ────────────────────────────────────────────
def two_locks(ax):
    ax.add_patch(Rectangle((0.3, 0.3), 11.4, 5.4, fc=PAPER, ec=INK, lw=1.8))
    label(ax, 0.5, 5.35, "102 주문 처리", fs=11.5, ha="left", bold=True)
    cell(ax, 1.2, 3.7, 3.6, 0.75, "식빵 재고  1", fs=12)
    cell(ax, 7.2, 3.7, 3.6, 0.75, "매출  10000", fs=12)
    lock(ax, 1.7, 2.5, "재고 락", hot=True)
    lock(ax, 7.7, 2.5, "매출 락", hot=True)
    ax.plot([3.0, 3.0], [3.4, 3.68], color=RED, lw=1.6)
    ax.plot([9.0, 9.0], [3.4, 3.68], color=RED, lw=1.6)
    for k in range(3):
        worker(ax, 3.0 + k * 3.0, 1.0, f"일꾼 {k + 1}")


# ── 그림 2: 두 일꾼이 락을 잡는 순서 ─────────────────────────────────
def orders(ax):
    label(ax, 5.2, 4.05, "먼저", fs=11, color=INK, bold=True)
    label(ax, 8.4, 4.05, "다음", fs=11, color=INK, bold=True)
    rows = [("일꾼 1", "식빵 팔기", ("재고 락", "매출 락"), False),
            ("일꾼 2", "식빵 환불", ("매출 락", "재고 락"), True)]
    for r, (who, job, order, hot) in enumerate(rows):
        y = 2.75 - r * 2.0
        worker(ax, 0.9, y + 0.05, who, hot=hot)
        label(ax, 1.8, y + 0.45, job, fs=11.5, ha="left", color=RED if hot else "#222", bold=hot)
        lock(ax, 3.9, y, order[0], hot=hot)
        lock(ax, 7.1, y, order[1], hot=hot)


# ── 걸음 표: 걸음, 일꾼 1, 일꾼 2, 재고 락, 매출 락 ──────────────────
TX = [0.3, 1.4, 5.5, 9.6, 11.8]
TW = [1.0, 4.0, 4.0, 2.1, 2.1]
HEAD = ["걸음", "일꾼 1", "일꾼 2", "재고 락", "매출 락"]


def steps_table(ax, rows, hot, top):
    """rows=[(걸음, 일꾼1, 일꾼2, 재고 락 주인, 매출 락 주인)]. hot={(줄, 칸)}."""
    for c in range(5):
        label(ax, TX[c] + TW[c] / 2, top + 0.4, HEAD[c], fs=11, color=INK, bold=True)
    for r, row in enumerate(rows):
        y = top - 0.2 - (r + 1) * 0.85 + 0.2
        for c in range(5):
            s = row[c]
            if s == "":
                ax.add_patch(Rectangle((TX[c], y), TW[c], 0.65, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, TX[c], y, TW[c], 0.65, s, hot=(r, c) in hot, dim=s == "없음", fs=11)


# ── 그림 3: 서로의 락을 기다려요 ────────────────────────────────────
def steps(ax):
    steps_table(ax, [("1", "재고 락 잡음", "", "일꾼 1", "없음"),
                     ("2", "", "매출 락 잡음", "일꾼 1", "일꾼 2"),
                     ("3", "매출 락 기다림", "", "일꾼 1", "일꾼 2"),
                     ("4", "", "재고 락 기다림", "일꾼 1", "일꾼 2"),
                     ("5", "계속 기다림", "계속 기다림", "일꾼 1", "일꾼 2")],
                {(2, 1), (3, 2), (4, 1), (4, 2)}, 5.0)


# ── 락 무대: 가운데 락 둘, 양옆 일꾼 ─────────────────────────────────
LOCK_Y = {"재고": 3.6, "매출": 1.4}     # 재고 락, 매출 락 칸의 아래쪽 y
LX, LW, LH = 4.6, 3.0, 0.9


def two_lock_rows(ax, hot=(), dim=()):
    for k in ("재고", "매출"):
        lock(ax, LX, LOCK_Y[k], f"{k} 락", hot=k in hot, dim=k in dim, w=LW, h=LH)


def hold(ax, who_xy, k, side, color=INK):
    """쥐고 있음: 머리 없는 굵은 선."""
    x = LX if side == "L" else LX + LW
    y = LOCK_Y[k] + LH / 2
    ax.plot([who_xy[0], x], [who_xy[1], y], color=color, lw=3.2, solid_capstyle="round")


def wait(ax, who_xy, k, side, color=RED):
    """기다림: 빨간 화살표."""
    x = LX if side == "L" else LX + LW
    y = LOCK_Y[k] + LH / 2
    arrow(ax, who_xy, (x - 0.08 if side == "L" else x + 0.08, y), color=color, lw=2.4, ms=16)


def cycle(ax):
    two_lock_rows(ax, hot={"재고", "매출"})
    worker(ax, 1.3, 2.4, "일꾼 1")
    hold(ax, (1.9, 2.9), "재고", "L")
    wait(ax, (1.9, 2.9), "매출", "L")
    worker(ax, 10.9, 2.4, "일꾼 2")
    hold(ax, (10.3, 2.9), "매출", "R")
    wait(ax, (10.3, 2.9), "재고", "R")
    label(ax, 3.2, 4.4, "쥠", fs=10.5, color=INK)
    label(ax, 3.2, 1.4, "기다림", fs=10.5, color=RED, bold=True)
    label(ax, 9.0, 4.4, "기다림", fs=10.5, color=RED, bold=True)
    label(ax, 9.0, 1.4, "쥠", fs=10.5, color=INK)


# ── 그림 5: 재고 락이 필요한 일꾼 3도 멈춰요 ─────────────────────────
def spread(ax):
    two_lock_rows(ax, dim=("매출",))
    worker(ax, 1.3, 2.4, "일꾼 1", off=True)
    hold(ax, (1.9, 2.9), "재고", "L", color=GREY)
    arrow(ax, (1.9, 2.9), (LX - 0.08, LOCK_Y["매출"] + LH / 2), color=GREY, lw=2.0, ms=14)
    worker(ax, 10.9, 2.4, "일꾼 2", off=True)
    hold(ax, (10.3, 2.9), "매출", "R", color=GREY)
    arrow(ax, (10.3, 2.9), (LX + LW + 0.08, LOCK_Y["재고"] + LH / 2), color=GREY, lw=2.0, ms=14)
    worker(ax, LX + LW / 2, 5.75, "일꾼 3", hot=True)
    arrow(ax, (LX + LW / 2, 5.2), (LX + LW / 2, LOCK_Y["재고"] + LH + 0.08), color=RED, lw=2.4, ms=16)
    label(ax, LX + LW / 2 + 0.7, 6.1, "단팥빵 1개", fs=10.5, ha="left", color=RED)
    label(ax, 13.0, 4.75, "기다리는 주문", fs=11, color=RED, bold=True)
    for k, s in enumerate(["식빵 1개", "단팥빵 2개", "단팥빵 1개"]):
        cell(ax, 12.0, 3.85 - k * 0.8, 2.0, 0.65, s, hot=True, fs=10.5)
    label(ax, 13.0, 1.6, "⋮", fs=13, color=RED)


# ── 그림 6: 데이터베이스와 프로그램 ──────────────────────────────────
def db_vs_prog(ax):
    cols = [(0.3, "데이터베이스", ["기다림 한 바퀴", "찾음", "하나 되돌림", "다시 움직임"], ()),
            (6.6, "102 주문 처리", ["기다림 한 바퀴", "아무도 안 봄", "계속 멈춤"], (1, 2))]
    for x, title, items, hot in cols:
        label(ax, x + 2.6, 5.35, title, fs=12.5, bold=True)
        for k, s in enumerate(items):
            y = 4.2 - k * 1.05
            label(ax, x + 0.25, y + 0.35, str(k + 1), fs=11, color=RED if k in hot else INK, bold=True)
            cell(ax, x + 0.6, y, 4.6, 0.7, s, hot=k in hot, fs=11.5)
    ax.plot([6.1, 6.1], [0.9, 5.7], color=GREY, lw=1, ls=":")


# ── 그림 7: 같은 순서로 잡아요 ───────────────────────────────────────
def same_order(ax):
    two_lock_rows(ax, hot={"재고"}, dim={"매출"})
    worker(ax, 1.3, 3.55, "일꾼 1")
    hold(ax, (1.9, 4.05), "재고", "L")
    label(ax, 3.2, 4.5, "쥠", fs=10.5, color=INK)
    worker(ax, 10.9, 3.55, "일꾼 2", hot=True)
    wait(ax, (10.3, 4.05), "재고", "R")
    label(ax, 9.0, 4.5, "기다림", fs=10.5, color=RED, bold=True)
    label(ax, LX + LW / 2, 0.75, "재고 락 먼저 · 매출 락 다음", fs=11.5, color=INK)


# ── 그림 8: 같은 순서일 때의 걸음 ────────────────────────────────────
def order_steps(ax):
    steps_table(ax, [("1", "재고 락 잡음", "", "일꾼 1", "없음"),
                     ("2", "", "재고 락 기다림", "일꾼 1", "없음"),
                     ("3", "매출 락 잡음", "", "일꾼 1", "일꾼 1"),
                     ("4", "고치고 둘 다 놓음", "", "없음", "없음"),
                     ("5", "", "재고 락 잡음", "일꾼 2", "없음"),
                     ("6", "", "매출 락 잡음 · 고침", "일꾼 2", "일꾼 2")],
                {(1, 2), (4, 2)}, 5.85)


# ── 그림 9: 기다림에 한도를 두면 ─────────────────────────────────────
def timeout(ax):
    steps_table(ax, [("1", "재고 락 잡음", "", "일꾼 1", "없음"),
                     ("2", "", "매출 락 잡음", "일꾼 1", "일꾼 2"),
                     ("3", "매출 락 기다림", "재고 락 0.3초 기다림", "일꾼 1", "일꾼 2"),
                     ("4", "", "못 잡음 · 매출 락 놓음", "일꾼 1", "없음"),
                     ("5", "매출 락 잡음 · 고치고 놓음", "", "없음", "없음"),
                     ("6", "", "다시 해서 고치고 놓음", "없음", "없음")],
                {(3, 2), (5, 2)}, 5.85)


if __name__ == "__main__":
    make(two_locks, "cc03-two-locks.svg", 12, 6.0, 0.0)
    make(orders, "cc03-orders.svg", 10.2, 4.5, 0.1)
    make(steps, "cc03-steps.svg", 14.2, 5.7, 0.6)
    make(cycle, "cc03-cycle.svg", 12.2, 5.0, 0.8)
    make(spread, "cc03-spread.svg", 14.3, 6.9, 0.8)
    make(db_vs_prog, "cc03-db-vs-prog.svg", 12, 5.8, 0.9)
    make(same_order, "cc03-same-order.svg", 12.2, 5.0, 0.4)
    make(order_steps, "cc03-order-steps.svg", 14.2, 6.6, 0.6)
    make(timeout, "cc03-timeout.svg", 14.2, 6.6, 0.6)

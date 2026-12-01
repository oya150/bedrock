"""동시성 5편 그림 만들기. 실행: python lab/fig_cc05.py  → docs/concurrency/img/05/*.svg

예시는 주문 처리(102) 안의 일꾼 스레드 셋과 같이 쓰는 칸 "오늘 주문 수", "식빵 재고", "매출"이다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
걸음 표(걸음, 일꾼 1, 일꾼 2, 칸 값)는 운영체제 4편 그림 7·8과 같은 꼴로 그린다.
화살표는 이 편에서 "다음에 하는 걸음" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("05", "concurrency")


def make(draw, name, y0, y1):
    """가로 0~12, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(7.2, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def worker(ax, x, y, name, hot=False, off=False):
    """일꾼 한 명. (x, y)는 몸통 아래 가운데."""
    ec = RED if hot else (GREY if off else INK)
    fc = PINK if hot else (LIGHT if off else "white")
    ax.add_patch(FancyBboxPatch((x - 0.32, y), 0.64, 0.5, boxstyle="round,pad=0.05", fc=fc, ec=ec, lw=1.6))
    ax.add_patch(Circle((x, y + 0.8), 0.22, fc=fc, ec=ec, lw=1.6))
    label(ax, x, y - 0.3, name, fs=10.5, color=RED if hot else (GREY if off else "#222"), bold=hot)


def proc(ax, x, y, w, h, title):
    ax.add_patch(Rectangle((x, y), w, h, fc=PAPER, ec=INK, lw=1.8))
    label(ax, x + 0.2, y + h - 0.3, title, fs=11.5, ha="left", bold=True)


def zz(ax, x, y, color):
    label(ax, x, y, "z z", fs=11, color=color, bold=True)


# ── 그림 1: 락을 잡으면 나머지는 잠들어요 ───────────────────────────
def lock_sleep(ax):
    proc(ax, 0.3, 0.3, 11.4, 4.6, "102 주문 처리")
    cell(ax, 4.0, 3.4, 4.0, 0.7, "오늘 주문 수  5", fs=11.5)
    worker(ax, 2.0, 1.5, "일꾼 1")
    cell(ax, 2.6, 1.6, 1.0, 0.5, "락", fs=10.5)
    ax.plot([2.3, 3.95], [2.6, 3.45], color=INK, lw=1.5)
    label(ax, 2.55, 3.25, "올리기", fs=10, color=INK)
    for x, n in [(7.0, 2), (9.6, 3)]:
        worker(ax, x, 1.5, f"일꾼 {n}", hot=True)
        zz(ax, x + 0.55, 2.65, RED)
        label(ax, x, 0.65, "잠듦", fs=10.5, color=RED, bold=True)


# ── 그림 2: 비교하고 바꾸기 한 번 ───────────────────────────────────
def cas_two(ax):
    rows = [("5", "5이면 6으로", "6", "바꿈", False),
            ("6", "5이면 6으로", "6", "그대로", True)]
    label(ax, 1.4, 4.35, "칸 앞", fs=11, color=INK, bold=True)
    label(ax, 5.1, 4.35, "명령 한 번", fs=11, color=INK, bold=True)
    label(ax, 8.8, 4.35, "칸 뒤", fs=11, color=INK, bold=True)
    for r, (a, cmd, b, res, hot) in enumerate(rows):
        y = 3.0 - r * 1.6
        cell(ax, 0.6, y, 1.6, 0.8, a, hot=hot, fs=13)
        arrow(ax, (2.35, y + 0.4), (3.05, y + 0.4), color=GREY, ms=12, lw=1.5)
        cell(ax, 3.2, y, 3.8, 0.8, cmd, fs=12)
        arrow(ax, (7.15, y + 0.4), (7.85, y + 0.4), color=GREY, ms=12, lw=1.5)
        cell(ax, 8.0, y, 1.6, 0.8, b, fs=13)
        label(ax, 10.6, y + 0.4, res, fs=12, color=RED if hot else INK, bold=True)


# ── 걸음 표 ─────────────────────────────────────────────────────────
def step_table(ax, head, xs, ws, steps, hot, ytop=5.25):
    """steps=[(칸, 칸, ...)]. hot={(줄, 칸)}. 빈 글자는 빈 칸."""
    for c, h in enumerate(head):
        label(ax, xs[c] + ws[c] / 2, ytop, h, fs=11, color=INK, bold=True)
    for r, row in enumerate(steps):
        y = ytop - 0.95 - r * 0.85
        for c, s in enumerate(row):
            if s == "":
                ax.add_patch(Rectangle((xs[c], y), ws[c], 0.65, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, xs[c], y, ws[c], 0.65, s, hot=(r, c) in hot, fs=10.5)


RX = [0.2, 1.3, 4.95, 8.6]  # 걸음, 일꾼 1, 일꾼 2, 오늘 주문 수
RW = [0.9, 3.5, 3.5, 3.1]


# ── 그림 3: 둘이 같이 5를 읽어도 7이 돼요 ───────────────────────────
def cas_race(ax):
    step_table(ax, ["걸음", "일꾼 1", "일꾼 2", "오늘 주문 수"], RX, RW,
               [("1", "읽기 5", "", "5"),
                ("2", "", "읽기 5", "5"),
                ("3", "5이면 6으로 · 바꿈", "", "6"),
                ("4", "", "5이면 6으로 · 실패", "6"),
                ("5", "", "읽기 6", "6"),
                ("6", "", "6이면 7로 · 바꿈", "7")],
               {(3, 2), (5, 3)})


# ── 그림 4: 다시 하기 고리 ──────────────────────────────────────────
def loop(ax):
    ys = 2.4
    cell(ax, 0.4, ys, 2.2, 0.8, "읽기", fs=12)
    cell(ax, 3.4, ys, 2.2, 0.8, "1 더하기", fs=12)
    cell(ax, 6.4, ys, 3.0, 0.8, "비교하고 바꾸기", fs=12)
    cell(ax, 10.1, ys, 1.6, 0.8, "끝", fs=12)
    arrow(ax, (2.65, ys + 0.4), (3.35, ys + 0.4), color=INK, ms=13, lw=1.6)
    arrow(ax, (5.65, ys + 0.4), (6.35, ys + 0.4), color=INK, ms=13, lw=1.6)
    arrow(ax, (9.45, ys + 0.4), (10.05, ys + 0.4), color=INK, ms=13, lw=1.6)
    label(ax, 9.75, ys + 0.95, "바꿈", fs=10.5, color=INK)
    # 실패하면 처음으로
    ax.plot([7.9, 7.9], [ys - 0.05, 1.1], color=RED, lw=1.9)
    ax.plot([7.9, 1.5], [1.1, 1.1], color=RED, lw=1.9)
    arrow(ax, (1.5, 1.1), (1.5, ys - 0.05), color=RED, ms=14, lw=1.9)
    label(ax, 4.7, 0.75, "실패 · 다시", fs=11, color=RED, bold=True)


# ── 그림 5: 락은 잠들고 비교하고 바꾸기는 다시 해요 ──────────────────
def side(ax):
    for x0, title in [(0.2, "락"), (6.2, "비교하고 바꾸기")]:
        proc(ax, x0, 0.3, 5.6, 4.4, title)
    # 왼쪽: 락
    worker(ax, 1.3, 2.4, "일꾼 1")
    label(ax, 1.3, 1.5, "올림", fs=10.5, color=INK)
    for x, n in [(3.0, 2), (4.6, 3)]:
        worker(ax, x, 2.4, f"일꾼 {n}", off=True)
        zz(ax, x + 0.5, 3.5, GREY)
        label(ax, x, 1.5, "잠듦", fs=10.5, color=GREY)
    # 오른쪽: 비교하고 바꾸기
    worker(ax, 7.3, 2.4, "일꾼 1")
    label(ax, 7.3, 1.5, "바꿈", fs=10.5, color=INK)
    for x, n in [(9.0, 2), (10.6, 3)]:
        worker(ax, x, 2.4, f"일꾼 {n}", hot=True)
        label(ax, x, 1.5, "다시", fs=10.5, color=RED, bold=True)
        arrow(ax, (x + 0.45, 3.55), (x - 0.45, 3.55), color=RED, ms=11, lw=1.5, rad=0.9)


# ── 그림 6: 함께 덤비는 일꾼이 늘면 시도가 늘어요 ────────────────────
def tries(ax):
    data = [("일꾼 1명", 1, 1), ("일꾼 2명", 2, 3), ("일꾼 3명", 3, 6)]
    label(ax, 3.0, 5.55, "올린 수", fs=11, color=INK, bold=True)
    label(ax, 8.6, 5.55, "시도 수", fs=11, color=INK, bold=True)
    for r, (name, up, tr) in enumerate(data):
        y = 4.4 - r * 1.5
        label(ax, 0.2, y + 0.35, name, fs=11, ha="left", bold=True)
        hot = r == 2
        for k in range(up):
            cell(ax, 2.0 + k * 0.7, y, 0.6, 0.7, "", fs=10)
        label(ax, 2.0 + up * 0.7 + 0.15, y + 0.35, str(up), fs=11.5, ha="left", color=INK)
        for k in range(tr):
            cell(ax, 6.0 + k * 0.7, y, 0.6, 0.7, "", hot=k >= up, fs=10)
        label(ax, 6.0 + tr * 0.7 + 0.15, y + 0.35, str(tr), fs=11.5, ha="left", color=RED if hot else INK, bold=hot)


# ── 그림 7: 식빵 재고도 비교하고 바꾸기로 ───────────────────────────
def stock(ax):
    xs = [0.2, 1.3, 4.95, 8.6]
    step_table(ax, ["걸음", "일꾼 1 · 민지", "일꾼 2 · 서연", "식빵 재고"], xs, RW,
               [("1", "읽기 1", "", "1"),
                ("2", "", "읽기 1", "1"),
                ("3", "1이면 0으로 · 바꿈", "", "0"),
                ("4", "", "1이면 0으로 · 실패", "0"),
                ("5", "", "읽기 0 · 다 팔림", "0")],
               {(3, 2), (4, 2)})


# ── 그림 8: 두 칸을 따로 바꾸면 사이가 보여요 ─────────────────────────
def two_values(ax):
    xs = [0.2, 1.2, 5.6, 8.2, 10.1]
    ws = [0.8, 4.2, 2.4, 1.7, 1.7]
    step_table(ax, ["걸음", "일꾼 1", "일꾼 2", "식빵 재고", "매출"], xs, ws,
               [("처음", "", "", "1", "10000"),
                ("1", "재고 1이면 0으로", "", "0", "10000"),
                ("2", "", "둘 다 읽기", "0", "10000"),
                ("3", "매출 10000이면 14000으로", "", "0", "14000")],
               {(2, 2), (2, 3), (2, 4)})


# ── 그림 9: 어느 쪽을 꺼낼까 ────────────────────────────────────────
def choose(ax):
    xs = [0.2, 3.6, 7.8]
    ws = [3.2, 4.0, 4.0]
    head = ["", "락", "비교하고 바꾸기"]
    rows = [("못 들어간 쪽", "잠듦", "다시 함"),
            ("고치는 값", "여러 값 함께", "값 하나"),
            ("다툼이 심하면", "기다리는 일꾼이 늘어남", "다시 하기가 늘어남")]
    for c in range(3):
        label(ax, xs[c] + ws[c] / 2, 3.95, head[c], fs=11.5, color=INK, bold=True)
    for r, row in enumerate(rows):
        y = 2.9 - r * 0.95
        label(ax, xs[0] + 0.1, y + 0.37, row[0], fs=11, ha="left", bold=True)
        for c in (1, 2):
            cell(ax, xs[c], y, ws[c], 0.75, row[c], hot=(r == 1), fs=11)


if __name__ == "__main__":
    make(lock_sleep, "cc05-lock-sleep.svg", 0.1, 5.1)
    make(cas_two, "cc05-cas.svg", 1.1, 4.7)
    make(cas_race, "cc05-cas-race.svg", -0.2, 5.6)
    make(loop, "cc05-loop.svg", 0.4, 3.6)
    make(side, "cc05-side.svg", 0.1, 4.9)
    make(tries, "cc05-tries.svg", 1.0, 5.9)
    make(stock, "cc05-stock.svg", 0.6, 5.6)
    make(two_values, "cc05-two.svg", 1.5, 5.6)
    make(choose, "cc05-choose.svg", 0.7, 4.3)

"""동시성 1편 그림 만들기. 실행: python lab/fig_cc01.py  → docs/concurrency/img/01/*.svg

예시는 운영체제 4편과 같은 주문 처리(102) 안의 일꾼 스레드와 같이 쓰는 칸(오늘 주문 수, 식빵 재고)이다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "값이 옮겨 가는 길" 하나로만 쓴다.
걸음 표(걸음, 일꾼 1, 일꾼 2, 칸 값)는 운영체제 4편 그림 7·8과 같은 꼴이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("01", "concurrency")


def make(draw, name, y0, y1):
    """가로 0~12, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(7.2, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# ── 그림 1: 일꾼 하나가 1 올리는 세 걸음 ───────────────────────────
def steps(ax):
    names = ["읽기", "더하기", "쓰기"]
    shared = ["5", "5", "6"]
    hand = ["5", "6", "6"]
    for k in range(3):
        x = 0.3 + k * 4.0
        label(ax, x + 1.7, 4.55, f"{k + 1}  {names[k]}", fs=12, bold=True, color="#222")
        ax.add_patch(Rectangle((x, -0.1), 3.4, 4.2, fc=PAPER, ec=INK, lw=1.2))
        label(ax, x + 1.7, 3.7, "오늘 주문 수", fs=10, color=INK)
        cell(ax, x + 0.95, 2.75, 1.5, 0.65, shared[k], hot=k == 2, fs=12)
        label(ax, x + 1.7, 0.25, "일꾼 1 손", fs=10, color=INK)
        cell(ax, x + 0.95, 0.6, 1.5, 0.65, hand[k], hot=k == 1, fs=12)
        if k == 0:
            arrow(ax, (x + 1.7, 2.7), (x + 1.7, 1.3), color=RED, ms=12, lw=1.6)
        if k == 2:
            arrow(ax, (x + 1.7, 1.3), (x + 1.7, 2.7), color=RED, ms=12, lw=1.6)
        if k == 0:
            cell(ax, x + 0.95, 0.6, 1.5, 0.65, hand[k], hot=True, fs=12)


# ── 걸음 표: 걸음, 일꾼 1, 일꾼 2, 칸 값 ───────────────────────────
RX = [0.3, 1.5, 4.6, 7.7]
RW = [1.0, 2.9, 2.9, 3.2]


def step_table(ax, head, rows, hot, top):
    """rows=[(걸음, 일꾼1, 일꾼2, 칸 값)]. hot={(줄, 칸)}. top=첫 줄 아래 y."""
    for c in range(4):
        label(ax, RX[c] + RW[c] / 2, top + 0.95, head[c], fs=11, color=INK, bold=True)
    for r, row in enumerate(rows):
        y = top - r * 0.85
        for c in range(4):
            s = row[c]
            if s == "":
                ax.add_patch(Rectangle((RX[c], y), RW[c], 0.65, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, RX[c], y, RW[c], 0.65, s, hot=(r, c) in hot, fs=11)


# ── 그림 2: 걸음이 겹치면 6 (더하기·쓰기는 한 칸) ────────────────────────────────────
def race(ax):
    step_table(ax, ["걸음", "일꾼 1", "일꾼 2", "오늘 주문 수"],
               [("1", "읽기 5", "", "5"),
                ("2", "", "읽기 5", "5"),
                ("3", "6 쓰기", "", "6"),
                ("4", "", "6 쓰기", "6")], {(1, 2), (3, 3)}, 3.2)


# ── 그림 3: 걸음 사이의 틈 ─────────────────────────────────────────
def gaps(ax):
    label(ax, 0.3, 3.1, "일꾼 1", fs=11.5, ha="left", bold=True)
    xs = [1.8, 5.4, 9.0]
    for k, s in enumerate(["읽기", "더하기", "쓰기"]):
        cell(ax, xs[k], 2.75, 2.4, 0.7, s, fs=11.5)
    for gx in [4.2, 7.8]:
        ax.add_patch(Rectangle((gx + 0.08, 2.75), 1.04, 0.7, fc=PINK, ec=RED, lw=1.6, ls="--"))
        label(ax, gx + 0.6, 3.75, "틈", fs=11, color=RED, bold=True)
    label(ax, 0.3, 1.0, "일꾼 2", fs=11.5, ha="left", bold=True)
    cell(ax, 3.7, 0.65, 2.0, 0.7, "읽기", hot=True, fs=11.5)
    arrow(ax, (4.7, 1.45), (4.75, 2.65), color=RED, ms=12, lw=1.6)
    label(ax, 6.0, 1.0, "5", fs=12, color=RED, bold=True, ha="left")


# ── 그림 4: 코드 안의 임계 구역 ────────────────────────────────────
def code_box(ax, lines, inside, top, title):
    label(ax, 0.3, top + 0.95, title, fs=11.5, ha="left", bold=True)
    for k, (s, tag) in enumerate(lines):
        y = top - k * 0.75
        on = k in inside
        cell(ax, 0.5, y, 5.6, 0.6, "", fc=PINK if on else "white", fs=10)
        label(ax, 0.7, y + 0.3, s, fs=10.5, ha="left", color=RED if on else "#222")
        label(ax, 6.5, y + 0.3, tag, fs=10.5, ha="left", color=RED if on else INK)
    lo, hi = min(inside), max(inside)
    y_top = top - lo * 0.75 + 0.7
    y_bot = top - hi * 0.75 - 0.1
    ax.add_patch(Rectangle((0.35, y_bot), 5.9, y_top - y_bot, fill=False, ec=RED, lw=2.4))
    label(ax, 9.0, (y_top + y_bot) / 2 - 0.4, "임계 구역", fs=12, color=RED, bold=True, ha="left")


def section(ax):
    code_box(ax, [("값 = 값_매기기(주문)", "맡은 주문"),
                  ("장부에_적기(주문)", "기다림"),
                  ("읽은 = 오늘_주문_수", "같이 쓰는 칸"),
                  ("오늘_주문_수 = 읽은 + 1", "같이 쓰는 칸"),
                  ("답하기(주문)", "맡은 주문")], {2, 3}, 3.6, "주문 처리")


# ── 그림 5: 덩어리로 하면 어느 차례든 7 ─────────────────────────────
def atomic(ax):
    rows = [("일꾼 1 먼저", ["1", "1", "1", "2", "2", "2"], "7", False),
            ("일꾼 2 먼저", ["2", "2", "2", "1", "1", "1"], "7", False),
            ("섞임", ["1", "2", "1", "2", "1", "2"], "6", True)]
    for i, (name, seq, res, bad) in enumerate(rows):
        y = 3.4 - i * 1.25
        label(ax, 0.3, y + 0.35, name, fs=11, ha="left", color=RED if bad else "#222", bold=True)
        x0 = 2.6
        for j, w in enumerate(seq):
            x = x0 + j * 0.95
            cell(ax, x, y, 0.85, 0.7, w, hot=bad, fs=11, fc=None if bad else (NOTE if w == "1" else LIGHT))
        if not bad:
            ax.add_patch(Rectangle((x0 - 0.06, y - 0.06), 2.82, 0.82, fill=False, ec=INK, lw=1.8))
            ax.add_patch(Rectangle((x0 + 2.79, y - 0.06), 2.82, 0.82, fill=False, ec=INK, lw=1.8))
        arrow(ax, (8.5, y + 0.35), (9.4, y + 0.35), color=GREY, ms=11, lw=1.4)
        cell(ax, 9.6, y, 1.1, 0.7, res, hot=bad, fs=12)
    label(ax, 5.45, 4.55, "걸음 차례", fs=11, color=INK, bold=True)
    label(ax, 10.15, 4.55, "결과", fs=11, color=INK, bold=True)


# ── 그림 6: 마지막 식빵을 두 번 팔아요 ───────────────────────────────
def bread_race(ax):
    step_table(ax, ["걸음", "일꾼 1 · 민지", "일꾼 2 · 서연", "식빵 재고"],
               [("1", "보기 1", "", "1"),
                ("2", "", "보기 1", "1"),
                ("3", "빼기 · 팔기", "", "0"),
                ("4", "", "빼기 · 팔기", "-1")], {(1, 2), (3, 2), (3, 3)}, 3.2)


# ── 그림 7: 보고 빼기의 임계 구역 ────────────────────────────────────
def bread_section(ax):
    code_box(ax, [("if 식빵_재고 >= 1:", "보기"),
                  ("    식빵_재고 -= 1", "빼기"),
                  ("    판매.append(손님)", "팔기"),
                  ("답하기(손님)", "맡은 주문")], {0, 1, 2}, 2.85, "식빵 팔기")


# ── 그림 8: 틈이 좁으면 거의 비껴가요 ───────────────────────────────
def window(ax):
    def lane(y, gap_w, hit, name):
        label(ax, 0.3, y + 0.95, name, fs=11.5, ha="left", bold=True)
        label(ax, 0.3, y + 0.3, "일꾼 1", fs=10.5, ha="left", color=INK)
        cell(ax, 1.8, y, 1.6, 0.6, "읽기", fs=10.5)
        ax.add_patch(Rectangle((3.4, y), gap_w, 0.6, fc=PINK, ec=RED, lw=1.6, ls="--"))
        cell(ax, 3.4 + gap_w, y, 1.6, 0.6, "쓰기", fs=10.5)
        ly = y - 0.85
        label(ax, 0.3, ly + 0.2, "일꾼 2", fs=10.5, ha="left", color=INK)
        ax.plot([1.8, 11.0], [ly + 0.2, ly + 0.2], color=GREY, lw=1.0)
        ax.plot([5.6, 5.6], [ly, ly + 0.4], color=RED if hit else INK, lw=2.6)
        label(ax, 6.0, ly + 0.2, "읽기", fs=10.5, ha="left", color=RED if hit else INK)
        label(ax, 11.6, y + 0.3, "6" if hit else "7", fs=13, color=RED if hit else "#222", bold=True, ha="right")
    lane(3.3, 0.18, False, "틈 좁음")
    lane(0.9, 3.0, True, "틈 넓힘")


if __name__ == "__main__":
    make(steps, "cc01-steps.svg", -0.3, 4.9)
    make(race, "cc01-race.svg", 0.4, 4.4)
    make(gaps, "cc01-gaps.svg", 0.4, 4.1)
    make(section, "cc01-section.svg", 0.4, 4.8)
    make(atomic, "cc01-atomic.svg", 0.7, 4.9)
    make(bread_race, "cc01-bread-race.svg", 0.4, 4.4)
    make(bread_section, "cc01-bread-section.svg", 0.4, 4.1)
    make(window, "cc01-window.svg", -0.2, 4.6)

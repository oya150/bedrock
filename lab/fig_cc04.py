"""동시성 4편 그림 만들기. 실행: python lab/fig_cc04.py  → docs/concurrency/img/04/*.svg

예시는 주문 처리(102) 안의 받는 스레드 하나와 일꾼 스레드 셋, 그 사이의 주문 큐를 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "주문이 옮겨 가는 길" 하나로만 쓴다.
걸음 표(걸음, 스레드들, 값)는 운영체제 4편 그림 7·8과 같은 꼴이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("04", "concurrency")


def make(draw, name, y0, y1):
    """가로 0~12, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(7.2, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def worker(ax, x, y, name, hot=False, off=False, fs=10.5):
    """스레드 한 명. (x, y)는 몸통 아래 가운데."""
    ec = RED if hot else (GREY if off else INK)
    fc = PINK if hot else (LIGHT if off else "white")
    ax.add_patch(FancyBboxPatch((x - 0.32, y), 0.64, 0.5, boxstyle="round,pad=0.05", fc=fc, ec=ec, lw=1.6))
    ax.add_patch(Circle((x, y + 0.8), 0.22, fc=fc, ec=ec, lw=1.6))
    label(ax, x, y - 0.3, name, fs=fs, color=RED if hot else (GREY if off else "#222"), bold=hot)


def proc(ax, x, y, w, h, title):
    ax.add_patch(Rectangle((x, y), w, h, fc=PAPER, ec=INK, lw=1.8))
    label(ax, x + 0.2, y + h - 0.3, title, fs=11.5, ha="left", bold=True)


def table(ax, heads, xs, ws, rows, hot, top=5.25, rh=0.85, fs=10.5):
    """걸음 표. rows=[(칸...)], hot={(줄, 칸)}. 빈 글자는 흰 칸."""
    for c, h in enumerate(heads):
        label(ax, xs[c] + ws[c] / 2, top, h, fs=11, color=INK, bold=True)
    for r, row in enumerate(rows):
        y = top - 0.95 - r * rh
        for c, s in enumerate(row):
            if s == "":
                ax.add_patch(Rectangle((xs[c], y), ws[c], rh - 0.2, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, xs[c], y, ws[c], rh - 0.2, s, hot=(r, c) in hot, fs=fs)


# ── 그림 1: 받는 스레드가 넣고 일꾼이 꺼내요 ────────────────────────
def handoff(ax):
    cell(ax, 0.1, 2.55, 1.3, 0.7, "101", fs=11)
    label(ax, 0.75, 2.05, "주문 화면", fs=10)
    arrow(ax, (1.5, 2.9), (2.25, 2.9), color=GREY, ms=12, lw=1.5)
    proc(ax, 2.3, -0.2, 9.6, 5.1, "102 주문 처리")
    worker(ax, 3.3, 2.5, "받는 스레드")
    arrow(ax, (3.85, 2.9), (4.55, 2.9), color=RED, ms=13, lw=1.8)
    label(ax, 4.2, 3.25, "넣기", fs=10, color=RED)
    ax.add_patch(Rectangle((4.6, 2.45), 3.4, 0.9, fc=PINK, ec=RED, lw=2.0))
    label(ax, 6.3, 3.75, "주문 큐", fs=11, color=RED, bold=True)
    for k, s in enumerate(["식빵 1개", "단팥빵 1개"]):
        cell(ax, 4.75 + k * 1.6, 2.6, 1.5, 0.6, s, fs=9.5)
    label(ax, 4.85, 2.15, "끝", fs=9.5, color=INK)
    label(ax, 7.75, 2.15, "앞", fs=9.5, color=INK)
    for k in range(3):
        y = 3.6 - k * 1.6
        arrow(ax, (8.1, 2.9), (9.55, y + 0.3), color=RED, ms=12, lw=1.5)
        worker(ax, 10.3, y, f"일꾼 {k + 1}")
    label(ax, 8.8, 3.75, "꺼내기", fs=10, color=RED)


# ── 그림 2: 보고 꺼내기 두 걸음이 겹쳐요 ─────────────────────────────
PX = [0.3, 1.5, 5.0, 8.5]
PW = [1.0, 3.3, 3.3, 3.2]


def peek_race(ax):
    table(ax, ["걸음", "일꾼 1", "일꾼 2", "큐의 주문"], PX, PW,
          [("1", "1개 봄", "", "1"),
           ("2", "", "1개 봄", "1"),
           ("3", "꺼냄", "", "0"),
           ("4", "", "꺼낼 게 없음", "0")],
          {(1, 2), (3, 2)})


# ── 그림 3: 쉬지 않고 들여다보기와 0.1초씩 자며 들여다보기 ─────────────
def busy(ax):
    x0, x1, xa = 2.6, 11.6, 9.0  # 줄 시작, 줄 끝, 주문 도착
    for y, name in [(3.4, "쉬지 않고"), (1.4, "0.1초씩 자며")]:
        label(ax, 0.2, y + 0.3, name, fs=11, ha="left", bold=True)
        label(ax, 0.2, y - 0.2, "코어 1", fs=9.5, ha="left", color=INK)
    # 위: 확인이 코어를 꽉 채워요
    n = 16
    w = (xa - x0) / n
    for k in range(n):
        ax.add_patch(Rectangle((x0 + k * w, 3.1), w - 0.05, 0.6, fc=PINK, ec=RED, lw=1.0))
    label(ax, (x0 + xa) / 2, 3.95, "확인 확인 확인 ⋯", fs=10, color=RED, bold=True)
    cell(ax, xa + 0.05, 3.1, 1.4, 0.6, "처리", fs=10.5)
    # 아래: 가끔 확인하고 늦게 알아차려요
    for k in range(4):
        x = x0 + k * 1.9
        cell(ax, x, 1.1, 0.35, 0.6, "", fs=9)
        if k < 3:
            ax.plot([x + 0.4, x + 1.85], [1.4, 1.4], color=GREY, lw=1.2, ls="--")
    label(ax, x0 + 1.1, 1.95, "잠", fs=10, color=INK)
    xc = x0 + 4 * 1.9  # 도착 다음 확인
    ax.add_patch(Rectangle((xa, 1.1), xc - xa, 0.6, fc="white", ec=RED, lw=1.6, ls="--"))
    label(ax, (xa + xc) / 2, 0.75, "늦음", fs=10, color=RED, bold=True)
    cell(ax, xc, 1.1, 0.35, 0.6, "", fs=9)
    cell(ax, xc + 0.4, 1.1, 1.4, 0.6, "처리", fs=10.5)
    # 주문 도착 선
    ax.plot([xa, xa], [0.6, 4.4], color=INK, lw=1.2, ls=":")
    label(ax, xa, 4.65, "주문 도착", fs=10, color="#222")


# ── 그림 4: 조건 변수로 잠들고 깨기 ──────────────────────────────────
WX = [0.3, 1.4, 4.4, 7.4, 10.0]
WW = [0.9, 2.8, 2.8, 2.4, 1.7]


def wait_steps(ax):
    table(ax, ["걸음", "일꾼 1", "받는 스레드", "락 쥔 쪽", "큐"], WX, WW,
          [("1", "비었음", "", "일꾼 1", "0"),
           ("2", "잠", "", "없음", "0"),
           ("3", "잠", "넣기", "받는 스레드", "1"),
           ("4", "잠", "깨우기", "받는 스레드", "1"),
           ("5", "깨서 꺼냄", "", "일꾼 1", "0")],
          {(1, 1), (1, 3), (3, 2), (4, 1)}, top=5.6, fs=10)


# ── 그림 5: 깨어 보니 다른 일꾼이 가져갔어요 ─────────────────────────
RX = [0.3, 1.4, 4.4, 7.4, 10.0]
RW = [0.9, 2.8, 2.8, 2.4, 1.7]


def recheck(ax):
    table(ax, ["걸음", "일꾼 1", "일꾼 2", "받는 스레드", "큐"], RX, RW,
          [("1", "잠", "처리 중", "", "0"),
           ("2", "잠", "처리 끝", "넣기·깨우기", "1"),
           ("3", "깨서 락 기다림", "꺼냄", "", "0"),
           ("4", "비었음", "", "", "0"),
           ("5", "다시 잠", "", "", "0")],
          {(2, 2), (3, 1)}, top=5.6, fs=10)


# ── 그림 6: queue.Queue 속 ─────────────────────────────────────────
def queue_inside(ax):
    worker(ax, 0.9, 1.9, "받는 스레드")
    worker(ax, 11.1, 1.9, "일꾼")
    ax.add_patch(Rectangle((2.6, 0.5), 6.8, 4.0, fc=PAPER, ec=INK, lw=1.8))
    label(ax, 2.8, 4.15, "queue.Queue", fs=11.5, ha="left", bold=True)
    cell(ax, 2.95, 2.75, 1.4, 0.6, "락", fs=10.5)
    cell(ax, 4.55, 2.75, 2.2, 0.6, "비지 않음", fs=10.5)
    cell(ax, 6.95, 2.75, 2.2, 0.6, "꽉 차지 않음", fs=10.5)
    label(ax, 6.85, 3.6, "조건 변수", fs=10, color=INK)
    ax.plot([4.55, 9.15], [3.4, 3.4], color=GREY, lw=1.0)
    label(ax, 5.45, 2.1, "주문 목록", fs=10, color=INK)
    for k, s in enumerate(["식빵 1개", "단팥빵 1개"]):
        cell(ax, 3.7 + k * 1.75, 1.15, 1.6, 0.6, s, fs=9.5)
    # 문 두 개
    cell(ax, 2.2, 1.95, 0.8, 0.6, "put", hot=True, fs=10.5)
    cell(ax, 9.0, 1.95, 0.8, 0.6, "get", hot=True, fs=10.5)
    arrow(ax, (1.35, 2.25), (2.15, 2.25), color=RED, ms=12, lw=1.6)
    arrow(ax, (9.85, 2.25), (10.65, 2.25), color=RED, ms=12, lw=1.6)


# ── 그림 7: 한도가 없을 때와 있을 때 ────────────────────────────────
def bounded(ax):
    for y, name in [(3.6, "한도 없음"), (1.0, "한도 2")]:
        label(ax, 0.2, y + 1.15, name, fs=11, ha="left", bold=True)
    # 위: 큐가 끝없이 길어져요
    worker(ax, 0.8, 3.4, "받는 스레드", fs=9.5)
    arrow(ax, (1.3, 3.75), (1.75, 3.75), color=GREY, ms=11, lw=1.4)
    for k in range(7):
        cell(ax, 1.8 + k * 1.0, 3.45, 0.9, 0.6, "주문", hot=True, fs=9.5)
    label(ax, 9.0, 3.75, "⋯", fs=16, color=RED, bold=True)
    arrow(ax, (9.5, 3.75), (10.35, 3.75), color=GREY, ms=11, lw=1.4)
    worker(ax, 11.0, 3.4, "일꾼 1", fs=9.5)
    # 아래: 꽉 차면 넣는 쪽이 기다려요
    worker(ax, 0.8, 0.8, "받는 스레드", hot=True, fs=9.5)
    label(ax, 0.8, 0.05, "기다림", fs=10, color=RED, bold=True)
    ax.plot([1.3, 1.75], [1.15, 1.15], color=RED, lw=1.4, ls="--")
    ax.add_patch(Rectangle((1.8, 0.75), 2.0, 0.8, fc="white", ec=INK, lw=1.6))
    for k in range(2):
        cell(ax, 1.85 + k * 1.0, 0.85, 0.9, 0.6, "주문", fs=9.5)
    label(ax, 2.8, 1.85, "꽉 참", fs=10, color=INK)
    arrow(ax, (3.9, 1.15), (10.35, 1.15), color=GREY, ms=11, lw=1.4)
    worker(ax, 11.0, 0.8, "일꾼 1", fs=9.5)


# ── 그림 8: 한도 2 큐에서 넷째 주문이 기다려요 ─────────────────────────
BX = [0.3, 1.4, 4.6, 8.2]
BW = [0.9, 3.0, 3.4, 3.5]


def bounded_steps(ax):
    table(ax, ["걸음", "받는 스레드", "큐", "일꾼 1"], BX, BW,
          [("1", "첫째 넣음", "", "첫째 처리"),
           ("2", "둘째 넣음", "둘째", "첫째 처리"),
           ("3", "셋째 넣음", "둘째 셋째", "첫째 처리"),
           ("4", "넷째 기다림", "둘째 셋째", "첫째 처리"),
           ("5", "넷째 넣음", "셋째 넷째", "둘째 처리")],
          {(3, 1), (3, 2)}, top=5.6, fs=10)


if __name__ == "__main__":
    make(handoff, "cc04-handoff.svg", -0.5, 5.1)
    make(peek_race, "cc04-peek-race.svg", 1.5, 5.6)
    make(busy, "cc04-busy.svg", 0.4, 4.9)
    make(wait_steps, "cc04-wait-steps.svg", 0.8, 5.9)
    make(recheck, "cc04-recheck.svg", 0.8, 5.9)
    make(queue_inside, "cc04-queue-inside.svg", 0.3, 4.7)
    make(bounded, "cc04-bounded.svg", -0.3, 5.0)
    make(bounded_steps, "cc04-bounded-steps.svg", 0.8, 5.9)

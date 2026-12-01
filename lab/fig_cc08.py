"""동시성 8편 그림 만들기. 실행: python lab/fig_cc08.py  → docs/concurrency/img/08/*.svg

예시는 주문 처리(102)를 일꾼 스레드 셋 대신 스레드 하나와 코루틴 셋(민지, 준호, 서연 주문)으로 돌리는 장면이다.
식빵 장면(그림 5·6)은 갈래 약속대로 민지와 서연이 마지막 식빵을 다툰다.
같이 쓰는 값은 오늘 주문 수(5에서 7로)와 식빵 재고(1)만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 걸음 표는 운영체제 4편 그림 7·8과 같은 꼴로 그린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

OUT = outdir("08", "concurrency")


def make(draw, name, y0, y1):
    """가로 0~12, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(7.2, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def work(ax, x, y, w, s="일", h=0.6, hot=False, fs=10):
    """일하는 칸."""
    cell(ax, x, y, w, h, s, hot=hot, fs=fs)


def wait(ax, x, y, w, s="기다림", h=0.6, hot=False, fs=10):
    """기다리는 칸(점선)."""
    ec = RED if hot else GREY
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else "white", ec=ec, lw=1.6 if hot else 1.1, ls="--"))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else INK)


def endline(ax, x, y0, y1, s="끝"):
    ax.plot([x, x], [y0, y1], color=RED, lw=2.0)
    label(ax, x, y1 + 0.25, s, fs=10.5, color=RED, bold=True)


def timeaxis(ax, x0, x1, y):
    arrow(ax, (x0, y), (x1, y), color=GREY, ms=11, lw=1.2)
    label(ax, x1 + 0.1, y, "시간", fs=9.5, ha="left", color=INK)


# ── 그림 1: 일꾼 셋은 대부분 장부를 기다려요 ────────────────────────────
def threads_wait(ax):
    for k, name in enumerate(["일꾼 1", "일꾼 2", "일꾼 3"]):
        y = 3.4 - k * 1.0
        label(ax, 0.3, y + 0.3, name, fs=11, ha="left", bold=True)
        work(ax, 1.7, y, 0.9)
        wait(ax, 2.7, y, 6.0, "장부 기다림", hot=True)
        work(ax, 8.8, y, 0.9)
    timeaxis(ax, 1.7, 10.6, 0.95)


# ── 그림 2: 스레드 하나가 코루틴 셋을 번갈아 돌려요 ───────────────────────
def one_thread(ax):
    names = ["민지", "준호", "서연"]
    w = 0.75
    for k, name in enumerate(names):
        y = 4.4 - k * 0.85
        label(ax, 0.3, y + 0.3, name, fs=11, ha="left")
        s = 1.7 + k * w
        work(ax, s, y, w, "일")
        wait(ax, s + w, y, 4.6, "장부 기다림")
        work(ax, s + w + 4.6, y, w, "일")
    ax.plot([0.3, 11.0], [1.75, 1.75], color=GREY, lw=1.0, ls="--")
    y = 0.85
    label(ax, 0.3, y + 0.3, "스레드 1", fs=11, ha="left", bold=True)
    for k, name in enumerate(names):
        work(ax, 1.7 + k * w, y, w, name, hot=True, fs=9.5)
    for k, name in enumerate(names):
        work(ax, 1.7 + w + 4.6 + k * w, y, w, name, hot=True, fs=9.5)
    endline(ax, 1.7 + w + 4.6 + 3 * w + 0.05, 0.7, 4.95)


# ── 그림 3: 바뀔 수 있는 자리 ────────────────────────────────────────
def mark(ax, x, y):
    """바뀔 수 있는 자리 표시(빨간 세모)."""
    ax.add_patch(Polygon([(x - 0.14, y + 0.25), (x + 0.14, y + 0.25), (x, y)], closed=True, fc=RED, ec=RED))


def switch_points(ax):
    # 스레드
    label(ax, 0.3, 3.85, "스레드", fs=11.5, ha="left", bold=True)
    y = 2.9
    wait(ax, 1.9, y, 3.2, "장부 기다림")
    xs = [5.2, 7.0, 8.8]
    for x, s in zip(xs, ["읽기", "더하기", "쓰기"]):
        work(ax, x, y, 1.7, s, fs=10.5)
    for x in [1.9, 5.15, 6.95, 8.75, 10.5]:
        mark(ax, x, y + 0.68)
    # 코루틴
    label(ax, 0.3, 1.45, "코루틴", fs=11.5, ha="left", bold=True)
    y = 0.5
    wait(ax, 1.9, y, 3.2, "await 장부", hot=True)
    ax.add_patch(Rectangle((5.2, y), 5.3, 0.6, fc=NOTE, ec=INK, lw=1.2))
    for k, s in enumerate(["읽기", "더하기", "쓰기"]):
        label(ax, 5.2 + 0.88 + k * 1.77, y + 0.3, s, fs=10.5)
    for x in [1.9, 5.15]:
        mark(ax, x, y + 0.68)


# ── 그림 4·5·6: 걸음 표 ───────────────────────────────────────────
RX = [0.3, 1.5, 4.6, 7.7]  # 걸음, 민지 주문, 둘째 주문, 값
RW = [1.0, 2.9, 2.9, 3.2]


def step_table(ax, head, steps, hot, top=5.25):
    """steps=[(걸음, 민지, 둘째, 값)]. hot={(줄, 칸)}."""
    for c in range(4):
        label(ax, RX[c] + RW[c] / 2, top, head[c], fs=11, color=INK, bold=True)
    for r, row in enumerate(steps):
        y = top - 0.95 - r * 0.85
        for c in range(4):
            s = row[c]
            if s == "":
                ax.add_patch(Rectangle((RX[c], y), RW[c], 0.65, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, RX[c], y, RW[c], 0.65, s, hot=(r, c) in hot, fs=11)


def count_ok(ax):
    step_table(ax, ["걸음", "민지 주문", "준호 주문", "오늘 주문 수"],
               [("1", "await 장부", "", "5"),
                ("2", "", "await 장부", "5"),
                ("3", "읽기 5", "", "5"),
                ("4", "6 쓰기", "", "6"),
                ("5", "", "읽기 6", "6"),
                ("6", "", "7 쓰기", "7")], {(4, 2), (5, 3)})


def bread_bad(ax):
    step_table(ax, ["걸음", "민지 주문", "서연 주문", "식빵 재고"],
               [("1", "남았나 1", "", "1"),
                ("2", "await 장부", "", "1"),
                ("3", "", "남았나 1", "1"),
                ("4", "", "await 장부", "1"),
                ("5", "빼기 0", "", "0"),
                ("6", "", "빼기 -1", "-1")], {(2, 2), (5, 3)})


def bread_lock(ax):
    step_table(ax, ["걸음", "민지 주문", "서연 주문", "식빵 재고"],
               [("1", "락 잡기", "", "1"),
                ("2", "남았나 1", "", "1"),
                ("3", "await 장부", "", "1"),
                ("4", "", "락 기다림", "1"),
                ("5", "빼기 0", "", "0"),
                ("6", "락 놓기", "", "0"),
                ("7", "", "남았나 0 품절", "0")], {(3, 2), (6, 2)})


# ── 그림 7: time.sleep 하나가 루프를 멈춰요 ───────────────────────────
def block(ax):
    u = 2.6  # 0.1초 길이
    x0 = 2.4
    w = 0.42
    # 위: await asyncio.sleep
    label(ax, 0.3, 4.95, "await asyncio.sleep", fs=11, ha="left", bold=True)
    y = 4.0
    label(ax, 0.3, y + 0.3, "스레드 1", fs=10.5, ha="left")
    for k, s in enumerate(["민", "준", "서"]):
        work(ax, x0 + k * w, y, w, s, fs=9.5)
    wait(ax, x0 + 3 * w, y, u - 3 * w, "기다림", fs=9.5)
    for k, s in enumerate(["민", "준", "서"]):
        work(ax, x0 + u + k * w, y, w, s, fs=9.5)
    endline(ax, x0 + u + 3 * w + 0.05, 3.85, 4.75)
    # 아래: time.sleep
    label(ax, 0.3, 2.85, "time.sleep", fs=11, ha="left", bold=True)
    y = 1.9
    label(ax, 0.3, y + 0.3, "스레드 1", fs=10.5, ha="left")
    for k, s in enumerate(["민지", "준호", "서연"]):
        work(ax, x0 + k * u, y, w, s[0], fs=9.5)
        wait(ax, x0 + k * u + w, y, u - w, f"스레드 잠({s} 일)", hot=True, fs=9.5)
    endline(ax, x0 + 3 * u + 0.05, 1.75, 2.65)
    # 눈금
    yb = 1.1
    ax.plot([x0, x0 + 3 * u], [yb, yb], color=INK, lw=1.2)
    for k in range(4):
        x = x0 + k * u
        ax.plot([x, x], [yb - 0.08, yb + 0.08], color=INK, lw=1.2)
        label(ax, x, yb - 0.35, "0" if k == 0 else f"0.{k}초", fs=10, color=INK)


# ── 그림 8: 여덟 편 ───────────────────────────────────────────────
SERIES = [("임계 구역", "읽기 더하기 쓰기"), ("락", "열쇠 하나"), ("교착 상태", "서로 기다림"),
          ("큐", "넣고 꺼내기"), ("비교하고 바꾸기", "5이면 6"), ("가시성", "쓴 값 보이기"),
          ("스레드 풀", "미리 둔 일꾼"), ("async await", "스레드 하나")]


def series(ax):
    cw, ch = 2.6, 1.6
    for k, (name, sub) in enumerate(SERIES):
        col, row = k % 4, k // 4
        x = 0.35 + col * (cw + 0.3)
        y = 2.3 - row * (ch + 0.35)
        hot = k == 7
        box(ax, x, y, cw, ch, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2.0 if hot else 1.4)
        ax.add_patch(Circle((x + 0.35, y + ch - 0.35), 0.24, fc=RED if hot else "white", ec=RED if hot else INK, lw=1.4))
        label(ax, x + 0.35, y + ch - 0.35, str(k + 1), fs=10.5, color="white" if hot else INK, bold=True)
        label(ax, x + cw / 2, y + 0.75, name, fs=11.5, color=RED if hot else "#222", bold=True)
        label(ax, x + cw / 2, y + 0.3, sub, fs=9.5, color=RED if hot else INK)


if __name__ == "__main__":
    make(threads_wait, "cc08-threads-wait.svg", 0.6, 4.3)
    make(one_thread, "cc08-one-thread.svg", 0.5, 5.4)
    make(switch_points, "cc08-switch-points.svg", 0.3, 4.2)
    make(count_ok, "cc08-count.svg", -0.1, 5.6)
    make(bread_bad, "cc08-bread-bad.svg", -0.1, 5.6)
    make(bread_lock, "cc08-bread-lock.svg", -0.95, 5.6)
    make(block, "cc08-block.svg", 0.5, 5.3)
    make(series, "cc08-series.svg", 0.1, 4.1)

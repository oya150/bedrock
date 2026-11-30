"""운영체제 4편 그림 만들기. 실행: python lab/fig_os04.py  → docs/os/img/04/*.svg

예시는 주문 처리(102) 안의 일꾼 스레드 셋과 같이 쓰는 칸 "오늘 주문 수"를 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "무엇이 옮겨 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("04", "os")
ORDERS = ["단팥빵 2개", "식빵 1개", "단팥빵 1개"]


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


def proc(ax, x, y, w, h, title, off=False, hot=False):
    """프로세스 상자. 제목은 상자 안 왼쪽 위."""
    ec = RED if hot else (GREY if off else INK)
    ax.add_patch(Rectangle((x, y), w, h, fc=LIGHT if off else PAPER, ec=ec, lw=1.8, ls="--" if off else "-"))
    label(ax, x + 0.2, y + h - 0.3, title, fs=11.5, ha="left", bold=True, color=GREY if off else "#222")


# ── 그림 1·2: 일꾼 하나와 셋 ──────────────────────────────────────
def queue(ax):
    label(ax, 1.9, 4.35, "기다리는 주문", fs=11, color=RED, bold=True)
    cell(ax, 0.4, 2.6, 1.4, 0.6, ORDERS[2], hot=True, fs=10.5)
    cell(ax, 2.0, 2.6, 1.4, 0.6, ORDERS[1], hot=True, fs=10.5)
    arrow(ax, (3.55, 2.9), (4.45, 2.9), color=GREY, ms=12, lw=1.5)
    proc(ax, 4.6, 0.6, 7.0, 4.0, "102 주문 처리")
    worker(ax, 6.2, 1.9, "일꾼 1")
    cell(ax, 7.0, 2.0, 1.5, 0.6, ORDERS[0], fs=10.5)


def three(ax):
    label(ax, 1.9, 4.35, "기다리는 주문", fs=11, color=INK)
    ax.add_patch(Rectangle((0.4, 2.6), 3.0, 0.6, fc="white", ec=GREY, lw=1.0, ls="--"))
    label(ax, 1.9, 2.9, "없음", fs=10.5, color=GREY)
    arrow(ax, (3.55, 2.9), (4.45, 2.9), color=GREY, ms=12, lw=1.5)
    proc(ax, 4.6, 0.6, 7.0, 4.0, "102 주문 처리")
    for k in range(3):
        x = 5.5 + k * 2.2
        worker(ax, x, 2.4, f"일꾼 {k + 1}", hot=k > 0)
        cell(ax, x - 0.75, 1.0, 1.5, 0.55, ORDERS[k], hot=k > 0, fs=10.5)


# ── 그림 3: 같이 쓰는 메모리와 스레드마다 따로 있는 것 ──────────────
def inside(ax):
    proc(ax, 0.3, 0.2, 11.4, 6.5, "102 주문 처리")
    ax.add_patch(Rectangle((0.8, 4.4), 10.4, 1.5, fc=PINK, ec=RED, lw=2.0))
    label(ax, 1.0, 5.6, "같이 쓰는 메모리", fs=11, ha="left", color=RED, bold=True)
    cell(ax, 1.3, 4.6, 2.2, 0.65, "코드", fs=11)
    cell(ax, 4.0, 4.6, 2.2, 0.65, "가격표", fs=11)
    cell(ax, 6.7, 4.6, 3.8, 0.65, "오늘 주문 수  5", fs=11)
    lines = ["줄 3", "줄 7", "줄 2"]
    for k in range(3):
        x = 2.3 + k * 3.7
        ax.plot([x, x], [3.4, 4.38], color=RED, lw=1.6)
        worker(ax, x, 2.3, f"일꾼 {k + 1}")
        label(ax, x - 1.2, 1.15, "하던 자리", fs=9.5, ha="right", color=INK)
        cell(ax, x - 1.1, 0.9, 2.2, 0.5, lines[k], fs=10.5)
        label(ax, x - 1.2, 0.6, "맡은 주문", fs=9.5, ha="right", color=INK)
        cell(ax, x - 1.1, 0.35, 2.2, 0.5, ORDERS[k], fs=10.5)


# ── 그림 4: 코어 둘, 스레드 셋 ──────────────────────────────────────
def cores(ax):
    cw, ch, x0, ytop = 2.6, 0.75, 2.4, 4.3
    for j in range(3):
        label(ax, x0 + j * (cw + 0.15) + cw / 2, ytop + 0.4, f"조각 {j + 1}", fs=11, color=INK)
    rows = [("코어 1", ["일꾼 1", "일꾼 3", "일꾼 1"]),
            ("코어 2", ["일꾼 2", "일꾼 2", "일꾼 3"]),
            ("기다림", ["일꾼 3", "일꾼 1", "일꾼 2"])]
    for i, (name, ws) in enumerate(rows):
        y = ytop - (i + 1) * (ch + 0.15)
        if i == 2:
            y -= 0.25
            ax.plot([0.3, 11.0], [y + ch + 0.2, y + ch + 0.2], color=GREY, lw=1.0, ls="--")
        label(ax, 0.4, y + ch / 2, name, fs=11, ha="left", bold=i < 2, color="#222" if i < 2 else INK)
        for j, w in enumerate(ws):
            cell(ax, x0 + j * (cw + 0.15), y, cw, ch, w, hot=w == "일꾼 3", dim=i == 2 and w != "일꾼 3", fs=11)


# ── 그림 5: 같은 칸 읽기와 커널 거쳐 orders.txt 읽기 ──────────────────────────
def share(ax):
    proc(ax, 0.3, 0.4, 5.4, 4.8, "102 주문 처리")
    cell(ax, 1.4, 3.3, 3.2, 0.65, "오늘 주문 수  6", hot=True, fs=11)
    worker(ax, 1.4, 1.1, "일꾼 1")
    worker(ax, 4.6, 1.1, "일꾼 2")
    arrow(ax, (1.6, 2.15), (2.4, 3.2), color=RED, ms=13, lw=1.8)
    arrow(ax, (3.6, 3.2), (4.4, 2.15), color=RED, ms=13, lw=1.8)
    label(ax, 1.3, 2.75, "쓰기", fs=10, color=RED)
    label(ax, 4.7, 2.75, "읽기", fs=10, color=RED)

    proc(ax, 6.6, 3.2, 2.3, 1.4, "104")
    label(ax, 7.75, 3.6, "하루 정산", fs=10.5)
    proc(ax, 9.4, 3.2, 2.3, 1.4, "103")
    label(ax, 10.55, 3.6, "주문 장부", fs=10.5)
    box(ax, 6.6, 0.5, 5.1, 0.8, fc=NOTE, round_=False)
    label(ax, 7.4, 0.9, "커널", fs=11.5, bold=True)
    cell(ax, 8.4, 0.62, 2.6, 0.56, "orders.txt", fs=10.5)
    arrow(ax, (10.55, 3.1), (10.55, 1.25), color=GREY, ms=12, lw=1.5)
    arrow(ax, (7.75, 1.4), (7.75, 3.1), color=GREY, ms=12, lw=1.5)
    label(ax, 11.15, 2.2, "쓰기", fs=10, color=GREY)
    label(ax, 7.15, 2.2, "읽기", fs=10, color=GREY)
    ax.plot([4.7, 6.5], [3.62, 3.9], color=RED, lw=1.5, ls="--")
    label(ax, 5.75, 3.75, "✗", fs=16, color=RED, bold=True)


# ── 그림 6: 스레드 하나가 멈추면 프로세스가 통째로 끝나요 ───────────
def crash(ax):
    label(ax, 2.9, 5.3, "앞", fs=11.5, color=INK, bold=True)
    label(ax, 9.1, 5.3, "뒤", fs=11.5, color=INK, bold=True)
    arrow(ax, (5.75, 3.3), (6.25, 3.3), color=GREY, ms=12, lw=1.5)
    proc(ax, 0.2, 1.9, 5.4, 3.0, "102 주문 처리")
    for k in range(3):
        worker(ax, 1.3 + k * 1.6, 2.8, f"일꾼 {k + 1}")
    proc(ax, 6.4, 1.9, 5.4, 3.0, "102 끝남", off=True)
    for k in range(3):
        worker(ax, 7.5 + k * 1.6, 2.8, f"일꾼 {k + 1}", hot=k == 1, off=k != 1)
    label(ax, 9.1, 4.25, "✗", fs=18, color=RED, bold=True)
    cell(ax, 6.4, 0.6, 2.6, 0.6, "101 주문 화면", fs=10)
    cell(ax, 9.2, 0.6, 2.6, 0.6, "103 주문 장부", fs=10)


# ── 그림 7·8: 오늘 주문 수 1 올리기 ────────────────────────────────
RX = [0.3, 1.5, 4.6, 7.7]  # 걸음, 일꾼 1, 일꾼 2, 오늘 주문 수
RW = [1.0, 2.9, 2.9, 3.2]


def race_table(ax, steps, hot):
    """steps=[(걸음, 일꾼1, 일꾼2, 칸 값)]. hot={(줄, 칸)}."""
    head = ["걸음", "일꾼 1", "일꾼 2", "오늘 주문 수"]
    for c in range(4):
        label(ax, RX[c] + RW[c] / 2, 5.25, head[c], fs=11, color=INK, bold=True)
    for r, row in enumerate(steps):
        y = 4.3 - r * 0.85
        for c in range(4):
            s = row[c]
            if s == "":
                ax.add_patch(Rectangle((RX[c], y), RW[c], 0.65, fc="white", ec=GREY, lw=0.8))
                continue
            cell(ax, RX[c], y, RW[c], 0.65, s, hot=(r, c) in hot, fs=11)


def race_ok(ax):
    race_table(ax, [("1", "읽기 5", "", "5"),
                    ("2", "6 쓰기", "", "6"),
                    ("3", "", "읽기 6", "6"),
                    ("4", "", "7 쓰기", "7")], {(2, 2), (3, 3)})


def race_bad(ax):
    race_table(ax, [("1", "읽기 5", "", "5"),
                    ("2", "", "읽기 5", "5"),
                    ("3", "6 쓰기", "", "6"),
                    ("4", "", "6 쓰기", "6")], {(1, 2), (3, 3)})


if __name__ == "__main__":
    make(queue, "os04-queue.svg", 0.3, 4.8)
    make(three, "os04-three.svg", 0.3, 4.8)
    make(inside, "os04-inside.svg", 0.0, 6.9)
    make(cores, "os04-cores.svg", 0.9, 4.9)
    make(share, "os04-share.svg", 0.2, 5.4)
    make(crash, "os04-crash.svg", 0.3, 5.6)
    make(race_ok, "os04-race-ok.svg", 1.5, 5.6)
    make(race_bad, "os04-race-bad.svg", 1.5, 5.6)

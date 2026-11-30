"""운영체제 2편 그림 만들기. 실행: python lab/fig_os02.py  → docs/os/img/02/*.svg

예시는 빵집 서버 한 대와 프로세스 넷(101~104)이다. 하루 정산(104)의 네 줄을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 화살표는 부탁이나 데이터가 가는 길 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("02", "os")

PROCS = [("101", "주문 화면"), ("102", "주문 처리"), ("103", "주문 장부"), ("104", "하루 정산")]
HW = ["CPU", "메모리", "디스크", "네트워크 카드", "화면"]


def make(draw, name, w, y0, y1, xmax=12):
    """가로 0~xmax, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(w, w * (y1 - y0) / xmax, xmax, y1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def proc(ax, x, y, pid, name, w=2.6, h=0.75, hot=False, dim=False):
    """프로세스 칸: 번호와 이름."""
    cell(ax, x, y, w, h, f"{pid} {name}", hot=hot, dim=dim, fs=11)


def kernel(ax, x, y, w, h=0.8, hot=True, s="커널"):
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h / 2, s, fs=13, color=RED if hot else "#222", bold=hot)


def hw(ax, x, y, name, w=1.9, h=0.75, hot=False):
    cell(ax, x, y, w, h, name, hot=hot, fs=11, fc=None if hot else LIGHT)


def cross(ax, x, y, r=0.22, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=RED, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=RED, lw=lw)


def door(ax, x, y, hot=True, w=0.34, h=0.5):
    """문 표시: 세로로 긴 네모와 손잡이 점."""
    c = RED if hot else INK
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=PINK if hot else "white", ec=c, lw=1.8))
    ax.plot([x + w / 2 - 0.09], [y], marker="o", ms=3, color=c)


# ── 그림 1. 세 층: 프로그램 / 커널 / 하드웨어 ───────────────────────
def layers(ax):
    label(ax, 0.2, 6.15, "프로그램", fs=11, ha="left", color=INK)
    label(ax, 0.2, 1.45, "하드웨어", fs=11, ha="left", color=INK)
    xs = [0.3 + k * 2.95 for k in range(4)]
    for (pid, name), x in zip(PROCS, xs):
        proc(ax, x, 5.2, pid, name)
        arrow(ax, (x + 1.3, 5.12), (x + 1.3, 4.35), color=INK, ms=12, lw=1.5)
    kernel(ax, 0.3, 3.45, 11.45)
    hx = [0.3 + k * 2.35 for k in range(5)]
    for name, x in zip(HW, hx):
        arrow(ax, (x + 1.0, 3.37), (x + 1.0, 2.6), color=RED, ms=12, lw=1.5)
        hw(ax, x, 1.75, name, w=2.05)


# ── 그림 2. 하루 정산이 커널에 읽기를 부탁해요 ───────────────────────
def ask(ax):
    proc(ax, 0.3, 4.6, "104", "하루 정산", w=2.6)
    kernel(ax, 4.6, 4.575, 2.6)
    hw(ax, 9.2, 4.6, "디스크", w=2.4)
    # 부탁: 하루 정산 → 커널 → 디스크
    arrow(ax, (2.95, 5.15), (4.55, 5.15), color=RED, ms=13)
    label(ax, 3.75, 5.55, "읽기 orders.txt", fs=10.5, color=RED, bold=True)
    arrow(ax, (7.25, 5.15), (9.15, 5.15), color=RED, ms=13)
    # 돌려줌: 디스크 → 커널 → 하루 정산
    arrow(ax, (9.15, 4.75), (7.25, 4.75), color=INK, ms=13)
    arrow(ax, (4.55, 4.75), (2.95, 4.75), color=INK, ms=13)
    for x in (3.0, 7.3):
        cell(ax, x, 3.95, 1.5, 0.45, "단팥빵 2개", fs=9.5)
        cell(ax, x, 3.45, 1.5, 0.45, "식빵 1개", fs=9.5)


# ── 그림 3. 네 줄과 시스템 호출 ───────────────────────────────────
ROWS = [('open("orders.txt").read()', ["open", "read", "close"]),
        ("total = 2 * 2000 + 1 * 4000", None),
        ('open("sales.txt", "w").write(...)', ["open", "write", "close"]),
        ('print("오늘 매출", total)', ["write"])]


def calls(ax):
    label(ax, 0.3 + 3.0, 5.25, "파이썬 줄", fs=11, color=INK)
    label(ax, 7.0 + 2.3, 5.25, "시스템 호출", fs=11, color=INK)
    for k, (code, sc) in enumerate(ROWS):
        y = 4.2 - k * 0.95
        cell(ax, 0.3, y, 6.1, 0.7, code, fs=10.5, dim=sc is None)
        if sc is None:
            cell(ax, 7.0, y, 1.3, 0.7, "없음", dim=True, fs=11)
            continue
        for j, name in enumerate(sc):
            cell(ax, 7.0 + j * 1.45, y, 1.3, 0.7, name, hot=True, fs=11)


# ── 그림 4. 주문이 네트워크 카드 → 커널 → 포트 80 → 주문 화면 ────────
def network(ax):
    # 손님 휴대폰
    box(ax, 0.3, 1.9, 1.3, 2.2, fc="white", ec=INK, lw=1.6)
    label(ax, 0.95, 4.45, "손님", fs=11, color=INK)
    cell(ax, 0.45, 2.75, 1.0, 0.5, "주문", fs=10)
    # 서버 테두리
    box(ax, 2.6, 0.75, 9.1, 5.1, fc="white", ec=GREY, lw=1.4, round_=False)
    label(ax, 2.8, 5.55, "빵집 서버", fs=11, ha="left", color=INK)
    xs = [2.9 + k * 2.2 for k in range(4)]
    for (pid, name), x in zip(PROCS, xs):
        on = pid == "101"
        proc(ax, x, 4.4, pid, name, w=2.05, hot=on, dim=not on)
    kernel(ax, 2.9, 2.75, 8.65, hot=False)
    hw(ax, 2.9, 1.0, "네트워크 카드", w=2.6, hot=True)
    arrow(ax, (1.65, 3.0), (2.95, 1.45), color=RED, ms=13)
    label(ax, 1.15, 1.45, "단팥빵 2개", fs=10, color=RED, bold=True)
    arrow(ax, (4.2, 1.83), (4.2, 2.68), color=RED, ms=13)
    x2 = xs[0] + 1.02
    arrow(ax, (x2, 3.62), (x2, 4.33), color=RED, ms=13)
    label(ax, x2 + 0.15, 3.98, "포트 80", fs=10.5, ha="left", color=RED, bold=True)


# ── 그림 5. 두 모드 비교 ─────────────────────────────────────────
def modes(ax):
    for x0, title, who, ok in [(0.3, "사용자 모드", "104 하루 정산", False), (6.2, "커널 모드", "커널", True)]:
        box(ax, x0, 0.6, 5.5, 5.0, fc="white", ec=RED if not ok else INK, lw=1.6, round_=False)
        label(ax, x0 + 2.75, 5.25, title, fs=12.5, bold=True, color=RED if not ok else "#222")
        cell(ax, x0 + 0.4, 4.0, 2.4, 0.65, who, fs=11)
        cell(ax, x0 + 3.1, 4.0, 2.0, 0.65, "디스크 읽기", fs=10.5)
        arrow(ax, (x0 + 2.85, 4.32), (x0 + 3.05, 4.32), color=INK, ms=10, lw=1.3)
        arrow(ax, (x0 + 4.1, 3.95), (x0 + 4.1, 3.3), color=INK, ms=12, lw=1.5)
        cell(ax, x0 + 3.1, 2.6, 2.0, 0.65, "CPU", fs=11, fc=LIGHT)
        cell(ax, x0 + 3.1, 0.95, 2.0, 0.65, "디스크", fs=11, fc=LIGHT)
        if ok:
            arrow(ax, (x0 + 4.1, 2.55), (x0 + 4.1, 1.67), color=INK, ms=12, lw=1.5)
            label(ax, x0 + 4.75, 2.1, "✓", fs=20, color=INK, bold=True)
        else:
            ax.plot([x0 + 4.1, x0 + 4.1], [2.55, 2.3], color=GREY, lw=1.5, ls="--")
            ax.plot([x0 + 4.1, x0 + 4.1], [1.9, 1.67], color=GREY, lw=1.5, ls="--")
            cross(ax, x0 + 4.1, 2.1)


# ── 그림 6. 문을 지나 커널 모드로 갔다가 돌아와요 ─────────────────────
def door_trip(ax):
    ax.add_patch(Rectangle((1.9, 3.3), 10.0, 1.6, fc=NOTE, ec=GREY, lw=1.0))
    ax.add_patch(Rectangle((1.9, 0.9), 10.0, 1.6, fc=PAPER, ec=GREY, lw=1.0))
    label(ax, 1.75, 4.1, "사용자 모드", fs=11, ha="right", color=INK)
    label(ax, 1.75, 1.7, "커널 모드", fs=11, ha="right", color=INK)
    ax.plot([1.9, 11.9], [2.9, 2.9], color=INK, lw=1.2, ls="--")

    def step(x, y, n, s, hot=False, w=2.0):
        cell(ax, x, y, w, 0.7, s, hot=hot, fs=10.5)
        label(ax, x + 0.02, y + 0.95, n, fs=11, ha="left", color=RED if hot else INK, bold=True)

    step(2.2, 3.75, "1", "read orders.txt", w=2.3)
    door(ax, 5.15, 2.9)
    label(ax, 5.55, 3.05, "2", fs=11, ha="left", color=RED, bold=True)
    arrow(ax, (4.5, 4.1), (5.05, 3.2), color=RED, ms=12, lw=1.6)
    arrow(ax, (5.25, 2.6), (5.75, 1.75), color=RED, ms=12, lw=1.6)
    step(5.8, 1.35, "3", "누가 무엇을", w=1.9)
    arrow(ax, (7.75, 1.7), (8.15, 1.7), color=INK, ms=11, lw=1.4)
    step(8.2, 1.35, "4", "디스크", w=1.5)
    arrow(ax, (9.75, 1.95), (10.35, 3.75), color=INK, ms=12, lw=1.6)
    step(10.0, 3.75, "5", "결과", w=1.6)


# ── 그림 7. 허락 없는 부탁은 커널이 돌려보내요 ───────────────────────
def refuse(ax):
    proc(ax, 0.3, 3.6, "104", "하루 정산", w=2.6)
    kernel(ax, 5.0, 3.575, 2.6, hot=False)
    hw(ax, 9.6, 3.6, "디스크", w=2.1)
    arrow(ax, (2.95, 4.15), (4.95, 4.15), color=INK, ms=13)
    label(ax, 3.95, 4.55, "쓰기 orders.txt", fs=10.5, color=INK)
    door(ax, 4.6, 4.15, hot=False, w=0.26, h=0.4)
    ax.plot([6.3, 6.3], [3.5, 2.98], color=INK, lw=1.4)
    cell(ax, 5.35, 2.35, 1.9, 0.6, "확인", fs=11, hot=True)
    cross(ax, 7.6, 2.65, r=0.18)
    ax.plot([7.65, 9.55], [3.95, 3.95], color=GREY, lw=1.5, ls="--")
    arrow(ax, (4.95, 3.75), (2.95, 3.75), color=RED, ms=13)
    label(ax, 3.95, 3.35, "PermissionError", fs=10.5, color=RED, bold=True)


# ── 그림 8. 한 글자씩 열 번, 모아서 한 번 ──────────────────────────
def cost(ax):
    s = list("오늘 매출 8000")
    label(ax, 0.3, 4.55, "한 글자씩", fs=11, ha="left", color=INK)
    for k, ch in enumerate(s):
        x = 0.3 + k * 0.72
        cell(ax, x, 3.5, 0.62, 0.6, ch if ch != " " else "", fs=11)
        door(ax, x + 0.31, 2.95, hot=True, w=0.26, h=0.4)
    label(ax, 7.8, 3.8, "write 10번", fs=12.5, ha="left", color=RED, bold=True)
    label(ax, 0.3, 1.85, "한 번에", fs=11, ha="left", color=INK)
    cell(ax, 0.3, 0.8, 7.12, 0.6, "오늘 매출 8000", fs=11)
    door(ax, 3.86, 0.25, hot=False, w=0.26, h=0.4)
    label(ax, 7.8, 1.1, "write 1번", fs=12.5, ha="left", color=INK)


if __name__ == "__main__":
    make(layers, "os02-layers.svg", 8.0, 1.2, 6.5)
    make(ask, "os02-ask.svg", 8.0, 3.25, 6.0)
    make(calls, "os02-calls.svg", 8.0, 1.2, 5.6)
    make(network, "os02-network.svg", 8.0, 0.6, 6.1)
    make(modes, "os02-modes.svg", 8.0, 0.4, 5.8)
    make(door_trip, "os02-door.svg", 8.0, 0.7, 5.15)
    make(refuse, "os02-refuse.svg", 8.0, 2.1, 5.0)
    make(cost, "os02-cost.svg", 7.2, 0.0, 4.9, xmax=10)

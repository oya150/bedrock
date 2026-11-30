"""분산 시스템 2편 그림 만들기. 실행: python lab/fig_ds02.py  → docs/distributed/img/02/*.svg

예시는 갈래 공통 빵집 주문 앱. 주문 처리(102)가 결제 서버에 민지의 식빵 4000원 결제(주문 10번)를 부탁한다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 요청과 답이 어디로 가는지만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("02", "distributed")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.22, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def lost(ax, a, b, color=RED):
    """가다 끊긴 화살표(점선)."""
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-", color=color, lw=1.8, ls="--"))


# 두 컴퓨터의 시간 줄: 왼쪽 주문 처리, 오른쪽 결제 서버. 시간은 위에서 아래로 흘러요.
LX, RX, TOP, BOT = 2.0, 9.6, 7.6, 0.6


def lanes(ax, right="결제 서버"):
    cell(ax, LX - 1.35, TOP, 2.7, 0.75, "주문 처리 102", fs=11)
    cell(ax, RX - 1.35, TOP, 2.7, 0.75, right, fs=11)
    for x in (LX, RX):
        ax.plot([x, x], [BOT, TOP - 0.05], color=GREY, lw=1.6)
    label(ax, 0.25, BOT + 0.25, "시간", fs=9.5, color=INK, ha="left")
    arrow(ax, (0.35, TOP - 0.4), (0.35, BOT + 0.55), color=GREY, ms=12, lw=1.4)


def send(ax, y, text, color=INK, lw=2.0):
    arrow(ax, (LX + 0.05, y), (RX - 0.05, y - 0.55), color=color, ms=15, lw=lw)
    label(ax, (LX + RX) / 2, y + 0.05, text, fs=10, color=color, bold=color == RED)


def reply_lost(ax, y):
    lost(ax, (RX - 0.05, y), ((LX + RX) / 2 + 0.3, y - 0.3))
    cross(ax, (LX + RX) / 2 + 0.1, y - 0.32)
    label(ax, (LX + RX) / 2 + 0.1, y + 0.2, "답 사라짐", fs=10, color=RED, bold=True)


def reply(ax, y, text):
    arrow(ax, (RX - 0.05, y), (LX + 0.05, y - 0.55), ms=15)
    label(ax, (LX + RX) / 2, y + 0.05, text, fs=10, color=INK)


def wait_mark(ax, y1, y2, text="타임아웃"):
    ax.plot([LX - 0.3, LX - 0.3], [y1, y2], color=INK, lw=1.4)
    ax.plot([LX - 0.4, LX - 0.2], [y1, y1], color=INK, lw=1.4)
    ax.plot([LX - 0.4, LX - 0.2], [y2, y2], color=INK, lw=1.4)
    label(ax, LX - 0.45, (y1 + y2) / 2, text, fs=9.5, color=INK, ha="right")


def note_right(ax, y, text, hot=False, w=2.3):
    cell(ax, RX + 0.25, y - 0.3, w, 0.6, text, hot=hot, fs=10)


# ── 그림 1: 그냥 다시 보내면 결제가 두 번 돼요 ──────────────────────────
def double(ax):
    lanes(ax)
    send(ax, 6.9, "민지 4000원")
    note_right(ax, 6.35, "결제 4000")
    reply_lost(ax, 6.0)
    wait_mark(ax, 6.85, 4.75)
    send(ax, 4.5, "민지 4000원 다시")
    note_right(ax, 3.95, "결제 4000", hot=True)
    reply(ax, 3.6, "결제됨")
    cell(ax, RX + 0.25, 1.4, 3.1, 0.8, "민지 카드 -8000", hot=True, fs=11.5)


# ── 그림 2: 번호를 붙이면 두 번째부터는 지난 답만 돌려줘요 ─────────────
def keyed(ax):
    lanes(ax)
    send(ax, 6.9, "주문10-결제 · 민지 4000원")
    note_right(ax, 6.35, "처음 → 결제", w=2.6)
    reply_lost(ax, 6.0)
    wait_mark(ax, 6.85, 4.75)
    send(ax, 4.5, "주문10-결제 · 민지 4000원")
    note_right(ax, 3.95, "이미 있음 → 건너뜀", hot=True, w=2.6)
    reply(ax, 3.6, "결제됨")
    cell(ax, RX + 0.25, 1.4, 3.1, 0.8, "민지 카드 -4000", fs=11.5)


# ── 그림 3: 결제 장부의 번호 칸은 기본 키예요 ───────────────────────────
COLS = [(0.4, 3.3), (3.75, 1.9), (5.7, 1.9)]


def ledger(ax):
    label(ax, 3.95, 6.0, "결제 장부", fs=12, bold=True)
    for (x, w), s in zip(COLS, ["번호 (기본 키)", "손님", "값"]):
        cell(ax, x, 5.0, w, 0.65, s, fc=LIGHT, fs=10.5)
    rows = [("주문6-결제", "서연", "4000"), ("주문7-결제", "민지", "4000"), ("주문10-결제", "민지", "4000")]
    for r, row in enumerate(rows):
        y = 4.3 - r * 0.7
        for (x, w), s in zip(COLS, row):
            cell(ax, x, y, w, 0.62, s, fs=10.5)
    y = 1.55
    for (x, w), s in zip(COLS, ["주문10-결제", "민지", "4000"]):
        ax.add_patch(Rectangle((x, y), w, 0.62, fc="white", ec=RED, lw=1.8, ls="--"))
        label(ax, x + w / 2, y + 0.31, s, fs=10.5, color=RED, bold=True)
    label(ax, 3.95, 2.55, "다시 온 요청", fs=10, color=INK)
    cross(ax, 7.95, 1.86, r=0.25)
    label(ax, 8.45, 1.86, "거절", fs=11.5, color=RED, bold=True, ha="left")


# ── 그림 4: 다시 보낼 때 같은 번호여야 해요 ────────────────────────────
def row(ax, y, title, keys, result, bad):
    label(ax, 0.3, y + 1.0, title, fs=11.5, ha="left", bold=True)
    x = 0.3
    for k, (s, sub) in enumerate(keys):
        cell(ax, x, y, 2.6, 0.75, s, fs=10.5, hot=bad and k == 1)
        label(ax, x + 1.3, y - 0.3, sub, fs=9.5, color=INK)
        x += 2.9
    arrow(ax, (x - 0.1, y + 0.375), (x + 0.6, y + 0.375), ms=14)
    cell(ax, x + 0.75, y, 2.6, 0.75, result, hot=bad, fs=11)


def samekey(ax):
    row(ax, 3.3, "같은 번호", [("주문10-결제", "처음"), ("주문10-결제", "다시")], "결제 1번", False)
    row(ax, 0.7, "보낼 때마다 새 번호", [("k7", "처음"), ("k9", "다시")], "결제 2번", True)


# ── 그림 5: 여러 번 해도 결과가 같은 일과 다른 일 ──────────────────────
ICOLS = [(0.3, 4.4), (4.85, 1.6), (6.55, 1.6), (8.25, 1.6)]


def idem(ax):
    for (x, w), s in zip(ICOLS, ["보낸 횟수", "1번", "2번", "3번"]):
        cell(ax, x, 3.3, w, 0.7, s, fc=LIGHT, fs=11)
    rows = [("재고를 0으로 정해요", ["0", "0", "0"], False),
            ("재고를 1 줄여요", ["2", "1", "0"], True),
            ("주문10-결제로 결제", ["4000", "4000", "4000"], False)]
    for r, (name, vals, bad) in enumerate(rows):
        y = 2.5 - r * 0.85
        cell(ax, ICOLS[0][0], y, ICOLS[0][1], 0.75, name, fs=10.5, hot=bad)
        for (x, w), s in zip(ICOLS[1:], vals):
            cell(ax, x, y, w, 0.75, s, fs=11, hot=bad)


# ── 그림 6: 다시 보내는 간격을 두 배씩 늘려요 ──────────────────────────
def axis(ax, y, x0, unit, n):
    ax.plot([x0, x0 + unit * n], [y, y], color=GREY, lw=1.4)
    for t in range(n + 1):
        ax.plot([x0 + unit * t, x0 + unit * t], [y - 0.08, y + 0.08], color=GREY, lw=1.2)
        label(ax, x0 + unit * t, y - 0.35, str(t), fs=9.5, color=INK)


def dot(ax, x, y, hot=False, r=0.17):
    from matplotlib.patches import Circle
    ax.add_patch(Circle((x, y), r, fc=RED if hot else NOTE, ec=RED if hot else INK, lw=1.6, zorder=4))


def backoff(ax):
    X0, U = 2.4, 1.2
    label(ax, X0 + U * 8 + 0.3, 0.55, "초", fs=10, color=INK, ha="left")
    # 위 줄: 1초마다
    label(ax, 0.3, 4.2, "1초마다", fs=11, ha="left", bold=True)
    axis(ax, 3.8, X0, U, 8)
    for t in range(8):
        dot(ax, X0 + U * t, 4.2)
    # 아래 줄: 두 배씩
    label(ax, 0.3, 1.4, "두 배씩", fs=11, ha="left", bold=True)
    axis(ax, 1.0, X0, U, 8)
    times = [0, 1, 3, 7]
    for t in times:
        dot(ax, X0 + U * t, 1.4, hot=True)
    for a, b in zip(times, times[1:]):
        ax.add_patch(FancyArrowPatch((X0 + U * a + 0.2, 1.75), (X0 + U * b - 0.2, 1.75), arrowstyle="<->",
                                     mutation_scale=10, color=RED, lw=1.4, connectionstyle="arc3,rad=-0.25"))
        label(ax, X0 + U * (a + b) / 2, 1.75 + 0.125 * U * (b - a) + 0.2, f"{b - a}초", fs=10, color=RED, bold=True)


# ── 그림 7: 똑같이 기다리면 한꺼번에 몰리고, 흩뜨리면 흩어져요 ──────────
WHO = ["민지", "준호", "서연"]


def panel(ax, y0, title, plan, X0=2.4, U=1.2):
    label(ax, 0.3, y0 + 2.35, title, fs=11.5, ha="left", bold=True)
    for k, name in enumerate(WHO):
        y = y0 + 1.6 - k * 0.6
        label(ax, X0 - 0.4, y, name, fs=10, color=INK, ha="right")
        ax.plot([X0, X0 + U * 8], [y, y], color=LIGHT, lw=1.2)
        for t in plan[k]:
            dot(ax, X0 + U * t, y, r=0.14)


def jitter(ax):
    X0, U = 2.4, 1.2
    same = [[0, 1, 3, 7]] * 3
    spread = [[0, 1.3, 3.6, 7.5], [0, 0.7, 2.6, 6.4], [0, 1.0, 3.2, 7.0]]
    panel(ax, 3.6, "똑같이", same)
    for t in (1, 3, 7):
        ax.add_patch(Rectangle((X0 + U * t - 0.3, 3.6 + 0.2), 0.6, 1.8, fc="none", ec=RED, lw=2.0))
    label(ax, X0 + U * 3, 3.35, "3개씩 한꺼번에", fs=10, color=RED, bold=True)
    panel(ax, 0.4, "조금씩 흩뜨려서", spread)
    axis(ax, 0.35, X0, U, 8)
    label(ax, X0 + U * 8 + 0.3, -0.0, "초", fs=10, color=INK, ha="left")


if __name__ == "__main__":
    make(double, "ds02-double.svg", 13.4, 8.6, 0.6)
    make(keyed, "ds02-keyed.svg", 13.4, 8.6, 0.6)
    make(ledger, "ds02-ledger.svg", 9.6, 6.4, 1.2)
    make(samekey, "ds02-samekey.svg", 10.6, 4.6, 0.1)
    make(idem, "ds02-idem.svg", 10.0, 4.2, 0.6)
    make(backoff, "ds02-backoff.svg", 12.6, 4.6, 0.3)
    make(jitter, "ds02-jitter.svg", 12.6, 6.3, -0.3)

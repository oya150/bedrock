"""컴퓨터 16편 그림 만들기. 실행: python lab/fig_c16.py  → docs/computer/img/16/*.svg

예시는 11편의 바다 사진 네 조각(1 해, 2 구름, 3 바다, 4 배)을 잇는다. 2번 조각이 길에서 사라진다.
나와 친구 사이를 오가는 그림은 세로줄 두 개로 그리고 위에서 아래로 시간이 흐른다.
지연은 15편 길 A처럼 1초로 잡는다(가는 데 1초, 답이 오는 데 1초).
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 조각과 화살표만 빨강으로 칠한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("16", "computer")
PIECES = ["해", "구름", "바다", "배"]


def chip(ax, x, y, k, hot=False, dim=False, blank=False, w=0.9, h=0.8):
    """사진 조각 하나: 번호와 그림 이름."""
    if blank:
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=RED, lw=1.8, ls="--"))
        label(ax, x + w / 2, y + h / 2, str(k), fs=12, color=RED, bold=True)
        return
    cell(ax, x, y, w, h, "", hot=hot, dim=dim)
    c = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + h * 0.66, str(k), fs=11, color=c, bold=True)
    label(ax, x + w / 2, y + h * 0.28, PIECES[k - 1], fs=9.5, color=c)


def lost(ax, x, y, s=0.22):
    ax.plot([x - s, x + s], [y - s, y + s], color=RED, lw=2.6)
    ax.plot([x - s, x + s], [y + s, y - s], color=RED, lw=2.6)


# ── 사다리 무대: 왼쪽 나, 오른쪽 친구, 위에서 아래로 시간 ─────────────
LX, RX, TOP, K = 2.0, 8.6, 6.3, 1.0


def T(t):
    return TOP - t * K


def lanes(ax, tmax, ticks=True):
    for x, n in [(LX, "나"), (RX, "친구")]:
        label(ax, x, TOP + 0.55, n, fs=12, bold=True)
        ax.plot([x, x], [T(tmax) - 0.1, TOP + 0.2], color=INK, lw=1.6)
    if ticks:
        for t in range(0, int(tmax) + 1):
            ax.plot([LX - 0.12, LX], [T(t)] * 2, color=INK, lw=1)
            label(ax, LX - 0.3, T(t), f"{t}초", fs=9, ha="right", color=INK)


def send(ax, t, text, hot=False, back=False, cut=False, fs=11):
    """t초에 출발해 1초 뒤 닿는 화살표. back=친구→나. cut=길 가운데서 사라짐."""
    a, b = (RX, LX) if back else (LX, RX)
    c = RED if hot else INK
    mid = ((a + b) / 2, (T(t) + T(t + 1)) / 2)
    if cut:
        ax.plot([a, mid[0]], [T(t), mid[1]], color=c, lw=2.2, ls="--")
        lost(ax, *mid)
    else:
        arrow(ax, (a, T(t)), (b, T(t + 1)), color=c, lw=2.2, ms=14)
    dy = 0.32 if not back else -0.32
    label(ax, mid[0] + (-0.9 if not back else 0.9), mid[1] + dy, text, fs=fs, color=c, bold=hot)


def frame(tmax, w=6.6):
    h = 0.62 * (tmax + 1.5)
    fig, ax = canvas(w, h, 11, TOP + 1.0)
    ax.set_ylim(T(tmax) - 0.4, TOP + 1.0)
    return fig, ax


# ── 그림 1: 2번 조각이 길에서 사라져요 ────────────────────────────
fig, ax = canvas(7.6, 2.6, 13, 4.2)
label(ax, 2.1, 3.75, "나", fs=12, bold=True)
label(ax, 10.9, 3.75, "친구", fs=12, bold=True)
for k in range(1, 5):
    chip(ax, 0.2 + (k - 1) * 0.98, 2.5, k)
for k in [1, 3, 4]:
    chip(ax, 9.0 + (k - 1) * 0.98, 2.5, k)
chip(ax, 9.0 + 0.98, 2.5, 2, blank=True)
ax.add_patch(Rectangle((4.5, 2.62), 4.0, 0.56, fc=LIGHT, ec=INK, lw=1.2))
arrow(ax, (4.6, 2.9), (8.4, 2.9), color=INK, lw=1.6, ms=12)
chip(ax, 5.3, 1.0, 2, hot=True)
ax.plot([5.75, 5.75], [1.85, 2.6], color=RED, lw=1.6, ls=":")
lost(ax, 6.65, 1.4, s=0.28)
label(ax, 7.15, 1.4, "사라짐", fs=11, color=RED, bold=True, ha="left")
save(fig, OUT, "c16-lost.svg")


# ── 그림 2: 조각을 받을 때마다 "받음"으로 답해요 ──────────────────
fig, ax = frame(4)
lanes(ax, 4)
send(ax, 0, "1", hot=True)
send(ax, 1, "1 받음", back=True)
send(ax, 2, "2", hot=True)
send(ax, 3, "2 받음", back=True)
save(fig, OUT, "c16-ack.svg")


# ── 그림 3: 답이 오지 않으면 기다렸다가 다시 보내요 ────────────────
fig, ax = frame(5)
lanes(ax, 5)
send(ax, 0, "2", cut=True)
ax.add_patch(Rectangle((LX - 1.15, T(2.5)), 0.28, T(0) - T(2.5), fc=PINK, ec=RED, lw=1.4))
label(ax, LX - 1.25, (T(0) + T(2.5)) / 2, "타이머", fs=10, ha="right", color=RED, bold=True)
send(ax, 2.5, "2 다시", hot=True)
send(ax, 3.5, "2 받음", back=True)
save(fig, OUT, "c16-resend.svg")


# ── 그림 4: 친구 휴대폰의 칸. 2번 칸이 비었다가 채워져요 ───────────
fig, ax = canvas(6.4, 2.4, 10, 3.8)
for row, (name, filled, hot) in enumerate([("처음", [1, 3, 4], None), ("다시 받은 다음", [1, 2, 3, 4], 2)]):
    y = 2.5 - row * 1.5
    label(ax, 0.2, y + 0.4, name, fs=11, ha="left", bold=True)
    for k in range(1, 5):
        x = 3.6 + (k - 1) * 1.05
        if k in filled:
            chip(ax, x, y, k, hot=k == hot)
        else:
            chip(ax, x, y, k, blank=True)
save(fig, OUT, "c16-slots.svg")


# ── 그림 5: 답이 사라지면 같은 조각이 두 번 와요 ──────────────────
fig, ax = frame(5)
lanes(ax, 5)
send(ax, 0, "2")
send(ax, 1, "2 받음", back=True, cut=True)
ax.add_patch(Rectangle((LX - 1.15, T(2.5)), 0.28, T(0) - T(2.5), fc=PINK, ec=RED, lw=1.4))
label(ax, LX - 1.25, (T(0) + T(2.5)) / 2, "타이머", fs=10, ha="right", color=RED, bold=True)
send(ax, 2.5, "2 다시", hot=True)
label(ax, RX + 0.3, T(3.5), "2 또 옴 · 버림", fs=11, ha="left", color=RED, bold=True)
send(ax, 3.5, "2 받음", back=True)
save(fig, OUT, "c16-dup.svg")


# ── 그림 6: 하나씩 기다리기와 여러 개 먼저 보내기 ─────────────────
fig, ax = canvas(8.4, 5.4, 15, 9.6)
KK = 0.95


def TT(t):
    return 8.6 - t * KK


for col, (title, starts, done) in enumerate([("하나씩", [0, 2, 4, 6], 8), ("넷 먼저", [0, 0.1, 0.2, 0.3], 2.3)]):
    lx = 1.4 + col * 7.4
    rx = lx + 4.6
    label(ax, (lx + rx) / 2, 9.35, title, fs=12, bold=True)
    for x, n in [(lx, "나"), (rx, "친구")]:
        label(ax, x, 8.95, n, fs=10.5, color=INK)
        ax.plot([x, x], [TT(8.3), 8.75], color=INK, lw=1.4)
    for t in range(0, 9, 2):
        ax.plot([lx - 0.1, lx], [TT(t)] * 2, color=INK, lw=1)
        label(ax, lx - 0.25, TT(t), f"{t}초", fs=8.5, ha="right", color=INK)
    for k, s in enumerate(starts):
        arrow(ax, (lx, TT(s)), (rx, TT(s + 1)), color=RED, lw=1.8, ms=11)
        arrow(ax, (rx, TT(s + 1)), (lx, TT(s + 2)), color=GREY, lw=1.6, ms=10)
        if col == 0:
            label(ax, (lx + rx) / 2 - 0.4, (TT(s) + TT(s + 1)) / 2 + 0.3, str(k + 1), fs=10, color=RED, bold=True)
    if col == 1:
        label(ax, (lx + rx) / 2 - 0.6, (TT(0) + TT(1)) / 2 + 0.45, "1 2 3 4", fs=10, color=RED, bold=True)
    ax.plot([lx - 0.2, rx + 0.2], [TT(done)] * 2, color=RED, lw=1.4, ls="--")
    label(ax, rx + 0.3, TT(done), f"{done if col == 0 else '2초 남짓'}" + ("초" if col == 0 else ""),
          fs=11.5, ha="left", color=RED, bold=True)
save(fig, OUT, "c16-window.svg")

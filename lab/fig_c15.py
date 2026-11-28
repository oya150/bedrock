"""컴퓨터 15편 그림 만들기. 실행: python lab/fig_c15.py  → docs/computer/img/15/*.svg

예시는 11편의 휴대폰과 메시지 앱, 친구를 잇는다. 길 A(지연 1초, 1초에 조각 10개)와
길 B(지연 3초, 1초에 조각 50개)는 알아보기 쉽게 크게 잡은 예시 숫자다.
그림 안 글씨는 낱말과 숫자만 둔다. 내 메시지 조각만 빨강으로 칠한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("15", "computer")


def phone(ax, cx, y, h=1.4, name=None):
    w = h * 0.55
    ax.add_patch(FancyBboxPatch((cx - w / 2, y), w, h, boxstyle="round,pad=0.05", fc=PAPER, ec=INK, lw=1.8))
    ax.add_patch(Rectangle((cx - w / 2 + 0.1, y + 0.2), w - 0.2, h - 0.38, fc="white", ec=INK, lw=0.9))
    if name:
        label(ax, cx, y - 0.3, name, fs=10.5, color=INK)


def computer(ax, cx, cy, s=0.55, name=None, fc=NOTE):
    ax.add_patch(Rectangle((cx - s / 2, cy - s / 2), s, s * 0.75, fc=fc, ec=INK, lw=1.4))
    ax.add_patch(Rectangle((cx - s * 0.15, cy - s / 2 - 0.12), s * 0.3, 0.12, fc=INK, ec=INK))
    if name:
        label(ax, cx, cy - s / 2 - 0.4, name, fs=10.5, color=INK)


def server(ax, cx, y, h=1.5, name="서버"):
    w = h * 0.6
    box(ax, cx - w / 2, y, w, h, fc=LIGHT)
    for k in range(3):
        ax.plot([cx - w / 2 + 0.12, cx + w / 2 - 0.12], [y + h * (k + 1) / 4] * 2, color=INK, lw=1)
    label(ax, cx, y - 0.3, name, fs=10.5, color=INK)


def piece(ax, x, y, s=0.32, red=True, num=None):
    ax.add_patch(Rectangle((x, y), s, s, fc=RED if red else GREY, ec=RED if red else INK, lw=1))
    if num is not None:
        label(ax, x + s / 2, y + s / 2, str(num), fs=8, color="white", bold=True)


# ── 그림 1: 가까운 서버와 먼 서버. 조각 하나가 닿는 시간 ───────────────
fig, ax = canvas(7.6, 3.4, 13, 5.8)
for row, (n, t, end) in enumerate([(2, "1초", 6.0), (6, "3초", 12.2)]):
    y = 4.0 - row * 2.6
    phone(ax, 0.7, y - 0.6, 1.2, "나")
    xs = [1.4 + (end - 1.4) * (k + 1) / (n + 1) for k in range(n)]
    pts = [1.1] + xs + [end - 0.45]
    for a, b in zip(pts[:-1], pts[1:]):
        ax.plot([a + 0.3, b - 0.3], [y, y], color=GREY, lw=2)
    for x in xs:
        computer(ax, x, y)
    server(ax, end, y - 0.65, 1.3, "가까운 서버" if row == 0 else "먼 서버")
    piece(ax, pts[1] - 0.75, y + 0.35)
    arrow(ax, (1.3, y + 0.95), (end - 0.5, y + 0.95), color=RED, lw=1.6, ms=12)
    label(ax, (1.3 + end) / 2, y + 1.25, t, fs=13, color=RED, bold=True)
save(fig, OUT, "c15-latency.svg")


# ── 그림 2: 좁은 길과 넓은 길. 1초에 올릴 수 있는 조각 수 ─────────────
fig, ax = canvas(7.6, 3.6, 13, 6.2)
for row, (lanes, name, per) in enumerate([(1, "길 A", "1초에 10개"), (5, "길 B", "1초에 50개")]):
    top = 5.6 if row == 0 else 3.6
    lh = 0.5
    h = lanes * lh
    y0 = top - h
    label(ax, 0.2, top - h / 2, name, fs=12, ha="left", bold=True)
    ax.add_patch(Rectangle((1.6, y0), 8.6, h, fc=LIGHT, ec=INK, lw=1.4))
    for k in range(1, lanes):
        ax.plot([1.6, 10.2], [y0 + k * lh] * 2, color=GREY, lw=1, ls="--")
    for ln in range(lanes):
        for j in range(10):
            piece(ax, 1.85 + j * 0.82, y0 + ln * lh + 0.09, s=0.32)
    label(ax, 11.6, top - h / 2, per, fs=12, color=RED, bold=True)
save(fig, OUT, "c15-bandwidth.svg")


# ── 그림 3: 사진 100조각을 두 길로 보낼 때 걸리는 시간 ──────────────
fig, ax = canvas(7.6, 2.6, 13, 5.4)
ax.set_ylim(0.8, 5.4)
SX = 1.3     # 0초 자리
U = 0.85     # 1초 길이
label(ax, 0.2, 4.95, "사진 100조각", fs=11.5, ha="left", bold=True)
for row, (name, up, go, total) in enumerate([("길 A", 10, 1, "11초"), ("길 B", 2, 3, "5초")]):
    y = 3.6 - row * 1.5
    label(ax, 0.2, y + 0.3, name, fs=12, ha="left", bold=True)
    ax.add_patch(Rectangle((SX, y), up * U, 0.6, fc=NOTE, ec=INK, lw=1.3))
    label(ax, SX + up * U / 2, y + 0.3, f"올리기 {up}초", fs=10)
    ax.add_patch(Rectangle((SX + up * U, y), go * U, 0.6, fc=LIGHT, ec=INK, lw=1.3, hatch="//"))
    label(ax, SX + (up + go / 2) * U, y + 0.9, f"가는 길 {go}초", fs=10, color=INK)
    label(ax, SX + (up + go) * U + 0.25, y + 0.3, total, fs=13, ha="left",
          color=RED if row == 1 else "#222", bold=True)
ax.plot([SX, SX + 11 * U], [1.5, 1.5], color=INK, lw=1)
for s in range(0, 12):
    ax.plot([SX + s * U] * 2, [1.43, 1.57], color=INK, lw=1)
    if s % 5 == 0 or s == 11:
        label(ax, SX + s * U, 1.15, f"{s}초", fs=9.5, color=INK)
save(fig, OUT, "c15-photo-time.svg")


# ── 그림 4: 메시지와 사진, 어느 길이 빠른가 ───────────────────────
fig, ax = canvas(7.2, 2.8, 12, 4.6)
CW, RH = 3.0, 0.8
cols = [("길 A", "지연 1초 · 1초에 10개"), ("길 B", "지연 3초 · 1초에 50개")]
rows = [("메시지 1조각", ["1초", "3초"], 0), ("사진 100조각", ["11초", "5초"], 1)]
for c, (name, sub) in enumerate(cols):
    x = 4.2 + c * (CW + 0.3)
    label(ax, x + CW / 2, 4.15, name, fs=12, bold=True)
    label(ax, x + CW / 2, 3.7, sub, fs=9.5, color=INK)
for r, (name, vals, win) in enumerate(rows):
    y = 2.5 - r * (RH + 0.3)
    label(ax, 0.3, y + RH / 2, name, fs=11.5, ha="left")
    for c, v in enumerate(vals):
        cell(ax, 4.2 + c * (CW + 0.3), y, CW, RH, v, hot=c == win, fs=13)
save(fig, OUT, "c15-table.svg")


# ── 그림 5: 영상 통화에서 말이 겹쳐요 ────────────────────────────
fig, ax = canvas(6.4, 3.0, 11, 7.2)
ax.set_ylim(2.4, 7.2)
LX, RX = 2.2, 8.8
for x, n in [(LX, "나"), (RX, "친구")]:
    label(ax, x, 6.85, n, fs=12, bold=True)
    ax.plot([x, x], [2.6, 6.5], color=INK, lw=1.6)
T = lambda t: 6.3 - t * 1.6  # noqa: E731  초 → 세로 자리
arrow(ax, (LX, T(0)), (RX, T(1)), color=RED, lw=2.2, ms=14)
label(ax, (LX + RX) / 2 - 0.3, (T(0) + T(1)) / 2 + 0.35, "안녕", fs=12, color=RED, bold=True)
arrow(ax, (RX, T(0.5)), (LX, T(1.5)), color=INK, lw=2.2, ms=14)
label(ax, (LX + RX) / 2 + 0.3, (T(0.5) + T(1.5)) / 2 - 0.4, "뭐 해", fs=12, color=INK, bold=True)
for t in range(0, 3):
    ax.plot([LX - 0.12, LX], [T(t)] * 2, color=INK, lw=1)
    label(ax, LX - 0.35, T(t), f"{t}초", fs=9.5, ha="right", color=INK)
ax.add_patch(Rectangle((RX - 0.18, T(1.5)), 0.36, T(1) - T(1.5), fc=PINK, ec=RED, lw=1.5))
label(ax, RX + 0.35, (T(1) + T(1.5)) / 2, "겹침", fs=11, ha="left", color=RED, bold=True)
save(fig, OUT, "c15-call.svg")


# ── 그림 6: 붐비는 중간 컴퓨터 앞에서 줄을 서요 ───────────────────
fig, ax = canvas(7.6, 3.6, 13, 6.0)
for row, (others, wait) in enumerate([(0, "0초"), (20, "2초")]):
    y = 4.4 - row * 2.7
    label(ax, 0.2, y + 0.95, "한가할 때" if row == 0 else "붐빌 때", fs=11.5, ha="left", bold=True)
    computer(ax, 10.2, y + 0.15, s=1.0, name="중간 컴퓨터")
    arrow(ax, (10.85, y + 0.15), (12.3, y + 0.15), color=INK, lw=1.6, ms=12)
    label(ax, 11.6, y + 0.5, "1초에 10개", fs=9.5, color=INK)
    # 줄: 오른쪽이 앞
    xs = [9.3 - k * 0.38 for k in range(others)]
    for x in xs:
        piece(ax, x, y, s=0.3, red=False)
    rx = (xs[-1] - 0.5) if xs else 8.2
    piece(ax, rx, y, s=0.3, red=True)
    label(ax, rx + 0.15, y - 0.35, "나", fs=10, color=RED, bold=True)
    label(ax, rx + 0.15, y - 0.8, f"기다림 {wait}", fs=11, color=RED if row == 1 else INK, bold=row == 1)
    if others:
        label(ax, (xs[0] + xs[-1]) / 2 + 0.15, y + 0.6, f"{others}조각", fs=10, color=INK)
save(fig, OUT, "c15-queue.svg")

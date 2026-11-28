"""네트워크 2편 그림 만들기. 실행: python lab/fig_n02.py  → docs/network/img/02/*.svg

예시는 1편의 빵집 주문 앱. 빵집 서버(80번, 주문 화면)가 손님 휴대폰 브라우저(51000번)에 주문 페이지를 조각 다섯 개로 보낸다.
조각 번호는 1~5로 줄여 그린다(실제 번호는 바이트 위치). 4번 조각이 사라지는 장면을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조는 빨강 하나.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("02", "network")
PL, PR = 2.0, 9.0  # 사다리 그림의 휴대폰 줄, 서버 줄


def make(draw, name, w, h, xmax, ymax, ymin=0):
    fig, ax = canvas(w, h, xmax, ymax)
    ax.set_ylim(ymin, ymax)
    ax.add_patch(Rectangle((0, ymin), xmax, ymax - ymin, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def gap(ax, x, y, w, h, s="", color=RED):
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=color, lw=1.6, ls="--"))
    if s:
        label(ax, x + w / 2, y + h / 2, s, fs=12, color=color, bold=True)


# ── 1절: 보낸 차례와 도착한 차례 ──────────────────────────────────
def mess(ax):
    label(ax, 0.3, 3.35, "보낸 차례", fs=11, ha="left", bold=True)
    for k in range(5):
        cell(ax, 2.2 + k * 1.0, 3.05, 0.85, 0.6, str(k + 1), fs=12, hot=k == 3)
    label(ax, 0.3, 1.35, "도착한 차례", fs=11, ha="left", bold=True)
    for k, n in enumerate([1, 3, 5, 2]):
        cell(ax, 2.2 + k * 1.0, 1.05, 0.85, 0.6, str(n), fs=12)
    gap(ax, 2.2 + 4 * 1.0, 1.05, 0.85, 0.6, "✗")
    arrow(ax, (5.62, 2.95), (6.62, 1.75), color=RED, ms=12, lw=1.5)


# ── 사다리 그림 도구 ─────────────────────────────────────────────
def ladder(ax, top, bottom, left="휴대폰 51000", right="빵집 서버 80"):
    label(ax, PL, top + 0.45, left, fs=11, bold=True)
    label(ax, PR, top + 0.45, right, fs=11, bold=True)
    ax.plot([PL, PL], [bottom, top], color=INK, lw=1.6)
    ax.plot([PR, PR], [bottom, top], color=INK, lw=1.6)


def msg(ax, y, s, to_right, hot=False, drop=None, fs=10.5):
    """y 높이에서 출발해 0.55 아래로 내려가며 건너가는 화살표. drop=0~1 이면 그 지점에서 끊김."""
    a, b = (PL, PR) if to_right else (PR, PL)
    c = RED if hot else INK
    y2 = y - 0.55
    if drop is None:
        arrow(ax, (a, y), (b, y2), color=c, ms=12, lw=1.6)
    else:
        mx, my = a + (b - a) * drop, y + (y2 - y) * drop
        ax.plot([a, mx], [y, my], color=c, lw=1.6)
        label(ax, mx, my, "✗", fs=16, color=RED, bold=True)
    if drop is None:
        label(ax, (a + b) / 2, (y + y2) / 2 + 0.22, s, fs=fs, color=c, bold=hot)
    else:
        label(ax, a + (b - a) * drop / 2, y + 0.05, s, fs=fs, color=c, bold=hot)


# ── 2절: 세 번 인사 ─────────────────────────────────────────────
def shake(ax):
    ladder(ax, 3.6, 0.4)
    msg(ax, 3.3, "1  SYN", True, hot=True)
    msg(ax, 2.3, "2  SYN + ACK", False, hot=True)
    msg(ax, 1.3, "3  ACK", True, hot=True)


# ── 2절: 아무도 없는 포트로 인사 ───────────────────────────────────
def refused(ax):
    ladder(ax, 2.4, 0.4, right="빵집 서버 9000")
    msg(ax, 2.1, "SYN", True)
    msg(ax, 1.2, "RST", False, hot=True)


# ── 3절: 조각과 답 ──────────────────────────────────────────────
def ack(ax):
    ladder(ax, 4.0, -0.1)
    for k in range(3):
        y = 3.7 - k * 1.2
        msg(ax, y, f"조각 {k + 1}", False)
        msg(ax, y - 0.6, f"다음 {k + 2}", True, hot=True)


# ── 4절: 4번 조각이 사라짐 → 기다림 → 다시 보냄 ──────────────────────
def lost(ax):
    ladder(ax, 4.0, -0.1)
    msg(ax, 3.7, "조각 3", False)
    msg(ax, 3.1, "다음 4", True)
    msg(ax, 2.5, "조각 4", False, drop=0.45)
    # 서버 쪽 기다림
    ax.plot([PR + 0.25, PR + 0.4, PR + 0.4, PR + 0.25], [2.5, 2.5, 1.15, 1.15], color=RED, lw=1.6)
    label(ax, PR + 0.55, 1.82, "기다림", fs=10.5, ha="left", color=RED, bold=True)
    msg(ax, 1.15, "조각 4", False, hot=True)
    msg(ax, 0.55, "다음 6", True)


# ── 5절: 받는 쪽 칸 ────────────────────────────────────────────
def buffer(ax, step):
    label(ax, 0.3, 3.9, "브라우저", fs=11, ha="left", bold=True)
    box(ax, 2.0, 3.55, 6.6, 0.75, fc=NOTE)
    got = [1, 2, 3] if step == 1 else [1, 2, 3, 4, 5]
    for k, n in enumerate(got):
        cell(ax, 2.2 + k * 0.85, 3.65, 0.7, 0.55, str(n), fs=11, hot=step == 2 and n >= 4)
    label(ax, 0.3, 1.55, "받는 칸", fs=11, ha="left", bold=True)
    for k in range(5):
        n = k + 1
        x = 2.2 + k * 1.0
        if n <= 3:
            ax.add_patch(Rectangle((x, 1.25), 0.85, 0.6, fill=False, ec=GREY, lw=1.0, ls="--"))
        elif step == 1 and n == 4:
            gap(ax, x, 1.25, 0.85, 0.6, "?")
        elif step == 1 and n == 5:
            cell(ax, x, 1.25, 0.85, 0.6, "5", fs=12)
            label(ax, x + 0.42, 0.85, "기다림", fs=10, color=INK)
        else:
            ax.add_patch(Rectangle((x, 1.25), 0.85, 0.6, fill=False, ec=GREY, lw=1.0, ls="--"))
    if step == 1:
        arrow(ax, (3.8, 2.0), (3.8, 3.45), color=GREY, ms=11, lw=1.3)
    else:
        arrow(ax, (6.0, 2.0), (5.3, 3.45), color=RED, ms=13, lw=1.7)
        cell(ax, 9.3, 1.25, 0.85, 0.6, "4", hot=True, fs=12)
        arrow(ax, (9.25, 1.7), (5.65, 1.9), color=RED, ms=12, lw=1.5, rad=0.3)


# ── 6절: 프로그램이 보는 것, 운영체제가 하는 일 ──────────────────────
def layers(ax):
    label(ax, 0.3, 4.15, "브라우저", fs=11, ha="left", bold=True)
    cell(ax, 2.2, 3.85, 7.9, 0.6, "주문 페이지", fs=12)
    ax.plot([0.3, 10.2], [3.35, 3.35], color=GREY, lw=1.0, ls="--")
    label(ax, 0.3, 2.75, "운영체제", fs=11, ha="left", bold=True)
    label(ax, 0.3, 2.35, "TCP", fs=11, ha="left", color=RED, bold=True)
    for k, s in enumerate(["인사", "번호", "답", "다시 보내기", "차례 맞추기"]):
        cell(ax, 2.2 + k * 1.6, 2.25, 1.5, 0.6, s, fs=10, hot=True)
    arrow(ax, (6.05, 2.95), (6.05, 3.75), color=INK, ms=12, lw=1.4)


if __name__ == "__main__":
    make(mess, "n02-mess.svg", 5.4, 2.6, 8, 4.0)
    make(shake, "n02-shake.svg", 6.0, 3.0, 11, 4.4)
    make(refused, "n02-refused.svg", 6.0, 2.0, 11, 3.0)
    make(ack, "n02-ack.svg", 6.0, 3.9, 11, 4.7, ymin=-0.3)
    make(lost, "n02-lost.svg", 6.4, 3.9, 11.5, 4.7, ymin=-0.3)
    make(lambda ax: buffer(ax, 1), "n02-buffer-1.svg", 6.6, 2.6, 10.5, 4.6, ymin=0.5)
    make(lambda ax: buffer(ax, 2), "n02-buffer-2.svg", 6.6, 2.6, 10.5, 4.6, ymin=0.5)
    make(layers, "n02-layers.svg", 6.6, 1.9, 10.5, 4.6, ymin=1.9)

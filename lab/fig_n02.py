"""네트워크 2편 그림 만들기. 실행: python lab/fig_n02.py  → docs/network/img/02/*.svg

예시는 이 편 안에서만 쓴다. 노트북(58846번)이 서버(443번)에 5000바이트를 보낸다.
1000바이트씩 패킷 다섯 개, 패킷 k에는 (k-1)*1000번 바이트부터 담긴다. 패킷 4(번호 3000)가 사라진다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "패킷이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("02", "network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.2, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def pkt(ax, x, y, s, hot=False, dash=False, w=0.9, h=0.8, mono=False):
    ec = RED if hot else INK
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot and not dash else ("white" if dash else PAPER),
                           ec=ec, lw=2.0 if hot else 1.2, ls="--" if dash else "-"))
    label(ax, x + w / 2, y + h / 2, s, fs=11.5 if not mono else 10.5, color=RED if hot else "#222", bold=hot,
          family=MONO if mono else None)


# ── 그림 1: 보낸 차례와 도착한 차례 ──────────────────────────────────
def mess(ax):
    label(ax, 0.1, 3.0, "보낸 차례", fs=11, ha="left", bold=True)
    for k in range(5):
        pkt(ax, 2.2 + k * 1.1, 2.6, str(k + 1), hot=(k == 3))
    label(ax, 0.1, 1.0, "도착한 차례", fs=11, ha="left", bold=True)
    for k, s in enumerate(["1", "3", "5", "2"]):
        pkt(ax, 2.2 + k * 1.1, 0.6, s)
    pkt(ax, 2.2 + 4 * 1.1, 0.6, "", hot=True, dash=True)
    cross(ax, 2.2 + 4 * 1.1 + 0.45, 1.0, r=0.25)
    label(ax, 7.9, 1.0, "4 없음", fs=11, ha="left", color=RED, bold=True)


# ── 그림 2: 3방향 핸드셰이크 ─────────────────────────────────────────
def lanes(ax, top, bottom, left="노트북  58846", right="서버  443", lx=2.0, rx=8.0):
    box(ax, lx - 1.2, top, 2.4, 0.7, fc=PAPER, ec=INK, lw=1.5)
    label(ax, lx, top + 0.35, left, fs=11, bold=True)
    box(ax, rx - 1.2, top, 2.4, 0.7, fc=PAPER, ec=INK, lw=1.5)
    label(ax, rx, top + 0.35, right, fs=11, bold=True)
    ax.plot([lx, lx], [bottom, top - 0.05], color=GREY, lw=2)
    ax.plot([rx, rx], [bottom, top - 0.05], color=GREY, lw=2)


def shake(ax):
    lx, rx = 2.0, 8.0
    lanes(ax, 4.6, 0.3)
    steps = [(lx, rx, 4.0, "1  SYN"), (rx, lx, 2.7, "2  SYN-ACK"), (lx, rx, 1.4, "3  ACK")]
    for a, b, y, s in steps:
        arrow(ax, (a, y), (b, y - 0.8), color=RED, ms=14, lw=2.0)
        label(ax, (a + b) / 2, y - 0.4 + 0.42, s, fs=11, color=RED, bold=True, family=MONO)


# ── 그림 3: 답이 오지 않은 3000번을 다시 보낸다 ───────────────────────
def lost(ax):
    lx, rx = 2.0, 8.0
    lanes(ax, 6.6, 0.2)

    def send(y, s, hot=False):
        arrow(ax, (lx, y), (rx, y - 0.45), color=RED if hot else INK, ms=12, lw=2.0 if hot else 1.5)
        label(ax, 3.9, y + 0.12, s, fs=10.5, color=RED if hot else "#222", bold=hot)

    def ack(y, s):
        arrow(ax, (rx, y), (lx, y - 0.45), color=INK, ms=12, lw=1.5)
        label(ax, 6.1, y + 0.12, s, fs=10.5, family=MONO)

    send(6.1, "번호 2000")
    ack(5.5, "ACK 3000")
    # 번호 3000은 가다 사라진다
    ax.plot([lx, 5.0], [4.8, 4.8 - 0.45 * 3.0 / 6.0], color=INK, lw=1.5)
    cross(ax, 5.25, 4.8 - 0.45 * 3.25 / 6.0)
    label(ax, 3.3, 4.92, "번호 3000", fs=10.5)
    send(4.1, "번호 4000")
    ack(3.5, "ACK 3000")
    # 기다림 괄호
    ax.plot([1.55, 1.4, 1.4, 1.55], [4.75, 4.75, 2.45, 2.45], color=RED, lw=2)
    label(ax, 1.25, 3.6, "기다림", fs=10.5, color=RED, bold=True, ha="right")
    send(2.3, "번호 3000", hot=True)
    label(ax, 5.3, 2.45, "재전송", fs=10, color=RED, bold=True)
    ack(1.4, "ACK 5000")


# ── 그림 4: 받은 쪽은 3000번이 올 때까지 4000번을 쥐고 기다린다 ─────────
def held(ax, x, y, s, hot=False, dash=False):
    pkt(ax, x, y, s, hot=hot, dash=dash, w=1.9, h=0.7, mono=True)


def layer(ax, y, name, w, fc):
    box(ax, 0.2, y, w, 0.85, fc=fc, ec=INK, lw=1.3)
    label(ax, 0.4, y + 0.42, name, fs=10.5, ha="left", color=INK)


def hold(ax):
    # 위: 3000번이 오기 전
    label(ax, 0.1, 5.7, "3000번이 오기 전", fs=11, ha="left", bold=True)
    layer(ax, 4.5, "프로그램", 8.3, "white")
    held(ax, 1.9, 4.57, "0~2999")
    layer(ax, 3.45, "운영체제", 8.3, LIGHT)
    held(ax, 3.95, 3.52, "3000~3999", hot=True, dash=True)
    label(ax, 4.9, 3.1, "아직 안 옴", fs=10, color=RED, bold=True)
    held(ax, 6.0, 3.52, "4000~4999")
    label(ax, 8.65, 3.87, "기다림", fs=10.5, ha="left", color=RED, bold=True)
    # 아래: 3000번이 온 뒤
    label(ax, 0.1, 2.45, "3000번이 온 뒤", fs=11, ha="left", bold=True)
    layer(ax, 1.25, "프로그램", 8.3, "white")
    held(ax, 1.9, 1.32, "0~2999")
    held(ax, 3.95, 1.32, "3000~3999", hot=True)
    held(ax, 6.0, 1.32, "4000~4999", hot=True)
    layer(ax, 0.2, "운영체제", 8.3, LIGHT)


if __name__ == "__main__":
    make(mess, "n02-mess.svg", 9.6, 0.3, 3.7)
    make(shake, "n02-shake.svg", 10.0, 0.1, 5.5)
    make(lost, "n02-lost.svg", 10.0, 0.0, 7.5)
    make(hold, "n02-hold.svg", 9.8, 0.0, 6.0)

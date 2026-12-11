"""네트워크 1편 그림 만들기. 실행: python lab/fig_n01.py  → docs/network/img/01/*.svg

예시는 이 편 안에서만 쓴다. 노트북(198.51.100.7)이 서버(203.0.113.10)에 연결한다.
서버에는 웹 서버(443), 데이터베이스(5432), 원격 접속(22)이 떠 있다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "패킷이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("01", "network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, w=1.9, h=0.8):
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True)


def prog(ax, x, y, port, name, w=3.4, h=0.7, hot=False, dash=False):
    """서버 안 프로그램 한 줄: 왼쪽에 포트 번호, 오른쪽에 프로그램 이름."""
    ec = RED if hot else (GREY if dash else INK)
    fc = PINK if hot else "white"
    lw = 2.0 if hot else 1.2
    ls = "--" if dash else "-"
    ax.add_patch(Rectangle((x, y), 1.3, h, fc=fc, ec=ec, lw=lw, ls=ls))
    label(ax, x + 0.65, y + h / 2, port, fs=11, family=MONO, color=RED if hot else "#222", bold=hot)
    ax.add_patch(Rectangle((x + 1.3, y), w - 1.3, h, fc=fc, ec=ec, lw=lw, ls=ls))
    label(ax, x + 1.3 + (w - 1.3) / 2, y + h / 2, name, fs=11,
          color=RED if hot else ("#999" if dash else "#222"), bold=hot)


def cross(ax, x, y, r=0.2, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def server_box(ax, x, y, w, h, title):
    box(ax, x, y, w, h, fc="white", ec=INK, lw=1.6)
    label(ax, x + w / 2, y + h - 0.3, title, fs=11, bold=True)


# ── 그림 1: 패킷은 서버 컴퓨터까지만 온다 ────────────────────────────
def where(ax):
    node(ax, 0.2, 1.6, "노트북")
    label(ax, 1.15, 1.25, "198.51.100.7", fs=10, family=MONO, color=INK)
    box(ax, 3.0, 2.55, 2.4, 0.6, fc="white", ec=INK, lw=1.3)
    label(ax, 4.2, 2.85, "203.0.113.10", fs=10, family=MONO)
    label(ax, 4.2, 3.45, "패킷", fs=10, color=INK)
    arrow(ax, (2.2, 2.0), (6.6, 2.0), color=RED, ms=14, lw=2.0)
    label(ax, 6.25, 2.5, "?", fs=22, color=RED, bold=True)
    server_box(ax, 6.7, 0.3, 4.2, 3.6, "서버  203.0.113.10")
    for k, name in enumerate(["웹 서버", "데이터베이스", "원격 접속"]):
        box(ax, 7.2, 2.5 - k * 0.95, 3.2, 0.65, fc=PAPER, ec=INK, lw=1.2)
        label(ax, 8.8, 2.825 - k * 0.95, name, fs=11)


# ── 그림 2: 운영체제가 포트 번호를 보고 건넨다 ────────────────────────
def ports(ax):
    node(ax, 0.2, 2.0, "노트북")
    box(ax, 2.5, 2.95, 3.6, 0.6, fc="white", ec=INK, lw=1.3)
    label(ax, 4.3, 3.25, "203.0.113.10:443", fs=10, family=MONO)
    label(ax, 4.3, 3.85, "패킷", fs=10, color=INK)
    server_box(ax, 6.5, 0.2, 6.0, 4.3, "서버  203.0.113.10")
    box(ax, 6.8, 0.6, 1.4, 3.2, fc=PAPER, ec=INK, lw=1.2)
    label(ax, 7.5, 2.2, "운영\n체제", fs=11)
    arrow(ax, (2.2, 2.4), (6.75, 2.4), color=RED, ms=14, lw=2.0)
    rows = [("443", "웹 서버", True), ("5432", "데이터베이스", False), ("22", "원격 접속", False)]
    for k, (p, name, hot) in enumerate(rows):
        y = 2.9 - k * 1.05
        prog(ax, 8.7, y, p, name, hot=hot)
        if hot:
            arrow(ax, (8.25, y + 0.35), (8.65, y + 0.35), color=RED, ms=12, lw=2.0)
        else:
            ax.plot([8.25, 8.7], [y + 0.35, y + 0.35], color=GREY, lw=1.2)


# ── 그림 3: 답은 보내는 곳과 받는 곳을 바꿔 적는다 ────────────────────
def addr(ax, x, y, ip, port, hot=False):
    box(ax, x, y, 3.6, 0.65, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.0 if hot else 1.2)
    label(ax, x + 1.8, y + 0.325, f"{ip}:{port}", fs=10.5, family=MONO, color=RED if hot else "#222", bold=hot)


def reply(ax):
    label(ax, 3.1, 4.0, "보내는 곳", fs=10.5, color=INK)
    label(ax, 8.95, 4.0, "받는 곳", fs=10.5, color=INK)
    label(ax, 0.1, 3.125, "요청", fs=11, ha="left", bold=True)
    addr(ax, 1.3, 2.8, "198.51.100.7", "58846")
    arrow(ax, (5.05, 3.125), (6.95, 3.125), ms=12, lw=1.6)
    addr(ax, 7.15, 2.8, "203.0.113.10", "443")
    label(ax, 0.1, 1.425, "답", fs=11, ha="left", bold=True)
    addr(ax, 1.3, 1.1, "203.0.113.10", "443")
    arrow(ax, (5.05, 1.425), (6.95, 1.425), ms=12, lw=1.6)
    addr(ax, 7.15, 1.1, "198.51.100.7", "58846", hot=True)
    # 요청의 보내는 곳이 답의 받는 곳으로 옮겨 간다
    ax.plot([3.1, 3.1, 8.95, 8.95], [2.75, 2.25, 2.25, 1.85], color=RED, lw=1.4, ls="--")


# ── 그림 4: 같은 포트를 또 맡으면 사용 중, 아무도 없으면 거절 ─────────
def busy(ax):
    label(ax, 2.9, 4.0, "같은 포트 두 번", fs=11, bold=True)
    box(ax, 0.3, 1.0, 5.2, 2.6, fc="white", ec=INK, lw=1.4)
    prog(ax, 0.6, 2.6, "18011", "서버 프로그램", w=4.4)
    prog(ax, 0.6, 1.3, "18011", "새 프로그램", w=4.4, hot=True)
    cross(ax, 5.25, 1.65)
    label(ax, 2.9, 0.55, "Address already in use", fs=10, family=MONO, color=RED, bold=True)

    ax.plot([6.2, 6.2], [0.3, 4.2], color=GREY, lw=1.2, ls="--")

    label(ax, 10.4, 4.0, "아무도 없는 포트", fs=11, bold=True)
    box(ax, 8.1, 1.0, 4.6, 2.6, fc="white", ec=INK, lw=1.4)
    prog(ax, 8.4, 2.6, "18011", "서버 프로그램", w=4.0)
    prog(ax, 8.4, 1.3, "18019", "(없음)", w=4.0, dash=True)
    arrow(ax, (6.5, 1.65), (7.6, 1.65), color=RED, ms=12, lw=2.0)
    cross(ax, 7.85, 1.65)
    label(ax, 10.4, 0.55, "Connection refused", fs=10, family=MONO, color=RED, bold=True)


if __name__ == "__main__":
    make(where, "n01-where.svg", 11.2, 0.0, 4.2)
    make(ports, "n01-ports.svg", 12.7, 0.0, 4.8)
    make(reply, "n01-reply.svg", 10.9, 0.8, 4.3)
    make(busy, "n01-busy.svg", 13.0, 0.2, 4.3)

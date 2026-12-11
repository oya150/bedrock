"""네트워크 3편(UDP) 그림 만들기. 실행: python lab/fig_n03.py  → docs/network/img/03/*.svg

예시는 이 편 안에서만 쓴다. 브라우저가 DNS 서버에 example.com의 주소를 묻는 장면과
영상 통화에서 장면 하나가 빠지는 장면이다.
그림 안 글씨는 낱말과 숫자만 둔다. 주소는 문서용 예약 주소다. 강조색은 빨강 하나.
화살표는 이 편에서 "패킷이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, w=2.4, h=0.75):
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True)


def lifeline(ax, x, ytop, ybot):
    ax.plot([x, x], [ytop, ybot], color=GREY, lw=1.4, ls="--")


def msg(ax, xa, xb, y, s, hot=False):
    """xa에서 xb로 가는 패킷 하나. 조금 기울여 시간이 흐르는 것을 보인다."""
    color = RED if hot else INK
    arrow(ax, (xa, y), (xb, y - 0.35), color=color, lw=2.0 if hot else 1.5, ms=13)
    label(ax, (xa + xb) / 2, y + 0.05, s, fs=10.5, color=color, bold=hot, family=MONO)


# ── 그림 1: TCP는 인사 셋 다음에 묻고 UDP는 바로 묻는다 ────────────────
def handshake(ax):
    for x0, title in [(0.2, "TCP"), (7.4, "UDP")]:
        label(ax, x0 + 2.75, 7.75, title, fs=13, bold=True, color=RED if title == "UDP" else "#222")
        node(ax, x0, 6.75, "브라우저", w=2.0)
        node(ax, x0 + 3.5, 6.75, "DNS 서버", w=2.0)
        lifeline(ax, x0 + 1.0, 6.7, 1.4)
        lifeline(ax, x0 + 4.5, 6.7, 1.4)
    a, b = 1.2, 4.7
    msg(ax, a, b, 6.2, "SYN")
    msg(ax, b, a, 5.2, "SYN-ACK")
    msg(ax, a, b, 4.2, "ACK")
    msg(ax, a, b, 3.2, "example.com?", hot=True)
    msg(ax, b, a, 2.2, "203.0.113.10", hot=True)
    a, b = 8.4, 11.9
    msg(ax, a, b, 6.2, "example.com?", hot=True)
    msg(ax, b, a, 5.2, "203.0.113.10", hot=True)
    label(ax, 0.2 + 2.75, 0.9, "화살표 5개", fs=11.5, color=INK)
    label(ax, 7.4 + 2.75, 0.9, "화살표 2개", fs=11.5, color=RED, bold=True)
    ax.plot([6.75, 6.75], [0.6, 8.0], color=LIGHT, lw=1.2)


# ── 그림 2: UDP가 패킷 앞에 붙이는 것은 넷뿐이다 ──────────────────────
def header(ax):
    def part(x, w, top, rows, hot=()):
        label(ax, x + w / 2, 3.0, top, fs=11.5, bold=True, color=INK)
        h = 2.4 / len(rows)
        for i, (name, value) in enumerate(rows):
            y = 2.6 - (i + 1) * h
            is_hot = i in hot
            ax.add_patch(Rectangle((x, y), w, h, fc=PINK if is_hot else NOTE,
                                   ec=RED if is_hot else INK, lw=2.0 if is_hot else 1.2))
            color = RED if is_hot else "#222"
            if not name:
                label(ax, x + w / 2, y + h / 2, value, fs=10.5, color=color, family=MONO)
                continue
            label(ax, x + 0.15, y + h / 2, name, fs=10.5, ha="left", color=color, bold=is_hot)
            label(ax, x + w - 0.15, y + h / 2, value, fs=10.5, ha="right", color=color,
                  bold=is_hot, family=MONO)

    part(0.2, 4.5, "IP", [("받는 주소", "192.168.0.1"), ("보내는 주소", "192.168.0.7")])
    part(5.0, 3.3, "UDP", [("보내는 포트", "50000"), ("받는 포트", "53"), ("길이", "20"), ("체크섬", "…")],
         hot=(0, 1))
    part(8.6, 2.6, "내용", [("", "example.com?")])
    ax.plot([0.2, 11.2], [-0.05, -0.05], color=GREY, lw=1.0)
    label(ax, 5.7, -0.4, "패킷 하나", fs=11, color=INK)


# ── 그림 3: 빠진 장면을 기다리면 멈추고 건너뛰면 제때 나온다 ───────────
def video(ax):
    w, gap = 0.95, 0.1

    def row(y, title, items, hot=()):
        label(ax, 2.0, y + 0.35, title, fs=11.5, ha="right", bold=True)
        for i, s in enumerate(items):
            x = 2.3 + i * (w + gap)
            is_hot = i in hot
            ax.add_patch(Rectangle((x, y), w, 0.7, fc=PINK if is_hot else NOTE,
                                   ec=RED if is_hot else INK, lw=2.0 if is_hot else 1.2))
            label(ax, x + w / 2, y + 0.35, s, fs=11.5, color=RED if is_hot else "#222", bold=is_hot)

    row(4.6, "보낸 장면", ["1", "2", "3", "4", "5", "6"])
    row(3.6, "도착", ["1", "2", "✗", "4", "5", "6"], hot=(2,))
    row(2.1, "기다리면", ["1", "2", "멈춤", "멈춤", "3", "4", "5", "6"], hot=(2, 3))
    row(1.1, "건너뛰면", ["1", "2", "2", "4", "5", "6"], hot=(2,))
    for i in range(8):
        x = 2.3 + i * (w + gap) + w / 2
        label(ax, x, 0.5, str(i + 1), fs=9.5, color=INK)
    ax.plot([2.3, 2.3 + 8 * (w + gap) - gap], [0.8, 0.8], color=INK, lw=1.0)
    label(ax, 2.0, 0.5, "화면 차례", fs=10, ha="right", color=INK)
    ax.plot([0.1, 10.8], [3.2, 3.2], color=LIGHT, lw=1.2)


if __name__ == "__main__":
    make(handshake, "n03-handshake.svg", 13.0, 0.5, 8.1)
    make(header, "n03-header.svg", 11.4, -0.7, 3.3)
    make(video, "n03-video.svg", 11.0, 0.2, 5.5)

"""서버 네트워크 2편 그림 만들기. 실행: python lab/fig_sn02.py  → docs/server-network/img/02/*.svg

예시는 이 편 안에서만 쓴다. 집 안 노트북 192.168.0.23 이 공유기 198.51.100.7 을 거쳐
서버 203.0.113.10:443 에 요청한다. 공유기는 바깥 포트 40001(둘째 노트북은 40002)을 고른다.
클라우드 예시: 웹 서버 10.0.0.11, 데이터베이스 10.0.0.21, NAT 게이트웨이 203.0.113.20, 결제 API 203.0.113.50.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "패킷이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch  # noqa: E402

OUT = outdir("02", "server-network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, addr=None, w=2.6, h=1.1, hot=False, dim=False):
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else PAPER), ec=ec, lw=2.0 if hot else 1.6)
    color = RED if hot else (GREY if dim else "#222")
    if addr is None:
        label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True, color=color)
    else:
        label(ax, x + w / 2, y + h * 0.68, name, fs=11.5, bold=True, color=color)
        label(ax, x + w / 2, y + h * 0.3, addr, fs=10, family=MONO, color=color)


def cross(ax, x, y, r=0.2):
    ax.plot([x - r, x + r], [y - r, y + r], color=RED, lw=3)
    ax.plot([x - r, x + r], [y + r, y - r], color=RED, lw=3)


def pair(ax, x, y, key, val, hot=False, gap=0.95):
    """한글 낱말 + 고정폭 주소 한 줄. 한글은 본문 글꼴, 주소는 고정폭."""
    label(ax, x, y, key, fs=10.5, ha="left", color=RED if hot else "#222", bold=hot)
    label(ax, x + gap, y, val, fs=10.5, ha="left", family=MONO, color=RED if hot else "#222", bold=hot)


def table(ax, x, y, rows, hot=(), w=5.6):
    """NAT 표. rows = [(바깥 포트, 안쪽 주소:포트)]."""
    h = 0.55 * len(rows) + 0.55
    box(ax, x, y, w, h, fc=NOTE, ec=INK, lw=1.2, round_=False)
    label(ax, x + 0.2, y + h - 0.3, "NAT 표", fs=10, ha="left", color=INK, bold=True)
    for k, (outer, inner) in enumerate(rows):
        yy = y + h - 0.85 - 0.55 * k
        hot_ = k in hot
        label(ax, x + 0.3, yy, f"{outer} → {inner}", fs=10.5, ha="left", family=MONO,
              color=RED if hot_ else "#222", bold=hot_)


# ── 그림 1: 두 집이 같은 사설 주소를 쓴다 ───────────────────────────
def same(ax):
    for x, name, pub in [(0.2, "집 A", "198.51.100.7"), (8.6, "집 B", "203.0.113.60")]:
        box(ax, x, 0.2, 4.6, 3.6, fc="white", ec=GREY, lw=1.3)
        label(ax, x + 0.3, 3.45, name, fs=11, ha="left", color=INK, bold=True)
        node(ax, x + 1.0, 2.0, "공유기", pub)
        node(ax, x + 1.0, 0.5, "노트북", "192.168.0.23", hot=True)
        ax.plot([x + 2.3, x + 2.3], [1.65, 1.95], color=INK, lw=1.6)
    box(ax, 5.6, 2.15, 2.2, 0.8, fc=LIGHT, ec=GREY, lw=1.3)
    label(ax, 6.7, 2.55, "인터넷", fs=11.5, bold=True)
    ax.plot([3.9, 5.5], [2.55, 2.55], color=INK, lw=1.6)
    ax.plot([7.9, 9.5], [2.55, 2.55], color=INK, lw=1.6)


# ── 그림 2: 나가는 패킷의 보내는 쪽을 바꾸고 표에 적는다 ──────────────
def going_out(ax):
    node(ax, 0.3, 4.3, "노트북", "192.168.0.23")
    node(ax, 5.3, 4.3, "공유기", "198.51.100.7", hot=True)
    node(ax, 10.3, 4.3, "서버", "203.0.113.10")
    arrow(ax, (3.05, 4.85), (5.15, 4.85), ms=12, lw=1.6)
    arrow(ax, (8.05, 4.85), (10.15, 4.85), ms=12, lw=1.6)
    for x, title, src, hot in [(0.3, "들어온 패킷", "192.168.0.23:51000", False),
                               (7.4, "내보낸 패킷", "198.51.100.7:40001", True)]:
        box(ax, x, 1.75, 5.5, 2.0, fc=NOTE, ec=INK, lw=1.2, round_=False)
        label(ax, x + 0.25, 3.4, title, fs=10, ha="left", color=INK, bold=True)
        pair(ax, x + 0.25, 2.8, "보냄", src, hot=hot)
        pair(ax, x + 0.25, 2.2, "받음", "203.0.113.10:443")
    arrow(ax, (5.9, 2.75), (7.3, 2.75), ms=13, lw=1.8, color=RED)
    table(ax, 4.0, 0.0, [("40001", "192.168.0.23:51000")], hot=(0,))


# ── 그림 3: 답은 표에서 찾아 돌려주고 표에 없는 연결은 버린다 ──────────
def reply(ax):
    node(ax, 0.2, 3.6, "노트북", "192.168.0.23")
    node(ax, 0.2, 1.9, "노트북", "192.168.0.24")
    node(ax, 5.3, 2.75, "공유기", "198.51.100.7")
    node(ax, 10.6, 3.6, "서버", "203.0.113.10")
    node(ax, 10.6, 1.9, "낯선 컴퓨터", hot=True)
    # 서버의 답: 40001
    arrow(ax, (10.45, 4.15), (8.05, 3.5), ms=12, lw=1.6)
    label(ax, 9.25, 4.15, "40001", fs=10.5, family=MONO, bold=True)
    arrow(ax, (5.15, 3.5), (2.95, 4.15), ms=12, lw=1.6)
    label(ax, 4.05, 4.15, "51000", fs=10.5, family=MONO, bold=True)
    # 낯선 컴퓨터: 40003 은 표에 없다
    ax.add_patch(FancyArrowPatch((10.45, 2.45), (8.35, 3.0), arrowstyle="-", color=RED, lw=1.8))
    cross(ax, 8.3, 3.0)
    label(ax, 9.4, 2.35, "40003", fs=10.5, family=MONO, color=RED, bold=True)
    label(ax, 9.4, 1.95, "표에 없음", fs=10, color=RED, bold=True)
    table(ax, 3.9, 0.0, [("40001", "192.168.0.23:51000"), ("40002", "192.168.0.24:51000")], hot=(0,))
    ax.plot([6.6, 6.6], [1.67, 2.7], color=INK, lw=1.2)


# ── 그림 4: 클라우드 안 서버들은 NAT 게이트웨이로만 밖에 나간다 ─────────
def servers(ax):
    box(ax, 2.7, 0.2, 8.4, 4.0, fc="white", ec=GREY, lw=1.3)
    label(ax, 2.95, 3.9, "클라우드", fs=10.5, ha="left", color=INK, bold=True)
    label(ax, 4.25, 3.9, "10.0.0.x", fs=10.5, ha="left", color=INK, family=MONO)
    node(ax, 0.1, 2.3, "사용자", w=2.2)
    node(ax, 3.0, 2.3, "입구", w=2.2)
    node(ax, 5.8, 2.3, "웹 서버", "10.0.0.11", w=2.2)
    node(ax, 8.6, 2.3, "NAT 게이트웨이", "203.0.113.20", w=2.3, hot=True)
    node(ax, 5.8, 0.5, "데이터베이스", "10.0.0.21", w=2.2)
    node(ax, 11.6, 2.3, "결제 API", "203.0.113.50", w=2.2)
    arrow(ax, (2.4, 2.85), (2.9, 2.85), ms=11, lw=1.5, color=INK)
    arrow(ax, (5.3, 2.85), (5.7, 2.85), ms=11, lw=1.5, color=INK)
    arrow(ax, (8.1, 2.85), (8.5, 2.85), ms=12, lw=2.0, color=RED)
    arrow(ax, (11.0, 2.85), (11.5, 2.85), ms=12, lw=2.0, color=RED)
    ax.plot([6.9, 6.9], [1.65, 2.25], color=INK, lw=1.2)
    node(ax, 0.1, 0.5, "낯선 컴퓨터", w=2.2, dim=True)
    ax.plot([2.4, 2.55], [1.05, 1.05], color=GREY, lw=1.8, ls="--")
    cross(ax, 2.7, 1.05)


if __name__ == "__main__":
    make(same, "sn02-same.svg", 13.4, 4.0)
    make(going_out, "sn02-out.svg", 13.1, 5.6, y0=-0.2)
    make(reply, "sn02-reply.svg", 13.4, 4.9, y0=-0.2)
    make(servers, "sn02-servers.svg", 14.0, 4.4)

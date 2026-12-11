"""쿠버네티스 19편 그림 만들기. 실행: python lab/fig_k8s19.py  → docs/kubernetes/img/19/*.svg

예시는 이 편 안에서만 쓴다. 노드 A(192.168.0.11)의 웹 서버 파드 web 10.1.0.4,
같은 노드의 cache 파드 10.1.0.6, 노드 B(192.168.0.12)의 데이터베이스 파드 db 10.1.1.5.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 패킷이 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("19", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, w, h, name, addr=None):
    """노드: 이름 라벨을 단 큰 둥근 네모."""
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + 0.25, y + h - 0.35, name, fs=11.5, ha="left", bold=True)
    if addr:
        label(ax, x + w - 0.25, y + h - 0.35, addr, fs=10, ha="right", family=MONO, color=INK)


def pod(ax, x, y, w, h, name, sub, hot=False):
    """파드: 이름 라벨을 단 둥근 네모. 아래 줄은 주소(고정폭)."""
    box(ax, x, y, w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.0 if hot else 1.5)
    c = RED if hot else "#222"
    label(ax, x + w / 2, y + h * 0.68, name, fs=11.5, color=c, bold=True, family=MONO)
    label(ax, x + w / 2, y + h * 0.3, sub, fs=10.5, color=c, family=MONO)


def packet(ax, x, y, w, h, s, hot=False, fs=10.5, mono=True):
    """패킷이나 카드: 네모 안에 한 줄."""
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.8 if hot else 1.3))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else "#222", bold=hot,
          family=MONO if mono else None)


# ── 그림 1: 노드 네트워크는 192.168.0.x만 아는데 web은 10.1.1.5로 보낸다 ──
def opening(ax):
    node(ax, 0.3, 1.5, 5.4, 3.4, "노드 A", "192.168.0.11")
    node(ax, 7.3, 1.5, 5.4, 3.4, "노드 B", "192.168.0.12")
    pod(ax, 1.0, 2.1, 2.8, 1.4, "web", "10.1.0.4")
    pod(ax, 9.2, 2.1, 2.8, 1.4, "db", "10.1.1.5")
    for cx in (3.0, 10.0):
        ax.plot([cx, cx], [1.42, 0.75], color=INK, lw=1.6)
    ax.plot([3.0, 10.0], [0.75, 0.75], color=INK, lw=1.6)
    label(ax, 6.5, 0.35, "노드 네트워크", fs=11, color=INK)
    arrow(ax, (3.9, 2.8), (9.1, 2.8), color=RED, ms=16, lw=2.4)
    label(ax, 6.5, 3.35, "?", fs=22, color=RED, bold=True)


# ── 그림 2: NAT는 보내는 주소를 바꾸고 파드 사이는 그대로 ────────────────
def no_nat(ax):
    label(ax, 0.3, 5.3, "NAT", fs=12, ha="left", bold=True)
    for x, s in ((1.4, "노트북"), (6.15, "공유기"), (10.9, "서버")):
        box(ax, x, 4.0, 2.4, 0.9, fc="white", ec=INK, lw=1.5)
        label(ax, x + 1.2, 4.45, s, fs=11.5)
    arrow(ax, (3.85, 4.45), (6.1, 4.45), ms=14, lw=1.8)
    arrow(ax, (8.6, 4.45), (10.85, 4.45), ms=14, lw=1.8)
    label(ax, 2.6, 3.65, "출발", fs=10, color=INK)
    packet(ax, 0.9, 2.95, 3.4, 0.55, "보냄 192.168.0.23", fs=10, mono=False)
    label(ax, 12.1, 3.65, "도착", fs=10, color=INK)
    packet(ax, 10.4, 2.95, 3.4, 0.55, "보냄 198.51.100.7", hot=True, fs=10, mono=False)
    ax.plot([0.3, 13.9], [2.55, 2.55], color=GREY, lw=1.0, ls="--")
    label(ax, 0.3, 2.1, "파드", fs=12, ha="left", bold=True)
    for x, s in ((1.4, "web"), (4.6, "노드 A"), (7.75, "노드 B"), (10.9, "db")):
        box(ax, x, 0.85, 2.4, 0.9, fc="white", ec=INK, lw=1.5)
        label(ax, x + 1.2, 1.3, s, fs=11.5, family=MONO if s in ("web", "db") else None)
    for a, b in ((3.85, 4.55), (7.05, 7.7), (10.2, 10.85)):
        arrow(ax, (a, 1.3), (b, 1.3), ms=13, lw=1.8)
    label(ax, 2.6, 0.5, "출발", fs=10, color=INK)
    packet(ax, 0.9, -0.2, 3.4, 0.55, "보냄 10.1.0.4", fs=10, mono=False)
    label(ax, 12.1, 0.5, "도착", fs=10, color=INK)
    packet(ax, 10.4, -0.2, 3.4, 0.55, "보냄 10.1.0.4", fs=10, mono=False)


# ── 그림 3: veth 쌍의 두 끝과 브리지 cni0 ─────────────────────────────
def veth(ax):
    node(ax, 0.3, 0.3, 11.4, 6.4, "노드 A")
    for x, name, ip, end, hot in ((1.0, "web", "10.1.0.4", "veth3a1f", True),
                                  (6.8, "cache", "10.1.0.6", "veth8c20", False)):
        box(ax, x, 4.2, 4.2, 1.8, fc="white", ec=INK, lw=1.5)
        label(ax, x + 2.1, 5.6, name, fs=11.5, bold=True, family=MONO)
        packet(ax, x + 0.6, 4.45, 3.0, 0.6, f"eth0 {ip}", hot=hot)
        packet(ax, x + 0.9, 2.5, 2.4, 0.6, end, hot=hot)
        ax.plot([x + 2.1, x + 2.1], [4.45, 3.1], color=RED if hot else INK, lw=3 if hot else 1.6)
        ax.plot([x + 2.1, x + 2.1], [2.5, 1.6], color=INK, lw=1.6)
    label(ax, 3.35, 3.78, "veth 쌍", fs=11.5, color=RED, bold=True, ha="left")
    box(ax, 2.6, 0.8, 6.8, 0.8, fc="white", ec=INK, lw=1.5)
    label(ax, 6.0, 1.2, "cni0 (브리지)", fs=11)


# ── 그림 4: 라우팅 테이블은 그대로, 오버레이는 한 번 더 싼다 ─────────────
def two_ways(ax):
    for x0, title, hot in ((0.3, "라우팅 테이블", False), (7.3, "오버레이", True)):
        ax.add_patch(Rectangle((x0, 0.2), 6.4, 4.7, fill=False, ec=GREY, lw=1.2))
        label(ax, x0 + 3.2, 4.45, title, fs=12, bold=True, color=RED if hot else "#222")
        box(ax, x0 + 0.4, 0.55, 1.8, 0.8, fc="white", ec=INK, lw=1.5)
        label(ax, x0 + 1.3, 0.95, "노드 A", fs=11)
        box(ax, x0 + 4.2, 0.55, 1.8, 0.8, fc="white", ec=INK, lw=1.5)
        label(ax, x0 + 5.1, 0.95, "노드 B", fs=11)
        arrow(ax, (x0 + 2.3, 0.95), (x0 + 4.1, 0.95), ms=14, lw=1.8)
    packet(ax, 1.2, 2.35, 4.6, 0.8, "10.1.0.4 → 10.1.1.5")
    ax.add_patch(Rectangle((7.7, 1.75), 5.6, 2.25, fc=PINK, ec=RED, lw=2.0))
    label(ax, 10.5, 3.6, "192.168.0.11 → 192.168.0.12", fs=10.5, color=RED, bold=True, family=MONO)
    packet(ax, 8.2, 2.0, 4.6, 0.8, "10.1.0.4 → 10.1.1.5")


if __name__ == "__main__":
    make(opening, "k8s19-open.svg", 13.0, 5.2)
    make(no_nat, "k8s19-no-nat.svg", 14.2, 5.8, -0.4)
    make(veth, "k8s19-veth.svg", 12.0, 7.0)
    make(two_ways, "k8s19-two-ways.svg", 14.0, 5.1)

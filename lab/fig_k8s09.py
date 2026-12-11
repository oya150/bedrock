"""쿠버네티스 9편 그림 만들기. 실행: python lab/fig_k8s09.py  → docs/kubernetes/img/09/*.svg

예시는 이 편 안에서만 쓴다. 화면을 만드는 파드 front가 상품 목록 파드 catalog 셋을 부른다.
파드 주소는 노드 A 10.1.0.x, B 10.1.1.x, C 10.1.2.x, Service 주소는 10.96.0.x (갈래 예시 값).
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 "요청이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("09", topic="kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.16, color=RED, lw=2.6):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def mono(ax, x, y, s, hot=False, dim=False, fs=10.5, ha="center"):
    label(ax, x, y, s, fs=fs, ha=ha, family=MONO, color=RED if hot else (GREY if dim else "#222"), bold=hot)


def pod(ax, x, y, ip, hot=False, dim=False, gone=False, ready=True, tag=None, w=2.0, h=0.62):
    """파드 한 개. 이름 대신 주소를 적는다. tag는 오른쪽에 붙는 라벨 글씨."""
    if gone:
        ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=RED, lw=1.6, ls="--"))
        mono(ax, x + w / 2, y + h / 2, ip, hot=True, fs=10)
        cross(ax, x + w + 0.3, y + h / 2, r=0.2)
    elif not ready:
        h = 0.85
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=GREY, lw=1.5, ls="--"))
        mono(ax, x + w / 2, y + 0.58, ip, dim=True, fs=10)
        label(ax, x + w / 2, y + 0.22, "준비 중", fs=8.5, color=GREY)
    else:
        box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE),
            ec=RED if hot else (GREY if dim else INK), lw=2.0 if hot else 1.3)
        mono(ax, x + w / 2, y + h / 2, ip, hot=hot, dim=dim, fs=10)
    if tag:
        t, on = tag
        mono(ax, x + w + 0.15, y + h / 2, t, hot=on, dim=not on, fs=9.5, ha="left")


def front(ax, x, y, addr, hot=False, w=2.6, h=1.3, caption="적은 주소"):
    """부르는 쪽 파드 front. caption이 있으면 그 아래에 적어 둔 주소, 없으면 파드 주소만."""
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    mono(ax, x + w / 2, y + h - 0.32, "front", fs=11.5)
    ax.texts[-1].set_fontweight("bold")
    if caption:
        label(ax, x + w / 2, y + 0.62, caption, fs=9, color=INK)
        mono(ax, x + w / 2, y + 0.27, addr, hot=hot, fs=10.5)
    else:
        mono(ax, x + w / 2, y + 0.4, addr, hot=hot, fs=10)


def service(ax, x, y, w=2.8, h=1.15, hot=True, sel=False):
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h - 0.3, "Service", fs=10, color=RED if hot else INK)
    mono(ax, x + w / 2, y + 0.55, "catalog", hot=hot, fs=11)
    mono(ax, x + w / 2, y + 0.2, "10.96.0.20", hot=hot, fs=10)
    if sel:
        label(ax, x + w / 2, y - 0.3, "셀렉터", fs=9.5, color=RED)
        mono(ax, x + w / 2, y - 0.68, "app=catalog", hot=True, fs=10)


def go(ax, a, b, hot=True):
    arrow(ax, a, b, color=RED if hot else INK, lw=2.0 if hot else 1.5, ms=14)


# ── 그림 1: 어제는 닿고 오늘은 그 주소에 아무도 없다 ─────────────────────
def open_(ax):
    for x0, title, ips, now in [(0.2, "어제", ["10.1.0.5", "10.1.1.6", "10.1.2.7"], False),
                                (7.0, "오늘", ["10.1.0.8", "10.1.1.9", "10.1.2.4"], True)]:
        label(ax, x0 + 2.9, 4.5, title, fs=12, bold=True)
        front(ax, x0, 1.6, "10.1.0.5", hot=now)
        if now:
            pod(ax, x0 + 3.5, 2.9, "10.1.0.5", gone=True)
            go(ax, (x0 + 2.75, 2.5), (x0 + 3.4, 3.1))
            for k, ip in enumerate(ips):
                pod(ax, x0 + 3.5, 1.9 - k * 0.8, ip)
        else:
            go(ax, (x0 + 2.75, 2.5), (x0 + 3.4, 3.1), hot=False)
            for k, ip in enumerate(ips):
                pod(ax, x0 + 3.5, 2.9 - k * 0.8, ip)
    ax.plot([6.55, 6.55], [0.2, 4.7], color=GREY, lw=1.2, ls="--")


# ── 그림 2: Service 주소로 보내면 Service가 파드 하나에 넘긴다 ─────────────
def svc(ax):
    front(ax, 0.2, 1.3, "10.96.0.20", hot=True)
    service(ax, 4.0, 1.38)
    go(ax, (2.95, 1.95), (3.85, 1.95))
    ips = ["10.1.0.8", "10.1.1.9", "10.1.2.4"]
    for k, ip in enumerate(ips):
        y = 2.9 - k * 1.0
        pod(ax, 8.2, y, ip, hot=(k == 1))
    go(ax, (6.95, 1.95), (8.05, 2.2))


# ── 그림 3: 라벨이 맞고 준비된 파드만 주소 목록에 오른다 ─────────────────
def labels(ax):
    service(ax, 3.6, 3.0, hot=False, sel=True)
    ips = ["10.1.0.8", "10.1.1.9", "10.1.2.4"]
    for k, ip in enumerate(ips):
        y = 4.3 - k * 0.95
        pod(ax, 8.0, y, ip, tag=("app=catalog", True))
        go(ax, (6.55, 3.6), (7.85, y + 0.31))
    pod(ax, 8.0, 1.05, "10.1.0.12", ready=False, tag=("app=catalog", True))
    front(ax, 0.2, 3.0, "10.1.0.3", w=2.4, caption=None)
    mono(ax, 1.4, 2.65, "app=front", dim=True, fs=9.5)
    # 주소 목록
    box(ax, 2.0, 0.0, 5.0, 1.45, fc=NOTE, ec=RED, lw=2.0)
    label(ax, 4.5, 1.15, "주소 목록", fs=10.5, color=RED, bold=True)
    for k, ip in enumerate(["10.1.0.8", "10.1.1.9", "10.1.2.4"]):
        mono(ax, 2.85 + k * 1.65, 0.55, ip, hot=True, fs=9.5)


# ── 그림 4: DNS에 이름을 묻고 받은 주소로 Service에 보낸다 ─────────────────
def dns(ax):
    front(ax, 0.2, 0.6, "http://catalog", hot=True, w=3.0)
    # DNS 표
    box(ax, 4.6, 3.0, 4.4, 1.7, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 6.8, 4.4, "DNS", fs=11, bold=True)
    ax.add_patch(Rectangle((4.75, 3.55), 4.1, 0.5, fc=PINK, ec=RED, lw=1.4))
    for y, name, ip, hot in [(3.8, "catalog", "10.96.0.20", True), (3.25, "cart", "10.96.0.31", False)]:
        mono(ax, 4.95, y, name, hot=hot, fs=10, ha="left")
        mono(ax, 6.75, y, ip, hot=hot, fs=10, ha="left")
    go(ax, (2.2, 1.95), (4.45, 3.55))
    label(ax, 2.9, 3.05, "① catalog?", fs=10, color=RED, bold=True)
    arrow(ax, (4.45, 3.15), (3.0, 1.95), color=RED, lw=2.0, ms=14)
    label(ax, 4.55, 2.35, "② 10.96.0.20", fs=10, color=RED, bold=True)
    service(ax, 6.2, 0.35, hot=False)
    go(ax, (3.35, 0.95), (6.05, 0.95))
    label(ax, 4.7, 0.6, "③ 보내기", fs=10, color=RED, bold=True)
    pod(ax, 9.9, 0.6, "10.1.2.4")
    go(ax, (9.15, 0.92), (9.75, 0.92), hot=False)


if __name__ == "__main__":
    make(open_, "k8s09-open.svg", 13.4, 4.9, 0.0)
    make(svc, "k8s09-svc.svg", 10.6, 3.8, 0.6)
    make(labels, "k8s09-label.svg", 11.6, 5.1, -0.2)
    make(dns, "k8s09-dns.svg", 12.2, 4.9, -0.1)

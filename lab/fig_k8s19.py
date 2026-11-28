"""쿠버네티스 19편 그림 만들기. 실행: python lab/fig_k8s19.py  → docs/kubernetes/img/19/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 강조는 빨강 하나.
예시는 빵집 주문 앱. 노드 A(192.168.0.11)의 주문 화면 파드 10.1.0.4,
같은 노드의 주문 처리 파드 10.1.0.6, 노드 B(192.168.0.12)의 주문 처리 파드 10.1.1.5.
노드 주소 묶음: A 10.1.0.x, B 10.1.1.x, C 10.1.2.x.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box,  # noqa: E402
                    canvas, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("19", "kubernetes")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]


def node(ax, x, y, w, h, name, addr=None):
    ax.add_patch(Rectangle((x, y), w, h, fc=PAPER, ec=INK, lw=1.6))
    label(ax, x + 0.2, y + h - 0.3, name, fs=11, ha="left", bold=True)
    if addr:
        label(ax, x + w - 0.2, y + h - 0.3, addr, fs=9.5, ha="right", family=MONO, color=INK)


def pod(ax, x, y, name, ip, w=2.8, h=1.0, hot=False):
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=1.8 if hot else 1.3))
    c = RED if hot else "#222"
    label(ax, x + w / 2, y + h * 0.66, name, fs=10, color=c, bold=hot)
    label(ax, x + w / 2, y + h * 0.3, ip, fs=10, family=MONO, color=c)


def letter(ax, x, y, src, dst, hot=False, w=3.8, h=0.8):
    """편지 겉면: 보낸 곳 → 받는 곳."""
    ec = RED if hot else INK
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=ec, lw=1.5))
    ax.plot([x, x + w / 2, x + w], [y + h, y + h * 0.55, y + h], color=GREY, lw=0.9)
    label(ax, x + w / 2, y + h * 0.3, f"{src} → {dst}", fs=9.5, family=MONO, color=RED if hot else "#222",
          bold=hot)


def one(draw, name, size=(7.2, 3.8), lim=(12, 6.6)):
    fig, ax = canvas(*size, *lim)
    draw(ax)
    save(fig, OUT, name)


# 1절 ─────────────────────────────────────────────────────────────
def opening(ax):
    node(ax, 0.2, 1.2, 5.2, 4.2, "노드 A")
    node(ax, 6.6, 1.2, 5.2, 4.2, "노드 B")
    pod(ax, 1.1, 2.8, "주문 화면 파드", "10.1.0.4")
    pod(ax, 7.9, 2.8, "주문 처리 파드", "10.1.1.5")
    arrow(ax, (4.0, 3.3), (7.85, 3.3), color=RED, ms=16)
    label(ax, 6.0, 3.85, "?", fs=22, color=RED, bold=True)


def pod_ns(ax):
    node(ax, 0.6, 0.3, 10.8, 6.0, "노드 A")
    ax.add_patch(Rectangle((1.6, 0.8), 8.8, 4.6, fc=NOTE, ec=INK, lw=1.6, ls="--"))
    label(ax, 1.8, 5.1, "주문 화면 파드 · 네트워크 칸", fs=10.5, ha="left", color=INK)
    for x, n in ((2.0, "주문 화면"), (7.2, "기록 보내기")):
        box(ax, x, 3.2, 2.8, 1.2, fc="white")
        label(ax, x + 1.4, 3.8, n, fs=11, bold=True)
    arrow(ax, (4.95, 3.6), (7.05, 3.6), color=INK, ms=11, style="<|-|>")
    label(ax, 6.0, 4.15, "localhost", fs=9.5, family=MONO, color=INK)
    ax.add_patch(Rectangle((4.0, 1.1), 4.0, 0.9, fc=PINK, ec=RED, lw=1.8))
    label(ax, 6.0, 1.55, "eth0  10.1.0.4", fs=11, family=MONO, color=RED, bold=True)
    arrow(ax, (3.4, 3.15), (5.0, 2.05), color=RED, ms=11)
    arrow(ax, (8.6, 3.15), (7.0, 2.05), color=RED, ms=11)


# 2절 ─────────────────────────────────────────────────────────────
def no_nat(ax):
    node(ax, 0.2, 0.6, 5.2, 5.2, "노드 A")
    node(ax, 6.6, 0.6, 5.2, 5.2, "노드 B")
    pod(ax, 1.1, 3.6, "주문 화면 파드", "10.1.0.4")
    pod(ax, 7.9, 3.6, "주문 처리 파드", "10.1.1.5")
    label(ax, 2.8, 2.55, "출발", fs=10, color=INK)
    letter(ax, 0.9, 1.4, "10.1.0.4", "10.1.1.5")
    label(ax, 9.2, 2.55, "도착", fs=10, color=RED, bold=True)
    letter(ax, 7.3, 1.4, "10.1.0.4", "10.1.1.5", hot=True)
    arrow(ax, (4.75, 1.8), (7.25, 1.8), color=RED, ms=14)


# 3절 ─────────────────────────────────────────────────────────────
def cni_call(ax):
    xs = [0.2, 3.6, 6.4]
    names = ["kubelet", "컨테이너 런타임", "CNI 플러그인"]
    for k, (x, n) in enumerate(zip(xs, names)):
        hot = k == 2
        box(ax, x, 3.9 if k < 2 else 1.0, 2.5, 1.1, fc=PINK if hot else NOTE, ec=RED if hot else INK)
        label(ax, x + 1.25, (4.45 if k < 2 else 1.55), n, fs=10.5, bold=True, color=RED if hot else "#222")
    ax.add_patch(Rectangle((9.3, 2.2), 2.5, 2.3, fc="white", ec=INK, lw=1.5, ls="--"))
    label(ax, 10.55, 3.35, "파드 칸", fs=10.5, color=INK)
    arrow(ax, (2.8, 4.45), (3.55, 4.45), ms=12)
    label(ax, 3.1, 5.35, "① 파드 띄워 줘", fs=9.5, color=INK)
    arrow(ax, (6.2, 4.6), (9.25, 4.1), ms=12)
    label(ax, 7.8, 4.85, "② 칸 만들기", fs=9.5, color=INK)
    arrow(ax, (4.9, 3.85), (6.7, 2.15), color=RED, ms=12)
    label(ax, 4.3, 2.6, "③ 네트워크 붙여 줘", fs=9.5, color=RED)
    arrow(ax, (8.95, 1.55), (9.4, 2.15), color=RED, ms=12)
    label(ax, 10.3, 1.0, "④ 선 잇기 · 주소 주기", fs=9.5, color=RED)


def veth(ax):
    node(ax, 0.6, 0.3, 10.8, 6.0, "노드 A")
    ax.add_patch(Rectangle((1.4, 1.2), 4.6, 3.8, fc=NOTE, ec=INK, lw=1.6, ls="--"))
    label(ax, 3.7, 4.6, "주문 화면 파드 칸", fs=10.5, color=INK)
    box(ax, 2.0, 2.4, 3.0, 1.0, fc=PINK, ec=RED)
    label(ax, 3.5, 2.9, "eth0  10.1.0.4", fs=10, family=MONO, color=RED, bold=True)
    box(ax, 7.6, 2.4, 2.6, 1.0, fc=PINK, ec=RED)
    label(ax, 8.9, 2.9, "veth-a", fs=10.5, family=MONO, color=RED, bold=True)
    ax.plot([5.05, 7.55], [2.9, 2.9], color=RED, lw=3.0)
    label(ax, 6.8, 2.3, "veth 쌍", fs=11, color=RED, bold=True)
    label(ax, 8.9, 3.9, "노드 쪽", fs=10, color=INK)


def ranges(ax):
    rows = [("클러스터 전체", "10.1.x.x", None, False),
            ("노드 A", "10.1.0.x", ["10.1.0.4", "10.1.0.6"], True),
            ("노드 B", "10.1.1.x", ["10.1.1.5"], False),
            ("노드 C", "10.1.2.x", [], False)]
    y0 = 5.4
    for k, (n, r, used, hot) in enumerate(rows):
        y = y0 - k * 1.25
        fc = PINK if hot else (LIGHT if k == 0 else NOTE)
        ax.add_patch(Rectangle((0.3, y - 0.45), 6.6, 0.9, fc=fc, ec=RED if hot else INK, lw=1.8 if hot else 1.2))
        c = RED if hot else "#222"
        label(ax, 0.6, y, n, fs=11, ha="left", color=c, bold=hot or k == 0)
        label(ax, 6.6, y, r, fs=11, ha="right", family=MONO, color=c, bold=hot)
        if used is not None and k > 0:
            for j, ip in enumerate(used):
                label(ax, 7.6 + j * 2.1, y, ip, fs=10, family=MONO, ha="left",
                      color=RED if (hot and j == 0) else INK, bold=hot and j == 0)
    label(ax, 8.6, 6.3, "쓴 주소", fs=10, color=INK)


# 4절 ─────────────────────────────────────────────────────────────
def same_node(ax):
    node(ax, 0.3, 0.2, 11.4, 6.2, "노드 A")
    pod(ax, 1.0, 4.0, "주문 화면", "eth0 10.1.0.4", w=3.4, hot=True)
    pod(ax, 7.6, 4.0, "주문 처리", "eth0 10.1.0.6", w=3.4, hot=True)
    for x, n in ((1.5, "veth-a"), (8.1, "veth-b")):
        box(ax, x, 2.3, 2.4, 0.75, fc="white", ec=RED)
        label(ax, x + 1.2, 2.67, n, fs=10, family=MONO, color=RED)
    box(ax, 4.6, 0.6, 2.8, 0.9, fc=PINK, ec=RED)
    label(ax, 6.0, 1.05, "브리지", fs=11, color=RED, bold=True)
    ax.plot([2.7, 2.7], [3.95, 3.1], color=RED, lw=2.4)
    ax.plot([9.3, 9.3], [3.95, 3.1], color=RED, lw=2.4)
    arrow(ax, (2.7, 2.25), (4.55, 1.1), color=RED, ms=12)
    arrow(ax, (7.45, 1.1), (9.3, 2.25), color=RED, ms=12)


# 5절 ─────────────────────────────────────────────────────────────
def route(ax):
    box(ax, 0.6, 3.2, 10.8, 3.0, fc=NOTE)
    label(ax, 1.0, 5.8, "노드 A 길 안내표", fs=11, ha="left", bold=True)
    rows = [("10.1.0.x", "이 노드 안", False), ("10.1.1.x", "192.168.0.12  노드 B", True),
            ("10.1.2.x", "192.168.0.13  노드 C", False)]
    for k, (a, b, hot) in enumerate(rows):
        y = 5.1 - k * 0.7
        if hot:
            ax.add_patch(Rectangle((0.9, y - 0.3), 10.2, 0.6, fc=PINK, ec=RED, lw=1.6))
        c = RED if hot else "#222"
        label(ax, 1.3, y, a, fs=10.5, family=MONO, ha="left", color=c, bold=hot)
        label(ax, 4.0, y, "→", fs=11, color=c)
        label(ax, 4.6, y, b, fs=10.5, family=MONO, ha="left", color=c, bold=hot)
    box(ax, 0.6, 0.6, 3.0, 1.0, fc=PAPER)
    label(ax, 2.1, 1.25, "노드 A", fs=10.5, bold=True)
    label(ax, 2.1, 0.85, "192.168.0.11", fs=9, family=MONO, color=INK)
    box(ax, 8.4, 0.6, 3.0, 1.0, fc=PAPER)
    label(ax, 9.9, 1.25, "노드 B", fs=10.5, bold=True)
    label(ax, 9.9, 0.85, "192.168.0.12", fs=9, family=MONO, color=INK)
    arrow(ax, (3.75, 1.1), (8.3, 1.1), color=RED, ms=14)
    letter(ax, 4.1, 1.45, "10.1.0.4", "10.1.1.5", h=0.7)


def overlay(ax):
    label(ax, 2.9, 6.0, "길 안내표", fs=12, bold=True)
    letter(ax, 1.0, 2.8, "10.1.0.4", "10.1.1.5", h=1.0)
    label(ax, 9.1, 6.0, "오버레이", fs=12, bold=True, color=RED)
    ax.add_patch(Rectangle((6.6, 1.2), 5.0, 4.2, fc=PINK, ec=RED, lw=2.0))
    ax.plot([6.6, 9.1, 11.6], [5.4, 4.3, 5.4], color=RED, lw=1.2)
    label(ax, 9.1, 3.75, "192.168.0.11 → 192.168.0.12", fs=9.5, family=MONO, color=RED, bold=True)
    letter(ax, 7.2, 1.7, "10.1.0.4", "10.1.1.5", h=1.0)
    ax.plot([6.0, 6.0], [0.6, 6.2], color=GREY, lw=1.2, ls="--")


if __name__ == "__main__":
    one(opening, "k8s19-open.svg", lim=(12, 6.0))
    one(pod_ns, "k8s19-pod-ns.svg")
    one(no_nat, "k8s19-no-nat.svg")
    one(cni_call, "k8s19-cni-call.svg")
    one(veth, "k8s19-veth.svg")
    one(ranges, "k8s19-ranges.svg")
    one(same_node, "k8s19-same-node.svg")
    one(route, "k8s19-route.svg")
    one(overlay, "k8s19-overlay.svg")

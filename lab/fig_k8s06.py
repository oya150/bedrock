"""쿠버네티스 6편 그림 만들기. 실행: python lab/fig_k8s06.py  → docs/kubernetes/img/06/*.svg

예시는 이 편 안에서만 쓴다. 사용자가 올린 문서로 미리보기를 만드는 파드 preview, 노드 A.
그림 안 글씨는 낱말과 짧은 코드만 둔다. 강조색은 빨강 하나. 화살표는 부탁이 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402

OUT = outdir("06", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    draw(ax)
    save(fig, OUT, name)


def unit(ax, x, y, w, h, name, hot=False, mono=False, fs=11.5):
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.5)
    label(ax, x + w / 2, y + h / 2, name, fs=fs, color=RED if hot else "#222", bold=True,
          family=MONO if mono else None)


def cross(ax, x, y, r=0.2):
    ax.plot([x - r, x + r], [y - r, y + r], color=RED, lw=3)
    ax.plot([x - r, x + r], [y + r, y - r], color=RED, lw=3)


def crack(ax, x, y, s=0.28):
    ax.plot([x - s, x - s * 0.2, x + s * 0.1, x + s * 0.5, x + s],
            [y + 0.1, y - 0.1, y + 0.1, y - 0.1, y + 0.05], color=RED, lw=2.2)


# ── 그림 1: 보통 컨테이너와 gVisor에서 부탁이 닿는 곳 ───────────────────
def proxy(ax):
    label(ax, 2.6, 6.3, "보통 컨테이너", fs=12.5, bold=True)
    unit(ax, 1.2, 4.6, 2.8, 1.0, "preview", mono=True)
    unit(ax, 0.3, 0.4, 4.6, 0.9, "노드 커널", hot=True)
    arrow(ax, (2.6, 4.5), (2.6, 1.4), color=RED, lw=3, ms=18)
    label(ax, 2.75, 3.0, "시스템 호출", fs=10.5, color=RED, bold=True, ha="left")

    label(ax, 8.6, 6.3, "gVisor", fs=12.5, bold=True)
    unit(ax, 7.2, 4.6, 2.8, 1.0, "preview", mono=True)
    unit(ax, 7.2, 2.4, 2.8, 1.0, "gVisor", hot=True)
    unit(ax, 6.3, 0.4, 4.6, 0.9, "노드 커널")
    arrow(ax, (8.6, 4.5), (8.6, 3.5), color=RED, lw=3, ms=18)
    label(ax, 8.75, 4.0, "시스템 호출", fs=10.5, color=RED, bold=True, ha="left")
    arrow(ax, (8.6, 2.3), (8.6, 1.4), color=GREY, lw=1.2, ms=11)
    label(ax, 8.75, 1.85, "정해 둔 몇 가지", fs=10, color=GREY, ha="left")


# ── 그림 2: gVisor는 사용자 모드의 프로세스. 뚫려도 길이 막힌다 ──────────
def user(ax):
    box(ax, 0.2, 2.9, 11.6, 3.0, fc="white", ec=GREY, lw=1.3, round_=False)
    label(ax, 0.45, 5.55, "사용자 모드", fs=11, color=GREY, bold=True, ha="left")
    box(ax, 0.2, 0.2, 11.6, 2.4, fc=LIGHT, ec=GREY, lw=1.3, round_=False)
    label(ax, 0.45, 2.25, "커널 모드", fs=11, color=GREY, bold=True, ha="left")
    unit(ax, 0.8, 3.5, 2.6, 1.1, "preview", mono=True)
    unit(ax, 4.6, 3.5, 2.6, 1.1, "gVisor", hot=True)
    crack(ax, 5.0, 3.75, s=0.22)
    unit(ax, 8.6, 3.5, 2.6, 1.1, "다른 파드")
    unit(ax, 3.4, 0.6, 5.2, 1.0, "노드 커널")
    arrow(ax, (7.3, 4.05), (8.5, 4.05), color=RED, lw=2.2, ms=15)
    cross(ax, 8.0, 4.05)
    arrow(ax, (5.9, 3.4), (5.9, 1.7), color=RED, lw=2.2, ms=15)
    cross(ax, 5.9, 2.75)


# ── 그림 3: runtimeClassName → RuntimeClass → 노드의 핸들러 ─────────────
def rc(ax):
    # 파드 문서
    box(ax, 0.2, 4.4, 5.6, 1.6, fc=PINK, ec=RED, lw=2.2, round_=False)
    label(ax, 0.45, 5.6, "파드 preview", fs=11, color=RED, bold=True, ha="left")
    label(ax, 0.45, 4.9, "runtimeClassName: gvisor", fs=10.5, color=RED, bold=True, ha="left", family=MONO)
    # RuntimeClass 문서 둘
    box(ax, 0.2, 1.9, 5.6, 1.5, fc=PINK, ec=RED, lw=2.0, round_=False)
    label(ax, 0.45, 3.0, "RuntimeClass", fs=10.5, color=RED, bold=True, ha="left")
    label(ax, 0.45, 2.55, "name: gvisor", fs=10, color=RED, ha="left", family=MONO)
    label(ax, 0.45, 2.15, "handler: runsc", fs=10, color=RED, ha="left", family=MONO)
    box(ax, 0.2, 0.1, 5.6, 1.5, fc=PAPER, ec=INK, lw=1.4, round_=False)
    label(ax, 0.45, 1.2, "RuntimeClass", fs=10.5, bold=True, ha="left")
    label(ax, 0.45, 0.75, "name: kata", fs=10, ha="left", family=MONO)
    label(ax, 0.45, 0.35, "handler: kata", fs=10, ha="left", family=MONO)
    # 노드 A
    box(ax, 7.2, 0.1, 6.0, 5.9, fc="white", ec=GREY, lw=1.4)
    label(ax, 7.45, 5.65, "노드 A", fs=11.5, color=GREY, bold=True, ha="left")
    unit(ax, 7.6, 4.0, 5.2, 0.9, "kubelet", mono=True, fs=11)
    unit(ax, 7.6, 2.6, 5.2, 0.9, "컨테이너 런타임", fs=11)
    for i, (n, hot) in enumerate([("runc", False), ("runsc", True), ("kata", False)]):
        unit(ax, 7.6 + i * 1.8, 0.5, 1.6, 1.4, n, hot=hot, mono=True, fs=11)
    arrow(ax, (3.0, 4.35), (3.0, 3.5), color=RED, lw=2.2, ms=15)
    arrow(ax, (5.85, 2.4), (9.5, 1.5), color=RED, lw=2.4, ms=16, rad=0.25)


if __name__ == "__main__":
    make(proxy, "k8s06-proxy.svg", 11.2, 6.8)
    make(user, "k8s06-user.svg", 12.0, 6.1)
    make(rc, "k8s06-rc.svg", 13.4, 6.2)

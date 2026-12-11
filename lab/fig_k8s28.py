"""쿠버네티스 28편 그림 만들기. 실행: python lab/fig_k8s28.py  → docs/kubernetes/img/28/*.svg

예시는 이 편 안에서만 쓴다. 노드 A·B·C와 로그 수집 파드 log-agent, 웹 서버 파드 web,
디스크 상태를 살피는 파드 disk-check.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 로그가 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("28", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, w, h, name, hot=False):
    """노드 한 대. 이름은 상자 위 가운데."""
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h - 0.35, name, fs=11.5, bold=True, color=RED if hot else "#222")


def pod(ax, x, y, name, w=1.9, h=0.62, hot=False, dim=False):
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else ("white" if not dim else LIGHT)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.0 if hot else 1.3)
    label(ax, x + w / 2, y + h / 2, name, fs=10.5, family=MONO, color=RED if hot else (GREY if dim else "#222"))


# ── 그림 1: 개수로 띄우면 노드 C가 비고, 노드마다 하나를 적으면 비는 노드가 없다 ──
def spread(ax):
    for p, (title, counts) in enumerate([("Deployment  replicas: 3", (2, 1, 0)), ("DaemonSet", (1, 1, 1))]):
        x0 = 0.2 + p * 8.0
        label(ax, x0 + 3.65, 4.55, title, fs=12, bold=True, family=MONO)
        for k, n in enumerate(counts):
            x = x0 + k * 2.5
            empty = n == 0
            node(ax, x, 0.3, 2.3, 3.7, f"노드 {'ABC'[k]}", hot=empty)
            for j in range(n):
                pod(ax, x + 0.2, 2.6 - j * 0.85, "log-agent")
            if empty:
                label(ax, x + 1.15, 1.9, "없음", fs=12, color=RED, bold=True)
    ax.plot([7.85, 7.85], [0.3, 4.8], color=GREY, lw=1.2, ls="--")


# ── 그림 2: log-agent는 노드 A의 로그 폴더를 읽기만 하고 밖으로 보낸다 ──
def hostpath(ax):
    node(ax, 0.2, 0.3, 7.6, 4.4, "노드 A")
    pod(ax, 0.7, 2.9, "web", w=2.2, h=0.8)
    pod(ax, 4.9, 2.9, "log-agent", w=2.4, h=0.8, hot=True)
    ax.add_patch(Rectangle((2.2, 0.7), 3.6, 1.0, fc="white", ec=INK, lw=1.4))
    label(ax, 4.0, 1.2, "/var/log/pods", fs=11, family=MONO)
    label(ax, 4.0, 1.95, "노드 디스크", fs=10, color=INK)
    arrow(ax, (1.8, 2.85), (2.9, 1.75), ms=14, lw=1.8)
    label(ax, 1.75, 2.2, "씀", fs=10.5)
    arrow(ax, (5.1, 1.75), (6.1, 2.85), color=RED, ms=15, lw=2.2)
    label(ax, 6.55, 2.2, "읽기만", fs=10.5, color=RED, bold=True)
    box(ax, 9.0, 2.75, 2.6, 1.1, fc=PAPER)
    label(ax, 10.3, 3.3, "로그 저장소", fs=10.5)
    arrow(ax, (7.35, 3.3), (8.95, 3.3), ms=14, lw=1.8)


# ── 그림 3: disk: ssd 라벨이 붙은 노드 A와 C에만 disk-check가 뜬다 ──
def select(ax):
    box(ax, 1.7, 4.6, 5.0, 0.75, fc="white")
    label(ax, 4.4, 4.97, "nodeSelector:", fs=10.5, family=MONO, ha="right")
    label(ax, 4.5, 4.97, "disk: ssd", fs=10.5, family=MONO, ha="left", color=RED, bold=True)
    for k in range(3):
        x = 0.2 + k * 2.9
        hot = k != 1
        node(ax, x, 0.3, 2.6, 3.4, f"노드 {'ABC'[k]}")
        if hot:
            box(ax, x + 0.45, 2.45, 1.7, 0.5, fc="white", ec=RED, lw=1.6, round_=False)
            label(ax, x + 1.3, 2.7, "disk: ssd", fs=10, family=MONO, color=RED, bold=True)
            pod(ax, x + 0.3, 1.2, "disk-check", w=2.0, hot=True)
        else:
            label(ax, x + 1.3, 1.5, "안 뜸", fs=11, color=GREY, bold=True)


if __name__ == "__main__":
    make(spread, "k8s28-spread.svg", 15.6, 5.0)
    make(hostpath, "k8s28-hostpath.svg", 11.8, 4.9)
    make(select, "k8s28-select.svg", 8.8, 5.5)

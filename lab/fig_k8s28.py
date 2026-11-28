"""쿠버네티스 28편 그림 만들기. 실행: python lab/fig_k8s28.py  → docs/kubernetes/img/28/*.svg

예시는 빵집 주문 앱의 로그를 노드마다 주워 모으는 "로그 수집 파드" 파드다.
노드 A, B, C가 있고 노드 D가 새로 들어온다. 그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cylinder,  # noqa: E402
                    label, outdir, save, stage)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("28", topic="kubernetes")
NW, NY, NH = 2.6, 0.3, 2.6


def cross(ax, x, y, s=0.4, color=RED):
    ax.plot([x - s, x + s], [y - s, y + s], color=color, lw=2.8)
    ax.plot([x - s, x + s], [y + s, y - s], color=color, lw=2.8)


def node(ax, x, name, hot=False, dim=False, tag=None, tag_hot=False):
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, NY, NW, NH, fc=PINK if hot else (LIGHT if dim else "white"), ec=ec, lw=1.8 if hot else 1.4)
    label(ax, x + 0.15, NY + NH - 0.25, f"노드 {name}", fs=10, ha="left", bold=True,
          color=RED if hot else (GREY if dim else INK))
    if tag:
        label(ax, x + NW - 0.1, NY + NH - 0.25, tag, fs=9, ha="right", color=RED if tag_hot else INK,
              bold=tag_hot)


def logs(ax, x, dim=False, hot=False):
    """노드 안 아래쪽 로그 파일 칸."""
    c = RED if hot else (GREY if dim else INK)
    ax.add_patch(Rectangle((x + 0.25, NY + 0.2), NW - 0.5, 0.5, fc=LIGHT if dim else PAPER, ec=c, lw=1.1))
    label(ax, x + NW / 2, NY + 0.45, "로그", fs=9.5, color=c)


def worker(ax, x, y, hot=False, dim=False, s="로그 수집 파드", w=None):
    w = w or NW - 0.3
    c = RED if hot else (GREY if dim else "#222")
    box(ax, x + 0.15, y, w, 0.5, fc=PINK if hot else (LIGHT if dim else NOTE),
        ec=RED if hot else (GREY if dim else INK), lw=1.8 if hot else 1.2)
    label(ax, x + 0.15 + w / 2, y + 0.25, s, fs=9.5, color=c, bold=hot)


# ── 그림 1: 개수로 띄우면 로그 수집 파드가 없는 노드가 생겨요 ──────────────────────
def deploy():
    fig, ax = canvas(6.6, 2.3, 9.0, 3.2)
    xs = {"A": 0.2, "B": 3.2, "C": 6.2}
    for n, x in xs.items():
        node(ax, x, n, tag=None)
        logs(ax, x, hot=(n == "C"))
    worker(ax, xs["A"], 1.75)
    worker(ax, xs["A"], 1.1)
    worker(ax, xs["B"], 1.75)
    label(ax, xs["C"] + NW / 2, 1.6, "파드 없음", fs=11, color=RED, bold=True)
    save(fig, OUT, "k8s28-deploy.svg")


# ── 그림 2: DaemonSet은 노드마다 하나를 띄워요 ───────────────────────────
def daemon():
    fig, ax = canvas(6.6, 3.0, 9.0, 4.2)
    xs = {"A": 0.2, "B": 3.2, "C": 6.2}
    box(ax, 2.7, 3.35, 3.6, 0.65, fc=PINK, ec=RED, lw=1.8)
    label(ax, 4.5, 3.67, "DaemonSet  노드마다 1", fs=10, color=RED, bold=True)
    for n, x in xs.items():
        node(ax, x, n)
        logs(ax, x)
        worker(ax, x, 1.5, hot=True)
        arrow(ax, (4.5, 3.3), (x + NW / 2, 2.05), color=RED, ms=11, lw=1.6)
    save(fig, OUT, "k8s28-daemon.svg")


# ── 그림 3~5: 노드가 들어오고 빠지면 (장면 띠 3장) ────────────────────────
def grow(ax, step):
    xs = {"A": 0.2, "B": 3.1, "C": 6.0, "D": 8.9}
    for n in "AB":
        node(ax, xs[n], n)
        logs(ax, xs[n])
        worker(ax, xs[n], 1.5)
    if step < 3:
        node(ax, xs["C"], "C")
        logs(ax, xs["C"])
        worker(ax, xs["C"], 1.5)
    else:
        node(ax, xs["C"], "C", dim=True)
        logs(ax, xs["C"], dim=True)
        worker(ax, xs["C"], 1.5, dim=True)
        cross(ax, xs["C"] + NW / 2, NY + NH / 2, s=0.9)
        label(ax, xs["C"] + NW - 0.1, NY + NH - 0.25, "빠짐", fs=10.5, ha="right", color=RED, bold=True)
    node(ax, xs["D"], "D", hot=(step == 1))
    logs(ax, xs["D"])
    if step == 1:
        label(ax, xs["D"] + NW / 2, 1.75, "새 노드", fs=10.5, color=RED, bold=True)
    else:
        worker(ax, xs["D"], 1.5, hot=(step == 2))


# ── 그림 6: 로그 수집 파드는 노드의 폴더를 빌려 읽어요 ─────────────────────────────
def hostpath():
    fig, ax = canvas(7.2, 2.7, 12, 4.4)
    box(ax, 0.2, 0.2, 8.0, 3.9, fc="white", ec=INK, lw=1.4)
    label(ax, 0.4, 3.8, "노드 A", fs=10, ha="left", bold=True, color=INK)
    box(ax, 0.6, 2.6, 2.8, 0.6, fc=NOTE)
    label(ax, 2.0, 2.9, "주문 처리 파드", fs=10)
    box(ax, 4.9, 2.6, 2.8, 0.6, fc=PINK, ec=RED, lw=1.8)
    label(ax, 6.3, 2.9, "로그 수집 파드", fs=10, color=RED, bold=True)
    cylinder(ax, 2.9, 0.55, 2.4, 0.7, "", fc=PAPER, ec=INK)
    label(ax, 4.1, 0.9, "/var/log/pods", fs=9.5)
    label(ax, 4.1, 1.75, "노드 디스크", fs=9.5, color=INK)
    arrow(ax, (2.0, 2.55), (3.3, 1.35), color=INK, ms=12, lw=1.6)
    label(ax, 2.0, 1.75, "쓰기", fs=9.5, color=INK)
    arrow(ax, (4.9, 1.35), (6.3, 2.55), color=RED, ms=12, lw=1.8)
    label(ax, 6.45, 1.75, "읽기만", fs=10, color=RED, bold=True)
    arrow(ax, (7.75, 2.9), (9.2, 2.9), color=INK, ms=13, lw=1.8)
    box(ax, 9.3, 2.4, 2.5, 1.0, fc=PAPER)
    label(ax, 10.55, 2.9, "로그 모음", fs=10)
    save(fig, OUT, "k8s28-hostpath.svg")


# ── 그림 7: 라벨로 일부 노드만 골라요 ───────────────────────────────────
def select():
    fig, ax = canvas(6.6, 3.0, 9.0, 4.2)
    xs = {"A": 0.2, "B": 3.2, "C": 6.2}
    tags = {"A": "disk=yes", "B": None, "C": "disk=yes"}
    box(ax, 2.5, 3.35, 4.0, 0.65, fc=PAPER, ec=INK, lw=1.4)
    label(ax, 4.5, 3.67, "nodeSelector  disk=yes", fs=10, color=RED, bold=True)
    for n, x in xs.items():
        node(ax, x, n, tag=tags[n], tag_hot=bool(tags[n]))
        if tags[n]:
            worker(ax, x, 1.4, hot=True, s="디스크 검사")
            arrow(ax, (4.5, 3.3), (x + NW / 2, 1.95), color=RED, ms=11, lw=1.6)
        else:
            label(ax, x + NW / 2, 1.65, "안 뜸", fs=10.5, color=INK)
    save(fig, OUT, "k8s28-select.svg")


# ── 그림 8: 판단 ───────────────────────────────────────────────────
def decide():
    fig, ax = canvas(10, 4.2, 15, 6.4)
    box(ax, 0.3, 4.6, 6.0, 1.3, fc=NOTE)
    label(ax, 3.3, 5.25, "노드마다 해야 하는 일인가요?", fs=10.5, bold=True)
    arrow(ax, (6.4, 5.25), (8.4, 5.25))
    label(ax, 7.4, 5.55, "아니요", fs=10, color=INK)
    box(ax, 8.5, 4.6, 6.2, 1.3, fc=PAPER)
    label(ax, 11.6, 5.25, "Deployment", fs=10.5)
    arrow(ax, (3.3, 4.5), (3.3, 3.5), color=RED)
    label(ax, 3.6, 4.0, "예", fs=10, color=RED, ha="left")
    box(ax, 0.3, 2.2, 6.0, 1.2, fc=NOTE)
    label(ax, 3.3, 2.8, "모든 노드에서 하나요?", fs=10.5, bold=True)
    arrow(ax, (6.4, 2.8), (8.4, 2.8))
    label(ax, 7.4, 3.1, "아니요", fs=10, color=INK)
    box(ax, 8.5, 2.2, 6.2, 1.2, fc=PAPER)
    label(ax, 11.6, 2.8, "DaemonSet + nodeSelector", fs=10.5)
    arrow(ax, (3.3, 2.1), (3.3, 1.3), color=RED)
    label(ax, 3.6, 1.7, "예", fs=10, color=RED, ha="left")
    box(ax, 0.3, 0.1, 6.0, 1.1, fc=PINK, ec=RED)
    label(ax, 3.3, 0.65, "DaemonSet", fs=11.5, color=RED, bold=True)
    save(fig, OUT, "k8s28-decide.svg")


if __name__ == "__main__":
    deploy()
    daemon()
    stage(grow, 3, OUT, "k8s28-grow", (7.2, 2.1), (11.7, 3.1))
    hostpath()
    select()
    decide()

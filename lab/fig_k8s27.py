"""쿠버네티스 27편 그림 만들기. 실행: python lab/fig_k8s27.py  → docs/kubernetes/img/27/*.svg

예시는 PostgreSQL 데이터베이스 파드 db. StatefulSet 이름 db, 파드 db-0·db-1·db-2(30편이 같은 이름을 이어 씀),
PVC는 data-db-0·1·2. 노드는 A·B·C. 노드 B를 비워 db-1이 노드 C로 옮긴다(계획된 이동).
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cylinder, label, outdir, save  # noqa: E402

OUT = outdir("27", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def pod(ax, x, y, w, h, text, hot=False, dim=False, fs=10.5):
    """이름 라벨을 단 둥근 네모."""
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else "white")
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h / 2, text, fs=fs, color=RED if hot else (GREY if dim else "#222"),
          bold=hot, family=MONO)


def node_frame(ax, x, y, w, h, name):
    box(ax, x, y, w, h, fc=PAPER, ec=GREY, lw=1.2)
    label(ax, x + 0.15, y + h - 0.3, name, fs=10, ha="left", color=INK, bold=True)


def disk(ax, x, y, name, hot=False, w=2.4):
    """디스크 원통. 이름은 원통 안에 쓴다."""
    cylinder(ax, x, y, w, 0.9, "", fc=PINK if hot else NOTE, ec=RED if hot else INK)
    label(ax, x + w / 2, y + 0.4, name, fs=10, color=RED if hot else "#222", bold=hot, family=MONO)


def cross(ax, cx, cy, r=0.2):
    ax.plot([cx - r, cx + r], [cy - r, cy + r], color=RED, lw=3)
    ax.plot([cx - r, cx + r], [cy + r, cy - r], color=RED, lw=3)


# ── 그림 1: Deployment 파드 셋이 디스크 한 장을 두고 막힌다 ───────────────
def deploy(ax):
    names = ["db-5d9c7f6b8-k2m8x", "db-5d9c7f6b8-q7w3n", "db-5d9c7f6b8-t5z9c"]
    for k, (n, nm) in enumerate(zip("ABC", names)):
        x = 0.1 + k * 4.3
        node_frame(ax, x, 2.6, 4.0, 1.7, f"노드 {n}")
        pod(ax, x + 0.2, 2.8, 3.6, 0.8, nm, fs=9.5)
    disk(ax, 5.0, 0.0, "db-data")
    dx, dy = 6.2, 0.95
    ax.plot([2.1, dx - 0.3], [2.75, dy], color=INK, lw=1.8)
    label(ax, 3.0, 1.55, "붙음", fs=10, color=INK)
    for k in (1, 2):
        sx = 0.1 + k * 4.3 + 2.0
        ex = dx + (0.3 if k == 2 else 0.0)
        ax.plot([sx, ex], [2.75, dy], color=RED, lw=2, ls="--")
        cross(ax, (sx + ex) / 2, (2.75 + dy) / 2 + 0.1)
    label(ax, 10.6, 1.4, "못 붙임", fs=11, color=RED, bold=True)


# ── 그림 2: 틀 하나로 파드마다 PVC ─────────────────────────────────────
def claims(ax):
    box(ax, -0.4, 1.6, 3.5, 1.6, fc=NOTE)
    label(ax, 1.35, 2.85, "volumeClaimTemplates", fs=9, family=MONO)
    label(ax, 1.35, 2.3, "data", fs=11, bold=True, family=MONO)
    label(ax, 1.35, 1.85, "10Gi", fs=10, color=INK, family=MONO)
    for k in range(3):
        y = 3.6 - k * 1.6
        arrow(ax, (3.2, 2.4), (4.4, y + 0.4), ms=13, lw=1.5)
        pod(ax, 4.5, y, 1.8, 0.8, f"db-{k}")
        ax.plot([6.4, 7.6], [y + 0.4, y + 0.4], color=RED, lw=2.2)
        disk(ax, 7.7, y - 0.05, f"data-db-{k}", hot=True, w=2.6)


# ── 그림 3: 노드 C에 다시 뜬 db-1이 data-db-1을 다시 붙인다 ───────────────
def reattach(ax):
    for k, n in enumerate("ABC"):
        node_frame(ax, 0.1 + k * 3.6, 2.4, 3.3, 2.5, f"노드 {n}")
    pod(ax, 0.4, 3.0, 2.7, 0.8, "db-0")
    pod(ax, 4.0, 3.0, 2.7, 0.8, "db-1", dim=True)
    label(ax, 5.35, 2.65, "비움", fs=10, color=GREY)
    pod(ax, 7.6, 3.55, 2.7, 0.75, "db-2", fs=10)
    pod(ax, 7.6, 2.6, 2.7, 0.75, "db-1", hot=True, fs=10)
    for k in range(3):
        disk(ax, 0.55 + k * 3.6, 0.2, f"data-db-{k}", hot=(k == 1))
    ax.plot([7.6, 6.2], [2.95, 1.1], color=RED, lw=2.4)
    label(ax, 7.75, 1.7, "다시 붙임", fs=10.5, color=RED, bold=True, ha="left")


# ── 그림 4: 늘릴 때와 줄이거나 바꿀 때의 순서 ───────────────────────────
def order(ax):
    rows = [("늘릴 때", ["db-0", "db-1", "db-2"], "준비됨", True),
            ("줄이거나 바꿀 때", ["db-2", "db-1", "db-0"], "내림", False)]
    for r, (title, names, between, hot) in enumerate(rows):
        y = 1.9 - r * 1.7
        label(ax, 1.3, y + 0.4, title, fs=11, bold=True, color=RED if hot else "#222")
        for k, n in enumerate(names):
            x = 3.0 + k * 3.2
            pod(ax, x, y, 1.6, 0.8, n, hot=hot and k == 0)
            if k < 2:
                c = RED if hot else INK
                arrow(ax, (x + 1.7, y + 0.4), (x + 3.1, y + 0.4), color=c, ms=13, lw=1.8)
                label(ax, x + 2.4, y + 0.8, between, fs=9.5, color=c)


if __name__ == "__main__":
    make(deploy, "k8s27-deploy.svg", 0, 13, -0.2, 4.4)
    make(claims, "k8s27-claims.svg", -0.6, 10.5, -0.1, 4.9)
    make(reattach, "k8s27-reattach.svg", 0, 11, 0, 5.0)
    make(order, "k8s27-order.svg", 0, 11.7, 0.0, 3.0)

"""쿠버네티스 21편 그림 만들기. 실행: python lab/fig_k8s21.py  → docs/kubernetes/img/21/*.svg

예시는 이 편 안에서만 쓴다. 파드 web(app=web), api(app=api), db(app=db), 나중에 뜬 batch.
정책 db-in(db에 app=api 5432 허락), default-deny(모든 파드), api의 나가는 길(db 5432, DNS 53).
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 접속이 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("21", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def pod(ax, x, y, name, sub=None, w=2.4, h=1.1, fc="white"):
    """파드: 이름 라벨을 단 둥근 네모. 아래 줄은 라벨(고정폭)."""
    box(ax, x, y, w, h, fc=fc, ec=INK, lw=1.5)
    label(ax, x + w / 2, y + h * (0.66 if sub else 0.5), name, fs=11.5, bold=True, family=MONO)
    if sub:
        label(ax, x + w / 2, y + h * 0.3, sub, fs=10, family=MONO, color=INK)


def fence(ax, x, y, w, h, name, mono=True):
    """정책이 고른 파드를 두르는 빨간 테두리와 정책 이름."""
    box(ax, x, y, w, h, fc="none", ec=RED, lw=2.2)
    label(ax, x + 0.15, y + h + 0.3, name, fs=10.5, ha="left", color=RED, bold=True,
          family=MONO if mono else None)


def cross(ax, x, y, r=0.18, color=RED, lw=2.8):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def check(ax, x, y, color=RED):
    label(ax, x, y, "✓", fs=14, color=color, bold=True)


# ── 그림 1: 셋이 서로 다 닿고 web → db도 열려 있다 ─────────────────────
def opening(ax):
    pod(ax, 1.8, 3.9, "web", "app=web")
    pod(ax, 7.2, 3.9, "api", "app=api")
    pod(ax, 4.5, 0.4, "db", "app=db")
    label(ax, 0.4, 5.9, "바깥", fs=11, color=INK)
    arrow(ax, (0.75, 5.7), (2.0, 5.05), ms=13, lw=1.6)
    arrow(ax, (4.25, 4.45), (7.15, 4.45), ms=14, lw=1.8)
    arrow(ax, (8.2, 3.85), (6.6, 1.55), ms=14, lw=1.8)
    arrow(ax, (3.2, 3.85), (4.8, 1.55), color=RED, ms=15, lw=2.4)


# ── 그림 2: db-in이 붙은 db는 app=api의 5432만 받는다 ──────────────────
def allow(ax):
    pod(ax, 1.8, 3.9, "web", "app=web")
    pod(ax, 7.2, 3.9, "api", "app=api")
    pod(ax, 4.5, 0.4, "db", "app=db")
    fence(ax, 4.2, 0.15, 3.0, 1.6, "db-in")
    arrow(ax, (4.25, 4.45), (7.15, 4.45), ms=14, lw=1.8)
    arrow(ax, (8.2, 3.85), (6.95, 1.85), color=RED, ms=15, lw=2.4)
    label(ax, 7.85, 2.75, "app=api · 5432", fs=10, color=RED, bold=True, family=MONO, ha="left")
    check(ax, 7.45, 2.15)
    arrow(ax, (3.2, 3.85), (4.35, 2.1), color=GREY, ms=14, lw=1.8)
    cross(ax, 3.85, 2.85, color=INK)


# ── 그림 3: 모두 막기 뒤 연 세 길만 남는다 ─────────────────────────────
def deny(ax):
    ax.add_patch(Rectangle((0.8, 0.6), 11.0, 5.3, fill=False, ec=GREY, lw=1.4, ls="--"))
    label(ax, 1.0, 5.55, "default-deny", fs=10.5, ha="left", color=INK, family=MONO)
    for x, name in ((1.4, "web"), (5.2, "api"), (9.0, "db")):
        pod(ax, x, 3.1, name, f"app={name}")
    pod(ax, 5.2, 0.9, "batch", "app=batch")
    label(ax, 2.6, 6.95, "바깥", fs=11, color=INK)
    arrow(ax, (2.6, 6.7), (2.6, 4.25), color=RED, ms=15, lw=2.4)
    label(ax, 2.8, 6.25, "8080", fs=10, color=RED, bold=True, ha="left", family=MONO)
    arrow(ax, (3.85, 3.65), (5.15, 3.65), color=RED, ms=15, lw=2.4)
    label(ax, 4.5, 4.0, "8080", fs=10, color=RED, bold=True, family=MONO)
    arrow(ax, (7.65, 3.65), (8.95, 3.65), color=RED, ms=15, lw=2.4)
    label(ax, 8.3, 4.0, "5432", fs=10, color=RED, bold=True, family=MONO)
    arrow(ax, (6.4, 2.05), (6.4, 2.95), color=GREY, ms=13, lw=1.8)
    cross(ax, 6.4, 2.65, color=INK)
    arrow(ax, (3.4, 4.25), (9.5, 4.25), color=GREY, ms=13, lw=1.6, rad=-0.3)
    cross(ax, 9.0, 4.62, color=INK)


# ── 그림 4: api의 나가는 길은 DNS 53과 db 5432만 ──────────────────────
def egress(ax):
    pod(ax, 4.4, 1.9, "api", "app=api")
    fence(ax, 4.1, 1.6, 3.0, 1.7, "나가는 길", mono=False)
    pod(ax, 9.2, 3.4, "DNS", "53")
    pod(ax, 9.2, 0.3, "db", "app=db")
    arrow(ax, (7.15, 2.9), (9.15, 3.85), color=RED, ms=15, lw=2.4)
    label(ax, 7.9, 3.75, "① 53", fs=10.5, color=RED, bold=True)
    arrow(ax, (7.15, 2.0), (9.15, 0.95), color=RED, ms=15, lw=2.4)
    label(ax, 7.9, 1.05, "② 5432", fs=10.5, color=RED, bold=True)
    arrow(ax, (4.05, 2.45), (1.6, 2.45), color=GREY, ms=14, lw=1.8)
    cross(ax, 2.4, 2.45, color=INK)
    label(ax, 0.9, 2.45, "바깥", fs=11, color=INK)


if __name__ == "__main__":
    make(opening, "k8s21-open.svg", 10.0, 6.3)
    make(allow, "k8s21-allow.svg", 11.4, 5.3)
    make(deny, "k8s21-default-deny.svg", 12.2, 7.3, 0.3)
    make(egress, "k8s21-egress.svg", 11.8, 4.9)

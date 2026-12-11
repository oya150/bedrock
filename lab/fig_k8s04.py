"""쿠버네티스 4편 그림 만들기. 실행: python lab/fig_k8s04.py  → docs/kubernetes/img/04/*.svg

예시는 이 편 안에서만 쓴다. 노드 A에 웹 서버 파드 web과 데이터베이스 파드 db.
그림 안 글씨는 낱말과 짧은 코드만 둔다. 강조색은 빨강 하나. 화살표는 부탁(시스템 호출)이 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402

OUT = outdir("04", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    draw(ax)
    save(fig, OUT, name)


def unit(ax, x, y, w, h, name, sub="", hot=False, mono=True):
    """이름 라벨을 단 둥근 네모(컨테이너, 커널, 장치)."""
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
    c = RED if hot else "#222"
    label(ax, x + w / 2, y + h * (0.64 if sub else 0.5), name, fs=12, color=c, bold=True,
          family=MONO if mono else None)
    if sub:
        label(ax, x + w / 2, y + h * 0.3, sub, fs=10, color=c)


def node_frame(ax, x, y, w, h):
    box(ax, x, y, w, h, fc="white", ec=GREY, lw=1.4)
    label(ax, x + 0.25, y + h - 0.3, "노드 A", fs=11.5, color=GREY, bold=True, ha="left")


def crack(ax, x, y, s=0.35):
    ax.plot([x - s, x - s * 0.2, x + s * 0.1, x + s * 0.5, x + s],
            [y + 0.12, y - 0.1, y + 0.1, y - 0.12, y + 0.05], color=RED, lw=2.4)


# ── 그림 1: web과 db의 부탁이 커널 하나로 모인다 ────────────────────────
def shared(ax):
    node_frame(ax, 0.2, 1.7, 9.6, 5.0)
    unit(ax, 1.0, 4.6, 3.0, 1.2, "web", "nginx:1.25")
    unit(ax, 6.0, 4.6, 3.0, 1.2, "db", "postgres:16")
    unit(ax, 0.8, 2.1, 8.4, 0.9, "커널", hot=True, mono=False)
    arrow(ax, (2.5, 4.5), (4.2, 3.1), color=RED, lw=2.2, ms=15)
    arrow(ax, (7.5, 4.5), (5.8, 3.1), color=RED, lw=2.2, ms=15)
    label(ax, 5.0, 3.9, "시스템 호출", fs=10.5, color=RED, bold=True)
    unit(ax, 1.8, 0.2, 2.6, 0.8, "디스크", mono=False)
    unit(ax, 5.6, 0.2, 2.6, 0.8, "네트워크", mono=False)
    arrow(ax, (3.1, 2.0), (3.1, 1.1), lw=1.6, ms=13)
    arrow(ax, (6.9, 2.0), (6.9, 1.1), lw=1.6, ms=13)


# ── 그림 2: 같은 부탁인데 부른 쪽에 따라 답이 다르다 ───────────────────
def check(ax):
    unit(ax, 0.2, 3.6, 2.2, 1.0, "db")
    unit(ax, 0.2, 0.6, 2.2, 1.0, "web", hot=True)
    box(ax, 7.6, 1.2, 3.8, 2.8, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 9.5, 3.5, "커널", fs=12.5, bold=True)
    label(ax, 9.5, 2.75, "부른 프로세스의", fs=10)
    label(ax, 9.5, 2.3, "리눅스 네임스페이스", fs=10)
    label(ax, 9.5, 1.85, "확인", fs=10)
    # db 쪽
    arrow(ax, (2.5, 4.35), (7.5, 3.75), lw=1.8, ms=14)
    label(ax, 4.9, 4.6, "openat PG_VERSION", fs=10, family=MONO)
    arrow(ax, (7.5, 3.35), (2.5, 3.8), lw=1.8, ms=14)
    label(ax, 4.9, 3.25, "= 3", fs=11, bold=True, family=MONO)
    # web 쪽
    arrow(ax, (2.5, 1.35), (7.5, 1.85), lw=1.8, ms=14)
    label(ax, 4.9, 1.95, "openat PG_VERSION", fs=10, family=MONO)
    arrow(ax, (7.5, 1.45), (2.5, 0.85), color=RED, lw=2.2, ms=14)
    label(ax, 4.9, 0.6, "= -1 ENOENT", fs=11, color=RED, bold=True, family=MONO)


# ── 그림 3: 침입자는 커널로 내려가 db와 디스크에 닿는다 ─────────────────
def escape(ax):
    node_frame(ax, 0.2, 1.7, 9.6, 5.0)
    unit(ax, 1.0, 4.6, 3.0, 1.2, "web", "침입자", hot=True)
    unit(ax, 6.0, 4.6, 3.0, 1.2, "db", hot=True)
    ax.plot([5.0, 5.0], [4.4, 6.0], color=RED, lw=2, ls="--")
    box(ax, 0.8, 2.1, 8.4, 0.9, fc=PINK, ec=RED, lw=2.4)
    label(ax, 2.0, 2.55, "커널", fs=12, color=RED, bold=True)
    crack(ax, 3.3, 2.55)
    arrow(ax, (2.3, 4.5), (3.2, 3.1), color=RED, lw=2.4, ms=16)
    label(ax, 1.3, 3.75, "꾸민 부탁", fs=10.5, color=RED, bold=True)
    arrow(ax, (4.2, 3.1), (6.6, 4.5), color=RED, lw=2.4, ms=16)
    unit(ax, 3.6, 0.2, 2.8, 0.8, "디스크", hot=True, mono=False)
    arrow(ax, (5.0, 2.0), (5.0, 1.1), color=RED, lw=2.2, ms=14)


if __name__ == "__main__":
    make(shared, "k8s04-shared.svg", 10.0, 6.9)
    make(check, "k8s04-check.svg", 11.6, 5.0)
    make(escape, "k8s04-escape.svg", 10.0, 6.9)

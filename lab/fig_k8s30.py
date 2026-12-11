"""쿠버네티스 30편 그림 만들기. 실행: python lab/fig_k8s30.py  → docs/kubernetes/img/30/*.svg

예시는 이 편 안에서만 쓴다. 노드 A·B·C, Deployment web, StatefulSet 파드 db-0(27편과 같은 이름, 노드 B)과
그 디스크 신청서 data-db-0. 노드 B가 갑자기 멈춘다. 300초는 공식 문서의 기본 tolerationSeconds 다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 디스크에 쓰는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

OUT = outdir("30", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    draw(ax)
    save(fig, OUT, name)


def part(ax, x, y, w, h, name, sub="", hot=False, dim=False, code=False):
    """노드·파드·부품 하나. 이름은 위 줄, 아래 줄은 상태."""
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else PAPER)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.6)
    c = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + h * (0.68 if sub else 0.5), name, fs=11.5, color=c, bold=True,
          family=MONO if code else None)
    if sub:
        label(ax, x + w / 2, y + h * 0.3, sub, fs=10.5, color=c)


def cross(ax, x, y, r=0.2, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


# ── 그림 1: 신호 끊김 → NotReady·테인트 → 300초 → 내보내기·새 파드 ──
def time(ax):
    xs = [1.0, 4.2, 9.4, 12.4]
    names = ["신호 끊김", "NotReady · 테인트", "내보내기", "노드 C에 새 web"]
    ax.plot([0.4, 13.2], [1.5, 1.5], color=INK, lw=1.6)
    ax.plot([xs[1], xs[2]], [1.5, 1.5], color=RED, lw=4)
    for k, (x, n) in enumerate(zip(xs, names)):
        hot = k in (1, 2)
        ax.add_patch(Circle((x, 1.5), 0.16, fc=RED if hot else "white", ec=RED if hot else INK, lw=1.8, zorder=3))
        label(ax, x, 0.85, n, fs=11, bold=True)
    label(ax, (xs[1] + xs[2]) / 2, 2.25, "300초 (기본)", fs=12, color=RED, bold=True)
    label(ax, (xs[0] + xs[1]) / 2, 2.25, "정해 둔 시간", fs=10.5, color=INK)


# ── 그림 2: 꺼짐과 선만 끊김은 컨트롤 플레인 눈에 같다 ──
def same(ax):
    for p, (title, off) in enumerate([("전원 꺼짐", True), ("선만 끊김", False)]):
        x0 = 0.2 + p * 6.4
        box(ax, x0, 0.08, 6.0, 6.12, fc="white", ec=GREY if off else RED, lw=1.2 if off else 2.0, round_=False)
        label(ax, x0 + 3.0, 5.75, title, fs=12, bold=True, color=INK if off else RED)
        part(ax, x0 + 1.3, 4.2, 3.4, 1.1, "컨트롤 플레인", "신호 없음")
        if off:
            part(ax, x0 + 0.5, 0.6, 5.0, 2.6, "노드 B", dim=True)
            label(ax, x0 + 3.0, 1.4, "꺼짐", fs=11.5, color=GREY, bold=True)
        else:
            ax.plot([x0 + 3.0, x0 + 3.0], [3.25, 4.15], color=INK, lw=1.6)
            cross(ax, x0 + 3.0, 3.7)
            box(ax, x0 + 0.5, 0.35, 5.0, 2.85, fc=PAPER, ec=INK, lw=1.6)
            label(ax, x0 + 3.0, 2.85, "노드 B", fs=11.5, bold=True)
            part(ax, x0 + 0.8, 1.0, 1.9, 1.15, "db-0", "쓰는 중", hot=True, code=True)
            cylinder(ax, x0 + 3.7, 1.15, 1.3, 0.8, "", fc=PAPER)
            label(ax, x0 + 4.35, 0.55, "data-db-0", fs=9.5, family=MONO)
            arrow(ax, (x0 + 2.8, 1.55), (x0 + 3.6, 1.55), color=RED, ms=14, lw=2.2)


# ── 그림 3: 새 db-0과 옛 db-0이 한 디스크에 함께 쓴다 ──
def two(ax):
    part(ax, 0.3, 2.6, 3.4, 1.6, "노드 A", "새 db-0")
    part(ax, 8.3, 2.6, 3.4, 1.6, "노드 B", "옛 db-0")
    cylinder(ax, 5.0, 0.6, 2.0, 1.3, "", fc=PINK, ec=RED)
    label(ax, 6.0, 1.25, "data-db-0", fs=10.5, family=MONO, color=RED, bold=True)
    arrow(ax, (3.0, 2.5), (4.9, 1.6), color=RED, ms=16, lw=2.4)
    arrow(ax, (9.0, 2.5), (7.1, 1.6), color=RED, ms=16, lw=2.4)
    label(ax, 6.0, 3.0, "둘이 씀", fs=12, color=RED, bold=True)


if __name__ == "__main__":
    make(time, "k8s30-time.svg", 13.6, 2.8)
    make(same, "k8s30-same.svg", 12.8, 6.4)
    make(two, "k8s30-two.svg", 12.0, 4.5)

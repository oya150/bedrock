"""분산 시스템 7편 그림 만들기. 실행: python lab/fig_ds07.py  → docs/distributed/img/07/*.svg

예시는 이 편 안에서만 쓴다. 노드 A·B·C 세 대가 같은 키-값 데이터를 들고 리더를 뽑고 로그 항목을 확정한다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "노드 사이를 오가는 메시지" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("07", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
RH = 0.5  # 로그 한 줄 높이


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, w, h, name, sub=None, hot=False, off=False):
    """노드 하나: 둥근 네모 + 이름 + 작은 설명."""
    ec = RED if hot else (GREY if off else INK)
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if off else PAPER), ec=ec, lw=2.2 if hot else 1.6)
    color = RED if hot else (GREY if off else "#222")
    label(ax, x + w / 2, y + h - 0.32, name, fs=11.5, bold=True, color=color)
    if sub:
        label(ax, x + w / 2, y + h - 0.72, sub, fs=9.5, color=color)


def entry(ax, x, ytop, k, text, w=1.8, hot=False, dim=False, empty=False):
    """로그 k번째 줄(0부터). ytop은 첫 줄의 위 끝."""
    y = ytop - (k + 1) * RH
    if empty:
        ax.add_patch(Rectangle((x, y), w, RH, fc="white", ec=GREY, lw=1.2, ls="--"))
        label(ax, x + w / 2, y + RH / 2, text, fs=9, color=GREY)
        return
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else NOTE)
    ax.add_patch(Rectangle((x, y), w, RH, fc=fc, ec=ec, lw=2.0 if hot else 1.2))
    label(ax, x + w / 2, y + RH / 2, text, fs=10, family=MONO,
          color=RED if hot else (GREY if dim else "#222"), bold=hot)


def cross(ax, x, y):
    label(ax, x, y, "✕", fs=18, color=RED, bold=True)


def msg(ax, a, b, hot=False, dim=False):
    arrow(ax, a, b, color=RED if hot else (GREY if dim else INK), lw=2.2 if hot else 1.6, ms=14)


# ── 그림 1: B가 C의 표를 얻어 과반으로 리더가 된다 ───────────────────────
def vote(ax):
    node(ax, 0.3, 0.6, 3.0, 1.6, "노드 A", "멈춤", off=True)
    cross(ax, 3.1, 2.05)
    node(ax, 4.5, 0.6, 3.0, 1.6, "노드 B", "후보 · 임기 2", hot=True)
    label(ax, 6.0, 2.65, "내 표 1", fs=10, color=RED)
    node(ax, 8.7, 0.6, 3.0, 1.6, "노드 C", "임기 2")
    msg(ax, (7.65, 1.75), (8.55, 1.75), dim=True)
    label(ax, 8.1, 2.05, "표 부탁", fs=9.5, color=INK)
    msg(ax, (8.55, 1.0), (7.65, 1.0), hot=True)
    label(ax, 8.1, 0.7, "표", fs=10, color=RED, bold=True)
    label(ax, 6.0, 0.0, "2표 / 3대 → 리더", fs=12, color=RED, bold=True)


# ── 그림 2: 리더와 C, 두 대가 받아 적은 x=5를 확정한다 ────────────────────
def commit(ax):
    node(ax, 0.3, 0.6, 3.0, 2.9, "노드 A")
    entry(ax, 0.9, 2.65, 0, "x=1")
    entry(ax, 0.9, 2.65, 1, "y=2")
    entry(ax, 0.9, 2.65, 2, "가는 중", empty=True)
    node(ax, 4.5, 0.6, 3.0, 2.9, "노드 B", "리더 · 임기 2", hot=True)
    for k, t in enumerate(["x=1", "y=2"]):
        entry(ax, 5.1, 2.45, k, t)
    entry(ax, 5.1, 2.45, 2, "x=5", hot=True)
    node(ax, 8.7, 0.6, 3.0, 2.9, "노드 C")
    for k, t in enumerate(["x=1", "y=2"]):
        entry(ax, 9.3, 2.65, k, t)
    entry(ax, 9.3, 2.65, 2, "x=5", hot=True)
    msg(ax, (4.35, 2.0), (3.45, 2.0), dim=True)
    msg(ax, (7.65, 2.0), (8.55, 2.0))
    label(ax, 6.0, 0.0, "2 / 3 → 확정", fs=12, color=RED, bold=True)


# ── 그림 3: 갈라지면 과반 쪽만 확정한다 ───────────────────────────────────
def partition(ax):
    # 왼쪽: B 혼자
    ax.add_patch(FancyBboxPatch((0.2, 0.3), 3.4, 3.6, boxstyle="round,pad=0.06", fill=False, ec=GREY, lw=1.4, ls="--"))
    node(ax, 0.5, 0.9, 2.8, 2.6, "노드 B", "리더 · 임기 2")
    entry(ax, 1.0, 2.55, 0, "x=5")
    entry(ax, 1.0, 2.55, 1, "x=6", dim=True)
    label(ax, 1.9, 0.0, "1 / 3 확정 못함", fs=11, color=GREY)
    # 끊긴 자리
    ax.plot([4.2, 4.2], [0.1, 4.0], color=RED, lw=2.0, ls="--")
    label(ax, 4.2, 4.3, "끊김", fs=11, color=RED, bold=True)
    # 오른쪽: A와 C
    ax.add_patch(FancyBboxPatch((4.8, 0.3), 7.0, 3.6, boxstyle="round,pad=0.06", fill=False, ec=RED, lw=1.8))
    node(ax, 5.1, 0.9, 2.8, 2.6, "노드 A")
    entry(ax, 5.6, 2.75, 0, "x=5")
    entry(ax, 5.6, 2.75, 1, "x=7", hot=True)
    node(ax, 8.7, 0.9, 2.8, 2.6, "노드 C", "리더 · 임기 3", hot=True)
    entry(ax, 9.2, 2.55, 0, "x=5")
    entry(ax, 9.2, 2.55, 1, "x=7", hot=True)
    msg(ax, (8.55, 2.0), (8.05, 2.0))
    label(ax, 8.3, 0.0, "2 / 3 → 확정", fs=12, color=RED, bold=True)


if __name__ == "__main__":
    make(vote, "ds07-vote.svg", -0.4, 3.0)
    make(commit, "ds07-commit.svg", -0.4, 3.8)
    make(partition, "ds07-partition.svg", -0.4, 4.6)

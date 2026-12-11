"""쿠버네티스 15편 그림 만들기. 실행: python lab/fig_k8s15.py  → docs/kubernetes/img/15/*.svg

예시는 API 서버 이미지 api:2.0. 레이어 셋(바탕, 실행 도구, api), 이미지가 없는 새 노드 C(뒤 그림은 D).
4절은 레이어 안 파일 a~e 가운데 d만 시작에 필요하다.
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강. 화살표는 "받거나 펼치는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("15", topic="kubernetes")
LAYERS = ["바탕", "실행 도구", "api"]


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def tray(ax, x, y, w, h, name, hot=False):
    box(ax, x, y, w, h, fc=PAPER, ec=RED if hot else INK, lw=2.0 if hot else 1.5)
    label(ax, x + w / 2, y + h + 0.3, name, fs=11, bold=True, color=RED if hot else "#222")


# 그림 1: 묶음 셋을 받고 바탕부터 차례로 펼친다
def pull(ax):
    tray(ax, 0.2, 0.4, 2.6, 3.3, "레지스트리")
    for k, s in enumerate(LAYERS):
        cell(ax, 0.45, 0.7 + k * 0.95, 2.1, 0.7, s, fs=10.5)
    arrow(ax, (3.0, 2.05), (4.1, 2.05), color=RED, lw=2.2, ms=14)
    label(ax, 3.55, 2.4, "받기", fs=10.5, color=RED, bold=True)
    tray(ax, 4.3, 0.4, 7.4, 3.3, "노드 C")
    for k, s in enumerate(LAYERS):
        cell(ax, 4.55, 0.7 + k * 0.95, 1.9, 0.7, s + " 묶음", fs=9.5)
        arrow(ax, (6.6, 1.05 + k * 0.95), (7.6, 1.05 + k * 0.95), color=RED, lw=2, ms=12)
        label(ax, 7.1, 1.35 + k * 0.95, "①②③"[k], fs=10.5, color=RED, bold=True)
        cell(ax, 7.75, 0.7 + k * 0.95, 2.0, 0.7, s + " 파일", hot=True, fs=9.5)
    box(ax, 9.95, 2.6, 1.55, 0.8, fc=PINK, ec=RED, lw=2.0)
    label(ax, 10.72, 3.0, "컨테이너", fs=9.5, color=RED, bold=True)
    label(ax, 10.72, 2.3, "시작", fs=10, color=RED, bold=True)


# 그림 2: 보통 레이어와 eStargz 레이어
def lazy(ax):
    files = ["a", "b", "c", "d", "e"]
    # 위: 보통 레이어
    label(ax, 0.2, 5.0, "보통 레이어", fs=11, ha="left", bold=True)
    ax.add_patch(Rectangle((2.6, 4.65), 5.0, 0.7, fc=LIGHT, ec=INK, lw=1.4))
    for k, s in enumerate(files):
        label(ax, 3.1 + k * 1.0, 5.0, s, fs=12, color=RED if s == "d" else INK, bold=s == "d")
    arrow(ax, (2.9, 4.4), (6.25, 4.4), color=RED, lw=2, ms=12)
    label(ax, 7.9, 4.4, "a부터 풀기", fs=10.5, ha="left", color=RED, bold=True)
    # 아래: eStargz 레이어
    label(ax, 0.2, 2.95, "eStargz", fs=11, ha="left", bold=True)
    for k, s in enumerate(files):
        cell(ax, 2.6 + k * 1.0, 2.6, 0.9, 0.7, s, hot=(s == "d"), fs=12)
        if s != "d":
            label(ax, 2.6 + k * 1.0 + 0.45, 2.3, "나중에", fs=8.5, color=GREY)
    cell(ax, 7.6, 2.6, 1.2, 0.7, "목차", hot=True, fs=11)
    box(ax, 4.6, 0.0, 4.4, 1.1, fc=NOTE, ec=INK, lw=1.5)
    label(ax, 5.4, 0.55, "노드 C", fs=11, bold=True)
    label(ax, 7.6, 0.55, "컨테이너 시작", fs=10.5, color=RED, bold=True)
    arrow(ax, (8.2, 2.5), (7.4, 1.2), color=RED, lw=2, ms=12)
    label(ax, 8.15, 1.75, "①", fs=11, color=RED, bold=True)
    arrow(ax, (6.05, 2.5), (6.5, 1.2), color=RED, lw=2, ms=12)
    label(ax, 5.95, 1.8, "②", fs=11, color=RED, bold=True)


# 그림 3: 노드마다 미리 받기 파드, 새 노드 D는 받는 중
def prepull(ax):
    box(ax, 4.3, 3.6, 3.4, 0.75, fc=PAPER)
    label(ax, 6.0, 3.97, "DaemonSet", fs=11.5, bold=True)
    for k, n in enumerate("ABCD"):
        x = 0.3 + k * 2.95
        new = n == "D"
        tray(ax, x, 0.2, 2.5, 2.6, f"노드 {n}", hot=new)
        cell(ax, x + 0.2, 1.7, 2.1, 0.65, "미리 받기", hot=new, fs=10)
        if new:
            ax.add_patch(Rectangle((x + 0.2, 0.5), 2.1, 0.65, fc="white", ec=RED, lw=1.5, ls="--"))
            label(ax, x + 1.25, 0.82, "받는 중", fs=10, color=RED, bold=True)
        else:
            cell(ax, x + 0.2, 0.5, 2.1, 0.65, "api:2.0", fs=10)
        ax.plot([6.0, x + 1.25], [3.55, 3.35], color=GREY, lw=1.0)


if __name__ == "__main__":
    make(pull, "k8s15-pull.svg", 0.1, 4.3)
    make(lazy, "k8s15-lazy.svg", -0.2, 5.5)
    make(prepull, "k8s15-prepull.svg", 0.0, 4.5)

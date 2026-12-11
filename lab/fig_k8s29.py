"""쿠버네티스 29편 그림 만들기. 실행: python lab/fig_k8s29.py  → docs/kubernetes/img/29/*.svg

예시는 이 편 안에서만 쓴다. Deployment web(nginx:1.25)과 그 resourceVersion 4101 → 4102,
터미널 둘, etcd 세 대(etcd-1~3).
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 요청이 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

OUT = outdir("29", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    draw(ax)
    save(fig, OUT, name)


def part(ax, x, y, w, h, name, sub="", hot=False, dim=False, code=False):
    """부품이나 노드 하나. 이름은 위 줄, 아래 줄은 상태나 값."""
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else PAPER)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.6)
    c = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + h * (0.68 if sub else 0.5), name, fs=11.5, color=c, bold=True)
    if sub:
        label(ax, x + w / 2, y + h * 0.3, sub, fs=10.5, color=c, family=MONO if code else None)


def cross(ax, x, y, r=0.2, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


# ── 그림 1: 모든 부품은 API 서버와만 이어지고 etcd에 닿는 선은 하나 ──
def hub(ax):
    ax.add_patch(FancyBboxPatch((0.3, 0.2), 8.0, 6.3, boxstyle="round,pad=0.06", fill=False, ec=INK, lw=1.3,
                                ls="--"))
    label(ax, 0.55, 6.15, "컨트롤 플레인", fs=11, color=INK, bold=True, ha="left")
    api = (2.8, 2.9, 2.8, 1.0)
    cx, cy = api[0] + api[2] / 2, api[1] + api[3] / 2
    others = [((0.7, 4.6, 2.6, 0.9), "스케줄러"), ((5.3, 4.6, 2.6, 0.9), "컨트롤러"),
              ((9.4, 5.0, 2.8, 0.9), "kubelet · 노드 A"), ((9.4, 3.4, 2.8, 0.9), "kubelet · 노드 B"),
              ((9.4, 1.4, 2.8, 0.9), "kubectl")]
    for (x, y, w, h), _ in others:
        ax.plot([cx, x + w / 2], [cy, y + h / 2], color=GREY, lw=1.8, zorder=0)
    for (x, y, w, h), name in others:
        part(ax, x, y, w, h, name)
    part(ax, *api, "API 서버")
    ax.plot([cx, cx], [api[1], 1.55], color=RED, lw=3.2, zorder=0)
    cylinder(ax, cx - 0.75, 0.55, 1.5, 0.9, "", fc=PINK, ec=RED)
    label(ax, cx, 1.0, "etcd", fs=11.5, color=RED, bold=True)


# ── 그림 2: 4101을 보고 고친 두 요청 가운데 늦게 온 쪽이 거절된다 ──
def conflict(ax):
    part(ax, 0.3, 3.4, 2.8, 1.2, "터미널 1", "읽음 4101")
    part(ax, 0.3, 0.6, 2.8, 1.2, "터미널 2", "읽음 4101", hot=True)
    part(ax, 8.4, 1.8, 3.2, 1.6, "API 서버", "web  4101 → 4102", code=True)
    arrow(ax, (3.25, 4.0), (8.3, 3.1), ms=16, lw=2)
    label(ax, 3.6, 4.55, "① 4101 기준", fs=10.5, ha="left")
    label(ax, 5.5, 4.55, "replicas: 5", fs=10.5, family=MONO, ha="left")
    label(ax, 7.6, 3.75, "고침", fs=11, bold=True)
    arrow(ax, (3.25, 1.2), (8.3, 2.1), color=RED, ms=16, lw=2.4)
    label(ax, 3.6, 0.6, "② 4101 기준", fs=10.5, color=RED, bold=True, ha="left")
    label(ax, 5.5, 0.6, "image: nginx:1.26", fs=10.5, family=MONO, color=RED, bold=True, ha="left")
    cross(ax, 7.7, 2.0)
    label(ax, 10.0, 1.3, "409 Conflict", fs=10.5, family=MONO, color=RED, bold=True)


# ── 그림 3: 세 대 가운데 과반이 적어야 확정한다 ──
def quorum(ax):
    cases = [(0, "3/3 확정", False), (1, "2/3 확정", False), (2, "1/3 쓰기 멈춤", True)]
    for p, (down, text, hot) in enumerate(cases):
        x0 = 0.2 + p * 4.6
        box(ax, x0, 0.2, 4.3, 4.6, fc="white", ec=RED if hot else GREY, lw=2.0 if hot else 1.2, round_=False)
        for k in range(3):
            y = 3.5 - k * 1.05
            dead = k >= 3 - down
            part(ax, x0 + 0.4, y, 2.3, 0.8, f"etcd-{k + 1}", dim=dead)
            if dead:
                cross(ax, x0 + 3.3, y + 0.4, color=GREY)
            else:
                label(ax, x0 + 3.3, y + 0.4, "✓", fs=15, color=RED if hot else INK, bold=True)
        label(ax, x0 + 2.15, 0.6, text, fs=12, color=RED if hot else "#222", bold=True)


if __name__ == "__main__":
    make(hub, "k8s29-hub.svg", 12.5, 6.8)
    make(conflict, "k8s29-conflict.svg", 11.9, 4.9)
    make(quorum, "k8s29-quorum.svg", 14.0, 5.0)

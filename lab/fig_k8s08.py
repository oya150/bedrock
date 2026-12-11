"""쿠버네티스 8편 그림 만들기. 실행: python lab/fig_k8s08.py  → docs/kubernetes/img/08/*.svg

예시는 이 편 안에서만 쓴다. Deployment web, 파드 3개, 이미지 nginx:1.25, 환경 변수 LOG_LEVEL.
틀의 지문은 7c9d(고치기 전) → 5f8b(고친 뒤). 24편이 5f8b를 이어 받는다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나. 화살표는 "틀에서 만들어 냄" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("08", topic="kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def code(ax, x, y, s, hot=False, dim=False, fs=10.5):
    """고정폭 한 줄. 들여쓰기는 x로 한다."""
    label(ax, x, y, s, fs=fs, ha="left", family=MONO, color=RED if hot else (GREY if dim else "#222"), bold=hot)


def pod(ax, x, y, name, hot=False, dim=False, w=2.3, h=0.55, fs=9.5):
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE), ec=RED if hot else (GREY if dim else INK),
        lw=2.0 if hot else 1.3)
    label(ax, x + w / 2, y + h / 2, name, fs=fs, family=MONO, color=RED if hot else (GREY if dim else "#222"),
          bold=hot)


def tpl(ax, x, y, w, level, hot=False, dim=False):
    """파드 템플릿 상자(이미지와 LOG_LEVEL 두 줄)."""
    box(ax, x, y, w, 1.15, fc="white", ec=GREY if dim else INK, lw=1.4)
    code(ax, x + 0.15, y + 0.8, "image: nginx:1.25", dim=dim, fs=9.5)
    code(ax, x + 0.15, y + 0.32, f"LOG_LEVEL: {level}", hot=hot, dim=dim, fs=9.5)


def rs(ax, x, y, w, h, name, hot=False, dim=False):
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else PAPER), ec=RED if hot else (GREY if dim else INK),
        lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h - 0.3, "ReplicaSet", fs=10, color=RED if hot else (GREY if dim else INK))
    code(ax, x + w / 2, y + h - 0.68, name, hot=hot, dim=dim, fs=10.5)
    ax.texts[-1].set_ha("center")


# ── 그림 1: template: 아래 틀 하나로 파드 3개를 찍어 내고 replicas는 틀 밖 ──
def template(ax):
    ax.add_patch(Rectangle((0.2, 0.2), 4.8, 3.6, fc="white", ec=INK, lw=1.5))
    code(ax, 0.4, 3.4, "replicas: 3")
    label(ax, 3.6, 3.4, "틀 밖", fs=10, color=GREY)
    code(ax, 0.4, 2.85, "template:")
    box(ax, 0.65, 1.0, 4.1, 1.5, fc=PINK, ec=RED, lw=2.2)
    code(ax, 0.85, 2.1, "image: nginx:1.25")
    code(ax, 0.85, 1.5, "LOG_LEVEL: info")
    label(ax, 2.7, 0.55, "파드 템플릿", fs=11, color=RED, bold=True)
    for k, name in enumerate(["web-7c9d-m8x1z", "web-7c9d-p2v6x", "web-7c9d-w8n3m"]):
        y = 2.8 - k * 1.05
        arrow(ax, (4.85, 1.75), (6.55, y + 0.28), color=RED, lw=1.8, ms=13)
        pod(ax, 6.7, y, name, w=2.6)


# ── 그림 2: 틀이 바뀌면 지문이 바뀌고 빈 ReplicaSet이 새로 생긴다 ─────────
def hashrow(ax):
    rows = [(2.4, "info", "7c9d", False), (0.0, "warn", "5f8b", True)]
    for y, level, fp, hot in rows:
        tpl(ax, 0.15, y + 0.25, 3.3, level, hot=hot)
        arrow(ax, (3.6, y + 0.82), (4.25, y + 0.82), color=INK, lw=1.6, ms=13)
        box(ax, 4.4, y + 0.4, 1.4, 0.85, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2.0 if hot else 1.3)
        label(ax, 5.1, y + 1.55, "지문", fs=9.5, color=RED if hot else INK)
        code(ax, 5.1, y + 0.82, fp, hot=hot, fs=12)
        ax.texts[-1].set_ha("center")
        arrow(ax, (5.95, y + 0.82), (6.85, y + 0.82), color=INK, lw=1.6, ms=13)
        rs(ax, 7.0, y, 4.9, 1.95, f"web-{fp}", hot=hot)
        if hot:
            label(ax, 9.45, y + 0.5, "파드 0개", fs=10.5, color=RED)
        else:
            for k, s in enumerate(["m8x1z", "p2v6x", "w8n3m"]):
                pod(ax, 7.2 + k * 1.55, y + 0.25, s, w=1.45, fs=9)


# ── 그림 3: 개수만 바꾸면 같은 묶음에 더하고 틀 안을 바꾸면 새 묶음으로 ───
def scale(ax):
    # 왼쪽: replicas 3 → 5
    label(ax, 2.95, 4.5, "replicas: 3 → 5", fs=11, family=MONO, color=RED, bold=True)
    label(ax, 2.95, 3.95, "지문 7c9d 그대로", fs=10.5, color=INK)
    rs(ax, 0.2, 0.2, 5.5, 3.3, "web-7c9d")
    names = [("m8x1z", False), ("p2v6x", False), ("w8n3m", False), ("b4n6r", True), ("q1w8e", True)]
    for k, (s, hot) in enumerate(names):
        pod(ax, 0.45 + (k % 3) * 1.7, 1.75 - (k // 3) * 0.85, s, hot=hot, w=1.55, fs=9)
    ax.plot([6.3, 6.3], [0.1, 4.7], color=GREY, lw=1.2, ls="--")
    # 오른쪽: LOG_LEVEL info → warn
    label(ax, 9.65, 4.5, "LOG_LEVEL: info → warn", fs=11, family=MONO, color=RED, bold=True)
    label(ax, 9.65, 3.95, "지문 7c9d → 5f8b", fs=10.5, color=RED)
    rs(ax, 6.8, 0.2, 2.9, 3.3, "web-7c9d", dim=True)
    rs(ax, 9.95, 0.2, 2.9, 3.3, "web-5f8b", hot=True)
    for k in range(3):
        pod(ax, 7.0, 1.95 - k * 0.75, ["m8x1z", "p2v6x", "w8n3m"][k], dim=True, w=2.5, fs=9)
        pod(ax, 10.15, 1.95 - k * 0.75, ["a3k9d", "h6q2s", "z7c4p"][k], hot=True, w=2.5, fs=9)


if __name__ == "__main__":
    make(template, "k8s08-template.svg", 9.5, 4.0, 0.0)
    make(hashrow, "k8s08-hash.svg", 12.0, 4.5, -0.1)
    make(scale, "k8s08-scale.svg", 13.0, 4.8, 0.0)

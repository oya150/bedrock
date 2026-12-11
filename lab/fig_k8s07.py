"""쿠버네티스 7편 그림 만들기. 실행: python lab/fig_k8s07.py  → docs/kubernetes/img/07/*.svg

예시는 이 편 안에서만 쓴다. Deployment web, 파드 3개, 이미지 nginx:1.25.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "문서나 요청이 가는 길"(그림 2는 되풀이 차례) 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, NOTE, PAPER, PINK, RED, arrow, box, canvas,  # noqa: E402
                    cylinder, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("07", topic="kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.18, color=RED, lw=2.6):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def doc(ax, x, y, w, lines, title, hot=()):
    """접힌 모서리 종이. lines는 고정폭 글씨(앞 빈칸 없이)."""
    h = 0.35 + 0.48 * len(lines)
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=1.5))
    ax.plot([x + w - 0.3, x + w], [y + h, y + h - 0.3], color=INK, lw=1.2)
    label(ax, x + 0.1, y + h + 0.25, title, fs=10.5, ha="left", color=INK, family=MONO)
    ty = y + h - 0.42
    for k, s in enumerate(lines):
        on = k in hot
        if on:
            ax.add_patch(Rectangle((x + 0.08, ty - 0.21), w - 0.16, 0.42, fc=PINK, ec=RED, lw=1.3))
        label(ax, x + 0.2, ty, s, fs=10.5, ha="left", family=MONO, color=RED if on else "#222", bold=on)
        ty -= 0.48
    return h


def node(ax, x, y, w, h, name):
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + w / 2, y + h - 0.28, name, fs=11, bold=True)


def pod(ax, x, y, name, hot=False, gone=False, w=1.55, h=0.6):
    if gone:
        ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=RED, lw=1.6, ls="--"))
        label(ax, x + w / 2, y + h / 2, name, fs=10, color=RED, family=MONO)
        cross(ax, x + 0.2, y + h + 0.18, r=0.14)
        return
    box(ax, x, y, w, h, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2.0 if hot else 1.3)
    label(ax, x + w / 2, y + h / 2, name, fs=10, family=MONO, color=RED if hot else "#222", bold=hot)


# ── 그림 1: 매니페스트가 저장소에 원하는 상태로 남았지만 노드는 비어 있다 ──
def manifest(ax):
    doc(ax, 0.0, 2.2, 3.9, ["kind: Deployment", "replicas: 3", "image: nginx:1.25"], "web.yaml", hot=(1,))
    arrow(ax, (4.0, 2.95), (4.85, 2.95), color=INK, lw=1.8, ms=14)
    label(ax, 4.45, 3.3, "apply", fs=10, family=MONO, color=INK)
    box(ax, 5.0, 2.5, 2.0, 0.9, fc=PAPER)
    label(ax, 6.0, 2.95, "API 서버", fs=11.5, bold=True)
    arrow(ax, (7.15, 2.95), (7.95, 2.95), color=INK, lw=1.8, ms=14)
    cylinder(ax, 8.1, 2.0, 2.6, 1.9, "", fc=PINK, ec=RED, color=RED)
    label(ax, 9.4, 3.05, "원하는 상태", fs=10.5, color=RED, bold=True)
    label(ax, 9.4, 2.55, "파드 3개", fs=11.5, color=RED, bold=True)
    label(ax, 9.4, 4.3, "저장소", fs=10.5, color=INK)
    node(ax, 5.0, 0.0, 2.5, 1.4, "노드 A")
    node(ax, 8.1, 0.0, 2.5, 1.4, "노드 B")
    label(ax, 6.25, 0.5, "비어 있음", fs=10, color=GREY)
    label(ax, 9.35, 0.5, "비어 있음", fs=10, color=GREY)
    label(ax, 2.6, 0.7, "지금 상태 파드 0개", fs=11, color=INK, bold=True)


# ── 그림 2: 지켜보기 → 비교하기 → 맞추기 → 다시 지켜보기 ────────────────
def loop(ax):
    w, h = 3.2, 1.2
    spots = {"watch": (3.4, 3.4), "diff": (6.2, 0.6), "fix": (0.6, 0.6)}
    texts = {"watch": ("지켜보기", "지금 상태"), "diff": ("비교하기", "원하는 상태와 지금 상태"),
             "fix": ("맞추기", "차이만큼 만들기·지우기")}
    for k, (x, y) in spots.items():
        box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
        a, b = texts[k]
        label(ax, x + w / 2, y + h * 0.66, a, fs=12, bold=True)
        label(ax, x + w / 2, y + h * 0.3, b, fs=9.5, color=INK)
    arrow(ax, (6.7, 3.95), (7.9, 1.95), color=RED, lw=2.2, ms=15, rad=-0.25)
    arrow(ax, (6.0, 1.2), (3.95, 1.2), color=RED, lw=2.2, ms=15)
    arrow(ax, (2.1, 1.95), (3.3, 3.95), color=RED, lw=2.2, ms=15, rad=-0.25)
    label(ax, 5.0, 2.35, "되풀이", fs=12, color=RED, bold=True)


# ── 그림 3: 하나가 지워져 2개 → 컨트롤러가 1개 만들어 3개 ──────────────
def refill(ax):
    def scene(x0, title, now, pods):
        label(ax, x0 + 2.55, 3.7, title, fs=11.5, bold=True)
        label(ax, x0 + 2.55, 3.15, f"원하는 3 · 지금 {now}", fs=10.5, color=RED if now == 2 else INK,
              bold=now == 2)
        node(ax, x0, 0.2, 5.1, 2.4, "노드 A")
        for k, (name, kind) in enumerate(pods):
            pod(ax, x0 + 0.1 + k * 1.67, 0.75, name, hot=kind == "hot", gone=kind == "gone")

    scene(0.2, "지운 직후", 2, [("k2p4q", "gone"), ("m8x1z", ""), ("t5r7v", "")])
    scene(7.4, "맞춘 뒤", 3, [("m8x1z", ""), ("t5r7v", ""), ("w8n3m", "hot")])
    arrow(ax, (5.55, 1.4), (7.25, 1.4), color=RED, lw=2.2, ms=15)
    label(ax, 6.4, 2.25, "컨트롤러", fs=10.5, color=RED, bold=True)
    label(ax, 6.4, 1.8, "1개 만들기", fs=10, color=RED)


if __name__ == "__main__":
    make(manifest, "k8s07-manifest.svg", 10.8, 4.6, -0.1)
    make(loop, "k8s07-loop.svg", 10.0, 4.8, 0.4)
    make(refill, "k8s07-refill.svg", 12.7, 4.0, 0.0)

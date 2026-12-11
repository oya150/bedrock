"""쿠버네티스 20편 그림 만들기. 실행: python lab/fig_k8s20.py  → docs/kubernetes/img/20/*.svg

예시는 이 편 안에서만 쓴다. Service web·api·docs, 호스트 example.com·docs.example.com,
바깥 주소 203.0.113.10, Service api 주소 10.96.0.11, 새 판 api-v2.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 요청이 가는 길만 뜻한다. Gateway에 붙는 관계는 화살표 없는 선으로 그린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("20", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def thing(ax, x, y, w, h, name, sub=None, hot=False, mono_name=False, mono_sub=True, fs=11.5):
    """파드·Service·장치: 이름 라벨을 단 둥근 네모. 아래 줄은 주소나 값."""
    box(ax, x, y, w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.0 if hot else 1.5)
    c = RED if hot else "#222"
    label(ax, x + w / 2, y + h * (0.68 if sub else 0.5), name, fs=fs, color=c, bold=True,
          family=MONO if mono_name else None)
    if sub:
        label(ax, x + w / 2, y + h * 0.3, sub, fs=10.5, color=c, family=MONO if mono_sub else None)


def cluster(ax, x, y, w, h):
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + 0.25, y + h - 0.35, "클러스터", fs=11.5, ha="left", bold=True)


def cross(ax, x, y, r=0.22, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


# ── 그림 1: 바깥 브라우저는 Service 주소에 닿지 못한다 ─────────────────
def opening(ax):
    cluster(ax, 5.0, 0.4, 8.4, 4.4)
    thing(ax, 5.8, 2.6, 2.6, 1.2, "web 파드")
    thing(ax, 10.2, 1.1, 2.8, 1.3, "Service api", "10.96.0.11")
    arrow(ax, (8.45, 3.0), (10.4, 2.45), ms=15, lw=1.8)
    thing(ax, 0.3, 1.15, 2.6, 1.2, "브라우저")
    arrow(ax, (2.95, 1.75), (4.95, 1.75), color=RED, ms=15, lw=2.4)
    label(ax, 3.9, 2.25, "10.96.0.11", fs=10, color=RED, bold=True, family=MONO)
    cross(ax, 5.0, 1.75)


# ── 그림 2: 문 하나의 규칙표가 호스트·경로로 요청을 나눈다 ─────────────
def rules(ax):
    reqs = [("example.com/api/items", 3.9, True), ("example.com/", 2.8, False), ("docs.example.com/", 1.7, False)]
    rows = [("example.com   /api → api", True), ("example.com   /    → web", False),
            ("docs.example.com /  → docs", False)]
    box(ax, 4.6, 0.9, 6.0, 4.3, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 7.6, 4.75, "203.0.113.10", fs=11, bold=True, family=MONO)
    for (req, y, hot), (row, rhot) in zip(reqs, rows):
        label(ax, 0.2, y, req, fs=10, ha="left", color=RED if hot else "#222", bold=hot, family=MONO)
        arrow(ax, (0.4 + 0.175 * len(req), y), (4.85, y),
              color=RED if hot else INK, ms=13, lw=2.0 if hot else 1.5)
        ax.add_patch(Rectangle((4.9, y - 0.3), 5.4, 0.6, fc=PINK if rhot else "white", ec=RED if rhot else INK,
                               lw=1.8 if rhot else 1.2))
        label(ax, 5.05, y, row, fs=10, ha="left", color=RED if rhot else "#222", bold=rhot, family=MONO)
    for name, y, hot in (("api", 3.9, True), ("web", 2.8, False), ("docs", 1.7, False)):
        thing(ax, 11.9, y - 0.45, 2.4, 0.9, name, hot=hot, mono_name=True)
        arrow(ax, (10.35, y), (11.85, y), color=RED if hot else INK, ms=13, lw=2.0 if hot else 1.5)


# ── 그림 3: 로드밸런서 → Ingress 컨트롤러 → api 파드 ─────────────────
def path(ax):
    label(ax, 1.4, 3.4, "example.com/api/items", fs=9.5, family=MONO)
    thing(ax, 0.2, 1.8, 2.4, 1.0, "브라우저")
    thing(ax, 3.4, 1.8, 2.6, 1.0, "로드밸런서", "203.0.113.10", fs=11)
    cluster(ax, 6.7, 0.2, 8.3, 3.9)
    thing(ax, 7.2, 1.7, 3.2, 1.2, "Ingress 컨트롤러", "파드", hot=True, mono_sub=False, fs=11)
    thing(ax, 12.2, 1.8, 2.4, 1.0, "api 파드")
    arrow(ax, (2.65, 2.3), (3.35, 2.3), ms=13, lw=1.8)
    label(ax, 3.0, 2.65, "①", fs=11)
    arrow(ax, (6.05, 2.3), (7.15, 2.3), ms=13, lw=1.8)
    label(ax, 6.6, 2.65, "②", fs=11)
    arrow(ax, (10.45, 2.3), (12.15, 2.3), color=RED, ms=15, lw=2.4)
    label(ax, 11.3, 2.7, "③", fs=11, color=RED, bold=True)
    label(ax, 8.8, 1.15, "/api 읽기", fs=10.5, color=RED, bold=True)
    label(ax, 8.8, 0.65, "TLS 풀기", fs=10.5, color=RED, bold=True)


# ── 그림 4: GatewayClass · Gateway · HTTPRoute 둘 ──────────────────
def gateway(ax):
    thing(ax, 3.6, 5.6, 5.8, 1.0, "GatewayClass", "컨트롤러 종류", mono_name=True, mono_sub=False)
    ax.plot([6.5, 6.5], [5.55, 4.95], color=INK, lw=1.6)
    thing(ax, 3.0, 3.6, 7.0, 1.3, "Gateway site", "443 · example.com · 인증서", mono_sub=False)
    label(ax, 10.3, 4.25, "운영자", fs=11, ha="left", color=INK)
    thing(ax, 0.3, 0.9, 5.4, 1.5, "HTTPRoute web", "/ → web")
    thing(ax, 7.3, 0.9, 5.4, 1.5, "HTTPRoute api", "/api → api 90, api-v2 10", hot=True)
    label(ax, 3.0, 0.4, "web 개발자", fs=11, color=INK)
    label(ax, 10.0, 0.4, "api 개발자", fs=11, color=RED, bold=True)
    ax.plot([3.0, 5.0], [2.45, 3.55], color=INK, lw=1.6)
    ax.plot([10.0, 8.0], [2.45, 3.55], color=RED, lw=2.2)


if __name__ == "__main__":
    make(opening, "k8s20-open.svg", 13.6, 5.0)
    make(rules, "k8s20-rules.svg", 14.6, 5.4, 0.6)
    make(path, "k8s20-path.svg", 15.2, 4.4)
    make(gateway, "k8s20-gateway.svg", 13.0, 6.8)

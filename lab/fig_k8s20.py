"""쿠버네티스 20편 그림 만들기. 실행: python lab/fig_k8s20.py  → docs/kubernetes/img/20/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 강조는 빨강 하나.
예시는 빵집 주문 앱. 손님 휴대폰은 클러스터 바깥. Service web(화면)과 order(주문, 10.96.0.20).
바깥 주소는 문서용 주소 203.0.113.10·11, 호스트 bakery.example, 경로 / 와 /order.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box,  # noqa: E402
                    canvas, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("20", "kubernetes")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]


def one(draw, name, size=(7.2, 3.8), lim=(12, 6.6)):
    fig, ax = canvas(*size, *lim)
    draw(ax)
    save(fig, OUT, name)


def phone(ax, x, y, w=1.3, h=2.2):
    box(ax, x, y, w, h, fc="white")
    ax.add_patch(Rectangle((x + 0.15, y + 0.35), w - 0.3, h - 0.7, fc=LIGHT, ec=GREY, lw=0.8))
    label(ax, x + w / 2, y + h / 2, "휴대폰", fs=9.5)


def cluster(ax, x, y, w, h, name="클러스터"):
    ax.add_patch(Rectangle((x, y), w, h, fc=PAPER, ec=INK, lw=2.0))
    label(ax, x + 0.2, y + h - 0.3, name, fs=10.5, ha="left", bold=True, color=INK)


def item(ax, x, y, title, sub=None, w=2.4, h=0.95, hot=False, dash=False):
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else NOTE, ec=RED if hot else INK,
                           lw=1.8 if hot else 1.3, ls="--" if dash else "-"))
    c = RED if hot else "#222"
    if sub:
        label(ax, x + w / 2, y + h * 0.66, title, fs=10, color=c, bold=hot)
        label(ax, x + w / 2, y + h * 0.28, sub, fs=9.5, family=MONO, color=c)
    else:
        label(ax, x + w / 2, y + h / 2, title, fs=10, color=c, bold=hot)


# 1절 ─────────────────────────────────────────────────────────────
def opening(ax):
    label(ax, 0.7, 6.2, "인터넷", fs=10.5, color=INK)
    phone(ax, 0.1, 2.4, w=1.2)
    cluster(ax, 3.0, 0.4, 8.8, 5.9)
    item(ax, 3.5, 4.0, "주문 화면 파드", w=2.5)
    item(ax, 6.6, 2.5, "Service order", "10.96.0.20", w=2.5)
    for k in range(3):
        item(ax, 9.6, 4.2 - k * 1.3, "주문 처리", w=1.9, h=0.8)
    arrow(ax, (4.75, 3.95), (7.3, 3.5), color=INK, ms=12)
    arrow(ax, (9.15, 3.0), (9.55, 3.0), color=INK, ms=10)
    arrow(ax, (1.45, 3.3), (2.95, 3.3), color=RED, ms=14)
    label(ax, 2.2, 3.75, "10.96.0.20", fs=8, family=MONO, color=RED)
    label(ax, 3.0, 3.3, "✗", fs=20, color=RED, bold=True)


# 2절 ─────────────────────────────────────────────────────────────
def lb_each(ax):
    phone(ax, 0.3, 2.2)
    cluster(ax, 5.0, 0.4, 6.8, 5.9)
    for k, (svc, ip, hot) in enumerate((("web", "203.0.113.10", False), ("order", "203.0.113.11", True))):
        y = 4.0 - k * 2.5
        item(ax, 3.5, y, "로드밸런서", ip, w=2.8, hot=hot)
        item(ax, 8.4, y, f"Service {svc}", w=2.6)
        arrow(ax, (1.7, 3.3), (3.45, y + 0.47), color=RED if hot else INK, ms=12)
        arrow(ax, (6.4, y + 0.47), (8.35, y + 0.47), color=RED if hot else INK, ms=12)


# 3절 ─────────────────────────────────────────────────────────────
def ingress_rules(ax):
    phone(ax, 0.3, 2.2)
    cluster(ax, 3.2, 0.4, 8.6, 5.9)
    item(ax, 2.4, 2.75, "문", "203.0.113.10", w=2.2)
    box(ax, 5.3, 2.0, 3.2, 2.5, fc="white")
    label(ax, 6.9, 4.1, "bakery.example", fs=10, family=MONO, bold=True)
    ax.add_patch(Rectangle((5.45, 2.95), 2.9, 0.6, fc=PINK, ec=RED, lw=1.5))
    label(ax, 6.9, 3.25, "/order → order", fs=10, family=MONO, color=RED, bold=True)
    label(ax, 6.9, 2.4, "/  → web", fs=10, family=MONO)
    item(ax, 9.3, 3.7, "Service order", w=2.3, hot=True)
    item(ax, 9.3, 1.5, "Service web", w=2.3)
    arrow(ax, (1.7, 3.3), (2.35, 3.2), color=INK, ms=12)
    arrow(ax, (4.7, 3.2), (5.25, 3.2), color=INK, ms=12)
    arrow(ax, (8.55, 3.3), (9.25, 4.1), color=RED, ms=12)
    arrow(ax, (8.55, 2.4), (9.25, 2.0), color=INK, ms=12)


# 4절 ─────────────────────────────────────────────────────────────
def controller(ax):
    box(ax, 0.2, 3.0, 3.2, 2.4, fc="white")
    label(ax, 1.8, 5.0, "Ingress", fs=11, bold=True)
    for k, r in enumerate(("bakery.example", "/order → order", "/  → web")):
        label(ax, 1.8, 4.45 - k * 0.48, r, fs=9.5, family=MONO)
    item(ax, 4.75, 3.6, "Ingress 컨트롤러", w=2.5, h=1.2, hot=True)
    box(ax, 8.6, 3.0, 3.2, 2.4, fc=NOTE)
    label(ax, 10.2, 5.0, "프록시 설정", fs=11, bold=True)
    for k, r in enumerate(("/order → order", "/  → web")):
        label(ax, 10.2, 4.3 - k * 0.55, r, fs=9.5, family=MONO, color=RED)
    arrow(ax, (4.7, 4.2), (3.55, 4.2), color=INK, ms=12)
    label(ax, 4.1, 4.75, "① 읽기", fs=9.5, color=INK)
    arrow(ax, (7.3, 4.2), (8.45, 4.2), color=RED, ms=12)
    label(ax, 7.9, 4.75, "② 바꾸기", fs=9.5, color=RED)
    ax.add_patch(Rectangle((2.6, 0.5), 6.8, 1.4, fc="white", ec=GREY, lw=1.3, ls="--"))
    label(ax, 6.0, 1.2, "컨트롤러 없음  →  아무 일 없음", fs=10.5, color=INK)


def path(ax):
    phone(ax, 0.2, 1.9, w=1.2, h=2.0)
    label(ax, 0.8, 1.45, "bakery.example/order", fs=8.5, family=MONO, color=INK)
    item(ax, 2.0, 2.45, "로드밸런서", "203.0.113.10", w=2.2)
    cluster(ax, 4.6, 0.6, 7.3, 4.0)
    item(ax, 5.0, 2.45, "Ingress", "컨트롤러", w=2.0, hot=True)
    label(ax, 6.0, 1.95, "자물쇠 풀기", fs=9.5, color=RED)
    item(ax, 7.6, 2.45, "Service order", w=2.0)
    item(ax, 10.1, 2.45, "주문 처리", w=1.6)
    for (a, b), n, hot in (((1.45, 1.95), "①", False), ((4.25, 4.95), "②", False),
                           ((7.05, 7.55), "③", True), ((9.65, 10.05), "④", True)):
        arrow(ax, (a, 2.9), (b, 2.9), color=RED if hot else INK, ms=11)
        label(ax, (a + b) / 2, 3.3, n, fs=9.5, color=RED if hot else INK)
    label(ax, 7.3, 1.45, "/order", fs=9, family=MONO, color=RED)


# 5절 ─────────────────────────────────────────────────────────────
def ingress_mixed(ax):
    box(ax, 2.6, 0.4, 5.6, 5.8, fc="white")
    label(ax, 5.4, 5.8, "Ingress 한 장", fs=11, bold=True)
    rows = [((4.1, 5.3), ["tls 인증서", "bakery.example"], "운영", False),
            ((2.2, 3.9), ["/order → order", "/  → web"], "주문 팀 · 화면 팀", False),
            ((0.6, 2.0), ["annotation"], "컨트롤러마다 다름", True)]
    for (y0, y1), lines, who, hot in rows:
        ax.add_patch(Rectangle((2.9, y0), 5.0, y1 - y0, fc=PINK if hot else NOTE, ec=RED if hot else INK,
                               lw=1.6 if hot else 1.1))
        mid = (y0 + y1) / 2
        for k, s in enumerate(lines):
            label(ax, 5.4, mid + (len(lines) - 1) * 0.24 - k * 0.48, s, fs=10, family=MONO,
                  color=RED if hot else "#222")
        label(ax, 8.6, mid, who, fs=10, ha="left", color=RED if hot else INK, bold=hot)
        arrow(ax, (8.5, mid), (7.95, mid), color=RED if hot else INK, ms=10)


# 6절 ─────────────────────────────────────────────────────────────
def gateway_layers(ax):
    item(ax, 4.0, 5.3, "GatewayClass", "문지기 종류", w=4.0, h=1.0)
    item(ax, 3.5, 3.2, "Gateway  bakery", "203.0.113.10 · 인증서", w=5.0, h=1.1)
    label(ax, 8.7, 3.75, "운영", fs=10, ha="left", color=INK)
    item(ax, 0.6, 0.5, "web-route", "/  → web", w=3.6, h=1.1)
    label(ax, 2.4, 0.15, "화면 팀", fs=10, color=INK)
    item(ax, 7.8, 0.5, "order-route", "/order → order", w=3.6, h=1.1, hot=True)
    label(ax, 9.6, 0.15, "주문 팀", fs=10, color=RED, bold=True)
    arrow(ax, (6.0, 4.35), (6.0, 5.25), color=INK, ms=11)
    arrow(ax, (2.4, 1.65), (4.6, 3.15), color=INK, ms=11)
    arrow(ax, (9.6, 1.65), (7.4, 3.15), color=RED, ms=11)
    label(ax, 3.0, 2.6, "붙기", fs=9.5, color=INK)
    label(ax, 9.0, 2.6, "붙기", fs=9.5, color=RED)


def weight(ax):
    for k in range(10):
        hot = k == 9
        r, c = divmod(k, 2)
        x, y = 0.4 + c * 0.75, 5.3 - r * 0.95
        ax.add_patch(Rectangle((x, y), 0.6, 0.6, fc=PINK if hot else NOTE, ec=RED if hot else INK,
                               lw=1.6 if hot else 1.0))
    label(ax, 1.1, 0.4, "주문 10", fs=10, color=INK)
    item(ax, 3.2, 2.7, "order-route", "/order", w=2.8, h=1.1)
    item(ax, 8.6, 4.2, "Service order", w=2.8)
    item(ax, 8.6, 1.4, "Service order-v2", w=2.8, hot=True)
    arrow(ax, (2.0, 3.25), (3.15, 3.25), color=INK, ms=12)
    arrow(ax, (6.05, 3.5), (8.55, 4.65), color=INK, ms=13)
    label(ax, 7.2, 4.5, "9", fs=14, bold=True)
    arrow(ax, (6.05, 3.0), (8.55, 1.85), color=RED, ms=13)
    label(ax, 7.2, 2.0, "1", fs=14, color=RED, bold=True)


if __name__ == "__main__":
    one(opening, "k8s20-open.svg")
    one(lb_each, "k8s20-lb-each.svg")
    one(ingress_rules, "k8s20-ingress-rules.svg")
    one(controller, "k8s20-controller.svg")
    one(path, "k8s20-path.svg", size=(7.2, 2.9), lim=(12, 5.0))
    one(ingress_mixed, "k8s20-ingress-mixed.svg")
    one(gateway_layers, "k8s20-gateway-layers.svg")
    one(weight, "k8s20-weight.svg")

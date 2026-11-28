"""서버 네트워크 4편(로드밸런서) 그림. 실행: python lab/fig_sn04.py  → docs/server-network/img/04/*.svg

예시는 빵집 서버 세 대(서버 1·2·3)와 그 앞의 로드밸런서 하나를 편 끝까지 잇는다.
주소는 문서용 예시 대역(203.0.113.0/24)과 사설 대역(10.0.0.0/8)만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("04", "server-network")


def make(draw, name, w=12, h=6, y0=0.0, size=7.2):
    """가로 0~w, 세로 y0~h 만 남겨 그린다. 빈 아래쪽이 남지 않게."""
    fig, ax = canvas(size, size * (h - y0) / w, w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def phone(ax, x, y, hot=False):
    ax.add_patch(Rectangle((x, y), 0.45, 0.75, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.4))
    ax.plot([x + 0.15, x + 0.3], [y + 0.1, y + 0.1], color=RED if hot else INK, lw=1.2)


def server(ax, x, y, name, sub="", hot=False, dead=False, w=2.2, h=0.8):
    if dead:
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=RED, lw=1.8, ls="--"))
        label(ax, x + w / 2, y + h / 2 + (0.13 if sub else 0), name, fs=11.5, color=RED)
    else:
        cell(ax, x, y, w, h, "", hot=hot)
        label(ax, x + w / 2, y + h / 2 + (0.13 if sub else 0), name, fs=11.5, color=RED if hot else "#222", bold=hot)
    if sub:
        label(ax, x + w / 2, y + h / 2 - 0.2, sub, fs=9, color=RED if hot else INK)


def lb(ax, x, y, sub="", hot=False, w=2.3, h=1.0):
    box(ax, x, y, w, h, fc=PINK if hot else NOTE, ec=RED if hot else INK)
    label(ax, x + w / 2, y + h / 2 + (0.15 if sub else 0), "로드밸런서", fs=11.5, color=RED if hot else "#222", bold=True)
    if sub:
        label(ax, x + w / 2, y + h / 2 - 0.22, sub, fs=9.5, color=RED if hot else INK)


SY = [4.4, 2.6, 0.8]  # 서버 1·2·3 아래쪽 y


# ── 그림 1: 서버 한 대에 몰려요 ────────────────────────────────────
def before(ax):
    for k in range(6):
        y = 0.4 + k * 0.85
        phone(ax, 0.6, y)
        arrow(ax, (1.15, y + 0.38), (7.3, 2.95), color=INK, ms=11, lw=1.2)
    server(ax, 7.4, 2.5, "빵집 서버", hot=True, w=2.6, h=0.9)
    label(ax, 8.7, 1.9, "멈춤", fs=12.5, color=RED, bold=True)


# ── 그림 2: 앞에 로드밸런서 ───────────────────────────────────────
def front(ax):
    for k, y in enumerate([4.3, 2.65, 1.0]):
        phone(ax, 0.5, y)
        arrow(ax, (1.05, y + 0.38), (3.55, 3.0), color=INK, ms=11, lw=1.3)
    lb(ax, 3.65, 2.5, "203.0.113.10", hot=True)
    for k, y in enumerate(SY):
        server(ax, 8.6, y, f"서버 {k + 1}", f"10.0.0.1{k + 1}")
        arrow(ax, (6.05, 3.0), (8.5, y + 0.4), color=INK, ms=12, lw=1.4)


# ── 그림 3: 라운드 로빈 ───────────────────────────────────────────
def rr(ax):
    label(ax, 0.9, 2.95, "주문", fs=11, color=INK)
    label(ax, 0.9, 1.35, "서버", fs=11, color=INK)
    for k in range(6):
        x = 1.8 + k * 1.6
        hot = k == 3
        cell(ax, x, 2.6, 1.2, 0.7, str(k + 1), hot=hot, fs=12)
        arrow(ax, (x + 0.6, 2.55), (x + 0.6, 1.8), color=RED if hot else INK, ms=11, lw=1.4)
        cell(ax, x, 1.0, 1.2, 0.7, str(k % 3 + 1), hot=hot, fs=12)


# ── 그림 4: 최소 연결 ─────────────────────────────────────────────
def least(ax):
    cell(ax, 0.3, 2.65, 1.6, 0.7, "새 주문", fs=11.5)
    arrow(ax, (2.0, 3.0), (3.0, 3.0), color=INK, ms=12, lw=1.4)
    lb(ax, 3.1, 2.5)
    busy = [3, 1, 0]
    for k, y in enumerate(SY):
        hot = k == 2
        server(ax, 7.0, y, f"서버 {k + 1}", hot=hot)
        for j in range(busy[k]):
            ax.add_patch(Rectangle((9.4 + j * 0.55, y + 0.15), 0.45, 0.5, fc=LIGHT, ec=INK, lw=1.0))
        label(ax, 11.4, y + 0.4, str(busy[k]), fs=13, color=RED if hot else INK, bold=hot)
        arrow(ax, (5.5, 3.0), (6.9, y + 0.4), color=RED if hot else GREY, ms=13 if hot else 10, lw=2.0 if hot else 1.0)
    label(ax, 10.15, 5.55, "처리 중", fs=10.5, color=INK)


# ── 그림 5·6: 건강 확인 ───────────────────────────────────────────
def health1(ax):
    lb(ax, 0.6, 2.5)
    for k, y in enumerate(SY):
        dead = k == 1
        ax.add_patch(FancyArrowPatch(
            (3.0, 3.0), (5.9, y + 0.4), arrowstyle="-|>", mutation_scale=11, color=INK, lw=1.2, ls="--"))
        server(ax, 6.0, y, f"서버 {k + 1}", dead=dead)
        if dead:
            label(ax, 9.3, y + 0.4, "✗", fs=17, color=RED, bold=True)
        else:
            label(ax, 9.3, y + 0.4, "✓", fs=15, color=INK, bold=True)
            label(ax, 10.6, y + 0.4, "괜찮아요", fs=10.5, color=INK)
    label(ax, 4.2, 4.5, "/health", fs=11, color=INK)


def health2(ax):
    cell(ax, 0.2, 2.65, 1.6, 0.7, "새 주문", fs=11.5)
    arrow(ax, (1.9, 3.0), (2.9, 3.0), color=INK, ms=12, lw=1.4)
    lb(ax, 3.0, 2.5)
    label(ax, 4.15, 1.95, "목록", fs=10, color=INK)
    for k in range(3):
        x = 2.75 + k * 0.95
        cell(ax, x, 1.2, 0.85, 0.55, str(k + 1), dim=k == 1, fs=11)
    ax.plot([2.75 + 0.95 + 0.05, 2.75 + 0.95 + 0.8], [1.47, 1.47], color=RED, lw=2.4)
    for k, y in enumerate(SY):
        dead = k == 1
        if dead:
            ax.add_patch(Rectangle((7.4, y), 2.2, 0.8, fc="white", ec=GREY, lw=1.4, ls="--"))
            label(ax, 8.5, y + 0.4, "서버 2", fs=11.5, color=GREY)
        else:
            server(ax, 7.4, y, f"서버 {k + 1}")
            arrow(ax, (5.4, 3.0), (7.3, y + 0.4), color=INK, ms=13, lw=1.6)


# ── 그림 7: 장바구니를 어디에 두나 ────────────────────────────────
def cart(ax):
    ax.plot([6.0, 6.0], [0.2, 6.3], color=GREY, lw=1.2, ls="--")
    label(ax, 3.0, 6.0, "서버 메모리에 담기", fs=12, bold=True)
    label(ax, 9.0, 6.0, "장부에 담기", fs=12, bold=True)
    reqs = [("담기 크루아상 2", 4.6), ("주문하기", 2.2)]
    for k, (r, y) in enumerate(reqs):
        cell(ax, 0.2, y + 0.15, 2.4, 0.6, r, fs=10)
        arrow(ax, (2.65, y + 0.45), (3.25, y + 0.45), color=INK, ms=11, lw=1.3)
        box(ax, 3.35, y - 0.55, 2.3, 1.55, fc=NOTE)
        label(ax, 4.5, y + 0.75, f"서버 {k + 1}", fs=11, bold=True)
        if k == 0:
            cell(ax, 3.55, y - 0.35, 1.9, 0.6, "크루아상 2", fs=10.5)
        else:
            ax.add_patch(Rectangle((3.55, y - 0.35), 1.9, 0.6, fc="white", ec=RED, lw=2.0, ls="--"))
            label(ax, 4.5, y - 0.05, "?", fs=13, color=RED, bold=True)
    for k, x in enumerate([6.6, 9.4]):
        box(ax, x, 4.4, 2.0, 1.0, fc=NOTE)
        label(ax, x + 1.0, 4.9, f"서버 {k + 1}", fs=11, bold=True)
        arrow(ax, (x + 1.0, 4.3), (9.0 + (k - 0.5) * 0.9, 3.0), color=INK, ms=11, lw=1.4)
    cylinder(ax, 7.9, 0.7, 2.2, 1.6, "", fc=NOTE)
    label(ax, 9.0, 2.75, "주문 장부", fs=11, bold=True)
    cell(ax, 8.05, 1.1, 1.9, 0.6, "크루아상 2", hot=True, fs=10.5)


# ── 그림 8: L4와 L7 ───────────────────────────────────────────────
def note(ax, x, y, top, bottom, hide_bottom, hot_bottom=False):
    box(ax, x, y, 2.6, 1.2, fc="white", ec=INK, lw=1.4)
    label(ax, x + 1.3, y + 0.88, top, fs=10.5)
    if hide_bottom:
        ax.add_patch(Rectangle((x + 0.2, y + 0.12), 2.2, 0.45, fc=LIGHT, ec=GREY, lw=1.0))
        label(ax, x + 1.3, y + 0.34, "내용", fs=10, color=GREY)
    else:
        cell(ax, x + 0.2, y + 0.12, 2.2, 0.45, bottom, hot=hot_bottom, fs=10.5)


def layer(ax):
    ax.plot([0.2, 11.8], [3.6, 3.6], color=GREY, lw=1.2, ls="--")
    # 위: L4
    label(ax, 0.3, 6.6, "L4", fs=13, ha="left", bold=True)
    note(ax, 0.4, 4.6, "주소·포트", "", True)
    arrow(ax, (3.1, 5.2), (4.1, 5.2), color=INK, ms=12, lw=1.4)
    lb(ax, 4.2, 4.7)
    for k, y in enumerate([6.0, 5.0, 4.0]):
        server(ax, 8.6, y, f"서버 {k + 1}", w=1.9, h=0.6)
        arrow(ax, (6.6, 5.2), (8.5, y + 0.3), color=GREY, ms=10, lw=1.0)
    # 아래: L7
    label(ax, 0.3, 3.1, "L7", fs=13, ha="left", bold=True)
    note(ax, 0.4, 1.2, "주소·포트", "/order", False, hot_bottom=True)
    arrow(ax, (3.1, 1.8), (4.1, 1.8), color=INK, ms=12, lw=1.4)
    lb(ax, 4.2, 1.3, hot=True)
    server(ax, 8.4, 2.3, "주문 화면", w=2.6, h=0.7)
    server(ax, 8.4, 0.4, "주문 처리", hot=True, w=2.6, h=0.7)
    ax.add_patch(FancyArrowPatch(
        (6.6, 2.05), (8.3, 2.65), arrowstyle="-|>", mutation_scale=10, color=GREY, lw=1.2, ls="--"))
    label(ax, 7.3, 2.65, "나머지", fs=11, color=INK)
    arrow(ax, (6.6, 1.55), (8.3, 0.75), color=RED, ms=14, lw=2.2)
    label(ax, 7.2, 0.85, "/order", fs=11, color=RED, bold=True)


if __name__ == "__main__":
    make(before, "sn04-before.svg", h=5.7)
    make(front, "sn04-front.svg", h=5.6, y0=0.5)
    make(rr, "sn04-rr.svg", h=3.6, y0=0.7)
    make(least, "sn04-least.svg", h=5.9, y0=0.5)
    make(health1, "sn04-health-1.svg", h=5.6, y0=0.5)
    make(health2, "sn04-health-2.svg", h=5.6, y0=0.5)
    make(cart, "sn04-cart.svg", h=6.5)
    make(layer, "sn04-layer.svg", h=7.0, y0=0.2)

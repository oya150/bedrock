"""서버 네트워크 2편 그림 만들기. 실행: python lab/fig_sn02.py  → docs/server-network/img/02/*.svg

예시는 빵집 주문 앱. 손님 민지 휴대폰은 카페 와이파이 안에서 사설 주소 192.168.0.23 을 쓰고
카페 공유기의 바깥 주소는 198.51.100.7 이다(네트워크 1편이 손님 휴대폰 주소로 쓴 값).
빵집 서버(입구) 203.0.113.10:443, 같은 카페 친구 휴대폰 192.168.0.24, 둘 다 휴대폰 포트 51000.
공유기가 고른 바깥 포트 40001, 40002. 빵집 안: 주문 처리 10.0.0.11(4편에서 세 대로 늘림), 장부 10.0.0.21,
NAT 게이트웨이 203.0.113.20. 203.0.113.x 는 빵집만 쓴다.
바깥: 결제 서버 192.0.2.50, 낯선 컴퓨터 192.0.2.23(3편과 같은 값).
그림 안 글씨는 낱말과 숫자만 둔다(쉬운글-정책 5장).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("02", "server-network")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]

PHONE, FRIEND, ROUTER, SHOP = "192.168.0.23", "192.168.0.24", "198.51.100.7", "203.0.113.10"


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(7.2 * w / 12, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, addr=None, w=2.4, h=1.0, hot=False, addr_hot=False, dim=False):
    """컴퓨터 한 대. 이름 아래에 주소."""
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE), ec=RED if hot else (GREY if dim else INK),
        lw=2.0 if hot else 1.5)
    c = RED if hot else (GREY if dim else "#222")
    if addr is None:
        label(ax, x + w / 2, y + h / 2, name, fs=10.5, color=c, bold=hot)
        return
    label(ax, x + w / 2, y + h * 0.68, name, fs=10, color=c, bold=hot)
    label(ax, x + w / 2, y + h * 0.3, addr, fs=9.5, family=MONO, color=RED if addr_hot else c, bold=addr_hot)


def tag(ax, x, y, src, dst, title=None, src_hot=False, dst_hot=False, w=5.6):
    """연결 겉에 붙은 딱지: 보내는 곳 | 받는 곳."""
    if title:
        label(ax, x, y + 1.1, title, fs=10, ha="left", color=INK)
    half = w / 2
    cell(ax, x, y + 0.4, half, 0.4, "보내는 곳", fs=9, fc=LIGHT)
    cell(ax, x + half, y + 0.4, half, 0.4, "받는 곳", fs=9, fc=LIGHT)
    cell(ax, x, y, half, 0.4, src, hot=src_hot, fs=9.5)
    cell(ax, x + half, y, half, 0.4, dst, hot=dst_hot, fs=9.5)


def table(ax, x, y, rows, hot=(), w=5.0, title="공유기 주소 바꿈 표"):
    """NAT 표. rows=[(안쪽, 바깥 포트)]. 위에서 아래로."""
    label(ax, x, y + 1.1, title, fs=10, ha="left", color=INK)
    cell(ax, x, y + 0.4, w * 0.62, 0.4, "안쪽", fs=9, fc=LIGHT)
    cell(ax, x + w * 0.62, y + 0.4, w * 0.38, 0.4, "바깥 포트", fs=9, fc=LIGHT)
    for k, (a, b) in enumerate(rows):
        yy = y - k * 0.4
        cell(ax, x, yy, w * 0.62, 0.4, a, hot=k in hot, fs=9.5)
        cell(ax, x + w * 0.62, yy, w * 0.38, 0.4, b, hot=k in hot, fs=9.5)


# ── 1절: 같은 사설 주소가 여러 곳에 ─────────────────────────────
def same(ax):
    for x, place, pub in [(0.2, "카페", ROUTER), (8.0, "우리 집", "198.51.100.60")]:
        box(ax, x, 0.6, 3.8, 4.2, fc="white", ec=GREY, lw=1.3, round_=False)
        label(ax, x + 1.9, 4.45, place, fs=11, bold=True)
        node(ax, x + 0.5, 3.0, "공유기", pub, w=2.8)
        node(ax, x + 0.5, 1.0, "휴대폰", PHONE, w=2.8, addr_hot=True)
        ax.plot([x + 1.9, x + 1.9], [2.0, 3.0], color=GREY, lw=1.5)
    node(ax, 4.9, 3.0, "인터넷", w=2.2)
    ax.plot([3.5, 4.9], [3.5, 3.5], color=GREY, lw=1.5)
    ax.plot([7.1, 8.5], [3.5, 3.5], color=GREY, lw=1.5)


# ── 2절: 나가는 요청의 보내는 곳을 바꿔요 ─────────────────────────
def out(ax):
    node(ax, 0.2, 3.7, "민지 휴대폰", PHONE, w=2.6)
    node(ax, 4.8, 3.7, "카페 공유기", ROUTER, w=2.6, hot=True)
    node(ax, 9.4, 3.7, "빵집 서버", SHOP, w=2.4)
    arrow(ax, (2.9, 4.2), (4.7, 4.2), color=GREY, ms=12, lw=1.5)
    arrow(ax, (7.5, 4.2), (9.3, 4.2), color=GREY, ms=12, lw=1.5)
    tag(ax, 0.2, 2.0, f"{PHONE}:51000", f"{SHOP}:443", title="들어온 요청", w=5.4)
    tag(ax, 6.4, 2.0, f"{ROUTER}:40001", f"{SHOP}:443", title="내보낸 요청", src_hot=True, w=5.4)
    arrow(ax, (5.65, 2.4), (6.3, 2.4), color=RED, ms=12)
    table(ax, 3.4, 0.0, [(f"{PHONE}:51000", "40001")], hot={0})


# ── 3절: 답장은 표를 보고 돌려보내요 ─────────────────────────────
def reply(ax):
    node(ax, 0.2, 3.7, "민지 휴대폰", PHONE, w=2.6, hot=True)
    node(ax, 4.8, 3.7, "카페 공유기", ROUTER, w=2.6)
    node(ax, 9.4, 3.7, "빵집 서버", SHOP, w=2.4)
    arrow(ax, (4.7, 4.2), (2.9, 4.2), color=RED, ms=12, lw=1.8)
    arrow(ax, (9.3, 4.2), (7.5, 4.2), color=GREY, ms=12, lw=1.5)
    tag(ax, 6.4, 2.0, f"{SHOP}:443", f"{ROUTER}:40001", title="들어온 답장", w=5.4)
    tag(ax, 0.2, 2.0, f"{SHOP}:443", f"{PHONE}:51000", title="넘겨준 답장", dst_hot=True, w=5.4)
    arrow(ax, (6.3, 2.4), (5.65, 2.4), color=RED, ms=12)
    table(ax, 3.4, 0.0, [(f"{PHONE}:51000", "40001")], hot={0})


# ── 3절: 두 휴대폰이 같은 포트를 써도 바깥 포트로 갈라요 ───────────────
def two(ax):
    node(ax, 0.2, 2.9, "민지 휴대폰", PHONE, w=2.6)
    node(ax, 0.2, 1.3, "친구 휴대폰", FRIEND, w=2.6)
    node(ax, 4.0, 2.1, "카페 공유기", ROUTER, w=2.6)
    arrow(ax, (2.9, 3.4), (3.9, 2.85), color=GREY, ms=11, lw=1.5)
    arrow(ax, (2.9, 1.8), (3.9, 2.4), color=GREY, ms=11, lw=1.5)
    label(ax, 3.3, 3.55, "51000", fs=9.5, color=INK, family=MONO)
    label(ax, 3.3, 1.65, "51000", fs=9.5, color=INK, family=MONO)
    table(ax, 7.0, 2.6, [(f"{PHONE}:51000", "40001"), (f"{FRIEND}:51000", "40002")], hot={1}, w=4.8)


# ── 4절: 표에 없는 연결은 버려요 ────────────────────────────────
def stranger(ax):
    node(ax, 0.2, 3.7, "민지 휴대폰", PHONE, w=2.6, dim=True)
    node(ax, 4.8, 3.7, "카페 공유기", ROUTER, w=2.6)
    node(ax, 9.4, 3.7, "낯선 컴퓨터", "192.0.2.23", w=2.4, hot=True)
    arrow(ax, (9.3, 4.2), (7.5, 4.2), color=RED, ms=12, lw=1.8)
    label(ax, 8.4, 4.5, "40003", fs=10, color=RED, family=MONO, bold=True)
    label(ax, 3.85, 4.2, "✗", fs=18, color=RED, bold=True)
    ax.plot([2.9, 4.7], [4.2, 4.2], color=GREY, lw=1.2, ls="--")
    table(ax, 3.4, 1.4, [(f"{PHONE}:51000", "40001"), (f"{FRIEND}:51000", "40002")])
    label(ax, 10.3, 1.2, "40003 없음 → 버림", fs=10.5, color=RED, bold=True)


# ── 5절: 빵집 네트워크 ───────────────────────────────────────
def bakery(ax):
    box(ax, 3.6, 0.5, 8.2, 5.6, fc="white", ec=GREY, lw=1.3, round_=False)
    label(ax, 7.7, 5.75, "빵집 네트워크  10.0.0.x", fs=10.5, bold=True, color=INK)
    node(ax, 0.1, 4.2, "손님", w=2.0, h=0.8)
    node(ax, 0.1, 0.9, "낯선 컴퓨터", w=2.0, h=0.8, dim=True)
    node(ax, 4.0, 4.2, "입구", SHOP, w=2.4)
    node(ax, 7.3, 4.2, "주문 처리", "10.0.0.11", w=2.4)
    node(ax, 7.3, 2.6, "주문 장부", "10.0.0.21", w=2.4)
    node(ax, 4.0, 1.0, "NAT 게이트웨이", "203.0.113.20", w=2.6, hot=True)
    arrow(ax, (2.2, 4.6), (3.9, 4.6), color=GREY, ms=11, lw=1.5)
    arrow(ax, (6.5, 4.7), (7.2, 4.7), color=GREY, ms=11, lw=1.5)
    ax.plot([8.5, 8.5], [4.2, 3.6], color=GREY, lw=1.5)
    arrow(ax, (7.6, 4.15), (6.2, 2.1), color=RED, ms=12, lw=1.8)
    node(ax, 9.6, 0.75, "결제 서버", "192.0.2.50", w=2.4, h=0.95)
    arrow(ax, (6.7, 1.45), (9.5, 1.25), color=RED, ms=12, lw=1.8)
    label(ax, 2.9, 1.75, "✗", fs=16, color=RED, bold=True)
    ax.plot([2.2, 3.6], [1.3, 1.3], color=GREY, lw=1.2, ls="--")


# ── 6절: 조용하면 표에서 지워져요 ──────────────────────────────
def idle(ax):
    xs = [0.2, 4.2, 8.2]
    heads = ["주문 화면 열기", "한참 조용", "늦게 온 답장"]
    for k, x in enumerate(xs):
        label(ax, x + 1.75, 3.6, heads[k], fs=10.5, bold=True, color=RED if k == 2 else "#222")
        cell(ax, x, 2.6, 3.5, 0.45, "안쪽 51000 ↔ 바깥 40001" if k < 2 else "(빈 표)", fs=9.5,
             dim=k == 1, hot=k == 2)
        if k < 2:
            arrow(ax, (x + 3.6, 2.82), (xs[k + 1] - 0.1, 2.82), color=GREY, ms=11, lw=1.4)
    label(ax, 1.95, 2.1, "표에 적음", fs=10, color=INK)
    label(ax, 5.95, 2.1, "표에서 지움", fs=10, color=INK)
    label(ax, 9.95, 2.1, "40001 → ✗", fs=10.5, color=RED, bold=True)


if __name__ == "__main__":
    make(same, "sn02-same.svg", 0.4, 5.0)
    make(out, "sn02-out.svg", -0.6, 4.9)
    make(reply, "sn02-reply.svg", -0.6, 4.9)
    make(two, "sn02-two.svg", 1.0, 4.1)
    make(stranger, "sn02-stranger.svg", 0.4, 4.9)
    make(bakery, "sn02-bakery.svg", 0.3, 6.3)
    make(idle, "sn02-idle.svg", 1.8, 4.0)

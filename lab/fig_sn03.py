"""서버 네트워크 3편(방화벽) 그림. 실행: python lab/fig_sn03.py  → docs/server-network/img/03/*.svg

예시는 빵집 서버 한 대와 문 셋(443 웹, 22 SSH, 5432 장부)을 편 끝까지 잇는다.
주소는 문서용 예시 대역만 쓴다. 사장님 집 192.0.2.7, 낯선 컴퓨터 192.0.2.23, 결제 서버 192.0.2.50.
그림 안 글씨는 낱말과 숫자만 둔다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "server-network")


def make(draw, name, w=12, h=6, y0=0.0, size=7.2):
    """가로 0~w, 세로 y0~h 만 남겨 그린다. 빈 아래쪽이 남지 않게."""
    fig, ax = canvas(size, size * (h - y0) / w, w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def mark(ax, x, y, ok, hot=False):
    label(ax, x, y, "✓" if ok else "✗", fs=16, color=RED if hot else INK, bold=True)


# ── 그림 1: 서버 벽의 문 셋 ────────────────────────────────────────
def doors(ax):
    box(ax, 6.0, 0.6, 4.6, 4.8, fc=NOTE)
    label(ax, 8.3, 5.0, "빵집 서버", fs=12.5, bold=True)
    rows = [("443", "웹", 3.9, False), ("22", "SSH", 2.6, False), ("5432", "장부", 1.3, True)]
    for port, name, y, hot in rows:
        cell(ax, 5.7, y - 0.35, 1.2, 0.7, port, hot=hot, fs=12)
        label(ax, 7.4, y, name, fs=11.5, ha="left", color=RED if hot else "#222", bold=hot)
    who = [("손님", 4.6, 3.9, False), ("사장님", 3.0, 2.6, False), ("192.0.2.23", 1.0, 1.3, True)]
    for name, yy, ty, hot in who:
        cell(ax, 0.2, yy - 0.3, 2.6, 0.6, name, hot=hot, fs=11)
        arrow(ax, (2.9, yy), (5.6, ty), color=RED if hot else INK, lw=2.2 if hot else 1.6, ms=14)


# ── 그림 2·3: 규칙 표 맞춰 보기 ────────────────────────────────────
RULES = [("1", "443", "들임"), ("2", "22", "들임"), ("3", "나머지", "막음")]
TX, TY, TW, TH = 5.4, 4.2, 4.6, 0.7


def table(ax, rules, hot, passed=(), x=TX, y=TY, cols=(0.6, 2.4, 1.6), head=("", "포트", "")):
    cx = [x]
    for c in cols[:-1]:
        cx.append(cx[-1] + c)
    for j, h in enumerate(head):
        if h:
            label(ax, cx[j] + cols[j] / 2, y + TH + 0.3, h, fs=10, color=INK)
    for i, r in enumerate(rules):
        yy = y - i * (TH + 0.1)
        for j, s in enumerate(r):
            cell(ax, cx[j], yy, cols[j], TH, s, hot=i == hot, dim=i in passed, fs=11.5)
    return [y - i * (TH + 0.1) + TH / 2 for i in range(len(rules))]


def packet(ax, x, y, src, dst, hot=False, w=2.9):
    box(ax, x, y, w, 1.1, fc="#fff" if not hot else PINK, ec=RED if hot else INK, lw=1.6)
    c = RED if hot else "#222"
    label(ax, x + 0.15, y + 0.78, "출발", fs=9.5, ha="left", color=INK)
    label(ax, x + w - 0.15, y + 0.78, src, fs=10.5, ha="right", color=c)
    label(ax, x + 0.15, y + 0.3, "도착", fs=9.5, ha="left", color=INK)
    label(ax, x + w - 0.15, y + 0.3, dst, fs=10.5, ha="right", color=c, bold=hot)


def rules1(ax):
    ys = table(ax, RULES, 0)
    packet(ax, 0.4, 3.1, "손님", "443")
    arrow(ax, (3.4, 3.65), (TX - 0.1, ys[0]), color=RED, ms=14)
    mark(ax, 10.6, ys[0], True, hot=True)


def rules2(ax):
    ys = table(ax, RULES, 2, passed=(0, 1))
    packet(ax, 0.4, 3.1, "192.0.2.23", "5432", hot=True)
    arrow(ax, (3.4, 3.65), (TX - 0.1, ys[2]), color=RED, ms=14)
    mark(ax, 10.6, ys[2], False, hot=True)


# ── 그림 4: 막을 문만 적기 vs 열 문만 적기 ─────────────────────────
def default(ax):
    ax.plot([6.0, 6.0], [0.3, 5.7], color=GREY, lw=1.2, ls="--")
    label(ax, 3.0, 5.4, "막을 문만 적기", fs=12, bold=True)
    label(ax, 9.0, 5.4, "열 문만 적기", fs=12, bold=True)
    left = [("5432", "막음"), ("나머지", "들임")]
    right = [("443", "들임"), ("22", "들임"), ("나머지", "막음")]
    for x0, rows, hot_i, ok in [(1.2, left, 1, True), (7.2, right, 2, False)]:
        for i, (p, a) in enumerate(rows):
            y = 4.2 - i * 0.8
            cell(ax, x0, y, 2.0, 0.65, p, hot=(i == hot_i and ok), fs=11.5)
            cell(ax, x0 + 2.05, y, 1.4, 0.65, a, hot=(i == hot_i and ok), fs=11.5)
        hy = 4.2 - hot_i * 0.8 + 0.32
        cell(ax, x0 + 0.5, 0.6, 2.2, 0.65, "8000", hot=ok, fs=12)
        arrow(ax, (x0 + 1.6, 1.35), (x0 + 1.0, hy - 0.4), color=RED if ok else INK, ms=13, lw=1.8)
        label(ax, x0 + 3.0, 0.92, "들어감" if ok else "막힘", fs=12, ha="left", color=RED if ok else INK, bold=ok)


# ── 그림 5: 출발 주소까지 적기 ─────────────────────────────────────
SRC_RULES = [("1", "443", "아무나", "들임"), ("2", "22", "192.0.2.7", "들임"), ("3", "나머지", "", "막음")]


def source(ax):
    ys = table(ax, SRC_RULES, 2, x=5.0, y=4.4, cols=(0.5, 1.4, 2.3, 1.2), head=("", "포트", "출발", ""))
    packet(ax, 0.3, 3.9, "192.0.2.7", "22", w=3.2)
    arrow(ax, (3.6, 4.45), (4.9, ys[1]), color=INK, ms=13, lw=1.6)
    mark(ax, 11.0, ys[1], True)
    packet(ax, 0.3, 1.2, "192.0.2.23", "22", hot=True, w=3.2)
    arrow(ax, (3.6, 1.75), (4.9, ys[2]), color=RED, ms=13)
    mark(ax, 11.0, ys[2], False, hot=True)


# ── 그림 6: 나간 요청을 기억해 두고 답장을 들이기 ───────────────────
def state(ax):
    box(ax, 0.3, 2.6, 2.6, 2.4, fc=NOTE)
    label(ax, 1.6, 4.6, "빵집 서버", fs=11.5, bold=True)
    cell(ax, 0.7, 3.0, 1.8, 0.6, "51000", fs=11.5)
    box(ax, 9.1, 2.6, 2.6, 2.4, fc=NOTE)
    label(ax, 10.4, 4.6, "결제 서버", fs=11.5, bold=True)
    label(ax, 10.4, 4.15, "192.0.2.50", fs=9.5, color=INK)
    cell(ax, 9.5, 3.0, 1.8, 0.6, "443", fs=11.5)
    ax.add_patch(Rectangle((5.5, 2.3), 0.9, 3.0, fc="#fff", ec=INK, lw=1.6, hatch="//"))
    label(ax, 5.95, 5.6, "방화벽", fs=11, color=INK)
    arrow(ax, (3.0, 4.2), (9.0, 4.2), color=INK, ms=14, lw=1.6)
    label(ax, 4.2, 4.5, "① 요청", fs=11, color=INK)
    arrow(ax, (9.0, 3.3), (3.0, 3.3), color=RED, ms=14)
    label(ax, 7.8, 2.95, "② 답장", fs=11, color=RED, bold=True)
    mark(ax, 3.5, 2.85, True, hot=True)
    label(ax, 5.95, 1.65, "기억 표", fs=10.5, color=INK)
    cell(ax, 3.4, 0.6, 5.1, 0.7, "빵집 51000 ↔ 결제 443", hot=True, fs=11.5)


# ── 그림 7: 방화벽은 내용을 보지 않아요 ────────────────────────────
def limit(ax):
    ax.add_patch(Rectangle((4.6, 0.6), 1.2, 4.6, fc="#fff", ec=INK, lw=1.6, hatch="//"))
    label(ax, 5.2, 5.55, "방화벽 443", fs=11, color=INK)
    box(ax, 8.6, 0.8, 3.0, 4.2, fc=NOTE)
    label(ax, 10.1, 4.6, "웹 프로그램", fs=11.5, bold=True)
    reqs = [("주문 크루아상 2", 3.6, False), ("장부 전부 보기", 1.6, True)]
    for s, y, hot in reqs:
        cell(ax, 0.2, y - 0.35, 3.6, 0.7, s, hot=hot, fs=11.5)
        arrow(ax, (3.9, y), (8.5, y), color=RED if hot else INK, ms=14, lw=2.0 if hot else 1.6)
        mark(ax, 6.4, y + 0.42, True, hot=False)
        mark(ax, 9.3, y, not hot, hot=hot)


# ── 그림 8: 겹겹이 세운 문 ─────────────────────────────────────────
def layers(ax):
    stops = [("인터넷", "", False, 0.2, 1.8), ("서버 바깥", "주소·포트", False, 2.7, 2.6),
             ("서버 안", "주소·포트", False, 6.0, 2.4), ("웹 프로그램", "요청 내용", True, 9.1, 2.7)]
    for name, sees, hot, x, w in stops:
        cell(ax, x, 2.6, w, 0.9, name, hot=hot, fs=11.5)
        if sees:
            label(ax, x + w / 2, 1.9, sees, fs=11, color=RED if hot else INK, bold=hot)
    for (_, _, _, x, w), (_, _, _, nx, _) in zip(stops, stops[1:]):
        arrow(ax, (x + w + 0.05, 3.05), (nx - 0.05, 3.05), color=INK, ms=13, lw=1.6)


if __name__ == "__main__":
    make(doors, "sn03-doors.svg")
    make(rules1, "sn03-rules-1.svg", h=5.4, y0=2.2)
    make(rules2, "sn03-rules-2.svg", h=5.4, y0=2.2)
    make(default, "sn03-default.svg")
    make(source, "sn03-source.svg", h=5.6, y0=0.8)
    make(state, "sn03-state.svg", y0=0.3)
    make(limit, "sn03-limit.svg")
    make(layers, "sn03-layers.svg", h=4.0, y0=1.4)

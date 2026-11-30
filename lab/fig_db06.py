"""데이터베이스 6편 그림 만들기. 실행: python lab/fig_db06.py  → docs/database/img/06/*.svg

예시는 5편의 트랜잭션 하나를 편 끝까지 잇는다. 서연이 식빵 1개를 주문해서
orders 에 8번 줄 (8, 3, 2, 1)을 더하고 breads 의 식빵 stock 을 1에서 0으로 줄인다.
그림 안 글씨는 낱말과 숫자만 둔다. 화살표는 글(바뀐 내용)이 옮겨 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("06", "database")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def blank(ax, x, y, w, h, s="", color=RED):
    """비어 있는 자리(점선)."""
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=color, lw=1.6, ls="--"))
    if s:
        label(ax, x + w / 2, y + h / 2, s, fs=12, color=color, bold=True)


def dashed(ax, a, b, color=GREY):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color=color, lw=1.6, ls="--"))


ORDER_COLS = ["id", "customer_id", "bread_id", "qty"]
ORDER_W = [0.8, 1.6, 1.3, 0.8]


def orders(ax, x, top, rows, hot=(), missing=False, title="orders"):
    """orders 표 조각. rows 는 (id, customer_id, bread_id, qty) 줄. 맨 위에 ⋮ 줄을 둔다."""
    label(ax, x + sum(ORDER_W) / 2, top + 0.35, title, fs=11, color=INK, bold=True)
    cx = x
    for s, w in zip(ORDER_COLS, ORDER_W):
        cell(ax, cx, top - 0.55, w, 0.5, s, fc=LIGHT, fs=9.5)
        cx += w
    label(ax, x + sum(ORDER_W) / 2, top - 0.85, "⋮", fs=11, color=INK)
    y = top - 1.6
    for r in rows:
        cx = x
        for s, w in zip(r, ORDER_W):
            cell(ax, cx, y, w, 0.5, s, hot=r[0] in hot, fs=10)
            cx += w
        y -= 0.5
    if missing:
        blank(ax, x, y, sum(ORDER_W), 0.5, "?")
        y -= 0.5
    return y


def bread_row(ax, x, top, stock, hot=False):
    """breads 표의 식빵 한 줄."""
    cols = [("id", 0.7), ("name", 1.1), ("stock", 1.0)]
    label(ax, x + 1.4, top + 0.35, "breads", fs=11, color=INK, bold=True)
    cx = x
    for s, w in cols:
        cell(ax, cx, top - 0.55, w, 0.5, s, fc=LIGHT, fs=9.5)
        cx += w
    cx = x
    for (s, w), v in zip(cols, ["2", "식빵", stock]):
        cell(ax, cx, top - 1.05, w, 0.5, v, hot=hot and s == "stock", fs=10)
        cx += w


# ── 그림 1: 커밋했다고 답했는데 다시 켜니 8번 주문이 없어요 ─────────────
def lost(ax):
    label(ax, 2.6, 6.6, "정전 전", fs=12.5, bold=True)
    orders(ax, 0.3, 5.8, [(7, 1, 1, 2), (8, 3, 2, 1)], hot=(8,))
    bread_row(ax, 0.3, 2.6, "0", hot=True)
    label(ax, 6.55, 3.6, "정전", fs=13, color=RED, bold=True)
    label(ax, 10.5, 6.6, "다시 켠 뒤", fs=12.5, bold=True)
    orders(ax, 8.2, 5.8, [(7, 1, 1, 2)], missing=True)
    bread_row(ax, 8.2, 2.6, "1")


# ── 그림 2: 표 파일마다 fsync하면 세 곳을 기다려요 ─────────────────────
def scatter(ax):
    cell(ax, 4.3, 5.6, 3.4, 0.8, "주문 장부(103)", fs=12)
    files = [("orders 표", 0.3, 2), ("breads 표", 4.3, 0), ("인덱스", 8.3, 3)]
    label(ax, 0.3, 4.6, "디스크", fs=11, ha="left", color=INK, bold=True)
    for k, (name, x, hot) in enumerate(files):
        box(ax, x, 0.6, 3.4, 3.2, fc=PAPER)
        label(ax, x + 1.7, 3.45, name, fs=11, color=INK)
        for j in range(4):
            cell(ax, x + 0.35, 2.55 - j * 0.6, 2.7, 0.5, "", hot=j == hot)
        arrow(ax, (6.0, 5.55), (x + 1.7, 3.95), color=RED, ms=15, lw=2.0)
        lx = {0: 2.6, 1: 6.75, 2: 9.4}[k]
        label(ax, lx, 4.95, f"fsync {k + 1}", fs=10.5, color=RED, bold=True)


# ── 그림 3: 두 fsync 사이에 전기가 나가면 반쪽만 남아요 ───────────────────
def half(ax):
    steps = [("orders fsync", ""), ("정전", "cut"), ("breads fsync", "dim")]
    x = 0.3
    for s, kind in steps:
        cell(ax, x, 2.6, 2.6, 0.8, s, hot=kind == "cut", dim=kind == "dim", fs=11)
        x += 2.85
    label(ax, 0.3, 3.85, "커밋 하나", fs=11.5, ha="left", bold=True)
    label(ax, 0.3, 1.55, "다시 켠 뒤", fs=11.5, ha="left", bold=True)
    cell(ax, 0.3, 0.5, 3.2, 0.75, "orders 8번 있음", fs=11)
    cell(ax, 3.75, 0.5, 3.2, 0.75, "식빵 stock 1", hot=True, fs=11)


# ── 그림 4: 바뀐 내용을 로그 끝에 적고 로그만 fsync해요 ──────────────────
LOG = ["BEGIN", "orders 8 추가", "식빵 stock 1→0", "COMMIT"]


def logfig(ax):
    box(ax, 0.3, 5.0, 11.4, 2.3, fc=PAPER)
    label(ax, 0.6, 6.95, "메모리", fs=11, ha="left", color=INK, bold=True)
    cell(ax, 1.2, 5.4, 3.6, 0.8, "orders 8번 줄", fs=11)
    cell(ax, 5.2, 5.4, 3.6, 0.8, "식빵 stock 0", fs=11)
    box(ax, 0.3, -0.2, 11.4, 4.0, fc=PAPER)
    label(ax, 0.6, 3.45, "디스크", fs=11, ha="left", color=INK, bold=True)
    # 로그 파일
    box(ax, 0.7, 0.05, 4.4, 3.0, fc="white", round_=False)
    label(ax, 2.9, 2.75, "로그", fs=11, color=RED, bold=True)
    label(ax, 2.9, 2.35, "⋮", fs=11, color=INK)
    for k, s in enumerate(LOG):
        cell(ax, 0.9, 1.6 - k * 0.5, 4.0, 0.45, s, hot=True, fs=10)
    arrow(ax, (2.9, 5.3), (2.9, 3.1), color=RED, ms=16, lw=2.4)
    label(ax, 3.1, 4.4, "fsync", fs=11.5, ha="left", color=RED, bold=True)
    # 표 파일
    for k, s in enumerate(["orders 표", "breads 표"]):
        x = 6.0 + k * 2.9
        box(ax, x, 0.3, 2.5, 2.4, fc=LIGHT, ec=GREY)
        label(ax, x + 1.25, 1.5, s, fs=10.5, color=INK)
    dashed(ax, (8.2, 5.3), (8.2, 2.85))
    label(ax, 8.45, 4.4, "나중에", fs=11, ha="left", color=INK)


# ── 그림 5: 커밋 하나에 기다리는 fsync 횟수 ─────────────────────────────
def count(ax):
    label(ax, 0.3, 3.0, "표 파일마다", fs=11, ha="left")
    for k in range(3):
        cell(ax, 3.0 + k * 1.05, 2.65, 0.95, 0.7, "fsync", hot=True, fs=9.5)
    label(ax, 3.0 + 3 * 1.05 + 0.3, 3.0, "3", fs=14, ha="left", color=RED, bold=True)
    label(ax, 0.3, 1.4, "로그만", fs=11, ha="left")
    cell(ax, 3.0, 1.05, 0.95, 0.7, "fsync", fs=9.5)
    label(ax, 3.0 + 1.05 + 0.3, 1.4, "1", fs=14, ha="left", bold=True)


# ── 그림 6: 정전이 끼어드는 두 자리 ────────────────────────────────────
def points(ax):
    steps = ["로그 적기", "로그 fsync", "접수됐어요", "표 파일 쓰기"]
    xs = [0.3, 3.4, 6.5, 9.6]
    for x, s in zip(xs, steps):
        cell(ax, x, 3.0, 2.6, 0.8, s, dim=s == "표 파일 쓰기", fs=11)
    for n, x in ((1, 3.15), (2, 9.35)):
        ax.plot([x, x], [2.6, 4.25], color=RED, lw=2.6)
        label(ax, x, 4.55, f"정전 {n}", fs=11.5, color=RED, bold=True)
    label(ax, 0.3, 1.75, "정전 1", fs=11, ha="left", color=RED, bold=True)
    cell(ax, 1.8, 1.4, 3.4, 0.7, "COMMIT 없음", fs=10.5)
    cell(ax, 5.5, 1.4, 3.4, 0.7, "없던 일", fs=10.5)
    label(ax, 0.3, 0.75, "정전 2", fs=11, ha="left", color=RED, bold=True)
    cell(ax, 1.8, 0.4, 3.4, 0.7, "COMMIT 있음", fs=10.5)
    cell(ax, 5.5, 0.4, 3.4, 0.7, "표 파일에 마저 씀", hot=True, fs=10.5)


# ── 그림 7: 다시 켜면 로그를 읽어 표 파일에 마저 써요 ────────────────────
def replay(ax):
    label(ax, 0.3, 5.6, "다시 켠 뒤", fs=12, ha="left", bold=True)
    box(ax, 0.3, 0.4, 4.6, 4.6, fc="white", round_=False)
    label(ax, 2.6, 4.7, "로그", fs=11, color=INK, bold=True)
    label(ax, 2.6, 4.25, "⋮", fs=11, color=INK)
    for k, s in enumerate(LOG):
        cell(ax, 0.6, 3.45 - k * 0.65, 4.0, 0.55, s, hot=s == "COMMIT", fs=10.5)
    arrow(ax, (0.45, 4.0), (0.45, 1.0), color=INK, ms=13, lw=1.6)
    orders(ax, 6.6, 5.0, [(7, 1, 1, 2), (8, 3, 2, 1)], hot=(8,))
    bread_row(ax, 6.9, 1.6, "0", hot=True)
    arrow(ax, (4.75, 3.07), (6.5, 3.15), color=RED, ms=15, lw=2.2)
    arrow(ax, (4.75, 2.42), (6.8, 0.85), color=RED, ms=15, lw=2.2)


# ── 그림 8: 체크포인트부터 읽어요 ──────────────────────────────────────
def checkpoint(ax):
    label(ax, 0.3, 3.75, "로그", fs=11.5, ha="left", bold=True)
    for k in range(8):
        x = 0.3 + k * 1.45
        cell(ax, x, 2.2, 1.3, 0.9, f"주문 {k + 1}", hot=k >= 6, dim=k < 6, fs=10.5)
    xc = 0.3 + 6 * 1.45 - 0.08
    ax.plot([xc, xc], [1.4, 3.9], color=RED, lw=2.8)
    label(ax, xc, 4.2, "체크포인트", fs=11.5, color=RED, bold=True)
    label(ax, 4.6, 1.5, "표 파일에 다 씀", fs=11, color=INK)
    ax.plot([0.3, 8.85], [1.85, 1.85], color=GREY, lw=1.4)
    arrow(ax, (9.0, 1.3), (11.8, 1.3), color=RED, ms=15, lw=2.2)
    label(ax, 10.4, 0.85, "다시 켜면 읽음", fs=11, color=RED, bold=True)


if __name__ == "__main__":
    make(lost, "db06-lost.svg", 13.5, 7.0, 0.8)
    make(scatter, "db06-scatter.svg", 12, 6.6, 0.4)
    make(half, "db06-half.svg", 8.9, 4.2, 0.3)
    make(logfig, "db06-log.svg", 12, 7.5, -0.5)
    make(count, "db06-count.svg", 7.6, 3.6, 0.8)
    make(points, "db06-points.svg", 12.4, 4.9, 0.2)
    make(replay, "db06-replay.svg", 12.4, 6.0, 0.1)
    make(checkpoint, "db06-checkpoint.svg", 12.2, 4.5, 0.5)

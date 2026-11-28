"""쿠버네티스 23편 그림 만들기. 실행: python lab/fig_k8s23.py  → docs/kubernetes/img/23/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강으로 칠한다.
예시는 빵집 주문 앱. 주문 처리 파드 셋(주문 처리-1~3, 10.1.0.8~10) 가운데 주문 처리-2가 멈춘다.
프로브는 10초마다 묻고 세 번 연달아 실패하면 문제로 본다. startup 프로브는 30번까지 기다린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box,  # noqa: E402
                    canvas, cell, cylinder, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("23", topic="kubernetes")
MONO = "monospace"
S, L = (9.6, 4.8), (14, 7)


def one(draw, name, size=S, lim=L):
    fig, ax = canvas(*size, *lim)
    ax.add_patch(Rectangle((0, 0), *lim, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# ── 파드 목록 ─────────────────────────────────────────────────────
COLS = [("이름", 0.2), ("상태", 2.45), ("준비", 3.95), ("다시 시작", 5.0)]


def podlist(ax, rows, x=0.3, y=1.2, w=6.4, hot=(), hot_col=None):
    """rows=[(이름, 상태, 준비, 다시 시작)]. hot=빨강 줄 번호, hot_col=그 줄에서 빨강으로 칠할 칸 번호."""
    h = 0.62 * (len(rows) + 1) + 0.25
    box(ax, x, y, w, h, fc="white", round_=False)
    top = y + h - 0.45
    for name, dx in COLS:
        label(ax, x + dx, top, name, fs=10, color=INK, ha="left")
    ax.plot([x + 0.1, x + w - 0.1], [top - 0.28, top - 0.28], color=INK, lw=1.0)
    for r, row in enumerate(rows):
        yy = top - 0.62 * (r + 1)
        on = r in hot
        if on and hot_col is None:
            ax.add_patch(Rectangle((x + 0.1, yy - 0.25), w - 0.2, 0.5, fc=PINK, ec=RED, lw=1.6))
        for k, (s, (_, dx)) in enumerate(zip(row, COLS)):
            red = on and (hot_col is None or k == hot_col)
            if red and hot_col is not None:
                ax.add_patch(Rectangle((x + dx - 0.08, yy - 0.24), 0.95 if k > 1 else 1.4, 0.48,
                                       fc=PINK, ec=RED, lw=1.5))
            label(ax, x + dx + (0.4 if k > 1 else 0), yy, s, fs=10.5, ha="center" if k > 1 else "left",
                  color=RED if red else "#222", bold=red)
    return y + h


# ── 1. 처음 장면 ──────────────────────────────────────────────────
def opening(ax):
    podlist(ax, [("주문 처리-1", "실행 중", "1/1", "0"),
                 ("주문 처리-2", "실행 중", "1/1", "0"),
                 ("주문 처리-3", "실행 중", "1/1", "0")], y=2.0, hot=(1,))
    # 멈춘 주문 처리-2
    box(ax, 7.3, 2.3, 3.4, 3.2, fc=PINK, ec=RED)
    label(ax, 9.0, 5.1, "주문 처리-2", fs=11, bold=True, color=RED)
    cell(ax, 7.65, 3.9, 1.0, 0.55, "흐름 1", fs=10)
    cell(ax, 9.35, 3.9, 1.0, 0.55, "흐름 2", fs=10)
    arrow(ax, (8.7, 4.3), (9.3, 4.3), color=RED, ms=11, lw=1.6)
    arrow(ax, (9.3, 4.05), (8.7, 4.05), color=RED, ms=11, lw=1.6)
    label(ax, 9.0, 3.2, "기다림", fs=10.5, color=RED)
    label(ax, 9.0, 2.7, "대답 없음", fs=11, color=RED, bold=True)
    # 주문 결과
    label(ax, 12.3, 5.1, "주문", fs=11, bold=True)
    for k, (s, hot) in enumerate([("완료", False), ("실패", True), ("완료", False)]):
        cell(ax, 11.6, 4.1 - k * 0.8, 1.4, 0.6, s, hot=hot, fs=11)


# ── 2. kubelet이 묻는다 ───────────────────────────────────────────
def ask(ax):
    box(ax, 0.4, 3.2, 3.6, 2.6, fc=PAPER)
    label(ax, 0.65, 5.5, "노드", fs=10, color=INK, ha="left")
    cell(ax, 0.9, 3.9, 2.6, 0.9, "kubelet", fs=12)
    box(ax, 8.6, 3.5, 4.6, 2.0, fc=NOTE)
    label(ax, 10.9, 5.05, "주문 처리 컨테이너", fs=11, bold=True)
    label(ax, 10.9, 4.15, "/healthz", fs=12, family=MONO)
    arrow(ax, (3.6, 4.65), (8.5, 4.95), color=RED, ms=14)
    label(ax, 6.05, 5.3, "GET /healthz", fs=11, color=RED, family=MONO, bold=True)
    arrow(ax, (8.5, 3.95), (3.6, 4.05), color=INK, ms=14)
    label(ax, 6.05, 3.55, "200", fs=12, family=MONO)
    # 시간 줄
    x0, sc = 1.5, 0.3
    ax.plot([x0, x0 + 40 * sc], [1.6, 1.6], color=INK, lw=1.4)
    label(ax, x0 + 40 * sc + 0.3, 1.6, "초", fs=10, color=INK, ha="left")
    for t in range(0, 40, 10):
        xx = x0 + t * sc
        ax.plot([xx, xx], [1.5, 1.7], color=INK, lw=1.2)
        label(ax, xx, 1.15, str(t), fs=10.5)
        ax.plot(xx, 2.05, "o", color=RED, ms=9)
    label(ax, x0 + 40 * sc - 0.6, 2.05, "⋯", fs=13, color=INK)


# ── 시간 줄 도구 ───────────────────────────────────────────────────
def timeline(ax, x0, y, sc, t_end, step=10, unit=True):
    ax.plot([x0, x0 + t_end * sc], [y, y], color=INK, lw=1.4)
    for t in range(0, t_end + 1, step):
        xx = x0 + t * sc
        ax.plot([xx, xx], [y - 0.1, y + 0.1], color=INK, lw=1.2)
        label(ax, xx, y - 0.4, str(t), fs=10)
    if unit:
        label(ax, x0 + t_end * sc + 0.25, y, "초", fs=10, color=INK, ha="left")


def mark(ax, x, y, ok, hot=False, fs=14):
    label(ax, x, y, "✓" if ok else "✗", fs=fs, color=RED if hot else (INK if ok else GREY), bold=hot)


# ── 3. liveness ───────────────────────────────────────────────────
def live(ax):
    x0, sc, y = 0.6, 0.15, 3.4
    timeline(ax, x0, y, sc, 60)
    label(ax, 0.3, 5.4, "liveness", fs=11, bold=True, ha="left")
    for t in (0, 10, 20):
        mark(ax, x0 + t * sc, 4.2, True)
    xs = x0 + 25 * sc
    ax.plot([xs, xs], [3.6, 5.1], color=RED, lw=1.8, ls="--")
    label(ax, xs, 5.4, "멈춤", fs=10.5, color=RED, bold=True)
    for k, t in enumerate((30, 40, 50)):
        mark(ax, x0 + t * sc, 4.2, False, hot=True)
        label(ax, x0 + t * sc, 2.5, str(k + 1), fs=10.5, color=RED)
    box(ax, x0 + 56 * sc, 1.75, 1.9, 0.6, fc=PINK, ec=RED)
    label(ax, x0 + 56 * sc + 0.95, 2.05, "다시 시작", fs=11, color=RED, bold=True)
    arrow(ax, (x0 + 51 * sc, 3.9), (x0 + 60 * sc, 2.42), color=RED, ms=11, lw=1.5)
    podlist(ax, [("주문 처리-2", "실행 중", "1/1", "1")], x=7.4, y=0.0, w=6.4, hot=(0,), hot_col=3)


# ── 4. readiness ──────────────────────────────────────────────────
def ready(ax):
    box(ax, 0.3, 4.3, 3.2, 1.0, fc=NOTE)
    label(ax, 1.9, 4.95, "Service order", fs=10.5, bold=True)
    label(ax, 1.9, 4.55, "10.96.0.20", fs=9.5, family=MONO, color=INK)
    label(ax, 0.4, 3.85, "주소 목록", fs=10, color=INK, ha="left")
    for k, ip in enumerate(["10.1.0.8", "10.1.0.9", "10.1.0.10"]):
        yy = 3.3 - k * 0.55
        on = k == 1
        label(ax, 0.6, yy, ip, fs=10.5, family=MONO, ha="left", color=RED if on else "#222")
        if on:
            ax.plot([0.5, 2.4], [yy, yy], color=RED, lw=2.0)
    for k, ip in enumerate(["10.1.0.8", "10.1.0.9", "10.1.0.10"]):
        yy = 5.2 - k * 1.35
        on = k == 1
        ax.add_patch(Rectangle((5.0, yy), 3.0, 0.95, fc=PINK if on else NOTE, ec=RED if on else INK,
                               lw=1.6, ls="--" if on else "-"))
        label(ax, 6.5, yy + 0.63, f"주문 처리-{k + 1}", fs=9.5, color=RED if on else "#222")
        label(ax, 6.5, yy + 0.28, ip, fs=10, family=MONO, color=RED if on else "#222")
        if on:
            label(ax, 8.2, yy + 0.47, "readiness ✗", fs=10.5, color=RED, bold=True, ha="left")
        else:
            arrow(ax, (3.6, 4.8), (4.9, yy + 0.47), color=GREY, ms=11, lw=1.3)
    podlist(ax, [("주문 처리-2", "실행 중", "0/1", "0")], x=5.0, y=0.1, w=6.4, hot=(0,), hot_col=2)


# ── 5. 둘 비교 ────────────────────────────────────────────────────
def compare(ax):
    ax.plot([7, 7], [0.5, 6.5], color=GREY, lw=1.2, ls="--")
    for x0, name, fail, result, after in [(0.5, "liveness", "✗ ✗ ✗", "다시 시작", "프로세스 새로"),
                                         (7.5, "readiness", "✗ ✗ ✗", "목록에서 빠짐", "프로세스 그대로")]:
        label(ax, x0 + 3.0, 6.0, name, fs=13, bold=True)
        label(ax, x0 + 3.0, 5.0, fail, fs=15, color=INK)
        arrow(ax, (x0 + 3.0, 4.6), (x0 + 3.0, 3.75), color=RED, ms=13)
        box(ax, x0 + 1.1, 2.75, 3.8, 0.9, fc=PINK, ec=RED)
        label(ax, x0 + 3.0, 3.2, result, fs=12.5, color=RED, bold=True)
        label(ax, x0 + 3.0, 1.6, after, fs=11.5, color=INK)


# ── 6·7. startup ──────────────────────────────────────────────────
def start1(ax):
    x0, sc, y = 0.5, 0.1, 2.3
    timeline(ax, x0, y, sc, 120, step=30)
    label(ax, 0.3, 6.0, "liveness만", fs=11, bold=True, ha="left")
    for k in range(3):
        a = k * 30
        ax.add_patch(Rectangle((x0 + a * sc, 2.8), 30 * sc, 0.55, fc=LIGHT, ec=INK, lw=1.2))
        label(ax, x0 + (a + 15) * sc, 3.07, "뜨는 중", fs=10)
        for t in (10, 20, 30):
            mark(ax, x0 + (a + t) * sc, 3.8, False, hot=True, fs=13)
        box(ax, x0 + (a + 22) * sc, 4.45, 1.6, 0.6, fc=PINK, ec=RED)
        label(ax, x0 + (a + 22) * sc + 0.8, 4.75, "다시 시작", fs=10, color=RED, bold=True)
    label(ax, x0 + 92 * sc, 3.07, "⋯", fs=14, color=INK, ha="left")
    # 다 뜨려면 걸리는 시간
    ax.add_patch(Rectangle((x0, 0.75), 50 * sc, 0.5, fill=False, ec=GREY, lw=1.3, ls="--"))
    label(ax, x0 + 25 * sc, 1.0, "다 뜨려면", fs=10.5, color=GREY)


def start2(ax):
    x0, sc = 0.9, 0.11
    timeline(ax, x0, 1.0, sc, 100, step=20)
    label(ax, 0.2, 5.6, "startup", fs=11, bold=True, ha="left")
    label(ax, 0.2, 3.0, "liveness", fs=11, bold=True, ha="left")
    ax.add_patch(Rectangle((x0, 4.15), 60 * sc, 0.55, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, x0 + 30 * sc, 4.42, "뜨는 중", fs=10.5)
    for t in (10, 20, 30, 40, 50):
        mark(ax, x0 + t * sc, 5.2, False, fs=12)
    mark(ax, x0 + 60 * sc, 5.2, True, hot=True, fs=15)
    label(ax, x0 + 60 * sc + 0.3, 4.42, "다 뜸", fs=11, color=RED, bold=True, ha="left")
    ax.plot([x0 + 60 * sc] * 2, [1.3, 5.0], color=RED, lw=1.6, ls="--")
    ax.add_patch(Rectangle((x0, 1.85), 60 * sc, 0.55, fc="white", ec=GREY, lw=1.2, ls="--"))
    label(ax, x0 + 30 * sc, 2.12, "쉼", fs=10.5, color=GREY)
    for t in (70, 80, 90, 100):
        mark(ax, x0 + t * sc, 2.6, True, fs=13)


# ── 8. 줄줄이 번짐 ────────────────────────────────────────────────
def cascade(ax):
    cylinder(ax, 0.8, 2.3, 2.2, 1.9, "주문 장부", fc=PINK, ec=RED, color=RED)
    label(ax, 1.9, 3.2, "멈춤", fs=12, color=RED, bold=True)
    for k in range(3):
        yy = 5.0 - k * 1.7
        box(ax, 6.0, yy, 3.0, 1.0, fc=NOTE)
        label(ax, 7.5, yy + 0.5, f"주문 처리-{k + 1}", fs=11)
        arrow(ax, (3.3, 3.3), (5.9, yy + 0.5), color=RED, ms=12, lw=1.6)
        label(ax, 9.5, yy + 0.5, "liveness ✗", fs=10.5, color=RED, ha="left")
        box(ax, 11.4, yy + 0.15, 2.1, 0.7, fc=PINK, ec=RED)
        label(ax, 12.45, yy + 0.5, "다시 시작", fs=10.5, color=RED, bold=True)
    label(ax, 7.5, 0.5, "주문 처리  0/3", fs=12, color=RED, bold=True)


# ── 9. 고르는 표 ──────────────────────────────────────────────────
def choose(ax):
    rows = [("다시 시작하면 낫는다", "liveness"), ("잠깐 주문을 못 받는다", "readiness"),
            ("뜨는 데 오래 걸린다", "startup")]
    label(ax, 3.6, 6.2, "상황", fs=11, color=INK)
    label(ax, 10.5, 6.2, "프로브", fs=11, color=INK)
    for k, (q, p) in enumerate(rows):
        yy = 4.8 - k * 1.25
        cell(ax, 0.5, yy, 6.2, 0.85, q, fs=12)
        arrow(ax, (6.9, yy + 0.42), (8.4, yy + 0.42), color=INK, ms=13)
        cell(ax, 8.6, yy, 3.8, 0.85, p, fs=12.5)
    box(ax, 0.5, 0.45, 11.9, 0.8, fc=PINK, ec=RED)
    label(ax, 6.45, 0.85, "liveness  =  자기 상태만", fs=12.5, color=RED, bold=True)


if __name__ == "__main__":
    one(opening, "k8s23-open.svg")
    one(ask, "k8s23-ask.svg")
    one(live, "k8s23-live.svg")
    one(ready, "k8s23-ready.svg")
    one(compare, "k8s23-compare.svg")
    one(start1, "k8s23-start-1.svg")
    one(start2, "k8s23-start-2.svg")
    one(cascade, "k8s23-cascade.svg")
    one(choose, "k8s23-choose.svg")

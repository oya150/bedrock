"""쿠버네티스 26편 그림 만들기. 실행: python lab/fig_k8s26.py  → docs/kubernetes/img/26/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 강조는 빨강 하나.
예시는 빵집 주문 앱의 주문 처리 파드. 10편과 같은 예약 CPU 2.
점심: 파드 3개 × 사용 1.8(90%), 목표 60% → 4.5 → 5개, 파드마다 1.08(54%).
저녁: 5개 × 0.3(15%) → 1.25 → 2개(minReplicas 2, maxReplicas 10).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, PINK, RED, arrow, box,  # noqa: E402
                    canvas, cell, cylinder, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("26", topic="kubernetes")


def empty(ax, x, y, w, h, ec=GREY):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=ec, lw=1.2, ls="--"))


def one(draw, name, size=(7.2, 3.8), lim=(12, 6.6)):
    fig, ax = canvas(*size, *lim)
    ax.add_patch(Rectangle((0, 0), *lim, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# ── 막대: 예약 높이 안에 사용량 ─────────────────────────────────────
BASE, UNIT = 1.0, 2.0   # 예약 2 = 높이 4.0


def bar(ax, x, req, use, name, hot=False, w=1.3, pct=True):
    h = req * UNIT
    ax.add_patch(Rectangle((x, BASE), w, h, fc="white", ec=INK, lw=1.4))
    ax.add_patch(Rectangle((x, BASE), w, use * UNIT, fc=PINK if hot else LIGHT, ec=RED if hot else INK, lw=1.6 if hot else 1.0))
    label(ax, x + w / 2, BASE + use * UNIT / 2, f"{use:g}", fs=10.5, color=RED if hot else "#222", bold=hot)
    if pct:
        p = round(use / req * 100)
        label(ax, x + w / 2, BASE + h + 0.3, f"{p}%", fs=11.5, color=RED if hot else "#222", bold=True)
    label(ax, x + w / 2, BASE - 0.35, name, fs=9.5, color=INK)


def target(ax, x0, x1, req=2.0, color=RED):
    y = BASE + req * 0.6 * UNIT
    ax.plot([x0, x1], [y, y], color=color, lw=2.0, ls="--")
    label(ax, x1 + 0.1, y, "목표 60%", fs=10.5, ha="left", color=color, bold=True)


def busy(ax):
    label(ax, 0.3, 6.35, "예약 CPU 2", fs=11, ha="left", color=INK)
    for k in range(3):
        bar(ax, 0.8 + k * 2.4, 2, 1.8, f"주문 처리-{k + 1}", hot=True)
    target(ax, 0.5, 7.9)


def after(ax):
    label(ax, 0.3, 6.35, "예약 CPU 2", fs=11, ha="left", color=INK)
    for k in range(5):
        bar(ax, 0.6 + k * 1.75, 2, 1.08, f"처리-{k + 1}", hot=k >= 3, w=1.2)
    target(ax, 0.4, 9.5, color=INK)


# ── 계산식 ─────────────────────────────────────────────────────────
def calc(ax):
    items = [("지금 파드", "3"), "×", ("지금 사용률", "90%"), "÷", ("목표", "60%"), "=", ("", "4.5")]
    x = 0.3
    for it in items:
        if isinstance(it, str):
            label(ax, x + 0.3, 3.5, it, fs=16, color=INK)
            x += 0.6
            continue
        name, v = it
        cell(ax, x, 3.0, 1.45, 1.0, v, fs=15)
        label(ax, x + 0.72, 2.6, name, fs=9.5, color=INK)
        x += 1.45
    arrow(ax, (x + 0.1, 3.5), (x + 0.9, 3.5), color=RED, ms=14)
    label(ax, x + 1.6, 4.35, "올림", fs=10.5, color=RED, bold=True)
    cell(ax, x + 1.0, 3.0, 1.2, 1.0, "5", hot=True, fs=16)


# ── 루프 ───────────────────────────────────────────────────────────
def loop(ax):
    pos = [(4.4, 5.0), (8.0, 3.2), (4.4, 1.0), (0.8, 3.2)]
    texts = [("① 사용량 재기", "Metrics Server"), ("② 파드 수 계산", "HPA"),
             ("③ replicas 고치기", "Deployment"), ("④ 파드 만들기", "컨트롤러")]
    W, H = 3.2, 1.15
    for k, ((x, y), (a, b)) in enumerate(zip(pos, texts)):
        hot = k == 2
        box(ax, x, y, W, H, fc=PINK if hot else "white", ec=RED if hot else INK)
        label(ax, x + W / 2, y + 0.75, a, fs=11, color=RED if hot else "#222", bold=True)
        label(ax, x + W / 2, y + 0.3, b, fs=9.5, color=RED if hot else INK)
    c = [(x + W / 2, y + H / 2) for x, y in pos]
    arrow(ax, (pos[0][0] + W + 0.05, c[0][1]), (c[1][0], pos[1][1] + H + 0.05), rad=-0.3, ms=14)
    arrow(ax, (c[1][0], pos[1][1] - 0.05), (pos[2][0] + W + 0.05, c[2][1]), color=RED, lw=2.4, rad=-0.3, ms=16)
    arrow(ax, (pos[2][0] - 0.05, c[2][1]), (c[3][0], pos[3][1] - 0.05), rad=-0.3, ms=14)
    arrow(ax, (c[3][0], pos[3][1] + H + 0.05), (pos[0][0] - 0.05, c[0][1]), rad=-0.3, ms=14)
    label(ax, 6.0, 3.75, "되풀이", fs=12, color=INK, bold=True)


# ── apply와 HPA가 replicas를 주고받기 ─────────────────────────────
def apply_(ax):
    xs = [0.4, 3.3, 6.2, 9.1]
    vals = ["3", "5", "3", "5"]
    for k, (x, v) in enumerate(zip(xs, vals)):
        hot = k == 2
        cylinder(ax, x, 1.9, 1.9, 1.3, f"replicas {v}", fc=PINK if hot else "#fffdf5",
                 ec=RED if hot else INK, color=RED if hot else "#222")
    steps = [("HPA", False), ("apply", True), ("HPA", False)]
    for k, (s, hot) in enumerate(steps):
        a, b = xs[k] + 2.0, xs[k + 1] - 0.1
        arrow(ax, (a, 2.55), (b, 2.55), color=RED if hot else INK, ms=14)
        label(ax, (a + b) / 2, 3.0, s, fs=10.5, color=RED if hot else INK, bold=hot)
    box(ax, 5.55, 5.0, 3.2, 1.0, fc=PINK, ec=RED)
    label(ax, 7.15, 5.5, "order.yaml  replicas: 3", fs=10.5, color=RED, bold=True)
    arrow(ax, (7.15, 4.95), (7.15, 3.85), color=RED, ms=12)


# ── 새 파드 ────────────────────────────────────────────────────────
def newpods(ax):
    rows = [("주문 처리-1", "실행 중", 0), ("주문 처리-2", "실행 중", 0), ("주문 처리-3", "실행 중", 0),
            ("주문 처리-4", "준비 중", 1), ("주문 처리-5", "자리 없음 (Pending)", 1)]
    for k, (n, s, hot) in enumerate(rows):
        y = 5.4 - k * 1.0
        if hot:
            empty(ax, 1.0, y, 9.5, 0.8, ec=RED)
        else:
            box(ax, 1.0, y, 9.5, 0.8, fc="white", round_=False)
        c = RED if hot else "#222"
        label(ax, 1.3, y + 0.4, n, fs=11.5, ha="left", color=c, bold=bool(hot))
        label(ax, 5.2, y + 0.4, s, fs=11, ha="left", color=c, bold=bool(hot))


# ── 시간에 따른 파드 수 ────────────────────────────────────────────
def timeline(ax):
    X0, Y0, SX, SY = 1.2, 0.9, 0.85, 0.45   # 시간 칸 하나 = 0.85, 파드 하나 = 0.45
    ax.annotate("", xy=(11.4, Y0), xytext=(X0, Y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    ax.annotate("", xy=(X0, 6.3), xytext=(X0, Y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    label(ax, 11.5, Y0, "시간", fs=10, ha="left", color=INK)
    label(ax, X0, 6.5, "파드 수", fs=10, color=INK)
    for n, s in [(2, "2"), (10, "10")]:
        y = Y0 + n * SY
        ax.plot([X0, 11.2], [y, y], color=GREY, lw=1.4, ls="--")
        label(ax, X0 - 0.15, y, s, fs=10, ha="right", color=INK)
    for n in (3, 5):
        label(ax, X0 - 0.15, Y0 + n * SY, str(n), fs=10, ha="right", color=INK)
    # 단계: 0~2 → 3, 2~6 점심 5, 6~9 한산하지만 5(빨강), 9~ 2
    pts = [(0, 3), (2, 3), (2, 5), (6, 5)]
    xs = [X0 + t * SX for t, _ in pts]
    ys = [Y0 + n * SY for _, n in pts]
    ax.plot(xs, ys, color=INK, lw=2.4)
    ax.plot([X0 + 6 * SX, X0 + 9.5 * SX], [Y0 + 5 * SY] * 2, color=RED, lw=3.2)
    ax.plot([X0 + 9.5 * SX, X0 + 9.5 * SX, X0 + 11.5 * SX], [Y0 + 5 * SY, Y0 + 2 * SY, Y0 + 2 * SY], color=INK, lw=2.4)
    ax.add_patch(Rectangle((X0 + 6 * SX, Y0 + 0.05), 3.5 * SX, 5 * SY + 0.4, fc=PINK, ec="none", alpha=0.6, zorder=0))
    label(ax, X0 + 4 * SX, 0.5, "점심", fs=10.5, color=INK)
    label(ax, X0 + 7.75 * SX, 0.5, "한산", fs=10.5, color=RED, bold=True)


# ── requests에 따라 달라지는 사용률 ────────────────────────────────
def requests_(ax):
    global UNIT
    old = UNIT
    UNIT = 1.1
    bar(ax, 2.0, 2, 1.8, "예약 2", w=1.6)
    bar(ax, 6.0, 4, 1.8, "예약 4", hot=True, w=1.6)
    for x, req in [(1.8, 2), (5.8, 4)]:
        y = BASE + req * 0.6 * UNIT
        ax.plot([x, x + 2.0], [y, y], color=INK, lw=1.6, ls="--")
    label(ax, 8.1, BASE + 4 * 0.6 * UNIT, "목표 60%", fs=10, ha="left", color=INK)
    label(ax, 2.8, 0.15, "늘림", fs=11.5, color=INK, bold=True)
    label(ax, 6.8, 0.15, "그대로", fs=11.5, color=RED, bold=True)
    UNIT = old


if __name__ == "__main__":
    one(busy, "k8s26-busy.svg")
    one(calc, "k8s26-calc.svg", size=(7.2, 2.8), lim=(12, 5.2))
    one(after, "k8s26-after.svg")
    one(loop, "k8s26-loop.svg")
    one(apply_, "k8s26-apply.svg")
    one(newpods, "k8s26-new.svg")
    one(timeline, "k8s26-time.svg")
    one(requests_, "k8s26-requests.svg")

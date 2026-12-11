"""쿠버네티스 26편 그림 만들기. 실행: python lab/fig_k8s26.py  → docs/kubernetes/img/26/*.svg

예시는 Deployment web의 웹 서버 파드. 파드마다 CPU 예약 500m, 바쁠 때 450m(90%), 목표 60%.
3 × 90 ÷ 60 = 4.5 → 5개. 예약을 1로 고치면 같은 450m이 45%.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "값을 넘겨준다" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("26", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def bar(ax, x, y0, h_req, frac, top, bottom=None, hot=True, w=1.4):
    """예약 막대 하나. 안쪽에 쓰는 몫을 채운다."""
    ax.add_patch(Rectangle((x, y0), w, h_req, fc="white", ec=INK, lw=1.4))
    ax.add_patch(Rectangle((x, y0), w, h_req * frac, fc=PINK if hot else NOTE, ec=RED if hot else INK,
                           lw=2.0 if hot else 1.2))
    label(ax, x + w / 2, y0 + h_req + 0.35, top, fs=11.5, bold=hot, color=RED if hot else "#222")
    if bottom:
        label(ax, x + w / 2, y0 - 0.4, bottom, fs=10, color=INK)


# ── 그림 1: 파드 셋이 예약의 90%를 쓴다 ─────────────────────────────────
def busy(ax):
    H = 3.0
    for k in range(3):
        bar(ax, 1.6 + k * 2.4, 0.6, H, 0.9, "90%", bottom="web")
    ax.plot([1.2, 8.6], [0.6 + H * 0.6] * 2, color=RED, lw=2, ls="--")
    label(ax, 8.75, 0.6 + H * 0.6, "목표 60%", fs=11, color=RED, ha="left", bold=True)
    label(ax, 1.0, 0.6 + H + 0.12, "예약 500m", fs=9.5, color=INK, ha="right")
    label(ax, 1.0, 0.6 + H * 0.9 - 0.25, "사용 450m", fs=9.5, color=RED, ha="right")
    ax.plot([1.05, 1.55], [0.6 + H] * 2, color=INK, lw=1)
    ax.plot([1.05, 1.55], [0.6 + H * 0.9] * 2, color=RED, lw=1)


# ── 그림 2: 사용량 → HPA → replicas → 파드 ───────────────────────────────
def loop(ax):
    items = [("Metrics Server", "사용량 모으기", False),
             ("HPA", "파드 수 계산", False),
             ("replicas: 5", "Deployment", True),
             ("파드 만들기", "Deployment 컨트롤러", False)]
    W, G = 2.7, 0.75
    for k, (top, sub, hot) in enumerate(items):
        x = 0.1 + k * (W + G)
        ec = RED if hot else INK
        box(ax, x, 1.0, W, 1.3, fc=PINK if hot else "white", ec=ec, lw=2.2 if hot else 1.6)
        label(ax, x + W / 2, 1.85, top, fs=11.5, bold=True, color=RED if hot else "#222",
              family=MONO if top.startswith("replicas") else None)
        label(ax, x + W / 2, 1.35, sub, fs=9.5, color=RED if hot else INK,
              family=MONO if sub == "Deployment" else None)
        if k < 3:
            c = RED if k == 1 else INK
            arrow(ax, (x + W + 0.08, 1.65), (x + W + G - 0.08, 1.65), color=c, ms=14, lw=2.0 if k == 1 else 1.6)
    xr = 0.1 + 3 * (W + G) + W / 2
    ax.plot([xr, xr, 0.1 + W / 2, 0.1 + W / 2], [0.9, 0.35, 0.35, 0.9], color=GREY, lw=1.4)
    label(ax, (xr + 0.1 + W / 2) / 2, 0.1, "되풀이", fs=10, color=INK)


# ── 그림 3: 파드 수가 시간에 따라 바뀐다 ────────────────────────────────
def time(ax):
    sx, sy = 1.2, 0.45   # 시간 1칸, 파드 1개의 길이
    y0 = 0.6
    for v, t in [(2, "아래 끝 2"), (10, "위 끝 10")]:
        ax.plot([1.0, 12.0], [y0 + v * sy] * 2, color=GREY, lw=1.2, ls="--")
        label(ax, 12.1, y0 + v * sy, t, fs=9.5, color=INK, ha="left")
    ax.plot([1.0, 12.0], [y0, y0], color=INK, lw=1.2)
    ax.plot([1.0, 1.0], [y0, y0 + 10.5 * sy], color=INK, lw=1.2)
    for v in (0, 3, 5):
        label(ax, 0.7, y0 + v * sy, str(v), fs=9.5, color=INK)
    label(ax, 0.7, y0 + 10.5 * sy + 0.35, "파드 수", fs=9.5, color=INK)
    xs = [1.0, 3.0, 3.0, 6.0, 6.0, 10.0, 10.0, 12.0]
    ys = [3, 3, 5, 5, 5, 5, 2, 2]
    # 한가해진 6부터 10까지 5분 구간
    ax.add_patch(Rectangle((6.0, y0), 4.0, 6 * sy, fc=PINK, ec="none"))
    ax.plot(xs, [y0 + v * sy for v in ys], color=INK, lw=2.2)
    ax.plot([6.0, 10.0], [y0 + 5 * sy] * 2, color=RED, lw=3)
    label(ax, 8.0, y0 + 6 * sy + 0.3, "5분 지켜봄", fs=10.5, color=RED, bold=True)
    label(ax, 3.0, y0 - 0.35, "바빠짐", fs=10, color=INK)
    label(ax, 6.0, y0 - 0.35, "한가해짐", fs=10, color=INK)
    label(ax, 11.0, y0 - 0.35, "시간", fs=10, color=INK)


# ── 그림 4: 같은 사용량, 다른 예약 ──────────────────────────────────────
def requests(ax):
    unit = 3.0      # 예약 1(코어 하나)의 높이
    y0 = 0.8
    bar(ax, 2.0, y0, unit * 0.5, 0.9, "90%", hot=False, w=1.6)
    label(ax, 2.8, y0 - 0.35, "예약 500m", fs=10, color=INK)
    label(ax, 2.8, y0 - 0.8, "늘림", fs=10.5, bold=True)
    bar(ax, 6.4, y0, unit * 1.0, 0.45, "45%", hot=True, w=1.6)
    label(ax, 7.2, y0 - 0.35, "예약 1", fs=10, color=RED)
    label(ax, 7.2, y0 - 0.8, "그대로 3개", fs=10.5, bold=True, color=RED)
    label(ax, 2.8, y0 + 0.675, "450m", fs=9.5, color=INK)
    label(ax, 7.2, y0 + 0.675, "450m", fs=9.5, color=RED)
    ax.plot([1.5, 4.1], [y0 + unit * 0.5 * 0.6] * 2, color=GREY, lw=1.6, ls="--")
    ax.plot([5.9, 8.5], [y0 + unit * 0.6] * 2, color=GREY, lw=1.6, ls="--")
    label(ax, 8.65, y0 + unit * 0.6, "목표 60%", fs=10, color=INK, ha="left")
    label(ax, 4.25, y0 + unit * 0.5 * 0.6, "목표 60%", fs=10, color=INK, ha="left")


if __name__ == "__main__":
    make(busy, "k8s26-busy.svg", -1.4, 11, 0, 4.4)
    make(loop, "k8s26-loop.svg", 0, 13.6, -0.1, 2.5)
    make(time, "k8s26-time.svg", 0, 13.3, 0, 6.0)
    make(requests, "k8s26-requests.svg", 0, 10.2, -0.1, 4.6)

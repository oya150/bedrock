"""쿠버네티스 10편 그림 만들기. 실행: python lab/fig_k8s10.py  → docs/kubernetes/img/10/*.svg

예시는 웹 서버 파드 web 하나와 노드 A·B다. 이 편 안에서만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "무엇이 일어남(끝나고 다시 뜸)" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("10", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


# ── 그림 1: 예약의 합과 실제 사용 ─────────────────────────────────────────
def reserve(ax):
    U = 1.5  # CPU 1개의 길이
    x0 = 2.0

    def bar(y, val, text, fc, hot_rest=False):
        ax.add_patch(Rectangle((x0, y), 4 * U, 0.5, fc="white", ec=INK, lw=1.2))
        ax.add_patch(Rectangle((x0, y), val * U, 0.5, fc=fc, ec=INK, lw=1.2))
        label(ax, x0 + 0.15, y + 0.25, text, fs=10, ha="left")
        if hot_rest:
            ax.add_patch(Rectangle((x0 + val * U, y), (4 - val) * U, 0.5, fc=PINK, ec=RED, lw=2.0))
            label(ax, x0 + 4 * U + 0.45, y + 0.25, f"{4 - val:.1f}", fs=10.5, color=RED, bold=True)

    for k, (name, req, use) in enumerate([("노드 A", 3.8, 1.2), ("노드 B", 3.6, 0.9)]):
        y = 3.4 - k * 1.8
        box(ax, 0.1, y - 0.75, 1.5, 1.25, fc=PAPER)
        label(ax, 0.85, y - 0.12, name, fs=11, bold=True)
        bar(y, req, f"예약 {req}", LIGHT, hot_rest=True)
        bar(y - 0.75, use, f"사용 {use}", NOTE)
    for c in range(5):
        xx = x0 + c * U
        ax.plot([xx, xx], [0.75, 0.9], color=INK, lw=1)
        label(ax, xx, 0.5, str(c), fs=9.5, color=INK)
    label(ax, x0 + 2 * U, 0.1, "CPU", fs=9.5, color=INK)
    box(ax, 9.4, 2.2, 2.2, 1.5, fc=PINK, ec=RED, lw=2.2)
    label(ax, 10.5, 3.25, "web", fs=12, bold=True, color=RED, family=MONO)
    label(ax, 10.5, 2.65, "예약 0.5", fs=10.5, color=RED)
    label(ax, 10.5, 1.75, "Pending", fs=11, bold=True, color=RED, family=MONO)


# ── 그림 2: CPU 한도가 있으면 다음 기간을 기다린다 ───────────────────────
def throttle(ax):
    W = 2.0
    x0 = 2.2
    for r, (name, hot) in enumerate([("한도 없음", False), ("한도 1", True)]):
        y = 2.4 - r * 1.7
        label(ax, 1.0, y + 0.55, name, fs=11, bold=True, color=RED if hot else "#222")
        for k in range(4):
            xx = x0 + k * W
            ax.add_patch(Rectangle((xx, y), W, 1.1, fc="white", ec=GREY, lw=1.2))
            if not hot and k == 0:
                for j in range(4):
                    cell(ax, xx + 0.12 + j * 0.45, y + 0.25, 0.4, 0.6, str(j + 1), fs=9.5)
            if hot:
                if k > 0:
                    ax.add_patch(Rectangle((xx + 0.12, y + 0.25), 1.15, 0.6, fc=PINK, ec=RED, lw=1.6))
                    label(ax, xx + 0.7, y + 0.55, "기다림", fs=9.5, color=RED)
                cell(ax, xx + W - 0.62, y + 0.25, 0.5, 0.6, str(k + 1), fs=9.5)
        label(ax, x0 + 4 * W + 0.7, y + 0.55, "0.4초" if hot else "0.1초", fs=11.5, bold=True,
              color=RED if hot else "#222")
    for k in range(5):
        label(ax, x0 + k * W, 0.35, f"{k / 10:.1f}", fs=9.5, color=INK)
    label(ax, x0 + 2 * W, -0.05, "시간(초)", fs=9.5, color=INK)


# ── 그림 3: 메모리 한도를 넘으면 끝나고 다시 뜬다 ─────────────────────────
def oom(ax):
    def mem(x, n, title, note, over=False):
        box(ax, x, 0.3, 4.2, 2.4, fc=PAPER)
        label(ax, x + 2.1, 2.35, title, fs=11.5, bold=True, family=MONO if title == "web" else None)
        for k in range(n):
            cell(ax, x + 0.2 + k * 0.75, 1.0, 0.7, 0.8, "", hot=over and k == n - 1)
        lim = x + 0.2 + 4 * 0.75 - 0.025
        ax.plot([lim, lim], [0.8, 2.0], color=RED, lw=1.8, ls="--")
        label(ax, lim, 0.55, "512Mi", fs=9.5, color=RED)
        label(ax, x + 2.1, -0.1, note, fs=10.5, color=RED if over else INK, bold=over)

    mem(0.1, 5, "web", "한도를 넘음", over=True)
    arrow(ax, (4.6, 1.5), (6.6, 1.5), color=RED, lw=2.2, ms=16)
    label(ax, 5.6, 1.95, "OOM 킬", fs=11.5, bold=True, color=RED)
    mem(7.0, 0, "새 컨테이너", "다시 시작 1")


if __name__ == "__main__":
    make(reserve, "k8s10-reserve.svg", 0, 12, -0.2, 4.2)
    make(throttle, "k8s10-throttle.svg", 0, 12.4, -0.3, 3.7)
    make(oom, "k8s10-oom.svg", 0, 11.4, -0.4, 2.9)

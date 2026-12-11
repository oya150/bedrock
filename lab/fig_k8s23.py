"""쿠버네티스 23편 그림 만들기. 실행: python lab/fig_k8s23.py  → docs/kubernetes/img/23/*.svg

예시는 이 편 안에서만 쓴다. Service web 뒤의 웹 서버 파드 셋 web-1·web-2·web-3(10.1.0.4·10.1.1.7·10.1.2.5),
데이터베이스 파드 db. 프로브는 10초마다 묻고 잇따라 세 번 실패하면 문제로 본다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "요청이나 영향이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("23", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
PODS = [("web-1", "10.1.0.4"), ("web-2", "10.1.1.7"), ("web-3", "10.1.2.5")]


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def pod(ax, x, y, name, sub, hot=False, dim=False, w=2.6, h=1.0):
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE), ec=ec, lw=2.0 if hot else 1.5)
    color = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + h - 0.32, name, fs=11.5, bold=True, family=MONO, color=color)
    label(ax, x + w / 2, y + 0.3, sub, fs=9.5, color=color)


def cross(ax, x, y, r=0.16):
    ax.plot([x - r, x + r], [y - r, y + r], color=RED, lw=2.4)
    ax.plot([x - r, x + r], [y + r, y - r], color=RED, lw=2.4)


# ── 그림 1: Running 인 web-2가 요청에 답하지 않는다 ──────────────────────
def stuck(ax):
    box(ax, 0.2, 1.7, 2.6, 1.0, fc=PAPER)
    label(ax, 1.5, 2.2, "Service web", fs=11, bold=True)
    for k, (name, _) in enumerate(PODS):
        y = 3.4 - k * 1.7
        hot = k == 1
        pod(ax, 5.2, y, name, "멈춤" if hot else "답함", hot=hot)
        arrow(ax, (2.95, 2.2), (5.05, y + 0.5), color=INK, lw=1.5, ms=13)
        label(ax, 8.15, y + 0.5, "Running", fs=10.5, family=MONO, color=RED if hot else INK, ha="left", bold=hot)
    cross(ax, 4.75, 2.1)


# ── 그림 2: liveness 실패와 readiness 실패가 하는 일 ─────────────────────
def compare(ax):
    def panel(x, title, result, note, restart, ready):
        label(ax, x + 2.6, 4.0, title, fs=11.5, bold=True)
        pod(ax, x + 1.3, 2.3, "web-2", note, hot=True)
        label(ax, x + 2.6, 1.6, result, fs=11.5, bold=True, color=RED)
        label(ax, x + 2.6, 0.9, f"RESTARTS {restart}", fs=10, family=MONO, color=INK)
        label(ax, x + 2.6, 0.4, f"READY {ready}", fs=10, family=MONO, color=INK)
        for k in range(3):
            cross(ax, x + 1.9 + k * 0.6, 3.55)

    panel(0.0, "liveness", "다시 시작", "새 프로세스", 1, "1/1")
    ax.plot([5.75, 5.75], [0.1, 4.3], color=GREY, lw=1.2, ls="--")
    panel(6.3, "readiness", "주소 목록에서 빠짐", "프로세스 그대로", 0, "0/1")


# ── 그림 3: liveness만 있으면 다 뜨기 전에 다시 시작, startup이 있으면 기다린다 ─
def startup(ax):
    T = 0.09  # 1초의 길이
    x0 = 1.9

    def row(y, title, hot):
        label(ax, x0 - 0.2, y + 0.3, title, fs=10.5, bold=True, ha="right", color=RED if hot else "#222")

    # 위 줄: liveness 만
    y = 2.6
    row(y, "liveness만", True)
    for k in range(3):
        xs = x0 + k * 30 * T
        ax.add_patch(Rectangle((xs, y), 30 * T - 0.08, 0.6, fc=PINK, ec=RED, lw=1.6))
        label(ax, xs + 15 * T, y + 0.3, "뜨는 중", fs=9.5, color=RED)
        label(ax, xs + 30 * T - 0.04, y + 0.95, "다시 시작", fs=9, color=RED, bold=True)
    label(ax, x0 + 90 * T + 0.35, y + 0.3, "⋯", fs=14, color=RED)
    # 아래 줄: startup + liveness
    y = 0.9
    row(y, "startup 먼저", False)
    ax.add_patch(Rectangle((x0, y), 60 * T, 0.6, fc=NOTE, ec=INK, lw=1.4))
    label(ax, x0 + 30 * T, y + 0.3, "뜨는 중", fs=9.5)
    label(ax, x0 + 60 * T, y + 0.95, "다 뜸", fs=9.5, bold=True)
    for k in range(4):
        cx = x0 + (70 + k * 10) * T
        label(ax, cx, y + 0.3, "✓", fs=11, color=INK)
    label(ax, x0 + 85 * T, y - 0.3, "liveness", fs=9.5, color=INK)
    # 시간 눈금
    for s in range(0, 120, 30):
        xx = x0 + s * T
        ax.plot([xx, xx], [0.15, 0.3], color=INK, lw=1)
        label(ax, xx, -0.05, f"{s}초", fs=9, color=INK)


# ── 그림 4: liveness에 db 연결을 넣으면 db 하나가 셋을 다시 시작시킨다 ─────
def cascade(ax):
    cylinder(ax, 0.4, 1.2, 1.8, 1.4, "db", fc=PINK, ec=RED, color=RED)
    label(ax, 1.3, 1.9, "멈춤", fs=11, bold=True, color=RED)
    for k, (name, _) in enumerate(PODS):
        y = 3.3 - k * 1.6
        pod(ax, 5.0, y, name, "다시 시작", hot=True)
        arrow(ax, (2.45, 1.9), (4.85, y + 0.5), color=RED, lw=1.8, ms=13)
        label(ax, 7.8, y + 0.5, "liveness ✗", fs=10, color=INK, ha="left")


if __name__ == "__main__":
    make(stuck, "k8s23-open.svg", 0.0, 9.8, -0.2, 4.6)
    make(compare, "k8s23-compare.svg", 0.0, 11.5, 0.0, 4.4)
    make(startup, "k8s23-start.svg", 0.0, 11.0, -0.35, 3.85)
    make(cascade, "k8s23-cascade.svg", 0.0, 9.6, 0.0, 4.5)

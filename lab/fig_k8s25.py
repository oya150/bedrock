"""쿠버네티스 25편 그림 만들기. 실행: python lab/fig_k8s25.py  → docs/kubernetes/img/25/*.svg

예시는 하루치 접속 기록을 세어 결과 파일을 남기는 프로그램 daily-report 하나다. 이 편 안에서만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "그다음에 일어나는 일" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("25", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, w, h, text, hot=False, dim=False, fs=11, mono=False):
    """이름 라벨을 단 둥근 네모."""
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else "white")
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h / 2, text, fs=fs, color=RED if hot else (GREY if dim else "#222"),
          bold=hot, family=MONO if mono else None)


# ── 그림 1: 같은 프로그램이 끝난 다음 Deployment와 Job ───────────────────
def job(ax):
    ax.plot([6.0, 6.0], [1.0, 4.6], color=GREY, lw=1.2, ls="--")
    # 왼쪽 Deployment
    label(ax, 3.0, 4.3, "Deployment", fs=12.5, bold=True, family=MONO)
    label(ax, 3.0, 3.7, "원하는 상태: 늘 1개", fs=10.5, color=INK)
    node(ax, 0.4, 2.0, 2.0, 0.9, "파드 끝남")
    node(ax, 3.6, 2.0, 2.0, 0.9, "다시 시작")
    arrow(ax, (2.5, 2.45), (3.5, 2.45), ms=14, lw=1.6)
    arrow(ax, (4.6, 1.9), (1.4, 1.9), rad=-0.45, ms=14, lw=1.6)
    # 오른쪽 Job
    label(ax, 9.0, 4.3, "Job", fs=12.5, bold=True, color=RED, family=MONO)
    label(ax, 9.0, 3.7, "원하는 상태: 성공 1개", fs=10.5, color=RED)
    node(ax, 6.4, 2.0, 2.2, 0.9, "파드 끝남 · 0")
    node(ax, 9.6, 2.0, 2.0, 0.9, "완료", hot=True)
    arrow(ax, (8.7, 2.45), (9.5, 2.45), color=RED, ms=14, lw=2.0)


# ── 그림 2: CronJob이 시각마다 Job을 만들고 Job이 파드를 만든다 ───────────
def cron(ax):
    node(ax, 0.1, 3.2, 2.6, 1.0, "CronJob", fs=11.5, mono=True)
    label(ax, 1.4, 2.85, "daily-report", fs=9.5, color=INK, family=MONO)
    ax.plot([2.8, 11.6], [3.7, 3.7], color=INK, lw=1.4)
    for k, day in enumerate(["1일 2시", "2일 2시", "3일 2시"]):
        x = 4.0 + k * 3.0
        hot = k == 2
        c = RED if hot else INK
        ax.plot([x], [3.7], "o", ms=9, color=c)
        label(ax, x, 4.25, day, fs=10.5, color=c, bold=hot)
        arrow(ax, (x, 3.55), (x, 2.75), color=c, ms=12, lw=1.6)
        node(ax, x - 0.8, 1.85, 1.6, 0.8, "Job", hot=hot, mono=True)
        arrow(ax, (x, 1.75), (x, 1.05), color=c, ms=12, lw=1.6)
        node(ax, x - 0.8, 0.15, 1.6, 0.8, "파드", hot=hot)


# ── 그림 3: 두 번 돌았을 때 덧붙이기와 덮어쓰기 ─────────────────────────
def idem(ax):
    def file_(x, y, lines, hot=False):
        ec = RED if hot else INK
        ax.add_patch(Rectangle((x, y), 2.2, 1.3, fc=PINK if hot else NOTE, ec=ec, lw=2.2 if hot else 1.2))
        for j in range(lines):
            yy = y + 1.0 - j * 0.42
            ax.add_patch(Rectangle((x + 0.2, yy - 0.12), 1.8, 0.24, fc=RED if hot else GREY, ec="none"))

    for r, (name, last) in enumerate([("덧붙이기", 2), ("덮어쓰기", 1)]):
        y = 2.3 - r * 2.2
        label(ax, 0.9, y + 0.65, name, fs=11.5, bold=True)
        file_(2.0, y, 0)
        arrow(ax, (4.3, y + 0.65), (5.4, y + 0.65), ms=13, lw=1.5)
        label(ax, 4.85, y + 1.15, "1번 실행", fs=9.5, color=INK)
        file_(5.5, y, 1)
        arrow(ax, (7.8, y + 0.65), (8.9, y + 0.65), ms=13, lw=1.5)
        label(ax, 8.35, y + 1.15, "2번 실행", fs=9.5, color=INK)
        file_(9.0, y, last, hot=(last == 2))
        label(ax, 11.6, y + 0.65, f"{last}줄", fs=11, bold=(last == 2), color=RED if last == 2 else "#222")


if __name__ == "__main__":
    make(job, "k8s25-job.svg", 0, 12, 0.9, 4.7)
    make(cron, "k8s25-cron.svg", 0, 12, -0.1, 4.6)
    make(idem, "k8s25-idem.svg", 0, 12.2, -0.1, 3.8)

"""쿠버네티스 25편 그림 만들기. 실행: python lab/fig_k8s25.py  → docs/kubernetes/img/25/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 강조는 빨강 하나.
예시는 빵집 주문 앱의 밤 정리 프로그램(daily-report). 어제 주문 20건, 매일 새벽 2시.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, PINK, RED, arrow, box,  # noqa: E402
                    canvas, cell, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("25", topic="kubernetes")


def empty(ax, x, y, w, h, ec=GREY):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=ec, lw=1.2, ls="--"))


def cross(ax, cx, cy, r=0.22, color=RED, lw=3):
    ax.plot([cx - r, cx + r], [cy - r, cy + r], color=color, lw=lw)
    ax.plot([cx - r, cx + r], [cy + r, cy - r], color=color, lw=lw)


def timeaxis(ax, x0, x1, y, text="시간"):
    ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.4))
    label(ax, x1 + 0.1, y, text, fs=10, ha="left", color=INK)


def one(draw, name, size=(7.2, 3.8), lim=(12, 6.6)):
    fig, ax = canvas(*size, *lim)
    ax.add_patch(Rectangle((0, 0), *lim, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


# 그림 1: Deployment로 띄운 정리 프로그램이 끝나도 다시 시작
def deploy(ax):
    label(ax, 0.3, 6.15, "Deployment · replicas 1", fs=12, ha="left", bold=True)
    xs = [0.6, 4.3, 8.0]
    for k, x in enumerate(xs):
        hot = k > 0
        cell(ax, x, 3.7, 2.6, 0.9, "실행", hot=False, fs=11)
        label(ax, x + 3.0, 4.15, "끝", fs=11, color=INK)
        if hot:
            label(ax, x + 0.1, 5.05, "다시 시작", fs=10.5, color=RED, bold=True, ha="left")
        cell(ax, x + 0.3, 1.6, 2.0, 0.9, f"정리표 {k + 1}", hot=hot, fs=11)
        arrow(ax, (x + 1.3, 3.65), (x + 1.3, 2.55), color=RED if hot else INK, ms=12, lw=1.6)
    timeaxis(ax, 0.6, 11.0, 3.2)


# 그림 2: Deployment와 Job 나란히
def job(ax):
    ax.plot([6.0, 6.0], [0.5, 6.3], color=GREY, lw=1.2, ls="--")
    # 왼쪽 Deployment
    label(ax, 3.0, 6.0, "Deployment", fs=12.5, bold=True)
    label(ax, 3.0, 5.35, "원하는 상태: 늘 1개", fs=10.5, color=INK)
    cell(ax, 0.6, 3.6, 2.0, 0.9, "파드", fs=11)
    label(ax, 3.3, 4.05, "끝", fs=11, color=INK)
    arrow(ax, (3.7, 4.05), (4.4, 4.05), ms=12)
    cell(ax, 4.45, 3.6, 1.35, 0.9, "다시\n시작", fs=10)
    arrow(ax, (5.1, 3.55), (1.6, 3.55), rad=-0.45, ms=12)
    # 오른쪽 Job
    label(ax, 9.0, 6.0, "Job", fs=12.5, bold=True, color=RED)
    label(ax, 9.0, 5.35, "원하는 상태: 성공 1번", fs=10.5, color=RED)
    cell(ax, 6.5, 3.6, 2.0, 0.9, "파드", fs=11)
    label(ax, 9.2, 4.05, "끝 0", fs=11, color=INK)
    arrow(ax, (9.75, 4.05), (10.4, 4.05), color=RED, ms=12)
    cell(ax, 10.45, 3.6, 1.35, 0.9, "완료", hot=True, fs=11)


# 그림 3: backoffLimit 2
def retry(ax):
    label(ax, 0.3, 6.15, "backoffLimit 2", fs=12, ha="left", bold=True)
    rows = [(4.5, ["✗", "✓"], "Job 완료", False), (2.2, ["✗", "✗", "✗"], "Job 실패", True)]
    for y, marks, end, hot in rows:
        x = 0.6
        for k, m in enumerate(marks):
            cell(ax, x, y, 1.8, 0.9, f"시도 {k + 1}  {m}", fs=10.5, hot=(hot and k == len(marks) - 1))
            if k < len(marks) - 1:
                arrow(ax, (x + 1.85, y + 0.45), (x + 2.35, y + 0.45), ms=11, lw=1.5)
            x += 2.4
        arrow(ax, (x - 0.55, y + 0.45), (8.3, y + 0.45), color=RED if hot else INK, ms=12, lw=1.6)
        if hot:
            box(ax, 8.4, y, 2.4, 0.9, fc=PINK, ec=RED)
            label(ax, 9.6, y + 0.45, end, fs=11.5, color=RED, bold=True)
        else:
            box(ax, 8.4, y, 2.4, 0.9, fc=LIGHT, ec=INK)
            label(ax, 9.6, y + 0.45, end, fs=11.5)


# 그림 4: completions 7, parallelism 3
def parallel(ax):
    label(ax, 0.3, 6.15, "completions 7 · parallelism 3", fs=12, ha="left", bold=True)
    waves = [["월", "화", "수"], ["목", "금", "토"], ["일"]]
    xs = [1.2, 3.8, 6.4]
    for c, (x, w) in enumerate(zip(xs, waves)):
        label(ax, x + 1.1, 5.35, f"차례 {c + 1}", fs=10.5, color=INK)
        for r in range(3):
            y = 4.2 - r * 1.05
            if r < len(w):
                cell(ax, x, y, 2.2, 0.85, w[r], fs=11.5)
            else:
                empty(ax, x, y, 2.2, 0.85)
    for r in range(3):
        label(ax, 0.95, 4.62 - r * 1.05, f"{r + 1}", fs=10, ha="right", color=INK)
    timeaxis(ax, 1.2, 8.9, 0.95)
    label(ax, 10.3, 3.6, "성공\n7/7", fs=13, color=RED, bold=True)


# 그림 5: schedule "0 2 * * *"
def schedule(ax):
    vals = ["0", "2", "*", "*", "*"]
    names = ["분", "시", "날짜", "달", "요일"]
    x0, w, g = 1.5, 1.6, 0.25
    for k, (v, n) in enumerate(zip(vals, names)):
        x = x0 + k * (w + g)
        if v == "*":
            cell(ax, x, 3.6, w, 1.2, "", fs=18)
            label(ax, x + w / 2, 3.9, "*", fs=30, color="#222")
        else:
            cell(ax, x, 3.6, w, 1.2, v, hot=k < 2, fs=18)
        label(ax, x + w / 2, 3.1, n, fs=11, color=RED if k < 2 else INK, bold=k < 2)
    label(ax, 6.0, 1.7, "날마다 2시 0분", fs=14, color=RED, bold=True)


# 그림 6: CronJob이 날마다 Job을 만듦
def cron(ax):
    box(ax, 0.3, 4.55, 2.3, 1.2, fc=LIGHT, ec=INK)
    label(ax, 1.45, 5.35, "CronJob", fs=11.5, bold=True)
    label(ax, 1.45, 4.85, "daily-report", fs=9.5, color=INK)
    days = ["월", "화", "수", "목"]
    rail = 5.15
    ax.plot([2.7, 3.3 + 3 * 2.15 + 0.9], [rail, rail], color=INK, lw=1.6)
    for k, d in enumerate(days):
        x = 3.3 + k * 2.15
        hot = k == len(days) - 1
        c = RED if hot else INK
        label(ax, x + 0.9, 6.25, f"{d} 2시", fs=11, bold=True, color=RED if hot else "#222")
        ax.plot([x + 0.9], [rail], marker="o", ms=6, color=c)
        arrow(ax, (x + 0.9, rail - 0.05), (x + 0.9, 4.45), color=c, ms=11, lw=1.4)
        cell(ax, x, 3.55, 1.8, 0.85, "Job", hot=hot, fs=11)
        arrow(ax, (x + 0.9, 3.5), (x + 0.9, 2.75), color=c, ms=11, lw=1.4)
        cell(ax, x, 1.85, 1.8, 0.85, "파드", hot=hot, fs=11)
    timeaxis(ax, 3.3, 11.4, 1.2)


# 그림 7: concurrencyPolicy
def overlap(ax):
    line_x = 5.6
    ax.plot([line_x, line_x], [0.6, 5.9], color=RED, lw=2.2, ls="--")
    label(ax, line_x, 6.2, "다음 시각", fs=10.5, color=RED, bold=True)
    rows = [("Allow", 4.6), ("Forbid", 2.95), ("Replace", 1.3)]
    for name, y in rows:
        label(ax, 0.3, y + 0.35, name, fs=11.5, ha="left", bold=True)
        if name == "Replace":
            cell(ax, 2.2, y + 0.4, line_x - 2.2, 0.55, "앞 Job", fs=10)
            cross(ax, line_x + 0.25, y + 0.67, r=0.18, lw=2.5)
            cell(ax, line_x + 0.05, y - 0.25, 3.0, 0.55, "새 Job", hot=True, fs=10)
        else:
            cell(ax, 2.2, y + 0.4, 5.6, 0.55, "앞 Job", fs=10)
            if name == "Allow":
                cell(ax, line_x + 0.05, y - 0.25, 3.0, 0.55, "새 Job", hot=True, fs=10)
                label(ax, 9.9, y + 0.15, "함께 돌기", fs=10.5, color=RED, bold=True, ha="left")
            else:
                empty(ax, line_x + 0.05, y - 0.25, 3.0, 0.55, ec=RED)
                cross(ax, line_x + 1.55, y + 0.02, r=0.18, lw=2.5)
                label(ax, 9.9, y + 0.15, "건너뜀", fs=10.5, color=RED, bold=True, ha="left")
        if name == "Replace":
            label(ax, 9.9, y + 0.15, "앞 Job 멈춤", fs=10.5, color=RED, bold=True, ha="left")


# 그림 8: 더하기와 덮어쓰기
def idem(ax):
    rows = [("더하기", 4.3, ["0", "20", "40"], False), ("덮어쓰기", 1.8, ["0", "20", "20"], True)]
    for name, y, vals, ok in rows:
        label(ax, 0.3, y + 0.45, name, fs=12, ha="left", bold=True)
        label(ax, 2.5, y + 1.25, "월요일 칸", fs=9.5, color=INK)
        xs = [2.0, 5.3, 8.6]
        for k, (x, v) in enumerate(zip(xs, vals)):
            hot = (k == 2 and not ok)
            cell(ax, x, y, 1.1, 0.9, v, hot=hot, fs=13)
            if k < 2:
                arrow(ax, (x + 1.2, y + 0.45), (xs[k + 1] - 0.1, y + 0.45), ms=12, lw=1.5)
                label(ax, (x + 1.2 + xs[k + 1] - 0.1) / 2, y + 0.8, f"{k + 1}번 실행", fs=9.5, color=INK)
        label(ax, 10.2, y + 0.45, "✓" if ok else "✗", fs=18, color=INK if ok else RED, bold=True)


if __name__ == "__main__":
    one(deploy, "k8s25-deploy.svg")
    one(job, "k8s25-job.svg")
    one(retry, "k8s25-retry.svg")
    one(parallel, "k8s25-parallel.svg")
    one(schedule, "k8s25-schedule.svg", size=(7.2, 3.2), lim=(12, 5.6))
    one(cron, "k8s25-cron.svg")
    one(overlap, "k8s25-overlap.svg")
    one(idem, "k8s25-idem.svg", size=(7.2, 3.4), lim=(12, 6.0))

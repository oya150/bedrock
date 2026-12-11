"""운영체제 8편 그림 만들기. 실행: python lab/fig_os08.py  → docs/os/img/08/*.svg

예시는 echo.py 가 연결 A, B, C(그림 3은 A~E)를 받는 장면이다. 이 편 안에서만 쓴다.
스레드는 "스레드 1" 라벨을 단 둥근 네모로 그린다. 그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
시간 막대의 길이는 기다림이 일보다 길다는 것만 보이려고 고른 길이다. 잰 값이 아니다.
화살표는 그림 3에서만 쓰고 "묻고 알려 주는 차례"를 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("08", "os")


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def wait_bar(ax, x, y, w, s="기다림", hot=True, h=0.55, fs=10):
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=1.6 if hot else 1.1))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else "#222")


def work_bar(ax, x, y, w, s="일", h=0.55, fs=10):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=1.4))
    label(ax, x + w / 2, y + h / 2, s, fs=fs)


def idle_bar(ax, x, y, w, h=0.55, fs=10):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=GREY, lw=1.2, ls="--"))
    label(ax, x + w / 2, y + h / 2, "놂", fs=fs, color=INK)


def time_axis(ax, x0, x1, y):
    arrow(ax, (x0, y), (x1, y), color=GREY, lw=1.2, ms=10)
    label(ax, x1 + 0.1, y, "시간", fs=9.5, color=INK, ha="left")


# ── 그림 1: 요청 하나를 처리하는 동안 대부분은 기다림 ─────────────────────
def wait(ax):
    X = 1.8
    segs = [("w", 3.4, "글 기다림"), ("k", 0.7, "일"), ("w", 3.4, "답 기다림"), ("k", 0.7, "일")]
    label(ax, 0.3, 2.07, "스레드", fs=11, ha="left", bold=True)
    label(ax, 0.3, 0.97, "코어", fs=11, ha="left", bold=True)
    x = X
    for kind, w, s in segs:
        if kind == "w":
            wait_bar(ax, x, 1.8, w, s)
            idle_bar(ax, x, 0.7, w)
        else:
            work_bar(ax, x, 1.8, w, s)
            work_bar(ax, x, 0.7, w, s)
        x += w + 0.05
    time_axis(ax, X, x + 0.2, 0.3)


# ── 그림 2: 스레드 하나면 차례로, 셋이면 기다림이 겹친다 ───────────────────
def threads(ax):
    W, K = 2.2, 0.4  # 기다림, 일 길이
    X = 2.4

    def block(name, y, x0, queue):
        label(ax, X - 0.3, y + 0.25, name, fs=10.5, ha="right")
        if queue > 0:
            ax.add_patch(Rectangle((x0 - queue, y), queue - 0.05, 0.5, fc="white", ec=GREY, lw=1.0, ls=":"))
            label(ax, x0 - queue / 2, y + 0.25, "차례", fs=9.5, color=GREY)
        wait_bar(ax, x0, y, W, h=0.5, fs=9.5)
        work_bar(ax, x0 + W + 0.03, y, K, h=0.5, fs=9.5)
        return x0 + W + 0.03 + K

    # 위: 스레드 1
    label(ax, 0.3, 6.0, "스레드 1", fs=11.5, ha="left", bold=True)
    end = X
    for k, (name, y) in enumerate([("A", 5.0), ("B", 4.35), ("C", 3.7)]):
        end = block(name, y, end, end - X)
    end += 0.12
    ax.plot([end, end], [3.55, 5.7], color=RED, lw=2.4)
    label(ax, end, 5.95, "끝", fs=11, color=RED, bold=True)
    # 아래: 스레드 3
    label(ax, 0.3, 2.65, "스레드 3", fs=11.5, ha="left", bold=True)
    for name, y in [("A", 1.65), ("B", 1.0), ("C", 0.35)]:
        e = block(name, y, X, 0)
    e += 0.12
    ax.plot([e, e], [0.2, 2.35], color=RED, lw=2.4)
    label(ax, e, 2.6, "끝", fs=11, color=RED, bold=True)


# ── 그림 3: 이벤트 루프는 묻고, 준비된 것만 처리하고, 다시 묻는다 ───────────
def loop(ax):
    names = "ABCDE"
    ready = "BD"
    for k, n in enumerate(names):
        y = 4.2 - k * 0.9
        cell(ax, 0.3, y, 1.4, 0.6, f"연결 {n}", hot=n in ready, fs=10.5)
        if n in ready:
            ax.plot([1.75, 3.35], [y + 0.3, 2.5], color=RED, lw=1.6)
    # 커널
    box(ax, 3.4, 1.5, 2.6, 2.2, fc=PAPER)
    label(ax, 4.7, 3.3, "커널", fs=11.5, bold=True)
    label(ax, 4.7, 2.55, "준비됨", fs=10.5, color=RED, bold=True)
    label(ax, 4.7, 2.0, "B, D", fs=12, color=RED, bold=True)
    # 스레드 1
    box(ax, 7.0, 0.3, 4.7, 4.5, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 9.35, 4.45, "스레드 1", fs=11.5, bold=True)
    cell(ax, 8.4, 3.2, 1.9, 0.65, "묻기", fs=11)
    cell(ax, 8.4, 2.0, 1.9, 0.65, "B 처리", hot=True, fs=11)
    cell(ax, 8.4, 0.8, 1.9, 0.65, "D 처리", hot=True, fs=11)
    arrow(ax, (8.3, 3.5), (6.1, 3.0), color=INK, lw=1.5, ms=12)
    arrow(ax, (6.1, 2.2), (8.3, 2.3), color=RED, lw=2.0, ms=13)
    arrow(ax, (9.35, 1.95), (9.35, 1.5), color=INK, lw=1.4, ms=11)
    ax.plot([10.4, 10.8, 10.8], [1.12, 1.12, 3.52], color=INK, lw=1.4)
    arrow(ax, (10.8, 3.52), (10.38, 3.52), color=INK, lw=1.4, ms=11)
    label(ax, 11.15, 2.3, "다시", fs=10, color=INK)


if __name__ == "__main__":
    make(wait, "os08-wait.svg", 0.0, 2.6)
    make(threads, "os08-threads.svg", 0.0, 6.3)
    make(loop, "os08-loop.svg", 0.0, 5.0)

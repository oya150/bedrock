"""쿠버네티스 1편 그림 만들기. 실행: python lab/fig_k8s01.py  → docs/kubernetes/img/01/*.svg

예시는 이 편 안에서만 쓴다. 컨테이너 web(nginx)과 db, 그림 1에서는 api도.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 쓰지 않는다. 그림 2의 빨간 선은 "같은 프로세스"를 잇는 선이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("01", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def band(ax, x, y, w, h, s, hot=False):
    """가로 띠(하드웨어, 커널)."""
    box(ax, x, y, w, h, fc=PINK if hot else LIGHT, ec=RED if hot else INK, lw=2.0 if hot else 1.4)
    label(ax, x + w / 2, y + h / 2, s, fs=11, color=RED if hot else "#222", bold=hot)


# ── 그림 1: 가상 머신은 커널이 셋, 컨테이너는 커널 하나 ─────────────────────
def kernel(ax):
    names = ["web", "db", "api"]
    # 왼쪽: 가상 머신
    label(ax, 3.4, 6.5, "가상 머신 셋", fs=12.5, bold=True)
    label(ax, 3.4, 5.95, "커널 3개", fs=11.5, color=RED, bold=True)
    band(ax, 0.2, 0.3, 6.4, 0.7, "하드웨어")
    for k, n in enumerate(names):
        x = 0.3 + k * 2.15
        box(ax, x, 1.3, 1.9, 4.1, fc=PAPER)
        box(ax, x + 0.2, 3.9, 1.5, 0.9, fc="white")
        label(ax, x + 0.95, 4.35, n, fs=11, family=MONO)
        label(ax, x + 0.95, 3.2, "운영체제", fs=9.5, color=INK)
        band(ax, x + 0.15, 1.55, 1.6, 0.8, "커널", hot=True)
    # 오른쪽: 컨테이너
    ox = 7.6
    label(ax, ox + 3.2, 6.5, "컨테이너 셋", fs=12.5, bold=True)
    label(ax, ox + 3.2, 5.95, "커널 1개", fs=11.5, color=RED, bold=True)
    band(ax, ox, 0.3, 6.4, 0.7, "하드웨어")
    band(ax, ox, 1.3, 6.4, 0.9, "커널", hot=True)
    for k, n in enumerate(names):
        x = ox + 0.15 + k * 2.1
        ax.add_patch(Rectangle((x, 2.6), 1.9, 2.8, fc="white", ec=INK, lw=1.3, ls="--"))
        box(ax, x + 0.2, 3.9, 1.5, 0.9, fc="white")
        label(ax, x + 0.95, 4.35, n, fs=11, family=MONO)


# ── 그림 2: 같은 nginx가 밖에서는 4312, 안에서는 1 ─────────────────────────
def pid(ax):
    rows = [("1", "systemd"), ("812", "sshd"), ("4312", "nginx"), ("4350", "nginx")]
    box(ax, 0.2, 0.2, 5.0, 4.6, fc=PAPER)
    label(ax, 2.7, 4.3, "이 컴퓨터에서 본 목록", fs=11.5, bold=True)
    for k, (p, c) in enumerate(rows):
        y = 3.4 - k * 0.8
        hot = k >= 2
        label(ax, 1.9, y, p, fs=11.5, ha="right", family=MONO, color=RED if hot else "#222")
        label(ax, 2.3, y, c, fs=11.5, ha="left", family=MONO, color=RED if hot else "#222")
    ax.add_patch(Rectangle((0.5, 0.45), 4.4, 1.5, fill=False, ec=RED, lw=1.6, ls="--"))
    label(ax, 4.75, 0.68, "web", fs=10.5, ha="right", color=RED, family=MONO)

    box(ax, 8.0, 1.2, 4.2, 2.6, fc=PINK, ec=RED, lw=2.0)
    label(ax, 10.1, 3.35, "web 안에서 본 목록", fs=11.5, bold=True, color=RED)
    for k, (p, c) in enumerate([("1", "nginx"), ("30", "nginx")]):
        y = 2.5 - k * 0.8
        label(ax, 9.7, y, p, fs=11.5, ha="right", family=MONO, color=RED)
        label(ax, 10.1, y, c, fs=11.5, ha="left", family=MONO, color=RED)
    # 같은 프로세스를 잇는 선
    ax.plot([3.6, 8.9], [1.8, 2.5], color=RED, lw=1.6)
    ax.plot([3.6, 8.9], [1.0, 1.7], color=RED, lw=1.6)


# ── 그림 3: 한도가 없으면 db가 다 차지하고, 있으면 256MiB 안에서 ─────────────
def cgroup(ax):
    W = 10.0
    x0 = 2.4

    def bar(y, parts, title):
        label(ax, 0.2, y + 0.4, title, fs=11.5, ha="left", bold=True)
        x = x0
        for name, w, hot in parts:
            if name is None:
                ax.add_patch(Rectangle((x, y), w, 0.8, fc="white", ec=GREY, lw=1.2, ls="--"))
            else:
                ax.add_patch(Rectangle((x, y), w, 0.8, fc=PINK if hot else PAPER, ec=RED if hot else INK,
                                       lw=2.0 if hot else 1.3))
                label(ax, x + w / 2, y + 0.4, name, fs=11, family=MONO, color=RED if hot else "#222")
            x += w
        ax.add_patch(Rectangle((x0, y), W, 0.8, fill=False, ec=INK, lw=1.6))

    bar(2.4, [("web", 2.0, False), ("db", 8.0, True)], "한도 없음")
    label(ax, x0 + W + 0.15, 2.8, "빈자리 0", fs=10.5, ha="left", color=RED)
    bar(0.6, [("web", 2.0, False), ("db", 3.6, False), (None, 4.4, False)], "한도 있음")
    lx = x0 + 2.0 + 3.6
    ax.plot([lx, lx], [0.4, 1.6], color=RED, lw=2.6)
    label(ax, lx, 1.85, "256MiB", fs=10.5, color=RED, bold=True)
    label(ax, x0 + W / 2, 3.65, "이 컴퓨터의 메모리", fs=10.5, color=INK)


if __name__ == "__main__":
    make(kernel, "k8s01-kernel.svg", 14.2, 7.0)
    make(pid, "k8s01-pid.svg", 12.4, 5.0)
    make(cgroup, "k8s01-cgroup.svg", 13.6, 4.0, y0=0.2)

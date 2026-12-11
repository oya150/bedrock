"""쿠버네티스 5편 그림 만들기. 실행: python lab/fig_k8s05.py  → docs/kubernetes/img/05/*.svg

예시는 이 편 안에서만 쓴다. 사용자가 올린 코드를 돌려 주는 파드 runner, 옆에 web·db.
그림 안 글씨는 낱말만 둔다. 강조색은 빨강 하나. 화살표는 켜는 차례가 이어지는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402

OUT = outdir("05", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    draw(ax)
    save(fig, OUT, name)


def unit(ax, x, y, w, h, name, hot=False, dim=False, mono=False, fs=11.5):
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else PAPER)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.5)
    label(ax, x + w / 2, y + h / 2, name, fs=fs, color=RED if hot else (GREY if dim else "#222"),
          bold=True, family=MONO if mono else None)


def crack(ax, x, y, s=0.3):
    ax.plot([x - s, x - s * 0.2, x + s * 0.1, x + s * 0.5, x + s],
            [y + 0.1, y - 0.1, y + 0.1, y - 0.1, y + 0.05], color=RED, lw=2.2)


# ── 그림 1: 커널 버그가 닿는 범위. 컨테이너는 노드 전체, VM은 그 VM 안 ─────
def reach(ax):
    # 왼쪽: 컨테이너
    label(ax, 3.1, 7.0, "컨테이너로 띄움", fs=12.5, bold=True)
    box(ax, 0.2, 0.3, 5.8, 6.2, fc="white", ec=GREY, lw=1.3)
    for i, n in enumerate(["runner", "web", "db"]):
        unit(ax, 0.5 + i * 1.85, 3.6, 1.6, 1.0, n, hot=True, mono=True, fs=10.5)
    box(ax, 0.5, 1.6, 5.2, 0.9, fc=PINK, ec=RED, lw=2.2)
    label(ax, 2.0, 2.05, "노드 커널", fs=11, color=RED, bold=True)
    crack(ax, 4.0, 2.05)
    # 오른쪽: VM
    label(ax, 10.1, 7.0, "VM으로 띄움", fs=12.5, bold=True)
    box(ax, 7.2, 0.3, 5.8, 6.2, fc="white", ec=GREY, lw=1.3)
    for i, n in enumerate(["runner", "web", "db"]):
        x = 7.45 + i * 1.85
        hot = i == 0
        box(ax, x, 3.0, 1.6, 3.1, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.2 if hot else 1.3)
        label(ax, x + 0.8, 5.75, "VM", fs=10, color=RED if hot else GREY, bold=True)
        unit(ax, x + 0.12, 4.4, 1.36, 0.85, n, hot=hot, mono=True, fs=10)
        unit(ax, x + 0.12, 3.2, 1.36, 0.85, "커널", hot=hot, fs=10)
        if hot:
            crack(ax, x + 0.8, 3.35, s=0.25)
    unit(ax, 7.45, 1.7, 5.3, 0.8, "하이퍼바이저", fs=11)
    unit(ax, 7.45, 0.6, 5.3, 0.8, "노드 커널", fs=11)


# ── 그림 2: 보통 VM과 microVM에 달린 장치 수 ───────────────────────────
def devices(ax):
    normal = ["화면", "키보드", "마우스", "USB", "소리", "디스크", "네트워크", "시계", "그 밖"]
    micro = ["디스크", "네트워크", "콘솔", "재시작 신호"]
    unit(ax, 0.3, 3.4, 2.4, 1.6, "보통 VM")
    for i, d in enumerate(normal):
        y = 7.6 - i * 0.85
        box(ax, 3.2, y, 2.2, 0.68, fc="white", ec=INK, lw=1.2, round_=False)
        label(ax, 4.3, y + 0.34, d, fs=10.5)
        ax.plot([2.7, 3.2], [4.2, y + 0.34], color=GREY, lw=0.9)
    unit(ax, 7.0, 3.4, 2.4, 1.6, "microVM", hot=True)
    for i, d in enumerate(micro):
        y = 5.6 - i * 0.85
        box(ax, 9.9, y, 2.6, 0.68, fc=PINK, ec=RED, lw=1.6, round_=False)
        label(ax, 11.2, y + 0.34, d, fs=10.5, color=RED, bold=True)
        ax.plot([9.4, 9.9], [4.2, y + 0.34], color=RED, lw=1.1)


# ── 그림 3: 켜는 차례. microVM은 앞 두 차례를 건너뛴다 ──────────────────
def boot(ax):
    xs = [0.2, 3.6, 7.0, 10.4]
    w = 2.9
    top = [("펌웨어", "장치 점검"), ("부트로더", "커널 찾기"), ("커널", "장치 여럿 준비"), ("runner", "시작")]
    label(ax, 0.2, 4.55, "보통 VM", fs=12, bold=True, ha="left")
    for x, (a, b) in zip(xs, top):
        box(ax, x, 2.9, w, 1.2, fc=PAPER, ec=INK, lw=1.5)
        label(ax, x + w / 2, 3.7, a, fs=11, bold=True, family=MONO if a == "runner" else None)
        label(ax, x + w / 2, 3.25, b, fs=10)
    for i in range(3):
        arrow(ax, (xs[i] + w + 0.05, 3.5), (xs[i + 1] - 0.05, 3.5), lw=1.6, ms=13)
    label(ax, 0.2, 2.15, "microVM", fs=12, color=RED, bold=True, ha="left")
    for x in xs[:2]:
        box(ax, x, 0.5, w, 1.2, fc="white", ec=GREY, lw=1.2)
        label(ax, x + w / 2, 1.1, "건너뜀", fs=10.5, color=GREY)
    for p in ax.patches[-2:]:
        p.set_linestyle("--")
    bot = [("커널 바로 올림", "장치 몇 개 준비"), ("runner", "시작")]
    for x, (a, b) in zip(xs[2:], bot):
        box(ax, x, 0.5, w, 1.2, fc=PINK, ec=RED, lw=2.0)
        label(ax, x + w / 2, 1.3, a, fs=11, color=RED, bold=True, family=MONO if a == "runner" else None)
        label(ax, x + w / 2, 0.85, b, fs=10, color=RED)
    arrow(ax, (xs[2] + w + 0.05, 1.1), (xs[3] - 0.05, 1.1), color=RED, lw=1.8, ms=13)


if __name__ == "__main__":
    make(reach, "k8s05-reach.svg", 13.2, 7.4)
    make(devices, "k8s05-devices.svg", 12.7, 8.4)
    make(boot, "k8s05-boot.svg", 13.5, 4.9)

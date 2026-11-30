"""운영체제 3편 그림 만들기. 실행: python lab/fig_os03.py  → docs/os/img/03/*.svg

예시는 갈래 공통인 빵집 서버 한 대다. 코어 2개, 프로세스 넷(101 주문 화면, 102 주문 처리,
103 주문 장부, 104 하루 정산). 하루 정산은 2편의 정산 예시 두 건(단팥빵 2개 4000원, 식빵 1개 4000원)을 더해 8000을 만든다.
코어 1의 순서는 1편 그림 8(101, 103, 104, 102)에 맞춘다. 보관함 카드는 레지스터에 있던 값(다음 명령어 자리, 중간 값)만 적는다.
줄 이름은 1·8편에 맞춰 "차례 줄", 디스크를 기다리는 곳은 8편에 맞춰 "잠든 곳"이라 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강으로 칠한다.
화살표는 한 편 내내 "옮겨 감"만 뜻한다. 시간 축은 화살표 대신 선과 "시간 →" 글자로 그린다. 시간표의 칸 길이는 실제 길이를 잰 것이 아니다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "os")
NAMES = {101: "주문 화면", 102: "주문 처리", 103: "주문 장부", 104: "하루 정산"}


def make(draw, name, xmax, ymax, y0=0, scale=0.6):
    """가로 0~xmax, 세로 y0~ymax 만 남겨 그린다. 빈 아래쪽이 남지 않게."""
    fig, ax = canvas(scale * xmax, scale * (ymax - y0), xmax, ymax)
    ax.set_ylim(y0, ymax)
    ax.add_patch(Rectangle((0, y0), xmax, ymax - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def proc(ax, x, y, pid, w=2.2, h=0.6, hot=False, dim=False, fs=11):
    cell(ax, x, y, w, h, f"{pid} {NAMES[pid]}", hot=hot, dim=dim, fs=fs)


def core(ax, x, y, name, pid=None, hot=False, w=2.8, h=1.3):
    box(ax, x, y, w, h, fc=PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
    label(ax, x + w / 2, y + h - 0.25, name, fs=10.5, color=RED if hot else INK, bold=hot)
    if pid:
        proc(ax, x + 0.3, y + 0.2, pid, w=w - 0.6, hot=hot)


# ── 1. 알람이 울릴 때마다 커널이 코어를 받아 다음 차례를 올림 ───────
def alarm(ax):
    x, y = 1.5, 1.2
    label(ax, 0.75, y + 0.33, "코어 1", fs=10.5, color=INK)
    for k, pid in enumerate([101, 103, 104, 102]):
        cell(ax, x, y, 1.9, 0.66, pid, fs=11)
        x += 1.9
        if k < 3:
            cell(ax, x, y, 0.75, 0.66, "커널", hot=True, fs=9.5)
            label(ax, x + 0.375, y + 1.25, "알람", fs=10, color=RED, bold=True)
            ax.plot([x + 0.375, x + 0.375], [y + 1.05, y + 0.72], color=RED, lw=1.8)
            x += 0.75
    ax.plot([1.5, x], [0.6, 0.6], color=INK, lw=1.2)
    label(ax, x + 0.15, 0.6, "시간 →", fs=10.5, color=INK, ha="left")


# ── 2. 조각을 다 쓴 프로세스는 줄 맨 끝으로 ──────────────────────────
def queue_stage(ax, queue, core_pid, dims=()):
    label(ax, 0.3, 4.75, "차례 줄", fs=11, ha="left", color=INK)
    for k, pid in enumerate(queue):
        proc(ax, 0.3 + k * 2.35, 3.6, pid, dim=pid in dims)
    core(ax, 8.3, 3.2, "코어 1", core_pid)


def queue1(ax):
    queue_stage(ax, [103, 104], None)
    ax.add_patch(Rectangle((5.0, 3.6), 2.2, 0.6, fc="white", ec=RED, lw=1.5, ls="--"))
    proc(ax, 8.6, 3.4, 101, w=2.2, hot=True)
    arrow(ax, (9.7, 3.3), (6.1, 3.5), color=RED, rad=-0.35, ms=16)
    label(ax, 9.7, 2.25, "조각 끝", fs=11, color=RED, bold=True)
    arrow(ax, (1.4, 3.55), (8.25, 3.4), color=GREY, rad=0.25, ms=14, lw=1.6)


# ── 3. 디스크를 기다리는 프로세스는 줄에서 빠짐 ─────────────────────
def queue2(ax):
    label(ax, 0.3, 4.75, "차례 줄", fs=11, ha="left", color=INK)
    proc(ax, 0.3, 3.6, 104)
    proc(ax, 2.65, 3.6, 101)
    core(ax, 8.3, 3.2, "코어 1")
    proc(ax, 8.6, 3.4, 103, dim=True)
    box(ax, 8.3, 0.3, 2.8, 1.3, fc=LIGHT, ec=RED, lw=2.0)
    label(ax, 9.7, 1.3, "잠든 곳", fs=10.5, color=RED, bold=True)
    proc(ax, 8.6, 0.45, 103, hot=True)
    arrow(ax, (9.7, 3.3), (9.7, 1.65), color=RED, ms=16)
    arrow(ax, (1.4, 3.55), (8.25, 3.4), color=GREY, rad=0.25, ms=14, lw=1.6)


# ── 4·5. 문맥 교환: 하던 자리를 적어 두고 다시 꺼냄 ───────────────────
def memo(ax, x, y, pid, nxt=None, val=None, hot=False, dim=False):
    w = 3.2
    box(ax, x, y, w, 1.55, fc=PINK if hot else ("white" if dim else NOTE),
        ec=RED if hot else (GREY if dim else INK), lw=2.0 if hot else 1.3)
    c = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + 1.25, f"{pid} {NAMES[pid]}", fs=10.5, color=c, bold=hot)
    if nxt is None:
        label(ax, x + w / 2, y + 0.55, "⋯", fs=12, color=c)
        return
    label(ax, x + 0.25, y + 0.75, "다음 명령어", fs=10, ha="left", color=c)
    label(ax, x + w - 0.25, y + 0.75, nxt, fs=11, ha="right", color=c, bold=hot)
    label(ax, x + 0.25, y + 0.32, "중간 값", fs=10, ha="left", color=c)
    label(ax, x + w - 0.25, y + 0.32, str(val), fs=11, ha="right", color=c, bold=hot)


def save_stage(ax):
    box(ax, 0.3, 0.6, 4.0, 3.5, fc=PAPER)
    label(ax, 2.3, 3.75, "코어 1", fs=11, color=INK, bold=True)
    box(ax, 7.4, 0.3, 4.3, 4.4, fc="white")
    label(ax, 9.55, 4.35, "커널 보관함", fs=11, color=INK, bold=True)


def save1(ax):
    save_stage(ax)
    ax.add_patch(Rectangle((0.7, 1.4), 3.2, 1.55, fill=False, ec=GREY, lw=1.2, ls="--"))
    memo(ax, 7.95, 2.3, 104, "3번 줄", 4000, hot=True)
    memo(ax, 7.95, 0.55, 102, dim=True)
    arrow(ax, (4.0, 2.4), (7.85, 3.0), color=RED, ms=16)


def save2(ax):
    save_stage(ax)
    memo(ax, 0.7, 1.4, 104, "3번 줄", 4000, hot=True)
    ax.add_patch(Rectangle((7.95, 2.3), 3.2, 1.55, fill=False, ec=GREY, lw=1.2, ls="--"))
    memo(ax, 7.95, 0.55, 102, dim=True)
    arrow(ax, (7.85, 3.0), (4.0, 2.4), color=RED, ms=16)


# ── 6. 바꾸는 틈: 짧은 조각과 긴 조각 ───────────────────────────────
def strip(ax, y, pids, w, gap):
    x = 2.3
    n = 0
    for k, pid in enumerate(pids):
        cell(ax, x, y, w, 0.66, pid, fs=10.5)
        x += w
        if k < len(pids) - 1:
            ax.add_patch(Rectangle((x, y), gap, 0.66, fc=RED, ec=RED, lw=1))
            x += gap
            n += 1
    return x, n


def cost(ax):
    label(ax, 0.3, 3.6, "짧은 조각", fs=10.5, ha="left", color=INK)
    end, n = strip(ax, 3.25, [101, 103] * 4, 0.92, 0.2)
    label(ax, end + 0.35, 3.58, f"바꾸기 {n}", fs=11, ha="left", color=RED, bold=True)
    label(ax, 0.3, 1.9, "긴 조각", fs=10.5, ha="left", color=INK)
    end2, n2 = strip(ax, 1.55, [101, 103], 4.28, 0.2)
    label(ax, end2 + 0.35, 1.88, f"바꾸기 {n2}", fs=11, ha="left", color=RED, bold=True)
    ax.plot([2.3, 6.58], [1.3, 1.3], color=INK, lw=1.2)
    ax.plot([2.3, 2.3], [1.2, 1.4], color=INK, lw=1.2)
    ax.plot([6.58, 6.58], [1.2, 1.4], color=INK, lw=1.2)
    label(ax, 4.5, 0.95, "103 기다림", fs=10.5, color=INK)
    ax.plot([2.3, 11.06], [0.45, 0.45], color=INK, lw=1.2)
    label(ax, 11.2, 0.45, "시간 →", fs=10.5, color=INK, ha="left")


if __name__ == "__main__":
    make(alarm, "os03-alarm.svg", 12.2, 3.0, y0=0.2)
    make(queue1, "os03-queue-1.svg", 11.4, 5.1, y0=1.8)
    make(queue2, "os03-queue-2.svg", 11.4, 5.1)
    make(save1, "os03-save-1.svg", 12, 5.0)
    make(save2, "os03-save-2.svg", 12, 5.0)
    make(cost, "os03-cost.svg", 12.6, 4.1)

"""운영체제 6편 그림 만들기. 실행: python lab/fig_os06.py  → docs/os/img/06/*.svg

예시는 빵집 서버 한 대(메모리 4GB)를 8덩이(한 덩이 0.5GB)로 그리고 디스크의 스왑 영역을 4덩이로 그린다.
처음: 주문 화면 2, 주문 처리 2, 주문 장부 2, 빈 덩이 2. 하루 정산이 덩이를 늘려 가다가 모자라면 스왑, 그래도 모자라면 OOM.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("06", "os")

CW, CH, GAP = 1.05, 0.7, 0.08  # 덩이 너비, 높이, 사이


def make(draw, name, w, xmax, y0, ymax):
    """가로 0~xmax, 세로 y0~ymax 만 남겨 그린다. 빈 아래쪽이 남지 않게."""
    fig, ax = canvas(w, w * (ymax - y0) / xmax, xmax, ymax)
    ax.set_ylim(y0, ymax)
    draw(ax)
    save(fig, OUT, name)


def cx(x0, k):
    """덩이 줄에서 k번째 덩이의 왼쪽 x."""
    return x0 + k * (CW + GAP)


def empty(ax, x, y, s="빈 덩이", red=False):
    ax.add_patch(Rectangle((x, y), CW, CH, fc="white", ec=RED if red else GREY, lw=1.6 if red else 1.0, ls="--"))
    label(ax, x + CW / 2, y + CH / 2, s, fs=10.5 if len(s) <= 2 else 9, color=RED if red else GREY, bold=red)


def row(ax, x0, y, items, hot=(), dim=()):
    """items: 덩이 이름 목록. None은 빈 덩이."""
    for k, s in enumerate(items):
        if s is None:
            empty(ax, cx(x0, k), y)
        else:
            cell(ax, cx(x0, k), y, CW, CH, s, hot=k in hot, dim=k in dim, fs=11)


def tag(ax, x, y, s, color=INK, bold=False, fs=11):
    label(ax, x, y, s, fs=fs, ha="left", color=color, bold=bold)


MX = 2.2  # 메모리 줄 시작 x


# ── 그림 1: 정산을 켜기 전과 뒤 ─────────────────────────────────────
def full(ax):
    tag(ax, 0.2, 3.45, "켜기 전", bold=True)
    row(ax, MX, 3.1, ["화면", "화면", "처리", "처리", "장부", "장부", None, None])
    tag(ax, cx(MX, 8) + 0.1, 3.45, "빈 덩이 2")
    tag(ax, 0.2, 1.65, "켠 뒤", bold=True)
    row(ax, MX, 1.3, ["화면", "화면", "처리", "처리", "장부", "장부", "정산", "정산"], hot=(6, 7))
    tag(ax, cx(MX, 8) + 0.1, 1.65, "빈 덩이 0", color=RED, bold=True)
    label(ax, cx(MX, 4) - GAP / 2, 4.3, "메모리 4GB = 8덩이", fs=11.5, color=INK)


# ── 그림 2: 정산이 덩이를 더 달라고 해요 ───────────────────────────────
def want(ax):
    label(ax, cx(MX, 4) - GAP / 2, 3.0, "메모리", fs=11.5, color=INK, bold=True)
    row(ax, MX, 2.0, ["화면", "화면", "처리", "처리", "장부", "장부", "정산", "정산"])
    for k in range(2):
        empty(ax, cx(MX, 8) + 0.35 + k * (CW + GAP), 2.0, "정산", red=True)
    label(ax, cx(MX, 8) + 0.35 + CW + GAP / 2, 3.0, "2덩이 더 ?", fs=12, color=RED, bold=True)
    ax.plot([cx(MX, 8) + 0.17] * 2, [1.75, 2.95], color=INK, lw=2)


# ── 그림 3: 덜 쓰는 덩이를 디스크로 내보내요 ───────────────────────────
SX = MX + 2 * (CW + GAP)  # 스왑 줄 시작 x


def swapout(ax):
    tag(ax, 0.2, 3.85, "메모리", bold=True)
    row(ax, MX, 3.5, ["화면", "정산", "처리", "처리", "장부", "정산", "정산", "정산"], hot=(1, 5))
    tag(ax, 0.2, 1.05, "디스크", bold=True)
    tag(ax, 0.2, 0.6, "스왑 영역", color=INK, fs=10.5)
    row(ax, SX, 0.7, ["화면", "장부", None, None], hot=(0, 1))
    arrow(ax, (cx(MX, 1) + CW / 2, 3.42), (cx(SX, 0) + CW / 2, 1.5), color=RED, ms=14)
    arrow(ax, (cx(MX, 5) + CW / 2, 3.42), (cx(SX, 1) + CW / 2, 1.5), color=RED, ms=14)
    label(ax, cx(MX, 5) + 0.3, 2.3, "내보냄", fs=11, ha="left", color=RED, bold=True)


# ── 그림 4: 내보낸 덩이를 다시 데려오려면 다른 덩이를 내보내요 ───────────
def swapin(ax):
    tag(ax, 0.2, 3.85, "메모리", bold=True)
    row(ax, MX, 3.5, ["화면", "화면", "처리", "처리", "장부", "정산", "정산", "정산"], hot=(1,))
    tag(ax, 0.2, 1.05, "디스크", bold=True)
    tag(ax, 0.2, 0.6, "스왑 영역", color=INK, fs=10.5)
    row(ax, SX, 0.7, ["정산", "장부", None, None])
    arrow(ax, (cx(SX, 0) + CW * 0.25, 1.5), (cx(MX, 1) + CW * 0.25, 3.42), color=RED, ms=14)
    arrow(ax, (cx(MX, 1) + CW * 0.75, 3.42), (cx(SX, 0) + CW * 0.75, 1.5), color=INK, ms=13, lw=1.6)
    label(ax, cx(MX, 0) - 0.1, 2.45, "다시 올림", fs=11, ha="left", color=RED, bold=True)
    label(ax, cx(SX, 0) + CW + 0.3, 2.45, "내보냄", fs=11, ha="left", color=INK)


# ── 그림 5: 메모리에서 읽기와 디스크에서 읽기 ─────────────────────────
def speed(ax):
    tag(ax, 0.2, 2.6, "메모리", bold=True)
    ax.add_patch(Rectangle((2.2, 2.35), 0.12, 0.5, fc=GREY, ec=INK, lw=1.0))
    tag(ax, 2.5, 2.6, "아주 짧음", color=INK, fs=10.5)
    tag(ax, 0.2, 1.3, "디스크", bold=True)
    ax.add_patch(Rectangle((2.2, 1.05), 8.6, 0.5, fc="#fbe3dc", ec=RED, lw=1.8))
    label(ax, 11.25, 1.3, "…", fs=16, color=RED, bold=True)
    tag(ax, 2.2, 0.55, "수백 배 넘게 김", color=RED, bold=True)
    label(ax, 6.0, 3.45, "한 페이지 읽는 데 드는 시간", fs=11, color=INK)


# ── 그림 6: 평소와 스래싱, 주문 처리가 시간을 어디에 쓰나 ─────────────
def thrash(ax):
    T0, TW = 2.2, 9.0
    label(ax, T0 + TW / 2, 3.7, "시간 →", fs=10.5, color=INK)

    def strip(y, parts):
        x = T0
        for w, kind in parts:
            hot = kind == "기다림"
            ax.add_patch(Rectangle((x, y), w, 0.65, fc="#fbe3dc" if hot else "#fffdf5",
                                   ec=RED if hot else INK, lw=1.8 if hot else 1.2))
            if w > 0.35:
                label(ax, x + w / 2, y + 0.33, kind, fs=10.5 if w > 0.9 else 9, color=RED if hot else "#222", bold=hot)
            x += w

    tag(ax, 0.2, 2.95, "평소", bold=True)
    strip(2.62, [(2.8, "일"), (0.3, "기다림"), (2.6, "일"), (0.3, "기다림"), (3.0, "일")])
    tag(ax, 0.2, 1.45, "스래싱", color=RED, bold=True)
    strip(1.12, [(0.4, "일"), (2.6, "기다림"), (0.4, "일"), (2.8, "기다림"), (0.4, "일"), (2.4, "기다림")])


# ── 그림 7: 메모리도 스왑 영역도 꽉 찼어요 ───────────────────────────
def oomfull(ax):
    tag(ax, 0.2, 3.85, "메모리", bold=True)
    row(ax, MX, 3.5, ["화면", "화면", "처리", "처리", "장부", "정산", "정산", "정산"])
    tag(ax, 0.2, 1.05, "디스크", bold=True)
    tag(ax, 0.2, 0.6, "스왑 영역", color=INK, fs=10.5)
    row(ax, SX, 0.7, ["장부", "정산", "정산", "정산"])
    ex = cx(MX, 8) + 0.35
    empty(ax, ex, 2.1, "정산", red=True)
    label(ax, ex + CW / 2, 3.15, "1덩이 더", fs=11.5, color=RED, bold=True)
    label(ax, ex + CW / 2, 1.55, "✗", fs=20, color=RED, bold=True)


# ── 그림 8: OOM 킬러가 가장 많이 쓰는 프로세스를 골라요 ──────────────
PROCS = [("101", "주문 화면", 2), ("102", "주문 처리", 2), ("103", "주문 장부", 2), ("104", "하루 정산", 6)]


def pick(ax):
    label(ax, 0.75, 4.65, "PID", fs=10.5, color=INK)
    label(ax, 2.35, 4.65, "이름", fs=10.5, color=INK)
    label(ax, 6.4, 4.65, "쓰는 덩이 (메모리 + 스왑)", fs=10.5, color=INK)
    ax.plot([0.2, 11.6], [4.35, 4.35], color=INK, lw=1.0)
    for r, (pid, name, n) in enumerate(PROCS):
        y = 3.6 - r * 0.85
        hot = n == 6
        c = RED if hot else "#222"
        label(ax, 0.75, y + 0.3, pid, fs=11, color=c, bold=hot)
        label(ax, 2.35, y + 0.3, name, fs=11, color=c, bold=hot)
        for k in range(n):
            cell(ax, 3.6 + k * 0.7, y, 0.62, 0.6, "", hot=hot)
        label(ax, 3.6 + n * 0.7 + 0.15, y + 0.3, str(n), fs=11.5, ha="left", color=c, bold=hot)
        if hot:
            label(ax, 9.6, y + 0.3, "✗", fs=20, color=RED, bold=True)


# ── 그림 9: 1년 치를 한꺼번에 올릴 때와 한 줄씩 읽을 때 ───────────────
def chunk(ax):
    tag(ax, 0.2, 2.75, "한꺼번에", bold=True)
    for k in range(6):
        cell(ax, 2.4 + k * 0.7, 2.45, 0.62, 0.6, "", hot=True)
    tag(ax, 2.4 + 6 * 0.7 + 0.15, 2.75, "6", color=RED, bold=True)
    tag(ax, 0.2, 1.35, "한 줄씩", bold=True)
    cell(ax, 2.4, 1.05, 0.62, 0.6, "")
    tag(ax, 2.4 + 0.7 + 0.15, 1.35, "1보다 적음")
    label(ax, 5.0, 3.6, "하루 정산이 쓰는 덩이", fs=11, color=INK)


if __name__ == "__main__":
    make(full, "os06-full.svg", 7.6, 12.2, 0.9, 4.7)
    make(want, "os06-want.svg", 8.8, 14.0, 1.5, 3.4)
    make(swapout, "os06-swapout.svg", 7.6, 12.2, 0.3, 4.3)
    make(swapin, "os06-swapin.svg", 7.6, 12.2, 0.3, 4.3)
    make(speed, "os06-speed.svg", 7.4, 12.0, 0.2, 3.8)
    make(thrash, "os06-thrash.svg", 7.4, 12.0, 0.8, 4.0)
    make(oomfull, "os06-oomfull.svg", 8.2, 13.0, 0.3, 4.3)
    make(pick, "os06-pick.svg", 7.4, 12.0, 0.8, 5.0)
    make(chunk, "os06-chunk.svg", 6.6, 10.0, 0.8, 4.0)

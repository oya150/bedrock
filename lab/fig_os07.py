"""운영체제 7편 그림 만들기. 실행: python lab/fig_os07.py  → docs/os/img/07/*.svg

예시는 주문 장부(103)가 orders.txt 에 일곱째 주문 `단팥빵 2개`를 적는 장면을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 글(주문 한 줄)이 옮겨 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("07", "os")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대. 빈 아래쪽이 남지 않게 y0 위만 남긴다."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def blank(ax, x, y, w, h, s="", color=RED):
    """비어 있는 자리(점선)."""
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=color, lw=1.6, ls="--"))
    if s:
        label(ax, x + w / 2, y + h / 2, s, fs=12, color=color, bold=True)


def cross(ax, x, y, r=0.3, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


# ── 그림 1: 정전 전과 다시 켠 뒤의 장부 파일 ─────────────────────────
# orders.txt 한 줄 꼴은 "단팥빵 2개". 주문 번호는 줄에 적지 않는다(갈래 약속 1).
LINES = ["식빵 1개", "단팥빵 3개", "단팥빵 1개", "식빵 2개", "단팥빵 4개", "식빵 1개", "단팥빵 2개"]
NEW = "단팥빵 2개"     # 일곱째 주문
NEXT = "식빵 1개"      # 여덟째 주문


def ledger(ax, x, top, n, hot=None, missing=None, w=2.6, h=0.5):
    """orders.txt 한 장. 첫째부터 n째 주문 줄을 위에서 아래로."""
    rows = n + (1 if missing else 0)
    box(ax, x - 0.15, top - rows * h - 0.2, w + 0.3, rows * h + 0.75, fc="white", round_=False)
    label(ax, x + w / 2, top + 0.27, "orders.txt", fs=10.5, color=INK)
    for k in range(1, n + 1):
        cell(ax, x, top - k * h - 0.05, w, h - 0.08, LINES[k - 1], hot=k == hot, fs=10.5)
    if missing:
        blank(ax, x, top - (n + 1) * h - 0.05, w, h - 0.08, "?")


def lost(ax):
    label(ax, 2.0, 5.8, "정전 전", fs=12, bold=True)
    ledger(ax, 0.7, 4.9, 7, hot=7)
    label(ax, 6.0, 3.0, "정전", fs=13, color=RED, bold=True)
    label(ax, 10.0, 5.8, "다시 켠 뒤", fs=12, bold=True)
    ledger(ax, 8.7, 4.9, 6, missing=True)


# ── 그림 2: 프로그램 · 커널(페이지 캐시) · 디스크 세 층 ───────────────
def layers(ax):
    label(ax, 0.3, 7.15, "프로그램", fs=11, ha="left", color=INK)
    cell(ax, 3.2, 6.65, 3.2, 0.8, "주문 장부 103", fs=12)
    box(ax, 0.3, 2.9, 11.4, 3.3, fc=PAPER)
    label(ax, 0.6, 5.85, "커널", fs=11, ha="left", color=INK, bold=True)
    box(ax, 2.3, 3.2, 5.2, 2.2, fc="white")
    label(ax, 2.55, 5.05, "메모리 · 페이지 캐시", fs=10.5, ha="left", color=INK)
    cell(ax, 3.4, 3.55, 3.0, 0.75, NEW, hot=True, fs=12)
    label(ax, 0.3, 2.15, "디스크", fs=11, ha="left", color=INK, bold=True)
    cell(ax, 2.3, 0.5, 4.0, 0.7, "orders.txt 여섯 줄", fs=11)
    blank(ax, 6.5, 0.5, 2.2, 0.7, color=GREY)
    arrow(ax, (4.8, 6.6), (4.8, 4.38), color=RED, ms=16, lw=2.4)
    ax.add_patch(FancyArrowPatch((7.7, 3.9), (8.3, 1.3), arrowstyle="-|>", mutation_scale=13, color=GREY,
                                 lw=1.6, ls="--"))
    label(ax, 8.4, 2.4, "나중에", fs=11, ha="left", color=INK)


# ── 그림 3: 모아 뒀다가 몇 초 지나서 함께 써요 ───────────────────────
def panel(ax, x, title, cache, cache_hot, disk_new, down):
    """cache·disk_new 는 주문 줄 글. 디스크는 여섯 줄 아래에 새 줄을 붙인다."""
    label(ax, x + 1.6, 7.3, title, fs=11.5, bold=True)
    label(ax, x + 1.6, 6.65, "페이지 캐시", fs=10, color=INK)
    box(ax, x, 4.6, 3.2, 1.75, fc=PAPER)
    for k, s in enumerate(cache):
        cell(ax, x + 0.3, 5.6 - k * 0.8, 2.6, 0.65, s, hot=s in cache_hot, fs=10.5)
    label(ax, x, 3.85, "디스크", fs=10, ha="left", color=INK)
    cell(ax, x + 0.3, 2.95, 2.6, 0.65, "여섯 줄", fs=10.5)
    for k, s in enumerate(disk_new):
        cell(ax, x + 0.3, 2.15 - k * 0.8, 2.6, 0.65, s, hot=True, fs=10.5)
    if down:
        arrow(ax, (x + 3.35, 5.2), (x + 3.35, 1.9), color=RED, ms=15, lw=2.2)


def later(ax):
    panel(ax, 0.3, "일곱째 주문", [NEW], {NEW}, [], False)
    panel(ax, 4.4, "여덟째 주문", [NEW, NEXT], {NEXT}, [], False)
    panel(ax, 8.5, "조금 지남", [NEW, NEXT], set(), [NEW, NEXT], True)
    for x in (3.95, 8.05):
        ax.plot([x, x], [1.2, 7.6], color=GREY, lw=1, ls=":")


# ── 그림 4: 프로그램만 멈춤 vs 전원 꺼짐 ────────────────────────────
def crash_side(ax, x, title, power_off):
    label(ax, x + 2.6, 7.3, title, fs=12, bold=True)
    dimmed = power_off
    cell(ax, x + 0.9, 5.9, 3.4, 0.75, "주문 장부 103", dim=True, fs=11)
    if not power_off:
        cross(ax, x + 4.75, 6.27, r=0.28, color=INK, lw=2.4)
    box(ax, x, 3.0, 5.2, 2.4, fc=LIGHT if dimmed else PAPER, ec=GREY if dimmed else INK)
    label(ax, x + 0.3, 5.05, "커널 · 페이지 캐시", fs=10, ha="left", color=GREY if dimmed else INK)
    cell(ax, x + 1.3, 3.4, 2.6, 0.75, NEW, hot=power_off, fs=11)
    label(ax, x + 0.3, 2.3, "디스크", fs=10, ha="left", color=INK)
    cell(ax, x + 0.2, 0.9, 1.9, 0.8, "여섯 줄", fs=11)
    if power_off:
        cross(ax, x + 4.4, 3.77, r=0.35)
        blank(ax, x + 2.3, 0.9, 2.6, 0.8, color=GREY)
    else:
        cell(ax, x + 2.3, 0.9, 2.6, 0.8, NEW, fs=11)
        arrow(ax, (x + 3.6, 3.3), (x + 3.6, 1.8), color=INK, ms=14, lw=2)


def crash(ax):
    crash_side(ax, 0.3, "프로그램만 멈춤", False)
    crash_side(ax, 6.5, "전원 꺼짐", True)
    ax.plot([6.0, 6.0], [0.6, 7.6], color=GREY, lw=1, ls=":")


# ── 그림 5: 파이썬 안 → 페이지 캐시 → 디스크 ─────────────────────────
def path(ax):
    names = [("파이썬 안", False), ("페이지 캐시", False), ("디스크", True)]
    for k, (s, hot) in enumerate(names):
        x = 0.3 + k * 4.2
        box(ax, x, 1.2, 3.0, 1.8, fc="#fbe3dc" if hot else NOTE, ec=RED if hot else INK, lw=2.2 if hot else 1.8)
        label(ax, x + 1.5, 2.1, s, fs=12.5, color=RED if hot else "#222", bold=hot)
    label(ax, 4.8, 0.65, "(메모리)", fs=10, color=INK)
    arrow(ax, (3.4, 2.1), (4.4, 2.1), color=GREY, ms=16, lw=2)
    label(ax, 3.9, 3.45, "flush", fs=12, color=INK)
    arrow(ax, (7.6, 2.1), (8.6, 2.1), color=RED, ms=18, lw=2.6)
    label(ax, 8.1, 3.45, "fsync", fs=12, color=RED, bold=True)


# ── 그림 6: 답 먼저 vs fsync 먼저 ──────────────────────────────────
def timeline(ax, y, title, steps, result, bad):
    label(ax, 0.3, y + 1.05, title, fs=11.5, ha="left", bold=True)
    x = 0.3
    for s, kind in steps:
        w = 2.2
        if kind == "cut":
            cell(ax, x, y, w, 0.75, s, hot=True, fs=11)
        else:
            cell(ax, x, y, w, 0.75, s, dim=kind == "dim", fs=11)
        x += w + 0.25
    cell(ax, x + 0.35, y, 2.8, 0.75, result, hot=bad, fs=11)


def order(ax):
    timeline(ax, 3.2, "답 먼저", [("쓰기", ""), ("접수됐어요", ""), ("정전", "cut"), ("fsync", "dim")],
             "장부에 없음", True)
    timeline(ax, 0.6, "fsync 먼저", [("쓰기", ""), ("fsync", ""), ("정전", "cut"), ("접수됐어요", "dim")],
             "장부에 있음", False)


# ── 그림 7: fsync 횟수 막대 ────────────────────────────────────────
def group(ax):
    label(ax, 0.3, 4.3, "주문 6개", fs=11.5, ha="left", bold=True)
    label(ax, 0.3, 3.0, "주문마다", fs=11, ha="left")
    for k in range(6):
        cell(ax, 3.0 + k * 1.05, 2.65, 0.95, 0.7, "fsync", hot=True, fs=9.5)
    label(ax, 3.0 + 6 * 1.05 + 0.3, 3.0, "6", fs=14, ha="left", color=RED, bold=True)
    label(ax, 0.3, 1.4, "3개씩 모아", fs=11, ha="left")
    for k in range(2):
        cell(ax, 3.0 + k * 1.05, 1.05, 0.95, 0.7, "fsync", fs=9.5)
    label(ax, 3.0 + 2 * 1.05 + 0.3, 1.4, "2", fs=14, ha="left", bold=True)


# ── 그림 8: 어느 파일에 fsync 를 부를까 ─────────────────────────────
ROWS = [("주문 장부 103", "orders.txt", "되찾을 수 없음", "주문마다"),
        ("하루 정산 104", "매출 기록", "장부로 다시 더함", "다 쓰고 한 번"),
        ("주문 화면 101", "접속 기록", "몇 줄 없어도 됨", "안 부름")]
COLS = [(0.3, 2.6), (2.95, 2.2), (5.2, 3.2), (8.45, 2.6)]


def which(ax):
    for (x, w), s in zip(COLS, ["프로그램", "파일", "잃었을 때", "fsync"]):
        cell(ax, x, 3.3, w, 0.7, s, fc=LIGHT, fs=11)
    for r, row in enumerate(ROWS):
        y = 2.5 - r * 0.85
        for (x, w), s in zip(COLS, row):
            cell(ax, x, y, w, 0.75, s, hot=r == 0, fs=10.5)


if __name__ == "__main__":
    make(lost, "os07-lost.svg", 12, 6.1, 0.9)
    make(layers, "os07-cache.svg", 12, 7.7)
    make(later, "os07-later.svg", 12, 7.8, 1.0)
    make(crash, "os07-crash.svg", 12, 7.8)
    make(path, "os07-path.svg", 12, 4.0, 0.3)
    make(order, "os07-order.svg", 13.6, 4.6, 0.3)
    make(group, "os07-group.svg", 12, 4.7, 0.7)
    make(which, "os07-which.svg", 11.3, 4.2, 0.6)

"""운영체제 1편 그림 만들기. 실행: python lab/fig_os01.py  → docs/os/img/01/*.svg

예시는 동네 빵집 서버 한 대(코어 2개, 메모리 4GB)와 프로세스 101~104(+실수로 띄운 105)를 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 "옮겨 간다"는 뜻 하나로만 쓴다(파일이 메모리로 올라가는 것, 막힌 손길).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

OUT = outdir("01", "os")

PROCS = [(101, "주문 화면"), (102, "주문 처리"), (103, "주문 장부"), (104, "하루 정산")]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def file_icon(ax, x, y, name, hot=False, w=1.5, h=1.7):
    """귀퉁이가 접힌 종이 한 장 = 파일. 이름은 아래에 쓴다."""
    fc, ec = (PINK, RED) if hot else (NOTE, INK)
    f = 0.35
    ax.add_patch(Polygon([(x, y), (x + w, y), (x + w, y + h - f), (x + w - f, y + h), (x, y + h)],
                         closed=True, fc=fc, ec=ec, lw=2.0 if hot else 1.3))
    ax.add_patch(Polygon([(x + w - f, y + h), (x + w - f, y + h - f), (x + w, y + h - f)],
                         closed=True, fc="white", ec=ec, lw=1.2))
    for k in range(3):
        yy = y + h - 0.6 - k * 0.3
        ax.plot([x + 0.25, x + w - 0.3], [yy, yy], color=RED if hot else GREY, lw=1.2)
    label(ax, x + w / 2, y - 0.3, name, fs=11, color=RED if hot else "#222", bold=hot)


def disk(ax, x, y, w, h, title="저장 장치 (디스크)"):
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + 0.2, y + h - 0.35, title, fs=11.5, ha="left", bold=True)


def memory(ax, x, y, w, h, title="메모리"):
    box(ax, x, y, w, h, fc="white", ec=INK, lw=1.6)
    label(ax, x + 0.2, y + h - 0.35, title, fs=11.5, ha="left", bold=True)


def proc_area(ax, x, y, pid, name, read, hot=True, w=3.2):
    """메모리 안 프로세스 한 자리: 머리 줄(번호·이름) + 코드 칸 + 지금 값 칸."""
    ec = RED if hot else INK
    ax.add_patch(Rectangle((x, y), w, 1.9, fc=PINK if hot else NOTE, ec=ec, lw=2.0 if hot else 1.2))
    label(ax, x + 0.15, y + 1.6, f"{pid}  {name}", fs=11.5, ha="left", color=RED if hot else "#222", bold=hot)
    cell(ax, x + 0.15, y + 0.75, w - 0.3, 0.5, "코드", fs=10.5, fc="white")
    cell(ax, x + 0.15, y + 0.15, w - 0.3, 0.5, f"읽은 주문 {read}", fs=10.5, fc="white")


# ── 그림 1: 디스크에 놓인 프로그램 파일 넷, 하루 정산 파일 속 ─────────────
def files(ax):
    disk(ax, 0.3, 0.1, 5.6, 5.6)
    for k, (_, name) in enumerate(PROCS):
        x = 0.8 + (k % 2) * 2.6
        y = 3.0 - (k // 2) * 2.3
        file_icon(ax, x, y, name, hot=name == "하루 정산")
    # 확대: 하루 정산 파일 → 오른쪽 종이
    nx, ny, nw, nh = 7.0, 0.6, 4.7, 4.6
    ax.plot([3.4 + 1.5, nx], [0.7 + 1.7, ny + nh], color=GREY, lw=1.0)
    ax.plot([3.4 + 1.5, nx], [0.7, ny], color=GREY, lw=1.0)
    box(ax, nx, ny, nw, nh, fc=NOTE, ec=RED, lw=1.8, round_=False)
    label(ax, nx + nw / 2, ny + nh - 0.4, "하루 정산 파일 속", fs=11.5, color=RED, bold=True)
    steps = ["주문 하나 읽기", "합계에 더하기", "끝까지 되풀이", "매출 적기"]
    for k, s in enumerate(steps):
        y = ny + nh - 1.35 - k * 0.85
        label(ax, nx + 0.45, y + 0.28, str(k + 1), fs=10.5, color=INK)
        cell(ax, nx + 0.75, y, nw - 1.1, 0.56, s, fs=11, fc="white")


# ── 그림 2: 실행하면 파일이 메모리로 올라와요 ──────────────────────────
def load(ax):
    disk(ax, 0.3, 0.4, 3.4, 5.0)
    file_icon(ax, 1.25, 2.1, "하루 정산", hot=True)
    memory(ax, 5.6, 0.4, 6.1, 5.0)
    for k, (pid, name) in enumerate(PROCS[:3]):
        cell(ax, 9.2, 3.95 - k * 0.6, 2.3, 0.5, f"{pid}  {name}", dim=True, fs=10.5)
    proc_area(ax, 5.9, 2.6, 104, "하루 정산", 0, w=3.1)
    arrow(ax, (3.0, 3.0), (5.8, 3.5), color=RED, ms=16, lw=2.2, rad=-0.12)
    label(ax, 4.4, 3.75, "실행", fs=12, color=RED, bold=True)


# ── 그림 3: 같은 파일을 두 번 실행하면 프로세스가 둘 ──────────────────
def twice(ax):
    disk(ax, 0.3, 0.4, 3.4, 5.0)
    file_icon(ax, 1.25, 2.1, "하루 정산", hot=True)
    memory(ax, 5.6, 0.4, 6.1, 5.0)
    proc_area(ax, 7.4, 2.75, 104, "하루 정산", 2, hot=False, w=3.8)
    proc_area(ax, 7.4, 0.65, 105, "하루 정산", 0, hot=True, w=3.8)
    arrow(ax, (3.0, 3.4), (7.3, 3.7), color=INK, ms=15, lw=1.8, rad=-0.08)
    arrow(ax, (3.0, 2.6), (7.3, 1.6), color=RED, ms=16, lw=2.2, rad=0.08)
    label(ax, 4.9, 4.0, "실행 1", fs=11, color=INK)
    label(ax, 4.9, 1.55, "실행 2", fs=11.5, color=RED, bold=True)


# ── 그림 4: 운영체제가 적어 둔 프로세스 목록 ────────────────────────────
def plist(ax):
    x, w1, w2, h = 2.5, 1.6, 3.6, 0.6
    label(ax, x + (w1 + w2) / 2, 4.55, "프로세스 목록", fs=12, bold=True)
    cell(ax, x, 3.75, w1, h, "PID", fs=11.5, fc=LIGHT)
    cell(ax, x + w1, 3.75, w2, h, "실행 줄", fs=11.5, fc=LIGHT)
    rows = PROCS[:3] + [(104, "python3 settle.py"), (105, "python3 settle.py")]
    for k, (pid, name) in enumerate(rows):
        y = 3.15 - k * h
        hot = pid == 105
        cell(ax, x, y, w1, h, pid, hot=hot, fs=11.5)
        cell(ax, x + w1, y, w2, h, name, hot=hot, fs=11.5)


# ── 그림 5·6: 메모리 4GB를 자리로 나눈 띠 ──────────────────────────────
SEGS = [("운영체제", 1.5), ("101", 1.3), ("102", 1.3), ("103", 1.3), ("104", 1.3), ("105", 1.3), ("빈 자리", 2.3)]
NAMES = {"101": "주문 화면", "102": "주문 처리", "103": "주문 장부", "104": "하루 정산", "105": "하루 정산"}


def mem_bar(ax, y, freed=False, hot=(), title=None):
    x = 0.4
    if title:
        label(ax, x, y + 1.35, title, fs=11.5, ha="left", bold=True)
    pos = {}
    for s, w in SEGS:
        pos[s] = x
        if s == "105" and freed:
            ax.add_patch(Rectangle((x, y), w, 1.0, fc="white", ec=RED, lw=2.0, ls="--"))
            label(ax, x + w / 2, y + 0.5, "빈 자리", fs=10.5, color=RED, bold=True)
        elif s == "빈 자리":
            ax.add_patch(Rectangle((x, y), w, 1.0, fc="white", ec=GREY, lw=1.2, ls="--"))
            label(ax, x + w / 2, y + 0.5, s, fs=10.5, color=INK)
        else:
            on = s in hot
            fc = LIGHT if s == "운영체제" else (PINK if on else NOTE)
            ax.add_patch(Rectangle((x, y), w, 1.0, fc=fc, ec=RED if on else INK, lw=2.0 if on else 1.2))
            label(ax, x + w / 2, y + 0.62, s, fs=11, color=RED if on else "#222", bold=on)
            if s in NAMES:
                label(ax, x + w / 2, y + 0.3, NAMES[s], fs=8.5, color=RED if on else INK)
        x += w
    return pos


def mem_map(ax):
    label(ax, 0.4, 3.4, "메모리 4GB", fs=12, ha="left", bold=True)
    pos = mem_bar(ax, 1.9, hot=("104", "105"))
    a, b = pos["104"] + 0.65, pos["105"] + 0.65
    arrow(ax, (a, 1.85), (b, 1.85), color=RED, ms=14, lw=2.0, rad=0.6)
    label(ax, (a + b) / 2, 1.45, "✗", fs=18, color=RED, bold=True)


def free(ax):
    mem_bar(ax, 3.0, title="105 끝내기 전")
    mem_bar(ax, 0.4, freed=True, title="105 끝난 뒤")


# ── 그림 7: 한 순간에는 코어 둘이 프로세스 둘만 돌려요 ──────────────────
def now(ax):
    box(ax, 0.4, 0.5, 5.4, 3.6, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 0.6, 3.75, "CPU", fs=12, ha="left", bold=True)
    for k, (core, pid) in enumerate([("코어 1", 101), ("코어 2", 104)]):
        x = 0.8 + k * 2.5
        label(ax, x + 1.0, 3.15, core, fs=11, color=INK)
        cell(ax, x, 1.2, 2.0, 1.6, f"{pid}\n{NAMES[str(pid)]}", hot=True, fs=11.5)
    label(ax, 7.0 + 2.0, 3.75, "차례 기다림", fs=12, bold=True)
    for k, pid in enumerate([102, 103]):
        cell(ax, 7.0 + k * 2.2, 1.6, 1.9, 1.2, f"{pid}\n{NAMES[str(pid)]}", dim=True, fs=11)


# ── 그림 8: 시간 조각마다 번갈아 돌려요 ────────────────────────────────
TURNS = [[101, 103, 104, 102, 101, 103, 104, 102], [102, 104, 101, 103, 102, 104, 101, 103]]


def turns(ax):
    x0, cw, ch = 1.9, 1.15, 0.8
    for r, row in enumerate(TURNS):
        y = 2.6 - r * 1.1
        label(ax, x0 - 0.2, y + ch / 2, f"코어 {r + 1}", fs=11.5, ha="right")
        for k, pid in enumerate(row):
            cell(ax, x0 + k * cw, y, cw - 0.06, ch, pid, hot=pid == 104, fs=11.5)
    label(ax, x0, 0.85, "시간", fs=11, ha="left", color=INK)
    ax.plot([x0 + 0.65, x0 + 8 * cw - 0.1], [0.85, 0.85], color=INK, lw=1.2)
    ax.plot([x0 + 8 * cw - 0.3, x0 + 8 * cw - 0.1, x0 + 8 * cw - 0.3], [0.97, 0.85, 0.73], color=INK, lw=1.2)


# ── 그림 9: 운영체제는 프로세스와 부품 사이의 관리자 ────────────────────
def manager(ax):
    for k, (pid, name) in enumerate(PROCS):
        x = 0.5 + k * 2.85
        cell(ax, x, 4.3, 2.55, 0.9, f"{pid} {name}", fs=11)
        ax.plot([x + 1.27, x + 1.27], [4.3, 3.45], color=GREY, lw=1.3)
    box(ax, 0.5, 2.05, 11.1, 1.4, fc=PINK, ec=RED, lw=2.0)
    label(ax, 6.05, 3.05, "운영체제", fs=13, color=RED, bold=True)
    label(ax, 6.05, 2.45, "번호 붙이기 · 메모리 나누기 · CPU 시간 나누기", fs=11, color=RED)
    for k, part in enumerate(["메모리", "CPU", "디스크"]):
        x = 1.3 + k * 3.6
        ax.plot([x + 1.25, x + 1.25], [2.05, 1.3], color=GREY, lw=1.3)
        cell(ax, x, 0.4, 2.5, 0.9, part, fs=11.5, fc=LIGHT)


if __name__ == "__main__":
    make(files, "os01-files.svg", 12, 5.8)
    make(load, "os01-load.svg", 12, 5.8)
    make(twice, "os01-twice.svg", 12, 5.8)
    make(plist, "os01-list.svg", 10, 5.0)
    make(mem_map, "os01-memory.svg", 10.8, 3.8)
    make(free, "os01-free.svg", 10.8, 4.8)
    make(now, "os01-now.svg", 12, 4.4)
    make(turns, "os01-turns.svg", 11.5, 3.5)
    make(manager, "os01-manager.svg", 12, 5.4)

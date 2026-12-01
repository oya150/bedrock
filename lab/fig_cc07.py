"""동시성 7편 그림 만들기. 실행: python lab/fig_cc07.py  → docs/concurrency/img/07/*.svg

예시는 주문 처리(102) 안의 일꾼 스레드 셋과 점심때 몰려온 주문이다. 주문 번호는 붙이지 않고 "첫째"처럼 말로 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 이 편에서 "주문이 옮겨 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("07", "concurrency")
NTH = ["첫째", "둘째", "셋째", "넷째", "다섯째", "여섯째", "일곱째", "여덟째"]


def make(draw, name, y0, y1, w=12, inch=7.2):
    """가로 0~w, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(inch, inch / w * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def worker(ax, x, y, name, hot=False, off=False, s=1.0, fs=10.5):
    """일꾼 한 명. (x, y)는 몸통 아래 가운데. s=크기."""
    ec = RED if hot else (GREY if off else INK)
    fc = PINK if hot else (LIGHT if off else "white")
    ax.add_patch(FancyBboxPatch((x - 0.32 * s, y), 0.64 * s, 0.5 * s, boxstyle="round,pad=0.05", fc=fc, ec=ec, lw=1.6))
    ax.add_patch(Circle((x, y + 0.8 * s), 0.22 * s, fc=fc, ec=ec, lw=1.6))
    if name:
        label(ax, x, y - 0.3, name, fs=fs, color=RED if hot else (GREY if off else "#222"), bold=hot)


def proc(ax, x, y, w, h, title, hot=False):
    """프로세스 상자. 제목은 상자 안 왼쪽 위."""
    ax.add_patch(Rectangle((x, y), w, h, fc=PAPER, ec=RED if hot else INK, lw=1.8))
    label(ax, x + 0.2, y + h - 0.3, title, fs=11.5, ha="left", bold=True, color=RED if hot else "#222")


def seg(ax, x0, x1, y, s="", kind="work", h=0.55, fs=10):
    """시간 줄의 한 토막. kind: work(흰 칸), hot(빨강), wait(점선), idle(회색)."""
    if kind == "wait":
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc="white", ec=RED, lw=1.4, ls="--"))
        color = RED
    elif kind == "idle":
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=LIGHT, ec=GREY, lw=1.0))
        color = GREY
    elif kind == "hot":
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=PINK, ec=RED, lw=2.0))
        color = RED
    else:
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=NOTE, ec=INK, lw=1.2))
        color = "#222"
    if s:
        label(ax, (x0 + x1) / 2, y + h / 2, s, fs=fs, color=color, bold=kind == "hot")


def time_axis(ax, x0, x1, y, ticks=None):
    arrow(ax, (x0, y), (x1, y), color=GREY, ms=11, lw=1.2)
    label(ax, x1 - 0.1, y + 0.25, "시간", fs=9.5, ha="right", color=INK)
    for x, s in (ticks or []):
        ax.plot([x, x], [y - 0.08, y + 0.08], color=GREY, lw=1.0)
        label(ax, x, y - 0.3, s, fs=9, color=INK)


# ── 그림 1: 주문마다 스레드를 만들면 주문 수만큼 늘어요 ────────────────
def spawn(ax):
    label(ax, 2.6, 6.3, "한가할 때", fs=11.5, color=INK, bold=True)
    label(ax, 8.4, 6.3, "점심때", fs=11.5, color=RED, bold=True)
    proc(ax, 0.3, 1.3, 4.6, 4.6, "102  주문 3")
    for k in range(3):
        worker(ax, 1.2 + k * 1.4, 3.0, "", s=0.9)
    label(ax, 2.6, 2.2, "스레드 3", fs=11)
    proc(ax, 5.4, 1.3, 6.3, 4.6, "102  주문 12", hot=True)
    for k in range(12):
        r, c = divmod(k, 6)
        x, y = 6.0 + c * 1.0, 3.9 - r * 1.35
        worker(ax, x, y, "", hot=k >= 2, s=0.75)
    label(ax, 8.55, 1.65, "스레드 12", fs=11, color=RED, bold=True)
    cell(ax, 0.3, 0.3, 11.4, 0.6, "코어 2", fc=LIGHT, fs=11)


# ── 그림 2: 만들고 치우기가 주문마다 따라와요 ─────────────────────────
def lifetime(ax):
    X0, U = 2.4, 0.45  # 시작 x, 한 토막 너비
    label(ax, 0.3, 3.55, "주문마다", fs=11, ha="left", bold=True)
    x = X0
    for k in range(3):
        seg(ax, x, x + U, 3.3, "", kind="hot")
        seg(ax, x + U, x + 4 * U, 3.3, NTH[k])
        seg(ax, x + 4 * U, x + 5 * U, 3.3, "", kind="hot")
        x += 5 * U
    label(ax, X0 + U / 2, 4.15, "만들기", fs=9.5, color=RED)
    label(ax, X0 + 4.5 * U, 4.15, "치우기", fs=9.5, color=RED)

    label(ax, 0.3, 2.05, "스레드 풀", fs=11, ha="left", bold=True)
    x = X0
    seg(ax, x, x + U, 1.8, "", kind="idle")
    x += U
    for k in range(3):
        seg(ax, x, x + 3 * U, 1.8, NTH[k])
        x += 3 * U
    label(ax, X0 + U / 2, 1.45, "만들기", fs=9.5, color=INK)
    time_axis(ax, X0, 11.6, 0.8)


# ── 그림 3: 큐에서 꺼내 돌려쓰기 ─────────────────────────────────────
def pool(ax):
    proc(ax, 0.3, 0.3, 11.4, 5.3, "102 주문 처리")
    worker(ax, 1.3, 2.3, "받는 스레드")
    arrow(ax, (2.0, 2.85), (2.75, 2.85), color=GREY, ms=12, lw=1.5)
    label(ax, 4.75, 3.65, "큐", fs=11.5, color=INK, bold=True)
    for k in range(3):
        cell(ax, 2.9 + k * 1.25, 2.55, 1.15, 0.6, NTH[5 - k], fs=10.5)
    ax.add_patch(Rectangle((2.8, 2.45), 3.95, 0.8, fill=False, ec=INK, lw=1.4))
    ax.add_patch(Rectangle((7.6, 0.6), 3.8, 4.3, fc=PINK, ec=RED, lw=2.0))
    label(ax, 9.5, 4.6, "스레드 풀", fs=11.5, color=RED, bold=True)
    for k in range(3):
        y = 3.6 - k * 1.15
        arrow(ax, (6.85, 2.85), (8.05, y + 0.3), color=RED, ms=12, lw=1.5)
        worker(ax, 8.5, y + 0.15, "", hot=True, s=0.7)
        label(ax, 9.05, y + 0.35, f"일꾼 {k + 1}", fs=10.5, ha="left", color=RED, bold=True)
    label(ax, 9.5, 0.85, "끝나면 다시 꺼내기", fs=10, color=RED)


# ── 그림 4: 걸음 표, 일꾼 셋이 여섯 주문을 돌려써요 ────────────────────
def steps(ax):
    head = ["걸음", "일꾼 1", "일꾼 2", "일꾼 3", "큐에 남은 주문"]
    xs, ws = [0.3, 1.5, 3.6, 5.7, 7.8], [1.1, 2.0, 2.0, 2.0, 3.9]
    rows = [("1", "첫째", "둘째", "셋째", "넷째 다섯째 여섯째"),
            ("2", "첫째", "넷째", "셋째", "다섯째 여섯째"),
            ("3", "다섯째", "넷째", "셋째", "여섯째"),
            ("4", "다섯째", "넷째", "여섯째", "없음")]
    hot = {(1, 2), (2, 1), (3, 3)}
    for c in range(5):
        cell(ax, xs[c], 4.7, ws[c], 0.65, head[c], fc=LIGHT, fs=11)
    for r, row in enumerate(rows):
        y = 3.85 - r * 0.8
        for c in range(5):
            cell(ax, xs[c], y, ws[c], 0.65, row[c], hot=(r, c) in hot, dim=row[c] == "없음", fs=10.5)


# ── 그림 5: 기다리는 일 여섯을 일꾼 수만 바꿔 처리해요 ──────────────────
def size_bars(ax):
    U = 4.4  # 1초 = 4.4칸
    data = [("일꾼 1", 1.8), ("일꾼 3", 0.6), ("일꾼 6", 0.3)]
    for k, (name, t) in enumerate(data):
        y = 3.3 - k * 1.0
        label(ax, 0.3, y + 0.3, name, fs=11, ha="left", bold=k == 1, color=RED if k == 1 else "#222")
        hot = k == 1
        ax.add_patch(Rectangle((1.8, y), t * U, 0.6, fc=PINK if hot else NOTE, ec=RED if hot else INK,
                               lw=2.0 if hot else 1.2))
        label(ax, 1.8 + t * U + 0.2, y + 0.3, f"{t}초", fs=11, ha="left", color=RED if hot else "#222", bold=hot)
    time_axis(ax, 1.8, 11.6, 0.7, [(1.8, "0"), (1.8 + U, "1초"), (1.8 + 2 * U, "2초")])


# ── 그림 6: 계산만 하는 일은 코어 수를 넘겨도 안 빨라져요 ───────────────
def cpu(ax):
    U, X = 1.4, 2.3
    label(ax, 0.3, 6.45, "일꾼 2", fs=11.5, ha="left", bold=True)
    for i, plan in enumerate([["일꾼 1"] * 3, ["일꾼 2"] * 3]):
        y = 5.4 - i * 0.7
        label(ax, 0.3, y + 0.27, f"코어 {i + 1}", fs=10.5, ha="left")
        for j, w in enumerate(plan):
            seg(ax, X + j * U, X + (j + 1) * U, y, w)
    ax.plot([X + 3 * U] * 2, [4.55, 6.15], color=RED, lw=2.0)

    label(ax, 0.3, 3.75, "일꾼 3", fs=11.5, ha="left", bold=True)
    plan = [["일꾼 1", "일꾼 3", "일꾼 1"], ["일꾼 2", "일꾼 2", "일꾼 3"], ["일꾼 3", "일꾼 1", "일꾼 2"]]
    for i, row in enumerate(plan):
        y = 2.7 - i * 0.7
        name = f"코어 {i + 1}" if i < 2 else "차례 기다림"
        label(ax, 0.3, y + 0.27, name, fs=10.5, ha="left", color=RED if i == 2 else "#222")
        for j, w in enumerate(row):
            seg(ax, X + j * U, X + (j + 1) * U, y, w, kind="wait" if i == 2 else "work")
    ax.plot([X + 3 * U] * 2, [1.15, 3.45], color=RED, lw=2.0)
    label(ax, X + 3 * U + 0.2, 6.0, "끝", fs=11, ha="left", color=RED, bold=True)
    label(ax, X + 3 * U + 0.2, 3.3, "끝", fs=11, ha="left", color=RED, bold=True)
    time_axis(ax, X, 11.6, 0.8)


# ── 그림 7: 기다리는 일이 많으면 일꾼 넷이 코어 하나를 채워요 ────────────
def io(ax):
    U, X = 1.05, 2.3   # 0.1초 = 한 칸
    for k in range(4):
        y = 5.0 - k * 0.75
        label(ax, 0.3, y + 0.27, f"일꾼 {k + 1}", fs=10.5, ha="left")
        for j in range(8):
            if j % 4 == k:
                seg(ax, X + j * U, X + (j + 1) * U, y, "계산")
            else:
                seg(ax, X + j * U, X + (j + 1) * U, y, "", kind="idle")
        label(ax, X + (k + 1) * U + 1.5 * U, y + 0.27, "기다림", fs=9.5, color=GREY)
    ax.plot([0.3, 11.6], [1.95, 1.95], color=GREY, lw=1.0, ls="--")
    label(ax, 0.3, 1.32, "코어 1", fs=10.5, ha="left", bold=True, color=RED)
    for j in range(8):
        seg(ax, X + j * U, X + (j + 1) * U, 1.05, f"일꾼 {j % 4 + 1}", kind="hot", fs=9.5)
    time_axis(ax, X, 11.6, 0.55, [(X, "0"), (X + 4 * U, "0.4초"), (X + 8 * U, "0.8초")])


# ── 그림 8: 한도 없는 큐는 끝없이 길어져요 ─────────────────────────────
def unbounded(ax):
    proc(ax, 0.3, 0.3, 11.4, 3.6, "102 주문 처리")
    for k in range(3):
        worker(ax, 1.0, 2.55 - k * 0.95, "", s=0.55)
        cell(ax, 1.5, 2.6 - k * 0.95, 1.4, 0.45, NTH[k], fs=10)
    label(ax, 7.0, 3.3, "큐", fs=11.5, color=RED, bold=True)
    names = NTH[3:8] + ["⋯"]
    for k, s in enumerate(names):
        hot = k >= 2
        cell(ax, 3.4 + k * 1.3, 1.6, 1.2, 0.6, s, hot=hot, fs=10)
    arrow(ax, (11.6, 1.9), (11.0, 1.9), color=RED, ms=12, lw=1.5)
    label(ax, 7.0, 0.95, "한도 없음", fs=11, color=RED, bold=True)


# ── 그림 9: 꽉 찬 큐 앞에서 늦추기와 거절 ─────────────────────────────
def full(ax):
    def stage_(x0, title, result, refuse):
        label(ax, x0 + 2.8, 5.55, title, fs=11.5, color=INK, bold=True)
        label(ax, x0 + 0.1, 4.75, "큐 3칸", fs=10, ha="left", color=INK)
        for k in range(3):
            cell(ax, x0 + 0.1 + k * 1.12, 3.75, 1.04, 0.6, NTH[3 + k], fs=10)
        ax.add_patch(Rectangle((x0, 3.65), 3.56, 0.8, fill=False, ec=INK, lw=1.4))
        cell(ax, x0 + 3.9, 2.1, 1.2, 0.6, "일곱째", hot=True, fs=10.5)
        if refuse:
            arrow(ax, (x0 + 4.5, 2.0), (x0 + 4.5, 1.1), color=RED, ms=12, lw=1.5)
            cell(ax, x0 + 3.35, 0.35, 2.3, 0.6, result, hot=True, fs=10.5)
        else:
            arrow(ax, (x0 + 4.5, 2.8), (x0 + 3.3, 3.55), color=RED, ms=12, lw=1.5, style="-|>")
            ax.add_patch(Rectangle((x0 + 3.8, 2.0), 1.4, 0.8, fill=False, ec=RED, lw=1.3, ls="--"))
            cell(ax, x0 + 3.35, 0.35, 2.3, 0.6, result, hot=True, fs=10.5)
    stage_(0.3, "늦추기", "자리 날 때까지", False)
    ax.plot([6.0, 6.0], [0.3, 5.8], color=GREY, lw=1.0, ls="--")
    stage_(6.2, "거절", "잠시 뒤 다시", True)


if __name__ == "__main__":
    make(spawn, "cc07-spawn.svg", 0.1, 6.7)
    make(lifetime, "cc07-lifetime.svg", 0.3, 4.5)
    make(pool, "cc07-pool.svg", 0.1, 5.8)
    make(steps, "cc07-steps.svg", 1.3, 5.5)
    make(size_bars, "cc07-size.svg", 0.2, 4.1)
    make(cpu, "cc07-cpu.svg", 0.3, 6.8)
    make(io, "cc07-io.svg", 0.0, 5.8)
    make(unbounded, "cc07-unbounded.svg", 0.1, 4.1)
    make(full, "cc07-full.svg", 0.1, 5.9)

"""분산 시스템 4편 그림 만들기. 실행: python lab/fig_ds04.py  → docs/distributed/img/04/*.svg

예시는 갈래 공통 빵집: 같은 장부를 세 벌 지니는 장부1(주인)·장부2·장부3.
서연이 식빵 1개를 주문해 식빵 남은 개수가 4(번호 1)에서 3(번호 2)으로 바뀌는 쓰기 하나를 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 화살표는 요청이나 쓰기가 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("04", "distributed")
NAMES = ["장부1", "장부2", "장부3"]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def dashed(ax, a, b, color=GREY, rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color=color, lw=1.6, ls="--",
                                 connectionstyle=f"arc3,rad={rad}"))


def ledger(ax, x, y, name, new, hot=False, dim=False, owner=False, w=2.6, h=1.9, frame=False):
    """장부 컴퓨터 한 대. new=True면 식빵 3(번호 2), False면 식빵 4(번호 1)."""
    fc = PINK if hot else (LIGHT if dim else NOTE)
    ec = RED if (hot or frame) else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.6 if (hot or frame) else 1.6)
    c = RED if hot else (GREY if dim else "#222")
    title = f"{name} · 주인" if owner else name
    label(ax, x + w / 2, y + h - 0.38, title, fs=11.5, color=c, bold=True)
    label(ax, x + w / 2, y + h / 2 - 0.12, "식빵 3" if new else "식빵 4", fs=12.5, color=c, bold=hot)
    label(ax, x + w / 2, y + 0.33, "번호 2" if new else "번호 1", fs=10, color=c)


# ── 그림 1: 어느 대를 읽느냐에 따라 답이 달라요 ───────────────────────
def lag(ax):
    cell(ax, 4.6, 5.3, 3.2, 0.85, "주문 처리 102", fs=11.5)
    ledger(ax, 0.3, 2.3, "장부1", True, owner=True)
    ledger(ax, 4.85, 0.3, "장부2", True)
    ledger(ax, 9.4, 2.3, "장부3", False, hot=True)
    arrow(ax, (4.9, 5.25), (2.2, 4.3), ms=15)
    label(ax, 2.9, 5.0, "쓰기", fs=10.5, color=INK)
    arrow(ax, (2.95, 2.6), (4.75, 1.4), ms=14)
    dashed(ax, (2.95, 3.4), (9.3, 3.4))
    label(ax, 6.15, 3.7, "가는 중", fs=10.5, color=INK)
    arrow(ax, (7.5, 5.25), (10.2, 4.3), color=RED, ms=16, lw=2.2)
    label(ax, 9.5, 5.0, "읽기", fs=10.5, color=RED, bold=True)
    label(ax, 10.7, 1.75, "식빵 4개 남음", fs=11.5, color=RED, bold=True)


# ── 그림 2: 몇 대가 받아 적어야 "됐어요"라고 답할까 ───────────────────
def tick(ax, x, y, s, kind):
    """kind: ok=받아 적음, wait=아직, skip=안 기다림."""
    if kind == "wait":
        cell(ax, x, y, 1.7, 0.75, s + " …", hot=True, fs=10.5)
    elif kind == "skip":
        cell(ax, x, y, 1.7, 0.75, s, dim=True, fs=10.5)
    else:
        cell(ax, x, y, 1.7, 0.75, s + " ✓", fs=10.5)


def wrow(ax, y, w, kinds, result, bad):
    label(ax, 0.3, y + 0.37, f"W = {w}", fs=12, ha="left", bold=True)
    for k, (s, kind) in enumerate(zip(NAMES, kinds)):
        tick(ax, 2.0 + k * 1.9, y, s, kind)
    arrow(ax, (7.75, y + 0.37), (8.55, y + 0.37), color=RED if bad else INK, ms=13)
    cell(ax, 8.7, y, 2.0, 0.75, result, hot=bad, fs=11)


def write_wait(ax):
    label(ax, 6.65, 4.0, "느림", fs=10.5, color=RED, bold=True)
    wrow(ax, 2.95, 1, ["ok", "skip", "skip"], "됐어요", False)
    wrow(ax, 1.75, 2, ["ok", "ok", "skip"], "됐어요", False)
    wrow(ax, 0.55, 3, ["ok", "ok", "wait"], "기다림", True)


# ── 그림 3: 한 대만 받고 답하면 그 대가 고장 날 때 새 값을 잃어요 ─────────
def lost_row(ax, y, title, second, result, bad):
    label(ax, 0.3, y + 0.95, title, fs=12, ha="left", bold=True)
    cell(ax, 0.3, y, 2.2, 0.8, "장부1 ✓", fs=10.5)
    cell(ax, 2.8, y, 2.2, 0.8, "장부2 ✓" if second else "장부2", dim=not second, fs=10.5)
    cell(ax, 5.3, y, 1.9, 0.8, "됐어요", fs=10.5)
    cell(ax, 7.5, y, 1.9, 0.8, "장부1 고장", hot=True, fs=10.5)
    arrow(ax, (9.5, y + 0.4), (10.2, y + 0.4), color=INK, ms=13)
    cell(ax, 10.3, y, 2.9, 0.8, result, hot=bad, fs=10.5)


def lost(ax):
    lost_row(ax, 2.6, "W = 1", False, "식빵 3 잃음", True)
    lost_row(ax, 0.4, "W = 2", True, "장부2에 식빵 3", False)


# ── 그림 4: 두 대에 물어 번호가 큰 값을 골라요 ───────────────────────
def pick(ax):
    cell(ax, 0.3, 2.35, 3.0, 0.85, "주문 처리 102", fs=11.5)
    ledger(ax, 4.6, 3.3, "장부2", True, frame=True)
    ledger(ax, 4.6, 0.3, "장부3", False)
    arrow(ax, (3.4, 3.0), (4.5, 3.9), ms=14)
    arrow(ax, (3.4, 2.55), (4.5, 1.6), ms=14)
    label(ax, 3.4, 4.1, "R = 2", fs=11.5, bold=True)
    arrow(ax, (7.35, 4.25), (8.6, 3.2), color=RED, ms=15, lw=2.2)
    dashed(ax, (7.35, 1.25), (8.6, 2.2))
    box(ax, 8.8, 2.05, 3.0, 1.3, fc=PINK, ec=RED, lw=2.4)
    label(ax, 10.3, 2.95, "번호 2가 큼", fs=10.5, color=RED)
    label(ax, 10.3, 2.4, "식빵 3", fs=13, color=RED, bold=True)


# ── 그림 5: 두 대에 쓰고 두 대를 읽으면 늘 한 대가 겹쳐요 ────────────────
def panel(ax, x0, read, title):
    """세 대 한 판. 장부1·장부2는 새 값(번호 2), 장부3은 옛 값. read=물어본 대 번호(0부터)."""
    label(ax, x0 + 1.55, 4.75, title, fs=11.5, bold=True)
    for k, s in enumerate(NAMES):
        y = 3.6 - k * 1.25
        new = k < 2
        on = k in read
        hot = on and new
        if hot:
            face, ec, c = PINK, RED, RED
        elif on:
            face, ec, c = "white", INK, "#222"
        else:
            face, ec, c = LIGHT, GREY, GREY
        ax.add_patch(Rectangle((x0, y), 3.1, 0.95, fc=face, ec=ec, lw=2.6 if on else 1.2))
        label(ax, x0 + 0.85, y + 0.48, s, fs=11, color=c, bold=hot)
        label(ax, x0 + 2.25, y + 0.48, "번호 2" if new else "번호 1", fs=10.5, color=c, bold=hot)


def overlap(ax):
    panel(ax, 0.3, (0, 1), "장부1·2 읽기")
    panel(ax, 4.0, (0, 2), "장부1·3 읽기")
    panel(ax, 7.7, (1, 2), "장부2·3 읽기")
    label(ax, 5.55, 0.55, "W = 2   R = 2", fs=12, color=INK, bold=True)


# ── 그림 6: 한 대만 읽으면 옛 값만 지닌 대에 닿을 수 있어요 ───────────────
def miss(ax):
    for k, s in enumerate(NAMES):
        y = 3.6 - k * 1.25
        new = k < 2
        on = k == 2
        face, ec, c = (PINK, RED, RED) if on else (LIGHT, GREY, GREY)
        ax.add_patch(Rectangle((0.3, y), 3.1, 0.95, fc=face, ec=ec, lw=2.6 if on else 1.2))
        label(ax, 1.15, y + 0.48, s, fs=11, color=c, bold=on)
        label(ax, 2.55, y + 0.48, "번호 2" if new else "번호 1", fs=10.5, color=c, bold=on)
    label(ax, 1.85, 4.75, "장부3만 읽기", fs=11.5, bold=True)
    arrow(ax, (3.55, 1.6), (4.6, 1.6), color=RED, ms=14, lw=2.2)
    cell(ax, 4.75, 1.2, 2.3, 0.8, "식빵 4", hot=True, fs=12)
    label(ax, 1.85, 0.55, "W = 2   R = 1", fs=12, color=INK, bold=True)


# ── 그림 7: W + R 이 3보다 크면 늘 겹쳐요 ─────────────────────────
def grid(ax):
    cw, ch = 2.1, 0.8
    x0, top = 1.6, 3.6
    label(ax, x0 + 1.5 * cw, top + 1.35, "R", fs=12, bold=True)
    label(ax, 0.45, top - 1.5 * ch, "W", fs=12, bold=True)
    for r in (1, 2, 3):
        cell(ax, x0 + (r - 1) * cw, top, cw, 0.7, str(r), fc=LIGHT, fs=11.5)
    for w in (1, 2, 3):
        y = top - w * ch - 0.05
        cell(ax, 0.8, y, 0.75, ch - 0.08, str(w), fc=LIGHT, fs=11.5)
        for r in (1, 2, 3):
            meet = w + r > 3
            s = "늘 겹침" if meet else "빗나감"
            x = x0 + (r - 1) * cw
            if (w, r) == (2, 2):
                cell(ax, x, y, cw, ch - 0.08, s, hot=True, fs=11)
            elif meet:
                cell(ax, x, y, cw, ch - 0.08, s, fs=11)
            else:
                cell(ax, x, y, cw, ch - 0.08, s, dim=True, fs=11)


# ── 그림 8: 시간이 지나면 세 대가 같아져요 ──────────────────────────
def eventual(ax):
    x0, x1 = 1.8, 11.6
    ticks = [(0.0, "0초"), (0.5, "0.5초"), (1.0, "1초")]

    def tx(t):
        return x0 + (x1 - x0) * t

    for k, (s, start) in enumerate(zip(NAMES, [0.0, 0.1, 0.5])):
        y = 3.3 - k * 1.05
        label(ax, 0.3, y + 0.35, s, fs=11, ha="left", bold=True)
        old_hot = k == 2
        if start > 0:
            ax.add_patch(Rectangle((tx(0), y), tx(start) - tx(0), 0.7, fc=PINK if old_hot else LIGHT,
                                   ec=RED if old_hot else GREY, lw=2.2 if old_hot else 1.0))
            if old_hot:
                label(ax, (tx(0) + tx(start)) / 2, y + 0.35, "4", fs=12, color=RED, bold=True)
        ax.add_patch(Rectangle((tx(start), y), tx(1.0) - tx(start), 0.7, fc=NOTE, ec=INK, lw=1.2))
        label(ax, (tx(start) + tx(1.0)) / 2, y + 0.35, "3", fs=12)
    for t, s in ticks:
        ax.plot([tx(t), tx(t)], [0.95, 4.15], color=GREY, lw=1.0, ls=":")
        label(ax, tx(t), 0.65, s, fs=10.5, color=INK)
    label(ax, tx(0), 4.45, "쓰기", fs=10.5, color=INK)


# ── 그림 9: 엄격함을 고르는 표 ────────────────────────────────────
TABLE = [("W  R", "쓰기 기다림", "읽기 물음", "옛 값"),
         ("1  1", "1대", "1대", "보일 수 있음"),
         ("2  2", "2대", "2대", "안 보임"),
         ("3  1", "3대", "1대", "안 보임")]
TCOLS = [(0.3, 1.6), (2.0, 2.4), (4.5, 2.2), (6.8, 2.8)]


def choice(ax):
    for r, row in enumerate(TABLE):
        y = 3.3 - r * 0.85
        for (x, w), s in zip(TCOLS, row):
            if r == 0:
                cell(ax, x, y, w, 0.75, s, fc=LIGHT, fs=11)
            else:
                cell(ax, x, y, w, 0.75, s, hot=r == 1, fs=11)


if __name__ == "__main__":
    make(lag, "ds04-lag.svg", 12.4, 6.4, 0.1)
    make(write_wait, "ds04-write.svg", 11.0, 4.6, 0.3)
    make(lost, "ds04-lost.svg", 13.5, 3.9, 0.2)
    make(pick, "ds04-pick.svg", 12.2, 5.4, 0.1)
    make(overlap, "ds04-overlap.svg", 11.1, 5.1, 0.2)
    make(miss, "ds04-miss.svg", 7.4, 5.1, 0.2)
    make(grid, "ds04-grid.svg", 8.2, 5.1, 0.9)
    make(eventual, "ds04-eventual.svg", 12.0, 4.7, 0.3)
    make(choice, "ds04-choice.svg", 9.9, 4.2, 0.6)

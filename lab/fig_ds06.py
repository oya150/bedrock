"""분산 시스템 6편 그림 만들기. 실행: python lab/fig_ds06.py  → docs/distributed/img/06/*.svg

예시는 갈래 공통 빵집(장부1·장부2·장부3, 민지·준호, 단팥빵 2000원·식빵 4000원)을 편 끝까지 잇는다.
4·6·7·8편의 장부 세 대는 같은 장부를 세 벌 지닌다. 장부1이 주인, 장부2·장부3이 복제본으로 출발한다.
그림 안 글씨는 낱말과 숫자만 둔다. 화살표는 신호·주문·로그가 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("06", "distributed")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.25, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def dashed(ax, a, b, color=GREY, lw=1.6):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color=color, lw=lw, ls="--"))


def machine(ax, x, y, w, h, name, role="", hot=False, dim=False):
    """컴퓨터 한 대. 이름은 위, 쓰임은 아래 줄."""
    ec = RED if hot else (GREY if dim else INK)
    fc = PINK if hot else (LIGHT if dim else NOTE)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.8)
    c = RED if hot else (GREY if dim else "#222")
    label(ax, x + w / 2, y + h * 0.64, name, fs=12, color=c, bold=True)
    if role:
        label(ax, x + w / 2, y + h * 0.3, role, fs=10.5, color=c)


# ── 그림 1: 장부 세 대와 관리 프로그램 ──────────────────────────────
def setup(ax):
    cell(ax, 0.4, 5.0, 2.9, 0.85, "주문 처리 102", fs=11)
    machine(ax, 0.4, 1.2, 2.9, 1.8, "장부1", "주인")
    machine(ax, 5.0, 1.2, 2.9, 1.8, "장부2", "복제본")
    machine(ax, 9.6, 1.2, 2.9, 1.8, "장부3", "복제본")
    arrow(ax, (1.85, 4.95), (1.85, 3.15), ms=15)
    label(ax, 2.0, 4.05, "쓰기", fs=10.5, color=INK, ha="left")
    arrow(ax, (3.4, 2.1), (4.9, 2.1), ms=15)
    label(ax, 4.15, 2.45, "로그", fs=10.5, color=INK)
    ax.add_patch(FancyArrowPatch((1.85, 1.1), (11.05, 1.1), arrowstyle="-|>", mutation_scale=15, color=INK, lw=2,
                                 connectionstyle="arc3,rad=0.25"))
    label(ax, 6.45, 0.75, "로그", fs=10.5, color=INK)
    machine(ax, 8.6, 4.75, 3.9, 1.35, "관리 프로그램", hot=False)
    arrow(ax, (3.3, 3.05), (8.5, 5.1), color=RED, ms=16, lw=2.4)
    label(ax, 5.5, 4.65, "살아 있어요", fs=11, color=RED, bold=True)
    label(ax, 5.5, 4.2, "1초마다", fs=10.5, color=RED)


# ── 그림 2: 하트비트가 끊기고 3초를 기다려요 ──────────────────────────
def beat(ax):
    x0, dx = 2.4, 1.4
    label(ax, 0.2, 3.05, "받은 신호", fs=11, ha="left", bold=True)
    ax.plot([x0 - 0.2, x0 + 7 * dx + 0.3], [2.3, 2.3], color=INK, lw=1.4)
    for s in range(8):
        x = x0 + s * dx
        ax.plot([x, x], [2.2, 2.4], color=INK, lw=1.2)
        label(ax, x, 1.85, f"{s}초", fs=10, color=INK)
        if s <= 3:
            ax.add_patch(Circle((x, 3.05), 0.2, fc=INK, ec=INK))
    label(ax, x0 - 0.2, 1.35, "14시 00분", fs=10, color=INK, ha="left")
    a, b = x0 + 3 * dx, x0 + 6 * dx
    ax.plot([a, a, b, b], [3.55, 3.75, 3.75, 3.55], color=RED, lw=2.2)
    label(ax, (a + b) / 2, 4.1, "3초 기다림", fs=11, color=RED, bold=True)
    for s in (4, 5):
        x = x0 + s * dx
        ax.add_patch(Circle((x, 3.05), 0.2, fc="white", ec=GREY, lw=1.4, ls="--"))
    ax.plot([b, b], [1.6, 3.4], color=RED, lw=2.4)
    cell(ax, b + 0.25, 0.5, 2.6, 0.8, "죽었다고 봄", hot=True, fs=10.5)


# ── 그림 3: 신호가 끊긴 까닭 넷은 관리 프로그램 눈에 같아요 ───────────────
def four(ax):
    cases = [("꺼짐", False), ("멈칫", True), ("길 끊김", True), ("늦게 옴", True)]
    for k, (name, alive) in enumerate(cases):
        x = 0.3 + k * 3.5
        box(ax, x, 0.5, 3.2, 5.4, fc="white", ec=GREY, lw=1.2, round_=False)
        cell(ax, x + 0.3, 4.6, 2.6, 0.9, "신호 없음", fs=10.5, fc=LIGHT)
        label(ax, x + 1.6, 5.7, "관리 프로그램", fs=10, color=INK)
        if alive:
            machine(ax, x + 0.4, 1.3, 2.4, 1.4, "장부1", "살아 있음", hot=True)
        else:
            machine(ax, x + 0.4, 1.3, 2.4, 1.4, "장부1", "꺼짐", dim=True)
        label(ax, x + 1.6, 0.85, name, fs=11.5, color=RED if alive else INK, bold=True)
        mx = x + 1.6
        if name == "길 끊김":
            ax.plot([mx, mx], [2.8, 4.5], color=INK, lw=1.6)
            cross(ax, mx, 3.65, r=0.22)
        elif name == "늦게 옴":
            dashed(ax, (mx, 2.8), (mx, 4.5), color=RED, lw=2)
            ax.add_patch(Circle((mx, 3.4), 0.16, fc=RED, ec=RED))
        elif name == "멈칫":
            label(ax, mx, 3.65, "· · ·", fs=13, color=RED, bold=True)


# ── 그림 4: 기다리는 시간을 짧게 하거나 길게 하면 ──────────────────────
def tradeoff(ax):
    rows = [(3.2, "1초만 기다림", "장부1 멈칫 2초", "죽었다고 잘못 봄"),
            (0.7, "30초 기다림", "장부1 꺼짐", "30초 주문 못 받음")]
    for y, wait, what, result in rows:
        label(ax, 0.3, y + 1.15, wait, fs=11.5, ha="left", bold=True)
        cell(ax, 0.3, y, 3.6, 0.8, what, fs=10.5, fc=LIGHT)
        arrow(ax, (4.05, y + 0.4), (4.75, y + 0.4), ms=14)
        cell(ax, 4.9, y, 4.2, 0.8, result, hot=True, fs=10.5)


# ── 그림 5: 깨어난 옛 주인과 새 주인이 함께 주인이에요 ─────────────────
def two_heads(ax):
    x0, dx = 2.2, 1.6   # 3초부터 9초까지
    def X(t):
        return x0 + (t - 3) * dx
    label(ax, 0.2, 3.4, "장부1", fs=11.5, ha="left", bold=True)
    label(ax, 0.2, 1.9, "장부2", fs=11.5, ha="left", bold=True)
    # 장부1
    ax.add_patch(Rectangle((X(3), 3.05), X(6.5) - X(3), 0.7, fc="white", ec=GREY, lw=1.4, ls="--"))
    label(ax, (X(3) + X(6.5)) / 2, 3.4, "멈칫", fs=10.5, color=INK)
    cell(ax, X(6.5), 3.05, X(9) - X(6.5), 0.7, "주인인 줄 앎", hot=True, fs=10.5)
    # 장부2
    cell(ax, X(3), 1.55, X(6) - X(3), 0.7, "복제본", fs=10.5, fc=LIGHT)
    cell(ax, X(6), 1.55, X(9) - X(6), 0.7, "새 주인", fs=10.5)
    # 시간 축
    ax.plot([X(3), X(9)], [0.95, 0.95], color=INK, lw=1.2)
    for t in range(3, 10):
        ax.plot([X(t), X(t)], [0.85, 1.05], color=INK, lw=1.1)
        label(ax, X(t), 0.55, f"{t}초", fs=10, color=INK)
    # 주인 둘 구간
    ax.add_patch(Rectangle((X(6.5), 1.35), X(9) - X(6.5), 2.6, fill=False, ec=RED, lw=2.4))
    label(ax, (X(6.5) + X(9)) / 2, 4.3, "주인 둘", fs=12, color=RED, bold=True)


# ── 그림 6: 장부가 두 벌이 돼요 ─────────────────────────────────────
def ledger(ax, x, top, title, rows, hot=(), w=3.1, h=0.55, title_color="#222", ec=INK):
    box(ax, x - 0.15, top - len(rows) * h - 0.2, w + 0.3, len(rows) * h + 0.75, fc="white", ec=ec, round_=False)
    label(ax, x + w / 2, top + 0.27, title, fs=11.5, color=title_color, bold=True)
    for k, s in enumerate(rows):
        if s == "⋮":
            label(ax, x + w / 2, top - (k + 1) * h + 0.22, "⋮", fs=12, color=INK)
            continue
        cell(ax, x, top - (k + 1) * h - 0.05, w, h - 0.08, s, hot=k in hot, fs=10.5)


def split(ax):
    ledger(ax, 0.5, 4.0, "장부1", ["⋮", "11  민지  식빵 1"], hot=(1,))
    ledger(ax, 8.6, 4.0, "장부2", ["⋮", "11  준호  단팥빵 3"], hot=(1,))
    machine(ax, 4.85, 0.6, 2.9, 1.5, "장부3", "어느 11?", hot=True)
    arrow(ax, (3.75, 2.7), (4.85, 2.0), color=RED, ms=15, lw=2.2)
    arrow(ax, (8.45, 2.7), (7.75, 2.0), color=RED, ms=15, lw=2.2)


# ── 그림 7: 낮은 세대 번호를 거절해요 ────────────────────────────────
def fence(ax):
    machine(ax, 0.4, 3.6, 3.0, 1.6, "장부1", "세대 1")
    machine(ax, 0.4, 0.6, 3.0, 1.6, "장부2", "세대 2")
    box(ax, 9.0, 1.6, 3.4, 2.6, fc=NOTE)
    label(ax, 10.7, 3.6, "장부3", fs=12, bold=True)
    cell(ax, 9.35, 2.0, 2.7, 0.8, "아는 세대 2", fs=10.5, fc="white")
    arrow(ax, (3.55, 4.4), (8.9, 3.6), color=RED, ms=16, lw=2.4)
    label(ax, 6.0, 4.75, "세대 1 · 주문 11", fs=10.5, color=RED, bold=True)
    cross(ax, 8.4, 3.68, r=0.22)
    label(ax, 7.95, 3.15, "거절", fs=11, color=RED, bold=True)
    arrow(ax, (3.55, 1.4), (8.9, 2.2), ms=16, lw=2)
    label(ax, 6.0, 1.15, "세대 2 · 주문 11", fs=10.5, color=INK)
    label(ax, 8.1, 1.65, "받음", fs=11, color=INK, bold=True)


# ── 그림 8: 장부가 다시 한 벌이에요 ─────────────────────────────────
def settled(ax):
    rows = ["⋮", "11  준호  단팥빵 3", "12  민지  식빵 1"]
    for k, (name, role) in enumerate([("장부1", "복제본"), ("장부2", "주인"), ("장부3", "복제본")]):
        x = 0.4 + k * 4.2
        ledger(ax, x, 4.2, f"{name}  {role}", rows, hot=(2,))
    label(ax, 6.55, 1.75, "세 벌이 같음", fs=12, color=RED, bold=True)


if __name__ == "__main__":
    make(setup, "ds06-setup.svg", 12.8, 6.3, -0.2)
    make(beat, "ds06-beat.svg", 14.0, 4.4, 0.3)
    make(four, "ds06-four.svg", 14.2, 6.1, 0.4)
    make(tradeoff, "ds06-timeout.svg", 9.4, 5.0, 0.5)
    make(two_heads, "ds06-two-heads.svg", 12.2, 4.7, 0.3)
    make(split, "ds06-split.svg", 12.2, 4.7, 0.4)
    make(fence, "ds06-fence.svg", 12.7, 5.6, 0.4)
    make(settled, "ds06-settled.svg", 12.9, 4.9, 1.4)

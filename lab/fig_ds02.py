"""분산 시스템 2편 그림 만들기. 실행: python lab/fig_ds02.py  → docs/distributed/img/02/*.svg

예시는 이 편 안에서만 쓴다. 노드 A가 결제를 맡은 노드 B에 4000원 결제를 부탁하고 답이 없어 다시 보낸다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "요청이 가는 길" 하나로만 쓴다.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("02", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, w=1.9, h=0.8):
    box(ax, x, y, w, h, fc=PAPER, ec=INK, lw=1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True)


def chip(ax, x, y, s, hot=False, w=2.6, h=0.55):
    """요청 하나. 키와 금액을 적는다. 한글이 없으니 고정폭 글꼴."""
    box(ax, x, y, w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.0 if hot else 1.2)
    label(ax, x + w / 2, y + h / 2, s, fs=10.5, family=MONO, color=RED if hot else "#222", bold=hot)


# ── 그림 1: 키가 없을 때, 같은 키, 새 키 ──────────────────────────────
def keys(ax):
    rows = [
        ("키 없음", ("4000", "4000"), (False, False), "결제 2번", True),
        ("같은 키", ("k-1 4000", "k-1 4000"), (False, False), "결제 1번", False),
        ("새 키", ("k-1 4000", "k-2 4000"), (False, True), "결제 2번", True),
    ]
    label(ax, 3.7, 6.75, "첫 요청", fs=10, color=INK)
    label(ax, 6.5, 6.75, "다시 보낸 요청", fs=10, color=INK)
    for k, (title, (a, b), (ha, hb), out, bad) in enumerate(rows):
        y = 5.7 - k * 2.2
        label(ax, 0.1, y + 0.3, title, fs=11.5, ha="left", bold=True)
        chip(ax, 2.4, y, a, hot=ha)
        chip(ax, 5.2, y, b, hot=hb)
        arrow(ax, (7.9, y + 0.28), (8.8, y + 0.28), ms=12, lw=1.6)
        node(ax, 8.9, y - 0.12, "노드 B")
        label(ax, 11.1, y + 0.28, out, fs=12, ha="left", bold=True, color=RED if bad else "#222")
        if k == 1:
            label(ax, 6.5, y - 0.4, "앞 결과를 돌려줌", fs=10, color=INK)


# ── 그림 2: 같은 일을 1·2·3번 했을 때 결과 ──────────────────────────────
def idem(ax):
    cw, ch = 1.3, 0.7
    x0 = 3.6
    label(ax, 1.7, 2.75, "보낸 횟수", fs=11, color=INK)
    for j, s in enumerate(["1번", "2번", "3번"]):
        label(ax, x0 + j * cw + cw / 2, 2.75, s, fs=11, color=INK)
    rows = [("x = 5", ["5", "5", "5"], False), ("x = x + 1", ["1", "2", "3"], True)]
    for i, (code, vals, hot) in enumerate(rows):
        y = 1.6 - i * ch
        cell(ax, 0.3, y, x0 - 0.3, ch, code, hot=hot, fs=11)
        for j, v in enumerate(vals):
            cell(ax, x0 + j * cw, y, cw, ch, v, hot=hot, fs=12)
    for t in ax.texts:
        if t.get_text().startswith("x ="):
            t.set_fontfamily(MONO)


# ── 그림 3: 백오프만 하면 같은 때 몰리고 지터를 섞으면 흩어진다 ─────────
def jitter(ax):
    def tx(t):
        return 1.8 + t * 1.25

    names = ["A1", "A2", "A3"]

    def panel(ytop, title, times_list, crowd):
        label(ax, 0.1, ytop + 0.45, title, fs=11.5, ha="left", bold=True)
        for i, (name, times) in enumerate(zip(names, times_list)):
            y = ytop - 0.15 - i * 0.6
            label(ax, 1.2, y, name, fs=10.5, family=MONO, color=INK)
            ax.plot([tx(0), tx(8)], [y, y], color=GREY, lw=1.0)
            for t in times:
                ax.add_patch(Circle((tx(t), y), 0.16, fc=RED if crowd and t > 0 else INK, ec="none"))
        if crowd:
            for t in (1, 3, 7):
                ax.add_patch(FancyBboxPatch((tx(t) - 0.32, ytop - 1.55), 0.64, 1.65,
                                            boxstyle="round,pad=0.04", fill=False, ec=RED, lw=1.8))

    plain = [[0, 1, 3, 7]] * 3
    panel(4.9, "백오프만", plain, crowd=True)

    rng = random.Random(1480)  # 점이 서로 겹치지 않는 씨앗
    spread = []
    for _ in names:
        t, times = 0.0, [0.0]
        for delay in (1, 2, 4):
            t += rng.uniform(0, delay)
            times.append(t)
        spread.append(times)
    panel(1.9, "백오프 + 지터", spread, crowd=False)

    ax.plot([tx(0), tx(8)], [-0.2, -0.2], color=INK, lw=1.2)
    for t in range(9):
        ax.plot([tx(t), tx(t)], [-0.27, -0.13], color=INK, lw=1.2)
        label(ax, tx(t), -0.5, f"{t}초", fs=9.5, color=INK)


if __name__ == "__main__":
    make(keys, "ds02-keys.svg", 13.0, 0.6, 7.1)
    make(idem, "ds02-idem.svg", 7.8, 0.7, 3.1)
    make(jitter, "ds02-jitter.svg", 12.2, -0.8, 5.7)

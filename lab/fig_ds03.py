"""분산 시스템 3편 그림 만들기. 실행: python lab/fig_ds03.py  → docs/distributed/img/03/*.svg

예시는 이 편 안에서만 쓴다: 사용자 ID(user1, user2 …)를 키로 노드 A·B·C(·D)에 나눠 담는다.
노드 배정은 본문 코드와 같다: md5 해시를 노드 수로 나눈 나머지, 고리는 해시 % 100 자리.
고리 위 노드 자리는 본문처럼 A 33, B 66, C 99, D 50으로 정해 둔다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "키가 노드를 찾아 도는 쪽" 하나로만 쓴다.
"""
import hashlib
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Arc, Circle, Rectangle  # noqa: E402

OUT = outdir("03", "distributed")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def h(key):
    return int(hashlib.md5(key.encode()).hexdigest(), 16)


def by_mod(key, nodes):
    return nodes[h(key) % len(nodes)]


RING3 = {33: "A", 66: "B", 99: "C"}
RING4 = {**RING3, 50: "D"}


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def mono_cell(ax, x, y, w, hh, s, hot=False, fs=9.5):
    cell(ax, x, y, w, hh, s, hot=hot, fs=fs)
    ax.texts[-1].set_family(MONO)


# ── 그림 1: 키를 나머지로 세 노드에 나눠 담는다 ─────────────────────────
def mod(ax):
    keys = [f"user{i}" for i in range(1, 10)]
    for k, name in enumerate("ABC"):
        x = 0.3 + k * 4.0
        mine = [key for key in keys if by_mod(key, "ABC") == name]
        hot = name == "B"
        box(ax, x, 0.2, 3.4, 3.4, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.2 if hot else 1.6)
        label(ax, x + 1.7, 3.25, "노드 " + name, fs=11.5, bold=True, color=RED if hot else "#222")
        label(ax, x + 1.7, 2.8, f"나머지 {k}", fs=10, color=INK)
        for j, key in enumerate(mine):
            mono_cell(ax, x + 0.55, 2.0 - j * 0.48, 2.3, 0.44, key, hot=key == "user1")


# ── 그림 2: 3대에서 4대로 늘리면 나머지가 바뀐 키가 옮긴다 ────────────────
def remap(ax):
    keys = [f"user{i}" for i in range(1, 13)]
    x0, w, g = 1.25, 0.86, 0.06
    label(ax, 0.55, 2.55, "3대", fs=11, bold=True)
    label(ax, 0.55, 1.65, "4대", fs=11, bold=True)
    moved = 0
    for k, key in enumerate(keys):
        x = x0 + k * (w + g)
        label(ax, x + w / 2, 3.25, key, fs=8.5, family=MONO, color=INK)
        a, b = by_mod(key, "ABC"), by_mod(key, "ABCD")
        cell(ax, x, 2.3, w, 0.5, a, fs=11)
        cell(ax, x, 1.4, w, 0.5, b, hot=a != b, fs=11)
        moved += a != b
    label(ax, x0 + 6 * (w + g) - g / 2, 0.85, f"옮김 {moved} / {len(keys)}", fs=11.5, color=RED, bold=True)


# ── 고리 그리기 ───────────────────────────────────────────────────
CX, CY, R = 6.0, 3.6, 2.6


def at(p, r=R):
    t = math.radians(90 - 3.6 * p)
    return CX + r * math.cos(t), CY + r * math.sin(t)


def ring_base(ax, ring, hot_node, arc):
    ax.add_patch(Circle((CX, CY), R, fill=False, ec=GREY, lw=3))
    red_arc(ax, *arc)
    x, y = at(0, R - 0.35)
    label(ax, x + 0.25, y - 0.1, "0", fs=9, color=INK)
    # 가운데 시계 방향 표시
    ax.add_patch(Arc((CX, CY), 1.4, 1.4, theta1=-30, theta2=150, ec=INK, lw=1.3))
    t = math.radians(-30)
    tip = (CX + 0.7 * math.cos(t), CY + 0.7 * math.sin(t))
    t2 = math.radians(-18)
    arrow(ax, (CX + 0.7 * math.cos(t2), CY + 0.7 * math.sin(t2)), tip, color=INK, lw=1.3, ms=12)
    for p, name in ring.items():
        x, y = at(p)
        hot = name == hot_node
        box(ax, x - 0.95, y - 0.27, 1.9, 0.54, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.0 if hot else 1.5)
        label(ax, x, y, f"노드 {name} · {p}", fs=10.5, bold=True, color=RED if hot else "#222")


def red_arc(ax, p1, p2):
    """p1에서 p2까지 시계 방향 호를 빨갛게."""
    ax.add_patch(Arc((CX, CY), 2 * R, 2 * R, theta1=90 - 3.6 * p2, theta2=90 - 3.6 * p1, ec=RED, lw=5))


SHOWN = ["user1", "user4", "user6", "user7", "user8"]


def keys_on(ax, hot=()):
    for key in SHOWN:
        p = h(key) % 100
        x, y = at(p)
        c = RED if key in hot else INK
        ax.add_patch(Circle((x, y), 0.12, fc=c, ec=c, zorder=5))
        bottom = 35 < p < 65
        lx, ly = at(p, R - (0.7 if bottom else 0.3))
        label(ax, lx, ly, f"{key} {p}", fs=9, family=MONO, color=c, bold=key in hot,
              ha="center" if bottom else ("right" if lx > CX else "left"))


# ── 그림 3: 고리에서 시계 방향으로 처음 만나는 노드 ───────────────────────
def ring(ax):
    ring_base(ax, RING3, "B", (45, 66))
    keys_on(ax, hot=("user1",))


# ── 그림 4: D를 50에 더하면 34~50 구간만 옮긴다 ─────────────────────────
def ring_add(ax):
    ring_base(ax, RING4, "D", (33, 50))
    keys_on(ax, hot=("user1",))


if __name__ == "__main__":
    make(mod, "ds03-mod.svg", 12.4, 0.0, 3.8)
    make(remap, "ds03-remap.svg", 12.4, 0.5, 3.6)
    make(ring, "ds03-ring.svg", 12.0, -0.3, 7.5)
    make(ring_add, "ds03-ring-add.svg", 12.0, -0.3, 7.5)

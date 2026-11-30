"""분산 시스템 7편 그림 만들기. 실행: python lab/fig_ds07.py  → docs/distributed/img/07/*.svg

예시는 갈래 공통 빵집. 같은 장부를 세 벌 지니는 장부1·장부2·장부3이 리더를 뽑고 로그 줄을 확정한다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 컴퓨터 사이를 오가는 말(표 부탁, 표, 로그 줄, 받았어요)만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("07", "distributed")

# 로그 줄: 번호, 손님, 빵, 개수
LINES = [(1, "민지", "식빵", 1), (2, "준호", "단팥빵", 3), (3, "서연", "단팥빵", 1), (4, "민지", "식빵", 2),
         (5, "준호", "단팥빵", 4), (6, "서연", "식빵", 1)]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.3, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def dashed(ax, a, b, color=GREY):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color=color, lw=1.6, ls="--"))


def node(ax, x, y, name, sub="", hot=False, dim=False, w=2.6, h=1.4):
    """장부 컴퓨터 하나. sub는 아래 작은 글씨(임기, 역할)."""
    fc = PINK if hot else (LIGHT if dim else NOTE)
    ec = RED if hot else (GREY if dim else INK)
    color = RED if hot else (GREY if dim else "#222")
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", fc=fc, ec=ec, lw=2.2 if hot else 1.6))
    label(ax, x + w / 2, y + h * 0.64, name, fs=12.5, color=color, bold=True)
    if sub:
        label(ax, x + w / 2, y + h * 0.27, sub, fs=10.5, color=color)


def blank(ax, x, y, w, h, s="", color=GREY):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=color, lw=1.5, ls="--"))
    if s:
        label(ax, x + w / 2, y + h / 2, s, fs=9.5, color=color)


def line_text(k):
    n, who, bread, qty = LINES[k - 1]
    return f"{n}  {who}  {bread} {qty}"


def log(ax, x, top, title, n, hot=(), dim=(), missing=0, w=2.7, h=0.46, title_color="#222", sub=""):
    """로그 한 줄기. 1번부터 n번 줄을 위에서 아래로. missing=비어 있는 줄 수."""
    label(ax, x + w / 2, top + 0.55, title, fs=11.5, color=title_color, bold=True)
    if sub:
        label(ax, x + w / 2, top + 0.15, sub, fs=10, color=title_color)
    for k in range(1, n + 1):
        cell(ax, x, top - k * h - 0.05, w, h - 0.08, line_text(k), hot=k in hot, dim=k in dim, fs=9.5)
    for j in range(missing):
        k = n + 1 + j
        blank(ax, x, top - k * h - 0.05, w, h - 0.08)
    return top - (n + missing) * h - 0.05


# ── 그림 1: 주인이 멈추자 두 대가 저마다 주인이라고 나서요 ──────────────
def two_owners(ax):
    node(ax, 0.4, 0.8, "장부1", "멈춤", dim=True)
    cross(ax, 2.95, 2.15, r=0.28)
    node(ax, 4.4, 0.8, "장부2", hot=True)
    node(ax, 8.4, 0.8, "장부3", hot=True)
    label(ax, 5.7, 2.75, "내가 주인", fs=12, color=RED, bold=True)
    label(ax, 9.7, 2.75, "내가 주인", fs=12, color=RED, bold=True)
    label(ax, 7.7, 0.25, "주인 둘", fs=12.5, color=RED, bold=True)


# ── 그림 2: 임기 2 후보가 과반의 표를 얻어 리더가 돼요 ──────────────────
def vote(ax):
    node(ax, 0.3, 1.0, "장부1", "멈춤", dim=True)
    cross(ax, 2.85, 2.35, r=0.28)
    node(ax, 4.3, 1.0, "장부2", "후보 · 임기 2", hot=True, w=2.9)
    node(ax, 9.3, 1.0, "장부3", "임기 2")
    arrow(ax, (7.35, 2.15), (9.2, 2.15), color=INK, ms=15)
    label(ax, 8.27, 2.5, "뽑아 줘요", fs=10, color=INK)
    arrow(ax, (9.2, 1.25), (7.35, 1.25), color=RED, ms=16, lw=2.2)
    label(ax, 8.27, 0.9, "표", fs=11, color=RED, bold=True)
    label(ax, 5.75, 3.0, "내 표 1 + 장부3 표 1", fs=10.5, color=INK)
    cell(ax, 4.3, -0.4, 2.9, 0.8, "2표 / 3대 → 리더", hot=True, fs=11)


# ── 그림 3: 둘이 함께 나서면 표가 갈려요 ─────────────────────────────
def split(ax):
    node(ax, 0.3, 1.0, "장부1", "멈춤", dim=True)
    cross(ax, 2.85, 2.35, r=0.28)
    node(ax, 4.3, 1.0, "장부2", "후보 · 임기 2", w=2.9)
    node(ax, 9.0, 1.0, "장부3", "후보 · 임기 2", w=2.9)
    label(ax, 5.75, 2.95, "1표", fs=12, bold=True)
    label(ax, 10.45, 2.95, "1표", fs=12, bold=True)
    dashed(ax, (7.3, 2.0), (8.9, 2.0))
    dashed(ax, (8.9, 1.4), (7.3, 1.4))
    label(ax, 8.1, 2.35, "표 없음", fs=10, color=INK)
    cell(ax, 4.3, -0.4, 7.6, 0.8, "과반 없음 → 조금 기다렸다 임기 3", hot=True, fs=11)


# ── 그림 4: 깨어난 옛 주인은 낮은 임기라서 거절당해요 ───────────────────
def old_term(ax):
    node(ax, 0.3, 1.0, "장부1", "임기 1", hot=True)
    node(ax, 5.0, 1.0, "장부3", "임기 2")
    node(ax, 9.7, 1.0, "장부2", "리더 · 임기 2")
    arrow(ax, (3.0, 2.15), (4.9, 2.15), color=INK, ms=15)
    label(ax, 3.95, 2.5, "임기 1", fs=10.5, color=INK)
    arrow(ax, (4.9, 1.25), (3.0, 1.25), color=RED, ms=16, lw=2.2)
    label(ax, 3.95, 0.9, "거절", fs=11, color=RED, bold=True)
    label(ax, 1.6, 0.4, "→ 장부2를 따름", fs=10.5, color=RED, bold=True)


# ── 그림 5: 리더는 과반이 받아 적은 줄을 확정해요 ───────────────────────
def commit(ax):
    top = 5.2
    log(ax, 0.3, top, "장부1", 4, missing=1)
    label(ax, 1.65, top - 5 * 0.46 + 0.18, "가는 중", fs=9.5, color=GREY)
    log(ax, 4.3, top, "장부2", 5, hot=(5,), title_color=RED, sub="리더")
    log(ax, 8.3, top, "장부3", 5, hot=(5,))
    y = top - 5 * 0.46 + 0.17
    arrow(ax, (4.2, y), (3.1, y), color=GREY, ms=13)
    arrow(ax, (7.1, y), (8.2, y), color=INK, ms=13)
    cell(ax, 4.3, 1.4, 2.7, 0.7, "2 / 3 → 확정", hot=True, fs=11)


# ── 그림 6: 갈라지면 과반 쪽만 확정해요 ──────────────────────────────
def partition(ax):
    top = 4.8
    box(ax, 0.1, 0.5, 3.5, 5.3, fc="white", ec=GREY)
    log(ax, 0.5, top, "장부2", 6, dim=(6,), sub="리더 · 임기 2", w=2.7, h=0.42)
    cell(ax, 0.5, 0.75, 2.7, 0.7, "1 / 3 확정 못함", dim=True, fs=10.5)
    ax.plot([4.2, 4.2], [0.3, 6.0], color=RED, lw=2.4, ls="--")
    label(ax, 4.2, 6.5, "끊김", fs=11, color=RED, bold=True)
    box(ax, 4.8, 0.5, 7.1, 5.3, fc="white", ec=RED, lw=2.2)
    log(ax, 5.1, top, "장부1", 6, hot=(6,), w=2.7, h=0.42)
    log(ax, 8.9, top, "장부3", 6, hot=(6,), title_color=RED, sub="리더 · 임기 3", w=2.7, h=0.42)
    cell(ax, 6.95, 0.75, 2.8, 0.7, "2 / 3 → 확정", hot=True, fs=10.5)


# ── 그림 7: 과반 무리 둘은 늘 한 대 이상 겹쳐요 ────────────────────────
def group(ax, x0, x1, y, h, color, lw=1.8):
    ax.add_patch(FancyBboxPatch((x0, y), x1 - x0, h, boxstyle="round,pad=0.1", fc="none", ec=color, lw=lw))


def dot(ax, x, y, s, hot=False):
    ax.add_patch(Circle((x, y), 0.42, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2.2 if hot else 1.5,
                        zorder=5))
    label(ax, x, y, s, fs=11, color=RED if hot else "#222", bold=hot, zorder=6)


def overlap(ax):
    label(ax, 2.6, 4.3, "세 대 · 과반 2", fs=11.5, bold=True)
    xs = [1.0, 2.6, 4.2]
    for k, x in enumerate(xs):
        dot(ax, x, 2.2, str(k + 1), hot=k == 1)
    group(ax, 0.45, 3.15, 1.65, 1.6, INK)
    group(ax, 2.05, 4.75, 1.25, 1.6, INK)
    label(ax, 1.8, 3.6, "무리 A", fs=10, color=INK)
    label(ax, 3.4, 0.9, "무리 B", fs=10, color=INK)
    ax.plot([6.0, 6.0], [0.6, 4.4], color=GREY, lw=1.2)
    label(ax, 10.0, 4.3, "다섯 대 · 과반 3", fs=11.5, bold=True)
    xs = [7.0, 8.5, 10.0, 11.5, 13.0]
    for k, x in enumerate(xs):
        dot(ax, x, 2.2, str(k + 1), hot=k == 2)
    group(ax, 6.45, 10.55, 1.65, 1.6, INK)
    group(ax, 9.45, 13.55, 1.25, 1.6, INK)
    label(ax, 8.0, 3.6, "무리 A", fs=10, color=INK)
    label(ax, 12.0, 0.9, "무리 B", fs=10, color=INK)


# ── 그림 8: 대수와 과반, 죽어도 되는 대수 ─────────────────────────────
TABLE = [("1대", "1", "0"), ("3대", "2", "1"), ("4대", "3", "1"), ("5대", "3", "2")]
COLS = [(0.3, 2.2), (2.65, 2.2), (5.0, 3.4)]


def table(ax):
    for (x, w), s in zip(COLS, ["대수", "과반", "죽어도 되는 대수"]):
        cell(ax, x, 4.0, w, 0.7, s, fc=LIGHT, fs=11.5)
    for r, row in enumerate(TABLE):
        y = 3.2 - r * 0.8
        for (x, w), s in zip(COLS, row):
            cell(ax, x, y, w, 0.7, s, hot=r == 2, fs=11.5)


if __name__ == "__main__":
    make(two_owners, "ds07-two-owners.svg", 11.4, 3.2, 0.0)
    make(vote, "ds07-vote.svg", 12.2, 3.4, -0.6)
    make(split, "ds07-split.svg", 12.2, 3.4, -0.6)
    make(old_term, "ds07-old-term.svg", 12.6, 2.8, 0.1)
    make(commit, "ds07-commit.svg", 11.3, 6.0, 1.2)
    make(partition, "ds07-partition.svg", 12.1, 6.6, 0.2)
    make(overlap, "ds07-overlap.svg", 13.8, 4.7, 0.5)
    make(table, "ds07-table.svg", 8.7, 4.9, 0.6)

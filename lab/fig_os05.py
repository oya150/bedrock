"""운영체제 5편 그림 만들기. 실행: python lab/fig_os05.py  → docs/os/img/05/*.svg

프로세스는 이름 라벨을 단 둥근 네모로 그린다. 값과 주소는 본문 코드와 같은 수로 쓴다.
화살표는 이 편에서 "이 주소가 실제로 닿는 자리" 하나로만 쓴다. 강조색은 빨강 하나.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("05", "os")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def process(ax, x, y, w, h, name, hot=False):
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=1.6)
    label(ax, x + w / 2, y + h - 0.38, name, fs=11.5, bold=True, color=RED if hot else "#222")


# ── 그림 1: 같은 가상 주소가 실제 메모리의 다른 자리에 닿는다 ───────────────
def same_address(ax):
    process(ax, 0.4, 3.0, 4.6, 1.8, "부모 (PID 5000)")
    process(ax, 7.0, 3.0, 4.6, 1.8, "자식 (PID 5001)", hot=True)
    for x in (0.9, 7.5):
        ax.text(x + 1.8, 3.55, "4340000000", fontsize=12, family=MONO, ha="center", va="center", color="#222")
    label(ax, 6.0, 3.55, "가상 주소", fs=11, color=INK)
    label(ax, 0.4, 1.75, "실제 메모리", fs=11, color=INK, ha="left", bold=True)
    w = 1.1
    for k in range(10):
        x = 0.5 + k * w
        if k == 2:
            cell(ax, x, 0.5, w, 0.8, "1", fs=12.5)
        elif k == 7:
            cell(ax, x, 0.5, w, 0.8, "99", hot=True, fs=12.5)
        else:
            cell(ax, x, 0.5, w, 0.8, "", dim=True)
    arrow(ax, (2.7, 2.95), (0.5 + 2.5 * w, 1.38), color=INK, ms=14, lw=1.6)
    arrow(ax, (9.3, 2.95), (0.5 + 7.5 * w, 1.38), color=RED, ms=14, lw=2.0)


# ── 그림 2: 페이지 표는 페이지마다 실제 자리를 한 줄씩 적는다 ───────────────
def page_table(ax):
    label(ax, 2.35, 5.35, "페이지 표", fs=12, bold=True)
    cell(ax, 0.5, 4.5, 1.8, 0.6, "페이지", fs=10.5, fc=LIGHT)
    cell(ax, 2.4, 4.5, 1.8, 0.6, "실제 자리", fs=10.5, fc=LIGHT)
    rows = [("0", "5"), ("1", "9"), ("2", "3"), ("3", "없음")]
    slot_y = lambda s: 5.0 - (s + 1) * 0.42  # noqa: E731  실제 메모리 자리 s의 아래 끝
    for r, (page, slot) in enumerate(rows):
        y = 3.7 - r * 0.8
        hot = page == "2"
        if slot == "없음":
            ax.add_patch(Rectangle((0.5, y), 1.8, 0.6, fc="white", ec=GREY, lw=1.0, ls="--"))
            ax.add_patch(Rectangle((2.4, y), 1.8, 0.6, fc="white", ec=GREY, lw=1.0, ls="--"))
            label(ax, 1.4, y + 0.3, page, fs=11.5, color=GREY)
            label(ax, 3.3, y + 0.3, slot, fs=11.5, color=GREY)
            continue
        cell(ax, 0.5, y, 1.8, 0.6, page, hot=hot, fs=11.5)
        cell(ax, 2.4, y, 1.8, 0.6, slot, hot=hot, fs=11.5)
        sy = slot_y(int(slot)) + 0.21
        arrow(ax, (4.3, y + 0.3), (8.45, sy), color=RED if hot else INK, ms=12, lw=2.0 if hot else 1.3)
    label(ax, 9.25, 5.35, "실제 메모리", fs=11, bold=True)
    used = {3: True, 5: False, 9: False}
    for s in range(12):
        y = slot_y(s)
        if s in used:
            cell(ax, 8.5, y, 1.5, 0.42, "", hot=used[s], fc=None if used[s] else NOTE)
        else:
            cell(ax, 8.5, y, 1.5, 0.42, "", dim=True)
        label(ax, 10.25, y + 0.21, str(s), fs=9.5, color=RED if s == 3 else INK, ha="left", bold=s == 3)


# ── 그림 3: 받은 크기와 실제 자리를 받은 크기 ───────────────────────────
def lazy(ax):
    X0, SCALE = 3.2, 8.0  # 1GB = 8.0
    rows = [("받은 메모리", 1000, "1GB", False, True),
            ("받은 뒤 실제 자리", 10, "10MB", False, False),
            ("쓴 뒤 실제 자리", 260, "260MB", True, False)]
    for r, (name, mb, text, hot, outline) in enumerate(rows):
        y = 2.6 - r * 1.1
        label(ax, 0.2, y + 0.3, name, fs=11, ha="left", color=RED if hot else "#222", bold=hot)
        w = max(SCALE * mb / 1000, 0.08)
        if outline:
            ax.add_patch(Rectangle((X0, y), w, 0.6, fc=LIGHT, ec=INK, lw=1.2))
        else:
            ax.add_patch(Rectangle((X0, y), w, 0.6, fc=PINK if hot else NOTE, ec=RED if hot else INK,
                                   lw=1.8 if hot else 1.2))
        inside = w > 7
        tx = X0 + w - 0.15 if inside else X0 + w + 0.15
        label(ax, tx, y + 0.3, text, fs=11, ha="right" if inside else "left", color=RED if hot else "#222", bold=hot)


if __name__ == "__main__":
    make(same_address, "os05-same-address.svg", 0.3, 5.0)
    make(page_table, "os05-page-table.svg", 0.0, 5.7)
    make(lazy, "os05-lazy.svg", 0.2, 3.4)

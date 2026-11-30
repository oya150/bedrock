"""운영체제 5편 그림 만들기. 실행: python lab/fig_os05.py  → docs/os/img/05/*.svg

예시는 빵집 서버 한 대의 프로세스 넷(101 주문 화면, 102 주문 처리, 103 주문 장부, 104 하루 정산)이다.
세기 쉽게 페이지 하나를 100칸으로, 실제 메모리를 자리 12개(0~11)로 줄여 그린다.
화살표는 한 가지 뜻만 쓴다: 이 주소가 실제로 가는 곳.
그림 안 글씨는 낱말과 숫자만 둔다(쉬운글-정책 5장).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("05", "os")

# 실제 메모리 자리 12개의 주인. None = 빈 자리.
OWNER = {0: 101, 1: 103, 2: 104, 3: 102, 4: None, 5: 102, 6: 103, 7: 104, 8: 102, 9: 101, 10: 103, 11: 104}
TABLE = {102: [(0, 3), (1, 8), (2, 5)], 103: [(0, 1), (1, 6), (2, 10)],
         104: [(0, 2), (1, 11), (2, 7)] + [(p, None) for p in range(3, 8)]}
NAME = {101: "주문 화면", 102: "주문 처리", 103: "주문 장부", 104: "하루 정산"}


def make(draw, name, w, h, xmax, ymax, y0=0):
    fig, ax = canvas(w, h, xmax, ymax)
    ax.set_ylim(y0, ymax)
    ax.add_patch(Rectangle((0, y0), xmax, ymax - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def proc(ax, x, y, pid, hot=False, w=2.2):
    """프로세스 상자: 번호와 이름."""
    box(ax, x, y, w, 0.7, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=1.8)
    label(ax, x + w / 2, y + 0.35, f"{pid} {NAME[pid]}", fs=11.5, color=RED if hot else "#222", bold=hot)


def mem_row(ax, x, y, addrs, values, hot=(), w=0.95, h=0.7, title="실제 메모리"):
    """메모리 칸 줄. 칸 아래에 주소를 적는다. 칸 가운데 x 목록을 돌려준다."""
    label(ax, x - 0.15, y + h / 2, title, fs=11, ha="right", color=INK)
    xs = []
    for k, (a, v) in enumerate(zip(addrs, values)):
        cx = x + k * (w + 0.06)
        if a == "⋯":
            label(ax, cx + w / 2, y + h / 2, "⋯", fs=13, color=INK)
        else:
            cell(ax, cx, y, w, h, v, hot=k in hot, fs=12)
            label(ax, cx + w / 2, y - 0.25, a, fs=10, color=RED if k in hot else INK, bold=k in hot)
        xs.append(cx + w / 2)
    return xs


# ── 그림 1. 프로그램은 주소로 칸을 찾아가요 ─────────────────────────
def cells_fig(ax):
    proc(ax, 4.1, 3.3, 102)
    xs = mem_row(ax, 2.0, 1.2, ["247", "248", "249", "250", "251", "252", "253"],
                 ["", "", "", "3", "", "", ""], hot={3}, title="메모리")
    label(ax, 1.85, 0.95, "주소", fs=10, ha="right", color=INK)
    arrow(ax, (5.2, 3.25), (xs[3], 2.0), color=RED, ms=14)
    label(ax, 6.0, 2.6, "250번에 3", fs=11, color=RED, ha="left")


# ── 그림 2. 같은 주소를 쓰면 덮어써요 ──────────────────────────────
def clash_fig(ax):
    proc(ax, 0.9, 3.4, 102)
    proc(ax, 6.9, 3.4, 103)
    xs = mem_row(ax, 2.0, 1.2, ["247", "248", "249", "250", "251", "252", "253"],
                 ["", "", "", "7", "", "", ""], hot={3}, title="메모리")
    arrow(ax, (2.0, 3.35), (xs[3] - 0.15, 2.0), color=GREY, ms=14)
    label(ax, 2.6, 2.75, "3", fs=13, color=INK)
    arrow(ax, (8.0, 3.35), (xs[3] + 0.15, 2.0), color=RED, ms=14)
    label(ax, 7.45, 2.7, "7", fs=13, color=RED, bold=True)
    label(ax, xs[3], 0.45, "3 지워짐", fs=11.5, color=RED, bold=True)


# ── 그림 3. 프로세스마다 주소판을 따로 받아요 ───────────────────────
def board(ax, x, y, pid, hot):
    label(ax, x, y + 1.05, f"{pid} {NAME[pid]}", fs=11.5, ha="left", color=RED if hot else "#222", bold=hot)
    xs = []
    for k, s in enumerate(["0", "⋯", "250", "⋯", "299"]):
        cx = x + k * 0.82
        if s == "⋯":
            label(ax, cx + 0.38, y + 0.3, s, fs=12, color=INK)
        else:
            cell(ax, cx, y, 0.76, 0.6, s, hot=hot and s == "250", fs=11)
        xs.append(cx + 0.38)
    return xs


def boards_fig(ax):
    a = board(ax, 0.6, 3.6, 102, True)
    b = board(ax, 6.9, 3.6, 103, False)
    label(ax, 0.6, 3.25, "가상 주소", fs=10.5, ha="left", color=INK)
    addrs = ["0", "⋯", "550", "⋯", "1050", "⋯", "1199"]
    xs = []
    for k, s in enumerate(addrs):
        cx = 1.4 + k * 1.45
        if s == "⋯":
            label(ax, cx + 0.5, 0.95, s, fs=13, color=INK)
        else:
            cell(ax, cx, 0.65, 1.0, 0.6, s, hot=s == "550", fs=11)
        xs.append(cx + 0.5)
    label(ax, 0.6, 0.35, "실제 메모리", fs=10.5, ha="left", color=INK)
    arrow(ax, (a[2], 3.55), (xs[2], 1.32), color=RED, ms=14)
    arrow(ax, (b[2], 3.55), (xs[4], 1.32), color=GREY, ms=14)


# ── 실제 메모리 자리 12개 ───────────────────────────────────────────
SW, SX = 0.82, 0.9


def seats(ax, y, hot=(), dim=(), show=None, empty=(), hot_empty=()):
    """자리 0~11. show(자리)=칸 안 글씨. 칸 가운데 x 목록을 돌려준다."""
    xs = []
    for s in range(12):
        x = SX + s * (SW + 0.05)
        if s in empty:
            ec = RED if s in hot_empty else GREY
            ax.add_patch(Rectangle((x, y), SW, 0.65, fc="white", ec=ec, lw=1.6 if s in hot_empty else 1.0, ls="--"))
        else:
            cell(ax, x, y, SW, 0.65, show(s) if show else "", hot=s in hot, dim=s in dim, fs=10.5)
        label(ax, x + SW / 2, y - 0.22, str(s), fs=9.5, color=RED if s in hot else INK)
        xs.append(x + SW / 2)
    label(ax, SX, y - 0.55, "실제 메모리 자리", fs=10.5, ha="left", color=INK)
    return xs


# ── 그림 4. 주소판을 페이지로 나눠 자리에 짝지어요 ──────────────────
def pages_fig(ax):
    label(ax, 0.9, 4.75, "102 주문 처리", fs=11.5, ha="left", bold=True)
    px = []
    for p in range(3):
        x = 2.7 + p * 2.35
        cell(ax, x, 3.7, 2.2, 0.75, f"페이지 {p}", hot=True, fs=11.5)
        label(ax, x + 1.1, 3.45, f"{p * 100}~{p * 100 + 99}", fs=9.5, color=INK)
        px.append(x + 1.1)
    xs = seats(ax, 0.9, hot={3, 8, 5}, show=lambda s: {3: "0", 8: "1", 5: "2"}.get(s, ""))
    for p, s in TABLE[102]:
        arrow(ax, (px[p], 3.25), (xs[s], 1.6), color=RED, ms=13, lw=1.6)


# ── 표 그리기 ───────────────────────────────────────────────────────
RH = 0.5


def ptable(ax, x, y_top, pid, rows, hot_rows=(), dim=False, extra=None, cw=1.0, title=True):
    """페이지 표. rows=[(페이지, 자리 또는 None)]. 줄 가운데 y 목록과 오른쪽 끝 x를 돌려준다."""
    if title:
        label(ax, x, y_top + 0.75, f"{pid} 페이지 표", fs=11, ha="left", color=GREY if dim else "#222", bold=not dim)
    label(ax, x + cw / 2, y_top + 0.25, "페이지", fs=9.5, color=INK)
    label(ax, x + cw * 1.5, y_top + 0.25, "자리", fs=9.5, color=INK)
    ys = []
    for k, (p, s) in enumerate(rows):
        y = y_top - (k + 1) * RH
        hot = p in hot_rows
        cell(ax, x, y, cw, RH, p, hot=hot, dim=dim, fs=10.5)
        if s is None:
            ec = RED if hot else GREY
            ax.add_patch(Rectangle((x + cw, y), cw, RH, fc="white", ec=ec, lw=1.6 if hot else 1.0, ls="--"))
            label(ax, x + cw * 1.5, y + RH / 2, "없음", fs=9.5, color=RED if hot else GREY)
        else:
            cell(ax, x + cw, y, cw, RH, s, hot=hot, dim=dim, fs=10.5)
        ys.append(y + RH / 2)
    if extra:
        p = extra
        y = y_top - (len(rows) + 1) * RH
        ax.add_patch(Rectangle((x, y), cw * 2, RH, fc="white", ec=RED, lw=1.8, ls="--"))
        label(ax, x + cw / 2, y + RH / 2, p, fs=10.5, color=RED, bold=True)
        label(ax, x + cw * 1.5, y + RH / 2, "?", fs=11, color=RED, bold=True)
        ys.append(y + RH / 2)
    return ys, x + cw * 2


def split_cells(ax, x, y, a, b, la, lb, hot_a=True):
    cell(ax, x, y, 0.8, 0.6, a, hot=hot_a, fs=12)
    cell(ax, x + 0.8, y, 0.8, 0.6, b, fs=12)
    label(ax, x + 0.4, y - 0.25, la, fs=9.5, color=RED if hot_a else INK)
    label(ax, x + 1.2, y - 0.25, lb, fs=9.5, color=INK)


# ── 그림 5. 표를 보고 가상 주소를 실제 주소로 바꿔요 ────────────────
def translate_fig(ax):
    label(ax, 0.95, 3.75, "가상 주소", fs=10.5, color=INK)
    cell(ax, 0.4, 2.9, 1.1, 0.6, "250", fs=12.5)
    arrow(ax, (1.55, 3.2), (2.0, 3.2), color=GREY, ms=11, lw=1.3)
    split_cells(ax, 2.1, 2.9, "2", "50", "페이지", "안쪽")
    ys, right = ptable(ax, 4.6, 4.0, 102, TABLE[102], hot_rows={2})
    arrow(ax, (2.5, 3.55), (4.55, ys[2]), color=RED, ms=12, lw=1.5, rad=-0.35)
    split_cells(ax, 7.4, 2.9, "5", "50", "자리", "안쪽")
    arrow(ax, (right + 0.05, ys[2]), (7.75, 3.0), color=RED, ms=12, lw=1.5, rad=0.2)
    arrow(ax, (3.3, 2.5), (8.6, 2.5), color=GREY, ms=11, lw=1.2, rad=0.25)
    label(ax, 5.95, 1.55, "그대로", fs=10, color=INK)
    arrow(ax, (9.05, 3.2), (9.5, 3.2), color=GREY, ms=11, lw=1.3)
    label(ax, 10.15, 3.75, "실제 주소", fs=10.5, color=RED)
    cell(ax, 9.6, 2.9, 1.1, 0.6, "550", hot=True, fs=12.5)


# ── 그림 6. 표마다 제 자리만 적혀 있어요 ───────────────────────────
def owners_fig(ax):
    ys2, r2 = ptable(ax, 1.2, 4.6, 102, TABLE[102], hot_rows={0, 1, 2})
    ys3, r3 = ptable(ax, 7.6, 4.6, 103, TABLE[103], dim=True)
    xs = seats(ax, 0.9, hot={3, 5, 8}, dim={0, 1, 2, 6, 7, 9, 10, 11}, empty={4},
               show=lambda s: str(OWNER[s]) if OWNER[s] else "")
    for (p, s), y in zip(TABLE[102], ys2):
        arrow(ax, (r2 + 0.05, y), (xs[s], 1.62), color=RED, ms=11, lw=1.4)
    for (p, s), y in zip(TABLE[103], ys3):
        arrow(ax, (7.55, y), (xs[s], 1.62), color=GREY, ms=11, lw=1.2)


# ── 그림 7. 표에 없는 페이지를 쓰면 끝나요 ─────────────────────────
def guard_fig(ax):
    label(ax, 0.95, 3.75, "가상 주소", fs=10.5, color=INK)
    cell(ax, 0.4, 2.9, 1.1, 0.6, "730", fs=12.5)
    arrow(ax, (1.55, 3.2), (2.0, 3.2), color=GREY, ms=11, lw=1.3)
    split_cells(ax, 2.1, 2.9, "7", "30", "페이지", "안쪽")
    ys, right = ptable(ax, 4.6, 4.0, 102, TABLE[102], extra="7")
    arrow(ax, (2.5, 2.42), (4.55, ys[3]), color=RED, ms=12, lw=1.5, rad=0.2)
    label(ax, right + 0.35, ys[3], "✗", fs=20, color=RED, bold=True)
    box(ax, 7.9, 1.65, 2.7, 0.75, fc=PINK, ec=RED)
    label(ax, 9.25, 2.02, "102 끝남", fs=12, color=RED, bold=True)


# ── 그림 8·9. 처음 쓸 때 자리를 받아요 ─────────────────────────────
def lazy(ax, step):
    rows = TABLE[104] if step == 1 else [(p, 4 if p == 3 else s) for p, s in TABLE[104]]
    hot_rows = set(range(3, 8)) if step == 1 else {3}
    ys, right = ptable(ax, 0.9, 6.6, 104, rows, hot_rows=hot_rows)
    owner = dict(OWNER)
    if step == 2:
        owner[4] = 104
    hot = {4} if step == 2 else set()
    y0 = 3.2
    for s in range(12):
        x = 4.3 + (s % 6) * 1.25
        y = y0 + (1 - s // 6) * 1.55
        if owner[s] is None:
            ax.add_patch(Rectangle((x, y), 1.1, 0.65, fc="white", ec=RED, lw=1.6, ls="--"))
            label(ax, x + 0.55, y + 0.32, "빈 자리", fs=9.5, color=RED)
        else:
            cell(ax, x, y, 1.1, 0.65, owner[s], hot=s in hot, dim=owner[s] != 104 and s not in hot, fs=10.5)
        label(ax, x + 0.55, y - 0.22, str(s), fs=9.5, color=RED if s in hot or owner[s] is None else INK)
    label(ax, 4.3, y0 - 0.6, "실제 메모리 자리", fs=10.5, ha="left", color=INK)
    if step == 2:
        arrow(ax, (right + 0.05, ys[3]), (4.3 + 4 * 1.25 + 0.55, y0 + 1.55 + 0.7), color=RED, ms=12, lw=1.5, rad=-0.15)


# ── 그림 10. 받은 주소판을 다 더하면 실제 자리보다 커요 ─────────────
BOARD = {101: 4, 102: 3, 103: 3, 104: 8}
SEATED = {101: 2, 102: 3, 103: 3, 104: 4}


def bar(ax, y, sizes, unit, cap):
    x = 2.6
    for pid in (101, 102, 103, 104):
        n = sizes[pid]
        for k in range(n):
            over = x + unit >= 2.6 + cap * unit + 1e-6 and (x - 2.6) / unit >= cap - 1e-6
            ax.add_patch(Rectangle((x, y), unit, 0.6, fc=PINK if over else NOTE, ec=RED if over else INK, lw=1.0))
            x += unit
        label(ax, x - n * unit / 2, y + 0.85, pid, fs=9.5, color=INK)
        ax.plot([x, x], [y - 0.05, y + 0.65], color=INK, lw=2.2)
    return x


def sum_fig(ax):
    unit = 0.48
    end = bar(ax, 2.4, BOARD, unit, 12)
    label(ax, 2.4, 2.7, "받은 주소판", fs=11, ha="right")
    label(ax, end + 0.15, 2.7, "18", fs=13, ha="left", color=RED, bold=True)
    end2 = bar(ax, 0.7, SEATED, unit, 12)
    label(ax, 2.4, 1.0, "실제 자리", fs=11, ha="right")
    label(ax, end2 + 0.3, 1.0, "12", fs=13, ha="left", bold=True)
    lx = 2.6 + 12 * unit
    ax.plot([lx, lx], [0.4, 3.7], color=RED, lw=1.6, ls="--")
    label(ax, lx, 3.9, "12", fs=11, color=RED, bold=True)


if __name__ == "__main__":
    make(cells_fig, "os05-cells.svg", 7.2, 2.6, 12, 4.2)
    make(clash_fig, "os05-clash.svg", 7.2, 2.6, 12, 4.3)
    make(boards_fig, "os05-boards.svg", 7.2, 3.0, 12, 5.0)
    make(pages_fig, "os05-pages.svg", 7.2, 3.1, 12, 5.1)
    make(translate_fig, "os05-translate.svg", 7.2, 2.3, 11.2, 5.0, 1.2)
    make(owners_fig, "os05-owners.svg", 7.2, 3.6, 12, 5.6)
    make(guard_fig, "os05-guard.svg", 7.2, 2.3, 11.2, 5.0, 1.4)
    make(lambda ax: lazy(ax, 1), "os05-lazy-1.svg", 7.2, 3.4, 12, 7.6, 2.3)
    make(lambda ax: lazy(ax, 2), "os05-lazy-2.svg", 7.2, 3.4, 12, 7.6, 2.3)
    make(sum_fig, "os05-sum.svg", 7.2, 2.5, 12, 4.2)

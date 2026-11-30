"""데이터베이스 8편 그림 만들기. 실행: python lab/fig_db08.py  → docs/database/img/08/*.svg

예시는 갈래 공통 빵집 주문 일곱 건(민지·준호·서연, 단팥빵 2000원·식빵 4000원)을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 주문·로그·요청이 어디로 가는지만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("08", "database")

# 오늘 주문 일곱 건: id, 손님, 빵, 개수
ORDERS = [(1, "민지", "식빵", 1), (2, "준호", "단팥빵", 3), (3, "서연", "단팥빵", 1), (4, "민지", "식빵", 2),
          (5, "준호", "단팥빵", 4), (6, "서연", "식빵", 1), (7, "민지", "단팥빵", 2)]


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def blank(ax, x, y, w, h, s="", color=RED):
    """비어 있는 자리(점선)."""
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=color, lw=1.6, ls="--"))
    if s:
        label(ax, x + w / 2, y + h / 2, s, fs=11, color=color, bold=True)


def cross(ax, x, y, r=0.3, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def dashed(ax, a, b, color=GREY):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, color=color, lw=1.6, ls="--"))


def row_text(o):
    return f"{o[0]}  {o[1]}  {o[2]} {o[3]}"


def ledger(ax, x, top, title, n=7, hot=(), missing=0, w=2.9, h=0.48, dim=False, title_color="#222"):
    """orders 표 한 장. 1번부터 n번 주문을 위에서 아래로. missing=비어 있는 줄 수."""
    rows = n + missing
    box(ax, x - 0.15, top - rows * h - 0.2, w + 0.3, rows * h + 0.75, fc=LIGHT if dim else "white",
        ec=GREY if dim else INK, round_=False)
    label(ax, x + w / 2, top + 0.27, title, fs=11, color=title_color, bold=True)
    for k in range(1, n + 1):
        cell(ax, x, top - k * h - 0.05, w, h - 0.08, row_text(ORDERS[k - 1]), hot=k in hot, dim=dim, fs=10)
    for k in range(n + 1, rows + 1):
        blank(ax, x, top - k * h - 0.05, w, h - 0.08)
    return top - rows * h - 0.2


# ── 그림 1: 장부 컴퓨터 한 대가 고장 나면 주문이 멈춰요 ─────────────────
def down(ax):
    names = [("휴대폰", None), ("주문 화면", "101"), ("주문 처리", "102")]
    for k, (s, pid) in enumerate(names):
        x = 0.3 + k * 2.9
        cell(ax, x, 2.2, 2.3, 1.0, s, fs=11.5)
        if pid:
            label(ax, x + 1.15, 1.85, pid, fs=10, color=INK)
        if k < 2:
            arrow(ax, (x + 2.35, 2.7), (x + 2.85, 2.7), ms=14)
    # 주문 장부 컴퓨터
    box(ax, 9.0, 0.9, 3.2, 3.4, fc=PINK, ec=RED, lw=2.2)
    label(ax, 10.6, 3.85, "주문 장부 103", fs=11.5, color=RED, bold=True)
    cell(ax, 9.45, 1.3, 2.3, 0.8, "디스크", hot=True, fs=11)
    cross(ax, 10.6, 2.9, r=0.42)
    dashed(ax, (8.95 - 0.35, 2.7), (8.95, 2.7), color=RED)
    label(ax, 6.1, 0.9, "주문 못 받음", fs=12, color=RED, bold=True)


# ── 그림 2: 로그를 받아 같은 일을 따라 적어요 ──────────────────────────
def copy(ax):
    ledger(ax, 0.3, 5.0, "주 장부")
    # 로그 띠: 주문 1~7
    label(ax, 6.0, 5.27, "로그", fs=11, color=RED, bold=True)
    for k in range(7):
        cell(ax, 5.1, 4.47 - k * 0.48, 1.8, 0.4, f"주문 {k + 1}", hot=True, fs=9.5)
    arrow(ax, (3.55, 3.0), (4.95, 3.0), color=RED, ms=16, lw=2.2)
    arrow(ax, (7.05, 3.0), (8.45, 3.0), color=RED, ms=16, lw=2.2)
    ledger(ax, 8.75, 5.0, "복제본")


# ── 그림 3: 주 장부가 고장 나면 복제본이 대신 받아요 ───────────────────
def takeover(ax):
    cell(ax, 4.6, 5.0, 2.8, 0.9, "주문 처리 102", fs=11.5)
    box(ax, 0.6, 0.6, 3.6, 2.6, fc=LIGHT, ec=GREY)
    label(ax, 2.4, 2.75, "주 장부", fs=11.5, color=GREY, bold=True)
    cell(ax, 1.25, 1.0, 2.3, 0.75, "주문 1~7", dim=True, fs=10.5)
    cross(ax, 3.7, 2.7, r=0.3)
    box(ax, 7.8, 0.6, 3.6, 2.6, fc=PINK, ec=RED, lw=2.2)
    label(ax, 9.6, 2.75, "복제본", fs=11.5, color=RED, bold=True)
    label(ax, 9.6, 2.25, "새 주 장부", fs=10, color=RED)
    cell(ax, 8.45, 1.0, 2.3, 0.75, "주문 1~7", hot=True, fs=10.5)
    dashed(ax, (5.2, 4.95), (3.0, 3.3))
    arrow(ax, (6.8, 4.95), (9.0, 3.3), color=RED, ms=18, lw=2.6)
    label(ax, 3.3, 4.35, "전", fs=10.5, color=INK)
    label(ax, 8.7, 4.35, "이제", fs=10.5, color=RED, bold=True)


# ── 그림 4: 복제본이 받기 전에 답할까, 받은 다음에 답할까 ───────────────
def timeline(ax, y, title, steps, result, bad):
    label(ax, 0.3, y + 1.05, title, fs=11.5, ha="left", bold=True)
    x = 0.3
    for s, kind in steps:
        w = 2.3
        cell(ax, x, y, w, 0.75, s, hot=kind == "cut", dim=kind == "dim", fs=10.5)
        x += w + 0.25
    cell(ax, x + 0.35, y, 3.0, 0.75, result, hot=bad, fs=10.5)


def wait(ax):
    timeline(ax, 3.2, "답 먼저", [("커밋", ""), ("접수됐어요", ""), ("고장", "cut"), ("복제본에 감", "dim")],
             "복제본에 7 없음", True)
    timeline(ax, 0.6, "복제본이 받고 답", [("커밋", ""), ("복제본에 감", ""), ("고장", "cut"), ("접수됐어요", "dim")],
             "복제본에 7 있음", False)


# ── 그림 5: 쓰기는 주 장부로, 읽기는 복제본으로 ───────────────────────
def reads(ax):
    cell(ax, 0.3, 5.0, 2.9, 0.85, "주문 처리 102", fs=11)
    label(ax, 1.95, 4.35, "쓰기", fs=10.5, color=INK, ha="left")
    box(ax, 0.3, 1.2, 2.9, 2.4, fc=NOTE)
    label(ax, 1.75, 2.4, "주 장부", fs=12, bold=True)
    arrow(ax, (1.75, 4.95), (1.75, 3.7), ms=15)
    arrow(ax, (3.3, 2.4), (5.3, 2.4), ms=15)
    label(ax, 4.3, 2.8, "로그", fs=10.5, color=INK)
    box(ax, 5.4, 1.2, 2.9, 2.4, fc=NOTE)
    label(ax, 6.85, 2.4, "복제본", fs=12, bold=True)
    cell(ax, 9.3, 3.9, 3.0, 0.85, "하루 정산 104", hot=True, fs=11)
    cell(ax, 9.3, 1.0, 3.0, 0.85, "내 주문 보기", hot=True, fs=11)
    arrow(ax, (9.25, 4.2), (8.4, 3.2), color=RED, ms=15, lw=2.2)
    arrow(ax, (9.25, 1.45), (8.4, 1.75), color=RED, ms=15, lw=2.2)
    label(ax, 9.4, 2.85, "읽기", fs=11, color=RED, bold=True, ha="left")


# ── 그림 6: 복제본은 조금 늦게 따라와요 ──────────────────────────────
def lag(ax):
    bottom = ledger(ax, 0.6, 5.0, "주 장부", hot=(7,))
    cell(ax, 0.6, bottom - 1.0, 2.9, 0.7, "매출 36000", fs=11)
    ledger(ax, 6.6, 5.0, "복제본", n=6, missing=1)
    cell(ax, 6.6, bottom - 1.0, 2.9, 0.7, "매출 32000", hot=True, fs=11)
    arrow(ax, (3.75, 2.0), (6.3, 2.0), color=GREY, ms=15)
    label(ax, 5.0, 2.4, "주문 7", fs=10.5, color=INK)
    label(ax, 5.0, 1.6, "가는 중", fs=10.5, color=INK)


# ── 그림 7: 실수로 지운 것도 따라 지워요 ────────────────────────────
def empty_ledger(ax, x, top, title, hot):
    w = 2.9
    box(ax, x - 0.15, top - 3.6, w + 0.3, 3.95, fc="white", ec=RED if hot else INK, lw=2.2 if hot else 1.8,
        round_=False)
    label(ax, x + w / 2, top + 0.6, title, fs=11, color=RED if hot else "#222", bold=True)
    label(ax, x + w / 2, top - 1.6, "주문 0", fs=13, color=RED if hot else INK, bold=True)


def delete(ax):
    empty_ledger(ax, 0.6, 4.8, "주 장부", False)
    label(ax, 6.1, 5.35, "로그", fs=11, color=INK, bold=True)
    for k in range(3):
        cell(ax, 4.65, 4.55 - k * 0.5, 2.9, 0.42, f"주문 {k + 5}", dim=True, fs=9.5)
    cell(ax, 4.65, 2.8, 2.9, 0.6, "DELETE FROM orders", hot=True, fs=9.5)
    arrow(ax, (3.75, 3.1), (4.55, 3.1), color=INK, ms=14)
    arrow(ax, (7.65, 3.1), (8.45, 3.1), color=RED, ms=16, lw=2.2)
    empty_ledger(ax, 8.75, 4.8, "복제본", True)


# ── 그림 8: 백업에 실수 앞까지의 로그를 다시 적어요 ─────────────────────
def restore(ax):
    label(ax, 2.55 + 3.5 * 1.05, 4.4, "주문 로그", fs=11, bold=True)
    cell(ax, 0.3, 3.2, 2.1, 0.8, "어젯밤 백업", fs=10.5, fc=PAPER)
    for k in range(7):
        cell(ax, 2.6 + k * 1.05, 3.2, 0.95, 0.8, f"{k + 1}", fs=11)
    cell(ax, 2.6 + 7 * 1.05, 3.2, 1.9, 0.8, "DELETE", hot=True, fs=10.5)
    cross(ax, 2.6 + 7 * 1.05 + 0.95, 2.75, r=0.25)
    # 되살리기
    stop = 2.6 + 7 * 1.05 - 0.05
    ax.plot([stop, stop], [0.4, 4.3], color=RED, lw=2.4)
    label(ax, stop + 0.15, 4.45, "여기까지", fs=10.5, color=RED, ha="left", bold=True)
    label(ax, 0.3, 1.75, "되살리기", fs=11, ha="left", bold=True)
    box(ax, 0.3, 0.55, stop - 0.45, 0.85, fc=PINK, ec=RED, lw=2.0)
    label(ax, (0.3 + stop - 0.15) / 2, 0.97, "백업 + 주문 1~7", fs=11, color=RED, bold=True)


# ── 그림 9: 복제와 백업이 막아 주는 일 ──────────────────────────────
ROWS = [("고장 나면", "바로 대신 받음", "되살리는 동안 멈춤"),
        ("실수로 지우면", "따라 지움", "남아 있음"),
        ("얼마나 새것", "거의 지금", "백업한 때")]
COLS = [(0.3, 2.8), (3.15, 3.4), (6.6, 3.8)]


def versus(ax):
    for (x, w), s in zip(COLS, ["", "복제", "백업"]):
        cell(ax, x, 3.3, w, 0.7, s, fc=LIGHT, fs=11.5)
    for r, row in enumerate(ROWS):
        y = 2.5 - r * 0.85
        for (x, w), s in zip(COLS, row):
            cell(ax, x, y, w, 0.75, s, hot=r == 1, fs=10.5)


# ── 그림 10: 여덟 편이 들여다본 곳 ─────────────────────────────────
def badge(ax, x, y, n, hot=False):
    ax.add_patch(Circle((x, y), 0.26, fc=RED if hot else "white", ec=RED if hot else INK, lw=1.5, zorder=5))
    label(ax, x, y, str(n), fs=9.5, color="white" if hot else INK, bold=True, zorder=6)


def series(ax):
    box(ax, 0.3, 0.4, 8.4, 6.6, fc=PAPER)
    label(ax, 0.65, 6.6, "주문 장부 103", fs=12, ha="left", bold=True)
    cell(ax, 0.8, 5.2, 3.4, 0.8, "SQL", fs=11)
    badge(ax, 0.8, 6.0, 1)
    cell(ax, 4.6, 5.2, 3.4, 0.8, "실행 계획", fs=11)
    badge(ax, 4.6, 6.0, 4)
    for k, s in enumerate(["customers", "breads", "orders"]):
        cell(ax, 0.8 + k * 1.75, 3.5, 1.6, 0.8, s, fs=9.5)
    badge(ax, 0.8, 4.3, 2)
    cell(ax, 6.2, 3.5, 1.8, 0.8, "인덱스", fs=10.5)
    badge(ax, 6.2, 4.3, 3)
    cell(ax, 0.8, 1.8, 2.3, 0.8, "트랜잭션", fs=10.5)
    badge(ax, 0.8, 2.6, 5)
    cell(ax, 3.35, 1.8, 2.0, 0.8, "로그", fs=10.5)
    badge(ax, 3.35, 2.6, 6)
    cell(ax, 5.6, 1.8, 2.4, 0.8, "잠금", fs=10.5)
    badge(ax, 5.6, 2.6, 7)
    # 바깥: 복제본, 백업
    box(ax, 9.6, 3.9, 2.8, 1.6, fc=PINK, ec=RED, lw=2.2)
    label(ax, 11.0, 4.7, "복제본", fs=12, color=RED, bold=True)
    box(ax, 9.6, 1.1, 2.8, 1.6, fc=PINK, ec=RED, lw=2.2)
    label(ax, 11.0, 1.9, "백업", fs=12, color=RED, bold=True)
    badge(ax, 9.6, 5.5, 8, hot=True)
    badge(ax, 9.6, 2.7, 8, hot=True)
    arrow(ax, (8.8, 4.7), (9.5, 4.7), color=RED, ms=14, lw=2)
    arrow(ax, (8.8, 1.9), (9.5, 1.9), color=RED, ms=14, lw=2)


if __name__ == "__main__":
    make(down, "db08-down.svg", 12.5, 4.6, 0.5)
    make(copy, "db08-copy.svg", 12, 5.6, 1.2)
    make(takeover, "db08-takeover.svg", 12, 6.2, 0.3)
    make(wait, "db08-wait.svg", 14.6, 4.6, 0.3)
    make(reads, "db08-reads.svg", 12.6, 6.1, 0.7)
    make(lag, "db08-lag.svg", 10, 5.6, 0.1)
    make(delete, "db08-delete.svg", 12, 5.8, 0.9)
    make(restore, "db08-restore.svg", 13.2, 4.9, 0.3)
    make(versus, "db08-vs.svg", 10.7, 4.2, 0.6)
    make(series, "db08-series.svg", 12.7, 7.2, 0.2)

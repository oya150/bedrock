"""분산 시스템 8편 그림 만들기. 실행: python lab/fig_ds08.py  → docs/distributed/img/08/*.svg

예시는 갈래 공통 빵집 주문 앱. 장부1·장부2·장부3은 같은 장부를 세 벌 지니는 세 대이고 7편 끝처럼 장부3이 리더예요.
네트워크가 끊겨 {장부1}과 {장부2, 장부3} 두 쪽으로 갈린 장면을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 주문이 어디로 가는지만 뜻한다. 무엇을 가리키는 선은 화살촉 없이 그린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

OUT = outdir("08", "distributed")


def make(draw, name, w, h, y0=0.0):
    """가로 0~w, 세로 y0~h 무대."""
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cross(ax, x, y, r=0.22, color=RED, lw=3):
    ax.plot([x - r, x + r], [y - r, y + r], color=color, lw=lw)
    ax.plot([x - r, x + r], [y + r, y - r], color=color, lw=lw)


def cut(ax, x, y0, y1, text="끊김"):
    """두 쪽 사이의 끊긴 네트워크(빨간 세로 점선)."""
    ax.plot([x, x], [y0, y1], color=RED, lw=2.4, ls="--")
    label(ax, x, y1 + 0.3, text, fs=11.5, color=RED, bold=True)


def link(ax, a, b, color=GREY, lw=1.6, ls="-"):
    """장부끼리 잇는 네트워크 선(화살촉 없음)."""
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls)


def ledger(ax, x, y, name, sub="", w=2.3, h=1.1, hot=False, dim=False):
    """장부 컴퓨터 한 대. sub=그 장부에 적힌 것(한 줄)."""
    fc = PINK if hot else (LIGHT if dim else NOTE)
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.2 if hot else 1.6)
    c = RED if hot else (GREY if dim else "#222")
    if sub:
        label(ax, x + w / 2, y + h * 0.68, name, fs=11.5, color=c, bold=True)
        label(ax, x + w / 2, y + h * 0.3, sub, fs=10, color=c)
    else:
        label(ax, x + w / 2, y + h / 2, name, fs=11.5, color=c, bold=True)


def group(ax, x, y, w, h, title, hot=False, dim=False):
    ax.add_patch(Rectangle((x, y), w, h, fc="white" if not dim else PAPER, ec=RED if hot else GREY, lw=1.6,
                           ls="-" if hot else ":"))
    label(ax, x + 0.15, y + h - 0.3, title, fs=10.5, color=RED if hot else INK, ha="left", bold=hot)


# ── 그림 1: 네트워크가 끊겨 장부 세 대가 두 쪽으로 갈려요 ─────────────────
def split(ax):
    group(ax, 0.3, 0.3, 4.4, 5.0, "1대")
    group(ax, 6.3, 0.3, 6.6, 5.0, "2대")
    cell(ax, 1.15, 3.7, 2.7, 0.85, "처리1", fs=11)
    cell(ax, 9.95, 3.7, 2.7, 0.85, "처리2", fs=11)
    ledger(ax, 1.35, 0.9, "장부1")
    ledger(ax, 6.75, 0.9, "장부2")
    ledger(ax, 10.15, 0.9, "장부3", "리더")
    arrow(ax, (2.5, 3.65), (2.5, 2.1), ms=14)
    arrow(ax, (11.3, 3.65), (11.3, 2.1), ms=14)
    link(ax, (9.05, 1.45), (10.15, 1.45))
    link(ax, (3.65, 1.45), (6.75, 1.45), color=RED, lw=1.8, ls=":")
    cut(ax, 5.5, 0.3, 5.3)
    cross(ax, 5.5, 1.45)


# ── 그림 2: 양쪽이 다 받으면 식빵 1개를 둘에게 팔아요 ─────────────────────
def double(ax):
    group(ax, 0.3, 0.9, 4.4, 4.4, "1대")
    group(ax, 6.3, 0.9, 6.6, 4.4, "2대")
    cell(ax, 1.05, 3.9, 2.9, 0.75, "서연 식빵 1", hot=True, fs=11)
    cell(ax, 9.85, 3.9, 2.9, 0.75, "준호 식빵 1", hot=True, fs=11)
    arrow(ax, (2.5, 3.85), (2.5, 2.75), color=RED, ms=14, lw=2)
    arrow(ax, (11.3, 3.85), (11.3, 2.75), color=RED, ms=14, lw=2)
    ledger(ax, 1.35, 1.4, "장부1", "식빵 0")
    ledger(ax, 6.75, 1.4, "장부2", "식빵 0")
    ledger(ax, 10.15, 1.4, "장부3", "식빵 0")
    link(ax, (9.05, 1.95), (10.15, 1.95))
    cut(ax, 5.5, 0.9, 5.3)
    label(ax, 6.6, 0.4, "식빵 1개  손님 2명", fs=12, color=RED, bold=True)


# ── 그림 3: 일관성을 고르면 과반이 없는 쪽은 거절해요 ─────────────────────
def consistent(ax):
    group(ax, 0.3, 0.3, 4.4, 5.0, "1대  과반 아님", hot=True)
    group(ax, 6.3, 0.3, 6.6, 5.0, "2대  과반")
    cell(ax, 1.05, 3.9, 2.9, 0.75, "서연 식빵 1", fs=11)
    cell(ax, 9.85, 3.9, 2.9, 0.75, "준호 식빵 1", fs=11)
    arrow(ax, (2.5, 3.85), (2.5, 2.25), ms=14)
    arrow(ax, (11.3, 3.85), (11.3, 2.25), ms=14)
    ledger(ax, 1.35, 1.1, "장부1", "식빵 1", hot=True)
    ledger(ax, 6.75, 1.1, "장부2", "식빵 0")
    ledger(ax, 10.15, 1.1, "장부3", "리더  식빵 0")
    link(ax, (9.05, 1.65), (10.15, 1.65))
    cut(ax, 5.5, 0.3, 5.3)
    label(ax, 2.5, 0.65, "거절", fs=12.5, color=RED, bold=True)
    label(ax, 11.3, 0.65, "접수", fs=12.5, color=INK, bold=True)


# ── 그림 4: 가용성을 고르면 다시 이어진 다음 맞춰야 해요 ──────────────────
def merge(ax):
    label(ax, 0.3, 6.55, "끊긴 동안", fs=11.5, ha="left", bold=True)
    ledger(ax, 0.6, 4.9, "장부1", "서연 식빵 1", w=3.2)
    ledger(ax, 6.2, 4.9, "장부2  장부3", "준호 식빵 1", w=3.6)
    cut(ax, 5.0, 4.75, 6.15, text="")
    arrow(ax, (2.2, 4.8), (4.3, 3.35), ms=15)
    arrow(ax, (8.0, 4.8), (5.9, 3.35), ms=15)
    label(ax, 7.85, 3.85, "다시 이어짐", fs=10.5, color=INK, ha="left")
    box(ax, 3.0, 0.4, 4.2, 2.85, fc="white", ec=INK, round_=False)
    label(ax, 5.1, 2.9, "합친 장부", fs=11.5, bold=True)
    cell(ax, 3.3, 1.95, 3.6, 0.6, "서연 식빵 1", fs=10.5)
    cell(ax, 3.3, 1.3, 3.6, 0.6, "준호 식빵 1", fs=10.5)
    cell(ax, 3.3, 0.6, 3.6, 0.6, "식빵 1개  주문 2개", hot=True, fs=10.5)
    label(ax, 7.5, 0.9, "하나 취소", fs=12, color=RED, bold=True, ha="left")


# ── 그림 5: CAP의 세 글자 ──────────────────────────────────────────
def cap(ax):
    cards = [("C", "일관성", "모두 같은 최신 값"), ("A", "가용성", "살아 있으면 답함"), ("P", "분할", "끊겨도 버팀")]
    for k, (ch, name, sub) in enumerate(cards):
        x = 0.4 + k * 3.9
        on = k < 2
        box(ax, x, 0.5, 3.4, 2.6, fc=NOTE if on else LIGHT, ec=INK if on else GREY)
        label(ax, x + 1.7, 2.45, ch, fs=20, color=INK if on else GREY, bold=True)
        label(ax, x + 1.7, 1.6, name, fs=12, color="#222" if on else GREY, bold=True)
        label(ax, x + 1.7, 1.0, sub, fs=10, color=INK if on else GREY)
    # 갈라지면 C와 A 가운데 하나
    ax.plot([0.4, 0.4, 7.7, 7.7], [3.35, 3.65, 3.65, 3.35], color=RED, lw=2.2)
    label(ax, 4.05, 4.0, "갈라지면 하나만", fs=12, color=RED, bold=True)
    label(ax, 9.65, 3.55, "피할 수 없음", fs=11, color=INK)


# ── 그림 6: 두 길 나란히 ───────────────────────────────────────────
ROWS = [("작은 쪽 손님", "거절", "받음"),
        ("보이는 값", "늘 최신", "잠깐 옛 값"),
        ("다시 이어지면", "할 일 없음", "맞추기")]
COLS = [(0.3, 3.0), (3.4, 3.0), (6.5, 3.0)]


def versus(ax):
    for (x, w), s in zip(COLS, ["", "일관성", "가용성"]):
        cell(ax, x, 3.3, w, 0.7, s, fc=LIGHT, fs=11.5)
    for r, row in enumerate(ROWS):
        y = 2.5 - r * 0.85
        for (x, w), s in zip(COLS, row):
            cell(ax, x, y, w, 0.75, s, hot=r == 2, fs=10.5)


# ── 그림 7: 한 앱 안에서도 데이터마다 달리 골라요 ─────────────────────
def app(ax):
    # 휴대폰 화면
    box(ax, 0.5, 0.3, 4.6, 6.4, fc="white", ec=INK, lw=2)
    ax.add_patch(Rectangle((0.7, 5.8), 4.2, 0.6, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, 2.8, 6.1, "동네 빵집", fs=11.5, bold=True)
    ax.add_patch(Rectangle((0.8, 4.6), 4.0, 0.85, fc=NOTE, ec=INK, lw=1.2))
    label(ax, 1.0, 5.02, "단팥빵", fs=11, ha="left")
    label(ax, 4.6, 5.02, "2000", fs=11, ha="right")
    ax.add_patch(Rectangle((0.8, 3.0), 4.0, 1.4, fc=NOTE, ec=INK, lw=1.2))
    label(ax, 1.0, 3.95, "식빵", fs=11, ha="left")
    label(ax, 4.6, 3.95, "4000", fs=11, ha="right")
    label(ax, 1.0, 3.4, "1개 남음", fs=10, ha="left", color=INK)
    ax.add_patch(Rectangle((1.1, 0.9), 3.4, 0.9, fc=PINK, ec=RED, lw=2.2))
    label(ax, 2.8, 1.35, "주문하기", fs=12, color=RED, bold=True)
    # 이름표 (가리키는 선은 화살촉 없이)
    ax.plot([4.85, 6.4], [4.4, 4.4], color=INK, lw=1.4)
    cell(ax, 6.5, 3.95, 3.6, 0.9, "메뉴 보기  가용성", fs=11)
    ax.plot([4.55, 6.4], [1.35, 1.35], color=RED, lw=1.8)
    cell(ax, 6.5, 0.9, 3.6, 0.9, "주문하기  일관성", hot=True, fs=11)


# ── 그림 8: 여덟 편 ────────────────────────────────────────────────
EIGHT = ["모름", "멱등 키", "샤딩", "쿼럼", "논리 시계", "하트비트", "합의", "CAP"]


def badge(ax, x, y, n, hot=False):
    ax.add_patch(Circle((x, y), 0.28, fc=RED if hot else "white", ec=RED if hot else INK, lw=1.5, zorder=5))
    label(ax, x, y, str(n), fs=10, color="white" if hot else INK, bold=True, zorder=6)


def series(ax):
    for k, s in enumerate(EIGHT):
        r, c = divmod(k, 4)
        x, y = 0.3 + c * 3.1, 2.0 - r * 1.6
        hot = k == 7
        cell(ax, x, y, 2.7, 1.0, s, hot=hot, fs=11.5)
        badge(ax, x, y + 1.0, k + 1, hot=hot)


if __name__ == "__main__":
    make(split, "ds08-split.svg", 13.2, 5.9, 0.0)
    make(double, "ds08-double.svg", 13.2, 5.9, 0.0)
    make(consistent, "ds08-consistent.svg", 13.2, 5.9, 0.0)
    make(merge, "ds08-merge.svg", 10.2, 6.9, 0.2)
    make(cap, "ds08-cap.svg", 12.1, 4.4, 0.3)
    make(versus, "ds08-vs.svg", 9.8, 4.2, 0.6)
    make(app, "ds08-app.svg", 10.4, 6.9, 0.1)
    make(series, "ds08-series.svg", 12.4, 3.4, 0.2)

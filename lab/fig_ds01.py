"""분산 시스템 1편 그림 만들기. 실행: python lab/fig_ds01.py  → docs/distributed/img/01/*.svg

예시는 갈래 공통 빵집 주문 앱이다. 주문 처리(102)가 결제 서버에 민지의 식빵값 4000원을 부탁한다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
화살표는 요청과 답이 가는 길만 뜻한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("01", "distributed")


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


def dashed(ax, a, b, color=GREY, ms=13):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=color, lw=1.6, ls="--"))


def line(ax, a, b, color=INK, lw=2):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw)


# ── 그림 1: 한 컴퓨터 안에서 함수를 부르면 답은 둘 중 하나 ─────────────
def local(ax):
    box(ax, 0.3, 0.3, 8.4, 4.0, fc="white", ec=INK)
    label(ax, 4.5, 3.9, "컴퓨터 한 대", fs=12, bold=True)
    cell(ax, 0.8, 2.3, 2.6, 1.0, "주문 처리 102", fs=11)
    cell(ax, 5.6, 2.3, 2.3, 1.0, "pay()", fs=12)
    arrow(ax, (3.5, 3.05), (5.5, 3.05), ms=15)
    arrow(ax, (5.5, 2.55), (3.5, 2.55), ms=15)
    label(ax, 4.5, 2.1, "답", fs=11, color=INK)
    cell(ax, 2.6, 0.75, 1.7, 0.75, "결제됨", fs=11)
    cell(ax, 4.7, 0.75, 1.7, 0.75, "오류", fs=11)
    label(ax, 4.5, 1.12, "/", fs=12, color=INK)


# ── 그림 2: 결제 서버는 네트워크 너머 다른 컴퓨터에 있어요 ─────────────
def remote(ax):
    box(ax, 0.3, 0.6, 3.6, 3.0, fc="white", ec=INK)
    label(ax, 2.1, 3.2, "컴퓨터 1", fs=11.5, bold=True)
    cell(ax, 0.75, 1.5, 2.7, 1.0, "주문 처리 102", fs=11)
    box(ax, 9.1, 0.6, 3.6, 3.0, fc="white", ec=INK)
    label(ax, 10.9, 3.2, "컴퓨터 2", fs=11.5, bold=True)
    cell(ax, 9.55, 1.5, 2.7, 1.0, "결제 서버", fs=11.5)
    # 네트워크 띠
    ax.add_patch(Rectangle((4.4, 0.4), 4.2, 3.4, fc=LIGHT, ec=GREY, lw=1.2, ls="--"))
    label(ax, 6.5, 3.4, "네트워크", fs=11.5, color=INK, bold=True)
    arrow(ax, (3.55, 2.25), (9.45, 2.25), color=RED, ms=16, lw=2.4)
    label(ax, 6.5, 2.6, "민지 4000", fs=11, color=RED, bold=True)
    arrow(ax, (9.45, 1.65), (3.55, 1.65), ms=16, lw=2)
    label(ax, 6.5, 1.25, "결제됨", fs=11, color=INK)


# ── 그림 3: 네트워크 너머로 부르면 셋째 답 "모름"이 생겨요 ──────────────
def three(ax):
    label(ax, 2.0, 4.2, "한 컴퓨터 안", fs=12, bold=True)
    cell(ax, 0.6, 2.9, 2.8, 0.85, "결제됨", fs=11.5)
    cell(ax, 0.6, 1.8, 2.8, 0.85, "오류", fs=11.5)
    line(ax, (4.4, 0.6), (4.4, 4.5), color=GREY, lw=1.2)
    label(ax, 6.8, 4.2, "네트워크 너머", fs=12, bold=True)
    cell(ax, 5.4, 2.9, 2.8, 0.85, "결제됨", fs=11.5)
    cell(ax, 5.4, 1.8, 2.8, 0.85, "오류", fs=11.5)
    cell(ax, 5.4, 0.7, 2.8, 0.85, "모름", hot=True, fs=12)


# ── 그림 4: 답이 없는 까닭 셋은 주문 처리 쪽에서 똑같아 보여요 ──────────
def why(ax):
    label(ax, 3.55, 7.6, "102가 본 것", fs=11, color=RED, bold=True)
    label(ax, 12.6, 7.6, "결제 서버 장부", fs=11, bold=True)
    rows = [("요청 사라짐", "lost_req", "결제 안 함"),
            ("답 사라짐", "lost_ans", "4000 결제"),
            ("아직 처리 중", "slow", "결제하는 중")]
    for k, (title, kind, result) in enumerate(rows):
        y = 5.6 - k * 2.4
        label(ax, 0.2, y + 0.95, title, fs=11.5, ha="left", bold=True)
        cell(ax, 2.6, y, 1.9, 0.75, "102", fs=11)
        label(ax, 3.55, y - 0.35, "답 없음", fs=10.5, color=RED, bold=True)
        cell(ax, 9.3, y, 2.2, 0.75, "결제 서버", fs=10.5)
        cell(ax, 11.7, y, 1.8, 0.75, result, fs=10, hot=False)
        ry, ay = y + 0.55, y + 0.2
        if kind == "lost_req":
            arrow(ax, (4.6, ry), (6.7, ry), ms=13, lw=1.8, style="-")
            cross(ax, 6.9, ry)
        else:
            arrow(ax, (4.6, ry), (9.2, ry), ms=13, lw=1.8)
        if kind == "lost_ans":
            arrow(ax, (9.2, ay), (7.1, ay), ms=13, lw=1.8, style="-")
            cross(ax, 6.9, ay)
        if kind == "slow":
            label(ax, 8.2, ay - 0.05, "· · ·", fs=13, color=GREY, bold=True)


# ── 그림 5: 타임아웃 0.5초. 그 안에 오면 받고 넘으면 모름 ───────────────
def timeout(ax):
    x0, sx = 3.0, 8.0           # 0초 위치, 1초 길이
    line(ax, (x0, 0.8), (x0 + sx * 1.1, 0.8), color=INK, lw=1.5)
    for t in (0, 0.5, 1.0):
        line(ax, (x0 + sx * t, 0.7), (x0 + sx * t, 0.9), color=INK, lw=1.5)
        label(ax, x0 + sx * t, 0.35, f"{t:g}초", fs=10.5, color=INK)
    tx = x0 + sx * 0.5
    ax.plot([tx, tx], [0.9, 4.1], color=RED, lw=2, ls="--")
    label(ax, tx, 4.4, "타임아웃", fs=11.5, color=RED, bold=True)
    # 답이 0.3초에 오는 줄
    label(ax, 0.3, 3.1, "답 0.3초", fs=11, ha="left", bold=True)
    ax.add_patch(Rectangle((x0, 2.85), sx * 0.3, 0.5, fc=NOTE, ec=INK, lw=1.2))
    label(ax, x0 + sx * 0.3 + 0.2, 3.1, "결제됨", fs=11, ha="left")
    # 답이 0.8초에 오는 줄
    label(ax, 0.3, 1.75, "답 0.8초", fs=11, ha="left", bold=True)
    ax.add_patch(Rectangle((x0, 1.5), sx * 0.5, 0.5, fc=NOTE, ec=INK, lw=1.2))
    ax.add_patch(Rectangle((tx, 1.5), sx * 0.3, 0.5, fc=LIGHT, ec=GREY, lw=1.2, ls="--"))
    label(ax, tx + 0.15, 2.3, "모름", fs=11.5, color=RED, bold=True, ha="left")


# ── 그림 6: 파이썬 흉내. 102는 0.5초에 떠났고 결제는 0.8초에 됐어요 ────
def demo(ax):
    x0, sx = 3.2, 7.0
    lanes = [(3.4, "주문 처리 102"), (1.2, "결제 서버")]
    for y, name in lanes:
        label(ax, 0.3, y, name, fs=11.5, ha="left", bold=True)
        line(ax, (x0, y), (x0 + sx * 1.15, y), color=GREY, lw=1.5)
    for t in (0, 0.5, 0.8):
        label(ax, x0 + sx * t, 0.25, f"{t:g}초", fs=10.5, color=INK)
        ax.plot([x0 + sx * t, x0 + sx * t], [0.55, 3.9], color=GREY, lw=0.8, ls=":")
    # 요청
    arrow(ax, (x0, 3.3), (x0 + 0.6, 1.35), ms=14, lw=1.8)
    label(ax, x0 + 0.75, 2.5, "민지 4000", fs=10.5, ha="left")
    # 102가 모름을 적음
    t5 = x0 + sx * 0.5
    cell(ax, t5 - 0.65, 3.05, 1.3, 0.7, "모름", hot=True, fs=11.5)
    # 결제 서버가 0.8초에 결제
    t8 = x0 + sx * 0.8
    cell(ax, t8 - 1.0, 0.85, 2.0, 0.7, "4000 결제", hot=True, fs=11)
    # 답은 떠난 102에 닿지 못함
    dashed(ax, (t8 + 0.3, 1.6), (t8 + 0.9, 3.25))
    cross(ax, t8 + 1.0, 3.4, r=0.18, color=GREY, lw=2.2)


# ── 그림 7: 실패로 적고 다시 주문하면 두 번 결제돼요 ────────────────────
def double(ax):
    steps = ["결제 요청", "타임아웃", "실패로 알림", "다시 주문"]
    for k, s in enumerate(steps):
        y = 4.3 - k * 1.2
        cell(ax, 0.3, y, 2.8, 0.8, f"{k + 1}  {s}", fs=11)
        if k < 3:
            arrow(ax, (1.7, y - 0.02), (1.7, y - 0.38), ms=11, lw=1.5)
    box(ax, 6.2, 0.7, 4.8, 4.6, fc="white", ec=INK, round_=False)
    label(ax, 8.6, 4.85, "결제 서버 장부", fs=11.5, bold=True)
    cell(ax, 6.6, 3.5, 4.0, 0.75, "민지 4000", hot=True, fs=11)
    cell(ax, 6.6, 2.55, 4.0, 0.75, "민지 4000", hot=True, fs=11)
    line(ax, (6.6, 2.2), (10.6, 2.2), color=INK, lw=1.5)
    label(ax, 7.2, 1.6, "합", fs=11.5, ha="left")
    label(ax, 10.4, 1.6, "8000", fs=13, color=RED, bold=True, ha="right")
    arrow(ax, (3.2, 4.7), (6.5, 3.9), color=GREY, ms=13, lw=1.5)
    arrow(ax, (3.2, 0.8), (6.5, 2.9), color=GREY, ms=13, lw=1.5, rad=0.15)
    label(ax, 4.8, 4.65, "첫 요청", fs=10.5, color=INK)
    label(ax, 4.9, 1.05, "둘째 요청", fs=10.5, color=INK)


# ── 그림 8: 트랜잭션은 장부 안의 일만 되돌려요 ─────────────────────────
def tx(ax):
    box(ax, 0.3, 0.5, 6.6, 4.0, fc="white", ec=INK)
    label(ax, 3.6, 4.1, "주문 장부 103", fs=12, bold=True)
    ax.add_patch(Rectangle((0.8, 1.0), 5.6, 2.6, fc="none", ec=INK, lw=1.6, ls="--"))
    label(ax, 3.6, 3.3, "트랜잭션", fs=11, color=INK)
    cell(ax, 1.1, 1.4, 2.4, 0.85, "주문 적기", dim=True, fs=11)
    cell(ax, 3.7, 1.4, 2.4, 0.85, "재고 줄이기", dim=True, fs=11)
    cell(ax, 2.5, -0.55, 2.2, 0.7, "ROLLBACK", fs=11)
    arrow(ax, (3.6, 0.2), (3.6, 1.3), ms=14, lw=1.8)
    box(ax, 8.6, 0.5, 3.6, 4.0, fc="white", ec=INK)
    label(ax, 10.4, 4.1, "결제 서버", fs=12, bold=True)
    cell(ax, 9.0, 1.4, 2.8, 0.85, "4000 결제", hot=True, fs=11)
    label(ax, 10.4, 2.75, "그대로", fs=11.5, color=RED, bold=True)


# ── 그림 9: 결제 칸에 셋째 상태 "확인 중"을 두고 나중에 물어요 ─────────
def states(ax):
    box(ax, 0.3, 0.5, 4.6, 4.3, fc="white", ec=INK, round_=False)
    label(ax, 2.6, 4.4, "민지 주문 결제 칸", fs=11.5, bold=True)
    cell(ax, 0.8, 3.0, 3.6, 0.8, "결제됨", fs=11.5)
    cell(ax, 0.8, 2.0, 3.6, 0.8, "실패", fs=11.5)
    cell(ax, 0.8, 1.0, 3.6, 0.8, "확인 중", hot=True, fs=12)
    cell(ax, 8.4, 1.9, 3.0, 1.0, "결제 서버", fs=11.5)
    arrow(ax, (4.5, 1.55), (8.3, 2.25), color=RED, ms=16, lw=2.2)
    label(ax, 6.2, 1.35, "물어봄", fs=11, color=RED, bold=True)
    arrow(ax, (8.3, 2.65), (4.5, 3.4), ms=15, lw=1.8)
    label(ax, 6.6, 3.4, "4000 받았음", fs=11, color=INK)


if __name__ == "__main__":
    make(local, "ds01-local.svg", 9.0, 4.6, 0.0)
    make(remote, "ds01-remote.svg", 13.0, 4.0, 0.2)
    make(three, "ds01-three.svg", 8.8, 4.6, 0.4)
    make(why, "ds01-why.svg", 13.8, 8.0, 0.4)
    make(timeout, "ds01-timeout.svg", 12.4, 4.8, 0.0)
    make(demo, "ds01-demo.svg", 12.4, 4.2, 0.0)
    make(double, "ds01-double.svg", 11.4, 5.5, 0.3)
    make(tx, "ds01-tx.svg", 12.5, 4.6, -0.8)
    make(states, "ds01-states.svg", 11.8, 5.0, 0.3)

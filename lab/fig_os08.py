"""운영체제 8편 그림 만들기. 실행: python lab/fig_os08.py  → docs/os/img/08/*.svg

예시는 빵집 서버 한 대(코어 2개)의 주문 화면(101)이 손님 연결 A, B, C를 다루는 장면이다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
시간 막대의 길이는 기다림이 일보다 길다는 것만 보이려고 고른 예시 길이다. 잰 값이 아니다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("08", "os")


def make(draw, name, y0, y1, w=12, inch=7.2):
    """가로 0~w, 세로 y0~y1 만 남겨 그린다."""
    fig, ax = canvas(inch, inch / w * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def phone(ax, x, y, name, hot=False, w=0.9, h=1.3):
    """손님 휴대폰. 아래에 이름."""
    box(ax, x, y, w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.6)
    ax.plot([x + w * 0.35, x + w * 0.65], [y + 0.12, y + 0.12], color=RED if hot else INK, lw=1.4)
    label(ax, x + w / 2, y + h / 2 + 0.05, name, fs=12, color=RED if hot else "#222", bold=hot)


def seg(ax, x0, x1, y, kind, h=0.5, hot=False, s=None, fs=10):
    """시간 막대 한 토막. kind: work=일, wait=기다림, idle=놂, queue=차례 기다림."""
    if x1 - x0 <= 0:
        return
    if kind == "work":
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=PINK if hot else NOTE, ec=RED if hot else INK, lw=2 if hot else 1.2))
        c = RED if hot else "#222"
    elif kind == "wait":
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc=PINK if hot else LIGHT, ec=RED if hot else GREY, lw=1.6 if hot else 1.0))
        c = RED if hot else INK
    else:  # idle, queue: 점선 빈 칸
        ax.add_patch(Rectangle((x0, y), x1 - x0, h, fc="white", ec=RED if hot else GREY, lw=1.6 if hot else 1.0, ls="--"))
        c = RED if hot else INK
    if s:
        label(ax, (x0 + x1) / 2, y + h / 2, s, fs=fs, color=c, bold=hot and kind == "work")


def time_axis(ax, x0, x1, y):
    arrow(ax, (x0, y), (x1, y), color=GREY, lw=1.2, ms=10)
    label(ax, x1, y - 0.28, "시간", fs=9.5, color=INK, ha="right")


# ── 그림 1. 주문 화면 하나에 손님 연결 셋 ─────────────────────────
def scene(ax):
    orders = [("A", "단팥빵 2개"), ("B", "식빵 1개"), ("C", "단팥빵 1개")]
    for k, (n, o) in enumerate(orders):
        y = 4.6 - k * 1.85
        phone(ax, 0.6, y, n)
        label(ax, 1.7, y + 0.65, o, fs=10.5, ha="left", color=INK)
        arrow(ax, (3.2, y + 0.65), (6.55, 2.95 + (1 - k) * 0.55), color=RED, lw=2, ms=14)
    label(ax, 1.05, 6.35, "손님", fs=11, color=INK)
    box(ax, 6.3, 0.5, 5.3, 5.5, fc="white")
    label(ax, 8.95, 6.35, "빵집 서버", fs=11, color=INK)
    box(ax, 6.7, 2.3, 4.5, 1.9, fc=PINK, ec=RED, lw=2.2)
    label(ax, 8.95, 3.6, "101 주문 화면", fs=12.5, color=RED, bold=True)
    cell(ax, 8.45, 2.55, 1.0, 0.5, "80", hot=True, fs=11)
    for k, s in enumerate(["102 주문 처리", "103 주문 장부", "104 하루 정산"]):
        cell(ax, 6.7 + k * 1.53, 4.75, 1.45, 0.75, s.split()[0], dim=True, fs=10.5)
    label(ax, 8.95, 1.4, "코어 2", fs=11, color=INK)


# ── 그림 2. 손님 한 명을 맡는 동안 코어가 노는 시간 ────────────────
WAIT_A = [(0.0, 3.0, "wait", "주문 기다림"), (3.0, 3.5, "work", "일"), (3.5, 6.5, "wait", "102 답 기다림"),
          (6.5, 7.0, "work", "일")]


def waiting(ax):
    X, S = 1.8, 1.35
    label(ax, 1.55, 3.05, "101", fs=11, ha="right", color=INK)
    label(ax, 1.55, 1.75, "코어", fs=11, ha="right", color=INK)
    for a, b, kind, s in WAIT_A:
        seg(ax, X + a * S, X + b * S, 2.8, kind, s=s, hot=kind == "wait", fs=10)
        seg(ax, X + a * S, X + b * S, 1.5, "work" if kind == "work" else "idle", s="놂" if kind == "wait" else "일",
            hot=kind == "wait", fs=10)
    time_axis(ax, X, X + 7.3 * S, 1.05)


# ── 그림 3. 읽을 게 없으면 커널이 재우고 오면 깨워요 ─────────────────
def kernel_panel(ax, x0, woke):
    box(ax, x0, 0.4, 5.4, 5.0, fc="white")
    label(ax, x0 + 2.7, 5.75, "데이터 도착" if woke else "읽기 부탁", fs=11.5, color=INK, bold=True)
    label(ax, x0 + 5.1, 0.75, "커널", fs=10.5, ha="right", color=INK)
    label(ax, x0 + 0.3, 4.85, "코어", fs=10.5, ha="left", color=INK)
    cell(ax, x0 + 1.3, 4.6, 1.5, 0.55, "102", fs=11)
    cell(ax, x0 + 3.0, 4.6, 1.5, 0.55, "104", fs=11)
    label(ax, x0 + 0.3, 3.45, "차례 줄", fs=10.5, ha="left", color=INK)
    ax.add_patch(Rectangle((x0 + 1.3, 3.15), 3.6, 0.6, fc="white", ec=GREY, lw=1.0, ls="--"))
    cell(ax, x0 + 1.4, 3.2, 1.0, 0.5, "103", fs=10.5)
    label(ax, x0 + 0.3, 1.95, "잠든 곳", fs=10.5, ha="left", color=INK)
    ax.add_patch(Rectangle((x0 + 1.3, 1.65), 3.6, 0.6, fc="white", ec=GREY, lw=1.0, ls="--"))
    if woke:
        cell(ax, x0 + 2.5, 3.2, 1.0, 0.5, "101", hot=True, fs=10.5)
        arrow(ax, (x0 + 3.0, 2.0), (x0 + 3.0, 3.15), color=RED, lw=2, ms=13)
        label(ax, x0 + 2.7, 0.85, "손님 A 주문", fs=10.5, color=RED)
        arrow(ax, (x0 + 2.7, 1.05), (x0 + 2.95, 1.6), color=RED, lw=1.6, ms=11)
    else:
        cell(ax, x0 + 1.4, 1.7, 1.0, 0.5, "101", hot=True, fs=10.5)
        label(ax, x0 + 2.55, 1.95, "손님 A 기다림", fs=10, ha="left", color=RED)


def sleep(ax):
    kernel_panel(ax, 0.3, False)
    kernel_panel(ax, 6.3, True)


# ── 그림 4. 스레드 하나와 스레드 셋 ────────────────────────────────
def rows(ax, ytop, plan, S=0.95, X=1.6):
    """plan: 손님마다 [(시작, 끝, kind, hot)]."""
    for k, (n, parts) in enumerate(plan):
        y = ytop - k * 0.7
        label(ax, X - 0.25, y + 0.25, n, fs=11, ha="right", color=INK)
        for a, b, kind, hot in parts:
            seg(ax, X + a * S, X + b * S, y, kind, h=0.5, hot=hot,
                s={"work": "일", "wait": "기다림", "queue": "차례"}[kind] if b - a >= 0.5 else None, fs=9.5)
    return X


ONE = [("A", [(0, 3, "wait", False), (3, 3.5, "work", False)]),
       ("B", [(0, 3.5, "queue", True), (3.5, 6.5, "wait", False), (6.5, 7, "work", False)]),
       ("C", [(0, 7, "queue", True), (7, 10, "wait", False), (10, 10.5, "work", False)])]
THREE = [("A", [(0, 3, "wait", False), (3, 3.5, "work", False)]),
         ("B", [(0, 3.1, "wait", False), (3.1, 3.6, "work", False)]),
         ("C", [(0, 3.2, "wait", False), (3.2, 3.7, "work", False)])]


def one_vs_three(ax):
    label(ax, 0.3, 6.55, "스레드 1", fs=11.5, ha="left", bold=True)
    X = rows(ax, 5.6, ONE)
    ax.plot([X + 10.5 * 0.95] * 2, [4.1, 6.3], color=RED, lw=1.8)
    label(ax, X + 10.5 * 0.95, 6.5, "끝", fs=10.5, color=RED, bold=True)
    label(ax, 0.3, 3.35, "스레드 3", fs=11.5, ha="left", bold=True)
    rows(ax, 2.4, THREE)
    ax.plot([X + 3.7 * 0.95] * 2, [0.9, 3.1], color=RED, lw=1.8)
    label(ax, X + 3.7 * 0.95, 3.3, "끝", fs=10.5, color=RED, bold=True)
    time_axis(ax, X, X + 10.9 * 0.95, 0.6)


# ── 그림 5. 연결 8개에 스레드 8개 ──────────────────────────────────
def many(ax):
    names = "ABCDEFGH"
    for k, n in enumerate(names):
        x = 0.5 + k * 1.4
        working = k == 2
        cell(ax, x + 0.2, 4.6, 0.8, 0.55, n, fs=11)
        ax.plot([x + 0.6, x + 0.6], [4.6, 4.05], color=GREY, lw=1.2)
        cell(ax, x, 3.3, 1.2, 0.7, "일" if working else "잠", hot=not working, fs=11)
        ax.add_patch(Rectangle((x + 0.1, 2.0), 1.0, 1.0, fc=PINK if not working else NOTE,
                               ec=RED if not working else INK, lw=1.4, hatch="///" if not working else None))
    label(ax, 0.2, 4.87, "연결", fs=10.5, ha="right", color=INK)
    label(ax, 0.2, 3.65, "스레드", fs=10.5, ha="right", color=INK)
    label(ax, 0.2, 2.5, "메모리", fs=10.5, ha="right", color=INK)
    label(ax, 6.0, 1.45, "스레드 8   일 1   잠 7", fs=12, color=RED, bold=True)


# ── 그림 6. 이벤트 루프: 준비된 연결만 처리하고 다시 물어요 ──────────
def loop(ax):
    label(ax, 1.2, 6.05, "연결", fs=11, color=INK)
    for k, n in enumerate("ABCDE"):
        cell(ax, 0.6, 5.0 - k * 0.85, 1.2, 0.6, n, hot=n in "BD", fs=12)
    box(ax, 3.0, 1.0, 2.6, 4.8, fc="white")
    label(ax, 4.3, 6.05, "커널", fs=11, color=INK)
    for k, n in enumerate("ABCDE"):
        ax.plot([1.85, 2.95], [5.3 - k * 0.85, 3.4], color=RED if n in "BD" else GREY, lw=1.6 if n in "BD" else 1.0)
    label(ax, 4.3, 3.4, "준비된 것\nB, D", fs=11.5, color=RED, bold=True)
    # 루프
    label(ax, 9.0, 6.05, "101 스레드 1", fs=11, color=INK)
    steps = [("묻기", 5.0, False), ("B 처리", 3.6, True), ("D 처리", 2.2, True)]
    for s, y, hot in steps:
        cell(ax, 7.9, y, 2.2, 0.75, s, hot=hot, fs=12)
    arrow(ax, (9.0, 4.95), (9.0, 4.4), ms=12)
    arrow(ax, (9.0, 3.55), (9.0, 3.0), ms=12)
    arrow(ax, (10.15, 2.55), (10.15, 5.35), rad=0.6, ms=13, color=INK)
    label(ax, 11.45, 3.95, "다시", fs=10.5, color=INK)
    arrow(ax, (7.85, 5.4), (5.7, 4.6), color=INK, lw=1.6, ms=12)
    arrow(ax, (5.7, 3.3), (7.85, 3.95), color=RED, lw=2, ms=13)


# ── 그림 7. 스레드 하나로 셋의 기다림을 겹쳐요 ─────────────────────
def loop_time(ax):
    S, X = 0.95, 1.9
    plan = [("A", 0, 3.0), ("B", 0, 3.1), ("C", 0, 3.2)]
    for k, (n, a, b) in enumerate(plan):
        y = 4.2 - k * 0.7
        label(ax, X - 0.25, y + 0.25, n, fs=11, ha="right", color=INK)
        seg(ax, X + a * S, X + b * S, y, "wait", s="기다림", fs=9.5)
    y = 1.6
    label(ax, X - 0.25, y + 0.25, "스레드 1", fs=11, ha="right", color=INK)
    for n, a in [("A", 3.0), ("B", 3.5), ("C", 4.0)]:
        seg(ax, X + a * S, X + (a + 0.5) * S, y, "work", hot=True, s=n, fs=10.5)
    seg(ax, X, X + 3.0 * S, y, "idle", s="묻고 잠", fs=9.5)
    ax.plot([X + 4.5 * S] * 2, [1.3, 4.9], color=RED, lw=1.8)
    label(ax, X + 4.5 * S, 5.1, "끝", fs=10.5, color=RED, bold=True)
    time_axis(ax, X, X + 10.9 * S, 0.95)


# ── 그림 8. 루프 안의 긴 일은 모두를 세워요 ────────────────────────
def stuck(ax):
    S, X = 0.95, 2.0
    label(ax, 0.3, 5.6, "루프에서 다 함", fs=11.5, ha="left", bold=True)
    label(ax, X - 0.25, 4.85, "스레드 1", fs=10.5, ha="right", color=INK)
    seg(ax, X, X + 0.6 * S, 4.6, "work", s="A", fs=10.5)
    seg(ax, X + 0.6 * S, X + 6.6 * S, 4.6, "work", s="B 긴 일", hot=True, fs=10.5)
    seg(ax, X + 6.6 * S, X + 7.2 * S, 4.6, "work", s="C", fs=10.5)
    label(ax, X - 0.25, 4.05, "C", fs=10.5, ha="right", color=INK)
    seg(ax, X + 1.0 * S, X + 6.6 * S, 3.8, "queue", s="차례", hot=True, fs=10)
    label(ax, 0.3, 2.85, "긴 일은 넘김", fs=11.5, ha="left", bold=True)
    label(ax, X - 0.25, 2.1, "스레드 1", fs=10.5, ha="right", color=INK)
    seg(ax, X, X + 0.6 * S, 1.85, "work", s="A", fs=10.5)
    seg(ax, X + 0.6 * S, X + 1.0 * S, 1.85, "work", fs=10.5)
    seg(ax, X + 1.0 * S, X + 1.6 * S, 1.85, "work", s="C", hot=True, fs=10.5)
    label(ax, X - 0.25, 1.3, "다른 스레드", fs=10.5, ha="right", color=INK)
    seg(ax, X + 1.0 * S, X + 7.0 * S, 1.05, "work", s="B 긴 일", fs=10.5)
    arrow(ax, (X + 0.8 * S, 1.85), (X + 1.15 * S, 1.58), color=INK, lw=1.4, ms=10)
    time_axis(ax, X, X + 8.5 * S, 0.55)


# ── 그림 9. 운영체제 갈래 1~8편이 본 곳 ───────────────────────────
def badge(ax, x, y, n, hot=False):
    ax.add_patch(Rectangle((x - 0.22, y - 0.22), 0.44, 0.44, fc=RED if hot else INK, ec="none"))
    label(ax, x, y, str(n), fs=10, color="white", bold=True)


def series(ax):
    box(ax, 0.4, 0.4, 11.2, 6.4, fc="white")
    label(ax, 6.0, 7.15, "빵집 서버", fs=11, color=INK)
    # 프로세스 층
    for k, (p, s) in enumerate([("101", "주문 화면"), ("102", "주문 처리"), ("103", "주문 장부"), ("104", "하루 정산")]):
        x = 0.8 + k * 2.75
        cell(ax, x, 5.2, 2.45, 1.0, f"{p} {s}", hot=k == 0, fs=10.5)
    for t in range(3):
        ax.plot(3.85 + t * 0.6, 5.35, "o", color=INK, ms=6)
    badge(ax, 0.8, 6.4, 1)
    badge(ax, 3.55, 6.4, 4)
    badge(ax, 1.3, 6.4, 8, hot=True)
    # 커널 층
    ax.add_patch(Rectangle((0.8, 2.6), 10.4, 1.9, fc=NOTE, ec=INK, lw=1.4))
    label(ax, 1.1, 4.2, "커널", fs=11, ha="left", color=INK, bold=True)
    badge(ax, 0.8, 4.7, 2)
    ax.plot([2.0, 2.0], [4.55, 5.15], color=INK, lw=1.4)
    cell(ax, 1.3, 2.85, 2.2, 0.9, "기다림", hot=True, fs=11)
    cell(ax, 3.8, 2.85, 2.2, 0.9, "차례", fs=11)
    badge(ax, 3.8, 3.95, 3)
    cell(ax, 6.3, 2.85, 2.2, 0.9, "페이지 표", fs=11)
    badge(ax, 6.3, 3.95, 5)
    cell(ax, 8.8, 2.85, 2.2, 0.9, "페이지 캐시", fs=11)
    badge(ax, 8.8, 3.95, 7)
    # 하드웨어 층
    for k, s in enumerate(["네트워크", "코어 2", "메모리 4GB", "디스크"]):
        cell(ax, 0.8 + k * 2.6, 0.8, 2.35, 1.0, s, hot=k == 0, fs=11)
    badge(ax, 6.0, 2.0, 6)


if __name__ == "__main__":
    make(scene, "os08-scene.svg", 0.2, 6.7)
    make(waiting, "os08-wait.svg", 0.6, 3.6)
    make(sleep, "os08-sleep.svg", -0.1, 6.1)
    make(one_vs_three, "os08-threads.svg", 0.1, 6.8)
    make(many, "os08-many.svg", 1.1, 5.4)
    make(loop, "os08-loop.svg", 0.6, 6.4)
    make(loop_time, "os08-loop-time.svg", 0.4, 5.4)
    make(stuck, "os08-stuck.svg", 0.1, 6.0)
    make(series, "os08-series.svg", 0.2, 7.5)

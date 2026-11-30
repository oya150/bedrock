"""AI 6편 그림 만들기. 실행: python lab/fig_ai06.py  → docs/ai/img/06/*.svg

예시는 1편의 보낸 메시지 다섯 개와 횟수표, 그리고 챗봇에게 묻는 장면을 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
쪽지 수와 토큰 수는 모두 본문 예시로 손으로 셀 수 있는 값이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("06", "ai")

MSGS = [["오늘", "점심", "뭐", "먹지"], ["오늘", "날씨", "좋다"], ["내일", "점심", "같이", "먹자"],
        ["오늘", "저녁", "뭐", "먹을까"], ["날씨", "뭐", "이래"]]
NEW = ["오늘", "점심", "같이", "먹자"]  # 1편 3절에서 뽑은 문장
PAIRS = {(m[i], m[i + 1]): r for r, m in reversed(list(enumerate(MSGS))) for i in range(len(m) - 1)}
assert NEW not in MSGS and all((NEW[i], NEW[i + 1]) in PAIRS for i in range(3))

# 4·5절 대화: 낱말 하나를 토큰 하나로 친다. 창은 토큰 7개.
WIN = 7
TALK = [("나", ["국수", "빼고", "점심", "뭐", "먹지"]), ("챗봇", ["김밥", "어때요"]), ("나", ["좋다"]),
        ("나", ["내일", "점심", "뭐", "먹지"])]
TALK_FIX = TALK[:3] + [("나", ["국수", "빼고", "내일", "점심", "뭐", "먹지"])]
assert sum(len(t) for _, t in TALK) == 12 and len(TALK[0][1]) == 12 - WIN


def make(draw, name, y0, y1, xmax=12):
    """가로 0~xmax, 세로 y0~y1 만 남겨 그린다. 빈 아래쪽이 남지 않게."""
    fig, ax = canvas(0.6 * xmax, 0.6 * (y1 - y0), xmax, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), xmax, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def ticket_box(ax, x, y, words, hot=None, tw=1.0, fs=10.5):
    """제비 통. hot=뽑힌 쪽지 번호. 통의 오른쪽 끝 x를 돌려준다."""
    w = len(words) * (tw + 0.12) + 0.28
    box(ax, x, y, w, 0.95, fc=PAPER)
    for k, wd in enumerate(words):
        cell(ax, x + 0.2 + k * (tw + 0.12), y + 0.2, tw, 0.55, wd, hot=k == hot, fs=fs)
    return x + w


def ticket_x(x, k, tw=1.0):
    return x + 0.2 + k * (tw + 0.12) + tw / 2


# ── 1절: 새 문장은 서로 다른 메시지의 짝을 이어 붙인 것 ─────────────
def stitch(ax):
    label(ax, 0.3, 6.95, "보낸 메시지", fs=11.5, ha="left", bold=True)
    hot = {(0, 0), (0, 1), (2, 1), (2, 2), (2, 3)}
    for r, m in enumerate(MSGS):
        y = 6.15 - r * 0.62
        label(ax, 0.45, y + 0.23, str(r + 1), fs=10, color=INK)
        for k, wd in enumerate(m):
            cell(ax, 0.75 + k * 1.0, y, 0.94, 0.46, wd, hot=(r, k) in hot, dim=(r, k) not in hot, fs=10.5)
    label(ax, 6.0, 6.95, "뽑은 문장", fs=11.5, ha="left", bold=True)
    sx, sy, sw = 6.0, 5.2, 1.3
    for k, wd in enumerate(NEW):
        cell(ax, sx + k * (sw + 0.08), sy, sw, 0.6, wd, fs=12)
    # 짝마다 어느 메시지에서 왔는지: 아래 괄호
    for i, (lo, hi) in enumerate([(0, 1), (1, 2), (2, 3)]):
        r = PAIRS[(NEW[lo], NEW[hi])]
        y = sy - 0.35 - i * 0.55
        x0 = sx + lo * (sw + 0.08) + sw / 2
        x1 = sx + hi * (sw + 0.08) + sw / 2
        ax.plot([x0, x0, x1, x1], [y + 0.18, y, y, y + 0.18], color=RED, lw=1.6)
        label(ax, (x0 + x1) / 2, y - 0.2, f"{r + 1}번", fs=10, color=RED, bold=True)
    arrow(ax, (4.85, 6.38), (5.85, 5.65), color=RED, ms=12, lw=1.5, rad=-0.15)
    arrow(ax, (4.85, 4.98), (5.85, 5.3), color=RED, ms=12, lw=1.5, rad=0.15)


# ── 2절: 쪽지 한 장 중 하나와 세 장 중 하나가 문장에서는 똑같아 보여요 ──
def sure(ax):
    for x0, front, words, pick, out in [(0.3, "같이", ["먹자"], 0, ["내일", "점심", "같이", "먹자"]),
                                        (6.3, "뭐", ["먹지", "먹을까", "이래"], 0, ["오늘", "저녁", "뭐", "먹지"])]:
        label(ax, x0, 6.0, "앞 낱말", fs=10.5, ha="left", color=INK)
        cell(ax, x0, 4.95, 0.95, 0.6, front, fs=12)
        arrow(ax, (x0 + 1.02, 5.25), (x0 + 1.45, 5.25), color=GREY, ms=10, lw=1.2)
        bx = x0 + 1.5
        ticket_box(ax, bx, 4.78, words, hot=pick)
        label(ax, bx + 0.1, 6.0, f"1 / {len(words)}", fs=12, ha="left", color=RED, bold=True)
        for k, wd in enumerate(out):
            cell(ax, x0 + k * 1.33, 2.6, 1.25, 0.6, wd, hot=k == 3, fs=12)
        arrow(ax, (ticket_x(bx, pick), 4.92), (x0 + 3 * 1.33 + 0.62, 3.28), color=RED, ms=12, rad=0.15)
    ax.plot([6.0, 6.0], [2.5, 6.2], color=GREY, lw=1.0, ls="--")


# ── 3절: 모르는 것을 물어도 음식 쪽지만 들어 있어요 ─────────────────
JAR = ["국수", "국수", "김밥", "김밥", "짜장면"]


def ask(ax):
    label(ax, 0.3, 6.3, "질문", fs=10.5, ha="left", color=INK)
    cell(ax, 0.3, 5.3, 3.4, 0.65, "어제 나 뭐 먹었지?", fs=12)
    label(ax, 0.3, 4.55, "제비 통", fs=10.5, ha="left", color=INK)
    end = ticket_box(ax, 0.3, 3.35, JAR, hot=2, tw=0.95)
    ax.add_patch(Rectangle((end + 0.3, 3.55), 1.5, 0.55, fc="white", ec=GREY, lw=1.2, ls="--"))
    label(ax, end + 1.05, 3.82, "모르겠어요", fs=10, color=GREY)
    label(ax, end + 1.05, 3.2, "0", fs=12, color=RED, bold=True)
    label(ax, 7.9, 6.3, "챗봇의 답", fs=10.5, ha="left", color=INK)
    cell(ax, 7.9, 5.3, 1.3, 0.65, "김밥", hot=True, fs=12)
    cell(ax, 9.3, 5.3, 1.8, 0.65, "먹었어요", fs=12)
    arrow(ax, (ticket_x(0.3, 2, 0.95), 4.15), (8.5, 5.22), color=RED, ms=13, rad=-0.25)


def again(ax):
    label(ax, 0.6 + 1.7, 5.0, "질문", fs=10.5, color=INK)
    label(ax, 4.6 + 1.5, 5.0, "챗봇의 답", fs=10.5, color=INK)
    for r, food in enumerate(["김밥", "국수"]):
        y = 3.8 - r * 1.1
        label(ax, 0.3, y + 0.3, str(r + 1), fs=11, color=INK)
        cell(ax, 0.6, y, 3.4, 0.6, "어제 나 뭐 먹었지?", fs=11.5)
        cell(ax, 4.6, y, 1.3, 0.6, food, hot=True, fs=12)
        cell(ax, 6.0, y, 1.8, 0.6, "먹었어요", fs=12)


# ── 4절: 컨텍스트 창 ──────────────────────────────────────────────
TW, TG = 0.8, 0.06


def strip(ax, talk, answer=None, ans_hot=True):
    """대화를 토큰 칸 한 줄로. 마지막 WIN개를 창으로 감싼다. 창 밖 토큰은 흐리게."""
    toks = [(who, t) for who, ts in talk for t in ts]
    n = len(toks)
    x0, y = 0.3, 4.0
    k = 0
    for who, ts in talk:
        xs = x0 + k * (TW + TG)
        xe = x0 + (k + len(ts)) * (TW + TG) - TG
        ax.plot([xs, xe], [y - 0.18, y - 0.18], color=INK, lw=1.2)
        label(ax, (xs + xe) / 2, y - 0.45, who, fs=10, color=INK)
        for t in ts:
            cell(ax, x0 + k * (TW + TG), y, TW, 0.6, t, dim=k < n - WIN, fs=10 if len(t) < 3 else 8.5)
            k += 1
    wx = x0 + (n - WIN) * (TW + TG) - 0.07
    ww = WIN * (TW + TG) - TG + 0.14
    ax.add_patch(Rectangle((wx, y - 0.1), ww, 0.8, fill=False, ec=RED, lw=2.6))
    label(ax, wx + ww / 2, y + 1.0, f"창 {WIN}", fs=12, color=RED, bold=True)
    if answer:
        ax_ = x0 + n * (TW + TG) + 0.35
        label(ax, ax_ + TW / 2, y + 1.0, "답", fs=10.5, color=INK)
        cell(ax, ax_, y, TW, 0.6, answer, hot=ans_hot, fs=10)
        arrow(ax, (wx + ww, y + 0.3), (ax_ - 0.05, y + 0.3), color=RED, ms=11, lw=1.4)


def window(ax):
    strip(ax, TALK)


def forget(ax):
    strip(ax, TALK, answer="국수")


def restate(ax):
    strip(ax, TALK_FIX, answer="김밥")


if __name__ == "__main__":
    make(stitch, "ai06-stitch-1.svg", 3.0, 7.3)
    make(sure, "ai06-sure-1.svg", 2.4, 6.4)
    make(ask, "ai06-ask-1.svg", 2.9, 6.6)
    make(again, "ai06-again-1.svg", 2.4, 5.3)
    make(window, "ai06-window-1.svg", 3.3, 5.3, 14)
    make(forget, "ai06-window-2.svg", 3.3, 5.3, 14)
    make(restate, "ai06-window-3.svg", 3.3, 5.3, 14)

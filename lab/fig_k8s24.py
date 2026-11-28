"""쿠버네티스 24편 그림 만들기. 실행: python lab/fig_k8s24.py  → docs/kubernetes/img/24/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강으로 칠한다.
예시는 빵집 주문 앱. 주문 처리 파드가 ConfigMap order-config 에서 CLOSE_TIME, LEDGER_HOST, menu.json 을 받는다.
시험용 클러스터는 ledger-test, 가게용은 ledger. 크루아상 가격은 3500에서 3800으로 바뀐다.
지문 5f8b → a31e. 8편의 7c9d → 5f8b 다음 차례로 읽히게 한다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box,  # noqa: E402
                    canvas, cell, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("24", topic="kubernetes")
MONO = "monospace"
S, L = (9.6, 4.8), (14, 7)


def one(draw, name, size=S, lim=L):
    fig, ax = canvas(*size, *lim)
    ax.add_patch(Rectangle((0, 0), *lim, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def cm_box(ax, x, y, name, rows, w=4.2, hot=(), title_hot=False, rh=0.55):
    """ConfigMap 상자. rows=[(키, 값)]. hot=빨강 줄 번호."""
    h = rh * len(rows) + 0.75
    box(ax, x, y, w, h, fc=PINK if title_hot else NOTE, ec=RED if title_hot else INK)
    label(ax, x + 0.2, y + h - 0.32, name, fs=10.5, bold=True, ha="left", family=MONO,
          color=RED if title_hot else "#222")
    for k, (key, val) in enumerate(rows):
        yy = y + h - 0.85 - k * rh
        c = RED if k in hot else "#222"
        label(ax, x + 0.25, yy, key, fs=10, ha="left", family=MONO if key.isascii() else None, color=c,
              bold=k in hot)
        label(ax, x + w - 0.2, yy, val, fs=10, ha="right", family=MONO, color=c, bold=k in hot)
    return h


# ── 1. 처음 장면: 설정 층만 다른 이미지 둘 ──────────────────────────
def opening(ax):
    for x, tag, led in [(1.2, "order:1-test", "ledger-test"), (7.8, "order:1-shop", "ledger")]:
        label(ax, x + 2.5, 6.4, tag, fs=11.5, bold=True, family=MONO)
        box(ax, x, 4.95, 5.0, 0.9, fc=PINK, ec=RED, round_=False)
        label(ax, x + 1.0, 5.4, "설정", fs=11, color=RED, bold=True)
        label(ax, x + 2.0, 5.4, "장부", fs=10.5, color=RED, ha="left")
        label(ax, x + 2.8, 5.4, led, fs=10.5, color=RED, family=MONO, ha="left")
        for k, name in enumerate(["주문 처리", "자바", "기반"]):
            yy = 3.85 - k * 1.1
            box(ax, x, yy, 5.0, 0.9, fc=LIGHT, ec=INK, round_=False)
            label(ax, x + 2.5, yy + 0.45, name, fs=11)


# ── 2. ConfigMap 안 ───────────────────────────────────────────────
def cm(ax):
    box(ax, 2.0, 0.6, 10.0, 5.6, fc=NOTE)
    label(ax, 2.35, 5.75, "ConfigMap  order-config", fs=12, bold=True, ha="left")
    label(ax, 2.6, 4.9, "키", fs=10, color=INK, ha="left")
    label(ax, 6.6, 4.9, "값", fs=10, color=INK, ha="left")
    ax.plot([2.3, 11.7], [4.6, 4.6], color=INK, lw=1.0)
    for k, (key, val) in enumerate([("CLOSE_TIME", "22:00"), ("LEDGER_HOST", "ledger")]):
        yy = 4.1 - k * 0.65
        label(ax, 2.6, yy, key, fs=11, family=MONO, ha="left")
        label(ax, 6.6, yy, val, fs=11, family=MONO, ha="left")
    label(ax, 2.6, 2.3, "menu.json", fs=11, family=MONO, ha="left", color=RED, bold=True)
    ax.add_patch(Rectangle((6.5, 1.0), 4.4, 2.0, fc=PINK, ec=RED, lw=1.8))
    ax.add_patch(Rectangle((10.4, 2.5), 0.5, 0.5, fc="white", ec=RED, lw=1.2))
    for k, s in enumerate(["{", "  크루아상 3500", "  식빵 4000", "}"]):
        label(ax, 6.75, 2.75 - k * 0.42, s, fs=10.5, ha="left", color=RED)


# ── 3. 이미지 하나, ConfigMap 둘 ──────────────────────────────────
def envs(ax):
    cell(ax, 5.6, 6.0, 2.8, 0.7, "order:1", fs=12)
    for x, name, t, led in [(0.3, "시험용 클러스터", "23:59", "ledger-test"),
                            (7.3, "가게용 클러스터", "22:00", "ledger")]:
        arrow(ax, (7.0, 5.9), (x + 3.2, 5.05), color=INK, ms=13)
        box(ax, x, 0.3, 6.4, 4.6, fc=PAPER)
        label(ax, x + 0.25, 4.55, name, fs=11, bold=True, ha="left")
        cell(ax, x + 0.4, 2.9, 2.0, 0.9, "주문 처리", fs=10.5)
        arrow(ax, (x + 2.5, 3.35), (x + 3.0, 2.6), color=GREY, ms=10, lw=1.3)
        cm_box(ax, x + 1.9, 0.6, "order-config", [("CLOSE_TIME", t), ("LEDGER_HOST", led)], w=4.2, hot=(1,))


# ── 4. 환경 변수와 파일 ───────────────────────────────────────────
def inject(ax):
    cm_box(ax, 0.3, 2.3, "order-config", [("CLOSE_TIME", ""), ("LEDGER_HOST", ""), ("menu.json", "")],
           w=3.4, hot=(2,), rh=0.7)
    box(ax, 6.0, 0.4, 7.6, 6.0, fc=PAPER)
    label(ax, 6.25, 6.0, "주문 처리 컨테이너", fs=11, bold=True, ha="left")
    label(ax, 6.4, 5.35, "환경 변수", fs=10, color=INK, ha="left")
    cell(ax, 6.4, 4.4, 6.8, 0.6, "CLOSE_TIME=22:00", fs=10.5)
    cell(ax, 6.4, 3.6, 6.8, 0.6, "LEDGER_HOST=ledger", fs=10.5)
    label(ax, 6.4, 2.55, "파일", fs=10, color=INK, ha="left")
    cell(ax, 6.4, 1.3, 6.8, 0.9, "/etc/order/menu.json", hot=True, fs=10.5)
    arrow(ax, (3.8, 4.15), (6.3, 4.7), color=GREY, ms=11, lw=1.4)
    arrow(ax, (3.8, 3.45), (6.3, 3.9), color=GREY, ms=11, lw=1.4)
    arrow(ax, (3.8, 2.75), (6.3, 1.75), color=RED, ms=13, lw=1.8)


# ── 5. 파드마다 바뀌는 때가 다르다 ─────────────────────────────────
def update(ax):
    x0, x1 = 3.0, 13.2
    ax.plot([x0, x1], [0.8, 0.8], color=INK, lw=1.4)
    label(ax, x1 + 0.2, 0.8, "시간", fs=10, color=INK, ha="left")
    ax.plot([x0 + 0.6] * 2, [0.6, 5.9], color=RED, lw=1.6, ls="--")
    label(ax, x0 + 0.6, 6.3, "ConfigMap 고침", fs=10.5, color=RED, bold=True)
    switch = [6.2, 9.4, 7.6]
    for k, sw in enumerate(switch):
        yy = 4.6 - k * 1.3
        label(ax, 0.3, yy + 0.3, f"주문 처리-{k + 1}", fs=10.5, ha="left")
        ax.add_patch(Rectangle((x0, yy), sw - x0, 0.6, fc=LIGHT, ec=INK, lw=1.1))
        label(ax, (x0 + sw) / 2, yy + 0.3, "3500", fs=10.5, family=MONO)
        ax.add_patch(Rectangle((sw, yy), x1 - sw, 0.6, fc=PINK, ec=RED, lw=1.4))
        label(ax, (sw + x1) / 2, yy + 0.3, "3800", fs=10.5, color=RED, family=MONO, bold=True)
    ax.add_patch(Rectangle((min(switch) - 0.1, 1.55), max(switch) - min(switch) + 0.2, 3.85,
                           fill=False, ec=RED, lw=1.6, ls=":"))
    label(ax, (min(switch) + max(switch)) / 2, 1.2, "섞임", fs=11, color=RED, bold=True)


# ── 6. 파일과 프로그램 메모리 ──────────────────────────────────────
def memory(ax):
    box(ax, 0.5, 1.9, 13.0, 4.3, fc=PAPER)
    label(ax, 0.8, 5.85, "주문 처리 컨테이너", fs=11, bold=True, ha="left")
    label(ax, 3.4, 4.9, "파일", fs=10.5, color=INK)
    cell(ax, 1.0, 3.0, 4.8, 1.5, "", fs=10)
    label(ax, 3.4, 4.1, "/etc/order/menu.json", fs=10, family=MONO)
    label(ax, 3.4, 3.45, "크루아상 3800", fs=11.5)
    label(ax, 10.3, 4.9, "프로그램 메모리", fs=10.5, color=INK)
    cell(ax, 7.9, 3.0, 4.8, 1.5, "크루아상 3500", hot=True, fs=12)
    arrow(ax, (5.9, 3.75), (7.8, 3.75), color=GREY, ms=12, lw=1.4, style="-|>")
    label(ax, 6.85, 2.5, "시작할 때 한 번", fs=10.5, color=INK)


# ── 7. 새 이름으로 바꾸면 지문이 바뀐다 ─────────────────────────────
def rename(ax):
    cm_box(ax, 0.5, 4.6, "order-config-1", [("크루아상", "3500")], w=4.0)
    cm_box(ax, 8.6, 4.6, "order-config-2", [("크루아상", "3800")], w=4.0, hot=(0,), title_hot=True)
    box(ax, 0.5, 0.7, 7.6, 2.9, fc=NOTE)
    label(ax, 0.8, 3.25, "파드 템플릿", fs=10.5, bold=True, ha="left")
    label(ax, 0.9, 2.55, "image: order:1", fs=10.5, family=MONO, ha="left")
    label(ax, 0.9, 1.95, "configMap:", fs=10.5, family=MONO, ha="left")
    label(ax, 3.2, 1.95, "order-config-1", fs=10.5, family=MONO, ha="left", color=GREY)
    ax.plot([3.15, 5.9], [1.95, 1.95], color=GREY, lw=1.4)
    label(ax, 3.2, 1.35, "order-config-2", fs=10.5, family=MONO, ha="left", color=RED, bold=True)
    arrow(ax, (6.9, 1.6), (9.6, 4.5), color=RED, ms=12, lw=1.5, rad=-0.15)
    label(ax, 9.2, 2.4, "지문", fs=10.5, color=INK)
    label(ax, 10.3, 2.4, "5f8b", fs=11, family=MONO, color=GREY)
    arrow(ax, (10.9, 2.4), (11.6, 2.4), color=RED, ms=11)
    label(ax, 12.2, 2.4, "a31e", fs=11.5, family=MONO, color=RED, bold=True)
    label(ax, 10.8, 1.4, "롤링 업데이트", fs=11, color=RED, bold=True)


# ── 8. 되돌리기 비교 ──────────────────────────────────────────────
def undo(ax):
    ax.plot([7, 7], [0.4, 6.6], color=GREY, lw=1.2, ls="--")
    label(ax, 3.5, 6.3, "같은 이름 덮어쓰기", fs=11.5, bold=True)
    label(ax, 10.5, 6.3, "새 이름 만들기", fs=11.5, bold=True)
    # 왼쪽
    cm_box(ax, 1.3, 4.3, "order-config", [("크루아상", "3800")], w=4.4)
    label(ax, 3.5, 3.6, "rollout undo", fs=10.5, family=MONO, color=INK)
    arrow(ax, (3.5, 3.3), (3.5, 2.55), color=INK, ms=12)
    cell(ax, 1.8, 1.4, 3.4, 0.9, "파드  3800", hot=True, fs=13)
    label(ax, 3.5, 0.85, "✗", fs=16, color=RED, bold=True)
    # 오른쪽
    cm_box(ax, 7.3, 4.3, "order-config-1", [("크루아상", "3500")], w=3.3, hot=(0,), title_hot=True)
    cm_box(ax, 10.8, 4.3, "order-config-2", [("크루아상", "3800")], w=3.0)
    label(ax, 9.0, 3.6, "rollout undo", fs=10.5, family=MONO, color=INK)
    arrow(ax, (9.0, 3.3), (9.0, 2.55), color=INK, ms=12)
    cell(ax, 7.3, 1.4, 3.4, 0.9, "파드  3500", hot=True, fs=13)
    label(ax, 9.0, 0.85, "✓", fs=16, color=RED, bold=True)


if __name__ == "__main__":
    one(opening, "k8s24-open.svg")
    one(cm, "k8s24-cm.svg")
    one(envs, "k8s24-envs.svg")
    one(inject, "k8s24-inject.svg")
    one(update, "k8s24-update.svg")
    one(memory, "k8s24-memory.svg")
    one(rename, "k8s24-rename.svg")
    one(undo, "k8s24-undo.svg")

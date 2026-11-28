"""쿠버네티스 21편 그림 만들기. 실행: python lab/fig_k8s21.py  → docs/kubernetes/img/21/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강.
예시는 빵집 주문 앱. 주문 화면(app=web, 80), 주문 처리(app=order, 8080), 주문 장부(app=ledger, 5432).
4절부터 쿠폰 이벤트 파드가 하나 더 뜬다. 장부 정책 이름은 ledger-in.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box,  # noqa: E402
                    canvas, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("21", topic="kubernetes")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]
W, H = 2.6, 1.1

# 파드 자리 (왼쪽 아래 꼭짓점)
EVENT = (2.6, 5.0)
WEB = (2.6, 2.6)
ORDER = (7.8, 4.4)
LEDGER = (7.8, 1.0)
PHONE = (0.1, 2.5)


def pod(ax, at, name, tag, hot=False, dim=False):
    x, y = at
    c = RED if hot else (GREY if dim else "#222")
    ax.add_patch(Rectangle((x, y), W, H, fc=PINK if hot else (LIGHT if dim else NOTE),
                           ec=RED if hot else (GREY if dim else INK), lw=1.8 if hot else 1.3))
    label(ax, x + W / 2, y + H * 0.66, name, fs=10.5, color=c, bold=True)
    label(ax, x + W / 2, y + H * 0.28, tag, fs=9, color=c, family=MONO)


def fence(ax, at, title=None, hot=True, pad=0.22):
    x, y = at
    ec = RED if hot else GREY
    ax.add_patch(Rectangle((x - pad, y - pad), W + 2 * pad, H + 2 * pad, fill=False, ec=ec, lw=2.0, ls="--"))
    if title:
        label(ax, x + W / 2, y - pad - 0.25, title, fs=9, color=ec, family=MONO, bold=hot)


def phone(ax, at=PHONE, w=1.3, h=1.3):
    x, y = at
    box(ax, x, y, w, h, fc="white", ec=INK, lw=1.5)
    label(ax, x + w / 2, y + h / 2, "휴대폰", fs=10)


def xmark(ax, x, y, color=RED, fs=16):
    label(ax, x, y, "✗", fs=fs, color=color, bold=True)


def vmark(ax, x, y, color=RED, fs=14):
    label(ax, x, y, "✓", fs=fs, color=color, bold=True)


def edge(at, side):
    x, y = at
    return {"l": (x, y + H / 2), "r": (x + W, y + H / 2), "t": (x + W / 2, y + H), "b": (x + W / 2, y),
            "rt": (x + W, y + H * 0.8), "rb": (x + W, y + H * 0.2)}[side]


def base(lim=(12, 6.6), size=(7.2, 3.8)):
    fig, ax = canvas(*size, *lim)
    ax.add_patch(Rectangle((0, 0), *lim, fill=False, ec="none"))
    return fig, ax


def three(ax, hot_ledger=False):
    phone(ax)
    pod(ax, WEB, "주문 화면", "app=web")
    pod(ax, ORDER, "주문 처리", "app=order")
    pod(ax, LEDGER, "주문 장부", "app=ledger", hot=hot_ledger)
    arrow(ax, (1.45, 3.15), (2.55, 3.15), ms=12)


# ── 1절 ────────────────────────────────────────────────────────────
def opening():
    fig, ax = base()
    three(ax)
    two = "<|-|>"
    arrow(ax, edge(WEB, "rt"), edge(ORDER, "l"), style=two, ms=12)
    arrow(ax, edge(ORDER, "b"), edge(LEDGER, "t"), style=two, ms=12)
    arrow(ax, edge(WEB, "rb"), edge(LEDGER, "l"), style=two, color=RED, lw=2.4, ms=13)
    save(fig, OUT, "k8s21-open.svg")


# ── 2·3절 ──────────────────────────────────────────────────────────
def select(step):
    fig, ax = base()
    three(ax)
    fence(ax, LEDGER, "ledger-in")
    arrow(ax, edge(WEB, "rt"), edge(ORDER, "l"), style="<|-|>", ms=12)
    lx, ly = edge(LEDGER, "l")
    tx, ty = edge(LEDGER, "t")
    oy = edge(ORDER, "b")[1]
    if step == 1:
        arrow(ax, edge(WEB, "rb"), (lx - 0.6, ly + 0.12), ms=12)
        xmark(ax, lx - 0.42, ly + 0.08)
        arrow(ax, edge(ORDER, "b"), (tx, ty + 0.6), ms=12)
        xmark(ax, tx, ty + 0.42)
    else:
        arrow(ax, edge(WEB, "rb"), (lx - 0.6, ly + 0.12), color=GREY, ms=12)
        xmark(ax, lx - 0.42, ly + 0.08, color=GREY)
        arrow(ax, edge(ORDER, "b"), (tx, ty + 0.25), color=RED, lw=2.4, ms=13)
        label(ax, tx + 0.2, (ty + oy) / 2 + 0.15, "app=order · 5432", fs=9.5, color=RED,
              family=MONO, ha="left", bold=True)
        vmark(ax, tx - 0.35, (ty + oy) / 2 + 0.15)
    save(fig, OUT, "k8s21-select.svg" if step == 1 else "k8s21-allow.svg")


# ── 4절 ────────────────────────────────────────────────────────────
def gap():
    fig, ax = base()
    three(ax)
    pod(ax, EVENT, "이벤트", "app=event", hot=True)
    fence(ax, LEDGER, "ledger-in", hot=False)
    arrow(ax, edge(WEB, "rt"), edge(ORDER, "l"), ms=12)
    arrow(ax, edge(EVENT, "r"), (ORDER[0], ORDER[1] + H * 0.8), color=RED, lw=2.4, ms=13)
    arrow(ax, edge(ORDER, "b"), edge(LEDGER, "t"), ms=12)
    save(fig, OUT, "k8s21-gap.svg")


def default_deny():
    fig, ax = base(lim=(12, 7.2), size=(7.2, 4.1))
    ax.add_patch(Rectangle((2.25, 0.6), 8.6, 6.0, fill=False, ec=GREY, lw=2.0, ls="--"))
    label(ax, 6.55, 6.85, "모두 막기  podSelector: {}", fs=10, color=INK, family=MONO, bold=True)
    phone(ax)
    pod(ax, EVENT, "이벤트", "app=event", dim=True)
    pod(ax, WEB, "주문 화면", "app=web")
    pod(ax, ORDER, "주문 처리", "app=order")
    pod(ax, LEDGER, "주문 장부", "app=ledger")
    arrow(ax, (1.45, 3.15), (2.55, 3.15), color=RED, lw=2.4, ms=13)
    label(ax, 1.95, 3.5, "80", fs=10, color=RED, family=MONO, bold=True)
    a, b = edge(WEB, "rt"), edge(ORDER, "l")
    arrow(ax, a, b, color=RED, lw=2.4, ms=13)
    label(ax, (a[0] + b[0]) / 2 - 0.2, (a[1] + b[1]) / 2 + 0.35, "8080", fs=10, color=RED, family=MONO, bold=True)
    a, b = edge(ORDER, "b"), edge(LEDGER, "t")
    arrow(ax, a, b, color=RED, lw=2.4, ms=13)
    label(ax, a[0] + 0.55, (a[1] + b[1]) / 2, "5432", fs=10, color=RED, family=MONO, bold=True)
    ex = edge(EVENT, "r")
    arrow(ax, ex, (6.6, 5.25), color=GREY, ms=12)
    xmark(ax, 6.85, 5.2, color=GREY)
    save(fig, OUT, "k8s21-default-deny.svg")


# ── 5절 ────────────────────────────────────────────────────────────
def egress(step):
    fig, ax = base()
    src = (0.8, 2.8)
    pod(ax, src, "주문 처리", "app=order")
    ax.add_patch(Rectangle((src[0] - 0.22, src[1] - 0.22), W + 0.44, H + 0.44, fill=False, ec=RED, lw=2.0, ls="--"))
    label(ax, src[0] + W / 2, src[1] - 0.6, "나가는 길: app=ledger · 5432" + (" + 53" if step == 2 else ""),
          fs=9, color=RED, family=MONO, bold=True)
    dns = (8.4, 4.8)
    box(ax, dns[0], dns[1], 2.6, 1.1, fc=PAPER)
    label(ax, dns[0] + 1.3, dns[1] + 0.55, "DNS", fs=11, bold=True)
    ledger = (8.4, 0.6)
    pod(ax, ledger, "주문 장부", "app=ledger")
    s = (src[0] + W + 0.05, src[1] + H * 0.85)
    if step == 1:
        arrow(ax, s, (6.2, 4.95), color=RED, lw=2.4, ms=13)
        xmark(ax, 6.45, 5.05)
        label(ax, 4.6, 4.95, "① ledger?", fs=10, color=RED, family=MONO)
        ax.annotate("", xy=(ledger[0] - 0.05, ledger[1] + H / 2), xytext=(src[0] + W + 0.05, src[1] + H * 0.2),
                    arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.6, ls="--"))
        label(ax, 5.6, 1.55, "② 주소 모름", fs=10, color=GREY)
    else:
        arrow(ax, s, (dns[0] - 0.05, dns[1] + 0.75), color=RED, lw=2.4, ms=13)
        label(ax, 4.3, 5.0, "① ledger?", fs=10, color=RED, family=MONO)
        arrow(ax, (dns[0] - 0.05, dns[1] + 0.3), (src[0] + W + 0.05, src[1] + H * 0.55), color=RED, ms=12)
        label(ax, 6.4, 3.95, "② 주소", fs=10, color=RED)
        arrow(ax, (src[0] + W + 0.05, src[1] + H * 0.15), (ledger[0] - 0.05, ledger[1] + H / 2), color=RED,
              lw=2.4, ms=13)
        label(ax, 5.3, 1.45, "③ 5432", fs=10, color=RED, family=MONO)
        box(ax, 8.6, 2.85, 2.2, 0.9, fc="white", ec=GREY)
        label(ax, 9.7, 3.3, "바깥", fs=10, color=GREY)
        arrow(ax, (src[0] + W + 0.05, src[1] + H * 0.4), (7.9, 3.25), color=GREY, ms=11)
        xmark(ax, 8.2, 3.3, color=GREY)
    save(fig, OUT, f"k8s21-egress-{step}.svg")


# ── 6절 ────────────────────────────────────────────────────────────
def cni():
    fig, ax = base(lim=(13.4, 6.2), size=(7.8, 3.6))
    for col, (title, hot) in enumerate((("지키는 플러그인", False), ("모르는 플러그인", True))):
        x0 = 0.3 + col * 6.8
        label(ax, x0 + 3.0, 5.8, title, fs=12, bold=True, color=RED if hot else "#222")
        web = (x0, 3.2)
        led = (x0 + 3.4, 1.0)
        pod(ax, web, "주문 화면", "app=web")
        pod(ax, led, "주문 장부", "app=ledger")
        fence(ax, led, "ledger-in", hot=False)
        a = (web[0] + W / 2, web[1] - 0.05)
        if hot:
            arrow(ax, a, (led[0] - 0.05, led[1] + H / 2), color=RED, lw=2.4, ms=13)
        else:
            arrow(ax, a, (led[0] - 0.55, led[1] + H / 2 + 0.15), color=INK, ms=12)
            xmark(ax, led[0] - 0.4, led[1] + H / 2 + 0.1)
    ax.plot([6.75, 6.75], [0.3, 6.0], color=GREY, lw=1.2, ls="--")
    save(fig, OUT, "k8s21-cni.svg")


if __name__ == "__main__":
    opening()
    select(1)
    select(2)
    gap()
    default_deny()
    egress(1)
    egress(2)
    cni()

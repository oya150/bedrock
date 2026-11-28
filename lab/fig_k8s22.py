"""쿠버네티스 22편 그림 만들기. 실행: python lab/fig_k8s22.py  → docs/kubernetes/img/22/*.svg

그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강.
예시는 빵집 주문 앱. 노드 A·B·D는 SSD, C는 HDD. 장부는 CPU 2칸을 예약한다.
남은 칸 A 2 · B 3 · C 4 · D 1, 예로 든 점수 A 4 · B 5 · C 8. 4절부터 B는 장부 전용(only=ledger).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box,  # noqa: E402
                    canvas, label, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("22", topic="kubernetes")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]
NODES = ["노드 A", "노드 B", "노드 C", "노드 D"]


def base(lim=(12, 6.6), size=(7.2, 3.8), frame=True):
    fig, ax = canvas(*size, *lim)
    if frame:
        ax.add_patch(Rectangle((0, 0), *lim, fill=False, ec="none"))
    return fig, ax


def chip(ax, x, y, s, hot=False, dim=False, w=1.9, h=0.6, fs=9.5):
    """노드 안 작은 파드."""
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else (LIGHT if dim else NOTE),
                           ec=RED if hot else (GREY if dim else INK), lw=1.8 if hot else 1.1))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else (GREY if dim else "#222"), bold=hot)


def table(ax, x0, y0, rows, cols=NODES, cw=1.9, rh=0.62, head_w=2.0, fs=10.5):
    """rows=[(이름, [값...], {열: 'hot'|'dim'})]. 위에서 아래로 그린다. 끝 y를 돌려준다."""
    for j, c in enumerate(cols):
        label(ax, x0 + head_w + cw * j + cw / 2, y0, c, fs=fs, bold=True)
    ax.plot([x0, x0 + head_w + cw * len(cols)], [y0 - rh / 2, y0 - rh / 2], color=INK, lw=1.2)
    y = y0
    for name, vals, style in rows:
        y -= rh
        label(ax, x0 + 0.1, y, name, fs=fs - 0.5, ha="left", color=INK)
        for j, v in enumerate(vals):
            st = style.get(j, "")
            cx = x0 + head_w + cw * j + cw / 2
            if st == "hot":
                ax.add_patch(Rectangle((cx - cw / 2 + 0.08, y - rh / 2 + 0.06), cw - 0.16, rh - 0.12,
                                       fc=PINK, ec=RED, lw=1.5))
            label(ax, cx, y, v, fs=fs, color=RED if st == "hot" else (GREY if st == "dim" else "#222"),
                  bold=st == "hot", family=MONO if v.isascii() and v not in ("✓", "✗") else None)
        ax.plot([x0, x0 + head_w + cw * len(cols)], [y - rh / 2, y - rh / 2], color=GREY, lw=0.8)
    return y


# ── 1절 ────────────────────────────────────────────────────────────
def opening():
    fig, ax = base()
    others = {0: ["화면", "처리"], 1: ["처리", "다른 앱"], 2: ["처리"], 3: ["다른 앱", "다른 앱", "화면"]}
    for k, name in enumerate(NODES):
        x = 0.2 + k * 2.95
        hdd = k == 2
        box(ax, x, 1.2, 2.6, 4.4, fc="white", ec=INK, lw=1.5)
        label(ax, x + 1.3, 5.2, name, fs=11, bold=True)
        for j, s in enumerate(others[k]):
            chip(ax, x + 0.35, 4.2 - j * 0.8, s, dim=True)
        if hdd:
            chip(ax, x + 0.35, 4.2 - len(others[k]) * 0.8, "주문 장부", hot=True)
        label(ax, x + 1.3, 0.75, "HDD" if hdd else "SSD", fs=11, family=MONO, color=RED if hdd else INK, bold=hdd)
    save(fig, OUT, "k8s22-open.svg")


# ── 1절: 거르기와 점수 ─────────────────────────────────────────────
def filter_score():
    fig, ax = base(lim=(12, 4.6), size=(7.2, 2.7), frame=False)
    y = table(ax, 0.2, 4.2, [
        ("남은 칸", ["2", "3", "4", "1"], {3: "hot"}),
        ("거르기", ["✓", "✓", "✓", "✗"], {3: "hot"}),
        ("점수", ["4", "5", "8", ""], {2: "hot"}),
    ])
    label(ax, 0.3, y - 0.8, "고른 노드", fs=10.5, ha="left", color=INK)
    label(ax, 2.2 + 1.9 * 2 + 0.95, y - 0.8, "C", fs=13, color=RED, bold=True)
    save(fig, OUT, "k8s22-filter-score.svg")


# ── 2절: 노드 칸 적기 ──────────────────────────────────────────────
def card(ax, x, y, val, hot=False):
    box(ax, x, y, 3.0, 1.5, fc=PINK if hot else NOTE, ec=RED if hot else INK)
    label(ax, x + 1.5, y + 1.1, "주문 장부 파드", fs=10.5, bold=True, color=RED if hot else "#222")
    label(ax, x + 0.25, y + 0.45, "nodeName:", fs=9.5, ha="left", family=MONO, color=INK)
    if val:
        label(ax, x + 1.95, y + 0.45, val, fs=9.5, ha="left", family=MONO, color=RED, bold=True)
    else:
        ax.add_patch(Rectangle((x + 1.95, y + 0.27), 0.85, 0.36, fc="white", ec=GREY, lw=1.0, ls="--"))


def bind():
    fig, ax = base()
    card(ax, 0.2, 4.4, None)
    box(ax, 4.5, 4.55, 2.6, 1.2, fc=PAPER)
    label(ax, 5.8, 5.15, "스케줄러", fs=11, bold=True)
    card(ax, 8.6, 4.4, "node-c", hot=True)
    arrow(ax, (3.3, 5.15), (4.45, 5.15), ms=12)
    arrow(ax, (7.15, 5.15), (8.55, 5.15), ms=12)
    box(ax, 7.9, 0.4, 4.0, 2.6, fc="white", ec=INK, lw=1.5)
    label(ax, 8.2, 2.6, "노드 C", fs=11, bold=True, ha="left")
    chip(ax, 9.9, 1.6, "kubelet", w=1.6)
    chip(ax, 8.2, 0.65, "주문 장부", hot=True, w=1.7)
    arrow(ax, (10.1, 4.3), (10.7, 2.3), color=RED, lw=2.2, ms=13)
    arrow(ax, (10.3, 1.55), (9.95, 1.0), color=RED, ms=11)
    label(ax, 11.0, 0.95, "띄움", fs=10, color=RED, bold=True)
    save(fig, OUT, "k8s22-bind.svg")


# ── 3절: nodeSelector ─────────────────────────────────────────────
def selector():
    fig, ax = base(lim=(12, 5.3), size=(7.2, 3.1), frame=False)
    y = table(ax, 0.2, 4.9, [
        ("라벨 disk", ["ssd", "ssd", "hdd", "ssd"], {2: "hot"}),
        ("남은 칸", ["2", "3", "4", "1"], {}),
        ("거르기", ["✓", "✓", "✗", "✗"], {2: "hot"}),
        ("점수", ["4", "5", "", ""], {1: "hot"}),
    ])
    label(ax, 0.3, y - 0.8, "고른 노드", fs=10.5, ha="left", color=INK)
    label(ax, 2.2 + 1.9 * 1 + 0.95, y - 0.8, "B", fs=13, color=RED, bold=True)
    save(fig, OUT, "k8s22-selector.svg")


# ── 4절: 테인트와 톨러레이션 ──────────────────────────────────────
def taint():
    fig, ax = base()
    box(ax, 7.2, 1.3, 3.8, 3.6, fc="white", ec=INK, lw=1.6)
    label(ax, 9.1, 4.45, "노드 B", fs=11.5, bold=True)
    ax.text(9.1, 3.65, "only=ledger:NoSchedule", fontsize=9.5, family=MONO, color=RED, ha="center", va="center",
            fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc=PINK, ec=RED, lw=1.4))
    box(ax, 0.3, 4.4, 3.2, 1.2, fc=NOTE)
    label(ax, 1.9, 5.0, "주문 처리 파드", fs=10.5, bold=True)
    arrow(ax, (3.6, 4.9), (6.6, 3.6), ms=12)
    label(ax, 6.85, 3.45, "✗", fs=17, color=RED, bold=True)
    box(ax, 0.3, 0.9, 3.2, 1.6, fc=PINK, ec=RED)
    label(ax, 1.9, 2.05, "주문 장부 파드", fs=10.5, bold=True, color=RED)
    label(ax, 1.9, 1.35, "톨러레이션 only=ledger", fs=8.5, family=MONO, color=RED)
    arrow(ax, (3.6, 1.7), (7.15, 2.3), color=RED, lw=2.4, ms=13)
    label(ax, 5.4, 2.4, "✓", fs=15, color=RED, bold=True)
    save(fig, OUT, "k8s22-taint.svg")


def taint_both():
    fig, ax = base(lim=(13.4, 4.2), size=(7.8, 2.45), frame=False)
    cols = ["A", "B", "C", "D"]
    for col, (title, vals, style, foot, hot) in enumerate((
            ("톨러레이션만", ["✓", "✓", "✓", "✓"], {2: "hot"}, "C도 가능", True),
            ("톨러레이션 + nodeSelector", ["✗", "✓", "✗", "✗"], {1: "hot"}, "B만", False))):
        x0 = 0.1 + col * 6.8
        label(ax, x0 + 3.2, 3.85, title, fs=11.5, bold=True, color=RED if hot else "#222")
        y = table(ax, x0, 3.05, [("거르기", vals, style)], cols=cols, cw=1.1, head_w=1.6, fs=10.5)
        label(ax, x0 + 3.2, y - 0.75, foot, fs=11, color=RED, bold=True)
    ax.plot([6.75, 6.75], [0.2, 4.0], color=GREY, lw=1.2, ls="--")
    save(fig, OUT, "k8s22-taint-both.svg")


# ── 5절: 흩어 두기 ────────────────────────────────────────────────
def spread():
    fig, ax = base(lim=(13.4, 5.6), size=(7.8, 3.25))
    for col, (title, counts, hot) in enumerate((("조건 없음", [1, 2, 0], True), ("maxSkew 1", [1, 1, 1], False))):
        x0 = 0.1 + col * 6.8
        label(ax, x0 + 3.2, 5.2, title, fs=12, bold=True, color=RED if hot else "#222",
              family=MONO if not hot else None)
        for k, (name, n) in enumerate(zip(["노드 A", "노드 C", "노드 D"], counts)):
            x = x0 + k * 2.15
            box(ax, x, 0.5, 1.95, 3.9, fc="white", ec=INK, lw=1.4)
            label(ax, x + 0.97, 4.0, name, fs=10.5, bold=True)
            for j in range(n):
                chip(ax, x + 0.2, 2.9 - j * 0.85, "처리", hot=hot and n > 1, w=1.55, h=0.6)
            if n == 0:
                ax.add_patch(Rectangle((x + 0.2, 2.9), 1.55, 0.6, fc="white", ec=GREY, lw=1.0, ls="--"))
    ax.plot([6.75, 6.75], [0.3, 5.4], color=GREY, lw=1.2, ls="--")
    save(fig, OUT, "k8s22-spread.svg")


# ── 6절: Pending ──────────────────────────────────────────────────
def pending():
    fig, ax = base(lim=(12, 5.6), size=(7.2, 3.35), frame=False)
    y = table(ax, 0.2, 3.8, [
        ("라벨 only=ledger", ["✗", "✓", "✗", "✗"], {0: "hot", 2: "hot", 3: "hot"}),
        ("남은 칸", ["", "✗", "", ""], {1: "hot"}),
        ("결과", ["✗", "✗", "✗", "✗"], {0: "hot", 1: "hot", 2: "hot", 3: "hot"}),
    ], head_w=2.3)
    label(ax, 11.3, y, "Pending", fs=11, color=RED, bold=True, ha="right")
    box(ax, 0.2, 0.2, 11.6, 1.2, fc=PAPER, round_=False)
    label(ax, 0.45, 1.0, "0/4 nodes are available: 1 Insufficient cpu,", fs=9.5, ha="left", family=MONO)
    label(ax, 0.45, 0.55, "3 node(s) didn't match Pod's node affinity/selector.", fs=9.5, ha="left", family=MONO)
    save(fig, OUT, "k8s22-pending.svg")


if __name__ == "__main__":
    opening()
    filter_score()
    bind()
    selector()
    taint()
    taint_both()
    spread()
    pending()

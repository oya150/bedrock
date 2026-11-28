"""쿠버네티스 30편 그림 만들기. 실행: python lab/fig_k8s30.py  → docs/kubernetes/img/30/*.svg

그림마다 지금 볼 곳만 빨강으로 칠한다. 그림 안 글씨는 낱말과 숫자만 둔다.
예시는 노드 A, B, C 세 대와 주문 처리 order-1~4(Deployment), 주문 장부 ledger-0(StatefulSet)을 끝까지 쓴다.
노드 B가 죽는다. 300초는 공식 문서의 기본 tolerationSeconds 다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell,  # noqa: E402
                    cylinder, label, outdir, save)
from matplotlib.patches import Circle, Rectangle  # noqa: E402

OUT = outdir("30", "kubernetes")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]


def terminal(ax, x, y, w, h, lines):
    """터미널 창. lines=[(글, 상태)] 상태는 ""·"hot"·"cmd"."""
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=1.5))
    ax.add_patch(Rectangle((x, y + h - 0.42), w, 0.42, fc=LIGHT, ec=INK, lw=1.2))
    for k, c in enumerate(("#e4572e", "#f6c445", "#8fb58f")):
        ax.add_patch(Circle((x + 0.25 + k * 0.25, y + h - 0.21), 0.07, fc=c, ec="none"))
    label(ax, x + w / 2, y + h - 0.21, "터미널", fs=10, color=INK)
    ty = y + h - 0.8
    for s, st in lines:
        if st == "hot":
            ax.add_patch(Rectangle((x + 0.12, ty - 0.22), w - 0.24, 0.44, fc=PINK, ec=RED, lw=1.4))
        ax.text(x + 0.25, ty, s, fontsize=11, family=MONO, ha="left", va="center",
                color=RED if st == "hot" else "#222", fontweight="bold" if st in ("hot", "cmd") else "normal")
        ty -= 0.55


def tag(ax, x, y, w, h, s, hot=False, dim=False, fs=11, bold=False, fc=None):
    box(ax, x, y, w, h, fc=fc or (PINK if hot else (LIGHT if dim else NOTE)),
        ec=RED if hot else (GREY if dim else INK), lw=2.0 if hot else 1.5)
    label(ax, x + w / 2, y + h / 2, s, fs=fs, bold=bold or hot, color=RED if hot else (GREY if dim else "#222"))


def gone(ax, x, y, w, h, s, fs=10.5):
    """지우는 중인 파드: 회색 점선 칸."""
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=GREY, lw=1.6, ls="--"))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=GREY)


def node(ax, x, y, w, h, name, dead=False, hot=False):
    ax.add_patch(Rectangle((x, y), w, h, fc=LIGHT if dead else "white", ec=RED if hot else (GREY if dead else INK),
                           lw=2.0 if hot else 1.4))
    label(ax, x + 0.2, y + h - 0.32, name, fs=11, ha="left", bold=True, color=GREY if dead else "#222")
    if dead:
        label(ax, x + w - 0.35, y + h - 0.32, "✗", fs=16, color=RED, bold=True)


# ── 1절: 몇 분 뒤의 파드 목록 ──────────────────────────────────────
def opening():
    fig, ax = canvas(7.2, 3.0, 12, 5.0)
    rows = [("$ kubectl get pods -o wide", "cmd"), ("NAME       STATUS        NODE", ""),
            ("order-1    Running       A", ""), ("order-2    Terminating   B", "hot"),
            ("order-3    Running       C", ""), ("order-4    Running       C", "hot"),
            ("ledger-0   Terminating   B", "hot")]
    terminal(ax, 0.3, 0.2, 11.4, 4.6, rows)
    save(fig, OUT, "k8s30-open.svg")


# ── 1절: 하트비트가 끊기고 Unknown ───────────────────────────────
def beat():
    fig, ax = canvas(7.6, 2.8, 15, 5.2)
    X0, CUT, UNK, X1 = 3.0, 7.4, 11.2, 14.7
    label(ax, 0.2, 3.7, "노드 B\nkubelet", fs=11, ha="left")
    ax.plot([X0, X1], [3.4, 3.4], color=INK, lw=1.3)
    for x in (3.4, 4.2, 5.0, 5.8, 6.6):
        ax.plot([x, x], [3.4, 4.1], color=INK, lw=2.4)
    label(ax, 5.0, 4.5, "신호", fs=10.5, color=INK)
    label(ax, CUT, 3.75, "✗", fs=17, color=RED, bold=True)
    label(ax, CUT, 4.5, "전원 꺼짐", fs=10.5, color=RED, bold=True)
    ax.plot([CUT, CUT, UNK, UNK], [2.95, 2.75, 2.75, 2.95], color=RED, lw=2)
    label(ax, (CUT + UNK) / 2, 2.4, "정해 둔 시간", fs=11, color=RED, bold=True)
    label(ax, 0.2, 1.1, "노드 상태", fs=11, ha="left")
    ax.add_patch(Rectangle((X0, 0.8), UNK - X0, 0.6, fc=LIGHT, ec=GREY, lw=1.2))
    label(ax, (X0 + UNK) / 2, 1.1, "Ready", fs=11, color=INK)
    ax.add_patch(Rectangle((UNK, 0.8), X1 - UNK, 0.6, fc=PINK, ec=RED, lw=2))
    label(ax, (UNK + X1) / 2, 1.1, "Unknown", fs=11.5, color=RED, bold=True)
    ax.plot([UNK, UNK], [1.45, 2.7], color=RED, lw=1.2, ls="--")
    save(fig, OUT, "k8s30-beat.svg")


# ── 2절: 표시를 붙이고 주소 목록에서 빼요 ─────────────────────────
def taint():
    fig, ax = canvas(7.6, 3.0, 15, 5.6)
    node(ax, 0.3, 0.4, 5.6, 4.0, "노드 B")
    ax.patches[-1].set_facecolor(LIGHT)
    ax.patches[-1].set_edgecolor(GREY)
    tag(ax, 3.0, 4.1, 2.7, 0.65, "unreachable", hot=True, fs=11)
    tag(ax, 0.7, 1.6, 2.3, 0.9, "order-2", dim=True)
    tag(ax, 3.3, 1.6, 2.3, 0.9, "ledger-0", dim=True)
    label(ax, 10.6, 4.55, "Service order 주소 목록", fs=11.5, bold=True)
    for k, (s, hot) in enumerate((("order-1 · A", False), ("order-2 · B", True), ("order-3 · C", False))):
        y = 3.3 - k * 1.0
        cell(ax, 7.6, y, 6.0, 0.75, s, hot=hot, fs=12)
        if hot:
            ax.plot([7.8, 13.4], [y + 0.375, y + 0.375], color=RED, lw=2.4)
    save(fig, OUT, "k8s30-taint.svg")


# ── 3절: 300초 기다림 ────────────────────────────────────────────
def timeline():
    fig, ax = canvas(7.6, 2.0, 15, 3.8)
    arrow(ax, (0.4, 1.9), (14.7, 1.9), color=INK, lw=1.4, ms=14)
    pts = [(1.4, "신호 끊김"), (4.8, "Unknown · 표시"), (9.8, "내보내기"), (13.0, "새 파드\norder-4")]
    ax.plot([4.8, 9.8], [1.9, 1.9], color=RED, lw=6, solid_capstyle="butt")
    label(ax, 7.3, 2.6, "300초 기다림", fs=12, color=RED, bold=True)
    for x, s in pts:
        ax.add_patch(Circle((x, 1.9), 0.17, fc="white", ec=INK, lw=1.8, zorder=5))
        label(ax, x, 0.9, s, fs=11)
    save(fig, OUT, "k8s30-time.svg")


# ── 3절: Deployment 가 새로 채워요 ───────────────────────────────
def replace():
    fig, ax = canvas(7.6, 2.9, 15, 5.0)
    W = 4.6
    xs = [0.2, 5.2, 10.2]
    node(ax, xs[0], 0.2, W, 4.4, "노드 A")
    node(ax, xs[1], 0.2, W, 4.4, "노드 B", dead=True)
    node(ax, xs[2], 0.2, W, 4.4, "노드 C")
    tag(ax, xs[0] + 0.5, 2.3, 3.6, 1.0, "order-1")
    gone(ax, xs[1] + 0.5, 2.3, 3.6, 1.0, "order-2\nTerminating")
    gone(ax, xs[1] + 0.5, 0.75, 3.6, 1.0, "ledger-0\nTerminating")
    tag(ax, xs[2] + 0.5, 2.3, 3.6, 1.0, "order-3")
    tag(ax, xs[2] + 0.5, 0.75, 3.6, 1.0, "order-4", hot=True)
    save(fig, OUT, "k8s30-replace.svg")


# ── 4절: 컨트롤 플레인에는 똑같이 보여요 ─────────────────────────
def same():
    fig, ax = canvas(7.6, 3.6, 15, 6.8)
    for x0, title, cut in ((0.2, "전원 꺼짐", False), (7.8, "선만 끊김", True)):
        ax.add_patch(Rectangle((x0, 0.2), 7.0, 6.4, fill=False, ec=RED if cut else INK, lw=2.0 if cut else 1.3))
        label(ax, x0 + 3.5, 6.2, title, fs=12.5, bold=True, color=RED if cut else "#222")
        tag(ax, x0 + 1.5, 4.75, 4.0, 0.85, "컨트롤 플레인", fc=PAPER)
        label(ax, x0 + 3.95, 3.95, "신호 없음", fs=10.5, ha="left", color=INK)
        ax.plot([x0 + 3.5, x0 + 3.5], [4.7, 3.25], color=GREY, lw=1.6)
        label(ax, x0 + 3.5, 3.95, "✗", fs=17, bold=True, color=RED if cut else GREY)
        node(ax, x0 + 0.6, 0.5, 5.8, 2.7, "노드 B")
        if not cut:
            ax.patches[-1].set_facecolor(LIGHT)
            ax.patches[-1].set_edgecolor(GREY)
            label(ax, x0 + 3.5, 1.5, "꺼짐", fs=12, color=GREY)
        else:
            tag(ax, x0 + 0.9, 1.0, 2.8, 1.0, "ledger-0\n쓰는 중", hot=True, fs=10.5)
            cylinder(ax, x0 + 4.7, 0.95, 1.2, 0.8, "", fc=NOTE)
            label(ax, x0 + 5.3, 1.35, "장부", fs=10)
            arrow(ax, (x0 + 3.8, 1.5), (x0 + 4.6, 1.4), color=RED, ms=13, lw=2)
    save(fig, OUT, "k8s30-same.svg")


# ── 5절: 장부 하나에 두 파드가 쓰면 ───────────────────────────────
def two():
    fig, ax = canvas(7.6, 2.3, 15, 4.1)
    cylinder(ax, 6.2, 0.7, 2.6, 1.5, "주문 장부 디스크", fc=PINK, ec=RED, color=RED)
    label(ax, 7.5, 3.45, "✗ 두 곳에서 쓰기", fs=12.5, color=RED, bold=True)
    tag(ax, 0.3, 0.9, 3.8, 1.3, "노드 A\n새 ledger-0", hot=True, fs=11)
    tag(ax, 10.9, 0.9, 3.8, 1.3, "노드 B\n옛 ledger-0", hot=True, fs=11)
    arrow(ax, (4.2, 1.55), (6.1, 1.45), color=RED, ms=15, lw=2.2)
    arrow(ax, (10.8, 1.55), (8.9, 1.45), color=RED, ms=15, lw=2.2)
    save(fig, OUT, "k8s30-two.svg")


# ── 5절: 사람이 확인하고 옮겨요 ──────────────────────────────────
def fence():
    fig, ax = canvas(7.6, 1.9, 15, 3.4)
    steps = [("① 사람\n노드 B 꺼짐 확인", False), ("② 노드 B에\nout-of-service", True),
             ("③ ledger-0 지움\n디스크 뗌", False), ("④ 노드 A에\n새 ledger-0\n디스크 붙임", False)]
    W, G = 3.1, 0.6
    for k, (s, hot) in enumerate(steps):
        x = 0.2 + k * (W + G)
        tag(ax, x, 0.4, W, 2.4, s, hot=hot, fs=10.5)
        if k < 3:
            arrow(ax, (x + W + 0.08, 1.6), (x + W + G - 0.08, 1.6), color=INK, ms=13, lw=1.6)
    save(fig, OUT, "k8s30-fence.svg")


# ── 6절: 파드 종류마다 ──────────────────────────────────────────
def kinds():
    fig, ax = canvas(8.8, 3.4, 17.4, 6.2)
    tag(ax, 0.2, 2.55, 3.0, 1.1, "노드가 죽으면", fs=11.5, bold=True, fc=PAPER)
    rows = [("Deployment", "기본 설정에서는 300초 뒤 다른 노드에 새로", False),
            ("StatefulSet", "사람이 확인할 때까지 기다림", True),
            ("DaemonSet", "그 노드에 남음", False),
            ("컨트롤러 없는 파드", "돌아오지 않음", False)]
    for k, (kind, res, hot) in enumerate(rows):
        y = 4.9 - k * 1.45
        tag(ax, 4.4, y, 3.8, 0.95, kind, hot=hot, fs=11)
        arrow(ax, (3.3, 3.1), (4.3, y + 0.47), color=RED if hot else GREY, ms=12, lw=1.5)
        arrow(ax, (8.3, y + 0.47), (8.9, y + 0.47), color=RED if hot else INK, ms=12, lw=1.5)
        tag(ax, 9.0, y, 8.2, 0.95, res, hot=hot, fs=11, fc="white" if not hot else None)
    save(fig, OUT, "k8s30-kinds.svg")


if __name__ == "__main__":
    opening()
    beat()
    taint()
    timeline()
    replace()
    same()
    two()
    fence()
    kinds()

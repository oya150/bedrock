"""쿠버네티스 27편 그림 만들기. 실행: python lab/fig_k8s27.py  → docs/kubernetes/img/27/*.svg

예시는 9편 6절의 주문 장부 파드 셋(headless Service ledger, 10.1.0.21~23)과
11·12편의 주문 장부 디스크를 잇는다. StatefulSet 이름은 ledger, 파드는 ledger-0, 1, 2.
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cylinder,  # noqa: E402
                    label, outdir, save, stage)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("27", topic="kubernetes")
NX = {"A": 0.25, "B": 3.2, "C": 6.15}
NW, NY, NH = 2.65, 1.9, 2.3


def cross(ax, x, y, s=0.25, color=RED):
    ax.plot([x - s, x + s], [y - s, y + s], color=color, lw=2.6)
    ax.plot([x - s, x + s], [y + s, y - s], color=color, lw=2.6)


def node(ax, n):
    x = NX[n]
    box(ax, x, NY, NW, NH, fc="white", ec=INK, lw=1.4)
    label(ax, x + 0.15, NY + NH - 0.25, f"노드 {n}", fs=10, ha="left", bold=True, color=INK)


def pod(ax, x, y, name, w=2.35, h=0.6, hot=False, dim=False, fs=9.5):
    c = RED if hot else (GREY if dim else "#222")
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE),
        ec=RED if hot else (GREY if dim else INK), lw=1.8 if hot else 1.2)
    label(ax, x + w / 2, y + h / 2, name, fs=fs, color=c, bold=hot)


def disk(ax, x, y, name, hot=False, dim=False, w=1.9):
    c = RED if hot else (GREY if dim else INK)
    cylinder(ax, x, y, w, 0.55, "", fc=PINK if hot else (LIGHT if dim else NOTE), ec=c)
    label(ax, x + w / 2, y - 0.45, name, fs=9.5, color=c, bold=hot)


# ── 그림 1: Deployment로 띄운 장부 셋이 신청서 하나를 두고 다퉈요 ───────────
def deploy():
    fig, ax = canvas(6.6, 3.3, 9.1, 4.5)
    names = {"A": "ledger-6d4f-k2m8x", "B": "ledger-6d4f-q7w3n", "C": "ledger-6d4f-t5z9c"}
    for n in "ABC":
        node(ax, n)
        pod(ax, NX[n] + 0.15, 2.5, names[n], fs=9)
    disk(ax, 3.6, 0.55, "PVC  ledger-data")
    ax.plot([NX["A"] + 1.32, 4.1], [2.45, 1.2], color=INK, lw=1.8)
    label(ax, 2.55, 1.95, "붙음", fs=10, color=INK)
    for n, tx in (("B", 4.55), ("C", 5.1)):
        ax.plot([NX[n] + 1.32, tx], [2.45, 1.2], color=RED, lw=1.8, ls="--")
    cross(ax, NX["B"] + 1.05, 2.0)
    cross(ax, NX["C"] + 0.75, 2.0)
    label(ax, 7.6, 1.2, "못 붙임", fs=10.5, color=RED, bold=True)
    save(fig, OUT, "k8s27-deploy.svg")


# ── 그림 2: 다시 뜬 파드의 이름 (Deployment와 StatefulSet) ─────────────────
def names():
    fig, ax = canvas(7.2, 2.3, 12, 3.8)
    for x0, title, before, after in ((0.2, "Deployment", "ledger-6d4f-q7w3n", "ledger-6d4f-h8r2v"),
                                     (6.2, "StatefulSet", "ledger-1", "ledger-1")):
        box(ax, x0, 0.2, 5.6, 3.3, fc=PAPER)
        label(ax, x0 + 2.8, 3.1, title, fs=11, bold=True, color=INK)
        pod(ax, x0 + 0.3, 1.95, before, w=2.3, dim=True, fs=8.5)
        label(ax, x0 + 1.45, 1.55, "지워짐", fs=9.5, color=GREY)
        arrow(ax, (x0 + 2.7, 2.25), (x0 + 3.0, 2.25), color=INK, ms=12)
        pod(ax, x0 + 3.05, 1.95, after, w=2.3, hot=True, fs=8.5)
        label(ax, x0 + 4.2, 1.55, "새 파드", fs=9.5, color=RED)
        label(ax, x0 + 2.8, 0.7, "새 이름" if title == "Deployment" else "같은 이름", fs=11,
              color=RED, bold=True)
    save(fig, OUT, "k8s27-names.svg")


# ── 그림 3: 신청서 틀로 파드마다 자기 PVC를 찍어 내요 ─────────────────────
def claims():
    fig, ax = canvas(7.2, 2.9, 12, 4.8)
    box(ax, 0.2, 1.4, 3.3, 2.0, fc=NOTE)
    label(ax, 1.85, 3.0, "volumeClaimTemplates", fs=9.5, bold=True, color=INK)
    label(ax, 1.85, 2.4, "data", fs=11)
    label(ax, 1.85, 1.85, "10Gi", fs=11)
    for k in range(3):
        y = 3.6 - k * 1.45
        arrow(ax, (3.6, 2.4), (4.4, y + 0.3), color=INK, ms=11, lw=1.5)
        pod(ax, 4.5, y, f"ledger-{k}", w=2.2)
        ax.plot([6.75, 7.75], [y + 0.3, y + 0.3], color=RED, lw=2.2)
        box(ax, 7.85, y, 3.9, 0.6, fc=PINK, ec=RED, lw=1.8)
        label(ax, 9.8, y + 0.3, f"PVC  data-ledger-{k}", fs=10, color=RED, bold=True)
    save(fig, OUT, "k8s27-claims.svg")


# ── 그림 4~5: 다시 뜬 ledger-1이 자기 PVC를 찾아 붙여요 (장면 띠 2장) ────────
def reattach(ax, step):
    for n in "ABC":
        node(ax, n)
    pod(ax, NX["A"] + 0.15, 3.0, "ledger-0")
    pod(ax, NX["C"] + 0.15, 3.0, "ledger-2")
    dx = {0: NX["A"] + 0.37, 1: NX["B"] + 0.37, 2: NX["C"] + 0.37}
    for k in range(3):
        disk(ax, dx[k], 0.55, f"data-ledger-{k}", hot=(k == 1 and step == 2))
    ax.plot([NX["A"] + 1.32, NX["A"] + 1.32], [2.95, 1.2], color=GREY, lw=1.4)
    ax.plot([NX["C"] + 1.32, NX["C"] + 1.32], [2.95, 1.2], color=GREY, lw=1.4)
    if step == 1:
        pod(ax, NX["B"] + 0.15, 3.0, "ledger-1", dim=True)
        cross(ax, NX["B"] + 1.32, 3.3, s=0.3)
        ax.plot([NX["B"] + 1.32, NX["B"] + 1.32], [2.95, 1.2], color=GREY, lw=1.4, ls="--")
        label(ax, NX["B"] + 1.32, 2.4, "지워짐", fs=10, color=RED, bold=True)
    else:
        pod(ax, NX["C"] + 0.15, 2.2, "ledger-1", hot=True)
        ax.plot([NX["C"] + 0.6, NX["B"] + 1.32], [2.15, 1.2], color=RED, lw=2.2)
        label(ax, 3.85, 1.55, "다시 붙임", fs=10, color=RED, bold=True)


# ── 그림 6: headless Service가 파드마다 이름을 줘요 ───────────────────────
def dns():
    fig, ax = canvas(7.2, 2.6, 12, 4.3)
    pod(ax, 0.2, 1.8, "주문 처리 파드", w=2.4)
    box(ax, 3.6, 2.45, 4.3, 1.75, fc=PAPER, round_=False)
    label(ax, 5.75, 3.95, "DNS", fs=10, bold=True, color=INK)
    rows = [("ledger-0.ledger", "10.1.0.21"), ("ledger-1.ledger", "10.1.0.22"), ("ledger-2.ledger", "10.1.0.23")]
    for k, (nm, ip) in enumerate(rows):
        y = 3.5 - k * 0.45
        c = RED if k == 0 else "#222"
        label(ax, 3.8, y, nm, fs=9.5, ha="left", color=c, bold=(k == 0))
        label(ax, 7.75, y, ip, fs=9.5, ha="right", color=c, bold=(k == 0))
    arrow(ax, (2.0, 2.45), (3.55, 3.5), color=RED, ms=12, rad=-0.2)
    label(ax, 2.3, 3.35, "① 묻기", fs=9.5, color=RED)
    arrow(ax, (3.55, 3.2), (2.4, 2.45), color=RED, ms=12, rad=-0.2)
    label(ax, 3.15, 2.45, "②", fs=9.5, color=RED)
    for k in range(3):
        y = 3.2 - k * 1.2
        pod(ax, 9.2, y, f"ledger-{k}", w=2.5, hot=(k == 0))
    arrow(ax, (2.65, 2.0), (9.15, 3.4), color=RED, ms=13, lw=2.2, rad=0.25)
    label(ax, 6.3, 1.65, "③ 쓰기", fs=10, color=RED, bold=True)
    save(fig, OUT, "k8s27-dns.svg")


# ── 그림 7: 0부터 차례로 띄우고 큰 번호부터 내려요 ────────────────────────
def order():
    fig, ax = canvas(7.2, 2.4, 12, 4.0)
    rows = (("늘릴 때", [0, 1, 2], 2.65, True), ("줄일 때 · 바꿀 때", [2, 1, 0], 0.55, False))
    for title, seq, y, hot in rows:
        label(ax, 0.2, y + 0.95, title, fs=10.5, ha="left", bold=True, color=RED if hot else INK)
        for j, k in enumerate(seq):
            x = 0.2 + j * 4.0
            pod(ax, x, y, f"ledger-{k}", w=2.3, hot=(hot and j == 0))
            label(ax, x + 1.15, y - 0.3, f"{j + 1}번째", fs=9, color=RED if (hot and j == 0) else INK)
            if j < 2:
                arrow(ax, (x + 2.4, y + 0.3), (x + 3.9, y + 0.3), color=RED if hot else INK, ms=12)
                label(ax, x + 3.15, y + 0.62, "준비 ✓" if hot else "다 내림", fs=9, color=RED if hot else INK)
    save(fig, OUT, "k8s27-order.svg")


# ── 그림 8: 판단 ───────────────────────────────────────────────────
def decide():
    fig, ax = canvas(10, 4.2, 15, 6.4)
    box(ax, 0.3, 4.6, 6.0, 1.3, fc=NOTE)
    label(ax, 3.3, 5.25, "파드끼리 바꿔 써도 되나요?", fs=10.5, bold=True)
    arrow(ax, (6.4, 5.25), (8.4, 5.25))
    label(ax, 7.4, 5.55, "예", fs=10, color=INK)
    box(ax, 8.5, 4.6, 6.2, 1.3, fc=PAPER)
    label(ax, 11.6, 5.25, "Deployment", fs=10.5)
    arrow(ax, (3.3, 4.5), (3.3, 3.5), color=RED)
    label(ax, 3.6, 4.0, "아니요", fs=10, color=RED, ha="left")
    box(ax, 0.3, 2.2, 6.0, 1.2, fc=NOTE)
    label(ax, 3.3, 2.8, "파드마다 자기 디스크가 있나요?", fs=10.5, bold=True)
    arrow(ax, (6.4, 2.8), (8.4, 2.8))
    label(ax, 7.4, 3.1, "아니요", fs=10, color=INK)
    box(ax, 8.5, 2.2, 6.2, 1.2, fc=PAPER)
    label(ax, 11.6, 2.8, "StatefulSet", fs=10.5)
    arrow(ax, (3.3, 2.1), (3.3, 1.3), color=RED)
    label(ax, 3.6, 1.7, "예", fs=10, color=RED, ha="left")
    box(ax, 0.3, 0.1, 6.0, 1.1, fc=PINK, ec=RED)
    label(ax, 3.3, 0.65, "StatefulSet + 신청서 틀", fs=11.5, color=RED, bold=True)
    save(fig, OUT, "k8s27-decide.svg")


if __name__ == "__main__":
    deploy()
    names()
    claims()
    stage(reattach, 2, OUT, "k8s27-reattach", (6.6, 3.3), (9.1, 4.5))
    dns()
    order()
    decide()

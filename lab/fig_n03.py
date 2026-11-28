"""네트워크 3편(UDP) 그림 만들기. 실행: python lab/fig_n03.py  → docs/network/img/03/*.svg

예시는 빵집 주문 앱 하나를 편 끝까지 잇는다.
휴대폰이 빵집 서버 주소를 묻는 장면과 케이크 영상 통화 장면이다.
그림 안 글씨는 낱말과 숫자만 둔다. 주소는 문서용으로 비워 둔 이름과 숫자(bakery.example, 192.0.2.53, 203.0.113.10)다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "network")


def make(draw, name, w, h, xmax, ymax, y0=0):
    """가로 0~xmax, 세로 y0~ymax 만 남겨 그린다. 빈 아래쪽이 남지 않게."""
    fig, ax = canvas(w, h * (ymax - y0) / ymax, xmax, ymax)
    ax.set_ylim(y0, ymax)
    draw(ax)
    save(fig, OUT, name)


def machine(ax, x, y, w, h, name, hot=False):
    box(ax, x, y, w, h, fc=PINK if hot else NOTE, ec=RED if hot else INK)
    label(ax, x + w / 2, y + h / 2, name, fs=12, color=RED if hot else "#222", bold=hot)


# ── 그림 1: 주문 페이지를 열기 전에 주소부터 물어요 ─────────────────
def open_(ax):
    machine(ax, 0.4, 2.2, 2.0, 1.4, "휴대폰")
    machine(ax, 8.4, 4.2, 3.0, 1.2, "DNS 서버")
    machine(ax, 8.4, 0.4, 3.0, 1.2, "빵집 서버")
    arrow(ax, (2.5, 3.45), (8.3, 4.95), color=RED)
    label(ax, 5.2, 4.75, "bakery.example ?", fs=11.5, color=RED, bold=True, rotation=14)
    arrow(ax, (8.3, 4.45), (2.5, 3.15), color=RED)
    label(ax, 5.9, 3.45, "203.0.113.10", fs=11.5, color=RED, bold=True, rotation=14)
    arrow(ax, (2.5, 2.5), (8.3, 1.0), color=GREY, style="-|>")
    label(ax, 5.6, 1.35, "주문 페이지", fs=11, color=INK, rotation=-14)
    label(ax, 9.9, 3.75, "192.0.2.53", fs=10, color=INK)
    label(ax, 9.9, 1.95, "203.0.113.10", fs=10, color=INK)


# ── 그림 2: TCP와 UDP로 물을 때 오가는 조각 ─────────────────────────
def lanes(ax, x0, title, rows, top=6.2, bottom=0.3):
    """주고받기 그림. rows=[(방향 '>' 또는 '<' 또는 '기다림', 글자, 빨강?, 잃음?)]"""
    label(ax, x0 + 2.4, top + 0.75, title, fs=14, bold=True)
    label(ax, x0 + 0.6, top + 0.25, "휴대폰", fs=10.5, color=INK)
    label(ax, x0 + 4.2, top + 0.25, "DNS 서버", fs=10.5, color=INK)
    for x in (x0 + 0.6, x0 + 4.2):
        ax.plot([x, x], [bottom, top], color=GREY, lw=2)
    y = top - 0.55
    for d, s, hot, lost in rows:
        c = RED if hot else INK
        if d == "기다림":
            ax.plot([x0 + 0.6, x0 + 0.6], [y + 0.45, y - 0.45], color=RED, lw=5)
            label(ax, x0 + 0.8, y, s, fs=11, color=RED, ha="left", bold=True)
            y -= 0.95
            continue
        a, b = (x0 + 0.65, x0 + 4.15) if d == ">" else (x0 + 4.15, x0 + 0.65)
        if lost:
            ax.plot([a, x0 + 2.4], [y, y - 0.2], color=RED, lw=2, ls="--")
            label(ax, x0 + 2.55, y - 0.25, "✗", fs=16, color=RED, bold=True)
        else:
            arrow(ax, (a, y), (b, y - 0.4), color=c, ms=13, lw=1.8)
        label(ax, x0 + 2.4, y + 0.1, s, fs=10.5, color=c, bold=hot)
        y -= 0.95
    return y


def seq(ax):
    lanes(ax, 0.2, "TCP", bottom=0.9, rows=[(">", "SYN", False, False), ("<", "SYN + ACK", False, False),
                          (">", "ACK", False, False), (">", "질문", True, False), ("<", "답", True, False)])
    lanes(ax, 6.6, "UDP", bottom=0.9, rows=[(">", "질문", True, False), ("<", "답", True, False)])
    label(ax, 11.6, 3.3, "시간 ↓", fs=10, color=INK, rotation=90)


# ── 그림 3: UDP 조각 한 개의 생김새 ─────────────────────────────────
def header(ax):
    parts = [("IP", [("받는 주소", "192.0.2.53", False)], 0.3, 2.6),
             ("UDP", [("보내는 포트", "50000", True), ("받는 포트", "53", True),
                      ("길이", "", False), ("체크섬", "", False)], 3.05, 6.4),
             ("내용", [("", "bakery.example ?", False)], 9.6, 2.9)]
    for name, fields, x, w in parts:
        hot = name == "UDP"
        label(ax, x + w / 2, 3.1, name, fs=12.5, bold=True, color=RED if hot else INK)
        fw = w / len(fields)
        for k, (top, val, h) in enumerate(fields):
            fx = x + k * fw
            if top:
                label(ax, fx + fw / 2, 2.45, top, fs=9.5, color=RED if h else INK)
            cell(ax, fx, 1.3, fw, 0.85, val, hot=h, fs=10.5, fc=PAPER if name == "IP" else None)
    ax.add_patch(Rectangle((0.2, 1.15), 12.4, 1.15, fill=False, ec=INK, lw=1.0, ls=":"))
    label(ax, 6.4, 0.65, "조각 한 개", fs=10.5, color=INK)


# ── 그림 4: 질문이 사라지면 프로그램이 다시 물어요 ──────────────────
def lost(ax):
    lanes(ax, 3.4, "UDP", [(">", "질문", False, True), ("기다림", "기다림", True, False),
                           (">", "다시 질문", True, False), ("<", "답", True, False)], top=5.0, bottom=0.6)


# ── 그림 5·6: 영상 통화 장면 1~6, 3번이 사라졌을 때 ─────────────────
def frames(ax, screen, title):
    label(ax, 0.2, 4.6, "보낸 장면", fs=10.5, ha="left", color=INK)
    label(ax, 0.2, 3.3, "도착", fs=10.5, ha="left", color=INK)
    label(ax, 0.2, 1.75, title, fs=10.5, ha="left", color=RED, bold=True)
    X0, W = 2.0, 1.05
    for k in range(6):
        cell(ax, X0 + k * W, 4.35, W - 0.12, 0.55, k + 1, fs=11)
        if k == 2:
            ax.add_patch(Rectangle((X0 + k * W, 3.05), W - 0.12, 0.55, fc="white", ec=RED, lw=1.5, ls="--"))
            label(ax, X0 + k * W + (W - 0.12) / 2, 3.32, "✗", fs=14, color=RED, bold=True)
        else:
            cell(ax, X0 + k * W, 3.05, W - 0.12, 0.55, k + 1, fs=11)
    for k, (s, hot) in enumerate(screen):
        cell(ax, X0 + k * W, 1.5, W - 0.12, 0.55, s, hot=hot, fs=11)
    for k in range(8):
        label(ax, X0 + k * W + (W - 0.12) / 2, 0.95, k + 1, fs=9, color=INK)
    label(ax, X0 - 0.15, 0.95, "차례", fs=9, color=INK, ha="right")


def wait(ax):
    frames(ax, [(1, False), (2, False), ("멈춤", True), ("멈춤", True), (3, False), (4, False), (5, False), (6, False)],
           "기다리면")


def skip(ax):
    frames(ax, [(1, False), (2, False), (2, True), (4, False), (5, False), (6, False)], "건너뛰면")


# ── 그림 7: 무엇에 무엇을 고르나 ────────────────────────────────────
def choose(ax):
    cols = [("빠짐없이", 4.2), ("바로", 6.6), ("고른 것", 9.0)]
    for s, x in cols:
        label(ax, x + 1.1, 4.3, s, fs=11.5, bold=True, color=INK)
    rows = [("주문 보내기", "✓", "", "TCP"), ("주소 묻기", "", "✓", "UDP"), ("영상 통화", "", "✓", "UDP")]
    for r, (name, a, b, pick) in enumerate(rows):
        y = 3.2 - r * 1.05
        cell(ax, 0.6, y, 3.4, 0.8, name, fs=12)
        cell(ax, 4.2, y, 2.2, 0.8, a, fs=13)
        cell(ax, 6.6, y, 2.2, 0.8, b, fs=13)
        cell(ax, 9.0, y, 2.2, 0.8, pick, hot=pick == "UDP", fs=12.5)


if __name__ == "__main__":
    make(open_, "n03-open.svg", 7.2, 3.6, 12, 6)
    make(seq, "n03-seq.svg", 7.2, 3.9, 12, 7.1, 0.7)
    make(header, "n03-header.svg", 7.6, 2.2, 12.8, 3.5, 0.4)
    make(lost, "n03-lost.svg", 7.2, 3.6, 12, 6.0, 0.4)
    make(wait, "n03-wait.svg", 7.2, 3.0, 11, 5.1, 0.6)
    make(skip, "n03-skip.svg", 7.2, 3.0, 11, 5.1, 0.6)
    make(choose, "n03-choose.svg", 7.2, 2.9, 12, 4.8, 0.8)

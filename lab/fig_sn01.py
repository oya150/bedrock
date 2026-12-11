"""서버 네트워크 1편 그림 만들기. 실행: python lab/fig_sn01.py  → docs/server-network/img/01/*.svg

예시는 이 편 안에서만 쓴다. 카페 와이파이의 노트북이 서버에 로그인 토큰과 송금 금액을 보낸다.
키 교환 숫자: 공개 2, 11. 노트북 비밀 3 → 8, 서버 비밀 4 → 5, 둘 다 열쇠 4.
가운데 가짜 비밀 6 → 9. 노트북-가짜 열쇠 3, 가짜-서버 열쇠 5.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "데이터가 가는 길" 하나로만 쓴다. 확인은 화살촉 없는 선으로 그린다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402

OUT = outdir("01", "server-network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]

# 키 교환 숫자 검산
assert pow(2, 3, 11) == 8 and pow(2, 4, 11) == 5 and pow(5, 3, 11) == pow(8, 4, 11) == 4
assert pow(2, 6, 11) == 9 and pow(9, 3, 11) == pow(8, 6, 11) == 3 and pow(9, 4, 11) == pow(5, 6, 11) == 5


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, w=2.2, h=0.8, hot=False):
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.0 if hot else 1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=11.5, bold=True, color=RED if hot else "#222")


def note(ax, x, y, w, h, lines):
    """쪽지 하나. lines = [(글, 고정폭?, 빨강?)] 위에서 아래로."""
    box(ax, x, y, w, h, fc=NOTE, ec=INK, lw=1.2, round_=False)
    step = h / (len(lines) + 1)
    for k, (s, mono, hot) in enumerate(lines):
        kw = {"family": MONO} if mono else {}
        label(ax, x + 0.2, y + h - step * (k + 1), s, fs=10.5, ha="left",
              color=RED if hot else "#222", bold=hot, **kw)


# ── 그림 1: 그냥 HTTP와 잠근 HTTP에서 중간에 보이는 것 ─────────────────
def plain(ax):
    for top, title, lines in [
        (5.5, "HTTP", [("Authorization: Bearer abc123", True, True), ("amount=10", True, False)]),
        (2.1, "HTTPS", [("9f 2c 71 e0 5a d3 08 c6", True, True), ("검사값 b3", False, True)]),
    ]:
        label(ax, 0.1, top + 0.4, title, fs=12, ha="left", bold=True)
        node(ax, 1.6, top, "노트북")
        node(ax, 5.6, top, "중간 컴퓨터")
        node(ax, 9.6, top, "서버")
        arrow(ax, (3.95, top + 0.4), (5.45, top + 0.4), ms=12, lw=1.6)
        arrow(ax, (7.95, top + 0.4), (9.45, top + 0.4), ms=12, lw=1.6)
        ax.plot([6.7, 6.7], [top - 0.1, top - 0.35], color=INK, lw=1.2)
        note(ax, 4.2, top - 1.95, 5.0, 1.6, lines)


# ── 그림 2: 재료만 주고받아 둘 다 열쇠 4 ────────────────────────────
def exchange(ax):
    for x, name, secret in [(0.3, "노트북", "비밀 3"), (9.6, "서버", "비밀 4")]:
        box(ax, x, 1.7, 3.2, 2.7, fc=PAPER, ec=INK, lw=1.6)
        label(ax, x + 1.6, 4.0, name, fs=12, bold=True)
        label(ax, x + 1.6, 3.2, secret, fs=11)
        box(ax, x + 0.7, 1.95, 1.8, 0.7, fc=PINK, ec=RED, lw=2.0)
        label(ax, x + 1.6, 2.3, "열쇠 4", fs=11.5, color=RED, bold=True)
    label(ax, 6.65, 4.65, "공개 2, 11", fs=11, color=INK)
    arrow(ax, (3.7, 3.6), (9.4, 3.6), ms=13, lw=1.8)
    label(ax, 6.65, 3.9, "8", fs=13, bold=True)
    arrow(ax, (9.4, 2.8), (3.7, 2.8), ms=13, lw=1.8)
    label(ax, 6.65, 3.1, "5", fs=13, bold=True)
    box(ax, 4.6, 0.2, 4.1, 1.15, fc=LIGHT, ec=GREY, lw=1.3)
    label(ax, 6.65, 1.0, "중간에서 보이는 것", fs=10, color=INK)
    label(ax, 6.65, 0.5, "2   11   8   5", fs=12, bold=True)


# ── 그림 3: 가운데 가짜가 끼면 열쇠가 둘로 갈린다 ────────────────────
def mitm(ax):
    y = 2.4
    node(ax, 0.3, y, "노트북")
    node(ax, 5.4, y, "가짜", hot=True)
    node(ax, 10.5, y, "서버")
    label(ax, 6.5, y + 1.15, "비밀 6", fs=10.5, color=RED)
    for a, b in [(2.65, 5.25), (7.75, 10.35)]:
        arrow(ax, (a, y + 0.6), (b, y + 0.6), ms=12, lw=1.6)
        arrow(ax, (b, y + 0.2), (a, y + 0.2), ms=12, lw=1.6)
    label(ax, 3.95, y + 0.9, "8", fs=12, bold=True)
    label(ax, 3.95, y - 0.1, "9", fs=12, bold=True)
    label(ax, 9.05, y + 0.9, "9", fs=12, bold=True)
    label(ax, 9.05, y - 0.1, "5", fs=12, bold=True)
    for x0, x1, yy, s in [(1.4, 6.4, 1.3, "열쇠 3"), (6.6, 11.6, 1.3, "열쇠 5")]:
        ax.plot([x0, x0, x1, x1], [yy + 0.25, yy, yy, yy + 0.25], color=RED, lw=1.8)
        label(ax, (x0 + x1) / 2, yy - 0.4, s, fs=12, color=RED, bold=True)


# ── 그림 4: 기관 공개키로 인증서를, 인증서 속 공개키로 서버 서명을 확인 ──
def check(ax):
    def row(x, y, w, s, hot=False, mono=False):
        box(ax, x, y, w, 0.6, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.8 if hot else 1.1, round_=False)
        kw = {"family": MONO} if mono else {}
        label(ax, x + w / 2, y + 0.3, s, fs=10.5, color=RED if hot else "#222", bold=hot, **kw)

    # 노트북 안 목록
    box(ax, 0.2, 0.3, 3.4, 3.7, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 1.9, 3.6, "노트북", fs=12, bold=True)
    label(ax, 1.9, 3.05, "미리 든 목록", fs=10, color=INK)
    row(0.5, 2.1, 2.8, "기관 공개키", hot=True)
    row(0.5, 1.35, 2.8, "…")
    row(0.5, 0.6, 2.8, "…")
    # 인증서
    box(ax, 5.2, 0.3, 3.8, 3.7, fc=NOTE, ec=INK, lw=1.6, round_=False)
    label(ax, 7.1, 3.6, "인증서", fs=12, bold=True)
    row(5.5, 2.6, 3.2, "example.com", mono=True)
    row(5.5, 1.9, 3.2, "서버 공개키", hot=True)
    row(5.5, 1.2, 3.2, "기간")
    row(5.5, 0.5, 3.2, "기관 서명")
    # 서버가 보낸 것
    box(ax, 10.2, 0.3, 3.4, 3.7, fc=PAPER, ec=INK, lw=1.6)
    label(ax, 11.9, 3.6, "서버가 보낸 것", fs=12, bold=True)
    row(10.5, 2.1, 2.8, "재료 5")
    row(10.5, 1.35, 2.8, "서버 서명", hot=True)
    # 확인 선 (화살촉 없음)
    ax.plot([3.3, 4.4, 4.4, 5.5], [2.4, 2.4, 0.8, 0.8], color=INK, lw=1.8)
    label(ax, 4.4, 2.75, "확인 1", fs=10.5, bold=True)
    ax.plot([8.7, 9.6, 9.6, 10.5], [2.2, 2.2, 1.65, 1.65], color=INK, lw=1.8)
    label(ax, 9.6, 2.55, "확인 2", fs=10.5, bold=True)


if __name__ == "__main__":
    make(plain, "sn01-plain.svg", 12.2, 6.5)
    make(exchange, "sn01-exchange.svg", 13.1, 5.0)
    make(mitm, "sn01-mitm.svg", 13.0, 3.9, y0=0.6)
    make(check, "sn01-check.svg", 13.8, 4.2)

"""서버 네트워크 3편(방화벽) 그림. 실행: python lab/fig_sn03.py  → docs/server-network/img/03/*.svg

예시는 이 편 안에서만 쓴다. 서버 203.0.113.10 에 웹 443, SSH 22, 데이터베이스 5432 가 떠 있다.
관리용 컴퓨터 198.51.100.7, 낯선 컴퓨터 198.51.100.23, 서버가 부르는 바깥 서버 203.0.113.80.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "연결이 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "server-network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, w=2.6, h=0.8, hot=False, fs=11, mono=False):
    box(ax, x, y, w, h, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.0 if hot else 1.5)
    kw = {"family": MONO} if mono else {}
    label(ax, x + w / 2, y + h / 2, name, fs=fs, bold=not mono, color=RED if hot else "#222", **kw)


def mark(ax, x, y, ok, hot=False):
    label(ax, x, y, "✓" if ok else "✗", fs=16, bold=True, color=RED if hot else INK)


def rule_table(ax, x, y, rows, hot=None, dim=(), w=4.6, h=0.62, title=None):
    """규칙 표. rows=[(번호, 조건, 동작)], 위에서 아래로. 줄마다 가운데 y 를 돌려준다."""
    if title:
        label(ax, x + w / 2, y + 0.4, title, fs=11, bold=True)
    ys = []
    for k, (no, cond, act) in enumerate(rows):
        yy = y - (k + 1) * h
        is_hot, is_dim = k == hot, k in dim
        fc = PINK if is_hot else (LIGHT if is_dim else "white")
        ec = RED if is_hot else (GREY if is_dim else INK)
        color = RED if is_hot else (GREY if is_dim else "#222")
        ax.add_patch(Rectangle((x, yy), w, h, fc=fc, ec=ec, lw=2.2 if is_hot else 1.2, zorder=2 if is_hot else 1))
        label(ax, x + 0.3, yy + h / 2, no, fs=11, color=color, bold=is_hot)
        label(ax, x + 0.65, yy + h / 2, cond, fs=11, color=color, ha="left", bold=is_hot)
        label(ax, x + w - 0.2, yy + h / 2, act, fs=11, color=color, ha="right", bold=is_hot)
        ys.append(yy + h / 2)
    return ys


# ── 그림 1: 기다리는 포트 셋이 바깥으로 난 문 셋 ─────────────────────
def doors(ax):
    box(ax, 7.6, 0.3, 4.4, 4.3, fc=PAPER, ec=INK, lw=1.5)
    label(ax, 9.8, 4.15, "203.0.113.10", fs=11.5, bold=True, family=MONO)
    ports = [("443", "웹", 3.2, False), ("22", "SSH", 2.0, False), ("5432", "데이터베이스", 0.8, True)]
    for port, name, y, hot in ports:
        box(ax, 7.3, y - 0.32, 1.3, 0.64, fc=PINK if hot else "white", ec=RED if hot else INK,
            lw=2.0 if hot else 1.3)
        label(ax, 7.95, y, port, fs=11.5, family=MONO, color=RED if hot else "#222", bold=hot)
        label(ax, 8.9, y, name, fs=11, ha="left", color=RED if hot else "#222", bold=hot)
    who = [("아무 컴퓨터", 3.2, False, False), ("198.51.100.7", 2.0, False, True),
           ("198.51.100.23", 0.8, True, True)]
    for name, y, hot, mono in who:
        node(ax, 0.2, y - 0.4, name, w=3.4, hot=hot, mono=mono)
        arrow(ax, (3.75, y), (7.2, y), color=RED if hot else INK, lw=2.0 if hot else 1.5, ms=13)
    label(ax, 5.4, 4.15, "인터넷", fs=10.5, color=INK)


# ── 그림 2: 규칙 표를 위에서부터 맞춰 본다 ───────────────────────────
def rules(ax):
    rows = [("1", "도착 443", "들임"), ("2", "도착 22", "들임"), ("3", "나머지", "막음")]
    ys = rule_table(ax, 6.4, 3.6, rows, hot=2, title="규칙 표")
    # 위 연결: 443 → 1번 줄
    box(ax, 0.2, 2.9, 3.6, 0.9, fc="white", ec=INK, lw=1.3)
    label(ax, 2.0, 3.35, "→ 443", fs=11.5, family=MONO)
    arrow(ax, (3.95, 3.35), (6.3, ys[0]), ms=13, lw=1.5)
    mark(ax, 11.5, ys[0], True)
    # 아래 연결: 5432 → 1, 2번을 지나 3번 줄
    box(ax, 0.2, 0.6, 3.6, 0.9, fc=PINK, ec=RED, lw=2.0)
    label(ax, 2.0, 1.05, "→ 5432", fs=11.5, family=MONO, color=RED, bold=True)
    arrow(ax, (3.95, 1.05), (6.3, ys[2]), color=RED, ms=13, lw=2.0)
    mark(ax, 11.5, ys[2], False, hot=True)


# ── 그림 3: 막을 문만 적은 표와 열 문만 적은 표 ──────────────────────
def default(ax):
    left = [("1", "도착 5432", "막음"), ("2", "나머지", "들임")]
    right = [("1", "도착 443", "들임"), ("2", "도착 22", "들임"), ("3", "나머지", "막음")]
    ys_l = rule_table(ax, 0.4, 3.4, left, hot=1, dim=(0,), title="막을 문만 적기")
    ys_r = rule_table(ax, 7.0, 3.4, right, dim=(0, 1), title="열 문만 적기")
    ax.plot([6.3, 6.3], [-0.1, 3.9], color=GREY, lw=1.2, ls="--")
    for x, ys, ok in [(0.4, ys_l, True), (7.0, ys_r, False)]:
        box(ax, x + 1.1, -0.1, 2.4, 0.7, fc="white", ec=INK, lw=1.3)
        label(ax, x + 2.3, 0.25, "→ 8000", fs=11.5, family=MONO)
        arrow(ax, (x + 2.3, 0.7), (x + 2.3, ys[-1] - 0.34), color=RED if ok else INK,
              lw=2.0 if ok else 1.5, ms=13)
        label(ax, x + 3.0, 1.0, "들어감" if ok else "막힘", fs=11, ha="left",
              color=RED if ok else "#222", bold=ok)


# ── 그림 4: 나갈 때 적어 둔 줄과 맞는 답만 들어온다 ──────────────────
def state(ax):
    node(ax, 0.2, 3.0, "203.0.113.10", w=3.0, mono=True)
    node(ax, 9.8, 3.0, "203.0.113.80", w=3.0, mono=True)
    ax.plot([6.6, 6.6], [-0.1, 4.4], color=INK, lw=4)
    label(ax, 6.6, 4.7, "방화벽", fs=11, bold=True)
    # 나가는 요청과 돌아오는 답
    arrow(ax, (3.35, 3.65), (9.7, 3.65), ms=13, lw=1.5)
    label(ax, 8.2, 3.95, "요청 51000 → 443", fs=10.5, color=INK)
    arrow(ax, (9.7, 3.2), (3.35, 3.2), color=RED, ms=13, lw=2.0)
    label(ax, 8.2, 2.85, "답 443 → 51000", fs=10.5, color=RED, bold=True)
    mark(ax, 3.7, 2.75, True, hot=True)
    # 방화벽이 적어 둔 연결
    label(ax, 3.2, 2.1, "적어 둔 연결", fs=10.5, color=INK)
    box(ax, 0.6, 0.8, 5.2, 1.0, fc=PINK, ec=RED, lw=2.0, round_=False)
    label(ax, 3.2, 1.52, "203.0.113.10:51000", fs=11, family=MONO, color=RED, bold=True)
    label(ax, 3.2, 1.08, "↔ 203.0.113.80:443", fs=11, family=MONO, color=RED, bold=True)
    # 적어 둔 줄이 없는 연결
    node(ax, 9.8, 0.0, "198.51.100.23", w=3.0, mono=True)
    arrow(ax, (9.7, 0.4), (6.8, 0.4), ms=12, lw=1.5)
    label(ax, 8.25, 0.75, "→ 51000", fs=10.5, family=MONO, color=INK)
    mark(ax, 6.15, 0.4, False)


if __name__ == "__main__":
    make(doors, "sn03-doors.svg", 12.2, -0.1, 4.9)
    make(rules, "sn03-rules.svg", 12.0, 0.3, 4.3)
    make(default, "sn03-default.svg", 12.4, -0.3, 4.1)
    make(state, "sn03-state.svg", 13.0, -0.3, 5.0)

"""데이터베이스 6편 그림 만들기. 실행: python lab/fig_db06.py  → docs/database/img/06/*.svg

예시는 계좌 테이블 accounts 에서 1번 계좌(50000)의 10000원을 2번 계좌(10000)로 옮기는 이체다. 이 편 안에서만 쓴다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 바뀐 내용이 옮겨 가는 길만 뜻한다.
그림 안 코드 글씨는 앞 공백으로 들여쓰지 않는다(SVG가 앞 공백을 지운다).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("06", "database")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def line(ax, x, y, w, s, hot=False, dim=False, fs=10):
    face = PINK if hot else (LIGHT if dim else NOTE)
    ax.add_patch(Rectangle((x, y), w, 0.5, fc=face, ec=RED if hot else (GREY if dim else INK), lw=1.8 if hot else 1.0))
    fam = MONO if s.isascii() else None  # 한글이 든 줄은 본문 글꼴로
    ax.text(x + 0.15, y + 0.25, s, fontsize=fs, family=fam, ha="left", va="center",
            color=RED if hot else (GREY if dim else "#222"))


# ── 그림 1: 테이블 파일의 두 곳을 따로 fsync하면 사이에 꺼질 수 있다 ──────────
def scatter(ax):
    box(ax, 0.3, 3.3, 3.2, 1.2, fc=PAPER)
    label(ax, 1.9, 4.2, "메모리", fs=11, bold=True)
    label(ax, 1.9, 3.7, "1번 40000  2번 20000", fs=10)
    # 디스크의 테이블 파일
    box(ax, 5.0, 0.3, 6.6, 4.3, fc=PAPER)
    label(ax, 8.3, 4.25, "디스크 · 테이블 파일", fs=11, bold=True)
    cell(ax, 5.5, 2.6, 2.6, 1.0, "", fs=10)
    label(ax, 6.8, 3.3, "페이지 A", fs=10, color=INK)
    label(ax, 6.8, 2.85, "1번 40000", fs=10.5)
    ax.add_patch(Rectangle((8.6, 0.7), 2.6, 1.0, fc="white", ec=RED, lw=1.6, ls="--"))
    label(ax, 9.9, 1.4, "페이지 B", fs=10, color=INK)
    label(ax, 9.9, 0.95, "2번 10000", fs=10.5, color=RED, bold=True)
    # fsync 1: 닿음
    arrow(ax, (3.6, 3.9), (5.4, 3.1), color=INK, lw=1.6, ms=13)
    label(ax, 4.4, 3.85, "fsync 1", fs=10, color=INK, family=MONO)
    # fsync 2: 가는 길에 정전
    ax.plot([1.9, 1.9, 8.5], [3.2, 1.2, 1.2], color=GREY, lw=1.4, ls="--")
    label(ax, 2.9, 1.5, "fsync 2", fs=10, color=GREY, family=MONO)
    label(ax, 4.3, 1.2, "✕", fs=18, color=RED, bold=True)
    label(ax, 4.3, 0.7, "정전", fs=10.5, color=RED, bold=True)


# ── 그림 2: 로그 끝에 적고 로그만 fsync, 테이블 파일은 나중에 ───────────────
def log(ax):
    box(ax, 3.3, 4.0, 5.4, 1.1, fc=PAPER)
    label(ax, 6.0, 4.8, "메모리", fs=11, bold=True)
    label(ax, 6.0, 4.3, "1번 40000  2번 20000", fs=10)
    # 로그 파일
    box(ax, 0.3, 0.2, 5.2, 2.9, fc=PAPER, ec=RED, lw=2.2)
    label(ax, 2.9, 2.8, "로그 파일", fs=11, bold=True, color=RED)
    for k, s in enumerate(["BEGIN", "1번 50000→40000", "2번 10000→20000", "COMMIT"]):
        line(ax, 0.6, 2.0 - k * 0.55, 4.6, s, hot=True)
    # 테이블 파일
    box(ax, 7.0, 0.2, 4.6, 2.9, fc=LIGHT, ec=GREY)
    label(ax, 9.3, 2.8, "테이블 파일", fs=11, bold=True, color=GREY)
    line(ax, 7.3, 1.45, 4.0, "1번 50000", dim=True)
    line(ax, 7.3, 0.9, 4.0, "2번 10000", dim=True)
    arrow(ax, (4.3, 3.9), (3.2, 3.2), color=RED, lw=2.2, ms=14)
    label(ax, 3.0, 3.6, "fsync", fs=10.5, color=RED, family=MONO, ha="right")
    ax.plot([7.7, 8.8], [3.9, 3.2], color=GREY, lw=1.6, ls="--")
    label(ax, 9.0, 3.6, "나중에", fs=10.5, color=INK, ha="left")


# ── 그림 3: 다시 켜면 COMMIT 있는 것은 마저 쓰고 없는 것은 버린다 ────────────
def replay(ax):
    box(ax, 0.3, 0.0, 5.2, 5.0, fc=PAPER)
    label(ax, 2.9, 4.7, "로그 파일", fs=11, bold=True)
    # 트랜잭션 A: COMMIT 있음
    box(ax, 0.55, 1.75, 4.7, 2.6, fc="white", ec=RED, lw=1.8)
    label(ax, 0.75, 4.1, "트랜잭션 A", fs=10.5, color=RED, ha="left", bold=True)
    for k, s in enumerate(["BEGIN", "1번 50000→40000", "2번 10000→20000", "COMMIT"]):
        line(ax, 0.75, 3.35 - k * 0.5, 4.3, s, hot=True, fs=9.5)
    # 트랜잭션 B: COMMIT 없음
    box(ax, 0.55, 0.2, 4.7, 1.25, fc="white", ec=GREY, lw=1.4)
    label(ax, 0.75, 1.2, "트랜잭션 B", fs=10.5, color=GREY, ha="left", bold=True)
    label(ax, 5.1, 1.2, "COMMIT 없음", fs=9.5, color=GREY, ha="right")
    line(ax, 0.75, 0.4, 1.5, "BEGIN", dim=True, fs=9.5)
    line(ax, 2.35, 0.4, 2.7, "1번 40000→30000", dim=True, fs=9.0)
    # 테이블 파일
    box(ax, 7.4, 2.2, 4.2, 2.0, fc=PAPER)
    label(ax, 9.5, 3.9, "테이블 파일", fs=11, bold=True)
    line(ax, 7.7, 3.05, 3.6, "1번 40000", hot=True)
    line(ax, 7.7, 2.5, 3.6, "2번 20000", hot=True)
    arrow(ax, (5.4, 2.6), (7.55, 3.0), color=RED, lw=2.2, ms=14)
    label(ax, 6.45, 3.3, "마저 씀", fs=10.5, color=RED, bold=True)
    label(ax, 6.45, 0.8, "✕ 버림", fs=10.5, color=INK)


# ── 그림 4: 체크포인트 앞의 로그는 다시 읽지 않는다 ───────────────────────
def checkpoint(ax):
    W, G, X0 = 1.25, 0.1, 0.4
    for k in range(8):
        x = X0 + k * (W + G) + (0.35 if k >= 6 else 0)
        cell(ax, x, 1.2, W, 0.8, f"T{k + 1}", hot=(k >= 6), dim=(k < 6), fs=11)
    xc = X0 + 6 * (W + G) + 0.1
    ax.plot([xc, xc], [0.7, 2.6], color=RED, lw=2.6)
    label(ax, xc, 2.85, "체크포인트", fs=11, color=RED, bold=True)
    label(ax, X0 + 3 * (W + G) - G / 2, 0.75, "테이블 파일에 다 옮김", fs=10.5, color=INK)
    label(ax, xc + 0.25 + W + G / 2, 0.75, "다시 켜면 읽음", fs=10.5, color=RED, bold=True)
    label(ax, 0.4, 2.85, "로그 파일", fs=11, bold=True, ha="left")


if __name__ == "__main__":
    make(scatter, "db06-scatter.svg", 0.1, 4.8)
    make(log, "db06-log.svg", 0.0, 5.3)
    make(replay, "db06-replay.svg", -0.2, 5.2)
    make(checkpoint, "db06-checkpoint.svg", 0.4, 3.2)

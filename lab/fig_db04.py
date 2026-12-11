"""데이터베이스 4편 그림 만들기. 실행: python lab/fig_db04.py  → docs/database/img/04/*.svg

예시는 회원 100만 명이 든 users 테이블이다. 이 편 안에서만 쓴다.
KR 회원 90만 명, NZ 회원 20명. 페이지 하나에 행 100개 → 테이블 1만 페이지(지어낸 둥근 값).
인덱스 길은 인덱스 3페이지 + 행마다 테이블 1페이지로 어림한다.
막대 길이는 크고 작음만 보이려고 고른 길이다. 90만 막대는 끊어 그린다.
화살표는 SQL이 지나가는 길만 뜻한다. 강조색은 빨강 하나(고른 길).
그림 안 코드 글씨는 앞 공백으로 들여쓰지 않는다(브라우저가 지운다).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("04", "database")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def mono(ax, x, y, s, color="#222", fs=10.5, ha="left", bold=False):
    ax.text(x, y, s, family=MONO, fontsize=fs, ha=ha, va="center", color=color,
            fontweight="bold" if bold else "normal")


def bar(ax, y, length, hot, text, broken=False):
    ax.add_patch(Rectangle((3.2, y), length, 0.5, fc=PINK if hot else LIGHT, ec=RED if hot else GREY,
                           lw=2.0 if hot else 1.2))
    if broken:
        for dx in (0.0, 0.18):
            ax.plot([3.2 + length * 0.55 + dx - 0.08, 3.2 + length * 0.55 + dx + 0.08], [y - 0.08, y + 0.58],
                    color="white", lw=4)
            ax.plot([3.2 + length * 0.55 + dx - 0.08, 3.2 + length * 0.55 + dx + 0.08], [y - 0.08, y + 0.58],
                    color=INK, lw=1)
    label(ax, 3.2 + length + 0.15, y + 0.25, text, fs=11, ha="left", color=RED if hot else "#222", bold=hot)


# ── 그림 1: 같은 꼴의 SQL인데 값에 따라 싼 길이 다르다 ──────────────────────
def paths(ax):
    label(ax, 11.8, 5.25, "읽는 페이지", fs=10, ha="right", color=INK)
    mono(ax, 0.2, 4.75, "country = 'NZ'", bold=True)
    label(ax, 0.3, 4.15, "전체 훑기", fs=10.5, ha="left")
    bar(ax, 3.9, 3.0, False, "1만")
    label(ax, 0.3, 3.45, "인덱스", fs=10.5, ha="left", color=RED, bold=True)
    bar(ax, 3.2, 0.08, True, "23")
    mono(ax, 0.2, 2.3, "country = 'KR'", bold=True)
    label(ax, 0.3, 1.7, "전체 훑기", fs=10.5, ha="left", color=RED, bold=True)
    bar(ax, 1.45, 3.0, True, "1만")
    label(ax, 0.3, 1.0, "인덱스", fs=10.5, ha="left")
    bar(ax, 0.75, 7.2, False, "90만", broken=True)


# ── 그림 2: 옵티마이저는 통계로 어림해 길을 고른다 ───────────────────────────
def optimizer(ax):
    box(ax, 0.2, 2.2, 2.2, 1.0, fc=PAPER)
    label(ax, 1.3, 2.7, "SQL", fs=12, bold=True)
    arrow(ax, (2.5, 2.7), (3.4, 2.7), lw=1.6, ms=13)
    box(ax, 3.5, 1.6, 4.4, 2.2, fc=NOTE)
    label(ax, 5.7, 3.45, "옵티마이저", fs=12, bold=True)
    label(ax, 3.8, 2.85, "전체 훑기", fs=10.5, ha="left", color=INK)
    label(ax, 7.6, 2.85, "1만", fs=10.5, ha="right", color=INK)
    ax.add_patch(Rectangle((3.7, 1.85), 4.0, 0.6, fc=PINK, ec=RED, lw=2.0))
    label(ax, 3.8, 2.15, "인덱스", fs=10.5, ha="left", color=RED, bold=True)
    label(ax, 7.6, 2.15, "23", fs=10.5, ha="right", color=RED, bold=True)
    box(ax, 4.2, 0.1, 3.0, 0.8, fc=PAPER)
    label(ax, 5.7, 0.5, "통계", fs=11.5, bold=True)
    arrow(ax, (5.7, 0.95), (5.7, 1.5), lw=1.6, ms=13)
    arrow(ax, (8.0, 2.15), (8.9, 2.15), color=RED, lw=2.2, ms=14)
    box(ax, 9.0, 1.7, 2.8, 0.9, fc=PINK, ec=RED, lw=2.2)
    label(ax, 10.4, 2.15, "실행 계획", fs=12, bold=True, color=RED)


# ── 그림 3: 열에 계산을 씌우면 인덱스를 못 쓴다 ─────────────────────────────
EMAILS = ["ahn@example.com", "kim@example.com", "lee@example.com", "park@example.com"]


def lower(ax):
    rh = 0.55
    # 왼쪽: email 인덱스로 곧장
    mono(ax, 0.2, 4.4, "email = 'kim@…'", bold=True)
    label(ax, 0.2, 3.8, "email 인덱스", fs=10.5, ha="left", color=INK)
    for k, e in enumerate(EMAILS):
        y = 3.1 - k * rh
        hot = e.startswith("kim")
        ax.add_patch(Rectangle((0.2, y), 3.6, rh, fc=PINK if hot else (NOTE if hot else LIGHT),
                               ec=RED if hot else GREY, lw=2.0 if hot else 1.0))
        mono(ax, 0.35, y + rh / 2, e, color=RED if hot else GREY, bold=hot, fs=10)
    arrow(ax, (4.8, 2.82), (3.95, 2.82), color=RED, lw=2.2, ms=14)
    label(ax, 2.0, 0.6, "1행으로 곧장", fs=11, color=RED, bold=True)
    ax.plot([5.6, 5.6], [0.3, 4.7], color=GREY, lw=1, ls="--")
    # 오른쪽: 행마다 lower를 해 봐야 한다
    mono(ax, 6.0, 4.4, "lower(email) = 'kim@…'", bold=True)
    label(ax, 6.0, 3.8, "users 테이블", fs=10.5, ha="left", color=INK)
    for k, e in enumerate(["Lee@example.com", "KIM@example.com", "park@example.com", "Ahn@example.com"]):
        y = 3.1 - k * rh
        ax.add_patch(Rectangle((6.0, y), 3.2, rh, fc=NOTE, ec=INK, lw=1.0))
        mono(ax, 6.12, y + rh / 2, e, fs=9.5)
        arrow(ax, (9.3, y + rh / 2), (9.9, y + rh / 2), color=RED, lw=1.4, ms=10)
        mono(ax, 10.0, y + rh / 2, "lower", color=RED, fs=9.5)
    label(ax, 8.2, 0.6, "100만 행 모두", fs=11, color=RED, bold=True)
    label(ax, 7.6, 1.05, "⋮", fs=12, color=INK)


if __name__ == "__main__":
    make(paths, "db04-paths.svg", 0.5, 5.5)
    make(optimizer, "db04-optimizer.svg", 0.0, 4.0)
    make(lower, "db04-lower.svg", 0.3, 4.8)

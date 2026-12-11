"""데이터베이스 2편 그림 만들기. 실행: python lab/fig_db02.py  → docs/database/img/02/*.svg

예시는 도서 대출 테이블 loans 와 회원 테이블 members 다. 이 편 안에서만 쓴다.
값은 본문 코드와 같다. 회원 1번 하늘, 2번 바다. 대출 네 행 가운데 1·3·4번이 하늘.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 외래 키 값이 가리키는 행으로 가는 길만 뜻한다.
그림 안 코드 글씨는 앞 공백으로 들여쓰지 않는다(SVG가 지운다). 자리는 x 위치로 잡는다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("02", "database")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
RH = 0.55


def make(draw, name, y0, y1, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), 12, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), 12, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def table(ax, x0, ytop, cols, widths, rows, hot=(), fs=10.5):
    """머리 줄(ytop~ytop+RH)과 행 여러 줄. hot은 (행, 열) 또는 행 번호의 모음."""
    x = x0
    for c, w in zip(cols, widths):
        ax.add_patch(Rectangle((x, ytop), w, RH, fc=LIGHT, ec=INK, lw=1.2))
        label(ax, x + w / 2, ytop + RH / 2, c, fs=fs, family=MONO)
        x += w
    for r, row in enumerate(rows):
        x = x0
        for c, (v, w) in enumerate(zip(row, widths)):
            on = r in hot or (r, c) in hot
            cell(ax, x, ytop - (r + 1) * RH, w, RH, v, hot=on, fs=fs)
            x += w


def name(ax, x, y, s):
    label(ax, x, y, s, fs=11.5, bold=True, family=MONO, ha="left")


# ── 그림 1: 하늘의 이메일이 세 행에 있고 하나를 빠뜨렸다 ─────────────────
def stale(ax):
    cols = ["id", "member_name", "member_email", "book_title"]
    widths = [0.7, 2.4, 3.0, 2.4]
    rows = [(1, "하늘", "sky2@example.com", "어린 왕자"), (2, "바다", "sea@example.com", "모모"),
            (3, "하늘", "sky2@example.com", "데미안"), (4, "하늘", "sky@example.com", "모모")]
    x0, ytop = 0.3, 2.6
    name(ax, x0, ytop + RH + 0.35, "loans")
    table(ax, x0, ytop, cols, widths, rows, hot={(3, 2)})
    xr = x0 + sum(widths) + 0.3
    for r, (s, hot) in {0: ("고침", False), 2: ("고침", False), 3: ("그대로", True)}.items():
        label(ax, xr, ytop - (r + 1) * RH + RH / 2, s, fs=11, ha="left", color=RED if hot else INK, bold=hot)


# ── 그림 2: 기본 키와 외래 키, 하늘의 이메일은 한 행에만 ──────────────────
def keys(ax):
    ytop = 3.0
    lx = 0.3
    lcols, lw = ["id", "book_title", "member_id"], [0.7, 2.0, 1.9]
    lrows = [(1, "어린 왕자", 1), (2, "모모", 2), (3, "데미안", 1), (4, "모모", 1)]
    name(ax, lx, ytop + RH + 0.35, "loans")
    table(ax, lx, ytop, lcols, lw, lrows, hot={(0, 2), (2, 2), (3, 2)})
    fx = lx + 2.7 + 0.95
    label(ax, fx, ytop - 4 * RH - 0.4, "외래 키", fs=10.5, color=INK, bold=True)
    ax.plot([fx, fx], [ytop - 4 * RH - 0.25, ytop - 4 * RH], color=INK, lw=1.0)

    mx = 6.6
    mcols, mw = ["id", "name", "email"], [0.7, 1.2, 3.0]
    name(ax, mx, ytop + RH + 0.35, "members")
    table(ax, mx, ytop, mcols, mw, [(1, "하늘", "sky2@example.com"), (2, "바다", "sea@example.com")], hot={0})
    label(ax, mx + 0.35, ytop - 2 * RH - 0.4, "기본 키", fs=10.5, color=INK, bold=True)
    ax.plot([mx + 0.35, mx + 0.35], [ytop - 2 * RH - 0.25, ytop - 2 * RH], color=INK, lw=1.0)

    lright = lx + sum(lw)
    for r, (_, _, mid) in enumerate(lrows):
        y0 = ytop - (r + 1) * RH + RH / 2
        y1 = ytop - mid * RH + RH / 2
        hot = mid == 1
        arrow(ax, (lright + 0.08, y0), (mx - 0.08, y1), color=RED if hot else GREY, lw=1.8 if hot else 1.4, ms=12)


# ── 그림 3: 4번 대출이 회원 1번과 맞아 결과 한 행이 된다 ─────────────────
def join(ax):
    lx, ly = 2.0, 5.0
    name(ax, 0.3, ly - RH / 2, "loans")
    table(ax, lx, ly, ["id", "book_title", "member_id"], [0.7, 2.0, 1.9], [(4, "모모", 1)], hot={(0, 2)})
    mx, my = 5.2, 3.3
    name(ax, 0.3, my - RH / 2, "members")
    table(ax, mx, my, ["id", "name", "email"], [0.9, 1.2, 3.0], [(1, "하늘", "sky2@example.com")], hot={(0, 0)})
    arrow(ax, (5.65, ly - RH - 0.05), (5.65, my + RH + 0.05), color=RED, lw=2.0, ms=14)
    rx, ry = 2.0, 1.2
    label(ax, 0.3, ry - RH / 2, "결과", fs=11.5, bold=True, color=RED, ha="left")
    table(ax, rx, ry, ["id", "name", "email", "book_title"], [0.7, 1.2, 3.0, 2.0],
          [(4, "하늘", "sky2@example.com", "모모")], hot={0})


if __name__ == "__main__":
    make(stale, "db02-stale.svg", 0.1, 3.7)
    make(keys, "db02-keys.svg", 0.1, 4.1)
    make(join, "db02-join.svg", 0.4, 5.8)

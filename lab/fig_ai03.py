"""AI 3편 그림 만들기. 실행: python lab/fig_ai03.py  → docs/ai/img/03/*.svg

예시는 2편의 보낸 메시지 일곱 개와 1편에서 막혔던 "내일 저녁"을 편 끝까지 잇는다.
그림 안 글씨는 낱말과 숫자만 둔다. 문장은 본문과 그림 설명에 둔다(쉬운글-정책 5장).
낱말마다 붙인 숫자 두 개는 손으로 정한 값이다. 같은 빈칸에 들어가는 낱말끼리 가깝게 놓았다.
거리는 가로 칸 수 + 세로 칸 수로 잰다. 손으로 세기 쉬워서다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, NOTE, PINK, RED, arrow, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

OUT = outdir("03", "ai")

MSGS = [["오늘", "점심", "뭐", "먹지"], ["오늘", "날씨", "좋다"], ["내일", "점심", "같이", "먹자"],
        ["오늘", "저녁", "뭐", "먹을까"], ["날씨", "뭐", "이래"], ["어제", "뭐", "먹었어"], ["점심", "먹었지"]]
WORDS = []
for _m in MSGS:
    for _w in _m:
        if _w not in WORDS:
            WORDS.append(_w)  # 2편 낱말 사전 15개 (처음 나온 차례)
NUM = {w: k + 1 for k, w in enumerate(WORDS)}
assert len(WORDS) == 15 and NUM["점심"] == 2 and NUM["뭐"] == 3 and NUM["저녁"] == 10

# 낱말마다 붙인 숫자 두 개 (손으로 정함). 지도에는 이 아홉 낱말만 찍는다.
VEC = {"오늘": (1, 2), "점심": (2, 6), "뭐": (6, 3), "먹지": (8, 2), "날씨": (6, 7),
       "내일": (2, 2), "같이": (4, 2), "먹자": (8, 1), "저녁": (3, 6)}


def dist(a, b):
    (x1, y1), (x2, y2) = VEC[a], VEC[b]
    return abs(x1 - x2) + abs(y1 - y2)


NEAR = sorted((dist("저녁", w), NUM[w], w) for w in VEC if w != "저녁")
assert [w for _, _, w in NEAR[:2]] == ["점심", "날씨"] and NEAR[0][0] == 1 and NEAR[1][0] == 4


def slots(word):
    """낱말이 들어간 빈칸: (앞 낱말, 다음 낱말). 메시지 처음은 (처음)."""
    out = []
    for m in MSGS:
        for i, w in enumerate(m):
            if w == word and i + 1 < len(m):
                out.append(((m[i - 1] if i else "(처음)"), m[i + 1]))
    return out


assert slots("점심") == [("오늘", "뭐"), ("내일", "같이"), ("(처음)", "먹었지")]
assert slots("저녁") == [("오늘", "뭐")]
assert slots("날씨") == [("오늘", "좋다"), ("(처음)", "뭐")]

NEXT = {}
for _m in MSGS:
    for _i in range(len(_m) - 2):
        NEXT.setdefault((_m[_i], _m[_i + 1]), set()).add(_m[_i + 2])
assert ("내일", "저녁") not in NEXT and NEXT[("내일", "점심")] == {"같이"}


def make(draw, name, y0, y1, x1=12, w=7.2):
    fig, ax = canvas(w, 0.6 * (y1 - y0), x1, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), x1, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def dashed(ax, x, y, w, h, s="?"):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=RED, lw=1.6, ls="--"))
    label(ax, x + w / 2, y + h / 2, s, fs=12, color=RED, bold=True)


# ── 1. 막힘: "내일 점심"은 후보가 뜨고 "내일 저녁"은 안 떠요 ──────────
def stuck(ax):
    label(ax, 0.6, 3.75, "입력", fs=10.5, color=INK)
    label(ax, 6.6, 3.75, "후보", fs=10.5, color=INK)
    for r, (second, hot) in enumerate([("점심", False), ("저녁", True)]):
        y = 2.6 - r * 1.25
        cell(ax, 1.2, y, 1.3, 0.6, "내일", fs=12)
        cell(ax, 2.6, y, 1.3, 0.6, second, hot=hot, fs=12)
        arrow(ax, (4.1, y + 0.3), (5.2, y + 0.3), color=RED if hot else GREY, ms=12, lw=1.5)
        if hot:
            for k in range(3):
                dashed(ax, 5.4 + k * 1.45, y, 1.3, 0.6)
        else:
            cell(ax, 5.4, y, 1.3, 0.6, "같이", fs=12)


# ── 2. 사전 번호: 번호가 가깝다고 뜻이 가깝지 않아요 ─────────────────
def numbers(ax):
    w = 0.76
    for k, wd in enumerate(WORDS):
        x = 0.3 + k * w
        hot = wd in ("점심", "저녁")
        cell(ax, x, 2.0, w - 0.05, 0.5, str(k + 1), hot=hot, fs=10)
        cell(ax, x, 1.45, w - 0.05, 0.5, wd, hot=hot, fs=8.5)
    cx = {wd: 0.3 + (NUM[wd] - 1) * w + (w - 0.05) / 2 for wd in ("점심", "뭐", "저녁")}
    ax.plot([cx["점심"], cx["점심"], cx["뭐"], cx["뭐"]], [2.6, 2.85, 2.85, 2.6], color=INK, lw=1.2)
    label(ax, (cx["점심"] + cx["뭐"]) / 2, 3.05, "1", fs=11, color=INK)
    ax.plot([cx["점심"], cx["점심"], cx["저녁"], cx["저녁"]], [2.85, 3.55, 3.55, 2.6], color=RED, lw=1.6)
    label(ax, (cx["점심"] + cx["저녁"]) / 2, 3.75, "8", fs=12, color=RED, bold=True)


# ── 3. 빈칸: 점심과 저녁은 같은 빈칸에 들어가요 ───────────────────────
def blanks(ax):
    label(ax, 0.4, 4.3, "낱말", fs=10.5, ha="left", color=INK)
    label(ax, 2.0, 4.3, "들어간 빈칸 (앞 ＿ 다음)", fs=10.5, ha="left", color=INK)
    for r, wd in enumerate(["점심", "저녁", "날씨"]):
        y = 3.2 - r * 1.0
        cell(ax, 0.4, y, 1.2, 0.6, wd, fs=12)
        for k, (a, b) in enumerate(slots(wd)):
            hot = (a, b) == ("오늘", "뭐")
            cell(ax, 2.0 + k * 2.9, y, 2.7, 0.6, f"{a} ＿ {b}", hot=hot, fs=11.5)


# ── 4. 임베딩 표: 번호로 줄을 찾아 숫자 두 개를 꺼내요 ────────────────
def table(ax):
    label(ax, 1.0, 6.0, "번호", fs=10.5, color=INK)
    label(ax, 2.6, 6.0, "토큰", fs=10.5, color=INK)
    label(ax, 4.9, 6.0, "숫자 두 개", fs=10.5, color=INK)
    rows = sorted(VEC, key=lambda w: NUM[w])
    for r, wd in enumerate(rows):
        y = 5.3 - r * 0.55
        hot = wd in ("점심", "저녁")
        cell(ax, 0.5, y, 1.0, 0.48, str(NUM[wd]), hot=hot, fs=10.5)
        cell(ax, 1.6, y, 2.0, 0.48, wd, hot=hot, fs=11)
        a, b = VEC[wd]
        cell(ax, 3.7, y, 1.15, 0.48, str(a), hot=hot, fs=11)
        cell(ax, 4.95, y, 1.15, 0.48, str(b), hot=hot, fs=11)


# ── 5·6. 지도: 숫자 두 개를 가로·세로로 찍어요 ───────────────────────
MX, MY, MS = 1.2, 0.8, 0.62  # 지도 원점과 한 칸 크기


def pt(v):
    return MX + v[0] * MS, MY + v[1] * MS


def board(ax, hot=("점심", "저녁"), dim=()):
    for i in range(10):
        ax.plot([MX + i * MS] * 2, [MY, MY + 8 * MS], color="#e3e5e8", lw=0.8, zorder=0)
    for j in range(9):
        ax.plot([MX, MX + 9 * MS], [MY + j * MS] * 2, color="#e3e5e8", lw=0.8, zorder=0)
    for i in range(10):
        label(ax, MX + i * MS, MY - 0.28, str(i), fs=8.5, color=INK)
    for j in range(9):
        label(ax, MX - 0.22, MY + j * MS, str(j), fs=8.5, color=INK)
    label(ax, MX + 4.5 * MS, MY - 0.7, "첫째 숫자 →", fs=10, color=INK)
    label(ax, MX - 0.75, MY + 4 * MS, "둘째 숫자 ↑", fs=10, color=INK, rotation=90)
    for wd, v in VEC.items():
        x, y = pt(v)
        on, off = wd in hot, wd in dim
        c = RED if on else (GREY if off else INK)
        ax.add_patch(Circle((x, y), 0.11, fc=c, ec=c, zorder=3))
        c = RED if on else (GREY if off else "#222")
        if wd == "오늘":  # 왼쪽은 지도 테두리라서 점 아래에 쓴다
            label(ax, x, y - 0.3, wd, fs=10.5, color=c, bold=on, zorder=4)
        else:
            left = wd == "점심"
            label(ax, x + (-0.16 if left else 0.16), y + 0.22, wd, fs=10.5, ha="right" if left else "left",
                  color=c, bold=on, zorder=4)


def worldmap(ax):
    board(ax)


def path(ax, a, b, color, lw):
    (x1, y1), (x2, y2) = VEC[a], VEC[b]
    xs = [pt((x, y1))[0] for x in range(x1, x2 + (1 if x2 >= x1 else -1), 1 if x2 >= x1 else -1)]
    ax.plot([xs[0], xs[-1]], [pt(VEC[a])[1]] * 2, color=color, lw=lw, zorder=2)
    ax.plot([pt((x2, y1))[0]] * 2, [pt((x2, y1))[1], pt((x2, y2))[1]], color=color, lw=lw, zorder=2)


def measure(ax):
    board(ax, dim=[w for w in VEC if w not in ("점심", "저녁", "날씨")])
    path(ax, "저녁", "날씨", INK, 2.0)
    path(ax, "저녁", "점심", RED, 3.0)
    label(ax, pt((2.5, 6))[0], pt((2.5, 6))[1] - 0.22, "1", fs=10.5, color=RED, bold=True)
    label(ax, pt((4.5, 6))[0], pt((4.5, 6))[1] - 0.22, "3", fs=10.5, color=INK)
    label(ax, pt((6, 6.5))[0] + 0.2, pt((6, 6.5))[1], "1", fs=10.5, color=INK)
    lx = MX + 10 * MS + 0.2
    label(ax, lx, MY + 8 * MS, "저녁에서", fs=10.5, ha="left", color=INK)
    for k, (d, _, wd) in enumerate(NEAR):
        y = MY + 7.2 * MS - k * 0.5
        hot = wd == "점심"
        cell(ax, lx, y - 0.2, 1.05, 0.42, wd, hot=hot, fs=10)
        cell(ax, lx + 1.1, y - 0.2, 0.55, 0.42, str(d), hot=hot, fs=10)


# ── 7. 빌리기: 비어 있던 짝을 가까운 낱말의 줄로 채워요 ───────────────
def borrow(ax):
    cols, rows = ["점심", "저녁", "날씨"], ["오늘", "내일"]
    gx, gy, cw, ch = 2.2, 1.0, 2.0, 0.9
    label(ax, gx + 1.5 * cw, gy + 2 * ch + 0.75, "둘째 낱말", fs=10, color=INK)
    label(ax, 0.5, gy + 2 * ch + 0.75, "첫 낱말", fs=10, color=INK)
    for j, c in enumerate(cols):
        label(ax, gx + j * cw + cw / 2, gy + 2 * ch + 0.3, c, fs=11.5)
    for i, r in enumerate(rows):
        y = gy + (1 - i) * ch
        label(ax, gx - 0.4, y + ch / 2, r, fs=11.5, ha="right")
        for j, c in enumerate(cols):
            seen = NEXT.get((r, c))
            if seen:
                cell(ax, gx + j * cw, y, cw, ch, " ".join(sorted(seen)), fs=12)
            else:
                src = ("내일", "점심") if c == "저녁" else ("오늘", "날씨")
                cell(ax, gx + j * cw, y, cw, ch, " ".join(sorted(NEXT[src])), hot=True, fs=12)
    # 내일 점심 → 내일 저녁 (아래로 돌아서), 오늘 날씨 → 내일 날씨 (오른쪽으로 돌아서)
    arrow(ax, (gx + 0.5 * cw, gy - 0.05), (gx + 1.5 * cw, gy - 0.05), color=RED, ms=14, lw=1.8, rad=0.45)
    arrow(ax, (gx + 3 * cw + 0.05, gy + 1.5 * ch), (gx + 3 * cw + 0.05, gy + 0.5 * ch), color=RED, ms=14, lw=1.8,
          rad=-0.6)


# ── 8. 낱말 하나에 점 하나: 어느 메시지의 "뭐"든 숫자가 같아요 ────────
def onepoint(ax):
    a, b = VEC["뭐"]
    for r, m in enumerate([MSGS[0], MSGS[4]]):
        y = 3.0 - r * 1.0
        label(ax, 0.35, y + 0.27, "1" if r == 0 else "5", fs=10, color=INK)
        for k, wd in enumerate(m):
            cell(ax, 0.7 + k * 1.1, y, 1.0, 0.55, wd, hot=wd == "뭐", fs=11)
        cell(ax, 5.6, y, 1.0, 0.55, "뭐", hot=True, fs=11)
        arrow(ax, (6.7, y + 0.27), (7.3, y + 0.27), color=GREY, ms=10, lw=1.3)
        cell(ax, 7.4, y, 0.8, 0.55, str(a), hot=True, fs=12)
        cell(ax, 8.25, y, 0.8, 0.55, str(b), hot=True, fs=12)


if __name__ == "__main__":
    make(stuck, "ai03-stuck.svg", 0.9, 4.1, x1=10, w=6.0)
    make(numbers, "ai03-numbers.svg", 1.2, 4.0)
    make(blanks, "ai03-blanks.svg", 0.9, 4.6, x1=11, w=6.6)
    make(table, "ai03-table.svg", 0.8, 6.3, x1=6.5, w=3.9)
    make(worldmap, "ai03-map.svg", -0.2, 6.3, x1=7.4, w=4.4)
    make(measure, "ai03-measure.svg", -0.2, 6.3, x1=10.5, w=6.3)
    make(borrow, "ai03-borrow.svg", 0.2, 3.9, x1=9.6, w=5.8)
    make(onepoint, "ai03-onepoint.svg", 1.8, 3.8, x1=9.4, w=5.6)

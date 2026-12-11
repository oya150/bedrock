"""서버 네트워크 4편(로드밸런서) 그림. 실행: python lab/fig_sn04.py  → docs/server-network/img/04/*.svg

예시는 이 편 안에서만 쓴다. 로드밸런서 203.0.113.10 뒤에 server1~3(10.0.0.11~13)이 있다.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "요청이 가는 길" 하나로만 쓴다. 헬스 체크 요청은 점선 화살표.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

OUT = outdir("04", "server-network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, sub=None, w=2.4, h=0.9, hot=False, dim=False, dashed=False):
    fc = PINK if hot else (LIGHT if dim else PAPER)
    ec = RED if hot else (GREY if dim else INK)
    color = RED if hot else (GREY if dim else "#222")
    box(ax, x, y, w, h, fc=fc, ec=ec, lw=2.0 if hot else 1.5)
    if dashed:
        ax.patches[-1].set_linestyle("--")
    if sub:
        label(ax, x + w / 2, y + h * 0.66, name, fs=11, bold=True, color=color)
        label(ax, x + w / 2, y + h * 0.28, sub, fs=9.5, family=MONO, color=color)
    else:
        label(ax, x + w / 2, y + h / 2, name, fs=11, bold=True, color=color)


def dashed_arrow(ax, a, b, color=INK, lw=1.4, ms=12):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, ls="--"))


def mark(ax, x, y, ok, hot=False):
    label(ax, x, y, "✓" if ok else "✗", fs=16, bold=True, color=RED if hot else INK)


SERVERS = [("server1", "10.0.0.11"), ("server2", "10.0.0.12"), ("server3", "10.0.0.13")]


# ── 그림 1: 부르는 쪽은 로드밸런서 주소 하나만 안다 ──────────────────
def front(ax):
    for k in range(3):
        y = 3.0 - k * 1.3
        node(ax, 0.2, y, "브라우저", w=2.2, h=0.8)
        arrow(ax, (2.5, y + 0.4), (4.4, 1.85), ms=12, lw=1.4)
    node(ax, 4.5, 1.4, "로드밸런서", "203.0.113.10", w=2.8, h=1.0, hot=True)
    for k, (name, ip) in enumerate(SERVERS):
        y = 3.0 - k * 1.3
        node(ax, 9.3, y, name, ip, w=2.6, h=0.9)
        arrow(ax, (7.4, 1.9), (9.2, y + 0.45), ms=12, lw=1.4)
    ax.plot([8.3, 8.3], [0.0, 4.2], color=GREY, lw=1.2, ls="--")
    label(ax, 6.2, 4.4, "바깥", fs=10.5, color=INK)
    label(ax, 10.6, 4.4, "사설 주소", fs=10.5, color=INK)


# ── 그림 2: 맡은 연결이 가장 적은 서버로 ────────────────────────────
def least(ax):
    node(ax, 0.2, 1.55, "새 요청", w=1.9, h=0.8)
    node(ax, 2.9, 1.5, "로드밸런서", w=2.6, h=0.9)
    arrow(ax, (2.2, 1.95), (2.8, 1.95), ms=12, lw=1.4)
    counts = [3, 1, 0]
    for k, ((name, _), n) in enumerate(zip(SERVERS, counts)):
        y = 3.0 - k * 1.3
        hot = n == 0
        node(ax, 7.0, y, name, w=2.2, h=0.8, hot=hot)
        for j in range(n):
            ax.add_patch(Rectangle((9.5 + j * 0.55, y + 0.15), 0.45, 0.5, fc=LIGHT, ec=INK, lw=1.2))
        label(ax, 9.5 + 3 * 0.55 + 0.2, y + 0.4, f"연결 {n}", fs=10.5, ha="left",
              color=RED if hot else "#222", bold=hot)
        arrow(ax, (5.6, 1.95), (6.9, y + 0.4), color=RED if hot else GREY, lw=2.0 if hot else 1.2, ms=12)


# ── 그림 3: 헬스 체크에 답이 없는 서버를 목록에서 뺀다 ────────────────
def health(ax):
    node(ax, 0.2, 2.3, "로드밸런서", w=2.6, h=0.9)
    # 목록
    label(ax, 1.5, 1.55, "목록", fs=10.5, color=INK)
    for k, (name, _) in enumerate(SERVERS):
        x = 0.1 + k * 0.95
        out = k == 1
        ax.add_patch(Rectangle((x, 0.6), 0.85, 0.6, fc=PINK if out else "white", ec=RED if out else INK,
                               lw=2.0 if out else 1.2))
        label(ax, x + 0.425, 0.9, str(k + 1), fs=11, color=RED if out else "#222", bold=out)
        if out:
            ax.plot([x + 0.05, x + 0.8], [0.65, 1.15], color=RED, lw=2.2)
    for k, (name, ip) in enumerate(SERVERS):
        y = 3.6 - k * 1.5
        down = k == 1
        node(ax, 7.6, y, name, ip, w=2.6, h=0.9, dim=down, dashed=down)
        dashed_arrow(ax, (2.9, 2.9), (7.5, y + 0.6), color=GREY)
        if down:
            mark(ax, 10.7, y + 0.45, False, hot=True)
            label(ax, 11.1, y + 0.45, "답 없음", fs=10.5, ha="left", color=RED, bold=True)
        else:
            arrow(ax, (2.9, 2.55), (7.5, y + 0.25), ms=12, lw=1.5)
            mark(ax, 10.7, y + 0.45, True)
    label(ax, 5.0, 4.35, "/health", fs=10.5, family=MONO, color=INK)


# ── 그림 4: 로그인 상태를 서버 메모리에 둘 때와 저장소에 둘 때 ─────────
def session(ax):
    label(ax, 3.1, 4.45, "서버 메모리에", fs=11.5, bold=True)
    label(ax, 10.1, 4.45, "따로 저장소에", fs=11.5, bold=True)
    ax.plot([6.6, 6.6], [0.0, 4.6], color=GREY, lw=1.2, ls="--")
    # 왼쪽
    for k, (name, req, mem, hot) in enumerate([("server1", "요청 1", "로그인함", False),
                                               ("server2", "요청 2", "?", True)]):
        y = 2.7 - k * 2.0
        label(ax, 0.6, y + 0.8, req, fs=10.5, color=INK)
        arrow(ax, (0.2, y + 0.5), (1.7, y + 0.5), ms=12, lw=1.4)
        box(ax, 1.8, y - 0.3, 4.2, 1.6, fc=PAPER, ec=INK, lw=1.5)
        label(ax, 2.7, y + 0.5, name, fs=11, bold=True)
        box(ax, 3.8, y + 0.05, 1.9, 0.9, fc=PINK if hot else "white", ec=RED if hot else INK,
            lw=2.0 if hot else 1.2)
        if hot:
            ax.patches[-1].set_linestyle("--")
        label(ax, 4.75, y + 0.5, mem, fs=11 if not hot else 14, color=RED if hot else "#222", bold=hot)
    # 오른쪽
    for k, name in enumerate(["server1", "server2"]):
        y = 3.2 - k * 1.3
        node(ax, 7.2, y, name, w=2.2, h=0.8)
        ax.plot([9.5, 10.9], [y + 0.4, 1.9], color=INK, lw=1.4)
    cylinder(ax, 11.0, 1.2, 2.2, 1.3, "저장소")
    label(ax, 12.1, 1.85, "로그인함", fs=11, color=RED, bold=True)


# ── 그림 5: L4는 주소와 포트만, L7은 경로까지 본다 ────────────────────
def layer(ax):
    # 위: L4
    label(ax, 0.2, 4.6, "L4", fs=13, bold=True, ha="left")
    box(ax, 0.2, 3.1, 3.6, 1.1, fc="white", ec=INK, lw=1.3)
    label(ax, 2.0, 3.85, "203.0.113.10:443", fs=10.5, family=MONO)
    ax.add_patch(Rectangle((0.5, 3.25), 3.0, 0.35, fc=LIGHT, ec="none"))
    label(ax, 2.0, 3.42, "내용 안 봄", fs=9.5, color=INK)
    node(ax, 4.6, 3.2, "로드밸런서", w=2.6, h=0.9)
    arrow(ax, (3.9, 3.65), (4.5, 3.65), ms=12, lw=1.4)
    for k in range(3):
        y = 4.3 - k * 0.65
        node(ax, 9.0, y - 0.25, f"server{k + 1}", w=2.2, h=0.5)
        arrow(ax, (7.3, 3.65), (8.9, y), ms=10, lw=1.2, color=GREY)
    ax.plot([0.2, 12.4], [2.45, 2.45], color=GREY, lw=1.2, ls="--")
    # 아래: L7
    label(ax, 0.2, 2.0, "L7", fs=13, bold=True, ha="left")
    box(ax, 0.2, 0.45, 3.6, 1.1, fc="white", ec=INK, lw=1.3)
    label(ax, 1.15, 1.0, "GET", fs=11, family=MONO)
    label(ax, 1.75, 1.0, "/api/items", fs=11, family=MONO, color=RED, bold=True, ha="left")
    node(ax, 4.6, 0.55, "로드밸런서", w=2.6, h=0.9)
    arrow(ax, (3.9, 1.0), (4.5, 1.0), ms=12, lw=1.4)
    node(ax, 9.0, 1.1, "API 서버", w=2.6, h=0.75, hot=True)
    node(ax, 9.0, 0.0, "웹 서버", w=2.6, h=0.75)
    arrow(ax, (7.3, 1.15), (8.9, 1.45), color=RED, ms=12, lw=2.0)
    dashed_arrow(ax, (7.3, 0.85), (8.9, 0.4), color=GREY)
    label(ax, 11.8, 0.38, "나머지", fs=10, ha="left", color=INK)
    label(ax, 11.8, 1.48, "/api", fs=10, ha="left", family=MONO, color=RED, bold=True)


if __name__ == "__main__":
    make(front, "sn04-front.svg", 12.2, -0.1, 4.7)
    make(least, "sn04-least.svg", 12.2, 0.2, 4.0)
    make(health, "sn04-health.svg", 12.4, 0.4, 4.7)
    make(session, "sn04-session.svg", 13.4, 0.1, 4.8)
    make(layer, "sn04-layer.svg", 12.6, -0.2, 4.9)

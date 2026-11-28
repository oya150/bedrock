"""네트워크 4편(HTTP) 그림 만들기. 실행: python lab/fig_n04.py  → docs/network/img/04/*.svg

예시는 빵집 주문 앱 하나를 편 끝까지 잇는다. 손님 휴대폰(198.51.100.7)이 빵집 서버(203.0.113.10)의
주문 화면(80번)에 주문 페이지를 달라고 하고, 주문을 보내고, 장바구니를 다시 여는 장면이다.
그림 안 글씨는 낱말, 숫자, HTTP 글 원문만 둔다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402

OUT = outdir("04", "network")
MONO = "Menlo"


def make(draw, name, w, h, xmax, ymax, y0=0):
    """가로 0~xmax, 세로 y0~ymax 만 남겨 그린다."""
    fig, ax = canvas(w, h * (ymax - y0) / ymax, xmax, ymax)
    ax.set_ylim(y0, ymax)
    draw(ax)
    save(fig, OUT, name)


def text(ax, x, y, s, hot=False, fs=11, ha="left"):
    """HTTP 글 한 줄. 고정폭 글꼴."""
    ax.text(x, y, s, fontsize=fs, ha=ha, va="center", family=[MONO, "Apple SD Gothic Neo", "monospace"],
            color=RED if hot else "#222", fontweight="bold" if hot else "normal")


def paper(ax, x, y, w, lines, title=None, dy=0.5, fs=10.5):
    """HTTP 글 한 장. lines=[(글, 빨강?)]. 빈 줄은 ''. 줄마다 가운데 y 목록을 돌려준다."""
    h = len(lines) * dy + 0.3
    box(ax, x, y - h, w, h, fc="white", ec=INK, lw=1.4, round_=False)
    if title:
        label(ax, x + w / 2, y + 0.35, title, fs=11.5, bold=True, color=INK)
    ys = []
    for k, (s, hot) in enumerate(lines):
        ly = y - 0.15 - dy / 2 - k * dy
        ys.append(ly)
        if s == "":
            ax.plot([x + 0.25, x + w - 0.25], [ly, ly], color=GREY, lw=1, ls=":")
        else:
            text(ax, x + 0.25, ly, s, hot=hot, fs=fs)
    return ys


def side(ax, x, y0, y1, s, hot=False):
    """오른쪽 묶음 표시: 세로 선과 이름."""
    c = RED if hot else INK
    ax.plot([x, x + 0.15, x + 0.15, x], [y0, y0, y1, y1], color=c, lw=1.3)
    label(ax, x + 0.3, (y0 + y1) / 2, s, fs=10.5, ha="left", color=c, bold=hot)


# ── 그림 1: TCP 연결 위로 요청이 가고 응답이 와요 ───────────────────
def flow(ax):
    box(ax, 0.3, 1.0, 2.6, 2.6, fc=NOTE)
    label(ax, 1.6, 2.6, "손님 휴대폰", fs=12)
    label(ax, 1.6, 1.8, "51000", fs=10.5, color=INK)
    box(ax, 9.1, 1.0, 2.6, 2.6, fc=NOTE)
    label(ax, 10.4, 2.6, "주문 화면", fs=12)
    label(ax, 10.4, 1.8, "80", fs=10.5, color=INK)
    label(ax, 1.6, 0.55, "198.51.100.7", fs=10, color=INK)
    label(ax, 10.4, 0.55, "203.0.113.10", fs=10, color=INK)
    ax.add_patch(__import__("matplotlib.patches", fromlist=["Rectangle"]).Rectangle(
        (3.05, 1.2), 5.9, 2.2, fc=LIGHT, ec=GREY, lw=1.0))
    label(ax, 6.0, 1.45, "TCP 연결", fs=10, color=INK)
    arrow(ax, (3.3, 2.85), (8.7, 2.85), color=RED)
    label(ax, 6.0, 3.15, "요청", fs=12, color=RED, bold=True)
    arrow(ax, (8.7, 2.05), (3.3, 2.05), color=RED)
    label(ax, 6.0, 2.3, "응답", fs=12, color=RED, bold=True)


# ── 그림 2: 요청 한 장 ───────────────────────────────────────────────
def request(ax):
    cell(ax, 0.5, 4.0, 1.3, 0.6, "GET", hot=True, fs=12)
    cell(ax, 1.9, 4.0, 2.0, 0.6, "/order", hot=True, fs=12)
    cell(ax, 4.0, 4.0, 2.2, 0.6, "HTTP/1.1", fs=12)
    for x, w, s, hot in [(0.5, 1.3, "방법", True), (1.9, 2.0, "경로", True), (4.0, 2.2, "판", False)]:
        label(ax, x + w / 2, 5.1, s, fs=10.5, color=RED if hot else INK, bold=hot)
    ys = [3.45, 2.95, 2.45]
    text(ax, 0.6, ys[0], "Host: bakery.example")
    text(ax, 0.6, ys[1], "Accept: text/html")
    ax.plot([0.6, 6.1], [ys[2], ys[2]], color=GREY, lw=1, ls=":")
    box(ax, 0.3, 2.15, 6.1, 2.65, fc="none", ec=INK, lw=1.2, round_=False)
    side(ax, 6.6, 4.55, 4.05, "요청 줄", hot=True)
    side(ax, 6.6, 3.65, 2.75, "헤더")
    side(ax, 6.6, 2.6, 2.3, "빈 줄")


# ── 그림 3: 응답 한 장 ───────────────────────────────────────────────
def response(ax):
    cell(ax, 0.5, 4.0, 2.2, 0.6, "HTTP/1.1", fs=12)
    cell(ax, 2.8, 4.0, 1.9, 0.6, "200 OK", hot=True, fs=12)
    label(ax, 1.6, 5.1, "판", fs=10.5, color=INK)
    label(ax, 3.75, 5.1, "상태", fs=10.5, color=RED, bold=True)
    ys = [3.45, 2.95, 2.45, 1.95]
    text(ax, 0.6, ys[0], "Content-Type: text/html")
    ax.plot([0.6, 6.6], [ys[1], ys[1]], color=GREY, lw=1, ls=":")
    text(ax, 0.6, ys[2], "<html> … 크루아상 …")
    text(ax, 0.6, ys[3], "… 주문하기 … </html>")
    box(ax, 0.3, 1.65, 6.5, 3.15, fc="none", ec=INK, lw=1.2, round_=False)
    side(ax, 7.0, 4.55, 4.05, "상태 줄", hot=True)
    side(ax, 7.0, 3.65, 3.25, "헤더")
    side(ax, 7.0, 3.1, 2.8, "빈 줄")
    side(ax, 7.0, 2.7, 1.75, "본문")


# ── 그림 4: 주문 보내기는 POST, 내용은 본문에 ───────────────────────
def post(ax):
    paper(ax, 0.2, 5.0, 5.9, [("POST /order HTTP/1.1", True), ("Host: bakery.example", False),
                              ("Content-Type: application/json", False), ("", False),
                              ('{"크루아상": 2, "식빵": 1}', True)], title="요청")
    paper(ax, 6.8, 5.0, 5.1, [("HTTP/1.1 201 Created", True), ("Content-Type: application/json", False),
                              ("", False), ('{"주문번호": 7}', False)], title="응답", fs=9.8)
    arrow(ax, (6.15, 3.8), (6.7, 3.8), color=INK, ms=14)


# ── 그림 5: 상태 번호 첫 자리 ───────────────────────────────────────
def status(ax):
    rows = [("2xx", "성공", "200  201", False), ("3xx", "다른 곳으로", "301", False),
            ("4xx", "요청 쪽 잘못", "404", True), ("5xx", "서버 쪽 잘못", "500", False)]
    for s, x, w in [("첫 자리", 0.5, 2.2), ("뜻", 2.9, 4.0), ("예", 7.1, 2.6)]:
        label(ax, x + w / 2, 4.95, s, fs=11, bold=True, color=INK)
    for r, (a, b, c, hot) in enumerate(rows):
        y = 3.9 - r * 0.9
        cell(ax, 0.5, y, 2.2, 0.7, a, hot=hot, fs=12.5)
        cell(ax, 2.9, y, 4.0, 0.7, b, hot=hot, fs=12)
        cell(ax, 7.1, y, 2.6, 0.7, c, hot=hot, fs=12)


# ── 그림 6·7: 장바구니를 다시 열면 ─────────────────────────────────
def pair(ax, y, req, res, res_hot=False):
    """요청 한 장(왼쪽) → 응답 한 장(오른쪽). req/res=[(글, 빨강?)]."""
    a = paper(ax, 0.2, y, 5.3, req, fs=10)
    b = paper(ax, 6.5, y, 5.3, res, fs=10)
    arrow(ax, (5.6, a[0]), (6.4, b[0]), color=INK, ms=13, lw=1.6)


def forget(ax):
    label(ax, 2.85, 6.6, "요청", fs=11.5, bold=True, color=INK)
    label(ax, 9.15, 6.6, "응답", fs=11.5, bold=True, color=INK)
    label(ax, 0.0, 5.55, "1", fs=12, bold=True, color=INK)
    pair(ax, 6.2, [("POST /cart HTTP/1.1", False), ("", False), ('{"크루아상": 2}', False)],
         [("HTTP/1.1 200 OK", False), ("", False), ('{"장바구니": "크루아상 2"}', False)])
    label(ax, 0.0, 2.75, "2", fs=12, bold=True, color=INK)
    pair(ax, 3.4, [("GET /cart HTTP/1.1", False), ("", False)],
         [("HTTP/1.1 200 OK", False), ("", False), ('{"장바구니": ""}', True)])


def cookie(ax):
    label(ax, 2.85, 6.6, "요청", fs=11.5, bold=True, color=INK)
    label(ax, 9.15, 6.6, "응답", fs=11.5, bold=True, color=INK)
    label(ax, 0.0, 5.55, "1", fs=12, bold=True, color=INK)
    pair(ax, 6.2, [("POST /cart HTTP/1.1", False), ("", False), ('{"크루아상": 2}', False)],
         [("HTTP/1.1 200 OK", False), ("Set-Cookie: guest=7", True), ("", False),
          ('{"장바구니": "크루아상 2"}', False)])
    label(ax, 0.0, 2.75, "2", fs=12, bold=True, color=INK)
    pair(ax, 3.4, [("GET /cart HTTP/1.1", False), ("Cookie: guest=7", True), ("", False)],
         [("HTTP/1.1 200 OK", False), ("", False), ('{"장바구니": "크루아상 2"}', True)])


if __name__ == "__main__":
    make(flow, "n04-flow.svg", 7.2, 2.6, 12, 4.0, 0.2)
    make(request, "n04-request.svg", 7.2, 3.0, 9.5, 5.4, 1.9)
    make(response, "n04-response.svg", 7.2, 3.4, 9.5, 5.4, 1.4)
    make(post, "n04-post.svg", 7.6, 3.4, 12, 5.6, 2.0)
    make(status, "n04-status.svg", 6.6, 3.2, 10, 5.3, 1.0)
    make(forget, "n04-forget.svg", 7.6, 4.4, 12, 7.0, 1.0)
    make(cookie, "n04-cookie.svg", 7.6, 4.4, 12, 7.0, 0.9)

"""네트워크 4편(HTTP) 그림 만들기. 실행: python lab/fig_n04.py  → docs/network/img/04/*.svg

예시는 이 편 안에서만 쓴다. localhost:18014에 띄운 작은 메모 서버에 curl로 요청을 보낸다.
그림 안 글씨는 낱말, 숫자, HTTP 글 원문만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "요청과 응답이 가는 길" 하나로만 쓴다.
코드 글씨는 앞 공백으로 들여쓰지 않는다(브라우저가 SVG 글씨 앞 공백을 지운다). 들여쓰기는 x 위치로.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("04", "network")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, y0, y1):
    fig, ax = canvas(0.6 * w, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    draw(ax)
    save(fig, OUT, name)


def code(ax, x, y, s, hot=False, fs=11):
    label(ax, x, y, s, fs=fs, ha="left", family=MONO, color=RED if hot else "#222", bold=hot)


def piece(ax, x, y, w, s, top, hot=False, h=0.6):
    """첫 줄을 이루는 한 조각. 위에 이름을 단다."""
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else NOTE, ec=RED if hot else INK,
                           lw=2.0 if hot else 1.2))
    label(ax, x + w / 2, y + h / 2, s, fs=11.5, family=MONO, color=RED if hot else "#222", bold=hot)
    label(ax, x + w / 2, y + h + 0.3, top, fs=10.5, color=RED if hot else INK, bold=hot)


def brace(ax, x, ytop, ybot, s):
    ax.plot([x, x + 0.15, x + 0.15, x], [ytop, ytop, ybot, ybot], color=GREY, lw=1.3)
    label(ax, x + 0.3, (ytop + ybot) / 2, s, fs=10.5, ha="left", color=INK)


def blank(ax, x, y, w):
    ax.plot([x, x + w], [y, y], color=GREY, lw=1.2, ls="--")


# ── 그림 1: 요청은 메서드·경로를 적은 첫 줄, 헤더, 빈 줄 ───────────────
def request(ax):
    box(ax, 0.2, 0.2, 8.0, 4.0, fc="white", ec=GREY, lw=1.3)
    piece(ax, 0.6, 3.0, 1.1, "GET", "메서드", hot=True)
    piece(ax, 1.8, 3.0, 2.2, "/notes/1", "경로", hot=True)
    piece(ax, 4.1, 3.0, 1.9, "HTTP/1.1", "판")
    code(ax, 0.6, 2.4, "Host: localhost:18014")
    code(ax, 0.6, 1.85, "Accept: */*")
    blank(ax, 0.6, 1.2, 5.4)
    label(ax, 0.6, 0.65, "(GET은 본문 없음)", fs=10, ha="left", color=INK)
    brace(ax, 6.5, 3.6, 3.0, "요청 줄")
    brace(ax, 6.5, 2.65, 1.6, "헤더")
    brace(ax, 6.5, 1.3, 1.1, "빈 줄")


# ── 그림 2: 응답은 상태 코드를 적은 첫 줄, 헤더, 빈 줄, 본문 ────────────
def response(ax):
    box(ax, 0.2, 0.2, 8.6, 4.6, fc="white", ec=GREY, lw=1.3)
    piece(ax, 0.6, 3.6, 1.9, "HTTP/1.1", "판")
    piece(ax, 2.6, 3.6, 1.0, "200", "상태 코드", hot=True)
    piece(ax, 4.1, 3.6, 1.0, "OK", "짧은 말")
    code(ax, 0.6, 3.0, "Content-Type: application/json")
    code(ax, 0.6, 2.45, "Content-Length: 26")
    blank(ax, 0.6, 1.85, 5.6)
    code(ax, 0.6, 1.2, '{"id": 1, "text": "hello"}')
    brace(ax, 7.0, 4.2, 3.6, "상태 줄")
    brace(ax, 7.0, 3.25, 2.2, "헤더")
    brace(ax, 7.0, 1.95, 1.75, "빈 줄")
    brace(ax, 7.0, 1.5, 0.9, "본문")


# ── 그림 3: 상태 코드는 첫 자리로 갈린다 ────────────────────────────
def status(ax):
    cols = [(0.2, 1.6, "첫 자리"), (1.8, 3.4, "뜻"), (5.2, 3.0, "예")]
    rows = [
        ("2", "성공", "200 201"),
        ("3", "다른 주소로", "301"),
        ("4", "요청 쪽 잘못", "400 401 404"),
        ("5", "서버 쪽 잘못", "500"),
    ]
    h = 0.7
    for x, w, s in cols:
        ax.add_patch(Rectangle((x, 3.5), w, h, fc=LIGHT, ec=INK, lw=1.2))
        label(ax, x + w / 2, 3.5 + h / 2, s, fs=11.5, bold=True)
    for i, (d, meaning, ex) in enumerate(rows):
        y = 3.5 - (i + 1) * h
        for x, w, _ in cols:
            ax.add_patch(Rectangle((x, y), w, h, fc=NOTE, ec=INK, lw=1.2))
        label(ax, 0.2 + 0.8, y + h / 2, d, fs=13, color=RED, bold=True, family=MONO)
        label(ax, 1.8 + 1.7, y + h / 2, meaning, fs=11.5)
        label(ax, 5.2 + 1.5, y + h / 2, ex, fs=11.5, family=MONO)


# ── 그림 4: 쿠키가 없으면 서버는 누군지 모르고 쿠키를 실으면 알아본다 ──
def cookie(ax):
    def panel(x0, title):
        label(ax, x0 + 3.0, 7.7, title, fs=12.5, bold=True)
        box(ax, x0, 6.7, 1.9, 0.7, fc=PAPER, ec=INK, lw=1.6)
        label(ax, x0 + 0.95, 7.05, "브라우저", fs=11, bold=True)
        box(ax, x0 + 4.2, 6.7, 1.9, 0.7, fc=PAPER, ec=INK, lw=1.6)
        label(ax, x0 + 5.15, 7.05, "서버", fs=11, bold=True)
        for xx in (x0 + 0.95, x0 + 5.15):
            ax.plot([xx, xx], [6.65, 0.6], color=GREY, lw=1.4, ls="--")
        return x0 + 0.95, x0 + 5.15

    def go(xa, xb, y, lines, hot=()):
        arrow(ax, (xa, y), (xb, y - 0.3), color=INK, lw=1.5, ms=13)
        for k, s in enumerate(lines):
            is_hot = k in hot
            label(ax, min(xa, xb) + 0.2, y + 0.25 + (len(lines) - 1 - k) * 0.42, s, fs=10, ha="left",
                  family=MONO, color=RED if is_hot else "#222", bold=is_hot)

    a, b = panel(0.2, "쿠키 없이")
    go(a, b, 6.0, ["GET /me"])
    go(b, a, 4.9, ["401 Unauthorized"])
    ax.plot([7.0, 7.0], [0.6, 8.0], color=LIGHT, lw=1.2)
    a, b = panel(7.6, "쿠키를 실으면")
    go(a, b, 6.0, ["POST /login"])
    go(b, a, 4.6, ["200 OK", "Set-Cookie: session=c397…"], hot=(1,))
    go(a, b, 2.9, ["GET /me", "Cookie: session=c397…"], hot=(1,))
    go(b, a, 1.5, ["200 OK", '{"user": "kim"}'])


if __name__ == "__main__":
    make(request, "n04-request.svg", 9.0, 0.1, 4.3)
    make(response, "n04-response.svg", 9.6, 0.1, 4.9)
    make(status, "n04-status.svg", 8.4, 0.6, 4.3)
    make(cookie, "n04-cookie.svg", 13.9, 0.5, 8.1)

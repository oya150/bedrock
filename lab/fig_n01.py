"""네트워크 1편 그림 만들기. 실행: python lab/fig_n01.py  → docs/network/img/01/*.svg

예시는 동네 빵집 주문 앱. 손님 휴대폰(198.51.100.7)이 빵집 서버(203.0.113.10)에 주문을 보낸다.
서버 한 대에 프로그램 셋: 주문 화면 80, 주문 처리 8080, 주문 장부 5432.
휴대폰 브라우저는 임시 포트 51000, 메시지 앱은 52000.
그림 안 글씨는 낱말과 숫자만 둔다. 강조는 빨강 하나.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("01", "network")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]
SERVER_IP = "203.0.113.10"
PHONE_IP = "198.51.100.7"
PROGS = [("주문 화면", "80"), ("주문 처리", "8080"), ("주문 장부", "5432")]


def make(draw, name, w, h, xmax, ymax):
    fig, ax = canvas(w, h, xmax, ymax)
    ax.add_patch(Rectangle((0, 0), xmax, ymax, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def phone(ax, x, y, w=2.2, h=3.6, title="휴대폰", sub=None, hot=False):
    box(ax, x, y, w, h, fc="white", ec=RED if hot else INK, lw=1.8)
    ax.add_patch(Rectangle((x, y + h - 0.55), w, 0.55, fc=LIGHT, ec=INK, lw=1.0))
    label(ax, x + w / 2, y + h - 0.28, title, fs=10.5, bold=True)
    if sub:
        label(ax, x + w / 2, y - 0.35, sub, fs=10, color=INK, family=MONO)


def server(ax, x, y, w, h, ports=True, hot=None, show=(0, 1, 2), empty=None):
    """빵집 서버 상자. 안에 프로그램 칸. hot=빨강 칸 번호. empty=(포트 글) 빈 칸 하나 더."""
    box(ax, x, y, w, h, fc="white", lw=1.8)
    label(ax, x + w / 2, y + h - 0.35, "빵집 서버", fs=11.5, bold=True)
    label(ax, x + w / 2, y + h - 0.8, SERVER_IP, fs=10, color=INK, family=MONO)
    rows = [PROGS[k] for k in show]
    if empty:
        rows.append((None, empty))
    ys = []
    for k, (name, port) in enumerate(rows):
        yy = y + h - 1.75 - k * 0.95
        ys.append(yy)
        on = hot == k
        if ports:
            cell(ax, x + 0.3, yy, 1.1, 0.7, port, hot=on, fs=11)
        px = x + (1.55 if ports else 0.3)
        pw = w - (1.85 if ports else 0.6)
        if name is None:
            ax.add_patch(Rectangle((px, yy), pw, 0.7, fill=False, ec=GREY, lw=1.0, ls="--"))
            label(ax, px + pw / 2, yy + 0.35, "(없음)", fs=10, color=GREY)
        else:
            cell(ax, px, yy, pw, 0.7, name, hot=on, fs=11)
    return ys


# ── 1절: 휴대폰은 서버까지 왔는데 어느 프로그램에게 줄지 모름 ────────
def shop(ax):
    phone(ax, 0.3, 0.9, sub=PHONE_IP)
    ax.add_patch(Rectangle((0.55, 2.0), 1.7, 0.55, fc=PINK, ec=RED, lw=1.5))
    label(ax, 1.4, 2.27, "주문하기", fs=10.5, color=RED, bold=True)
    server(ax, 6.0, 0.5, 4.6, 4.3, ports=False)
    arrow(ax, (2.65, 2.6), (5.9, 2.6), color=RED, ms=14)
    label(ax, 4.25, 2.95, "주문", fs=10.5, color=RED)
    label(ax, 5.55, 1.75, "?", fs=22, color=RED, bold=True)


# ── 2절: 딱지에 IP와 포트를 함께 적음 ─────────────────────────────
def tag(ax):
    box(ax, 0.4, 0.4, 7.2, 3.2, fc=NOTE)
    label(ax, 0.8, 3.1, "받는 곳", fs=11, ha="left", bold=True)
    label(ax, 0.8, 2.35, "컴퓨터", fs=11, ha="left", color=INK)
    cell(ax, 2.6, 2.05, 3.4, 0.6, SERVER_IP, fs=11.5)
    label(ax, 0.8, 1.45, "프로그램", fs=11, ha="left", color=INK)
    cell(ax, 2.6, 1.15, 3.4, 0.6, "포트 80", hot=True, fs=11.5)
    ax.plot([0.6, 7.4], [0.85, 0.85], color=GREY, lw=0.8, ls="--")
    label(ax, 4.0, 0.6, "주문 페이지 주세요", fs=10.5, color=INK)


# ── 2절: 서버 안 포트 칸, 80번으로 들어감 ───────────────────────────
def doors(ax):
    phone(ax, 0.3, 0.9, sub=PHONE_IP)
    ax.add_patch(Rectangle((0.55, 2.0), 1.7, 0.55, fc=LIGHT, ec=INK, lw=1.2))
    label(ax, 1.4, 2.27, "주문하기", fs=10.5)
    server(ax, 5.6, 0.5, 5.0, 4.3, hot=0)
    arrow(ax, (2.65, 2.4), (5.85, 3.4), color=RED, ms=14)
    label(ax, 4.0, 3.45, f"{SERVER_IP}:80", fs=10, color=RED, family=MONO, rotation=17)


# ── 3절: 자주 쓰는 포트 표 ───────────────────────────────────────
WELL = [("22", "원격 접속"), ("53", "DNS"), ("80", "웹 (http)"), ("443", "웹 (https)"), ("5432", "데이터베이스")]


def table(ax):
    label(ax, 1.3, 3.75, "포트", fs=11, bold=True)
    label(ax, 4.3, 3.75, "쓰는 곳", fs=11, bold=True)
    for k, (p, what) in enumerate(WELL):
        y = 2.95 - k * 0.65
        on = p in ("80", "443")
        cell(ax, 0.5, y, 1.6, 0.55, p, hot=on, fs=11)
        cell(ax, 2.2, y, 4.2, 0.55, what, hot=on, fs=11)


# ── 3절: 주소 칸 읽기 ───────────────────────────────────────────
def url(ax):
    parts = [("http://", "방식", 1.6, False), (SERVER_IP, "컴퓨터", 3.0, False), (":8080", "포트", 1.3, True),
             ("/order", "페이지", 1.4, False)]
    x = 0.4
    for s, name, w, on in parts:
        cell(ax, x, 2.3, w, 0.65, s, hot=on, fs=11)
        label(ax, x + w / 2, 1.95, name, fs=10, color=RED if on else INK)
        x += w + 0.05
    parts2 = [("http://", 1.6), (SERVER_IP, 3.0), ("/order", 1.4)]
    x = 0.4
    for s, w in parts2:
        cell(ax, x, 0.6, w, 0.65, s, fs=11)
        x += w + 0.05
    label(ax, x + 0.2, 0.93, "→ 80", fs=11, ha="left", color=RED, bold=True)


# ── 4절: 가는 딱지와 오는 딱지 ──────────────────────────────────
def addr_row(ax, y, frm, to, hot_to=False, title=""):
    label(ax, 0.3, y + 0.3, title, fs=11, ha="left", bold=True)
    label(ax, 2.4, y + 0.95, "보내는 곳", fs=9.5, color=INK)
    label(ax, 7.45, y + 0.95, "받는 곳", fs=9.5, color=INK)
    cell(ax, 0.4, y, 3.0, 0.6, frm[0], fs=10)
    cell(ax, 3.45, y, 0.95, 0.6, frm[1], fs=10.5, dim=False)
    arrow(ax, (4.55, y + 0.3), (5.3, y + 0.3), color=INK, ms=11, lw=1.4)
    cell(ax, 5.45, y, 3.0, 0.6, to[0], fs=10, hot=hot_to)
    cell(ax, 8.5, y, 0.95, 0.6, to[1], fs=10.5, hot=hot_to)


def reply(ax):
    addr_row(ax, 2.2, (PHONE_IP, "51000"), (SERVER_IP, "80"), title="")
    addr_row(ax, 0.4, (SERVER_IP, "80"), (PHONE_IP, "51000"), hot_to=True, title="")
    label(ax, 10.0, 2.5, "주문", fs=11, ha="left", color=INK)
    label(ax, 10.0, 0.7, "답장", fs=11, ha="left", color=RED, bold=True)


# ── 4절: 휴대폰 안 두 앱이 각자 포트를 가짐 ─────────────────────────
def apps(ax):
    box(ax, 0.3, 0.4, 4.4, 3.9, fc="white", lw=1.8)
    label(ax, 2.5, 3.95, "휴대폰", fs=11, bold=True)
    label(ax, 2.5, 3.5, PHONE_IP, fs=10, color=INK, family=MONO)
    cell(ax, 0.6, 2.2, 1.2, 0.7, "51000", hot=True, fs=10.5)
    cell(ax, 1.9, 2.2, 2.5, 0.7, "브라우저", hot=True, fs=11)
    cell(ax, 0.6, 0.9, 1.2, 0.7, "52000", fs=10.5)
    cell(ax, 1.9, 0.9, 2.5, 0.7, "메시지 앱", fs=11)
    box(ax, 7.6, 2.0, 3.0, 1.1, fc=NOTE)
    label(ax, 9.1, 2.55, "빵집 서버", fs=11)
    box(ax, 7.6, 0.4, 3.0, 1.1, fc=NOTE)
    label(ax, 9.1, 0.95, "메시지 서버", fs=11)
    arrow(ax, (7.5, 2.55), (4.5, 2.55), color=RED, ms=14)
    label(ax, 6.0, 2.85, "→ 51000", fs=10, color=RED, family=MONO)
    arrow(ax, (7.5, 0.95), (4.5, 1.25), color=INK, ms=12, lw=1.5)
    label(ax, 6.0, 0.7, "→ 52000", fs=10, color=INK, family=MONO)


# ── 5절: 이미 쓰는 포트, 아무도 없는 포트 ──────────────────────────
def busy(ax):
    # 왼쪽: 8080 을 또 열려는 프로그램
    label(ax, 2.8, 4.75, "같은 포트 두 번", fs=11, bold=True)
    box(ax, 0.3, 1.2, 5.0, 3.0, fc="white", lw=1.6)
    label(ax, 2.8, 3.8, "빵집 서버", fs=10.5, color=INK)
    cell(ax, 0.6, 2.7, 1.1, 0.7, "8080", fs=11)
    cell(ax, 1.85, 2.7, 3.1, 0.7, "주문 처리", fs=11)
    cell(ax, 1.85, 1.45, 3.1, 0.7, "새 프로그램", hot=True, fs=11)
    arrow(ax, (1.8, 1.8), (1.3, 2.6), color=RED, ms=12, lw=1.6)
    label(ax, 1.05, 1.75, "✗", fs=18, color=RED, bold=True)
    label(ax, 2.8, 0.7, "사용 중", fs=11, color=RED, bold=True)
    # 오른쪽: 아무도 기다리지 않는 9000
    label(ax, 8.8, 4.75, "아무도 없는 포트", fs=11, bold=True)
    box(ax, 6.3, 1.2, 5.0, 3.0, fc="white", lw=1.6)
    label(ax, 8.8, 3.8, "빵집 서버", fs=10.5, color=INK)
    cell(ax, 7.4, 2.4, 1.1, 0.7, "9000", hot=True, fs=11)
    ax.add_patch(Rectangle((8.65, 2.4), 2.35, 0.7, fill=False, ec=GREY, lw=1.0, ls="--"))
    label(ax, 9.82, 2.75, "(없음)", fs=10, color=GREY)
    arrow(ax, (5.6, 2.75), (7.3, 2.75), color=RED, ms=13, lw=1.6)
    label(ax, 6.75, 2.2, "✗", fs=18, color=RED, bold=True)
    label(ax, 8.8, 0.7, "거절", fs=11, color=RED, bold=True)


if __name__ == "__main__":
    make(shop, "n01-shop.svg", 7.2, 3.3, 11, 5.1)
    make(tag, "n01-tag.svg", 5.2, 2.6, 8, 4.0)
    make(doors, "n01-doors.svg", 7.2, 3.3, 11, 5.1)
    make(table, "n01-table.svg", 4.6, 3.0, 7, 4.2)
    make(url, "n01-url.svg", 6.8, 2.2, 10, 3.2)
    make(reply, "n01-reply.svg", 7.4, 2.4, 11, 3.6)
    make(apps, "n01-apps.svg", 7.2, 3.0, 11, 4.6)
    make(busy, "n01-busy.svg", 7.6, 3.4, 11.6, 5.1)

"""서버 네트워크 1편 그림 만들기. 실행: python lab/fig_sn01.py  → docs/server-network/img/01/*.svg

예시는 빵집 주문 앱. 손님 민지 휴대폰이 빵집 서버(bakery.example)에 주문 "크루아상 2"를 보낸다.
키 교환 숫자: 바탕 수 2, 나누는 수 11. 휴대폰 비밀 3 → 8, 서버 비밀 4 → 5, 둘 다 열쇠 4.
가짜(중간자) 비밀 6 → 9. 휴대폰-가짜 열쇠 3, 가짜-서버 열쇠 5.
서버 공개키 33·3, 개인키 33·7 은 보안 1편의 짝을 빌린다.
그림 안 글씨는 낱말과 숫자만 둔다(쉬운글-정책 5장).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PINK, RED, arrow, box, canvas, cell, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("01", "server-network")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]

# 키 교환 숫자 검산
assert 2 ** 3 % 11 == 8 and 2 ** 4 % 11 == 5
assert 5 ** 3 % 11 == 4 and 8 ** 4 % 11 == 4
assert 2 ** 6 % 11 == 9 and 9 ** 3 % 11 == 3 and 8 ** 6 % 11 == 3
assert 9 ** 4 % 11 == 5 and 5 ** 6 % 11 == 5


def make(draw, name, y0, y1, w=12):
    fig, ax = canvas(7.2 * w / 12, 0.6 * (y1 - y0), w, y1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((0, y0), w, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def node(ax, x, y, name, w=2.0, h=0.9, hot=False, dim=False, fs=10.5):
    """컴퓨터 한 대(휴대폰, 공유기, 중간 컴퓨터, 서버)."""
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE), ec=RED if hot else (GREY if dim else INK),
        lw=2.0 if hot else 1.6)
    label(ax, x + w / 2, y + h / 2, name, fs=fs, color=RED if hot else (GREY if dim else "#222"), bold=hot)


def card(ax, x, y, rows, hot=(), w=2.6, rh=0.5, fs=10, title=None):
    """요청이나 인증서처럼 줄 여러 개가 적힌 쪽지. rows 는 위에서 아래로."""
    n = len(rows)
    if title:
        label(ax, x + w / 2, y + n * rh + 0.3, title, fs=10.5, bold=True)
    for k, s in enumerate(rows):
        cell(ax, x, y + (n - 1 - k) * rh, w, rh, s, hot=k in hot, fs=fs)


# ── 1절: 그냥 HTTP는 중간에서 읽혀요 ─────────────────────────────
ROW = [("민지 휴대폰", 0.2), ("공유기", 3.3), ("중간 컴퓨터", 6.4), ("빵집 서버", 9.5)]


def road(ax, y=4.6, hot=None):
    for k, (nm, x) in enumerate(ROW):
        node(ax, x, y, nm, w=2.3, hot=hot == k)
        if k < len(ROW) - 1:
            arrow(ax, (x + 2.4, y + 0.45), (ROW[k + 1][1] - 0.1, y + 0.45), color=GREY, ms=12, lw=1.5)


def plain(ax):
    road(ax, hot=2)
    arrow(ax, (7.55, 4.5), (7.55, 3.75), color=RED, ms=13)
    label(ax, 7.75, 4.12, "열어 보기", fs=10, ha="left", color=RED)
    card(ax, 6.25, 2.1, ["POST /order", "토큰: 민지", "크루아상 2"], hot={1}, w=2.6)


def tamper(ax):
    road(ax, hot=2)
    card(ax, 0.05, 2.4, ["POST /order", "토큰: 민지", "크루아상 2"], w=2.6)
    label(ax, 1.35, 4.2, "보낸 요청", fs=10, color=INK)
    arrow(ax, (7.55, 4.5), (7.55, 3.95), color=RED, ms=13)
    label(ax, 7.75, 4.2, "고치기", fs=10, ha="left", color=RED)
    card(ax, 9.35, 2.4, ["POST /order", "토큰: 민지", "크루아상 20"], hot={2}, w=2.6)
    label(ax, 10.65, 4.2, "받은 요청", fs=10, color=INK)


# ── 2절: 열쇠 4로 잠그면 중간에서는 못 읽어요 ──────────────────────
def locked(ax):
    road(ax)
    card(ax, 0.05, 2.0, ["POST /order", "토큰: 민지", "크루아상 2"], w=2.6)
    label(ax, 1.35, 3.8, "열쇠 4로 잠금", fs=10, color=INK)
    for k, s in enumerate(["9f 2c 71 e0", "5a d3 08 c6", "검사값 b3"]):
        cell(ax, 6.25, 2.5 - k * 0.5 + 0.5, 2.6, 0.5, s, hot=True, fs=10)
    label(ax, 7.55, 3.8, "중간에서 보이는 것", fs=10, color=RED)
    card(ax, 9.35, 2.0, ["POST /order", "토큰: 민지", "크루아상 2"], w=2.6)
    label(ax, 10.65, 3.8, "열쇠 4로 풀기", fs=10, color=INK)


# ── 3절: 키 교환 ─────────────────────────────────────────────
def exchange(ax):
    label(ax, 2.0, 6.6, "민지 휴대폰", fs=11.5, bold=True)
    label(ax, 6.0, 6.6, "중간", fs=11.5, bold=True, color=INK)
    label(ax, 10.0, 6.6, "빵집 서버", fs=11.5, bold=True)
    cell(ax, 4.6, 5.75, 2.8, 0.5, "공개 숫자 2, 11", fs=10)
    cell(ax, 0.6, 5.75, 2.8, 0.5, "비밀 3", fs=10.5)
    cell(ax, 8.6, 5.75, 2.8, 0.5, "비밀 4", fs=10.5)
    cell(ax, 0.6, 4.75, 2.8, 0.5, "2×2×2 = 8", fs=10.5)
    cell(ax, 8.6, 4.75, 2.8, 0.5, "2×2×2×2 = 16 → 5", fs=10)
    arrow(ax, (3.5, 4.2), (8.5, 4.2), color=RED, ms=13)
    label(ax, 6.0, 4.42, "8", fs=12, color=RED, bold=True)
    arrow(ax, (8.5, 3.55), (3.5, 3.55), color=RED, ms=13)
    label(ax, 6.0, 3.77, "5", fs=12, color=RED, bold=True)
    cell(ax, 0.6, 2.45, 2.8, 0.5, "5×5×5 = 125 → 4", fs=10)
    cell(ax, 8.6, 2.45, 2.8, 0.5, "8×8×8×8 = 4096 → 4", fs=9.5)
    cell(ax, 1.3, 1.55, 1.4, 0.55, "열쇠 4", hot=True, fs=11)
    cell(ax, 9.3, 1.55, 1.4, 0.55, "열쇠 4", hot=True, fs=11)
    label(ax, 6.0, 2.95, "보이는 것", fs=10, color=INK)
    for k, s in enumerate(["2", "11", "8", "5"]):
        cell(ax, 4.55 + k * 0.75, 2.15, 0.65, 0.55, s, dim=True, fs=11)


# ── 4절: 가짜가 끼어들면 열쇠가 둘로 갈려요 ─────────────────────────
def mitm(ax):
    node(ax, 0.2, 4.4, "민지 휴대폰", w=2.4)
    node(ax, 4.8, 4.4, "가짜", w=2.4, hot=True)
    node(ax, 9.4, 4.4, "빵집 서버", w=2.4)
    label(ax, 6.0, 5.65, "비밀 6", fs=10.5, color=RED)
    arrow(ax, (2.7, 5.05), (4.7, 5.05), color=GREY, ms=11, lw=1.5)
    label(ax, 3.7, 5.3, "8", fs=11, color=INK)
    arrow(ax, (4.7, 4.6), (2.7, 4.6), color=GREY, ms=11, lw=1.5)
    label(ax, 3.7, 4.35, "9", fs=11, color=INK)
    arrow(ax, (7.3, 5.05), (9.3, 5.05), color=GREY, ms=11, lw=1.5)
    label(ax, 8.3, 5.3, "9", fs=11, color=INK)
    arrow(ax, (9.3, 4.6), (7.3, 4.6), color=GREY, ms=11, lw=1.5)
    label(ax, 8.3, 4.35, "5", fs=11, color=INK)
    cell(ax, 2.6, 3.2, 2.0, 0.55, "열쇠 3", hot=True, fs=11)
    cell(ax, 7.4, 3.2, 2.0, 0.55, "열쇠 5", hot=True, fs=11)
    card(ax, 4.7, 1.4, ["토큰: 민지", "크루아상 2"], w=2.6)
    label(ax, 6.0, 2.65, "풀어서 읽기", fs=10, color=RED)


# ── 5절: 인증서 ─────────────────────────────────────────────
def cert_card(ax, x, y, name="bakery.example", key="33, 3", sign="기관 A", sign_hot=False, key_hot=False,
              sign_dim=False, w=4.2):
    rows = [("이름", name), ("공개키", key), ("기간", "3월 31일까지"), ("발급", "인증 기관 A"), ("서명", sign)]
    box(ax, x - 0.15, y - 0.15, w + 0.3, len(rows) * 0.55 + 0.75, fc="white", ec=INK, lw=1.5)
    label(ax, x + w / 2, y + len(rows) * 0.55 + 0.25, "인증서", fs=11, bold=True)
    for k, (a, b) in enumerate(rows):
        yy = y + (len(rows) - 1 - k) * 0.55
        cell(ax, x, yy, 1.3, 0.5, a, fs=10, fc=LIGHT)
        hot = (k == 4 and sign_hot) or (k == 1 and key_hot)
        cell(ax, x + 1.35, yy, w - 1.35, 0.5, b, hot=hot, dim=k == 4 and sign_dim, fs=10)


def cert(ax):
    cert_card(ax, 0.4, 0.6, sign="기관 A 개인키로", sign_hot=True)


def chain(ax):
    box(ax, 0.2, 1.4, 3.0, 2.6, fc="white", ec=INK, lw=1.5)
    label(ax, 1.7, 3.6, "휴대폰 안 목록", fs=10.5, bold=True)
    cell(ax, 0.5, 2.6, 2.4, 0.5, "기관 A 공개키", hot=True, fs=10)
    cell(ax, 0.5, 2.0, 2.4, 0.5, "기관 B 공개키", fs=10)
    cell(ax, 0.5, 1.6, 2.4, 0.35, "⋮", fs=9)
    box(ax, 4.4, 1.4, 3.2, 2.6, fc="white", ec=INK, lw=1.5)
    label(ax, 6.0, 3.6, "인증서", fs=10.5, bold=True)
    cell(ax, 4.6, 2.6, 2.8, 0.5, "bakery.example", fs=10)
    cell(ax, 4.6, 2.0, 2.8, 0.5, "공개키 33, 3", hot=True, fs=10)
    cell(ax, 4.6, 1.6, 2.8, 0.35, "서명 기관 A", fs=9)
    box(ax, 8.8, 1.4, 3.0, 2.6, fc="white", ec=INK, lw=1.5)
    label(ax, 10.3, 3.6, "서버가 보낸 것", fs=10.5, bold=True)
    cell(ax, 9.1, 2.6, 2.4, 0.5, "재료 8, 5", fs=10)
    cell(ax, 9.1, 2.0, 2.4, 0.5, "서버 서명", hot=True, fs=10)
    arrow(ax, (2.95, 2.85), (4.5, 1.78), color=RED, ms=13)
    label(ax, 3.75, 3.0, "1 확인", fs=10, color=RED)
    arrow(ax, (7.45, 2.25), (9.05, 2.25), color=RED, ms=13)
    label(ax, 8.25, 2.55, "2 확인", fs=10, color=RED)
    label(ax, 6.0, 0.85, "둘 다 통과 → 열쇠 4로 잠가 보내기", fs=10.5, color=INK)


def fail(ax):
    label(ax, 2.9, 6.55, "진짜 인증서 베끼기", fs=11, bold=True)
    label(ax, 9.1, 6.55, "가짜 인증서 만들기", fs=11, bold=True)
    ax.plot([6.0, 6.0], [0.6, 6.8], color=GREY, lw=1.0, ls="--")
    cert_card(ax, 0.9, 2.7, w=4.0)
    cell(ax, 0.9, 1.6, 4.0, 0.5, "서버 서명: 개인키 7 없음", hot=True, fs=10)
    label(ax, 2.9, 0.95, "거부", fs=12, color=RED, bold=True)
    cert_card(ax, 7.1, 2.7, key="가짜 공개키", sign="목록에 없음", sign_hot=True, w=4.0)
    cell(ax, 7.1, 1.6, 4.0, 0.5, "서버 서명: 가짜 개인키", fs=10)
    label(ax, 9.1, 0.95, "거부", fs=12, color=RED, bold=True)


# ── 6절: 핸드셰이크 ───────────────────────────────────────────
def handshake(ax):
    label(ax, 2.0, 7.4, "민지 휴대폰", fs=11.5, bold=True)
    label(ax, 10.0, 7.4, "빵집 서버", fs=11.5, bold=True)
    for x in (2.0, 10.0):
        ax.plot([x, x], [1.4, 7.0], color=INK, lw=1.4)
    steps = [(6.4, "→", "1  재료 8", False), (5.4, "←", "2  재료 5 · 인증서 · 서명", False),
             (3.0, "→", "4  잠긴 주문 요청", True), (2.0, "←", "5  잠긴 응답", True)]
    for y, d, s, hot in steps:
        a, b = ((2.1, y), (9.9, y)) if d == "→" else ((9.9, y), (2.1, y))
        arrow(ax, a, b, color=RED if hot else INK, ms=13, lw=1.8)
        label(ax, 6.0, y + 0.28, s, fs=10.5, color=RED if hot else "#222", bold=hot)
    cell(ax, 1.2, 4.1, 1.6, 0.55, "열쇠 4", fs=11)
    cell(ax, 9.2, 4.1, 1.6, 0.55, "열쇠 4", fs=11)
    label(ax, 6.0, 4.38, "3  확인 끝", fs=10.5)
    ax.plot([11.1, 11.3, 11.3, 11.1], [6.7, 6.7, 3.9, 3.9], color=INK, lw=1.2)
    label(ax, 11.45, 5.3, "핸드셰이크", fs=10, ha="left", color=INK, rotation=90)
    ax.plot([11.1, 11.3, 11.3, 11.1], [3.3, 3.3, 1.7, 1.7], color=RED, lw=1.2)
    label(ax, 11.45, 2.5, "잠긴 HTTP", fs=10, ha="left", color=RED, rotation=90)


if __name__ == "__main__":
    make(plain, "sn01-plain.svg", 1.8, 5.8)
    make(tamper, "sn01-tamper.svg", 2.1, 5.8)
    make(locked, "sn01-locked.svg", 1.7, 5.8)
    make(exchange, "sn01-exchange.svg", 1.3, 7.0)
    make(mitm, "sn01-mitm.svg", 1.2, 6.0)
    make(cert, "sn01-cert.svg", 0.3, 4.4, w=5)
    make(chain, "sn01-chain.svg", 0.5, 4.3)
    make(fail, "sn01-fail.svg", 0.6, 6.9)
    make(handshake, "sn01-handshake.svg", 1.2, 7.8)

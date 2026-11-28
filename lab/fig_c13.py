"""컴퓨터 13편 그림 만들기. 실행: python lab/fig_c13.py  → docs/computer/img/13/*.svg

예시는 11편의 메시지 앱이 서버 이름 talk.example.com 으로 숫자 주소를 알아내는 장면 하나다.
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강으로 칠한다.
이름은 예시용 도메인(example.com), 숫자 주소는 예시용 주소 칸(203.0.113.x, 198.51.100.x)에서 골랐다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

OUT = outdir("13", "computer")
NAME, IP, IP2 = "talk.example.com", "203.0.113.7", "198.51.100.20"
BOX = "#e8d3b0"


def phone(ax, cx, y, h, on=True):
    w = h * 0.55
    ax.add_patch(FancyBboxPatch((cx - w / 2, y), w, h, boxstyle="round,pad=0.06", fc=PAPER, ec=INK, lw=2))
    ax.add_patch(Rectangle((cx - w / 2 + 0.12, y + 0.25), w - 0.24, h - 0.45,
                           fc="white" if on else "#3a3d42", ec=INK, lw=1))
    return cx - w / 2 + 0.12, y + 0.25, w - 0.24, h - 0.45  # 화면 칸


def computer(ax, cx, y, s=1.0, name=None, hot=False, fs=10.5):
    w, h = 1.3 * s, 1.0 * s
    ax.add_patch(FancyBboxPatch((cx - w / 2, y), w, h, boxstyle="round,pad=0.05",
                                fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=1.8 if hot else 1.6))
    for k in range(3):
        yy = y + h * (0.25 + 0.25 * k)
        ax.plot([cx - w * 0.32, cx + w * 0.32], [yy, yy], color=RED if hot else GREY, lw=1.6)
    if name:
        label(ax, cx, y - 0.3, name, fs=fs, color=RED if hot else INK)


def num(ax, x, y, n, r=0.22):
    ax.add_patch(Circle((x, y), r, fc=RED, ec="white", lw=1))
    label(ax, x, y, str(n), fs=10, color="white", bold=True)


def tag(ax, x, y, w, h, s, hot=False, fs=11):
    """이름이나 숫자를 적은 흰 칸."""
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.8 if hot else 1.2))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else "#222", bold=hot)


def book(ax, x, y, w, h, title):
    """전화번호부: 두꺼운 책."""
    ax.add_patch(Rectangle((x + 0.12, y - 0.12), w, h, fc=GREY, ec=INK, lw=1.2))
    ax.add_patch(Rectangle((x, y), w, h, fc=PAPER, ec=INK, lw=1.8))
    ax.plot([x + 0.25, x + 0.25], [y, y + h], color=INK, lw=1.2)
    label(ax, x + w / 2 + 0.12, y + h - 0.45, title, fs=13, bold=True)


# 1. 연락처: 이름을 누르면 휴대폰이 번호로 건다
fig, ax = canvas(8.4, 3.6, 14.0, 6.0)
sx, sy, sw, sh = phone(ax, 2.6, 0.3, 5.4)
label(ax, sx + sw / 2, sy + sh - 0.35, "연락처", fs=11, bold=True)
for k, nm in enumerate(["엄마", "아빠", "친구"]):
    y = sy + sh - 1.25 - k * 0.95
    hot = nm == "친구"
    ax.add_patch(Rectangle((sx + 0.1, y), sw - 0.2, 0.7, fc=PINK if hot else "white", ec=RED if hot else GREY,
                           lw=1.6 if hot else 1))
    label(ax, sx + sw / 2, y + 0.35, nm, fs=12, color=RED if hot else "#222", bold=hot)
arrow(ax, (4.3, 2.0), (6.9, 2.0), color=RED)
label(ax, 5.6, 2.5, "누르면", fs=10.5, color=INK)
tag(ax, 7.1, 1.6, 4.2, 0.8, "010-1234-5678", hot=True, fs=12.5)
label(ax, 9.2, 1.1, "휴대폰이 거는 번호", fs=10.5, color=INK)
save(fig, OUT, "c13-contacts.svg")

# 2. 앱 안에는 이름, 메시지 겉에는 숫자 주소
fig, ax = canvas(9.6, 3.6, 16.0, 6.0)
sx, sy, sw, sh = phone(ax, 2.4, 0.4, 4.8)
label(ax, sx + sw / 2, sy + sh - 0.4, "메시지 앱", fs=10.5, bold=True)
tag(ax, sx + 0.08, sy + sh / 2 - 0.35, sw - 0.16, 0.7, NAME, fs=8.5)
label(ax, 2.4, 0.0, "앱 안: 이름", fs=11, color=INK)
label(ax, 7.1, 2.9, "?", fs=34, color=RED, bold=True)
arrow(ax, (4.3, 2.8), (6.4, 2.8), color=GREY)
arrow(ax, (7.8, 2.8), (9.9, 2.8), color=GREY)
x, y, w, h = 10.4, 0.9, 4.6, 3.6
ax.add_patch(Rectangle((x, y), w, h, fc=RED, ec=INK, lw=1.6))
ax.add_patch(Rectangle((x + w * 0.1, y + h * 0.5), w * 0.8, h * 0.38, fc="white", ec=INK, lw=1))
label(ax, x + w / 2, y + h * 0.69, IP, fs=13, bold=True)
label(ax, x + w / 2, y + h * 0.25, "바다 가자", fs=12, color="white", bold=True)
label(ax, x + w / 2, 0.0, "메시지 겉: 숫자 주소", fs=11, color=INK)
save(fig, OUT, "c13-gap.svg")

# 3. DNS에 묻고 답을 받은 다음 서버로 보낸다
fig, ax = canvas(10.4, 4.0, 17.4, 6.6)
phone(ax, 1.6, 0.6, 3.6)
label(ax, 1.6, 0.25, "나", fs=12, color=INK)
book(ax, 6.2, 3.3, 4.8, 2.6, "DNS")
tag(ax, 6.6, 3.8, 4.1, 0.6, f"{NAME}  {IP}", fs=9.5, hot=True)
arrow(ax, (2.8, 4.6), (6.0, 5.0))
num(ax, 3.6, 5.2, 1)
label(ax, 4.6, 5.55, NAME, fs=10)
arrow(ax, (6.0, 3.9), (2.8, 3.5), color=RED)
num(ax, 3.6, 3.15, 2)
label(ax, 4.75, 3.15, IP, fs=10.5, color=RED, bold=True)
computer(ax, 14.6, 1.0, s=1.6, name=f"서버  {IP}")
ax.add_patch(Rectangle((5.2, 0.95), 1.6, 0.8, fc=RED, ec=INK, lw=1.4))
label(ax, 6.0, 1.35, "바다 가자", fs=9.5, color="white", bold=True)
arrow(ax, (2.8, 1.8), (5.1, 1.4), color=RED)
arrow(ax, (6.9, 1.4), (13.4, 1.6), color=RED)
num(ax, 9.9, 1.95, 3)
save(fig, OUT, "c13-ask.svg")

# 4. 이름은 점으로 나뉘고 오른쪽 칸이 큰 묶음
fig, ax = canvas(9.6, 2.9, 16.0, 4.8)
parts = [("talk", "컴퓨터 하나"), ("example", "이름 주인"), ("com", "큰 묶음")]
xs = [1.0, 5.6, 11.0]
ws = [3.2, 4.0, 3.2]
for k, ((s, cap), x, w) in enumerate(zip(parts, xs, ws)):
    tag(ax, x, 2.4, w, 1.0, s, fs=16, hot=False)
    label(ax, x + w / 2, 1.85, cap, fs=11, color=INK)
    if k < 2:
        label(ax, (x + w + xs[k + 1]) / 2, 2.55, ".", fs=26, bold=True)
for k, (x, w) in enumerate(zip(xs[::-1], ws[::-1])):
    num(ax, x + w / 2, 4.05, k + 1, r=0.26)
arrow(ax, (14.2, 0.9), (2.6, 0.9), color=RED)
label(ax, 8.4, 0.45, "묻는 차례", fs=11, color=RED)
save(fig, OUT, "c13-parts.svg")

# 5. 대신 묻는 컴퓨터가 담당 컴퓨터에게 차례로 묻는다
fig, ax = canvas(10.8, 5.0, 18.0, 8.4)
phone(ax, 1.3, 2.4, 3.0)
label(ax, 1.3, 2.05, "나", fs=12, color=INK)
computer(ax, 6.2, 3.4, s=1.4, name="대신 묻는 컴퓨터")
arrow(ax, (2.3, 4.5), (5.1, 4.5))
arrow(ax, (5.1, 3.7), (2.3, 3.7), color=RED)
num(ax, 3.7, 4.95, 1)
num(ax, 3.7, 3.25, 5)
rows = [("맨 위", "com 담당", 6.4), ("com 담당", "example.com 담당", 3.6), ("example.com 담당", IP, 0.8)]
sx0, sy0 = 7.3, 4.1
for k, (who, ans, y) in enumerate(rows):
    last = k == 2
    computer(ax, 15.6, y, s=1.2, name=who, fs=10.5)
    tx, ty = 14.75, y + 0.6
    d = 0.22
    arrow(ax, (sx0, sy0 + d), (tx, ty + d), lw=1.6)
    arrow(ax, (tx, ty - d), (sx0, sy0 - d), color=RED if last else GREY, lw=2.4 if last else 1.6)
    num(ax, sx0 + (tx - sx0) * 0.42, sy0 + (ty - sy0) * 0.42 + d + 0.35, k + 2)
    mx, my = sx0 + (tx - sx0) * 0.68, sy0 + (ty - sy0) * 0.68 - d - 0.4
    label(ax, mx, my, ans, fs=10, color=RED if last else INK, bold=last)
save(fig, OUT, "c13-chain.svg")

# 6. 처음엔 멀리 묻고, 다음엔 적어 둔 메모를 본다
fig, ax = canvas(10.4, 4.6, 17.4, 7.6)
label(ax, 0.3, 7.1, "처음", fs=13, ha="left", bold=True)
phone(ax, 1.4, 4.0, 2.4)
computer(ax, 5.2, 4.6, s=1.0, name="대신 묻는 컴퓨터")
for k, y in enumerate((6.4, 5.2, 4.0)):
    computer(ax, 9.6, y, s=0.75)
arrow(ax, (2.3, 5.2), (4.4, 5.2))
for y in (6.75, 5.55, 4.35):
    arrow(ax, (6.0, 5.2), (9.0, y), color=GREY, lw=1.4)
label(ax, 12.6, 5.2, "물어보는 곳 4곳", fs=11, color=INK, ha="left")
ax.plot([0.3, 17.1], [3.3, 3.3], color=GREY, lw=1, ls="--")
label(ax, 0.3, 2.95, "다음", fs=13, ha="left", bold=True)
phone(ax, 1.4, 0.1, 2.3)
ax.add_patch(Rectangle((3.0, 0.6), 6.4, 1.6, fc="#fffdf5", ec=RED, lw=2))
label(ax, 6.2, 1.85, "메모", fs=10.5, color=INK)
label(ax, 6.2, 1.15, f"{NAME}  {IP}", fs=10.5, color=RED, bold=True)
arrow(ax, (2.3, 1.4), (2.95, 1.4), color=RED)
label(ax, 12.6, 1.4, "물어보는 곳 0곳", fs=11, color=RED, ha="left", bold=True)
save(fig, OUT, "c13-memo.svg")

# 7. 서버가 이사하면 전화번호부의 숫자만 바뀐다
fig, ax = canvas(10.4, 3.0, 17.4, 5.0)
for k, (title, ip, hot) in enumerate([("이사 전", IP, False), ("이사 후", IP2, True)]):
    x0 = 0.4 + k * 8.8
    label(ax, x0 + 3.9, 4.5, title, fs=13, bold=True)
    label(ax, x0 + 1.95, 3.55, "이름", fs=10.5, color=INK)
    label(ax, x0 + 5.85, 3.55, "숫자 주소", fs=10.5, color=INK)
    tag(ax, x0, 2.2, 3.9, 0.9, NAME, fs=11)
    tag(ax, x0 + 4.0, 2.2, 3.7, 0.9, ip, fs=12, hot=hot)
    label(ax, x0 + 1.95, 1.6, "그대로", fs=10.5, color=INK)
    if hot:
        label(ax, x0 + 5.85, 1.6, "바뀜", fs=10.5, color=RED, bold=True)
    label(ax, x0 + 3.9, 0.7, "DNS", fs=11.5, bold=True)
save(fig, OUT, "c13-move.svg")

print("ok")

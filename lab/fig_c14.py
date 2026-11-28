"""컴퓨터 14편 그림 만들기. 실행: python lab/fig_c14.py  → docs/computer/img/14/*.svg

예시는 11편의 휴대폰이 집에서 와이파이로 공유기에 붙어 인터넷으로 나가는 장면 하나다.
그림 안 글씨는 낱말과 숫자만 둔다. 지금 볼 곳만 빨강으로 칠한다.
숫자 주소는 집 안 주소로 흔한 192.168.0.x 와 예시용 주소 칸(203.0.113.x)에서 골랐다.
공유기·휴대폰·기지국은 특정 제품이 아닌 일반 모양이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, PAPER, PINK, RED, arrow, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

OUT = outdir("14", "computer")


def phone(ax, cx, y, h, hot=False):
    w = h * 0.55
    ax.add_patch(FancyBboxPatch((cx - w / 2, y), w, h, boxstyle="round,pad=0.06", fc=PINK if hot else PAPER,
                                ec=RED if hot else INK, lw=2))
    ax.add_patch(Rectangle((cx - w / 2 + 0.12, y + 0.25), w - 0.24, h - 0.45, fc="white", ec=INK, lw=1))
    return cx - w / 2 + 0.12, y + 0.25, w - 0.24, h - 0.45


def laptop(ax, cx, y, s=1.0):
    w, h = 1.6 * s, 1.0 * s
    ax.add_patch(Rectangle((cx - w / 2, y + 0.18 * s), w, h, fc="white", ec=INK, lw=1.8))
    ax.add_patch(Polygon([(cx - w / 2 - 0.25 * s, y), (cx + w / 2 + 0.25 * s, y), (cx + w / 2, y + 0.18 * s),
                          (cx - w / 2, y + 0.18 * s)], closed=True, fc=PAPER, ec=INK, lw=1.6))


def tv(ax, cx, y, s=1.0):
    w, h = 2.0 * s, 1.25 * s
    ax.add_patch(Rectangle((cx - w / 2, y + 0.25 * s), w, h, fc="#3a3d42", ec=INK, lw=1.8))
    ax.plot([cx - 0.3 * s, cx + 0.3 * s], [y, y], color=INK, lw=2)
    ax.plot([cx, cx], [y, y + 0.25 * s], color=INK, lw=2)


def router(ax, cx, y, s=1.0, hot=False):
    """공유기: 납작한 상자에 안테나 둘, 불빛 셋."""
    w, h = 2.0 * s, 0.6 * s
    ec = RED if hot else INK
    for dx in (-0.6, 0.6):
        ax.plot([cx + dx * s, cx + dx * s * 1.15], [y + h, y + h + 0.75 * s], color=ec, lw=2.4)
    ax.add_patch(FancyBboxPatch((cx - w / 2, y), w, h, boxstyle="round,pad=0.05", fc=PINK if hot else PAPER,
                                ec=ec, lw=2))
    for k in range(3):
        ax.add_patch(Circle((cx - 0.4 * s + k * 0.4 * s, y + h / 2), 0.07 * s, fc=RED if hot else GREY, ec="none"))


def computer(ax, cx, y, s=1.0):
    w, h = 1.3 * s, 1.0 * s
    ax.add_patch(FancyBboxPatch((cx - w / 2, y), w, h, boxstyle="round,pad=0.05", fc=PAPER, ec=INK, lw=1.6))
    for k in range(3):
        yy = y + h * (0.25 + 0.25 * k)
        ax.plot([cx - w * 0.32, cx + w * 0.32], [yy, yy], color=GREY, lw=1.6)


def tower(ax, cx, y, s=1.0, hot=False):
    """기지국: 세모 철탑 위에 안테나."""
    c = RED if hot else INK
    ax.plot([cx - 0.55 * s, cx, cx + 0.55 * s], [y, y + 2.2 * s, y], color=c, lw=2.2)
    for k in range(1, 4):
        yy = y + k * 0.5 * s
        half = 0.55 * s * (1 - (yy - y) / (2.2 * s))
        ax.plot([cx - half, cx + half], [yy, yy], color=c, lw=1.4)
    ax.add_patch(Rectangle((cx - 0.12 * s, y + 2.2 * s), 0.24 * s, 0.45 * s, fc=c, ec=c))
    waves(ax, cx, y + 2.45 * s, n=2, r0=0.4 * s, dr=0.3 * s, color=c, both=True)


def waves(ax, cx, cy, n=3, r0=0.4, dr=0.35, color=RED, both=True, lw=2.0, theta=(-50, 50)):
    """전파: 가운데에서 퍼지는 호."""
    for k in range(n):
        r = r0 + k * dr
        ax.add_patch(Arc((cx, cy), 2 * r, 2 * r, theta1=theta[0], theta2=theta[1], color=color, lw=lw))
        if both:
            ax.add_patch(Arc((cx, cy), 2 * r, 2 * r, theta1=180 + theta[0], theta2=180 + theta[1], color=color,
                             lw=lw))


def tag(ax, x, y, w, h, s, hot=False, fs=11):
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.8 if hot else 1.2))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else "#222", bold=hot)


def cloud(ax, cx, cy, s=1.0):
    """인터넷: 컴퓨터 몇 대가 선으로 얽힌 무리."""
    pts = [(-1.2, 0.6), (0.0, 1.0), (1.2, 0.5), (-0.8, -0.6), (0.6, -0.7)]
    pts = [(cx + x * s, cy + y * s) for x, y in pts]
    for a, b in [(0, 1), (1, 2), (0, 3), (3, 4), (2, 4), (1, 3), (1, 4)]:
        ax.plot([pts[a][0], pts[b][0]], [pts[a][1], pts[b][1]], color=GREY, lw=1.4, zorder=0)
    for x, y in pts:
        computer(ax, x, y - 0.3 * s, s=0.55 * s)


# 1. 휴대폰이 맨 처음 닿는 곳: 공유기
fig, ax = canvas(10.8, 3.6, 18.0, 6.0)
phone(ax, 1.4, 1.2, 2.8)
label(ax, 1.4, 0.8, "나", fs=12, color=INK)
waves(ax, 2.5, 2.6, n=3, r0=0.35, dr=0.3, both=False)
router(ax, 5.0, 2.2, hot=True)
label(ax, 5.0, 1.65, "공유기", fs=12, color=RED, bold=True)
label(ax, 3.4, 4.0, "첫걸음", fs=11, color=RED, bold=True)
arrow(ax, (6.3, 2.5), (8.6, 2.5))
label(ax, 7.45, 2.95, "선", fs=10.5, color=INK)
cloud(ax, 11.0, 2.7)
label(ax, 11.0, 4.6, "인터넷", fs=12, bold=True)
arrow(ax, (12.6, 2.5), (14.6, 2.5))
computer(ax, 15.6, 1.9, s=1.3)
label(ax, 15.6, 1.45, "서버", fs=12, color=INK)
save(fig, OUT, "c14-first.svg")

# 2. 선으로 잇기와 전파로 잇기
fig, ax = canvas(10.4, 3.4, 17.4, 5.6)
label(ax, 4.2, 5.1, "선으로", fs=13, bold=True)
laptop(ax, 1.6, 1.6, s=1.2)
router(ax, 6.4, 1.6)
ax.plot([2.8, 3.6, 3.6, 5.3], [1.75, 1.75, 1.85, 1.85], color=INK, lw=2.6)
label(ax, 4.2, 1.2, "선", fs=11, color=INK)
ax.plot([8.7, 8.7], [0.6, 5.2], color=GREY, lw=1, ls="--")
label(ax, 13.2, 5.1, "전파로", fs=13, bold=True)
phone(ax, 10.6, 1.0, 2.8)
router(ax, 15.6, 1.6, hot=True)
waves(ax, 13.1, 2.4, n=3, r0=0.35, dr=0.35, both=True)
label(ax, 13.1, 0.9, "와이파이", fs=12, color=RED, bold=True)
save(fig, OUT, "c14-wave.svg")

# 3. 와이파이 목록에서 우리 집을 고르고 비밀번호 넣기
fig, ax = canvas(9.6, 4.0, 16.0, 6.6)
sx, sy, sw, sh = phone(ax, 2.8, 0.2, 6.0)
label(ax, sx + sw / 2, sy + sh - 0.35, "와이파이", fs=11, bold=True)
for k, (nm, lock) in enumerate([("우리집", True), ("옆집", True), ("도서관", False)]):
    y = sy + sh - 1.3 - k * 0.95
    hot = nm == "우리집"
    ax.add_patch(Rectangle((sx + 0.1, y), sw - 0.2, 0.72, fc=PINK if hot else "white", ec=RED if hot else GREY,
                           lw=1.6 if hot else 1))
    label(ax, sx + 0.3, y + 0.36, nm, fs=11.5, color=RED if hot else "#222", ha="left", bold=hot)
    if lock:
        lx, ly = sx + sw - 0.45, y + 0.22
        ax.add_patch(Rectangle((lx - 0.13, ly), 0.26, 0.2, fc=RED if hot else INK, ec="none"))
        ax.add_patch(Arc((lx, ly + 0.2), 0.18, 0.22, theta1=0, theta2=180, color=RED if hot else INK, lw=1.6))
arrow(ax, (4.6, 4.2), (7.2, 4.2), color=RED)
label(ax, 10.6, 5.0, "비밀번호", fs=11.5, color=INK)
tag(ax, 8.0, 3.85, 5.2, 0.75, "● ● ● ● ● ● ● ●", fs=12, hot=True)
arrow(ax, (10.6, 3.6), (10.6, 2.4), color=RED)
router(ax, 10.6, 1.0, hot=True)
save(fig, OUT, "c14-list.svg")

# 4. 공유기가 집 안 기기에 번호를 나눠 준다
fig, ax = canvas(10.4, 4.2, 17.4, 7.0)
router(ax, 3.0, 3.2, s=1.3)
label(ax, 3.0, 2.6, "공유기", fs=12, bold=True)
tag(ax, 1.3, 1.6, 3.4, 0.7, "192.168.0.1", fs=11)
devs = [("휴대폰", "192.168.0.2", 5.6, True), ("노트북", "192.168.0.3", 3.4, False), ("TV", "192.168.0.4", 1.2, False)]
for nm, ip, y, hot in devs:
    if nm == "휴대폰":
        phone(ax, 8.4, y - 0.35, 1.4, hot=False)
    elif nm == "노트북":
        laptop(ax, 8.4, y - 0.1, s=0.75)
    else:
        tv(ax, 8.4, y - 0.15, s=0.6)
    label(ax, 10.0, y + 0.3, nm, fs=11.5, ha="left", color=INK)
    tag(ax, 11.6, y, 3.6, 0.65, ip, fs=11.5, hot=hot)
    arrow(ax, (4.5, 3.6), (7.4, y + 0.3), color=RED if hot else GREY, lw=2 if hot else 1.6)
save(fig, OUT, "c14-number.svg")

# 5. 집 안 여러 기기가 인터넷 선 하나를 나눠 쓴다
fig, ax = canvas(10.8, 4.2, 18.0, 7.0)
ax.add_patch(Rectangle((0.3, 0.4), 8.6, 6.0, fc="white", ec=INK, lw=1.6))
ax.add_patch(Polygon([(0.0, 6.4), (4.6, 6.95), (9.2, 6.4)], closed=True, fc=GREY, ec=INK, lw=1.6))
label(ax, 0.6, 5.9, "우리 집", fs=12, ha="left", bold=True)
phone(ax, 1.4, 3.9, 1.4)
laptop(ax, 1.5, 2.3, s=0.7)
tv(ax, 1.5, 0.75, s=0.55)
router(ax, 6.0, 2.6, s=1.1)
for y in (4.6, 2.8, 1.3):
    arrow(ax, (2.5, y), (4.7, 3.1), color=GREY, lw=1.6)
ax.plot([7.2, 11.0], [3.0, 3.0], color=RED, lw=3)
label(ax, 10.0, 3.45, "선 하나", fs=11, color=RED, bold=True)
tag(ax, 9.2, 1.7, 3.2, 0.7, "203.0.113.50", fs=11, hot=True)
label(ax, 10.8, 1.2, "바깥 주소", fs=10.5, color=INK)
cloud(ax, 14.6, 3.2)
label(ax, 14.6, 5.0, "인터넷", fs=12, bold=True)
ax.plot([11.0, 13.2], [3.0, 3.0], color=RED, lw=3)
save(fig, OUT, "c14-share.svg")

# 6. 멀어지고 벽이 많을수록 전파가 약해진다
fig, ax = canvas(10.8, 3.6, 18.0, 6.0)
router(ax, 1.6, 1.6, s=1.1)
label(ax, 1.6, 1.0, "공유기", fs=11.5, color=INK)
spots = [(5.2, 3, 0, "같은 방"), (10.2, 2, 1, "벽 하나"), (15.4, 1, 2, "벽 둘")]
walls = [7.6, 12.8]
for x in walls:
    ax.add_patch(Rectangle((x - 0.15, 0.6), 0.3, 4.6, fc=GREY, ec=INK, lw=1.2))
for x, level, _, cap in spots:
    phone(ax, x, 1.0, 2.2)
    label(ax, x, 0.6, cap, fs=11, color=RED if level == 1 else INK, bold=level == 1)
    c = RED if level == 1 else INK
    ax.add_patch(Circle((x, 4.0), 0.09, fc=c, ec="none"))
    for k in range(3):
        r = 0.3 + k * 0.25
        ax.add_patch(Arc((x, 4.0), 2 * r, 2 * r, theta1=45, theta2=135, color=c if k < level else GREY,
                         lw=3.2))
save(fig, OUT, "c14-distance.svg")

# 7. 집에서는 공유기, 밖에서는 기지국
fig, ax = canvas(10.8, 4.6, 18.0, 7.6)
for row, (title, y0, hot) in enumerate([("집", 4.2, False), ("밖", 0.4, True)]):
    label(ax, 0.3, y0 + 2.7, title, fs=13, ha="left", bold=True)
    phone(ax, 1.6, y0 + 0.2, 2.2)
    if row == 0:
        waves(ax, 2.55, y0 + 1.3, n=3, r0=0.3, dr=0.25, both=False, color=INK)
        router(ax, 5.0, y0 + 0.9)
        label(ax, 5.0, y0 + 0.4, "공유기", fs=11.5, color=INK)
        a, b = 6.3, 10.6
    else:
        waves(ax, 2.55, y0 + 1.3, n=3, r0=0.3, dr=0.25, both=False, color=RED)
        tower(ax, 5.0, y0 + 0.2, s=0.9, hot=True)
        label(ax, 5.0, y0 - 0.15, "기지국", fs=11.5, color=RED, bold=True)
        a, b = 6.0, 10.6
    arrow(ax, (a, y0 + 1.2), (b, 3.6 + (0.4 if row == 0 else -0.4)), color=RED if hot else INK)
cloud(ax, 13.2, 3.6, s=1.3)
label(ax, 13.2, 5.9, "인터넷", fs=12.5, bold=True)
save(fig, OUT, "c14-two-ways.svg")

print("ok")

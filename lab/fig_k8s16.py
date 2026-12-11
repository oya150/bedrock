"""쿠버네티스 16편 그림 만들기. 실행: python lab/fig_k8s16.py  → docs/kubernetes/img/16/*.svg

예시는 이 편 안에서만 쓰는 자바 API 서버 파드 api. 클래스 이름은 지어냈다.
그림 안 글씨는 낱말과 숫자만 두고 지금 볼 곳만 빨강으로 칠한다.
화살표는 이 편에서 "무엇이 옮겨 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("16", topic="kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
CLASSES = ["Main", "UserController", "UserRepository", "JsonParser"]


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def chip(ax, x, y, w, h, s, hot=False, dim=False, fs=10, mono=False):
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE), ec=RED if hot else (GREY if dim else INK),
        lw=1.8 if hot else 1.2)
    kw = {"family": MONO} if mono else {}
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else (GREY if dim else "#222"), bold=hot, **kw)


def frame(ax, x, y, w, h, name, hot=False, dim=False, mono=False):
    ec = RED if hot else (GREY if dim else INK)
    box(ax, x, y, w, h, fc=PAPER if not dim else "white", ec=ec, lw=2.0 if hot else 1.5)
    kw = {"family": MONO} if mono else {}
    label(ax, x + w / 2, y + h - 0.32, name, fs=11.5, bold=True, color=RED if hot else (GREY if dim else "#222"), **kw)


def jar(ax, x, y, dim=False):
    frame(ax, x, y, 3.0, 3.4, "app.jar", mono=True, dim=dim)
    for k, c in enumerate(CLASSES):
        chip(ax, x + 0.2, y + 2.4 - k * 0.6, 2.6, 0.42, c, fs=9.5, mono=True, dim=dim)
    label(ax, x + 1.5, y + 0.12, "⋮", fs=12, color=GREY if dim else INK)


def jvm(ax, x, y, hot_cards=False, ticks=True):
    frame(ax, x, y, 3.0, 3.4, "JVM")
    for k in range(4):
        yy = y + 2.3 - k * 0.64
        chip(ax, x + 0.3, yy, 2.0, 0.42, "클래스", hot=hot_cards, fs=9.5)
        if ticks:
            label(ax, x + 2.6, yy + 0.21, "✓", fs=12, color=RED if hot_cards else INK)


# ── 그림 1: 클래스마다 찾기 · 읽기 · 검사 ──────────────────────────
def load(ax):
    jar(ax, 0.2, 0.3)
    steps = ["찾기", "읽기", "검사"]
    for k, s in enumerate(steps):
        x = 3.9 + k * 1.55
        chip(ax, x, 1.7, 1.2, 0.6, s, hot=True, fs=11)
        if k < 2:
            arrow(ax, (x + 1.25, 2.0), (x + 1.5, 2.0), color=RED, lw=1.6, ms=11)
    arrow(ax, (3.3, 2.0), (3.85, 2.0), lw=1.6, ms=12)
    arrow(ax, (8.6, 2.0), (9.15, 2.0), lw=1.6, ms=12)
    label(ax, 6.2, 3.0, "클래스마다 한 번씩", fs=11, color=RED, bold=True)
    jvm(ax, 9.3, 0.3)


# ── 그림 2: 예열 — 처음 요청은 길고 JIT 번역 뒤에는 짧다 ────────────
def warmup(ax):
    rows = [("요청 1", 7.2, False), ("요청 2", 6.9, False), ("요청 3", 7.0, False),
            ("요청 51", 1.6, True), ("요청 52", 1.5, True), ("요청 53", 1.6, True)]
    label(ax, 0.2, 5.95, "요청에 걸린 시간", fs=11, ha="left", color=INK)
    for k, (name, length, fast) in enumerate(rows):
        y = 5.1 - k * 0.75 - (0.6 if fast else 0)
        label(ax, 1.75, y + 0.22, name, fs=10.5, ha="right", color=RED if fast else "#222")
        ax.add_patch(Rectangle((2.0, y), length, 0.44, fc=PINK if fast else LIGHT, ec=RED if fast else INK, lw=1.4))
    label(ax, 9.6, 4.45, "한 줄씩 풀어 실행", fs=10.5, ha="left", color=INK)
    ax.plot([0.3, 13.6], [2.98, 2.98], color=RED, lw=1.8)
    label(ax, 13.6, 3.22, "JIT가 번역을 마침", fs=10.5, ha="right", color=RED, bold=True)
    label(ax, 4.0, 1.3, "기계어로 실행", fs=10.5, ha="left", color=RED)


# ── 그림 3: 보통 시작과 AppCDS 시작 ─────────────────────────────────
def cds(ax):
    # 위 줄: 보통 시작
    label(ax, 0.2, 7.35, "보통 시작", fs=11.5, ha="left", bold=True)
    chip(ax, 0.3, 5.75, 2.0, 0.8, "app.jar", fs=10.5, mono=True)
    for k, s in enumerate(["찾기", "읽기", "검사"]):
        chip(ax, 3.0 + k * 1.45, 5.85, 1.15, 0.6, s, fs=10.5)
    arrow(ax, (2.4, 6.15), (2.95, 6.15), lw=1.5, ms=11)
    arrow(ax, (7.3, 6.15), (8.0, 6.15), lw=1.5, ms=11)
    label(ax, 5.2, 5.4, "클래스마다 한 번씩", fs=10, color=INK)
    frame(ax, 8.1, 4.9, 4.4, 2.2, "JVM")
    for k in range(4):
        chip(ax, 8.35 + k * 1.02, 5.2, 0.9, 0.5, "클래스", fs=8.5)
    # 아래 줄: AppCDS
    label(ax, 0.2, 3.65, "AppCDS", fs=11.5, ha="left", bold=True, color=RED)
    chip(ax, 0.3, 2.05, 2.0, 0.8, "app.jsa", hot=True, fs=10.5, mono=True)
    for k, s in enumerate(["찾기", "읽기", "검사"]):
        x = 3.0 + k * 1.45
        label(ax, x + 0.57, 2.95, s, fs=10.5, color=GREY)
        ax.plot([x + 0.15, x + 1.0], [2.95, 2.95], color=GREY, lw=1.4)
    arrow(ax, (2.4, 2.45), (8.0, 2.45), color=RED, lw=2.2, ms=14)
    label(ax, 5.2, 2.05, "한꺼번에", fs=10.5, color=RED, bold=True)
    frame(ax, 8.1, 1.2, 4.4, 2.2, "JVM", hot=True)
    for k in range(4):
        chip(ax, 8.35 + k * 1.02, 1.5, 0.9, 0.5, "클래스", hot=True, fs=8.5)


# ── 그림 4: 체크포인트 · 복원 ───────────────────────────────────────
PARTS = ["클래스", "기계어", "사용자 데이터"]


def crac(ax):
    frame(ax, 0.2, 0.3, 3.4, 3.2, "데워진 api")
    for k, s in enumerate(PARTS):
        chip(ax, 0.5, 2.15 - k * 0.7, 2.8, 0.52, s, fs=10)
    box(ax, 5.2, 1.15, 2.6, 1.5, fc=PINK, ec=RED, lw=2.0)
    label(ax, 6.5, 2.2, "체크포인트", fs=11, color=RED, bold=True)
    label(ax, 6.5, 1.6, "/cr", fs=11, color=RED, family=MONO)
    arrow(ax, (3.7, 1.9), (5.1, 1.9), color=RED, lw=2.0, ms=13)
    label(ax, 4.4, 2.3, "저장", fs=10.5, color=RED)
    frame(ax, 9.4, 0.3, 3.4, 3.2, "새 파드", hot=True)
    for k, s in enumerate(PARTS):
        chip(ax, 9.7, 2.15 - k * 0.7, 2.8, 0.52, s, hot=True, fs=10)
    arrow(ax, (7.9, 1.9), (9.3, 1.9), color=RED, lw=2.0, ms=13)
    label(ax, 8.6, 2.3, "복원", fs=10.5, color=RED)


# ── 그림 5: 같은 파일에서 되살린 파드 셋이 같은 난수 ───────────────
def seed(ax):
    frame(ax, 4.2, 3.4, 4.6, 2.3, "체크포인트 /cr")
    for k, s in enumerate(["클래스", "기계어"]):
        chip(ax, 4.45 + k * 1.45, 4.3, 1.3, 0.55, s, fs=10)
    chip(ax, 7.35, 4.3, 1.25, 0.55, "난수 상태", hot=True, fs=9.5)
    for k in range(3):
        x = 0.4 + k * 4.4
        frame(ax, x, 0.2, 3.6, 1.9, f"api-{k + 1}", mono=True)
        label(ax, x + 1.8, 0.85, "다음 난수 7f3a", fs=10.5, color=RED, bold=True)
        arrow(ax, (6.5, 3.3), (x + 1.8, 2.2), lw=1.5, ms=12)


if __name__ == "__main__":
    make(load, "k8s16-load.svg", 12.6, 4.0)
    make(warmup, "k8s16-warmup.svg", 14.0, 6.3)
    make(cds, "k8s16-cds.svg", 12.8, 7.7)
    make(crac, "k8s16-crac.svg", 13.0, 3.8)
    make(seed, "k8s16-seed.svg", 13.6, 5.9)

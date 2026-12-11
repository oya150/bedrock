"""쿠버네티스 24편 그림 만들기. 실행: python lab/fig_k8s24.py  → docs/kubernetes/img/24/*.svg

예시는 이 편 안에서만 쓴다. 이미지 web:1.0, ConfigMap web-config(DB_HOST, app.conf),
시험용 클러스터는 DB_HOST=db-test, 운영 클러스터는 DB_HOST=db. app.conf 의 page_size 를 20 → 50 으로 바꾼다.
파드 템플릿 지문은 8편을 이어 5f8b → a31e (갈래 약속 파일).
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 이 편에서 "무엇이 가는 길"(이미지가 클러스터로, 되돌리기가 파드로) 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, NOTE, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("24", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, x0, x1, y0, y1):
    fig, ax = canvas(0.6 * (x1 - x0), 0.6 * (y1 - y0), x1, y1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def code(ax, x, y, s, hot=False, dim=False, fs=10):
    ax.text(x, y, s, fontsize=fs, family=MONO, ha="left", va="center",
            color=RED if hot else (GREY if dim else "#222"), fontweight="bold" if hot else "normal")


def cmap(ax, x, y, name, lines, hot=(), w=3.4, dim=False):
    """ConfigMap 문서 상자. lines 는 고정폭 글씨(앞 빈칸 없이), hot 은 빨갛게 칠할 줄 번호."""
    h = 0.55 + 0.45 * len(lines)
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=GREY if dim else INK, lw=1.4))
    label(ax, x + 0.12, y + h + 0.22, name, fs=10, ha="left", family=MONO, color=GREY if dim else INK)
    for k, s in enumerate(lines):
        ty = y + h - 0.42 - k * 0.45
        if k in hot:
            ax.add_patch(Rectangle((x + 0.06, ty - 0.19), w - 0.12, 0.38, fc=PINK, ec=RED, lw=1.3))
        code(ax, x + 0.18, ty, s, hot=k in hot, dim=dim)
    return h


# ── 그림 1: 이미지 하나, 클러스터마다 다른 ConfigMap ──────────────────────
def envs(ax):
    box(ax, 4.3, 4.3, 2.6, 0.8, fc=NOTE)
    label(ax, 5.6, 4.7, "web:1.0", fs=12, bold=True, family=MONO)
    for x, title, host in ((0.2, "시험용 클러스터", "db-test"), (6.4, "운영 클러스터", "db")):
        box(ax, x, 0.2, 4.6, 3.0, fc=PAPER)
        label(ax, x + 2.3, 2.85, title, fs=11, bold=True)
        cmap(ax, x + 0.6, 0.6, "web-config", [f"DB_HOST: {host}", "app.conf: ..."], hot=(0,))
    arrow(ax, (5.0, 4.2), (2.6, 3.35), color=INK, lw=1.6, ms=14)
    arrow(ax, (6.2, 4.2), (8.6, 3.35), color=INK, lw=1.6, ms=14)


# ── 그림 2: 파일은 파드마다 다른 때에 바뀌고 프로그램은 옛 값을 쓰기도 한다 ──
def update(ax):
    x0, x1 = 1.6, 10.6
    t0 = 2.2  # ConfigMap 을 고친 때
    switch = [4.2, 7.6, 5.6]
    for k, sw in enumerate(switch):
        y = 2.6 - k * 1.0
        label(ax, x0 - 0.2, y + 0.3, f"web-{k + 1}", fs=10.5, family=MONO, ha="right", bold=True)
        ax.add_patch(Rectangle((x0, y), sw - x0, 0.6, fc=NOTE, ec=INK, lw=1.2))
        label(ax, (x0 + sw) / 2, y + 0.3, "20", fs=10.5, family=MONO)
        ax.add_patch(Rectangle((sw, y), x1 - sw, 0.6, fc=PINK, ec=RED, lw=1.4))
        label(ax, (sw + x1) / 2, y + 0.3, "50", fs=10.5, family=MONO, color=RED, bold=True)
    ax.plot([t0, t0], [0.35, 3.5], color=INK, lw=1.6, ls="--")
    label(ax, t0, 3.75, "ConfigMap 고침", fs=10, color=INK)
    ax.add_patch(Rectangle((switch[0] - 0.05, 0.42), switch[1] - switch[0] + 0.1, 2.96, fill=False, ec=RED, lw=1.6, ls=":"))
    label(ax, (switch[0] + switch[1]) / 2, 0.15, "20과 50이 섞임", fs=10.5, color=RED, bold=True)
    label(ax, x1, 0.15, "시간", fs=9.5, color=INK, ha="right")


# ── 그림 3: 틀에 적힌 이름이 바뀌어 지문이 바뀐다 ─────────────────────────
def rename(ax):
    cmap(ax, 0.2, 2.6, "web-config-1", ["page_size = 20"], w=3.2, dim=True)
    cmap(ax, 4.0, 2.6, "web-config-2", ["page_size = 50"], hot=(0,), w=3.2)
    # 파드 템플릿
    ax.add_patch(Rectangle((0.2, 0.2), 7.0, 1.7, fc=PAPER, ec=INK, lw=1.4))
    label(ax, 0.32, 2.12, "파드 템플릿", fs=10, ha="left", color=INK)
    code(ax, 0.45, 1.5, "configMap:")
    code(ax, 0.85, 0.95, "name: web-config-1", dim=True)
    code(ax, 4.2, 0.95, "→", fs=11)
    code(ax, 4.65, 0.95, "web-config-2", hot=True)
    # 지문
    label(ax, 8.7, 1.65, "지문", fs=10.5, color=INK)
    label(ax, 8.0, 1.05, "5f8b", fs=12, family=MONO, color=GREY)
    label(ax, 8.7, 1.05, "→", fs=12, color=INK)
    label(ax, 9.4, 1.05, "a31e", fs=12, family=MONO, color=RED, bold=True)
    label(ax, 8.7, 0.45, "롤링 업데이트", fs=10, color=INK)


# ── 그림 4: 덮어쓰면 되돌려도 새 값, 새 이름이면 옛 값으로 돌아간다 ─────────
def undo(ax):
    def panel(x, title, maps, back, ok):
        mid = x + 2.9
        label(ax, mid, 4.35, title, fs=11, bold=True)
        n = len(maps)
        for k, (name, val, hot) in enumerate(maps):
            cmap(ax, mid - n * 1.45 + k * 2.9 + 0.05, 2.7, name, [val], hot=(0,) if hot else (), w=2.8)
        arrow(ax, (mid, 2.45), (mid, 1.55), color=INK, lw=1.6, ms=13)
        label(ax, mid + 0.15, 2.0, "rollout undo", fs=9.5, family=MONO, color=INK, ha="left")
        box(ax, mid - 1.5, 0.5, 3.0, 0.9, fc=PINK, ec=RED, lw=2.0)
        label(ax, mid, 0.95, back, fs=10.5, family=MONO, color=RED, bold=True)
        label(ax, mid + 1.9, 0.95, "✓" if ok else "✗", fs=16, color=RED, bold=True)

    panel(0.0, "같은 이름 덮어쓰기", [("web-config", "page_size = 50", False)], "page_size = 50", False)
    ax.plot([6.1, 6.1], [0.2, 4.6], color=GREY, lw=1.2, ls="--")
    panel(6.4, "새 이름으로 만들기", [("web-config-1", "page_size = 20", True), ("web-config-2", "page_size = 50", False)],
          "page_size = 20", True)


if __name__ == "__main__":
    make(envs, "k8s24-envs.svg", 0.0, 11.2, 0.0, 5.3)
    make(update, "k8s24-update.svg", 0.0, 10.9, -0.1, 4.0)
    make(rename, "k8s24-rename.svg", 0.0, 10.2, 0.0, 3.9)
    make(undo, "k8s24-undo.svg", -0.1, 12.4, 0.2, 4.6)

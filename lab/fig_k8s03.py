"""쿠버네티스 3편 그림 만들기. 실행: python lab/fig_k8s03.py  → docs/kubernetes/img/03/*.svg

예시는 이 편 안에서만 쓴다. 데이터베이스 파드 db(사용자 번호 999, 이미지 안 이름 app)와
붙인 디스크 /data, 노드 A의 설정 폴더 /etc.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 "프로세스가 파일에 손대러 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("03", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def fam(s):
    """한글이 든 글씨는 본문 글꼴, 아니면 고정폭."""
    return None if any("\uac00" <= c <= "\ud7a3" for c in s) else MONO


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def table(ax, x, ytop, rows, title, w=3.4, hot=(), missing=None):
    """두 칸 표(번호, 이름). missing=없는 줄을 점선으로 그릴 번호."""
    label(ax, x + w / 2, ytop + 0.35, title, fs=10.5, family=MONO, bold=True)
    for k, (n, s) in enumerate(rows):
        y = ytop - (k + 1) * 0.6
        on = k in hot
        for xx, ww, v in ((x, 1.2, n), (x + 1.2, w - 1.2, s)):
            ax.add_patch(Rectangle((xx, y), ww, 0.6, fc=PINK if on else "white", ec=RED if on else INK,
                                   lw=1.8 if on else 1.1))
            label(ax, xx + ww / 2, y + 0.3, v, fs=10.5, family=fam(v), color=RED if on else "#222")
    if missing:
        y = ytop - (len(rows) + 1) * 0.6
        ax.add_patch(Rectangle((x, y), w, 0.6, fc="white", ec=GREY, lw=1.1, ls="--"))
        label(ax, x + w / 2, y + 0.3, f"{missing} 없음", fs=10, color=GREY)


def tag(ax, x, y, lines, hot=True, w=2.6):
    """파일 번호표."""
    h = 0.5 * len(lines) + 0.2
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.8 if hot else 1.2))
    for k, s in enumerate(lines):
        label(ax, x + w / 2, y + h - 0.35 - k * 0.5, s, fs=10.5, family=fam(s), color=RED if hot else "#222")


# ── 그림 1: 파일에 적힌 건 999, 이름은 표마다 다르다 ─────────────────────────
def names(ax):
    box(ax, 4.6, 2.3, 3.0, 2.0, fc=PAPER)
    label(ax, 6.1, 3.95, "db.lock", fs=11.5, family=MONO, bold=True)
    tag(ax, 4.8, 2.5, ["주인 999", "그룹 999"])
    label(ax, 1.9, 4.75, "컨테이너 안", fs=11.5, bold=True)
    table(ax, 0.2, 4.1, [("0", "root"), ("999", "app")], "/etc/passwd", hot=(1,))
    label(ax, 10.3, 4.75, "노드", fs=11.5, bold=True)
    table(ax, 8.6, 4.1, [("0", "root"), ("1000", "admin")], "/etc/passwd", missing="999")
    label(ax, 1.9, 1.1, "보이는 이름", fs=10, color=INK)
    label(ax, 1.9, 0.55, "app", fs=12.5, family=MONO, color=RED, bold=True)
    label(ax, 10.3, 1.1, "보이는 이름", fs=10, color=INK)
    label(ax, 10.3, 0.55, "999", fs=12.5, family=MONO, bold=True)


# ── 그림 2: 컨테이너 안 root 0 = 노드 /etc 주인 0 ───────────────────────────
def root(ax):
    box(ax, 0.2, 0.2, 11.6, 5.0, fc=PAPER)
    label(ax, 0.5, 4.85, "노드 A", fs=11.5, ha="left", bold=True)
    ax.add_patch(Rectangle((0.6, 1.4), 4.2, 3.0, fc="white", ec=INK, lw=1.3, ls="--"))
    label(ax, 0.8, 4.1, "컨테이너", fs=10.5, ha="left", color=INK)
    box(ax, 1.1, 1.9, 3.2, 1.6, fc=PINK, ec=RED, lw=2.0)
    label(ax, 2.7, 3.1, "root", fs=12, family=MONO, color=RED, bold=True)
    label(ax, 2.7, 2.4, "번호 0", fs=11.5, color=RED)
    box(ax, 7.6, 1.9, 3.6, 2.4, fc="white")
    label(ax, 9.4, 3.85, "/etc", fs=12, family=MONO, bold=True)
    tag(ax, 8.1, 2.15, ["주인 0"], w=2.6)
    arrow(ax, (4.45, 2.7), (7.45, 2.7), color=RED, lw=2.2, ms=16)
    label(ax, 5.95, 3.15, "0 = 0", fs=12, family=MONO, color=RED, bold=True)
    label(ax, 5.95, 2.25, "고치기 됨", fs=10.5, color=RED)
    box(ax, 0.5, 0.45, 11.0, 0.6, fc=LIGHT)
    label(ax, 6.0, 0.75, "커널", fs=11)


# ── 그림 3: 그룹을 2000으로 맞추면 그룹 줄을 따른다 ──────────────────────────
def group(ax):
    def scene(x, title, grp, rows, hot_row, ok, gids):
        label(ax, x + 2.6, 5.75, title, fs=12, bold=True)
        label(ax, x + 1.2, 5.15, "/data", fs=10.5, family=MONO)
        label(ax, x + 3.3, 5.15, f"주인 0   그룹 {grp}", fs=10.5)
        for k, (who, perm) in enumerate(rows):
            y = 4.2 - k * 0.65
            on = k == hot_row
            for xx, ww, v in ((x + 0.6, 2.4, who), (x + 3.0, 1.4, perm)):
                ax.add_patch(Rectangle((xx, y), ww, 0.65, fc=PINK if on else "white", ec=RED if on else INK,
                                       lw=1.8 if on else 1.1))
                label(ax, xx + ww / 2, y + 0.33, v, fs=10.5, family=fam(v), color=RED if on else "#222")
        box(ax, x + 0.9, 0.7, 3.2, 1.1, fc="white")
        label(ax, x + 2.5, 1.45, "db  999", fs=10.5, family=MONO, bold=True)
        label(ax, x + 2.5, 1.0, f"그룹 {gids}", fs=10)
        label(ax, x + 2.6, 0.2, ok, fs=11.5, color=RED, bold=True)

    scene(0.2, "전", "0", [("주인", "rwx"), ("그룹 0", "r-x"), ("나머지", "r-x")], 2, "✕ 쓰기 안 됨", "999")
    ax.plot([5.9, 5.9], [0.0, 6.0], color=GREY, lw=1.2, ls="--")
    scene(6.4, "후", "2000", [("주인", "rwx"), ("그룹 2000", "rwx"), ("나머지", "r-x")], 1, "쓰기 됨", "999, 2000")


if __name__ == "__main__":
    make(names, "k8s03-names.svg", 12.2, 5.1, y0=0.2)
    make(root, "k8s03-root.svg", 12.0, 5.4)
    make(group, "k8s03-group.svg", 11.8, 6.1, y0=-0.15)

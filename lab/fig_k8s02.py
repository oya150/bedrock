"""쿠버네티스 2편 그림 만들기. 실행: python lab/fig_k8s02.py  → docs/kubernetes/img/02/*.svg

예시는 이 편 안에서만 쓴다. 파이썬 웹 서버 이미지 api(바탕, flask, 코드 세 층)와
같은 바탕에 코드만 다른 worker, 같은 api 이미지로 띄운 컨테이너 api-1·api-2.
그림 안 글씨는 낱말과 숫자만 둔다. 강조색은 빨강 하나.
화살표는 "파일이 옮겨 가거나 보이는 쪽으로 가는 길" 하나로만 쓴다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, PAPER, PINK, RED, arrow, box, canvas, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("02", "kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def make(draw, name, w, h, y0=0.0):
    fig, ax = canvas(0.6 * w, 0.6 * (h - y0), w, h)
    ax.set_ylim(y0, h)
    ax.add_patch(Rectangle((0, y0), w, h - y0, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def chip(ax, x, y, w, s, hot=False, dim=False, h=0.55, fs=10):
    """파일 하나를 작은 칸으로."""
    ax.add_patch(Rectangle((x, y), w, h, fc=PINK if hot else ("white" if not dim else LIGHT),
                           ec=RED if hot else (GREY if dim else INK), lw=1.8 if hot else 1.1))
    label(ax, x + w / 2, y + h / 2, s, fs=fs, family=MONO, color=RED if hot else (GREY if dim else "#222"))


def layer(ax, x, y, w, name, files, hot=False, fw=2.1):
    box(ax, x, y, w, 0.95, fc=PINK if hot else PAPER, ec=RED if hot else INK, lw=2.0 if hot else 1.4)
    label(ax, x + 0.15, y + 0.475, name, fs=10.5, ha="left", bold=True, color=RED if hot else "#222")
    for k, f in enumerate(files):
        chip(ax, x + 1.7 + k * (fw + 0.15), y + 0.2, fw, f)


# ── 그림 1: 층마다 바뀐 파일만, 겹쳐 보면 넷 ─────────────────────────────────
def layers(ax):
    layer(ax, 0.2, 0.3, 7.6, "바탕 층", ["/bin/sh", "/etc/app.conf"], fw=2.8)
    layer(ax, 0.2, 1.55, 7.6, "flask 층", ["flask"], fw=2.8)
    layer(ax, 0.2, 2.8, 7.6, "코드 층", ["/app/app.py"], fw=2.8)
    label(ax, 4.0, 4.2, "이미지 api", fs=12, bold=True)
    arrow(ax, (8.05, 1.9), (9.55, 1.9), color=RED, lw=2.2, ms=16)
    box(ax, 9.8, 0.3, 3.8, 3.45, fc=PINK, ec=RED, lw=2.0)
    label(ax, 11.7, 3.3, "컨테이너 안에서", fs=11, bold=True, color=RED)
    label(ax, 11.7, 2.9, "보이는 것", fs=11, bold=True, color=RED)
    for k, f in enumerate(["/app/app.py", "flask", "/etc/app.conf", "/bin/sh"]):
        chip(ax, 10.25, 2.2 - k * 0.6, 2.9, f, h=0.5)


# ── 그림 2: 이미지 둘, 디스크에는 층 넷 ─────────────────────────────────────
def share(ax):
    box(ax, 4.2, 0.2, 4.6, 5.0, fc=PAPER)
    label(ax, 6.5, 4.8, "이 컴퓨터의 디스크", fs=11.5, bold=True)
    rows = [("a3f", "바탕"), ("7c2", "flask"), ("e91", "api 코드"), ("4b8", "worker 코드")]
    ys = {}
    for k, (d, s) in enumerate(rows):
        y = 3.7 - k * 1.0
        hot = d == "4b8"
        box(ax, 4.6, y, 3.8, 0.7, fc=PINK if hot else "white", ec=RED if hot else INK, lw=2.0 if hot else 1.3)
        label(ax, 4.9, y + 0.35, d, fs=11, ha="left", family=MONO, color=RED if hot else "#222", bold=hot)
        label(ax, 5.9, y + 0.35, s, fs=10.5, ha="left", color=RED if hot else "#222")
        ys[d] = y + 0.35
    box(ax, 0.3, 2.2, 2.4, 1.0, fc="white")
    label(ax, 1.5, 2.7, "api", fs=12, family=MONO, bold=True)
    box(ax, 10.3, 2.2, 2.4, 1.0, fc="white")
    label(ax, 11.5, 2.7, "worker", fs=12, family=MONO, bold=True)
    for d in ("a3f", "7c2", "e91"):
        ax.plot([2.8, 4.55], [2.7, ys[d]], color=INK, lw=1.3)
    for d in ("a3f", "7c2", "4b8"):
        hot = d == "4b8"
        ax.plot([10.2, 8.45], [2.7, ys[d]], color=RED if hot else INK, lw=2.0 if hot else 1.3)
    label(ax, 6.5, -0.25, "이미지 둘, 층 넷", fs=11.5, color=RED, bold=True)


# ── 그림 3: 고친 파일은 api-1 쓰기 층에만 ──────────────────────────────────
def cow(ax):
    # 이미지 층 (아래부터)
    for k, (name, files) in enumerate([("바탕 층", ["/bin/sh", "/etc/app.conf"]), ("flask 층", ["flask"]),
                                       ("코드 층", ["/app/app.py"])]):
        layer(ax, 0.2, 0.3 + k * 1.15, 7.4, name, files, fw=2.5)
    ax.plot([7.9, 7.9], [0.3, 3.55], color=INK, lw=1.2)
    label(ax, 8.1, 2.15, "이미지 층", fs=10.5, ha="left", color=INK)
    label(ax, 8.1, 1.7, "읽기만", fs=10.5, ha="left", color=INK)
    # 쓰기 층 둘
    box(ax, 0.2, 4.2, 3.6, 0.95, fc="white", ec=RED, lw=2.0)
    label(ax, 0.35, 4.67, "api-1", fs=10.5, ha="left", bold=True, color=RED, family=MONO)
    chip(ax, 1.4, 4.4, 2.25, "app.conf*", hot=True)
    box(ax, 4.2, 4.2, 3.4, 0.95, fc="white", ec=INK, lw=1.4)
    label(ax, 4.35, 4.67, "api-2", fs=10.5, ha="left", bold=True, family=MONO)
    label(ax, 6.4, 4.67, "(비어 있음)", fs=9.5, color=INK)
    label(ax, 8.1, 4.67, "쓰기 층", fs=10.5, ha="left", color=INK)
    label(ax, 2.0, 5.55, "debug=true", fs=10.5, color=RED, family=MONO, bold=True)
    label(ax, 5.9, 5.55, "debug=false", fs=10.5, color=INK, family=MONO)
    # 바탕 층 app.conf → api-1 쓰기 층
    ax.add_patch(Rectangle((1.9 + 2.5 + 0.15, 0.5), 2.5, 0.55, fill=False, ec=RED, lw=2.0))
    arrow(ax, (5.8, 1.1), (3.0, 4.35), color=RED, lw=2.0, rad=0.35, ms=15)
    label(ax, 5.2, 3.95, "복사", fs=10.5, color=RED, bold=True)


if __name__ == "__main__":
    make(layers, "k8s02-layers.svg", 13.8, 4.6)
    make(share, "k8s02-share.svg", 13.0, 5.4, y0=-0.6)
    make(cow, "k8s02-cow.svg", 9.6, 6.0)

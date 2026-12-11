"""쿠버네티스 18편 그림 만들기. 실행: python lab/fig_k8s18.py  → docs/kubernetes/img/18/*.svg

예시는 이 편 안에서만 쓰는 파드 web과 그 서비스 계정 web, 같은 곳의 Secret 셋
(db-pass, admin-pass, mail-token, 값은 지어낸 것의 base64). 데이터베이스 쪽은 MySQL 계정 repl,
앱 데이터베이스 app, 시스템 데이터베이스 mysql.
그림 안 글씨는 낱말과 숫자만 두고 지금 볼 곳만 빨강으로 칠한다.
화살표는 이 편에서 "요청이나 권한이 닿는 길" 하나로만 쓴다.
"""
import base64
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cylinder, label, outdir, save  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("18", topic="kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]


def b64(v):
    return base64.b64encode(v.encode()).decode()


SECRETS = [("db-pass", b64("s3cret-example")), ("admin-pass", b64("admin-example")),
           ("mail-token", b64("mail-token-example")[:12] + "…")]
assert SECRETS[0][1] == "czNjcmV0LWV4YW1wbGU=" and SECRETS[1][1] == "YWRtaW4tZXhhbXBsZQ=="


def make(draw, name, w, h):
    fig, ax = canvas(0.6 * w, 0.6 * h, w, h)
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, ec="none"))
    draw(ax)
    save(fig, OUT, name)


def chip(ax, x, y, w, h, s, hot=False, dim=False, fs=10, mono=False, bold=None):
    box(ax, x, y, w, h, fc=PINK if hot else (LIGHT if dim else NOTE), ec=RED if hot else (GREY if dim else INK),
        lw=1.8 if hot else 1.2)
    kw = {"family": MONO} if mono else {}
    label(ax, x + w / 2, y + h / 2, s, fs=fs, color=RED if hot else (GREY if dim else "#222"),
          bold=hot if bold is None else bold, **kw)


def card(ax, x, y, rows, hot=False, w=3.6):
    """요청 카드: rows=[(이름, 값)] 위에서 아래로."""
    h = 0.5 * len(rows) + 0.3
    box(ax, x, y, w, h, fc=PINK if hot else "white", ec=RED if hot else INK, lw=1.8 if hot else 1.4)
    for k, (a, b) in enumerate(rows):
        yy = y + h - 0.4 - k * 0.5
        label(ax, x + 0.2, yy, a, fs=10, ha="left", color=INK)
        label(ax, x + 1.25, yy, b, fs=10.5, ha="left", color=RED if hot else "#222", family=MONO)
    return h


def secret_box(ax, x, y, name, value, opened, w=3.3):
    """Secret 상자. opened=True면 빨강으로 값이 보이고 False면 흐리게 값 자리를 비운다."""
    box(ax, x, y, w, 1.2, fc=PINK if opened else LIGHT, ec=RED if opened else GREY, lw=1.8 if opened else 1.2)
    label(ax, x + w / 2, y + 0.85, name, fs=10.5, color=RED if opened else GREY, bold=opened, family=MONO)
    label(ax, x + w / 2, y + 0.38, value if opened else "……", fs=9 if opened else 10,
          color=RED if opened else GREY, family=MONO)


# ── 그림 1: 요청마다 허락 목록과 맞춰 본다 ─────────────────────────
def check(ax):
    box(ax, 5.4, 1.5, 2.6, 1.3, fc=PAPER, ec=INK, lw=1.8)
    label(ax, 6.7, 2.15, "API 서버", fs=11.5, bold=True)
    # Role 카드
    box(ax, 9.3, 1.45, 3.6, 1.4, fc=NOTE, ec=INK, lw=1.4)
    label(ax, 11.1, 2.5, "Role", fs=10.5, bold=True)
    label(ax, 11.1, 1.85, "get secrets db-pass", fs=9.5, family=MONO)
    ax.plot([8.05, 9.25], [2.15, 2.15], color=INK, lw=1.2, ls="--")
    # 위 요청: 통과
    rows = [("누가", "web"), ("무엇을", "get"), ("어디에", "db-pass")]
    card(ax, 0.2, 3.0, rows)
    arrow(ax, (3.9, 3.6), (5.35, 2.65), lw=1.6, ms=12)
    label(ax, 6.7, 3.25, "✓ 통과", fs=11, color=INK, bold=True)
    # 아래 요청: 거절
    rows = [("누가", "web"), ("무엇을", "get"), ("어디에", "admin-pass")]
    card(ax, 0.2, 0.1, rows, hot=True)
    arrow(ax, (3.9, 0.9), (5.35, 1.65), color=RED, lw=2.0, ms=13)
    label(ax, 4.9, 0.6, "✗ 거절", fs=11, color=RED, bold=True)


# ── 그림 2: get은 하나, list는 전부를 값까지 ─────────────────────────
def verbs(ax):
    label(ax, 0.2, 3.45, "get db-pass", fs=11.5, ha="left", bold=True, family=MONO)
    for k, (n, v) in enumerate(SECRETS):
        secret_box(ax, 3.4 + k * 3.55, 2.8, n, v, opened=(k == 0))
    label(ax, 0.2, 1.05, "list", fs=11.5, ha="left", bold=True, color=RED, family=MONO)
    for k, (n, v) in enumerate(SECRETS):
        secret_box(ax, 3.4 + k * 3.55, 0.4, n, v, opened=True)


# ── 그림 3: 좁히기 전과 뒤 ──────────────────────────────────────────
def narrow(ax):
    def column(x, title, opened):
        chip(ax, x, 4.6, 4.6, 0.75, title, fs=10.5, mono=True, bold=True)
        for k, (n, v) in enumerate(SECRETS):
            y = 3.1 - k * 1.45
            secret_box(ax, x + 0.65, y, n, v, opened=opened[k])
            if not opened[k]:
                label(ax, x + 4.35, y + 0.6, "✗", fs=14, color=INK, bold=True)

    label(ax, 2.5, 5.75, "처음 준 권한", fs=10.5, color=INK)
    column(0.2, "list secrets", [True, True, True])
    arrow(ax, (5.2, 2.6), (6.4, 2.6), lw=1.8, ms=14)
    label(ax, 9.0, 5.75, "새로 준 권한", fs=10.5, color=RED, bold=True)
    column(6.7, "get secrets db-pass", [True, False, False])


# ── 그림 4: *.* 와 app.* ────────────────────────────────────────────
def db_side(ax, x, grant, wide):
    chip(ax, x + 0.6, 5.0, 4.4, 0.8, f"repl: {grant}", hot=wide, fs=11, mono=True)
    cylinder(ax, x + 0.3, 2.45, 1.9, 1.2, "app")
    cylinder(ax, x + 3.3, 2.45, 1.9, 1.2, "mysql", fc=PINK if wide else LIGHT, ec=RED if wide else GREY,
             color=RED if wide else GREY)
    arrow(ax, (x + 2.2, 4.9), (x + 1.4, 4.2), color=RED if wide else INK, lw=1.8, ms=12)
    if wide:
        arrow(ax, (x + 3.4, 4.9), (x + 4.2, 4.2), color=RED, lw=1.8, ms=12)
        # 계정 표
        ax.add_patch(Rectangle((x + 2.85, 0.45), 2.8, 1.35, fc="white", ec=RED, lw=1.6))
        label(ax, x + 3.55, 1.5, "user", fs=9.5, color=RED, family=MONO)
        label(ax, x + 4.85, 1.5, "해시", fs=9.5, color=RED)
        ax.plot([x + 2.85, x + 5.65], [1.25, 1.25], color=RED, lw=1.0)
        label(ax, x + 3.55, 0.85, "app", fs=9.5, color=RED, family=MONO)
        label(ax, x + 4.85, 0.85, "*9F2C…", fs=9.5, color=RED, family=MONO, bold=True)
    else:
        label(ax, x + 5.55, 3.1, "✗", fs=16, color=INK, bold=True)


def db(ax):
    db_side(ax, 0.2, "*.*", wide=True)
    ax.plot([6.45, 6.45], [0.2, 5.8], color=GREY, lw=1.0, ls="--")
    db_side(ax, 6.8, "app.*", wide=False)


if __name__ == "__main__":
    make(check, "k8s18-check.svg", 13.1, 4.9)
    make(verbs, "k8s18-verbs.svg", 14.2, 4.1)
    make(narrow, "k8s18-narrow.svg", 11.6, 6.1)
    make(db, "k8s18-db.svg", 12.6, 6.0)

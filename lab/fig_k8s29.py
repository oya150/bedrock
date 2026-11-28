"""쿠버네티스 29편 그림 만들기. 실행: python lab/fig_k8s29.py  → docs/kubernetes/img/29/*.svg

그림마다 지금 볼 곳만 빨강으로 칠한다. 그림 안 글씨는 낱말과 숫자만 둔다.
예시는 빵집 주문 앱의 Deployment order 와 etcd 세 대를 끝까지 쓴다.
번호(41, 42, 43)는 본문 예시에서 정한 것이다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, box, canvas, cell,  # noqa: E402
                    cylinder, label, outdir, save)
from matplotlib.patches import Circle, Rectangle  # noqa: E402

OUT = outdir("29", "kubernetes")
MONO = ["Menlo", "Apple SD Gothic Neo", "monospace"]


def terminal(ax, x, y, w, h, lines):
    """터미널 창. lines=[(글, 상태)] 상태는 ""·"hot"·"cmd"."""
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=1.5))
    ax.add_patch(Rectangle((x, y + h - 0.42), w, 0.42, fc=LIGHT, ec=INK, lw=1.2))
    for k, c in enumerate(("#e4572e", "#f6c445", "#8fb58f")):
        ax.add_patch(Circle((x + 0.25 + k * 0.25, y + h - 0.21), 0.07, fc=c, ec="none"))
    label(ax, x + w / 2, y + h - 0.21, "터미널", fs=10, color=INK)
    ty = y + h - 0.8
    for s, st in lines:
        if st == "hot":
            ax.add_patch(Rectangle((x + 0.12, ty - 0.22), w - 0.24, 0.44, fc=PINK, ec=RED, lw=1.4))
        ax.text(x + 0.25, ty, s, fontsize=11, family=MONO, ha="left", va="center",
                color=RED if st == "hot" else "#222", fontweight="bold" if st in ("hot", "cmd") else "normal")
        ty -= 0.55


def tag(ax, x, y, w, h, s, hot=False, dim=False, fs=11, bold=True, fc=None):
    """둥근 상자 + 가운데 글씨."""
    box(ax, x, y, w, h, fc=fc or (PINK if hot else (LIGHT if dim else NOTE)),
        ec=RED if hot else (GREY if dim else INK), lw=2.0 if hot else 1.5)
    label(ax, x + w / 2, y + h / 2, s, fs=fs, bold=bold, color=RED if hot else (GREY if dim else "#222"))


# ── 1절: API 서버가 멈춘 날 ────────────────────────────────────────
def opening():
    fig, ax = canvas(7.2, 3.3, 12, 5.5)
    terminal(ax, 0.3, 1.2, 6.8, 3.2, [("$ kubectl get pods", "cmd"), ("connection refused", "hot")])
    # 휴대폰
    box(ax, 8.3, 0.2, 3.2, 5.0, fc="white", ec=INK, lw=1.8)
    ax.add_patch(Rectangle((8.55, 0.75), 2.7, 4.0, fc=PAPER, ec=GREY, lw=1.0))
    label(ax, 9.9, 4.4, "빵집 주문", fs=11, bold=True)
    label(ax, 9.9, 3.6, "크루아상 2", fs=11)
    label(ax, 9.9, 3.0, "식빵 1", fs=11)
    cell(ax, 8.85, 1.4, 2.1, 0.75, "주문 완료", hot=True, fs=12)
    save(fig, OUT, "k8s29-open.svg")


# ── 1절: 모든 선이 API 서버로 ──────────────────────────────────────
def hub():
    fig, ax = canvas(7.2, 4.4, 12, 7.3)
    ax.add_patch(Rectangle((2.55, 0.25), 6.4, 6.75, fill=False, ec=INK, lw=1.3, ls="--"))
    label(ax, 2.75, 6.7, "컨트롤 플레인", fs=10.5, ha="left", color=INK)
    api = (4.45, 3.0, 2.6, 1.0)
    tag(ax, *api, "API 서버", fs=12.5, fc=PAPER)
    cx, cy = api[0] + api[2] / 2, api[1] + api[3] / 2
    parts = [((0.2, 3.1, 1.9, 0.8), "kubectl", (2.1, 3.5)),
             ((2.85, 5.1, 2.3, 0.8), "스케줄러", (4.0, 5.1)),
             ((6.4, 5.1, 2.3, 0.8), "컨트롤러", (7.55, 5.1)),
             ((9.6, 4.3, 2.2, 1.0), "노드 A\nkubelet", (9.6, 4.8)),
             ((9.6, 1.9, 2.2, 1.0), "노드 B\nkubelet", (9.6, 2.4))]
    for (x, y, w, h), s, end in parts:
        tag(ax, x, y, w, h, s, fs=11, bold=False)
        ax.plot([end[0], cx], [end[1], cy], color=GREY, lw=2.2, zorder=0)
    ax.plot([cx, cx], [api[1], 1.75], color=RED, lw=4, zorder=0)
    cylinder(ax, cx - 0.9, 0.75, 1.8, 0.9, "", fc=PINK, ec=RED)
    label(ax, cx, 1.15, "etcd", fs=12.5, color=RED, bold=True)
    save(fig, OUT, "k8s29-hub.svg")


# ── 2절: 세 칸을 지나 etcd 로 ─────────────────────────────────────
def path():
    fig, ax = canvas(7.6, 3.6, 15, 6.9)
    cols = [("① 누구?", "인증"), ("② 해도 되나?", "권한"), ("③ 규칙에 맞나?", "승인 제어")]
    X0, W, G = 3.0, 2.4, 0.5
    for k, (q, nm) in enumerate(cols):
        x = X0 + k * (W + G)
        ax.add_patch(Rectangle((x, 0.3), W, 5.5, fc=PAPER, ec=INK, lw=1.3))
        label(ax, x + W / 2, 6.25, q, fs=11, bold=True)
        label(ax, x + W / 2, 5.45, nm, fs=10.5, color=INK)
    rows = [(4.0, "order.yaml\nreplicas: 3", False), (1.5, "파드\nprivileged: true", True)]
    for y, s, bad in rows:
        tag(ax, 0.2, y - 0.6, 2.4, 1.2, s, hot=bad, fs=10, bold=False)
        for k in range(3):
            x = X0 + k * (W + G)
            prev = 2.65 if k == 0 else X0 + (k - 1) * (W + G) + W
            arrow(ax, (prev, y), (x + 0.2, y), color=RED if bad else INK, ms=13, lw=1.6)
            if bad and k == 2:
                label(ax, x + W / 2, y + 0.25, "✗", fs=20, color=RED, bold=True)
                label(ax, x + W / 2, y - 0.5, "거절", fs=11.5, color=RED, bold=True)
            else:
                label(ax, x + W / 2, y, "✓", fs=16, color=INK, bold=True)
    # 위 줄은 etcd 까지
    xe = X0 + 2 * (W + G) + W
    arrow(ax, (xe, 4.0), (11.75, 4.0), color=RED, ms=14, lw=2)
    cylinder(ax, 11.9, 3.35, 2.6, 1.0, "", fc=PINK, ec=RED)
    label(ax, 13.2, 3.85, "etcd에 적기", fs=11.5, color=RED, bold=True)
    save(fig, OUT, "k8s29-path.svg")


# ── 3절: etcd 표 ─────────────────────────────────────────────────
def table(ax, x0, ytop, widths, header, rows, hot=(), rh=0.62, fs=11):
    xs = [x0]
    for w in widths:
        xs.append(xs[-1] + w)
    for k, h in enumerate(header):
        cell(ax, xs[k], ytop, widths[k], rh, h, fs=fs, fc=LIGHT)
    for r, row in enumerate(rows):
        y = ytop - (r + 1) * rh
        for k, s in enumerate(row):
            cell(ax, xs[k], y, widths[k], rh, s, hot=r in hot, fs=fs)


def etcd_table():
    fig, ax = canvas(7.6, 2.6, 15, 4.3)
    rows = [("…/deployments/order", "replicas: 3 · image: order:1", "41"),
            ("…/pods/order-…x1z", "node: B", "38"),
            ("…/secrets/order-db", "잠근 값", "12"),
            ("…/nodes/B", "Ready", "40")]
    table(ax, 0.3, 3.4, [5.0, 6.6, 1.8], ["열쇠", "값", "번호"], rows, hot=(0,))
    ax.set_ylim(0.7, 4.3)
    save(fig, OUT, "k8s29-etcd.svg")


# ── 3절: 늦게 온 고침은 충돌 ─────────────────────────────────────
def conflict():
    fig, ax = canvas(7.6, 3.6, 15, 6.8)
    tag(ax, 0.2, 4.9, 2.2, 1.1, "사람 1\norder 41", fs=10.5, bold=False)
    tag(ax, 0.2, 0.7, 2.2, 1.1, "사람 2\norder 41", fs=10.5, bold=False)
    tag(ax, 3.0, 4.9, 3.0, 1.1, "replicas: 5\n(41 기준)", fs=10.5, bold=False, fc="white")
    tag(ax, 3.0, 0.7, 3.0, 1.1, "image: order:2\n(41 기준)", hot=True, fs=10.5, bold=False)
    arrow(ax, (2.45, 5.45), (2.95, 5.45), ms=11, lw=1.4)
    arrow(ax, (2.45, 1.25), (2.95, 1.25), color=RED, ms=11, lw=1.4)
    tag(ax, 7.2, 2.75, 2.4, 1.1, "API 서버", fs=12, fc=PAPER)
    arrow(ax, (6.05, 5.3), (7.6, 3.95), ms=13, lw=1.6)
    arrow(ax, (6.05, 1.4), (7.6, 2.65), color=RED, ms=13, lw=1.8)
    label(ax, 7.9, 5.25, "✓ 적힘 → 42", fs=11.5, ha="left", bold=True)
    label(ax, 7.9, 1.55, "✗ 충돌", fs=13, ha="left", color=RED, bold=True)
    arrow(ax, (9.7, 3.3), (11.0, 3.3), ms=13, lw=1.6)
    cylinder(ax, 11.2, 2.6, 3.4, 1.4, "etcd", fc=NOTE)
    label(ax, 12.9, 3.3, "order 42\nreplicas: 5", fs=11)
    save(fig, OUT, "k8s29-conflict.svg")


# ── 4절: 묻기와 지켜보기 ──────────────────────────────────────────
def watch():
    fig, ax = canvas(7.6, 3.6, 15, 6.8)

    def panel(x0, title, hot):
        ax.add_patch(Rectangle((x0, 0.2), 7.0, 6.4, fill=False, ec=RED if hot else INK, lw=2.0 if hot else 1.3))
        label(ax, x0 + 3.5, 6.2, title, fs=12.5, bold=True, color=RED if hot else "#222")
        tag(ax, x0 + 0.3, 4.75, 2.3, 0.85, "컨트롤러", fs=11)
        tag(ax, x0 + 4.4, 4.75, 2.3, 0.85, "API 서버", fs=11, fc=PAPER)
        for lx in (x0 + 1.45, x0 + 5.55):
            ax.plot([lx, lx], [4.65, 0.45], color=GREY, lw=1.2, ls="--")
        return x0 + 1.45, x0 + 5.55

    a, b = panel(0.2, "묻기", False)
    for k, ans in enumerate(["없음", "없음", "없음", "있음"]):
        y = 4.0 - k * 0.95
        arrow(ax, (a, y), (b, y), color=INK, ms=11, lw=1.3)
        label(ax, (a + b) / 2, y + 0.25, "바뀐 거?", fs=10)
        label(ax, b + 0.25, y, ans, fs=10.5, ha="left", color=INK)
    a, b = panel(7.8, "지켜보기", True)
    arrow(ax, (a, 4.0), (b, 4.0), color=INK, ms=11, lw=1.3)
    label(ax, (a + b) / 2, 4.27, "41 다음부터", fs=10.5)
    for y, s in ((2.4, "42 order 고침"), (1.2, "43 파드 생김")):
        arrow(ax, (b, y), (a, y), color=RED, ms=13, lw=2)
        label(ax, (a + b) / 2, y + 0.28, s, fs=10.5, color=RED, bold=True)
    save(fig, OUT, "k8s29-watch.svg")


# ── 5절: 과반 ────────────────────────────────────────────────────
def quorum():
    fig, ax = canvas(7.6, 2.8, 15, 5.2)
    cases = [((True, True, True), "3/3 적힘"), ((False, True, True), "2/3 과반 적힘"),
             ((False, False, True), "1/3 쓰기 멈춤")]
    for k, (alive, note) in enumerate(cases):
        x0 = 0.2 + k * 5.0
        bad = k == 2
        ax.add_patch(Rectangle((x0, 0.2), 4.6, 4.7, fill=False, ec=RED if bad else INK, lw=2.0 if bad else 1.3))
        for j, ok in enumerate(alive):
            x = x0 + 0.35 + j * 1.4
            cylinder(ax, x, 2.0, 1.1, 0.9, "", fc=NOTE if ok else LIGHT, ec=INK if ok else GREY)
            label(ax, x + 0.55, 2.45, "etcd", fs=9.5, color="#222" if ok else GREY)
            label(ax, x + 0.55, 3.75, "✓" if ok else "✗", fs=16, bold=True,
                  color=INK if ok else (RED if bad else GREY))
        label(ax, x0 + 2.3, 0.9, note, fs=12, bold=True, color=RED if bad else "#222")
    save(fig, OUT, "k8s29-quorum.svg")


def odd():
    fig, ax = canvas(6.4, 2.6, 12, 4.4)
    rows = [("1대", "1", "0"), ("3대", "2", "1"), ("4대", "3", "1"), ("5대", "3", "2")]
    table(ax, 0.6, 3.5, [3.0, 3.0, 4.2], ["대수", "과반", "죽어도 되는 대수"], rows, hot=(2,), rh=0.6)
    ax.set_ylim(0.9, 4.4)
    save(fig, OUT, "k8s29-odd.svg")


# ── 6절: 계속되는 것과 멈추는 것 ──────────────────────────────────
def down():
    fig, ax = canvas(7.6, 3.2, 15, 5.9)
    keep = ["떠 있는 컨테이너", "죽은 컨테이너 다시 켜기 (kubelet)", "Service로 가는 요청"]
    stop = ["kubectl", "새 파드 띄우기", "지운 파드 다시 채우기", "주소 목록 고치기"]
    for x0, title, items, hot in ((0.2, "계속돼요", keep, False), (7.8, "멈춰요", stop, True)):
        ax.add_patch(Rectangle((x0, 0.2), 7.0, 5.2, fill=False, ec=RED if hot else INK, lw=2.0 if hot else 1.3))
        label(ax, x0 + 3.5, 5.0, title, fs=13, bold=True, color=RED if hot else "#222")
        for k, s in enumerate(items):
            cell(ax, x0 + 0.4, 3.75 - k * 0.95, 6.2, 0.7, s, hot=hot, fs=11.5)
    save(fig, OUT, "k8s29-down.svg")


if __name__ == "__main__":
    opening()
    hub()
    path()
    etcd_table()
    conflict()
    watch()
    quorum()
    odd()
    down()

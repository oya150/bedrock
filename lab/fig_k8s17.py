"""쿠버네티스 17편 그림 만들기. 실행: python lab/fig_k8s17.py  → docs/kubernetes/img/17/*.svg

예시는 이 편 안에서만 쓰는 Secret db-pass. 비밀번호는 지어낸 값 s3cret-example,
base64로 czNjcmV0LWV4YW1wbGU= (파이썬 base64 모듈로 맞춤). 앞 세 글자 s3c → czNj.
그림 안 글씨는 낱말과 숫자만 두고 지금 볼 곳만 빨강으로 칠한다.
화살표는 이 편에서 "값이 옮겨 가는 길" 하나로만 쓴다.
"""
import base64
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "es"))
from figkit import (GREY, INK, LIGHT, NOTE, PAPER, PINK, RED, arrow, bits, box,  # noqa: E402
                    canvas, cylinder, label, letters, outdir, save)
from matplotlib.patches import Rectangle  # noqa: E402

OUT = outdir("17", topic="kubernetes")
MONO = ["Menlo", "Consolas", "DejaVu Sans Mono", "monospace"]
PW = "s3cret-example"
B64 = base64.b64encode(PW.encode()).decode()          # czNjcmV0LWV4YW1wbGU=
assert B64 == "czNjcmV0LWV4YW1wbGU="
TABLE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"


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


# ── 그림 1: s3c → 24자리 → 6자리씩 → 28 51 13 35 → c z N j ─────────
def b64(ax):
    word = "s3c"
    raw = "".join(f"{ord(ch):08b}" for ch in word)
    six = [raw[i:i + 6] for i in range(0, 24, 6)]
    nums = [int(g, 2) for g in six]
    outs = [TABLE[n] for n in nums]
    assert outs == list("czNj")
    W = 0.38  # 비트 한 자리 너비
    x0 = 1.6
    # 글자 줄
    for k, ch in enumerate(word):
        label(ax, x0 + (k * 8 + 4) * W, 8.0, ch, fs=14, bold=True, family=MONO)
    # 여덟 자리씩
    for k in range(3):
        bits(ax, x0 + k * 8 * W + k * 0.12, 6.9, raw[k * 8:(k + 1) * 8], w=W, h=0.5, fs=10)
    label(ax, x0 + 24 * W + 0.6, 7.15, "8자리씩", fs=10.5, ha="left", color=INK)
    # 여섯 자리씩
    for k in range(4):
        bits(ax, x0 + k * 6 * W + k * 0.12, 5.5, six[k], w=W, h=0.5, fs=10)
        cx = x0 + (k * 6 + 3) * W + k * 0.12
        label(ax, cx, 4.75, str(nums[k]), fs=12.5)
        arrow(ax, (cx, 4.45), (cx, 3.75), color=RED, lw=1.8, ms=12)
        chip(ax, cx - 0.35, 3.0, 0.7, 0.65, outs[k], hot=True, fs=13, mono=True)
    label(ax, x0 + 24 * W + 0.6, 5.75, "6자리씩", fs=10.5, ha="left", color=INK)
    label(ax, x0 + 24 * W + 0.6, 4.75, "번호", fs=10.5, ha="left", color=INK)
    label(ax, x0 + 24 * W + 0.6, 3.32, "표에서 찾은 글자", fs=10.5, ha="left", color=RED)
    # 작은 표
    rows = [("A … Z", "0 ~ 25"), ("a … z", "26 ~ 51"), ("0 … 9", "52 ~ 61"), ("+  /", "62, 63")]
    box(ax, 0.6, 0.2, 12.2, 2.0, fc=PAPER, ec=INK, lw=1.2, round_=False)
    label(ax, 0.9, 1.85, "base64 표", fs=10.5, ha="left", bold=True)
    for k, (a, b) in enumerate(rows):
        x = 0.9 + k * 3.0
        label(ax, x + 0.1, 0.85, a, fs=11, ha="left", family=MONO)
        label(ax, x + 1.35, 0.85, b, fs=10.5, ha="left", color=INK)


# ── 그림 2: 암호는 열쇠가 있어야 되돌리고 base64는 누구나 되돌린다 ──
def compare(ax):
    # 위 줄: 암호
    label(ax, 0.2, 4.55, "암호", fs=11.5, ha="left", bold=True)
    chip(ax, 0.3, 3.15, 2.4, 0.8, "바다 가자", fs=11.5)
    arrow(ax, (2.85, 3.55), (5.0, 3.55), lw=1.6, ms=12)
    label(ax, 3.92, 3.95, "열쇠 1", fs=10.5, color=INK)
    chip(ax, 5.15, 3.15, 2.4, 0.8, "사라 나차", fs=11.5)
    arrow(ax, (7.7, 3.55), (9.6, 3.55), color=GREY, lw=1.5, ms=12)
    label(ax, 8.65, 3.95, "열쇠 없으면", fs=10, color=GREY)
    label(ax, 10.3, 3.55, "✗", fs=18, color=INK, bold=True)
    # 아래 줄: base64
    label(ax, 0.2, 1.75, "base64", fs=11.5, ha="left", bold=True, color=RED)
    chip(ax, 0.3, 0.35, 2.4, 0.8, "s3c", fs=12, mono=True)
    arrow(ax, (2.85, 0.75), (5.0, 0.75), color=RED, lw=2.0, ms=13)
    label(ax, 3.92, 1.15, "열쇠 없음", fs=10.5, color=RED, bold=True)
    chip(ax, 5.15, 0.35, 2.4, 0.8, "czNj", hot=True, fs=12, mono=True)
    arrow(ax, (7.7, 0.75), (9.6, 0.75), color=RED, lw=2.0, ms=13)
    label(ax, 8.65, 1.15, "누구나 되돌림", fs=10, color=RED, bold=True)
    chip(ax, 9.75, 0.35, 2.0, 0.8, "s3c", hot=True, fs=12, mono=True)


# ── 그림 3: 기본 설정과 저장 시 암호화 ──────────────────────────────
def api_server(ax, x, y, hot=False):
    box(ax, x, y, 2.4, 1.1, fc=PAPER, ec=RED if hot else INK, lw=1.8)
    label(ax, x + 1.2, y + 0.55, "API 서버", fs=11.5, bold=True)


def key(ax, x, y, hot=True):
    chip(ax, x, y, 1.5, 0.6, "열쇠 key1", hot=hot, fs=10)


def store_row(ax, y, title, enc):
    label(ax, 0.2, y + 2.55, title, fs=11.5, ha="left", bold=True, color=RED if enc else "#222")
    api_server(ax, 0.3, y + 0.9)
    if enc:
        key(ax, 0.75, y + 0.1)
    arrow(ax, (2.85, y + 1.45), (4.2, y + 1.45), lw=1.6, ms=12)
    cylinder(ax, 4.35, y + 0.55, 3.4, 1.4, "", fc=NOTE)
    label(ax, 6.05, y + 2.45, "etcd", fs=11.5, bold=True)
    shown = "k8s:enc:…\n9f 3a c1 7e …" if enc else PW
    label(ax, 6.05, y + 1.2, shown, fs=10 if enc else 10.5, color=GREY if enc else RED, bold=not enc, family=MONO)
    arrow(ax, (7.9, y + 1.25), (8.75, y + 1.25), lw=1.6, ms=12)
    box(ax, 8.9, y + 0.45, 3.9, 1.5, fc="white", ec=INK if enc else RED, lw=1.8 if not enc else 1.4)
    label(ax, 10.85, y + 1.65, "백업 파일", fs=10.5, color=INK)
    label(ax, 10.85, y + 0.98, shown, fs=9.5 if enc else 10.5, color=GREY if enc else RED, bold=not enc, family=MONO)


def store(ax):
    store_row(ax, 3.5, "기본 설정", enc=False)
    ax.plot([0.2, 12.9], [3.35, 3.35], color=GREY, lw=1.0, ls="--")
    store_row(ax, 0.1, "저장 시 암호화", enc=True)


# ── 그림 4: 읽기 권한이 있으면 풀어서 내주고 없으면 거절 ────────────
def read(ax):
    # 가운데 API 서버와 위 etcd
    box(ax, 4.2, 0.3, 2.6, 4.2, fc=PAPER, ec=INK, lw=1.8)
    label(ax, 5.5, 3.95, "API 서버", fs=11.5, bold=True)
    key(ax, 4.75, 0.55)
    cylinder(ax, 4.1, 5.35, 2.8, 0.9, "", fc=NOTE)
    label(ax, 7.4, 5.8, "etcd", fs=11.5, bold=True, ha="left")
    label(ax, 5.5, 5.8, "k8s:enc:…", fs=10, color=GREY, family=MONO)
    arrow(ax, (5.5, 4.6), (5.5, 5.25), lw=1.4, ms=11, style="<|-|>")
    # 위 줄: 권한 있음
    chip(ax, 0.2, 2.75, 3.0, 0.8, "읽기 권한 있음", fs=10.5)
    arrow(ax, (3.3, 3.15), (4.15, 3.15), lw=1.6, ms=12)
    arrow(ax, (6.85, 3.15), (7.6, 3.15), color=RED, lw=2.0, ms=13)
    chip(ax, 7.7, 2.8, 3.6, 0.7, B64, hot=True, fs=9.5, mono=True)
    arrow(ax, (11.4, 3.15), (12.0, 3.15), color=RED, lw=2.0, ms=12)
    label(ax, 11.7, 3.75, "base64 -d", fs=9.5, color=RED, family=MONO)
    chip(ax, 12.1, 2.8, 2.6, 0.7, PW, hot=True, fs=10, mono=True)
    # 아래 줄: 권한 없음
    chip(ax, 0.2, 1.05, 3.0, 0.8, "읽기 권한 없음", fs=10.5)
    arrow(ax, (3.3, 1.45), (4.15, 1.45), lw=1.6, ms=12)
    arrow(ax, (6.85, 1.45), (7.6, 1.45), color=GREY, lw=1.5, ms=12)
    label(ax, 7.25, 1.85, "✗", fs=15, color=INK, bold=True)
    chip(ax, 7.7, 1.1, 2.6, 0.7, "Forbidden", dim=True, fs=10, mono=True)


if __name__ == "__main__":
    make(b64, "k8s17-b64.svg", 13.0, 8.6)
    make(compare, "k8s17-compare.svg", 12.0, 5.0)
    make(store, "k8s17-store.svg", 13.0, 6.6)
    make(read, "k8s17-read.svg", 14.9, 6.7)

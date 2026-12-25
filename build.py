#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026 AI 모델 연대기 — hn-insights 포맷(종이 테마 + 목차 + 인라인 SVG) 리포트 생성기.
data/*.json -> index.html (styles.css, theme.js 는 hn-insights-20261224 에서 공유)
"""
import json, html, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, "data")
gpt = json.load(open(os.path.join(D, "gpt.json"), encoding="utf-8"))
cla = json.load(open(os.path.join(D, "anthropic.json"), encoding="utf-8"))
cn = json.load(open(os.path.join(D, "cn.json"), encoding="utf-8"))
gpu = json.load(open(os.path.join(D, "gpu.json"), encoding="utf-8"))

# 색은 CSS 변수로만 (라이트/다크 동시 지원). 벤더 색 추가분은 페이지 <style> 에 선언.
V = {"gpt": "var(--accent)", "cla": "var(--accent-2)", "qwen": "var(--vq)", "ds": "var(--vd)", "gpu": "var(--vg)"}
INK, INK2, INK3, RULE, TRACK, CARD = "var(--ink)", "var(--ink-2)", "var(--ink-3)", "var(--rule)", "var(--track)", "var(--fig-bg)"


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def money(v):
    if v in (None, ""):
        return "—"
    if isinstance(v, (int, float)):
        return "$" + ("%g" % v)
    return e(v)


def short(s, n=110):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def date_kr(d):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(d or ""))
    return "%s.%s.%s" % m.groups() if m else e(d)


def parse_date(d):
    m = re.search(r"(\d{4})-(\d{2})(?:-(\d{2}))?", str(d or ""))
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 15))


def clean_theme(t):
    t = re.sub(r"\s*\((?:https?://)[^)]*\)", "", str(t))
    t = re.sub(r"https?://\S+", "", t)
    return re.sub(r"\s+", " ", t).strip()


# ───────────────────── 릴리스 분류 ─────────────────────
def gpt_kind(name):
    if "Cyber" in name:
        return "cyber"
    if any(k in name for k in ("Realtime", "Audio", "Transcribe", "Live", "Rosalind", "Ada", "Spark")):
        return "aux"
    return "main"


gpt_main = [r for r in gpt["releases"] if gpt_kind(r["name"]) == "main"]
gpt_aux = [r for r in gpt["releases"] if gpt_kind(r["name"]) != "main"]
cla_all = cla["releases"]
cla_opus = [r for r in cla_all if r["name"].startswith("Claude Opus")]
cla_fable = [r for r in cla_all if "Fable" in r["name"] or "Mythos" in r["name"]]
cla_small = [r for r in cla_all if r["name"].startswith("Claude Sonnet") or r["name"].startswith("Claude Haiku")]
qwen = cn["qwen"]
deepseek = cn["deepseek"]
other_zh = cn.get("other_zh", [])
themes_gpt = gpt.get("themes", [])
CLA_THEMES_KO = [
    "라인업 재편: Haiku → Sonnet → Opus → Fable(일반 공개) → Mythos(같은 가중치·완화된 안전장치, 사이버 검증 조직 전용) 5단계. ‘Fable’은 Opus의 변형이 아니라 Opus 위에 새로 생긴 최상위 티어다.",
    "릴리스 빈도: 2025년 큰 발표 2건에서 2026년 14개 모델·패밀리로 압축 — Opus 4.6(2/5) → Sonnet 4.6(2/17) → Mythos Preview(4/7) → Opus 4.7(4/16) → Opus 4.8(5/28) → Fable·Mythos 5(6/9) → Sonnet 5(6/30) → Opus 5(7/24) → Fable·Mythos 5.1(9/15) → Opus 5.5(9/22) → Sonnet 5.5(9/28) → Haiku 5.5(10/7) → Fable·Mythos 5.2(11/9) → Opus·Sonnet 5.6(12/21).",
    "가격 인하: Opus $5/$25 → $4/$20(Opus 5.5·5.6), Sonnet $3/$15 → $2/$10(Sonnet 5), Fable·Mythos $10/$50 → $8/$40, Haiku 5.5는 100K 이하 $0.10/$0.50로 Haiku 4.5 대비 약 90% 인하.",
    "컨텍스트 표준화: 2026년 전 모델이 1M 토큰 + 128K 출력(배치 API는 베타 헤더로 최대 300K). Opus 4.6이 첫 1M Opus, Sonnet 4.6이 첫 1M Sonnet.",
    "사고 방식은 모드가 아닌 다이얼로: adaptive thinking이 수동 extended thinking을 대체했고, effort 단계는 high/medium → xhigh(Opus 4.7) → max로 늘었으며 Haiku 5.5에도 effort 제어가 붙었다.",
    "에이전트 스캐폴딩이 실제 제품: agent teams(2월), compaction, /ultrareview·auto mode(4월), 수백 서브에이전트를 조율하는 dynamic workflows(5/28), Fable 5.2의 1,000+ 서브에이전트, Claude in Chrome GA(8/26), Claude Cowork·Claude Duet·Claude 3D Builds.",
    "벤치마크 기준점 이동: SWE-bench Verified가 80.8(Opus 4.6) → 88.6(Opus 4.8) → 95.0(Fable 5)까지 오른 뒤 12/21 시스템 카드에서 오염 문제로 은퇴. Terminal-Bench 2.0 → 2.1 → 4.0 → 4.1, FrontierCode·Terminal-Bench-Science·ARC-AGI-3·Remote Labor Index·RoboDojo 등이 새 기준으로 등장. Opus 5는 ARC-AGI-3 30.16%.",
    "안전 정책 공개화: Project Glasswing(4/7)으로 최강 사이버 모델을 게이트하고, Opus 4.7에 사이버 분류기·Cyber Verification Program을 도입. Enterprise Frontier Safeguards(9/1 발표, 11월 베타)는 제로데이터 보존과 안전 모니터링의 충돌을 다룬 답안.",
    "한 번의 공급 충격: 6/12 미국 수출통제 지시로 Fable 5·Mythos 5가 전 세계적으로 중단(Amazon이 신고한 탈옥 사례) → 6/30 복귀 발표, 7/1 Fable 5 재개.",
    "회사 규모: Series G $30B at $380B(2/12, run-rate $14B), Series H $65B at $965B(5/28, run-rate $47B 돌파), 10/26 S-1 제출, 11/18 IPO $83/주·나스닥 ANT 상장.",
    "구독 구조: Free / Pro / Max($100) / Ultra($200) / Team / Enterprise. Fable은 Max·Ultra 이상부터. 10/7 Max($100)·Ultra($200)·Team(최대 $500 풀) 대상 월간 API 크레딧 신설.",
    "논란·사건: 6월 수출통제와 Amazon 탈옥 보고, Fable 세이프가드 과잉 비판(8/7 바이오 폴백 약 85% 감소, 5.1 사이버 오탐 60% 감소), 7월 $1.5B 저작권 합의 승인, 12/21 ‘AI 자기개선에 속도 제한’ 파일럿·헌법 v2.",
]
themes_cn = cn.get("price_notes", [])
status_notes = cn.get("status_notes", [])
themes_gpu = gpu.get("trends", [])


# ───────────────────── SVG 헬퍼 ─────────────────────
def svg_open(vb, label):
    return ('<svg viewBox="0 0 %s" role="img" aria-label="%s" xmlns="http://www.w3.org/2000/svg" '
            'font-family="system-ui, sans-serif">' % (vb, e(label)))


def txt(x, y, s, size=12, fill=INK3, anchor="start", weight=None):
    w = ' font-weight="%s"' % weight if weight else ""
    return '<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (x, y, size, fill, anchor, w, e(s))


def swimlane_svg():
    """5 rows x 12 months, dots per release."""
    rows = []

    def add(vendor, items):
        out = []
        for d, name, kind in items:
            p = parse_date(d)
            if p and p[0] == 2026:
                out.append({"m": p[1], "d": p[2], "name": name, "kind": kind})
        rows.append((vendor, sorted(out, key=lambda x: (x["m"], x["d"]))))

    add("gpt", [(r["release_date"], r["name"], gpt_kind(r["name"])) for r in gpt["releases"]])
    add("cla", [(r["release_date"], r["name"], "gated" if "Mythos Preview" in r["name"] else "main") for r in cla_all])
    add("qwen", [(r.get("date"), r["name"], "main") for r in qwen])
    add("ds", [(r.get("date"), r["name"], "main") for r in deepseek])
    g = []
    for c in gpu["chips"]:
        p = parse_date(c.get("date"))
        if p and p[0] == 2026:
            g.append(("%04d-%02d-%02d" % p, c["name"], "main"))
    add("gpu", g)

    W, L, R, T = 1200, 138, 14, 34
    rowH = 58
    H = T + rowH * len(rows) + 18
    months = ["1월", "2월", "3월", "4월", "5월", "6월", "7월", "8월", "9월", "10월", "11월", "12월"]
    cw = (W - L - R) / 12.0
    labels = {"gpt": "OpenAI", "cla": "Anthropic", "qwen": "Qwen", "ds": "DeepSeek", "gpu": "GPU · 가속기"}
    o = [svg_open("%d %d" % (W, H), "2026년 모델·가속기 릴리스 타임라인 (벤더 5줄 x 12개월)")]
    for i, m in enumerate(months):
        cx = L + i * cw + cw / 2
        o.append(txt(cx, T - 12, m, 11, INK3, "middle"))
        if i:
            o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1"/>' % (L + i * cw, T - 6, L + i * cw, H - 10, RULE))
    o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>' % (L, T - 6, W - R, T - 6, RULE))
    for ri, (vendor, items) in enumerate(rows):
        y0 = T + ri * rowH
        cy = y0 + rowH / 2
        o.append('<circle cx="16" cy="%d" r="5" fill="%s"/>' % (cy, V[vendor]))
        o.append(txt(28, cy + 4, labels[vendor], 12.5, INK2, "start", "650"))
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1" opacity="0.55"/>' % (L, y0 + rowH, W - R, y0 + rowH, RULE))
        cells = {}
        for it in items:
            cells.setdefault(it["m"], []).append(it)
        for m, cell in cells.items():
            n = len(cell)
            for j, it in enumerate(cell):
                fx = min(0.96, max(0.04, (it["d"] - 1) / 30.0))
                x = L + (m - 1) * cw + fx * cw
                dy = (j - (n - 1) / 2.0) * 13
                fill = V[vendor]
                tip = e(it["name"] + " · 2026-%02d-%02d" % (m, it["d"]))
                if it["kind"] == "cyber":
                    tag = '<rect x="%.1f" y="%.1f" width="7" height="7" fill="%s"><title>%s</title></rect>' % (x - 3.5, cy + dy - 3.5, fill, tip)
                elif it["kind"] in ("aux", "gated"):
                    tag = '<circle cx="%.1f" cy="%.1f" r="3.4" fill="%s" stroke="%s" stroke-width="1.5"><title>%s</title></circle>' % (x, cy + dy, CARD, fill, tip)
                else:
                    tag = '<circle cx="%.1f" cy="%.1f" r="4" fill="%s"><title>%s</title></circle>' % (x, cy + dy, fill, tip)
                o.append(tag)
    o.append("</svg>")
    return "".join(o)


def bars_svg(items, title, unit="", pct=False, log=False, w=900, row_h=30, label_w=190, val_w=120, subtitle=None):
    """items: list of (label, value, color, sub) — value None skipped."""
    import math
    rows = [it for it in items if it[1] is not None]
    top = 48 if subtitle else 34
    H = top + row_h * len(rows) + 10
    maxv = max(r[1] for r in rows)
    plot_w = w - label_w - val_w
    o = [svg_open("%d %d" % (w, H), title)]
    o.append(txt(0, 16, title, 14, INK3))
    if subtitle:
        o.append(txt(0, 32, subtitle, 10.5, INK3))
    lo = 0.045
    for i, (label, val, color, *rest) in enumerate(rows):
        y = top + i * row_h
        sub = rest[0] if rest else ""
        o.append(txt(label_w - 10, y + row_h / 2 + 4, label, 12, INK, "end"))
        if pct:
            frac = val / 100.0
        elif log:
            frac = (math.log10(val) - math.log10(lo)) / (math.log10(maxv) - math.log10(lo))
        else:
            frac = val / maxv
        bw = max(2.0, frac * plot_w)
        o.append('<rect x="%d" y="%.1f" width="%.1f" height="9" fill="%s"/>' % (label_w, y + row_h / 2 - 4.5, bw, color))
        v = ("%s%%" % val) if pct else ("%s%s" % (val, unit))
        vx = label_w + bw + 8
        o.append(txt(vx, y + row_h / 2 + 4, v, 12, color, "start", "650"))
        if sub:
            o.append(txt(min(vx + 46, w - 2), y + row_h / 2 + 4, sub, 10.5, INK3, "end"))
    o.append("</svg>")
    return "".join(o)


def lines_svg(series, title):
    import math
    W, H, L, R, T, B = 900, 380, 56, 190, 42, 44
    xs, vs = [], []
    for s in series:
        for p in s["points"]:
            xs.append(p[0])
            vs.append(p[2])
    d0, d1 = min(xs), max(xs)
    vmin, vmax = min(vs), max(vs)
    lo = math.floor(math.log10(vmin)) - 0.1
    hi = math.ceil(math.log10(vmax)) + 0.2

    def D(s):
        y, m, d = [int(x) for x in s.split("-")]
        return y * 372 + m * 31 + d

    x0, x1 = D(d0) - 8, D(d1) + 8

    def X(s):
        return L + (D(s) - x0) / (x1 - x0) * (W - L - R)

    def Y(v):
        return T + (1 - (math.log10(v) - lo) / (hi - lo)) * (H - T - B)

    o = [svg_open("%d %d" % (W, H), title)]
    o.append(txt(0, 16, title, 14, INK3))
    for p in range(math.ceil(lo), math.floor(hi) + 1):
        v = 10 ** p
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1"/>' % (L, Y(v), W - R, Y(v), RULE))
        o.append(txt(L - 8, Y(v) + 4, "$%g" % v, 11, INK3, "end"))
    for m in range(1, 13):
        s = "2026-%02d-01" % m
        if D(s) < x0 or D(s) > x1:
            continue
        o.append(txt(X(s) + 2, H - 16, "%d월" % m, 10.5, INK3))
    ly = T + 4
    for s in series:
        pts = " ".join("%.1f,%.1f" % (X(p[0]), Y(p[2])) for p in s["points"])
        dash = ' stroke-dasharray="6 5"' if s.get("dash") else ""
        o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2"%s/>' % (pts, s["color"], dash))
        for p in s["points"]:
            o.append('<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s" stroke="%s" stroke-width="1.6"><title>%s — %s $%s/M</title></circle>'
                     % (X(p[0]), Y(p[2]), CARD, s["color"], e(p[1]), e(p[0]), p[2]))
        lv = s["points"][-1][2]
        o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2.2"%s/>' % (W - R + 14, ly, W - R + 32, ly, s["color"], dash))
        o.append(txt(W - R + 38, ly + 4, "%s  $%s" % (s["name"], lv), 11.5, INK))
        ly += 20
    o.append("</svg>")
    return "".join(o)


def cost_svg(rows, title):
    import math
    W, row_h, L, R, T = 900, 34, 180, 150, 54
    H = T + row_h * len(rows) + 40
    lo, hi = math.log10(0.045), math.log10(60)
    plot_w = W - L - R

    def X(v):
        return L + (math.log10(v) - lo) / (hi - lo) * plot_w

    o = [svg_open("%d %d" % (W, H), title)]
    o.append(txt(0, 16, title, 14, INK3))
    o.append(txt(0, 32, "진한 막대 = 입력, 옅은 막대 = 출력 · $/1M 토큰 (로그 눈금)", 10.5, INK3))
    for p in (-1, 0, 1):
        v = 10 ** p
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1" opacity="0.7"/>' % (X(v), T - 4, X(v), H - 20, RULE))
        o.append(txt(X(v), H - 6, "$%g" % v, 10.5, INK3, "middle"))
    for i, r in enumerate(rows):
        y = T + i * row_h
        o.append(txt(L - 10, y + 17, r["name"], 12, INK, "end"))
        o.append('<rect x="%d" y="%d" width="%.1f" height="9" fill="%s"/>' % (L, y + 4, max(1.6, X(r["cin"]) - L), r["c"]))
        o.append('<rect x="%d" y="%d" width="%.1f" height="9" fill="%s" opacity="0.5"/>' % (L, y + 18, max(1.6, X(r["cout"]) - L), r["c"]))
        o.append(txt(W - R + 8, y + 13, "$%g" % r["cin"], 11, INK2))
        o.append(txt(W - R + 8, y + 27, "$%g" % r["cout"], 11, INK3))
    o.append("</svg>")
    return "".join(o)


# ───────────────────── 표 ─────────────────────
def release_table(rows, price_mode="usd"):
    h = ['<div class="tablewrap"><table class="wide"><thead><tr>',
         '<th style="width:76px">날짜</th><th>모델</th><th class="num">입력 /M</th>',
         '<th class="num">출력 /M</th><th>컨텍스트</th><th>대표 벤치마크</th>', '</tr></thead><tbody>']
    for r in rows:
        sub = []
        ids = r.get("api_ids") or ([r.get("api_id")] if r.get("api_id") else [])
        if ids:
            sub.append("API " + " · ".join(e(x) for x in ids if x))
        if r.get("params"):
            sub.append(e(str(r["params"])))
        if r.get("open_weights") is True:
            sub.append("오픈웨이트")
        elif r.get("open_weights") is False:
            sub.append("가중치 비공개")
        if r.get("license"):
            sub.append(e(str(r["license"])))
        notes = r.get("notes") or ""
        bm = r.get("benchmarks") or {}
        bmt = " · ".join("%s <b>%s</b>" % (e(a), e(b)) for a, b in list(bm.items())[:2]) or "—"
        ctx = short(r.get("context_window") or r.get("context") or "—", 34)
        h.append("<tr>")
        h.append('<td class="num">%s</td>' % date_kr(r.get("release_date") or r.get("date")))
        h.append('<td><b>%s</b>' % e(r.get("name")))
        if sub:
            h.append('<div class="small">%s</div>' % " · ".join(sub))
        if notes:
            h.append('<div class="small">%s</div>' % e(short(clean_theme(notes), 170)))
        h.append("</td>")
        h.append('<td class="num">%s</td>' % money(r.get("price_input_per_mtok_usd") if price_mode == "usd" else r.get("price_in")))
        h.append('<td class="num">%s</td>' % money(r.get("price_output_per_mtok_usd") if price_mode == "usd" else r.get("price_out")))
        h.append('<td class="small">%s</td>' % e(ctx))
        h.append('<td class="small">%s</td>' % bmt)
        h.append("</tr>")
    h.append("</tbody></table></div>")
    return "".join(h)


def ul(items):
    return "<ul>" + "".join("<li>%s</li>" % e(clean_theme(t)) for t in items) + "</ul>"


def sources_block(items, name="출처"):
    li = []
    for s in items:
        url = s.get("url") if isinstance(s, dict) else s
        title = (s.get("title") if isinstance(s, dict) else "") or url
        li.append('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (e(url), e(title)))
    return '<details class="script"><summary>%s (%d)</summary><ul class="small">%s</ul></details>' % (name, len(li), "".join(li))


def chips_table():
    h = ['<div class="tablewrap"><table class="wide"><thead><tr><th style="width:120px">시점</th><th>제품</th><th>벤더</th><th>핵심 스펙</th></tr></thead><tbody>']
    for c in gpu["chips"]:
        sp = c.get("specs") or {}
        spec = " · ".join("%s=%s" % (k, v) for k, v in sp.items())
        price = (' <span class="small">(%s)</span>' % e(c["price_usd"])) if c.get("price_usd") else ""
        h.append('<tr><td class="small">%s</td><td><b>%s</b>%s</td><td class="small">%s</td><td class="small">%s</td></tr>' % (
            e(short(c.get("date", ""), 34)), e(c["name"]), price, e(c["vendor"]), e(short(spec, 200))))
    h.append("</tbody></table></div>")
    return "".join(h)


def other_zh_table():
    h = ['<div class="tablewrap"><table class="wide"><thead><tr><th style="width:90px">날짜</th><th style="width:160px">랩</th><th>모델 · 가격 메모</th></tr></thead><tbody>']
    for o in other_zh:
        h.append('<tr><td class="num">%s</td><td class="small">%s</td><td><b>%s</b> <span class="small">%s</span></td></tr>' % (
            e(str(o.get("date", ""))[:10]), e(o.get("lab", "")), e(o.get("model", "")), e(short(o.get("price_note", ""), 190))))
    h.append("</tbody></table></div>")
    return "".join(h)


# ───────────────────── 차트 데이터 ─────────────────────
price_series = [
    {"name": "GPT 플래그십", "color": V["gpt"], "points": [
        ["2026-02-05", "GPT-5.3-Codex", 14], ["2026-03-05", "GPT-5.4", 15], ["2026-04-23", "GPT-5.5", 30],
        ["2026-07-09", "GPT-5.6 Sol", 30], ["2026-09-03", "GPT-6 Astra", 50], ["2026-11-17", "GPT-6.2 Astra", 40],
        ["2026-12-11", "GPT-6.3 Astra", 40]]},
    {"name": "Claude Opus", "color": V["cla"], "points": [
        ["2026-02-05", "Opus 4.6", 25], ["2026-04-16", "Opus 4.7", 25], ["2026-05-28", "Opus 4.8", 25],
        ["2026-07-24", "Opus 5", 25], ["2026-09-22", "Opus 5.5", 20], ["2026-12-21", "Opus 5.6", 20]]},
    {"name": "Claude Fable", "color": V["cla"], "dash": True, "points": [
        ["2026-06-09", "Fable 5", 50], ["2026-09-15", "Fable 5.1", 50], ["2026-11-09", "Fable 5.2", 40]]},
    {"name": "DeepSeek", "color": V["ds"], "points": [
        ["2026-04-24", "V4-Pro", 3.48], ["2026-08-13", "V4-Pro GA 피크", 3.96], ["2026-09-10", "V4.1-Flash 피크", 1.2]]},
    {"name": "Qwen Max", "color": V["qwen"], "points": [
        ["2026-05-21", "Qwen3.7-Max", 7.5], ["2026-08-03", "Qwen3.8-Max", 6.0], ["2026-11-16", "Qwen4-Max", 4.5]]},
    {"name": "Qwen Flash·소형", "color": V["qwen"], "dash": True, "points": [
        ["2026-07-25", "Qwen3.7-Flash", 0.8], ["2026-08-26", "Qwen3.8-Flash", 0.47], ["2026-12-04", "Qwen4-35B-A3B", 0.36]]},
]
cost_bars = [
    {"name": "GPT-6.3 Astra", "cin": 8, "cout": 40, "c": V["gpt"]},
    {"name": "GPT-6.1 Terra", "cin": 1, "cout": 5, "c": V["gpt"]},
    {"name": "Claude Opus 5.6", "cin": 4, "cout": 20, "c": V["cla"]},
    {"name": "Claude Fable 5.2", "cin": 8, "cout": 40, "c": V["cla"]},
    {"name": "Claude Haiku 5.5", "cin": 0.1, "cout": 0.5, "c": V["cla"]},
    {"name": "DeepSeek V4.1-Flash", "cin": 0.3, "cout": 1.2, "c": V["ds"]},
    {"name": "Qwen4-Max", "cin": 1.5, "cout": 4.5, "c": V["qwen"]},
    {"name": "Qwen4-35B-A3B", "cin": 0.06, "cout": 0.36, "c": V["qwen"]},
]
gpqa_items = [
    ("GPT-6.2 Astra", 97.0, V["gpt"], "OpenAI 자사 (max effort)"),
    ("GPT-6.3 Astra", 96.6, V["gpt"], "시스템 카드, no tools"),
    ("Qwen3.8-Max", 92.8, V["qwen"], "Artificial Analysis"),
    ("DeepSeek V4.1-Flash", 90.9, V["ds"], "자사 보고"),
    ("Qwen4-35B-A3B", 83.84, V["qwen"], "Red Hat 자체 측정"),
]
tb_items = [
    ("Claude Opus 5.6 (TB 4.1)", 73.0, V["cla"], "버전 4.1"),
    ("GPT-6.3 Astra (TB 4.1)", 67.3, V["gpt"], "버전 4.1"),
    ("DeepSeek V4.1-Flash (TB 2.1)", 90.6, V["ds"], "버전 다름 · 자사 보고"),
    ("Qwen3.8-Max (TB 2.1)", 86.6, V["qwen"], "버전 다름 · 자사 보고"),
    ("Claude Fable 5.2 (TB-Science)", 74.6, V["cla"], "버전 다름"),
]
hbm_items = [("Ascend 950PR", 112, V["gpu"], ""), ("Trainium3", 144, V["gpu"], ""), ("TPU v7 Ironwood", 192, V["gpu"], ""),
             ("Maia 200", 216, V["gpu"], ""), ("MI355X", 288, V["gpu"], ""), ("GB300", 288, V["gpu"], ""),
             ("Rubin VR200", 288, V["gpu"], ""), ("TPU 8i", 288, V["gpu"], ""), ("Maia 300", 288, V["gpu"], ""),
             ("MI455X", 432, V["gpu"], "")]
bw_items = [("Ascend 950PR", 1.4, V["gpu"], ""), ("Trainium3", 4.9, V["gpu"], ""), ("Maia 200", 7.0, V["gpu"], ""),
            ("TPU v7 Ironwood", 7.38, V["gpu"], ""), ("MI355X", 8.0, V["gpu"], ""), ("Maia 300", 18.0, V["gpu"], ""),
            ("Rubin VR200", 22.0, V["gpu"], ""), ("MI455X", 23.3, V["gpu"], "")]

n_gpt, n_cla, n_cn, n_chip = len(gpt["releases"]), len(cla_all), len(qwen) + len(deepseek), len(gpu["chips"])

TOC = [
    ("s1", "한눈에"), ("s2", "연간 타임라인"), ("s3", "OpenAI"), ("s4", "Anthropic · Fable"),
    ("s5", "Qwen"), ("s6", "DeepSeek"), ("s7", "중국 다른 랩"), ("s8", "비용"), ("s9", "성능"),
    ("s10", "GPU · 가속기"), ("s11", "출처와 한계"),
]
toc_html = "".join('<a href="#%s">%s</a>' % (i, e(t)) for i, t in TOC)

PAGE_CSS = """
/* ai-report 추가분: 벤더 색 + 넓은 표 + 차트 캡션 */
:root{ --vq:#3b5b92; --vd:#8a6a1f; --vg:#4a5a61; }
:root[data-theme="dark"]{ --vq:#8fb3f0; --vd:#e0b45c; --vg:#9fb0b6; }
.tablewrap table.wide{ min-width: 940px; }
details.script ul{ margin: 10px 0 0; padding-left: 18px; }
details.script li{ margin: 4px 0; word-break: break-word; }
.chartwrap .chartcap{ font-family: var(--mono); font-size: 11.5px; color: var(--ink-3); margin: 10px 0 0; line-height: 1.55; }
.figure-row .chartwrap{ margin: 0; }
"""

html_doc = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>가격은 양쪽으로 갈라지고, 컨텍스트는 1M이 되었다 · 2026 AI 모델 연대기</title>
<meta name="description" content="2026년 1월 1일부터 12월 24일까지 GPT, Claude(Opus·Fable·Mythos), Qwen, DeepSeek 모델의 타임라인·성능·비용과 GPU 가속기 추세를 정리한 리포트.">
<meta name="theme-color" content="#ebf0ed" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#111b22" media="(prefers-color-scheme: dark)">
<script>(function(){{try{{var r=document.documentElement;var s=localStorage.getItem('theme');if(s==='light'||s==='dark'){{r.dataset.theme=s;return;}}var o=!!(window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches);r.dataset.theme=o?'dark':'light';}}catch(e){{}}}})();</script>
<link rel="stylesheet" href="styles.css">
<style>{PAGE_CSS}</style>
</head>
<body>

<div class="topbar">
  <div class="wrap">
    <span>AI 모델 연대기 / 2026.12.24</span>
    <span class="right">
      <button class="themebtn" type="button" data-theme-toggle aria-label="Toggle dark mode"><span class="moon" aria-hidden="true"></span><span class="sun" aria-hidden="true"></span></button>
    </span>
  </div>
</div>

<header class="wrap">
  <div class="hero">
    <div>
      <p class="kicker">2026 AI 모델 연대기 · 1월 1일 ~ 12월 24일</p>
      <h1>가격은 양쪽으로 갈라지고<br>컨텍스트는 1M이 되었다<br><em>에이전트가 경쟁의 축이 된 해</em></h1>
      <p class="lede">2026년 한 해 동안 OpenAI는 27개, Anthropic은 14개, 알리바바 Qwen과 DeepSeek은 26개 모델·스냅샷을 냈고, NVIDIA는 Rubin과 HBM4로 랙 단위 경쟁을 열었다. 세 문장으로 요약하면 — 프리미엄과 인하가 동시에 달렸고, 1M 컨텍스트가 표준이 되었고, 모든 헤드라인 벤치마크가 “얼마나 오래 스스로 일하는가”를 물었다.</p>
    </div>
    <dl class="hero-meta">
      <dt>정리일</dt><dd>2026.12.24</dd>
      <dt>범위</dt><dd>2026.01.01 – 12.24 · 릴리스 67건 + 가속기 28종</dd>
      <dt>대상</dt><dd>GPT · Claude(Opus·Fable) · Qwen · DeepSeek · GPU</dd>
      <dt>출처</dt><dd>공식 발표·가격표·시스템 카드·제3자 트래커</dd>
    </dl>
  </div>
</header>

<div class="wrap">
<div class="shell">

<aside class="toc">
  <div class="toc-title">목차</div>
  {toc_html}
</aside>

<main>

<section id="s1">
  <h2><span class="num">01</span>한눈에</h2>
  <p>다섯 계열의 한 해를 세는 숫자다. 릴리스 수만 보면 OpenAI가 압도하지만, 그 절반은 Cyber·음성·전사 같은 보조 라인이고, 가격 인하와 컨텍스트 확장은 Anthropic과 중국 두 랩이 더 공격적으로 밀었다.</p>
  <div class="kpis">
    <div class="kpi"><span class="v">{n_gpt}</span><span class="k">OpenAI 릴리스<br>(GPT-5.3-Codex → GPT-6.3 Astra)</span></div>
    <div class="kpi"><span class="v">{n_cla}</span><span class="k">Anthropic 릴리스<br>(Opus 4.6 → Opus 5.6)</span></div>
    <div class="kpi"><span class="v">{n_cn}</span><span class="k">Qwen · DeepSeek 항목<br>(세대 5번 + 스냅샷)</span></div>
    <div class="kpi"><span class="v">{n_chip}</span><span class="k">GPU · 가속기 항목<br>(NVIDIA ~ 중국 계열)</span></div>
  </div>
  <p class="small">수치와 가격은 각 사의 공개 가격표·모델 카드·시스템 카드에서 인용했고, 별도 재현 실험이나 독립 구매 검증은 하지 않았다.</p>
  <div class="note"><b>올해의 방향.</b> 출력 단가는 GPT가 $15 → $40–50까지 올랐다가 20% 내려왔고, Claude Opus는 $25 → $20, Fable은 $50 → $40, DeepSeek V4.1-Flash는 $1.20다. 컨텍스트는 Anthropic·OpenAI·중국 랩 모두 1M 토큰에 수렴했고, 사고(reasoning)는 모드가 아니라 effort 다이얼이 되었다. 에이전트 스캐폴딩(서브에이전트 조율, 수시간 자율 작업)이 실제 제품이 되었다.</div>
</section>

<section id="s2">
  <h2><span class="num">02</span>한 장의 타임라인</h2>
  <p>다섯 줄로 2026년 전체를 내려다본다. 점 하나가 릴리스 하나이고, 마우스를 올리면 이름이 보인다. OpenAI와 Anthropic은 한 달에 하나 이상씩 냈고, Qwen은 10개월에 다섯 세대(Qwen3.5 → Qwen4)를 넘겼으며, GPU 줄은 CES 2026의 Rubin으로 시작해 12월 Trainium4·Moore Threads 2만 장 클러스터까지 이어진다.</p>
  <div class="chartwrap">
    {swimlane_svg()}
    <p class="chartcap">● 실선 점 = 일반 출시 · ○ 테두리 = 제한·보조 모델(사이버 전용·게이트·음성/오디오/전사) · ■ 사각 = 사이버 특화 모델</p>
  </div>
</section>

<section id="s3">
  <h2><span class="num">03</span>OpenAI — GPT-5.3에서 GPT-6.3 Astra까지</h2>
  <p>2026년 OpenAI는 51개 모델을 냈다는 집계가 있을 만큼 릴리스가 잦았다. 구조적으로는 세 번의 이름 재편이 눈에 띈다. GPT-5.6에서 <b>Sol(플래그십) / Terra(균형) / Luna(최저가)</b> 3계층이 생겼고, GPT-6에서 <b>Astra</b>가 그 위에 올라갔으며, <b>Cyber(Daybreak Red)</b> 라인이 별도 사다리를 탔다.</p>
  <h3>주력 모델</h3>
  {release_table(gpt_main)}
  <h3>Cyber · 보조 모델</h3>
  <p class="small">Cyber 계열은 보안 검증 팀·Daybreak Red 승인 고객 전용. 가격은 텍스트 기준 $/1M 토큰이며 272K 초과 입력은 OpenAI 가격표 기준으로 2배(입력)·1.5배(출력) 과금.</p>
  {release_table(gpt_aux)}
  <h3>한 해의 흐름</h3>
  {ul(themes_gpt)}
</section>

<section id="s4">
  <h2><span class="num">04</span>Anthropic — Opus, 그리고 새 최상위 <span style="color:var(--accent-2)">Fable</span></h2>
  <p>질문의 “Fable”은 Opus의 변형이 아니라 <b>Opus 위에 새로 생긴 최상위 티어</b>다. 2026년 라인업은 Haiku → Sonnet → Opus → Fable(일반 공개) → Mythos(Fable과 동일 가중치, 안전장치 완화, 검증 조직 전용) 5단계로 재편됐다.</p>
  <div class="note"><b>Fable 5.2 / Mythos 5.2 (11/09).</b> $8/$40 (5.1의 $10/$50에서 인하, 캐시 읽기 $0.20). SWE-bench Pro <b>93.0</b> · SWE-bench Multilingual <b>96.6</b> · HLE(도구) <b>74.2</b> · OSWorld 2.1 partial <b>89.3</b>.<br><b>Opus 5.6 / Sonnet 5.6 (12/21).</b> $4/$20. Opus 5.5(9/22)에서 사상 처음 Opus 가격이 $5/$25 → $4/$20로 내려왔다. Opus 5.6: FrontierCode 2.0 <b>57.6</b> · Terminal-Bench 4.1 <b>73.0</b> · AA Intelligence Index v5.1 <b>65</b>.</div>
  <h3>Opus 계열</h3>
  {release_table(cla_opus)}
  <h3>Fable · Mythos 계열</h3>
  {release_table(cla_fable)}
  <h3>Sonnet · Haiku</h3>
  {release_table(cla_small)}
  <h3>한 해의 흐름</h3>
  {ul(CLA_THEMES_KO)}
</section>

<section id="s5">
  <h2><span class="num">05</span>Qwen — 10개월에 다섯 세대</h2>
  <p>Qwen은 Qwen3.5(2월) → 3.6(4월) → 3.7(5~7월) → 3.8(8~9월) → Qwen4(11~12월)로 세대를 넘기며, Max를 빼면 대부분을 오픈웨이트로 냈다. Qwen3.8-Max조차 가중치(Qwen3.8-2.4T-A95B)를 공개했다. 1M 컨텍스트와 저가 Flash 라인이 2026년 Qwen의 두 축이다.</p>
  {release_table(qwen, price_mode="cn")}
  <h3>가격의 구조</h3>
  {ul(themes_cn)}
</section>

<section id="s6">
  <h2><span class="num">06</span>DeepSeek — V4에서 V4.1로</h2>
  <p>DeepSeek은 V4를 한 번에 내지 않고 단계적으로 굴렸다. V4 프리뷰(4/24) → V4-Flash GA(7/31) → V4-Pro GA(8/13) → V4.1-Flash(9/10) → 스냅샷 1017·1214. 피크/오프피크 이중 가격제와 캐시 히트 할인(입력 $0.006/M)이 비용 구조의 핵심이고, DeepSeek-R2·V5는 2026년에 나오지 않았다.</p>
  {release_table(deepseek, price_mode="cn")}
  <div class="note">{ul(status_notes)}</div>
</section>

<section id="s7">
  <h2><span class="num">07</span>중국, Qwen·DeepSeek 밖</h2>
  <p>같은 해 중국 주요 랩의 움직임을 날짜와 가격만 짧게 정리했다. Kimi K3(2.8T MoE·1M), GLM-5(744B/40B·$1/$3.20), MiniMax M3·M4, Doubao-Seed 2.0, Hunyuan Hy3→Hy4.1, ERNIE 5.5 Flash Preview가 눈에 띈다.</p>
  {other_zh_table()}
</section>

<section id="s8">
  <h2><span class="num">08</span>비용 — 양쪽으로 갈라진 가격</h2>
  <p>플래그십 출력 단가는 2026년에 두 방향으로 움직였다. OpenAI는 5.4→5.5에서 두 배로 올렸다가 6.2 Astra에서 20% 내렸고, Anthropic은 Opus를 25→20, Fable을 50→40으로 내렸다. DeepSeek과 Qwen은 같은 기간 한 자릿수 달러를 유지했다.</p>
  <div class="chartwrap">
    {lines_svg(price_series, "플래그십 출력 단가 추이 — $/1M 토큰 (로그 눈금)")}
    <p class="chartcap">출력 단가 $/1M 토큰. DeepSeek·Qwen은 피크 기준. 점에 마우스를 올리면 모델명과 가격이 보인다.</p>
  </div>
  <div class="chartwrap">
    {cost_svg(cost_bars, "12월 시점 API 단가 — 입력과 출력 비교")}
    <p class="chartcap">DeepSeek은 피크/오프피크 이중 가격(출력 $1.20/$0.60)이라 피크 기준. GPT-6.1 Terra($1/$5)와 Claude Haiku 5.5($0.10/$0.50)는 같은 계열 안의 저가 라인.</p>
  </div>
</section>

<section id="s9">
  <h2><span class="num">09</span>성능 — 에이전트 벤치마크로 옮겨간 기준</h2>
  <p>2026년 말의 비교는 GPQA 같은 지식 벤치마크와 Terminal-Bench·SWE-bench 같은 “스스로 일하는가” 벤치마크로 갈렸다. 아래 두 그림은 공개 수치만 모은 것이고, 벤치마크 버전과 측정 주체가 모델마다 다르다.</p>
  <div class="chartwrap">
    {bars_svg(gpqa_items, "GPQA Diamond (%)", pct=True, w=800, label_w=200, val_w=200, subtitle="공개 수치 · 측정 주체가 다름")}
    <p class="chartcap">Claude Opus 5.6·Fable 5.2는 GPQA 공개값이 없어 빠졌다. GPT-6.2 Astra 97%는 자사 max effort 기준, Qwen3.8-Max는 Artificial Analysis 측정.</p>
  </div>
  <div class="chartwrap">
    {bars_svg(tb_items, "Terminal-Bench · Terminal-Bench-Science (%)", pct=True, w=800, label_w=250, val_w=170, subtitle="버전 혼재: TB 4.1 · TB 2.1 · TB-Science 0.1")}
    <p class="chartcap">DeepSeek·Qwen은 자사 보고, 같은 이름이라도 측정 주체와 스캐폴드가 다르므로 경향으로만 읽어야 한다.</p>
  </div>
  <h3>2026년을 관통한 세 가지</h3>
  <ul>
    <li><b>1M 컨텍스트 + 128K 출력이 표준.</b> Anthropic은 Opus 4.6(2월)에서 처음 Opus에 1M을 열었고, OpenAI는 GPT-5.4(3월)부터, 중국 랩은 Qwen3.8·DeepSeek V4 계열 전 모델이 1M을 채택했다.</li>
    <li><b>reasoning은 모드가 아니라 다이얼이 됐다.</b> Anthropic의 adaptive thinking·effort 단계(high → xhigh → max), OpenAI의 reasoning-effort, DeepSeek의 low/high/max가 같은 방향.</li>
    <li><b>에이전트 스캐폴딩이 제품.</b> Claude Code(서브에이전트 수백~1,000개 조율), Codex 앱, DevDay 2026(Ultrafast·플러그인), 양사의 persistent mode(수시간 자율 작업).</li>
  </ul>
</section>

<section id="s10">
  <h2><span class="num">10</span>GPU — Rubin, HBM4, 그리고 전력</h2>
  <p>2026년은 칩 이름의 해가 아니라 <b>랙과 메모리의 해</b>였다. NVIDIA는 CES 2026에서 Vera Rubin(NVL72, $7.8M·20.7TB HBM4)을 공개하고 GTC에서 Groq 3 LPX로 decode를 분리했으며, AMD는 MI455X·Helios로 432GB HBM4를 앞세웠다. 메모리 가격 급등이 시스템 원가의 25%를 차지하면서 소비자 GPU(RTX 50 SUPER)는 취소됐다.</p>
  <div class="figure-row">
    <div class="chartwrap">
      {bars_svg(hbm_items, "HBM 용량 (GB)", unit=" GB", w=560, label_w=140, val_w=70, row_h=27)}
    </div>
    <div class="chartwrap">
      {bars_svg(bw_items, "HBM 대역폭 (TB/s)", unit=" TB/s", w=560, label_w=140, val_w=80, row_h=27)}
    </div>
  </div>
  <p class="chartcap">공개 스펙 기준. 학습·랙 단위 항목은 제외했고, 일부 스펙은 보도·3자 자료다.</p>
  <h3>가속기 목록</h3>
  {chips_table()}
  <h3>추세</h3>
  {ul(themes_gpu)}
</section>

<section id="s11">
  <h2><span class="num">11</span>출처와 한계</h2>
  <p>이 페이지는 각 사의 공식 발표·가격표·시스템 카드와 제3자 트래커를 교차 확인해 정리한 것이다. 수치는 인용이며 재현하지 않았다. 확인되지 않았거나 서로 충돌하는 값은 “—” 또는 “unknown”으로 남겼고, 자사 보고 벤치마크는 본문에 그렇게 표기했다.</p>
  {sources_block(gpt.get("sources", []), "OpenAI 출처")}
  {sources_block(cla.get("sources", []), "Anthropic 출처")}
  {sources_block(cn.get("sources", []), "Qwen · DeepSeek 출처")}
  {sources_block(gpu.get("sources", []), "GPU · 가속기 출처")}
  <p class="small">이 문서는 개인 조사·정리이며 투자나 구매 판단의 근거가 아니다. 가격은 텍스트 모델 공개 단가 기준이며 이미지·오디오 입력은 별도 단가다.</p>
</section>

</main>
</div>
</div>

<footer>
  <div class="wrap">
    <div>정리: dogebi · 2026.12.24<br>데이터: 공식 발표 · 가격표 · 시스템 카드 · 제3자 트래커</div>
    <div>수치는 인용이며 재현·검증하지 않았습니다. 자사 보고와 제3자 측정은 본문에 구분해 표기했습니다.</div>
  </div>
</footer>

<script src="theme.js" defer></script>
<script defer>
(function(){{
  var links = [].slice.call(document.querySelectorAll('aside.toc a'));
  var secs = links.map(function(a){{ return document.querySelector(a.getAttribute('href')); }}).filter(Boolean);
  if (!('IntersectionObserver' in window) || !secs.length) return;
  var obs = new IntersectionObserver(function(ents){{
    ents.forEach(function(en){{
      if (en.isIntersecting) {{
        links.forEach(function(a){{ a.classList.toggle('on', a.getAttribute('href') === '#' + en.target.id); }});
      }}
    }});
  }}, {{ rootMargin: '-15% 0px -70% 0px' }});
  secs.forEach(function(s){{ obs.observe(s); }});
}})();
</script>
</body>
</html>
"""

open(os.path.join(BASE, "index.html"), "w", encoding="utf-8").write(html_doc)
print("wrote index.html", len(html_doc), "bytes")

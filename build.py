#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026 AI 모델 연대기 리포트 생성기 — data/*.json -> index.html (단일 파일)"""
import json, html, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, "data")
gpt = json.load(open(os.path.join(D, "gpt.json"), encoding="utf-8"))
cla = json.load(open(os.path.join(D, "anthropic.json"), encoding="utf-8"))
cn = json.load(open(os.path.join(D, "cn.json"), encoding="utf-8"))
gpu = json.load(open(os.path.join(D, "gpu.json"), encoding="utf-8"))

V = {"gpt": "#0b6e63", "cla": "#a8531b", "qwen": "#5b3fa8", "ds": "#1d4ed8", "gpu": "#3f4a5a"}


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def money(v):
    if v in (None, ""):
        return "—"
    if isinstance(v, (int, float)):
        s = ("%g" % v)
        return "$" + s
    return e(v)


def short(s, n=110):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def bench_line(bm, k=2):
    if not bm:
        return "—"
    items = list(bm.items())[:k]
    return " · ".join("%s <b>%s</b>" % (e(a), e(b)) for a, b in items)


def clean_theme(t):
    t = re.sub(r"\s*\((?:https?://)[^)]*\)", "", str(t))
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


CLA_THEMES_KO = [
    "라인업 재편: Haiku → Sonnet → Opus → Fable(일반 공개) → Mythos(같은 가중치·완화된 안전장치, 사이버 검증 조직 전용) 5단계. 'Fable'은 Opus의 변형이 아니라 Opus 위에 새로 생긴 최상위 티어다.",
    "릴리스 빈도: 2025년 큰 발표 2건에서 2026년 14개 모델·패밀리로 압축 — Opus 4.6(2/5), Sonnet 4.6(2/17), Mythos Preview(4/7), Opus 4.7(4/16), Opus 4.8(5/28), Fable·Mythos 5(6/9), Sonnet 5(6/30), Opus 5(7/24), Fable·Mythos 5.1(9/15), Opus 5.5(9/22), Sonnet 5.5(9/28), Haiku 5.5(10/7), Fable·Mythos 5.2(11/9), Opus·Sonnet 5.6(12/21).",
    "가격 인하: Opus $5/$25 → $4/$20(Opus 5.5·5.6), Sonnet $3/$15 → $2/$10(Sonnet 5), Fable·Mythos $10/$50 → $8/$40, Haiku 5.5는 100K 이하 $0.10/$0.50로 Haiku 4.5 대비 약 90% 인하.",
    "컨텍스트 표준화: 2026년 전 모델이 1M 토큰 + 128K 출력(배치 API는 베타 헤더로 최대 300K). Opus 4.6이 첫 1M Opus, Sonnet 4.6이 첫 1M Sonnet.",
    "사고 방식은 모드가 아닌 다이얼로: adaptive thinking이 수동 extended thinking을 대체했고, effort 단계는 high/medium → xhigh(Opus 4.7) → max로 늘었으며 Haiku 5.5에도 effort 제어가 붙었다.",
    "에이전트 스캐폴딩이 실제 제품: agent teams(2월), compaction, /ultrareview·auto mode(4월), 수백 서브에이전트를 조율하는 dynamic workflows(5/28), Fable 5.2의 1,000+ 서브에이전트, Claude in Chrome GA(8/26), Claude Cowork·Claude Duet·Claude 3D Builds.",
    "벤치마크 기준점 이동: SWE-bench Verified가 80.8(Opus 4.6) → 88.6(Opus 4.8) → 95.0(Fable 5)까지 오른 뒤 12/21 시스템 카드에서 오염 문제로 은퇴. Terminal-Bench 2.0 → 2.1 → 4.0 → 4.1, FrontierCode·Terminal-Bench-Science·ARC-AGI-3·Remote Labor Index·RoboDojo 등이 새 기준으로 등장. Opus 5는 ARC-AGI-3 30.16%.",
    "안전 정책 공개화: Project Glasswing(4/7)으로 최강 사이버 모델을 게이트하고, Opus 4.7에 사이버 분류기·Cyber Verification Program을 도입. Enterprise Frontier Safeguards(9/1 발표, 11월 베타)는 제로데이터 보존과 안전 모니터링의 충돌을 다룬 답안.",
    "한 번의 공급 충격: 6/12 미국 수출통제 지시로 Fable 5·Mythos 5가 전 세계적으로 중단(Amazon이 신고한 탈옥 사례) → 6/30 복귀 발표, 7/1 Fable 5 재개.",
    "회사 규모: Series G $30B at $380B(2/12, run-rate $14B), Series H $65B at $965B(5/28, run-rate $47B 돌파), 10/26 S-1 제출, 11/18 IPO $83/주·나스닥 ANT 상장.",
    "구독 구조: Free / Pro / Max($100) / Ultra($200) / Team / Enterprise. Fable은 Max·Ultra 이상부터. 10/7 Max($100)·Ultra($200)·Team(최대 $500 풀) 대상 월간 API 크레딧 신설.",
    "논란·사건: 6월 수출통제와 Amazon 탈옥 보고, Fable 세이프가드 과잉 비판(8/7 바이오 폴백 약 85% 감소, 5.1 사이버 오탐 60% 감소), 7월 $1.5B 저작권 합의 승인, 12/21 'AI 자기개선에 속도 제한' 파일럿·헌법 v2.",
]
cla["themes"] = CLA_THEMES_KO


def date_kr(d):
    d = str(d or "")
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", d)
    if not m:
        return e(d)
    return "%s.%s.%s" % (m.group(1), m.group(2), m.group(3))


def parse_date(d):
    m = re.search(r"(\d{4})-(\d{2})(?:-(\d{2}))?", str(d or ""))
    if not m:
        return None
    y, mo, da = int(m.group(1)), int(m.group(2)), int(m.group(3) or 15)
    return (y, mo, da)


# ───────────────────────── 릴리스 분류 ─────────────────────────
def gpt_kind(name):
    if "Cyber" in name:
        return "cyber"
    if any(k in name for k in ("Realtime", "Audio", "Transcribe", "Live", "Rosalind", "Ada", "Spark")):
        return "aux"
    return "main"


gpt_main = [r for r in gpt["releases"] if gpt_kind(r["name"]) == "main"]
gpt_aux = [r for r in gpt["releases"] if gpt_kind(r["name"]) != "main"]

cla_active = [r for r in cla["releases"]]

qwen = cn.get("qwen", [])
deepseek = cn.get("deepseek", [])
other_zh = cn.get("other_zh", [])


# ───────────────────────── 타임라인 ─────────────────────────
def tl_rows():
    rows = []

    def add(vendor, items):
        out = []
        for d, name, kind in items:
            p = parse_date(d)
            if not p or p[0] != 2026:
                continue
            out.append({"date": "%04d-%02d-%02d" % p, "m": p[1], "d": p[2], "name": name, "kind": kind})
        rows.append({"vendor": vendor, "color": V[vendor], "items": sorted(out, key=lambda x: x["date"])})

    add("gpt", [(r["release_date"], r["name"], gpt_kind(r["name"])) for r in gpt["releases"]])

    def cla_kind(n):
        return "gated" if "Mythos Preview" in n or "Mythos 5" in n else "main"

    add("cla", [(r["release_date"], r["name"], cla_kind(r["name"])) for r in cla["releases"]])
    add("qwen", [(r.get("date"), r["name"], "main") for r in qwen])
    add("ds", [(r.get("date"), r["name"], "main") for r in deepseek])

    gpu_items = []
    for c in gpu["chips"]:
        p = parse_date(c.get("date"))
        if p and p[0] == 2026:
            gpu_items.append(("%04d-%02d-%02d" % p, c["name"], "main"))
    add("gpu", gpu_items)
    return rows


def render_timeline(rows):
    labels = {"gpt": "OpenAI", "cla": "Anthropic", "qwen": "Qwen (Alibaba)", "ds": "DeepSeek", "gpu": "GPU · 가속기"}
    months = ["1월", "2월", "3월", "4월", "5월", "6월", "7월", "8월", "9월", "10월", "11월", "12월"]
    out = ['<div class="tl-wrap"><div class="tl">']
    out.append('<div class="tl-head"><div class="tl-vendor">벤더</div>' +
               "".join('<div class="tl-m">%s</div>' % m for m in months) + "</div>")
    for row in rows:
        cells = [[] for _ in range(12)]
        for it in row["items"]:
            cells[it["m"] - 1].append(it)
        out.append('<div class="tl-row"><div class="tl-vendor"><span class="dot" style="background:%s"></span>%s</div>' % (row["color"], labels[row["vendor"]]))
        for mi in range(12):
            out.append('<div class="tl-cell">')
            cell_items = sorted(cells[mi], key=lambda x: x["d"])
            ncell = len(cell_items)
            for j, it in enumerate(cell_items):
                frac = min(96, max(4, (it["d"] - 1) / 30 * 100))
                if it["kind"] == "cyber":
                    style = "background:%s;border-radius:2px" % row["color"]
                elif it["kind"] in ("aux", "gated"):
                    style = "background:#fff;border:1.5px solid %s" % row["color"]
                else:
                    style = "background:%s" % row["color"]
                dy = (j - (ncell - 1) / 2.0) * 15
                out.append('<span class="tl-dot" style="left:%s%%;top:calc(50%% + %.0fpx);%s" title="%s · %s"></span>' % (frac, dy, style, it["date"], e(it["name"])))
            out.append("</div>")
        out.append("</div>")
    out.append("</div></div>")
    out.append('<p class="legend">● 실선 = 일반 출시 · ○ 테두리 = 제한·보조 모델(사이버 전용·게이트·음성/오디오/전사 등) · ■ 사각 = 사이버 특화. 점에 마우스를 올리면 이름이 보입니다.</p>')
    return "".join(out)


# ───────────────────────── 표 ─────────────────────────
def release_table(rows, vendor_color, price_mode="usd"):
    h = ['<div class="tbl-scroll"><table><thead><tr>',
         '<th style="width:84px">날짜</th><th style="min-width:250px">모델</th><th style="width:130px">입력 /M</th>',
         '<th style="width:120px">출력 /M</th><th style="width:120px">컨텍스트</th><th style="min-width:220px">대표 벤치마크</th>',
         "</tr></thead><tbody>"]
    for r in rows:
        name = r.get("name")
        sub = []
        if r.get("api_ids") or r.get("api_id"):
            ids = r.get("api_ids") or [r.get("api_id")]
            sub.append("API: " + " · ".join(e(x) for x in ids if x))
        if r.get("params"):
            sub.append(e(r["params"]))
        if r.get("open_weights") is True:
            sub.append("오픈웨이트")
        elif r.get("open_weights") is False:
            sub.append("가중치 비공개")
        if r.get("license"):
            sub.append("라이선스 " + e(r["license"]))
        notes = r.get("notes") or ""
        ctx = short(r.get("context_window") or r.get("context") or "—", 46)
        h.append("<tr>")
        h.append("<td class=\"nowrap\">%s</td>" % date_kr(r.get("release_date") or r.get("date")))
        h.append('<td><div class="mname"><span class="vbar" style="background:%s"></span>%s</div>' % (vendor_color, e(name)))
        if sub:
            h.append('<div class="msub">%s</div>' % " · ".join(sub))
        if notes:
            h.append('<details class="mdet"><summary>메모</summary><div>%s</div></details>' % e(notes))
        h.append("</td>")
        h.append('<td class="nowrap">%s</td>' % money(r.get("price_input_per_mtok_usd") if price_mode == "usd" else r.get("price_in")))
        h.append('<td class="nowrap">%s</td>' % money(r.get("price_output_per_mtok_usd") if price_mode == "usd" else r.get("price_out")))
        h.append('<td class="small">%s</td>' % e(ctx))
        h.append('<td class="small">%s</td>' % bench_line(r.get("benchmarks")))
        h.append("</tr>")
    h.append("</tbody></table></div>")
    return "".join(h)


# ───────────────────────── 소스 ─────────────────────────
def source_list(items, start=1):
    out = ['<ol class="src" start="%d">' % start]
    for s in items:
        url = s.get("url") if isinstance(s, dict) else s
        title = s.get("title") if isinstance(s, dict) else ""
        dom = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
        out.append('<li><a href="%s" target="_blank" rel="noopener">%s</a> <span class="dom">%s</span></li>' %
                   (e(url), e(title or url), e(dom)))
    out.append("</ol>")
    return "".join(out)


# ───────────────────────── 차트 데이터 ─────────────────────────
price_series = [
    {"name": "GPT 플래그십 (출력 $/M)", "color": V["gpt"], "points": [
        ["2026-02-05", "GPT-5.3-Codex", 14], ["2026-03-05", "GPT-5.4", 15],
        ["2026-04-23", "GPT-5.5", 30], ["2026-07-09", "GPT-5.6 Sol", 30],
        ["2026-09-03", "GPT-6 Astra", 50], ["2026-11-17", "GPT-6.2 Astra", 40],
        ["2026-12-11", "GPT-6.3 Astra", 40]]},
    {"name": "Claude Opus (출력 $/M)", "color": V["cla"], "points": [
        ["2026-02-05", "Opus 4.6", 25], ["2026-04-16", "Opus 4.7", 25],
        ["2026-05-28", "Opus 4.8", 25], ["2026-07-24", "Opus 5", 25],
        ["2026-09-22", "Opus 5.5", 20], ["2026-12-21", "Opus 5.6", 20]]},
    {"name": "Claude Fable (출력 $/M)", "color": V["cla"], "dash": True, "points": [
        ["2026-06-09", "Fable 5", 50], ["2026-09-15", "Fable 5.1", 50], ["2026-11-09", "Fable 5.2", 40]]},
    {"name": "DeepSeek (출력 $/M)", "color": V["ds"], "points": [
        ["2026-04-24", "V4-Pro", 3.48], ["2026-08-13", "V4-Pro GA 피크", 3.96],
        ["2026-09-10", "V4.1-Flash 피크", 1.2]]},
    {"name": "Qwen Max (출력 $/M)", "color": V["qwen"], "points": [
        ["2026-05-21", "Qwen3.7-Max", 7.5], ["2026-08-03", "Qwen3.8-Max", 6.0],
        ["2026-11-16", "Qwen4-Max", 4.5]]},
    {"name": "Qwen Flash·소형 (출력 $/M)", "color": V["qwen"], "dash": True, "points": [
        ["2026-07-25", "Qwen3.7-Flash", 0.8], ["2026-08-26", "Qwen3.8-Flash", 0.47],
        ["2026-12-04", "Qwen4-35B-A3B", 0.36]]},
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

bench_metrics = {
    "GPQA Diamond": [
        ["GPT-6.2 Astra", 97.0, V["gpt"], "OpenAI 자사 (max effort)"],
        ["GPT-6.3 Astra", 96.6, V["gpt"], "시스템 카드, no tools"],
        ["Claude Fable 5.2", None, V["cla"], ""],
        ["DeepSeek V4.1-Flash", 90.9, V["ds"], "자사 보고"],
        ["Qwen3.8-Max", 92.8, V["qwen"], "Artificial Analysis"],
        ["Qwen4-35B-A3B", 83.84, V["qwen"], "Red Hat 자체 측정"],
    ],
    "Terminal-Bench (최신 버전)": [
        ["GPT-6.3 Astra (TB 4.1)", 67.3, V["gpt"], ""],
        ["Claude Opus 5.6 (TB 4.1)", 73.0, V["cla"], ""],
        ["Claude Fable 5.2 (TB-Science)", 74.6, V["cla"], "버전 다름"],
        ["DeepSeek V4.1-Flash (TB 2.1)", 90.6, V["ds"], "버전 다름 · 자사 보고"],
        ["Qwen3.8-Max (TB 2.1)", 86.6, V["qwen"], "버전 다름 · 자사 보고"],
    ],
    "SWE-bench Pro": [
        ["Claude Fable 5.2", 93.0, V["cla"], ""],
        ["Claude Opus 5.5", 89.9, V["cla"], ""],
        ["Claude Sonnet 5.5", 81.3, V["cla"], ""],
        ["GPT-5.5", 58.6, V["gpt"], ""],
        ["GPT-5.6 Sol (SWE Pro 아님·참고)", None, V["gpt"], ""],
        ["Qwen3.8-Max", 67.7, V["qwen"], "자사 보고"],
        ["Qwen3.8-Flash-Next", 62.5, V["qwen"], "오픈웨이트"],
    ],
    "HLE (도구 사용 포함)": [
        ["Claude Fable 5.2", 74.2, V["cla"], ""],
        ["Claude Opus 5.5", 67.7, V["cla"], ""],
        ["GPT-6 Astra", 52.1, V["gpt"], "5.4 Pro 기준 — 참고"],
        ["DeepSeek V4.1-Flash", 63.9, V["ds"], "자사 보고"],
        ["Qwen3.8-Max", 41.4, V["qwen"], "Qwen3.7-Max 기준"],
        ["DeepSeek V4-Pro (no tools)", 42.7, V["ds"], "자사 보고"],
    ],
}

gpu_bars = {
    "HBM 용량 (GB)": [
        ["MetaX C588", 128, V["gpu"]], ["Trainium3", 144, V["gpu"]], ["TPU v7 Ironwood", 192, V["gpu"]],
        ["Maia 200", 216, V["gpu"]], ["Ascend 950PR", 112, V["gpu"]], ["MI355X", 288, V["gpu"]],
        ["MI455X", 432, V["gpu"]], ["GB300", 288, V["gpu"]], ["Rubin VR200", 288, V["gpu"]],
        ["TPU 8i", 288, V["gpu"]], ["Maia 300", 288, V["gpu"]],
    ],
    "HBM 대역폭 (TB/s)": [
        ["GB300", 8, V["gpu"]], ["TPU v7 Ironwood", 7.38, V["gpu"]], ["Maia 200", 7, V["gpu"]],
        ["Trainium3", 4.9, V["gpu"]], ["MI355X", 8, V["gpu"]], ["MI455X", 23.3, V["gpu"]],
        ["Rubin VR200", 22, V["gpu"]], ["Maia 300", 18, V["gpu"]], ["Ascend 950PR", 1.4, V["gpu"]],
    ],
    "FP4 밀집 성능 (PFLOPS)": [
        ["Ascend 950PR", 1.56, V["gpu"]], ["Maia 200", 10, V["gpu"]], ["MI355X", 10.1, V["gpu"]],
        ["GB300", 15, V["gpu"]], ["Rubin VR200", 35, V["gpu"]], ["MI455X", 40.3, V["gpu"]],
    ],
}

gpu_table_rows = []
for c in gpu["chips"]:
    sp = c.get("specs") or {}
    spec_txt = " · ".join("%s=%s" % (k, v) for k, v in list(sp.items())[:5])
    gpu_table_rows.append({
        "name": c["name"], "vendor": c["vendor"], "date": c.get("date"),
        "spec": spec_txt, "price": c.get("price_usd"), "notes": c.get("notes", ""),
    })

DATA = {
    "priceSeries": price_series,
    "costBars": cost_bars,
    "benchMetrics": bench_metrics,
    "gpuBars": gpu_bars,
}

# ───────────────────────── 통계 ─────────────────────────
n_gpt = len(gpt["releases"])
n_cla = len(cla["releases"])
n_cn = len(qwen) + len(deepseek)
n_chip = len(gpu["chips"])
themes_gpt = gpt.get("themes", [])
themes_cla = cla.get("themes", [])
themes_gpu = gpu.get("trends", [])
price_notes = cn.get("price_notes", [])
status_notes = cn.get("status_notes", [])

# ───────────────────────── HTML 조립 ─────────────────────────
CSS = """
:root{
  --paper:#faf9f5; --panel:#ffffff; --ink:#17191d; --muted:#5c6672; --line:#dde1e6; --soft:#f1f0ec;
  --gpt:#0b6e63; --cla:#a8531b; --qwen:#5b3fa8; --ds:#1d4ed8; --gpu:#3f4a5a;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);
  font-family:-apple-system,"Segoe UI","Noto Sans KR","Helvetica Neue",Arial,sans-serif;
  font-size:15px;line-height:1.68;}
.wrap{max-width:1120px;margin:0 auto;padding:0 22px}
header.top{position:sticky;top:0;z-index:20;background:var(--paper);border-bottom:1px solid var(--line)}
header.top .wrap{display:flex;align-items:center;gap:18px;height:52px}
header.top .brand{font-weight:700;letter-spacing:-0.01em;white-space:nowrap}
header.top nav{display:flex;gap:14px;flex-wrap:wrap;font-size:13px}
header.top nav a{color:var(--muted);text-decoration:none}
header.top nav a:hover{color:var(--ink);text-decoration:underline}
h1{font-family:Georgia,"Times New Roman","Noto Serif KR",serif;font-size:38px;line-height:1.22;letter-spacing:-0.02em;margin:34px 0 10px}
.sub{color:var(--muted);font-size:16px;margin:0 0 6px}
.meta{color:var(--muted);font-size:13px;margin:0 0 22px}
h2{font-family:Georgia,"Times New Roman","Noto Serif KR",serif;font-size:26px;letter-spacing:-0.01em;margin:64px 0 4px;padding-top:14px;border-top:1px solid var(--ink)}
h2 .num{color:var(--muted);font-size:15px;font-family:-apple-system,"Segoe UI",sans-serif;margin-right:10px;vertical-align:middle}
h3{font-size:17px;margin:30px 0 8px}
h4{font-size:14px;margin:18px 0 6px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
p{margin:10px 0}
.lead{font-size:16px}
.small{font-size:12.5px;line-height:1.55}
.muted{color:var(--muted)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0 6px}
.stat{border:1px solid var(--line);background:var(--panel);padding:14px 16px}
.stat b{display:block;font-size:26px;font-family:Georgia,serif;line-height:1.1}
.stat span{font-size:12.5px;color:var(--muted)}
.card{border:1px solid var(--line);background:var(--panel);padding:16px 18px;margin:14px 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.keypoint{border-left:3px solid var(--ink);padding:2px 0 2px 14px;margin:14px 0}
.tbl-scroll{overflow-x:auto;margin:12px 0 6px;border-top:1px solid var(--ink);border-bottom:1px solid var(--line)}
table{border-collapse:collapse;width:100%;min-width:1060px;font-size:13.5px;background:var(--panel)}
th{text-align:left;font-size:11.5px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);
   font-weight:600;padding:8px 10px;border-bottom:1px solid var(--line);white-space:nowrap;vertical-align:bottom}
td{padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:none}
.nowrap{white-space:nowrap}
.mname{font-weight:650}
.vbar{display:inline-block;width:3px;height:13px;margin-right:8px;vertical-align:-1px}
.msub{font-size:11.5px;color:var(--muted);margin:2px 0 0 11px}
.mdet{margin:3px 0 0 11px;font-size:11.5px;color:var(--muted)}
.mdet summary{cursor:pointer}
.mdet div{margin-top:4px}
.legend{font-size:12px;color:var(--muted);margin-top:6px}
.tl-wrap{overflow-x:auto;margin:16px 0 4px}
.tl{min-width:940px}
.tl-head,.tl-row{display:grid;grid-template-columns:150px repeat(12,1fr);align-items:stretch}
.tl-head{border-bottom:1px solid var(--ink);font-size:11.5px;color:var(--muted);padding-bottom:4px}
.tl-m{text-align:center;white-space:nowrap}
.tl-vendor{font-size:12.5px;font-weight:600;padding:6px 8px 6px 0;display:flex;align-items:center;gap:7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tl-row{border-bottom:1px solid var(--line);min-height:44px}
.tl-cell{position:relative;border-left:1px solid var(--line)}
.tl-cell:last-child{border-right:1px solid var(--line)}
.tl-dot{position:absolute;top:50%;width:9px;height:9px;margin-top:-4.5px;margin-left:-4.5px;border-radius:50%;cursor:help}
.dot{width:9px;height:9px;border-radius:50%;display:inline-block;flex:0 0 9px}
.chart{width:100%;background:var(--panel);border:1px solid var(--line);padding:12px 14px 8px;margin:12px 0}
.chart svg{width:100%;height:auto;display:block}
.chart .cap{font-size:12px;color:var(--muted);margin:2px 0 8px}
.controls{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:8px 0}
.tag{display:inline-block;font-size:11px;padding:1px 6px;border:1px solid var(--line);border-radius:3px;color:var(--muted);margin-right:4px}
select{font:inherit;font-size:13px;padding:4px 8px;border:1px solid var(--line);background:var(--panel);border-radius:3px}
ul.tight{margin:8px 0;padding-left:20px}
ul.tight li{margin:6px 0}
ol.src{font-size:12.5px;line-height:1.6;padding-left:22px;columns:2;column-gap:28px}
ol.src li{break-inside:avoid;margin-bottom:5px}
ol.src a{color:var(--ink)}
.dom{color:var(--muted);font-size:11px}
footer{margin:70px 0 40px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:12.5px}
@media (max-width:820px){
  .stats{grid-template-columns:repeat(2,1fr)}
  .grid2,.grid3{grid-template-columns:1fr}
  h1{font-size:29px}
  ol.src{columns:1}
  header.top .wrap{height:auto;padding:8px 0;flex-wrap:wrap}
}
"""

JS = r"""
const DATA = __DATA__;

function svg(tag, attrs, kids){
  const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const k in (attrs||{})) el.setAttribute(k, attrs[k]);
  for (const c of (kids||[])) el.appendChild(typeof c === 'string' ? document.createTextNode(c) : c);
  return el;
}

/* ── 라인 차트 (로그 y축) ── */
function drawLines(box, series, opts){
  opts = opts || {};
  const W = 1000, H = 300, L = 58, R = 210, T = 16, B = 34;
  const lines = [];
  let minDate = Infinity, maxDate = -Infinity, minV = Infinity, maxV = -Infinity;
  series.forEach(s => s.points.forEach(p => {
    const t = Date.parse(p[0]); if (t < minDate) minDate = t; if (t > maxDate) maxDate = t;
    const v = p[2]; if (v < minV) minV = v; if (v > maxV) maxV = v;
  }));
  const pad = 3; minDate -= 6*864e5; maxDate += 6*864e5;
  const lo = Math.floor(Math.log10(minV)) - 0.15, hi = Math.ceil(Math.log10(maxV)) + 0.15;
  const x = t => L + (t - minDate) / (maxDate - minDate) * (W - L - R);
  const y = v => T + (1 - (Math.log10(v) - lo) / (hi - lo)) * (H - T - B);
  // grid
  for (let p = Math.ceil(lo); p <= Math.floor(hi); p++){
    const val = Math.pow(10, p), yy = y(val);
    lines.push(svg('line', {x1:L, x2:W-R, y1:yy, y2:yy, stroke:'#e6e8eb', 'stroke-width':1}));
    lines.push(svg('text', {x:L-8, y:yy+4, 'text-anchor':'end', 'font-size':11, fill:'#5c6672'}, ['$'+val]));
  }
  // months ticks
  for (let m = 0; m < 12; m++){
    const t = Date.UTC(2026, m, 1), xx = x(t);
    lines.push(svg('line', {x1:xx, x2:xx, y1:T, y2:H-B, stroke:'#f0f1f3', 'stroke-width':1}));
    lines.push(svg('text', {x:xx+3, y:H-14, 'font-size':11, fill:'#5c6672'}, [(m+1)+'월']));
  }
  // series
  let legendY = T + 6;
  series.forEach(s => {
    const pts = s.points.map(p => [x(Date.parse(p[0])), y(p[2]), p]);
    lines.push(svg('polyline', {points: pts.map(p => p[0]+','+p[1]).join(' '), fill:'none',
      stroke: s.color, 'stroke-width': 2.2, 'stroke-dasharray': s.dash ? '6 4' : 'none'}));
    pts.forEach(p => {
      const c = svg('circle', {cx:p[0], cy:p[1], r:4, fill:'#fff', stroke:s.color, 'stroke-width':2});
      c.appendChild(svg('title', {}, [p[2][0] + ' · ' + p[2][1] + ' — $' + p[2][2] + '/M']));
      lines.push(c);
    });
    const key = svg('line', {x1:W-R+14, x2:W-R+34, y1:legendY, y2:legendY, stroke:s.color, 'stroke-width':2.2,
      'stroke-dasharray': s.dash ? '5 3' : 'none'});
    lines.push(key);
    const lastVal = s.points[s.points.length-1][2];
    lines.push(svg('text', {x:W-R+40, y:legendY+4, 'font-size':11.5, fill:'#17191d'}, [s.name.replace(' (출력 $/M)','') + '  $' + lastVal]));
    legendY += 20;
  });
  return svg('svg', {viewBox:'0 0 '+W+' '+H, role:'img'}, lines);
}

/* ── 수평 막대 (선택: 로그) ── */
function drawBars(box, items, opts){
  opts = opts || {};
  const log = !!opts.log, pct = !!opts.pct;
  const rows = items.filter(d => d[1] !== null && d[1] !== undefined);
  const n = rows.length;
  const W = 1000, rowH = 30, L = 210, R = 250, T = 8, B = 26;
  const H = T + n*rowH + B;
  const maxV = Math.max(...rows.map(r => r[1]));
  const scale = v => {
    if (pct) return v/100;
    return log ? (Math.log10(v) - Math.log10(opts.min||0.08)) / (Math.log10(maxV) - Math.log10(opts.min||0.08)) : v/maxV;
  };
  const kids = [];
  const plotW = W - L - R;
  rows.forEach((r, i) => {
    const yy = T + i*rowH;
    kids.push(svg('text', {x:L-10, y:yy+rowH/2+4, 'text-anchor':'end', 'font-size':12.5, fill:'#17191d'}, [r[0]]));
    const w = Math.max(1.5, Math.min(1, scale(r[1])) * plotW);
    const bar = svg('rect', {x:L, y:yy+6, width:w, height:rowH-12, fill:r[2] || '#3f4a5a'});
    kids.push(bar);
    const label = (pct ? (r[1] + '%') : (opts.money ? '$' + r[1] : r[1] + (opts.unit||''))) + (r[3] ? '  ·  ' + r[3] : '');
    kids.push(svg('text', {x:L+w+8, y:yy+rowH/2+4, 'font-size':11.5, fill:r[2]||'#17191d', 'font-weight':600}, [label]));
    if (i < n-1) kids.push(svg('line', {x1:L, x2:W-R, y1:yy+rowH, y2:yy+rowH, stroke:'#f0f1f3'}));
  });
  return svg('svg', {viewBox:'0 0 '+W+' '+H, role:'img'}, kids);
}

/* ── 비용 비교: 입력·출력 쌍 ── */
function drawCost(box, rows){
  const W = 1000, rowH = 42, L = 190, R = 150, T = 14, B = 26;
  const H = T + rows.length*rowH + B;
  const lo = Math.log10(0.045), hi = Math.log10(60);
  const plotW = W - L - R;
  const x = v => L + (Math.log10(v) - lo) / (hi - lo) * plotW;
  const kids = [];
  for (let p = -1; p <= 2; p++){
    const v = Math.pow(10, p), xx = x(v);
    kids.push(svg('line', {x1:xx, x2:xx, y1:T-4, y2:H-B+4, stroke:'#e6e8eb'}));
    kids.push(svg('text', {x:xx, y:H-8, 'text-anchor':'middle', 'font-size':11, fill:'#5c6672'}, ['$'+v+'/M']));
  }
  rows.forEach((r, i) => {
    const yy = T + i*rowH;
    kids.push(svg('text', {x:L-10, y:yy+17, 'text-anchor':'end', 'font-size':12.5, fill:'#17191d'}, [r.name]));
    kids.push(svg('rect', {x:L, y:yy+4, width:Math.max(1.5, x(r.cin)-L), height:11, fill:r.c}));
    kids.push(svg('rect', {x:L, y:yy+19, width:Math.max(1.5, x(r.cout)-L), height:11, fill:r.c, opacity:0.55}));
    kids.push(svg('text', {x:W-R+10, y:yy+15, 'font-size':11.5, fill:'#17191d'}, ['입력 $'+r.cin]));
    kids.push(svg('text', {x:W-R+10, y:yy+31, 'font-size':11.5, fill:'#5c6672'}, ['출력 $'+r.cout]));
  });
  return svg('svg', {viewBox:'0 0 '+W+' '+H, role:'img'}, kids);
}

function mount(id, node){
  const box = document.getElementById(id);
  if (!box) return;
  box.innerHTML = '';
  box.appendChild(node);
}

mount('chart-price', drawLines('', DATA.priceSeries));
mount('chart-cost', drawCost('', DATA.costBars));

function mountBench(name){
  mount('chart-bench', drawBars('', DATA.benchMetrics[name], {pct:true}));
}
const benchSel = document.getElementById('bench-select');
if (benchSel){
  Object.keys(DATA.benchMetrics).forEach(k => {
    const o = document.createElement('option'); o.value = k; o.textContent = k; benchSel.appendChild(o);
  });
  benchSel.addEventListener('change', () => mountBench(benchSel.value));
  mountBench(benchSel.value);
}
function mountGpu(name){
  const cfg = name.indexOf('FP4') >= 0 ? {unit:' PF'} : (name.indexOf('TB/s') >= 0 ? {unit:' TB/s'} : {unit:' GB'});
  mount('chart-gpu', drawBars('', DATA.gpuBars[name], cfg));
}
const gpuSel = document.getElementById('gpu-select');
if (gpuSel){
  Object.keys(DATA.gpuBars).forEach(k => {
    const o = document.createElement('option'); o.value = k; o.textContent = k; gpuSel.appendChild(o);
  });
  gpuSel.addEventListener('change', () => mountGpu(gpuSel.value));
  mountGpu(gpuSel.value);
}
"""

bench_select = '<div class="controls"><label class="small muted">벤치마크 선택</label><select id="bench-select"></select></div>'
gpu_select = '<div class="controls"><label class="small muted">지표 선택</label><select id="gpu-select"></select></div>'

themes_html = lambda items: '<ul class="tight">' + "".join('<li>%s</li>' % e(clean_theme(t)) for t in items) + "</ul>"

body = f"""
<header class="top"><div class="wrap">
  <div class="brand">2026 AI 연대기</div>
  <nav>
    <a href="#timeline">타임라인</a>
    <a href="#gpt">OpenAI</a>
    <a href="#claude">Anthropic</a>
    <a href="#cn">Qwen · DeepSeek</a>
    <a href="#compare">비용·성능</a>
    <a href="#gpu">GPU</a>
    <a href="#sources">출처</a>
  </nav>
</div></header>

<main class="wrap">
  <h1>2026년 AI 모델 연대기</h1>
  <p class="sub">2026년 1월 1일부터 12월 24일까지 — GPT, Claude(Opus · Fable · Mythos), Qwen, DeepSeek, 그리고 GPU의 1년</p>
  <p class="meta">수집일 2026-12-24 · 공식 발표·가격표·시스템 카드·제3자 트래커 교차 확인, 확인되지 않은 값은 “—” 표기</p>

  <div class="stats">
    <div class="stat"><b>{n_gpt}</b><span>OpenAI 모델 릴리스<br>(가격·스펙 문서 공개분)</span></div>
    <div class="stat"><b>{n_cla}</b><span>Anthropic 릴리스<br>(Opus 4.6 → Opus 5.6)</span></div>
    <div class="stat"><b>{n_cn}</b><span>Qwen · DeepSeek 항목<br>(보충 조사 반영)</span></div>
    <div class="stat"><b>{n_chip}</b><span>GPU · 가속기 항목<br>(NVIDIA~중국 계열)</span></div>
  </div>

  <div class="keypoint lead">
    한 해의 방향을 세 문장으로: <b>가격은 프리미엄과 인하가 동시에 달렸고</b> — GPT-6 Astra는 출력 $50, Cyber 모델은 $200까지 올랐지만 GPT-6.1 Terra $5·Haiku 5.5 $0.50 같은 라인도 같이 늘었다. <b>컨텍스트는 1M 토큰이 표준이 됐고</b>, 모든 프런티어 모델이 2026년에 1M 창과 128K 출력을 기본으로 삼았다. <b>경쟁 축은 토큰에서 에이전트로 옮겨갔다</b> — SWE-bench Pro·Terminal-Bench·OSWorld, 마지막 날의 Opus 5.6/6.3 Astra까지 모든 헤드라인 벤치마크가 “얼마나 오래 스스로 일하는가”를 물었다.
  </div>

  <h2><span class="num">01</span>한 장의 타임라인</h2>
  <p>다섯 줄로 2026년 전체를 내려다본다. 점 하나가 릴리스 하나다. OpenAI와 Anthropic은 한 달에 하나 이상씩 냈고, Qwen은 4개월에 세 세대를 넘어갔으며, GPU 줄은 CES 2026(Rubin)에서 시작해 12월 Trainium4·Moore Threads 2만 장 클러스터까지 이어진다.</p>
  {render_timeline(tl_rows())}

  <h2 id="gpt"><span class="num">02</span>OpenAI — GPT-5.3에서 GPT-6.3 Astra까지</h2>
  <p class="lead">2026년 OpenAI는 51개 모델을 냈다는 집계(Fortune)가 있을 만큼 릴리스가 잦았다. 구조적으로는 세 번의 이름 재편이 눈에 띈다: <b>GPT-5.6에서 Sol(플래그십)/Terra(균형)/Luna(최저가)</b> 3계층이 생겼고, <b>GPT-6에서 Astra</b>가 그 위에 올라갔으며, <b>Cyber(Daybreak Red)</b> 라인이 별도 사다리를 탔다.</p>

  <h3>주력 모델</h3>
  {release_table(gpt_main, V["gpt"])}

  <h3>Cyber · 보조 모델</h3>
  <p class="small muted">Cyber 계열은 보안 검증 팀·Daybreak Red 승인 고객 전용. 가격은 텍스트 기준 $/1M 토큰이며 컨텍스트 초과분은 OpenAI 가격표 기준으로 2배(입력)·1.5배(출력) 과금.</p>
  {release_table(gpt_aux, V["gpt"])}

  <h3>연간 흐름</h3>
  {themes_html(themes_gpt)}

  <h2 id="claude"><span class="num">03</span>Anthropic — Opus, 그리고 새 최상위 <span style="color:var(--cla)">Fable</span></h2>
  <p class="lead">질문의 “Fable”은 Opus의 변형이 아니라 <b>Opus 위에 새로 생긴 최상위 티어</b>다. 2026년 라인업은 Haiku → Sonnet → Opus → <b>Fable</b>(일반 공개) → <b>Mythos</b>(Fable과 동일 가중치, 안전장치 완화, 검증 조직 전용) 순서로 재편됐다. Fable 5는 2026-06-09에 나왔고 같은 해 Fable 5.1(9/15)·Fable 5.2(11/09)로 이어졌다.</p>

  <div class="grid2">
    <div class="card"><h4>Fable 5.2 / Mythos 5.2 (2026-11-09)</h4>
      <div class="small">$8 / $40 per 1M (5.1의 $10/$50에서 인하, 캐시 읽기 $0.20). 1M 컨텍스트 · 128K 출력 · fast 모드 $16/$80.</div>
      <div class="small" style="margin-top:8px">SWE-bench Pro <b>93.0</b> · SWE-bench Multilingual <b>96.6</b> · HLE(도구) <b>74.2</b> · OSWorld 2.1 partial <b>89.3</b> · Terminal-Bench-Science <b>74.6</b></div>
    </div>
    <div class="card"><h4>Opus 5.6 / Sonnet 5.6 (2026-12-21)</h4>
      <div class="small">$4 / $20 per 1M. Opus 5.5(9/22)에서 사상 처음 Opus 가격이 $5/$25 → $4/$20로 내려왔다.</div>
      <div class="small" style="margin-top:8px">Opus 5.6: FrontierCode 2.0 <b>57.6</b> · Terminal-Bench 4.1 <b>73.0</b> · AA Intelligence Index v5.1 <b>65</b> · OSWorld 2.1 offline <b>89.9</b>. 같은 날 SWE-bench Verified가 오염 문제로 시스템 카드에서 은퇴했다.</div>
    </div>
  </div>

  <h3>Opus 계열 — 무게중심</h3>
  {release_table([r for r in cla_active if r["name"].startswith("Claude Opus")], V["cla"])}
  <h3>Fable · Mythos 계열</h3>
  {release_table([r for r in cla_active if "Fable" in r["name"] or "Mythos" in r["name"]], V["cla"])}
  <h3>Sonnet · Haiku</h3>
  {release_table([r for r in cla_active if r["name"].startswith("Claude Sonnet") or r["name"].startswith("Claude Haiku")], V["cla"])}

  <h3>연간 흐름</h3>
  {themes_html(themes_cla)}

  <h2 id="cn"><span class="num">04</span>중국 — Qwen과 DeepSeek</h2>
  <p class="lead">2026년 중국 프런티어 랩의 공통 특징은 <b>1M 컨텍스트의 표준화</b>, <b>오픈웨이트 기본값</b>, 그리고 <b>출력 단가 1/16~1/40</b>의 가격 경쟁이었다. Qwen은 Qwen3.5(2월) → 3.6(4월) → 3.7(5~7월) → 3.8(8~9월) → Qwen4(11~12월)로 10개월에 다섯 번 세대를 넘기며 Max를 제외한 대부분을 오픈웨이트로 냈고(Qwen3.8-Max조차 가중치를 공개), DeepSeek은 V4 프리뷰(4/24) → V4-Flash GA(7/31) → V4-Pro GA(8/13) → V4.1-Flash(9/10) → 스냅샷 1017·1214로 다듬었다. DeepSeek-R2/V5는 2026년에 나오지 않았다.</p>

  <h3>Qwen (Alibaba)</h3>
  {release_table(qwen, V["qwen"], price_mode="cn")}
  <h3>DeepSeek</h3>
  {release_table(deepseek, V["ds"], price_mode="cn")}
  <h3>가격의 구조</h3>
  {themes_html(price_notes)}
  {('<h4>그 밖의 중국 랩 (2026)</h4><div class="tbl-scroll"><table><thead><tr><th style="width:86px">날짜</th><th style="width:170px">랩</th><th>모델 · 가격 메모</th></tr></thead><tbody>' + ''.join('<tr><td class="small nowrap">%s</td><td class="small">%s</td><td class="small"><b>%s</b> — %s</td></tr>' % (e(str(o.get('date',''))[:10]), e(o.get('lab','')), e(o.get('model','')), e(o.get('price_note',''))) for o in other_zh) + '</tbody></table></div>') if other_zh else ''}

  {(('<div class="card"><h4>기록해 둘 것</h4>' + themes_html(status_notes) + '</div>') if status_notes else '')}
  <h2 id="compare"><span class="num">05</span>비용과 성능 — 연말 기준</h2>
  <h3>플래그십 단가 추이 (로그 눈금)</h3>
  <div class="chart" id="chart-price"></div>
  <p class="small muted">출력 단가 $/1M 토큰. OpenAI는 5.4→5.5에서 두 배로 올랐다가 6.2 Astra에서 20% 내려왔고, Anthropic은 Opus를 25→20으로, Fable을 50→40으로 내렸다. DeepSeek·Qwen은 같은 기간 한 자릿수 달러를 유지했다.</p>

  <h3>12월 시점 API 단가 비교</h3>
  <div class="chart" id="chart-cost"></div>
  <p class="small muted">진한 막대 = 입력, 옅은 막대 = 출력 ($/1M 토큰, 로그 눈금). DeepSeek은 피크/오프피크 이중 가격(출력 $1.20/$0.60)이라 피크 기준으로 표기. GPT-6.1 Terra($1/$5)와 Claude Haiku 5.5($0.10/$0.50)는 같은 계열 안에서의 저가 라인.</p>

  <h3>벤치마크 비교</h3>
  {bench_select}
  <div class="chart" id="chart-bench"></div>
  <p class="small muted">벤치마크 버전이 모델마다 다르다(Terminal-Bench 2.1 vs 4.0 vs 4.1). 같은 이름이라도 자사 보고와 제3자 측정이 섞여 있으며, 표본이 하나뿐인 항목은 경향으로만 읽어야 한다. Claude Opus 5.6은 이 비교에서 GPQA·SWE-bench Pro 공개값이 없어 차트에서 빠진다.</p>

  <div class="card">
    <h4>2026년을 관통한 세 가지</h4>
    <ul class="tight">
      <li><b>1M 컨텍스트 + 128K 출력이 표준.</b> Anthropic은 Opus 4.6(2월)에서 처음 Opus에 1M을 열었고, OpenAI는 GPT-5.4(3월)부터, 중국 랩은 Qwen3.8·DeepSeek V4 계열 전 모델이 1M을 채택했다.</li>
      <li><b>“reasoning”은 모드가 아니라 다이얼이 됐다.</b> Anthropic의 adaptive thinking·effort 단계(high → xhigh → max), OpenAI의 reasoning-effort, DeepSeek의 low/high/max가 같은 방향.</li>
      <li><b>에이전트 스캐폴딩이 제품.</b> Claude Code(서브에이전트 수백~1,000개 조율), Codex 앱, DevDay 2026(Ultrafast·플러그인), 그리고 양사의 “persistent mode”(수시간 자율 작업).</li>
    </ul>
  </div>

  <h2 id="gpu"><span class="num">06</span>GPU — Rubin, HBM4, 그리고 전력</h2>
  <p class="lead">2026년은 칩 이름의 해가 아니라 <b>랙과 메모리의 해</b>였다. NVIDIA는 CES 2026에서 Vera Rubin(NVL72, $7.8M·20.7TB HBM4)을 공개하고 GTC에서 Groq 3 LPX로 decode를 분리했으며, AMD는 MI455X·Helios로 432GB HBM4를 앞세웠다. 메모리 가격 급등이 시스템 원가의 25%를 차지하면서 소비자 GPU(RTX 50 SUPER)는 아예 취소됐다.</p>

  {gpu_select}
  <div class="chart" id="chart-gpu"></div>
  <p class="small muted">2026년에 발표·출시된 주요 데이터센터 가속기의 공개 스펙 기준. 값이 공개되지 않은 칩은 제외했다(Training·랙 단위 항목 포함).</p>

  <h3>가속기 목록</h3>
  <div class="tbl-scroll"><table><thead><tr><th style="width:130px">시점</th><th>제품</th><th>벤더</th><th>핵심 스펙</th></tr></thead><tbody>
  {''.join('<tr><td class="small">%s</td><td><div class="mname">%s</div>%s</td><td class="small nowrap">%s</td><td class="small">%s</td></tr>' % (e(r['date']), e(r['name']), ('<div class="msub">%s</div>' % e(r['price'])) if r['price'] else '', e(r['vendor']), e(r['spec'])) for r in gpu_table_rows)}
  </tbody></table></div>

  <h3>추세</h3>
  {themes_html(themes_gpu)}

  <h2 id="sources"><span class="num">07</span>출처</h2>
  <h4>OpenAI</h4>
  {source_list(gpt.get("sources", []))}
  <h4>Anthropic</h4>
  {source_list(cla.get("sources", []))}
  <h4>Qwen · DeepSeek</h4>
  {source_list(cn.get("sources", []))}
  <h4>GPU · 가속기</h4>
  {source_list(gpu.get("sources", []))}

  <footer>
    <p><b>2026 AI 모델 연대기</b> · 작성 2026-12-25 · 데이터는 각 절의 출처에서 수집했으며, 가격은 공개 가격표의 텍스트 모델 기준(이미지·오디오 입력은 별도 단가)입니다.</p>
    <p>값이 비어 있거나 “—”, “unknown”으로 남은 항목은 공개 자료로 확인하지 못한 것입니다. 자사 보고 벤치마크와 제3자 측정은 본문에 구분해 표기했습니다. 이 문서는 개인 조사·정리이며 투자나 구매 판단의 근거가 아닙니다.</p>
  </footer>
</main>
"""

html_doc = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2026 AI 모델 연대기 — GPT · Claude · Qwen · DeepSeek · GPU</title>
<meta name="description" content="2026년 1월부터 12월까지 GPT, Claude(Opus·Fable·Mythos), Qwen, DeepSeek 모델의 타임라인·성능·비용과 GPU 가속기 추세를 정리한 리포트">
<style>{CSS}</style>
</head>
<body>
{body}
<script>
{JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False))}
</script>
</body>
</html>
"""

out = os.path.join(BASE, "index.html")
open(out, "w", encoding="utf-8").write(html_doc)
print("wrote", out, len(html_doc), "bytes")

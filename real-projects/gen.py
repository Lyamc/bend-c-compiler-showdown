#!/usr/bin/env python3
"""Generate the Real Projects infographic from the recorded benchmark results."""
import csv
import html as html_lib
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent

TARGETS = [
    ("sdf-focus", "bend-sdf-ui", "focus_clip", "-O3", "run checks"),
    ("sdf-depth3d", "bend-sdf-ui", "depth3d", "-O3", "run checks"),
    ("bfin-cli", "bfin", "CLI", "-O3", "usage message"),
    ("bscada-check", "bscada", "check", "-O3", "self-check"),
    ("bcbas-cli", "bcbas", "CLI linter", "-O3", "lint 12 synthetic programs"),
    ("bcbas-test", "bcbas", "test suite", "-O3", "run test suite"),
    ("bplay-engine", "bplay", "engine", "-O0", "steady state: 2000 repeats"),
    ("bplay-engine", "bplay", "engine", "-O1", "steady state: 2000 repeats"),
    ("bscada-serve", "bscada", "serve", "-O0", "startup to HTTP 200"),
    ("bfin-main", "bfin", "main (65 MB C)", "-O0", "not run"),
    ("bread-ui", "bread", "Windows UI", "-O1", "GUI, not timed"),
]
EXTRA = {
    "bcbas-cli": "bcbas-cli lint-synth-dir",
    "bcbas-test": "bcbas-test suite",
    "bscada-serve": "bscada-serve startup",
}

records = {}
for p in sorted(BASE.glob("results-*.csv")):
    # Keep the original measurements as history; the v2 files supersede them.
    if p.name in ("results-bplay-v2.csv", "results-bplay.csv", "results-bread.csv"):
        continue
    with p.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            records[(r["target"], r["optimization"], r["compiler"], r["phase"])] = r

smoke = {}
with (BASE / "results-bplay-v2.csv").open(newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["variant"] == "before":
            continue
        comp = "ftlc" if r["compiler"] in ("ftlc", "ftlc-win32") else r["compiler"]
        r = dict(r, target="bplay-engine", compiler=comp, status="ok")
        if r["phase"] == "execute":
            assert r["verified"] == "True"
            if r["workload"].startswith("bench_real smoke"):
                smoke[(r["optimization"], comp)] = float(r["median_seconds"])
                continue
            assert r["workload"].startswith("2000 repeats")
        records[(r["target"], r["optimization"], comp, r["phase"])] = r

extra = {r["label"]: r for r in json.loads((BASE / "runtime-extra.json").read_text(encoding="utf-8-sig"))}

def runtime(t, opt, comp):
    if t in EXTRA:
        r = extra[f"{EXTRA[t]} {comp}"]
        assert r["status"] == "ok"
        return float(r["median"])
    r = records.get((t, opt, comp, "execute"))
    if r:
        assert r["status"] == "ok" and r["verified"] == "True"
        return float(r["median_seconds"])
    return None

rows = []
for t, name, sub, opt, label in TARGETS:
    f = records[(t, opt, "ftlc", "compile")]
    c = records[(t, opt, "clang", "compile")]
    ok = f["status"] == "ok"
    rows.append(dict(
        name=name, sub=sub, opt=opt, label=label, ok=ok,
        shim=name in ("bread", "bplay"),
        fc=float(f["median_seconds"]) if ok else None,
        cc=float(c["median_seconds"]),
        fr=float(f["peak_working_set_mib"]) if ok else None,
        cr=float(c["peak_working_set_mib"]),
        fs=int(f["size_bytes"]) if ok else None,
        cs=int(c["size_bytes"]),
        frt=runtime(t, opt, "ftlc"), crt=runtime(t, opt, "clang"),
    ))

built = [r for r in rows if r["ok"]]
ran = [r for r in rows if r["frt"] is not None and r["crt"] is not None]
speeds = [r["cc"] / r["fc"] for r in built]
mn, mx = min(speeds), max(speeds)
geo = math.exp(sum(math.log(s) for s in speeds) / len(speeds))
total_f = sum(r["fc"] for r in built)
total_c = sum(r["cc"] for r in built)
rt_geo = math.exp(sum(math.log(r["crt"] / r["frt"]) for r in ran) / len(ran))
rt_faster = sum(r["crt"] / r["frt"] >= 1.10 for r in ran)
rt_slower = sum(r["crt"] / r["frt"] <= 0.90 for r in ran)
rt_close = len(ran) - rt_faster - rt_slower
smaller = sum(r["fs"] < r["cs"] for r in built)
larger = sum(r["fs"] > r["cs"] for r in built)
size_changes = [((r["fs"] / r["cs"]) - 1) * 100 for r in built]

def esc(s):
    return html_lib.escape(str(s))

def kib(b):
    return f"{b / 1024:,.0f}"

def ms(s):
    v = s * 1000
    return f"{v:.0f}" if v >= 150 else f"{v:.1f}"

body = ""
max_compile = 60
for r in rows:
    fc, cc = r["fc"], r["cc"]
    fw = max(1.2, fc / max_compile * 100) if r["ok"] else 0
    cw = cc / max_compile * 100
    if r["ok"]:
        pct = (r["fs"] / r["cs"] - 1) * 100
        size_txt = f"{abs(pct):.1f}% " + ("smaller" if pct < 0 else "larger")
        size_cls = "good" if pct < 0 else "warn"
        size = f'<b class="ftlc">{kib(r["fs"])}</b> / {kib(r["cs"])}<span class="sl {size_cls}">{size_txt}</span>'
        ratio = r["fr"] / r["cr"]
        ram = f'<b class="ftlc">{r["fr"]:,.0f}</b> / {r["cr"]:,.0f}<span class="sl">{ratio:.2f}× Clang</span>'
        speed = f'<div class="sx">{cc / fc:.1f}×</div>'
        ftxt = f"{fc:.2f} s" if fc >= 0.1 else f"{fc:.3f} s"
        if fc < 1:
            ftxt = f"{fc:.3f} s"
    else:
        raise RuntimeError(f'FTLC build failed: {r["name"]}')

    if r["frt"] is not None:
        f, c = r["frt"], r["crt"]
        m = max(f, c)
        ratio = c / f
        if ratio >= 1.10:
            badge = f'<span class="wl-badge">FTLC {ratio:.2f}× faster</span>'
        elif ratio <= 0.90:
            badge = f'<span class="wl-badge slow">Clang {1 / ratio:.2f}× faster</span>'
        else:
            badge = '<span class="wl-badge tie">Within 10%</span>'
        label = esc(r["label"])
        fv, cv = ms(f), ms(c)
        if r["name"] == "bplay":
            fv, cv = f"{f:.2f} s", f"{c:.2f} s"
            sf, sc = smoke[(r["opt"], "ftlc")], smoke[(r["opt"], "clang")]
            label = (f'<span class="sl">Steady state · 2000 repeats</span>'
                     f'<span class="sl secondary">Smoke: {sf * 1000:.1f} / {sc * 1000:.1f} ms</span>')
        else:
            label = f'<span class="sl">{label}</span>'
        rt = f'''<div>
          <div class="rline"><div class="rtrack"><div class="fill bar-ftlc" style="width:{f / m * 100:.1f}%"></div></div><span class="cv ftlc">{fv}</span></div>
          <div class="rline"><div class="rtrack"><div class="fill bar-clang" style="width:{c / m * 100:.1f}%"></div></div><span class="cv">{cv}</span></div>
        </div><div class="rinfo">{badge}{label}</div>'''
    else:
        rt = f'<div class="rtna">—</div><div class="rinfo"><span class="wl-badge na">Not timed</span><span class="sl">GUI · same pixels as Clang</span></div>'
        if r["name"] == "bfin":
            rt = '<div class="rtna">—</div><div class="rinfo"><span class="wl-badge na">Not run</span><span class="sl">compile only</span></div>'

    body += f'''
  <div class="row{'' if r["ok"] else ' failed-row'}">
    <div class="proj"><div class="pname">{esc(r["name"])}</div><div class="psub">{esc(r["sub"])} <span class="opt">{r["opt"]}</span>{'<span class="shim">*</span>' if r["shim"] else ''}</div></div>
    <div class="compile">
      <div class="cline"><span class="cl ftlc">FTLC</span><div class="track"><div class="fill bar-ftlc" style="width:{fw:.1f}%"></div></div><span class="cv ftlc">{ftxt}</span></div>
      <div class="cline"><span class="cl">Clang</span><div class="track"><div class="fill bar-clang" style="width:{cw:.1f}%"></div></div><span class="cv">{cc:.2f} s</span></div>
    </div>
    <div class="speed">{speed}</div>
    <div class="num">{ram}</div>
    <div class="num">{size}</div>
    <div class="rt">{rt}</div>
  </div>'''

total_speeds = total_c / total_f
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Bend &lt;3 FTLC: Real Projects</title>
<link rel="stylesheet" href="style.css" />
</head>
<body>
<div class="canvas">
  <div class="grid-bg"></div>
  <div class="content">
    <div class="header">
      <div class="title-wrap">
        <div class="eyebrow"><span class="dot"></span>Bend → C → Machine Code · Windows x64 Showdown</div>
        <h1><span class="bend-txt">Bend</span><span class="heart-txt">&lt;3</span><span class="ftlc-txt">FTLC</span><span class="real">: Real Projects</span></h1>
        <div class="subtitle">FTLC 0.5.4 vs Clang 23.1.5 · 6 Bend projects · C generated by the Windows Bend fork · Dec 29, 2026</div>
      </div>
      <div class="badge-right">
        <div class="pill">{len(built)} / {len(rows)} targets built with FTLC</div>
        <div class="pill-sub">All {len(ran)} executed checks passed on both compilers</div>
      </div>
    </div>

    <div class="kpi-row">
      <div class="kpi">
        <div class="kpi-val"><span class="accent">{mn:.1f}–{mx:.1f}×</span></div>
        <div class="kpi-label">Faster Compiles vs Clang</div>
        <div class="kpi-detail">{geo:.1f}× geometric mean across {len(built)} successful builds</div>
      </div>
      <div class="kpi blue">
        <div class="kpi-val"><span class="accent">{total_f:.1f} s</span> <span class="unit" style="color:#94A3B8">vs {total_c:.1f} s</span></div>
        <div class="kpi-label">Total Compile Time: {total_speeds:.1f}× Faster</div>
        <div class="kpi-detail">FTLC vs Clang · all {len(built)} targets</div>
      </div>
      <div class="kpi pink">
        <div class="kpi-val"><span class="accent">Mixed</span></div>
        <div class="kpi-label">Runtime vs Clang</div>
        <div class="kpi-detail">FTLC faster on {rt_faster}, Clang faster on {rt_slower}, {rt_close} within 10%</div>
      </div>
      <div class="kpi amber">
        <div class="kpi-val"><span class="accent">{smaller} smaller · {larger} larger</span></div>
        <div class="kpi-label">Binary Size vs Clang</div>
        <div class="kpi-detail">{min(size_changes):.0f}% (bfin main) to +{max(size_changes):.0f}% (focus_clip)</div>
      </div>
    </div>

    <div class="panel">
      <div class="cols">
        <div>Project<small>&nbsp;</small></div>
        <div>Compile time<small>Seconds, shared linear scale · lower is better</small></div>
        <div class="center">Compile speedup<small>&nbsp;</small></div>
        <div class="center">Peak compile RAM<small><span class="ftlc">FTLC</span> / Clang, MiB</small></div>
        <div class="center">Binary size<small><span class="ftlc">FTLC</span> / Clang, KiB</small></div>
        <div>Runtime<small>Milliseconds unless shown · bars scaled per row</small></div>
      </div>
      <div class="table-body">{body}
      </div>
      <div class="panel-footnote">
        <span>C compilation only; excludes Bend → C generation · FTLC cache off · Runtime “Within 10%”: ratio between 0.90× and 1.10×</span>
        <span>* FTLC build uses the ftlc-win32 shim</span>
      </div>
    </div>

    <div class="footer">
      <div class="repo">github.com/Lyamc/bend-c-compiler-showdown</div>
      <div>Windows 11 x64 · Intel Core i9-13900K · Bend Windows-native fork · FTLC 0.5.4 without -D__ANDROID__=1</div>
    </div>
  </div>
</div>
</body>
</html>
"""
(BASE / "bend-real-projects.html").write_text(page, encoding="utf-8")
print(f"{len(built)}/{len(rows)} built; {mn:.2f}-{mx:.2f}x; geo {geo:.3f}x; "
      f"totals {total_f:.4f}s vs {total_c:.4f}s ({total_speeds:.3f}x); runtime geo {rt_geo:.4f}")

#!/usr/bin/env python3
"""Generate dashboard.html - self-contained page with embedded data.

Embeds the latest draws, the current prediction (all methods + ensemble),
and the prediction scoreboard as JSON at build time. Regenerated on every
pipeline run, so 'refresh' = re-run run.py. Also serves via:
    .venv/bin/python dashboard.py --serve   (http://localhost:8765)
"""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analysis as A
import predictor as P
import predict_report as PR

ROOT = Path(__file__).parent
OUT = ROOT / "dashboard.html"


def build_payload():
    rows = A.load_rows()
    pred = P.predict_next_draw(rows)

    recent = [r for r in rows if r["open"].isdigit() and len(r["open"]) == 3][-30:]
    recent = [{**r, "o_ank": sum(int(c) for c in r["open"]) % 10,
               "c_ank": sum(int(c) for c in r["close"]) % 10}
              for r in recent]

    log = [e for e in PR.load_log() if e["actual_jodi"]]

    sb_rows, _ = PR.scoreboard()
    scoreboard = ([{"metric": r[0], "hits": r[1], "trials": r[2], "acc": r[3]}
                   for r in sb_rows] if sb_rows else [])

    methods = {}
    for name, d in pred["per_method"].items():
        methods[name] = {"open": [round(d["open"][i], 4) for i in range(10)],
                         "close": [round(d["close"][i], 4) for i in range(10)]}

    return {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "target": pred["target_date"],
        "open_top": pred["open_top"],
        "close_top": pred["close_top"],
        "jodis": [{"jodi": j, "w": round(w, 6)} for j, w in pred["jodis"]],
        "ensemble": {"open": [round(pred["ensemble"]["open"][i], 4) for i in range(10)],
                     "close": [round(pred["ensemble"]["close"][i], 4) for i in range(10)]},
        "methods": methods,
        "recent": recent,
        "scoreboard": scoreboard,
        "log": log[-10:],
    }


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pattern-Math · Kalyan Predictor</title>
<style>
  :root {
    --bg: #0e1116; --card: #171c24; --line: #262e3a;
    --text: #e6ebf2; --dim: #8b96a5; --accent: #4da3ff;
    --good: #3fb96f; --bad: #e05656;
  }
  * { box-sizing: border-box; margin: 0; }
  body { background: var(--bg); color: var(--text);
         font: 15px/1.5 -apple-system, "Segoe UI", Roboto, sans-serif;
         padding: 24px; max-width: 1080px; margin: 0 auto; }
  h1 { font-size: 22px; } h2 { font-size: 16px; color: var(--accent);
       margin: 28px 0 10px; text-transform: uppercase; letter-spacing: .06em; }
  .muted { color: var(--dim); font-size: 13px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px,1fr));
          gap: 14px; }
  .card { background: var(--card); border: 1px solid var(--line);
          border-radius: 12px; padding: 16px; }
  .big { font-size: 34px; font-weight: 700; letter-spacing: .08em; }
  .rank { display: inline-block; background: #232b37; border: 1px solid var(--line);
          border-radius: 8px; padding: 6px 12px; margin: 3px 6px 3px 0;
          font-weight: 600; font-size: 18px; }
  .rank small { color: var(--dim); font-weight: 400; margin-left: 6px; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { padding: 6px 8px; border-bottom: 1px solid var(--line); text-align: left; }
  th { color: var(--dim); font-weight: 600; }
  .hit { color: var(--good); font-weight: 700; }
  .miss { color: var(--bad); font-weight: 700; }
  .note { border-left: 3px solid var(--accent); padding: 8px 12px;
          background: #131a24; border-radius: 0 8px 8px 0; margin: 12px 0;
          font-size: 13px; color: var(--dim); }
  .bar { height: 10px; background: var(--accent); border-radius: 5px;
         min-width: 2px; }
  .barrow { display: grid; grid-template-columns: 24px 1fr 52px;
            gap: 8px; align-items: center; margin: 3px 0; }
  .barrow .d { color: var(--dim); font-weight: 600; text-align: center; }
  .barwrap { background: #202734; border-radius: 5px; overflow: hidden; }
  .barrow .p { color: var(--dim); font-size: 12px; text-align: right; }
  .jgrid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
  .jcell { background: #232b37; border: 1px solid var(--line); border-radius: 10px;
           text-align: center; padding: 10px 4px; }
  .jcell b { font-size: 20px; letter-spacing: .1em; }
  .jcell small { color: var(--dim); display: block; }
  .jcell.first { border-color: var(--accent); }
</style>
</head>
<body>
<h1>Pattern-Math · Kalyan Predictor</h1>
<p class="muted">Generated __GENERATED__ · data through last stored draw · single bazar</p>

<div class="note">
  Honest baseline: each ank guess has a 10% chance (30% for top-3, 50% for
  top-5); each jodi 1% (9% for the 9-grid). If draws are independent no
  method beats this persistently — the scoreboard below tracks whether ours
  does. Predictions are <b>not</b> guarantees.
</div>

<h2>Next draw prediction · __TARGET__</h2>
<div class="grid">
  <div class="card">
    <div class="muted">OPEN anks — best of 3</div>
    <div>__OPEN_RANKS__</div>
  </div>
  <div class="card">
    <div class="muted">CLOSE anks — best of 3</div>
    <div>__CLOSE_RANKS__</div>
  </div>
  <div class="card" style="grid-column: 1/-1;">
    <div class="muted">Best-9 jodi grid (open × close, ranked by combined weight)</div>
    <div class="jgrid" style="margin-top:10px">__JODI_GRID__</div>
  </div>
</div>

<h2>Ensemble ank probabilities (all methods blended)</h2>
<div class="grid">
  <div class="card"><div class="muted">OPEN ank 0–9</div><div id="openbars"></div></div>
  <div class="card"><div class="muted">CLOSE ank 0–9</div><div id="closebars"></div></div>
</div>

<h2>Method-by-method top-3</h2>
<div class="card">__METHOD_TABLE__</div>

<h2>Recent draws (latest 30)</h2>
<div class="card">
<table>
<tr><th>date</th><th>day</th><th>open panna</th><th>open ank</th><th>jodi</th><th>close ank</th><th>close panna</th></tr>
__RECENT_ROWS__
</table>
</div>

<h2>Prediction scoreboard (auto-confirmed)</h2>
<div class="card">
__SCOREBOARD__
</div>

<script>
const DATA = __DATA__;

function bars(elId, arr, top) {
  const el = document.getElementById(elId);
  const max = Math.max(...arr);
  el.innerHTML = arr.map((p, d) => {
    const isTop = top.includes(d);
    return `<div class="barrow">
      <span class="d" style="${isTop ? 'color:var(--accent)' : ''}">${d}</span>
      <span class="barwrap"><span class="bar" style="width:${(p / max * 100).toFixed(1)}%;${isTop ? '' : 'opacity:.45'}"></span></span>
      <span class="p">${(p * 100).toFixed(1)}%</span>
    </div>`;
  }).join('');
}
bars('openbars', DATA.ensemble.open, DATA.open_top);
bars('closebars', DATA.ensemble.close, DATA.close_top);
</script>
</body>
</html>"""


def render():
    payload = build_payload()
    open_ranks = "".join(
        f'<span class="rank">{d}<small>p={payload["ensemble"]["open"][d]:.3f}</small></span>'
        for d in payload["open_top"])
    close_ranks = "".join(
        f'<span class="rank">{d}<small>p={payload["ensemble"]["close"][d]:.3f}</small></span>'
        for d in payload["close_top"])
    jgrid = "".join(
        f'<div class="jcell{" first" if i == 0 else ""}"><b>{j["jodi"]:02d}</b>'
        f'<small>w={j["w"]:.4f}</small></div>'
        for i, j in enumerate(payload["jodis"][:9]))

    mrows = ["<table><tr><th>method</th><th>open top-3</th><th>close top-3</th></tr>"]
    for name, d in payload["methods"].items():
        o_top = sorted(range(10), key=lambda i: -d["open"][i])[:3]
        c_top = sorted(range(10), key=lambda i: -d["close"][i])[:3]
        mrows.append(f"<tr><td><code>{name}</code></td>"
                     f"<td>{', '.join(map(str, o_top))}</td>"
                     f"<td>{', '.join(map(str, c_top))}</td></tr>")
    mrows.append("</table>")

    rrows = ["<table><tr><th>date</th><th>day</th><th>open</th><th>o-ank</th>"
             "<th>jodi</th><th>c-ank</th><th>close</th></tr>"]
    for r in reversed(payload["recent"]):
        rrows.append(f"<tr><td>{r['date']}</td><td>{r['day']}</td>"
                     f"<td>{r['open']}</td><td><b>{r['o_ank']}</b></td>"
                     f"<td><b>{r['jodi']}</b></td><td><b>{r['c_ank']}</b></td>"
                     f"<td>{r['close']}</td></tr>")
    rrows.append("</table>")

    if payload["scoreboard"]:
        srows = ["<table><tr><th>metric</th><th>hits</th><th>trials</th>"
                 "<th>accuracy</th><th>baseline</th></tr>"]
        base = {"open in top-3": "30%", "close in top-3": "30%",
                "jodi in top-9": "9%", "jodi exact (top-1)": "1%"}
        for s in payload["scoreboard"]:
            srows.append(f"<tr><td>{s['metric']}</td><td>{s['hits']}</td>"
                         f"<td>{s['trials']}</td><td><b>{s['acc']}</b></td>"
                         f"<td>{base.get(s['metric'], '—')}</td></tr>")
        srows.append("</table><p class='muted' style='margin-top:8px'>"
                     "Confirmed predictions auto-fill when the site publishes the draw.</p>")
        scoreboard_html = "\n".join(srows)
    else:
        scoreboard_html = ("<p class='muted'>No confirmed predictions yet — "
                           "the logged prediction auto-confirms when published.</p>")

    html = (HTML
            .replace("__GENERATED__", payload["generated"])
            .replace("__TARGET__", payload["target"])
            .replace("__OPEN_RANKS__", open_ranks)
            .replace("__CLOSE_RANKS__", close_ranks)
            .replace("__JODI_GRID__", jgrid)
            .replace("__METHOD_TABLE__", "\n".join(mrows))
            .replace("__RECENT_ROWS__", "\n".join(rrows))
            .replace("__SCOREBOARD__", scoreboard_html)
            .replace("__DATA__", json.dumps(payload)))
    OUT.write_text(html, encoding="utf-8")
    print(f"dashboard -> {OUT}")
    return payload


def serve(port=8765):
    import http.server
    import functools
    handler = functools.partial(http.server.SimpleHTTPRequestHandler,
                                directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"serving at http://localhost:{port}/dashboard.html  (Ctrl+C to stop)")
        httpd.serve_forever()


if __name__ == "__main__":
    if "--serve" in sys.argv:
        render()
        serve()
    else:
        render()

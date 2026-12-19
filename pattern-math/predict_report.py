#!/usr/bin/env python3
"""Generate prediction report + auto-confirm logged predictions.

Outputs:
  analysis/reports/prediction-report.md   current prediction + all logic
  analysis/reports/predictions-log.csv    one row per predicted draw
  analysis/reports/prediction-accuracy.md scoreboard (auto-updated)
"""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import analysis as A
import predictor as P

ROOT = Path(__file__).parent
REPORTS = ROOT / "analysis" / "reports"
PRED_REPORT = REPORTS / "prediction-report.md"
PRED_LOG = REPORTS / "predictions-log.csv"
ACCURACY = REPORTS / "prediction-accuracy.md"

LOG_FIELDS = ["target_date", "predicted_at", "open_top", "close_top",
              "jodis", "actual_open", "actual_close", "actual_jodi",
              "open_hit", "close_hit", "jodi_in9", "jodi_exact"]


def pct(x, nd=1):
    return f"{100 * x:.{nd}f}%"


def load_log():
    if not PRED_LOG.exists():
        return []
    with open(PRED_LOG, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_log(rows):
    with open(PRED_LOG, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        w.writeheader()
        w.writerows(rows)


def confirm_pending(rows_data):
    """Fill in actual results for logged predictions whose date now has data."""
    by_date = {r["date"]: r for r in rows_data}
    log = load_log()
    changed = 0
    for entry in log:
        if entry["actual_jodi"]:
            continue
        row = by_date.get(entry["target_date"])
        if not row or not row["jodi"].isdigit():
            continue
        ao = sum(int(c) for c in row["open"]) % 10
        ac = sum(int(c) for c in row["close"]) % 10
        entry["actual_open"] = ao
        entry["actual_close"] = ac
        entry["actual_jodi"] = row["jodi"]
        open_top = [int(d) for d in entry["open_top"].split("|")]
        close_top = [int(d) for d in entry["close_top"].split("|")]
        jodis = [int(j) for j in entry["jodis"].split("|")]
        entry["open_hit"] = int(ao in open_top)
        entry["close_hit"] = int(ac in close_top)
        entry["jodi_in9"] = int(int(row["jodi"]) in jodis)
        entry["jodi_exact"] = int(int(row["jodi"]) == jodis[0])
        changed += 1
    if changed:
        save_log(log)
    return changed


def append_prediction(pred):
    """Log the current prediction if its target date isn't logged yet."""
    log = load_log()
    if any(e["target_date"] == pred["target_date"] for e in log):
        return False
    entry = {
        "target_date": pred["target_date"],
        "predicted_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "open_top": "|".join(str(d) for d in pred["open_top"]),
        "close_top": "|".join(str(d) for d in pred["close_top"]),
        "jodis": "|".join(str(j) for j, _ in pred["jodis"]),
        "actual_open": "", "actual_close": "", "actual_jodi": "",
        "open_hit": "", "close_hit": "", "jodi_in9": "", "jodi_exact": "",
    }
    log.append(entry)
    save_log(log)
    return True


def scoreboard():
    """Aggregate the confirmed predictions into an accuracy table."""
    log = [e for e in load_log() if e["actual_jodi"]]
    if not log:
        return None, []
    n = len(log)
    rows = [
        ["open in top-3", sum(int(e["open_hit"]) for e in log), n,
         pct(sum(int(e["open_hit"]) for e in log) / n)],
        ["close in top-3", sum(int(e["close_hit"]) for e in log), n,
         pct(sum(int(e["close_hit"]) for e in log) / n)],
        ["jodi in top-9", sum(int(e["jodi_in9"]) for e in log), n,
         pct(sum(int(e["jodi_in9"]) for e in log) / n)],
        ["jodi exact (top-1)", sum(int(e["jodi_exact"]) for e in log), n,
         pct(sum(int(e["jodi_exact"]) for e in log) / n)],
    ]
    return rows, log


def render_report(pred, rows_data):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    ens = pred["ensemble"]
    chance = pred["chance"]
    lines = []
    add = lines.append

    add("# Prediction Report — Kalyan (single bazar)")
    add("")
    add(f"*Generated: {now} · Trained on: all draws before "
        f"{pred['target_date']}*")
    add("")
    add("> **Read this first:** under fair-random conditions each ank has a")
    add("> 10% chance per guess (30% for top-3, 50% for top-5) and each jodi")
    add("> 1% (9% for the top-9 grid). If draws are independent, no method can")
    add("> do better than this persistently. The scoreboard at the bottom")
    add("> measures whether our predictions actually do — honestly.")
    add("")

    add(f"## Target: next draw — **{pred['target_date']}**")
    add("")
    add(f"### Best-3 open anks: **{', '.join(str(d) for d in pred['open_top'])}**")
    add(f"### Best-3 close anks: **{', '.join(str(d) for d in pred['close_top'])}**")
    add("")
    add("### Best-9 jodi grid (top-3 open × top-3 close, ranked by probability)")
    add("")
    add("| rank | jodi | relative weight |")
    add("|---|---|---|")
    for i, (j, w) in enumerate(pred["jodis"][:9], 1):
        add(f"| {i} | **{j:02d}** | {w:.5f} |")
    add("")

    add("## Method-by-method logic")
    add("")
    for name, d in pred["per_method"].items():
        o = d["open"]
        c = d["close"]
        o_top = P.top_k(o, 3)
        c_top = P.top_k(c, 3)
        add(f"### `{name}`")
        add("")
        add(f"- open top-3: {o_top} (p = "
            f"{o[o_top[0]]:.3f}, {o[o_top[1]]:.3f}, {o[o_top[2]]:.3f})")
        add(f"- close top-3: {c_top} (p = "
            f"{c[c_top[0]]:.3f}, {c[c_top[1]]:.3f}, {c[c_top[2]]:.3f})")
        add("")

    add("### Ensemble blend")
    add("")
    add("| ank | open p | close p |")
    add("|---|---|---|")
    for d in range(10):
        add(f"| {d} | {ens['open'][d]:.4f} | {ens['close'][d]:.4f} |")
    add("")
    add("(uniform would be 0.100 per digit; deviations beyond ~±0.02 are")
    add("noise-level given sample sizes)")
    add("")

    add("## Honest chances for this prediction")
    add("")
    add(md_chance(chance))
    add("")

    sb, log = scoreboard()
    add("## Prediction scoreboard (auto-confirmed from logged predictions)")
    add("")
    if sb:
        add("| target | hits | trials | accuracy | fair baseline |")
        add("|---|---|---|---|---|")
        baselines = {"open in top-3": "30%", "close in top-3": "30%",
                     "jodi in top-9": "9%", "jodi exact (top-1)": "1%"}
        for r in sb:
            add(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {baselines[r[0]]} |")
        add("")
        add("Recent confirmed predictions:")
        add("")
        add("| target date | open (pred→actual) | close (pred→actual) | jodi |")
        add("|---|---|---|---|")
        for e in log[-10:]:
            add(f"| {e['target_date']} | {e['open_top'].replace('|', ',')} → "
                f"{e['actual_open']} ({'HIT' if e['open_hit'] == '1' else 'miss'}) | "
                f"{e['close_top'].replace('|', ',')} → "
                f"{e['actual_close']} ({'HIT' if e['close_hit'] == '1' else 'miss'}) | "
                f"{e['actual_jodi']} |")
    else:
        add("No confirmed predictions yet — the first logged prediction will")
        add("auto-confirm when the site publishes that draw.")
    add("")
    return "\n".join(lines)


def md_chance(chance):
    lines = ["| what you're checking | chance |", "|---|---|"]
    labels = {
        "open_in_top3": "open ank is in our top-3",
        "open_in_top1": "open ank is our #1 pick",
        "close_in_top3": "close ank is in our top-3",
        "close_in_top1": "close ank is our #1 pick",
        "jodi_in_9": "exact jodi is in our 9-grid",
        "jodi_exact_top1": "exact jodi is our #1 jodi",
    }
    for k, v in labels.items():
        lines.append(f"| {v} | {pct(chance[k], 0)} |")
    return "\n".join(lines)


def main():
    rows = A.load_rows()
    pred = P.predict_next_draw(rows)
    REPORTS.mkdir(parents=True, exist_ok=True)

    confirmed = confirm_pending(rows)
    added = append_prediction(pred)

    PRED_REPORT.write_text(render_report(pred, rows), encoding="utf-8")

    sb, _ = scoreboard()
    if sb:
        baselines = {"open in top-3": "30%", "close in top-3": "30%",
                     "jodi in top-9": "9%", "jodi exact (top-1)": "1%"}
        lines = ["# Prediction Accuracy Scoreboard", "",
                 "*Auto-updated when new draws confirm logged predictions.*", "",
                 "| metric | hits | trials | accuracy | fair baseline |", "|---|---|---|---|---|"]
        for r in sb:
            lines.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {baselines[r[0]]} |")
        lines.append("")
        ACCURACY.write_text("\n".join(lines), encoding="utf-8")

    print(f"target: {pred['target_date']}")
    print(f"open top-3:  {pred['open_top']}")
    print(f"close top-3: {pred['close_top']}")
    print(f"top jodis:   {[f'{j:02d}' for j, _ in pred['jodis'][:3]]}")
    print(f"logged: {added}, confirmed: {confirmed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Generate the analysis report: markdown + charts, updated in place.

Outputs:
  analysis/reports/analysis-report.md   main report (rewritten each run)
  analysis/reports/CHANGELOG.md         appended entry per run
  analysis/charts/*.png                 charts regenerated each run
"""
import csv
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
import analysis as A

ROOT = Path(__file__).parent
REPORTS = ROOT / "analysis" / "reports"
CHARTS = ROOT / "analysis" / "charts"
REPORT = REPORTS / "analysis-report.md"
CHANGELOG = REPORTS / "CHANGELOG.md"


def fmt(x, nd=2):
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def pct(x, nd=1):
    return f"{100 * x:.{nd}f}%"


def chart_digit_dist(a):
    counts = a["digit_dist"]["counts"]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar([str(d) for d in range(10)], [counts[d] for d in range(10)],
                  color="#4878a8")
    ax.axhline(a["digit_dist"]["expected"], color="#c44e52", ls="--",
               label=f"expected = {a['digit_dist']['expected']:.1f}")
    ax.set_title(f"First-digit distribution (n={a['n_draws']})")
    ax.set_xlabel("digit")
    ax.set_ylabel("count")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "digit-distribution.png", dpi=110)
    plt.close(fig)


def chart_jodi_freq(a):
    top = a["top_jodis"]
    cold = a["cold_jodis"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, data, title, color in ((axes[0], top, "Most frequent jodis", "#4878a8"),
                                   (axes[1], cold, "Least frequent jodis", "#c44e52")):
        labels = [str(j) for j, _ in data]
        vals = [c for _, c in data]
        ax.bar(labels, vals, color=color)
        ax.set_title(title)
        ax.set_ylabel("count")
        ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(CHARTS / "jodi-frequency.png", dpi=110)
    plt.close(fig)


def chart_sums(a):
    counts = a["sums"]["counts"]
    xs = sorted(counts)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar([str(x) for x in xs], [counts[x] for x in xs], color="#55a868")
    ax.axvline(a["sums"]["mean"], color="#c44e52", ls="--",
               label=f"mean = {a['sums']['mean']:.1f}")
    ax.set_title("Jodi digit-sum distribution")
    ax.set_xlabel("digit sum")
    ax.set_ylabel("count")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "digit-sums.png", dpi=110)
    plt.close(fig)


def chart_bands(a):
    # heat-ish bar chart of band transition probabilities
    order = a["band_transitions"]["order"]
    probs = a["band_transitions"]["probs"]
    fig, ax = plt.subplots(figsize=(6, 4))
    width = 0.25
    import numpy as np
    x = np.arange(len(order))
    for i, src in enumerate(order):
        vals = [probs[src][dst] for dst in order]
        ax.bar(x + (i - 1) * width, vals, width, label=f"from {src}")
    ax.set_xticks(x)
    ax.set_xticklabels(order)
    ax.set_ylim(0, 1)
    ax.set_title("Band transition probabilities (L<33, M 33-65, H>=66)")
    ax.set_xlabel("to band")
    ax.set_ylabel("probability")
    ax.legend()
    fig.tight_layout()
    fig.savefig(CHARTS / "band-transitions.png", dpi=110)
    plt.close(fig)


def make_charts(a):
    CHARTS.mkdir(parents=True, exist_ok=True)
    chart_digit_dist(a)
    chart_jodi_freq(a)
    chart_sums(a)
    chart_bands(a)


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join("---" for _ in header) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def render_report(a):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = []
    add = lines.append

    add(f"# Kalyan Panel Chart — Pattern & Math Analysis")
    add("")
    add(f"*Generated: {now} · Draws analyzed: {a['n_draws']} · "
        f"Range: {a['first_date']} → {a['last_date']}*")
    add("")
    add("> **Honesty note:** each draw is an independent random event. The stats")
    add("> below describe the historical record; they cannot predict future draws.")
    add("> Backtests here check rules against the *past* only, which is the sound")
    add("> way to confirm or reject a claimed pattern.")
    add("")

    add("## 1. Dataset")
    add("")
    add(md_table(["metric", "value"], [
        ["draws analyzed", a["n_draws"]],
        ["date range", f"{a['first_date']} to {a['last_date']}"],
        ["even / odd jodis", f"{a['parity']['even']} / {a['parity']['odd']} "
                             f"({pct(a['parity']['even'] / a['parity']['total'])} even)"],
        ["mean digit-sum", fmt(a["sums"]["mean"])],
    ]))
    add("")

    add("## 2. Randomness tests (chi-square)")
    add("")
    add("Chi-square goodness-of-fit vs a uniform distribution. A *low* p-value")
    add("would mean the data deviates significantly from uniform — i.e. some")
    add("numbers really are over/under-represented. A *high* p-value means the")
    add("history is statistically consistent with a fair random draw.")
    add("")
    add(md_table(["test", "chi2", "df", "p-value", "verdict"], [
        ["first digit (0-9)", fmt(a["chi_digits"]["chi2"]), a["chi_digits"]["df"],
         fmt(a["chi_digits"]["p"], 3), "uniform-consistent" if a["chi_digits"]["p"] > 0.05 else "deviation"],
        ["jodi (00-99)", fmt(a["chi_jodis"]["chi2"]), a["chi_jodis"]["df"],
         fmt(a["chi_jodis"]["p"], 3), "uniform-consistent" if a["chi_jodis"]["p"] > 0.05 else "deviation"],
    ]))
    add("")

    add("## 3. Frequencies")
    add("")
    add("### Top 10 jodis")
    add("")
    add(md_table(["jodi", "count"], [[j, c] for j, c in a["top_jodis"]]))
    add("")
    add("### Coldest 10 jodis")
    add("")
    add(md_table(["jodi", "count"], [[j, c] for j, c in a["cold_jodis"]]))
    add("")

    add("## 4. Gaps (recurrence intervals)")
    add("")
    add("For the 5 most frequent jodis: how many draws between consecutive")
    add("appearances, versus how many draws since the last one.")
    add("")
    rows = []
    for j, g in a["gap_examples"].items():
        rows.append([j, g["count"],
                     fmt(g["mean_gap"]) if g["mean_gap"] is not None else "—",
                     g["max_gap"] if g["max_gap"] is not None else "—",
                     g["since"] if g["since"] is not None else "—"])
    add(md_table(["jodi", "appearances", "mean gap", "max gap", "draws since last"], rows))
    add("")

    add("## 5. Streaks")
    add("")
    add(f"Runs of consecutive draws with jodi >= 50: "
        f"{a['high_streaks']['n_runs']} runs, mean length "
        f"{fmt(a['high_streaks']['mean'])}, longest {a['high_streaks']['max']}.")
    add("")

    add("## 6. Band transitions (Markov, first order)")
    add("")
    probs = a["band_transitions"]["probs"]
    order = a["band_transitions"]["order"]
    add(md_table(["from \\ to"] + order,
                 [[src] + [pct(probs[src][dst]) for dst in order] for src in order]))
    add("")
    add("Under independence every row would be ~33/33/33. Larger deviations are")
    add("worth checking with the chi-square test above before believing them.")
    add("")

    add("## 7. Walk-forward backtests")
    add("")
    add("Rules were evaluated draw-by-draw: at each step the rule only sees the")
    add("past and is scored on the *next* draw. The baseline hit-rate is")
    add("1/|prediction set| — the fair-random expectation for the same bet size.")
    add("")
    add(md_table(["rule", "trials", "hits", "hit rate", "baseline", "edge"], [
        ["hot numbers (top 5)", a["backtest_hot"]["trials"], a["backtest_hot"]["hits"],
         pct(a["backtest_hot"]["hit_rate"]), pct(a["backtest_hot"]["baseline"]),
         pct(a["backtest_hot"]["hit_rate"] - a["backtest_hot"]["baseline"])],
        ["same band as last", a["backtest_band"]["trials"], a["backtest_band"]["hits"],
         pct(a["backtest_band"]["hit_rate"]), pct(a["backtest_band"]["baseline"]),
         pct(a["backtest_band"]["hit_rate"] - a["backtest_band"]["baseline"])],
    ]))
    add("")
    add("An 'edge' reliably above zero across many trials would be evidence of a")
    add("real pattern. On fair random data the edge fluctuates around zero.")
    add("")

    add("## Charts")
    add("")
    add("![digit distribution](../charts/digit-distribution.png)")
    add("![jodi frequency](../charts/jodi-frequency.png)")
    add("![digit sums](../charts/digit-sums.png)")
    add("![band transitions](../charts/band-transitions.png)")
    add("")

    add("## Method notes")
    add("")
    add("- Chi-square p-values use the Wilson–Hilferty approximation (see")
    add("  [docs/math-notes.md](../../docs/math-notes.md) for formulas).")
    add("- Bands: L = jodi 00–32, M = 33–65, H = 66–99 (rough thirds).")
    add("- Backtest window: rules need ≥100 prior draws before being scored.")
    add("")

    return "\n".join(lines)


def append_changelog(a):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = (f"- **{now}** — run on {a['n_draws']} draws "
             f"({a['first_date']} → {a['last_date']}). "
             f"chi2(jodi) p={a['chi_jodis']['p']:.3f}; "
             f"backtest hot-5 hit-rate {pct(a['backtest_hot']['hit_rate'])} "
             f"vs baseline {pct(a['backtest_hot']['baseline'])}.\n")
    if not CHANGELOG.exists():
        CHANGELOG.write_text("# Run log\n\n" + entry, encoding="utf-8")
    else:
        with open(CHANGELOG, "a", encoding="utf-8") as f:
            f.write(entry)


def main():
    a = A.full_analysis()
    REPORTS.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(render_report(a), encoding="utf-8")
    make_charts(a)
    append_changelog(a)
    print(f"report -> {REPORT}")
    print(f"charts -> {CHARTS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Score the prospective guessing/loading archive against its pre-registered
coverage baselines (see data/guessing_archive/README.md).

Aggregate counts only: this script never prints captured digits, so its output
can be pasted into docs/reports without republishing guessing sets as tips.

Primary (pre-registered) products:
  - final ank            vs 10% per session (open and close scored separately,
                         then pooled; the same published digit is scored
                         against both sessions, as fixed in the research doc)
  - golden / OTC 4-set   vs 40% per session (golden: open+close; daily OTC is
                         explicitly an OPEN set, so open only)
  - loading (final pre-open capture) top-1 vs 10%, top-3 vs 30%, bottom-1 vs 10%

Everything else (weekly lines, jodi/panna sets, provisional loading, close
loading snapshots taken pre-open) is reported as secondary/exploratory and was
not part of the primary pre-registration.

Usage:
  python3 archive_scoring.py [--pending-open YYYY-MM-DD=PANNA]

--pending-open adds a day whose open panna is known but whose close is not yet
in kalyan.csv (open-side products scored, close-side left pending).
"""

import argparse
import csv
import hashlib
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
ARCHIVE = BASE / "data" / "guessing_archive"
RESULTS = BASE / "data" / "kalyan.csv"

FNAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_(\d{4})IST_(.+)\.txt$")


# ---------------------------------------------------------------- parsing

def parse_capture(path):
    """Return (date, hhmm, source_slug, {parsed_key: raw_value})."""
    m = FNAME_RE.match(path.name)
    if not m:
        return None
    date, hhmm, source = m.groups()
    text = path.read_text(encoding="utf-8", errors="replace")
    parsed = {}
    in_parsed = False
    for line in text.splitlines():
        if line.startswith("--- parsed"):
            in_parsed = True
            continue
        if in_parsed and ": " in line:
            key, value = line.split(": ", 1)
            parsed[key.strip()] = value.strip()
    return date, hhmm, source, parsed, text


def is_blank(value):
    v = value.strip().lower()
    return (v.startswith("(") or "blank" in v or "not shown" in v
            or "not yet" in v or "waiting" in v or v.startswith("none"))


def digits_before_annotation(value):
    """Single digits in the value, ignoring any parenthetical annotation
    (annotations contain dates / passing marks that are not part of the set)."""
    head = value.split(" (")[0]
    return [int(c) for c in head if c.isdigit()]


def ank_set(value):
    """A published ank set, or None if blank/not shown."""
    if value is None or is_blank(value):
        return None
    ds = digits_before_annotation(value)
    return ds or None


def token_set(value, width):
    """A set of fixed-width tokens (jodis width=2, pannas width=3)."""
    if value is None or is_blank(value):
        return None
    head = value.split(" (")[0]
    toks = re.findall(r"\d{%d}" % width, head)
    return toks or None


def ranked_anks(value):
    """Ranked ank list from a 'd:pct, d:pct, ...' loading line."""
    if value is None or is_blank(value):
        return None
    pairs = re.findall(r"(\d):(\d+)", value.split(" (")[0])
    return [int(d) for d, _ in pairs] or None


def load_results(pending_open):
    """date -> {'open_ank','close_ank','open_panna','close_panna','jodi'}.
    close fields are None for a pending-open day."""
    results = {}
    with open(RESULTS, newline="") as fh:
        for row in csv.DictReader(fh):
            op, cl = row["open"].zfill(3), row["close"].zfill(3)
            results[row["date"]] = {
                "open_panna": op,
                "close_panna": cl,
                "open_ank": sum(map(int, op)) % 10,
                "close_ank": sum(map(int, cl)) % 10,
                "jodi": row["jodi"].zfill(2),
            }
    for spec in pending_open or []:
        date, panna = spec.split("=", 1)
        panna = panna.zfill(3)
        if date in results:
            sys.exit(f"--pending-open {date} is already in kalyan.csv")
        results[date] = {
            "open_panna": panna,
            "close_panna": None,
            "open_ank": sum(map(int, panna)) % 10,
            "close_ank": None,
            "jodi": None,
        }
    return results


# ---------------------------------------------------------------- statistics

def _binom_cdf(k, n, p):
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def clopper_pearson(x, n, alpha=0.05):
    """Exact 95% CI for a binomial proportion (bisection on the CDF)."""
    if n == 0:
        return (float("nan"), float("nan"))

    def solve(target, fn):
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2
            if fn(mid) > target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    lower = 0.0 if x == 0 else solve(1 - alpha / 2, lambda p: _binom_cdf(x - 1, n, p))
    upper = 1.0 if x == n else solve(alpha / 2, lambda p: _binom_cdf(x, n, p))
    return lower, upper


class Score:
    """Hits / trials against a per-trial baseline probability."""

    def __init__(self):
        self.hits = 0
        self.n = 0
        self.expected = 0.0

    def add(self, hit, baseline):
        self.n += 1
        self.hits += bool(hit)
        self.expected += baseline

    def row(self, label):
        if self.n == 0:
            return f"| {label} | 0/0 | – | – | – |"
        lo, hi = clopper_pearson(self.hits, self.n)
        base = self.expected / self.n
        return (
            f"| {label} | {self.hits}/{self.n} | {self.hits / self.n:.0%} "
            f"| {base:.0%} (exp. {self.expected:.1f}) | {lo:.0%}–{hi:.0%} |"
        )


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pending-open", action="append", metavar="DATE=PANNA",
                    help="open known, close not yet in kalyan.csv")
    args = ap.parse_args()

    results = load_results(args.pending_open)
    captures = [c for c in (parse_capture(p) for p in sorted(ARCHIVE.glob("*.txt"))) if c]
    days = sorted({c[0] for c in captures})

    # ---- hash manifest integrity
    manifest = {}
    for line in (ARCHIVE / "MANIFEST.sha256").read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            manifest[name.strip()] = digest
    on_disk = {p.name for p in ARCHIVE.glob("*.txt")}
    ok = sum(
        hashlib.sha256((ARCHIVE / name).read_bytes()).hexdigest() == digest
        for name, digest in manifest.items()
    )
    print(f"Capture days: {', '.join(days)} ({len(days)} days, "
          f"{len(captures)} capture files)")
    print(f"MANIFEST.sha256: {ok}/{len(manifest)} hashes verify; "
          f"unlisted .txt files: {sorted(on_disk - set(manifest)) or 'none'}; "
          f"listed but missing: {sorted(set(manifest) - on_disk) or 'none'}")
    scored_days = [d for d in days if d in results]
    pending = [d for d in days if d not in results or results[d]["close_ank"] is None]
    print(f"Days with a result available: {', '.join(scored_days)}; "
          f"close still pending / no result: {', '.join(pending) or 'none'}")
    print()

    # ---- inventory: product presence per source (present / blank / absent)
    presence = defaultdict(lambda: [0, 0])  # (source, product) -> [present, blank]
    unreachable = defaultdict(int)
    capture_times = defaultdict(list)
    for date, hhmm, source, parsed, _text in captures:
        capture_times[source].append(f"{date} {hhmm[:2]}:{hhmm[2:]}")
        if source.endswith("_unreachable"):
            unreachable[source] += 1
            continue
        for key, value in parsed.items():
            product = re.sub(r"_(monday|tuesday|wednesday|thursday|friday|saturday)",
                             "_<weekday>", key)
            presence[(source, product)][is_blank(value)] += 1
    print("Inventory (present / blank-or-not-shown, over capture days):")
    for (source, product), (present, blank) in sorted(presence.items()):
        print(f"  {source:55s} {product:45s} {present} present, {blank} blank")
    for source, count in sorted(unreachable.items()):
        print(f"  {source:55s} unreachable on {count}/{len(days)} days")
    print("Capture times (IST, from filenames):")
    for source, times in sorted(capture_times.items()):
        print(f"  {source:55s} {'; '.join(times)}")
    print()

    # ---- repeat / duplicate diagnostics (counts only, sets never printed)
    seen_sets = defaultdict(list)
    for date, hhmm, source, parsed, _text in captures:
        for key in ("golden_ank_4set", "final_ank_kalyan",
                    "otc_daily_kalyan_open_4set"):
            digits = ank_set(parsed.get(key))
            if digits:
                seen_sets[(source, key)].append(tuple(sorted(digits)))
        for key, value in parsed.items():
            if key.startswith("weekly_"):
                digits = ank_set(value.split(";")[0]) if "ank_panna" not in key else None
                if digits:
                    seen_sets[(source, "weekly_ank_4set")].append(tuple(sorted(digits)))
    print("Set repetition across capture days (distinct sets / days present;")
    print("sets containing a duplicated digit have <40% coverage):")
    for (source, key), sets in sorted(seen_sets.items()):
        dup = sum(len(set(s)) < len(s) for s in sets)
        print(f"  {source:55s} {key:35s} {len(set(sets))} distinct / {len(sets)} days; "
              f"{dup} with a duplicated digit")
    print()

    # ---- scoring
    primary = defaultdict(Score)
    secondary = defaultdict(Score)
    loading_rank_sum = loading_rank_n = 0
    prov_final_change = defaultdict(int)  # diagnostic counts
    loading_by_day = {}

    for date, hhmm, source, parsed, _text in captures:
        if date not in results:
            continue
        res = results[date]
        open_ank, close_ank = res["open_ank"], res["close_ank"]

        def score_ank_product(table, label, digits, sessions):
            """sessions: subset of ('open','close') this product applies to."""
            if digits is None:
                return
            baseline = len(set(digits)) / 10
            for side in sessions:
                ank = open_ank if side == "open" else close_ank
                if ank is None:
                    continue
                table[f"{label} — {side}"].add(ank in digits, baseline)
                if len(sessions) > 1:
                    table[f"{label} — pooled sessions"].add(ank in digits, baseline)

        if "loading" in source:
            stage = "final" if source.endswith("_final") else "provisional"
            ranked = ranked_anks(parsed.get("ranked_ank_percent"))
            if ranked:
                loading_by_day.setdefault(date, {})[stage] = ranked
                table = primary if stage == "final" else secondary
                tag = f"loading {stage} open"
                if open_ank is not None:
                    table[f"{tag} top-1"].add(ranked[0] == open_ank, 0.10)
                    table[f"{tag} top-3"].add(open_ank in ranked[:3], 0.30)
                    table[f"{tag} bottom-1"].add(ranked[-1] == open_ank, 0.10)
                    if stage == "final":
                        loading_rank_sum += ranked.index(open_ank) + 1
                        loading_rank_n += 1
            close_ranked = ranked_anks(parsed.get("close_loading_provisional_ranked"))
            # Only the last pre-open snapshot per day (the _final file) counts,
            # and only as a secondary diagnostic: it is hours before the close
            # freeze, not a final pre-close capture.
            if close_ranked and stage == "final" and close_ank is not None:
                tag = "loading close (pre-open snapshot only)"
                secondary[f"{tag} top-1"].add(close_ranked[0] == close_ank, 0.10)
                secondary[f"{tag} top-3"].add(close_ank in close_ranked[:3], 0.30)
                secondary[f"{tag} bottom-1"].add(close_ranked[-1] == close_ank, 0.10)
            continue

        if source.endswith("_unreachable") or source == "social-channels":
            continue

        score_ank_product(primary, f"{source} final ank",
                          ank_set(parsed.get("final_ank_kalyan")), ("open", "close"))
        score_ank_product(primary, f"{source} golden 4-set",
                          ank_set(parsed.get("golden_ank_4set")), ("open", "close"))
        score_ank_product(primary, f"{source} daily OTC open 4-set",
                          ank_set(parsed.get("otc_daily_kalyan_open_4set")), ("open",))

        for key, value in parsed.items():
            if key.startswith("weekly_otc_ank") or key.startswith("weekly_otc_ank_line"):
                score_ank_product(secondary, f"{source} weekly OTC 4-set",
                                  ank_set(value), ("open", "close"))
            elif key.startswith("weekly_kalyan_") and key.endswith("_ank_panna"):
                ank_part = value.split(";")[0]
                digits = [int(m) for m in re.findall(r"(\d)/\d{3}", ank_part)]
                score_ank_product(secondary, f"{source} weekly Kalyan ank 4-set",
                                  digits or None, ("open", "close"))
                pannas = token_set(ank_part, 3)
                if pannas and res["open_panna"]:
                    secondary[f"{source} weekly Kalyan panna 4-set — open"].add(
                        res["open_panna"] in pannas, len(set(pannas)) / 220)
                if ";" in value:
                    jodis = token_set(value.split(";", 1)[1], 2)
                    if jodis and res["jodi"]:
                        secondary[f"{source} weekly Kalyan jodi 4-set"].add(
                            res["jodi"] in jodis, len(set(jodis)) / 100)

        jodis = token_set(parsed.get("otc_daily_kalyan_jodi"), 2)
        if jodis and res["jodi"]:
            secondary[f"{source} daily OTC jodi 4-set"].add(
                res["jodi"] in jodis, len(set(jodis)) / 100)
        pannas = token_set(parsed.get("otc_daily_kalyan_panna"), 3)
        if pannas and res["open_panna"]:
            secondary[f"{source} daily OTC panna 4-set — open"].add(
                res["open_panna"] in pannas, len(set(pannas)) / 220)

    for date, stages in sorted(loading_by_day.items()):
        if "provisional" in stages and "final" in stages:
            p, f = stages["provisional"], stages["final"]
            prov_final_change["days"] += 1
            prov_final_change["top1_changed"] += p[0] != f[0]
            prov_final_change["top3_set_changed"] += set(p[:3]) != set(f[:3])
            prov_final_change["bottom1_changed"] += p[-1] != f[-1]
            prov_final_change["full_order_changed"] += p != f

    header = "| Product | Hits | Rate | Baseline | 95% CI (exact) |\n|---|---|---|---|---|"
    print("PRIMARY (pre-registered) scores")
    print(header)
    for label in sorted(primary):
        print(primary[label].row(label))
    print()
    print("SECONDARY / exploratory scores (not primary pre-registration)")
    print(header)
    for label in sorted(secondary):
        print(secondary[label].row(label))
    print()
    if loading_rank_n:
        print(f"Loading final open: mean rank of the actual open ank "
              f"{loading_rank_sum / loading_rank_n:.2f} over {loading_rank_n} days "
              f"(5.5 expected if rank is uninformative; exploratory).")
    if prov_final_change["days"]:
        c = prov_final_change
        print(f"Loading provisional (~14:50) -> final (15:31) movement over "
              f"{c['days']} days: top-1 changed {c['top1_changed']}, "
              f"top-3 set changed {c['top3_set_changed']}, "
              f"bottom-1 changed {c['bottom1_changed']}, "
              f"full order changed {c['full_order_changed']}.")


if __name__ == "__main__":
    main()

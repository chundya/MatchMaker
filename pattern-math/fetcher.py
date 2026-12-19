#!/usr/bin/env python3
"""Fetch and parse the Kalyan panel chart from dpbossx.net.

Each row on the site is a week (Mon-Sat, 6 draws per week). Each draw has:
  open panna (3-digit) - jodi (2-digit) - close panna (3-digit)

Parsed results are appended to data/kalyan.csv and the full history is
written to data/history.json. Existing rows are kept; only new rows are
added, so repeated runs just top up the dataset.
"""
import csv
import json
import re
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

URL = "https://dpbossx.net/kalyan-penal-chart.php"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36")

DATA_DIR = Path(__file__).parent / "data"
CSV_PATH = DATA_DIR / "kalyan.csv"
JSON_PATH = DATA_DIR / "history.json"

# Days in the chart week, six draws per week: Mon Tue Wed Thu Fri Sat
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def fetch_html(url: str = URL) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def strip_tags(cell: str) -> str:
    return re.sub(r"<[^>]+>", "", cell).replace("&nbsp;", " ").strip()


def parse_table(html: str):
    """Return a list of week rows: {week_start, week_end, draws: [...]}.

    Each week row on the site holds 18 cells after the date cell:
    for each of 6 draw days -> open-panna, jodi, close-panna.
    Pannas may be spaced ('1 3 5') or compact ('135'); '*' means missing.
    """
    m = re.search(r"<table[^>]*panel-chart[^>]*>(.*?)</table>", html, re.S)
    if not m:
        raise RuntimeError("panel-chart table not found in page")
    body = m.group(1)
    # The site's newest row is often missing its closing </tr>, so split on
    # <tr> starts and take each chunk up to </tr> or the end of the table.
    rows_html = []
    for chunk in re.split(r"<tr[^>]*>", body)[1:]:
        rows_html.append(re.split(r"</tr>", chunk)[0])

    weeks = []
    for row in rows_html:
        cells = [strip_tags(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) < 4 or not cells[0]:
            continue
        date_range = cells[0]
        span = re.split(r"\s*to\s*", date_range.replace("to", " to "))
        if len(span) != 2:
            continue
        week_start, week_end = span[0].strip(), span[1].strip()
        body = cells[1:]
        # The current week is published progressively (e.g. only Mon-Thu so
        # far), so accept any whole number of days instead of demanding 18.
        n_days = min(len(body) // 3, len(DAYS))
        if n_days == 0:
            continue
        draws = []
        for i, day in enumerate(DAYS[:n_days]):
            open_p = re.sub(r"\s+", "", body[i * 3])
            jodi = re.sub(r"\s+", "", body[i * 3 + 1])
            close_p = re.sub(r"\s+", "", body[i * 3 + 2])
            draws.append({
                "day": day,
                "open": None if "*" in open_p else open_p,
                "jodi": None if "*" in jodi else jodi,
                "close": None if "*" in close_p else close_p,
            })
        weeks.append({"week_start": week_start, "week_end": week_end, "draws": draws})
    return weeks


def normalize_date(s: str) -> str:
    """Normalize '31/12/2012', '5/01/2013', '05/10/2026' to ISO yyyy-mm-dd."""
    s = s.strip()
    d, mth, y = re.split(r"[/\-.]", s)
    return f"{int(y):04d}-{int(mth):02d}-{int(d):02d}"


def flatten(weeks):
    """Yield one dict per draw: (date, day, open, jodi, close)."""
    for w in weeks:
        try:
            start = datetime.strptime(normalize_date(w["week_start"]), "%Y-%m-%d")
        except ValueError:
            continue
        for i, d in enumerate(w["draws"]):
            from datetime import timedelta
            date = (start + timedelta(days=i)).strftime("%Y-%m-%d")
            yield {
                "date": date,
                "day": d["day"],
                "open": d["open"],
                "jodi": d["jodi"],
                "close": d["close"],
            }


def load_existing() -> set:
    if not CSV_PATH.exists():
        return set()
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        return {r["date"] for r in csv.DictReader(f)}


def _clean(row):
    return {k: (row.get(k) or "") for k in ("date", "day", "open", "jodi", "close")}


def _has_result(row):
    return bool(row.get("jodi"))


def _key(row):
    return (row["date"], row["day"], row["open"], row["jodi"], row["close"])


def save(weeks, keep_recent=8, today=None):
    """Merge fetched draws into the CSV; keep history.json small.

    The fetched chart is the full history in true sequence order, so the
    merged CSV follows that order. This matters twice over:
    - The old append-only logic only added dates after the last stored
      date, so a three-year gap in the middle of the dataset
      (2023-04-17 to 2026-04-25) could never be filled.
    - The source site has some weeks with wrong years, so sequence order
      is trustworthy while sorting by date is not.

    Blank placeholder rows for today/future (draw not yet published) are
    never stored: storing one used to block that date forever. Historical
    blank rows are kept as a record of closures/missing days. Stored
    completed rows that the site no longer shows are preserved.
    Returns (added_or_filled, total_fetched_draws).
    """
    DATA_DIR.mkdir(exist_ok=True)
    today = today or datetime.now().strftime("%Y-%m-%d")
    rows = [_clean(r) for r in flatten(weeks)]

    existing_rows = []
    if CSV_PATH.exists():
        with open(CSV_PATH, newline="", encoding="utf-8") as f:
            existing_rows = [_clean(r) for r in csv.DictReader(f)]
    existing_keys = {_key(r) for r in existing_rows}

    merged, seen = [], set()
    for r in rows:
        if not _has_result(r) and r["date"] >= today:
            continue  # unpublished placeholder; do not store
        if _key(r) in seen:
            continue
        seen.add(_key(r))
        merged.append(r)

    # Preserve any stored completed rows the site no longer shows,
    # keeping them at the end they belong to by date.
    orphans = [r for r in existing_rows
               if _has_result(r) and _key(r) not in seen]
    if orphans and merged:
        before = [r for r in orphans if r["date"] < merged[0]["date"]]
        after = [r for r in orphans if r["date"] >= merged[0]["date"]]
        merged = before + merged + after
    elif orphans:
        merged = orphans

    changed = sum(1 for r in merged if _key(r) not in existing_keys)
    changed += sum(1 for r in existing_rows if _key(r) not in seen
                   and not _has_result(r) and r["date"] >= today)

    if merged != existing_rows or not CSV_PATH.exists():
        with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["date", "day", "open", "jodi", "close"])
            writer.writeheader()
            writer.writerows(merged)

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(weeks[-keep_recent:], f, indent=1)

    return changed, len(rows)

def main():
    html = fetch_html()
    weeks = parse_table(html)
    if not weeks:
        print("ERROR: no rows parsed", file=sys.stderr)
        return 1
    added, total = save(weeks)
    print(f"fetched {len(weeks)} weeks ({total} draws); added/filled {added} draws")
    return 0


if __name__ == "__main__":
    sys.exit(main())

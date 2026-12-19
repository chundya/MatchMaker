#!/usr/bin/env python3
"""One-command pipeline: fetch -> analyze -> predict -> report -> dashboard.

Usage:
    python3 run.py             # full pipeline (fetch + everything)
    python3 run.py --no-fetch  # skip fetching (offline / analyze stored data)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent

STEPS = [
    ("analysis  ", "report.py"),
    ("prediction", "predict_report.py"),
    ("dashboard ", "dashboard.py"),
]


def run(script, args=()):
    r = subprocess.run([sys.executable, str(ROOT / script), *args])
    return r.returncode


def main():
    if "--no-fetch" not in sys.argv:
        print("== fetch ==")
        if run("fetcher.py") != 0:
            print("fetch failed; continuing with stored data", file=sys.stderr)
    ok = 0
    for label, script in STEPS:
        print(f"== {label.strip()} ==")
        if run(script) != 0:
            ok = 1
            print(f"{script} failed", file=sys.stderr)
    return ok


if __name__ == "__main__":
    sys.exit(main())

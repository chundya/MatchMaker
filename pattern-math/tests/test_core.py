#!/usr/bin/env python3
"""Regression tests for the bugs found in the 2026-12-19 review.

Run: python3 -m unittest discover -s tests
"""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import fetcher
import predictor as P


def row(date, day, open_p="123", jodi="64", close_p="456"):
    return {"date": date, "day": day, "open": open_p,
            "jodi": jodi, "close": close_p}


class TestFetcherSave(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = (fetcher.DATA_DIR, fetcher.CSV_PATH, fetcher.JSON_PATH)
        d = Path(self.tmp.name)
        fetcher.DATA_DIR, fetcher.CSV_PATH, fetcher.JSON_PATH = (
            d, d / "kalyan.csv", d / "history.json")

    def tearDown(self):
        fetcher.DATA_DIR, fetcher.CSV_PATH, fetcher.JSON_PATH = self.old
        self.tmp.cleanup()

    def weeks(self, draws):
        return [{"week_start": "14/12/2026", "week_end": "19/12/2026",
                 "draws": draws}]

    def read(self):
        with open(fetcher.CSV_PATH, newline="") as f:
            return list(csv.DictReader(f))

    def test_blank_today_placeholder_not_stored_then_filled(self):
        draws = [{"day": d, "open": "123", "jodi": "64", "close": "456"}
                 for d in ("Mon", "Tue", "Wed", "Thu", "Fri")]
        draws.append({"day": "Sat", "open": None, "jodi": None,
                      "close": None})
        fetcher.save(self.weeks(draws), today="2026-12-19")
        self.assertEqual(len(self.read()), 5)  # no Saturday placeholder

        draws[-1] = {"day": "Sat", "open": "123", "jodi": "64",
                     "close": "456"}
        fetcher.save(self.weeks(draws), today="2026-12-20")
        rows = self.read()
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[-1]["date"], "2026-12-19")
        self.assertEqual(rows[-1]["jodi"], "64")


class TestPredictor(unittest.TestCase):
    def history(self, n=300):
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        return [row(f"2026-01-{(i % 28) + 1:02d}", days[i % 6],
                    f"{i % 10}23", "00", f"{(i + 3) % 10}56")
                for i in range(n)]

    def test_recency_never_seen_gets_max_weight(self):
        hist = [row("2026-01-01", "Mon", "123", "64", "456")] * 50
        dist = P.method_recency(hist)["open"]  # open ank always 6
        self.assertEqual(max(dist, key=dist.get) != 6, True)
        # all never-seen anks share the top weight
        top = max(dist.values())
        self.assertEqual(sum(1 for v in dist.values() if v == top), 9)

    def test_dayfreq_after_saturday_targets_monday(self):
        self.assertEqual(P.next_draw_day("Sat"), "Mon")
        self.assertEqual(P.next_draw_day("Fri"), "Sat")

    def test_family_differs_from_freq(self):
        hist = self.history()
        self.assertNotEqual(P.method_family(hist)["open"],
                            P.method_freq(hist)["open"])

    def test_lag2_open_tilt(self):
        # last two open anks: 0 (two draws ago, panna 280) then 5 (780);
        # the tilt must lift ank 0 above its untilted ensemble share
        hist = self.history(300)
        hist[-2] = row("2026-12-26", "Sat", "280", "04", "347")
        hist[-1] = row("2026-12-28", "Mon", "780", "56", "268")
        tilted = P.ensemble(hist)["open"]
        old = P.LAG2_OPEN_TILT
        try:
            P.LAG2_OPEN_TILT = 1.0
            untilted = P.ensemble(hist)["open"]
        finally:
            P.LAG2_OPEN_TILT = old
        self.assertGreater(tilted[0], untilted[0])
        self.assertAlmostEqual(sum(tilted.values()), 1.0, places=9)

    def test_distributions_sum_to_one(self):
        hist = self.history()
        for name, fn in P.METHODS.items():
            for side in ("open", "close"):
                self.assertAlmostEqual(sum(fn(hist)[side].values()), 1.0,
                                       places=9, msg=name)


if __name__ == "__main__":
    unittest.main()

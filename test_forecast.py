"""Run with python3 -B -m unittest -v from this directory."""

import csv
import unittest
import xml.etree.ElementTree as ET
from datetime import date, timedelta

import forecast as f


class ForecastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts = f.load_counts()
        cls.validation = f.backtest(cls.counts, f.VALIDATION, f.TEST)
        cls.test_days = f.backtest(cls.counts, f.TEST, f.END)

    def test_coverage_and_split(self):
        self.assertEqual(len(self.counts), 731)
        self.assertEqual(sum(self.counts.values()), 3292679)
        self.assertEqual(len(self.validation), 182)
        self.assertEqual(len(self.test_days), 184)
        self.assertEqual(self.validation[-1]["date"], date(2012, 6, 30))
        self.assertEqual(self.test_days[0]["date"], date(2012, 7, 1))

    def test_first_july_forecast_by_hand(self):
        row = self.test_days[0]
        self.assertEqual(row["actual"], 5531)
        self.assertEqual(row["yesterday"], 5687)
        self.assertEqual(row["week_ago"], 6891)
        self.assertEqual(row["same_weekday_4"], (6891 + 6978 + 6598 + 7641) / 4)
        self.assertAlmostEqual(row["mean_7"], 46476 / 7)

    def test_short_history_is_rejected(self):
        with self.assertRaises(ValueError):
            f.predict([1] * 27)

    def test_target_is_unavailable_until_tomorrow(self):
        changed = self.counts.copy()
        changed[f.TEST] = 1
        changed[f.TEST + timedelta(days=1)] = 2
        a, b = f.backtest(changed, f.TEST, f.TEST + timedelta(days=2))
        for model in f.MODELS:
            self.assertEqual(a[model], self.test_days[0][model])
        self.assertEqual(b["yesterday"], 1)

    def test_selection_and_score(self):
        validation = f.score(self.validation)
        self.assertEqual(min(validation, key=validation.get), "mean_7")
        self.assertAlmostEqual(validation["mean_7"], 823.8783, places=4)
        test = f.score(self.test_days)
        self.assertAlmostEqual(test["mean_7"], 871.5590, places=4)
        self.assertAlmostEqual(test["yesterday"], 840.0761, places=4)

    def test_saved_forecasts_and_scores(self):
        with (f.HERE / "results/forecasts.csv").open(encoding="utf-8", newline="") as src:
            daily = list(csv.DictReader(src))
        self.assertEqual(len(daily), 366)
        for row, expected in zip(daily, self.validation + self.test_days):
            self.assertEqual(row["date"], str(expected["date"]))
            for key in (*f.MODELS, "actual"):
                self.assertAlmostEqual(float(row[key]), expected[key], delta=0.000051)

        # Recalculate each score from the rounded, downloadable predictions.
        validation = [r for r in daily if r["period"] == "validation"]
        test = [r for r in daily if r["period"] == "test"]
        groups = {"validation": validation, "test": test}
        for month in range(7, 13):
            period = f"2012-{month:02}"
            groups[period] = [r for r in test if r["date"].startswith(period)]
        groups["test_excl_2012-10-29"] = [r for r in test if r["date"] != "2012-10-29"]
        with (f.HERE / "results/metrics.csv").open(encoding="utf-8", newline="") as src:
            scores = list(csv.DictReader(src))
        self.assertEqual([r["period"] for r in scores], list(groups))
        for row in scores:
            subset = groups[row["period"]]
            self.assertEqual(len(subset), int(row["days"]))
            for model in f.MODELS:
                errors = [abs(float(r[model]) - int(r["actual"])) for r in subset]
                self.assertAlmostEqual(sum(errors) / len(errors), float(row[model + "_mae"]),
                                       delta=0.00011)

    def test_svg_reports_largest_miss(self):
        worst = max(self.test_days, key=lambda row: f.absolute_error(row, "mean_7"))
        svg = ET.parse(f.HERE / "results/forecast.svg")
        desc = svg.findtext("{http://www.w3.org/2000/svg}desc")
        self.assertIn(str(worst["date"]), desc)
        self.assertIn(f'{worst["mean_7"]:,.0f}', desc)
        self.assertIn(str(worst["actual"]), desc)

    def test_both_charts_match_daily_data(self):
        ns = "{http://www.w3.org/2000/svg}"
        rows = [r for r in self.test_days if date(2012, 10, 22) <= r["date"] <= date(2012, 11, 5)]
        self.assertEqual(len(rows), 15)
        for filename, left, right, top, bottom in [
            ("forecast.svg", 68, 744, 112, 350),
            ("forecast-mobile.svg", 48, 284, 147, 359),
        ]:
            svg = ET.parse(f.HERE / "results" / filename)
            text = [t.text for t in svg.iter(ns + "text")]
            for label in ("Daily bike rentals", "0", "Oct 29", "7,047", "22"):
                self.assertIn(label, text)
            joined = " ".join(text)
            self.assertIn("Largest test error for the seven-day average, 2012-10-29", joined)
            self.assertIn("Next-day forecast (mean of the previous 7 days)", joined)
            curves = list(svg.iter(ns + "polyline"))
            self.assertEqual(len(curves), 2)
            self.assertIsNone(curves[0].get("stroke-dasharray"))
            self.assertTrue(curves[1].get("stroke-dasharray"))
            for key, curve in zip(("actual", "mean_7"), curves):
                points = curve.get("points").split()
                self.assertEqual(len(points), len(rows))
                for i, point in enumerate(points):
                    x, y = map(float, point.split(","))
                    self.assertAlmostEqual(x, left + (right-left)*i/14, delta=0.0051)
                    self.assertAlmostEqual(y, bottom - (bottom-top)*rows[i][key]/8000, delta=0.0051)


if __name__ == "__main__":
    unittest.main()

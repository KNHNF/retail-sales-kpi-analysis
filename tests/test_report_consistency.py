"""Internal consistency checks on the reported KPI figures.

These read reports/sales_kpi_report.txt and do not need the Kaggle dataset.
They never change the reported numbers; they check the numbers agree.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from report_parser import parse_report  # noqa: E402


class ReportConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep = parse_report()

    def test_total_matches_country_sum(self):
        self.assertAlmostEqual(self.rep["countries"].sum(), self.rep["total"], delta=0.05)

    def test_total_matches_monthly_sum(self):
        self.assertAlmostEqual(self.rep["monthly"].sum(), self.rep["total"], delta=0.05)

    def test_counts(self):
        self.assertEqual(len(self.rep["countries"]), 38)
        self.assertEqual(len(self.rep["monthly"]), 13)
        self.assertEqual(len(self.rep["products"]), 10)

    def test_countries_sorted_descending(self):
        self.assertTrue(self.rep["countries"].is_monotonic_decreasing)

    def test_uk_is_top_country(self):
        self.assertEqual(self.rep["countries"].index[0], "United Kingdom")

    def test_q4_is_seasonal_peak(self):
        m = self.rep["monthly"]
        self.assertEqual(m.idxmax(), "2011-11")

    def test_top_products_include_non_merchandise_lines(self):
        # Documents a known definition issue: postage and manual lines are
        # counted as products in the reported top 10.
        names = set(self.rep["products"].index)
        self.assertTrue({"DOTCOM POSTAGE", "POSTAGE", "Manual"} <= names)


if __name__ == "__main__":
    unittest.main()

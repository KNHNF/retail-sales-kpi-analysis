"""Tests that pin down the KPI definition used by generate_report.py."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import generate_report  # noqa: E402


def run(frame):
    with patch.object(generate_report.pd, "read_csv", return_value=frame), \
         patch.object(generate_report.os, "makedirs"), \
         patch("builtins.open", unittest.mock.mock_open()):
        return generate_report.generate_report()


def base(**over):
    d = {
        "InvoiceNo": ["1"], "Description": ["A"], "Quantity": [2],
        "UnitPrice": [1.5], "InvoiceDate": ["2011-01-05"],
        "Country": ["United Kingdom"], "CustomerID": [1.0],
    }
    d.update(over)
    return pd.DataFrame(d)


class KpiDefinitionTests(unittest.TestCase):
    def test_revenue_is_quantity_times_price(self):
        df, *_ = run(base())
        self.assertEqual(df["Revenue"].iloc[0], 3.0)

    def test_missing_customer_id_is_kept(self):
        # Report definition keeps rows with no CustomerID. The dashboard drops them.
        df, *_ = run(base(CustomerID=[None]))
        self.assertEqual(len(df), 1)

    def test_zero_price_row_adds_no_revenue(self):
        df, monthly, *_ = run(base(UnitPrice=[0.0]))
        self.assertEqual(monthly.sum(), 0.0)

    def test_negative_price_with_positive_quantity_reduces_revenue(self):
        # Known gap: price <= 0 is not filtered in the report, unlike the dashboard.
        df, monthly, *_ = run(base(UnitPrice=[-5.0]))
        self.assertEqual(monthly.sum(), -10.0)

    def test_cancellation_prefix_is_removed(self):
        df, *_ = run(base(InvoiceNo=["C1"]))
        self.assertEqual(len(df), 0)

    def test_monthly_grouping_by_calendar_month(self):
        frame = base(InvoiceNo=["1", "2"], Description=["A", "A"], Quantity=[1, 1],
                     UnitPrice=[1.0, 2.0], InvoiceDate=["2011-01-31", "2011-02-01"],
                     Country=["X", "X"], CustomerID=[1.0, 1.0])
        _, monthly, *_ = run(frame)
        self.assertEqual(list(monthly.values), [1.0, 2.0])


if __name__ == "__main__":
    unittest.main()

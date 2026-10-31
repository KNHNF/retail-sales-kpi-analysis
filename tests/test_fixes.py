from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
from mysql.connector import Error as MySQLError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import data_quality
import generate_report
import load_data

SAMPLE = ROOT / "examples" / "sample_sales.csv"


def loader_frame(**overrides):
    base = {
        "InvoiceNo": ["100", "101"],
        "StockCode": ["A", "B"],
        "Description": ["Widget", None],
        "Quantity": [2, 1],
        "InvoiceDate": ["2011-01-01 10:00", "not a date"],
        "UnitPrice": [3.5, 4.0],
        "CustomerID": [12345, 67890],
        "Country": ["United Kingdom", "France"],
    }
    base.update(overrides)
    return pd.DataFrame(base)


def mock_connection():
    connection = MagicMock()
    cursor = MagicMock()
    connection.cursor.return_value = cursor
    connection.is_connected.return_value = True
    return connection, cursor


class LoaderFixTests(unittest.TestCase):
    def test_unparseable_invoice_date_is_dropped_not_a_crash(self) -> None:
        connection, cursor = mock_connection()
        with patch.object(load_data.pd, "read_csv", return_value=loader_frame()), \
             patch.object(load_data.mysql.connector, "connect", return_value=connection):
            cleaned = load_data.load_data()
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cursor.execute.call_count, 1)

    def test_missing_description_is_stored_as_null_not_the_string_nan(self) -> None:
        connection, cursor = mock_connection()
        frame = loader_frame(InvoiceDate=["2011-01-01 10:00", "2011-01-01 11:00"])
        with patch.object(load_data.pd, "read_csv", return_value=frame), \
             patch.object(load_data.mysql.connector, "connect", return_value=connection):
            load_data.load_data()
        descriptions = [call.args[1][2] for call in cursor.execute.call_args_list]
        self.assertEqual(descriptions, ["Widget", None])

    def test_database_error_is_raised_not_swallowed(self) -> None:
        connection, cursor = mock_connection()
        cursor.execute.side_effect = MySQLError("insert failed")
        frame = loader_frame(InvoiceDate=["2011-01-01 10:00", "2011-01-01 11:00"])
        with patch.object(load_data.pd, "read_csv", return_value=frame), \
             patch.object(load_data.mysql.connector, "connect", return_value=connection):
            with self.assertRaises(MySQLError):
                load_data.load_data()
        connection.commit.assert_not_called()
        connection.close.assert_called_once()

    def test_missing_dataset_gives_a_clear_message(self) -> None:
        with patch.object(load_data.pd, "read_csv", side_effect=FileNotFoundError()):
            with self.assertRaisesRegex(FileNotFoundError, "data/dataset.csv"):
                load_data.load_data()


class ReportFixTests(unittest.TestCase):
    def test_zero_and_negative_prices_are_excluded_from_kpis(self) -> None:
        frame = pd.DataFrame(
            {
                "InvoiceNo": ["1", "2", "3"],
                "Description": ["Widget", "Free", "Adjust"],
                "Quantity": [2, 5, 1],
                "UnitPrice": [10.0, 0.0, -4.0],
                "InvoiceDate": ["2011-01-01"] * 3,
                "Country": ["United Kingdom"] * 3,
            }
        )
        with tempfile.TemporaryDirectory() as out, \
             patch.object(generate_report.pd, "read_csv", return_value=frame):
            cleaned, monthly, *_ = generate_report.generate_report(reports_dir=out)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(monthly.sum(), 20.0)

    def test_report_names_missing_columns(self) -> None:
        frame = pd.DataFrame({"InvoiceNo": ["1"], "Quantity": [1]})
        with tempfile.TemporaryDirectory() as out, \
             patch.object(generate_report.pd, "read_csv", return_value=frame):
            with self.assertRaisesRegex(ValueError, "UnitPrice"):
                generate_report.generate_report(reports_dir=out)

    def test_quality_check_names_missing_columns(self) -> None:
        frame = pd.DataFrame({"Quantity": [1]})
        with tempfile.TemporaryDirectory() as out, \
             patch.object(data_quality.pd, "read_csv", return_value=frame):
            with self.assertRaisesRegex(ValueError, "UnitPrice"):
                data_quality.run_quality_checks(reports_dir=out)

    def test_missing_csv_gives_a_clear_message(self) -> None:
        with tempfile.TemporaryDirectory() as out:
            with self.assertRaisesRegex(FileNotFoundError, "nope.csv"):
                generate_report.generate_report(f"{out}/nope.csv", out)


class OfflineExampleTests(unittest.TestCase):
    def test_sample_csv_runs_end_to_end_into_a_temp_folder(self) -> None:
        with tempfile.TemporaryDirectory() as out:
            generate_report.generate_report(str(SAMPLE), out)
            data_quality.run_quality_checks(str(SAMPLE), out)
            self.assertTrue((Path(out) / "sales_kpi_report.txt").exists())
            quality = (Path(out) / "quality_report.txt").read_text()
        self.assertIn("Duplicate Rows: 1", quality)
        self.assertIn("Negative Quantities: 1", quality)
        self.assertIn("Zero or Negative Prices: 1", quality)


if __name__ == "__main__":
    unittest.main()

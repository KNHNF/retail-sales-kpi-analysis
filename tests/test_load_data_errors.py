from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
from mysql.connector import Error


SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

import load_data


class LoadDataErrorTests(unittest.TestCase):
    def test_mysql_connect_error_still_returns_cleaned_frame(self) -> None:
        """When mysql.connector.connect raises Error, cleaned frame is still returned."""
        frame = pd.DataFrame(
            {
                "InvoiceNo": ["100", "101"],
                "StockCode": ["A", "B"],
                "Description": ["Widget", "Gadget"],
                "Quantity": [2, 1],
                "InvoiceDate": ["2011-01-01 10:00", "2011-01-01 11:00"],
                "UnitPrice": [3.5, 4.0],
                "CustomerID": [12345, 67890],
                "Country": ["United Kingdom", "France"],
            }
        )

        with patch.object(load_data.pd, "read_csv", return_value=frame), \
             patch.object(load_data.mysql.connector, "connect", side_effect=Error("Connection refused")):
            result = load_data.load_data()

        self.assertEqual(len(result), 2)
        self.assertListEqual(list(result.columns), list(frame.columns))

    def test_missing_customer_id_inserted_as_none(self) -> None:
        """Missing CustomerID values are inserted as None, not dropped."""
        frame = pd.DataFrame(
            {
                "InvoiceNo": ["100", "101", "102"],
                "StockCode": ["A", "B", "C"],
                "Description": ["Widget", "Gadget", "Tool"],
                "Quantity": [2, 1, 3],
                "InvoiceDate": ["2011-01-01 10:00", "2011-01-01 11:00", "2011-01-01 12:00"],
                "UnitPrice": [3.5, 4.0, 2.5],
                "CustomerID": [12345, None, 67890],
                "Country": ["United Kingdom", "France", "Germany"],
            }
        )
        connection = MagicMock()
        cursor = MagicMock()
        connection.cursor.return_value = cursor
        connection.is_connected.return_value = True

        with patch.object(load_data.pd, "read_csv", return_value=frame), \
             patch.object(load_data.mysql.connector, "connect", return_value=connection):
            result = load_data.load_data()

        self.assertEqual(len(result), 3)
        self.assertEqual(cursor.execute.call_count, 3)
        calls = cursor.execute.call_args_list
        self.assertIsNone(calls[1][0][1][6])

    def test_rows_missing_quantity_or_unitprice_are_dropped(self) -> None:
        """Rows with missing Quantity or UnitPrice are dropped during cleaning."""
        frame = pd.DataFrame(
            {
                "InvoiceNo": ["100", "101", "102", "103"],
                "StockCode": ["A", "B", "C", "D"],
                "Description": ["Widget", "Gadget", "Tool", "Doodad"],
                "Quantity": [2, None, 3, 1],
                "InvoiceDate": ["2011-01-01 10:00", "2011-01-01 11:00", "2011-01-01 12:00", "2011-01-01 13:00"],
                "UnitPrice": [3.5, 4.0, None, 2.5],
                "CustomerID": [12345, 67890, 11111, 22222],
                "Country": ["United Kingdom", "France", "Germany", "Spain"],
            }
        )
        connection = MagicMock()
        cursor = MagicMock()
        connection.cursor.return_value = cursor
        connection.is_connected.return_value = True

        with patch.object(load_data.pd, "read_csv", return_value=frame), \
             patch.object(load_data.mysql.connector, "connect", return_value=connection):
            result = load_data.load_data()

        self.assertEqual(len(result), 2)
        self.assertEqual(cursor.execute.call_count, 2)
        self.assertListEqual(list(result["InvoiceNo"]), ["100", "103"])


if __name__ == "__main__":
    unittest.main()

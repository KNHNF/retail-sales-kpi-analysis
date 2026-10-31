import os
import pandas as pd


def run_quality_checks(file_path=None, reports_dir=None):
    """
    Loads dataset and performs data quality checks.
    Saves a quality report to reports_dir (default: /reports).
    file_path defaults to data/dataset.csv.
    """

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = file_path or os.path.join(BASE_DIR, "data", "dataset.csv")

    reports_dir = reports_dir or os.path.join(BASE_DIR, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    try:
        df = pd.read_csv(file_path, encoding="ISO-8859-1")
    except FileNotFoundError:
        raise FileNotFoundError(f"Dataset not found at {file_path}.") from None
    missing = [c for c in ("InvoiceDate", "Quantity", "UnitPrice") if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

    report_lines = []
    report_lines.append("=== DATA QUALITY REPORT ===\n")

    # Missing values
    report_lines.append("Missing Values Per Column:\n")
    report_lines.append(str(df.isnull().sum()))
    report_lines.append("\n")

    # Duplicates
    duplicates = df.duplicated().sum()
    report_lines.append(f"Duplicate Rows: {duplicates}\n")

    # Negative quantities
    negative_qty = (df["Quantity"] < 0).sum()
    report_lines.append(f"Negative Quantities: {negative_qty}\n")

    # Bad prices
    bad_prices = (df["UnitPrice"] <= 0).sum()
    report_lines.append(f"Zero or Negative Prices: {bad_prices}\n")

    # Save report
    report_path = os.path.join(reports_dir, "quality_report.txt")

    with open(report_path, "w") as f:
        for line in report_lines:
            f.write(line + "\n")

    print("Data quality report generated.")

    return df


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run data quality checks.")
    parser.add_argument("--csv", help="input CSV (default data/dataset.csv)")
    parser.add_argument("--reports-dir", help="output folder (default reports/)")
    args = parser.parse_args()
    run_quality_checks(args.csv, args.reports_dir)

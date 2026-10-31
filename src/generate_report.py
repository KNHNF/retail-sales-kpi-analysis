import os
import pandas as pd


def generate_report(file_path=None, reports_dir=None):
    """
    Loads dataset, performs cleaning, calculates KPIs,
    and saves a structured sales KPI report (text only, no charts).
    file_path defaults to data/dataset.csv, reports_dir to reports/.
    """

    # Project root directory
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = file_path or os.path.join(BASE_DIR, "data", "dataset.csv")

    # Ensure reports folder exists
    reports_dir = reports_dir or os.path.join(BASE_DIR, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    # Load data
    try:
        df = pd.read_csv(file_path, encoding="ISO-8859-1")
    except FileNotFoundError:
        raise FileNotFoundError(f"Dataset not found at {file_path}.") from None
    required = ["InvoiceNo", "Description", "Quantity", "UnitPrice", "InvoiceDate", "Country"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")

    # Convert InvoiceDate to datetime
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")

    # Remove cancelled invoices
    df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

    # Remove negative quantities
    df = df[df["Quantity"] > 0]

    # Remove zero or negative prices
    df = df[df["UnitPrice"] > 0]

    # Calculate revenue
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]

    report_lines = []
    report_lines.append("=== SALES KPI REPORT ===\n")

    # Total Revenue
    total_revenue = df["Revenue"].sum()
    report_lines.append(f"Total Revenue: £{total_revenue:,.2f}\n")

    # Top 10 Products
    top_products = (
        df.groupby("Description")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    report_lines.append("Top 10 Products by Revenue:\n")
    report_lines.append(str(top_products))
    report_lines.append("\n")

    # Revenue by Country
    revenue_by_country = (
        df.groupby("Country")["Revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    report_lines.append("Revenue by Country:\n")
    report_lines.append(str(revenue_by_country))
    report_lines.append("\n")

    # Extract top 10 countries for plotting
    top_10_countries = revenue_by_country.head(10)

    # Monthly Revenue
    df["YearMonth"] = df["InvoiceDate"].dt.to_period("M")

    monthly_revenue = (
        df.groupby("YearMonth")["Revenue"]
        .sum()
    )

    report_lines.append("Monthly Revenue Trend:\n")
    report_lines.append(str(monthly_revenue))

    # Save report
    report_path = os.path.join(reports_dir, "sales_kpi_report.txt")

    with open(report_path, "w") as f:
        for line in report_lines:
            f.write(line + "\n")

    print("Sales KPI report generated successfully.")

    return df, monthly_revenue, top_products, revenue_by_country, top_10_countries


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate the sales KPI text report.")
    parser.add_argument("--csv", help="input CSV (default data/dataset.csv)")
    parser.add_argument("--reports-dir", help="output folder (default reports/)")
    args = parser.parse_args()
    generate_report(args.csv, args.reports_dir)

# Retail Sales KPI Analysis

[![Python](https://img.shields.io/badge/Python-3.10+-3572A5?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql&logoColor=white)](https://mysql.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://retail-sales-kpi-analysis.streamlit.app)
[![License: MIT](https://img.shields.io/badge/License-MIT-a78bfa?style=flat-square)](LICENSE)

End-to-end data engineering and analytics pipeline that transforms raw retail transactions into validated, structured, and business-ready insights. Covers ingestion, cleaning, MySQL storage, automated data quality checks, KPI generation, and visual reporting.

**Dataset:** Online Retail 2010-2011 · ~500K transactions · £10.6M revenue · 38 countries

---

## Live Dashboard

Interactive Streamlit dashboard - filter by date range and country, explore monthly revenue trends, top products, and data quality metrics.

[Open dashboard](https://retail-sales-kpi-analysis.streamlit.app) - upload the dataset CSV (Kaggle link in the sidebar) and the dashboard loads instantly.

---

## Pipeline Architecture

```
CSV (Kaggle)
    |
src/load_data.py       cleaning, validation, MySQL insert
    |
src/data_quality.py    automated quality checks
    |
src/generate_report.py KPI calculation, text report
    |
reports/               text reports

notebooks/sales_analysis.ipynb  draws the PNG charts in outputs/
```

The scripts do not produce the PNG charts. The committed charts come from the notebook.

---

## Key Results

| Metric | Value |
|---|---|
| Total revenue | ~£10.6M |
| Transactions (cleaned) | ~400K |
| Countries | 38 |
| Top revenue source | United Kingdom |
| Seasonal peak | Q4 (Oct-Dec) |

---

## Tech Stack

| Tool | Use |
|---|---|
| Python, Pandas, Matplotlib | ETL, analysis, visualisation |
| MySQL 8.0 | Structured storage and querying |
| Streamlit | Interactive dashboard |
| Git, GitHub | Version control |

---

## Setup

**1. Get the dataset**

Download from Kaggle and save it as `data/dataset.csv`:
[Online Retail Dataset](https://www.kaggle.com/datasets/ulrikthygepedersen/online-retail-dataset)

The Streamlit dashboard reads `data/online_retail.csv` instead, or an uploaded file. Use the same CSV under both names if you want both.

**2. Create and activate a virtual environment**

```bash
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # macOS/Linux
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure MySQL**

Only `src/load_data.py` needs MySQL. The connection details are hardcoded in that file (host `localhost`, user `root`, empty password, database `sales_db`). Edit them there. The script does not create the database or table. It expects a `sales` table with these columns (types are a suggestion, not tested against a server):

```sql
CREATE TABLE sales (
    invoice_no VARCHAR(20), stock_code VARCHAR(20), description VARCHAR(255),
    quantity INT, invoice_date DATETIME, unit_price DECIMAL(10,2),
    customer_id INT NULL, country VARCHAR(60)
);
```

Re-running the loader inserts the rows again. It does not clear the table.

**5. Run the pipeline**

```bash
python src/load_data.py
python src/data_quality.py
python src/generate_report.py
```

`data_quality.py` and `generate_report.py` read the CSV directly and do not need MySQL. They overwrite the files in `reports/`. If MySQL fails, `load_data.py` prints the error and exits with a traceback.

**Offline example (no MySQL, no Kaggle download)**

`examples/sample_sales.csv` is a small made-up file, not real data. This writes to a temporary folder and leaves `reports/` alone:

```bash
python src/generate_report.py --csv examples/sample_sales.csv --reports-dir /tmp/kpi_demo
python src/data_quality.py --csv examples/sample_sales.csv --reports-dir /tmp/kpi_demo
```

**6. Run the Streamlit dashboard**

```bash
streamlit run streamlit_app.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests use small in-memory fixtures, a mocked MySQL connection and the sample CSV. They need `pandas` and `mysql-connector-python` installed (the loader imports the connector) but no Kaggle dataset, MySQL server or Streamlit. The Streamlit app and the notebook are not tested.

---

## Visual Outputs

### Monthly Revenue Trend
![Monthly Revenue Trend](outputs/monthly_revenue_trend.png)

### Top 10 Products by Revenue
![Top 10 Products](outputs/top_10_products.png)

### Top 10 Countries by Revenue
![Top 10 Countries](outputs/top_10_countries.png)

---

## Data Quality Checks

What each stage actually does:

- `load_data.py`: drops rows missing InvoiceNo, StockCode, Quantity, UnitPrice or a parseable InvoiceDate. It does not remove missing CustomerID (stored as NULL), negative quantities, bad prices or cancellations.
- `data_quality.py`: reports missing values per column, duplicate row count, negative quantity count and zero or negative price count. It reports only and changes no data.
- `generate_report.py`: excludes cancellations (InvoiceNo starting with C), quantities of zero or less and prices of zero or less. It does not drop missing CustomerID or duplicate rows.
- `streamlit_app.py`: additionally drops rows with missing CustomerID, and parses dates day first.

There is no country distribution check.

---

## Limitations

- Dataset is historical (2010-2011)
- The "Key Results" figures above were not re-derived in this review and depend on which cleaning stage is used (see Data Quality Checks)
- The dashboard link and Python 3.10 support were not checked here (CI runs Python 3.11)
- No logging, no table creation, no de-duplication on reload
- No customer-level segmentation or cohort analysis
- No product category hierarchy
- No currency conversion
- MySQL schema is intentionally simple for demonstration purposes

---

## Future Improvements

- SQL-based aggregation for performance comparison with Pandas
- Customer segmentation using RFM analysis
- Logging
- PostgreSQL migration

---

## Author

**Karan Homayounfar** · MSc Data Science, UWE Bristol
[Portfolio](https://karan-portfolio-al7.pages.dev) · [LinkedIn](https://linkedin.com/in/karan-homayounfar) · [GitHub](https://github.com/KNHNF)

## License

MIT license, free to use, modify, and build upon.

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
src/generate_report.py KPI calculation, chart generation
    |
outputs/               PNG charts
reports/               summary report
```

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

Download from Kaggle and place in the `data/` folder:
[Online Retail Dataset](https://www.kaggle.com/datasets/ulrikthygepedersen/online-retail-dataset)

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

Update the connection details in `src/load_data.py`:

```python
host = "localhost"
user = "your_user"
password = "your_password"
database = "retail_db"
```

**5. Run the pipeline**

```bash
python src/load_data.py
python src/data_quality.py
python src/generate_report.py
```

**6. Run the Streamlit dashboard**

```bash
streamlit run streamlit_app.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests use a small in-memory transaction fixture and a mocked MySQL connection. They check the filtering and KPI calculations without the Kaggle dataset, MySQL server or Streamlit dashboard.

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

The pipeline runs automated checks after loading:

- Missing CustomerID detection and removal
- Negative quantity and price filtering
- Cancellation removal (InvoiceNo starting with C)
- Duplicate transaction detection
- Country distribution validation

---

## KPI review findings

A review of the KPI definitions found the following. Reported results were not changed.

1. **Two revenue definitions.** `src/generate_report.py` keeps rows with a missing CustomerID and rows with UnitPrice <= 0. `streamlit_app.py` drops both. The report total (£10,644,560.42) and the dashboard total therefore differ. The dashboard header hard-codes "~£10.6M", which matches the report, not the dashboard filter. Draft, check: confirm the dashboard figure by running it on the dataset.
2. **Non-merchandise lines in the top products.** DOTCOM POSTAGE, POSTAGE and Manual appear in the reported top 10. They are charges, not products. The new chart marks them in red.
3. **README "Transactions (cleaned) ~400K"** matches the dashboard filter, not the report filter, which keeps roughly 530K rows. Draft, check.
4. **Negative prices.** README lists "negative quantity and price filtering", but the report only filters quantity. Zero-price rows add no revenue, negative-price rows reduce it.
5. **Cancellation filter** removes `C` invoices and Quantity <= 0 rows. Returns not linked to a `C` invoice are removed only by the quantity rule.
6. **Partial final month.** December 2011 is much lower than November. It may be a partial month. Draft, check.
7. **Report encoding.** `reports/sales_kpi_report.txt` was written without an explicit encoding, so the pound sign can appear garbled on some systems.

The reported figures are internally consistent: monthly and country totals both sum to the reported total (see `tests/test_report_consistency.py`).

## Data dictionary

See [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

## Improved chart set

Generated from the reported figures with `python src/make_charts.py`, written to `outputs/charts/`. Same palette, GBP axes, labelled axes and source note on every chart.

![Monthly revenue](outputs/charts/monthly_revenue.png)
![Top 10 lines](outputs/charts/top_10_products.png)
![Top 10 countries](outputs/charts/top_10_countries.png)
![Top 10 countries excluding UK](outputs/charts/top_10_countries_ex_uk.png)

---

## Limitations

- Dataset is historical (2010-2011)
- No customer-level segmentation or cohort analysis
- No product category hierarchy
- No currency conversion
- Revenue is gross of returns that are not marked as cancellations
- KPIs are totals only: no averages, order counts or customer metrics
- MySQL schema is intentionally simple for demonstration purposes

---

## Future Improvements

- SQL-based aggregation for performance comparison with Pandas
- Customer segmentation using RFM analysis
- Logging and pipeline error handling
- PostgreSQL migration

---

## Author

**Karan Homayounfar** · MSc Data Science, UWE Bristol
[Portfolio](https://karan-portfolio-al7.pages.dev) · [LinkedIn](https://linkedin.com/in/karan-homayounfar) · [GitHub](https://github.com/KNHNF)

## License

MIT license, free to use, modify, and build upon.

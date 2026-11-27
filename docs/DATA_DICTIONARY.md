# Data dictionary

Source: Online Retail 2010-2011 (Kaggle), file `data/dataset.csv`, read with ISO-8859-1 encoding. The CSV is not stored in the repo.

## Raw columns

| Column | Type | Meaning | Known issues |
|---|---|---|---|
| InvoiceNo | text | Invoice identifier. A leading `C` marks a cancellation. | Some non-numeric codes (for example adjustments) may exist. Draft, check |
| StockCode | text | Product code | Includes non-product codes such as postage and manual entries. Draft, check |
| Description | text | Product description | 1,454 missing (quality report). Same code can carry different descriptions. Draft, check |
| Quantity | integer | Units on the line | 10,624 negative (returns and adjustments) |
| InvoiceDate | datetime | Invoice timestamp | Parsed with `errors="coerce"`, so bad values become NaT |
| UnitPrice | decimal | Price per unit in GBP | 2,517 rows are zero or negative |
| CustomerID | float | Customer identifier | 135,080 missing |
| Country | text | Customer country | Includes `Unspecified` and `European Community` |

## Derived fields

| Field | Definition | Where |
|---|---|---|
| Revenue | `Quantity * UnitPrice` | `src/generate_report.py` |
| YearMonth | Calendar month of `InvoiceDate` | `src/generate_report.py` |

## KPI definitions

| KPI | Definition in `generate_report.py` | Definition in `streamlit_app.py` |
|---|---|---|
| Total revenue | Sum of Revenue after removing `C` invoices and Quantity <= 0 | Same, and also drops missing CustomerID and UnitPrice <= 0 |
| Revenue by country | Revenue summed by Country | Same, on the dashboard filter |
| Top products | Revenue summed by Description, top 10 | Same, on the dashboard filter |
| Monthly revenue | Revenue summed by calendar month | Same, on the dashboard filter |

The two definitions differ. See the README findings and `CLOUD-REPORT-retail.md`.

# Cloud report: retail-sales-kpi-analysis

Branch: cloud/retail-20261127

## What changed
- tests/test_report_consistency.py: 7 tests that check the reported figures agree (country and monthly sums equal the total, 38 countries, 13 months, UK top, November peak, postage lines in top 10).
- tests/test_kpi_definitions.py: 6 tests that pin the report KPI definition, including the known gaps.
- src/report_parser.py and src/make_charts.py: parse the report and build a consistent chart set in outputs/charts/ (new folder, not touching the old PNGs). Charts are force-added because .gitignore excludes outputs/*.png.
- docs/DATA_DICTIONARY.md.
- README: KPI review findings, data dictionary link, chart set, two extra limitations.
- All 16 tests pass locally (python -m unittest discover -s tests).

Reported results in reports/ and the original charts were not changed.

## Findings (definition problems, not fixed)
1. Report and dashboard use different revenue filters (CustomerID and price). Totals will differ.
2. Postage and Manual lines sit in the top 10 products.
3. README "~400K cleaned transactions" matches the dashboard, not the report.
4. README claims negative price filtering that the report does not do.
5. December 2011 may be partial.
6. Report text file has no explicit encoding, so the pound sign may be garbled.

## Could not verify
- The Kaggle dataset is not in the repo or cloud, so no figure was recomputed from raw data. Dashboard total and the cleaned row count are Draft, check.
- The streamlit app and MySQL load were not run.
- The December partial month claim is Draft, check.
- Old PNGs in outputs/ were not compared to the report.

## Needs Karan's decision
- Which revenue definition is canonical. Changing it would change reported results, so I left it.
- Whether to exclude postage and manual lines from the top products KPI.
- Whether to fix the report encoding (open with encoding="utf-8" in generate_report.py), which changes no numbers.
- Whether to drop the old committed charts in favour of outputs/charts/.
- tests.yml installs only pandas and mysql-connector. make_charts.py needs matplotlib, not run in CI.

No secrets or personal data found. Karan's name and public links are already in the README author section.

# Review result: retail-sales-kpi-analysis

Branch: cloud/retail-sales-kpi-analysis-2026-11-02. Not merged. Nothing touched in reports/, outputs/, notebooks/ or streamlit_app.py.

## What changed

Bugs fixed (each has a test in tests/test_fixes.py):
- None of the three scripts had a main block, so `python src/load_data.py` as written in the README did nothing and exited silently. Added main blocks.
- load_data.py swallowed MySQL errors, printed them, and returned normally. It now re-raises after cleanup.
- load_data.py: a row with an unparseable InvoiceDate was kept, then crashed mid-insert on strftime. InvoiceDate is now in the dropna subset.
- load_data.py: a missing Description was stored as the string "nan". Now NULL.
- generate_report.py did not filter zero or negative UnitPrice although the README said it did. Now filtered. This changes KPI outputs if re-run on the real data. I did not re-run it, and the committed reports/ files were generated before this change.
- Missing CSV and missing columns gave a raw pandas error or KeyError. Now a plain message naming the path or the columns.
- generate_report and data_quality accept optional csv and reports directory (CLI flags `--csv`, `--reports-dir`) so they can run on a sample without overwriting reports/. Defaults unchanged.

Added: examples/sample_sales.csv (made up, labelled synthetic), tests/test_fixes.py.
README: corrected the pipeline diagram (scripts make no charts, the notebook does), the MySQL setup (credentials are hardcoded, table is not created, DDL suggestion added), the data quality list (it overclaimed), the dataset filename mismatch between pipeline and dashboard, added an offline example and extra limitations. No new dependencies.

## What I read
README, src/load_data.py, src/data_quality.py, src/generate_report.py, tests/test_pipeline.py, .github/workflows/tests.yml, requirements.txt, .gitignore, first 30 lines of reports/quality_report.txt, the load and clean section of streamlit_app.py, and a grep of the notebook for savefig. I did not read the rest of streamlit_app.py or the notebook.

## Tests
Setup: pandas 3.0.5 was already installed, Python 3.13. mysql-connector-python 9.6.0 was not, so the original suite failed to import (that is also what a fresh clone does without it). I installed it with pip.

Before (original suite, after installing the connector):
```

----------------------------------------------------------------------
Ran 3 tests in 0.060s

OK
```

After (final run, 12 tests):
```
----------------------------------------------------------------------
Ran 12 tests in 0.057s

OK
```

Offline example run for real on the sample CSV: both commands in the README printed their success line, and git status showed reports/ unchanged.
`python src/load_data.py` with no dataset now ends in: FileNotFoundError: Dataset not found at .../data/dataset.csv. Download the CSV and save it as data/dataset.csv.

## What I could not check
- Anything against the real Kaggle dataset (not in the sandbox). The loader was only tested with a mocked MySQL connection, never a real server, so the suggested table DDL is untested.
- Streamlit app and notebook (not run).
- Python 3.10 (badge claim). Only 3.13 locally and 3.11 in CI config. I did not see a CI run.
- The live dashboard link.

## Unverified claims still in the README
- The Key Results table (revenue, transaction count, country count, seasonal peak). They depend on which cleaning stage produced them. Pipeline and dashboard clean differently, and the generate_report change above also moves them. I flagged this in Limitations rather than editing the figures.
- "Loads instantly" for the dashboard.
- Dataset described as "~500K transactions".

## CI versus claims
CI runs the unit tests on Python 3.11 with only pandas and mysql-connector-python. It does not install requirements.txt, so it cannot catch a broken requirements file, and does not touch streamlit or matplotlib. The README test description now matches that. CI does not check data quality; the "data quality checks" are scripts that need the real CSV.

## Missing before this is portfolio-ready
- Run the pipeline on the real data and regenerate reports/ after the price filter, then reconcile the Key Results table with one agreed cleaning definition (laptop).
- One shared cleaning function used by pipeline and dashboard. Today they disagree on CustomerID, price, and date parsing (dayfirst only in the dashboard).
- Chart generation as a script, or say plainly it is notebook-only (done in README, not fixed).
- Schema file and an idempotent load (truncate or upsert). Reloading currently duplicates rows. Config via environment variables, not hardcoded root with no password.
- Duplicate rows are counted in the quality report but still count in revenue. Decide and document.
- requirements.txt contains Jupyter and editor packages the pipeline does not need, and streamlit is unpinned. Trim it, or I would split dev and runtime files (not done, avoids guessing intent).
- Tests for streamlit_app.py cleaning, and a CI step that installs requirements.txt.
- No dedicated check for cancellations or country distribution in data_quality.py despite earlier README wording (wording fixed, check not added).
- Logging instead of print.

## Needs the laptop
Real data run, regenerating reports/ and outputs/, a real MySQL test of load_data.py, running the Streamlit app, confirming the dashboard link, and deciding whether to keep the price filter in generate_report (Karan's call before any merge, not before 7 Jan).

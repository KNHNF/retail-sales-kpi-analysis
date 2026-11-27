"""Parse reports/sales_kpi_report.txt into pandas Series.

Used by the consistency tests and by make_charts.py, so charts and checks
are built from the reported figures and never recompute them.
"""
import re
from pathlib import Path

import pandas as pd

REPORT = Path(__file__).resolve().parents[1] / "reports" / "sales_kpi_report.txt"


def _read(path=REPORT):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def _section(text, header, index_name):
    """Return a Series for the block that follows `header`."""
    block = text.split(header, 1)[1]
    lines = block.splitlines()
    out = {}
    started = False
    for line in lines:
        if line.startswith("Name:") or line.startswith("Freq:"):
            if started:
                break
            continue
        if line.strip() == index_name:
            started = True
            continue
        if not started or not line.strip():
            continue
        match = re.match(r"^(.*?)\s+(-?\d[\d.]*)$", line.rstrip())
        if match:
            out[match.group(1).strip()] = float(match.group(2))
        elif out:
            break
    return pd.Series(out, dtype=float)


def parse_report(path=REPORT):
    text = _read(path)
    total = float(re.search(r"Total Revenue:\s*\D*([\d,]+\.\d+)", text).group(1).replace(",", ""))
    return {
        "total": total,
        "products": _section(text, "Top 10 Products by Revenue:", "Description"),
        "countries": _section(text, "Revenue by Country:", "Country"),
        "monthly": _section(text, "Monthly Revenue Trend:", "YearMonth"),
    }

import pandas as pd


def parse_dates(values):
    # dayfirst=True swaps day and month in ISO strings, so ISO is tried on its own first.
    parsed = pd.to_datetime(values, format='ISO8601', errors='coerce')
    rest = parsed.isna()
    if rest.any():
        parsed[rest] = pd.to_datetime(values[rest], dayfirst=True, errors='coerce')
    return parsed


def clean(raw):
    """Return (raw rows with a Month column, cleaned rows)."""
    raw.columns = raw.columns.str.strip()
    raw['InvoiceDate'] = parse_dates(raw['InvoiceDate'])
    raw['Month'] = raw['InvoiceDate'].dt.to_period('M').astype(str)
    df = raw.dropna(subset=['CustomerID', 'InvoiceDate'])
    df = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0)]
    df = df[~df['InvoiceNo'].astype(str).str.startswith('C')].copy()
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    return raw, df

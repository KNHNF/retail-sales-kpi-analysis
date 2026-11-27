"""Build a consistent chart set from the reported KPI figures.

Reads reports/sales_kpi_report.txt only. No dataset or MySQL needed.
Writes PNGs to outputs/charts/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from report_parser import parse_report

OUT = Path(__file__).resolve().parents[1] / "outputs" / "charts"
PRIMARY = "#3b5b92"
ACCENT = "#c0504d"
GREY = "#8a8a8a"
NON_MERCH = {"DOTCOM POSTAGE", "POSTAGE", "Manual"}
SOURCE = "Source: reports/sales_kpi_report.txt (Online Retail 2010-2011)"


def _fmt_gbp(x, _):
    if abs(x) >= 1e6:
        return f"£{x / 1e6:.1f}M"
    return f"£{x / 1e3:.0f}K"


def _finish(ax, fig, title, name, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.text(0.01, 0.01, SOURCE, fontsize=8, color=GREY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)


def monthly(rep):
    m = rep["monthly"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(m.index, m.values, color=PRIMARY, marker="o")
    ax.annotate("Dec 2011 may be a partial month (Draft, check)",
                (m.index[-1], m.values[-1]), textcoords="offset points",
                xytext=(-200, -25), fontsize=8, color=GREY)
    ax.yaxis.set_major_formatter(FuncFormatter(_fmt_gbp))
    ax.set_xticks(range(len(m)))
    ax.set_xticklabels(m.index, rotation=45, ha="right")
    _finish(ax=ax, fig=fig, title="Monthly revenue", name="monthly_revenue.png",
            xlabel="Invoice month", ylabel="Revenue (GBP)")


def barh(series, title, name, ylabel, highlight=None):
    s = series.sort_values()
    colours = [ACCENT if (highlight and i in highlight) else PRIMARY for i in s.index]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(s.index, s.values, color=colours)
    ax.xaxis.set_major_formatter(FuncFormatter(_fmt_gbp))
    _finish(ax=ax, fig=fig, title=title, name=name, xlabel="Revenue (GBP)", ylabel=ylabel)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rep = parse_report()
    monthly(rep)
    barh(rep["products"], "Top 10 lines by revenue (red = not merchandise)",
         "top_10_products.png", "Description", highlight=NON_MERCH)
    barh(rep["countries"].head(10), "Top 10 countries by revenue",
         "top_10_countries.png", "Country")
    barh(rep["countries"].drop("United Kingdom").head(10),
         "Top 10 countries by revenue, excluding United Kingdom",
         "top_10_countries_ex_uk.png", "Country")


if __name__ == "__main__":
    main()

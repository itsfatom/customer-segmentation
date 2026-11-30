# Assigned owner: Student 3 - Fatimah Alharbi.
# Starter revision: TODO blocks are incomplete; retained code is reference scaffolding or AI-assisted as marked.

"""Explore + Visualize steps of the workflow.

Every plotting function returns a ``matplotlib.figure.Figure`` so the same chart
can be shown in Streamlit (``st.pyplot(fig)``) and saved as a PNG for the report.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # non-interactive backend: works on servers and in tests
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from src.features import RFM_COLUMNS  # noqa: E402
from src.utils import get_logger, resolve_path  # noqa: E402

logger = get_logger(__name__)

sns.set_theme(style="whitegrid")
PRIMARY = "#2a6f97"
# AI-assisted reference code (see original project disclosure).
# Student 3: Fatimah Alharbi - review, test and explain: Custom currency axis formatter
_POUNDS = FuncFormatter(lambda x, _: f"£{x / 1e3:,.0f}k" if abs(x) >= 1e3 else f"£{x:,.0f}")


# --------------------------------------------------------------------------- #
# KPIs
# --------------------------------------------------------------------------- #
def summary_statistics(df: pd.DataFrame) -> dict[str, Any]:
    """Return headline KPIs of the cleaned transactions.

    Args:
        df: Cleaned transactions (with ``TotalPrice``).

    Returns:
        Dict with customers, invoices, products, countries, revenue and date range.
    """
    # TODO (Student 3: Fatimah Alharbi): Implement summary_statistics using the documented interface.
    revenue = float(df["TotalPrice"].sum())
    n_invoices = int(df["Invoice"].nunique())
    stats = {
        "n_transactions": int(len(df)),
        "n_customers": int(df["CustomerID"].nunique()),
        "n_invoices": n_invoices,
        "n_products": int(df["StockCode"].nunique()),
        "n_countries": int(df["Country"].nunique()) if "Country" in df else 0,
        "total_revenue": round(revenue, 2),
        "avg_order_value": round(revenue / n_invoices, 2) if n_invoices else 0.0,
        "date_min": str(df["InvoiceDate"].min().date()),
        "date_max": str(df["InvoiceDate"].max().date()),
    }
    logger.info("KPIs: %s", stats)
    return stats


def country_revenue_share(df: pd.DataFrame, home_country: str = "United Kingdom") -> dict[str, float]:
    """Share of revenue from the home country vs. the rest of the world (in %)."""
    # TODO (Student 3: Fatimah Alharbi): Implement country_revenue_share using the documented interface.
    total = df["TotalPrice"].sum()
    home = df.loc[df["Country"] == home_country, "TotalPrice"].sum()
    home_pct = float(home / total * 100) if total else 0.0
    return {home_country: round(home_pct, 2), "Other countries": round(100 - home_pct, 2)}

# --------------------------------------------------------------------------- #
# Transaction-level charts
# --------------------------------------------------------------------------- #
def plot_monthly_revenue(df: pd.DataFrame) -> Figure:
    """Line chart of revenue per calendar month."""
    # TODO (Student 3: Fatimah Alharbi): Aggregate monthly revenue and create the line plot (fig, ax).
    monthly = df.set_index("InvoiceDate")["TotalPrice"].resample("MS").sum()
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(monthly.index, monthly.values, marker="o", color=PRIMARY)
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Currency axis formatting
    ax.yaxis.set_major_formatter(_POUNDS)
    # TODO (Student 3: Fatimah Alharbi): Set labels, format dates, finish and return the figure.
    ax.set(title="Monthly revenue", xlabel="Month", ylabel="Revenue")
    fig.autofmt_xdate()
    fig.tight_layout()
    return fig

def plot_top_countries(df: pd.DataFrame, n: int = 10) -> Figure:
    """Horizontal bar chart of the top-``n`` countries by revenue (UK share in title)."""
    # TODO (Student 3: Fatimah Alharbi): Calculate top-country revenue and UK share; create horizontal bars.
    by_country = df.groupby("Country")["TotalPrice"].sum().nlargest(n).sort_values()
    share = country_revenue_share(df)
    uk_pct = share.get("United Kingdom", 0.0)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(by_country.index, by_country.values, color=PRIMARY)
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Currency axis formatting
    ax.xaxis.set_major_formatter(_POUNDS)
    # TODO (Student 3: Fatimah Alharbi): Add labels, title and return figure.
    ax.set(title=f"Top {n} countries by revenue (UK = {uk_pct:.1f}% of revenue)",
            xlabel="Revenue", ylabel="")
    fig.tight_layout()
    return fig

def plot_top_products(df: pd.DataFrame, n: int = 10) -> Figure:
    """Two bar charts: top-``n`` products by quantity sold and by revenue."""
    # TODO (Student 3: Fatimah Alharbi): Aggregate top products and create both bar charts (fig, axes).
    grouped = df.groupby("Description").agg(Quantity=("Quantity", "sum"),
                                            Revenue=("TotalPrice", "sum"))
    by_qty = grouped["Quantity"].nlargest(n).sort_values()
    by_rev = grouped["Revenue"].nlargest(n).sort_values()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].barh(_shorten(by_qty.index), by_qty.values, color=PRIMARY)
    axes[0].set(title=f"Top {n} products by quantity", xlabel="Units sold")
    axes[1].barh(_shorten(by_rev.index), by_rev.values, color="#e07a5f")
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Currency axis formatting
    axes[1].xaxis.set_major_formatter(_POUNDS)
    # TODO (Student 3: Fatimah Alharbi): Finish layout and return figure.
    axes[1].set(title=f"Top {n} products by revenue", xlabel="Revenue")
    fig.tight_layout()
    return fig

def plot_order_value_distribution(df: pd.DataFrame) -> Figure:
    """Histogram of invoice (order) values on a log scale."""
    # TODO (Student 3: Fatimah Alharbi): Aggregate positive order values and create fig, ax.
    order_values = df.groupby("Invoice")["TotalPrice"].sum()
    order_values = order_values[order_values > 0]
    fig, ax = plt.subplots(figsize=(8, 4))
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Logarithmic bins and axis
    bins = np.logspace(np.log10(order_values.min()), np.log10(order_values.max()), 50)
    ax.hist(order_values, bins=bins, color=PRIMARY, edgecolor="white")
    ax.set_xscale("log")
    # TODO (Student 3: Fatimah Alharbi): Add median line, labels, legend and return figure.
    ax.axvline(order_values.median(), color="#e07a5f", linestyle="--",
                label=f"Median £{order_values.median():,.0f}")
    ax.set(title="Distribution of order value (log scale)", xlabel="Order value (£)",
            ylabel="Number of orders")
    ax.legend()
    fig.tight_layout()
    return fig
    

def plot_orders_by_time(df: pd.DataFrame) -> Figure:
    """Number of orders by day of week and by hour of day."""
    # TODO (Student 3: Fatimah Alharbi): Implement plot_orders_by_time using the documented interface.
    orders = df.drop_duplicates("Invoice")[["Invoice", "InvoiceDate"]]
    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    by_day = orders["InvoiceDate"].dt.day_name().value_counts().reindex(day_order, fill_value=0)
    by_hour = orders["InvoiceDate"].dt.hour.value_counts().sort_index()

    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    axes[0].bar([d[:3] for d in by_day.index], by_day.values, color=PRIMARY)
    axes[0].set(title="Orders by day of week", ylabel="Orders")
    axes[1].bar(by_hour.index, by_hour.values, color=PRIMARY)
    axes[1].set(title="Orders by hour of day", xlabel="Hour", ylabel="Orders")
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
# Customer (RFM) charts
# --------------------------------------------------------------------------- #
def plot_rfm_distributions(rfm: pd.DataFrame) -> Figure:
    """Histograms of R, F, M before (top row) and after ``log1p`` (bottom row)."""
    # TODO (Student 3: Fatimah Alharbi): Create grid of axes, iterate RFM columns, plot raw distributions.
    fig, axes = plt.subplots(2, 3, figsize=(14, 7))
    for i, col in enumerate(RFM_COLUMNS):
        # TODO (Student 3: Fatimah Alharbi): Prepare raw numeric values and draw raw histogram.
        raw = rfm[col].astype(float)
        sns.histplot(raw, bins=40, ax=axes[0, i], color=PRIMARY)
        axes[0, i].set(title=f"{col} (raw), skew = {raw.skew():.2f}", xlabel=col)
        # AI-assisted reference code (see original project disclosure).
        # Student 3: Fatimah Alharbi - review, test and explain: Log1p transformation
        logged = np.log1p(raw)
        # TODO (Student 3: Fatimah Alharbi): Draw transformed distribution and label it.
        sns.histplot(logged, bins=40, ax=axes[1, i], color="#e07a5f")
        axes[1, i].set(title=f"log1p({col}), skew = {logged.skew():.2f}", xlabel=f"log1p({col})")
    fig.suptitle("RFM distributions before and after log transform")
    fig.tight_layout()
    return fig

def plot_rfm_correlation(rfm: pd.DataFrame) -> Figure:
    """Heatmap of Spearman correlations between R, F and M (rank-based, robust to skew)."""
    # TODO (Student 3: Fatimah Alharbi): Implement plot_rfm_correlation using the documented interface.
    corr = rfm[RFM_COLUMNS].corr(method="spearman")
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set_title("RFM correlation (Spearman)")
    fig.tight_layout()
    return fig

# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _shorten(labels: pd.Index, width: int = 32) -> list[str]:
    """Truncate long product names so bar labels stay readable."""
    # TODO (Student 3: Fatimah Alharbi): Implement _shorten using the documented interface.
    return [s if len(s) <= width else s[: width - 1] + "…" for s in map(str, labels)]

def build_eda_figures(df: pd.DataFrame, rfm: pd.DataFrame) -> dict[str, Figure]:
    """Create all EDA figures, keyed by a file-friendly name."""
    # TODO (Student 3: Fatimah Alharbi): Implement build_eda_figures using the documented interface.
    return {
        "monthly_revenue": plot_monthly_revenue(df),
        "top_countries": plot_top_countries(df),
        "top_products": plot_top_products(df),
        "order_value_distribution": plot_order_value_distribution(df),
        "orders_by_time": plot_orders_by_time(df),
        "rfm_distributions": plot_rfm_distributions(rfm),
        "rfm_correlation": plot_rfm_correlation(rfm),
    }

def save_figure(fig: Figure, name: str, figures_dir: str | Path) -> Path:
    """Save a figure as ``<figures_dir>/<name>.png`` and return the path.

    Raises:
        OSError: If the file cannot be written.
    """
    # TODO (Student 3: Fatimah Alharbi): Implement save_figure using the documented interface.
    out_dir = resolve_path(figures_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.savefig(path, dpi=120, bbox_inches="tight")
    logger.debug("Saved figure %s", path)
    return path
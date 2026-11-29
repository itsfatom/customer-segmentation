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
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def country_revenue_share(df: pd.DataFrame, home_country: str = "United Kingdom") -> dict[str, float]:
    """Share of revenue from the home country vs. the rest of the world (in %)."""
    # TODO (Student 3: Fatimah Alharbi): Implement country_revenue_share using the documented interface.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


# --------------------------------------------------------------------------- #
# Transaction-level charts
# --------------------------------------------------------------------------- #
def plot_monthly_revenue(df: pd.DataFrame) -> Figure:
    """Line chart of revenue per calendar month."""
    # TODO (Student 3: Fatimah Alharbi): Aggregate monthly revenue and create the line plot (fig, ax).
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Currency axis formatting
    ax.yaxis.set_major_formatter(_POUNDS)
    # TODO (Student 3: Fatimah Alharbi): Set labels, format dates, finish and return the figure.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def plot_top_countries(df: pd.DataFrame, n: int = 10) -> Figure:
    """Horizontal bar chart of the top-``n`` countries by revenue (UK share in title)."""
    # TODO (Student 3: Fatimah Alharbi): Calculate top-country revenue and UK share; create horizontal bars.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Currency axis formatting
    ax.xaxis.set_major_formatter(_POUNDS)
    # TODO (Student 3: Fatimah Alharbi): Add labels, title and return figure.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def plot_top_products(df: pd.DataFrame, n: int = 10) -> Figure:
    """Two bar charts: top-``n`` products by quantity sold and by revenue."""
    # TODO (Student 3: Fatimah Alharbi): Aggregate top products and create both bar charts (fig, axes).
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Currency axis formatting
    axes[1].xaxis.set_major_formatter(_POUNDS)
    # TODO (Student 3: Fatimah Alharbi): Finish layout and return figure.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def plot_order_value_distribution(df: pd.DataFrame) -> Figure:
    """Histogram of invoice (order) values on a log scale."""
    # TODO (Student 3: Fatimah Alharbi): Aggregate positive order values and create fig, ax.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")
    # AI-assisted reference code (see original project disclosure).
    # Student 3: Fatimah Alharbi - review, test and explain: Logarithmic bins and axis
    bins = np.logspace(np.log10(order_values.min()), np.log10(order_values.max()), 50)
    ax.hist(order_values, bins=bins, color=PRIMARY, edgecolor="white")
    ax.set_xscale("log")
    # TODO (Student 3: Fatimah Alharbi): Add median line, labels, legend and return figure.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def plot_orders_by_time(df: pd.DataFrame) -> Figure:
    """Number of orders by day of week and by hour of day."""
    # TODO (Student 3: Fatimah Alharbi): Implement plot_orders_by_time using the documented interface.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


# --------------------------------------------------------------------------- #
# Customer (RFM) charts
# --------------------------------------------------------------------------- #
def plot_rfm_distributions(rfm: pd.DataFrame) -> Figure:
    """Histograms of R, F, M before (top row) and after ``log1p`` (bottom row)."""
    # TODO (Student 3: Fatimah Alharbi): Create grid of axes, iterate RFM columns, plot raw distributions.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")
    for i, col in enumerate(RFM_COLUMNS):
        # TODO (Student 3: Fatimah Alharbi): Prepare raw numeric values and draw raw histogram.
        raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")
        # AI-assisted reference code (see original project disclosure).
        # Student 3: Fatimah Alharbi - review, test and explain: Log1p transformation
        logged = np.log1p(raw)
        # TODO (Student 3: Fatimah Alharbi): Draw transformed distribution and label it.
        raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")
    # TODO (Student 3: Fatimah Alharbi): Finish layout and return figure.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def plot_rfm_correlation(rfm: pd.DataFrame) -> Figure:
    """Heatmap of Spearman correlations between R, F and M (rank-based, robust to skew)."""
    # TODO (Student 3: Fatimah Alharbi): Implement plot_rfm_correlation using the documented interface.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _shorten(labels: pd.Index, width: int = 32) -> list[str]:
    """Truncate long product names so bar labels stay readable."""
    # TODO (Student 3: Fatimah Alharbi): Implement _shorten using the documented interface.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def build_eda_figures(df: pd.DataFrame, rfm: pd.DataFrame) -> dict[str, Figure]:
    """Create all EDA figures, keyed by a file-friendly name."""
    # TODO (Student 3: Fatimah Alharbi): Implement build_eda_figures using the documented interface.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")


def save_figure(fig: Figure, name: str, figures_dir: str | Path) -> Path:
    """Save a figure as ``<figures_dir>/<name>.png`` and return the path.

    Raises:
        OSError: If the file cannot be written.
    """
    # TODO (Student 3: Fatimah Alharbi): Implement save_figure using the documented interface.
    raise NotImplementedError("Student 3: Fatimah Alharbi - implement this section")

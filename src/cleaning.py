# Shared: Student 2 (cleaning), Student 4 (AI-assisted outlier capping review).
# Starter revision: TODO blocks are incomplete; retained code is reference scaffolding or AI-assisted as marked.

"""Clean step of the workflow.

Each cleaning rule is a small function that takes a DataFrame and returns a new
one. ``clean_data`` runs them in a fixed order and records how many rows every
step removed (the "cleaning log" shown in the app and used in the report).
"""

from __future__ import annotations

import re
from typing import Any, Callable

import numpy as np
import pandas as pd

from src.utils import DataValidationError, get_logger

logger = get_logger(__name__)


# --------------------------------------------------------------------------- #
# Individual cleaning steps
# --------------------------------------------------------------------------- #
def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicate rows (the same line recorded twice)."""
    return df.drop_duplicates().reset_index(drop=True)


def drop_missing_customer_id(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows without Customer ID and store the ID as an integer string.

    Segmentation is per customer, so anonymous transactions cannot be used.
    IDs are read as floats (e.g. ``13085.0``); converting to ``"13085"`` gives
    a clean, stable key.
    """
    ids = pd.to_numeric(df["CustomerID"], errors="coerce")
    out = df.loc[ids.notna()].copy()
    out["CustomerID"] = ids[ids.notna()].astype("int64").astype(str).to_numpy()
    return out.reset_index(drop=True)


def remove_cancellations(df: pd.DataFrame, prefix: str = "C") -> pd.DataFrame:
    """Remove cancelled invoices (invoice number starting with ``prefix``).

    Cancellations are negative copies of earlier orders; keeping them would
    distort frequency and spending.
    """
    invoices = df["Invoice"].astype(str).str.strip().str.upper()
    return df.loc[~invoices.str.startswith(prefix.upper())].reset_index(drop=True)


def remove_non_positive(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows where Quantity or Price is zero, negative or not numeric."""
    out = df.copy()
    out["Quantity"] = pd.to_numeric(out["Quantity"], errors="coerce")
    out["Price"] = pd.to_numeric(out["Price"], errors="coerce")
    mask = (out["Quantity"] > 0) & (out["Price"] > 0)
    return out.loc[mask].reset_index(drop=True)


def remove_non_product_codes(
    df: pd.DataFrame, codes: list[str], patterns: list[str] | None = None
) -> pd.DataFrame:
    """Remove postage, fees, adjustments and other non-product stock codes.

    Args:
        df: Transactions.
        codes: Exact stock codes to drop (case-insensitive).
        patterns: Optional regex patterns (e.g. ``"^GIFT_"``) to drop.

    Returns:
        Transactions for real products only.
    """
    stock = df["StockCode"].astype(str).str.strip().str.upper()
    mask = stock.isin({c.strip().upper() for c in codes})
    # AI-assisted reference code (see original project disclosure).
    # Student 2: Baraa Derbaa - review, test and explain: Regex matching of stock codes
    for pattern in patterns or []:
        mask |= stock.str.contains(pattern, flags=re.IGNORECASE, regex=True, na=False)
    return df.loc[~mask].reset_index(drop=True)


def clean_description(df: pd.DataFrame) -> pd.DataFrame:
    """Strip surrounding spaces, collapse inner whitespace and upper-case Description."""
    if "Description" not in df.columns:
        return df
    out = df.copy()
    text = out["Description"].fillna("UNKNOWN").astype(str)
    # AI-assisted reference code (see original project disclosure).
    # Student 2: Baraa Derbaa - review, test and explain: Regex whitespace normalization
    out["Description"] = text.str.strip().str.replace(r"\s+", " ", regex=True).str.upper()
    return out


def parse_invoice_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert InvoiceDate to datetime and drop rows whose date cannot be read."""
    out = df.copy()
    out["InvoiceDate"] = pd.to_datetime(out["InvoiceDate"], errors="coerce", format="mixed")
    return out.loc[out["InvoiceDate"].notna()].reset_index(drop=True)


def add_total_price(df: pd.DataFrame) -> pd.DataFrame:
    """Add ``TotalPrice = Quantity x Price`` (line revenue). Removes no rows."""
    out = df.copy()
    out["TotalPrice"] = out["Quantity"] * out["Price"]
    return out


# --------------------------------------------------------------------------- #
# Outliers (customer level)
# --------------------------------------------------------------------------- #
# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: compute_outlier_caps
def compute_outlier_caps(
    rfm: pd.DataFrame,
    columns: list[str],
    strategy: str = "iqr_cap",
    iqr_factor: float = 3.0,
    percentile: float = 0.99,
) -> dict[str, float]:
    """Compute the upper cap for each RFM column.

    Why cap at the customer level and not drop transactions? Large wholesale
    orders are real business, so we keep every customer. But a handful of
    extreme customers would otherwise pull K-Means centroids towards them.
    Capping (winsorizing) keeps them in the analysis with a bounded influence.
    A factor of 3 x IQR (instead of the usual 1.5) only touches extreme values.

    Args:
        rfm: Customer table with RFM columns.
        columns: Columns to cap (Recency is bounded by the date range, so not capped).
        strategy: ``"iqr_cap"``, ``"percentile_cap"`` or ``"none"``.
        iqr_factor: Multiplier for the IQR rule (cap = Q3 + factor * IQR).
        percentile: Quantile used by ``"percentile_cap"``.

    Returns:
        ``{column: cap_value}`` (empty for ``"none"``).

    Raises:
        ValueError: If the strategy is unknown.
    """
    if strategy == "none":
        return {}
    caps: dict[str, float] = {}
    for col in columns:
        values = rfm[col].astype(float)
        if strategy == "iqr_cap":
            q1, q3 = values.quantile([0.25, 0.75])
            caps[col] = float(q3 + iqr_factor * (q3 - q1))
        elif strategy == "percentile_cap":
            caps[col] = float(values.quantile(percentile))
        else:
            raise ValueError(f"Unknown outlier strategy: '{strategy}'")
    return caps


# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: apply_outlier_caps
def apply_outlier_caps(rfm: pd.DataFrame, caps: dict[str, float]) -> pd.DataFrame:
    """Clip RFM columns at the given caps and return a new DataFrame."""
    out = rfm.copy()
    for col, cap in caps.items():
        n_capped = int((out[col] > cap).sum())
        out[col] = np.minimum(out[col].astype(float), cap)
        logger.info("Outliers: capped %d customers on %s at %.2f", n_capped, col, cap)
    return out


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #
def _build_steps(config: dict[str, Any]) -> list[tuple[str, Callable[[pd.DataFrame], pd.DataFrame]]]:
    """Return the ordered list of (step name, function) pairs."""
    clean_cfg = config["cleaning"]
    prefix = config["data"].get("cancellation_prefix", "C")
    return [
        ("1. Drop exact duplicates", drop_duplicates),
        ("2. Drop missing Customer ID", drop_missing_customer_id),
        ("3. Remove cancellations", lambda d: remove_cancellations(d, prefix)),
        ("4. Remove Quantity/Price <= 0", remove_non_positive),
        (
            "5. Remove non-product stock codes",
            lambda d: remove_non_product_codes(
                d, clean_cfg["non_product_codes"], clean_cfg.get("non_product_patterns")
            ),
        ),
        ("6. Clean Description text", clean_description),
        ("7. Parse InvoiceDate", parse_invoice_dates),
        ("8. Add TotalPrice", add_total_price),
    ]


def clean_data(df: pd.DataFrame, config: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run every cleaning step in order and log the rows removed by each.

    Step 9 (outliers) is applied later, on the customer RFM table, because the
    chosen strategy caps customer-level values instead of deleting
    transactions. It is listed in the log so the full process is visible.

    Args:
        df: Standardized, validated transactions.
        config: Project configuration.

    Returns:
        Tuple ``(clean_df, cleaning_log)`` where ``cleaning_log`` has the columns
        ``step, rows_before, rows_after, rows_removed, pct_removed``.

    Raises:
        DataValidationError: If no rows remain after cleaning.
    """
    log_rows: list[dict[str, Any]] = []
    current = df
    for name, step in _build_steps(config):
        before = len(current)
        current = step(current)
        after = len(current)
        log_rows.append({"step": name, "rows_before": before, "rows_after": after,
                         "rows_removed": before - after})
        logger.info("%-36s removed %8d rows (%d left)", name, before - after, after)

    strategy = config["cleaning"].get("outliers", {}).get("strategy", "none")
    log_rows.append({"step": f"9. Outliers ({strategy}, customer level)",
                     "rows_before": len(current), "rows_after": len(current),
                     "rows_removed": 0})

    if current.empty:
        raise DataValidationError(
            "No valid transactions remain after cleaning (check Customer IDs, "
            "quantities, prices and dates)."
        )

    cleaning_log = pd.DataFrame(log_rows)
    total = len(df)
    cleaning_log["pct_removed"] = (cleaning_log["rows_removed"] / max(total, 1) * 100).round(2)
    logger.info("Cleaning done: %d -> %d rows", total, len(current))
    return current, cleaning_log

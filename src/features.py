# Assigned owner: Student 4 - Sarah Alshmrani.
# Starter revision: TODO blocks are incomplete; retained code is reference scaffolding or AI-assisted as marked.

"""Transform step: RFM feature engineering and scaling.

RFM summarises each customer with three numbers:
* Recency   - days since the last purchase (lower = more recent = better)
* Frequency - number of distinct invoices (orders)
* Monetary  - total amount spent
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from src.utils import InsufficientDataError, get_logger

logger = get_logger(__name__)

RFM_COLUMNS: list[str] = ["Recency", "Frequency", "Monetary"]


def compute_rfm(df: pd.DataFrame, snapshot_date: pd.Timestamp | None = None) -> pd.DataFrame:
    """Compute one row of Recency, Frequency and Monetary per customer.

    Args:
        df: Cleaned transactions with ``CustomerID``, ``Invoice``, ``InvoiceDate``
            and ``TotalPrice``.
        snapshot_date: Reference date for Recency. Defaults to the last invoice
            date + 1 day, so the most recent customer has Recency = 1 (never 0)
            and the value means "days ago, counting today".

    Returns:
        DataFrame indexed by ``CustomerID`` with columns Recency, Frequency, Monetary.

    Raises:
        InsufficientDataError: If ``df`` is empty.
    """
    # TODO (Student 4: Sarah Alshmrani): Implement compute_rfm using the documented interface.
    raise NotImplementedError("Student 4: Sarah Alshmrani - implement this section")


def check_enough_customers(rfm: pd.DataFrame, min_customers: int, k: int | None = None) -> None:
    """Make sure clustering is meaningful for this many customers.

    Args:
        rfm: Customer RFM table.
        min_customers: Minimum number of customers required.
        k: Number of clusters requested; there must be more customers than k.

    Raises:
        InsufficientDataError: If there are too few customers.
    """
    # TODO (Student 4: Sarah Alshmrani): Implement check_enough_customers using the documented interface.
    raise NotImplementedError("Student 4: Sarah Alshmrani - implement this section")


# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: log_transform
def log_transform(rfm: pd.DataFrame) -> pd.DataFrame:
    """Apply ``log1p`` to RFM columns.

    RFM values are strongly right-skewed (a few customers buy a lot). K-Means
    uses Euclidean distance, so without the log the big spenders dominate.
    ``log1p`` (log of 1 + x) also handles zeros safely.
    """
    return np.log1p(rfm[RFM_COLUMNS].astype(float))


def transform_rfm(rfm: pd.DataFrame) -> tuple[np.ndarray, StandardScaler]:
    """Log-transform and standardize RFM for clustering.

    Standardizing (mean 0, std 1) gives the three features equal weight, since
    Monetary is in pounds and Frequency is a count.

    Args:
        rfm: Customer RFM table.

    Returns:
        Tuple ``(X_scaled, scaler)``; the fitted scaler is needed later to
        place new customers into the same feature space.
    """
    # AI-assisted reference code (see original project disclosure).
    # Student 4: Sarah Alshmrani - review, test and explain: Apply log transform
    logged = log_transform(rfm)
    # TODO (Student 4: Sarah Alshmrani): Fit StandardScaler to logged values, log shape and return scaled array and fitted scaler.
    raise NotImplementedError("Student 4: Sarah Alshmrani - implement this section")


def transform_new(rfm: pd.DataFrame, scaler: StandardScaler) -> np.ndarray:
    """Apply the *already fitted* log + scaling to new customers (no refitting)."""
    # TODO (Student 4: Sarah Alshmrani): Implement transform_new using the documented interface.
    raise NotImplementedError("Student 4: Sarah Alshmrani - implement this section")

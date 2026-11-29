# Implemented with AI assistance (Claude Code) in the original project.
# Shared fixtures: all students may use them for their tests.

"""Shared pytest fixtures: small synthetic data so tests run fast without the raw file."""

from __future__ import annotations

import copy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.utils import load_config


@pytest.fixture(scope="session")
def base_config() -> dict:
    """The real project configuration (read-only; copy before modifying)."""
    return load_config()


@pytest.fixture()
def config(base_config: dict, tmp_path: Path) -> dict:
    """Project config whose output/figure/cache paths point to a temporary folder,
    so tests never overwrite real results."""
    cfg = copy.deepcopy(base_config)
    cfg["paths"]["output_dir"] = str(tmp_path / "outputs")
    cfg["paths"]["figures_dir"] = str(tmp_path / "figures")
    cfg["paths"]["cache_file"] = str(tmp_path / "cache.csv")
    return cfg


@pytest.fixture()
def raw_transactions() -> pd.DataFrame:
    """Hand-made raw transactions containing every known data problem.

    Valid rows (5): customers 1, 2 and 3. Problem rows: 1 duplicate, 1 missing
    Customer ID, 1 cancellation, 1 negative quantity, 1 zero price, 1 POST code.
    """
    rows = [
        # Invoice, StockCode, Description, Quantity, InvoiceDate, Price, CustomerID, Country
        ("A1", "85123A", "  white heart  ", 2, "2011-01-01 10:00", 5.0, 1.0, "United Kingdom"),
        ("A2", "22423", "cake stand", 1, "2011-01-10 12:30", 20.0, 1.0, "United Kingdom"),
        ("B1", "85123A", "white heart", 3, "2011-01-20 09:00", 2.0, 2.0, "France"),
        ("B1", "21232", "mug", 1, "2011-01-20 09:00", 4.0, 2.0, "France"),
        ("G1", "22423", "cake stand", 10, "2011-01-05 15:00", 1.0, 3.0, "Germany"),
        # --- problem rows ---
        ("G1", "22423", "cake stand", 10, "2011-01-05 15:00", 1.0, 3.0, "Germany"),  # duplicate
        ("D1", "22423", "cake stand", 1, "2011-01-06 11:00", 20.0, None, "United Kingdom"),  # no ID
        ("C9001", "22423", "cake stand", -1, "2011-01-11 11:00", 20.0, 1.0, "United Kingdom"),
        ("E1", "21232", "mug", -5, "2011-01-12 11:00", 4.0, 2.0, "France"),   # negative qty
        ("E2", "21232", "mug", 5, "2011-01-12 11:00", 0.0, 2.0, "France"),    # zero price
        ("F1", "POST", "postage", 1, "2011-01-13 11:00", 18.0, 3.0, "Germany"),  # non-product
    ]
    cols = ["Invoice", "StockCode", "Description", "Quantity", "InvoiceDate",
            "Price", "CustomerID", "Country"]
    return pd.DataFrame(rows, columns=cols)


@pytest.fixture()
def clean_transactions(raw_transactions: pd.DataFrame, config: dict) -> pd.DataFrame:
    """The synthetic transactions after the full cleaning step."""
    from src.cleaning import clean_data

    clean, _ = clean_data(raw_transactions, config)
    return clean


@pytest.fixture()
def synthetic_rfm() -> pd.DataFrame:
    """90 customers in three clearly separated behaviour groups (fixed seed)."""
    rng = np.random.default_rng(42)
    groups = [  # (recency mean, frequency mean, monetary mean)
        (10, 20, 8000),   # recent, frequent, big spenders
        (300, 1, 150),    # long gone, one-off small buyers
        (60, 4, 900),     # in between
    ]
    frames = []
    for i, (r, f, m) in enumerate(groups):
        n = 30
        frames.append(pd.DataFrame({
            "Recency": np.clip(rng.normal(r, r * 0.1, n), 1, None).round().astype(int),
            "Frequency": np.clip(rng.normal(f, max(f * 0.1, 0.3), n), 1, None).round().astype(int),
            "Monetary": np.clip(rng.normal(m, m * 0.1, n), 1, None),
        }, index=[f"{i}-{j}" for j in range(n)]))
    rfm = pd.concat(frames)
    rfm.index.name = "CustomerID"
    return rfm

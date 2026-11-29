# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: Existing acceptance tests; run and extend after implementing TODOs.

"""Tests for RFM feature engineering and scaling."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features import check_enough_customers, compute_rfm, transform_new, transform_rfm
from src.utils import InsufficientDataError


def test_rfm_values_exact(clean_transactions):
    """Expected values computed by hand from the fixture.

    Last invoice date = 2011-01-20 -> snapshot = 2011-01-21.
    Customer 1: invoices A1 (01-01, 2x5=10) + A2 (01-10, 1x20=20) -> R=11, F=2, M=30
    Customer 2: invoice B1 (01-20, 3x2 + 1x4 = 10)                 -> R=1,  F=1, M=10
    Customer 3: invoice G1 (01-05, 10x1 = 10)                      -> R=16, F=1, M=10
    """
    rfm = compute_rfm(clean_transactions)
    expected = pd.DataFrame(
        {"Recency": [11, 1, 16], "Frequency": [2, 1, 1], "Monetary": [30.0, 10.0, 10.0]},
        index=pd.Index(["1", "2", "3"], name="CustomerID"),
    )
    pd.testing.assert_frame_equal(rfm.sort_index(), expected, check_dtype=False)


def test_custom_snapshot_date(clean_transactions):
    rfm = compute_rfm(clean_transactions, snapshot_date=pd.Timestamp("2011-02-01"))
    assert rfm.loc["2", "Recency"] == 12


def test_scaled_features_have_zero_mean_unit_std(synthetic_rfm):
    X, scaler = transform_rfm(synthetic_rfm)
    assert X.shape == (len(synthetic_rfm), 3)
    np.testing.assert_allclose(X.mean(axis=0), 0, atol=1e-9)
    np.testing.assert_allclose(X.std(axis=0), 1, atol=1e-9)
    # The fitted scaler reproduces the same transform for "new" data.
    np.testing.assert_allclose(transform_new(synthetic_rfm, scaler), X)


def test_too_few_customers_raise(synthetic_rfm):
    with pytest.raises(InsufficientDataError):
        check_enough_customers(synthetic_rfm.head(5), min_customers=20)
    with pytest.raises(InsufficientDataError):
        check_enough_customers(synthetic_rfm.head(25), min_customers=20, k=30)
    check_enough_customers(synthetic_rfm, min_customers=20, k=4)  # no error


def test_empty_transactions_raise(clean_transactions):
    with pytest.raises(InsufficientDataError):
        compute_rfm(clean_transactions.iloc[0:0])

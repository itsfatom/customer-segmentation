# AI-assisted reference code (see original project disclosure).
# Student 2: Baraa Derbaa - review, test and explain: Existing acceptance tests; run and extend after implementing TODOs.

"""Tests for the Clean step."""

from __future__ import annotations

import pandas as pd
import pytest

from src.cleaning import (
    apply_outlier_caps,
    clean_data,
    compute_outlier_caps,
    remove_cancellations,
    remove_non_product_codes,
)
from src.utils import DataValidationError


def test_clean_data_keeps_only_valid_rows(clean_transactions):
    assert len(clean_transactions) == 5
    assert set(clean_transactions["Invoice"]) == {"A1", "A2", "B1", "G1"}


def test_problem_rows_removed(clean_transactions):
    assert not clean_transactions["Invoice"].str.startswith("C9").any()   # cancellation
    assert clean_transactions["CustomerID"].notna().all()                # missing ID
    assert (clean_transactions["Quantity"] > 0).all()
    assert (clean_transactions["Price"] > 0).all()
    assert "POST" not in set(clean_transactions["StockCode"])
    assert not clean_transactions.duplicated().any()


def test_customer_id_is_integer_string(clean_transactions):
    assert set(clean_transactions["CustomerID"]) == {"1", "2", "3"}


def test_total_price_is_quantity_times_price(clean_transactions):
    expected = clean_transactions["Quantity"] * clean_transactions["Price"]
    pd.testing.assert_series_equal(clean_transactions["TotalPrice"], expected, check_names=False)
    assert clean_transactions["TotalPrice"].sum() == pytest.approx(10 + 20 + 6 + 4 + 10)


def test_description_cleaned_and_dates_parsed(clean_transactions):
    assert "WHITE HEART" in set(clean_transactions["Description"])
    assert pd.api.types.is_datetime64_any_dtype(clean_transactions["InvoiceDate"])


def test_cleaning_log_counts(raw_transactions, config):
    _, log = clean_data(raw_transactions, config)
    removed = dict(zip(log["step"], log["rows_removed"]))
    assert removed["1. Drop exact duplicates"] == 1
    assert removed["2. Drop missing Customer ID"] == 1
    assert removed["3. Remove cancellations"] == 1
    assert removed["4. Remove Quantity/Price <= 0"] == 2
    assert removed["5. Remove non-product stock codes"] == 1
    assert log["rows_removed"].sum() == len(raw_transactions) - 5


def test_non_product_patterns():
    df = pd.DataFrame({"StockCode": ["gift_0001_20", "TEST001", "85123A", "bank charges"]})
    out = remove_non_product_codes(df, ["BANK CHARGES"], ["^GIFT_", "^TEST"])
    assert list(out["StockCode"]) == ["85123A"]


def test_cancellation_prefix_case_insensitive():
    df = pd.DataFrame({"Invoice": ["c123", "C124", "125"]})
    assert list(remove_cancellations(df)["Invoice"]) == ["125"]


def test_all_invalid_rows_raise(raw_transactions, config):
    only_bad = raw_transactions.assign(CustomerID=None)
    with pytest.raises(DataValidationError):
        clean_data(only_bad, config)


def test_outlier_capping():
    rfm = pd.DataFrame({"Monetary": [10, 20, 30, 40, 10_000]})
    caps = compute_outlier_caps(rfm, ["Monetary"], "iqr_cap", iqr_factor=1.5)
    # Q1=20, Q3=40 -> cap = 40 + 1.5*20 = 70
    assert caps["Monetary"] == pytest.approx(70)
    capped = apply_outlier_caps(rfm, caps)
    assert capped["Monetary"].max() == pytest.approx(70)
    assert len(capped) == len(rfm)  # no customer removed
    assert compute_outlier_caps(rfm, ["Monetary"], "none") == {}
    with pytest.raises(ValueError):
        compute_outlier_caps(rfm, ["Monetary"], "magic")

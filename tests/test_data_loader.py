# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: Existing acceptance tests; run and extend after implementing TODOs.

"""Tests for the Load + Validate step."""

from __future__ import annotations

import pandas as pd
import pytest

from src.data_loader import (
    create_sample,
    load_raw_data,
    load_uploaded_file,
    standardize_columns,
    validate_data,
)
from src.utils import DataValidationError


def _validate(df: pd.DataFrame, config: dict) -> dict:
    return validate_data(df, config["data"]["required_columns"])


def test_missing_required_column_raises(raw_transactions, config):
    with pytest.raises(DataValidationError, match="Price"):
        _validate(raw_transactions.drop(columns=["Price"]), config)


def test_empty_dataframe_raises(raw_transactions, config):
    with pytest.raises(DataValidationError, match="empty"):
        _validate(raw_transactions.iloc[0:0], config)


def test_unparseable_dates_raise(raw_transactions, config):
    bad = raw_transactions.assign(InvoiceDate="not a date")
    with pytest.raises(DataValidationError, match="dates"):
        _validate(bad, config)


def test_v1_column_names_are_mapped(raw_transactions, config):
    v1 = raw_transactions.rename(columns={"Invoice": "InvoiceNo", "Price": "UnitPrice"})
    mapped = standardize_columns(v1, config["data"]["column_mapping"])
    assert {"Invoice", "Price", "CustomerID"} <= set(mapped.columns)
    assert "InvoiceNo" not in mapped.columns


def test_v2_customer_id_with_space_is_mapped(raw_transactions, config):
    v2 = raw_transactions.rename(columns={"CustomerID": "Customer ID"})
    mapped = standardize_columns(v2, config["data"]["column_mapping"])
    assert "CustomerID" in mapped.columns


def test_validation_report_counts(raw_transactions, config):
    report = _validate(raw_transactions, config)
    assert report["n_rows"] == 11
    assert report["n_cancellations"] == 1
    assert report["n_duplicates"] == 1
    assert report["n_missing_customer_id"] == 1
    assert report["n_non_positive_quantity"] == 2   # cancellation + negative row
    assert report["n_non_positive_price"] == 1


def test_csv_roundtrip_and_bad_extension(raw_transactions, tmp_path):
    path = tmp_path / "data.csv"
    raw_transactions.to_csv(path, index=False)
    assert len(load_raw_data(path)) == len(raw_transactions)

    txt = tmp_path / "data.txt"
    txt.write_text("hello")
    with pytest.raises(DataValidationError, match="Unsupported"):
        load_raw_data(txt)


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_raw_data(tmp_path / "nope.csv")


def test_uploaded_file_errors():
    with pytest.raises(DataValidationError, match="empty"):
        load_uploaded_file(b"", "data.csv")
    with pytest.raises(DataValidationError, match="Unsupported"):
        load_uploaded_file(b"abc", "data.pdf")
    with pytest.raises(DataValidationError, match="not a valid Excel"):
        load_uploaded_file(b"not really excel", "data.xlsx")


def test_create_sample_keeps_whole_customers(raw_transactions, tmp_path):
    sample = create_sample(raw_transactions, n_customers=2, seed=42,
                           output_path=tmp_path / "s.csv")
    kept = sample["CustomerID"].dropna().unique()
    assert len(kept) == 2
    for cid in kept:  # every row of a sampled customer is present
        assert (sample["CustomerID"] == cid).sum() == (raw_transactions["CustomerID"] == cid).sum()
    assert (tmp_path / "s.csv").is_file()

# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: Existing acceptance tests; run and extend after implementing TODOs.

"""Tests for K-Means training, evaluation, naming and prediction."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.features import transform_rfm
from src.model import (
    SEGMENT_RECOMMENDATIONS,
    baseline_comparison,
    cluster_profiles,
    evaluate_k_range,
    load_model,
    name_segments,
    predict_customer,
    save_model,
    train_kmeans,
)


@pytest.fixture()
def fitted(synthetic_rfm):
    """Scaled data + a 3-cluster model on the synthetic customers."""
    X, scaler = transform_rfm(synthetic_rfm)
    model, labels = train_kmeans(X, k=3, seed=42)
    rfm = synthetic_rfm.assign(Cluster=labels)
    profiles = cluster_profiles(rfm)
    names = name_segments(profiles)
    rfm["Segment"] = rfm["Cluster"].map(names)
    return X, scaler, model, labels, rfm, profiles, names


def test_number_of_labels_equals_k(fitted):
    _, _, _, labels, *_ = fitted
    assert len(np.unique(labels)) == 3


def test_training_is_reproducible(synthetic_rfm):
    X, _ = transform_rfm(synthetic_rfm)
    _, a = train_kmeans(X, 3, seed=42)
    _, b = train_kmeans(X, 3, seed=42)
    np.testing.assert_array_equal(a, b)


def test_invalid_k_raises(synthetic_rfm):
    X, _ = transform_rfm(synthetic_rfm)
    with pytest.raises(ValueError):
        train_kmeans(X, 1)


def test_evaluate_k_range_metrics_in_valid_ranges(synthetic_rfm):
    X, _ = transform_rfm(synthetic_rfm)
    metrics = evaluate_k_range(X, range(2, 6), seed=42)
    assert list(metrics["k"]) == [2, 3, 4, 5]
    assert metrics["silhouette"].between(-1, 1).all()
    assert (metrics["davies_bouldin"] >= 0).all()
    assert (metrics["calinski_harabasz"] > 0).all()
    assert metrics["inertia"].is_monotonic_decreasing
    # Three clear groups -> k=3 should have the best silhouette.
    assert int(metrics.loc[metrics["silhouette"].idxmax(), "k"]) == 3


def test_every_cluster_gets_a_unique_name(fitted):
    *_, profiles, names = fitted
    assert set(names) == set(profiles.index)
    assert len(set(names.values())) == len(names)


def test_names_match_synthetic_groups(fitted):
    *_, rfm, _, _ = fitted
    # Group "0-*" was designed as recent, frequent, big spenders; "1-*" as lost customers.
    assert (rfm.loc[rfm.index.str.startswith("0-"), "Segment"] == "Champions").all()
    assert (rfm.loc[rfm.index.str.startswith("1-"), "Segment"] == "Hibernating / Lost").all()


def test_naming_works_for_many_clusters(synthetic_rfm):
    X, _ = transform_rfm(synthetic_rfm)
    _, labels = train_kmeans(X, 8, seed=42)
    names = name_segments(cluster_profiles(synthetic_rfm.assign(Cluster=labels)))
    assert len(names) == 8 and len(set(names.values())) == 8


def test_profiles_percentages_sum_to_100(fitted):
    *_, profiles, _ = fitted
    assert profiles["pct_customers"].sum() == pytest.approx(100, abs=0.05)
    assert profiles["pct_revenue"].sum() == pytest.approx(100, abs=0.05)


def test_predict_customer_returns_valid_segment(fitted):
    _, scaler, model, _, _, _, names = fitted
    pred = predict_customer(5, 25, 9000, scaler, model, names)
    assert pred["segment"] in names.values()
    assert pred["segment"] == "Champions"
    assert pred["recommendations"] == SEGMENT_RECOMMENDATIONS["Champions"]


@pytest.mark.parametrize("r, f, m", [(-1, 5, 100), (10, 0, 100), (10, 5, 0),
                                     ("abc", 5, 100), (None, 5, 100), (10, float("nan"), 5)])
def test_predict_customer_rejects_invalid_input(fitted, r, f, m):
    _, scaler, model, _, _, _, names = fitted
    with pytest.raises(ValueError):
        predict_customer(r, f, m, scaler, model, names)


def test_baseline_comparison(fitted):
    X, *_, rfm, _, _ = fitted
    crosstab, metrics = baseline_comparison(rfm, X)
    assert crosstab.loc["Total", "Total"] == len(rfm)
    assert -1 <= metrics["kmeans_silhouette"] <= 1


def test_save_and_load_model(fitted, tmp_path):
    _, scaler, model, *_ , names = fitted
    path = save_model({"model": model, "scaler": scaler, "segment_names": names}, tmp_path / "m.joblib")
    bundle = load_model(path)
    assert bundle["segment_names"] == names
    with pytest.raises(FileNotFoundError):
        load_model(tmp_path / "missing.joblib")

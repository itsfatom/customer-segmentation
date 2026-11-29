# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: Existing acceptance tests; run and extend after implementing TODOs.

"""End-to-end tests of the pipeline."""

from __future__ import annotations

import pandas as pd
import pytest

from src.pipeline import close_figures, run_pipeline
from src.utils import DataValidationError, InsufficientDataError, resolve_path

EXPECTED_FILES = {
    "cleaned_transactions.csv", "customer_segments.csv", "cluster_profiles.csv",
    "k_evaluation.csv", "cleaning_log.csv", "baseline_crosstab.csv",
    "kmeans_model.joblib", "summary.md",
}


def test_end_to_end_on_sample(config, tmp_path):
    sample = resolve_path(config["paths"]["sample_data"])
    if not sample.is_file():
        pytest.skip("Sample file not generated yet (python -m src.data_loader --make-sample)")
    config["model"]["k_max"] = 6  # keep the test fast

    result = run_pipeline(config, data_path=sample, k=4)
    close_figures(result)

    out_dir = tmp_path / "outputs"
    assert EXPECTED_FILES <= {p.name for p in out_dir.iterdir()}
    assert (tmp_path / "figures" / "clusters_pca.png").is_file()

    segments = pd.read_csv(out_dir / "customer_segments.csv")
    assert {"CustomerID", "Recency", "Frequency", "Monetary", "Cluster", "Segment"} <= set(segments)
    assert segments["Cluster"].nunique() == 4
    assert segments["Segment"].notna().all()
    assert -1 <= result.chosen_metrics["silhouette"] <= 1
    assert "Run Summary" in (out_dir / "summary.md").read_text(encoding="utf-8")


def test_pipeline_rejects_missing_columns(config, raw_transactions):
    with pytest.raises(DataValidationError):
        run_pipeline(config, df=raw_transactions.drop(columns=["CustomerID"]), export=False,
                     save_figures=False)


def test_pipeline_rejects_too_few_customers(config, raw_transactions):
    # Only 3 valid customers in the fixture -> clustering must be refused.
    with pytest.raises(InsufficientDataError):
        run_pipeline(config, df=raw_transactions, k=2, export=False, save_figures=False)

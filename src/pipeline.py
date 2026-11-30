# Shared: Student 1 (integration), Student 4 (preprocessing), Student 5 (summary/export).
# Starter revision: TODO blocks are incomplete; retained code is reference scaffolding or AI-assisted as marked.

"""End-to-end orchestrator: Load -> Validate -> Clean -> Explore -> Visualize
-> Transform -> Model -> Export -> Summary.

This module only *chains* functions from the other modules; it contains no
analysis logic of its own. It is used by the CLI and by the Streamlit app.

Usage::

    python -m src.pipeline --data data/sample/online_retail_sample.csv --k 4
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from src import cleaning, data_loader, eda, features, model
from src.utils import get_logger, load_config, resolve_path

logger = get_logger(__name__)


# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: PipelineResult
@dataclass
class PipelineResult:
    """Everything produced by one pipeline run (used by the app and the CLI)."""

    validation_report: dict[str, Any]
    raw_preview: pd.DataFrame
    clean_df: pd.DataFrame
    cleaning_log: pd.DataFrame
    kpis: dict[str, Any]
    rfm: pd.DataFrame                    # one row per customer + Cluster + Segment
    outlier_caps: dict[str, float]
    X: np.ndarray
    scaler: StandardScaler
    kmeans: KMeans
    k: int
    k_metrics: pd.DataFrame
    suggested_k: int
    chosen_metrics: dict[str, float]
    stability_ari: float
    profiles: pd.DataFrame
    segment_names: dict[int, str]
    baseline_crosstab: pd.DataFrame
    baseline_metrics: dict[str, float]
    summary_md: str
    figures: dict[str, Figure] = field(default_factory=dict)
    exported_files: list[Path] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# Steps
# --------------------------------------------------------------------------- #
def _load_validate(
    config: dict[str, Any], data_path: str | Path | None, df: pd.DataFrame | None
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load from a path (or use a given DataFrame), standardize and validate."""

    # Student 1: Fatima Alhajri
    # Responsibility: Integrating data loading and validation into the pipeline.

    data_cfg = config["data"]

    if df is None:
        return data_loader.load_and_validate(config, data_path)

    df = data_loader.standardize_columns(df, data_cfg["column_mapping"])

    report = data_loader.validate_data(
        df, data_cfg["required_columns"], data_cfg.get("cancellation_prefix", "C"),
        data_cfg.get("max_unparseable_date_ratio", 0.5),
    )

    return df, report


def _transform(config: dict[str, Any], rfm: pd.DataFrame, k: int
               ) -> tuple[np.ndarray, StandardScaler, dict[str, float]]:
    """Check size, cap outliers (customer level), log-transform and scale."""
    # TODO (Student 4: Sarah Alshmrani): Implement _transform using the documented interface.
    features.check_enough_customers(rfm, config["model"].get("min_customers", 20), k)
    out_cfg = config["cleaning"].get("outliers", {})
    caps = cleaning.compute_outlier_caps(
        rfm, out_cfg.get("columns", []), out_cfg.get("strategy", "none"),
        out_cfg.get("iqr_factor", 3.0), out_cfg.get("percentile", 0.99),
    )
    X, scaler = features.transform_rfm(cleaning.apply_outlier_caps(rfm, caps))
    return X, scaler, caps


def _k_range(config: dict[str, Any], n_customers: int) -> list[int]:
    """Candidate k values from the config, limited by the number of customers."""

    # Student 1: Fatima Alhajri
    # Responsibility: Defining the range of candidate cluster numbers.

    m = config["model"]
    return [k for k in range(m["k_min"], m["k_max"] + 1) if k < n_customers]


def build_summary(result: PipelineResult) -> str:
    """Create the auto-generated Markdown summary of a run."""
    # TODO (Student 5: Noura Alsultan): Implement build_summary using the documented interface.
    rep, kpi, cm = result.validation_report, result.kpis, result.chosen_metrics
    lines = [
        "# Customer Segmentation - Run Summary",
        "",
        "## Data",
        f"- Raw rows: {rep['n_rows']:,} | after cleaning: {kpi['n_transactions']:,} "
        f"({kpi['n_transactions'] / rep['n_rows']:.1%} kept)",
        f"- Customers: {kpi['n_customers']:,} | invoices: {kpi['n_invoices']:,} | "
        f"products: {kpi['n_products']:,} | countries: {kpi['n_countries']}",
        f"- Period: {kpi['date_min']} to {kpi['date_max']} | revenue: £{kpi['total_revenue']:,.2f}",
        "",
        "## Model",
        f"- K-Means with k = {result.k} (best silhouette over the k range: k = {result.suggested_k})",
        f"- Silhouette = {cm['silhouette']:.3f}, Davies-Bouldin = {cm['davies_bouldin']:.3f}, "
        f"Calinski-Harabasz = {cm['calinski_harabasz']:.1f}",
        f"- Stability across seeds (mean ARI) = {result.stability_ari:.3f}",
        f"- Baseline (RFM quintile rules) silhouette = "
        f"{result.baseline_metrics['baseline_silhouette']:.3f} vs. K-Means "
        f"{result.baseline_metrics['kmeans_silhouette']:.3f}",
        "",
        "## Segments",
        "| Segment | Customers | % customers | % revenue | Median Recency (days) "
        "| Median Frequency | Median Monetary (£) |",
        "|---|---|---|---|---|---|---|",
    ]
    for cluster, row in result.profiles.iterrows():
        lines.append(
            f"| {result.segment_names[int(cluster)]} | {int(row['n_customers']):,} "
            f"| {row['pct_customers']:.1f}% | {row['pct_revenue']:.1f}% "
            f"| {row['Recency_median']:.0f} | {row['Frequency_median']:.0f} "
            f"| {row['Monetary_median']:,.0f} |"
        )
    lines += ["", "## Key insight and action per segment"]
    for cluster, row in result.profiles.iterrows():
        name = result.segment_names[int(cluster)]
        action = model.segment_recommendations(name)[0]
        lines.append(
            f"- **{name}**: {row['pct_customers']:.1f}% of customers generate "
            f"{row['pct_revenue']:.1f}% of revenue. Action: {action}"
        )
    return "\n".join(lines) + "\n"

def export_results(result: PipelineResult, config: dict[str, Any]) -> list[Path]:
    """Write CSVs, the model bundle and the summary to the output directory.

    Raises:
        OSError: If files cannot be written.
    """
    # TODO (Student 5: Noura Alsultan): Create output directory and export required CSV files; initialize written list.
    out_dir = resolve_path(config["paths"]["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "cleaned_transactions.csv": result.clean_df,
        "customer_segments.csv": result.rfm.reset_index(),
        "cluster_profiles.csv": result.profiles.assign(
            Segment=[result.segment_names[int(c)] for c in result.profiles.index]
        ).reset_index(),
        "k_evaluation.csv": result.k_metrics,
        "cleaning_log.csv": result.cleaning_log,
        "baseline_crosstab.csv": result.baseline_crosstab,
    }
    written: list[Path] = []
    for name, frame in files.items():
        path = out_dir / name
        frame.to_csv(path, index=(name == "baseline_crosstab.csv"))
        written.append(path)
    # AI-assisted reference code (see original project disclosure).
    # Student 5: Noura Alsultan - review, test and explain: Serialize trained model bundle
    bundle = {"model": result.kmeans, "scaler": result.scaler,
              "segment_names": result.segment_names, "caps": result.outlier_caps,
              "k": result.k, "features": features.RFM_COLUMNS}
    written.append(model.save_model(bundle, out_dir / "kmeans_model.joblib"))

    # TODO (Student 5: Noura Alsultan): Write Markdown summary, log output count and return file paths.
    summary_path = out_dir / "summary.md"
    summary_path.write_text(result.summary_md, encoding="utf-8")
    written.append(summary_path)
    logger.info("Exported %d files to %s", len(written), out_dir)
    return written



# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #
# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: run_pipeline
def run_pipeline(
    config: dict[str, Any],
    data_path: str | Path | None = None,
    k: int | None = None,
    df: pd.DataFrame | None = None,
    export: bool = True,
    save_figures: bool = True,
) -> PipelineResult:
    """Run the complete workflow and return all intermediate results.

    Args:
        config: Project configuration.
        data_path: File to analyse (defaults to raw data, else the sample).
        k: Number of clusters (defaults to ``model.default_k`` in the config).
        df: Already-loaded raw DataFrame (e.g. a Streamlit upload); overrides ``data_path``.
        export: Write CSVs/model/summary to the output directory.
        save_figures: Save PNG charts to the figures directory.

    Returns:
        A ``PipelineResult``.

    Raises:
        DataValidationError: Unusable input data.
        InsufficientDataError: Too few customers for clustering.
    """
    model_cfg = config["model"]
    seed, n_init = model_cfg["random_seed"], model_cfg.get("n_init", 10)
    k = int(k or model_cfg["default_k"])

    # 1-2. Load + Validate
    raw, report = _load_validate(config, data_path, df)
    # 3. Clean
    clean_df, cleaning_log = cleaning.clean_data(raw, config)
    # 4. Explore
    kpis = eda.summary_statistics(clean_df)
    rfm = features.compute_rfm(clean_df)
    # 6. Transform (before visualizing RFM so too-small data fails early)
    X, scaler, caps = _transform(config, rfm, k)
    # 5. Visualize
    figures = eda.build_eda_figures(clean_df, rfm)

    # 7. Model + evaluation
    k_metrics = model.evaluate_k_range(X, _k_range(config, len(rfm)), seed, n_init)
    kmeans, labels = model.train_kmeans(X, k, seed, n_init)
    chosen_metrics = model.clustering_metrics(X, labels)
    stability = model.stability_check(X, k, labels, model_cfg.get("stability_seeds", []), n_init)

    rfm = rfm.assign(Cluster=labels)
    profiles = model.cluster_profiles(rfm)
    naming = model_cfg.get("naming", {})
    names = model.name_segments(profiles, naming.get("champion_value_z", 0.75),
                                naming.get("at_risk_value_z", -0.25))
    rfm["Segment"] = rfm["Cluster"].map(names)
    crosstab, base_metrics = model.baseline_comparison(rfm, X)

    figures.update({
        "k_evaluation": model.plot_k_evaluation(k_metrics, k),
        "clusters_pca": model.plot_clusters_pca(X, labels, names, seed),
        "snake_plot": model.plot_snake(profiles, names),
        "segment_sizes": model.plot_segment_bars(profiles, names),
    })

    result = PipelineResult(
        validation_report=report, raw_preview=raw.head(200), clean_df=clean_df,
        cleaning_log=cleaning_log, kpis=kpis, rfm=rfm, outlier_caps=caps, X=X,
        scaler=scaler, kmeans=kmeans, k=k, k_metrics=k_metrics,
        suggested_k=model.best_k_by_silhouette(k_metrics), chosen_metrics=chosen_metrics,
        stability_ari=stability, profiles=profiles, segment_names=names,
        baseline_crosstab=crosstab, baseline_metrics=base_metrics, summary_md="",
        figures=figures,
    )
    # 9. Summary
    result.summary_md = build_summary(result)

    # 8. Export
    if save_figures:
        for name, fig in figures.items():
            eda.save_figure(fig, name, config["paths"]["figures_dir"])
    if export:
        result.exported_files = export_results(result, config)
    logger.info("Pipeline finished: k=%d, silhouette=%.3f", k, chosen_metrics["silhouette"])
    return result


# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: close_figures
def close_figures(result: PipelineResult) -> None:
    """Free memory used by the figures of a result (useful in loops and tests)."""
    for fig in result.figures.values():
        plt.close(fig)


# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: main
def main() -> None:
    """Command-line interface."""
    parser = argparse.ArgumentParser(description="Run the customer segmentation pipeline.")
    parser.add_argument("--data", default=None, help="CSV/XLSX file (default: raw file, else sample)")
    parser.add_argument("--k", type=int, default=None, help="number of clusters")
    parser.add_argument("--config", default=None, help="path to config.yaml")
    parser.add_argument("--no-figures", action="store_true", help="do not save PNG charts")
    args = parser.parse_args()

    # Windows consoles default to a legacy code page; force UTF-8 so "£" prints correctly.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    config = load_config(args.config)
    result = run_pipeline(config, args.data, args.k, save_figures=not args.no_figures)
    close_figures(result)

    print("\n" + result.summary_md)
    print("k-evaluation:\n" + result.k_metrics.round(3).to_string(index=False))
    print("\nOutputs:\n" + "\n".join(f"  {p}" for p in result.exported_files))


if __name__ == "__main__":
    main()

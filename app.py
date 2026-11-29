# AI-assisted reference code (see original project disclosure).
# Student 3: Fatimah Alharbi - review, test and explain: Streamlit application, caching, error handling and live demonstration

"""Streamlit interface for the customer segmentation project.

Run with:  streamlit run app.py

The app contains no analysis logic: it collects user input, calls
``src.pipeline.run_pipeline`` and displays the results.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from src.data_loader import load_raw_data, load_uploaded_file
from src.model import SEGMENT_RECOMMENDATIONS, predict_customer, segment_recommendations
from src.pipeline import PipelineResult, run_pipeline
from src.utils import (
    ConfigError,
    DataValidationError,
    InsufficientDataError,
    get_logger,
    load_config,
)

logger = get_logger("app")

st.set_page_config(page_title="Customer Segmentation", page_icon="🛍️", layout="wide")


# --------------------------------------------------------------------------- #
# Cached helpers
# --------------------------------------------------------------------------- #
@st.cache_resource(show_spinner=False)
def get_config() -> dict[str, Any]:
    """Load config.yaml once per app session."""
    return load_config()


@st.cache_resource(show_spinner=False)
def run_analysis(file_bytes: bytes | None, file_name: str | None, k: int) -> PipelineResult:
    """Load the chosen data and run the pipeline; cached per (file, k).

    ``cache_resource`` is used (not ``cache_data``) because the result holds
    matplotlib figures and a fitted model, which should not be copied/pickled.
    """
    config = get_config()
    if file_bytes is None:
        df = load_raw_data(config["paths"]["sample_data"])
    else:
        df = load_uploaded_file(file_bytes, file_name or "upload", config["data"].get("sheet_names"))
    # The app never overwrites the files produced by the CLI pipeline.
    return run_pipeline(config, df=df, k=k, export=False, save_figures=False)


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
def sidebar(config: dict[str, Any]) -> tuple[bytes | None, str | None, int, bool]:
    """Render sidebar controls and return (file bytes, file name, k, run clicked)."""
    st.sidebar.header("1. Data source")
    source = st.sidebar.radio("Choose data", ["Bundled sample", "Upload a file"])
    file_bytes, file_name = None, None
    if source == "Upload a file":
        upload = st.sidebar.file_uploader(
            "CSV or Excel in Online Retail (II) format", type=["csv", "xlsx", "xls"]
        )
        if upload is not None:
            file_bytes, file_name = upload.getvalue(), upload.name
        else:
            st.sidebar.info("No file uploaded yet - the bundled sample will be used.")

    st.sidebar.header("2. Model")
    m = config["model"]
    k = st.sidebar.slider("Number of segments (k)", m["k_min"], m["k_max"], m["default_k"])
    run = st.sidebar.button("Run analysis", type="primary", width="stretch")
    st.sidebar.caption("Dataset: Online Retail II (UCI, CC BY 4.0).")
    return file_bytes, file_name, k, run


# --------------------------------------------------------------------------- #
# Tabs
# --------------------------------------------------------------------------- #
def tab_overview() -> None:
    """Problem statement, instructions and citation."""
    st.subheader("Problem")
    st.write(
        "Retail and e-commerce marketing teams often send the same campaign to every "
        "customer. This app groups customers by purchasing behaviour - **Recency** "
        "(days since last order), **Frequency** (number of orders) and **Monetary** "
        "(total spend) - using **K-Means clustering**, names each segment and "
        "suggests a marketing action for it."
    )
    st.subheader("How to use")
    st.markdown(
        "1. Pick the bundled sample or upload a CSV/XLSX with the columns `Invoice`, "
        "`StockCode`, `Description`, `Quantity`, `InvoiceDate`, `Price`, `Customer ID`, "
        "`Country` (older names `InvoiceNo`, `UnitPrice`, `CustomerID` also work).\n"
        "2. Choose the number of segments *k* and click **Run analysis**.\n"
        "3. Explore the tabs; use **Predict a Customer** to classify a new customer."
    )
    st.subheader("Recommended actions per segment")
    st.table(pd.DataFrame(
        [(name, " ".join(actions)) for name, actions in SEGMENT_RECOMMENDATIONS.items()],
        columns=["Segment", "Marketing action"],
    ))
    st.subheader("Dataset")
    st.markdown(
        "Chen, D. (2019). *Online Retail II* [Dataset]. UCI Machine Learning Repository. "
        "https://archive.ics.uci.edu/dataset/502/online+retail+ii - licensed CC BY 4.0. "
        "Transactions of a UK online gift retailer, 01/12/2009-09/12/2011. Customer IDs "
        "are anonymous numbers; many customers are wholesalers."
    )


def tab_data(result: PipelineResult) -> None:
    """Raw preview and validation report."""
    rep = result.validation_report
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", f"{rep['n_rows']:,}")
    c2.metric("Customers", f"{rep['n_customers']:,}")
    c3.metric("Duplicates", f"{rep['n_duplicates']:,}")
    c4.metric("Cancellations", f"{rep['n_cancellations']:,}")
    st.write(f"**Date range:** {rep['date_min']} → {rep['date_max']}")
    st.subheader("Preview (first rows, before cleaning)")
    st.dataframe(result.raw_preview, width="stretch")
    st.subheader("Validation report")
    left, right = st.columns(2)
    left.write("Missing values per column")
    left.dataframe(pd.Series(rep["missing_values"], name="missing").to_frame())
    right.write("Data quality checks")
    right.dataframe(pd.Series({
        "Missing Customer ID": rep["n_missing_customer_id"],
        "Quantity <= 0": rep["n_non_positive_quantity"],
        "Price <= 0": rep["n_non_positive_price"],
        "Unparseable dates": rep["n_unparseable_dates"],
    }, name="rows").to_frame())


def tab_cleaning(result: PipelineResult) -> None:
    """Cleaning log and before/after counts."""
    before, after = result.validation_report["n_rows"], len(result.clean_df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Rows before", f"{before:,}")
    c2.metric("Rows after", f"{after:,}")
    c3.metric("Removed", f"{before - after:,}", f"-{(before - after) / before:.1%}",
              delta_color="off")
    st.dataframe(result.cleaning_log, width="stretch", hide_index=True)
    if result.outlier_caps:
        st.caption("Outlier caps applied to customer RFM before clustering: "
                   + ", ".join(f"{c} ≤ {v:,.1f}" for c, v in result.outlier_caps.items()))


def tab_eda(result: PipelineResult) -> None:
    """KPIs and exploratory charts."""
    kpi = result.kpis
    cols = st.columns(5)
    cols[0].metric("Customers", f"{kpi['n_customers']:,}")
    cols[1].metric("Invoices", f"{kpi['n_invoices']:,}")
    cols[2].metric("Products", f"{kpi['n_products']:,}")
    cols[3].metric("Countries", kpi["n_countries"])
    cols[4].metric("Revenue", f"£{kpi['total_revenue']:,.0f}")
    f = result.figures
    st.pyplot(f["monthly_revenue"])
    left, right = st.columns(2)
    left.pyplot(f["top_countries"])
    right.pyplot(f["order_value_distribution"])
    st.pyplot(f["top_products"])
    st.pyplot(f["orders_by_time"])
    st.pyplot(f["rfm_distributions"])
    st.columns([1, 2])[0].pyplot(f["rfm_correlation"])


def tab_segmentation(result: PipelineResult) -> None:
    """Model evaluation, clusters and business interpretation."""
    st.subheader("Choosing k")
    st.pyplot(result.figures["k_evaluation"])
    st.dataframe(result.k_metrics.round(3), width="stretch", hide_index=True)
    st.info(f"Highest silhouette at k = {result.suggested_k}. You selected k = {result.k}.")

    cm = result.chosen_metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Silhouette", f"{cm['silhouette']:.3f}")
    c2.metric("Davies-Bouldin", f"{cm['davies_bouldin']:.3f}")
    c3.metric("Calinski-Harabasz", f"{cm['calinski_harabasz']:.0f}")
    c4.metric("Stability (ARI)", f"{result.stability_ari:.3f}")

    left, right = st.columns(2)
    left.pyplot(result.figures["clusters_pca"])
    right.pyplot(result.figures["snake_plot"])
    st.pyplot(result.figures["segment_sizes"])

    st.subheader("Segment profiles")
    profiles = result.profiles.copy()
    profiles.insert(0, "Segment", [result.segment_names[int(c)] for c in profiles.index])
    st.dataframe(profiles, width="stretch")

    st.subheader("Segments and marketing recommendations")
    for cluster, name in result.segment_names.items():
        row = result.profiles.loc[cluster]
        with st.expander(f"{name} - {int(row['n_customers'])} customers, "
                         f"{row['pct_revenue']:.1f}% of revenue"):
            for action in segment_recommendations(name):
                st.write(f"- {action}")

    st.subheader("Baseline: rule-based RFM quintile scoring vs. K-Means")
    bm = result.baseline_metrics
    st.write(
        f"Silhouette in the same feature space: K-Means **{bm['kmeans_silhouette']:.3f}** vs. "
        f"rule-based **{bm['baseline_silhouette']:.3f}** "
        f"(agreement ARI = {bm['agreement_ari']:.3f})."
    )
    st.dataframe(result.baseline_crosstab, width="stretch")


def tab_predict(result: PipelineResult) -> None:
    """Classify a new customer from user-entered RFM values."""
    st.write("Enter a customer's RFM values to see which segment they belong to.")
    with st.form("predict"):
        c1, c2, c3 = st.columns(3)
        recency = c1.number_input("Recency (days since last purchase)", value=30.0, step=1.0)
        frequency = c2.number_input("Frequency (number of orders)", value=5.0, step=1.0)
        monetary = c3.number_input("Monetary (total spend, £)", value=1000.0, step=50.0)
        submitted = st.form_submit_button("Predict segment")
    if not submitted:
        return
    try:
        pred = predict_customer(recency, frequency, monetary, result.scaler, result.kmeans,
                                result.segment_names, result.outlier_caps)
    except ValueError as exc:
        logger.warning("Invalid prediction input: %s", exc)
        st.error(f"Invalid input: {exc}")
        return
    st.success(f"Predicted segment: **{pred['segment']}** (cluster {pred['cluster']})")
    for action in pred["recommendations"]:
        st.write(f"- {action}")


def tab_download(result: PipelineResult) -> None:
    """Download buttons for results."""
    st.download_button("Download segmented customers (CSV)",
                       result.rfm.reset_index().to_csv(index=False).encode("utf-8"),
                       "customer_segments.csv", "text/csv")
    st.download_button("Download cluster profiles (CSV)",
                       result.profiles.assign(Segment=[result.segment_names[int(c)]
                                                       for c in result.profiles.index])
                       .to_csv().encode("utf-8"),
                       "cluster_profiles.csv", "text/csv")
    st.download_button("Download summary (Markdown)", result.summary_md.encode("utf-8"),
                       "summary.md", "text/markdown")
    st.markdown(result.summary_md)


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main() -> None:
    """Build the page."""
    st.title("🛍️ Customer Segmentation for Marketing")
    st.caption("ARTI303 - AI for Sales | RFM features + K-Means clustering")

    try:
        config = get_config()
    except ConfigError as exc:
        logger.error("Config error: %s", exc)
        st.error(f"Configuration problem: {exc}")
        st.stop()

    file_bytes, file_name, k, run = sidebar(config)
    if run:
        try:
            with st.spinner("Running Load → Validate → Clean → Explore → Transform → Model ..."):
                st.session_state["result"] = run_analysis(file_bytes, file_name, k)
        except (DataValidationError, InsufficientDataError) as exc:
            logger.warning("User data problem: %s", exc)
            st.session_state.pop("result", None)
            st.error(f"⚠️ {exc}")
        except FileNotFoundError as exc:
            logger.error("Missing file: %s", exc)
            st.session_state.pop("result", None)
            st.error(f"File not found: {exc}. Generate the sample first (see README).")
        except Exception:  # noqa: BLE001 - last resort: never show a raw traceback to users
            logger.exception("Unexpected error while running the analysis")
            st.session_state.pop("result", None)
            st.error("Something unexpected went wrong while processing the data. "
                     "Please check the file format; details were written to logs/app.log.")

    result: PipelineResult | None = st.session_state.get("result")
    tabs = st.tabs(["Overview", "Data & Validation", "Cleaning", "EDA",
                    "Segmentation", "Predict a Customer", "Download"])
    with tabs[0]:
        tab_overview()
    renderers = [tab_data, tab_cleaning, tab_eda, tab_segmentation, tab_predict, tab_download]
    for tab, render in zip(tabs[1:], renderers):
        with tab:
            if result is None:
                st.info("Choose a data source and click **Run analysis** in the sidebar.")
            else:
                render(result)


main()

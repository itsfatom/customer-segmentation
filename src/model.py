# Shared: Student 5 (results); Student 4 (AI-assisted model training review).
# Starter revision: TODO blocks are incomplete; retained code is reference scaffolding or AI-assisted as marked.

"""AI step: K-Means clustering of customers, evaluation and interpretation.

Pipeline inside this module:
1. ``evaluate_k_range`` - compare k values with four internal metrics
2. ``train_kmeans``     - fit the final model
3. ``cluster_profiles`` + ``name_segments`` - turn clusters into business segments
4. ``baseline_comparison`` - compare with classic rule-based RFM scoring
5. ``predict_customer`` - assign a new customer to a segment
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import joblib  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from sklearn.cluster import KMeans  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.preprocessing import StandardScaler  # noqa: E402

from src.features import RFM_COLUMNS, transform_new  # noqa: E402
from src.utils import get_logger, resolve_path  # noqa: E402

logger = get_logger(__name__)

# Business segment names and the marketing actions recommended for each.
# TODO (Student 5: Noura Alsultan): Write marketing recommendations for each segment.
SEGMENT_RECOMMENDATIONS: dict[str, list[str]] = {}


def segment_recommendations(segment_name: str) -> list[str]:
    """Return the marketing actions for a segment name (suffixes like " (2)" are ignored)."""
  SEGMENT_RECOMMENDATIONS: dict[str, list[str]] = {
    "Champions": [
        "Reward them with a VIP / loyalty programme and early access to new products.",
        "Ask for reviews and referrals - they are the best brand ambassadors.",
    ],
    "Loyal Customers": [
        "Up-sell higher-value products and bundles based on past purchases.",
        "Offer loyalty points to move them towards Champion status.",
    ],
    "New / Promising": [
        "Send an onboarding series with a second-order discount to build the habit.",
        "Recommend best-selling products related to their first purchase.",
    ],
    "At Risk": [
        "Launch a personalised win-back campaign with a time-limited discount.",
        "Contact them to ask for feedback on why they stopped ordering.",
    ],
    "Hibernating / Lost": [
        "Include them only in low-cost re-activation emails (seasonal offers).",
        "Do not spend large budgets; focus resources on more active segments.",
    ],
}

def segment_recommendations(segment_name: str) -> list[str]:
    """Return the marketing actions for a segment name (suffixes like " (2)" are ignored)."""
    base = segment_name.split(" (")[0]
    return SEGMENT_RECOMMENDATIONS.get(base, ["Review this segment manually."])


# --------------------------------------------------------------------------- #
# Evaluation over k
# --------------------------------------------------------------------------- #
# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: _fit_kmeans
def _fit_kmeans(X: np.ndarray, k: int, seed: int, n_init: int) -> KMeans:
    """Fit one K-Means model (helper used by evaluation and training)."""
    return KMeans(n_clusters=k, random_state=seed, n_init=n_init).fit(X)


# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: evaluate_k_range
def evaluate_k_range(
    X: np.ndarray, k_range: range | list[int], seed: int = 42, n_init: int = 10
) -> pd.DataFrame:
    """Fit K-Means for each k and compute four internal validity metrics.

    * inertia            - within-cluster sum of squares (lower; look for the "elbow")
    * silhouette         - separation vs. cohesion, in [-1, 1] (higher is better)
    * davies_bouldin     - average cluster similarity (lower is better)
    * calinski_harabasz  - between/within dispersion ratio (higher is better)

    Args:
        X: Scaled feature matrix.
        k_range: Candidate numbers of clusters (each must be >= 2 and < n samples).
        seed: Random seed.
        n_init: Number of K-Means restarts.

    Returns:
        DataFrame with one row per k.
    """
    rows = []
    for k in k_range:
        if k < 2 or k >= len(X):
            logger.warning("Skipping k=%d (needs 2 <= k < n_customers=%d)", k, len(X))
            continue
        km = _fit_kmeans(X, k, seed, n_init)
        rows.append({
            "k": k,
            "inertia": float(km.inertia_),
            "silhouette": float(silhouette_score(X, km.labels_)),
            "davies_bouldin": float(davies_bouldin_score(X, km.labels_)),
            "calinski_harabasz": float(calinski_harabasz_score(X, km.labels_)),
        })
        logger.info("k=%d inertia=%.1f silhouette=%.3f DB=%.3f CH=%.1f", *rows[-1].values())
    return pd.DataFrame(rows)


# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: best_k_by_silhouette
def best_k_by_silhouette(metrics: pd.DataFrame) -> int:
    """Return the k with the highest silhouette score (a data-driven suggestion)."""
    return int(metrics.loc[metrics["silhouette"].idxmax(), "k"])


def plot_k_evaluation(metrics: pd.DataFrame, chosen_k: int | None = None) -> Figure:
    """Plot the elbow (inertia), silhouette, Davies-Bouldin and Calinski-Harabasz curves."""
    # TODO (Student 5: Noura Alsultan): Implement plot_k_evaluation using the documented interface.
    specs = [
        ("inertia", "Elbow method (inertia, lower = tighter)"),
        ("silhouette", "Silhouette score (higher = better)"),
        ("davies_bouldin", "Davies-Bouldin index (lower = better)"),
        ("calinski_harabasz", "Calinski-Harabasz score (higher = better)"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, (col, title) in zip(axes.ravel(), specs):
        ax.plot(metrics["k"], metrics[col], marker="o", color="#2a6f97")
        if chosen_k is not None and chosen_k in set(metrics["k"]):
            ax.axvline(chosen_k, color="#e07a5f", linestyle="--", label=f"chosen k = {chosen_k}")
            ax.legend()
        ax.set(title=title, xlabel="k (number of clusters)", ylabel=col)
        ax.set_xticks(metrics["k"])
    fig.tight_layout()
    return fig

def plot_elbow(metrics: pd.DataFrame) -> Figure:
    """Elbow curve only (inertia vs. k)."""
    # TODO (Student 5: Noura Alsultan): Implement plot_elbow using the documented interface.
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(metrics["k"], metrics["inertia"], marker="o")
    ax.set(title="Elbow method", xlabel="k", ylabel="Inertia")
    fig.tight_layout()
    return fig


def plot_silhouette(metrics: pd.DataFrame) -> Figure:
    """Silhouette curve only (silhouette vs. k)."""
    # TODO (Student 5: Noura Alsultan): Implement plot_silhouette using the documented interface.
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(metrics["k"], metrics["silhouette"], marker="o", color="#e07a5f")
    ax.set(title="Silhouette score by k", xlabel="k", ylabel="Silhouette")
    fig.tight_layout()
    return fig

# --------------------------------------------------------------------------- #
# Training
# --------------------------------------------------------------------------- #
# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: train_kmeans
def train_kmeans(
    X: np.ndarray, k: int, seed: int = 42, n_init: int = 10
) -> tuple[KMeans, np.ndarray]:
    """Fit the final K-Means model.

    Args:
        X: Scaled feature matrix.
        k: Number of clusters.
        seed: Random seed (fixed for reproducibility).
        n_init: Number of restarts; the best run (lowest inertia) is kept.

    Returns:
        Tuple ``(model, labels)``.

    Raises:
        ValueError: If ``k`` is not between 2 and the number of samples - 1.
    """
    if not 2 <= k < len(X):
        raise ValueError(f"k must be between 2 and {len(X) - 1}, got {k}.")
    model = _fit_kmeans(X, k, seed, n_init)
    logger.info("Trained K-Means with k=%d (inertia=%.1f)", k, model.inertia_)
    return model, model.labels_


# AI-assisted reference code (see original project disclosure).
# Student 4: Sarah Alshmrani - review, test and explain: clustering_metrics
def clustering_metrics(X: np.ndarray, labels: np.ndarray) -> dict[str, float]:
    """Compute silhouette, Davies-Bouldin and Calinski-Harabasz for one labelling."""
    return {
        "silhouette": float(silhouette_score(X, labels)),
        "davies_bouldin": float(davies_bouldin_score(X, labels)),
        "calinski_harabasz": float(calinski_harabasz_score(X, labels)),
    }


# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: stability_check
def stability_check(
    X: np.ndarray, k: int, reference_labels: np.ndarray, seeds: list[int], n_init: int = 10
) -> float:
    """Average Adjusted Rand Index between the reference labels and re-runs with other seeds.

    ARI = 1 means the same partition is found regardless of the random start,
    which is evidence that the segments are not an accident of initialisation.
    """
    scores = [adjusted_rand_score(reference_labels, _fit_kmeans(X, k, s, n_init).labels_)
              for s in seeds]
    mean_ari = float(np.mean(scores)) if scores else float("nan")
    logger.info("Stability (mean ARI over %d seeds): %.3f", len(scores), mean_ari)
    return mean_ari


# --------------------------------------------------------------------------- #
# Interpretation
# --------------------------------------------------------------------------- #
def cluster_profiles(rfm_with_labels: pd.DataFrame) -> pd.DataFrame:
    """Summarise each cluster.

    Besides size and mean/median R/F/M, the function adds ``z_Recency``,
    ``z_Frequency`` and ``z_Monetary``: the cluster's average log-RFM expressed
    in standard deviations from the overall customer average. These relative
    positions are what ``name_segments`` uses.

    Args:
        rfm_with_labels: RFM table with a ``Cluster`` column.

    Returns:
        One row per cluster, sorted by cluster id.
    """
    # TODO (Student 5: Noura Alsultan): Compute group sizes, percentages, mean/median RFM and revenue shares.
    df = rfm_with_labels
    grouped = df.groupby("Cluster")
    profiles = pd.DataFrame({
        "n_customers": grouped.size(),
        "pct_customers": (grouped.size() / len(df) * 100).round(2),
    })
    for col in RFM_COLUMNS:
        profiles[f"{col}_mean"] = grouped[col].mean().round(2)
        profiles[f"{col}_median"] = grouped[col].median().round(2)
    total_revenue = df["Monetary"].sum()
    profiles["pct_revenue"] = (grouped["Monetary"].sum() / total_revenue * 100).round(2)

    # AI-assisted reference code (see original project disclosure).
    # Student 5: Noura Alsultan - review, test and explain: Log-RFM z-score calculation
    logged = np.log1p(df[RFM_COLUMNS].astype(float))
    z = (logged - logged.mean()) / logged.std(ddof=0)
    for col in RFM_COLUMNS:
        profiles[f"z_{col}"] = z[col].groupby(df["Cluster"]).mean().round(3)
    return profiles.sort_index()


def _base_segment_name(z_r: float, z_f: float, z_m: float,
                       champion_value_z: float, at_risk_value_z: float) -> str:
    """Rule that maps a cluster's relative R/F/M position to a business name.

    * recent = below-average Recency (z_r < 0, i.e. bought more recently)
    * value  = average of the Frequency and Monetary z-scores
    """
    # TODO (Student 5: Noura Alsultan): Implement _base_segment_name using the documented interface.
def _base_segment_name(z_r: float, z_f: float, z_m: float,
                       champion_value_z: float, at_risk_value_z: float) -> str:
    """Rule that maps a cluster's relative R/F/M position to a business name.

    * recent = below-average Recency (z_r < 0, i.e. bought more recently)
    * value  = average of the Frequency and Monetary z-scores
    """
    recent = z_r < 0
    value = (z_f + z_m) / 2
    if recent and value >= champion_value_z:
        return "Champions"
    if recent and value > 0:
        return "Loyal Customers"
    if recent:
        return "New / Promising"
    if value > at_risk_value_z:
        return "At Risk"
    return "Hibernating / Lost"


# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: name_segments
def name_segments(
    profiles: pd.DataFrame, champion_value_z: float = 0.75, at_risk_value_z: float = -0.25
) -> dict[int, str]:
    """Give every cluster a business name based on its relative R/F/M profile.

    Works for any k:
    1. Each cluster gets a base name from ``_base_segment_name``.
    2. Only the single best cluster (highest -R + F + M score) may be called
       "Champions"; other champion-like clusters become "Loyal Customers".
       If the best cluster is recent and above average, it is always "Champions".
    3. Repeated names get a suffix, e.g. "At Risk (2)", numbered from the most
       to the least valuable cluster.

    Args:
        profiles: Output of ``cluster_profiles``.
        champion_value_z: Minimum average F/M z-score for "Champions".
        at_risk_value_z: Minimum average F/M z-score for a non-recent cluster to be
            "At Risk" (below it, the cluster is "Hibernating / Lost").

    Returns:
        ``{cluster_id: segment_name}``.
    """
    score = -profiles["z_Recency"] + profiles["z_Frequency"] + profiles["z_Monetary"]
    best = int(score.idxmax())
    names: dict[int, str] = {}
    for cluster, row in profiles.iterrows():
        name = _base_segment_name(row["z_Recency"], row["z_Frequency"], row["z_Monetary"],
                                  champion_value_z, at_risk_value_z)
        if name == "Champions" and int(cluster) != best:
            name = "Loyal Customers"
        names[int(cluster)] = name

    best_row = profiles.loc[best]
    if best_row["z_Recency"] < 0 and (best_row["z_Frequency"] + best_row["z_Monetary"]) > 0:
        names[best] = "Champions"

    final: dict[int, str] = {}
    seen: dict[str, int] = {}
    for cluster in score.sort_values(ascending=False).index:
        base = names[int(cluster)]
        seen[base] = seen.get(base, 0) + 1
        final[int(cluster)] = base if seen[base] == 1 else f"{base} ({seen[base]})"
    return dict(sorted(final.items()))


# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: plot_clusters_pca
def plot_clusters_pca(X: np.ndarray, labels: np.ndarray,
                      names: dict[int, str] | None = None, seed: int = 42) -> Figure:
    """2-D PCA projection of the scaled RFM space, coloured by cluster."""
    pca = PCA(n_components=2, random_state=seed)
    coords = pca.fit_transform(X)
    explained = pca.explained_variance_ratio_ * 100
    fig, ax = plt.subplots(figsize=(8, 6))
    palette = sns.color_palette("tab10", n_colors=len(np.unique(labels)))
    for i, cluster in enumerate(np.unique(labels)):
        mask = labels == cluster
        label = names.get(int(cluster), str(cluster)) if names else f"Cluster {cluster}"
        ax.scatter(coords[mask, 0], coords[mask, 1], s=10, alpha=0.6,
                   color=palette[i], label=f"{label} (n={mask.sum()})")
    ax.set(title="Customer segments in PCA space",
           xlabel=f"PC1 ({explained[0]:.1f}% variance)",
           ylabel=f"PC2 ({explained[1]:.1f}% variance)")
    ax.legend(markerscale=2, fontsize=8)
    fig.tight_layout()
    return fig


def plot_snake(profiles: pd.DataFrame, names: dict[int, str] | None = None) -> Figure:
    """Snake plot: relative (z-scored) R, F, M of each cluster."""
    # TODO (Student 5: Noura Alsultan): Implement plot_snake using the documented interface.
    z_cols = [f"z_{c}" for c in RFM_COLUMNS]
    fig, ax = plt.subplots(figsize=(8, 5))
    for cluster, row in profiles[z_cols].iterrows():
        label = names.get(int(cluster), str(cluster)) if names else f"Cluster {cluster}"
        ax.plot(RFM_COLUMNS, row.values, marker="o", label=label)
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set(title="Snake plot of segments (z-score of log RFM; Recency: lower = more recent)",
           ylabel="Standard deviations from average")
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def plot_segment_bars(profiles: pd.DataFrame, names: dict[int, str]) -> Figure:
    """Bar chart comparing each segment's share of customers vs. share of revenue."""
    # TODO (Student 5: Noura Alsultan): Implement plot_segment_bars using the documented interface.
    labels = [names[int(c)] for c in profiles.index]
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(x - 0.2, profiles["pct_customers"], width=0.4, label="% of customers", color="#2a6f97")
    ax.bar(x + 0.2, profiles["pct_revenue"], width=0.4, label="% of revenue", color="#e07a5f")
    ax.set_xticks(x, labels, rotation=20, ha="right")
    ax.set(title="Segment size vs. revenue contribution", ylabel="%")
    ax.legend()
    fig.tight_layout()
    return fig


# --------------------------------------------------------------------------- #
# Baseline: classic RFM quintile scoring
# --------------------------------------------------------------------------- #
# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: rfm_quintile_segments
def rfm_quintile_segments(rfm: pd.DataFrame) -> pd.DataFrame:
    """Classic rule-based RFM: score R, F, M from 1-5 by quintile, then apply rules.

    This is what a marketer would do in a spreadsheet, used as the baseline.
    ``rank(method="first")`` breaks ties so ``qcut`` always finds 5 bins.
    """
    scores = pd.DataFrame(index=rfm.index)
    scores["R_score"] = pd.qcut(rfm["Recency"].rank(method="first"), 5, labels=[5, 4, 3, 2, 1]).astype(int)
    scores["F_score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    scores["M_score"] = pd.qcut(rfm["Monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    fm = (scores["F_score"] + scores["M_score"]) / 2

    conditions = [
        (scores["R_score"] >= 4) & (fm >= 4),
        (scores["R_score"] >= 3) & (fm >= 3),
        (scores["R_score"] >= 4) & (fm < 3),
        (scores["R_score"] <= 2) & (fm >= 3),
        (scores["R_score"] <= 2) & (fm < 3),
    ]
    choices = ["Champions", "Loyal Customers", "New / Promising", "At Risk", "Hibernating / Lost"]
    scores["RFM_rule_segment"] = np.select(conditions, choices, default="Need Attention")
    return scores


# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: baseline_comparison
def baseline_comparison(
    rfm_labeled: pd.DataFrame, X: np.ndarray
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Compare K-Means segments with the rule-based RFM quintile baseline.

    Args:
        rfm_labeled: RFM table with ``Segment`` column (K-Means result).
        X: Scaled features (same row order) to compute silhouette for both.

    Returns:
        Tuple ``(crosstab, metrics)`` where ``metrics`` contains the silhouette of
        each method in the same feature space and their agreement (ARI).
    """
    baseline = rfm_quintile_segments(rfm_labeled)
    crosstab = pd.crosstab(rfm_labeled["Segment"], baseline["RFM_rule_segment"],
                           margins=True, margins_name="Total")
    base_labels = baseline["RFM_rule_segment"].to_numpy()
    metrics = {
        "kmeans_silhouette": float(silhouette_score(X, rfm_labeled["Cluster"])),
        "baseline_silhouette": (float(silhouette_score(X, base_labels))
                                if len(set(base_labels)) > 1 else float("nan")),
        "baseline_n_segments": int(len(set(base_labels))),
        "agreement_ari": float(adjusted_rand_score(base_labels, rfm_labeled["Cluster"])),
    }
    logger.info("Baseline comparison: %s", metrics)
    return crosstab, metrics


# --------------------------------------------------------------------------- #
# Prediction and persistence
# --------------------------------------------------------------------------- #
def validate_rfm_input(recency: float, frequency: float, monetary: float) -> None:
    """Check that user-supplied RFM values are sensible.

    Raises:
        ValueError: If a value is missing, not numeric, or out of range.
    """
    # TODO (Student 5: Noura Alsultan): Implement validate_rfm_input using the documented interface.
    values = {"Recency": recency, "Frequency": frequency, "Monetary": monetary}
    for name, value in values.items():
        if value is None or isinstance(value, bool):
            raise ValueError(f"{name} is required and must be a number.")
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{name} must be a number, got {value!r}.") from exc
        if not np.isfinite(number):
            raise ValueError(f"{name} must be a finite number.")
    if float(recency) < 0:
        raise ValueError("Recency (days since last purchase) cannot be negative.")
    if float(frequency) < 1:
        raise ValueError("Frequency must be at least 1 order.")
    if float(monetary) <= 0:
        raise ValueError("Monetary (total spend) must be greater than 0.")


# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: predict_customer
def predict_customer(
    recency: float,
    frequency: float,
    monetary: float,
    scaler: StandardScaler,
    model: KMeans,
    segment_names: dict[int, str] | None = None,
    caps: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Assign a new customer to a segment using the fitted scaler and model.

    Args:
        recency: Days since last purchase (>= 0).
        frequency: Number of orders (>= 1).
        monetary: Total spend (> 0).
        scaler: Fitted ``StandardScaler`` from training.
        model: Fitted ``KMeans`` model.
        segment_names: ``{cluster: name}`` mapping from training.
        caps: Outlier caps from training (applied the same way as for training data).

    Returns:
        Dict with ``cluster``, ``segment`` and ``recommendations``.

    Raises:
        ValueError: If the inputs are invalid.
    """
    validate_rfm_input(recency, frequency, monetary)
    row = pd.DataFrame([[float(recency), float(frequency), float(monetary)]], columns=RFM_COLUMNS)
    for col, cap in (caps or {}).items():
        row[col] = row[col].clip(upper=cap)
    cluster = int(model.predict(transform_new(row, scaler))[0])
    segment = (segment_names or {}).get(cluster, f"Cluster {cluster}")
    return {"cluster": cluster, "segment": segment,
            "recommendations": segment_recommendations(segment)}


# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: save_model
def save_model(bundle: dict[str, Any], path: str | Path) -> Path:
    """Save the model bundle (model, scaler, names, caps) with joblib.

    Raises:
        OSError: If the file cannot be written.
    """
    out = resolve_path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, out)
    logger.info("Model bundle saved to %s", out)
    return out


# AI-assisted reference code (see original project disclosure).
# Student 5: Noura Alsultan - review, test and explain: load_model
def load_model(path: str | Path) -> dict[str, Any]:
    """Load a model bundle saved by ``save_model``.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    src = resolve_path(path)
    if not src.is_file():
        raise FileNotFoundError(f"Model file not found: {src}. Run the pipeline first.")
    return joblib.load(src)

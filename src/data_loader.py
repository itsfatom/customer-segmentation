# Assigned owner: Student 1 - Fatima Alhajri.
# Starter revision: TODO blocks are incomplete; retained code is reference scaffolding or AI-assisted as marked.

"""Load + Validate steps of the workflow.

Reads the Online Retail II data (Excel with two sheets, or CSV), maps column
names to one internal schema, validates the result and can build a small
customer-level sample for demos and tests.

Command line (build the sample from the raw file)::

    python -m src.data_loader --make-sample
"""

from __future__ import annotations

import argparse
import io
import zipfile
from pathlib import Path
from typing import Any, BinaryIO

import numpy as np
import pandas as pd

from src.utils import (
    DataValidationError,
    get_logger,
    load_config,
    resolve_path,
)

logger = get_logger(__name__)

SUPPORTED_EXTENSIONS = (".xlsx", ".xls", ".csv")

# Read identifiers as text: stock codes such as "85123A" and invoices such as
# "C489449" would otherwise be mangled or mixed with numbers.
_TEXT_COLUMNS = ["Invoice", "InvoiceNo", "StockCode", "Description", "Country"]


# --------------------------------------------------------------------------- #
# Load
# --------------------------------------------------------------------------- #
def _read_excel_all_sheets(
    source: str | Path | BinaryIO, sheet_names: list[str] | None
) -> pd.DataFrame:
    """Read the requested sheets and stack them into one frame."""

    # Student 1: Fatima Alhajri
    # Responsibility: Reading and combining Excel sheets.

    dtype = {col: str for col in _TEXT_COLUMNS}
    sheets = pd.read_excel(source, sheet_name=None, dtype=dtype, engine="openpyxl")

    if sheet_names:
        present = [name for name in sheet_names if name in sheets]
        missing = [name for name in sheet_names if name not in sheets]

        if missing:
            logger.warning("Sheet(s) not found and skipped: %s", missing)

        selected = {name: sheets[name] for name in present} or sheets
    else:
        selected = sheets

    logger.info("Read %d sheet(s): %s", len(selected), list(selected))

    return pd.concat(selected.values(), ignore_index=True)

def _read_csv(source: str | Path | BinaryIO) -> pd.DataFrame:
    """Read a CSV file keeping identifier columns as text."""

    # Student 1: Fatima Alhajri
    # Responsibility: Reading CSV files.

    dtype = {col: str for col in _TEXT_COLUMNS}
    return pd.read_csv(source, dtype=dtype, encoding_errors="replace")


def load_raw_data(
    path: str | Path,
    sheet_names: list[str] | None = None,
    cache_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load transactions from an Excel or CSV file."""

    # Student 1: Fatima Alhajri
    # Responsibility: Loading and validating data files.

    file_path = resolve_path(path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Data file not found: {file_path}")

    suffix = file_path.suffix.lower()

    if suffix not in SUPPORTED_EXTENSIONS:
        raise DataValidationError(
            f"Unsupported file type '{suffix}'. Please provide a CSV or Excel file."
        )

    try:
        if suffix == ".csv":
            df = _read_csv(file_path)
        else:
            # AI-assisted code: Excel caching.
            cache = resolve_path(cache_path) if cache_path else None

            if cache and cache.is_file() and cache.stat().st_mtime > file_path.stat().st_mtime:
                logger.info("Loading cached copy %s", cache)
                df = _read_csv(cache)
            else:
                logger.info("Reading Excel file %s (this can take a few minutes)...", file_path)
                df = _read_excel_all_sheets(file_path, sheet_names)

                if cache:
                    cache.parent.mkdir(parents=True, exist_ok=True)
                    df.to_csv(cache, index=False)
                    logger.info("Cached concatenated sheets to %s", cache)

    except (ValueError, OSError, pd.errors.ParserError, zipfile.BadZipFile) as exc:
        raise DataValidationError(f"Could not read '{file_path.name}': {exc}") from exc

    logger.info("Loaded %d rows x %d columns from %s", len(df), df.shape[1], file_path.name)

    return df


# AI-assisted code
# Student 1: Fatima Alhajri - review, test and explain: load_uploaded_file
def load_uploaded_file(
    buffer: BinaryIO | bytes, file_name: str, sheet_names: list[str] | None = None
) -> pd.DataFrame:
    """Load data from an in-memory upload (used by the Streamlit app).

    Args:
        buffer: File-like object or raw bytes.
        file_name: Original file name; its extension decides the parser.
        sheet_names: Excel sheets to concatenate (``None`` = all sheets).

    Returns:
        Raw DataFrame.

    Raises:
        DataValidationError: If the type is unsupported, the file is empty or unreadable.
    """
    suffix = Path(file_name).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise DataValidationError(
            f"Unsupported file type '{suffix or 'unknown'}'. Please upload a .csv or .xlsx file."
        )
    data = buffer if isinstance(buffer, bytes) else buffer.read()
    if not data:
        raise DataValidationError("The uploaded file is empty.")

    try:
        stream = io.BytesIO(data)
        df = _read_csv(stream) if suffix == ".csv" else _read_excel_all_sheets(stream, sheet_names)
    except pd.errors.EmptyDataError as exc:
        raise DataValidationError("The uploaded file contains no data.") from exc
    except zipfile.BadZipFile as exc:  # .xlsx files are zip archives
        raise DataValidationError(
            f"'{file_name}' is not a valid Excel file (it may be corrupted or renamed)."
        ) from exc
    except (ValueError, OSError, pd.errors.ParserError, KeyError) as exc:
        raise DataValidationError(f"Could not read '{file_name}': {exc}") from exc

    logger.info("Loaded upload '%s': %d rows x %d columns", file_name, len(df), df.shape[1])
    return df


def standardize_columns(df: pd.DataFrame, mapping: dict[str, list[str]]) -> pd.DataFrame:
    """Rename v1/v2 source columns to the internal schema."""

    # Student 1: Fatima Alhajri
    # Responsibility: Standardizing dataset column names.

    # Compare names case-insensitively and ignore surrounding spaces.
    normalized = {str(col).strip().lower(): col for col in df.columns}
    renames: dict[str, str] = {}

    for internal, aliases in mapping.items():
        for alias in aliases:
            source = normalized.get(alias.strip().lower())
            if source is not None:
                renames[source] = internal
                break

    logger.debug("Column renames: %s", renames)
    return df.rename(columns=renames)


# --------------------------------------------------------------------------- #
# Validate
# --------------------------------------------------------------------------- #
def validate_data(
    df: pd.DataFrame,
    required_columns: list[str],
    cancellation_prefix: str = "C",
    max_unparseable_date_ratio: float = 0.5,
) -> dict[str, Any]:
    """Check that the data is usable and build a validation report."""

    # Student 1: Fatima Alhajri
    # Responsibility: Data validation and validation reporting.

    if df is None or df.empty:
        raise DataValidationError("The dataset is empty - no rows to analyse.")

    missing_cols = [col for col in required_columns if col not in df.columns]

    if missing_cols:
        raise DataValidationError(
            "Missing required column(s): "
            + ", ".join(missing_cols)
            + ". Expected the Online Retail (II) format with columns such as "
            "Invoice, StockCode, Quantity, InvoiceDate, Price, Customer ID."
        )

    dates = pd.to_datetime(df["InvoiceDate"], errors="coerce", format="mixed")
    bad_date_ratio = float(dates.isna().mean())

    if bad_date_ratio > max_unparseable_date_ratio:
        raise DataValidationError(
            f"{bad_date_ratio:.0%} of InvoiceDate values could not be read as dates."
        )

    quantity = pd.to_numeric(df["Quantity"], errors="coerce")
    price = pd.to_numeric(df["Price"], errors="coerce")

    if quantity.isna().all() or price.isna().all():
        raise DataValidationError("Quantity and Price must contain numeric values.")

    invoices = df["Invoice"].astype(str).str.strip()

    report: dict[str, Any] = {
        "n_rows": int(len(df)),
        "n_columns": int(df.shape[1]),
        "columns": list(map(str, df.columns)),
        "missing_values": {str(k): int(v) for k, v in df.isna().sum().items()},
        "n_duplicates": int(df.duplicated().sum()),
        "date_min": str(dates.min()),
        "date_max": str(dates.max()),
        "n_unparseable_dates": int(dates.isna().sum()),
        "n_cancellations": int(invoices.str.upper().str.startswith(cancellation_prefix).sum()),
        "n_non_positive_quantity": int((quantity <= 0).sum()),
        "n_non_positive_price": int((price <= 0).sum()),
        "n_missing_customer_id": int(df["CustomerID"].isna().sum()),
        "n_customers": int(df["CustomerID"].nunique()),
    }

    logger.info(
        "Validation OK: %d rows, %d duplicates, %d cancellations, %d missing customer IDs",
        report["n_rows"], report["n_duplicates"], report["n_cancellations"],
        report["n_missing_customer_id"],
    )

    return report


def load_and_validate(
    config: dict[str, Any], data_path: str | Path | None = None
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load data, standardize columns and validate."""

    # Student 1: Fatima Alhajri
    # Responsibility: Integrating data loading and validation.

    paths, data_cfg = config["paths"], config["data"]

    if data_path is None:
        raw = resolve_path(paths["raw_data"])
        data_path = raw if raw.is_file() else resolve_path(paths["sample_data"])

    df = load_raw_data(data_path, data_cfg.get("sheet_names"), paths.get("cache_file"))

    df = standardize_columns(df, data_cfg["column_mapping"])

    report = validate_data(
        df,
        data_cfg["required_columns"],
        data_cfg.get("cancellation_prefix", "C"),
        data_cfg.get("max_unparseable_date_ratio", 0.5),
    )

    return df, report


# --------------------------------------------------------------------------- #
# Sample creation
# --------------------------------------------------------------------------- #
def create_sample(
    df: pd.DataFrame,
    n_customers: int,
    seed: int,
    output_path: str | Path | None = None,
    missing_id_ratio: float = 0.0,
) -> pd.DataFrame:
    """Build a representative sample of customer transactions."""

    # Student 1: Fatima Alhajri
    # Responsibility: Creating a representative customer data sample.

    if n_customers <= 0:
        raise DataValidationError("n_customers must be a positive integer.")

    rng = np.random.default_rng(seed)
    customers = df["CustomerID"].dropna().unique()
    chosen = rng.choice(customers, size=min(n_customers, len(customers)), replace=False)
    sample = df[df["CustomerID"].isin(chosen)]

    no_id = df[df["CustomerID"].isna()]
    n_extra = min(int(len(sample) * missing_id_ratio), len(no_id))

    if n_extra > 0:
        sample = pd.concat([sample, no_id.sample(n=n_extra, random_state=seed)])

    sample = sample.sort_values("InvoiceDate", kind="stable").reset_index(drop=True)
    logger.info("Sample: %d customers, %d rows", len(chosen), len(sample))

    if output_path is not None:
        out = resolve_path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        sample.to_csv(out, index=False)
        logger.info("Sample written to %s (%.1f MB)", out, out.stat().st_size / 1e6)

    return sample


def main() -> None:
    """Command-line entry point to build the sample from the raw dataset."""

    # Student 1: Fatima Alhajri
    # Responsibility: Running data loading and sample creation.

    parser = argparse.ArgumentParser(description="Load the raw data and build the demo sample.")
    parser.add_argument("--make-sample", action="store_true", help="write the sample CSV")
    parser.add_argument("--config", default=None, help="path to config.yaml")
    parser.add_argument("--n-customers", type=int, default=None)
    args = parser.parse_args()

    config = load_config(args.config)
    raw_path = resolve_path(config["paths"]["raw_data"])

    df, report = load_and_validate(config, raw_path)

    print(f"Loaded {report['n_rows']:,} rows, {report['n_customers']:,} customers "
          f"({report['date_min']} -> {report['date_max']})")

    if args.make_sample:
        sample_cfg = config["sample"]
        create_sample(
            df,
            n_customers=args.n_customers or sample_cfg["n_customers"],
            seed=sample_cfg["seed"],
            output_path=config["paths"]["sample_data"],
            missing_id_ratio=sample_cfg.get("missing_id_ratio", 0.0),
        )
        print(f"Sample written to {config['paths']['sample_data']}")


if __name__ == "__main__":
    main()

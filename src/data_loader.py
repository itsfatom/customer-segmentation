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
    """Read the requested sheets (or all sheets) and stack them into one frame."""
    # TODO (Student 1: Fatima Alhajri): Implement _read_excel_all_sheets using the documented interface.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


def _read_csv(source: str | Path | BinaryIO) -> pd.DataFrame:
    """Read a CSV file keeping identifier columns as text."""
    # TODO (Student 1: Fatima Alhajri): Implement _read_csv using the documented interface.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


def load_raw_data(
    path: str | Path,
    sheet_names: list[str] | None = None,
    cache_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load the transactions from an ``.xlsx`` (all sheets) or ``.csv`` file.

    Reading the 45 MB Excel file takes minutes, so the concatenated sheets are
    cached as CSV. The cache is reused while it is newer than the Excel file.

    Args:
        path: Path to the data file.
        sheet_names: Excel sheets to concatenate (``None`` = all sheets).
        cache_path: Optional CSV cache location for Excel input.

    Returns:
        Raw DataFrame with the original column names.

    Raises:
        FileNotFoundError: If ``path`` does not exist.
        DataValidationError: If the extension is unsupported or the file cannot be parsed.
    """
    # TODO (Student 1: Fatima Alhajri): Resolve and validate the path and file extension; begin try/CSV branch. Remove this guard and restore the try/if structure.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")
    try:
        if suffix == ".csv":
            # TODO (Student 1: Fatima Alhajri): Read CSV using the reader and assign df.
            raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")
        else:
            # AI-assisted reference code (see original project disclosure).
            # Student 1: Fatima Alhajri - review, test and explain: Excel caching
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

    # TODO (Student 1: Fatima Alhajri): Log loaded dimensions and return df.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


# AI-assisted reference code (see original project disclosure).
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
    """Rename v1/v2 source columns to the internal schema.

    Args:
        df: Raw DataFrame.
        mapping: ``{internal_name: [accepted source names]}`` from the config.

    Returns:
        A copy of ``df`` with internal column names. Unknown columns are kept.
    """
    # Compare names case-insensitively and ignore surrounding spaces.
    # TODO (Student 1: Fatima Alhajri): Implement standardize_columns using the documented interface.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


# --------------------------------------------------------------------------- #
# Validate
# --------------------------------------------------------------------------- #
def validate_data(
    df: pd.DataFrame,
    required_columns: list[str],
    cancellation_prefix: str = "C",
    max_unparseable_date_ratio: float = 0.5,
) -> dict[str, Any]:
    """Check that the data is usable and build a validation report.

    The function does not modify ``df``; it only inspects it.

    Args:
        df: DataFrame with internal column names.
        required_columns: Columns that must be present.
        cancellation_prefix: Invoice prefix that marks a cancellation.
        max_unparseable_date_ratio: Maximum share of dates allowed to fail parsing.

    Returns:
        Report dictionary with row count, columns, missing values per column,
        duplicate count, date range, cancellations and negative quantities/prices.

    Raises:
        DataValidationError: If the frame is empty, columns are missing, or
            dates/numbers cannot be parsed.
    """
    # TODO (Student 1: Fatima Alhajri): Implement validate_data using the documented interface.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


def load_and_validate(
    config: dict[str, Any], data_path: str | Path | None = None
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Convenience wrapper: load a file, standardize columns and validate.

    Args:
        config: Project configuration.
        data_path: File to load; defaults to the raw path, then the sample path.

    Returns:
        Tuple of (standardized DataFrame, validation report).
    """
    # TODO (Student 1: Fatima Alhajri): Implement load_and_validate using the documented interface.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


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
    """Build a small, realistic sample by keeping *all* rows of random customers.

    Sampling whole customers (instead of random rows) keeps each customer's
    purchase history intact, so Recency/Frequency/Monetary remain meaningful.
    A few rows without Customer ID are added so the cleaning step can be demoed.

    Args:
        df: Standardized DataFrame (internal column names).
        n_customers: Number of distinct customers to keep.
        seed: Random seed for reproducibility.
        output_path: If given, the sample is written there as CSV.
        missing_id_ratio: Extra rows without Customer ID, as a share of the sample size.

    Returns:
        The sampled DataFrame.

    Raises:
        DataValidationError: If ``n_customers`` is not positive.
    """
    # TODO (Student 1: Fatima Alhajri): Implement create_sample using the documented interface.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


def main() -> None:
    """Command-line entry point to build the sample from the raw dataset."""
    # TODO (Student 1: Fatima Alhajri): Implement main using the documented interface.
    raise NotImplementedError("Student 1: Fatima Alhajri - implement this section")


if __name__ == "__main__":
    main()

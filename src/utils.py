# Assigned owner: Student 1 - Fatima Alhajri.
# Starter revision: TODO blocks are incomplete; retained code is reference scaffolding or AI-assisted as marked.

"""Shared utilities: configuration loading, logging and custom exceptions."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

# Project root = parent of the src/ folder. Used to resolve relative paths so the
# code works no matter which directory it is started from (CLI, Streamlit, pytest).
PROJECT_ROOT: Path = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_PATH: Path = PROJECT_ROOT / "config.yaml"

# All project loggers live under this namespace so handlers are configured once.
LOGGER_NAMESPACE = "segmentation"
_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"


# --------------------------------------------------------------------------- #
# Custom exceptions
# --------------------------------------------------------------------------- #
# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: SegmentationError
class SegmentationError(Exception):
    """Base class for all project-specific errors."""


# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: ConfigError
class ConfigError(SegmentationError):
    """Raised when the configuration file is missing or invalid."""


# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: DataValidationError
class DataValidationError(SegmentationError):
    """Raised when input data is unusable (missing columns, empty, bad dates...)."""


# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: InsufficientDataError
class InsufficientDataError(SegmentationError):
    """Raised when there are too few customers to run clustering."""


# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
_REQUIRED_CONFIG_SECTIONS = ("paths", "data", "cleaning", "model")


# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: load_config
def load_config(path: str | Path | None = None) -> dict[str, Any]:
    """Load and minimally validate the YAML configuration file.

    Args:
        path: Path to the YAML file. Defaults to ``config.yaml`` in the project root.

    Returns:
        The configuration as a nested dictionary.

    Raises:
        ConfigError: If the file does not exist, is not valid YAML, or lacks a
            required top-level section.
    """
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH
    if not config_path.is_file():
        raise ConfigError(f"Configuration file not found: {config_path}")

    try:
        with config_path.open("r", encoding="utf-8") as handle:
            config = yaml.safe_load(handle)
    except yaml.YAMLError as exc:
        raise ConfigError(f"Configuration file is not valid YAML: {exc}") from exc

    if not isinstance(config, dict):
        raise ConfigError("Configuration file must contain a YAML mapping at top level.")

    missing = [s for s in _REQUIRED_CONFIG_SECTIONS if s not in config]
    if missing:
        raise ConfigError(f"Configuration is missing section(s): {', '.join(missing)}")
    return config


# Shared bootstrap retained from the original project.
# Student 1: Fatima Alhajri - course-level path resolution retained for import-time logging; review and test.
def resolve_path(relative: str | Path) -> Path:
    """Turn a path from the config into an absolute path under the project root.

    Args:
        relative: A relative (or absolute) path.

    Returns:
        Absolute ``Path``.
    """
    candidate = Path(relative)
    return candidate if candidate.is_absolute() else PROJECT_ROOT / candidate


# --------------------------------------------------------------------------- #
# Logging
# --------------------------------------------------------------------------- #
# AI-assisted reference code (see original project disclosure).
# Student 1: Fatima Alhajri - review, test and explain: setup_logging
def setup_logging(log_file: str | Path | None = None, level: str = "INFO") -> None:
    """Configure console + file logging for the whole project (idempotent).

    Args:
        log_file: Log file path (relative paths are resolved from the project root).
            If ``None``, the path from ``config.yaml`` is used, falling back to
            console-only logging when the config cannot be read.
        level: Logging level name, e.g. ``"INFO"`` or ``"DEBUG"``.
    """
    root = logging.getLogger(LOGGER_NAMESPACE)
    if root.handlers:  # already configured -> avoid duplicated log lines
        return

    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.propagate = False
    formatter = logging.Formatter(_LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)

    if log_file is None:
        try:
            log_file = load_config()["paths"]["log_file"]
        except (ConfigError, KeyError):
            log_file = None

    if log_file is not None:
        log_path = resolve_path(log_file)
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_path, encoding="utf-8")
            file_handler.setFormatter(formatter)
            root.addHandler(file_handler)
        except OSError as exc:  # e.g. read-only file system -> keep console logging
            root.warning("Could not open log file %s: %s", log_path, exc)


# Shared bootstrap retained from the original project.
# Student 1: Fatima Alhajri - basic logger bootstrap retained for imports; review and test.
def get_logger(name: str) -> logging.Logger:
    """Return a project logger that writes to the console and ``logs/app.log``.

    Args:
        name: Usually ``__name__`` of the calling module.

    Returns:
        A configured ``logging.Logger``.
    """
    setup_logging()
    short_name = name.split(".")[-1]
    return logging.getLogger(f"{LOGGER_NAMESPACE}.{short_name}")

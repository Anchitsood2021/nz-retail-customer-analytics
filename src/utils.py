"""Shared paths, configuration, logging and deterministic file utilities."""
from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]


def load_config() -> dict[str, Any]:
    """Read the versioned configuration relative to this file, not the shell."""
    with (ROOT / "config/config.yaml").open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def configure_logging() -> None:
    """Log to the console and an ignored run log using UTF-8."""
    (ROOT / "logs").mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", handlers=[
        logging.StreamHandler(), logging.FileHandler(ROOT / "logs/pipeline.log", mode="w", encoding="utf-8")
    ], force=True)


def write_json(path: Path, value: Any) -> None:
    """Save structured evidence with stable key ordering."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True, default=str) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    """Return a content hash, excluding operating-system file metadata."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(frame: pd.DataFrame, path: Path) -> None:
    """Use ISO dates in interchange files; reports display dd/mm/yyyy."""
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, lineterminator="\n", date_format="%Y-%m-%d", float_format="%.10f")


def rounded_percent(amount: pd.Series, percent: pd.Series | int) -> pd.Series:
    """Round integer cents half away from zero; returns exactly reverse sales."""
    magnitude = (amount.abs() * percent + 50) // 100
    return magnitude.where(amount >= 0, -magnitude).astype("int64")

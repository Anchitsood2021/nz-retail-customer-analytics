"""Rebuild and verify only the owned Project 1 SQL Server database."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from src.analysis import rfm
from src.cleaning import clean
from src.generation import generate
from src.ingestion import load_benchmarks
from src.utils import configure_logging, load_config
from src.warehouse import render_sql, run_sqlserver


def main() -> None:
    """Regenerate inputs, execute T-SQL and compare every monetary value."""
    configure_logging()
    config = load_config()
    dimensions, raw = generate(config, load_benchmarks())
    dimensions['security_user_region'] = pd.read_csv(Path(__file__).resolve().parents[1] / 'data/processed/security_user_region.csv')
    fact, _, _ = clean(raw, dimensions, config)
    scored = rfm(fact, dimensions['dim_customer'], config['end_date'], config['rfm_window_days'])
    render_sql(dimensions, config)
    print(run_sqlserver(dimensions, raw, fact, scored, config))


if __name__ == '__main__':
    main()

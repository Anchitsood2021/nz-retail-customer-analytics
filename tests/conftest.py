"""Small deterministic fixtures keep unit tests fast and independent of downloads."""
import pytest

from src.cleaning import clean
from src.generation import generate
from src.ingestion import load_benchmarks
from src.utils import load_config


@pytest.fixture(scope="session")
def example():
    config = load_config()
    config.update(orders=800, customers=200, duplicates_to_inject=10, invalid_rows_to_inject=8)
    dims, raw = generate(config, load_benchmarks())
    fact, rejected, audit = clean(raw, dims, config)
    return config, dims, raw, fact, rejected, audit

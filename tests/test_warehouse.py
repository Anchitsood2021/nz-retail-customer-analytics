"""Independent SQL calculations must agree at row and business-rule levels."""
from src.analysis import calculate_scopes, rfm
from src.warehouse import build_duckdb, verify_duckdb


def test_sql_matches_pandas_on_small_independent_fixture(example, tmp_path):
    config, dims, raw, fact, rejected, audit = example
    database = build_duckdb(dims, raw, tmp_path / "retail.duckdb")
    result = verify_duckdb(database, fact, rfm(fact, dims["dim_customer"], config["end_date"]), calculate_scopes(fact, config), config)
    assert result["ledger_rows_matched"] == len(fact)
    invalid = database.execute("SELECT COUNT(*) FROM vw_staging WHERE is_valid=0").fetchone()[0]
    assert invalid == len(rejected)
    database.close()

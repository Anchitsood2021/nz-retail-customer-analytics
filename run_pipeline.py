"""One command builds the synthetic retailer, both SQL scripts and evidence."""
from __future__ import annotations

import argparse
import importlib.metadata
import logging
import platform
import subprocess
import sys
import time

import pandas as pd

from src.analysis import bootstrap_order_values, calculate_scopes, rfm
from src.cleaning import clean
from src.generation import generate
from src.ingestion import download_originals, load_benchmarks
from src.reporting import create_reports
from src.utils import ROOT, configure_logging, load_config, sha256, write_csv, write_json
from src.warehouse import build_duckdb, render_sql, run_sqlserver, verify_duckdb


def main() -> None:
    """Run all automated data stages; optional native SQL Server uses Windows auth."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Re-download and verify the pinned original Stats NZ archives")
    parser.add_argument("--sqlserver", action="store_true", help="Also build and verify the owned local SQL Server database")
    parser.add_argument("--skip-tests", action="store_true", help="Developer iteration only; final verification always runs tests")
    parser.add_argument("--rebuild-powerbi", action="store_true", help="Regenerate the supplied report, replacing local visual/model edits")
    args = parser.parse_args()
    start = time.perf_counter()
    configure_logging()
    config = load_config()
    if args.download:
        download_originals()
    benchmarks = load_benchmarks()
    dimensions, raw = generate(config, benchmarks)
    security = [{"user_upn": f"manager.region{region:02d}@example.com", "region_key": region} for region in range(1, 17)]
    security += [{"user_upn": "portfolio.admin@example.com", "region_key": region} for region in range(1, 17)]
    dimensions["security_user_region"] = pd.DataFrame(security)
    fact, quarantine, quality = clean(raw, dimensions, config)
    logging.info("Rows: raw=%s, duplicate=%s, quarantine=%s, clean=%s", quality["raw_rows"], quality["exact_duplicates_removed"], quality["quarantined_rows"], quality["clean_rows"])
    processed = ROOT / "data/processed"
    write_csv(raw, ROOT / "data/raw/transactions.csv")
    write_csv(quarantine, processed / "quarantine.csv")
    for name, frame in dimensions.items():
        write_csv(frame, processed / f"{name}.csv")
    write_csv(fact, processed / "fact_sales.csv")
    # Small committed sample contains complete sale/return histories for 100 orders.
    write_csv(raw.loc[raw.order_id <= 100], ROOT / "data/sample/transactions_sample.csv")
    scored = rfm(fact, dimensions["dim_customer"], config["end_date"], config["rfm_window_days"])
    write_csv(scored, processed / "rfm_customer.csv")
    scopes = calculate_scopes(fact, config)
    statistics = bootstrap_order_values(fact, config["seed"])
    render_sql(dimensions, config)
    database = build_duckdb(dimensions, raw, processed / "retail.duckdb")
    verification = verify_duckdb(database, fact, scored, scopes, config)
    write_csv(database.execute("SELECT * FROM vw_monthly_performance ORDER BY month_start").df(), ROOT / "reports/sql_monthly_performance.csv")
    database.close()
    if args.sqlserver:
        verification["sqlserver"] = run_sqlserver(dimensions, raw, fact, scored, config)
    insights = create_reports(fact, dimensions, scored, benchmarks, scopes, statistics)
    write_json(ROOT / "reports/quality.json", quality)
    # These builders are versioned report/model authors, imported after data exists.
    from src.powerbi import build_powerbi
    from src.documentation import build_documentation, write_verification
    build_powerbi(dimensions, fact, scored, config, rebuild=args.rebuild_powerbi)
    build_documentation(dimensions, fact, scored, quality, scopes, insights, statistics, config)
    from src.study import build_study_pdf
    build_study_pdf()
    packages = {name: importlib.metadata.version(name) for name in ["numpy", "pandas", "duckdb", "SQLAlchemy", "matplotlib", "pytest", "holidays", "pyodbc"]}
    verification.update({"os": platform.platform(), "python": sys.version, "packages": packages,
                         "config_sha256": sha256(ROOT / "config/config.yaml"), "fact_sha256": sha256(processed / "fact_sales.csv"),
                         "row_counts": {**{name: len(frame) for name, frame in dimensions.items()}, "fact_sales": len(fact), "rfm_customer": len(scored)},
                         "quality": quality, "elapsed_before_tests_seconds": round(time.perf_counter() - start, 3)})
    if args.skip_tests:
        verification["pytest"] = {"status": "SKIPPED - developer iteration"}
    else:
        result = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        verification["pytest"] = {"exit_code": result.returncode, "output": result.stdout + result.stderr}
        logging.info("Tests:\n%s", result.stdout.strip())
        if result.returncode:
            write_json(ROOT / "reports/verification.json", verification)
            raise RuntimeError(result.stdout + result.stderr)
    write_json(ROOT / "reports/verification.json", verification)
    write_verification(verification)
    logging.info("All-data KPIs: %s", scopes["All data"])
    logging.info("Independent SQL verification: %s ledger rows; %s RFM rows; %s KPI scopes", len(fact), len(scored), len(scopes))
    logging.info("Completed in %.2f seconds. Power BI interaction checks are recorded separately.", time.perf_counter() - start)


if __name__ == "__main__":
    main()

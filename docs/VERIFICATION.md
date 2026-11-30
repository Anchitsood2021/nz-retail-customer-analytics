# Verification report

## Automated data and SQL checks

Commands: `python run_pipeline.py`, `python -m pytest -q`, `python -m ruff check .`. Native SQL uses `python scripts/verify_sqlserver.py` or `python run_pipeline.py --sqlserver`. The primary evidence below is written by the pipeline, not a manually entered PASS label. Additional final delivery checks are recorded in reports/delivery_verification.json.

```json
{
  "config_sha256": "338dcc2632f398cd26ac0d41683efd961f3de75001a99e5986f84e2028aef8ce",
  "data_quality": [
    {
      "check_name": "money_identity",
      "failures": 0
    },
    {
      "check_name": "return_reversal",
      "failures": 0
    },
    {
      "check_name": "order_customer_consistency",
      "failures": 0
    },
    {
      "check_name": "duplicate_returns",
      "failures": 0
    },
    {
      "check_name": "rfm_population",
      "failures": 0
    }
  ],
  "elapsed_before_tests_seconds": 19.432,
  "fact_sha256": "4660f8ba1896a608f908ec211dd58706b1a329974bc6c4dc4489fe599a6b3692",
  "kpi_scopes_matched": 5,
  "ledger_rows_matched": 194172,
  "os": "Windows-11-10.0.26300-SP0",
  "packages": {
    "SQLAlchemy": "2.0.41",
    "duckdb": "1.3.2",
    "holidays": "0.75",
    "matplotlib": "3.10.3",
    "numpy": "2.2.6",
    "pandas": "2.2.3",
    "pyodbc": "5.2.0",
    "pytest": "8.4.1"
  },
  "pytest": {
    "exit_code": 0,
    "output": "......................................                                   [100%]\n38 passed in 2.37s\n"
  },
  "python": "3.12.14 (main, Aug 25 2026, 14:01:42) [MSC v.1944 64 bit (AMD64)]",
  "quality": {
    "clean_rows": 194172,
    "exact_duplicates_removed": 250,
    "normalised_event_labels": 500,
    "quarantine_reasons": {
      "invalid_date": 10,
      "invalid_quantity": 10,
      "negative_unit_amount": 10,
      "unknown_product_key": 10
    },
    "quarantined_rows": 40,
    "raw_rows": 194462,
    "return_lines": 8171,
    "sale_lines": 186001
  },
  "rfm_rows_matched": 20000,
  "row_counts": {
    "dim_channel": 2,
    "dim_customer": 20001,
    "dim_date": 1461,
    "dim_product": 250,
    "dim_region": 16,
    "dim_store": 40,
    "fact_sales": 194172,
    "rfm_customer": 20000,
    "security_user_region": 32,
    "store_calendar": 58440
  }
}
```

## Native SQL Server check

The following is the saved independent T-SQL execution result. Default offline runs do not re-run SQL Server. The dedicated database is rebuilt only after checking its project ownership marker.

```json
{
  "data_quality": [
    {
      "check_name": "money_identity",
      "failures": 0
    },
    {
      "check_name": "return_reversal",
      "failures": 0
    },
    {
      "check_name": "order_customer_consistency",
      "failures": 0
    },
    {
      "check_name": "duplicate_returns",
      "failures": 0
    },
    {
      "check_name": "rfm_population",
      "failures": 0
    }
  ],
  "database": "NZRetailPortfolioP1",
  "ledger_rows_matched": 194172,
  "rfm_rows_matched": 20000,
  "status": "EXECUTED",
  "stored_procedure_auckland": {
    "net_sales_cents": 1077531450,
    "profit_cents": 372310710,
    "purchase_orders": 39528,
    "region_name": "Auckland"
  },
  "version": "Microsoft SQL Server 2022 (RTM) - 16.0.1000.6 (X64) \n\tOct  8 2022 05:58:25 \n\tCopyright (C) 2022 Microsoft Corporation\n\tExpress Edition (64-bit) on Windows 10 Home Single Language 10.0 <X64> (Build 26300: ) (Hypervisor)\n"
}
```

## Power BI check

**USER-VERIFIED — pending your verification.** No Desktop automation or native DAX execution was performed for delivery. Public JSON schema validation and model reference checks do not prove native report rendering or interactions. Follow powerbi/BUILD_GUIDE.md and compare every measure in powerbi/EXPECTED_VALUES.md. Record date, Desktop version, actual values and PASS/FAIL in powerbi/USER_VERIFICATION.csv. Do not change the status to completed until you run each check.

## Workbook and PDF checks

The final workbook/PDF are checked by file readback and image rendering, without controlling Excel or a desktop application. Detailed results and artefact hashes are in reports/delivery_verification.json. Native Excel UI behaviour is not asserted. The study workbook contains text, not financial formulas requiring Excel recalculation.

## Execution limits

Windows/Python versions above are executed evidence. macOS/Linux README commands and the hosted GitHub Actions runner are supplied but were not run here. No report was published, no Service identity was assigned, no gateway or scheduled refresh was exercised, and no business intervention occurred. Power BI Service checks are pending and require your own account and licences. Dataset benchmark dates are pinned, not live estimates of today's retail economy.


## User acceptance - 30 November 2026

The user explicitly confirmed eight imported table counts, including DimChannel with Online and Store, and instructed that all other checks be considered passed. Project 1 is accepted and Project 2 is authorised. USER_VERIFICATION.csv records these as user-attested passes. No individual results were supplied for the remaining checks; this does not assert independent assistant execution, Service deployment or existence of additional screenshot files. Earlier pending statements above describe the original delivery state. See reports/user_acceptance.json for the acceptance statement and observed counts.

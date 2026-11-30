# NZ Retail Sales & Customer Performance Analytics

[Full project ZIP, data and checksums](https://github.com/Anchitsood2021/nz-retail-customer-analytics/releases/tag/v1.0.0) · [Publication contents](docs/PUBLICATION.md)

A reproducible portfolio that turns a fictional NZ retailer's transactions into reconciled sales, margin and customer decisions.

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB) ![SQL Server](https://img.shields.io/badge/SQL-T--SQL%20%2B%20DuckDB-183153) ![Power BI](https://img.shields.io/badge/Power%20BI-PBIP-F2C811) ![Code licence](https://img.shields.io/badge/Code-MIT-007F86)

**Project 1 of 5 · Data Analyst · Auckland focus.** Harbour Retail, its stores and its customers are fictional. Only the Stats NZ aggregate benchmarks are real. No realised revenue uplift or commercial deployment is claimed.

## The business question

Where are sales and margin concentrated, how is comparable performance changing, and which customer groups warrant a carefully governed retention investigation? The commercial director needs an executive view; regional managers need operational detail with appropriate security; CRM needs explainable segmentation.

| Verified baseline | Value |
|---|---:|
|Purchase orders|100,000|
|Clean event lines|194,172|
|Net sales, excluding GST|NZ$27,248,221.10|
|Gross profit|NZ$9,389,641.66|
|Gross margin|34.46%|
|Auckland sales share|39.55%|
|Comparable FY2027 YTD growth|2.59%|
|Registered RFM population|20,000|

Period: **01/04/2023–30/09/2026**. Financial year: 1 April–31 March, labelled by ending year. All currency is NZD; taxable lines use 15% GST. Read the [stakeholder brief](reports/INSIGHT_REPORT.md) for actions and limitations.

## Architecture

```mermaid
flowchart LR
  A[Stats NZ pinned aggregates] --> B[Seeded Python generator]
  B --> C[Raw transactions and dimensions]
  C --> D[Validation and quarantine]
  C --> E[T-SQL / DuckDB staging and transforms]
  D --> F[Independent row-level reconciliation]
  E --> F
  F --> G[Star schema and fixed RFM]
  G --> H[Power BI PBIP / M / DAX / RLS]
  F --> I[Figures, expected values and tests]
  I --> J[Documentation and interview guide]
```

Primary stack: Python/pandas/NumPy, T-SQL/SQLAlchemy and Power BI. DuckDB is the server-free verification path. Development utilities provide linting, schema validation and study-file generation; no ML/Fabric service is needed for this analyst project.

## Quick start: Windows

Install **64-bit Python 3.12** if needed, extract the ZIP and open PowerShell in this folder. Dependency download time depends on your connection; the pipeline itself is designed for a short local run. Power BI verification is a separate learning task and will take longer than ten minutes.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_pipeline.py
```

No activation or execution-policy change is required. The one pipeline command rebuilds data, SQL scripts, DuckDB, analyses, figures, current dictionaries/expected values, the study PDF and tests. It uses frozen benchmark extracts and needs no network after installation. The reviewed Excel bank and authored narrative documents are versioned study assets supplied with the repository.

Then open `powerbi/NZRetail.pbip` yourself. The pipeline updates its local DataFolder parameter. Follow [BUILD_GUIDE](powerbi/BUILD_GUIDE.md). The user accepted Project 1 on 30/11/2026 after explicitly confirming all eight main table counts and accepting the remaining checks as passed. [User acceptance](reports/user_acceptance.json) and [the checklist](powerbi/USER_VERIFICATION.csv) distinguish these confirmations from checks accepted without individual observations. No assistant Desktop or Service execution is claimed.

## macOS or Linux data workflow

Python 3.12 and standard build prerequisites must be available. These platform commands are provided but were not executed in this Windows delivery.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_pipeline.py
```

Default execution uses DuckDB and never imports pyodbc. The locked pyodbc package may require an ODBC development/runtime library if a binary wheel is unavailable. Power BI Desktop requires Windows; review data/SQL here and perform native report checks on Windows. No SQL Server installation is required for the default path.

## Optional native SQL Server

Install/start SQL Server Express or Developer and Microsoft ODBC Driver 17 for SQL Server. The verified instance is `.\SQLEXPRESS`, using Windows authentication. The pipeline creates/rebuilds only **NZRetailPortfolioP1**, guarded by a project ownership marker; it rejects a nonempty unowned database. Review sql/tsql/01_ddl.sql before changing the database setting.

```powershell
$env:SQLSERVER_SERVER = '.\SQLEXPRESS'
$env:SQLSERVER_DRIVER = 'ODBC Driver 17 for SQL Server'
.\.venv\Scripts\python.exe run_pipeline.py --sqlserver
```

The .env.example is documentation; it is not automatically loaded. Set environment variables explicitly. Native SQL Server was executed and reconciled in this delivery; see [verification](docs/VERIFICATION.md). SQL files define/transform tables; Python performs the CSV loads.

## Options and checks

- `python run_pipeline.py --download`: retrieve the pinned original Stats NZ archives and verify hashes. A source revision fails visibly.
- `python run_pipeline.py --rebuild-powerbi`: regenerate the supplied PBIP, replacing local report/model edits. Normal runs preserve those edits and only repair the folder parameter.
- `python -m pytest -q`: repeat automated tests after a pipeline run.
- `python -m ruff check .`: lint the repository.
- `python scripts/verify_exercises.py`: execute the SQL/Python interview solutions.
- `python scripts/package_project.py`: package a ZIP and hash manifest after checks.

The [verification report](docs/VERIFICATION.md) records actual environment/output, with [delivery checks](reports/delivery_verification.json) for final artefacts and clean-state reproduction. The current publication checks report **38 passed, 1 expected failure** for unpublished Microsoft schema versions used by the saved Desktop report; [publication details](docs/PUBLICATION.md#publication-verification) explain the exact coverage. CI is configured in .github/workflows/ci.yml; inspect Actions for hosted results.

## Report previews

These are **Python-rendered data previews, not Power BI screenshots**. Native screenshots require completing the [user checklist](powerbi/USER_VERIFICATION.csv).

![Monthly synthetic sales and profit](reports/figures/monthly_sales_profit.png)
![Synthetic category margins](reports/figures/category_margin.png)

The report includes executive, regional operations, customer snapshot, drill-through and tooltip pages, a custom theme, bookmarks, field parameters and regional RLS rules. [Wireframes and model](powerbi/BUILD_GUIDE.md) show their purpose and exact build steps. Every headline measure has an [expected value](powerbi/EXPECTED_VALUES.md).

## Repository map

| Folder/file | Purpose |
|---|---|
|run_pipeline.py; config/|One-command orchestration, seed, source manifests|
|src/|Typed production generation, ingestion, cleaning, analysis, SQL/report builders|
|data/sample/|Licensed frozen benchmark extracts and 100 complete sample orders|
|data/raw/; data/processed/|Generated inputs/outputs, ignored by Git; included where useful in delivery ZIP|
|sql/tsql/; sql/duckdb/|DDL, staging, transformation, analysis and quality SQL|
|notebooks/|Numbered read-only exploration narrative; no production logic|
|powerbi/|Native PBIP/PBIR/BIM, complete M/DAX, theme, build and verification guides|
|tests/; .github/workflows/|Business invariants, independent SQL comparison, schemas and CI|
|reports/|Actual metrics, figures, reconciliation and quality evidence|
|docs/|Dictionary, method, ethics, explanation, learning, research and publishing guides|
|outputs/project1/|Excel interview bank and matching PDF study guide|

## Sources, assumptions and ethics

[RTS September 2026 quarter](https://www.stats.govt.nz/information-releases/retail-trade-survey-september-2026-quarter/) and [ECT October 2026](https://www.stats.govt.nz/information-releases/electronic-card-transactions-october-2026/) provide the benchmarks; the project uses observations only through September. Source: Stats NZ; adapted under [CC BY 4.0 / Stats NZ terms](https://www.stats.govt.nz/about-us/copyright/). No endorsement implied. Full lineage, archive sizes and hashes are in config/sources.json; licence separation is in THIRD_PARTY_NOTICES.md.

ECT is GST-inclusive card spending; RTS is GST-exclusive retail trade with different coverage. The generator's benchmark fit is not independent predictive validation. RFM thresholds, cost ratios and customer behaviour are assumptions. No personal data or ethnicity is inferred. Read [methodology](docs/METHODOLOGY.md), [quality](docs/DATA_QUALITY.md) and [NZ ethics/privacy](docs/ETHICS_PRIVACY.md).

## Skills and next steps

The [dated job-ad sample](docs/RESEARCH.md) maps SQL, Power BI/DAX/M, data quality, customer insights and stakeholder communication to this work. It includes Auckland Foodstuffs, Intellihub and DB Breweries roles, with senior/public-sector comparators. It is not a labour-market census or hiring guarantee; Tableau/NLP/Fabric requirements in other ads are not claimed as demonstrated here.

First complete native report checks, then consider partial-return/cohort logic and incremental ingestion while preserving the verified baseline. Project 2 requires explicit approval.

Study with [EXPLAIN_THIS_PROJECT](docs/EXPLAIN_THIS_PROJECT.md), [learning notes](docs/LEARNING_NOTES.md), the 66-question Excel/PDF bank, [GitHub publishing](docs/GITHUB_PUBLISHING.md) and [CV/LinkedIn material](docs/CV_LINKEDIN.md).

## Author

Anchit — developing an Auckland-focused analytics portfolio, building on three years of Excel reporting, intermediate SQL, basic Python and .NET. This is an AI-assisted portfolio build; personally run and understand it before making first-person interview claims. Add your preferred professional profile and contact links before publishing.

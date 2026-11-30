# Code and file walkthrough

Read this alongside EXPLAIN_THIS_PROJECT.md. Line numbers below refer to this generated version. Production logic is in src, and notebooks only consume its outputs.

## src/__init__.py

Reproducible NZ retail analytics: all business logic lives in this package.

| Function/class | Line | Purpose |
|---|---|---|


## src/analysis.py

Independent pandas calculations, RFM rules and observational statistics.

| Function/class | Line | Purpose |
|---|---|---|
| kpis | 10 | Use event-period accounting; returns reduce revenue when they occur. |
| rfm | 30 | Score all registered customers with explicit, tie-safe business bands.  Recency uses the most recent purchase in all history. Frequency and monetary value use the last 365 inclusive dates. Net monetary value is not clipped. |
| scope_definitions | 63 | Explicit comparable periods prevent full-year versus YTD comparisons. |
| calculate_scopes | 74 | Compute metrics on each acceptance-test slice with pandas only. |
| bootstrap_order_values | 85 | Customer-cluster bootstrap for the online-minus-store sale-order mean.  Known customers are sampling clusters. Guest orders each form their own cluster. This estimates sampling variability in a synthetic observational comparison; it does not estimate the causal effect of changing channel. Returns are excluded here so the statistic is purchase basket value. |

## src/cleaning.py

Normalise source records, reject ambiguous duplicates and quarantine defects.

| Function/class | Line | Purpose |
|---|---|---|
| clean | 13 | Return a clean fact, quarantined rows with reasons, and a count audit. |

## src/documentation.py

Generate documentation whose numbers and schemas must follow the actual run.

| Function/class | Line | Purpose |
|---|---|---|
| save | 13 | Write a UTF-8 document with stable newlines. |
| table | 85 | Create a compact Markdown table, escaping pipes and line breaks. |
| build_documentation | 92 | Build current data dictionary, acceptance numbers and stakeholder findings. |
| write_verification | 195 | Record actual machine execution separately from pending native UI checks. |

## src/generation.py

Generate a fictional retailer; only benchmark aggregates are real NZ data.

| Function/class | Line | Purpose |
|---|---|---|
| make_calendar | 17 | Keep complete fiscal years, national dates and store-specific holidays. |
| generate | 43 | Create heterogeneous purchasing, seasonality, discounts and full-line returns.  Each known customer belongs to one sales region. Online orders are fulfilled within that region. Guests have key zero and are excluded from customer KPIs. |
| monetary_columns | 143 | Calculate the ledger using integer cents, including symmetric returns. |

## src/ingestion.py

Verify frozen public-data extracts and optionally re-download their originals.

| Function/class | Line | Purpose |
|---|---|---|
| extract_benchmarks | 18 | Select explicitly named actual series, retaining units and source IDs. |
| freeze_extracts | 55 | Create the reviewed, small source snapshot and record content hashes. |
| load_benchmarks | 66 | Fail clearly if a committed input is missing or has changed. |
| download_originals | 81 | Download pinned releases with TLS, timeouts and SHA-256 checks.  A changed historic release is an explicit failure, never a silent new input. Files inside ZIPs are read in memory; archive paths are not extracted to disk. |

## src/pbir_validation.py

Check PBIR loader contracts that permissive per-file JSON schemas miss.

| Function/class | Line | Purpose |
|---|---|---|
| validate_report_package | 10 | Require a supported definition version and discoverable, linked report pages.  definition.pbir's 4.0 connection-wrapper version is not the same version as definition/version.json. Microsoft's shipped PBIR sample uses 2.0.0 for the latter. Schema versionMetadata/1.0.0 checks only a numeric string pattern; passing that schema does not establish Desktop compatibility. This checks files only. Native Desktop loading remains user verification. |

## src/powerbi.py

Author a native PBIP using documented TMSL and schema-checked PBIR files.

| Function/class | Line | Purpose |
|---|---|---|
| measures | 22 | Each definition carries its plain-English explanation into the model. |
| m_query | 52 | Use explicit types and a parameterised local folder or SQL Server source. |
| build_model | 70 | Build a single-direction star with explicit regional security filters. |
| literal | 129 | Encode Power BI formatting literals using the public expression schema. |
| field | 140 | Reference a model field without relying on visual display names. |
| projection | 145 | Create a semantic-query projection for one visual field well. |
| visual | 150 | Give each visual a unique name, readable title, alt text and tab order. |
| build_report | 160 | Create executive, operational, customer, drill-through and tooltip pages. |
| build_powerbi | 229 | Preserve user report edits by default; only refresh the local data-folder parameter. |

## src/reporting.py

Write numeric evidence, benchmark comparisons and reproducible static figures.

| Function/class | Line | Purpose |
|---|---|---|
| create_reports | 18 | Calculate conclusions from data and save charts with honest source labels. |

## src/study.py

Render the versioned interview content as a readable, searchable PDF guide.

| Function/class | Line | Purpose |
|---|---|---|
| StudyDoc | 21 | Add real page-numbered contents entries after each section heading. |
| build_study_pdf | 34 | Rebuild the PDF from the same canonical content used by the Excel bank. |

## src/utils.py

Shared paths, configuration, logging and deterministic file utilities.

| Function/class | Line | Purpose |
|---|---|---|
| load_config | 16 | Read the versioned configuration relative to this file, not the shell. |
| configure_logging | 22 | Log to the console and an ignored run log using UTF-8. |
| write_json | 30 | Save structured evidence with stable key ordering. |
| sha256 | 36 | Return a content hash, excluding operating-system file metadata. |
| write_csv | 41 | Use ISO dates in interchange files; reports display dd/mm/yyyy. |
| rounded_percent | 47 | Round integer cents half away from zero; returns exactly reverse sales. |

## src/warehouse.py

Execute DuckDB and optional SQL Server implementations of the same ledger.

| Function/class | Line | Purpose |
|---|---|---|
| quote | 25 | Only internally defined identifiers reach this SQL renderer. |
| render_sql | 32 | Produce complete, readable scripts in both dialects, with no placeholders. |
| raw_as_strings | 109 | Load deliberately messy source values without pre-cleaning their meaning. |
| build_duckdb | 114 | Build an isolated database and execute every SQL stage. |
| sql_kpis_query | 133 | Aggregate ratios from their correct components, without averaging ratios. |
| verify_duckdb | 151 | Compare independently calculated rows, cents, customer scores and KPIs. |
| run_sqlserver | 177 | Build only the explicitly named, ownership-marked local portfolio database. |

## run_pipeline.py

One command builds the synthetic retailer, both SQL scripts and evidence.

| Function/class | Line | Purpose |
|---|---|---|
| main | 23 | Run all automated data stages; optional native SQL Server uses Windows auth. |

## scripts/discover_sources.py

Inspect official release downloads; never execute downloaded content.

| Function/class | Line | Purpose |
|---|---|---|


## scripts/fetch_benchmarks.py

Download official public archives and inspect their tabular schema.

| Function/class | Line | Purpose |
|---|---|---|
| main | 12 | Save original archive bytes and report series labels without rewriting them. |

## scripts/fetch_powerbi_schemas.py

Cache Microsoft's public PBIP/PBIR schemas for offline structural validation.

| Function/class | Line | Purpose |
|---|---|---|
| references | 23 | Walk schema references without importing or executing downloaded code. |
| main | 35 | Implementation helper; read its callers and tests. |

## scripts/finalise_support.py

Generate review checklists, source index and a narrative exploration notebook.

| Function/class | Line | Purpose |
|---|---|---|
| main | 16 | Keep reproducible support content tied to the supplied model and controls. |

## scripts/package_project.py

Package the reviewed repository and ready-to-use data without local caches.

| Function/class | Line | Purpose |
|---|---|---|
| main | 14 | Create a reproducible file-order ZIP plus an independently readable manifest. |

## scripts/verify_delivery.py

Read back study artefacts and prove a fresh checkout/environment can rebuild.

| Function/class | Line | Purpose |
|---|---|---|
| verify_study_files | 28 | Check every workbook cell and every PDF content cell against canonical JSON. |
| run | 81 | Capture real command output and fail immediately on a nonzero exit. |
| clean_state | 91 | Use a new directory and venv; never delete or move existing user files. |
| main | 125 | Verify requested deliverables without desktop automation. |

## scripts/verify_exercises.py

Execute the actual interview SQL/Python solution text and save its output.

| Function/class | Line | Purpose |
|---|---|---|
| main | 18 | Compare live solutions with explicit baseline controls; DAX stays pending. |

## scripts/verify_sqlserver.py

Rebuild and verify only the owned Project 1 SQL Server database.

| Function/class | Line | Purpose |
|---|---|---|
| main | 19 | Regenerate inputs, execute T-SQL and compare every monetary value. |

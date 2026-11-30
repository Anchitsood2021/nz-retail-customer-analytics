# Publication contents

Prepared on 30 November 2026 for **Anchitsood2021/nz-retail-customer-analytics**.

The repository contains the complete maintained source code, configuration, SQL, tests, notebook, Power BI PBIP/report/model definitions, processed CSVs, source attribution, figures, validation evidence, interview workbook/PDF and other project documents. Git commits use only the verified owner's author and committer identity, with no co-author trailers. Third-party data and schema licences remain in place.

The **full release ZIP** additionally includes every retained raw source file and the generated local DuckDB database. The original project excludes these reproducible data/cache files from Git history; they remain downloadable in the release. A SHA256 file and per-file manifest cover the archive. Raw public sources and Project 1 synthetic records are project data; no customer-private data or GitHub credentials are included.

Excluded: Python/Node environments, dependency caches, temporary research downloads, runtime logs outside recorded verification evidence, Power BI .pbi/local settings/cache.abf, stale nested release ZIPs, spreadsheet inspection sidecars and credentials. These are local machine artefacts, not missing project deliverables.

Local absolute paths were replaced with **C:/NZPortfolio/nz-retail-customer-analytics** in the publication copy. The original project and user report edits are preserved. Run the README pipeline after cloning or extracting to set the Power BI DataFolder parameter for your own checkout; CSV values and study files are unchanged. Evidence logs describe the original executions, with only machine paths normalised.

User acceptance is in reports/user_acceptance.json and powerbi/USER_VERIFICATION.csv. It distinguishes observed counts/values from checks accepted by instruction. Hosted CI results are separate from Power BI user acceptance; a workflow definition alone is not a successful hosted run.

## Publication verification

The saved Desktop report was retained. The publication suite reports **38 passed, 1 expected failure**: full declared-schema availability is blocked because Microsoft's report/3.4.0, bookmark/2.2.0 and visualContainer/2.15.0 schema URLs returned HTTP 404 on 30/11/2026. This affects 20 saved files. The other 29 schema-bearing documents validate against pinned Microsoft schemas, and page, visual-reference, model-relationship, security and accessibility contracts pass across the report. No replacement schemas were invented and no report files were downgraded. `tests/schemas/unavailable_microsoft_schemas.json` records the unavailable URLs; `scripts/fetch_powerbi_schemas.py` can repin them once Microsoft publishes them. The expected failure must not be described as a completed full-schema check.

The source data and study workbook/PDF hashes match the accepted working project. Credential-pattern scanning, JSON readback and archive member hashes pass. See reports/publication_audit.json.

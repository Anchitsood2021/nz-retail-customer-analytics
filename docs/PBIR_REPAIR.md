# Power BI missing-pages repair — 30 November 2026

The user reported: **The report has no pages. Reports must have at least one page**, following the PBIR conversion warning. This is separate from the earlier TMSL-to-TMDL semantic-model prompt. Selecting **Don't upgrade** for that prompt was appropriate.

## Findings and changes

- The delivered report contained five page definitions and 38 visuals, but its `definition/version.json` incorrectly declared `4.0.0`. Microsoft's PBIR sample uses `2.0.0`. The report connection wrapper `definition.pbir` correctly uses a different version, `4.0`.
- The JSON schema only checks the version string's pattern. It accepted `4.0.0`, so the original schema tests did not establish Desktop compatibility. This was a defect in the generated deliverable.
- During investigation, the original working report changed to a legacy `report.json` with zero sections and no `definition` folder. Changing its version alone can no longer restore those missing pages.
- This separate repaired project restores the complete delivered report and semantic model, corrects the definition version, updates the generator, and validates the page index, active page, folders and visual names. The original failed report is preserved.
- Five regression checks now reject the bad version, missing page files, empty page order and an unresolved active page, and check the intact package. Native Desktop compatibility remains pending a manual reopen; the version defect is the likely cause, not a Desktop-tested diagnosis.

## Automated verification

The repaired copy completed `python run_pipeline.py`: **38 tests passed**; 194,172 ledger rows and 20,000 RFM rows matched the independent DuckDB calculations across five KPI scopes. Net sales remain **NZ$27,248,221.10**, with gross profit **NZ$9,389,641.66**. The fact-file SHA256 is unchanged from delivery.

Report regeneration in a temporary folder produced a byte-for-byte match to the restored report: five pages and 38 visuals. All schema/page checks, lint, dependency checks, four notebook cells, eight SQL/Python interview solutions and the workbook/PDF content checks passed. The five new regression checks caught the original incorrect version before it was corrected. Details are in `reports/pbir_repair_verification.json`, `reports/verification.json` and `reports/delivery_verification.json`.

The saved native SQL Server and fresh-environment installation evidence comes from the original delivery. This repair did not rebuild SQL Server or reinstall dependencies. No Power BI Desktop loading, DAX execution or visual interaction was performed by the assistant.

## Manual verification — USER-VERIFIED, pending retry

1. Dismiss the failed report's warning with **Continue**, close that report, and choose **Don't save** if asked.
2. Open this repaired project's `powerbi/NZRetail.pbip` manually. If the separate semantic-model TMDL prompt appears, choose **Don't upgrade**.
3. Expected: no missing-pages or PBIR conversion warning. The editor should contain Executive performance, Regional operations, Customers: snapshot 30/09/2026, Region detail and Margin detail. The last two are configured as hidden pages for reading view; the editor may still show their tabs.
4. If prompted to apply query changes, apply them. The CSV DataFolder is already set to this repaired project's `data/processed` directory. Expected after refresh: FactSales 194,172; DimDate 1,461; DimCustomer 20,001; RFMSnapshot 20,000; DimRegion 16; DimStore 40; DimProduct 250; DimChannel 2; SecurityUserRegion 32.
5. Record actual observations in `powerbi/USER_VERIFICATION.csv`. Keep the load check pending until these observations are confirmed. Continue the remaining acceptance checks one at a time.

Do not copy the failed original report's empty legacy `report.json` into this repaired report.

## References

- [Microsoft report project documentation](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report): wrapper versions, report definitions and page files.
- [Microsoft BCApps PBIR version sample](https://github.com/microsoft/BCApps/blob/main/src/Apps/W1/PowerBIReports/Power%20BI%20Files/Projects%20app/Projects%20app.Report/definition/version.json): definition version `2.0.0`.
- [Microsoft version metadata schema](https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json): numeric version pattern, without a compatibility enumeration.

Original failure timestamp: 30/11/2026, 2:51:49 am. Report Hardening ActivityId: `84fc9f92-033b-4260-a8ab-b56309fa893f`. Schema Validation ActivityId: `b604b7c9-756b-4816-b7f9-64c9e33be8d4`.

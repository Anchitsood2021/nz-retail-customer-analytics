# Delivery review notes

Reviewed 30/11/2026 without desktop control.

## Workbook check

The saved Excel file was reopened through the bundled spreadsheet engine. All six sheets were rendered and visually inspected: How_To_Use, Questions, Live_Coding, Case_Scenarios, STAR_Stories and Sources. The reviewed views have readable wrapped text, restrained headers and no clipping. File-level checks compare all 1,075 cells with canonical JSON, confirm frozen row/ID column and native table filters, and reject unintended formulas. Native Excel UI execution was not performed.

## PDF check

The final 39-page PDF was rendered with Poppler. All pages were inspected in a contact sheet, with normal-size checks of the contents, Power BI questions, coding solutions and Māori governance/source text. Question/coding blocks stay together; headings, page numbers, source URLs and embedded glyphs are readable. All 1,035 source content fields are present in extracted text. The PDF includes a page-numbered contents and outline. It is generated from the same canonical content as the workbook.

## Data reproduction check

The fresh checkout excluded raw/processed data and used a new Python virtual environment installed from exactly pinned wheels. It regenerated the same FactSales SHA-256, RFM CSV and five metric scopes; 33 tests passed, Ruff passed, pip check found no broken requirements, and all eight SQL/Python exercise solutions passed. Actual commands and output are in delivery_verification.json. Native SQL Server separately matched 194,172 ledger rows and 20,000 RFM records, with five zero-failure checks.

## Power BI check

USER-VERIFIED — pending your verification. No Desktop/UI automation, native DAX/M execution, Service publishing or identity assignment was performed for this delivery. Static PBIP/PBIR schema/model-reference checks passed. The 85-row checklist provides exact steps, expected controls and fields for your actual results. The figures are Python data previews, not screenshots of Power BI.

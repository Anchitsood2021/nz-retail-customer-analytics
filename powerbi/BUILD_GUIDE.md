# Power BI build and acceptance guide

**USER-VERIFIED — pending your verification.** The files were authored and structurally checked without controlling your desktop. Native model load, Power Query, DAX, visual rendering, interactions, RLS and Service behaviour have not been executed. The checks below are exact acceptance steps, not completed evidence. Record actual results in USER_VERIFICATION.csv.

## 1. Open the supplied project

**30 November 2026 repair:** Use the PBIP in `nz-retail-customer-analytics-repaired`, after closing the failed original report without saving. The original generated `definition/version.json` incorrectly used `4.0.0`; the repaired report uses `2.0.0`, matching Microsoft's PBIR sample. The separate `definition.pbir` wrapper remains `4.0`. All five pages and 38 visuals were restored from the delivered backup. Choosing **Don't upgrade** for TMDL did not remove these pages; that prompt concerns the semantic model. Native loading of this repair is **USER-VERIFIED — pending**. Record the result in `USER_VERIFICATION.csv`; passing file checks is not proof of Desktop loading.

1. Run `python run_pipeline.py` from the repository. This produces data/processed and updates DataFolder in model.bim.
2. In Windows Power BI Desktop, use File → Open → Browse and select powerbi/NZRetail.pbip. If PBIP support is behind a preview option in your version, enable File → Options and settings → Options → Preview features → Power BI Project, restart Desktop, then open it. Microsoft documents [PBIP](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) and [PBIR](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report).
3. Home → Transform data → Edit parameters: DataBackend = CSV; DataFolder = your extracted repository's data/processed folder; SqlServer = .\SQLEXPRESS; SqlDatabase = NZRetailPortfolioP1. DataFolder should be an absolute local path. It is generated for your checkout.
4. Close & Apply, then Refresh. Expect 194,172 FactSales rows, 20,001 DimCustomer rows (including guest zero), 20,000 RFMSnapshot rows, 16 regions, 40 stores, 250 products and 2 channels. DimDate has 1,461 dates. SecurityUserRegion has 32 rows.
5. Confirm five pages in the page pane: Executive performance, Regional operations, Customers: snapshot 30/09/2026, and hidden Region detail/Margin detail. Do not publish before checking both data and security.

The native text semantic model is TMSL model.bim, not TMDL. Both the model and PBIR report are reviewable JSON. If Desktop reports a native parsing/query error, record its full message and version and use the scratch build steps below to locate the failing feature; do not mark that check passed merely because a Python schema test passed.

## 2. Build the model from scratch for learning

1. Create a blank report. Home → Transform data → Manage parameters → New: create Text parameters DataBackend (CSV), DataFolder (your data/processed folder), SqlServer (.\SQLEXPRESS) and SqlDatabase (NZRetailPortfolioP1).
2. For each block in power_query.m, select New source → Blank query → Advanced Editor, paste that block's complete let/in code, and rename it as its Query comment. Create DimDate, DimRegion, DimStore, DimCustomer, DimProduct, DimChannel, FactSales, RFMSnapshot and SecurityUserRegion. The file contains all nine complete M queries.
3. Each query lazily chooses CSV or SQL, promotes CSV headers and assigns explicit integer/date/text types. CSV files use UTF-8 and ISO dates; display dates as dd/MM/yyyy. Set privacy levels appropriately for your local sources and apply.
4. Home → Enter data: create _Measures with one measure_anchor column and value 0. Hide that column. Do not create an aggregate total row in the fact.
5. Model view → Manage relationships → New: create the eight relationships in the table below. Use Many to one (*:1), active and Single. Disable unnecessary auto-detected relationships.
6. Table tools → Mark as date table: choose DimDate[date]. It must be unique, nonblank and continuous. Disable Auto date/time for this file under Options → Data Load. Set DimDate[date] format dd/MM/yyyy. year_month is sortable YYYY-MM.
7. Hide technical keys and raw cents columns in Report view; retain them for model inspection. Do not sum numeric identifiers.
8. Select _Measures → New measure and paste each of the 21 named definitions in measures.dax separately. The preceding comment explains its meaning. Use measures_metadata.json for exact formats and display folders. Currency uses NZ$ and two decimals; rates use 0.00%; counts use #,0.

| Many side | One side | Key |
|---|---|---|
|FactSales|DimDate|date_key|
|FactSales|DimRegion|region_key|
|FactSales|DimStore|store_key|
|FactSales|DimCustomer|customer_key|
|FactSales|DimProduct|product_key|
|FactSales|DimChannel|channel_key|
|RFMSnapshot|DimCustomer|customer_key|
|RFMSnapshot|DimRegion|region_key|

```mermaid
erDiagram
  DimDate ||--o{ FactSales : date_key
  DimRegion ||--o{ FactSales : region_key
  DimStore ||--o{ FactSales : store_key
  DimCustomer ||--o{ FactSales : customer_key
  DimProduct ||--o{ FactSales : product_key
  DimChannel ||--o{ FactSales : channel_key
  DimRegion ||--o{ RFMSnapshot : region_key
  DimCustomer ||--o{ RFMSnapshot : customer_key
```

SecurityUserRegion is disconnected; RLS expressions use its allowed-region set. MetricSelector is a disconnected field-parameter table. Do not add Region→Store/Customer relationships: they would create competing paths. Store calendar and public benchmark tables are analytical support files, not required report relationships.

## 3. Page-by-page wireframes and field bindings

Use a 1280×720 page with 20-pixel gutters. Import theme.json through View → Themes → Browse for themes. Use Segoe UI, clear titles, white backgrounds and explicit NZD units. Format card display units None, currency 2 decimals, percentage 2 decimals. Use a between-date slicer with the plain date field, not automatic date hierarchy.

| Page | Purpose and layout | Fields and interactions |
|---|---|---|
|Executive|Top: Net Sales, Gross Profit, Gross Margin, Purchase Orders; right region slicer. Second row date/channel. Middle monthly trend and category margin. Bottom fiscal YTD growth, return-unit rate, repeat rate.|Line axis DimDate[year_month], values Net Sales/Gross Profit. Bar category DimProduct[category], value Gross Margin. Slicers DimRegion[region_name], DimDate[date], DimChannel[channel_name]. All slicers filter ordinary KPIs. Fiscal YTD removes date filters only to reconstruct its interval.|
|Regional operations|Same four cards and region/date/channel slicers. Bottom left region comparison; right metric selector and detailed table.|Comparison axis DimRegion[region_name], value MetricSelector. Table region_name, Net Sales, Gross Profit, Gross Margin, Purchase Orders. Region selection filters cards/table. Right-click passes region into Region detail.|
|Customers: snapshot 30/09/2026|Region slicer, Segment Customers card, segment bar and table.|Axis RFMSnapshot[segment], Segment Customers. Table segment, Segment Customers, Snapshot Monetary Value. No date/channel/product slicers: fixed snapshot. Region filters both population and money.|
|Region detail (hidden)|Four regional cards, local slicers, store comparison and metric selector/table.|Store axis DimStore[store_name], MetricSelector value. Drill-through field DimRegion[region_name]. Keep all filters On. Provide a Back button.|
|Margin detail (hidden tooltip)|320×240 tooltip with Gross Margin and Return Unit Rate cards.|Page information → Allow use as tooltip On; Canvas settings → Type Tooltip. Add DimRegion[region_name] as tooltip field. It must inherit the hovered region and current filters.|

The exact supplied visual coordinates, field projections and tab order are in wireframes.json. They are a machine-readable wireframe, not a screenshot.

## 4. Field parameter, tooltip, drill-through and bookmarks

1. Modelling → New parameter → Fields. Name MetricSelector. Add _Measures[Net Sales], [Gross Profit], [Gross Margin], in that order, and select Add slicer to this page. Rename labels Net sales, Gross profit, Gross margin. Put the parameter in the region/store chart's value well and the label field in its slicer. Select one metric at a time.
2. On Region detail, drag DimRegion[region_name] to the Drill-through field well, Keep all filters On, and hide the page. Insert → Buttons → Back; Action type Back. From Regional operations, right-click Auckland → Drill through → Region detail. With default dates/channel, cards must show NZ$10,775,314.50, NZ$3,723,107.10, 34.55% and 39,528. Use Back to return.
3. Configure Margin detail as the tooltip page described above. Select the region chart → Format → General → Tooltips: Type Report page, Page Margin detail. Hover Auckland with all dates/channels: Gross Margin 34.55%, Return Unit Rate 4.37%.
4. View → Bookmarks: create ExecutiveOverview on Executive and CustomerOverview on Customers. For each bookmark disable Data and Display, retain Current page. This is navigation, not a filter reset. Use the Bookmarks pane to activate them; optionally Insert → Buttons → Navigator → Bookmark navigator to expose them on-canvas.
5. View → Sync slicers: keep date/channel page-specific. The supplied customers page intentionally has only region. Format → Edit interactions: slicers filter all appropriate page visuals; verify customer snapshot isn't presented as date-responsive.
6. If the imported PBIR lacks a native Back button or a particular interaction in your Desktop version, the scratch steps above provide the exact configuration. Record the original failure and your repair in the checklist; do not mislabel a repaired feature as originally verified.

## 5. Regional RLS

Modelling → Manage roles → RegionalManager. Switch to the DAX editor. Use the complete filters in RLS_RULES.dax for DimRegion, DimStore, DimCustomer and SecurityUserRegion. The customer rule preserves guest key zero but region security still removes all unauthorised transactions. SecurityUserRegion contains only fictional identities; it is hidden, not treated as a secret.

Run Modelling → View as → RegionalManager plus Other user:
- manager.region02@example.com: only Auckland region/store/registered-customer labels. Ordinary KPI controls equal the Auckland table in EXPECTED_VALUES.md.
- portfolio.admin@example.com: the role mapping allows all 16 regions; controls equal All data.
- unknown@example.com: no regions/stores/registered customers or transactions. Revenue/ratios blank, Purchase Orders and Active Customers 0. The unidentifiable guest dimension row may remain but exposes no fact rows.
- Clear View as before normal report review. A visual slicer is not security.

Use a temporary table with DimCustomer[customer_label] and a temporary store table without measures to check label leakage, then remove these temporary visuals. Native RLS must be validated in Desktop and separately in Service; the provided mapping-data tests are not enough.

## 6. Exact acceptance checks

Use EXPECTED_VALUES.md and reports/expected_values.csv for every one of the 21 measures across the specified slices. For measures not already shown, create a temporary multi-row card or table on a review page, then remove it after checking.

1. Clear slicers: sales NZ$27,248,221.10, profit NZ$9,389,641.66, margin 34.46%, orders 100,000, AOV NZ$272.48, active 16,207, repeat 12,468, repeat rate 76.93%, sold units 225,091, returned units 9,928, return rate 4.41%.
2. Select Auckland: sales NZ$10,775,314.50; orders 39,528. Check all other Auckland controls, including security and snapshot numbers, in EXPECTED_VALUES.md.
3. All regions; 01/04/2026–30/09/2026: sales and fiscal YTD NZ$3,692,954.24; PY/prior fiscal YTD NZ$3,599,759.05; both growth measures 2.59%.
4. Select FY2026 dates 01/04/2025–31/03/2026: sales NZ$7,864,381.06; orders 28,367. Clear filters afterwards.
5. Customer page, all regions: 20,000 customers; segment counts At risk 981, Champions 437, Developing 8,028, Inactive 9,727, Loyal 113, Recent 714. Monetary and Auckland snapshot controls are in EXPECTED_VALUES.md.
6. Whole-data field parameter: Auckland's bar must switch between NZ$10,775,314.50, NZ$3,723,107.10 and 34.55%. Verify format units change appropriately.
7. Test tooltip, drill-through and bookmarks as above. Retain Auckland/date filters when navigating using data-disabled bookmarks.
8. At 100% zoom check every page for clipping/overlap, full titles, clear NZD/percent units and readable labels. View → Selection → Tab order: traverse slicers then KPI cards then charts/table logically. Use keyboard Tab/Enter and Show as a table; confirm meaningful alt text. Do not rely on colour alone.
9. Record Desktop version from Help → About, check date, actual values, PASS/FAIL and notes in USER_VERIFICATION.csv. Pending rows remain pending until actually executed.

## 7. Optional SQL backend and Service

First run `python run_pipeline.py --sqlserver`. In Desktop change DataBackend to SQLServer; refresh with Windows authentication. Repeat all-data and Auckland monetary/order controls. M uses the dbo.rfm_customer view and the same table schemas. Switching back to CSV should preserve totals.

Publishing is optional and has not been performed. Sign in using your own permitted Power BI account; choose a private review workspace and check your tenant's current sharing/licensing requirements. Home → Publish, select that workspace. Replace example mappings with authorised real UPNs only in a private copy, refresh, then semantic model → Security → RegionalManager to assign actual members. Test as role and as a Viewer account. Workspace Admin/Member/Contributor permissions bypass these RLS restrictions; do not use an administrator account as a security proof.

Local CSV/SQL refresh in Service needs appropriate credentials and a configured gateway or a deliberately changed hosted source; a successful local refresh does not configure scheduled refresh. Review refresh history and repeat controls after Service refresh. Do not use Publish to web for customer analytics. Save genuine screenshots only after verification and follow docs/GITHUB_PUBLISHING.md.

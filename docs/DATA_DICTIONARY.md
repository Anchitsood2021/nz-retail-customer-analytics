# Data dictionary

CSV dates use ISO 8601 for reliable interchange; report dates use dd/mm/yyyy. All money is NZD. Transaction money is integer cents. Null recency means no purchase; it is not zero. Empty holiday text means no holiday. No direct personal identifiers exist.

Table grain: FactSales one sale/return line; RFM one registered customer at one fixed cutoff; store_calendar one store/date; SecurityUserRegion one identity/allowed-region pair. Dimensions have unique keys. Benchmarks are public aggregates. SQL raw staging retains every field as text; clean SQL types are explicit in 01_ddl.sql.

## dim_region (16 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | Seeded generator src/generation.py | 1 |
| region_name | TEXT | Stats NZ label for one of the 16 regions. | Seeded generator src/generation.py | Northland |
| benchmark_share | FLOAT | Region share of actual core retail sales, September 2026 quarter, ex GST. | Seeded generator src/generation.py | 0.03010966693744923 |
| holiday_subdivision | TEXT | python-holidays NZ subdivision code for the representative store town. | Seeded generator src/generation.py | NTL |

## dim_store (40 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| store_key | BIGINT | Fulfilment store identifier, including online orders. | Seeded generator src/generation.py | 1 |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | Seeded generator src/generation.py | 1 |
| store_name | TEXT | Fictional Harbour Retail store label. | Seeded generator src/generation.py | Harbour Retail Whangarei 01 |
| town | TEXT | Representative town used for holiday assignment. | Seeded generator src/generation.py | Whangarei |
| holiday_subdivision | TEXT | python-holidays NZ subdivision code for the representative store town. | Seeded generator src/generation.py | NTL |

## dim_customer (20,001 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| customer_key | BIGINT | Registered customer identifier; zero is an unidentified guest. | Seeded generator src/generation.py | 0 |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | Seeded generator src/generation.py | 0 |
| customer_label | TEXT | Artificial label; never a real name. | Seeded generator src/generation.py | Unidentified guest |
| is_registered | BIGINT | 1 registered, 0 unidentified guest. | Seeded generator src/generation.py | 0 |

## dim_product (250 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| product_key | BIGINT | Product identifier, 1-250. | Seeded generator src/generation.py | 1 |
| category | TEXT | One of five synthetic merchandise categories. | Seeded generator src/generation.py | Homewares |
| list_price_cents | BIGINT | Synthetic base price excluding GST before yearly price uplift. | Seeded generator src/generation.py | 7502 |
| standard_cost_cents | BIGINT | Synthetic base cost excluding GST before yearly cost uplift. | Seeded generator src/generation.py | 3676 |
| product_name | TEXT | Artificial merchandise label. | Seeded generator src/generation.py | Homewares item 001 |

## dim_channel (2 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| channel_key | BIGINT | 1 Store, 2 Online. | Seeded generator src/generation.py | 1 |
| channel_name | TEXT | Store or Online. | Seeded generator src/generation.py | Store |

## dim_date (1,461 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| date | DATE | Unique complete calendar date. | Seeded generator src/generation.py | 2023-04-01 00:00:00 |
| date_key | BIGINT | Integer YYYYMMDD key joining to DimDate. | Seeded generator src/generation.py | 20230401 |
| year | BIGINT | Calendar year. | Seeded generator src/generation.py | 2023 |
| month_number | BIGINT | Calendar month 1-12. | Seeded generator src/generation.py | 4 |
| month_start | DATE | First day of calendar month. | Seeded generator src/generation.py | 2023-04-01 00:00:00 |
| year_month | TEXT | Sortable YYYY-MM label. | Seeded generator src/generation.py | 2023-04 |
| fiscal_year | BIGINT | Financial year ENDING in this year; April-March. | Seeded generator src/generation.py | 2024 |
| fiscal_month | BIGINT | April=1 through March=12. | Seeded generator src/generation.py | 1 |
| weekday_number | BIGINT | Monday=1 through Sunday=7. | Seeded generator src/generation.py | 6 |
| is_weekend | BIGINT | 1 on Saturday or Sunday; otherwise 0. | Seeded generator src/generation.py | 1 |
| national_holiday | TEXT | NZ national public holiday name, empty when none; observed dates included. | Seeded generator src/generation.py |  |
| is_national_holiday | BIGINT | 1 for a national holiday; otherwise 0. | Seeded generator src/generation.py | 0 |
| is_observed_data | BIGINT | 1 through 30/09/2026, 0 for later calendar dates. | Seeded generator src/generation.py | 1 |

## store_calendar (58,440 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| date_key | BIGINT | Integer YYYYMMDD key joining to DimDate. | Seeded generator src/generation.py | 20230401 |
| store_key | BIGINT | Fulfilment store identifier, including online orders. | Seeded generator src/generation.py | 1 |
| holiday_name | TEXT | National or local holiday observed at the store town; empty when none. | Seeded generator src/generation.py |  |
| is_public_holiday | BIGINT | 1 for a national or local holiday at this store, otherwise 0. | Seeded generator src/generation.py | 0 |

## security_user_region (32 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| user_upn | TEXT | Fictional example.com identity for testing dynamic regional RLS. | run_pipeline.py; fictional demonstration identities | manager.region01@example.com |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | run_pipeline.py; fictional demonstration identities | 1 |

## fact_sales (194,172 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| line_id | BIGINT | Unique sale or return event-line identifier; never an order count. | src/cleaning.py; independently computed SQL monetary fields | 1 |
| original_line_id | BIGINT | Original sale line for a return; equal to line_id on the original sale. | src/cleaning.py; independently computed SQL monetary fields | 1 |
| order_id | BIGINT | Purchase order identifier shared by its sale lines and subsequent returns. | src/cleaning.py; independently computed SQL monetary fields | 1 |
| event_date | DATE | Date revenue or its reversal is recognised; ISO date in CSV. | src/cleaning.py; independently computed SQL monetary fields | 2024-12-23 00:00:00 |
| event_type | TEXT | Sale or Return after normalisation; source deliberately contains messy labels. | src/cleaning.py; independently computed SQL monetary fields | Sale |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | src/cleaning.py; independently computed SQL monetary fields | 2 |
| store_key | BIGINT | Fulfilment store identifier, including online orders. | src/cleaning.py; independently computed SQL monetary fields | 2 |
| customer_key | BIGINT | Registered customer identifier; zero is an unidentified guest. | src/cleaning.py; independently computed SQL monetary fields | 1052 |
| product_key | BIGINT | Product identifier, 1-250. | src/cleaning.py; independently computed SQL monetary fields | 187 |
| channel_key | BIGINT | 1 Store, 2 Online. | src/cleaning.py; independently computed SQL monetary fields | 1 |
| quantity | BIGINT | Signed whole units; positive sales and negative full-line returns. | src/cleaning.py; independently computed SQL monetary fields | 3 |
| unit_price_cents | BIGINT | Positive unit selling price before discount and GST, in NZD cents. | src/cleaning.py; independently computed SQL monetary fields | 20730 |
| unit_cost_cents | BIGINT | Positive unit cost excluding GST, in NZD cents. | src/cleaning.py; independently computed SQL monetary fields | 15340 |
| discount_pct | BIGINT | Whole percentage discount from the list selling price. | src/cleaning.py; independently computed SQL monetary fields | 10 |
| date_key | BIGINT | Integer YYYYMMDD key joining to DimDate. | src/cleaning.py; independently computed SQL monetary fields | 20241223 |
| gross_sales_cents | BIGINT | Signed quantity multiplied by unit price; before discount and GST. | src/cleaning.py; independently computed SQL monetary fields | 62190 |
| discount_cents | BIGINT | Signed discount rounded per line, half away from zero. | src/cleaning.py; independently computed SQL monetary fields | 6219 |
| net_sales_cents | BIGINT | Gross sales minus discount, excluding GST; returns negative. | src/cleaning.py; independently computed SQL monetary fields | 55971 |
| gst_cents | BIGINT | 15% of net sales rounded per line, half away from zero. | src/cleaning.py; independently computed SQL monetary fields | 8396 |
| sales_incl_gst_cents | BIGINT | Net sales plus line GST. | src/cleaning.py; independently computed SQL monetary fields | 64367 |
| cost_cents | BIGINT | Signed units multiplied by unit cost. | src/cleaning.py; independently computed SQL monetary fields | 46020 |
| profit_cents | BIGINT | Net sales minus cost; gross profit, not operating profit. | src/cleaning.py; independently computed SQL monetary fields | 9951 |

## rfm_customer (20,000 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| customer_key | BIGINT | Registered customer identifier; zero is an unidentified guest. | src/analysis.py:rfm; independently reconciled to SQL | 1 |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | src/analysis.py:rfm; independently reconciled to SQL | 2 |
| as_of_date | DATE | Fixed RFM snapshot cutoff 30/09/2026. | src/analysis.py:rfm; independently reconciled to SQL | 2026-09-30 00:00:00 |
| recency_days | BIGINT | Days since last purchase up to cutoff; null for never-purchasers. | src/analysis.py:rfm; independently reconciled to SQL | 312 |
| frequency_orders | BIGINT | Distinct purchase orders in the inclusive last 365 days. | src/analysis.py:rfm; independently reconciled to SQL | 1 |
| monetary_cents | BIGINT | Signed net spending in the 365-day event window, excluding GST. | src/analysis.py:rfm; independently reconciled to SQL | 28527 |
| r_score | BIGINT | Recency score 1-5; higher is more recent. | src/analysis.py:rfm; independently reconciled to SQL | 1 |
| f_score | BIGINT | Frequency score 1-5; higher is more orders. | src/analysis.py:rfm; independently reconciled to SQL | 1 |
| m_score | BIGINT | Monetary score 1-5; higher is more net spending. | src/analysis.py:rfm; independently reconciled to SQL | 2 |
| segment | TEXT | Priority-based RFM label; rules in METHODOLOGY.md. | src/analysis.py:rfm; independently reconciled to SQL | Developing |

## benchmark_monthly (84 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| Series_reference | TEXT | Original Stats NZ series identifier, preserved without renaming. | Stats NZ frozen extract, config/sources.json | ECTM.S1GA5 |
| month_start | TEXT | First day of calendar month. | Stats NZ frozen extract, config/sources.json | 2023-04-01 |
| sector | TEXT | ECT Durables or Apparel benchmark sector. | Stats NZ frozen extract, config/sources.json | Apparel |
| value_nzd | BIGINT | Original aggregate multiplied by 10^Magnitude into NZD. | Stats NZ frozen extract, config/sources.json | 369400000 |
| gst_basis | TEXT | Whether source values include or exclude GST. | Stats NZ frozen extract, config/sources.json | inclusive |
| adjustment | TEXT | Actual/unadjusted benchmark series; not seasonally adjusted. | Stats NZ frozen extract, config/sources.json | actual |

## benchmark_quarterly (14 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| Series_reference | TEXT | Original Stats NZ series identifier, preserved without renaming. | Stats NZ frozen extract, config/sources.json | RTTQ.SF11CA |
| quarter_end | TEXT | Last date of source quarter. | Stats NZ frozen extract, config/sources.json | 2023-06-30 |
| value_nzd | BIGINT | Original aggregate multiplied by 10^Magnitude into NZD. | Stats NZ frozen extract, config/sources.json | 22719500000 |
| gst_basis | TEXT | Whether source values include or exclude GST. | Stats NZ frozen extract, config/sources.json | exclusive |

## benchmark_regions (16 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| Series_reference | TEXT | Original Stats NZ series identifier, preserved without renaming. | Stats NZ frozen extract, config/sources.json | RTTQ.SF1RACA |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | Stats NZ frozen extract, config/sources.json | 1 |
| region_name | TEXT | Stats NZ label for one of the 16 regions. | Stats NZ frozen extract, config/sources.json | Northland |
| quarter_end | TEXT | Last date of source quarter. | Stats NZ frozen extract, config/sources.json | 2026-09-30 |
| value_nzd | BIGINT | Original aggregate multiplied by 10^Magnitude into NZD. | Stats NZ frozen extract, config/sources.json | 741300000 |
| gst_basis | TEXT | Whether source values include or exclude GST. | Stats NZ frozen extract, config/sources.json | exclusive |

## transactions_raw (194,462 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| line_id | BIGINT | Unique sale or return event-line identifier; never an order count. | Seeded generator src/generation.py | 1 |
| original_line_id | BIGINT | Original sale line for a return; equal to line_id on the original sale. | Seeded generator src/generation.py | 1 |
| order_id | BIGINT | Purchase order identifier shared by its sale lines and subsequent returns. | Seeded generator src/generation.py | 1 |
| event_date | TEXT | Date revenue or its reversal is recognised; ISO date in CSV. | Seeded generator src/generation.py | 2024-12-23 |
| event_type | TEXT | Sale or Return after normalisation; source deliberately contains messy labels. | Seeded generator src/generation.py | Sale |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | Seeded generator src/generation.py | 2 |
| store_key | BIGINT | Fulfilment store identifier, including online orders. | Seeded generator src/generation.py | 2 |
| customer_key | BIGINT | Registered customer identifier; zero is an unidentified guest. | Seeded generator src/generation.py | 1052 |
| product_key | BIGINT | Product identifier, 1-250. | Seeded generator src/generation.py | 187 |
| channel_key | BIGINT | 1 Store, 2 Online. | Seeded generator src/generation.py | 1 |
| quantity | BIGINT | Signed whole units; positive sales and negative full-line returns. | Seeded generator src/generation.py | 3 |
| unit_price_cents | BIGINT | Positive unit selling price before discount and GST, in NZD cents. | Seeded generator src/generation.py | 20730 |
| unit_cost_cents | BIGINT | Positive unit cost excluding GST, in NZD cents. | Seeded generator src/generation.py | 15340 |
| discount_pct | BIGINT | Whole percentage discount from the list selling price. | Seeded generator src/generation.py | 10 |

## quarantine (40 rows)

| Column | Logical type | Meaning | Source | Example |
|---|---|---|---|---|
| line_id | BIGINT | Unique sale or return event-line identifier; never an order count. | Seeded generator src/generation.py | 194173 |
| original_line_id | BIGINT | Original sale line for a return; equal to line_id on the original sale. | Seeded generator src/generation.py | 194173 |
| order_id | BIGINT | Purchase order identifier shared by its sale lines and subsequent returns. | Seeded generator src/generation.py | 1 |
| event_date | TEXT | Date revenue or its reversal is recognised; ISO date in CSV. | Seeded generator src/generation.py | not-a-date |
| event_type | TEXT | Sale or Return after normalisation; source deliberately contains messy labels. | Seeded generator src/generation.py | Sale |
| region_key | BIGINT | Sales/fulfilment region key 1-16; customer zero has region zero. | Seeded generator src/generation.py | 2 |
| store_key | BIGINT | Fulfilment store identifier, including online orders. | Seeded generator src/generation.py | 2 |
| customer_key | BIGINT | Registered customer identifier; zero is an unidentified guest. | Seeded generator src/generation.py | 1052 |
| product_key | BIGINT | Product identifier, 1-250. | Seeded generator src/generation.py | 187 |
| channel_key | BIGINT | 1 Store, 2 Online. | Seeded generator src/generation.py | 1 |
| quantity | BIGINT | Signed whole units; positive sales and negative full-line returns. | Seeded generator src/generation.py | 3 |
| unit_price_cents | BIGINT | Positive unit selling price before discount and GST, in NZD cents. | Seeded generator src/generation.py | 20730 |
| unit_cost_cents | BIGINT | Positive unit cost excluding GST, in NZD cents. | Seeded generator src/generation.py | 15340 |
| discount_pct | BIGINT | Whole percentage discount from the list selling price. | Seeded generator src/generation.py | 10 |
| reason | TEXT | Semicolon-delimited quarantine reasons retained for audit. | Seeded generator src/generation.py | invalid_date |

## SQL-only objects

`stg_sales_raw`: same 14 fields as transactions_raw, all NVARCHAR(100) in T-SQL or VARCHAR in DuckDB, deliberately untrusted. `vw_staging`: parsed, normalised distinct source rows; the same columns with integer/date types plus is_valid INTEGER (1 accepted by SQL row checks, 0 rejected). `rfm_customer` is a SQL view with the same fields as rfm_customer.csv. `vw_monthly_performance`: one observed month; month_start DATE, year_month TEXT, net_sales_cents/profit_cents BIGINT, purchase_orders count, prior_year_sales_cents nullable BIGINT (12-month lag), trailing_3_month_sales_cents BIGINT (partial windows for first two months), yoy_growth nullable FLOAT ratio. `portfolio_metadata`: project_id TEXT ownership marker protecting other databases. See 04_analysis.sql for executable definitions.

## Power BI-only objects

`_Measures[measure_anchor]` is a hidden integer 0 supporting the measure table; it has no business meaning. `MetricSelector[Metric]` is the display label; `[Metric Fields]` contains NAMEOF measure references; `[Metric Order]` is 0, 1 or 2. They select Net Sales, Gross Profit or Gross Margin. All 21 measures, units and explanations are in powerbi/measures.dax. Dataset parameters DataBackend, DataFolder, SqlServer and SqlDatabase are connection settings, not business data.

## Published analytical outputs

reports/expected_values.csv: scope TEXT, metric TEXT, exact_value NUMBER (cents where named), display_value NUMBER (NZD or ratios), unit TEXT. reports/metrics.json preserves exact numeric totals. Category/region/month reports aggregate the fact at their named grain; gross_margin is profit/net sales. benchmark_comparison adds benchmark_shape, retailer_index and benchmark_index (period mean 100). regional_performance adds calibration_quarter_share and share_difference_pp. segment_performance has segment, customers and monetary_cents. statistics.json defines its estimate and bootstrap interval. These are presentation outputs, never joined back to the event fact.

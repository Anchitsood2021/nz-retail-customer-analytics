# Methodology and decision record

Harbour Retail is fictional. All customers, products, transactions, costs, managers and stores are seeded synthetic records. Only the Stats NZ aggregate benchmark inputs are real. The reproducible baseline uses seed 20261129, 100,000 purchase orders and 20,000 registered customer records between 01/04/2023 and 30/09/2026. The complete date dimension runs through 31/03/2027.

## Business definitions

The fact grain is one sale or return event line. An order can contain multiple products, and its return can occur later. Net sales = signed quantity × price less rounded discount, excluding GST. Cost = signed quantity × unit cost; gross profit = net sales − cost. Discount and 15% GST round per line, half away from zero, using integer cents. Return lines reverse the original price, discount and cost exactly. Summing rounded GST can differ by cents from rounding 15% of total sales; the line-level ledger is authoritative.

Purchase orders count distinct Sale order IDs. Active customers count registered buyers, excluding guest key zero. Repeat customers made at least two purchases in the selected filter context. Repeat rate uses active customers as denominator, not all registered records. AOV is selected event-period net sales divided by purchase orders in that period; it can include returns of earlier purchases. The statistical channel comparison instead uses original sale-order basket values and excludes returns. Returned-unit rate compares return-event units with sold units in the same period; it is not the probability that an individual purchase will eventually return.

Financial year runs 1 April–31 March and is labelled by its ending year. FY2027 YTD ends 30/09/2026; its valid comparator is 01/04/2025–30/09/2025. DAX uses a complete marked date table and caps financial YTD at the last observed date. Ratios with no denominator remain blank. Counts of purchases/active customers explicitly coalesce to zero.

## Benchmark selection and calibration

Frozen inputs: actual, unadjusted ECT Durables (ECTM.S1GA2) and Apparel (ECTM.S1GA5), April 2023–September 2026, and actual core-retail RTS regions for September 2026 quarter. A 14-quarter national core-retail extract is also supplied as context. Details, original archive sizes, SHA-256 hashes, release URLs and licence are in config/sources.json; extract hashes are in config/benchmark_extracts.json.

Each ECT sector is divided by its own period mean, then weighted 80% Durables and 20% Apparel. These weights are modelling assumptions for this mixed merchandise retailer, not estimated industry shares. Monthly order probabilities follow this weighted shape. Weekday weights are 0.85, 0.85, 0.90, 1.00, 1.10, 1.30, 1.15 and are renormalised within each month. Regional allocation uses the latest core-retail quarter's shares; every region has at least one store. Applying that quarter's shares to historical transactions deliberately simplifies regional changes. The 16-region allocation is not a precise reconstruction of an actual chain.

The benchmark plot compares dimensionless indices (period mean 100). ECT includes GST and card payments; RTS excludes GST and includes other payment methods. Neither is an interchangeable estimate of the other, and Stats NZ cautions against using ECT to predict RTS. We do not calculate fictional retailer market share from these unlike measures. Seasonal patterns and regional shares are calibration inputs, so high correlation with them is not independent validation. No forecasts or predictive ML models are fitted in Project 1.

## Synthetic purchasing and realism limits

Customer activity follows a lognormal distribution so frequent buyers account for more orders. Guest probability is 18%. Online probability increases from 23% by 3.5 percentage points per calendar year; a subset of online lines receives an additional promotion. Five categories have distinct price and cost distributions. Baseline cost ratios are 49% Homewares, 74% Electronics, 43% Apparel, 57% Outdoor and 46% Personal care. Price and cost increase 2.5% per calendar year. These are transparent assumptions, not estimated NZ margins or inflation.

Orders have 1–4 lines; positive quantities are 1–3. Eligible sale lines have a 4.5% return probability, with a 1–30 day delay; returns after the observation cutoff are excluded. Consequently observed returns are right-censored and the last month has incomplete eventual return outcomes. All returns are full-line. There are no exchanges, fraud, credit notes, partial returns, loyalty consent or genuine person-level attributes.

Known customers remain assigned to one region and orders are fulfilled there. Online is a channel, not a seventeenth region. Store towns determine anniversary-day calendars; national holidays and Matariki come from a pinned holidays library. Holidays are labelled for analysis but no separate holiday uplift is imposed, because a monthly seasonal input already contains some holiday effects.

## Fixed RFM snapshot

Cutoff is 30/09/2026. Frequency and monetary windows are 01/10/2025–30/09/2026 inclusive. Recency uses the most recent Sale anywhere in observed history before the cutoff. Never-buyers have null recency. Monetary is event-period net spending, including returns, and may be negative; never clip it to make customers look more valuable.

| Score | Recency days | Purchase orders | Net spending NZD |
|---|---|---|---|
|5|0–30|12 or more|2,000 or more|
|4|31–60|6–11|1,000–1,999.99|
|3|61–90|3–5|500–999.99|
|2|91–180|2|200–499.99|
|1|181+ or no history|0–1|below 200|

Priority matters: zero window orders → Inactive; R≥4/F≥4/M≥4 → Champions; frequency≥6 and recency≤90 → Loyal; frequency≥3 and recency>90 → At risk; recency≤30 and frequency≤2 → Recent; otherwise Developing. Fixed rules are explainable across refreshes. Quantile scores were rejected because cutoffs drift with the population and tied low frequencies are common. Thresholds require business testing; 'At risk' is a rule label, not a churn probability.

Snapshot relationships include region and customer only. Date, channel and product slicers must not imply that static RFM is dynamically recalculated. Customer pages state their cutoff prominently.

## Statistical comparison

A customer-cluster bootstrap samples registered customers with replacement, retaining each sampled customer's orders across channels. Each guest order forms its own cluster because guest identity is unknown. For each of 500 seeded resamples, aggregate sale-order spending/count separately by channel, then subtract Store mean from Online mean. Percentiles 2.5 and 97.5 form a descriptive interval. Clustering acknowledges repeat buyers, but assumes distinct clusters are independent. Five hundred replicates are adequate for a teaching demonstration, not a precision guarantee. This does not test causal channel uplift: selection, promotion and product-mix confounding remain, and all behaviour was generated.

## Engineering choices and alternatives

Integer cents avoid binary-money drift; SQL BIGINT avoids 32-bit total overflow. Explicit validation/quarantine is preferable to silently coercing invalid prices. A star schema with single-direction relationships prevents ambiguous filters; a separate region key on the fact allows simple regional RLS. Store/customer dimensions carry attributes but are not also linked through region in the BI relationship graph.

T-SQL is the primary deliverable: TRY_CONVERT dates, dbo schema, GO batches, indexes, views, CTEs, window functions and a parameterised stored procedure. DuckDB uses TRY_CAST, date_diff, CREATE OR REPLACE VIEW and local columnar storage; it has no equivalent stored-procedure/RLS service. Python handles loads in both engines. SQL Server has an ownership marker before project-table replacement. This is a rebuild teaching pipeline, not an incremental enterprise ingestion service.

Power BI uses native PBIP plus PBIR JSON and a TMSL model.bim (supported text-based semantic model representation). Public JSON schemas validate structure; they cannot validate DAX/M execution, native layout or security behaviour. The generated DataFolder parameter is the only machine-local path, updated automatically on each run. Report edits are preserved unless --rebuild-powerbi is explicitly supplied.

Ruff, jsonschema, ReportLab and pypdf are development/verification/documentation utilities. They do not expand the business platform beyond Python, SQL and Power BI. No Fabric deployment, cloud cost or unnecessary predictive library is introduced for this analyst project.

## Change discipline

The pinned source files and lockfile define a reproducible historical snapshot. --download fetches the same archives and rejects unexpected hashes; it is not a silent update to newer periods. To extend coverage, review series definitions/revisions, update source manifests and date configuration, regenerate and reconcile all expected numbers, and update the interview assets. Study materials describe this delivered baseline. Do not quietly change seeds and retain old CV figures.

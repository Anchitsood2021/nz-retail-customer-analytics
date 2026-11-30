# Data quality

The benchmark archive and extract hashes are checked before generation. Series identifiers, period uniqueness, 42 monthly periods and all 16 regions are required. Original periods are read as strings: a float conversion would turn October `.10` into `.1`, an ingestion bug caught and fixed before delivery. A regression test checks October and monthly continuity.

The synthetic source deliberately contains defects. Actual counts from this run:

| Check | Result |
|---|---|
| raw_rows | 194462 |
| exact_duplicates_removed | 250 |
| normalised_event_labels | 500 |
| quarantined_rows | 40 |
| clean_rows | 194172 |
| sale_lines | 186001 |
| return_lines | 8171 |

Quarantine reasons: {"invalid_date": 10, "invalid_quantity": 10, "unknown_product_key": 10, "negative_unit_amount": 10}. Each quarantined row is retained in data/processed/quarantine.csv. Exact duplicates are dropped; conflicting duplicate line IDs fail the pipeline rather than selecting an arbitrary winner. Event labels are stripped and title-cased before business validation.

Rules: whole-number keys/quantity/prices, valid dates in observed coverage, nonzero quantity, known dimensional keys, nonnegative unit prices/costs, discount 0–100, store/customer-region consistency and Sale/Return sign consistency. A return must reference a unique earlier sale, reverse its complete quantity and monetary values, and occur only once. No imputation of bad money or keys is permitted.

Seven monetary columns are compared row by row between pandas and independent SQL; RFM values and labels are compared for every registered customer; KPIs are compared on five time/region slices. Counts/cents/categories match exactly; floating ratios use an absolute tolerance of 1e-9. SQL also checks accounting identities, return reversals, order consistency, repeated returns and the RFM population.

Data calendar includes all financial-year dates through 31/03/2027, even though observations end 30/09/2026. Dates with no transactions are distinct from missing source dates. Local anniversaries are store-town specific, not assumed to cover entire statistical regions. Tests check Matariki dates, FY boundaries, guest exclusion, empty denominators, deterministic generation and full return reversal.

Known limits: deliberately constructed defects do not cover every real POS failure; customer movement between regions, exchanges, partial returns, chargebacks and variable GST treatment are outside the generator. Business-approved rules and a reject-rate alert would be required for real feeds. No silently corrected financial discrepancy remains in the verified baseline.

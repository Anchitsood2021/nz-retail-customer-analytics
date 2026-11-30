"""Generate documentation whose numbers and schemas must follow the actual run."""
from __future__ import annotations

import ast
import json
from typing import Any

import pandas as pd

from src.utils import ROOT


def save(relative: str, content: str) -> None:
    """Write a UTF-8 document with stable newlines."""
    path = ROOT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")


DESCRIPTIONS = {
    'Series_reference': 'Original Stats NZ series identifier, preserved without renaming.',
    'adjustment': 'Actual/unadjusted benchmark series; not seasonally adjusted.',
    'reason': 'Semicolon-delimited quarantine reasons retained for audit.',
    'line_id': 'Unique sale or return event-line identifier; never an order count.',
    'original_line_id': 'Original sale line for a return; equal to line_id on the original sale.',
    'order_id': 'Purchase order identifier shared by its sale lines and subsequent returns.',
    'event_date': 'Date revenue or its reversal is recognised; ISO date in CSV.',
    'event_type': 'Sale or Return after normalisation; source deliberately contains messy labels.',
    'region_key': 'Sales/fulfilment region key 1-16; customer zero has region zero.',
    'store_key': 'Fulfilment store identifier, including online orders.',
    'customer_key': 'Registered customer identifier; zero is an unidentified guest.',
    'product_key': 'Product identifier, 1-250.', 'channel_key': '1 Store, 2 Online.',
    'quantity': 'Signed whole units; positive sales and negative full-line returns.',
    'unit_price_cents': 'Positive unit selling price before discount and GST, in NZD cents.',
    'unit_cost_cents': 'Positive unit cost excluding GST, in NZD cents.',
    'discount_pct': 'Whole percentage discount from the list selling price.',
    'gross_sales_cents': 'Signed quantity multiplied by unit price; before discount and GST.',
    'discount_cents': 'Signed discount rounded per line, half away from zero.',
    'net_sales_cents': 'Gross sales minus discount, excluding GST; returns negative.',
    'gst_cents': '15% of net sales rounded per line, half away from zero.',
    'sales_incl_gst_cents': 'Net sales plus line GST.',
    'cost_cents': 'Signed units multiplied by unit cost.',
    'profit_cents': 'Net sales minus cost; gross profit, not operating profit.',
    'date_key': 'Integer YYYYMMDD key joining to DimDate.', 'date': 'Unique complete calendar date.',
    'year': 'Calendar year.', 'month_number': 'Calendar month 1-12.', 'month_start': 'First day of calendar month.',
    'year_month': 'Sortable YYYY-MM label.', 'fiscal_year': 'Financial year ENDING in this year; April-March.',
    'fiscal_month': 'April=1 through March=12.', 'weekday_number': 'Monday=1 through Sunday=7.',
    'is_weekend': '1 on Saturday or Sunday; otherwise 0.',
    'national_holiday': 'NZ national public holiday name, empty when none; observed dates included.',
    'is_national_holiday': '1 for a national holiday; otherwise 0.',
    'is_observed_data': '1 through 30/09/2026, 0 for later calendar dates.',
    'region_name': 'Stats NZ label for one of the 16 regions.',
    'benchmark_share': 'Region share of actual core retail sales, September 2026 quarter, ex GST.',
    'holiday_subdivision': 'python-holidays NZ subdivision code for the representative store town.',
    'store_name': 'Fictional Harbour Retail store label.', 'town': 'Representative town used for holiday assignment.',
    'customer_label': 'Artificial label; never a real name.', 'is_registered': '1 registered, 0 unidentified guest.',
    'category': 'One of five synthetic merchandise categories.',
    'list_price_cents': 'Synthetic base price excluding GST before yearly price uplift.',
    'standard_cost_cents': 'Synthetic base cost excluding GST before yearly cost uplift.',
    'product_name': 'Artificial merchandise label.', 'channel_name': 'Store or Online.',
    'holiday_name': 'National or local holiday observed at the store town; empty when none.',
    'is_public_holiday': '1 for a national or local holiday at this store, otherwise 0.',
    'user_upn': 'Fictional example.com identity for testing dynamic regional RLS.',
    'as_of_date': 'Fixed RFM snapshot cutoff 30/09/2026.',
    'recency_days': 'Days since last purchase up to cutoff; null for never-purchasers.',
    'frequency_orders': 'Distinct purchase orders in the inclusive last 365 days.',
    'monetary_cents': 'Signed net spending in the 365-day event window, excluding GST.',
    'r_score': 'Recency score 1-5; higher is more recent.', 'f_score': 'Frequency score 1-5; higher is more orders.',
    'm_score': 'Monetary score 1-5; higher is more net spending.',
    'segment': 'Priority-based RFM label; rules in METHODOLOGY.md.',
    'quality_reasons': 'Semicolon-delimited validation failure reasons; row excluded from clean fact.',
    'quarantine_reason': 'Validation failure reasons; row excluded from clean fact.',
    'series_reference': 'Unmodified Stats NZ source series identifier.',
    'sector': 'ECT Durables or Apparel benchmark sector.',
    'value_nzd': 'Original aggregate multiplied by 10^Magnitude into NZD.',
    'quarter_start': 'First date of source quarter.', 'quarter_end': 'Last date of source quarter.',
    'period': 'Stats NZ period retained as text to preserve October .10.',
    'gst_basis': 'Whether source values include or exclude GST.',
    'source_series': 'Stats NZ series identifier used for the extract.',
    'source_period': 'Original Stats NZ period retained as text.',
    'source_status': 'Stats NZ observation status flag, retained for revisions/provisional values.',
}


def table(headers: list[str], rows: list[list[Any]]) -> str:
    """Create a compact Markdown table, escaping pipes and line breaks."""
    def clean(value: Any) -> str:
        return str(value).replace('|', '\\|').replace('\n', ' ')
    return '| ' + ' | '.join(headers) + ' |\n|' + '|'.join(['---'] * len(headers)) + '|\n' + '\n'.join('| ' + ' | '.join(map(clean, row)) + ' |' for row in rows)


def build_documentation(dimensions: dict[str, pd.DataFrame], fact: pd.DataFrame, scored: pd.DataFrame,
                        quality: dict[str, Any], scopes: dict[str, Any], insights: dict[str, Any],
                        statistics: dict[str, Any], config: dict[str, Any]) -> None:
    """Build current data dictionary, acceptance numbers and stakeholder findings."""
    frames = {**dimensions, 'fact_sales': fact, 'rfm_customer': scored}
    for path in sorted((ROOT / 'data/sample').glob('benchmark_*.csv')):
        frames[path.stem] = pd.read_csv(path)
    frames['transactions_raw'] = pd.read_csv(ROOT / 'data/raw/transactions.csv')
    frames['quarantine'] = pd.read_csv(ROOT / 'data/processed/quarantine.csv')
    dictionary = ['# Data dictionary', 'CSV dates use ISO 8601 for reliable interchange; report dates use dd/mm/yyyy. All money is NZD. Transaction money is integer cents. Null recency means no purchase; it is not zero. Empty holiday text means no holiday. No direct personal identifiers exist.',
                  'Table grain: FactSales one sale/return line; RFM one registered customer at one fixed cutoff; store_calendar one store/date; SecurityUserRegion one identity/allowed-region pair. Dimensions have unique keys. Benchmarks are public aggregates. SQL raw staging retains every field as text; clean SQL types are explicit in 01_ddl.sql.']
    missing = set()
    for name, frame in frames.items():
        source = 'Stats NZ frozen extract, config/sources.json' if name.startswith('benchmark_') else 'Seeded generator src/generation.py'
        if name == 'rfm_customer':
            source = 'src/analysis.py:rfm; independently reconciled to SQL'
        if name == 'fact_sales':
            source = 'src/cleaning.py; independently computed SQL monetary fields'
        if name == 'security_user_region':
            source = 'run_pipeline.py; fictional demonstration identities'
        rows = []
        for col in frame.columns:
            if col not in DESCRIPTIONS:
                missing.add(col)
            example = frame[col].dropna().iloc[0] if frame[col].notna().any() else 'NULL'
            dtype = 'DATE' if pd.api.types.is_datetime64_any_dtype(frame[col]) else 'BIGINT' if pd.api.types.is_integer_dtype(frame[col]) else 'FLOAT' if pd.api.types.is_float_dtype(frame[col]) else 'TEXT'
            rows.append([col, dtype, DESCRIPTIONS.get(col, col.replace('_', ' ').capitalize()), source, str(example)[:100]])
        dictionary.extend([f'## {name} ({len(frame):,} rows)', table(['Column', 'Logical type', 'Meaning', 'Source', 'Example'], rows)])
    if missing:
        raise ValueError(f'Add explicit dictionary descriptions for: {sorted(missing)}')
    dictionary.extend(['## SQL-only objects',
        '`stg_sales_raw`: same 14 fields as transactions_raw, all NVARCHAR(100) in T-SQL or VARCHAR in DuckDB, deliberately untrusted. `vw_staging`: parsed, normalised distinct source rows; the same columns with integer/date types plus is_valid INTEGER (1 accepted by SQL row checks, 0 rejected). `rfm_customer` is a SQL view with the same fields as rfm_customer.csv. `vw_monthly_performance`: one observed month; month_start DATE, year_month TEXT, net_sales_cents/profit_cents BIGINT, purchase_orders count, prior_year_sales_cents nullable BIGINT (12-month lag), trailing_3_month_sales_cents BIGINT (partial windows for first two months), yoy_growth nullable FLOAT ratio. `portfolio_metadata`: project_id TEXT ownership marker protecting other databases. See 04_analysis.sql for executable definitions.',
        '## Power BI-only objects',
        '`_Measures[measure_anchor]` is a hidden integer 0 supporting the measure table; it has no business meaning. `MetricSelector[Metric]` is the display label; `[Metric Fields]` contains NAMEOF measure references; `[Metric Order]` is 0, 1 or 2. They select Net Sales, Gross Profit or Gross Margin. All 21 measures, units and explanations are in powerbi/measures.dax. Dataset parameters DataBackend, DataFolder, SqlServer and SqlDatabase are connection settings, not business data.',
        '## Published analytical outputs',
        'reports/expected_values.csv: scope TEXT, metric TEXT, exact_value NUMBER (cents where named), display_value NUMBER (NZD or ratios), unit TEXT. reports/metrics.json preserves exact numeric totals. Category/region/month reports aggregate the fact at their named grain; gross_margin is profit/net sales. benchmark_comparison adds benchmark_shape, retailer_index and benchmark_index (period mean 100). regional_performance adds calibration_quarter_share and share_difference_pp. segment_performance has segment, customers and monetary_cents. statistics.json defines its estimate and bootstrap interval. These are presentation outputs, never joined back to the event fact.'
    ])
    save('docs/DATA_DICTIONARY.md', '\n\n'.join(dictionary))
    expected = ['# Power BI expected values', '**USER-VERIFIED — pending your verification.** Values below were calculated in pandas and reconciled to independent SQL. They are acceptance targets, not evidence that DAX or visuals ran.',
                'Clear all slicers first. All data = 01/04/2023–30/09/2026, all regions/channels/products. Auckland = same dates, region Auckland. FY2026 = 01/04/2025–31/03/2026. FY2027 YTD = 01/04/2026–30/09/2026. FY2026 comparable YTD = 01/04/2025–30/09/2025. Use display units None and two decimal places for NZD/percentages; counts exact. Full precision controls are in reports/expected_values.csv.']
    mapping = {'Net Sales': 'net_sales_cents', 'Gross Profit': 'profit_cents', 'Cost of Goods': 'cost_cents', 'GST': 'gst_cents', 'Sales Including GST': 'sales_incl_gst_cents', 'Gross Margin': 'gross_margin', 'Purchase Orders': 'purchase_orders', 'Average Order Value': 'average_order_value_nzd', 'Active Customers': 'active_customers', 'Repeat Customers': 'repeat_customers', 'Repeat Purchase Rate': 'repeat_purchase_rate', 'Sold Units': 'sold_units', 'Returned Units': 'returned_units', 'Return Unit Rate': 'return_unit_rate'}
    for scope, metrics in scopes.items():
        rows = []
        for measure, key in mapping.items():
            v = metrics[key]
            display = f'NZ${v / 100:,.2f}' if key.endswith('_cents') else f'NZ${v:,.2f}' if key.endswith('_nzd') else f'{v:.2%}' if key in ['gross_margin', 'repeat_purchase_rate', 'return_unit_rate'] else f'{v:,}'
            rows.append([measure, display, repr(v)])
        expected.extend([f'## {scope}', table(['DAX measure', 'Expected display', 'Exact Python value (cents where named)'], rows)])
    expected.extend(['## Time intelligence and fixed snapshot',
        f"With the FY2027 YTD date range, Net Sales PY and Prior Fiscal YTD Net Sales both show NZ${scopes['FY2026 comparable YTD']['net_sales_cents']/100:,.2f}. Fiscal YTD Net Sales shows NZ${scopes['FY2027 YTD']['net_sales_cents']/100:,.2f}; both YoY Growth and Fiscal YTD YoY Growth show {insights['fiscal_ytd_yoy_growth']:.2%}. With no date filter, fiscal YTD measures deliberately cap at 30/09/2026; ordinary Net Sales remains whole-history. For FY2024 dates, Net Sales PY is blank (no prior data).",
        f"Segment Customers = {len(scored):,}; Snapshot Monetary Value = NZ${scored.monetary_cents.sum()/100:,.2f}. Snapshot dates stay fixed at 30/09/2026. Date/channel/product filters must not resegment customers.",
        table(['Segment', 'Customers'], [[k, v] for k, v in sorted(insights['rfm_segments'].items())]),
        f"Auckland RLS: Segment Customers = {int((scored.region_key == 2).sum()):,}; Snapshot Monetary Value = NZ${scored.loc[scored.region_key == 2, 'monetary_cents'].sum()/100:,.2f}.",
        'Unknown RLS identity: no region/store/registered-customer labels or transactions. Net Sales and ratio cards are BLANK; Purchase Orders and Active Customers are 0 by COALESCE. Segment Customers is BLANK on an empty snapshot. Do not replace missing revenue with a plausible 0 in the model.'
    ])
    save('powerbi/EXPECTED_VALUES.md', '\n\n'.join(expected))
    all_data = scopes['All data']
    save('reports/INSIGHT_REPORT.md', f'''# Stakeholder brief: Harbour Retail

**Fictional retailer, observed event period 01/04/2023–30/09/2026.** Audience: commercial director, regional operations and CRM analyst. Decision: where to investigate margin and how to define a testable retention pilot. None of these numbers describes an actual retailer.

Net sales were **NZ${all_data['net_sales_cents']/100:,.2f}** across **{all_data['purchase_orders']:,}** purchase orders. Gross profit was **NZ${all_data['profit_cents']/100:,.2f}**, a **{all_data['gross_margin']:.2%}** aggregate margin. This excludes rent, payroll, freight and overhead, so it is not net profit.

Auckland contributed **NZ${insights['top_region_sales_cents']/100:,.2f} ({insights['top_region_share']:.2%})**. Prioritise Auckland operational reviews because it is the largest simulated exposure; do not infer that other regions are less valuable or less deserving of service. Compare comparable stores and product mix before allocating resources.

Electronics had the lowest category margin, **{insights['lowest_category_margin']:.2%}**. The generator deliberately gives Electronics a higher cost ratio. Investigate discounts, returns and mix in a real business before asserting that a manager caused this result. Proposed owner: commercial analyst; proposed next action: audit ten low-margin baskets and design a discount test with contribution-margin guardrails.

FY2027 YTD net sales were **NZ${scopes['FY2027 YTD']['net_sales_cents']/100:,.2f}**, compared with **NZ${scopes['FY2026 comparable YTD']['net_sales_cents']/100:,.2f}** for the matching six months, **{insights['fiscal_ytd_yoy_growth']:.2%}** growth. Purchase orders changed from {scopes['FY2026 comparable YTD']['purchase_orders']:,} to {scopes['FY2027 YTD']['purchase_orders']:,}; price, discounts and mix must be separated before calling this volume growth.

The fixed RFM snapshot contains {insights['rfm_segments']['Champions']:,} Champions, {insights['rfm_segments']['At risk']:,} At risk and {insights['rfm_segments']['Inactive']:,} Inactive customers. Inactive means no purchase in the last 365 days, including never-purchasers; it does not establish churn. Proposed CRM pilot: permissioned random assignment within eligible customers, a holdout, a predeclared incremental gross-profit outcome and contact-frequency controls. No campaign was run and no retention uplift is claimed.

Online minus store mean sale-order value was NZ${statistics['estimate_nzd']:.2f}, with a 95% customer-cluster bootstrap interval [NZ${statistics['ci_95_low_nzd']:.2f}, NZ${statistics['ci_95_high_nzd']:.2f}] from {statistics['bootstrap_replicates']} resamples and {statistics['clusters']:,} clusters. This statistic excludes returns; it differs from the executive event-period AOV. Synthetic observational differences do not establish a causal channel effect.

Benchmark diagnostics: monthly index correlation {insights['benchmark_monthly_correlation']:.4f}; regional quarter-share mean absolute difference {insights['regional_share_mean_absolute_error_pp']:.3f} percentage points. Both assess calibration to inputs used by the generator. Neither is predictive validation, market-share estimation or evidence of realistic customer behaviour.

Evidence: reports/metrics.json, statistics.json, category_performance.csv, regional_performance.csv, segment_performance.csv and benchmark_comparison.csv. Technical and governance limits are in docs/METHODOLOGY.md and docs/ETHICS_PRIVACY.md.
''')
    save('docs/DATA_QUALITY.md', f'''# Data quality

The benchmark archive and extract hashes are checked before generation. Series identifiers, period uniqueness, 42 monthly periods and all 16 regions are required. Original periods are read as strings: a float conversion would turn October `.10` into `.1`, an ingestion bug caught and fixed before delivery. A regression test checks October and monthly continuity.

The synthetic source deliberately contains defects. Actual counts from this run:

{table(['Check', 'Result'], [[k, v] for k, v in quality.items() if k != 'quarantine_reasons'])}

Quarantine reasons: {json.dumps(quality['quarantine_reasons'], ensure_ascii=False)}. Each quarantined row is retained in data/processed/quarantine.csv. Exact duplicates are dropped; conflicting duplicate line IDs fail the pipeline rather than selecting an arbitrary winner. Event labels are stripped and title-cased before business validation.

Rules: whole-number keys/quantity/prices, valid dates in observed coverage, nonzero quantity, known dimensional keys, nonnegative unit prices/costs, discount 0–100, store/customer-region consistency and Sale/Return sign consistency. A return must reference a unique earlier sale, reverse its complete quantity and monetary values, and occur only once. No imputation of bad money or keys is permitted.

Seven monetary columns are compared row by row between pandas and independent SQL; RFM values and labels are compared for every registered customer; KPIs are compared on five time/region slices. Counts/cents/categories match exactly; floating ratios use an absolute tolerance of 1e-9. SQL also checks accounting identities, return reversals, order consistency, repeated returns and the RFM population.

Data calendar includes all financial-year dates through 31/03/2027, even though observations end 30/09/2026. Dates with no transactions are distinct from missing source dates. Local anniversaries are store-town specific, not assumed to cover entire statistical regions. Tests check Matariki dates, FY boundaries, guest exclusion, empty denominators, deterministic generation and full return reversal.

Known limits: deliberately constructed defects do not cover every real POS failure; customer movement between regions, exchanges, partial returns, chargebacks and variable GST treatment are outside the generator. Business-approved rules and a reject-rate alert would be required for real feeds. No silently corrected financial discrepancy remains in the verified baseline.
''')
    walkthrough = ['# Code and file walkthrough', 'Read this alongside EXPLAIN_THIS_PROJECT.md. Line numbers below refer to this generated version. Production logic is in src, and notebooks only consume its outputs.']
    for path in sorted(ROOT.glob('src/*.py')) + [ROOT / 'run_pipeline.py'] + sorted((ROOT / 'scripts').glob('*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        functions = [(node.name, node.lineno, ast.get_docstring(node) or 'Implementation helper; read its callers and tests.') for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))]
        walkthrough.extend([f'## {path.relative_to(ROOT).as_posix()}', ast.get_docstring(tree) or 'Project utility.', table(['Function/class', 'Line', 'Purpose'], [[a, b, c] for a, b, c in functions])])
    save('docs/CODE_WALKTHROUGH.md', '\n\n'.join(walkthrough))


def write_verification(verification: dict[str, Any]) -> None:
    """Record actual machine execution separately from pending native UI checks."""
    sql_path = ROOT / 'reports/sqlserver_verification.json'
    native = json.loads(sql_path.read_text()) if sql_path.exists() else {'status': 'NOT EXECUTED'}
    save('docs/VERIFICATION.md', f'''# Verification report

## Automated data and SQL checks

Commands: `python run_pipeline.py`, `python -m pytest -q`, `python -m ruff check .`. Native SQL uses `python scripts/verify_sqlserver.py` or `python run_pipeline.py --sqlserver`. The primary evidence below is written by the pipeline, not a manually entered PASS label. Additional final delivery checks are recorded in reports/delivery_verification.json.

```json
{json.dumps(verification, indent=2, ensure_ascii=False)}
```

## Native SQL Server check

The following is the saved independent T-SQL execution result. Default offline runs do not re-run SQL Server. The dedicated database is rebuilt only after checking its project ownership marker.

```json
{json.dumps(native, indent=2, ensure_ascii=False)}
```

## Power BI check

**USER-VERIFIED — pending your verification.** No Desktop automation or native DAX execution was performed for delivery. Public JSON schema validation and model reference checks do not prove native report rendering or interactions. Follow powerbi/BUILD_GUIDE.md and compare every measure in powerbi/EXPECTED_VALUES.md. Record date, Desktop version, actual values and PASS/FAIL in powerbi/USER_VERIFICATION.csv. Do not change the status to completed until you run each check.

## Workbook and PDF checks

The final workbook/PDF are checked by file readback and image rendering, without controlling Excel or a desktop application. Detailed results and artefact hashes are in reports/delivery_verification.json. Native Excel UI behaviour is not asserted. The study workbook contains text, not financial formulas requiring Excel recalculation.

## Execution limits

Windows/Python versions above are executed evidence. macOS/Linux README commands and the hosted GitHub Actions runner are supplied but were not run here. No report was published, no Service identity was assigned, no gateway or scheduled refresh was exercised, and no business intervention occurred. Power BI Service checks are pending and require your own account and licences. Dataset benchmark dates are pinned, not live estimates of today's retail economy.
''')

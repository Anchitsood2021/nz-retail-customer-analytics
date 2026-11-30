"""Generate review checklists, source index and a narrative exploration notebook."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from src.documentation import save, table
from src.utils import ROOT, write_csv, write_json


def main() -> None:
    """Keep reproducible support content tied to the supplied model and controls."""
    bank = json.loads((ROOT / 'docs/interview_bank.json').read_text(encoding='utf-8'))
    sources = bank['sheets']['Sources']
    research = '''# Research record: Auckland analyst portfolio

Research checked 29–30/11/2026. This is a small purposive sample of advertised roles and published hiring guidance, not a labour-market census. Listings can close or change; the sample establishes why these skills were selected, not that every employer uses the same stack or interview process.

## Job requirements mapped to evidence

| Advertised context | Observed requirement | Project evidence | Boundary |
|---|---|---|---|
|Foodstuffs, Auckland customer reporting|SQL, Tableau, loyalty and customer segments; 1–3 years|SQL RFM, customer definitions, commercial story|Power BI does not establish Tableau experience|
|Intellihub, Auckland reporting|Power BI, DAX/M, SQL, Python/R and stakeholders|PBIP, complete M/DAX, pipeline, insight brief|No claim of employer systems access|
|DB Breweries, Auckland|SQL and Power BI commercial reporting|T-SQL, sales/margin definitions, regional views|No real brewery transactions|
|Woolworths senior CX, Auckland|Customer insights plus senior/NLP expectations|Segment reasoning and communication|NLP and seniority are not demonstrated by this project|
|Napier public-sector comparator|SQL, DAX, modelling, requirements and quality|Reconciliation, model and metric contracts|Different city and seniority; not an Auckland vacancy|
|Freightways Auckland comparator|SQL, Power BI, Fabric|SQL/BI foundation|Fabric implementation is reserved for Project 5|

Across this sample, the strongest repeated fit is SQL, BI modelling, data quality, customer/commercial interpretation and stakeholder explanation. Python supports reproducible preparation. A machine-learning model would not improve the fit of this particular descriptive analyst project without a valid predictive question.

## NZ hiring preparation

MBIE documents competency-based panels, STAR examples, possible presentations/exercises and referee checks. This describes one public-sector employer; it is not a universal NZ hiring sequence. Hays discusses advance/timed technical tasks and presentations as possible assessments. Prepare a recruiter-friendly project pitch, a timed grain/join/window exercise, a defensible take-home analysis and truthful behavioural examples. Ask each recruiter about format, allowed tools and evaluation criteria.

The 66 questions are original practice questions constructed from this project's code, results and those skill expectations. They are not verbatim questions attributed to the listed employers. The statistical questions build DS foundations; no predictive-ML/Fabric interview claims are made for Project 1.

## Dataset verification

RTS September 2026 quarter was released 23/11/2026; ECT October 2026 was released 12/11/2026. Downloaded archive sizes and row counts are in the source index and config/sources.json. RTS refreshes quarterly and ECT monthly. Frozen extracts align coverage through 30/09/2026, contain explicit source series identifiers and are checked against content hashes.

RTS values exclude GST; ECT values include GST and only cover card payments. Revisions, provisional flags, suppression and industry/coverage changes need attention. The pipeline selects complete unsuppressed benchmark observations and retains source context; it never fabricates replacement national statistics. Period strings must preserve trailing zeros. See METHODOLOGY.md for calibration and comparability limits.

## Source index

'''
    research += table(sources[0], sources[1:])
    save('docs/RESEARCH.md', research)
    model = json.loads((ROOT / 'powerbi/NZRetail.SemanticModel/model.bim').read_text(encoding='utf-8'))['model']
    rules = ['// RegionalManager role. Apply each expression to its named table in Manage roles.']
    for permission in model['roles'][0]['tablePermissions']:
        rules.extend(['// Table: ' + permission['name'], permission['filterExpression'], ''])
    save('powerbi/RLS_RULES.dax', '\n'.join(rules))
    metrics = json.loads((ROOT / 'reports/metrics.json').read_text())
    scopes = {'All data':'Clear region/channel/product/date filters; dates 01/04/2023–30/09/2026.',
              'Auckland':'Clear filters, select Auckland; dates 01/04/2023–30/09/2026.',
              'FY2026':'All regions/channels/products; date Between 01/04/2025 and 31/03/2026.',
              'FY2027 YTD':'All regions/channels/products; date Between 01/04/2026 and 30/09/2026.',
              'FY2026 comparable YTD':'All regions/channels/products; date Between 01/04/2025 and 30/09/2025.'}
    mapping = {'net_sales_cents':'Net Sales','profit_cents':'Gross Profit','cost_cents':'Cost of Goods','gst_cents':'GST','sales_incl_gst_cents':'Sales Including GST','gross_margin':'Gross Margin','purchase_orders':'Purchase Orders','average_order_value_nzd':'Average Order Value','active_customers':'Active Customers','repeat_customers':'Repeat Customers','repeat_purchase_rate':'Repeat Purchase Rate','sold_units':'Sold Units','returned_units':'Returned Units','return_unit_rate':'Return Unit Rate'}
    checks = []

    def check(name: str, steps: str, expected: str) -> None:
        checks.append({'check_id':f'PBI{len(checks)+1:03d}', 'check':name, 'status':'USER-VERIFIED — pending your verification',
                       'exact_steps':steps, 'expected':expected, 'actual':'', 'result':'', 'checked_date':'', 'desktop_version':'', 'notes':''})

    check('Open / refresh', 'Run pipeline; open powerbi/NZRetail.pbip yourself; Edit parameters DataBackend=CSV and correct DataFolder; Close & Apply; Refresh.', 'No parse/M/refresh errors; FactSales=194172 rows; DimDate=1461; DimCustomer=20001; RFMSnapshot=20000; Region=16; Store=40; Product=250; Channel=2; SecurityUserRegion=32.')
    for scope, values in metrics.items():
        for key, measure in mapping.items():
            value = values[key]
            expected = f'NZ${value/100:,.2f}' if key.endswith('_cents') else f'NZ${value:,.2f}' if key.endswith('_nzd') else f'{value:.2%}' if key in ['gross_margin','repeat_purchase_rate','return_unit_rate'] else f'{value:,}'
            check(scope+' / '+measure, scopes[scope]+f' Add a temporary card for [{measure}] if absent; Display units=None; money/percent 2 decimals.', expected+f'; exact control={value} (integer cents where named).')
    check('Time intelligence', scopes['FY2027 YTD']+' Add Net Sales PY, Fiscal YTD Net Sales, Prior Fiscal YTD Net Sales, YoY Growth and Fiscal YTD YoY Growth cards.', 'PY=NZ$3,599,759.05; fiscal YTD=NZ$3,692,954.24; prior fiscal YTD=NZ$3,599,759.05; both growth=2.59%.')
    check('Missing prior history', 'Select 01/04/2023–31/03/2024, all dimensions; inspect Net Sales PY and YoY Growth.', 'Both BLANK, because there is no prior-year data.')
    check('Fixed snapshot', 'Customers page; clear region; inspect cards and segment table. Test a temporary DimDate slicer, then remove it.', '20000 customers; monetary=NZ$6,534,899.11; At risk 981, Champions 437, Developing 8028, Inactive 9727, Loyal 113, Recent 714. Date selection does not resegment.')
    check('Auckland RLS', 'Modelling > View as: RegionalManager plus Other user manager.region02@example.com. Clear all slicers. Inspect region/store/customer label-only tables.', 'Only Auckland labels/transactions. Sales NZ$10,775,314.50; profit NZ$3,723,107.10; orders39528; snapshot7838, monetaryNZ$2,579,575.78. Guest label may remain.')
    check('All-region RLS', 'View as RegionalManager plus Other user portfolio.admin@example.com; clear slicers.', 'All16 regions; salesNZ$27,248,221.10; orders100000; snapshot20000.')
    check('Unknown-user RLS', 'View as RegionalManager plus Other user unknown@example.com; clear slicers; inspect label-only tables too.', 'No regions/stores/registered-customer labels or fact rows. Sales and ratios BLANK; Purchase Orders/Active Customers0; Segment Customers BLANK. Guest dimension label may remain without transactions.')
    check('Field parameter', 'Clear View as and slicers; Regions page; select Net sales, Gross profit, Gross margin sequentially in MetricSelector.', 'Auckland bar=NZ$10,775,314.50 then NZ$3,723,107.10 then34.55%; axis units/format change.')
    check('Drill-through', 'All dates/channels; right-click Auckland region bar > Drill through > Region detail. Use Back to return; build Back button per guide if absent.', 'Detail remains Auckland: salesNZ$10,775,314.50, profitNZ$3,723,107.10, margin34.55%, orders39528; stores only Auckland.')
    check('Report tooltip', 'All dates/channels; hover Auckland in Regions chart; tooltip set to Margin detail.', 'Tooltip shows Gross Margin34.55% and Return Unit Rate4.37%.')
    check('Bookmarks', 'Select Auckland; use ExecutiveOverview and CustomerOverview in Bookmarks pane; Data disabled.', 'Correct destination pages; existing slicer state is not reset. Customer page remains fixed snapshot.')
    check('Accessibility and layout', 'Inspect each of5 pages at100% zoom. View > Selection > Tab order. Traverse keyboard, inspect alt text and Show as a table.', 'No clipping/overlap/unreadable labels. Logical unique tab order; every visual meaningful alt text; values and units understandable without colour alone.')
    check('SQL backend parity', 'Run python run_pipeline.py --sqlserver; change DataBackend=SQLServer, set instance/database; Windows credentials; refresh.', 'All data and Auckland controls unchanged; no type/permission/source errors. Restore CSV if desired.')
    check('Service security / refresh', 'Optional: publish privately; replace example UPNs in private mapping; assign RegionalManager; test actual Viewer account and refreshed source via configured gateway.', 'Authorised Auckland viewer matches Auckland controls; unknown/unmapped viewer sees no data; refresh history succeeds. Admin/Member/Contributor is not an RLS test.')
    check('Genuine screenshots', 'After checks pass, capture Executive and Regions with visible filters; save reports/screenshots/executive.png and regions.png.', 'Actual Power BI screenshots with readable values, no account details, and no claim that Python previews are native screenshots.')
    # Preserve completed human review entries; regenerate only the initial checklist.
    path = ROOT / 'powerbi/USER_VERIFICATION.csv'
    if not path.exists():
        write_csv(pd.DataFrame(checks), path)
    notebook = {'cells':[
        {'cell_type':'markdown','metadata':{},'source':['# 01 - Explore the verified retail baseline\n','Run the pipeline first. This notebook reads outputs; all production rules live in src. All customer events are synthetic.\n','Inspect grain, monthly patterns, category margin and the fixed RFM snapshot. Explain the denominator before interpreting each chart.']},
        {'cell_type':'code','metadata':{},'execution_count':None,'outputs':[],'source':['from pathlib import Path\n','import pandas as pd\n','root = Path.cwd() if (Path.cwd() / "config").exists() else Path.cwd().parent\n','fact = pd.read_csv(root / "data/processed/fact_sales.csv", parse_dates=["event_date"])\n','fact.groupby("event_type").agg(lines=("line_id", "count"), net_sales_cents=("net_sales_cents", "sum"))']},
        {'cell_type':'markdown','metadata':{},'source':['## Reconcile before explaining\n','Expected totals: 194,172 event lines; 100,000 purchase orders; NZ$27,248,221.10 net sales. A later return belongs to its event date, not a newly created order.']},
        {'cell_type':'code','metadata':{},'execution_count':None,'outputs':[],'source':['orders = fact.loc[fact.event_type == "Sale", "order_id"].nunique()\n','sales = fact.net_sales_cents.sum() / 100\n','print({"lines": len(fact), "purchase_orders": orders, "net_sales_nzd": sales})\n','assert (len(fact), orders, int(fact.net_sales_cents.sum())) == (194172, 100000, 2724822110)']},
        {'cell_type':'markdown','metadata':{},'source':['## Commercial interpretation\n','Read the category and regional outputs. Electronics has a higher assumed cost ratio; Auckland allocation is benchmark-informed. Neither proves a real manager or intervention caused the result.']},
        {'cell_type':'code','metadata':{},'execution_count':None,'outputs':[],'source':['pd.read_csv(root / "reports/category_performance.csv").sort_values("gross_margin")']},
        {'cell_type':'code','metadata':{},'execution_count':None,'outputs':[],'source':['rfm = pd.read_csv(root / "data/processed/rfm_customer.csv")\n','rfm.groupby("segment").agg(customers=("customer_key", "count"), monetary_cents=("monetary_cents", "sum"))']},
        {'cell_type':'markdown','metadata':{},'source':['## Next discussion\n','Compare FY2027 YTD with matching prior-year dates using reports/expected_values.csv. Explain why 9,727 Inactive records are not a validated churn label, and why bootstrap channel differences are not causal. Use docs/LEARNING_NOTES.md and the interview bank for further practice.']}],
        'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.12'}},'nbformat':4,'nbformat_minor':5}
    write_json(ROOT / 'notebooks/01_explore_verified_baseline.ipynb', notebook)
    save('notebooks/README.md', '# Exploration\n\n01_explore_verified_baseline.ipynb reads pipeline outputs and explains grain, reconciliation and segments. Jupyter is optional: open with an existing notebook environment, or read the JSON/Markdown in an editor. The portable pipeline does not require Jupyter; production logic stays in src. Code cells are executed by the final delivery verifier without requiring a notebook server.')
    save('reports/screenshots/README.md', '# Native screenshot check\n\nUSER-VERIFIED — pending your verification. No native Power BI screenshots are claimed. Follow powerbi/BUILD_GUIDE.md, verify values and filters, then save executive.png and regions.png here. Current reports/figures images are labelled Python analytical previews.')
    for directory in ['data/raw', 'data/processed']:
        (ROOT / directory / '.gitkeep').touch()
    print(f'Generated source index, RLS export, {len(checks)} native acceptance checks and exploration notebook.')


if __name__ == '__main__':
    main()

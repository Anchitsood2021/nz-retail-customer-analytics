# Power BI expected values

**USER-VERIFIED — pending your verification.** Values below were calculated in pandas and reconciled to independent SQL. They are acceptance targets, not evidence that DAX or visuals ran.

Clear all slicers first. All data = 01/04/2023–30/09/2026, all regions/channels/products. Auckland = same dates, region Auckland. FY2026 = 01/04/2025–31/03/2026. FY2027 YTD = 01/04/2026–30/09/2026. FY2026 comparable YTD = 01/04/2025–30/09/2025. Use display units None and two decimal places for NZD/percentages; counts exact. Full precision controls are in reports/expected_values.csv.

## All data

| DAX measure | Expected display | Exact Python value (cents where named) |
|---|---|---|
| Net Sales | NZ$27,248,221.10 | 2724822110 |
| Gross Profit | NZ$9,389,641.66 | 938964166 |
| Cost of Goods | NZ$17,858,579.44 | 1785857944 |
| GST | NZ$4,087,281.23 | 408728123 |
| Sales Including GST | NZ$31,335,502.33 | 3133550233 |
| Gross Margin | 34.46% | 0.3445965013840849 |
| Purchase Orders | 100,000 | 100000 |
| Average Order Value | NZ$272.48 | 272.482211 |
| Active Customers | 16,207 | 16207 |
| Repeat Customers | 12,468 | 12468 |
| Repeat Purchase Rate | 76.93% | 0.7692972172518048 |
| Sold Units | 225,091 | 225091 |
| Returned Units | 9,928 | 9928 |
| Return Unit Rate | 4.41% | 0.04410660577277634 |

## Auckland

| DAX measure | Expected display | Exact Python value (cents where named) |
|---|---|---|
| Net Sales | NZ$10,775,314.50 | 1077531450 |
| Gross Profit | NZ$3,723,107.10 | 372310710 |
| Cost of Goods | NZ$7,052,207.40 | 705220740 |
| GST | NZ$1,616,315.76 | 161631576 |
| Sales Including GST | NZ$12,391,630.26 | 1239163026 |
| Gross Margin | 34.55% | 0.3455218963678508 |
| Purchase Orders | 39,528 | 39528 |
| Average Order Value | NZ$272.60 | 272.599537037037 |
| Active Customers | 6,331 | 6331 |
| Repeat Customers | 4,850 | 4850 |
| Repeat Purchase Rate | 76.61% | 0.7660717106302322 |
| Sold Units | 89,176 | 89176 |
| Returned Units | 3,897 | 3897 |
| Return Unit Rate | 4.37% | 0.043700098681259535 |

## FY2026

| DAX measure | Expected display | Exact Python value (cents where named) |
|---|---|---|
| Net Sales | NZ$7,864,381.06 | 786438106 |
| Gross Profit | NZ$2,702,412.71 | 270241271 |
| Cost of Goods | NZ$5,161,968.35 | 516196835 |
| GST | NZ$1,179,669.28 | 117966928 |
| Sales Including GST | NZ$9,044,050.34 | 904405034 |
| Gross Margin | 34.36% | 0.34362687786647 |
| Purchase Orders | 28,367 | 28367 |
| Average Order Value | NZ$277.24 | 277.23696760320087 |
| Active Customers | 10,189 | 10189 |
| Repeat Customers | 5,156 | 5156 |
| Repeat Purchase Rate | 50.60% | 0.5060359210913731 |
| Sold Units | 63,669 | 63669 |
| Returned Units | 2,896 | 2896 |
| Return Unit Rate | 4.55% | 0.04548524399629333 |

## FY2027 YTD

| DAX measure | Expected display | Exact Python value (cents where named) |
|---|---|---|
| Net Sales | NZ$3,692,954.24 | 369295424 |
| Gross Profit | NZ$1,275,247.55 | 127524755 |
| Cost of Goods | NZ$2,417,706.69 | 241770669 |
| GST | NZ$553,948.39 | 55394839 |
| Sales Including GST | NZ$4,246,902.63 | 424690263 |
| Gross Margin | 34.53% | 0.3453190771191359 |
| Purchase Orders | 13,095 | 13095 |
| Average Order Value | NZ$282.01 | 282.01254219167623 |
| Active Customers | 6,555 | 6555 |
| Repeat Customers | 2,321 | 2321 |
| Repeat Purchase Rate | 35.41% | 0.3540808543096873 |
| Sold Units | 29,600 | 29600 |
| Returned Units | 1,226 | 1226 |
| Return Unit Rate | 4.14% | 0.04141891891891892 |

## FY2026 comparable YTD

| DAX measure | Expected display | Exact Python value (cents where named) |
|---|---|---|
| Net Sales | NZ$3,599,759.05 | 359975905 |
| Gross Profit | NZ$1,234,100.60 | 123410060 |
| Cost of Goods | NZ$2,365,658.45 | 236565845 |
| GST | NZ$539,969.54 | 53996954 |
| Sales Including GST | NZ$4,139,728.59 | 413972859 |
| Gross Margin | 34.28% | 0.3428286679354275 |
| Purchase Orders | 13,102 | 13102 |
| Average Order Value | NZ$274.75 | 274.748820790719 |
| Active Customers | 6,508 | 6508 |
| Repeat Customers | 2,287 | 2287 |
| Repeat Purchase Rate | 35.14% | 0.3514136447449293 |
| Sold Units | 29,399 | 29399 |
| Returned Units | 1,379 | 1379 |
| Return Unit Rate | 4.69% | 0.04690635735909385 |

## Time intelligence and fixed snapshot

With the FY2027 YTD date range, Net Sales PY and Prior Fiscal YTD Net Sales both show NZ$3,599,759.05. Fiscal YTD Net Sales shows NZ$3,692,954.24; both YoY Growth and Fiscal YTD YoY Growth show 2.59%. With no date filter, fiscal YTD measures deliberately cap at 30/09/2026; ordinary Net Sales remains whole-history. For FY2024 dates, Net Sales PY is blank (no prior data).

Segment Customers = 20,000; Snapshot Monetary Value = NZ$6,534,899.11. Snapshot dates stay fixed at 30/09/2026. Date/channel/product filters must not resegment customers.

| Segment | Customers |
|---|---|
| At risk | 981 |
| Champions | 437 |
| Developing | 8028 |
| Inactive | 9727 |
| Loyal | 113 |
| Recent | 714 |

Auckland RLS: Segment Customers = 7,838; Snapshot Monetary Value = NZ$2,579,575.78.

Unknown RLS identity: no region/store/registered-customer labels or transactions. Net Sales and ratio cards are BLANK; Purchase Orders and Active Customers are 0 by COALESCE. Segment Customers is BLANK on an empty snapshot. Do not replace missing revenue with a plausible 0 in the model.

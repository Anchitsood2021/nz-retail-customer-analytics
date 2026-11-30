# Explain this project

Use the language below only after personally running the work and understanding the code. The build was AI-assisted. Portfolio evidence is valid, but it must not be represented as employment experience, a real customer campaign or realised commercial impact.

## 30-second pitch

I built an AI-assisted NZ retail analytics portfolio around a fictional retailer with 100,000 purchase orders. Python generates and validates the data, T-SQL and DuckDB independently reconcile the ledger, and a text-based Power BI project exposes sales, margin and regional customer segments. The baseline has NZ$27.25 million in simulated net sales. Real Stats NZ aggregates inform seasonality and regional allocation; every customer record is synthetic.

## Two-minute pitch

The business question is where a commercial team should investigate performance and customer activity. I started by defining the fact grain: one sale or return line, not one order. That gives 194,172 clean event lines from 100,000 purchases. I represent money in integer NZD cents and round discount/GST per line, so a return exactly reverses its original sale.

The public inputs are Stats NZ electronic card and retail trade aggregates. I document their different GST and payment coverage and compare normalised patterns rather than claim market share. The customer and cost behaviours are seeded assumptions.

Quality controls remove 250 exact duplicates, retain 40 invalid rows in quarantine and fail conflicting keys. Independent SQL recalculates seven monetary fields and the RFM snapshot, reconciling every ledger row and all 20,000 registered customers.

The simulated insights are that Auckland accounts for 39.55% of sales, Electronics has the lowest gross margin at 21.73%, and matching financial YTD sales increased 2.59%. Those guide proposed investigations, not claims of actual savings.

The Power BI source includes April–March measures, region security and executive/operational pages. Native Desktop interactions and Service security are explicitly pending user verification, with exact expected values. My strongest learning is that good analytics starts with grain, definitions and evidence before the chart.

## Five-minute pitch and demonstration sequence

**First minute: decision and source honesty.** Harbour Retail is fictional. The commercial director wants to understand sales and margin, regional managers need detail, and CRM needs an explainable starting point for a retention investigation. I focus on Auckland because it is both the largest simulated sales exposure and my target job market. The project uses real aggregate benchmarks, not real customer data. ECT and RTS have different payment, industry and GST coverage, so I use indexed seasonality and regional proportions rather than mislabel a ratio as market share.

**Second minute: financial contract and quality.** Show the architecture in README. Explain why an order can have multiple event lines and a return can be recognised in another month. Net sales excludes GST; gross profit subtracts cost but not overhead. Integer cents prevent floating-point money drift, and line-level rounding makes sale and return amounts exact opposites. Open quality.json: 194,462 raw rows become 194,172 clean rows after 250 duplicates and 40 quarantined records. Five hundred messy labels are normalised. Conflicting keys fail loudly. Explain the October period bug: numeric parsing loses .10, so source periods remain text.

**Third minute: independent evidence.** Open 03_transform.sql alongside cleaning.py. SQL starts from raw fields rather than importing Python's computed money, so agreement is meaningful. The comparison checks seven monetary columns for each event, all RFM fields and labels for 20,000 customers, and five KPI slices. Native SQL Server also executes a typed Auckland stored procedure, returning NZ$10,775,314.50, NZ$3,723,107.10 gross profit and 39,528 orders. Explain that shared business assumptions could still be wrong even when implementations agree. Show how tests cover grain, guests, dates, rounding, duplicate conflicts and return reversals.

**Fourth minute: analytical story.** Explain NZ$27,248,221.10 net sales, NZ$9,389,641.66 gross profit and the 34.46% aggregate margin. Auckland's 39.55% share reflects market calibration as well as generated purchases, not proof of better management. Electronics' low margin partly comes from the assumed cost ratio. FY2027 YTD compares six months to the same six months, giving 2.59% growth while order count is slightly lower. That invites a price/mix/discount decomposition. The fixed RFM snapshot contains 981 At risk and 437 Champions; these are transparent rules, not churn probabilities. A real retention action would require permission, a holdout and an incremental-profit metric. The bootstrap channel difference is descriptive, not causal.

**Fifth minute: model, security and next step.** Show the star diagram and explain single-direction filters. Describe the complete date table and fiscal-YTD cutoff, guest exclusions and static RFM scope. Demonstrate native visuals only after completing the checklist: field parameter, Auckland drill-through, margin tooltip, navigation bookmarks and View as regional manager. Otherwise say clearly that these checks remain pending. Finish with the learning: metric contracts and reproducible evidence make an analysis trustworthy. The next improvements are native report verification, partial-return cohorts and incremental ingestion, rather than an unjustified predictive model.

## File and function walkthrough

[CODE_WALKTHROUGH.md](CODE_WALKTHROUGH.md) lists each Python function, purpose and source line. Read it with these checkpoints:

| File group | Key reasoning to explain |
|---|---|
|config/config.yaml|Seed, coverage, population and defect-injection settings are explicit assumptions.|
|config/sources.json; benchmark_extracts.json|A URL is not enough: release, licence, content hashes and series selection define the snapshot.|
|src/ingestion.py|Read Period as text; validate series/coverage; safe archive reads; fail unexpected hashes.|
|src/generation.py|Dimension keys precede events; local RNG; benchmark-normalised date sampling; signed returns; deliberate defects.|
|src/cleaning.py|Normalisation, exact duplicates, conflict failure, row masks, quarantine and complete return validation.|
|src/analysis.py|Separate event revenue from purchase counts; retain guests in sales; RFM cutoff and rule priority; cluster bootstrap.|
|src/warehouse.py; sql/|Explicit SQL types, raw-text staging, independent money, ownership guard, views/windows/procedure/indexes and comparison.|
|src/reporting.py|Every chart and finding derives from data; unlike benchmark units become indices, not fake market share.|
|src/powerbi.py; powerbi/|Typed M, 21 measure contracts, single filter paths, region-label security and schema-checked report definitions.|
|src/documentation.py; src/study.py|Current data/schema evidence and a reproducible PDF from canonical interview content.|
|scripts/verify_exercises.py|Execute the supplied SQL/Python answer text itself and compare with independent explicit controls.|
|tests/|Small behavioural fixtures plus ledger/model structure checks; UI execution is a separate boundary.|
|notebooks/|Narrative exploration reads finished outputs; production rules stay in modules.|
|reports/|Numeric evidence, charts and verification logs; inspect exact cents before displayed percentages.|
|docs/ and outputs/project1/|Methods, ethics, learning, publishing and study assets; not a substitute for personally understanding the code.|
|.github/workflows/ci.yml|Install, lint, rebuild, test and save evidence on a hosted Windows runner; actual hosted status is pending publication.|

## Why did you make these choices?

- **Fixed RFM bands?** They remain explainable across refreshes and avoid quantile instability with tied purchase counts. They still need business validation.
- **A full rebuild?** It is easy to reproduce and inspect at this scale. Incremental logic would need stable event IDs, correction/late-arrival rules and reconciliation of changed periods.
- **No churn model?** There is no validated real churn outcome, and this is the descriptive analyst stage.
- **A complete date table?** Missing transaction days should not break calendar comparisons or 12-month lags.
- **Separate snapshot filters?** Static RFM cannot honestly behave as dynamic customer segmentation.
- **Python plus independent SQL?** A second implementation catches more than comparing two charts built from the same mistaken column.
- **No claimed Power BI PASS?** File schemas and source inspection cannot prove native M/DAX, rendering or security behaviour.

## Three portfolio STAR outlines

1. **Source integrity.** Situation: October periods could collapse during numeric parsing. Task: preserve monthly coverage. Action: retain text, validate continuity and add a regression test. Result: 42 months per sector preserved and pinned. Reflection: profile identifier/date representations before conversion.
2. **Financial rigour.** Situation: a plausible chart could conceal offsetting errors. Task: establish an auditable ledger. Action: implement independent SQL and compare every money/RFM row. Result: 194,172 ledger and 20,000 RFM records match, with zero SQL quality failures. Reflection: implementation agreement still needs a sound business contract.
3. **Honest delivery.** Situation: native report execution was not observed. Task: provide reviewable evidence. Action: separate executed tests from USER-VERIFIED checks and provide exact controls. Result: a reviewer can reproduce each claim and identify pending work. Reflection: do not invent a stakeholder reaction or say the pending work was completed.

These are project outlines. Replace actions with what you actually performed and can demonstrate. Use your genuine Excel reporting history for workplace teamwork/conflict examples.

## Glossary

| Concept | Meaning in this project |
|---|---|
|AOV|Event-period net revenue divided by distinct purchase orders.|
|Aggregate|Summary of rows at a stated grain, such as region/month.|
|Alt text|Text describing a visual's purpose for accessibility.|
|Benchmark|External aggregate used to calibrate or compare patterns.|
|Bias|Systematic distortion from selection, representation or decision rules.|
|Bookmark|Saved report navigation/display/data state; these navigation bookmarks exclude data changes.|
|Bootstrap|Resampling units with replacement to explore statistic variability.|
|Calibration|Choosing/using inputs so simulated patterns resemble a reference.|
|Causal effect|Change attributable to an intervention, not merely association.|
|CC BY 4.0|Creative Commons licence permitting reuse with attribution and other terms.|
|CI|Automated checks on versioned changes; supplied configuration is not observed hosted execution.|
|Cluster|Related observations resampled together, here a registered customer.|
|COGS|Recognised cost of goods sold; returns reverse cost.|
|Confounding|A factor affecting both exposure and outcome, complicating causal interpretation.|
|Context transition|DAX conversion of row context into filter context during measure/CALCULATE evaluation.|
|CTE|Named intermediate SQL query improving staged logic readability.|
|DAX|Power BI expression language for model calculations.|
|Dimension|A descriptive lookup table with a unique key.|
|Drill-through|Navigation to a detail page carrying a selected field context.|
|DuckDB|Local analytical SQL engine used for portable independent execution.|
|ETL|Extract, transform and load: move sources into validated analytical form.|
|Fact|Events or measurements at a defined grain; here signed sale/return lines.|
|Field parameter|Native Power BI selector that changes the field/measure used by a visual.|
|Filter context|The active set of DAX filters from slicers, relationships and expressions.|
|Fiscal YTD|Financial-year-to-date interval, here starting 1 April.|
|Foreign key|A value referencing a dimension's primary key.|
|Grain|What exactly one row represents.|
|Gross margin|Aggregate gross profit divided by aggregate net sales.|
|GST|NZ goods and services tax; 15% per taxable line in this model.|
|Hash|Content fingerprint used to detect a changed file.|
|Imputation|Replacing a missing/invalid value; deliberately avoided for bad financial rows.|
|Index|SQL structure that may improve specific access paths at storage/write cost.|
|IPP|Information Privacy Principle under the Privacy Act.|
|Leakage|Using future/outcome information unavailable at the intended decision time.|
|M|Power Query transformation language.|
|Matariki|NZ public holiday included in the date/store calendars.|
|NULL/blank|Unknown or absent value; not automatically zero.|
|PBIP/PBIR/BIM|Text project wrapper, report definition and TMSL semantic-model definition.|
|Primary key|Unique, non-null row identifier.|
|Quarantine|Retained invalid rows excluded from trusted outputs.|
|RFM|Recency, frequency and monetary customer segmentation.|
|RLS|Row-level security applying identity-dependent row filters.|
|Seed|Initial pseudorandom state used for reproducible generation.|
|Snapshot|A fixed-as-of population/feature set, not dynamically recomputed by slicers.|
|STAR|Situation, Task, Action, Result structure for a concrete behavioural example.|
|Star schema|Fact table surrounded by descriptive dimensions.|
|Stored procedure|Named, parameterised SQL routine.|
|Synthetic data|Artificial records produced from explicit assumptions.|
|T-SQL|SQL Server's SQL dialect and procedural extensions.|
|Tooltip|Contextual detail shown when hovering a visual.|
|UPN|User principal name used for identity matching.|
|Window function|SQL calculation over ordered/partitioned rows without collapsing the grain.|
|YoY|Comparison with the corresponding prior-year interval.|
|Right censoring|An eventual outcome is not yet fully observed by the cutoff.|


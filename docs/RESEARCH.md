# Research record: Auckland analyst portfolio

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

| ID | Source | URL | Use / limits | Checked |
|---|---|---|---|---|
| S01 | Stats NZ RTS September 2026 quarter | https://www.stats.govt.nz/information-releases/retail-trade-survey-september-2026-quarter/ | Quarterly aggregate benchmark; downloaded 29/11/2026; archive 210,238 bytes, 28,885 rows. | 29/11/2026 |
| S02 | Stats NZ ECT October 2026 | https://www.stats.govt.nz/information-releases/electronic-card-transactions-october-2026/ | Monthly aggregate benchmark; downloaded 29/11/2026; archive 158,527 bytes, 22,628 rows. Project truncates to September for aligned coverage. | 29/11/2026 |
| S03 | Stats NZ copyright | https://www.stats.govt.nz/about-us/copyright/ | CC BY 4.0 attribution and non-endorsement; source changes documented. | 29/11/2026 |
| S04 | ECT methodology | https://datainfoplus.stats.govt.nz/item/nz.govt.stats/3d0dfc89-6bf5-4677-8cef-3befc36f5b90 | GST-inclusive card coverage; comparability and classification caveats. | 29/11/2026 |
| S05 | Retail Trade methodology | https://datainfoplus.stats.govt.nz/item/nz.govt.stats/9a86b0b0-0e46-4d96-aa87-8c093bbddeec | Retail trade coverage and GST-exclusive aggregate definitions. | 29/11/2026 |
| S06 | Foodstuffs Customer Data & Reporting Analyst, Auckland | https://nz.linkedin.com/jobs/view/customer-data-reporting-analyst-at-foodstuffs-north-island-limited-4494976787 | SQL, Tableau, loyalty/segments; 1–3 years. Portfolio segmentation transfers; Power BI is not claimed to satisfy Tableau experience. | 29/11/2026 |
| S07 | Intellihub Reporting & Data Analyst, Auckland | https://nz.linkedin.com/jobs/view/reporting-and-data-analyst-at-intellihub-group-4491353735 | Power BI, DAX/M, SQL, Python/R and stakeholder reporting; project maps closely. | 29/11/2026 |
| S08 | DB Breweries analyst, Auckland | https://nz.seek.com/job/95445697?origin=cardTitle&ref=search-standalone&type=standard | SQL and Power BI commercial analytics; listing availability can change. | 29/11/2026 |
| S09 | Woolworths Senior CX analyst, Auckland | https://www.trademe.co.nz/a/jobs/it/business-systems-analysts/auckland/manukau-city/full-time/listing/6227194823 | Senior comparator with customer insight/NLP expectations; NLP is outside Project 1. | 29/11/2026 |
| S10 | Napier Insights Analyst | https://careers.napier.govt.nz/jobs/8676655-insights-analyst-fixed-term | Public-sector comparator: SQL, DAX, modelling, requirements and quality; not an Auckland vacancy. | 29/11/2026 |
| S11 | MBIE application information | https://jobs.mbie.govt.nz/content/Application-Information/ | Competency panels, STAR, possible exercises/presentations and reference checks. This is one employer's process, not every NZ employer. | 30/11/2026 |
| S12 | Hays: interview assessment options | https://www.hays.net.nz/blog/insights/5-interview-questions-to-secure-top-talent | Technical tests, advance tasks, timed exercises, virtual presentations and panels are possible formats. | 30/11/2026 |
| S13 | Careers NZ behavioural interviews | https://www.careers.govt.nz/assets/Uploads/behavioural-interviews.pdf | Structured behavioural preparation and concrete examples. | 29/11/2026 |
| S14 | Hays NZ data analyst roles | https://www.hays.net.nz/it/data-analyst-jobs | General role context; not a census or promise of interview questions. | 29/11/2026 |
| S15 | Careers NZ Job Hunters Workbook | https://www.careers.govt.nz/assets/EBooks/Job-Hunters-Workbook-edition-3.pdf | Application and interview preparation; use alongside current employer instructions. | 29/11/2026 |
| S16 | NZ public holidays | https://www.employment.govt.nz/leave-and-holidays/public-holidays/public-holidays-and-anniversary-dates | National and anniversary-day conventions; verify a store's actual observed locality. | 29/11/2026 |
| S17 | Privacy Commissioner: IPP3A | https://www.privacy.org.nz/resources-and-learning/a-z-topics/ipp3a/ | Indirect-collection notification requirements effective 01/05/2026, subject to exceptions. | 30/11/2026 |
| S18 | Privacy principles | https://www.privacy.org.nz/privacy-principles/ | Real-data design obligations; this synthetic demo is not a compliance certification. | 30/11/2026 |
| S19 | Te Mana Raraunga principles | https://www.temanararaunga.maori.nz/s/TMR-Maori-Data-Sovereignty-Principles-Oct-2018.pdf | Māori authority, relationships, stewardship and benefit; no endorsement inferred. | 29/11/2026 |
| S20 | Algorithm Charter | https://www.data.govt.nz/toolkit/data-ethics/government-algorithm-transparency-and-accountability/algorithm-charter | Government initiative; useful responsible-design prompts, not claimed mandatory for this retailer. | 29/11/2026 |
| S21 | Power BI projects | https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview | PBIP source format and Desktop project workflow. | 30/11/2026 |
| S22 | Power BI report folder | https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report | PBIR definition and file layout. | 30/11/2026 |
| S23 | Power BI semantic model folder | https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset | Supported text semantic model definitions, including BIM. | 29/11/2026 |
| S24 | TMSL model object | https://learn.microsoft.com/en-us/analysis-services/tmsl/model-object-tmsl?view=sql-analysis-services-2025 | Tabular model object schema. | 29/11/2026 |
| S25 | TMSL partition object | https://learn.microsoft.com/en-us/analysis-services/tmsl/partitions-object-tmsl?view=sql-analysis-services-2025 | M-based import partitions. | 29/11/2026 |
| S26 | Fabric JSON schemas | https://github.com/microsoft/json-schemas | Official public schema validation provenance; see cached schemas and retained licence. | 30/11/2026 |
| S27 | Freightways Auckland analyst comparator | https://nz.indeed.com/viewjob?jk=c99716a09feee0cc | SQL, Power BI and Fabric demand signal; Fabric remains deferred to Project 5. | 29/11/2026 |

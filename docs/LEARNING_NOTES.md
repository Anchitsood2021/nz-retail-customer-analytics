# Learning notes and four-week Project 1 practice plan

Use 20–25 hours per week. This is practice for this project only; completing it does not authorise starting Project 2. Explain each concept aloud, modify a small fixture and predict the output before running it.

| Week | Practice and evidence |
|---|---|
|1 (22 h)|Read README/methodology (3 h), trace generator and cleaning (6 h), explain 10 sample orders including a return (4 h), write joins/aggregations (6 h), rehearse a 2-minute pitch (3 h).|
|2 (23 h)|Rebuild SQL Server (4 h), explain CTE/window queries (6 h), test grain/joins and RFM boundaries (5 h), finish Python exercises (5 h), narrate data-quality evidence (3 h).|
|3 (23 h)|Follow Power BI BUILD_GUIDE (8 h), verify every expected measure (5 h), test RLS and interactions (5 h), review accessibility and capture genuine screenshots (3 h), record findings (2 h).|
|4 (22 h)|Practise 66 interview questions (8 h), run timed live coding (5 h), present the stakeholder brief (3 h), rehearse truthful STAR answers (3 h), review GitHub/CV language (3 h).|

## Free primary learning resources

- Python functions, exceptions and modules: [Python tutorial](https://docs.python.org/3/tutorial/). Trace src/utils.py and identify why file-relative paths work from another working directory.
- pandas merge/groupby/nullable values: [pandas user guide](https://pandas.pydata.org/docs/user_guide/index.html). Explain validate='many_to_one' and why joining duplicate products doubles revenue.
- NumPy seeded sampling: [random generator](https://numpy.org/doc/stable/reference/random/generator.html). Distinguish repeatability from representativeness.
- SQL joins, aggregates, CTEs and windows: [Microsoft T-SQL reference](https://learn.microsoft.com/en-us/sql/t-sql/language-reference). Execute sql/tsql/01_ddl.sql through 05_data_quality.sql using the pipeline loader; SQL scripts alone do not insert CSV data.
- SQL execution plans/indexes: [SQL Server index design guide](https://learn.microsoft.com/en-us/sql/relational-databases/sql-server-index-design-guide). Compare regional/date predicates; never promise an index speed-up without a measured plan and elapsed time.
- DuckDB types and SQL: [DuckDB documentation](https://duckdb.org/docs/stable/). Explain date_diff, BIGINT and the file database.
- Star schema: [Microsoft star schema guidance](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema). Sketch each fact's grain and one-way relationships before opening the report.
- DAX context: [CALCULATE](https://learn.microsoft.com/en-us/dax/calculate-function-dax), [DIVIDE](https://learn.microsoft.com/en-us/dax/divide-function-dax), [DATEADD](https://learn.microsoft.com/en-us/dax/dateadd-function-dax). Work through Net Sales, Repeat Customers and Fiscal YTD using the expected-value table.
- Power Query: [M language specification](https://learn.microsoft.com/en-us/powerquery-m/power-query-m-language-specification). Trace Csv.Document → promoted headers → explicit types and the CSV/SQL connection switch.
- Power BI governance: [RLS](https://learn.microsoft.com/en-us/fabric/security/service-admin-row-level-security), [accessibility](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-creating-reports). Predict unknown-user results before testing them.
- Bootstrap/statistical caution: [NIST statistical handbook](https://www.itl.nist.gov/div898/handbook/). Explain resampling units, uncertainty, confounding and why a narrow interval on synthetic data does not prove real-world impact.
- Automated testing: [pytest getting started](https://docs.pytest.org/en/stable/getting-started.html). Change a return's cost in a temporary fixture and identify the test that must fail.
- Git and automation: [Git book](https://git-scm.com/book/en/v2), [GitHub Actions Python guide](https://docs.github.com/en/actions/use-cases-and-examples/building-and-testing/building-and-testing-python). Explain the difference between supplied CI configuration and an observed green hosted run.
- NZ source literacy and ethics: follow docs/RESEARCH.md and ETHICS_PRIVACY.md. Explain GST/coverage differences and the limits of an RFM label.

## Confidence test

You are ready to present when you can reconcile NZ$27,248,221.10 without opening a chart, explain why 194,172 rows are not 194,172 orders, predict the Auckland RLS scope, explain the 365-day RFM cutoff, and distinguish demonstrated engineering from hypothetical business benefits.

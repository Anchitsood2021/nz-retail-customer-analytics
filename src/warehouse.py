"""Execute DuckDB and optional SQL Server implementations of the same ledger."""
from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import duckdb
import numpy as np
import pandas as pd
from sqlalchemy import create_engine

from src.analysis import scope_definitions
from src.cleaning import INTEGER_COLUMNS
from src.utils import ROOT, write_json

RAW_COLUMNS = ["line_id", "original_line_id", "order_id", "event_date", "event_type", "region_key", "store_key", "customer_key", "product_key", "channel_key", "quantity", "unit_price_cents", "unit_cost_cents", "discount_pct"]
MONEY_COLUMNS = ["gross_sales_cents", "discount_cents", "net_sales_cents", "gst_cents", "sales_incl_gst_cents", "cost_cents", "profit_cents"]
PRIMARY_KEYS = {"dim_region": "region_key", "dim_store": "store_key", "dim_customer": "customer_key", "dim_product": "product_key", "dim_channel": "channel_key", "dim_date": "date_key"}


def quote(name: str, engine: str) -> str:
    """Only internally defined identifiers reach this SQL renderer."""
    if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name):
        raise ValueError("Unsafe identifier")
    return f"[{name}]" if engine == "tsql" else f'"{name}"'


def render_sql(dimensions: dict[str, pd.DataFrame], config: dict[str, Any]) -> None:
    """Produce complete, readable scripts in both dialects, with no placeholders."""
    for engine in ("duckdb", "tsql"):
        directory = ROOT / "sql" / engine
        directory.mkdir(parents=True, exist_ok=True)
        def q(name: str) -> str:
            return quote(name, engine)
        prefix = "dbo." if engine == "tsql" else ""
        statements = ["-- Generated from the versioned schema by src/warehouse.py.\n-- All monetary values are signed integer NZD cents."]
        if engine == "tsql":
            db = config["sqlserver_database"]
            quote(db, engine)
            statements += [f"IF DB_ID(N'{db}') IS NULL CREATE DATABASE [{db}];\nGO\nUSE [{db}];\nGO",
                "IF OBJECT_ID(N'dbo.portfolio_metadata', N'U') IS NULL\nBEGIN\n  IF EXISTS (SELECT 1 FROM sys.tables WHERE is_ms_shipped=0)\n    THROW 51000, 'Existing database is not owned by this portfolio. Choose an empty database.', 1;\n  CREATE TABLE dbo.portfolio_metadata(project_id NVARCHAR(100) NOT NULL);\n  INSERT dbo.portfolio_metadata VALUES (N'nz-retail-customer-analytics-p1');\nEND;\nIF NOT EXISTS (SELECT 1 FROM dbo.portfolio_metadata WHERE project_id=N'nz-retail-customer-analytics-p1')\n  THROW 51001, 'Portfolio database ownership check failed.', 1;\nGO"]
        statements += [f"DROP TABLE IF EXISTS {prefix}fact_sales;", f"DROP TABLE IF EXISTS {prefix}stg_sales_raw;"]
        for name, frame in dimensions.items():
            definitions = []
            for column in frame:
                dtype = frame[column].dtype
                if pd.api.types.is_datetime64_any_dtype(dtype):
                    sql_type = "DATE"
                elif pd.api.types.is_integer_dtype(dtype):
                    sql_type = "BIGINT"
                elif pd.api.types.is_float_dtype(dtype):
                    sql_type = "FLOAT" if engine == "tsql" else "DOUBLE"
                else:
                    sql_type = "NVARCHAR(250)" if engine == "tsql" else "VARCHAR"
                definitions.append(f"  {q(column)} {sql_type} NOT NULL")
            key = PRIMARY_KEYS.get(name)
            if key:
                definitions.append(f"  PRIMARY KEY ({q(key)})")
            if name == "store_calendar":
                definitions.append("  PRIMARY KEY (date_key, store_key)")
            statements += [f"DROP TABLE IF EXISTS {prefix}{name};", f"CREATE TABLE {prefix}{name} (\n" + ",\n".join(definitions) + "\n);"]
        raw_type = "NVARCHAR(100)" if engine == "tsql" else "VARCHAR"
        statements.append(f"CREATE TABLE {prefix}stg_sales_raw (\n" + ",\n".join(f"  {q(column)} {raw_type} NOT NULL" for column in RAW_COLUMNS) + "\n);")
        fact_defs = [f"  {q(column)} " + ("DATE" if column == "event_date" else ("NVARCHAR(10)" if engine == "tsql" else "VARCHAR") if column == "event_type" else "BIGINT") + " NOT NULL" for column in RAW_COLUMNS + ["date_key"] + MONEY_COLUMNS]
        fact_defs.append("  PRIMARY KEY (line_id)")
        for dim, key in PRIMARY_KEYS.items():
            fact_defs.append(f"  FOREIGN KEY ({key}) REFERENCES {prefix}{dim}({key})")
        fact_defs += ["  CHECK (quantity <> 0)", "  CHECK (discount_pct BETWEEN 0 AND 100)", "  CHECK (net_sales_cents = gross_sales_cents - discount_cents)", "  CHECK (profit_cents = net_sales_cents - cost_cents)"]
        statements.append(f"CREATE TABLE {prefix}fact_sales (\n" + ",\n".join(fact_defs) + "\n);")
        (directory / "01_ddl.sql").write_text("\n".join(statements) + "\n", encoding="utf-8")

        casts = [f"TRY_CAST({q(c)} AS BIGINT) AS {q(c)}" for c in INTEGER_COLUMNS]
        date_cast = "TRY_CONVERT(DATE, event_date, 23)" if engine == "tsql" else "TRY_CAST(event_date AS DATE)"
        casts += [f"{date_cast} AS event_date", "CASE LOWER(LTRIM(RTRIM(event_type))) WHEN 'sale' THEN 'Sale' WHEN 'return' THEN 'Return' ELSE 'Invalid' END AS event_type"]
        create = "CREATE OR ALTER VIEW" if engine == "tsql" else "CREATE OR REPLACE VIEW"
        checks = [f"p.{c} IS NOT NULL" for c in INTEGER_COLUMNS] + [
            f"p.event_date BETWEEN '{config['start_date']}' AND '{config['end_date']}'", "p.line_id > 0", "p.order_id > 0", "p.original_line_id > 0",
            "((p.event_type='Sale' AND p.quantity>0) OR (p.event_type='Return' AND p.quantity<0))",
            "p.unit_price_cents >= 0", "p.unit_cost_cents >= 0", "p.discount_pct BETWEEN 0 AND 100"]
        checks += [f"EXISTS (SELECT 1 FROM {prefix}{dim} d WHERE d.{key}=p.{key})" for dim, key in PRIMARY_KEYS.items() if dim != "dim_date"]
        checks += [f"EXISTS (SELECT 1 FROM {prefix}dim_store s WHERE s.store_key=p.store_key AND s.region_key=p.region_key)",
                   f"(p.customer_key=0 OR EXISTS (SELECT 1 FROM {prefix}dim_customer c WHERE c.customer_key=p.customer_key AND c.region_key=p.region_key))"]
        stage = f"{create} {prefix}vw_staging AS\nWITH parsed AS (\n  SELECT DISTINCT\n    " + ",\n    ".join(casts) + f"\n  FROM {prefix}stg_sales_raw\n)\nSELECT p.*, CASE WHEN\n  " + "\n  AND ".join(checks) + "\n  THEN 1 ELSE 0 END AS is_valid\nFROM parsed p;\n"
        (directory / "02_staging.sql").write_text(stage, encoding="utf-8")
        date_key = "CAST(CONVERT(CHAR(8), event_date, 112) AS BIGINT)" if engine == "tsql" else "CAST(STRFTIME(event_date, '%Y%m%d') AS BIGINT)"
        discount = "SIGN(gross_sales_cents) * ((ABS(gross_sales_cents) * discount_pct + 50) / 100)" if engine == "tsql" else "SIGN(gross_sales_cents) * ((ABS(gross_sales_cents) * discount_pct + 50) // 100)"
        gst = f"SIGN(net_sales_cents) * ((ABS(net_sales_cents) * {config['gst_percent']} + 50) " + ("/" if engine == "tsql" else "//") + " 100)"
        transform = f"-- A return posts on its event date and reverses the original line's cents.\nINSERT INTO {prefix}fact_sales (" + ", ".join(RAW_COLUMNS + ["date_key"] + MONEY_COLUMNS) + ")\nSELECT " + ", ".join(RAW_COLUMNS) + ", date_key, gross_sales_cents, discount_cents, net_sales_cents, gst_cents,\n       net_sales_cents + gst_cents, quantity * unit_cost_cents, net_sales_cents - quantity * unit_cost_cents\nFROM (\n SELECT net.*, " + gst + " AS gst_cents\n FROM (\n  SELECT discounted.*, gross_sales_cents-discount_cents AS net_sales_cents\n  FROM (\n   SELECT gross.*, " + discount + " AS discount_cents\n   FROM (\n    SELECT " + ", ".join(RAW_COLUMNS) + f", {date_key} AS date_key, quantity*unit_price_cents AS gross_sales_cents\n    FROM {prefix}vw_staging WHERE is_valid=1\n   ) gross\n  ) discounted\n ) net\n) taxed;\n"
        transform += f"CREATE INDEX ix_fact_region_date ON {prefix}fact_sales(region_key, event_date);\nCREATE INDEX ix_fact_customer_date ON {prefix}fact_sales(customer_key, event_date);\n"
        (directory / "03_transform.sql").write_text(transform, encoding="utf-8")
        asof = config["end_date"]
        since = (pd.Timestamp(asof) - pd.Timedelta(days=config["rfm_window_days"]-1)).strftime("%Y-%m-%d")
        diff = f"DATEDIFF(day, last_purchase, CAST('{asof}' AS DATE))" if engine == "tsql" else f"DATEDIFF('day', last_purchase, CAST('{asof}' AS DATE))"
        rfm_sql = f"{create} {prefix}rfm_customer AS\nWITH customer_totals AS (\n SELECT c.customer_key, c.region_key,\n   MAX(CASE WHEN f.event_type='Sale' THEN f.event_date END) AS last_purchase,\n   COUNT(DISTINCT CASE WHEN f.event_type='Sale' AND f.event_date>='{since}' THEN f.order_id END) AS frequency_orders,\n   COALESCE(SUM(CASE WHEN f.event_date>='{since}' THEN f.net_sales_cents ELSE 0 END),0) AS monetary_cents\n FROM {prefix}dim_customer c LEFT JOIN {prefix}fact_sales f ON f.customer_key=c.customer_key AND f.event_date<='{asof}'\n WHERE c.customer_key>0\n GROUP BY c.customer_key,c.region_key\n), recency AS (\n SELECT *, {diff} AS recency_days FROM customer_totals\n), scores AS (\n SELECT *,\n CASE WHEN recency_days<=30 THEN 5 WHEN recency_days<=60 THEN 4 WHEN recency_days<=90 THEN 3 WHEN recency_days<=180 THEN 2 ELSE 1 END AS r_score,\n CASE WHEN frequency_orders>=12 THEN 5 WHEN frequency_orders>=6 THEN 4 WHEN frequency_orders>=3 THEN 3 WHEN frequency_orders>=2 THEN 2 ELSE 1 END AS f_score,\n CASE WHEN monetary_cents>=200000 THEN 5 WHEN monetary_cents>=100000 THEN 4 WHEN monetary_cents>=50000 THEN 3 WHEN monetary_cents>=20000 THEN 2 ELSE 1 END AS m_score\n FROM recency\n)\nSELECT customer_key,region_key,CAST('{asof}' AS DATE) AS as_of_date,recency_days,frequency_orders,monetary_cents,r_score,f_score,m_score,\n CASE WHEN frequency_orders=0 THEN 'Inactive'\n WHEN r_score>=4 AND f_score>=4 AND m_score>=4 THEN 'Champions'\n WHEN frequency_orders>=6 AND recency_days<=90 THEN 'Loyal'\n WHEN frequency_orders>=3 AND recency_days>90 THEN 'At risk'\n WHEN recency_days<=30 AND frequency_orders<=2 THEN 'Recent' ELSE 'Developing' END AS segment\nFROM scores;\n"
        monthly_sql = f"{create} {prefix}vw_monthly_performance AS\nWITH monthly AS (\n SELECT d.month_start, d.year_month,\n COALESCE(SUM(f.net_sales_cents),0) AS net_sales_cents, COALESCE(SUM(f.profit_cents),0) AS profit_cents,\n COUNT(DISTINCT CASE WHEN f.event_type='Sale' THEN f.order_id END) AS purchase_orders\n FROM {prefix}dim_date d LEFT JOIN {prefix}fact_sales f ON f.date_key=d.date_key\n WHERE d.is_observed_data=1 GROUP BY d.month_start,d.year_month\n), compared AS (\n SELECT *, LAG(net_sales_cents,12) OVER (ORDER BY month_start) AS prior_year_sales_cents,\n SUM(net_sales_cents) OVER (ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS trailing_3_month_sales_cents\n FROM monthly\n)\nSELECT *, 1.0*(net_sales_cents-prior_year_sales_cents)/NULLIF(prior_year_sales_cents,0) AS yoy_growth\nFROM compared;\n"
        separator = "\nGO\n" if engine == "tsql" else "\n"
        analysis = rfm_sql + separator + monthly_sql
        if engine == "tsql":
            analysis += "\nGO\nCREATE OR ALTER PROCEDURE dbo.usp_region_performance\n @RegionKey BIGINT, @FromDate DATE, @ToDate DATE\nAS\nBEGIN\n SET NOCOUNT ON;\n IF @FromDate>@ToDate THROW 51002, 'Start date must not exceed end date.', 1;\n IF NOT EXISTS (SELECT 1 FROM dbo.dim_region WHERE region_key=@RegionKey) THROW 51003, 'Unknown region.', 1;\n SELECT r.region_name, SUM(f.net_sales_cents) AS net_sales_cents, SUM(f.profit_cents) AS profit_cents,\n COUNT(DISTINCT CASE WHEN event_type='Sale' THEN order_id END) AS purchase_orders\n FROM dbo.fact_sales f JOIN dbo.dim_region r ON r.region_key=f.region_key\n WHERE f.region_key=@RegionKey AND f.event_date BETWEEN @FromDate AND @ToDate\n GROUP BY r.region_name;\nEND;\n"
        (directory / "04_analysis.sql").write_text(analysis, encoding="utf-8")
        quality = f"-- Every row is a failed-record count; zero is required.\nSELECT 'money_identity' AS check_name, COUNT(*) AS failures FROM {prefix}fact_sales WHERE net_sales_cents<>gross_sales_cents-discount_cents OR profit_cents<>net_sales_cents-cost_cents OR sales_incl_gst_cents<>net_sales_cents+gst_cents\nUNION ALL\nSELECT 'return_reversal',COUNT(*) FROM {prefix}fact_sales r LEFT JOIN {prefix}fact_sales s ON r.original_line_id=s.line_id AND s.event_type='Sale'\nWHERE r.event_type='Return' AND (s.line_id IS NULL OR r.event_date<=s.event_date OR r.quantity<>-s.quantity OR r.net_sales_cents<>-s.net_sales_cents OR r.gst_cents<>-s.gst_cents OR r.cost_cents<>-s.cost_cents)\nUNION ALL\nSELECT 'order_customer_consistency',COUNT(*) FROM (SELECT order_id FROM {prefix}fact_sales WHERE event_type='Sale' GROUP BY order_id HAVING MIN(customer_key)<>MAX(customer_key) OR MIN(store_key)<>MAX(store_key) OR MIN(event_date)<>MAX(event_date)) x\nUNION ALL\nSELECT 'duplicate_returns',COUNT(*) FROM (SELECT original_line_id FROM {prefix}fact_sales WHERE event_type='Return' GROUP BY original_line_id HAVING COUNT(*)>1) x\nUNION ALL\nSELECT 'rfm_population',ABS((SELECT COUNT(*) FROM {prefix}rfm_customer)-(SELECT COUNT(*) FROM {prefix}dim_customer WHERE customer_key>0));\n"
        (directory / "05_data_quality.sql").write_text(quality, encoding="utf-8")


def raw_as_strings(raw: pd.DataFrame) -> pd.DataFrame:
    """Load deliberately messy source values without pre-cleaning their meaning."""
    return raw[RAW_COLUMNS].astype(str)


def build_duckdb(dimensions: dict[str, pd.DataFrame], raw: pd.DataFrame, path: Path) -> duckdb.DuckDBPyConnection:
    """Build an isolated database and execute every SQL stage."""
    connection = duckdb.connect(str(path))
    # Views depend on dimensions; drop these project-owned views before rebuilding.
    for view in ("vw_staging", "rfm_customer", "vw_monthly_performance"):
        connection.execute(f"DROP VIEW IF EXISTS {view}")
    connection.execute((ROOT / "sql/duckdb/01_ddl.sql").read_text(encoding="utf-8"))
    for name, frame in dimensions.items():
        connection.register("input_frame", frame)
        connection.execute(f"INSERT INTO {name} SELECT * FROM input_frame")
        connection.unregister("input_frame")
    connection.register("input_frame", raw_as_strings(raw))
    connection.execute("INSERT INTO stg_sales_raw SELECT * FROM input_frame")
    connection.unregister("input_frame")
    for name in ("02_staging.sql", "03_transform.sql", "04_analysis.sql"):
        connection.execute((ROOT / "sql/duckdb" / name).read_text(encoding="utf-8"))
    return connection


def sql_kpis_query(where: str = "1=1") -> str:
    """Aggregate ratios from their correct components, without averaging ratios."""
    return f"""WITH filtered AS (SELECT * FROM fact_sales WHERE {where}),
customer_orders AS (SELECT customer_key,COUNT(DISTINCT order_id) AS orders FROM filtered
 WHERE event_type='Sale' AND customer_key>0 GROUP BY customer_key),
totals AS (SELECT COALESCE(SUM(net_sales_cents),0) AS net_sales_cents,
 COALESCE(SUM(cost_cents),0) AS cost_cents,COALESCE(SUM(profit_cents),0) AS profit_cents,
 COALESCE(SUM(gst_cents),0) AS gst_cents,COALESCE(SUM(sales_incl_gst_cents),0) AS sales_incl_gst_cents,
 COUNT(DISTINCT CASE WHEN event_type='Sale' THEN order_id END) AS purchase_orders,
 COALESCE(SUM(CASE WHEN event_type='Sale' THEN quantity ELSE 0 END),0) AS sold_units,
 COALESCE(-SUM(CASE WHEN event_type='Return' THEN quantity ELSE 0 END),0) AS returned_units FROM filtered),
customers AS (SELECT COUNT(*) AS active_customers,COALESCE(SUM(CASE WHEN orders>=2 THEN 1 ELSE 0 END),0) AS repeat_customers FROM customer_orders)
SELECT t.*,c.*,1.0*profit_cents/NULLIF(net_sales_cents,0) AS gross_margin,
 net_sales_cents/100.0/NULLIF(purchase_orders,0) AS average_order_value_nzd,
 1.0*repeat_customers/NULLIF(active_customers,0) AS repeat_purchase_rate,
 1.0*returned_units/NULLIF(sold_units,0) AS return_unit_rate FROM totals t CROSS JOIN customers c"""


def verify_duckdb(connection: duckdb.DuckDBPyConnection, fact: pd.DataFrame, expected_rfm: pd.DataFrame,
                  scopes: dict[str, dict[str, Any]], config: dict[str, Any]) -> dict[str, Any]:
    """Compare independently calculated rows, cents, customer scores and KPIs."""
    columns = ["line_id"] + MONEY_COLUMNS
    actual = connection.execute("SELECT " + ",".join(columns) + " FROM fact_sales ORDER BY line_id").df()
    pd.testing.assert_frame_equal(actual, fact[columns].reset_index(drop=True), check_dtype=False)
    sql_rfm = connection.execute("SELECT * FROM rfm_customer ORDER BY customer_key").df()
    pd.testing.assert_frame_equal(sql_rfm, expected_rfm.sort_values("customer_key").reset_index(drop=True), check_dtype=False)
    for name, scope in scope_definitions(config).items():
        where = f"event_date BETWEEN '{scope['start']}' AND '{scope['end']}'"
        if scope["region"] is not None:
            where += f" AND region_key={scope['region']}"
        result = connection.execute(sql_kpis_query(where)).df().iloc[0].to_dict()
        for key, value in scopes[name].items():
            if value is None:
                assert pd.isna(result[key]), (name, key)
            elif isinstance(value, int):
                assert int(result[key]) == value, (name, key, result[key], value)
            else:
                assert np.isclose(result[key], value, rtol=0, atol=1e-9), (name, key, result[key], value)
    dq = connection.execute((ROOT / "sql/duckdb/05_data_quality.sql").read_text()).df()
    if dq.failures.sum():
        raise AssertionError(dq.to_dict("records"))
    return {"ledger_rows_matched": len(actual), "rfm_rows_matched": len(sql_rfm), "kpi_scopes_matched": len(scopes), "data_quality": dq.to_dict("records")}


def run_sqlserver(dimensions: dict[str, pd.DataFrame], raw: pd.DataFrame, fact: pd.DataFrame,
                  expected_rfm: pd.DataFrame, config: dict[str, Any]) -> dict[str, Any]:
    """Build only the explicitly named, ownership-marked local portfolio database."""
    import pyodbc

    server = os.getenv("SQLSERVER_SERVER", r".\SQLEXPRESS")
    database = config["sqlserver_database"]
    if os.getenv("SQLSERVER_DATABASE", database) != database:
        raise ValueError("Change config/config.yaml to select a different database; review generated SQL first.")
    driver = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 17 for SQL Server")
    if any(token in server + driver for token in [";", "{", "}"]):
        raise ValueError("Invalid connection setting")
    settings = f"DRIVER={{{driver}}};SERVER={server};Trusted_Connection=yes;TrustServerCertificate=yes;"
    connection = pyodbc.connect(settings + "DATABASE=master;", autocommit=True, timeout=10)
    cursor = connection.cursor()
    version = cursor.execute("SELECT @@VERSION").fetchval()
    ddl = (ROOT / "sql/tsql/01_ddl.sql").read_text(encoding="utf-8")
    for batch in re.split(r"(?im)^GO\s*$", ddl):
        if batch.strip():
            cursor.execute(batch)
    connection.close()
    engine = create_engine("mssql+pyodbc:///?odbc_connect=" + quote_plus(settings + f"DATABASE={database};"), fast_executemany=True)
    with engine.begin() as target:
        for name, frame in dimensions.items():
            frame.to_sql(name, target, schema="dbo", if_exists="append", index=False, chunksize=1000)
        raw_as_strings(raw).to_sql("stg_sales_raw", target, schema="dbo", if_exists="append", index=False, chunksize=1000)
    connection = pyodbc.connect(settings + f"DATABASE={database};", autocommit=True, timeout=10)
    cursor = connection.cursor()
    for filename in ("02_staging.sql", "03_transform.sql", "04_analysis.sql"):
        for batch in re.split(r"(?im)^GO\s*$", (ROOT / "sql/tsql" / filename).read_text(encoding="utf-8")):
            if batch.strip():
                cursor.execute(batch)
    with engine.connect() as target:
        actual = pd.read_sql("SELECT line_id," + ",".join(MONEY_COLUMNS) + " FROM dbo.fact_sales ORDER BY line_id", target)
        pd.testing.assert_frame_equal(actual, fact[["line_id"] + MONEY_COLUMNS].reset_index(drop=True), check_dtype=False)
        actual_rfm = pd.read_sql("SELECT * FROM dbo.rfm_customer ORDER BY customer_key", target, parse_dates=["as_of_date"])
        pd.testing.assert_frame_equal(actual_rfm, expected_rfm.sort_values("customer_key").reset_index(drop=True), check_dtype=False)
        quality = pd.read_sql((ROOT / "sql/tsql/05_data_quality.sql").read_text(), target)
        if quality.failures.sum():
            raise AssertionError(quality.to_dict("records"))
    procedure = cursor.execute("EXEC dbo.usp_region_performance @RegionKey=2,@FromDate='2023-04-01',@ToDate='2026-09-30'").fetchone()
    expected = fact.loc[fact.region_key == 2]
    assert procedure[1] == int(expected.net_sales_cents.sum())
    result = {"status": "EXECUTED", "version": version, "database": database, "ledger_rows_matched": len(actual),
              "rfm_rows_matched": len(actual_rfm), "data_quality": quality.to_dict("records"),
              "stored_procedure_auckland": dict(zip(["region_name", "net_sales_cents", "profit_cents", "purchase_orders"], procedure))}
    write_json(ROOT / "reports/sqlserver_verification.json", result)
    connection.close()
    engine.dispose()
    logging.info("SQL Server verified %s ledger rows and %s RFM rows", len(actual), len(actual_rfm))
    return result

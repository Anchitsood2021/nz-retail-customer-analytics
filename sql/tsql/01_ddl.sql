-- Generated from the versioned schema by src/warehouse.py.
-- All monetary values are signed integer NZD cents.
IF DB_ID(N'NZRetailPortfolioP1') IS NULL CREATE DATABASE [NZRetailPortfolioP1];
GO
USE [NZRetailPortfolioP1];
GO
IF OBJECT_ID(N'dbo.portfolio_metadata', N'U') IS NULL
BEGIN
  IF EXISTS (SELECT 1 FROM sys.tables WHERE is_ms_shipped=0)
    THROW 51000, 'Existing database is not owned by this portfolio. Choose an empty database.', 1;
  CREATE TABLE dbo.portfolio_metadata(project_id NVARCHAR(100) NOT NULL);
  INSERT dbo.portfolio_metadata VALUES (N'nz-retail-customer-analytics-p1');
END;
IF NOT EXISTS (SELECT 1 FROM dbo.portfolio_metadata WHERE project_id=N'nz-retail-customer-analytics-p1')
  THROW 51001, 'Portfolio database ownership check failed.', 1;
GO
DROP TABLE IF EXISTS dbo.fact_sales;
DROP TABLE IF EXISTS dbo.stg_sales_raw;
DROP TABLE IF EXISTS dbo.dim_region;
CREATE TABLE dbo.dim_region (
  [region_key] BIGINT NOT NULL,
  [region_name] NVARCHAR(250) NOT NULL,
  [benchmark_share] FLOAT NOT NULL,
  [holiday_subdivision] NVARCHAR(250) NOT NULL,
  PRIMARY KEY ([region_key])
);
DROP TABLE IF EXISTS dbo.dim_store;
CREATE TABLE dbo.dim_store (
  [store_key] BIGINT NOT NULL,
  [region_key] BIGINT NOT NULL,
  [store_name] NVARCHAR(250) NOT NULL,
  [town] NVARCHAR(250) NOT NULL,
  [holiday_subdivision] NVARCHAR(250) NOT NULL,
  PRIMARY KEY ([store_key])
);
DROP TABLE IF EXISTS dbo.dim_customer;
CREATE TABLE dbo.dim_customer (
  [customer_key] BIGINT NOT NULL,
  [region_key] BIGINT NOT NULL,
  [customer_label] NVARCHAR(250) NOT NULL,
  [is_registered] BIGINT NOT NULL,
  PRIMARY KEY ([customer_key])
);
DROP TABLE IF EXISTS dbo.dim_product;
CREATE TABLE dbo.dim_product (
  [product_key] BIGINT NOT NULL,
  [category] NVARCHAR(250) NOT NULL,
  [list_price_cents] BIGINT NOT NULL,
  [standard_cost_cents] BIGINT NOT NULL,
  [product_name] NVARCHAR(250) NOT NULL,
  PRIMARY KEY ([product_key])
);
DROP TABLE IF EXISTS dbo.dim_channel;
CREATE TABLE dbo.dim_channel (
  [channel_key] BIGINT NOT NULL,
  [channel_name] NVARCHAR(250) NOT NULL,
  PRIMARY KEY ([channel_key])
);
DROP TABLE IF EXISTS dbo.dim_date;
CREATE TABLE dbo.dim_date (
  [date] DATE NOT NULL,
  [date_key] BIGINT NOT NULL,
  [year] BIGINT NOT NULL,
  [month_number] BIGINT NOT NULL,
  [month_start] DATE NOT NULL,
  [year_month] NVARCHAR(250) NOT NULL,
  [fiscal_year] BIGINT NOT NULL,
  [fiscal_month] BIGINT NOT NULL,
  [weekday_number] BIGINT NOT NULL,
  [is_weekend] BIGINT NOT NULL,
  [national_holiday] NVARCHAR(250) NOT NULL,
  [is_national_holiday] BIGINT NOT NULL,
  [is_observed_data] BIGINT NOT NULL,
  PRIMARY KEY ([date_key])
);
DROP TABLE IF EXISTS dbo.store_calendar;
CREATE TABLE dbo.store_calendar (
  [date_key] BIGINT NOT NULL,
  [store_key] BIGINT NOT NULL,
  [holiday_name] NVARCHAR(250) NOT NULL,
  [is_public_holiday] BIGINT NOT NULL,
  PRIMARY KEY (date_key, store_key)
);
DROP TABLE IF EXISTS dbo.security_user_region;
CREATE TABLE dbo.security_user_region (
  [user_upn] NVARCHAR(250) NOT NULL,
  [region_key] BIGINT NOT NULL
);
CREATE TABLE dbo.stg_sales_raw (
  [line_id] NVARCHAR(100) NOT NULL,
  [original_line_id] NVARCHAR(100) NOT NULL,
  [order_id] NVARCHAR(100) NOT NULL,
  [event_date] NVARCHAR(100) NOT NULL,
  [event_type] NVARCHAR(100) NOT NULL,
  [region_key] NVARCHAR(100) NOT NULL,
  [store_key] NVARCHAR(100) NOT NULL,
  [customer_key] NVARCHAR(100) NOT NULL,
  [product_key] NVARCHAR(100) NOT NULL,
  [channel_key] NVARCHAR(100) NOT NULL,
  [quantity] NVARCHAR(100) NOT NULL,
  [unit_price_cents] NVARCHAR(100) NOT NULL,
  [unit_cost_cents] NVARCHAR(100) NOT NULL,
  [discount_pct] NVARCHAR(100) NOT NULL
);
CREATE TABLE dbo.fact_sales (
  [line_id] BIGINT NOT NULL,
  [original_line_id] BIGINT NOT NULL,
  [order_id] BIGINT NOT NULL,
  [event_date] DATE NOT NULL,
  [event_type] NVARCHAR(10) NOT NULL,
  [region_key] BIGINT NOT NULL,
  [store_key] BIGINT NOT NULL,
  [customer_key] BIGINT NOT NULL,
  [product_key] BIGINT NOT NULL,
  [channel_key] BIGINT NOT NULL,
  [quantity] BIGINT NOT NULL,
  [unit_price_cents] BIGINT NOT NULL,
  [unit_cost_cents] BIGINT NOT NULL,
  [discount_pct] BIGINT NOT NULL,
  [date_key] BIGINT NOT NULL,
  [gross_sales_cents] BIGINT NOT NULL,
  [discount_cents] BIGINT NOT NULL,
  [net_sales_cents] BIGINT NOT NULL,
  [gst_cents] BIGINT NOT NULL,
  [sales_incl_gst_cents] BIGINT NOT NULL,
  [cost_cents] BIGINT NOT NULL,
  [profit_cents] BIGINT NOT NULL,
  PRIMARY KEY (line_id),
  FOREIGN KEY (region_key) REFERENCES dbo.dim_region(region_key),
  FOREIGN KEY (store_key) REFERENCES dbo.dim_store(store_key),
  FOREIGN KEY (customer_key) REFERENCES dbo.dim_customer(customer_key),
  FOREIGN KEY (product_key) REFERENCES dbo.dim_product(product_key),
  FOREIGN KEY (channel_key) REFERENCES dbo.dim_channel(channel_key),
  FOREIGN KEY (date_key) REFERENCES dbo.dim_date(date_key),
  CHECK (quantity <> 0),
  CHECK (discount_pct BETWEEN 0 AND 100),
  CHECK (net_sales_cents = gross_sales_cents - discount_cents),
  CHECK (profit_cents = net_sales_cents - cost_cents)
);

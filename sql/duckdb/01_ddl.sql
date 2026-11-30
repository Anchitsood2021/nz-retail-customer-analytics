-- Generated from the versioned schema by src/warehouse.py.
-- All monetary values are signed integer NZD cents.
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS stg_sales_raw;
DROP TABLE IF EXISTS dim_region;
CREATE TABLE dim_region (
  "region_key" BIGINT NOT NULL,
  "region_name" VARCHAR NOT NULL,
  "benchmark_share" DOUBLE NOT NULL,
  "holiday_subdivision" VARCHAR NOT NULL,
  PRIMARY KEY ("region_key")
);
DROP TABLE IF EXISTS dim_store;
CREATE TABLE dim_store (
  "store_key" BIGINT NOT NULL,
  "region_key" BIGINT NOT NULL,
  "store_name" VARCHAR NOT NULL,
  "town" VARCHAR NOT NULL,
  "holiday_subdivision" VARCHAR NOT NULL,
  PRIMARY KEY ("store_key")
);
DROP TABLE IF EXISTS dim_customer;
CREATE TABLE dim_customer (
  "customer_key" BIGINT NOT NULL,
  "region_key" BIGINT NOT NULL,
  "customer_label" VARCHAR NOT NULL,
  "is_registered" BIGINT NOT NULL,
  PRIMARY KEY ("customer_key")
);
DROP TABLE IF EXISTS dim_product;
CREATE TABLE dim_product (
  "product_key" BIGINT NOT NULL,
  "category" VARCHAR NOT NULL,
  "list_price_cents" BIGINT NOT NULL,
  "standard_cost_cents" BIGINT NOT NULL,
  "product_name" VARCHAR NOT NULL,
  PRIMARY KEY ("product_key")
);
DROP TABLE IF EXISTS dim_channel;
CREATE TABLE dim_channel (
  "channel_key" BIGINT NOT NULL,
  "channel_name" VARCHAR NOT NULL,
  PRIMARY KEY ("channel_key")
);
DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_date (
  "date" DATE NOT NULL,
  "date_key" BIGINT NOT NULL,
  "year" BIGINT NOT NULL,
  "month_number" BIGINT NOT NULL,
  "month_start" DATE NOT NULL,
  "year_month" VARCHAR NOT NULL,
  "fiscal_year" BIGINT NOT NULL,
  "fiscal_month" BIGINT NOT NULL,
  "weekday_number" BIGINT NOT NULL,
  "is_weekend" BIGINT NOT NULL,
  "national_holiday" VARCHAR NOT NULL,
  "is_national_holiday" BIGINT NOT NULL,
  "is_observed_data" BIGINT NOT NULL,
  PRIMARY KEY ("date_key")
);
DROP TABLE IF EXISTS store_calendar;
CREATE TABLE store_calendar (
  "date_key" BIGINT NOT NULL,
  "store_key" BIGINT NOT NULL,
  "holiday_name" VARCHAR NOT NULL,
  "is_public_holiday" BIGINT NOT NULL,
  PRIMARY KEY (date_key, store_key)
);
DROP TABLE IF EXISTS security_user_region;
CREATE TABLE security_user_region (
  "user_upn" VARCHAR NOT NULL,
  "region_key" BIGINT NOT NULL
);
CREATE TABLE stg_sales_raw (
  "line_id" VARCHAR NOT NULL,
  "original_line_id" VARCHAR NOT NULL,
  "order_id" VARCHAR NOT NULL,
  "event_date" VARCHAR NOT NULL,
  "event_type" VARCHAR NOT NULL,
  "region_key" VARCHAR NOT NULL,
  "store_key" VARCHAR NOT NULL,
  "customer_key" VARCHAR NOT NULL,
  "product_key" VARCHAR NOT NULL,
  "channel_key" VARCHAR NOT NULL,
  "quantity" VARCHAR NOT NULL,
  "unit_price_cents" VARCHAR NOT NULL,
  "unit_cost_cents" VARCHAR NOT NULL,
  "discount_pct" VARCHAR NOT NULL
);
CREATE TABLE fact_sales (
  "line_id" BIGINT NOT NULL,
  "original_line_id" BIGINT NOT NULL,
  "order_id" BIGINT NOT NULL,
  "event_date" DATE NOT NULL,
  "event_type" VARCHAR NOT NULL,
  "region_key" BIGINT NOT NULL,
  "store_key" BIGINT NOT NULL,
  "customer_key" BIGINT NOT NULL,
  "product_key" BIGINT NOT NULL,
  "channel_key" BIGINT NOT NULL,
  "quantity" BIGINT NOT NULL,
  "unit_price_cents" BIGINT NOT NULL,
  "unit_cost_cents" BIGINT NOT NULL,
  "discount_pct" BIGINT NOT NULL,
  "date_key" BIGINT NOT NULL,
  "gross_sales_cents" BIGINT NOT NULL,
  "discount_cents" BIGINT NOT NULL,
  "net_sales_cents" BIGINT NOT NULL,
  "gst_cents" BIGINT NOT NULL,
  "sales_incl_gst_cents" BIGINT NOT NULL,
  "cost_cents" BIGINT NOT NULL,
  "profit_cents" BIGINT NOT NULL,
  PRIMARY KEY (line_id),
  FOREIGN KEY (region_key) REFERENCES dim_region(region_key),
  FOREIGN KEY (store_key) REFERENCES dim_store(store_key),
  FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
  FOREIGN KEY (product_key) REFERENCES dim_product(product_key),
  FOREIGN KEY (channel_key) REFERENCES dim_channel(channel_key),
  FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
  CHECK (quantity <> 0),
  CHECK (discount_pct BETWEEN 0 AND 100),
  CHECK (net_sales_cents = gross_sales_cents - discount_cents),
  CHECK (profit_cents = net_sales_cents - cost_cents)
);

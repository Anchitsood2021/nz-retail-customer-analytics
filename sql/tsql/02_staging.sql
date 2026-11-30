CREATE OR ALTER VIEW dbo.vw_staging AS
WITH parsed AS (
  SELECT DISTINCT
    TRY_CAST([line_id] AS BIGINT) AS [line_id],
    TRY_CAST([original_line_id] AS BIGINT) AS [original_line_id],
    TRY_CAST([order_id] AS BIGINT) AS [order_id],
    TRY_CAST([region_key] AS BIGINT) AS [region_key],
    TRY_CAST([store_key] AS BIGINT) AS [store_key],
    TRY_CAST([customer_key] AS BIGINT) AS [customer_key],
    TRY_CAST([product_key] AS BIGINT) AS [product_key],
    TRY_CAST([channel_key] AS BIGINT) AS [channel_key],
    TRY_CAST([quantity] AS BIGINT) AS [quantity],
    TRY_CAST([unit_price_cents] AS BIGINT) AS [unit_price_cents],
    TRY_CAST([unit_cost_cents] AS BIGINT) AS [unit_cost_cents],
    TRY_CAST([discount_pct] AS BIGINT) AS [discount_pct],
    TRY_CONVERT(DATE, event_date, 23) AS event_date,
    CASE LOWER(LTRIM(RTRIM(event_type))) WHEN 'sale' THEN 'Sale' WHEN 'return' THEN 'Return' ELSE 'Invalid' END AS event_type
  FROM dbo.stg_sales_raw
)
SELECT p.*, CASE WHEN
  p.line_id IS NOT NULL
  AND p.original_line_id IS NOT NULL
  AND p.order_id IS NOT NULL
  AND p.region_key IS NOT NULL
  AND p.store_key IS NOT NULL
  AND p.customer_key IS NOT NULL
  AND p.product_key IS NOT NULL
  AND p.channel_key IS NOT NULL
  AND p.quantity IS NOT NULL
  AND p.unit_price_cents IS NOT NULL
  AND p.unit_cost_cents IS NOT NULL
  AND p.discount_pct IS NOT NULL
  AND p.event_date BETWEEN '2023-04-01' AND '2026-09-30'
  AND p.line_id > 0
  AND p.order_id > 0
  AND p.original_line_id > 0
  AND ((p.event_type='Sale' AND p.quantity>0) OR (p.event_type='Return' AND p.quantity<0))
  AND p.unit_price_cents >= 0
  AND p.unit_cost_cents >= 0
  AND p.discount_pct BETWEEN 0 AND 100
  AND EXISTS (SELECT 1 FROM dbo.dim_region d WHERE d.region_key=p.region_key)
  AND EXISTS (SELECT 1 FROM dbo.dim_store d WHERE d.store_key=p.store_key)
  AND EXISTS (SELECT 1 FROM dbo.dim_customer d WHERE d.customer_key=p.customer_key)
  AND EXISTS (SELECT 1 FROM dbo.dim_product d WHERE d.product_key=p.product_key)
  AND EXISTS (SELECT 1 FROM dbo.dim_channel d WHERE d.channel_key=p.channel_key)
  AND EXISTS (SELECT 1 FROM dbo.dim_store s WHERE s.store_key=p.store_key AND s.region_key=p.region_key)
  AND (p.customer_key=0 OR EXISTS (SELECT 1 FROM dbo.dim_customer c WHERE c.customer_key=p.customer_key AND c.region_key=p.region_key))
  THEN 1 ELSE 0 END AS is_valid
FROM parsed p;

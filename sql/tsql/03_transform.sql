-- A return posts on its event date and reverses the original line's cents.
INSERT INTO dbo.fact_sales (line_id, original_line_id, order_id, event_date, event_type, region_key, store_key, customer_key, product_key, channel_key, quantity, unit_price_cents, unit_cost_cents, discount_pct, date_key, gross_sales_cents, discount_cents, net_sales_cents, gst_cents, sales_incl_gst_cents, cost_cents, profit_cents)
SELECT line_id, original_line_id, order_id, event_date, event_type, region_key, store_key, customer_key, product_key, channel_key, quantity, unit_price_cents, unit_cost_cents, discount_pct, date_key, gross_sales_cents, discount_cents, net_sales_cents, gst_cents,
       net_sales_cents + gst_cents, quantity * unit_cost_cents, net_sales_cents - quantity * unit_cost_cents
FROM (
 SELECT net.*, SIGN(net_sales_cents) * ((ABS(net_sales_cents) * 15 + 50) / 100) AS gst_cents
 FROM (
  SELECT discounted.*, gross_sales_cents-discount_cents AS net_sales_cents
  FROM (
   SELECT gross.*, SIGN(gross_sales_cents) * ((ABS(gross_sales_cents) * discount_pct + 50) / 100) AS discount_cents
   FROM (
    SELECT line_id, original_line_id, order_id, event_date, event_type, region_key, store_key, customer_key, product_key, channel_key, quantity, unit_price_cents, unit_cost_cents, discount_pct, CAST(CONVERT(CHAR(8), event_date, 112) AS BIGINT) AS date_key, quantity*unit_price_cents AS gross_sales_cents
    FROM dbo.vw_staging WHERE is_valid=1
   ) gross
  ) discounted
 ) net
) taxed;
CREATE INDEX ix_fact_region_date ON dbo.fact_sales(region_key, event_date);
CREATE INDEX ix_fact_customer_date ON dbo.fact_sales(customer_key, event_date);

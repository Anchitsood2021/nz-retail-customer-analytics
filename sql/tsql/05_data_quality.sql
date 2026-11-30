-- Every row is a failed-record count; zero is required.
SELECT 'money_identity' AS check_name, COUNT(*) AS failures FROM dbo.fact_sales WHERE net_sales_cents<>gross_sales_cents-discount_cents OR profit_cents<>net_sales_cents-cost_cents OR sales_incl_gst_cents<>net_sales_cents+gst_cents
UNION ALL
SELECT 'return_reversal',COUNT(*) FROM dbo.fact_sales r LEFT JOIN dbo.fact_sales s ON r.original_line_id=s.line_id AND s.event_type='Sale'
WHERE r.event_type='Return' AND (s.line_id IS NULL OR r.event_date<=s.event_date OR r.quantity<>-s.quantity OR r.net_sales_cents<>-s.net_sales_cents OR r.gst_cents<>-s.gst_cents OR r.cost_cents<>-s.cost_cents)
UNION ALL
SELECT 'order_customer_consistency',COUNT(*) FROM (SELECT order_id FROM dbo.fact_sales WHERE event_type='Sale' GROUP BY order_id HAVING MIN(customer_key)<>MAX(customer_key) OR MIN(store_key)<>MAX(store_key) OR MIN(event_date)<>MAX(event_date)) x
UNION ALL
SELECT 'duplicate_returns',COUNT(*) FROM (SELECT original_line_id FROM dbo.fact_sales WHERE event_type='Return' GROUP BY original_line_id HAVING COUNT(*)>1) x
UNION ALL
SELECT 'rfm_population',ABS((SELECT COUNT(*) FROM dbo.rfm_customer)-(SELECT COUNT(*) FROM dbo.dim_customer WHERE customer_key>0));

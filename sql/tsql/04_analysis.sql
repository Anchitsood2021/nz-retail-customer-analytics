CREATE OR ALTER VIEW dbo.rfm_customer AS
WITH customer_totals AS (
 SELECT c.customer_key, c.region_key,
   MAX(CASE WHEN f.event_type='Sale' THEN f.event_date END) AS last_purchase,
   COUNT(DISTINCT CASE WHEN f.event_type='Sale' AND f.event_date>='2025-10-01' THEN f.order_id END) AS frequency_orders,
   COALESCE(SUM(CASE WHEN f.event_date>='2025-10-01' THEN f.net_sales_cents ELSE 0 END),0) AS monetary_cents
 FROM dbo.dim_customer c LEFT JOIN dbo.fact_sales f ON f.customer_key=c.customer_key AND f.event_date<='2026-09-30'
 WHERE c.customer_key>0
 GROUP BY c.customer_key,c.region_key
), recency AS (
 SELECT *, DATEDIFF(day, last_purchase, CAST('2026-09-30' AS DATE)) AS recency_days FROM customer_totals
), scores AS (
 SELECT *,
 CASE WHEN recency_days<=30 THEN 5 WHEN recency_days<=60 THEN 4 WHEN recency_days<=90 THEN 3 WHEN recency_days<=180 THEN 2 ELSE 1 END AS r_score,
 CASE WHEN frequency_orders>=12 THEN 5 WHEN frequency_orders>=6 THEN 4 WHEN frequency_orders>=3 THEN 3 WHEN frequency_orders>=2 THEN 2 ELSE 1 END AS f_score,
 CASE WHEN monetary_cents>=200000 THEN 5 WHEN monetary_cents>=100000 THEN 4 WHEN monetary_cents>=50000 THEN 3 WHEN monetary_cents>=20000 THEN 2 ELSE 1 END AS m_score
 FROM recency
)
SELECT customer_key,region_key,CAST('2026-09-30' AS DATE) AS as_of_date,recency_days,frequency_orders,monetary_cents,r_score,f_score,m_score,
 CASE WHEN frequency_orders=0 THEN 'Inactive'
 WHEN r_score>=4 AND f_score>=4 AND m_score>=4 THEN 'Champions'
 WHEN frequency_orders>=6 AND recency_days<=90 THEN 'Loyal'
 WHEN frequency_orders>=3 AND recency_days>90 THEN 'At risk'
 WHEN recency_days<=30 AND frequency_orders<=2 THEN 'Recent' ELSE 'Developing' END AS segment
FROM scores;

GO
CREATE OR ALTER VIEW dbo.vw_monthly_performance AS
WITH monthly AS (
 SELECT d.month_start, d.year_month,
 COALESCE(SUM(f.net_sales_cents),0) AS net_sales_cents, COALESCE(SUM(f.profit_cents),0) AS profit_cents,
 COUNT(DISTINCT CASE WHEN f.event_type='Sale' THEN f.order_id END) AS purchase_orders
 FROM dbo.dim_date d LEFT JOIN dbo.fact_sales f ON f.date_key=d.date_key
 WHERE d.is_observed_data=1 GROUP BY d.month_start,d.year_month
), compared AS (
 SELECT *, LAG(net_sales_cents,12) OVER (ORDER BY month_start) AS prior_year_sales_cents,
 SUM(net_sales_cents) OVER (ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS trailing_3_month_sales_cents
 FROM monthly
)
SELECT *, 1.0*(net_sales_cents-prior_year_sales_cents)/NULLIF(prior_year_sales_cents,0) AS yoy_growth
FROM compared;

GO
CREATE OR ALTER PROCEDURE dbo.usp_region_performance
 @RegionKey BIGINT, @FromDate DATE, @ToDate DATE
AS
BEGIN
 SET NOCOUNT ON;
 IF @FromDate>@ToDate THROW 51002, 'Start date must not exceed end date.', 1;
 IF NOT EXISTS (SELECT 1 FROM dbo.dim_region WHERE region_key=@RegionKey) THROW 51003, 'Unknown region.', 1;
 SELECT r.region_name, SUM(f.net_sales_cents) AS net_sales_cents, SUM(f.profit_cents) AS profit_cents,
 COUNT(DISTINCT CASE WHEN event_type='Sale' THEN order_id END) AS purchase_orders
 FROM dbo.fact_sales f JOIN dbo.dim_region r ON r.region_key=f.region_key
 WHERE f.region_key=@RegionKey AND f.event_date BETWEEN @FromDate AND @ToDate
 GROUP BY r.region_name;
END;

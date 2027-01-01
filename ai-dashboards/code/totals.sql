-- {where} is built in shop.py, only from known column names. Every value goes in as a parameter.
SELECT
  COALESCE(SUM(sessions), 0) AS sessions,
  COALESCE(SUM(orders), 0)   AS orders,
  COALESCE(SUM(revenue), 0)  AS revenue,
  COALESCE(SUM(returned), 0) AS returned,
  COALESCE(SUM(spend), 0)    AS spend,
  COALESCE(SUM(CASE WHEN spend > 0 THEN orders END), 0)  AS paid_orders,
  COALESCE(SUM(CASE WHEN spend > 0 THEN revenue END), 0) AS paid_revenue
FROM sales
WHERE {where};

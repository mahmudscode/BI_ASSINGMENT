-- Q1. Delivery success rate, daily avg return ratio, SLA breaches
-- ASSUMPTIONS
--  * Success rate = orders with final status 'Delivery' / all closed orders.
--  * Daily return ratio = Returns / Orders per calendar day of order_delivery_date
--    (the closing date of the consignment); the answer is the simple average of those daily ratios.
--  * Aging (hours) = order_delivery_date - order_pickup_date (pickup -> final status time).
--  * Same-city = pickup_city = delivery_city (SLA 24h); otherwise outside-city (SLA 48h).
--  * SLA is evaluated on ALL closed orders (Delivery/Return/Lost) because every row has a closing timestamp;
--    breach = aging_hours > SLA. A delivered-only breakdown is given as well.

-- (a) overall delivery success rate
SELECT COUNT(*) AS total_orders,
       SUM(order_status = 'Delivery') AS delivered_orders,
       ROUND(100.0 * SUM(order_status = 'Delivery') / COUNT(*), 2) AS delivery_success_rate_pct
FROM orders;

-- (b) daily average return ratio
WITH daily AS (
  SELECT DATE(order_delivery_date) AS d,
         1.0 * SUM(order_status = 'Return') / COUNT(*) AS return_ratio
  FROM orders
  GROUP BY DATE(order_delivery_date)
)
SELECT COUNT(*) AS days, ROUND(100 * AVG(return_ratio), 2) AS daily_avg_return_ratio_pct
FROM daily;

-- (c) SLA breaches
WITH o AS (
  SELECT *,
         (julianday(order_delivery_date) - julianday(order_pickup_date)) * 24 AS aging_hours,
         CASE WHEN pickup_city = delivery_city THEN 24 ELSE 48 END AS sla_hours
  FROM orders
)
SELECT CASE WHEN sla_hours = 24 THEN 'Same-city (24h)' ELSE 'Outside-city (48h)' END AS segment,
       COUNT(*) AS orders,
       SUM(aging_hours > sla_hours) AS sla_breached,
       ROUND(100.0 * SUM(aging_hours > sla_hours) / COUNT(*), 2) AS breach_pct,
       SUM(aging_hours > sla_hours AND order_status = 'Delivery') AS breached_delivered_only
FROM o GROUP BY sla_hours
UNION ALL
SELECT 'TOTAL', COUNT(*), SUM(aging_hours > sla_hours),
       ROUND(100.0 * SUM(aging_hours > sla_hours) / COUNT(*), 2),
       SUM(aging_hours > sla_hours AND order_status = 'Delivery')
FROM o;

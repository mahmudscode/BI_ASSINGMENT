-- Q6. City Change cases from order_logs
-- ASSUMPTIONS
--  * A City Change is a log row whose description contains 'City Change processed'
--    (format: "... Delivery City: A -> B. Reason: <reason>").
--  * city_change_reason = text after 'Reason: '.
--  * final_status = orders.order_status (closed, final outcome).
--  * aging_hours = order_delivery_date - order_pickup_date; sla_breached uses the same 24h/48h rule as Q1
--    (same-city on the FINAL delivery_city). Returned as 1/0.
--  * One row per order (DISTINCT guards against an order having more than one City Change log).
WITH cc AS (
  SELECT order_id,
         MIN(TRIM(SUBSTR(description, INSTR(description, 'Reason:') + 7))) AS city_change_reason
  FROM order_logs
  WHERE description LIKE '%City Change processed%'
  GROUP BY order_id
),
base AS (
  SELECT cc.order_id, cc.city_change_reason, o.order_status AS final_status,
         ROUND((julianday(o.order_delivery_date) - julianday(o.order_pickup_date)) * 24, 2) AS aging_hours,
         CASE WHEN o.pickup_city = o.delivery_city THEN 24 ELSE 48 END AS sla_hours
  FROM cc JOIN orders o ON o.order_id = cc.order_id
)
SELECT order_id, city_change_reason, final_status, aging_hours,
       CASE WHEN aging_hours > sla_hours THEN 1 ELSE 0 END AS sla_breached
FROM base ORDER BY order_id;

-- How many City Change orders were ultimately returned?
SELECT COUNT(*) AS city_change_orders,
       SUM(o.order_status = 'Return') AS returned,
       ROUND(100.0 * SUM(o.order_status = 'Return') / COUNT(*), 2) AS returned_pct
FROM (SELECT DISTINCT order_id FROM order_logs WHERE description LIKE '%City Change processed%') c
JOIN orders o ON o.order_id = c.order_id;

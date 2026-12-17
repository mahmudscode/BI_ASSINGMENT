-- Q5. Delivery men with tenure > 30 days and return ratio > 20%
-- ASSUMPTIONS
--  * Tenure (days) = whole days between joining_date and MAX(order_delivery_date) of the dataset.
--  * return_ratio = Return orders / total orders assigned to the delivery man (all statuses).
--  * Delivery men with no orders are excluded (ratio undefined).
WITH mx AS (SELECT MAX(order_delivery_date) AS m FROM orders),
s AS (
  SELECT delivery_man_id,
         COUNT(*) AS total_orders,
         SUM(order_status = 'Return') AS returned_orders
  FROM orders GROUP BY delivery_man_id
)
SELECT d.id AS delivery_man_id, d.name AS delivery_man_name, d.working_area,
       CAST(julianday(mx.m) - julianday(d.joining_date) AS INTEGER) AS tenure_days,
       s.total_orders, s.returned_orders,
       ROUND(1.0 * s.returned_orders / s.total_orders, 4) AS return_ratio
FROM delivery_men d JOIN s ON s.delivery_man_id = d.id, mx
WHERE julianday(mx.m) - julianday(d.joining_date) > 30
  AND 1.0 * s.returned_orders / s.total_orders > 0.20
ORDER BY return_ratio DESC, d.id;

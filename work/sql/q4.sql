-- Q4. Top 3 delivery men per delivery_city by delivered-order count
-- ASSUMPTIONS
--  * Performance = number of orders with final status 'Delivery' handled in that delivery_city.
--  * RANK() is used so that ties share a rank (a tie at rank 3 therefore returns more than 3 rows);
--    delivery_man_id is used only to order the output deterministically.
WITH cnt AS (
  SELECT o.delivery_city, o.delivery_man_id, COUNT(*) AS delivered_orders
  FROM orders o
  WHERE o.order_status = 'Delivery'
  GROUP BY o.delivery_city, o.delivery_man_id
),
r AS (
  SELECT *, RANK() OVER (PARTITION BY delivery_city ORDER BY delivered_orders DESC) AS rnk
  FROM cnt
)
SELECT r.delivery_city, r.rnk AS rank, r.delivery_man_id, d.name AS delivery_man_name, r.delivered_orders
FROM r JOIN delivery_men d ON d.id = r.delivery_man_id
WHERE r.rnk <= 3
ORDER BY r.delivery_city, r.rnk, r.delivery_man_id;

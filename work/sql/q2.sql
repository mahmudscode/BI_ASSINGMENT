-- Q2. Customers who received more than one order in the last 7 days
-- ASSUMPTIONS
--  * Data is historical, so "last 7 days" is anchored on the latest order_delivery_date in the data, not today's date.
--    Window = (max_date - 7 days, max_date].
--  * "Received" is based on order_delivery_date falling in the window (all statuses counted as an order
--    reaching the customer's consignment flow; see Variant B for delivered-only).

-- Variant A (primary): any order closed in the window
WITH mx AS (SELECT MAX(order_delivery_date) AS m FROM orders),
c AS (
  SELECT o.customer_id, COUNT(*) AS orders_last_7d
  FROM orders o, mx
  WHERE o.order_delivery_date >  datetime(mx.m, '-7 days')
    AND o.order_delivery_date <= mx.m
  GROUP BY o.customer_id
  HAVING COUNT(*) > 1
)
SELECT COUNT(*) AS customers_with_multiple_orders FROM c;

-- Supporting list
WITH mx AS (SELECT MAX(order_delivery_date) AS m FROM orders)
SELECT o.customer_id, cu.name, COUNT(*) AS orders_last_7d
FROM orders o JOIN customers cu ON cu.id = o.customer_id, mx
WHERE o.order_delivery_date >  datetime(mx.m, '-7 days')
  AND o.order_delivery_date <= mx.m
GROUP BY o.customer_id, cu.name
HAVING COUNT(*) > 1
ORDER BY orders_last_7d DESC, o.customer_id;

-- Variant B: only successfully delivered orders
WITH mx AS (SELECT MAX(order_delivery_date) AS m FROM orders)
SELECT COUNT(*) AS customers_multi_delivered FROM (
  SELECT o.customer_id FROM orders o, mx
  WHERE o.order_status = 'Delivery'
    AND o.order_delivery_date >  datetime(mx.m, '-7 days')
    AND o.order_delivery_date <= mx.m
  GROUP BY o.customer_id HAVING COUNT(*) > 1);

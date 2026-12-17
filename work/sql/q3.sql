-- Q3. Customers with at least one order delivered to a city different from their registered city
-- ASSUMPTIONS
--  * Address format is "area, zone, city": city = text after the LAST comma, trimmed.
--  * Compared with orders.delivery_city (the final delivery city, after any city change in the logs).
--  * Every order counts regardless of final status.
WITH cust AS (
  SELECT id,
         TRIM(REPLACE(address, RTRIM(address, REPLACE(address, ',', '')), '')) AS reg_city
  FROM customers
)
SELECT COUNT(DISTINCT o.customer_id) AS customers_with_city_mismatch
FROM orders o
JOIN cust c ON c.id = o.customer_id
WHERE LOWER(o.delivery_city) <> LOWER(c.reg_city);

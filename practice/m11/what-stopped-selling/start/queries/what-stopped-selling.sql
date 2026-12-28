-- This query has defects on purpose. It belongs to a challenge.
-- Which products have units, and no sale since November 25, 2026? One line for each product.
SELECT p.sku, sum(b.quantity) AS quantity, to_char(max(m.created_at) AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS last_sale
FROM products AS p
JOIN balances AS b ON b.product_id = p.id
JOIN movements AS m ON m.product_id = p.id
WHERE m.reason = 'sale' AND m.created_at < '2026-11-25T00:00:00Z'
GROUP BY p.sku
HAVING sum(b.quantity) > 0
ORDER BY last_sale, p.sku;

-- How many units of each product were sold in November 2026?
SELECT p.sku, -sum(m.change) AS sold
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
WHERE m.reason = 'sale'
  AND m.created_at >= '2026-11-01T00:00:00Z' AND m.created_at < '2026-12-01T00:00:00Z'
GROUP BY p.sku
ORDER BY sold DESC, p.sku;

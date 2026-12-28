-- Which products have units, and no sale since November 25, 2026? One line for each product.
SELECT p.sku, b.quantity, to_char(s.latest AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS last_sale
FROM products AS p
JOIN (
    SELECT product_id, sum(quantity) AS quantity
    FROM balances
    GROUP BY product_id
) AS b ON b.product_id = p.id
LEFT JOIN (
    SELECT product_id, max(created_at) AS latest
    FROM movements
    WHERE reason = 'sale'
    GROUP BY product_id
) AS s ON s.product_id = p.id
WHERE b.quantity > 0 AND (s.latest IS NULL OR s.latest < '2026-11-25T00:00:00Z')
ORDER BY s.latest NULLS FIRST, p.sku;

-- What must be bought? The products with fewer available units than their minimum, in all the warehouses together.
-- Each table is added up alone, before the join. A product without any balance has 0.
SELECT sku, available, minimum, minimum - available AS missing
FROM (
    SELECT p.sku, p.minimum, coalesce(b.units, 0) - coalesce(r.units, 0) AS available
    FROM products AS p
    LEFT JOIN (SELECT product_id, sum(quantity) AS units FROM balances GROUP BY product_id) AS b ON b.product_id = p.id
    LEFT JOIN (SELECT product_id, sum(quantity) AS units FROM reservations WHERE state = 'open' GROUP BY product_id) AS r
        ON r.product_id = p.id
) AS counted
WHERE available < minimum
ORDER BY sku;

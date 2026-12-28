-- What must be bought? The first version of a colleague, with defects on purpose.
-- It needs the column products.minimum, which does not exist yet.
SELECT p.sku, sum(b.quantity) - sum(r.quantity) AS available, p.minimum,
       p.minimum - (sum(b.quantity) - sum(r.quantity)) AS missing
FROM products AS p
JOIN balances AS b ON b.product_id = p.id
JOIN reservations AS r ON r.product_id = p.id
GROUP BY p.id
HAVING sum(b.quantity) - sum(r.quantity) <= p.minimum
ORDER BY p.sku;

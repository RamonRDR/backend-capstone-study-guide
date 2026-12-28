-- Does the history explain every balance? A correct database returns no line.
SELECT product_id, warehouse_id, b.quantity AS balance, h.total AS history
FROM balances AS b
FULL JOIN (
    SELECT product_id, warehouse_id, sum(change) AS total
    FROM movements
    GROUP BY product_id, warehouse_id
) AS h USING (product_id, warehouse_id)
WHERE b.quantity IS DISTINCT FROM h.total
ORDER BY product_id, warehouse_id;

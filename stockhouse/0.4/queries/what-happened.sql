-- Why does North have this number of lamps? One line per movement, with the balance after it.
SELECT to_char(m.created_at AT TIME ZONE 'UTC', 'YYYY-MM-DD') AS day, m.reason, m.change,
       sum(m.change) OVER (ORDER BY m.id) AS balance
FROM movements AS m
JOIN products AS p ON p.id = m.product_id
JOIN warehouses AS w ON w.id = m.warehouse_id
WHERE p.sku = 'LAMP-E27' AND w.code = 'NORTH'
ORDER BY m.id;

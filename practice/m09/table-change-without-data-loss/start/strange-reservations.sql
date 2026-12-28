-- Invented reservations, strange on purpose: this is how people typed the same field for months.
INSERT INTO reservations (product_id, warehouse_id, quantity, reference, state)
SELECT p.id, w.id, r.quantity, r.reference, r.state
FROM (VALUES (1, 'ORDER-7', 'open'), (2, ' order-7 ', 'released'), (3, 'Order-7', 'delivered'), (4, 'ORDER-8', 'open'),
             (5, '   ', 'open'), (6, '', 'released'), (7, 'blue bag', 'open')) AS r (quantity, reference, state)
JOIN products AS p ON p.sku = 'CABLE-10'
JOIN warehouses AS w ON w.code = 'NORTH'
ORDER BY r.quantity;

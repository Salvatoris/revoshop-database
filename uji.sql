UPDATE order_items SET unit_price = 320000 WHERE order_id = 1 AND product_id = 6;
UPDATE order_items SET unit_price = 350000 WHERE order_id = 3 AND product_id = 4;
UPDATE order_items SET unit_price = 280000 WHERE order_id = 3 AND product_id = 5;
UPDATE order_items SET unit_price = 180000 WHERE order_id = 5 AND product_id = 7;

SELECT * FROM users;

SELECT * FROM order_items ORDER BY order_id, product_id;

SELECT o.id AS order_id, p.name, oi.quantity, oi.unit_price
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN products p ON p.id = oi.product_id
ORDER BY o.id;
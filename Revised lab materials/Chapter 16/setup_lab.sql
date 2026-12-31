BEGIN;
CREATE SCHEMA chapter16;

CREATE TABLE chapter16.inventory (
    product_id TEXT PRIMARY KEY,
    stock INTEGER NOT NULL CHECK (stock >= 0),
    reserved INTEGER NOT NULL DEFAULT 0,
    CHECK (reserved >= 0),
    CHECK (reserved <= stock)
);

INSERT INTO chapter16.inventory
    (product_id, stock, reserved)
VALUES
    ('PRODUCT-001', 100, 0),
    ('PRODUCT-002', 100, 0);

SELECT *
FROM chapter16.inventory
ORDER BY product_id;
COMMIT;

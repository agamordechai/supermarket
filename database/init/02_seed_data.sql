-- ============================================
-- Seed Initial Data from CSV Files
-- ============================================

-- Insert supermarkets (from the purchases.csv we can see SMKT001, SMKT002, SMKT003)
INSERT INTO supermarkets (supermarket_id, name, location) VALUES
    ('SMKT001', 'Supermarket Downtown', 'Downtown District'),
    ('SMKT002', 'Supermarket Mall', 'Shopping Mall'),
    ('SMKT003', 'Supermarket Suburb', 'Suburban Area')
ON CONFLICT (supermarket_id) DO NOTHING;

-- Insert products from products_list.csv
INSERT INTO products (product_name, unit_price) VALUES
    ('milk', 1.50),
    ('bread', 2.00),
    ('eggs', 3.00),
    ('chicken', 6.50),
    ('apples', 0.80),
    ('toilet paper', 4.00),
    ('cereal', 3.50),
    ('cheese', 5.00),
    ('yogurt', 1.20),
    ('orange juice', 2.80)
ON CONFLICT (product_name) DO UPDATE SET
    unit_price = EXCLUDED.unit_price,
    updated_at = CURRENT_TIMESTAMP;

-- Seed data insertion complete


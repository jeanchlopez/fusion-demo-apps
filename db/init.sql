-- Cream de la Crème — Database Initialization Script
-- This script is used by the PostgreSQL container to initialize the database.

-- The tables are created automatically by SQLAlchemy (Flask-Migrate),
-- but this script ensures the database and user exist.

-- Grant all privileges to the application user
GRANT ALL PRIVILEGES ON DATABASE creamdb TO creamuser;

-- Optional: seed data for quick testing
-- Uncomment below if you want sample data on first run.

/*
INSERT INTO locations (name, location_type, address, description, tax_rate, is_active, created_at, updated_at)
VALUES
    ('Sweet Wheels #1', 'truck', 'Downtown Route A', 'Our flagship ice cream truck', 8.875, true, NOW(), NOW()),
    ('Frosty Corner Shop', 'shop', '123 Main St, Sweet City', 'Cozy neighborhood scoop shop', 9.250, true, NOW(), NOW()),
    ('The Waffle Cone Express', 'truck', 'Beach Boardwalk Route', 'Beachside ice cream truck', 7.500, true, NOW(), NOW());
*/

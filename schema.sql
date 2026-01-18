-- Database schema for restaurant table reservation system

-- Enable required extension for exclusion constraints
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create restaurant_tables table
CREATE TABLE IF NOT EXISTS restaurant_tables (
    id SERIAL PRIMARY KEY,
    table_number INT UNIQUE NOT NULL,
    seats INT NOT NULL CHECK (seats > 0),
    is_active BOOLEAN DEFAULT TRUE
);

-- Create bookings table
CREATE TABLE IF NOT EXISTS bookings (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    table_id INT NOT NULL REFERENCES restaurant_tables(id) ON DELETE CASCADE,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    guests INT NOT NULL CHECK (guests > 0),
    note TEXT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    CHECK (end_time > start_time),
    -- Prevent overlapping bookings for the same table using exclusion constraint
    EXCLUDE USING gist (
        table_id WITH =,
        tsrange(start_time, end_time) WITH &&
    )
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_bookings_user_id ON bookings(user_id);
CREATE INDEX IF NOT EXISTS idx_bookings_table_id ON bookings(table_id);
CREATE INDEX IF NOT EXISTS idx_bookings_start_time ON bookings(start_time);
CREATE INDEX IF NOT EXISTS idx_bookings_end_time ON bookings(end_time);

-- Seed data (safe to re-run using INSERT ... ON CONFLICT DO NOTHING)
INSERT INTO users (id, name, phone) VALUES
    (1, 'John Doe', '+1-555-0101'),
    (2, 'Jane Smith', '+1-555-0102')
ON CONFLICT (id) DO NOTHING;

-- Reset sequence to avoid conflicts if re-running
SELECT setval('users_id_seq', (SELECT MAX(id) FROM users), true);

INSERT INTO restaurant_tables (id, table_number, seats, is_active) VALUES
    (1, 1, 2, TRUE),
    (2, 2, 4, TRUE),
    (3, 3, 4, TRUE),
    (4, 4, 6, TRUE),
    (5, 5, 8, TRUE)
ON CONFLICT (id) DO NOTHING;

-- Reset sequence to avoid conflicts if re-running
SELECT setval('restaurant_tables_id_seq', (SELECT MAX(id) FROM restaurant_tables), true);

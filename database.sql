CREATE DATABASE IF NOT EXISTS smart_paint
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE smart_paint;

-- Colors table
CREATE TABLE IF NOT EXISTS colors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ral_code VARCHAR(20) NOT NULL,
    name VARCHAR(100) NOT NULL,
    hex_code VARCHAR(7) NOT NULL,
    category ENUM('warm','cool','neutral') NOT NULL
);

-- Room images table (by color category)
CREATE TABLE IF NOT EXISTS room_images (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category ENUM('warm','cool','neutral') NOT NULL,
    image_path VARCHAR(255) NOT NULL
);

-- Paint prices table
CREATE TABLE IF NOT EXISTS paint_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    paint_type ENUM('economic','standard','luxury') NOT NULL UNIQUE,
    price_per_liter DECIMAL(10,2) NOT NULL,
    coverage_per_liter DECIMAL(10,2) NOT NULL  -- m2 per liter per coat
);

-- Labor prices table
CREATE TABLE IF NOT EXISTS labor_prices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    work_type ENUM('plastering','renovation') NOT NULL UNIQUE,
    price_per_sqm DECIMAL(10,2) NOT NULL
);

-- Customer requests table
CREATE TABLE IF NOT EXISTS requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    length_m DECIMAL(6,2) NOT NULL,
    width_m DECIMAL(6,2) NOT NULL,
    height_m DECIMAL(6,2) NOT NULL,
    doors INT DEFAULT 0,
    windows INT DEFAULT 0,
    work_type VARCHAR(20) NOT NULL,
    paint_type VARCHAR(20) NOT NULL,
    coats INT NOT NULL,
    net_area DECIMAL(10,2) NOT NULL,
    liters_needed DECIMAL(10,2) NOT NULL,
    material_cost DECIMAL(10,2) NOT NULL,
    labor_cost DECIMAL(10,2) NOT NULL,
    total_cost DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Admins table
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL
);

INSERT INTO paint_prices (paint_type, price_per_liter, coverage_per_liter) VALUES
('economic', 60.00, 10.00),
('standard', 100.00, 12.00),
('luxury',   160.00, 14.00);

INSERT INTO labor_prices (work_type, price_per_sqm) VALUES
('plastering', 35.00),
('renovation', 25.00);

INSERT INTO colors (ral_code, name, hex_code, category) VALUES
('RAL 1015', 'Light ivory', '#E6D2B5', 'warm'),
('RAL 1001', 'Beige', '#C2B078', 'warm'),
('RAL 2003', 'Pastel orange', '#FF7514', 'warm'),
('RAL 3012', 'Beige red', '#C1876B', 'warm'),
('RAL 3015', 'Light pink', '#E1A6AD', 'warm'),
('RAL 5012', 'Light blue', '#3B83BD', 'cool'),
('RAL 5024', 'Pastel blue', '#5D9B9B', 'cool'),
('RAL 6019', 'Pastel green', '#B9CEAC', 'cool'),
('RAL 6021', 'Pale green', '#89AC76', 'cool'),
('RAL 7035', 'Light grey', '#CBD0CC', 'neutral'),
('RAL 9001', 'Cream', '#FDF4E3', 'neutral'),
('RAL 9003', 'Signal white', '#F4F4F4', 'neutral'),
('RAL 9010', 'Pure white', '#F1ECE1', 'neutral'),
('RAL 7044', 'Silk grey', '#CAC4B0', 'neutral');

INSERT INTO room_images (category, image_path) VALUES
('warm', 'rooms/warm1.jpg'), ('warm', 'rooms/warm2.jpg'), ('warm', 'rooms/warm3.jpg'),
('cool', 'rooms/cool1.jpg'), ('cool', 'rooms/cool2.jpg'), ('cool', 'rooms/cool3.jpg'),
('neutral', 'rooms/neutral1.jpg'), ('neutral', 'rooms/neutral2.jpg'), ('neutral', 'rooms/neutral3.jpg');

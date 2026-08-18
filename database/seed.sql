-- Smart Inventory Management System - MySQL Seed Data
USE `smart_inventory`;

-- Disable FK checks temporarily for bulk insert
SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE `alerts`;
TRUNCATE TABLE `transactions`;
TRUNCATE TABLE `inventory`;
TRUNCATE TABLE `products`;
TRUNCATE TABLE `warehouses`;
TRUNCATE TABLE `suppliers`;
TRUNCATE TABLE `categories`;
TRUNCATE TABLE `users`;

SET FOREIGN_KEY_CHECKS = 1;

-- 1. Users Seed
INSERT INTO `users` (`id`, `name`, `email`, `password_hash`, `role`, `is_active`) VALUES
(1, 'System Administrator', 'admin@example.com', '$2b$12$VV45LnxqEg9pQVDcCZDSIe3voeMCa4JxFg5uMw/Nchh93rQHnEMu.', 'admin', 1),
(2, 'Inventory Manager', 'manager@example.com', '$2b$12$6MGEo90mUoh.njhHDK47dObXWLehHUFR7uclKpH1k0Qv.i7QwGtCK', 'manager', 1),
(3, 'Warehouse Staff', 'staff@example.com', '$2b$12$mEaNIRknMY6eEi8kLFQoRudM5FTkU3IvCVL/LbGYVa3QxfzQOIA3m', 'staff', 1);

-- 2. Categories Seed
INSERT INTO `categories` (`id`, `name`, `description`) VALUES
(1, 'Electronics', 'Consumer electronics, laptops, monitors and IT gadgets'),
(2, 'Office Supplies', 'Paper, stationery, desk organizers, and printing materials'),
(3, 'Furniture', 'Ergonomic chairs, standing desks, conference tables and cabinets'),
(4, 'Networking', 'Routers, switches, patch cables and enterprise server gear'),
(5, 'Accessories', 'Keyboards, mice, docks, webcams, and cables');

-- 3. Suppliers Seed
INSERT INTO `suppliers` (`id`, `name`, `contact_person`, `email`, `phone`, `address`, `status`) VALUES
(1, 'TechWorld Logistics Inc', 'Sarah Jenkins', 'contact@techworld.com', '+1 (555) 234-5678', '100 Silicon Way, San Jose, CA 95134', 'ACTIVE'),
(2, 'Global Office Supplies Co', 'Michael Chang', 'sales@globaloffice.com', '+1 (555) 876-5432', '450 Commercial Ave, Chicago, IL 60607', 'ACTIVE'),
(3, 'Apex Furniture Ltd', 'Robert Vance', 'support@apexfurniture.com', '+1 (555) 345-6789', '789 Industrial Blvd, Grand Rapids, MI 49503', 'ACTIVE'),
(4, 'CyberGear Solutions', 'Emily Watson', 'orders@cybergear.io', '+1 (555) 901-2345', '320 Tech Plaza, Austin, TX 78701', 'ACTIVE'),
(5, 'Prime Distribution Network', 'David Miller', 'info@primedist.com', '+1 (555) 654-3210', '120 Logistics Way, Atlanta, GA 30301', 'ACTIVE');

-- 4. Warehouses Seed
INSERT INTO `warehouses` (`id`, `name`, `location`, `manager_name`, `contact_number`, `status`) VALUES
(1, 'Central Warehouse NY', '100 Logistics Blvd, Newark, NJ 07102', 'James Wilson', '+1 (555) 111-2233', 'ACTIVE'),
(2, 'West Coast Hub LA', '850 Harbor Ave, Long Beach, CA 90802', 'Elena Rostova', '+1 (555) 444-5566', 'ACTIVE'),
(3, 'Midwest Center Chicago', '500 Cargo Rd, Elgin, IL 60123', 'Marcus Thorne', '+1 (555) 777-8899', 'ACTIVE');

-- 5. Products Seed
INSERT INTO `products` (`id`, `sku`, `name`, `description`, `category_id`, `supplier_id`, `unit_price`, `reorder_level`, `unit`, `status`) VALUES
(1, 'PROD-1001', 'Dell UltraSharp 27" 4K Monitor', '27-inch 4K UHD IPS USB-C Monitor with Ergonomic Stand', 1, 1, 450.00, 15, 'units', 'ACTIVE'),
(2, 'PROD-1002', 'Logitech MX Master 3S Mouse', 'Wireless Performance Mouse with Quiet Clicks and 8K DPI', 5, 4, 99.99, 25, 'units', 'ACTIVE'),
(3, 'PROD-1003', 'Ergonomic Mesh Office Chair', 'Breathable Mesh Chair with Adjustable Lumbar Support & Armrests', 3, 3, 280.00, 10, 'units', 'ACTIVE'),
(4, 'PROD-1004', 'Cisco Catalyst 24-Port Switch', 'Managed Enterprise Gigabit Switch with Power over Ethernet', 4, 1, 750.00, 5, 'units', 'ACTIVE'),
(5, 'PROD-1005', 'Premium Recycled Copy Paper Box', 'Case of 10 Reams 8.5" x 11" 20lb White Copy Paper', 2, 2, 45.00, 30, 'boxes', 'ACTIVE'),
(6, 'PROD-1006', 'MacBook Pro 16" M3 Max', 'Apple Laptop 36GB RAM, 1TB SSD, Space Black', 1, 1, 2499.00, 8, 'units', 'ACTIVE'),
(7, 'PROD-1007', 'Electric Standing Desk 60x30', 'Dual-Motor Height Adjustable Standing Desk Frame with Memory', 3, 3, 420.00, 12, 'units', 'ACTIVE'),
(8, 'PROD-1008', 'Anker USB-C 10-in-1 Hub', 'Multi-Port Adapter with HDMI, Ethernet, SD Reader & 100W PD', 5, 4, 65.00, 20, 'units', 'ACTIVE'),
(9, 'PROD-1009', 'Cat6 Shielded Ethernet Cable 100ft', 'High Speed Pure Copper Network Cable RJ45 Connector', 4, 4, 24.50, 40, 'rolls', 'ACTIVE'),
(10, 'PROD-1010', 'Heavy Duty Gel Ink Pens (Pack of 12)', 'Smooth 0.7mm Medium Point Black Ink Pens', 2, 2, 14.99, 50, 'packs', 'ACTIVE'),
(11, 'PROD-1011', 'Ubiquiti UniFi 6 Pro Access Point', 'Wi-Fi 6 Dual-Band Enterprise AP with 5.3 Gbps Rate', 4, 5, 179.00, 15, 'units', 'ACTIVE'),
(12, 'PROD-1012', 'Mechanical RGB Keyboard Wireless', 'Hot-Swappable Tactile Switch Mechanical Keyboard', 5, 4, 129.99, 15, 'units', 'ACTIVE'),
(13, 'PROD-1013', 'Laser Printer Multifunction', 'Monochrome All-in-One Wireless Laser Printer with Duplex', 2, 2, 320.00, 6, 'units', 'ACTIVE'),
(14, 'PROD-1014', 'Steel Filing Cabinet 3-Drawer', 'Lockable Mobile Under-Desk File Storage Cabinet', 3, 3, 160.00, 10, 'units', 'ACTIVE'),
(15, 'PROD-1015', '4K Webcam with Dual Mics', 'Ultra HD Streaming Camera with Auto-Focus and Privacy Cover', 5, 1, 89.50, 20, 'units', 'ACTIVE');

-- 6. Inventory Seed (Quantity & Reserved)
INSERT INTO `inventory` (`id`, `product_id`, `warehouse_id`, `quantity`, `reserved_quantity`) VALUES
-- Healthy Stock Items
(1, 1, 1, 45, 2),
(2, 1, 2, 30, 0),
(3, 2, 1, 80, 5),
(4, 2, 3, 60, 0),
(5, 3, 1, 25, 0),
(6, 4, 1, 12, 1),

-- Low Stock Items (quantity <= reorder_level)
(7, 5, 2, 18, 0),   -- Reorder: 30
(8, 6, 1, 5, 1),    -- Reorder: 8
(9, 7, 3, 8, 0),    -- Reorder: 12
(10, 8, 2, 14, 2),  -- Reorder: 20

-- Out of Stock Items (quantity = 0)
(11, 9, 1, 0, 0),   -- Reorder: 40
(12, 11, 2, 0, 0),  -- Reorder: 15

-- More Healthy Stock
(13, 10, 1, 120, 10),
(14, 12, 1, 35, 3),
(15, 13, 3, 22, 0),
(16, 14, 2, 16, 0),
(17, 15, 1, 50, 4);

-- 7. Transactions History Seed
INSERT INTO `transactions` (`id`, `product_id`, `warehouse_id`, `user_id`, `transaction_type`, `quantity`, `reference_number`, `notes`, `transaction_date`) VALUES
(1, 1, 1, 1, 'STOCK_IN', 50, 'PO-2026-001', 'Initial stock intake from Dell logistics', NOW() - INTERVAL 6 DAY),
(2, 2, 1, 3, 'STOCK_IN', 100, 'PO-2026-004', 'Bulk peripheral order received', NOW() - INTERVAL 5 DAY),
(3, 1, 1, 2, 'STOCK_OUT', 5, 'SO-2026-089', 'Dispatched for IT Onboarding department', NOW() - INTERVAL 4 DAY),
(4, 2, 1, 2, 'STOCK_OUT', 20, 'SO-2026-092', 'Fulfillment for engineering team', NOW() - INTERVAL 3 DAY),
(5, 5, 2, 3, 'STOCK_OUT', 22, 'SO-2026-104', 'Quarterly office stationery distribution', NOW() - INTERVAL 2 DAY),
(6, 6, 1, 2, 'STOCK_OUT', 3, 'SO-2026-112', 'Executive hardware allocation', NOW() - INTERVAL 1 DAY),
(7, 10, 1, 1, 'STOCK_IN', 40, 'PO-2026-015', 'Pen stock replenishment', NOW()),
(8, 1, 1, 2, 'TRANSFER', 10, 'TR-2026-002', 'Inter-warehouse stock rebalancing NY -> LA', NOW() - INTERVAL 12 HOUR);

-- 8. Alerts Seed
INSERT INTO `alerts` (`id`, `product_id`, `warehouse_id`, `alert_type`, `message`, `status`, `created_at`) VALUES
(1, 5, 2, 'LOW_STOCK', 'Stock level (18 boxes) is below reorder threshold (30 boxes) at West Coast Hub LA', 'ACTIVE', NOW() - INTERVAL 3 DAY),
(2, 6, 1, 'LOW_STOCK', 'Stock level (5 units) is below reorder threshold (8 units) at Central Warehouse NY', 'ACTIVE', NOW() - INTERVAL 2 DAY),
(3, 7, 3, 'LOW_STOCK', 'Stock level (8 units) is below reorder threshold (12 units) at Midwest Center Chicago', 'ACTIVE', NOW() - INTERVAL 2 DAY),
(4, 8, 2, 'LOW_STOCK', 'Stock level (14 units) is below reorder threshold (20 units) at West Coast Hub LA', 'ACTIVE', NOW() - INTERVAL 1 DAY),
(5, 9, 1, 'OUT_OF_STOCK', 'Product Cat6 Shielded Ethernet Cable 100ft is completely OUT OF STOCK at Central Warehouse NY', 'ACTIVE', NOW() - INTERVAL 1 DAY),
(6, 11, 2, 'OUT_OF_STOCK', 'Product Ubiquiti UniFi 6 Pro Access Point is completely OUT OF STOCK at West Coast Hub LA', 'ACTIVE', NOW() - INTERVAL 12 HOUR);

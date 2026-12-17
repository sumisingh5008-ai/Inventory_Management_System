
CREATE DATABASE inventory_system_db;

USE inventory_system_db;

-- 1. CATEGORIES
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255)
);

INSERT INTO categories (category_name, description) VALUES
('Electronics', 'Electronic products'),
('Computer Accessories', 'Computer accessories'),
('Office Furniture', 'Office furniture'),
('Stationery', 'Office stationery'),
('Printers and Scanners', 'Printing equipment'),
('Networking Equipment', 'Networking products'),
('Storage Devices', 'Storage products'),
('Office Supplies', 'Daily office supplies'),
('Computer Peripherals', 'Computer peripherals'),
('Power and Backup', 'Power backup devices');

-- 2. SUPPLIERS
CREATE TABLE suppliers (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100),
    phone VARCHAR(15) UNIQUE,
    email VARCHAR(100) UNIQUE,
    address VARCHAR(255),
    city VARCHAR(80),
    supplier_status ENUM('Active','Inactive') DEFAULT 'Active'
);

INSERT INTO suppliers
(supplier_name, contact_person, phone, email, address, city) VALUES
('Tech World', 'Rahul Sharma', '9811100001', 'techworld@gmail.com', 'Nehru Place', 'Delhi'),
('Digital Solutions', 'Amit Kumar', '9811100002', 'digitalsolutions@gmail.com', 'Lajpat Nagar', 'Delhi'),
('Office Mart', 'Neha Verma', '9811100003', 'officemart@gmail.com', 'Karol Bagh', 'Delhi'),
('Smart Electronics', 'Rohit Singh', '9811100004', 'smartelectronics@gmail.com', 'Sector 18', 'Noida'),
('Computer Hub', 'Priya Gupta', '9811100005', 'computerhub@gmail.com', 'Sector 62', 'Noida'),
('Network Store', 'Ankit Jain', '9811100006', 'networkstore@gmail.com', 'Connaught Place', 'Delhi'),
('Modern Supplies', 'Pooja Mehta', '9811100007', 'modernsupply@gmail.com', 'Rohini', 'Delhi'),
('Power Tech', 'Karan Malhotra', '9811100008', 'powertech@gmail.com', 'Sector 15', 'Noida');

-- 3. CUSTOMERS
CREATE TABLE customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15),
    email VARCHAR(100),
    city VARCHAR(80)
);

INSERT INTO customers
(customer_name, phone, email, city) VALUES
('Aarav Enterprises', '9891000001', 'aarav@gmail.com', 'Delhi'),
('Bright Solutions', '9891000002', 'bright@gmail.com', 'Noida'),
('City Office Store', '9891000003', 'cityoffice@gmail.com', 'Ghaziabad'),
('Digital Point', '9891000004', 'digital@gmail.com', 'Delhi'),
('Future Computers', '9891000005', 'future@gmail.com', 'Noida'),
('Global Services', '9891000006', 'global@gmail.com', 'Faridabad'),
('Metro Business', '9891000007', 'metro@gmail.com', 'Delhi'),
('New Age Systems', '9891000008', 'newage@gmail.com', 'Noida'),
('Prime Technologies', '9891000009', 'prime@gmail.com', 'Gurugram'),
('Royal Enterprises', '9891000010', 'royal@gmail.com', 'Delhi');

-- 4. PRODUCTS
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    category_id INT,
    supplier_id INT,
    purchase_price DECIMAL(10,2) NOT NULL,
    selling_price DECIMAL(10,2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    minimum_stock INT DEFAULT 5,
    product_status ENUM('Active','Inactive') DEFAULT 'Active',
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);

INSERT INTO products
(product_name, category_id, supplier_id, purchase_price,
 selling_price, stock_quantity, minimum_stock) VALUES
('Dell Laptop',1,1,42000,48000,25,5),
('HP Laptop',1,1,39000,45000,18,5),
('Lenovo Laptop',1,2,41000,47000,12,5),
('Samsung Monitor',1,4,8500,10500,30,8),
('LED Monitor 24 Inch',1,4,7000,9000,22,5),
('Wireless Mouse',2,5,350,600,100,15),
('Gaming Mouse',2,5,900,1400,45,10),
('Mechanical Keyboard',2,5,1500,2200,35,8),
('USB Keyboard',2,2,450,750,60,10),
('Office Chair',3,3,3500,5000,14,4),
('Computer Table',3,3,4200,6000,10,3),
('Printer HP',5,1,6500,8500,16,4),
('Canon Scanner',5,4,5500,7200,8,3),
('WiFi Router',6,6,1200,1800,40,8),
('Network Switch',6,6,2500,3500,20,5),
('Pen Drive 64GB',7,2,400,650,75,10),
('External HDD 1TB',7,5,3800,4800,20,5),
('SSD 512GB',7,5,2800,3800,25,5),
('A4 Paper Pack',8,7,180,250,120,20),
('Office Notebook',4,7,40,65,200,30),
('Blue Ball Pen Box',4,7,120,180,90,15),
('UPS 600VA',10,8,2200,3000,12,4),
('Power Bank',1,8,900,1400,28,5),
('Webcam HD',9,2,1100,1600,32,6),
('Headphones',9,5,650,1000,3,5);

-- 5. PURCHASES
CREATE TABLE purchases (
    purchase_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_id INT NOT NULL,
    total_amount DECIMAL(12,2) NOT NULL,
    purchase_date DATE NOT NULL,
    payment_status ENUM('Paid','Pending') DEFAULT 'Paid',
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);

INSERT INTO purchases
(supplier_id, total_amount, purchase_date, payment_status) VALUES
(1,125000,'2026-12-01','Paid'),
(2,45000,'2026-12-02','Paid'),
(3,65000,'2026-12-03','Pending'),
(4,85000,'2026-12-04','Paid'),
(5,38000,'2026-12-05','Paid'),
(6,52000,'2026-12-06','Pending'),
(7,18000,'2026-12-07','Paid'),
(8,32000,'2026-12-08','Paid');

-- 6. SALES
CREATE TABLE sales (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    total_amount DECIMAL(12,2) NOT NULL,
    sale_date DATE NOT NULL,
    payment_method ENUM('Cash','UPI','Card','Bank Transfer') DEFAULT 'Cash',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

INSERT INTO sales
(customer_id, total_amount, sale_date, payment_method) VALUES
(1,48000,'2026-12-01','UPI'),
(2,10500,'2026-12-02','Card'),
(3,5000,'2026-12-03','Cash'),
(4,1800,'2026-12-04','UPI'),
(5,45000,'2026-12-05','Bank Transfer'),
(6,8500,'2026-12-06','Card'),
(7,7200,'2026-12-07','UPI'),
(8,3000,'2026-12-08','Cash'),
(9,4800,'2026-12-09','UPI'),
(10,1600,'2026-12-10','Cash'),
(1,1400,'2026-12-11','Card'),
(2,9000,'2026-12-12','UPI');

-- 7. STOCK TRANSACTIONS
CREATE TABLE stock_transactions (
    transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    transaction_type ENUM('Purchase','Sale','Adjustment') NOT NULL,
    quantity INT NOT NULL,
    transaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    remarks VARCHAR(255),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Sample stock transaction records
INSERT INTO stock_transactions
(product_id, transaction_type, quantity, transaction_date, remarks) VALUES
(1,'Purchase',25,'2026-12-01 10:00:00','Opening stock'),
(2,'Purchase',18,'2026-12-01 10:30:00','Opening stock'),
(6,'Purchase',100,'2026-12-02 11:00:00','Opening stock'),
(12,'Purchase',16,'2026-12-03 12:00:00','Opening stock'),
(25,'Purchase',3,'2026-12-04 13:00:00','Low stock sample');

SELECT 'Database created successfully!' AS Message;

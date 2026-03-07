CREATE DATABASE IF NOT EXISTS securityinfo_db;
USE securityinfo_db;

-- Table for Personnel (Ref: Table 4.3.1 in project guide)
CREATE TABLE personnel (
    id INT AUTO_INCREMENT PRIMARY KEY,
    officer_id VARCHAR(20) UNIQUE NOT NULL,
    fname VARCHAR(100) NOT NULL,
    rank VARCHAR(50),
    password VARCHAR(255) NOT NULL
);

-- Table for Signals (Ref: Table 4.3.2 in project guide)
CREATE TABLE signals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    signal_type VARCHAR(100),
    description TEXT,
    location VARCHAR(255),
    status ENUM('Active', 'Cleared') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
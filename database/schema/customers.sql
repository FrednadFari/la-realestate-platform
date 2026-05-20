-- ============================================================
-- LA Real Estate Platform — Customer Database Schema
-- Engine: MySQL 8.0 on AWS RDS
-- ============================================================

CREATE DATABASE IF NOT EXISTS re_platform CHARACTER SET utf8mb4;
USE re_platform;

-- ── CUSTOMERS ────────────────────────────────────────────────
CREATE TABLE customers (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    customer_type   ENUM('tenant', 'buyer', 'seller') NOT NULL,
    first_name      VARCHAR(100) NOT NULL,
    last_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(255) UNIQUE,
    phone           VARCHAR(30),
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_type (customer_type),
    INDEX idx_email (email)
);

-- ── PROPERTIES ───────────────────────────────────────────────
CREATE TABLE properties (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    apn             VARCHAR(20) UNIQUE NOT NULL COMMENT 'Assessor Parcel Number — canonical LA County ID',
    address         VARCHAR(255) NOT NULL,
    zip_code        CHAR(5) NOT NULL,
    city            VARCHAR(100) DEFAULT 'Los Angeles',
    property_type   ENUM('SFR', 'MFR', 'CONDO', 'COMMERCIAL') NOT NULL,
    bedrooms        TINYINT UNSIGNED,
    bathrooms       DECIMAL(3,1),
    sqft            INT UNSIGNED,
    lot_sqft        INT UNSIGNED,
    year_built      SMALLINT UNSIGNED,
    attributes      JSON COMMENT 'Extra features: pool, garage, HOA, etc.',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_zip (zip_code),
    INDEX idx_type (property_type)
);

-- ── LEASES ───────────────────────────────────────────────────
CREATE TABLE leases (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    property_id     BIGINT UNSIGNED NOT NULL,
    tenant_id       BIGINT UNSIGNED NOT NULL,
    start_date      DATE NOT NULL,
    end_date        DATE,
    monthly_rent    DECIMAL(10,2) NOT NULL,
    deposit         DECIMAL(10,2),
    status          ENUM('active', 'expired', 'terminated') DEFAULT 'active',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (property_id) REFERENCES properties(id),
    FOREIGN KEY (tenant_id)   REFERENCES customers(id),
    INDEX idx_status (status),
    INDEX idx_property (property_id)
);

-- ── TRANSACTIONS ─────────────────────────────────────────────
CREATE TABLE transactions (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    property_id     BIGINT UNSIGNED NOT NULL,
    customer_id     BIGINT UNSIGNED NOT NULL,
    transaction_type ENUM('buy', 'sell') NOT NULL,
    price           DECIMAL(12,2) NOT NULL,
    transaction_date DATE NOT NULL,
    notes           TEXT,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (property_id)  REFERENCES properties(id),
    FOREIGN KEY (customer_id)  REFERENCES customers(id),
    INDEX idx_date (transaction_date),
    INDEX idx_type (transaction_type)
);

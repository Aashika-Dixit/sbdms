-- ============================================================
-- Smart Blood Donation Management System (SBDMS)
-- Database Schema (SQLite)
-- ============================================================

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS admin;
DROP TABLE IF EXISTS blood_requests;
DROP TABLE IF EXISTS blood_inventory;
DROP TABLE IF EXISTS donation_records;
DROP TABLE IF EXISTS hospitals;
DROP TABLE IF EXISTS notifications;

-- ------------------------------------------------------------
-- USERS TABLE (Donors & Recipients)
-- ------------------------------------------------------------
CREATE TABLE users (
    user_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name            VARCHAR(100)   NOT NULL,
    email           VARCHAR(120)   NOT NULL UNIQUE,
    password_hash   VARCHAR(255)   NOT NULL,
    blood_group     VARCHAR(5)     NOT NULL,
    contact_number  VARCHAR(15)    NOT NULL UNIQUE,
    city            VARCHAR(80)    NOT NULL,
    role            VARCHAR(15)    NOT NULL CHECK(role IN ('donor','recipient')),
    availability    VARCHAR(10)    DEFAULT 'Available',   -- Available / Unavailable (donor only)
    is_approved     INTEGER        DEFAULT 1,             -- 1 = approved, 0 = pending admin approval
    is_active       INTEGER        DEFAULT 1,             -- 1 = active, 0 = soft-deleted/blocked
    created_at      DATETIME       DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- ADMIN TABLE
-- ------------------------------------------------------------
CREATE TABLE admin (
    admin_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    username        VARCHAR(50)    NOT NULL UNIQUE,
    password_hash   VARCHAR(255)   NOT NULL,
    created_at      DATETIME       DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- BLOOD REQUESTS TABLE
-- ------------------------------------------------------------
CREATE TABLE blood_requests (
    request_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    recipient_id    INTEGER        NOT NULL,
    donor_id        INTEGER,                              -- NULL until a donor is targeted/matched
    blood_group     VARCHAR(5)     NOT NULL,
    units_needed    INTEGER        DEFAULT 1,
    hospital_name   VARCHAR(120),
    city            VARCHAR(80),
    urgency         VARCHAR(10)    DEFAULT 'Normal' CHECK(urgency IN ('Low','Normal','High','Critical')),
    status          VARCHAR(15)    DEFAULT 'Pending' CHECK(status IN ('Pending','Accepted','Rejected','Completed')),
    notes           TEXT,
    request_date    DATETIME       DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (recipient_id) REFERENCES users(user_id),
    FOREIGN KEY (donor_id) REFERENCES users(user_id)
);

-- ------------------------------------------------------------
-- BLOOD INVENTORY TABLE
-- ------------------------------------------------------------
CREATE TABLE blood_inventory (
    inventory_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    blood_group     VARCHAR(5)     NOT NULL UNIQUE,
    units_available INTEGER        NOT NULL DEFAULT 0,
    last_updated    DATETIME       DEFAULT CURRENT_TIMESTAMP
);

-- ------------------------------------------------------------
-- DONATION RECORDS TABLE
-- ------------------------------------------------------------
CREATE TABLE donation_records (
    donation_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id        INTEGER        NOT NULL,
    request_id      INTEGER,                              -- linked request, if any
    units_donated   INTEGER        DEFAULT 1,
    donation_date   DATETIME       DEFAULT CURRENT_TIMESTAMP,
    location        VARCHAR(120),
    FOREIGN KEY (donor_id) REFERENCES users(user_id),
    FOREIGN KEY (request_id) REFERENCES blood_requests(request_id)
);

-- ------------------------------------------------------------
-- HOSPITALS TABLE
-- ------------------------------------------------------------
CREATE TABLE hospitals (
    hospital_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name            VARCHAR(150)   NOT NULL,
    address         VARCHAR(200),
    city            VARCHAR(80),
    contact_number  VARCHAR(15)
);

-- ------------------------------------------------------------
-- NOTIFICATIONS TABLE (simple in-app notifications)
-- ------------------------------------------------------------
CREATE TABLE notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER        NOT NULL,
    message         VARCHAR(255)   NOT NULL,
    is_read         INTEGER        DEFAULT 0,
    created_at      DATETIME       DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- ------------------------------------------------------------
-- SEED DATA: Blood Inventory (8 standard groups start at 0)
-- ------------------------------------------------------------
INSERT INTO blood_inventory (blood_group, units_available) VALUES
('A+', 10), ('A-', 5), ('B+', 12), ('B-', 4),
('AB+', 6), ('AB-', 2), ('O+', 15), ('O-', 8);

-- ------------------------------------------------------------
-- SEED DATA: Sample Hospitals
-- ------------------------------------------------------------
INSERT INTO hospitals (name, address, city, contact_number) VALUES
('City Care Hospital', 'MG Road', 'Indore', '0731-2345678'),
('LifeLine Multispeciality Hospital', 'AB Road', 'Indore', '0731-8765432'),
('Sunrise Medical Center', 'Vijay Nagar', 'Indore', '0731-1122334');

-- ------------------------------------------------------------
-- SEED DATA: Default Admin (username: admin / password: admin123)
-- Password hash is generated by init_db.py using werkzeug, NOT stored here.
-- See init_db.py for actual admin account creation.
-- ------------------------------------------------------------

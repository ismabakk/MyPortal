-- Creating MyPortal DB --
CREATE DATABASE IF NOT EXISTS gym_portal_db;
USE gym_portal_db;

-- 1. Users Table (Login and Account Details)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(30),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    zip_code VARCHAR(20),
    plan VARCHAR(20) DEFAULT 'Basic' -- Basic, Standard, Premium
);

-- 2. Gyms Table (Gym Search Feature)
CREATE TABLE IF NOT EXISTS gyms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gym_name VARCHAR(255) NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    zip_code VARCHAR(20)
);

-- 3. Memberships Table (Membership Status & Cancellation Tracking)
CREATE TABLE IF NOT EXISTS memberships (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    gym_id INT NULL,
    plan VARCHAR(20),
    status VARCHAR(50) DEFAULT 'NONE', -- ACTIVE, CANCELLED, NONE
    start_date DATE,
    cancelled_at DATETIME NULL,
    cancel_reason VARCHAR(100),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (gym_id) REFERENCES gyms(id) ON DELETE SET NULL
);
-- Creating MyPortal DB --
CREATE DATABASE IF NOT EXISTS gym_portal_db;
USE gym_portal_db;

-- 1. Users Table (Login and Account Details)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(30),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    zip_code VARCHAR(20),
    plan VARCHAR(20) DEFAULT 'Basic' -- Basic, Standard, Premium
);

-- 2. Gyms Table (Gym Search Feature)
CREATE TABLE IF NOT EXISTS gyms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gym_name VARCHAR(255) NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    zip_code VARCHAR(20)
);

-- 3. Memberships Table (Membership Status & Cancellation Tracking)
CREATE TABLE IF NOT EXISTS memberships (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    gym_id INT NULL,
    plan VARCHAR(20),
    status VARCHAR(50) DEFAULT 'NONE', -- ACTIVE, CANCELLED, NONE
    start_date DATE,
    cancelled_at DATETIME NULL,
    cancel_reason VARCHAR(100),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (gym_id) REFERENCES gyms(id) ON DELETE SET NULL
);
-- Creating MyPortal DB --
CREATE DATABASE IF NOT EXISTS gym_portal_db;
USE gym_portal_db;

-- 1. Users Table (Login and Account Details)
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(30),
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    zip_code VARCHAR(20)
);

-- 2. Gyms Table (Gym Search Feature)
CREATE TABLE IF NOT EXISTS gyms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gym_name VARCHAR(255) NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    zip_code VARCHAR(20)
);

-- 3. Memberships Table (Membership Status & Cancellation Tracking)
CREATE TABLE IF NOT EXISTS memberships (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    gym_id INT NULL,
    status VARCHAR(50) DEFAULT 'NONE', -- ACTIVE, CANCELLED, NONE
    start_date DATE,
    cancelled_at DATETIME NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (gym_id) REFERENCES gyms(id) ON DELETE SET NULL
);

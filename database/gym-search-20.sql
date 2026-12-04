-- Gym search: 20 fictional gyms with prices, hours, ratings and amenities.
-- Run AFTER database/schema.sql. Safe to run more than once.
-- Adds 3 new tables (gym_details, amenities, gym_amenities); does not change existing tables.
USE gym_portal_db;

CREATE TABLE IF NOT EXISTS gym_details (
    gym_id INT PRIMARY KEY,
    monthly_price DECIMAL(6,2),
    open_hours VARCHAR(100),
    open_24_7 BOOLEAN DEFAULT FALSE,
    rating DECIMAL(2,1),
    phone VARCHAR(20),
    description VARCHAR(255),
    FOREIGN KEY (gym_id) REFERENCES gyms(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS amenities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS gym_amenities (
    gym_id INT NOT NULL,
    amenity_id INT NOT NULL,
    PRIMARY KEY (gym_id, amenity_id),
    FOREIGN KEY (gym_id) REFERENCES gyms(id) ON DELETE CASCADE,
    FOREIGN KEY (amenity_id) REFERENCES amenities(id) ON DELETE CASCADE
);

-- 1. Gyms (only added if a gym with the same name is not already there)
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Northloop Strength Co.', '210 Washington Ave N', 'Minneapolis', '55401' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Northloop Strength Co.');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Lakeside Fitness Club', '3100 Lake St W', 'Minneapolis', '55416' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Lakeside Fitness Club');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Capitol Athletic Center', '75 Rice St', 'St. Paul', '55103' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Capitol Athletic Center');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Maple Grove Performance Gym', '12000 Elm Creek Blvd', 'Maple Grove', '55369' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Maple Grove Performance Gym');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Riverbend 24/7 Fitness', '400 Main St', 'Anoka', '55303' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Riverbend 24/7 Fitness');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Bloomington Power House', '8100 Lyndale Loop', 'Bloomington', '55420' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Bloomington Power House');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Roseville Family Fitness', '2450 Fairview Ct', 'Roseville', '55113' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Roseville Family Fitness');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Edina Wellness Studio', '5200 France Pl', 'Edina', '55424' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Edina Wellness Studio');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Eden Prairie Climb & Fit', '9900 Prairie Center Way', 'Eden Prairie', '55344' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Eden Prairie Climb & Fit');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Plymouth Aquatic Club', '3300 Vicksburg Trl', 'Plymouth', '55447' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Plymouth Aquatic Club');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Burnsville Iron Works', '1100 County Rd 42 Ct', 'Burnsville', '55337' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Burnsville Iron Works');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Woodbury Total Fitness', '8600 Valley Creek Pl', 'Woodbury', '55125' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Woodbury Total Fitness');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Uptown Spin & Yoga', '1400 Lagoon Walk', 'Minneapolis', '55408' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Uptown Spin & Yoga');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Midway Community Gym', '1750 University Ave Ct', 'St. Paul', '55104' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Midway Community Gym');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Richfield Fit Hub', '6600 Nicollet Sq', 'Richfield', '55423' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Richfield Fit Hub');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'St. Louis Park Athletic', '3800 Excelsior Pl', 'St. Louis Park', '55416' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'St. Louis Park Athletic');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Brooklyn Park Boxing & Fitness', '7500 Zane Ave Ct', 'Brooklyn Park', '55443' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Brooklyn Park Boxing & Fitness');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Maplewood Pool & Fitness', '1900 Beam Ave Ct', 'Maplewood', '55109' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Maplewood Pool & Fitness');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Northeast Climbing Collective', '1500 Central Ave Ct', 'Minneapolis', '55413' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Northeast Climbing Collective');
INSERT INTO gyms (gym_name, address, city, zip_code) SELECT 'Downtown St. Paul Fitness', '360 Wabasha Ct', 'St. Paul', '55102' FROM DUAL
    WHERE NOT EXISTS (SELECT 1 FROM gyms WHERE gym_name = 'Downtown St. Paul Fitness');

-- 2. Amenities
INSERT IGNORE INTO amenities (name) VALUES ('Basketball Court'), ('Cardio Machines'), ('Childcare'), ('Free Weights'), ('Group Classes'), ('Parking'), ('Personal Training'), ('Pool'), ('Rock Climbing'), ('Sauna'), ('Showers'), ('Yoga Studio');

-- 3. Gym details (price, hours, rating, phone, description)
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 49, '5am - 11pm', 0, 4.6, '612-555-0101', 'Strength-focused gym with lifting platforms and coaching.' FROM gyms WHERE gym_name = 'Northloop Strength Co.'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 65, 'Open 24/7', 1, 4.4, '612-555-0102', 'Full-service club near the lakes with a pool and classes.' FROM gyms WHERE gym_name = 'Lakeside Fitness Club'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 55, '5am - 10pm', 0, 4.2, '651-555-0103', 'Classic athletic club with courts and group classes.' FROM gyms WHERE gym_name = 'Capitol Athletic Center'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 72, '5am - 11pm', 0, 4.7, '763-555-0104', 'Performance training with a big turf area and coaches.' FROM gyms WHERE gym_name = 'Maple Grove Performance Gym'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 25, 'Open 24/7', 1, 3.9, '763-555-0105', 'Budget-friendly gym that never closes.' FROM gyms WHERE gym_name = 'Riverbend 24/7 Fitness'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 39, 'Open 24/7', 1, 4.3, '952-555-0106', 'Big open floor with racks, machines and turf.' FROM gyms WHERE gym_name = 'Bloomington Power House'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 58, '6am - 10pm', 0, 4.5, '651-555-0107', 'Family gym with childcare and a kids'' swim area.' FROM gyms WHERE gym_name = 'Roseville Family Fitness'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 89, '6am - 9pm', 0, 4.8, '952-555-0108', 'Boutique studio for yoga, pilates and recovery.' FROM gyms WHERE gym_name = 'Edina Wellness Studio'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 75, '6am - 11pm', 0, 4.6, '952-555-0109', 'Climbing walls plus a full fitness floor.' FROM gyms WHERE gym_name = 'Eden Prairie Climb & Fit'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 69, '5am - 10pm', 0, 4.4, '763-555-0110', 'Lap pool, hot tub and swim lessons.' FROM gyms WHERE gym_name = 'Plymouth Aquatic Club'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 29, 'Open 24/7', 1, 4.0, '952-555-0111', 'No-frills lifting gym with heavy dumbbells.' FROM gyms WHERE gym_name = 'Burnsville Iron Works'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 62, '5am - 11pm', 0, 4.5, '651-555-0112', 'All-in-one club with courts, pool and classes.' FROM gyms WHERE gym_name = 'Woodbury Total Fitness'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 45, '6am - 9pm', 0, 4.7, '612-555-0113', 'Spin and yoga classes in a small friendly studio.' FROM gyms WHERE gym_name = 'Uptown Spin & Yoga'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 19, '6am - 10pm', 0, 3.8, '651-555-0114', 'Low-cost neighborhood gym with the basics.' FROM gyms WHERE gym_name = 'Midway Community Gym'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 35, 'Open 24/7', 1, 4.1, '612-555-0115', '24/7 access gym with a small group class room.' FROM gyms WHERE gym_name = 'Richfield Fit Hub'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 59, '5am - 10pm', 0, 4.3, '952-555-0116', 'Courts, track and a large weight room.' FROM gyms WHERE gym_name = 'St. Louis Park Athletic'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 49, '6am - 10pm', 0, 4.6, '763-555-0117', 'Boxing classes, heavy bags and conditioning.' FROM gyms WHERE gym_name = 'Brooklyn Park Boxing & Fitness'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 52, '5am - 9pm', 0, 4.2, '651-555-0118', 'Indoor pool, sauna and a quiet cardio room.' FROM gyms WHERE gym_name = 'Maplewood Pool & Fitness'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 79, '10am - 11pm', 0, 4.9, '612-555-0119', 'Bouldering gym with yoga and a training area.' FROM gyms WHERE gym_name = 'Northeast Climbing Collective'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);
INSERT INTO gym_details (gym_id, monthly_price, open_hours, open_24_7, rating, phone, description)
    SELECT id, 42, 'Open 24/7', 1, 4.0, '651-555-0120', 'Skyway-connected 24/7 gym for busy schedules.' FROM gyms WHERE gym_name = 'Downtown St. Paul Fitness'
    ON DUPLICATE KEY UPDATE monthly_price = VALUES(monthly_price), open_hours = VALUES(open_hours), open_24_7 = VALUES(open_24_7), rating = VALUES(rating), phone = VALUES(phone), description = VALUES(description);

-- 4. Which gym has which amenities
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Free Weights', 'Personal Training', 'Showers') WHERE g.gym_name = 'Northloop Strength Co.';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Pool', 'Sauna', 'Group Classes', 'Cardio Machines', 'Showers') WHERE g.gym_name = 'Lakeside Fitness Club';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Basketball Court', 'Group Classes', 'Cardio Machines', 'Showers') WHERE g.gym_name = 'Capitol Athletic Center';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Personal Training', 'Free Weights', 'Group Classes', 'Childcare', 'Parking') WHERE g.gym_name = 'Maple Grove Performance Gym';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Cardio Machines', 'Free Weights', 'Parking') WHERE g.gym_name = 'Riverbend 24/7 Fitness';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Free Weights', 'Cardio Machines', 'Parking', 'Showers') WHERE g.gym_name = 'Bloomington Power House';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Pool', 'Childcare', 'Group Classes', 'Parking') WHERE g.gym_name = 'Roseville Family Fitness';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Yoga Studio', 'Sauna', 'Personal Training', 'Showers') WHERE g.gym_name = 'Edina Wellness Studio';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Rock Climbing', 'Yoga Studio', 'Cardio Machines', 'Parking') WHERE g.gym_name = 'Eden Prairie Climb & Fit';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Pool', 'Sauna', 'Group Classes', 'Showers', 'Parking') WHERE g.gym_name = 'Plymouth Aquatic Club';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Free Weights', 'Cardio Machines', 'Parking') WHERE g.gym_name = 'Burnsville Iron Works';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Pool', 'Basketball Court', 'Group Classes', 'Childcare', 'Parking') WHERE g.gym_name = 'Woodbury Total Fitness';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Yoga Studio', 'Group Classes', 'Showers') WHERE g.gym_name = 'Uptown Spin & Yoga';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Cardio Machines', 'Free Weights', 'Basketball Court') WHERE g.gym_name = 'Midway Community Gym';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Cardio Machines', 'Free Weights', 'Group Classes') WHERE g.gym_name = 'Richfield Fit Hub';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Basketball Court', 'Free Weights', 'Cardio Machines', 'Showers') WHERE g.gym_name = 'St. Louis Park Athletic';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Group Classes', 'Personal Training', 'Free Weights') WHERE g.gym_name = 'Brooklyn Park Boxing & Fitness';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Pool', 'Sauna', 'Cardio Machines', 'Parking') WHERE g.gym_name = 'Maplewood Pool & Fitness';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Rock Climbing', 'Yoga Studio', 'Free Weights') WHERE g.gym_name = 'Northeast Climbing Collective';
INSERT IGNORE INTO gym_amenities (gym_id, amenity_id)
    SELECT g.id, a.id FROM gyms g JOIN amenities a ON a.name IN ('Cardio Machines', 'Free Weights', 'Showers', 'Personal Training') WHERE g.gym_name = 'Downtown St. Paul Fitness';

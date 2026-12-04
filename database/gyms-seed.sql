-- Sample gyms for testing the Find a gym page. Safe to run more than once.
USE gym_portal_db;
INSERT INTO gyms (gym_name, address, city, zip_code)
SELECT * FROM (
    SELECT 'Northloop Strength Co.' AS gym_name, '210 Washington Ave N' AS address, 'Minneapolis' AS city, '55401' AS zip_code
    UNION ALL SELECT 'Lakeside Fitness Club', '3100 Lake St W', 'Minneapolis', '55416'
    UNION ALL SELECT 'Capitol Athletic Center', '75 Rice St', 'St. Paul', '55103'
    UNION ALL SELECT 'Maple Grove Performance Gym', '12000 Elm Creek Blvd', 'Maple Grove', '55369'
    UNION ALL SELECT 'Riverbend 24/7 Fitness', '400 Main St', 'Anoka', '55303'
) AS sample
WHERE NOT EXISTS (SELECT 1 FROM gyms g WHERE g.gym_name = sample.gym_name);

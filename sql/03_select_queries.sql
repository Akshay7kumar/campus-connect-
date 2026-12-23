
-- 1. Display all users
SELECT * FROM users;

-- 2. Display all students
SELECT * FROM students;

-- 3. Display all categories
SELECT * FROM categories;

-- 4. Display all events with category names
SELECT
    e.event_id,
    e.event_name,
    e.description,
    e.event_date,
    e.venue,
    c.category_name,
    e.max_participants,
    e.status
FROM events e
JOIN categories c
    ON e.category_id = c.category_id;

-- 5. Display published events
SELECT *
FROM events
WHERE status = 'Published';

-- 6. Display upcoming events
SELECT *
FROM events
WHERE event_date >= DATE('now')
ORDER BY event_date;

-- 7. Display student details
SELECT
    s.student_id,
    u.full_name,
    u.email,
    s.usn,
    s.department,
    s.year_of_study
FROM students s
JOIN users u
    ON s.user_id = u.user_id;

-- 8. Display all registrations
SELECT
    r.registration_id,
    u.full_name,
    e.event_name,
    r.registration_date,
    r.status
FROM registrations r
JOIN students s
    ON r.student_id = s.student_id
JOIN users u
    ON s.user_id = u.user_id
JOIN events e
    ON r.event_id = e.event_id;

-- 9. Count registrations for each event
SELECT
    e.event_name,
    COUNT(r.registration_id) AS total_registrations
FROM events e
LEFT JOIN registrations r
    ON e.event_id = r.event_id
    AND r.status = 'Registered'
GROUP BY e.event_id, e.event_name;

-- 10. Display attendance details
SELECT
    u.full_name,
    e.event_name,
    a.attendance_status,
    a.marked_at
FROM attendance a
JOIN registrations r
    ON a.registration_id = r.registration_id
JOIN students s
    ON r.student_id = s.student_id
JOIN users u
    ON s.user_id = u.user_id
JOIN events e
    ON r.event_id = e.event_id;

-- 11. Count students in each department
SELECT
    department,
    COUNT(*) AS total_students
FROM students
GROUP BY department;

-- 12. Database table verification
SELECT name
FROM sqlite_master
WHERE type = 'table'
  AND name NOT LIKE 'sqlite_%'
ORDER BY name;

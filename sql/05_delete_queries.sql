
-- CAUTION:
-- These are examples. Check the IDs before executing.

-- 1. Delete a specific attendance record
DELETE FROM attendance
WHERE attendance_id = 1;

-- 2. Delete a specific registration
DELETE FROM registrations
WHERE registration_id = 1;

-- 3. Delete a specific event
-- Its registrations and attendance are also deleted.
DELETE FROM events
WHERE event_id = 1;

-- 4. Delete a student
-- The linked user and registrations are also deleted.
DELETE FROM students
WHERE student_id = 1;

-- 5. Delete a category only if no event uses it
DELETE FROM categories
WHERE category_id = 6
AND NOT EXISTS (
    SELECT 1
    FROM events
    WHERE events.category_id = categories.category_id
);

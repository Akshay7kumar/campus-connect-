
-- 1. Update student department
UPDATE students
SET department = 'Computer Science'
WHERE student_id = 1;

-- 2. Update student year
UPDATE students
SET year_of_study = 3
WHERE student_id = 1;

-- 3. Update event venue
UPDATE events
SET venue = 'New Seminar Hall'
WHERE event_id = 1;

-- 4. Update event maximum participants
UPDATE events
SET max_participants = 150
WHERE event_id = 1;

-- 5. Publish an event
UPDATE events
SET status = 'Published'
WHERE event_id = 1;

-- 6. Mark an event as completed
UPDATE events
SET status = 'Completed'
WHERE event_id = 1;

-- 7. Cancel a registration
UPDATE registrations
SET status = 'Cancelled'
WHERE registration_id = 1;

-- 8. Reactivate a cancelled registration
UPDATE registrations
SET status = 'Registered'
WHERE registration_id = 1;

-- 9. Update attendance
UPDATE attendance
SET attendance_status = 'Present'
WHERE attendance_id = 1;

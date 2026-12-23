
PRAGMA foreign_keys = ON;

-- =========================================
-- 1. USERS TABLE
-- Stores student and admin login details
-- =========================================

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('student', 'admin')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- =========================================
-- 2. STUDENTS TABLE
-- Stores additional student information
-- =========================================

CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    usn TEXT NOT NULL UNIQUE COLLATE NOCASE,
    department TEXT NOT NULL,
    year_of_study INTEGER NOT NULL
        CHECK (year_of_study BETWEEN 1 AND 6),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE
);

-- =========================================
-- 3. CATEGORIES TABLE
-- Stores event categories
-- =========================================

CREATE TABLE IF NOT EXISTS categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE
);

-- =========================================
-- 4. EVENTS TABLE
-- Stores college event information
-- =========================================

CREATE TABLE IF NOT EXISTS events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name TEXT NOT NULL,
    description TEXT,
    event_date DATE NOT NULL,
    venue TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    max_participants INTEGER NOT NULL
        CHECK (max_participants > 0),
    status TEXT NOT NULL DEFAULT 'Published'
        CHECK (status IN (
            'Draft',
            'Published',
            'Completed',
            'Cancelled'
        )),
    created_by INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (category_id)
        REFERENCES categories(category_id),

    FOREIGN KEY (created_by)
        REFERENCES users(user_id)
        ON DELETE SET NULL
);

-- =========================================
-- 5. REGISTRATIONS TABLE
-- Stores student event registrations
-- =========================================

CREATE TABLE IF NOT EXISTS registrations (
    registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    registration_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL DEFAULT 'Registered'
        CHECK (status IN ('Registered', 'Cancelled')),

    FOREIGN KEY (student_id)
        REFERENCES students(student_id)
        ON DELETE CASCADE,

    FOREIGN KEY (event_id)
        REFERENCES events(event_id)
        ON DELETE CASCADE,

    UNIQUE (student_id, event_id)
);

-- =========================================
-- 6. ATTENDANCE TABLE
-- Stores event attendance
-- =========================================

CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    registration_id INTEGER NOT NULL UNIQUE,
    attendance_status TEXT NOT NULL
        CHECK (attendance_status IN ('Present', 'Absent')),
    marked_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (registration_id)
        REFERENCES registrations(registration_id)
        ON DELETE CASCADE
);

-- =========================================
-- INDEXES
-- Improve searching performance
-- =========================================

CREATE INDEX IF NOT EXISTS idx_events_date
ON events(event_date);

CREATE INDEX IF NOT EXISTS idx_events_category
ON events(category_id);

CREATE INDEX IF NOT EXISTS idx_registrations_student
ON registrations(student_id);

CREATE INDEX IF NOT EXISTS idx_registrations_event
ON registrations(event_id);

-- =========================================
-- DEFAULT EVENT CATEGORIES
-- =========================================

INSERT OR IGNORE INTO categories (category_name)
VALUES
    ('Technical'),
    ('Cultural'),
    ('Sports'),
    ('Workshop'),
    ('Entertainment'),
    ('Other');

-- =========================================
-- EVENT CAPACITY VALIDATION
-- =========================================

CREATE TRIGGER IF NOT EXISTS check_event_capacity_insert
BEFORE INSERT ON registrations
WHEN NEW.status = 'Registered'
BEGIN
    SELECT CASE
        WHEN (
            SELECT status
            FROM events
            WHERE event_id = NEW.event_id
        ) != 'Published'
        THEN RAISE(ABORT, 'Event is not open for registration')
    END;

    SELECT CASE
        WHEN (
            SELECT COUNT(*)
            FROM registrations
            WHERE event_id = NEW.event_id
              AND status = 'Registered'
        ) >= (
            SELECT max_participants
            FROM events
            WHERE event_id = NEW.event_id
        )
        THEN RAISE(ABORT, 'Event is full')
    END;
END;

-- Validate reactivation of cancelled registrations
CREATE TRIGGER IF NOT EXISTS check_event_capacity_update
BEFORE UPDATE OF status ON registrations
WHEN NEW.status = 'Registered'
     AND OLD.status != 'Registered'
BEGIN
    SELECT CASE
        WHEN (
            SELECT status
            FROM events
            WHERE event_id = NEW.event_id
        ) != 'Published'
        THEN RAISE(ABORT, 'Event is not open for registration')
    END;

    SELECT CASE
        WHEN (
            SELECT COUNT(*)
            FROM registrations
            WHERE event_id = NEW.event_id
              AND status = 'Registered'
              AND registration_id != OLD.registration_id
        ) >= (
            SELECT max_participants
            FROM events
            WHERE event_id = NEW.event_id
        )
        THEN RAISE(ABORT, 'Event is full')
    END;
END;

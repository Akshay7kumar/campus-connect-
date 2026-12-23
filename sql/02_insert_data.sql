
PRAGMA foreign_keys = ON;

-- Insert sample events.
-- Existing events with the same name are not duplicated.

INSERT INTO events (
    event_name,
    description,
    event_date,
    venue,
    category_id,
    max_participants,
    status
)
SELECT
    'CodeFest 2026',
    'A technical coding competition for college students.',
    '2026-12-10',
    'Main Auditorium',
    category_id,
    100,
    'Published'
FROM categories
WHERE category_name = 'Technical'
AND NOT EXISTS (
    SELECT 1 FROM events
    WHERE event_name = 'CodeFest 2026'
);

INSERT INTO events (
    event_name,
    description,
    event_date,
    venue,
    category_id,
    max_participants,
    status
)
SELECT
    'Annual Cultural Fest',
    'A celebration of music, dance and cultural activities.',
    '2026-12-15',
    'College Ground',
    category_id,
    200,
    'Published'
FROM categories
WHERE category_name = 'Cultural'
AND NOT EXISTS (
    SELECT 1 FROM events
    WHERE event_name = 'Annual Cultural Fest'
);

INSERT INTO events (
    event_name,
    description,
    event_date,
    venue,
    category_id,
    max_participants,
    status
)
SELECT
    'Web Development Workshop',
    'Learn the fundamentals of modern web development.',
    '2026-12-20',
    'Computer Lab',
    category_id,
    60,
    'Published'
FROM categories
WHERE category_name = 'Workshop'
AND NOT EXISTS (
    SELECT 1 FROM events
    WHERE event_name = 'Web Development Workshop'
);

INSERT INTO events (
    event_name,
    description,
    event_date,
    venue,
    category_id,
    max_participants,
    status
)
SELECT
    'Inter College Cricket Tournament',
    'A cricket tournament featuring teams from different colleges.',
    '2026-12-25',
    'Sports Ground',
    category_id,
    120,
    'Published'
FROM categories
WHERE category_name = 'Sports'
AND NOT EXISTS (
    SELECT 1 FROM events
    WHERE event_name = 'Inter College Cricket Tournament'
);

INSERT INTO events (
    event_name,
    description,
    event_date,
    venue,
    category_id,
    max_participants,
    status
)
SELECT
    'AI Innovation Seminar',
    'A seminar exploring artificial intelligence and innovation.',
    '2026-12-28',
    'Seminar Hall',
    category_id,
    80,
    'Published'
FROM categories
WHERE category_name = 'Technical'
AND NOT EXISTS (
    SELECT 1 FROM events
    WHERE event_name = 'AI Innovation Seminar'
);

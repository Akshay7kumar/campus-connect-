
import sqlite3
from pathlib import Path
from contextlib import contextmanager

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)


# 1. DATABASE CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent

DATABASE_DIR = BASE_DIR / "database"
DATABASE_FILE = DATABASE_DIR / "college_events.db"

SQL_FILE = BASE_DIR / "sql" / "01_create_tables.sql"


# 2. DATABASE CONNECTION

def get_connection():

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# 3. DATABASE SESSION

@contextmanager
def db_session():

    connection = get_connection()

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# 4. INITIALIZE DATABASE

def init_db():

    """
    Initialize a new database or verify an existing one.

    Never delete or overwrite an existing database automatically.
    If the database is damaged, stop and request recovery.
    """

    if not SQL_FILE.exists():
        raise FileNotFoundError(
            f"SQL schema not found: {SQL_FILE}"
        )

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    database_already_exists = DATABASE_FILE.exists()

    # Check existing database integrity first.
    if database_already_exists:

        try:
            check_connection = sqlite3.connect(DATABASE_FILE)

            result = check_connection.execute(
                "PRAGMA integrity_check;"
            ).fetchone()

            check_connection.close()

            if not result or result[0] != "ok":
                raise RuntimeError(
                    "The existing SQLite database is damaged. "
                    "Back up the database and recover it before "
                    "starting CampusConnect. Database file: "
                    + str(DATABASE_FILE)
                )

        except sqlite3.DatabaseError as error:

            raise RuntimeError(
                "SQLite cannot read the existing database. "
                "The database may be corrupted. Make a backup "
                "and recover it before starting CampusConnect. "
                "Database file: "
                + str(DATABASE_FILE)
                + ". Original error: "
                + str(error)
            ) from error

    # Read the SQL schema.
    with open(SQL_FILE, "r", encoding="utf-8") as file:
        sql_script = file.read()

    connection = get_connection()

    try:
        connection.executescript(sql_script)
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print("Database initialized successfully!")


# 5. USER MANAGEMENT

def create_user(full_name, email, password, role="student"):

    if role not in ("student", "admin"):
        raise ValueError("Invalid user role.")

    password_hash = generate_password_hash(password)

    with db_session() as connection:

        cursor = connection.execute("""
            INSERT INTO users
            (full_name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (
            full_name,
            email,
            password_hash,
            role
        ))

        return cursor.lastrowid


def get_user_by_email(email):

    with db_session() as connection:

        user = connection.execute("""
            SELECT *
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

        return user


def verify_user(email, password):

    user = get_user_by_email(email)

    if user is None:
        return None

    if check_password_hash(
        user["password_hash"],
        password
    ):
        return user

    return None


# 6. STUDENT REGISTRATION

def create_student(
    user_id,
    usn,
    department,
    year_of_study
):

    with db_session() as connection:

        cursor = connection.execute("""
            INSERT INTO students
            (
                user_id,
                usn,
                department,
                year_of_study
            )
            VALUES (?, ?, ?, ?)
        """, (
            user_id,
            usn,
            department,
            year_of_study
        ))

        return cursor.lastrowid


# 7. GET ALL STUDENTS

def get_all_students():

    with db_session() as connection:

        students = connection.execute("""
            SELECT
                s.student_id,
                s.usn,
                s.department,
                s.year_of_study,
                u.user_id,
                u.full_name,
                u.email,
                u.created_at

            FROM students s

            JOIN users u
                ON s.user_id = u.user_id

            ORDER BY u.full_name
        """).fetchall()

        return students


# 8. SEARCH STUDENTS

def search_students(search_text):

    search_text = f"%{search_text.strip()}%"

    with db_session() as connection:

        students = connection.execute("""
            SELECT
                s.student_id,
                s.usn,
                s.department,
                s.year_of_study,
                u.user_id,
                u.full_name,
                u.email,
                u.created_at

            FROM students s

            JOIN users u
                ON s.user_id = u.user_id

            WHERE
                u.full_name LIKE ?
                OR s.usn LIKE ?
                OR u.email LIKE ?
                OR s.department LIKE ?

            ORDER BY u.full_name
        """, (
            search_text,
            search_text,
            search_text,
            search_text
        )).fetchall()

        return students


# 9. GET SINGLE STUDENT

def get_student_by_id(student_id):

    with db_session() as connection:

        student = connection.execute("""
            SELECT
                s.student_id,
                s.usn,
                s.department,
                s.year_of_study,
                u.user_id,
                u.full_name,
                u.email,
                u.created_at

            FROM students s

            JOIN users u
                ON s.user_id = u.user_id

            WHERE s.student_id = ?
        """, (student_id,)).fetchone()

        return student


# 10. EVENT MANAGEMENT

def create_event(
    event_name,
    description,
    event_date,
    venue,
    category_id,
    max_participants,
    status,
    created_by
):

    with db_session() as connection:

        cursor = connection.execute("""
            INSERT INTO events
            (
                event_name,
                description,
                event_date,
                venue,
                category_id,
                max_participants,
                status,
                created_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event_name,
            description,
            event_date,
            venue,
            category_id,
            max_participants,
            status,
            created_by
        ))

        return cursor.lastrowid


def get_all_events():

    with db_session() as connection:

        events = connection.execute("""
            SELECT
                e.*,
                c.category_name

            FROM events e

            LEFT JOIN categories c
                ON e.category_id = c.category_id

            ORDER BY e.event_date
        """).fetchall()

        return events


def get_event_by_id(event_id):

    with db_session() as connection:

        event = connection.execute("""
            SELECT *
            FROM events
            WHERE event_id = ?
        """, (event_id,)).fetchone()

        return event


def update_event_status(event_id, status):

    with db_session() as connection:

        connection.execute("""
            UPDATE events
            SET status = ?
            WHERE event_id = ?
        """, (status, event_id))


def delete_event(event_id):

    with db_session() as connection:

        connection.execute("""
            DELETE FROM events
            WHERE event_id = ?
        """, (event_id,))


# 11. EVENT REGISTRATION

def register_for_event(student_id, event_id):

    with db_session() as connection:

        cursor = connection.execute("""
            INSERT INTO registrations
            (student_id, event_id)
            VALUES (?, ?)
        """, (
            student_id,
            event_id
        ))

        return cursor.lastrowid


def get_all_registrations():

    with db_session() as connection:

        registrations = connection.execute("""
            SELECT
                r.registration_id,
                r.registration_date,
                r.status,
                s.usn,
                u.full_name,
                e.event_name

            FROM registrations r

            JOIN students s
                ON r.student_id = s.student_id

            JOIN users u
                ON s.user_id = u.user_id

            JOIN events e
                ON r.event_id = e.event_id

            ORDER BY r.registration_date DESC
        """).fetchall()

        return registrations


# 12. CANCEL REGISTRATION


def cancel_registration(registration_id, student_id):

    with db_session() as connection:

        connection.execute("""
            UPDATE registrations

            SET status = 'Cancelled'

            WHERE registration_id = ?
            AND student_id = ?
            AND status = 'Registered'
        """, (
            registration_id,
            student_id
        ))


# 13. ATTENDANCE MANAGEMENT

def mark_attendance(registration_id, attendance_status):

    if attendance_status not in ("Present", "Absent"):
        raise ValueError("Invalid attendance status.")

    with db_session() as connection:

        connection.execute("""
            INSERT INTO attendance
            (
                registration_id,
                attendance_status
            )
            VALUES (?, ?)

            ON CONFLICT(registration_id)
            DO UPDATE SET
                attendance_status = excluded.attendance_status,
                marked_at = CURRENT_TIMESTAMP
        """, (
            registration_id,
            attendance_status
        ))



# 14. DASHBOARD STATISTICS


def get_dashboard_statistics():

    with db_session() as connection:

        total_students = connection.execute("""
            SELECT COUNT(*)
            FROM students
        """).fetchone()[0]

        total_events = connection.execute("""
            SELECT COUNT(*)
            FROM events
        """).fetchone()[0]

        total_registrations = connection.execute("""
            SELECT COUNT(*)
            FROM registrations
            WHERE status = 'Registered'
        """).fetchone()[0]

        total_categories = connection.execute("""
            SELECT COUNT(*)
            FROM categories
        """).fetchone()[0]

        return {
            "total_students": total_students,
            "total_events": total_events,
            "total_registrations": total_registrations,
            "total_categories": total_categories
        }



# 15. GET STUDENT REGISTRATION HISTORY


def get_student_registrations(student_id):

    with db_session() as connection:

        registrations = connection.execute("""
            SELECT
                r.registration_id,
                r.registration_date,
                r.status,
                e.event_name,
                e.event_date,
                e.venue

            FROM registrations r

            JOIN events e
                ON r.event_id = e.event_id

            WHERE r.student_id = ?

            ORDER BY r.registration_date DESC
        """, (student_id,)).fetchall()

        return registrations



# 16. GET EVENT REGISTRATION COUNT


def get_event_registration_count(event_id):

    with db_session() as connection:

        count = connection.execute("""
            SELECT COUNT(*)
            FROM registrations

            WHERE event_id = ?
            AND status = 'Registered'
        """, (event_id,)).fetchone()[0]

        return count



# 17. UPDATE STUDENT PROFILE


def update_student_profile(
    user_id,
    full_name,
    email,
    department,
    year_of_study
):

    with db_session() as connection:

        connection.execute("""
            UPDATE users
            SET full_name = ?, email = ?
            WHERE user_id = ? AND role = 'student'
        """, (full_name, email, user_id))

        connection.execute("""
            UPDATE students
            SET department = ?, year_of_study = ?
            WHERE user_id = ?
        """, (department, year_of_study, user_id))



# 18. CHANGE STUDENT PASSWORD


def change_student_password(
    user_id,
    current_password,
    new_password
):

    with db_session() as connection:

        user = connection.execute("""
            SELECT password_hash
            FROM users
            WHERE user_id = ? AND role = 'student'
        """, (user_id,)).fetchone()

        if user is None:
            return False

        if not check_password_hash(
            user["password_hash"],
            current_password
        ):
            return False

        new_password_hash = generate_password_hash(new_password)

        connection.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE user_id = ?
        """, (new_password_hash, user_id))

        return True


# 19. TEST DATABASE
if __name__ == "__main__":

    init_db()

    print("\nCampusConnect Database")
    print("----------------------")

    students = get_all_students()

    print("Total students:", len(students))     

    events = get_all_events()

    print("Total events:", len(events))

    print("\nDatabase is working!")

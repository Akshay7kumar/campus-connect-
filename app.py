
import sqlite3
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

import database


# 1. APPLICATION CONFIGURATION

app = Flask(__name__)

app.secret_key = "campusconnect_secret_key_change_this"

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

database.init_db()


# 2. LOGIN PROTECTION

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.", "error")
            return redirect(url_for("login"))

        if session.get("role") != "admin":
            flash("Admin access required.", "error")
            return redirect(url_for("dashboard"))

        return function(*args, **kwargs)

    return wrapper


def student_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:
            flash("Please login first.", "error")
            return redirect(url_for("login"))

        if session.get("role") != "student":
            flash("Student access required.", "error")
            return redirect(url_for("admin_dashboard"))

        return function(*args, **kwargs)

    return wrapper


# 3. GET EVENTS

def get_events(search_text="", category_id="", include_all=False):

    with database.db_session() as connection:

        query = """
            SELECT
                e.*,
                c.category_name,

                COUNT(
                    CASE
                        WHEN r.status = 'Registered'
                        THEN r.registration_id
                    END
                ) AS registered_count,

                CASE
                    WHEN date(e.event_date) < date('now') THEN 1
                    ELSE 0
                END AS is_past

            FROM events e

            LEFT JOIN categories c
                ON e.category_id = c.category_id

            LEFT JOIN registrations r
                ON e.event_id = r.event_id

            WHERE 1 = 1
        """

        parameters = []

        if not include_all:
            query += " AND e.status = 'Published'"

        if search_text:
            query += " AND e.event_name LIKE ?"
            parameters.append(f"%{search_text}%")

        if category_id:
            query += " AND e.category_id = ?"
            parameters.append(category_id)

        query += """
            GROUP BY e.event_id
            ORDER BY date(e.event_date) ASC
        """

        events = connection.execute(
            query,
            parameters
        ).fetchall()

        return events



# 4. HOME PAGE

@app.route("/")
def home():

    home_events = get_events()

    return render_template(
        "index.html",
        events=home_events
    )


# 5. EVENTS PAGE

@app.route("/events")
def events():

    search_text = request.args.get(
        "search", ""
    ).strip()

    category_id = request.args.get(
        "category_id", ""
    ).strip()

    all_events = get_events(
        search_text,
        category_id
    )

    with database.db_session() as connection:

        categories = connection.execute("""
            SELECT category_id, category_name
            FROM categories
            ORDER BY category_name
        """).fetchall()

    return render_template(
        "events.html",
        events=all_events,
        categories=categories,
        search=search_text,
        selected_category=category_id
    )


# 6. LOGIN SELECTION

@app.route("/login")
def login():

    return render_template("login.html")


# 7. STUDENT LOGIN

@app.route("/login/student", methods=["GET", "POST"])
def student_login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get("password", "")

        user = database.verify_user(email, password)

        if user and user["role"] == "student":

            session.clear()

            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            session["role"] = "student"

            flash(
                "Student login successful!",
                "success"
            )

            return redirect(url_for("dashboard"))

        flash(
            "Invalid student email or password.",
            "error"
        )

    return render_template("student_login.html")


# 8. ADMIN LOGIN

@app.route("/login/admin", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get("password", "")

        user = database.verify_user(email, password)

        if user and user["role"] == "admin":

            session.clear()

            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            session["role"] = "admin"

            flash(
                "Admin login successful!",
                "success"
            )

            return redirect(url_for("admin_dashboard"))

        flash(
            "Invalid admin email or password.",
            "error"
        )

    return render_template("admin_login.html")


# 9. STUDENT REGISTRATION

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get("password", "")

        usn = request.form.get(
            "usn", ""
        ).strip()

        department = request.form.get(
            "department", ""
        ).strip()

        year_of_study = request.form.get(
            "year_of_study", ""
        ).strip()

        if not all([
            full_name,
            email,
            password,
            usn,
            department,
            year_of_study
        ]):

            flash(
                "Please fill in all fields.",
                "error"
            )

            return render_template("register.html")

        try:

            user_id = database.create_user(
                full_name,
                email,
                password,
                role="student"
            )

            database.create_student(
                user_id,
                usn,
                department,
                year_of_study
            )

            flash(
                "Registration successful! Please login.",
                "success"
            )

            return redirect(
                url_for("student_login")
            )

        except sqlite3.IntegrityError:

            flash(
                "Email or USN already exists.",
                "error"
            )

        except Exception as error:

            flash(
                f"Registration failed: {error}",
                "error"
            )

    return render_template("register.html")


# 10. STUDENT EVENT REGISTRATION

@app.route(
    "/register-event/<int:event_id>",
    methods=["POST"]
)
@student_required
def register_event(event_id):

    try:

        with database.db_session() as connection:

            event = connection.execute("""
                SELECT
                    e.event_id,
                    e.event_name,
                    e.event_date,
                    e.status,
                    e.max_participants,

                    COUNT(
                        CASE
                            WHEN r.status = 'Registered'
                            THEN r.registration_id
                        END
                    ) AS registered_count

                FROM events e

                LEFT JOIN registrations r
                    ON e.event_id = r.event_id

                WHERE e.event_id = ?

                GROUP BY e.event_id
            """, (event_id,)).fetchone()

            if not event:
                flash("Event not found.", "error")
                return redirect(url_for("events"))

            if event["status"] != "Published":
                flash(
                    "This event is not open for registration.",
                    "error"
                )
                return redirect(url_for("events"))

            is_past = connection.execute("""
                SELECT date(?) < date('now')
            """, (event["event_date"],)).fetchone()[0]

            if is_past:
                flash(
                    "Registration is closed because this event has already started or ended.",
                    "error"
                )
                return redirect(url_for("events"))

            if event["max_participants"] is not None:

                if event["registered_count"] >= event["max_participants"]:
                    flash(
                        "Sorry, this event is full. No seats are available.",
                        "error"
                    )
                    return redirect(url_for("events"))

            student = connection.execute("""
                SELECT student_id
                FROM students
                WHERE user_id = ?
            """, (session["user_id"],)).fetchone()

            if not student:
                flash("Student profile not found.", "error")
                return redirect(url_for("events"))

        database.register_for_event(
            student["student_id"],
            event_id
        )

        flash(
            "Successfully registered for the event!",
            "success"
        )

    except sqlite3.IntegrityError as error:

        if "UNIQUE" in str(error):
            flash(
                "You are already registered for this event or have previously registered and cancelled.",
                "error"
            )
        else:
            flash(
                "Unable to complete registration. Please try again.",
                "error"
            )

    except Exception as error:

        flash(
            f"Registration failed: {error}",
            "error"
        )

    return redirect(url_for("events"))


# 11. UPDATE STUDENT PROFILE

@app.route(
    "/account/update-profile",
    methods=["POST"]
)
@student_required
def update_profile():

    full_name = request.form.get(
        "full_name", ""
    ).strip()

    email = request.form.get(
        "email", ""
    ).strip()

    department = request.form.get(
        "department", ""
    ).strip()

    year_of_study = request.form.get(
        "year_of_study", ""
    ).strip()

    if not all([
        full_name,
        email,
        department,
        year_of_study
    ]):

        flash(
            "Please fill in all profile fields.",
            "error"
        )

        return redirect(
            url_for("dashboard") + "#edit-profile"
        )

    try:

        database.update_student_profile(
            session["user_id"],
            full_name,
            email,
            department,
            year_of_study
        )

        session["full_name"] = full_name

        flash(
            "Your profile has been updated successfully.",
            "success"
        )

    except sqlite3.IntegrityError:

        flash(
            "That email address is already used by another account.",
            "error"
        )

    except Exception as error:

        flash(
            f"Unable to update profile: {error}",
            "error"
        )

    return redirect(
        url_for("dashboard") + "#edit-profile"
    )


# 12. CHANGE STUDENT PASSWORD

@app.route(
    "/account/change-password",
    methods=["POST"]
)
@student_required
def change_password():

    current_password = request.form.get(
        "current_password", ""
    )

    new_password = request.form.get(
        "new_password", ""
    )

    confirm_password = request.form.get(
        "confirm_password", ""
    )

    if not current_password or not new_password or not confirm_password:

        flash(
            "Please complete all password fields.",
            "error"
        )

        return redirect(
            url_for("dashboard") + "#change-password"
        )

    if len(new_password) < 8:

        flash(
            "Your new password must contain at least 8 characters.",
            "error"
        )

        return redirect(
            url_for("dashboard") + "#change-password"
        )

    if new_password != confirm_password:

        flash(
            "The new passwords do not match.",
            "error"
        )

        return redirect(
            url_for("dashboard") + "#change-password"
        )

    changed = database.change_student_password(
        session["user_id"],
        current_password,
        new_password
    )

    if changed:

        flash(
            "Your password has been changed successfully.",
            "success"
        )

    else:

        flash(
            "Your current password is incorrect.",
            "error"
        )

    return redirect(
        url_for("dashboard") + "#change-password"
    )


# 13. STUDENT DASHBOARD

@app.route("/dashboard")
@student_required
def dashboard():

    with database.db_session() as connection:

        student = connection.execute("""
            SELECT
                s.student_id,
                s.usn,
                s.department,
                s.year_of_study,
                u.full_name,
                u.email

            FROM students s

            JOIN users u
                ON s.user_id = u.user_id

            WHERE s.user_id = ?
        """, (session["user_id"],)).fetchone()

        if not student:

            flash(
                "Student profile not found.",
                "error"
            )

            return redirect(url_for("logout"))

        registrations = connection.execute("""
            SELECT
                r.registration_id,
                r.registration_date,
                r.status,
                e.event_name,
                e.description,
                e.event_date,
                e.venue

            FROM registrations r

            JOIN events e
                ON r.event_id = e.event_id

            WHERE r.student_id = ?

            ORDER BY r.registration_date DESC
        """, (student["student_id"],)).fetchall()

    return render_template(
        "dashboard.html",
        student=student,
        registrations=registrations
    )


# 14. CANCEL EVENT REGISTRATION

@app.route(
    "/cancel-registration/<int:registration_id>",
    methods=["POST"]
)
@student_required
def cancel_registration(registration_id):

    with database.db_session() as connection:

        student = connection.execute("""
            SELECT student_id
            FROM students
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        if student:

            connection.execute("""
                UPDATE registrations

                SET status = 'Cancelled'

                WHERE registration_id = ?
                AND student_id = ?
                AND status = 'Registered'
            """, (
                registration_id,
                student["student_id"]
            ))

    flash(
        "Registration cancelled successfully.",
        "success"
    )

    return redirect(url_for("dashboard"))


# 15. ADMIN DASHBOARD

@app.route("/admin")
@admin_required
def admin_dashboard():

    with database.db_session() as connection:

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

        upcoming_events = connection.execute("""
            SELECT
                e.event_id,
                e.event_name,
                e.event_date,
                e.venue,
                e.max_participants,

                COUNT(
                    CASE
                        WHEN r.status = 'Registered'
                        THEN r.registration_id
                    END
                ) AS registered_count

            FROM events e

            LEFT JOIN registrations r
                ON e.event_id = r.event_id

            WHERE date(e.event_date) >= date('now')
              AND e.status = 'Published'

            GROUP BY e.event_id

            ORDER BY date(e.event_date) ASC

            LIMIT 5
        """).fetchall()

        recent_registrations = connection.execute("""
            SELECT
                r.registration_id,
                r.registration_date,
                r.status,
                s.usn,
                u.full_name,
                e.event_name

            FROM registrations r

            INNER JOIN students s
                ON r.student_id = s.student_id

            INNER JOIN users u
                ON s.user_id = u.user_id

            INNER JOIN events e
                ON r.event_id = e.event_id

            ORDER BY r.registration_id DESC

            LIMIT 8
        """).fetchall()

    stats = {
        "total_students": total_students,
        "total_events": total_events,
        "total_registrations": total_registrations,
        "total_categories": total_categories
    }

    return render_template(
        "admin_dashboard.html",
        stats=stats,
        events=get_events(include_all=True),
        upcoming_events=upcoming_events,
        recent_registrations=recent_registrations
    )


# 16. ADMIN STUDENT MANAGEMENT

@app.route("/admin/students")
@admin_required
def admin_students():

    search = request.args.get(
        "search", ""
    ).strip()

    with database.db_session() as connection:

        query = """
            SELECT
                s.student_id,
                s.usn,
                s.department,
                s.year_of_study,
                u.full_name,
                u.email

            FROM students s

            INNER JOIN users u
                ON s.user_id = u.user_id

            WHERE u.role = 'student'
        """

        parameters = []

        if search:

            query += """
                AND (
                    u.full_name LIKE ?
                    OR s.usn LIKE ?
                    OR u.email LIKE ?
                    OR s.department LIKE ?
                )
            """

            search_value = f"%{search}%"

            parameters = [
                search_value,
                search_value,
                search_value,
                search_value
            ]

        query += " ORDER BY s.student_id DESC"

        student_rows = connection.execute(
            query,
            parameters
        ).fetchall()

        registration_rows = connection.execute("""
            SELECT
                r.registration_id,
                r.student_id,
                r.registration_date,
                r.status,
                e.event_name,
                e.event_date,
                e.venue

            FROM registrations r

            INNER JOIN events e
                ON r.event_id = e.event_id

            ORDER BY r.registration_date DESC
        """).fetchall()

    students = []

    for student_row in student_rows:

        student = dict(student_row)

        student["events"] = []

        for registration in registration_rows:

            if registration["student_id"] == student["student_id"]:

                student["events"].append(
                    dict(registration)
                )

        students.append(student)

    return render_template(
        "student_management.html",
        students=students,
        search=search
    )


# 17. ADMIN ADD EVENT

@app.route(
    "/admin/events/add",
    methods=["GET", "POST"]
)
@admin_required
def add_event():

    with database.db_session() as connection:

        categories = connection.execute("""
            SELECT *
            FROM categories
            ORDER BY category_name
        """).fetchall()

    if request.method == "POST":

        try:

            with database.db_session() as connection:

                connection.execute("""
                    INSERT INTO events (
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
                    request.form.get(
                        "event_name", ""
                    ).strip(),

                    request.form.get(
                        "description", ""
                    ).strip(),

                    request.form.get("event_date"),

                    request.form.get(
                        "venue", ""
                    ).strip(),

                    request.form.get("category_id"),

                    request.form.get("max_participants"),

                    request.form.get("status", "Draft"),

                    session["user_id"]
                ))

            flash(
                "Event added successfully!",
                "success"
            )

            return redirect(
                url_for("admin_dashboard")
            )

        except Exception as error:

            flash(
                f"Unable to add event: {error}",
                "error"
            )

    return render_template(
        "admin_event_form.html",
        categories=categories,
        event=None
    )


# 18. ADMIN EDIT EVENT

@app.route(
    "/admin/events/edit/<int:event_id>",
    methods=["GET", "POST"]
)
@admin_required
def edit_event(event_id):

    with database.db_session() as connection:

        event = connection.execute("""
            SELECT *
            FROM events
            WHERE event_id = ?
        """, (event_id,)).fetchone()

        categories = connection.execute("""
            SELECT *
            FROM categories
            ORDER BY category_name
        """).fetchall()

    if not event:

        flash(
            "Event not found.",
            "error"
        )

        return redirect(
            url_for("admin_dashboard")
        )

    if request.method == "POST":

        try:

            with database.db_session() as connection:

                connection.execute("""
                    UPDATE events

                    SET
                        event_name = ?,
                        description = ?,
                        event_date = ?,
                        venue = ?,
                        category_id = ?,
                        max_participants = ?,
                        status = ?

                    WHERE event_id = ?
                """, (
                    request.form.get(
                        "event_name", ""
                    ).strip(),

                    request.form.get(
                        "description", ""
                    ).strip(),

                    request.form.get("event_date"),

                    request.form.get(
                        "venue", ""
                    ).strip(),

                    request.form.get("category_id"),

                    request.form.get("max_participants"),

                    request.form.get("status"),

                    event_id
                ))

            flash(
                "Event updated successfully!",
                "success"
            )

            return redirect(
                url_for("admin_dashboard")
            )

        except Exception as error:

            flash(
                f"Unable to update event: {error}",
                "error"
            )

    return render_template(
        "admin_event_form.html",
        categories=categories,
        event=event
    )


# 19. ADMIN DELETE EVENT

@app.route(
    "/admin/events/delete/<int:event_id>",
    methods=["POST"]
)
@admin_required
def delete_event(event_id):

    try:

        with database.db_session() as connection:

            connection.execute("""
                DELETE FROM events
                WHERE event_id = ?
            """, (event_id,))

        flash(
            "Event deleted successfully.",
            "success"
        )

    except sqlite3.IntegrityError:

        flash(
            "This event has registrations and cannot be deleted.",
            "error"
        )

    except Exception as error:

        flash(
            f"Unable to delete event: {error}",
            "error"
        )

    return redirect(
        url_for("admin_dashboard")
    )


# 20. LOGOUT

@app.route("/logout")
def logout():

    session.clear()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(
        url_for("home")
    )


# 21. RUN APPLICATION

if __name__ == "__main__":

    app.run(
        debug=True,
        threaded=True
    )

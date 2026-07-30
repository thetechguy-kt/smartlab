# ==========================================================
# SmartLab Admin Panel
# Main Application
# ==========================================================

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    send_file
)

from functools import wraps

from datetime import timedelta

from openpyxl import (
    Workbook,
    load_workbook
)

import os

from db import get_connection

from config import (
    SECRET_KEY,
    FLASK_PORT,
    SESSION_TIMEOUT
)


# ==========================================================
# App Configuration
# ==========================================================

app = Flask(__name__)

app.secret_key = SECRET_KEY

app.permanent_session_lifetime = timedelta(
    minutes=SESSION_TIMEOUT
)


# ==========================================================
# Required Folders
# ==========================================================

os.makedirs(
    "temp",
    exist_ok=True
)

os.makedirs(
    "logs",
    exist_ok=True
)


# ==========================================================
# Activity Logger
# ==========================================================

def log_activity(activity):

    try:

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO activity_logs(activity)
            VALUES(%s)
            """,
            (activity,)
        )

        conn.commit()

        cursor.close()

        conn.close()

    except Exception as e:

        print(
            "Activity Logger:",
            e
        )


# ==========================================================
# Login Required Decorator
# ==========================================================

def admin_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "admin" not in session:

            return redirect(
                url_for("login")
            )

        return function(
            *args,
            **kwargs
        )

    return wrapper


# ==========================================================
# Dashboard Counter Helper
# ==========================================================

def get_dashboard_counts():

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)


    cursor.execute(
        """
        SELECT COUNT(*) total
        FROM teachers
        """
    )

    total_teachers = cursor.fetchone()["total"]


    cursor.execute(
        """
        SELECT COUNT(*) total
        FROM teachers
        WHERE status='Active'
        """
    )

    active_teachers = cursor.fetchone()["total"]


    cursor.execute(
        """
        SELECT COUNT(*) total
        FROM teachers
        WHERE status='Disabled'
        """
    )

    disabled_teachers = cursor.fetchone()["total"]


    cursor.execute(
        """
        SELECT COUNT(*) total
        FROM teachers
        WHERE is_logged_in=1
        """
    )

    online_teachers = cursor.fetchone()["total"]


    cursor.close()

    conn.close()


    return {

        "total": total_teachers,

        "active": active_teachers,

        "disabled": disabled_teachers,

        "online": online_teachers

    }


# ==========================================================
# Recent Activity Helper
# ==========================================================

def get_recent_activity():

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT
            activity,
            activity_time
        FROM activity_logs
        ORDER BY activity_time DESC
        LIMIT 10
        """
    )

    data = cursor.fetchall()

    cursor.close()

    conn.close()

    return data

# ==========================================================
# Login
# ==========================================================

@app.route("/", methods=["GET", "POST"])
def login():

    if "admin" in session:

        return redirect(
            url_for("dashboard")
        )


    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )


        try:

            # ==========================================
            # Cleanup Stale Teacher Sessions
            # ==========================================

            conn = get_connection()

            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE teachers
                SET
                    is_logged_in=0,
                    session_token=NULL
                WHERE
                    is_logged_in=1
                    AND
                    last_login IS NOT NULL
                    AND
                    last_login < NOW() - INTERVAL 35 MINUTE
                """
            )

            conn.commit()

            cursor.close()

            conn.close()


            # ==========================================
            # Validate Admin Login
            # ==========================================

            conn = get_connection()

            cursor = conn.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT *
                FROM admin
                WHERE username=%s
                AND password=%s
                """,
                (
                    username,
                    password
                )
            )

            admin = cursor.fetchone()

            cursor.close()

            conn.close()


            if admin:

                session.permanent = True

                session["admin"] = admin["username"]

                log_activity(
                    f"Admin '{admin['username']}' logged in"
                )

                flash(
                    "Login Successful",
                    "success"
                )

                return redirect(
                    url_for("dashboard")
                )


            flash(
                "Invalid Username or Password",
                "danger"
            )


        except Exception as e:

            print(e)

            flash(
                "Database connection error",
                "danger"
            )


    return render_template(
        "login.html"
    )
    
# ==========================================================
# Dashboard
# ==========================================================

@app.route("/dashboard")
@admin_required
def dashboard():

    counts = get_dashboard_counts()

    activities = get_recent_activity()

    return render_template(

        "dashboard.html",

        admin=session["admin"],

        total_teachers=counts["total"],

        active_teachers=counts["active"],

        disabled_teachers=counts["disabled"],

        online_teachers=counts["online"],

        activities=activities

    )


# ==========================================================
# Teacher Entry Page
# ==========================================================

@app.route("/teacher_entry")
@admin_required
def teacher_entry():

    return render_template(

        "teacher_entry.html",

        admin=session["admin"]

    )


# ==========================================================
# Teacher List
# ==========================================================

@app.route("/teacher_list")
@admin_required
def teacher_list():

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM teachers
        WHERE status='Active'
        ORDER BY full_name
        """
    )

    teachers = cursor.fetchall()

    cursor.close()

    conn.close()

    return render_template(

        "teacher_list.html",

        admin=session["admin"],

        teachers=teachers

    )


# ==========================================================
# Active Teachers
# ==========================================================

@app.route("/active_teachers")
@admin_required
def active_teachers():

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM teachers
        WHERE is_logged_in=1
        ORDER BY full_name
        """
    )

    teachers = cursor.fetchall()

    cursor.close()

    conn.close()

    return render_template(

        "active_teachers.html",

        admin=session["admin"],

        teachers=teachers

    )


# ==========================================================
# Disabled Teachers
# ==========================================================

@app.route("/disabled_teachers")
@admin_required
def disabled_teachers():

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM teachers
        WHERE status='Disabled'
        ORDER BY full_name
        """
    )

    teachers = cursor.fetchall()

    cursor.close()

    conn.close()

    return render_template(

        "disabled_teachers.html",

        admin=session["admin"],

        teachers=teachers

    )


# ==========================================================
# Teacher Deletion Page
# ==========================================================

@app.route("/teacher_deletion")
@admin_required
def teacher_deletion():

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM teachers
        ORDER BY full_name
        """
    )

    teachers = cursor.fetchall()

    cursor.close()

    conn.close()

    return render_template(

        "teacher_deletion.html",

        admin=session["admin"],

        teachers=teachers

    )

# ==========================================================
# Download Teacher Sample Excel
# ==========================================================

@app.route("/download_teacher_sample")
@admin_required
def download_teacher_sample():

    path = os.path.join(
        app.root_path,
        "temp",
        "teacher_sample.xlsx"
    )

    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Teachers"

    sheet.append([
        "username",
        "password",
        "full_name"
    ])

    sheet.append([
        "teacher01",
        "Teacher@123",
        "John Smith"
    ])

    sheet.append([
        "teacher02",
        "Teacher@123",
        "Jane Doe"
    ])

    workbook.save(path)

    log_activity(
        "Downloaded teacher sample Excel"
    )

    return send_file(
        path,
        as_attachment=True,
        download_name="teacher_sample.xlsx"
    )

# ==========================================================
# Add Teacher
# ==========================================================

@app.route("/add_teacher", methods=["POST"])
@admin_required
def add_teacher():

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    full_name = request.form.get("full_name", "").strip()

    if username == "" or password == "" or full_name == "":

        flash("All fields are required.")

        return redirect(
            url_for("teacher_entry")
        )

    try:

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id
            FROM teachers
            WHERE username=%s
            """,
            (username,)
        )

        if cursor.fetchone():

            cursor.close()
            conn.close()

            flash("Username already exists.")

            return redirect(
                url_for("teacher_entry")
            )

        cursor.execute(
            """
            INSERT INTO teachers
            (
                username,
                password,
                full_name,
                status,
                is_logged_in,
                session_token,
                last_login
            )
            VALUES
            (
                %s,
                %s,
                %s,
                'Active',
                0,
                NULL,
                NULL
            )
            """,
            (
                username,
                password,
                full_name
            )
        )

        conn.commit()

        cursor.close()
        conn.close()

        log_activity(
            f"Teacher '{username}' added"
        )

        flash("Teacher added successfully.")

    except Exception as e:

        print(e)

        flash("Unable to add teacher.")

    return redirect(
        url_for("teacher_entry")
    )

# ==========================================================
# Bulk Add Teachers
# ==========================================================

@app.route("/bulk_add_teacher", methods=["POST"])
@admin_required
def bulk_add_teacher():

    if "excel_file" not in request.files:

        flash("Please select an Excel file.")

        return redirect(
            url_for("teacher_entry")
        )

    file = request.files["excel_file"]

    if file.filename == "":

        flash("Please select an Excel file.")

        return redirect(
            url_for("teacher_entry")
        )

    path = os.path.join(
        app.root_path,
        "temp",
        file.filename
    )

    file.save(path)

    try:

        workbook = load_workbook(path)

        sheet = workbook.active

        conn = get_connection()

        cursor = conn.cursor()

        added = 0

        skipped = 0

        for row in sheet.iter_rows(
            min_row=2,
            values_only=True
        ):

            if not row:
                continue

            username = str(row[0]).strip() if row[0] else ""
            password = str(row[1]).strip() if row[1] else ""
            full_name = str(row[2]).strip() if row[2] else ""

            if username == "" or password == "" or full_name == "":

                skipped += 1
                continue

            cursor.execute(
                """
                SELECT id
                FROM teachers
                WHERE username=%s
                """,
                (username,)
            )

            if cursor.fetchone():

                skipped += 1
                continue

            cursor.execute(
                """
                INSERT INTO teachers
                (
                    username,
                    password,
                    full_name,
                    status,
                    is_logged_in,
                    session_token,
                    last_login
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    'Active',
                    0,
                    NULL,
                    NULL
                )
                """,
                (
                    username,
                    password,
                    full_name
                )
            )

            added += 1

        conn.commit()

        cursor.close()

        conn.close()

        log_activity(
            f"Bulk imported {added} teacher(s)"
        )

        flash(
            f"{added} teacher(s) added. {skipped} skipped."
        )

    except Exception as e:

        print(e)

        flash("Invalid Excel file.")

    return redirect(
        url_for("teacher_entry")
    )

# ==========================================================
# Disable Teacher
# ==========================================================

@app.route("/disable_teacher/<int:id>")
@admin_required
def disable_teacher(id):

    try:

        conn = get_connection()

        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT username
            FROM teachers
            WHERE id=%s
            """,
            (id,)
        )

        teacher = cursor.fetchone()

        if teacher is None:

            cursor.close()
            conn.close()

            flash("Teacher not found.")

            return redirect(
                url_for("teacher_list")
            )

        cursor.execute(
            """
            UPDATE teachers
            SET
                status='Disabled',
                is_logged_in=0,
                session_token=NULL
            WHERE id=%s
            """,
            (id,)
        )

        conn.commit()

        log_activity(
            f"Teacher '{teacher['username']}' disabled"
        )

        cursor.close()

        conn.close()

        flash("Teacher disabled successfully.")

    except Exception as e:

        print(e)

        flash("Unable to disable teacher.")

    return redirect(
        url_for("teacher_list")
    )

# ==========================================================
# Enable Teacher
# ==========================================================

@app.route("/enable_teacher/<int:id>")
@admin_required
def enable_teacher(id):

    try:

        conn = get_connection()

        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT username
            FROM teachers
            WHERE id=%s
            """,
            (id,)
        )

        teacher = cursor.fetchone()

        if teacher is None:

            cursor.close()
            conn.close()

            flash("Teacher not found.")

            return redirect(
                url_for("disabled_teachers")
            )

        cursor.execute(
            """
            UPDATE teachers
            SET
                status='Active'
            WHERE id=%s
            """,
            (id,)
        )

        conn.commit()

        log_activity(
            f"Teacher '{teacher['username']}' enabled"
        )

        cursor.close()

        conn.close()

        flash("Teacher enabled successfully.")

    except Exception as e:

        print(e)

        flash("Unable to enable teacher.")

    return redirect(
        url_for("disabled_teachers")
    )

# ==========================================================
# Delete Teacher
# ==========================================================

@app.route("/delete_teacher/<int:id>")
@admin_required
def delete_teacher(id):

    try:

        conn = get_connection()

        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT username
            FROM teachers
            WHERE id=%s
            """,
            (id,)
        )

        teacher = cursor.fetchone()

        if teacher is None:

            cursor.close()
            conn.close()

            flash("Teacher not found.")

            return redirect(
                url_for("teacher_deletion")
            )

        cursor.execute(
            """
            DELETE
            FROM teachers
            WHERE id=%s
            """,
            (id,)
        )

        conn.commit()

        log_activity(
            f"Teacher '{teacher['username']}' deleted"
        )

        cursor.close()

        conn.close()

        flash("Teacher deleted successfully.")

    except Exception as e:

        print(e)

        flash("Unable to delete teacher.")

    return redirect(
        url_for("teacher_deletion")
    )



# ==========================================================
# Logout
# ==========================================================

@app.route("/logout")
def logout():

    if "admin" in session:

        log_activity(
            f"Admin '{session['admin']}' logged out"
        )

    session.clear()

    return redirect(
        url_for("login")
    )


# ==========================================================
# Run Server
# ==========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=FLASK_PORT,
        debug=True
    )
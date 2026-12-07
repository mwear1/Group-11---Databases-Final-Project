import os
from flask import Flask, request, session, redirect, url_for, render_template, abort, jsonify
from mysql.connector import Error, IntegrityError, DataError
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv
from db import get_connection

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]


@app.errorhandler(Error)
def handle_database_error(error):
    app.logger.error("Database error: %s", error)

    if isinstance(error, IntegrityError):
        return jsonify({"error": "Database constraint violation"}), 409

    if isinstance(error, DataError):
        return jsonify({"error": "Invalid database value"}), 400

    return jsonify({"error": "Database operation failed"}), 500


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    conn = get_connection()

    try:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT user_id, password_hash, role FROM users WHERE username = %s",
                (username,)
            )
            user = cursor.fetchone()
        finally:
            cursor.close()
    finally:
        conn.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return render_template("login.html", error="Invalid username or password"), 401

    session.clear()
    session["user_id"] = user["user_id"]
    session["role"] = user["role"]

    return redirect(url_for(user["role"]))




@app.route("/admin")
def admin():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT course_id, title, dept_name, credits
            FROM course
            ORDER BY course_id
            """
        )
        courses = cursor.fetchall()

        cursor.execute(
            """
            SELECT dept_name, building, budget
            FROM department
            ORDER BY dept_name
            """
        )
        departments = cursor.fetchall()

        cursor.execute(
            """
            SELECT s.course_id, c.title, s.sec_id,
                   s.semester, s.year, s.building,
                   s.room_number, s.time_slot_id
            FROM section AS s
            JOIN course AS c ON s.course_id = c.course_id
            ORDER BY s.year DESC,
                     FIELD(s.semester, 'Fall', 'Summer', 'Spring', 'Winter'),
                     s.course_id, s.sec_id
            """
        )
        sections = cursor.fetchall()

        cursor.execute(
            """
            SELECT building, room_number, capacity
            FROM classroom
            ORDER BY building, room_number
            """
        )
        classrooms = cursor.fetchall()

        cursor.execute(
            """
            SELECT time_slot_id
            FROM time_slot
            ORDER BY time_slot_id
            """
        )
        time_slots = cursor.fetchall()

        cursor.execute(
            """
            SELECT time_slot_id, day, start_hr, start_min, end_hr, end_min
            FROM time_slot_meeting
            ORDER BY time_slot_id, FIELD(day, 'M', 'T', 'W', 'R', 'F')
            """
        )
        time_slot_meetings = cursor.fetchall()

        cursor.execute(
            """
            SELECT ID, name, dept_name, salary
            FROM instructor
            ORDER BY ID
            """
        )
        instructors = cursor.fetchall()

        cursor.execute(
            """
            SELECT ID, name, dept_name, tot_cred
            FROM student
            ORDER BY ID
            """
        )
        students = cursor.fetchall()

        cursor.execute(
            """
            SELECT t.ID, i.name AS instructor_name,
                t.course_id, c.title, t.sec_id, t.semester, t.year
            FROM teaches AS t
            JOIN instructor AS i ON t.ID = i.ID
            JOIN course AS c ON t.course_id = c.course_id
            ORDER BY t.year DESC,
                    FIELD(t.semester, 'Fall', 'Summer', 'Spring', 'Winter'),
                    t.course_id, t.sec_id, i.name
            """
        )
        teaching_assignments = cursor.fetchall()

        cursor.execute(
            """
            SELECT user_id, username
            FROM users
            WHERE user_id = %s AND role = 'admin'
            """,
            (session["user_id"],)
        )
        admin_info = cursor.fetchone()

    finally:
        cursor.close()
        conn.close()

    return render_template(
        "admin.html",
        courses=courses,
        departments=departments,
        sections=sections,
        classrooms=classrooms,
        time_slots=time_slots,
        time_slot_meetings=time_slot_meetings,
        instructors=instructors,
        students=students,
        teaching_assignments=teaching_assignments,
        admin_info=admin_info
    )

@app.route("/admin/profile/update", methods=["POST"])
def admin_update_profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    username = request.form.get("username", "").strip()
    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not username or len(username) > 50:
        return jsonify({"error": "Invalid username"}), 400

    if new_password != confirm_password:
        return jsonify({"error": "New passwords do not match"}), 400

    if new_password and len(new_password) < 8:
        return jsonify({"error": "New password must be at least 8 characters"}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT username, password_hash
            FROM users
            WHERE user_id = %s AND role = 'admin'
            """,
            (session["user_id"],)
        )
        user = cursor.fetchone()

        if not user:
            abort(403)

        if not check_password_hash(user["password_hash"], current_password):
            return jsonify({"error": "Current password is incorrect"}), 400

        if username == user["username"] and not new_password:
            return jsonify({"error": "No changes were made."}), 400

        if new_password:
            cursor.execute(
                """
                UPDATE users
                SET username = %s, password_hash = %s
                WHERE user_id = %s AND role = 'admin'
                """,
                (
                    username,
                    generate_password_hash(new_password),
                    session["user_id"]
                )
            )
        else:
            cursor.execute(
                """
                UPDATE users
                SET username = %s
                WHERE user_id = %s AND role = 'admin'
                """,
                (username, session["user_id"])
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Profile updated successfully"})


@app.route("/admin/reports")
def admin_reports():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # Average student grade by department
        cursor.execute(
            """
            SELECT
                d.dept_name,
                COUNT(DISTINCT CASE
                    WHEN t.grade IS NOT NULL THEN s.ID
                END) AS student_count,
                COUNT(t.grade) AS grade_count,
                ROUND(AVG(
                    CASE t.grade
                        WHEN 'A+' THEN 4.0
                        WHEN 'A'  THEN 4.0
                        WHEN 'A-' THEN 3.7
                        WHEN 'B+' THEN 3.3
                        WHEN 'B'  THEN 3.0
                        WHEN 'B-' THEN 2.7
                        WHEN 'C+' THEN 2.3
                        WHEN 'C'  THEN 2.0
                        WHEN 'C-' THEN 1.7
                        WHEN 'D+' THEN 1.3
                        WHEN 'D'  THEN 1.0
                        WHEN 'D-' THEN 0.7
                        WHEN 'F'  THEN 0.0
                    END
                ), 2) AS average_grade
            FROM department AS d
            LEFT JOIN student AS s
                ON s.dept_name = d.dept_name
            LEFT JOIN takes AS t
                ON t.ID = s.ID
            GROUP BY d.dept_name
            ORDER BY d.dept_name
            """
        )
        department_grades = cursor.fetchall()

        # Average grade of a course across selected semesters
        cursor.execute(
            "SELECT course_id, title FROM course ORDER BY course_id"
        )
        report_courses = cursor.fetchall()

        cursor.execute(
            """
            SELECT DISTINCT year, semester
            FROM section
            ORDER BY year,
                     FIELD(semester, 'Winter', 'Spring', 'Summer', 'Fall')
            """
        )
        report_terms = cursor.fetchall()

        selected_course = request.args.get("avg_course", "")
        start_term = request.args.get("avg_start", "")
        end_term = request.args.get("avg_end", "")

        class_average_rows = []
        overall_average = None
        total_graded = 0
        report_error = None

        term_order = {
            "Winter": 1,
            "Spring": 2,
            "Summer": 3,
            "Fall": 4
        }

        valid_courses = {course["course_id"] for course in report_courses}
        valid_terms = {
            f"{term['year']}|{term['semester']}":
                int(term["year"]) * 4 + term_order[term["semester"]]
            for term in report_terms
        }

        if selected_course or start_term or end_term:
            if (selected_course not in valid_courses
                    or start_term not in valid_terms
                    or end_term not in valid_terms):
                report_error = "Please select a valid course and semester range."

            elif valid_terms[start_term] > valid_terms[end_term]:
                report_error = "The starting semester must come before the ending semester."

            else:
                cursor.execute(
                    """
                    SELECT
                        year,
                        semester,
                        COUNT(*) AS graded_enrollments,
                        ROUND(AVG(grade_points), 2) AS average_grade,
                        SUM(grade_points) AS grade_total
                    FROM (
                        SELECT
                            t.year,
                            t.semester,
                            CASE t.grade
                                WHEN 'A+' THEN 4.0
                                WHEN 'A'  THEN 4.0
                                WHEN 'A-' THEN 3.7
                                WHEN 'B+' THEN 3.3
                                WHEN 'B'  THEN 3.0
                                WHEN 'B-' THEN 2.7
                                WHEN 'C+' THEN 2.3
                                WHEN 'C'  THEN 2.0
                                WHEN 'C-' THEN 1.7
                                WHEN 'D+' THEN 1.3
                                WHEN 'D'  THEN 1.0
                                WHEN 'D-' THEN 0.7
                                WHEN 'F'  THEN 0.0
                            END AS grade_points
                        FROM takes AS t
                        WHERE t.course_id = %s
                          AND (
                              t.year * 4 +
                              FIELD(t.semester, 'Winter', 'Spring', 'Summer', 'Fall')
                          ) BETWEEN %s AND %s
                    ) AS grades
                    WHERE grade_points IS NOT NULL
                    GROUP BY year, semester
                    ORDER BY year,
                             FIELD(semester, 'Winter', 'Spring', 'Summer', 'Fall')
                    """,
                    (
                        selected_course,
                        valid_terms[start_term],
                        valid_terms[end_term]
                    )
                )
                class_average_rows = cursor.fetchall()

                total_graded = sum(
                    row["graded_enrollments"]
                    for row in class_average_rows
                )

                if total_graded:
                    overall_average = round(
                        sum(
                            row["grade_total"]
                            for row in class_average_rows
                        ) / total_graded,
                        2
                    )

        # Best and worst performing classes for a selected semester
        selected_performance_term = request.args.get("performance_term", "")

        performance_error = None
        best_classes = []
        worst_classes = []
        performance_rows = []

        valid_performance_terms = {
            f"{term['year']}|{term['semester']}"
            for term in report_terms
        }

        if selected_performance_term:
            if selected_performance_term not in valid_performance_terms:
                performance_error = "Please select a valid semester."
            else:
                year, semester = selected_performance_term.split("|")

                cursor.execute(
                    """
                    SELECT
                        grades.course_id,
                        c.title,
                        COUNT(*) AS graded_enrollments,
                        AVG(grades.grade_points) AS average_grade
                    FROM (
                        SELECT
                            t.course_id,
                            CASE t.grade
                                WHEN 'A+' THEN 4.0
                                WHEN 'A'  THEN 4.0
                                WHEN 'A-' THEN 3.7
                                WHEN 'B+' THEN 3.3
                                WHEN 'B'  THEN 3.0
                                WHEN 'B-' THEN 2.7
                                WHEN 'C+' THEN 2.3
                                WHEN 'C'  THEN 2.0
                                WHEN 'C-' THEN 1.7
                                WHEN 'D+' THEN 1.3
                                WHEN 'D'  THEN 1.0
                                WHEN 'D-' THEN 0.7
                                WHEN 'F'  THEN 0.0
                            END AS grade_points
                        FROM takes AS t
                        WHERE t.year = %s AND t.semester = %s
                    ) AS grades
                    JOIN course AS c
                        ON grades.course_id = c.course_id
                    WHERE grades.grade_points IS NOT NULL
                    GROUP BY grades.course_id, c.title
                    ORDER BY average_grade DESC, grades.course_id
                    """,
                    (year, semester)
                )

                performance_rows = cursor.fetchall()

                if performance_rows:
                    highest_average = performance_rows[0]["average_grade"]
                    lowest_average = performance_rows[-1]["average_grade"]

                    best_classes = [
                        course for course in performance_rows
                        if course["average_grade"] == highest_average
                    ]

                    worst_classes = [
                        course for course in performance_rows
                        if course["average_grade"] == lowest_average
                    ]


        # Total students by department (past and current)
        cursor.execute(
            """
            SELECT
                d.dept_name,
                COUNT(s.ID) AS total_students
            FROM department AS d
            LEFT JOIN student AS s
                ON s.dept_name = d.dept_name
            GROUP BY d.dept_name
            ORDER BY d.dept_name
            """
        )
        department_student_totals = cursor.fetchall()


        # Currently enrolled students by department
        selected_current_term = request.args.get("current_term", "")

        current_enrollment_rows = []
        current_enrollment_error = None
        total_current_students = 0

        if selected_current_term:
            valid_current_terms = {
                f"{term['year']}|{term['semester']}"
                for term in report_terms
            }

            if selected_current_term not in valid_current_terms:
                current_enrollment_error = "Please select a valid semester."
            else:
                year, semester = selected_current_term.split("|")

                cursor.execute(
                    """
                    SELECT
                        d.dept_name,
                        COUNT(DISTINCT t.ID) AS currently_enrolled
                    FROM department AS d
                    LEFT JOIN student AS s
                        ON s.dept_name = d.dept_name
                    LEFT JOIN takes AS t
                        ON t.ID = s.ID
                        AND t.year = %s
                        AND t.semester = %s
                        AND t.grade IS NULL
                    GROUP BY d.dept_name
                    ORDER BY d.dept_name
                    """,
                    (year, semester)
                )

                current_enrollment_rows = cursor.fetchall()

                total_current_students = sum(
                    row["currently_enrolled"]
                    for row in current_enrollment_rows
                )
    finally:
        cursor.close()
        conn.close()

    return render_template(
        "admin_reports.html",
        department_grades=department_grades,
        report_courses=report_courses,
        report_terms=report_terms,
        selected_course=selected_course,
        start_term=start_term,
        end_term=end_term,
        class_average_rows=class_average_rows,
        overall_average=overall_average,
        total_graded=total_graded,
        report_error=report_error,
        selected_performance_term=selected_performance_term,
        performance_error=performance_error,
        best_classes=best_classes,
        worst_classes=worst_classes,
        performance_rows=performance_rows,
        department_student_totals=department_student_totals,
        selected_current_term=selected_current_term,
        current_enrollment_rows=current_enrollment_rows,
        current_enrollment_error=current_enrollment_error,
        total_current_students=total_current_students
    )

# Course CRUD
@app.route("/admin/courses/<course_id>")
def get_course(course_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("CALL GetCourse(%s)", (course_id,))
        courses = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not courses:
        return jsonify({"error": "Course not found"}), 404

    return jsonify(courses[0])


@app.route("/admin/courses", methods=["POST"])
def create_course():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    course_id = request.form.get("course_id")
    title = request.form.get("title")
    dept_name = request.form.get("dept_name")
    credits = request.form.get("credits")

    if not all([course_id, title, dept_name, credits]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "CreateCourse",
            (course_id, title, dept_name, credits)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Course created successfully"}), 201


@app.route("/admin/courses/<course_id>/update", methods=["POST"])
def update_course(course_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    title = request.form.get("title")
    dept_name = request.form.get("dept_name")
    credits = request.form.get("credits")

    if not all([title, dept_name, credits]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "UpdateCourse",
            (course_id, title, dept_name, credits)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Course updated successfully"})


@app.route("/admin/courses/<course_id>/delete", methods=["POST"])
def delete_course(course_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc("DeleteCourse", (course_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Course deleted successfully"})


# Section CRUD
@app.route("/admin/sections/<course_id>/<sec_id>/<semester>/<int:year>")
def get_section(course_id, sec_id, semester, year):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "CALL GetSection(%s, %s, %s, %s)",
            (course_id, sec_id, semester, year)
        )
        sections = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not sections:
        return jsonify({"error": "Section not found"}), 404

    return jsonify(sections[0])


@app.route("/admin/sections", methods=["POST"])
def create_section():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    course_id = request.form.get("course_id")
    sec_id = request.form.get("sec_id")
    semester = request.form.get("semester")
    year = request.form.get("year")
    building = request.form.get("building")
    room_number = request.form.get("room_number")
    time_slot_id = request.form.get("time_slot_id")

    if not all([course_id, sec_id, semester, year, building, room_number, time_slot_id]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "CreateSection",
            (course_id, sec_id, semester, year, building, room_number, time_slot_id)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Section created successfully"}), 201


@app.route("/admin/sections/<course_id>/<sec_id>/<semester>/<int:year>/update", methods=["POST"])
def update_section(course_id, sec_id, semester, year):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    building = request.form.get("building")
    room_number = request.form.get("room_number")
    time_slot_id = request.form.get("time_slot_id")

    if not all([building, room_number, time_slot_id]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "UpdateSection",
            (course_id, sec_id, semester, year, building, room_number, time_slot_id)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Section updated successfully"})


@app.route("/admin/sections/<course_id>/<sec_id>/<semester>/<int:year>/delete", methods=["POST"])
def delete_section(course_id, sec_id, semester, year):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "DeleteSection",
            (course_id, sec_id, semester, year)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Section deleted successfully"})


# Classroom CRUD
@app.route("/admin/classrooms/<building>/<room_number>")
def get_classroom(building, room_number):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "CALL GetClassroom(%s, %s)",
            (building, room_number)
        )
        classrooms = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not classrooms:
        return jsonify({"error": "Classroom not found"}), 404

    return jsonify(classrooms[0])


@app.route("/admin/classrooms", methods=["POST"])
def create_classroom():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    building = request.form.get("building")
    room_number = request.form.get("room_number")
    capacity = request.form.get("capacity")

    if not all([building, room_number, capacity]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "CreateClassroom",
            (building, room_number, capacity)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Classroom created successfully"}), 201


@app.route("/admin/classrooms/<building>/<room_number>/update", methods=["POST"])
def update_classroom(building, room_number):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    capacity = request.form.get("capacity")

    if not capacity:
        return jsonify({"error": "Capacity is required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "UpdateClassroom",
            (building, room_number, capacity)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Classroom updated successfully"})


@app.route("/admin/classrooms/<building>/<room_number>/delete", methods=["POST"])
def delete_classroom(building, room_number):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "DeleteClassroom",
            (building, room_number)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Classroom deleted successfully"})


# Department CRUD
@app.route("/admin/departments/<dept_name>")
def get_department(dept_name):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "CALL GetDepartment(%s)",
            (dept_name,)
        )
        departments = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not departments:
        return jsonify({"error": "Department not found"}), 404

    return jsonify(departments[0])


@app.route("/admin/departments", methods=["POST"])
def create_department():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    dept_name = request.form.get("dept_name")
    building = request.form.get("building")
    budget = request.form.get("budget")

    if not all([dept_name, building, budget]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "CreateDepartment",
            (dept_name, building, budget)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Department created successfully"}), 201


@app.route("/admin/departments/<dept_name>/update", methods=["POST"])
def update_department(dept_name):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    building = request.form.get("building")
    budget = request.form.get("budget")

    if not all([building, budget]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "UpdateDepartment",
            (dept_name, building, budget)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Department updated successfully"})


@app.route("/admin/departments/<dept_name>/delete", methods=["POST"])
def delete_department(dept_name):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc("DeleteDepartment", (dept_name,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Department deleted successfully"})


# Time Slot Management
@app.route("/admin/time-slots/<time_slot_id>")
def get_time_slot(time_slot_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "CALL GetTimeSlot(%s)",
            (time_slot_id,)
        )
        meetings = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not meetings:
        return jsonify({"error": "Time slot not found"}), 404

    return jsonify(meetings)


@app.route("/admin/time-slots", methods=["POST"])
def create_time_slot():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    time_slot_id = request.form.get("time_slot_id")

    if not time_slot_id:
        return jsonify({"error": "Time slot ID is required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc("CreateTimeSlot", (time_slot_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Time slot created successfully"}), 201


@app.route("/admin/time-slots/<time_slot_id>/meetings", methods=["POST"])
def create_time_slot_meeting(time_slot_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    day = request.form.get("day")
    start_hr = request.form.get("start_hr")
    start_min = request.form.get("start_min")
    end_hr = request.form.get("end_hr")
    end_min = request.form.get("end_min")

    if not all([day, start_hr, start_min, end_hr, end_min]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "CreateTimeSlotMeeting",
            (time_slot_id, day, start_hr, start_min, end_hr, end_min)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Time slot meeting created successfully"}), 201


@app.route("/admin/time-slots/<time_slot_id>/meetings/<day>/update", methods=["POST"])
def update_time_slot_meeting(time_slot_id, day):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    start_hr = request.form.get("start_hr")
    start_min = request.form.get("start_min")
    end_hr = request.form.get("end_hr")
    end_min = request.form.get("end_min")

    if not all([start_hr, start_min, end_hr, end_min]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "UpdateTimeSlotMeeting",
            (time_slot_id, day, start_hr, start_min, end_hr, end_min)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Time slot meeting updated successfully"})


@app.route("/admin/time-slots/<time_slot_id>/meetings/<day>/delete", methods=["POST"])
def delete_time_slot_meeting(time_slot_id, day):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "DeleteTimeSlotMeeting",
            (time_slot_id, day)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Time slot meeting deleted successfully"})


@app.route("/admin/time-slots/<time_slot_id>/delete", methods=["POST"])
def delete_time_slot(time_slot_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc("DeleteTimeSlot", (time_slot_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Time slot deleted successfully"})


# Instructor CRUD
@app.route("/admin/instructors/<instructor_id>")
def get_instructor(instructor_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "CALL GetInstructor(%s)",
            (instructor_id,)
        )
        instructors = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not instructors:
        return jsonify({"error": "Instructor not found"}), 404

    return jsonify(instructors[0])


@app.route("/admin/instructors", methods=["POST"])
def create_instructor():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    instructor_id = request.form.get("ID")
    name = request.form.get("name")
    dept_name = request.form.get("dept_name")
    salary = request.form.get("salary")

    if not all([instructor_id, name, dept_name, salary]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "CreateInstructor",
            (instructor_id, name, dept_name, salary)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Instructor created successfully"}), 201


@app.route("/admin/instructors/<instructor_id>/update", methods=["POST"])
def update_instructor(instructor_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    name = request.form.get("name")
    dept_name = request.form.get("dept_name")
    salary = request.form.get("salary")

    if not all([name, dept_name, salary]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "UpdateInstructor",
            (instructor_id, name, dept_name, salary)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Instructor updated successfully"})


@app.route("/admin/instructors/<instructor_id>/delete", methods=["POST"])
def delete_instructor(instructor_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc("DeleteInstructor", (instructor_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Instructor deleted successfully"})


# Student CRUD
@app.route("/admin/students/<student_id>")
def get_student(student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "CALL GetStudent(%s)",
            (student_id,)
        )
        students = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    if not students:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(students[0])


@app.route("/admin/students", methods=["POST"])
def create_student():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    student_id = request.form.get("ID")
    name = request.form.get("name")
    dept_name = request.form.get("dept_name")
    tot_cred = request.form.get("tot_cred")

    if not all([student_id, name, dept_name, tot_cred]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "CreateStudent",
            (student_id, name, dept_name, tot_cred)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Student created successfully"}), 201


@app.route("/admin/students/<student_id>/update", methods=["POST"])
def update_student(student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    name = request.form.get("name")
    dept_name = request.form.get("dept_name")
    tot_cred = request.form.get("tot_cred")

    if not all([name, dept_name, tot_cred]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "UpdateStudent",
            (student_id, name, dept_name, tot_cred)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Student updated successfully"})


@app.route("/admin/students/<student_id>/delete", methods=["POST"])
def delete_student(student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc("DeleteStudent", (student_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Student deleted successfully"})



@app.route("/admin/instructors/<instructor_id>/sections")
def get_instructor_sections(instructor_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "CALL GetInstructorSections(%s)",
            (instructor_id,)
        )
        sections = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return jsonify(sections)


@app.route("/admin/instructors/<instructor_id>/assign", methods=["POST"])
def assign_instructor(instructor_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    course_id = request.form.get("course_id")
    sec_id = request.form.get("sec_id")
    semester = request.form.get("semester")
    year = request.form.get("year")

    if not all([course_id, sec_id, semester, year]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "AssignInstructor",
            (instructor_id, course_id, sec_id, semester, year)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Instructor assigned successfully"}), 201


@app.route("/admin/instructors/<instructor_id>/remove-assignment", methods=["POST"])
def remove_instructor_assignment(instructor_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    course_id = request.form.get("course_id")
    sec_id = request.form.get("sec_id")
    semester = request.form.get("semester")
    year = request.form.get("year")

    if not all([course_id, sec_id, semester, year]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.callproc(
            "RemoveInstructorAssignment",
            (instructor_id, course_id, sec_id, semester, year)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Instructor assignment removed successfully"})


@app.route("/admin/instructors/<instructor_id>/reassign", methods=["POST"])
def reassign_instructor(instructor_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        abort(403)

    new_instructor_id = request.form.get("new_instructor_id")
    course_id = request.form.get("course_id")
    sec_id = request.form.get("sec_id")
    semester = request.form.get("semester")
    year = request.form.get("year")

    if not all([new_instructor_id, course_id, sec_id, semester, year]):
        return jsonify({"error": "All fields are required"}), 400

    if new_instructor_id == instructor_id:
        return jsonify({"error": "Select a different instructor"}), 400

    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    try:
        cursor.execute(
            """
            SELECT 1 FROM teaches
            WHERE ID = %s AND course_id = %s
              AND sec_id = %s AND semester = %s AND year = %s
            """,
            (instructor_id, course_id, sec_id, semester, year)
        )

        if not cursor.fetchone():
            return jsonify({"error": "Assignment not found"}), 404

        cursor.execute(
            "SELECT 1 FROM instructor WHERE ID = %s",
            (new_instructor_id,)
        )

        if not cursor.fetchone():
            return jsonify({"error": "New instructor not found"}), 404

        cursor.execute(
            """
            SELECT 1 FROM teaches
            WHERE ID = %s AND course_id = %s
              AND sec_id = %s AND semester = %s AND year = %s
            """,
            (new_instructor_id, course_id, sec_id, semester, year)
        )

        if cursor.fetchone():
            return jsonify({"error": "Instructor already assigned"}), 409

        cursor.execute(
            """
            UPDATE teaches
            SET ID = %s
            WHERE ID = %s AND course_id = %s
              AND sec_id = %s AND semester = %s AND year = %s
            """,
            (new_instructor_id, instructor_id, course_id, sec_id, semester, year)
        )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Instructor reassigned successfully"})



@app.route("/instructor")
def instructor():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT i.ID, i.name, i.dept_name, i.salary
            FROM instructor AS i
            JOIN users AS u ON i.ID = u.instructor_id
            WHERE u.user_id = %s
            """,
            (session["user_id"],)
        )
        instructor_info = cursor.fetchone()

        if not instructor_info:
            abort(403)

        cursor.execute(
            """
            SELECT s.course_id, c.title, s.sec_id,
                   s.semester, s.year, s.building, s.room_number
            FROM teaches AS t
            JOIN section AS s
                ON t.course_id = s.course_id
                AND t.sec_id = s.sec_id
                AND t.semester = s.semester
                AND t.year = s.year
            JOIN course AS c ON s.course_id = c.course_id
            WHERE t.ID = %s
            ORDER BY s.year DESC, s.semester, s.course_id
            """,
            (instructor_info["ID"],)
        )
        sections = cursor.fetchall()
        
        selected_section = request.args.get("section", "")
        roster_section = None
        roster = []

        for section in sections:
            section_value = f"{section['course_id']}|{section['sec_id']}|{section['semester']}|{section['year']}"

            if section_value == selected_section:
                roster_section = section

                
                cursor.execute(
                    """
                    SELECT s.ID, s.name, t.grade
                    FROM takes AS t
                    JOIN student AS s ON t.ID = s.ID
                    WHERE t.course_id = %s
                      AND t.sec_id = %s
                      AND t.semester = %s
                      AND t.year = %s
                    ORDER BY s.name
                    """,
                    (
                        section["course_id"],
                        section["sec_id"],
                        section["semester"],
                        section["year"]
                    )
                )
                roster = cursor.fetchall()
                break

        cursor.execute(
            """
            SELECT s.ID, s.name
            FROM advisor AS a
            JOIN student AS s ON a.s_ID = s.ID
            WHERE a.i_ID = %s
            ORDER BY s.name
            """,
            (instructor_info["ID"],)
        )
        advisees = cursor.fetchall()

        cursor.execute(
            """
            SELECT s.ID, s.name
            FROM student AS s
            LEFT JOIN advisor AS a ON s.ID = a.s_ID
            WHERE a.s_ID IS NULL
            ORDER BY s.name
            """
        )
        unassigned_students = cursor.fetchall()

        taught_courses = []

        for section in sections:
            course = {
                "course_id": section["course_id"],
                "title": section["title"]
            }

            if course not in taught_courses:
                taught_courses.append(course)

        selected_course = request.args.get("course", "")
        selected_course_info = None

        for course in taught_courses:
            if course["course_id"] == selected_course:
                selected_course_info = course
                break

        prerequisites = []
        available_prerequisites = []

        if selected_course_info:
            cursor.execute(
                """
                SELECT p.prereq_id, c.title
                FROM prereq AS p
                JOIN course AS c ON p.prereq_id = c.course_id
                WHERE p.course_id = %s
                ORDER BY p.prereq_id
                """,
                (selected_course,)
            )
            prerequisites = cursor.fetchall()

            cursor.execute(
                """
                SELECT c.course_id, c.title
                FROM course AS c
                WHERE c.course_id != %s
                  AND NOT EXISTS (
                      SELECT 1 FROM prereq AS p
                      WHERE p.course_id = %s
                        AND p.prereq_id = c.course_id
                  )
                ORDER BY c.course_id
                """,
                (selected_course, selected_course)
            )
            available_prerequisites = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    semester_options = []
    for section in sections:
        term = {
            "value": f"{section['year']}|{section['semester']}",
            "label": f"{section['semester']} {section['year']}"
        }

        if term not in semester_options:
            semester_options.append(term)

    selected_term = request.args.get("term", "all")
    displayed_sections = []

    for section in sections:
        term = f"{section['year']}|{section['semester']}"

        if selected_term == "all" or term == selected_term:
            displayed_sections.append(section)

    return render_template(
        "instructor.html",
        instructor_info=instructor_info,
        displayed_sections=displayed_sections,
        semester_options=semester_options,
        selected_term=selected_term,
        selected_section=selected_section,
        roster_section=roster_section,
        roster=roster,
        advisees=advisees,
        unassigned_students=unassigned_students,
        taught_courses=taught_courses,
        selected_course=selected_course,
        selected_course_info=selected_course_info,
        prerequisites=prerequisites,
        available_prerequisites=available_prerequisites
    )

@app.route("/instructor/sections")
def instructor_sections():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            "SELECT instructor_id FROM users WHERE user_id = %s",
            (session["user_id"],)
        )
        user = cursor.fetchone()

        if not user or not user["instructor_id"]:
            abort(403)

        cursor.execute(
            "CALL GetInstructorSections(%s)",
            (user["instructor_id"],)
        )
        sections = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return jsonify(sections)


@app.route("/instructor/sections/<course_id>/<sec_id>/<semester>/<int:year>/roster")
def instructor_section_roster(course_id, sec_id, semester, year):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            """
            SELECT 1 FROM users AS u
            JOIN teaches AS t ON u.instructor_id = t.ID
            WHERE u.user_id = %s
              AND t.course_id = %s
              AND t.sec_id = %s
              AND t.semester = %s
              AND t.year = %s
            """,
            (session["user_id"], course_id, sec_id, semester, year)
        )

        if not cursor.fetchone():
            abort(403)

        cursor.execute(
            "CALL GetSectionRoster(%s, %s, %s, %s)",
            (course_id, sec_id, semester, year)
        )
        students = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return jsonify(students)


@app.route("/instructor/sections/<course_id>/<sec_id>/<semester>/<int:year>/grades/<student_id>", methods=["POST"])
def instructor_give_grade(course_id, sec_id, semester, year, student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)
    
    grade = request.form.get("grade", "").strip().upper()

    valid_grades = {
        "A+", "A", "A-",
        "B+", "B", "B-",
        "C+", "C", "C-",
        "D+", "D", "D-",
        "F"
    }

    if grade not in valid_grades:
        return jsonify({"error": "Invalid grade"}), 400

    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    try:
        cursor.execute(
            """
            SELECT 1 FROM users AS u
            JOIN teaches AS t ON u.instructor_id = t.ID
            WHERE u.user_id = %s
              AND t.course_id = %s
              AND t.sec_id = %s
              AND t.semester = %s
              AND t.year = %s
            """,
            (session["user_id"], course_id, sec_id, semester, year)
        )

        if not cursor.fetchone():
            abort(403)

        cursor.execute(
            """
            SELECT 1 FROM takes
            WHERE ID = %s AND course_id = %s
              AND sec_id = %s AND semester = %s AND year = %s
            """,
            (student_id, course_id, sec_id, semester, year)
        )

        if not cursor.fetchone():
            return jsonify({"error": "Enrollment not found"}), 404

        cursor.callproc(
            "GiveGrade",
            (student_id, course_id, sec_id, semester, year, grade)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Grade saved successfully"})


@app.route("/instructor/advising/<student_id>/add", methods=["POST"])
def instructor_add_advisor(student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            "SELECT instructor_id FROM users WHERE user_id = %s",
            (session["user_id"],)
        )
        user = cursor.fetchone()

        if not user or not user["instructor_id"]:
            abort(403)

        cursor.callproc(
            "AssignAdvisor",
            (student_id, user["instructor_id"])
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Student advising assignment created successfully"}), 201


@app.route("/instructor/advising/<student_id>/remove", methods=["POST"])
def instructor_remove_advisor(student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    try:
        cursor.execute(
            """
            SELECT 1 FROM advisor AS a
            JOIN users AS u ON a.i_ID = u.instructor_id
            WHERE a.s_ID = %s AND u.user_id = %s
            """,
            (student_id, session["user_id"])
        )

        if not cursor.fetchone():
            abort(403)

        cursor.callproc("RemoveAdvisor", (student_id,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Student advising assignment removed successfully"})


@app.route("/instructor/courses/<course_id>/prerequisites", methods=["POST"])
def instructor_add_prerequisite(course_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    prereq_id = request.form.get("prereq_id")

    if not prereq_id or prereq_id == course_id:
        return jsonify({"error": "Invalid prerequisite"}), 400

    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    try:
        cursor.execute(
            """
            SELECT 1 FROM users AS u
            JOIN teaches AS t ON u.instructor_id = t.ID
            WHERE u.user_id = %s AND t.course_id = %s
            LIMIT 1
            """,
            (session["user_id"], course_id)
        )

        if not cursor.fetchone():
            abort(403)

        cursor.callproc(
            "AddPrerequisite",
            (course_id, prereq_id)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Prerequisite added successfully"}), 201


@app.route("/instructor/courses/<course_id>/prerequisites/<prereq_id>/remove", methods=["POST"])
def instructor_remove_prerequisite(course_id, prereq_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    try:
        cursor.execute(
            """
            SELECT 1 FROM users AS u
            JOIN teaches AS t ON u.instructor_id = t.ID
            WHERE u.user_id = %s AND t.course_id = %s
            LIMIT 1
            """,
            (session["user_id"], course_id)
        )

        if not cursor.fetchone():
            abort(403)

        cursor.callproc(
            "RemovePrerequisite",
            (course_id, prereq_id)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Prerequisite removed successfully"})


@app.route("/instructor/sections/<course_id>/<sec_id>/<semester>/<int:year>/students/<student_id>/remove", methods=["POST"])
def instructor_remove_student(course_id, sec_id, semester, year, student_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    try:
        cursor.execute(
            """
            SELECT 1 FROM users AS u
            JOIN teaches AS t ON u.instructor_id = t.ID
            WHERE u.user_id = %s
              AND t.course_id = %s
              AND t.sec_id = %s
              AND t.semester = %s
              AND t.year = %s
            """,
            (session["user_id"], course_id, sec_id, semester, year)
        )

        if not cursor.fetchone():
            abort(403)

        cursor.execute(
            """
            SELECT 1 FROM takes
            WHERE ID = %s AND course_id = %s
              AND sec_id = %s AND semester = %s AND year = %s
            """,
            (student_id, course_id, sec_id, semester, year)
        )

        if not cursor.fetchone():
            return jsonify({"error": "Enrollment not found"}), 404

        cursor.callproc(
            "DropEnrollment",
            (student_id, course_id, sec_id, semester, year)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Student removed from section successfully"})


@app.route("/instructor/profile/update", methods=["POST"])
def instructor_update_profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    name = request.form.get("name", "").strip()

    if not name or len(name) > 20:
        return jsonify({"error": "Invalid name"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE instructor AS i
            JOIN users AS u ON i.ID = u.instructor_id
            SET i.name = %s
            WHERE u.user_id = %s AND u.role = 'instructor'
            """,
            (name, session["user_id"])
        )

        if cursor.rowcount == 0:
            return jsonify({"error": "Instructor not found or unchanged"}), 404

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Profile updated successfully"})



@app.route("/student")
def student():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT s.ID, s.name, s.dept_name, s.tot_cred
            FROM student AS s
            JOIN users AS u ON s.ID = u.student_id
            WHERE u.user_id = %s AND u.role = 'student'
            """,
            (session["user_id"],)
        )
        student = cursor.fetchone()
        

        if not student:
            abort(403)

        cursor.execute(
            """
            SELECT t.course_id, c.title, t.sec_id,
                t.semester, t.year, t.grade
            FROM takes AS t
            JOIN course AS c ON t.course_id = c.course_id
            WHERE t.ID = %s
            ORDER BY t.year, t.semester, t.course_id
            """,
            (student["ID"],)
        )
        courses = cursor.fetchall()
        semester_options = []

        for course in courses:
            term = {
                "value": f"{course['year']}|{course['semester']}",
                "label": f"{course['semester']} {course['year']}"
            }

            if term not in semester_options:
                semester_options.append(term)

        selected_term = request.args.get("term", "all")
        displayed_courses = []
        for course in courses:
            term = f"{course['year']}|{course['semester']}"

            if selected_term == "all" or term == selected_term:
                displayed_courses.append(course)

        droppable_courses = [course for course in courses if course["grade"] is None]

        cursor.execute(
            """
            SELECT s.course_id, c.title, s.sec_id, s.semester, s.year
            FROM section AS s
            JOIN course AS c ON s.course_id = c.course_id
            WHERE NOT EXISTS (
                SELECT 1 FROM takes AS t
                WHERE t.ID = %s
                  AND t.course_id = s.course_id
                  AND t.sec_id = s.sec_id
                  AND t.semester = s.semester
                  AND t.year = s.year
            )
            ORDER BY s.year, s.semester, s.course_id, s.sec_id
            """,
            (student["ID"],)
        )
        available_sections = cursor.fetchall()
        
        cursor.execute(
            """
            SELECT s.course_id, c.title, s.sec_id, s.semester, s.year,
                   s.building, s.room_number, s.time_slot_id
            FROM section AS s
            JOIN course AS c ON s.course_id = c.course_id
            ORDER BY s.year DESC, s.semester, s.course_id, s.sec_id
            """
        )
        sections = cursor.fetchall()

        selected_section = request.args.get("section", "")
        section_info = None
        section_meetings = []

        for section in sections:
            section_value = f"{section['course_id']}|{section['sec_id']}|{section['semester']}|{section['year']}"

            if section_value == selected_section:
                section_info = section

                cursor.execute(
                    """
                    SELECT day, start_hr, start_min, end_hr, end_min
                    FROM time_slot_meeting
                    WHERE time_slot_id = %s
                    ORDER BY FIELD(day, 'M', 'T', 'W', 'R', 'F')
                    """,
                    (section["time_slot_id"],)
                )
                section_meetings = cursor.fetchall()
                break

        
        cursor.execute(
            """
            SELECT i.ID, i.name, i.dept_name
            FROM advisor AS a
            JOIN instructor AS i ON a.i_ID = i.ID
            WHERE a.s_ID = %s
            """,
            (student["ID"],)
        )
        advisor = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    
    return render_template(
        "student.html",
        student_name=student["name"],
        courses=courses,
        available_sections=available_sections,
        droppable_courses=droppable_courses,
        advisor=advisor,
        student_info=student,
        displayed_courses=displayed_courses,
        semester_options=semester_options,
        selected_term=selected_term,
        sections=sections,
        selected_section=selected_section,
        section_info=section_info,
        section_meetings=section_meetings
    )


@app.route("/student/courses")
def student_courses():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            "SELECT student_id FROM users WHERE user_id = %s",
            (session["user_id"],)
        )
        user = cursor.fetchone()

        if not user or not user["student_id"]:
            abort(403)

        cursor.execute(
            "CALL GetStudentEnrollments(%s)",
            (user["student_id"],)
        )
        courses = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return jsonify(courses)


@app.route("/student/courses/register", methods=["POST"])
def student_register_course():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    course_id = request.form.get("course_id")
    sec_id = request.form.get("sec_id")
    semester = request.form.get("semester")
    year = request.form.get("year")

    if not all([course_id, sec_id, semester, year]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            "SELECT student_id FROM users WHERE user_id = %s",
            (session["user_id"],)
        )
        user = cursor.fetchone()

        if not user or not user["student_id"]:
            abort(403)

        student_id = user["student_id"]

        cursor.execute(
            """
            SELECT 1 FROM section
            WHERE course_id = %s AND sec_id = %s
              AND semester = %s AND year = %s
            """,
            (course_id, sec_id, semester, year)
        )

        if not cursor.fetchone():
            return jsonify({"error": "Section not found"}), 404

        cursor.execute(
            """
            SELECT 1 FROM takes
            WHERE ID = %s AND course_id = %s
              AND sec_id = %s AND semester = %s AND year = %s
            """,
            (student_id, course_id, sec_id, semester, year)
        )

        if cursor.fetchone():
            return jsonify({"error": "Already enrolled"}), 409

        cursor.callproc(
            "EnrollStudent",
            (student_id, course_id, sec_id, semester, year)
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Course registration successful"}), 201


@app.route("/student/courses/drop", methods=["POST"])
def student_drop_course():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    course_id = request.form.get("course_id")
    sec_id = request.form.get("sec_id")
    semester = request.form.get("semester")
    year = request.form.get("year")

    if not all([course_id, sec_id, semester, year]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            "SELECT student_id FROM users WHERE user_id = %s",
            (session["user_id"],)
        )
        user = cursor.fetchone()

        if not user or not user["student_id"]:
            abort(403)

        student_id = user["student_id"]

        cursor.execute(
            """
            SELECT grade FROM takes
            WHERE ID = %s AND course_id = %s
              AND sec_id = %s AND semester = %s AND year = %s
            """,
            (student_id, course_id, sec_id, semester, year)
        )
        
        enrollment = cursor.fetchone()

        if not enrollment:
            return jsonify({"error": "Enrollment not found"}), 404

        if enrollment["grade"] is not None:
            return jsonify({"error": "Cannot drop a graded course"}), 409

        cursor.callproc(
            "DropEnrollment",
            (student_id, course_id, sec_id, semester, year)
        )
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Course dropped successfully"})


@app.route("/student/grades")
def student_grades():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)

    try:
        cursor.execute(
            "SELECT student_id FROM users WHERE user_id = %s",
            (session["user_id"],)
        )
        user = cursor.fetchone()

        if not user or not user["student_id"]:
            abort(403)

        cursor.execute(
            "CALL GetStudentGrades(%s)",
            (user["student_id"],)
        )
        grades = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return jsonify(grades)


@app.route("/student/schedule")
def student_schedule():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT s.course_id, c.title, s.sec_id,
                   s.semester, s.year, s.building,
                   s.room_number, s.time_slot_id,
                   tm.day, tm.start_hr, tm.start_min,
                   tm.end_hr, tm.end_min
            FROM users AS u
            JOIN takes AS t ON u.student_id = t.ID
            JOIN section AS s
              ON t.course_id = s.course_id
              AND t.sec_id = s.sec_id
              AND t.semester = s.semester
              AND t.year = s.year
            JOIN course AS c ON s.course_id = c.course_id
            LEFT JOIN time_slot_meeting AS tm
              ON s.time_slot_id = tm.time_slot_id
            WHERE u.user_id = %s AND u.role = 'student'
            ORDER BY s.year, s.semester, s.course_id, tm.day
            """,
            (session["user_id"],)
        )
        schedule = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return jsonify(schedule)


@app.route("/student/sections")
def student_sections():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT s.course_id, c.title, s.sec_id,
                   s.semester, s.year, s.building,
                   s.room_number, s.time_slot_id
            FROM section AS s
            JOIN course AS c ON s.course_id = c.course_id
            ORDER BY s.year, s.semester, s.course_id, s.sec_id
            """
        )
        sections = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return jsonify(sections)


@app.route("/student/advisor")
def student_advisor():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT i.ID, i.name, i.dept_name
            FROM users AS u
            JOIN advisor AS a ON u.student_id = a.s_ID
            JOIN instructor AS i ON a.i_ID = i.ID
            WHERE u.user_id = %s AND u.role = 'student'
            """,
            (session["user_id"],)
        )
        advisor = cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

    if not advisor:
        return jsonify({"error": "No advisor assigned"}), 404

    return jsonify(advisor)


@app.route("/student/profile/update", methods=["POST"])
def student_update_profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    name = request.form.get("name", "").strip()

    if not name or len(name) > 20:
        return jsonify({"error": "Invalid name"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            UPDATE student AS s
            JOIN users AS u ON s.ID = u.student_id
            SET s.name = %s
            WHERE u.user_id = %s AND u.role = 'student'
            """,
            (name, session["user_id"])
        )

        if cursor.rowcount == 0:
            return jsonify({"error": "Student not found or unchanged"}), 404

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Profile updated successfully"})

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=False)

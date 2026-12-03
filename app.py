import os
from flask import Flask, request, session, redirect, url_for, render_template, abort, jsonify
from werkzeug.security import check_password_hash
from dotenv import load_dotenv
from db import get_connection

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/db-test")
def db_test():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM student")
        count = cursor.fetchone()[0]
        return f"Students: {count}"
    finally:
        cursor.close()
        conn.close()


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

    return "Administrator Dashboard"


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


@app.route("/instructor")
def instructor():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "instructor":
        abort(403)

    return "Instructor Dashboard"


@app.route("/student")
def student():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "student":
        abort(403)

    return render_template("student.html", student_name="Student") # temporary placeholder


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)

import os
from flask import Flask, request, session, redirect, url_for, render_template, abort
from werkzeug.security import check_password_hash
from dotenv import load_dotenv
from db import get_connection

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]


@app.route("/")
def home():
    return "Group 11 Databases Final Project"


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

    return "Student Dashboard"


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)

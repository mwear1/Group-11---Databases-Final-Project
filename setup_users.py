from getpass import getpass
from werkzeug.security import generate_password_hash
from db import get_connection

accounts = [
    ("admin", "admin", None, None),
    ("instructor10101", "instructor", None, "10101"),
    ("student00128", "student", "00128", None)
]

conn = get_connection()
cursor = conn.cursor()

try:
    for username, role, student_id, instructor_id in accounts:
        cursor.execute(
            "SELECT user_id FROM users WHERE username = %s",
            (username,)
        )

        if cursor.fetchone():
            print(f"{username} already exists")
            continue

        password = getpass(f"Password for {username}: ")

        cursor.execute(
            "INSERT INTO users (username, password_hash, role, student_id, instructor_id) VALUES (%s, %s, %s, %s, %s)",
            (username, generate_password_hash(password), role, student_id, instructor_id)
        )

        print(f"{username} created")

    conn.commit()

except Exception:
    conn.rollback()
    raise

finally:
    cursor.close()
    conn.close()

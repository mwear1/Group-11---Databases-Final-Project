from flask import Flask
from db import get_connection

app = Flask(__name__)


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


if __name__ == "__main__":
    app.run(debug=True)

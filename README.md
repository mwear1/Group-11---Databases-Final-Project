# University Database Management System

**CS 33007 — Introduction to Database Systems | Fall 2026 | Group 11**  
**Developers:** Matthew Wear and Nick Poulton

## Overview

This project is a web-based university database management system built with **Flask** and **MySQL**. It provides separate dashboards for administrators, instructors, and students, with role-based login and database operations appropriate to each account. The application uses a relational schema, SQL stored procedures, and sample university records to demonstrate course management, enrollment, grading, advising, and reporting.

## Features

| Role | Available functionality |
| --- | --- |
| **Administrator** | Create, view, update, and delete courses, sections, classrooms, departments, instructors, and students; manage time slots and meeting times; assign, reassign, or remove instructors from sections; update account information; view five analytical reports. |
| **Instructor** | View assigned course sections and student rosters; record grades; add or remove advisees and course prerequisites; remove students from assigned sections; update profile information. |
| **Student** | View enrolled courses and final grades; filter courses by semester; register for sections and drop ungraded enrollments; look up section meeting details; view an assigned advisor; update profile information. |

### Administrator reports

The **Reports** page (`/admin/reports`) provides five analyses:

1. **Average Grade by Department** — Average GPA and graded-enrollment counts for students in each department.
2. **Average Course Grade Across Semesters** — A selected course's GPA over a chosen semester range, including semester-level results.
3. **Best and Worst Performing Classes** — Highest- and lowest-average classes in a selected semester.
4. **Total Students by Department** — Student counts grouped by department.
5. **Currently Enrolled Students by Department** — Students with ungraded enrollments in a selected semester, grouped by department.

Grade averages use a four-point scale. The included sample data contains historical academic terms; use the semester selectors rather than assuming the current calendar year.

## Technology

- **Backend:** Python, Flask, MySQL Connector/Python
- **Database:** MySQL, relational tables, foreign keys, and stored procedures
- **Frontend:** HTML, Jinja templates, JavaScript, Bootstrap
- **Configuration:** `python-dotenv` for local environment variables
- **Authentication:** Password hashes, Flask sessions, and server-side role checks

## Getting Started

These instructions set up a fresh local copy using the sample university database. **Run the SQL scripts in the order shown.**

### 1. Prerequisites

- **Python 3** installed and available in a terminal
- **MySQL Server** running locally, with a user account able to create a database and tables
- **MySQL Workbench** (recommended for executing the SQL scripts)
- A web browser

Git or a code editor such as Visual Studio Code is helpful but not required to run the downloaded project.

### 2. Download the project

Clone the repository:

```bash
git clone https://github.com/mwear1/Group-11---Databases-Final-Project.git
cd Group-11---Databases-Final-Project
```

Alternatively, download the repository ZIP from GitHub and extract it. Run the following commands from the project root (the folder containing `app.py`).

### 3. Set up the MySQL database

Open MySQL Workbench, connect to your MySQL server, and execute these files **one at a time, in this exact order**:

| Order | File | Purpose |
| --- | --- | --- |
| 1 | `sql/schema.sql` | Creates the `university_project` database and university tables. |
| 2 | `sql/seed_data.sql` | Inserts the sample university records. |
| 3 | `sql/storedprocedures.sql` | Creates the application's stored procedures. |
| 4 | `sql/auth.sql` | Creates the `users` table for login accounts. |

**Use a fresh database.** The scripts are intended for initial setup; rerunning table creation or seed data against an already populated database can cause duplicate-object or duplicate-record errors.

### 4. Install Python dependencies

Create a virtual environment in the project directory:

```bash
python -m venv .venv
```

On Windows, if `python` is not recognized, use `py -m venv .venv` instead.

Install the dependencies:

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
./.venv/bin/python -m pip install -r requirements.txt
```

### 5. Configure the database connection

Create a file named **`.env`** in the project root, alongside `app.py`, with the following contents:

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=university_project
SECRET_KEY=replace_with_a_random_secret_key
```

Replace the MySQL credentials with those for your local server. Generate a random `SECRET_KEY` with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the generated value into `.env`. **Do not commit or share this file:** `.env` is excluded by `.gitignore`.

### 6. Create the demonstration accounts

After completing the database setup, run `setup_users.py`:

**Windows:**

```powershell
.\.venv\Scripts\python.exe setup_users.py
```

**macOS / Linux:**

```bash
./.venv/bin/python setup_users.py
```

The script creates three accounts and prompts you to choose a password for each:

| Username | Role | Linked sample record |
| --- | --- | --- |
| `admin` | Administrator | No student/instructor record |
| `instructor10101` | Instructor | Instructor `10101` (Srinivasan) |
| `student00128` | Student | Student `00128` (Zhang) |

Passwords are hashed before being stored. The script skips usernames that already exist, so rerunning it does not reset an existing password.

### 7. Start the application

**Windows:**

```powershell
.\.venv\Scripts\python.exe app.py
```

**macOS / Linux:**

```bash
./.venv/bin/python app.py
```

Open **http://127.0.0.1:5000/** in your browser, select **Login**, and sign in using one of the accounts created above.

| Role | Dashboard URL |
| --- | --- |
| Administrator | `/admin` |
| Administrator reports | `/admin/reports` |
| Instructor | `/instructor` |
| Student | `/student` |

The application redirects signed-in users to their own dashboards. Requests for another role's protected pages are rejected server-side; unauthenticated users are redirected to login.

## Project Structure

```text
Group-11---Databases-Final-Project/
├── app.py                    # Flask routes and application logic
├── db.py                     # MySQL connection helper
├── setup_users.py            # Creates demonstration login accounts
├── requirements.txt          # Python dependencies
├── sql/
│   ├── schema.sql            # University database schema
│   ├── seed_data.sql         # Sample university records
│   ├── storedprocedures.sql  # Stored procedures
│   └── auth.sql              # Authentication table
├── templates/
│   ├── include/             # Shared layout and navigation
│   ├── index.html            # Home page
│   ├── login.html            # Login page
│   ├── admin.html            # Administrator dashboard
│   ├── admin_reports.html    # Analytical reports
│   ├── instructor.html       # Instructor dashboard
│   └── student.html          # Student dashboard
└── README.md
```

## Notes

- Use **MySQL Server**, not a SQLite database; the application depends on MySQL queries and stored procedures.
- A new student or instructor database record does **not** automatically create a login account. `setup_users.py` provisions the three demonstration accounts listed above.
- For a clean grading or demonstration environment, initialize the database from the four SQL files and run `setup_users.py` before starting Flask.

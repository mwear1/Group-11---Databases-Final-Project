# Group-11---Databases-Final-Project

## Local Development Setup

### 1. Requirements

- Python 3
- MySQL Server and MySQL Workbench
- Git
- Flask and the dependencies in `requirements.txt`

### 2. Clone the Repository

Clone the repository from GitHub and open the project folder in VS Code.

### 3. Set Up MySQL

Connect to your local MySQL server using MySQL Workbench.

Execute the SQL files in the following order:

1. `sql/schema.sql` — Creates the `university_project` database and tables.
2. `sql/seed_data.sql` — Populates the database with sample records.
3. `sql/storedprocedures.sql` — Creates the stored procedures.
4. `sql/auth.sql` — Creates the user authentication table.

These scripts should be executed on a fresh database to avoid duplicate-table or duplicate-record errors.

### 4. Set Up Python

In the VS Code terminal, create a virtual environment:

`py -m venv .venv`

Install the required packages:

`.\.venv\Scripts\python.exe -m pip install -r requirements.txt`

The virtual environment does not need to be activated when using its Python executable directly.

### 5. Configure Environment Variables

Create a `.env` file in the project root with the following settings:

| Variable | Value |
|---|---|
| `DB_HOST` | `127.0.0.1` |
| `DB_PORT` | `3306` |
| `DB_USER` | Your local MySQL username |
| `DB_PASSWORD` | Your local MySQL password |
| `DB_NAME` | `university_project` |
| `SECRET_KEY` | A randomly generated secret key |

Generate a secret key with:

`.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"`

Keep `.env` private. It is excluded from Git through `.gitignore`.

### 6. Create Test Accounts

Run:

`.\.venv\Scripts\python.exe setup_users.py`

The script creates the following accounts if they do not already exist:

| Username | Role | Associated Record |
|---|---|---|
| `admin` | Administrator | None |
| `instructor10101` | Instructor | Instructor 10101 |
| `student00128` | Student | Student 00128 |

The script prompts for a password for each new account. Passwords are securely hashed before being stored in MySQL.

Existing accounts are skipped, so the script can be rerun without creating duplicate users.

### 7. Run Flask

Start the application:

`.\.venv\Scripts\python.exe app.py`

Open `http://127.0.0.1:5000/login` in your browser.

Log in using one of the test accounts created in Step 6.

Each role is redirected to its respective dashboard:

- Administrator: `/admin`
- Instructor: `/instructor`
- Student: `/student`

Access to other roles' dashboards is restricted.

### Development Responsibilities

**Backend:** Flask routes, authentication, database connections, and stored procedure integration.

**Frontend:** HTML templates, CSS, dashboards, forms, and user interface components.

Both developers should test their changes locally before committing and pushing to GitHub.

# PNG Education System

A comprehensive Flask-based education management system for PNG schools with admin access limited to the SchoolHead Teacher role.

## Features

- **Login system** with `SchoolHeadTeacher` and `Teacher` roles
- **Admin panel** restricted to `SchoolHeadTeacher`
- **Student management** - listing and CRUD operations
- **Teacher management** - listing and CRUD operations
- **Term management** for PNG school terms
- **Student enrollment** management and reports
- **Subject management** - curriculum subjects by grade
- **Classroom management** - class assignments and schedules
- **Admission requests** - public form for prospective students
- **Attendance tracking** - daily attendance records and compliance dashboards
- **Fee management** - school fee payments and tracking
- **Discipline records** - incident tracking and management
- **Event calendar** - school event management
- **Punctuality scorecards** - student and teacher attendance scores
- **User account management** for SchoolHead Teacher
- **School reports** by grade, subject, term and enrollment status
- **Dashboard** with comprehensive school statistics

## Public Features

- **Admission Request Form** - Prospective students can apply online
- **Attendance Viewer** - Students can view their attendance records
- **Compliance Dashboard** - Public view of daily attendance compliance

## Setup

1. Create a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Run the app:

   ```powershell
   python app.py
   ```

4. Open `http://127.0.0.1:5000` in your browser.

## Deploying online

This project is ready for cloud hosting with a WSGI server.

- Add `SECRET_KEY` as an environment variable before deployment.
- Optionally set `DATABASE_URL` for a hosted database; otherwise the app will use local SQLite.
- For many hosts, deploy with `gunicorn app:app`.

Example on Render or Railway:

1. Push the repo to GitHub.
2. Create a new Web Service and connect your repo.
3. Set the environment variables:
   - `SECRET_KEY`
   - `DATABASE_URL` (optional)
4. Use `web: gunicorn app:app` as the start command.

If you deploy with SQLite, keep in mind the database file is stored on disk and may not persist across all deploys.

## Default credentials

- SchoolHead Teacher: `schoolhead` / `admin123`
- Teacher: `teacher1` / `teacher123`

## Notes

- The database file `education_system.db` is created automatically on first run.
- Change `SECRET_KEY` in `app.py` before deploying.
- All admin functions require `SchoolHeadTeacher` role login.
- If the app has already been run and tables do not appear, remove `education_system.db` and restart so the new term and enrollment tables can be created.

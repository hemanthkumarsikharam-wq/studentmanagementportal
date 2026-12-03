# Student Management System

## Features

- Add student
- View students
- Search student
- Update student
- Delete student
- Generate student report
- Export CSV data to JSON
- Input validation
- Custom exceptions
- Logging
- Configuration management
- Modular Python files

## Technologies

- Python
- CSV
- JSON
- File Handling
- Functions
- Modules
- Exception Handling
- Logging
- Data Validation

## Run Application

Open terminal inside the project folder and run:

python main.py

## Run the Python Web Portal

Install the Python dependencies:

```sh
python -m pip install -r requirements.txt
```

Start the Flask web app:

```sh
python app.py
```

Open `http://127.0.0.1:8001` in your browser. Students can register an account,
log in with their student ID or email, and view only their own profile. Student
records continue to be stored in `data/students.csv`; login credentials are
stored separately in `data/accounts.sqlite3`.

The Flask pages share one UI template at `templates/portal.html`, with its
styles and JavaScript included in the HTML. The Flask server is still required
for registration, sign-in, and student data.

The existing command-line application is still available with `python main.py`.

## GitHub Pages Preview

GitHub Pages can host the static preview in `docs/`, but it cannot run the Flask
backend, authenticate users, or access the SQLite database. The login and
registration controls are therefore disabled in the preview. The `Deploy
GitHub Pages preview` workflow publishes `docs/` after changes are pushed to
`main`. In repository settings, set **Pages → Build and deployment → Source**
to **GitHub Actions**. After deployment, the preview is available at
`https://hemanthkumarsikharam-wq.github.io/studentmanagementportal/`.
# Student Management System

## Description

A modular student management system developed with Python, object-oriented
programming, and advanced Python concepts. It includes a command-line
application, a Flask account portal, and a Django student-records application.

## Features

- Add, view, search, update, and delete students
- Generate student reports
- Calculate averages and count students
- Store and export student data using CSV and JSON
- Validate input and handle application errors
- Logging and configuration management
- Student registration, login, and dashboard in the Flask portal
- Authenticated student-record management in the Django portal

## OOP and Advanced Python Concepts

- Classes, objects, inheritance, polymorphism, abstraction, and encapsulation
- Decorators, iterators, generators, modules, and packages
- Exception handling and file handling

## Run the Command-Line Application

Open a terminal in the project folder and run:

```sh
python main.py
```

## Run the Python Web Portal

Install the Python dependencies:

```sh
python -m pip install -r requirements.txt
```

Start the Flask web app:

```sh
python app.py
```

Open `http://127.0.0.1:8001` in your browser. Students can register an
account, log in with their student ID or email, and view their own profile.
Student records are stored in `data/students.csv`; login credentials are
stored separately in `data/accounts.sqlite3`.

The Flask pages use `templates/portal.html`. The Flask server is required for
registration, sign-in, and student data.

## Run the Django Student Records Portal

Install the dependencies if you have not already:

```sh
python -m pip install -r requirements.txt
```

Create the Django database tables and an administrator account:

```sh
python manage.py migrate
python manage.py createsuperuser
```

Start the Django development server:

```sh
python manage.py runserver
```

Open `http://127.0.0.1:8000/` to create an account or sign in. Registered users
can search, add, edit, and delete student records. Use
`python manage.py createsuperuser` to create an administrator for Django's
`/admin/` interface. Django records and user accounts are stored in
`data/django.sqlite3`, separately from the Flask portal's CSV and account
database.

The Django student directory supports filtering by course and marks, searching
across student and course details, selectable ordering, and summaries of the
filtered records. Courses are stored as related records and reused when a
student is entered with an existing course name. Student create, update, and
delete operations run transactionally; the directory uses indexed fields and
loads related courses efficiently. The course migration preserves existing
student course names.

The Django project is organized into `student_portal/` for settings and root
routing, `student_records/` for the student model, form, views, and app routes,
and shared `templates/` and `static/` resources. Configure production
deployments with `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, and
`DJANGO_ALLOWED_HOSTS`; the default key and debug setting are for local
development only.

## GitHub Pages Preview

GitHub Pages can host the static preview in `docs/`, but it cannot run the Flask
backend, authenticate users, or access the SQLite database. The login and
registration controls are therefore disabled in the preview. The `Deploy
GitHub Pages preview` workflow publishes `docs/` after changes are pushed to
`main`. In repository settings, set **Pages → Build and deployment → Source**
to **GitHub Actions**. After deployment, the preview is available at
`https://hemanthkumarsikharam-wq.github.io/studentmanagementportal/`.

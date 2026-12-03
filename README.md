# Student Management System

## Description

A modular student management system developed with Python, object-oriented
programming, and advanced Python concepts. It includes a command-line
application and a Flask web portal.

## Features

- Add, view, search, update, and delete students
- Generate student reports
- Calculate averages and count students
- Store and export student data using CSV and JSON
- Validate input and handle application errors
- Logging and configuration management
- Student registration, login, and dashboard in the Flask portal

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

## GitHub Pages Preview

GitHub Pages can host the static preview in `docs/`, but it cannot run the Flask
backend, authenticate users, or access the SQLite database. The login and
registration controls are therefore disabled in the preview. The `Deploy
GitHub Pages preview` workflow publishes `docs/` after changes are pushed to
`main`. In repository settings, set **Pages → Build and deployment → Source**
to **GitHub Actions**. After deployment, the preview is available at
`https://hemanthkumarsikharam-wq.github.io/studentmanagementportal/`.

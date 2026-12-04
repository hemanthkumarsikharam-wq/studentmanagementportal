# Student Management System

A modular student management system with a command-line application, Flask
account portal, Django student-record portal, and Django REST Framework API.

## Features

- Add, view, search, update, and delete students
- Generate reports and calculate averages
- Store and export student data using CSV and JSON
- Validate input and handle application errors
- Student registration, login, dashboard, and password management
- Authenticated Django student-record management
- RESTful student and course CRUD APIs

## Run the Command-Line Application

```sh
python main.py
```

## Run the Flask Portal

```sh
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:8001`. Student records are stored in
`data/students.csv`; account credentials are stored in
`data/accounts.sqlite3`.

## Run the Django Portal and REST API

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the Django portal.

## REST API

The Django REST Framework API is available at
`http://127.0.0.1:8000/api/`.

### Student endpoints

- `GET /api/students/`
- `POST /api/students/`
- `GET /api/students/{id}/`
- `PATCH /api/students/{id}/`
- `DELETE /api/students/{id}/`

### Course endpoints

- `GET /api/courses/`
- `POST /api/courses/`
- `GET /api/courses/{id}/`
- `PATCH /api/courses/{id}/`
- `DELETE /api/courses/{id}/`

Student lists support `search`, `ordering`, `course`, `min_marks`, and
`max_marks`. Mutating endpoints require the corresponding Django model
permission. Student writes accept `course_name`; existing course names are
reused and new courses are created automatically.

Example:

```json
{
  "student_id": "STU-1042",
  "name": "Avery Morgan",
  "age": 20,
  "course_name": "Computer Science",
  "email": "avery@example.test",
  "marks": "91.50"
}
```

## Testing

```sh
python manage.py test
```

## Production Configuration

Configure Django with `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, and
`DJANGO_ALLOWED_HOSTS`. Configure HTTPS and email settings through the
environment variables documented in `student_portal/settings.py`.

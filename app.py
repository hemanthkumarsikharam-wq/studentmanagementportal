<<<<<<< HEAD
import hmac
import os
import secrets
import sqlite3
from datetime import timedelta
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from db_connect import connect_to_database, initialize_auth_database
import file_handler
from config import AUTH_DB_FILE
from exceptions import StudentNotFoundError, ValidationError
from validators import (
    validate_age,
    validate_course,
    validate_email,
    validate_marks,
    validate_name,
    validate_student_id,
)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("STUDENT_PORTAL_SECRET") or secrets.token_hex(32),
        AUTH_DB_FILE=AUTH_DB_FILE,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        SESSION_REFRESH_EACH_REQUEST=False,
        SESSION_COOKIE_SECURE=os.environ.get(
            "STUDENT_PORTAL_COOKIE_SECURE", ""
        ).strip().lower() in {"1", "true", "yes"},
    )
    if test_config:
        app.config.update(test_config)

    app.extensions["auth_database_initialized"] = False

    @app.before_request
    def ensure_auth_database():
        if not app.extensions["auth_database_initialized"]:
            initialize_auth_database(app.config["AUTH_DB_FILE"])
            app.extensions["auth_database_initialized"] = True

    def csrf_token():
        token = session.get("csrf_token")
        if token is None:
            token = secrets.token_urlsafe(32)
            session["csrf_token"] = token
        return token

    def valid_csrf_token():
        expected = session.get("csrf_token", "")
        provided = request.form.get("csrf_token", "")
        return bool(expected) and hmac.compare_digest(expected, provided)

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            student_id = session.get("student_id")
            session_token = session.get("session_token")
            if not student_id or not session_token:
                session.clear()
                return redirect(url_for("login"))
            with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                account = connection.execute(
                    "SELECT session_token FROM accounts WHERE student_id = ?",
                    (student_id,),
                ).fetchone()
            if (
                account is None
                or not account["session_token"]
                or not hmac.compare_digest(account["session_token"], session_token)
            ):
                session.clear()
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped

    def validate_password(password):
        if len(password) < 12:
            raise ValidationError("Password must contain at least 12 characters.")
        if len(password) > 128:
            raise ValidationError("Password must not exceed 128 characters.")

    @app.context_processor
    def inject_csrf_token():
        return {"csrf_token": csrf_token}

    @app.after_request
    def set_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        if app.config["SESSION_COOKIE_SECURE"]:
            response.headers.setdefault(
                "Strict-Transport-Security", "max-age=31536000"
            )
        return response

    @app.route("/")
    def index():
        return render_template("portal.html", page="home")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            if not valid_csrf_token():
                abort(400, description="Invalid form token. Reload the page and try again.")

            student = {
                "student_id": request.form.get("student_id", "").strip(),
                "name": request.form.get("name", "").strip(),
                "age": request.form.get("age", "").strip(),
                "course": request.form.get("course", "").strip(),
                "marks": request.form.get("marks", "").strip(),
                "email": request.form.get("email", "").strip(),
            }
            password = request.form.get("password", "")

            try:
                validate_student_id(student["student_id"])
                validate_name(student["name"])
                validate_age(student["age"])
                validate_course(student["course"])
                validate_marks(student["marks"])
                validate_email(student["email"])
                validate_password(password)
            except ValidationError as error:
                flash(str(error), "error")
                return render_template("portal.html", page="register", student=student), 400

            existing_students = file_handler.read_students()
            if any(row["student_id"] == student["student_id"] for row in existing_students):
                flash("Student ID already exists.", "error")
                return render_template("portal.html", page="register", student=student), 409
            if any(row["email"].casefold() == student["email"].casefold() for row in existing_students):
                flash("Email already exists.", "error")
                return render_template("portal.html", page="register", student=student), 409

            try:
                with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                    connection.execute(
                        "INSERT INTO accounts (student_id, email, password_hash) VALUES (?, ?, ?)",
                        (
                            student["student_id"],
                            student["email"],
                            generate_password_hash(password),
                        ),
                    )
                    file_handler.add_student(student)
            except sqlite3.IntegrityError:
                flash("An account already exists for that student ID or email.", "error")
                return render_template("portal.html", page="register", student=student), 409
            except ValueError as error:
                flash(str(error), "error")
                return render_template("portal.html", page="register", student=student), 409

            flash("Registration complete. You can now log in.", "success")
            return redirect(url_for("login"))

        return render_template("portal.html", page="register", student={})

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if not valid_csrf_token():
                abort(400, description="Invalid form token. Reload the page and try again.")

            identity = request.form.get("identity", "").strip()
            password = request.form.get("password", "")

            with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                account = connection.execute(
                    """
                    SELECT student_id, password_hash
                    FROM accounts
                    WHERE student_id = ? OR email = ? COLLATE NOCASE
                    """,
                    (identity, identity),
                ).fetchone()

            if account and check_password_hash(account["password_hash"], password):
                session_token = secrets.token_urlsafe(32)
                with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                    connection.execute(
                        "UPDATE accounts SET session_token = ? WHERE student_id = ?",
                        (session_token, account["student_id"]),
                    )
                session.clear()
                session.permanent = True
                session["student_id"] = account["student_id"]
                session["session_token"] = session_token
                csrf_token()
                return redirect(url_for("dashboard"))

            flash("Invalid student ID/email or password.", "error")
            return render_template("portal.html", page="login"), 401

        return render_template("portal.html", page="login")

    @app.route("/change-password", methods=["GET", "POST"])
    @login_required
    def change_password():
        if request.method == "POST":
            if not valid_csrf_token():
                abort(400, description="Invalid form token. Reload the page and try again.")

            current_password = request.form.get("current_password", "")
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")
            with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                account = connection.execute(
                    "SELECT password_hash FROM accounts WHERE student_id = ?",
                    (session["student_id"],),
                ).fetchone()

            if account is None or not check_password_hash(
                account["password_hash"], current_password
            ):
                flash("Current password is incorrect.", "error")
                return render_template("portal.html", page="change_password"), 400

            try:
                validate_password(new_password)
                if new_password != confirm_password:
                    raise ValidationError("New passwords do not match.")
                if check_password_hash(account["password_hash"], new_password):
                    raise ValidationError(
                        "Choose a password different from your current password."
                    )
            except ValidationError as error:
                flash(str(error), "error")
                return render_template("portal.html", page="change_password"), 400

            with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                connection.execute(
                    """
                    UPDATE accounts
                    SET password_hash = ?, session_token = NULL
                    WHERE student_id = ?
                    """,
                    (
                        generate_password_hash(new_password),
                        session["student_id"],
                    ),
                )
            session.clear()
            flash("Password changed. Sign in with your new password.", "success")
            return redirect(url_for("login"))

        return render_template("portal.html", page="change_password")

    @app.route("/dashboard")
    @login_required
    def dashboard():
        try:
            student = file_handler.find_student(session["student_id"])
        except StudentNotFoundError:
            session.clear()
            abort(404, description="The student record for this account no longer exists.")

        return render_template("portal.html", page="dashboard", student=student)

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        if not valid_csrf_token():
            abort(400, description="Invalid form token. Reload the page and try again.")

        with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
            connection.execute(
                "UPDATE accounts SET session_token = NULL WHERE student_id = ?",
                (session["student_id"],),
            )
        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("login"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8001)
=======
import hmac
import os
import secrets
import sqlite3
from functools import wraps

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from db_connect import connect_to_database, initialize_auth_database
import file_handler
from config import AUTH_DB_FILE
from exceptions import StudentNotFoundError, ValidationError
from validators import (
    validate_age,
    validate_course,
    validate_email,
    validate_marks,
    validate_name,
    validate_student_id,
)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("STUDENT_PORTAL_SECRET") or secrets.token_hex(32),
        AUTH_DB_FILE=AUTH_DB_FILE,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    app.extensions["auth_database_initialized"] = False

    @app.before_request
    def ensure_auth_database():
        if not app.extensions["auth_database_initialized"]:
            initialize_auth_database(app.config["AUTH_DB_FILE"])
            app.extensions["auth_database_initialized"] = True

    def csrf_token():
        token = session.get("csrf_token")
        if token is None:
            token = secrets.token_urlsafe(32)
            session["csrf_token"] = token
        return token

    def valid_csrf_token():
        expected = session.get("csrf_token", "")
        provided = request.form.get("csrf_token", "")
        return bool(expected) and hmac.compare_digest(expected, provided)

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "student_id" not in session:
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped

    @app.context_processor
    def inject_csrf_token():
        return {"csrf_token": csrf_token}

    @app.route("/")
    def index():
        return render_template("portal.html", page="home")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            if not valid_csrf_token():
                abort(400, description="Invalid form token. Reload the page and try again.")

            student = {
                "student_id": request.form.get("student_id", "").strip(),
                "name": request.form.get("name", "").strip(),
                "age": request.form.get("age", "").strip(),
                "course": request.form.get("course", "").strip(),
                "marks": request.form.get("marks", "").strip(),
                "email": request.form.get("email", "").strip(),
            }
            password = request.form.get("password", "")

            try:
                validate_student_id(student["student_id"])
                validate_name(student["name"])
                validate_age(student["age"])
                validate_course(student["course"])
                validate_marks(student["marks"])
                validate_email(student["email"])
                if len(password) < 8:
                    raise ValidationError("Password must contain at least 8 characters.")
            except ValidationError as error:
                flash(str(error), "error")
                return render_template("portal.html", page="register", student=student), 400

            existing_students = file_handler.read_students()
            if any(row["student_id"] == student["student_id"] for row in existing_students):
                flash("Student ID already exists.", "error")
                return render_template("portal.html", page="register", student=student), 409
            if any(row["email"].casefold() == student["email"].casefold() for row in existing_students):
                flash("Email already exists.", "error")
                return render_template("portal.html", page="register", student=student), 409

            try:
                with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                    connection.execute(
                        "INSERT INTO accounts (student_id, email, password_hash) VALUES (?, ?, ?)",
                        (
                            student["student_id"],
                            student["email"],
                            generate_password_hash(password),
                        ),
                    )
                    file_handler.add_student(student)
            except sqlite3.IntegrityError:
                flash("An account already exists for that student ID or email.", "error")
                return render_template("portal.html", page="register", student=student), 409
            except ValueError as error:
                flash(str(error), "error")
                return render_template("portal.html", page="register", student=student), 409

            flash("Registration complete. You can now log in.", "success")
            return redirect(url_for("login"))

        return render_template("portal.html", page="register", student={})

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if not valid_csrf_token():
                abort(400, description="Invalid form token. Reload the page and try again.")

            identity = request.form.get("identity", "").strip()
            password = request.form.get("password", "")

            with connect_to_database(app.config["AUTH_DB_FILE"]) as connection:
                account = connection.execute(
                    """
                    SELECT student_id, password_hash
                    FROM accounts
                    WHERE student_id = ? OR email = ? COLLATE NOCASE
                    """,
                    (identity, identity),
                ).fetchone()

            if account and check_password_hash(account["password_hash"], password):
                session.clear()
                session["student_id"] = account["student_id"]
                csrf_token()
                return redirect(url_for("dashboard"))

            flash("Invalid student ID/email or password.", "error")
            return render_template("portal.html", page="login"), 401

        return render_template("portal.html", page="login")

    @app.route("/dashboard")
    @login_required
    def dashboard():
        try:
            student = file_handler.find_student(session["student_id"])
        except StudentNotFoundError:
            session.clear()
            abort(404, description="The student record for this account no longer exists.")

        return render_template("portal.html", page="dashboard", student=student)

    @app.route("/logout", methods=["POST"])
    @login_required
    def logout():
        if not valid_csrf_token():
            abort(400, description="Invalid form token. Reload the page and try again.")

        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("login"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8001)
>>>>>>> 6b326c416d61df3ac47589aac4fe5bd2c4db3750

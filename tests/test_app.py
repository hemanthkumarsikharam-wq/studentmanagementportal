import os
import sqlite3
import tempfile
import unittest
from html.parser import HTMLParser
from unittest.mock import patch

import file_handler
from app import create_app
from db_connect import initialize_auth_database


class CsrfTokenParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.token = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "input" and attributes.get("name") == "csrf_token":
            self.token = attributes.get("value")


class PortalTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = os.path.join(self.temp_dir.name, "students.csv")
        self.database_path = os.path.join(self.temp_dir.name, "accounts.sqlite3")
        self.csv_patch = patch.object(file_handler, "CSV_FILE", self.csv_path)
        self.csv_patch.start()
        self.addCleanup(self.csv_patch.stop)

        app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "AUTH_DB_FILE": self.database_path,
            }
        )
        self.client = app.test_client()
        self.addCleanup(self.temp_dir.cleanup)

    def csrf_token(self, path):
        response = self.client.get(path)
        parser = CsrfTokenParser()
        parser.feed(response.get_data(as_text=True))
        self.assertTrue(parser.token)
        return parser.token

    def register(self, student_id="123"):
        token = self.csrf_token("/register")
        return self.client.post(
            "/register",
            data={
                "csrf_token": token,
                "student_id": student_id,
                "name": "Test Student",
                "age": "20",
                "course": "Python",
                "marks": "88",
                "email": student_id + "@example.test",
                "password": "Secure-test-password-2026",
            },
            follow_redirects=True,
        )

    def test_registration_login_dashboard_and_logout(self):
        registration = self.register()
        self.assertIn(b"Registration complete", registration.data)

        token = self.csrf_token("/login")
        login = self.client.post(
            "/login",
            data={
                "csrf_token": token,
                "identity": "123@example.test",
                "password": "Secure-test-password-2026",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Student Dashboard", login.data)
        self.assertIn(b"Test Student", login.data)
        with self.client.session_transaction() as session:
            self.assertTrue(session.permanent)
        self.assertEqual(
            self.client.application.permanent_session_lifetime.total_seconds(),
            8 * 60 * 60,
        )

        parser = CsrfTokenParser()
        parser.feed(login.get_data(as_text=True))
        logout = self.client.post(
            "/logout",
            data={"csrf_token": parser.token},
            follow_redirects=True,
        )
        self.assertIn(b"Student Portal", logout.data)
        self.assertEqual(self.client.get("/dashboard").status_code, 302)

    def test_change_password_requires_current_password_and_revokes_session(self):
        self.register()
        token = self.csrf_token("/login")
        self.client.post(
            "/login",
            data={
                "csrf_token": token,
                "identity": "123",
                "password": "Secure-test-password-2026",
            },
        )
        token = self.csrf_token("/change-password")
        response = self.client.post(
            "/change-password",
            data={
                "csrf_token": token,
                "current_password": "Secure-test-password-2026",
                "new_password": "An-even-stronger-passphrase-2026",
                "confirm_password": "An-even-stronger-passphrase-2026",
            },
            follow_redirects=True,
        )

        self.assertIn(b"Password changed", response.data)
        self.assertEqual(self.client.get("/dashboard").status_code, 302)

        token = self.csrf_token("/login")
        response = self.client.post(
            "/login",
            data={
                "csrf_token": token,
                "identity": "123",
                "password": "Secure-test-password-2026",
            },
        )
        self.assertEqual(response.status_code, 401)

    def test_registration_rejects_short_passwords(self):
        token = self.csrf_token("/register")
        response = self.client.post(
            "/register",
            data={
                "csrf_token": token,
                "student_id": "123",
                "name": "Test Student",
                "age": "20",
                "course": "Python",
                "marks": "88",
                "email": "123@example.test",
                "password": "short",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"at least 12 characters", response.data)

    def test_existing_account_database_is_upgraded_for_session_revocation(self):
        legacy_database = os.path.join(self.temp_dir.name, "legacy.sqlite3")
        connection = sqlite3.connect(legacy_database)
        try:
            connection.execute(
                """
                CREATE TABLE accounts (
                    student_id TEXT PRIMARY KEY,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL
                )
                """
            )
        finally:
            connection.close()

        initialize_auth_database(legacy_database)

        connection = sqlite3.connect(legacy_database)
        try:
            columns = {
                row[1] for row in connection.execute("PRAGMA table_info(accounts)")
            }
        finally:
            connection.close()
        self.assertIn("session_token", columns)

    def test_dashboard_only_displays_signed_in_students_record(self):
        file_handler.add_student(
            {
                "student_id": "456",
                "name": "Other Student",
                "age": "19",
                "course": "Java",
                "marks": "75",
                "email": "other@example.test",
            }
        )
        self.register()
        token = self.csrf_token("/login")
        response = self.client.post(
            "/login",
            data={
                "csrf_token": token,
                "identity": "123",
                "password": "Secure-test-password-2026",
            },
            follow_redirects=True,
        )

        self.assertIn(b"Test Student", response.data)
        self.assertNotIn(b"Other Student", response.data)

    def test_dashboard_requires_login_and_logout_requires_post(self):
        response = self.client.get("/dashboard")

        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/logout").status_code, 405)


if __name__ == "__main__":
    unittest.main()

import os
import tempfile
import unittest
from html.parser import HTMLParser
from unittest.mock import patch

import file_handler
from app import create_app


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
                "password": "secure-test-password",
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
                "password": "secure-test-password",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Student Dashboard", login.data)
        self.assertIn(b"Test Student", login.data)

        parser = CsrfTokenParser()
        parser.feed(login.get_data(as_text=True))
        logout = self.client.post(
            "/logout",
            data={"csrf_token": parser.token},
            follow_redirects=True,
        )
        self.assertIn(b"Student Portal", logout.data)
        self.assertEqual(self.client.get("/dashboard").status_code, 302)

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
                "password": "secure-test-password",
            },
            follow_redirects=True,
        )

        self.assertIn(b"Test Student", response.data)
        self.assertNotIn(b"Other Student", response.data)


if __name__ == "__main__":
    unittest.main()

import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core import mail
from django.test import TestCase
from django.test import override_settings
from django.urls import reverse

from .forms import StudentFilterForm, StudentForm
from .models import Course, Student


class StudentPortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="portal-admin",
            password="test-password",
            email="portal-admin@example.test",
        )
        cls.user.user_permissions.add(
            *Permission.objects.filter(
                content_type__app_label="student_records",
                codename__in=(
                    "view_student",
                    "add_student",
                    "change_student",
                    "delete_student",
                ),
            )
        )

    def setUp(self):
        self.client.force_login(self.user)
        self.student_data = {
            "student_id": "STU-1042",
            "name": "Avery Morgan",
            "age": 20,
            "course": "Computer Science",
            "email": "avery@example.test",
            "marks": "91.50",
        }

    def create_student_record(self, **overrides):
        data = {**self.student_data, **overrides}
        course_name = data.pop("course")
        data["course"], _ = Course.objects.get_or_create(name=course_name)
        return Student.objects.create(**data)

    def test_home_offers_create_account_and_sign_in(self):
        response = self.client.get(reverse("student_records:home"))

        self.assertContains(response, "Create account")
        self.assertContains(response, "Sign in")

    def test_registration_form_renders(self):
        self.client.logout()

        response = self.client.get(reverse("signup"))

        self.assertContains(response, "Create account")
        self.assertContains(response, "Email")

    def test_registration_creates_view_only_account(self):
        self.client.logout()
        registration_data = {
            "username": "new-record-manager",
            "email": "new-manager@example.test",
            "password1": "Portal-Manager!728",
            "password2": "Portal-Manager!728",
        }

        response = self.client.post(reverse("signup"), registration_data)

        self.assertRedirects(response, reverse("login"))
        user = get_user_model().objects.get(username="new-record-manager")
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.has_perm("student_records.view_student"))
        self.assertFalse(user.has_perm("student_records.add_student"))
        self.assertTrue(user.groups.filter(name="Student viewers").exists())

        response = self.client.post(
            reverse("login"),
            {
                "username": "new-record-manager",
                "password": "Portal-Manager!728",
            },
            follow=True,
        )

        self.assertContains(response, "Student directory")
        self.assertEqual(
            self.client.get(reverse("student_records:student-create")).status_code,
            403,
        )
        student = self.create_student_record()
        self.assertEqual(
            self.client.get(
                reverse("student_records:student-update", args=[student.pk])
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(
                reverse("student_records:student-delete", args=[student.pk])
            ).status_code,
            403,
        )

    def test_password_change_updates_credentials(self):
        response = self.client.post(
            reverse("password_change"),
            {
                "old_password": "test-password",
                "new_password1": "A-different-long-passphrase-937",
                "new_password2": "A-different-long-passphrase-937",
            },
        )

        self.assertRedirects(response, reverse("password_change_done"))
        self.user.refresh_from_db()
        self.assertTrue(
            self.user.check_password("A-different-long-passphrase-937")
        )

    def test_password_reset_page_renders(self):
        self.client.logout()

        response = self.client.get(reverse("password_reset"))

        self.assertContains(response, "Reset password")

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_link_changes_password(self):
        self.client.logout()
        response = self.client.post(
            reverse("password_reset"),
            {"email": "portal-admin@example.test"},
        )
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)

        match = re.search(
            r"http://testserver(/accounts/reset/[^\s]+)",
            mail.outbox[0].body,
        )
        self.assertIsNotNone(match)
        reset_path = match.group(1)
        response = self.client.get(reset_path, follow=True)
        self.assertEqual(response.status_code, 200)
        new_password = "replacement-credential-2026!"
        response = self.client.post(
            response.request["PATH_INFO"],
            {
                "new_password1": new_password,
                "new_password2": new_password,
            },
        )

        self.assertRedirects(response, reverse("password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

    def test_student_list_requires_authentication(self):
        self.client.logout()

        response = self.client.get(reverse("student_records:student-list"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('student_records:student-list')}",
        )

    def test_anonymous_user_cannot_mutate_student_records(self):
        self.client.logout()
        student = self.create_student_record()

        create_response = self.client.post(
            reverse("student_records:student-create"),
            self.student_data,
        )
        delete_response = self.client.post(
            reverse("student_records:student-delete", args=[student.pk]),
        )

        self.assertEqual(create_response.status_code, 302)
        self.assertEqual(delete_response.status_code, 302)
        self.assertEqual(Student.objects.count(), 1)
        self.assertTrue(Student.objects.filter(pk=student.pk).exists())

    def test_login_session_expires_and_logout_requires_post(self):
        self.client.logout()

        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        response = self.client.post(
            reverse("login"),
            {"username": "portal-admin", "password": "test-password"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.cookies[settings.SESSION_COOKIE_NAME]["max-age"],
            8 * 60 * 60,
        )
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)
        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_authenticated_user_without_edit_permission_cannot_mutate_records(self):
        read_only_user = get_user_model().objects.create_user(
            username="read-only",
            password="another-test-password",
        )
        self.client.force_login(read_only_user)
        student = self.create_student_record()

        create_response = self.client.post(
            reverse("student_records:student-create"),
            {**self.student_data, "student_id": "STU-2000"},
        )
        delete_response = self.client.post(
            reverse("student_records:student-delete", args=[student.pk]),
        )

        self.assertEqual(create_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.assertEqual(Student.objects.count(), 1)
        self.assertTrue(Student.objects.filter(pk=student.pk).exists())

    def test_student_form_rejects_marks_outside_range(self):
        invalid_data = {**self.student_data, "marks": "101"}
        form = StudentForm(data=invalid_data)

        self.assertFalse(form.is_valid())
        self.assertIn("marks", form.errors)

    def test_student_form_rejects_invalid_mark_range_filters(self):
        form = StudentFilterForm(
            data={"min_marks": "90", "max_marks": "70"}
        )

        self.assertFalse(form.is_valid())
        self.assertIn("max_marks", form.errors)

    def test_create_and_search_student(self):
        response = self.client.post(
            reverse("student_records:student-create"),
            self.student_data,
        )

        self.assertRedirects(response, reverse("student_records:student-list"))
        self.assertEqual(Student.objects.count(), 1)

        response = self.client.get(
            reverse("student_records:student-list"),
            {"q": "Computer Science"},
        )

        self.assertContains(response, "Avery Morgan")
        self.assertContains(response, "STU-1042")
        self.assertContains(response, "Average marks: 91.50")
        student = Student.objects.get(student_id="STU-1042")
        self.assertEqual(student.course.name, "Computer Science")

    def test_student_filters_ordering_and_aggregates(self):
        course = Course.objects.create(name="Computer Science")
        low_marks = Student.objects.create(
            student_id="STU-1001",
            name="Alex Low",
            age=19,
            course=course,
            email="alex@example.test",
            marks="75.00",
        )
        high_marks = Student.objects.create(
            student_id="STU-1002",
            name="Blair High",
            age=21,
            course=course,
            email="blair@example.test",
            marks="95.00",
        )

        response = self.client.get(
            reverse("student_records:student-list"),
            {
                "course": course.pk,
                "min_marks": "70",
                "max_marks": "100",
                "ordering": "-marks",
            },
        )

        self.assertEqual(list(response.context["students"]), [high_marks, low_marks])
        self.assertEqual(response.context["student_stats"]["total"], 2)
        self.assertEqual(response.context["student_stats"]["average_marks"], 85)
        self.assertEqual(response.context["student_stats"]["highest_marks"], 95)

    def test_student_list_searches_related_course_name(self):
        Student.objects.create(
            **{
                **self.student_data,
                "course": Course.objects.create(name="Applied Mathematics"),
            }
        )

        response = self.client.get(
            reverse("student_records:student-list"),
            {"q": "Applied Mathematics"},
        )

        self.assertContains(response, "Avery Morgan")


    def test_create_edit_and_delete_pages_render(self):
        create_url = reverse("student_records:student-create")
        self.assertEqual(self.client.get(create_url).status_code, 200)

        student = self.create_student_record()
        edit_url = reverse("student_records:student-update", args=[student.pk])
        delete_url = reverse("student_records:student-delete", args=[student.pk])

        self.assertContains(self.client.get(edit_url), "Edit student")
        self.assertContains(self.client.get(delete_url), "Remove Avery Morgan?")

    def test_update_student(self):
        student = self.create_student_record()
        updated_data = {**self.student_data, "course": "Data Science"}

        response = self.client.post(
            reverse("student_records:student-update", args=[student.pk]),
            updated_data,
        )

        self.assertRedirects(response, reverse("student_records:student-list"))
        student.refresh_from_db()
        self.assertEqual(student.course.name, "Data Science")

    def test_delete_student(self):
        student = self.create_student_record()

        response = self.client.post(
            reverse("student_records:student-delete", args=[student.pk]),
        )

        self.assertRedirects(response, reverse("student_records:student-list"))
        self.assertFalse(Student.objects.filter(pk=student.pk).exists())

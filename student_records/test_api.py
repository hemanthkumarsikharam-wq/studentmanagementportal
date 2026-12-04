from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Course, Student


class StudentApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="api-manager",
            password="api-test-password",
        )
        cls.user.user_permissions.add(
            *Permission.objects.filter(
                content_type__app_label="student_records",
                codename__in=(
                    "view_student",
                    "add_student",
                    "change_student",
                    "delete_student",
                    "view_course",
                    "add_course",
                    "change_course",
                    "delete_course",
                ),
            )
        )

    def setUp(self):
        self.client.force_authenticate(self.user)

    def test_list_students_is_paginated_and_filterable(self):
        computer_science = Course.objects.create(name="Computer Science")
        mathematics = Course.objects.create(name="Mathematics")
        Student.objects.create(
            student_id="STU-1",
            name="Avery",
            age=20,
            course=computer_science,
            email="avery@example.test",
            marks="91.50",
        )
        Student.objects.create(
            student_id="STU-2",
            name="Blair",
            age=21,
            course=mathematics,
            email="blair@example.test",
            marks="72.00",
        )

        response = self.client.get(
            "/api/students/",
            {"course": "computer", "min_marks": "90", "ordering": "-marks"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["student_id"], "STU-1")

    def test_create_update_and_delete_student(self):
        create_response = self.client.post(
            "/api/students/",
            {
                "student_id": "STU-1042",
                "name": "Avery Morgan",
                "age": 20,
                "course_name": "Computer Science",
                "email": "avery@example.test",
                "marks": "91.50",
            },
            format="json",
        )

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        student_id = create_response.data["id"]
        student = Student.objects.get(pk=student_id)
        self.assertEqual(student.course.name, "Computer Science")

        update_response = self.client.patch(
            f"/api/students/{student_id}/",
            {"marks": "88.25", "course_name": "Data Science"},
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        student.refresh_from_db()
        self.assertEqual(str(student.marks), "88.25")
        self.assertEqual(student.course.name, "Data Science")

        delete_response = self.client.delete(f"/api/students/{student_id}/")
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Student.objects.filter(pk=student_id).exists())

    def test_validation_rejects_marks_outside_range(self):
        response = self.client.post(
            "/api/students/",
            {
                "student_id": "STU-2000",
                "name": "Invalid Marks",
                "age": 20,
                "course_name": "Computer Science",
                "email": "invalid@example.test",
                "marks": "101",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("marks", response.data)

    def test_read_only_user_cannot_create_student(self):
        read_only = get_user_model().objects.create_user(
            username="api-reader",
            password="api-reader-password",
        )
        read_only.user_permissions.add(
            Permission.objects.get(
                content_type__app_label="student_records",
                codename="view_student",
            )
        )
        self.client.force_authenticate(read_only)

        response = self.client.post(
            "/api/students/",
            {
                "student_id": "STU-3000",
                "name": "Blocked",
                "age": 20,
                "course_name": "Computer Science",
                "email": "blocked@example.test",
                "marks": "85",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_anonymous_user_cannot_access_api(self):
        self.client.force_authenticate(None)
        response = self.client.get("/api/students/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_course_delete_conflicts_when_students_exist(self):
        course = Course.objects.create(name="Computer Science")
        Student.objects.create(
            student_id="STU-4000",
            name="Course User",
            age=20,
            course=course,
            email="course-user@example.test",
            marks="80",
        )

        response = self.client.delete(f"/api/courses/{course.pk}/")

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertTrue(Course.objects.filter(pk=course.pk).exists())

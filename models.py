from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Student(models.Model):
    student_id = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=100)
    age = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(120)]
    )
    course = models.ForeignKey(
        "Course",
        on_delete=models.PROTECT,
        related_name="students",
    )
    email = models.EmailField(unique=True)
    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0")),
            MaxValueValidator(Decimal("100")),
        ],
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "student_id"]
        verbose_name_plural = "students"
        indexes = [
            models.Index(fields=["name", "student_id"], name="student_name_id_idx"),
            models.Index(fields=["marks"], name="student_marks_idx"),
        ]

    def __str__(self):
        return f"{self.name} ({self.student_id})"

    def get_absolute_url(self):
        return reverse("student_records:student-list")


class Course(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

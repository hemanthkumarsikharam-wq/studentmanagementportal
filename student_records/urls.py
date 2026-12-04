from django.urls import path

from .views import (
    HomeView,
    StudentCreateView,
    StudentDeleteView,
    StudentListView,
    StudentUpdateView,
)

app_name = "student_records"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("students/", StudentListView.as_view(), name="student-list"),
    path("students/new/", StudentCreateView.as_view(), name="student-create"),
    path(
        "students/<int:pk>/edit/",
        StudentUpdateView.as_view(),
        name="student-update",
    ),
    path(
        "students/<int:pk>/delete/",
        StudentDeleteView.as_view(),
        name="student-delete",
    ),
]

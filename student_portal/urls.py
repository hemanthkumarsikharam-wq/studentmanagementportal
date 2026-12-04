from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from student_records.api import CourseViewSet, StudentViewSet

from student_records.views import AccountCreateView

router = DefaultRouter()
router.register("students", StudentViewSet, basename="api-student")
router.register("courses", CourseViewSet, basename="api-course")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("accounts/register/", AccountCreateView.as_view(), name="signup"),
    path(
        "accounts/",
        include("django.contrib.auth.urls"),
    ),
    path(
        "",
        include(
            ("student_records.urls", "student_records"),
            namespace="student_records",
        ),
    ),
]

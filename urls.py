from django.contrib import admin
from django.urls import include, path

from student_records.views import AccountCreateView

urlpatterns = [
    path("admin/", admin.site.urls),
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

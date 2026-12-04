from django.contrib import admin

from .models import Course, Student


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id", "name", "course", "email", "marks")
    list_filter = ("course__name",)
    search_fields = ("student_id", "name", "course__name", "email")
    ordering = ("name", "student_id")
    list_select_related = ("course",)

from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from rest_framework import serializers, viewsets
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.permissions import DjangoModelPermissions

from .models import Course, Student


class Conflict(APIException):
    status_code = 409
    default_detail = "The requested operation conflicts with existing data."
    default_code = "conflict"


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_name(self, value):
        name = value.strip()
        if not name:
            raise serializers.ValidationError("Course name is required.")
        return name


class CourseNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "name"]


class StudentSerializer(serializers.ModelSerializer):
    course = CourseNestedSerializer(read_only=True)
    course_name = serializers.CharField(write_only=True, max_length=100)

    class Meta:
        model = Student
        fields = [
            "id",
            "student_id",
            "name",
            "age",
            "course",
            "course_name",
            "email",
            "marks",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_course_name(self, value):
        name = value.strip()
        if not name:
            raise serializers.ValidationError("Course name is required.")
        return name

    def validate_marks(self, value):
        if value < Decimal("0") or value > Decimal("100"):
            raise serializers.ValidationError("Marks must be between 0 and 100.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        course_name = validated_data.pop("course_name")
        course, _ = Course.objects.get_or_create(name=course_name)
        try:
            return Student.objects.create(course=course, **validated_data)
        except IntegrityError as exc:
            raise ValidationError(
                {"detail": "A student with this ID or email already exists."}
            ) from exc

    @transaction.atomic
    def update(self, instance, validated_data):
        course_name = validated_data.pop("course_name", None)
        if course_name is not None:
            instance.course, _ = Course.objects.get_or_create(name=course_name)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        try:
            instance.save()
        except IntegrityError as exc:
            raise ValidationError(
                {"detail": "A student with this ID or email already exists."}
            ) from exc
        return instance


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [DjangoModelPermissions]
    search_fields = ["name"]
    ordering_fields = ["name", "created_at"]
    ordering = ["name"]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError as exc:
            raise Conflict(
                "This course has student records and cannot be deleted."
            ) from exc


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related("course").all()
    serializer_class = StudentSerializer
    permission_classes = [DjangoModelPermissions]
    search_fields = ["student_id", "name", "email", "course__name"]
    ordering_fields = ["name", "student_id", "age", "marks", "created_at"]
    ordering = ["name", "student_id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        course = self.request.query_params.get("course")
        min_marks = self.request.query_params.get("min_marks")
        max_marks = self.request.query_params.get("max_marks")

        if course:
            queryset = queryset.filter(course__name__icontains=course)
        if min_marks:
            try:
                minimum = Decimal(min_marks)
                if minimum < Decimal("0") or minimum > Decimal("100"):
                    raise ValidationError(
                        {"min_marks": "Minimum marks must be between 0 and 100."}
                    )
                queryset = queryset.filter(marks__gte=minimum)
            except Exception as exc:
                raise ValidationError(
                    {"min_marks": "Enter a valid decimal value."}
                ) from exc
        if max_marks:
            try:
                maximum = Decimal(max_marks)
                if maximum < Decimal("0") or maximum > Decimal("100"):
                    raise ValidationError(
                        {"max_marks": "Maximum marks must be between 0 and 100."}
                    )
                queryset = queryset.filter(marks__lte=maximum)
            except Exception as exc:
                raise ValidationError(
                    {"max_marks": "Enter a valid decimal value."}
                ) from exc
        if min_marks and max_marks:
            try:
                if Decimal(min_marks) > Decimal(max_marks):
                    raise ValidationError(
                        {"max_marks": "Maximum marks must be at least minimum marks."}
                    )
            except ValidationError:
                raise
            except Exception:
                pass
        return queryset

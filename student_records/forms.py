from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.db import transaction

from .models import Course, Student


class AccountCreationForm(UserCreationForm):
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")

    field_order = ["username", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().casefold()
        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account already uses this email.")
        return email

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            content_type = ContentType.objects.get_for_model(Student)
            view_permission = Permission.objects.get(
                content_type=content_type,
                codename="view_student",
            )
            viewers, _ = Group.objects.get_or_create(name="Student viewers")
            viewers.permissions.add(view_permission)
            user.groups.add(viewers)
        return user


class StudentForm(forms.ModelForm):
    course = forms.CharField(
        max_length=100,
        widget=forms.TextInput(
            attrs={"placeholder": "e.g. Computer Science"}
        ),
    )

    class Meta:
        model = Student
        fields = [
            "student_id",
            "name",
            "age",
            "email",
            "marks",
        ]
        widgets = {
            "student_id": forms.TextInput(
                attrs={"autocomplete": "off", "placeholder": "e.g. STU-1042"}
            ),
            "name": forms.TextInput(
                attrs={"autocomplete": "name", "placeholder": "Full name"}
            ),
            "age": forms.NumberInput(attrs={"min": 1, "max": 120}),
            "email": forms.EmailInput(
                attrs={
                    "autocomplete": "email",
                    "placeholder": "name@example.com",
                }
            ),
            "marks": forms.NumberInput(
                attrs={"min": 0, "max": 100, "step": "0.01"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["course"] = self.instance.course.name

    def clean_course(self):
        return self.cleaned_data["course"].strip()

    def _get_validation_exclusions(self):
        exclusions = super()._get_validation_exclusions()
        exclusions.add("course")
        return exclusions

    def save(self, commit=True):
        student = super().save(commit=False)
        student.course, _ = Course.objects.get_or_create(
            name=self.cleaned_data["course"]
        )
        if commit:
            student.save()
            self.save_m2m()
        return student


class StudentFilterForm(forms.Form):
    ORDERING_CHOICES = (
        ("name", "Name (A-Z)"),
        ("-name", "Name (Z-A)"),
        ("student_id", "Student ID (A-Z)"),
        ("-student_id", "Student ID (Z-A)"),
        ("marks", "Marks (low to high)"),
        ("-marks", "Marks (high to low)"),
    )

    q = forms.CharField(required=False, label="Search")
    course = forms.ModelChoiceField(
        queryset=Course.objects.none(),
        required=False,
        empty_label="All courses",
    )
    min_marks = forms.DecimalField(
        required=False, min_value=0, max_value=100, label="Minimum marks"
    )
    max_marks = forms.DecimalField(
        required=False, min_value=0, max_value=100, label="Maximum marks"
    )
    ordering = forms.ChoiceField(
        choices=ORDERING_CHOICES, required=False, initial="name", label="Order by"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course"].queryset = Course.objects.order_by("name")

    def clean(self):
        cleaned_data = super().clean()
        minimum = cleaned_data.get("min_marks")
        maximum = cleaned_data.get("max_marks")
        if minimum is not None and maximum is not None and minimum > maximum:
            self.add_error(
                "max_marks",
                "Maximum marks must be at least minimum marks.",
            )
        return cleaned_data

import re
from exceptions import ValidationError


def validate_student_id(student_id):
    if not student_id.isdigit():
        raise ValidationError("Student ID must contain only numbers.")

    if len(student_id) < 3:
        raise ValidationError("Student ID must contain at least 3 digits.")


def validate_name(name):
    if not name.strip():
        raise ValidationError("Name cannot be empty.")

    if not re.match(r"^[A-Za-z ]+$", name):
        raise ValidationError("Name must contain only alphabets.")


def validate_age(age):
    if not age.isdigit():
        raise ValidationError("Age must be a number.")

    age = int(age)

    if age < 5 or age > 100:
        raise ValidationError("Age must be between 5 and 100.")


def validate_course(course):
    if not course.strip():
        raise ValidationError("Course cannot be empty.")


def validate_marks(marks):
    try:
        marks = float(marks)

        if marks < 0 or marks > 100:
            raise ValidationError("Marks must be between 0 and 100.")

    except ValueError:
        raise ValidationError("Marks must be a number.")


def validate_email(email):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"

    if not re.match(pattern, email):
        raise ValidationError("Invalid email address.")
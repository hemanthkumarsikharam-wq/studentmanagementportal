import math
import re

from exceptions import ValidationError


def validate_roll(roll):
    if roll <= 0:
        raise ValueError("Roll number must be greater than 0.")

    return roll


def validate_name(name):
    name = name.strip()
    if not name:
        raise ValidationError("Name cannot be empty.")

    if not name.replace(" ", "").isalpha():
        raise ValidationError("Name should contain only letters.")
    return name


def validate_student_id(student_id):
    student_id = student_id.strip()
    if not student_id:
        raise ValidationError("Student ID cannot be empty.")
    return student_id


def validate_age(age):
    age = str(age).strip()
    try:
        parsed_age = int(age)
    except (TypeError, ValueError) as error:
        raise ValidationError("Age must be a whole number.") from error

    if parsed_age <= 0:
        raise ValidationError("Age must be greater than 0.")
    return age


def validate_course(course):
    course = course.strip()
    if not course:
        raise ValidationError("Course cannot be empty.")
    return course


def validate_marks(marks):
    original_marks = marks
    marks = str(marks).strip()
    try:
        parsed_marks = float(marks)
    except (TypeError, ValueError) as error:
        raise ValidationError("Marks must be a number.") from error

    if not math.isfinite(parsed_marks) or parsed_marks < 0 or parsed_marks > 100:
        raise ValidationError("Marks must be between 0 and 100.")

    return original_marks


def validate_email(email):
    email = email.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValidationError("Enter a valid email address.")
    return email
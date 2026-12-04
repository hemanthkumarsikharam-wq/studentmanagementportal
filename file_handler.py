import csv
import json
import os

from config import CSV_FILE, JSON_FILE
from exceptions import StudentNotFoundError


FIELDS = ["student_id", "name", "age", "course", "marks", "email"]


def initialize_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()


def read_students():
    initialize_csv()

    with open(CSV_FILE, "r", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader)


def write_students(students):
    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(students)


def add_student(student):
    students = read_students()

    for existing in students:
        if existing["student_id"] == student["student_id"]:
            raise ValueError("Student ID already exists.")

    students.append(student)
    write_students(students)


def find_student(student_id):
    students = read_students()

    for student in students:
        if student["student_id"] == student_id:
            return student

    raise StudentNotFoundError("Student not found.")


def update_student(student_id, updated_student):
    students = read_students()

    for i, student in enumerate(students):
        if student["student_id"] == student_id:
            students[i] = updated_student
            write_students(students)
            return

    raise StudentNotFoundError("Student not found.")


def delete_student(student_id):
    students = read_students()

    new_students = [
        student for student in students
        if student["student_id"] != student_id
    ]

    if len(students) == len(new_students):
        raise StudentNotFoundError("Student not found.")

    write_students(new_students)


def export_to_json():
    students = read_students()

    with open(JSON_FILE, "w") as file:
        json.dump(students, file, indent=4)
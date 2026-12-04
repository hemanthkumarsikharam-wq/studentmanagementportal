from file_handler import (
    read_students,
    add_student as save_student,
    find_student,
    update_student as save_updated_student,
    delete_student as remove_student,
    export_to_json
)

from validators import (
    validate_student_id,
    validate_name,
    validate_age,
    validate_course,
    validate_marks,
    validate_email
)

from logger import logger
from reports import generate_report


class StudentManager:

    def add_student(self):
        student_id = input("Enter Student ID: ")
        name = input("Enter Name: ")
        age = input("Enter Age: ")
        course = input("Enter Course: ")
        marks = input("Enter Marks: ")
        email = input("Enter Email: ")

        validate_student_id(student_id)
        validate_name(name)
        validate_age(age)
        validate_course(course)
        validate_marks(marks)
        validate_email(email)

        student = {
            "student_id": student_id,
            "name": name,
            "age": age,
            "course": course,
            "marks": marks,
            "email": email
        }

        save_student(student)

        logger.info(f"Student {student_id} added.")

        print("Student added successfully.")

    def view_students(self):
        students = read_students()

        if not students:
            print("No students found.")
            return

        print("\n===== STUDENT DETAILS =====")

        for student in students:
            print(
                f"ID: {student['student_id']} | "
                f"Name: {student['name']} | "
                f"Age: {student['age']} | "
                f"Course: {student['course']} | "
                f"Marks: {student['marks']} | "
                f"Email: {student['email']}"
            )

    def search_student(self):
        student_id = input("Enter Student ID: ")

        validate_student_id(student_id)

        student = find_student(student_id)

        print("\nStudent Found:")
        for key, value in student.items():
            print(f"{key.title()}: {value}")

    def update_student(self):
        student_id = input("Enter Student ID to update: ")

        validate_student_id(student_id)

        old_student = find_student(student_id)

        print("Enter new details:")

        name = input(f"Name [{old_student['name']}]: ") or old_student["name"]
        age = input(f"Age [{old_student['age']}]: ") or old_student["age"]
        course = input(
            f"Course [{old_student['course']}]: "
        ) or old_student["course"]

        marks = input(
            f"Marks [{old_student['marks']}]: "
        ) or old_student["marks"]

        email = input(
            f"Email [{old_student['email']}]: "
        ) or old_student["email"]

        validate_name(name)
        validate_age(age)
        validate_course(course)
        validate_marks(marks)
        validate_email(email)

        updated_student = {
            "student_id": student_id,
            "name": name,
            "age": age,
            "course": course,
            "marks": marks,
            "email": email
        }

        save_updated_student(student_id, updated_student)

        logger.info(f"Student {student_id} updated.")

        print("Student updated successfully.")

    def delete_student(self):
        student_id = input("Enter Student ID to delete: ")

        validate_student_id(student_id)

        remove_student(student_id)

        logger.info(f"Student {student_id} deleted.")

        print("Student deleted successfully.")

    def generate_report(self):
        students = read_students()

        report = generate_report(students)

        print("\n===== STUDENT REPORT =====")
        print(f"Total Students : {report['total_students']}")
        print(f"Average Marks  : {report['average_marks']}")
        print(f"Highest Marks  : {report['highest_marks']}")
        print(f"Lowest Marks   : {report['lowest_marks']}")

    def export_json(self):
        export_to_json()

        logger.info("Student data exported to JSON.")

        print("Data exported to students.json successfully.")
        
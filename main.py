import os

from student import Student
from student_service import StudentService
from validators import (
    validate_roll,
    validate_name,
    validate_marks
)
from decorators import log_action


FILE_PATH = os.path.join(
    os.path.dirname(__file__),
    "data",
    "students.json"
)

service = StudentService(FILE_PATH)


@log_action
def add_student():
    try:
        roll = int(input("Enter roll number: "))
        name = input("Enter student name: ")
        marks = float(input("Enter marks: "))

        roll = validate_roll(roll)
        name = validate_name(name)
        marks = validate_marks(marks)

        student = Student(roll, name, marks)
        service.add_student(student)

        print("Student added successfully.")

    except ValueError as error:
        print(f"Error: {error}")


@log_action
def display_students():
    service.display_students()


@log_action
def search_student():
    try:
        roll = int(input("Enter roll number: "))
        roll = validate_roll(roll)

        student = service.search_student(roll)

        if student:
            print(student)
        else:
            print("Student not found.")

    except ValueError as error:
        print(f"Error: {error}")


@log_action
def update_student():
    try:
        roll = int(input("Enter roll number: "))
        name = input("Enter new name: ")
        marks = float(input("Enter new marks: "))

        roll = validate_roll(roll)
        name = validate_name(name)
        marks = validate_marks(marks)

        service.update_student(roll, name, marks)

        print("Student updated successfully.")

    except ValueError as error:
        print(f"Error: {error}")


@log_action
def delete_student():
    try:
        roll = int(input("Enter roll number: "))
        roll = validate_roll(roll)

        service.delete_student(roll)

        print("Student deleted successfully.")

    except ValueError as error:
        print(f"Error: {error}")


@log_action
def calculate_average():
    average = service.calculate_average()
    print(f"Average Marks: {average:.2f}")


@log_action
def display_count():
    print(f"Total Students: {service.count_students()}")


def display_using_generator():
    for student in service.get_students_generator():
        print(student)


def main():
    while True:
        print("\n===================================")
        print("      STUDENT MANAGEMENT SYSTEM")
        print("===================================")
        print("1. Add Student")
        print("2. Display Students")
        print("3. Search Student")
        print("4. Update Student")
        print("5. Delete Student")
        print("6. Calculate Average")
        print("7. Count Students")
        print("8. Display Using Generator")
        print("9. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            display_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            calculate_average()
        elif choice == "7":
            display_count()
        elif choice == "8":
            display_using_generator()
        elif choice == "9":
            print("Thank you!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()

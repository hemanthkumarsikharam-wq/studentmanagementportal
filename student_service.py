import json
import os

from models.student import Student

class StudentIterator:

    def __init__(self, students):
        self.students = students
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(self.students):
            raise StopIteration
        student = self.students[self.index]
        self.index += 1
        return student

def student_generator(students):
    for student in students:
        yield student


class StudentService:

    def __init__(self, file_path):
        self.file_path = file_path
        self.students = []
        self.load_students()

    def load_students(self):
        if not os.path.exists(self.file_path):
            self.students = []
            return

        try:
            with open(self.file_path, "r") as file:
                data = json.load(file)
                self.students = [
                    Student.from_dict(student)
                    for student in data
                ]

        except json.JSONDecodeError:
            print("Invalid JSON file.")
            self.students = []

        except OSError as error:
            print(f"File error: {error}")

    def save_students(self):
        try:
            with open(self.file_path, "w") as file:
                json.dump(
                    [student.to_dict() for student in self.students],
                    file,
                    indent=4
                )

        except OSError as error:
            print(f"Error saving students: {error}")

    def add_student(self, student):
        if any(s.roll == student.roll for s in self.students):
            raise ValueError(
                "Student with this roll number already exists."
            )
        self.students.append(student)
        self.save_students()

    def display_students(self):
        if not self.students:
            print("No students found.")
            return
        print("\n========== STUDENTS ==========")
        for student in StudentIterator(self.students):
            print(student)

    def search_student(self, roll):
        for student in self.students:
            if student.roll == roll:
                return student
        return None

    def update_student(self, roll, name, marks):
        student = self.search_student(roll)

        if student is None:
            raise ValueError("Student not found.")
        student.name = name
        student.marks = marks
        self.save_students()

    def delete_student(self, roll):
        student = self.search_student(roll)

        if student is None:
            raise ValueError("Student not found.")
        self.students.remove(student)
        self.save_students()

    def calculate_average(self):
        if not self.students:
            return 0
        total = sum(student.marks for student in self.students)
        return total / len(self.students)

    def count_students(self):
        return len(self.students)

    def get_students_generator(self):
        return student_generator(self.students)
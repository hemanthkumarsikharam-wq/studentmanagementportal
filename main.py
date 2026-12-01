from student_manager import StudentManager
from exceptions import StudentManagementError
from logger import logger


def display_menu():
    print("\n===== STUDENT MANAGEMENT SYSTEM =====")
    print("1. Add Student")
    print("2. View Students")
    print("3. Search Student")
    print("4. Update Student")
    print("5. Delete Student")
    print("6. Generate Report")
    print("7. Export to JSON")
    print("8. Exit")


def main():
    manager = StudentManager()

    while True:
        display_menu()

        try:
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                manager.add_student()

            elif choice == "2":
                manager.view_students()

            elif choice == "3":
                manager.search_student()

            elif choice == "4":
                manager.update_student()

            elif choice == "5":
                manager.delete_student()

            elif choice == "6":
                manager.generate_report()

            elif choice == "7":
                manager.export_json()

            elif choice == "8":
                print("Program closed.")
                break

            else:
                print("Invalid choice.")

        except StudentManagementError as e:
            print(f"Error: {e}")
            logger.error(str(e))

        except Exception as e:
            print(f"Unexpected error: {e}")
            logger.exception("Unexpected error occurred")


if __name__ == "__main__":
    main()
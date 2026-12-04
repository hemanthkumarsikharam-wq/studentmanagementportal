class StudentManagementError(Exception):
    """Base exception for the application."""
    pass


class ValidationError(StudentManagementError, ValueError):
    """Raised when student data is invalid."""
    pass


class StudentNotFoundError(StudentManagementError):
    """Raised when student is not found."""
    pass


class DuplicateStudentError(StudentManagementError):
    """Raised when student ID already exists."""
    pass
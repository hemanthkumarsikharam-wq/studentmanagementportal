def generate_report(students):

    if not students:
        return {
            "total_students": 0,
            "average_marks": 0,
            "highest_marks": 0,
            "lowest_marks": 0
        }

    marks = [float(student["marks"]) for student in students]

    return {
        "total_students": len(students),
        "average_marks": round(sum(marks) / len(marks), 2),
        "highest_marks": max(marks),
        "lowest_marks": min(marks)
    }
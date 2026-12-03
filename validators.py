def validate_roll(roll):
    if roll <= 0:
        raise ValueError("Roll number must be greater than 0.")

    return roll

def validate_name(name):
    name = name.strip()
    if not name:
        raise ValueError("Name cannot be empty.")

    if not name.replace(" ", "").isalpha():
        raise ValueError("Name should contain only letters.")
    return name

def validate_marks(marks):
    if marks < 0 or marks > 100:
        raise ValueError("Marks must be between 0 and 100.")

    return marks
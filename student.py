from models.person import Person
class Student(Person):
    def __init__(self, roll, name, marks):
        super().__init__(name)
        self.__roll = roll
        self.__marks = marks

    @property
    def roll(self):
        return self.__roll

    @property
    def marks(self):
        return self.__marks

    @marks.setter
    def marks(self, value):
        if 0 <= value <= 100:
            self.__marks = value
        else:
            raise ValueError("Marks must be between 0 and 100")

    def get_grade(self):
        if self.__marks >= 90:
            return "A+"
        elif self.__marks >= 80:
            return "A"
        elif self.__marks >= 70:
            return "B"
        elif self.__marks >= 60:
            return "C"
        elif self.__marks >= 50:
            return "D"
        else:
            return "F"

    def display_info(self):
        print(self)

    def get_role(self):
        return "Student"

    def __str__(self):
        return (
            f"Roll: {self.__roll}, "
            f"Name: {self.name}, "
            f"Marks: {self.__marks}, "
            f"Grade: {self.get_grade()}"
        )

    def to_dict(self):
        return {
            "roll": self.__roll,
            "name": self.name,
            "marks": self.__marks
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data["roll"],
            data["name"],
            data["marks"]
        )
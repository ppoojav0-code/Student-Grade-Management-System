#grade Management System
class Student:
    def __init__(self, name, marks):
        self.name = name
        self.marks = marks

    def average(self):
        return sum(self.marks) / len(self.marks)

    def grade(self):
        avg = self.average()

        if avg >= 90:
            return "A"
        elif avg >= 75:
            return "B"
        elif avg >= 60:
            return "C"
        else:
            return "Fail"

    def report(self):
        print("Student Name:", self.name)
        print("Marks:", self.marks)
        print("Average:", self.average())
        print("Grade:", self.grade())


marks = []

for i in range(3):
    mark = int(input("Enter mark: "))
    marks.append(mark)

s = Student(input("Enter student name: "), marks)

s.report()
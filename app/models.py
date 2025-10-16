import os
import csv
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import login_manager

# Path to data files 
USERS_FILE = os.path.join(os.getcwd(), 'app', 'data', 'users.txt')
STUDENTS_FILE = os.path.join(os.getcwd(), 'app', 'data', 'students.txt')
GRADES_FILE = os.path.join(os.getcwd(), 'app', 'data', 'grades.txt')

# Ensure data files exist
for file_path in [USERS_FILE, STUDENTS_FILE, GRADES_FILE]:
    directory = os.path.dirname(file_path)
    if not os.path.exists(directory):
        os.makedirs(directory)
    if not os.path.exists(file_path):
        with open(file_path, 'w', newline='') as f:
            if file_path == USERS_FILE:
                writer = csv.writer(f, delimiter='|')
                # Create admin user by default
                writer.writerow(['admin', generate_password_hash('admin'), 'admin'])

class User(UserMixin):
    def __init__(self, id, username, password_hash, role):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.role = role

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @staticmethod
    def get(user_id):
        users = User.get_all_users()
        for i, user in enumerate(users):
            if i == int(user_id):
                return user
        return None

    @staticmethod
    def get_by_username(username):
        users = User.get_all_users()
        for i, user in enumerate(users):
            if user.username == username:
                user.id = i
                return user
        return None

    @staticmethod
    def get_all_users():
        users = []
        try:
            with open(USERS_FILE, 'r', newline='') as f:
                reader = csv.reader(f, delimiter='|')
                for i, row in enumerate(reader):
                    if len(row) >= 3:
                        users.append(User(i, row[0], row[1], row[2]))
        except FileNotFoundError:
            pass
        return users

    @staticmethod
    def add_user(username, password, role='user'):
        with open(USERS_FILE, 'a', newline='') as f:
            writer = csv.writer(f, delimiter='|')
            writer.writerow([username, generate_password_hash(password), role])

class Student:
    def __init__(self, student_id, name, age, gender, department):
        self.student_id = student_id
        self.name = name
        self.age = age
        self.gender = gender
        self.department = department

    @staticmethod
    def get_all_students():
        students = []
        try:
            with open(STUDENTS_FILE, 'r', newline='') as f:
                reader = csv.reader(f, delimiter='|')
                for row in reader:
                    if len(row) >= 5:
                        students.append(Student(row[0], row[1], row[2], row[3], row[4]))
        except FileNotFoundError:
            pass
        return students

    @staticmethod
    def get_student_by_id(student_id):
        students = Student.get_all_students()
        for student in students:
            if student.student_id == student_id:
                return student
        return None

    @staticmethod
    def add_student(student_id, name, age, gender, department):
        with open(STUDENTS_FILE, 'a', newline='') as f:
            writer = csv.writer(f, delimiter='|')
            writer.writerow([student_id, name, age, gender, department])

    @staticmethod
    def update_student(student_id, name, age, gender, department):
        students = Student.get_all_students()
        updated_students = []
        for student in students:
            if student.student_id == student_id:
                updated_students.append([student_id, name, age, gender, department])
            else:
                updated_students.append([student.student_id, student.name, student.age, student.gender, student.department])
        
        with open(STUDENTS_FILE, 'w', newline='') as f:
            writer = csv.writer(f, delimiter='|')
            for student in updated_students:
                writer.writerow(student)

    @staticmethod
    def delete_student(student_id):
        students = Student.get_all_students()
        updated_students = []
        for student in students:
            if student.student_id != student_id:
                updated_students.append([student.student_id, student.name, student.age, student.gender, student.department])
        
        with open(STUDENTS_FILE, 'w', newline='') as f:
            writer = csv.writer(f, delimiter='|')
            for student in updated_students:
                writer.writerow(student)

class Grade:
    def __init__(self, student_id, subject, score, semester):
        self.student_id = student_id
        self.subject = subject
        self.score = score
        self.semester = semester

    @staticmethod
    def get_all_grades():
        grades = []
        try:
            with open(GRADES_FILE, 'r', newline='') as f:
                reader = csv.reader(f, delimiter='|')
                for row in reader:
                    if len(row) >= 4:
                        grades.append(Grade(row[0], row[1], row[2], row[3]))
        except FileNotFoundError:
            pass
        return grades

    @staticmethod
    def get_grades_by_student_id(student_id):
        grades = []
        all_grades = Grade.get_all_grades()
        for grade in all_grades:
            if grade.student_id == student_id:
                grades.append(grade)
        return grades

    @staticmethod
    def add_grade(student_id, subject, score, semester):
        with open(GRADES_FILE, 'a', newline='') as f:
            writer = csv.writer(f, delimiter='|')
            writer.writerow([student_id, subject, score, semester])

    @staticmethod
    def update_grade(student_id, subject, semester, new_score):
        grades = Grade.get_all_grades()
        updated_grades = []
        for grade in grades:
            if grade.student_id == student_id and grade.subject == subject and grade.semester == semester:
                updated_grades.append([student_id, subject, new_score, semester])
            else:
                updated_grades.append([grade.student_id, grade.subject, grade.score, grade.semester])
        
        with open(GRADES_FILE, 'w', newline='') as f:
            writer = csv.writer(f, delimiter='|')
            for grade in updated_grades:
                writer.writerow(grade)

    @staticmethod
    def delete_grade(student_id, subject, semester):
        grades = Grade.get_all_grades()
        updated_grades = []
        for grade in grades:
            if not (grade.student_id == student_id and grade.subject == subject and grade.semester == semester):
                updated_grades.append([grade.student_id, grade.subject, grade.score, grade.semester])
        
        with open(GRADES_FILE, 'w', newline='') as f:
            writer = csv.writer(f, delimiter='|')
            for grade in updated_grades:
                writer.writerow(grade)

    @staticmethod
    def bulk_import_grades(file_path):
        imported_count = 0
        try:
            with open(file_path, 'r', newline='') as import_file:
                reader = csv.reader(import_file, delimiter='|')
                for row in reader:
                    if len(row) >= 4:
                        Grade.add_grade(row[0], row[1], row[2], row[3])
                        imported_count += 1
        except Exception as e:
            return f"Error during import: {str(e)}", 0
        
        return "Import successful", imported_count

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

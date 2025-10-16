import os
import csv
from flask import render_template, redirect, url_for, request, flash, send_file
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from app import app
from app.models import User, Student, Grade
from datetime import datetime

@app.route('/')
@app.route('/index')
@login_required
def index():
    return render_template('index.html', title='Home')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.get_by_username(username)
        
        if user is None or not user.check_password(password):
            flash('Invalid username or password')
            return redirect(url_for('login'))
        
        login_user(user)
        return redirect(url_for('index'))
    
    return render_template('login.html', title='Sign In')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated and current_user.role != 'admin':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.get_by_username(username):
            flash('Username already exists')
            return redirect(url_for('register'))
        
        User.add_user(username, password)
        flash('Registration successful')
        return redirect(url_for('login'))
    
    return render_template('register.html', title='Register')

@app.route('/students')
@login_required
def students():
    all_students = Student.get_all_students()
    return render_template('students.html', title='Students', students=all_students)

@app.route('/add_student', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        student_id = request.form['student_id']
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        department = request.form['department']
        
        if Student.get_student_by_id(student_id):
            flash('Student ID already exists')
            return redirect(url_for('add_student'))
        
        Student.add_student(student_id, name, age, gender, department)
        flash('Student added successfully')
        return redirect(url_for('students'))
    
    return render_template('add_student.html', title='Add Student')

@app.route('/edit_student/<student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    student = Student.get_student_by_id(student_id)
    
    if not student:
        flash('Student not found')
        return redirect(url_for('students'))
    
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        department = request.form['department']
        
        Student.update_student(student_id, name, age, gender, department)
        flash('Student updated successfully')
        return redirect(url_for('students'))
    
    return render_template('edit_student.html', title='Edit Student', student=student)

@app.route('/delete_student/<student_id>')
@login_required
def delete_student(student_id):
    Student.delete_student(student_id)
    flash('Student deleted successfully')
    return redirect(url_for('students'))

@app.route('/grades')
@login_required
def grades():
    all_students = Student.get_all_students()
    return render_template('grades.html', title='Grades', students=all_students)

@app.route('/student_grades/<student_id>')
@login_required
def student_grades(student_id):
    student = Student.get_student_by_id(student_id)
    
    if not student:
        flash('Student not found')
        return redirect(url_for('grades'))
    
    grades = Grade.get_grades_by_student_id(student_id)
    return render_template('student_grades.html', title='Student Grades', student=student, grades=grades)

@app.route('/add_grade/<student_id>', methods=['GET', 'POST'])
@login_required
def add_grade(student_id):
    student = Student.get_student_by_id(student_id)
    
    if not student:
        flash('Student not found')
        return redirect(url_for('grades'))
    
    if request.method == 'POST':
        subject = request.form['subject']
        score = request.form['score']
        semester = request.form['semester']
        
        Grade.add_grade(student_id, subject, score, semester)
        flash('Grade added successfully')
        return redirect(url_for('student_grades', student_id=student_id))
    
    return render_template('add_grade.html', title='Add Grade', student=student)

@app.route('/edit_grade/<student_id>/<subject>/<semester>', methods=['GET', 'POST'])
@login_required
def edit_grade(student_id, subject, semester):
    student = Student.get_student_by_id(student_id)
    
    if not student:
        flash('Student not found')
        return redirect(url_for('grades'))
    
    grades = Grade.get_grades_by_student_id(student_id)
    grade = None
    
    for g in grades:
        if g.subject == subject and g.semester == semester:
            grade = g
            break
    
    if not grade:
        flash('Grade not found')
        return redirect(url_for('student_grades', student_id=student_id))
    
    if request.method == 'POST':
        new_score = request.form['score']
        
        Grade.update_grade(student_id, subject, semester, new_score)
        flash('Grade updated successfully')
        return redirect(url_for('student_grades', student_id=student_id))
    
    return render_template('edit_grade.html', title='Edit Grade', student=student, grade=grade)

@app.route('/delete_grade/<student_id>/<subject>/<semester>')
@login_required
def delete_grade(student_id, subject, semester):
    Grade.delete_grade(student_id, subject, semester)
    flash('Grade deleted successfully')
    return redirect(url_for('student_grades', student_id=student_id))

@app.route('/export_grades/<student_id>')
@login_required
def export_grades(student_id):
    student = Student.get_student_by_id(student_id)
    
    if not student:
        flash('Student not found')
        return redirect(url_for('grades'))
    
    grades = Grade.get_grades_by_student_id(student_id)
    
    if not grades:
        flash('No grades to export')
        return redirect(url_for('student_grades', student_id=student_id))
    
    # Ensure the export directory exists and use absolute paths to avoid path duplication issues
    export_dir = os.path.join(os.getcwd(), 'app', 'data')
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
    
    export_file = os.path.join(export_dir, f'grades_export_{student_id}_{datetime.now().strftime("%Y%m%d%H%M%S")}.txt')
    
    with open(export_file, 'w', newline='') as f:
        writer = csv.writer(f, delimiter='|')
        writer.writerow(['Student ID', 'Name', 'Subject', 'Score', 'Semester'])
        for grade in grades:
            writer.writerow([student_id, student.name, grade.subject, grade.score, grade.semester])
    
    return send_file(export_file, as_attachment=True, download_name=f'grades_{student.name}.txt')

@app.route('/bulk_import', methods=['GET', 'POST'])
@login_required
def bulk_import():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        
        if file:
            filename = secure_filename(file.filename)
            file_path = os.path.join(os.getcwd(), 'app', 'data', 'temp_import.txt')
            file.save(file_path)
            
            message, count = Grade.bulk_import_grades(file_path)
            flash(f'{message}: {count} records imported')
            
            # Clean up temp file
            if os.path.exists(file_path):
                os.remove(file_path)
            
            return redirect(url_for('grades'))
    
    return render_template('bulk_import.html', title='Bulk Import')

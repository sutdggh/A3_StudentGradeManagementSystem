# Student Grade Management System

A simple web-based student grade management system built with Python and Flask.

## Team Members

- Li Moxuan (24516714): Responsible for student module and import functionality
- Wu Pan (24517186): Project Manager
- Zhang Zhishuo (24517393): Responsible for grade module and testing

## Features

- Student information management
- Grade entry and management
- Grade report generation and export
- Bulk import of grades
- User authentication

## Requirements

- Python 3.8
- Flask
- Flask-Login
- Werkzeug

## Installation

1. Clone this repository
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate  # On Windows
   source venv/bin/activate  # On macOS/Linux
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```
   python run.py
   ```
2. Open your web browser and navigate to `http://127.0.0.1:5000`
3. Login with default credentials:
   - Username: admin
   - Password: admin

## Data Storage

All data is stored in text files in the `app/data` directory:
- `users.txt`: User account information
- `students.txt`: Student information
- `grades.txt`: Grade records

## File Formats

### For bulk import

Create a text file with pipe-separated values (|) in the following format:
```
StudentID|Subject|Score|Semester
```

Example:
```
S001|Math|95|Fall 2023
S001|Science|88|Fall 2023
S002|Math|78|Fall 2023
```

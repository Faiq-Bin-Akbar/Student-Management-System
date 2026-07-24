<<<<<<< # Student Result Management System

A comprehensive web-based **Student Result Management System** built with **Flask** and **Bootstrap 5**. This system allows administrators and teachers to manage classes, students, and academic results efficiently.

---

## Features

### Admin Features

- Dashboard with total teachers, classes, and students
- Add, edit, and delete teachers
- Add, edit, and delete classes
- Add, edit, delete, and search students
- Assign teachers to classes
- View and print student result cards

### Teacher Features

- Dashboard with assigned classes
- Add, edit, and delete students in assigned classes
- View and print student result cards

### Security Features

- Secure Login & Registration
- Password hashing
- Role-based access control
- Session management
- Forgot password with security questions

---

## Technologies Used

- **Backend:** Flask (Python)
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, Bootstrap 5

### Libraries

- Flask
- SQLite3
- Bootstrap 5
- Chart.js
- QRCode.js
- Bootstrap Icons

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip

### Steps

### 1. Clone the repository

```bash
git clone https://github.com/Faiq-Bin-Akbar/Student-Management-System.git
cd Student-Management-System
```

### 2. Create a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in Browser

```
http://127.0.0.1:5000
```

---

## Default Login Credentials

### Admin Account

Username:

```
admin
```

Password:

```
admin
```

### Teacher Accounts

- Register as a teacher through the registration page.
- Admin can assign classes to teachers.

---

## Project Structure

```
Student-Management-System/

├── app.py
├── student.db
├── requirements.txt
├── .gitignore
├── README.md

├── screenshots/
│   ├── admin-dashboard.png
│   ├── student-management.png
│   └── result-card.png

├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html
│   ├── teacher_dashboard.html
│   ├── classes.html
│   ├── teachers.html
│   ├── students.html
│   ├── add_student.html
│   ├── edit.html
│   ├── edit_class.html
│   ├── edit_teacher.html
│   ├── assign.html
│   ├── print_result.html
│   └── forgot_password.html

└── static/
    └── css/
        └── style.css
```

---

## Features in Detail

### Admin Dashboard

- Statistics cards showing total teachers, classes, and students
- Quick access to management features

### Teacher Management

- Add new teachers
- Edit teacher information
- Delete teachers
- Assign teachers to classes

### Class Management

- Create classes
- Edit class names
- Assign teachers
- Delete classes

### Student Management

- Add students with marks
- Edit student details
- Delete students
- Search students by name or roll number
- Automatic calculation of:
  - Total Marks
  - Average
  - Percentage
  - Grade
  - Pass/Fail Status

### Result Card

- Professional printable design
- Student information
- Subject-wise marks
- Percentage
- Grade
- Pass/Fail status
- QR Code support

---

## Screenshots

### Admin Dashboard

![Admin Dashboard](screenshots/admin-dashboard.png)

### Student Management

![Student Management](screenshots/student-management.png)

### Result Card

![Result Card](screenshots/result-card.png)

---

## License

This project is licensed under the **MIT License**.

---

## Author

**Faiq Bin Akbar**

GitHub:  
https://github.com/Faiq-Bin-Akbar

LinkedIn:  
https://www.linkedin.com/in/faiq-bin-akbar-635641341/

---

## Acknowledgments

- Flask Framework
- Bootstrap 5
- Bootstrap Icons
- Chart.js
- QRCode.js
HEAD
# Student Result Management System

A comprehensive web-based **Student Result Management System** built with **Flask** and **Bootstrap 5**. This system allows administrators and teachers to manage classes, students, and academic results efficiently.

---

## Features

### Admin Features
- Dashboard with total teachers, classes, and students
- Add, edit, and delete teachers
- Add, edit, and delete classes
- Add, edit, delete, and search students
- Assign teachers to classes
- View and print student result cards

### Teacher Features
- Dashboard with assigned classes
- Add, edit, and delete students in assigned classes
- View and print student result cards

### Security Features
- Secure Login & Registration
- Password hashing
- Role-based access control
- Session management
- Forgot password with security questions

---

## Technologies Used

- **Backend:** Flask (Python)
- **Database:** SQLite3
- **Frontend:** HTML5, CSS3, Bootstrap 5
- **Libraries:**
  - Flask
  - SQLite3
  - Bootstrap 5
  - Chart.js
  - QRCode.js
  - Bootstrap Icons

---

## Installation

### Prerequisites

- Python 3.8 or higher
- pip

### Steps

### 1. Clone the repository

```bash
git clone https://github.com/Faiq-Bin-Akbar/student-result-management-system.git
cd student-result-management-system
```

### 2. Create a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

### 5. Open in Browser

```
http://127.0.0.1:5000
```

---

## Default Login Credentials

### Admin

**Username**

```
admin
```

**Password**

```
admin
```

### Teacher

- Register as a teacher using the registration page.
- The admin can assign teachers to classes.

---

## Project Structure

```
student-result-management-system/
│
├── app.py
├── student.db
├── requirements.txt
├── .gitignore
├── README.md
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html
│   ├── teacher_dashboard.html
│   ├── classes.html
│   ├── teachers.html
│   ├── students.html
│   ├── add_student.html
│   ├── edit.html
│   ├── edit_class.html
│   ├── edit_teacher.html
│   ├── assign.html
│   ├── print_result.html
│   └── forgot_password.html
│
└── static/
    └── css/
        └── style.css
```

---

## Features in Detail

### Admin Dashboard

- Statistics cards for teachers, classes, and students
- Quick access to all management features

### Teacher Management

- Add new teachers
- Edit teacher information
- Delete teachers
- Assign teachers to classes

### Class Management

- Create classes
- Edit class names
- Assign multiple teachers
- Delete classes

### Student Management

- Add students with marks
- Automatic calculation of:
  - Total Marks
  - Average
  - Percentage
  - Grade
  - Pass/Fail Status
- Edit student records
- Delete students
- Search by name or roll number

### Result Card

- Professional printable design
- Student information
- Subject-wise marks
- Percentage
- Grade
- Pass/Fail status
- QR Code support

---

## Screenshots

> Upload your screenshots inside a folder named **screenshots**.

### Admin Dashboard

![Admin Dashboard](screenshots/admin-dashboard.PNG)

### Student Management

![Student Management](screenshots/student-management.PNG)

### Result Card

![Result Card](screenshots/result-card.PNG)

---

## License

This project is licensed under the **MIT License**.

---

## Author

**Faiq Bin Akbar**

**GitHub:** https://github.com/Faiq-Bin-Akbar

**LinkedIn:** https://www.linkedin.com/in/faiq-bin-akbar-635641341/

---

## Acknowledgments

- Flask Framework
- Bootstrap 5
- Bootstrap Icons
- Chart.js
- QRCode.js
=======
# Student-Management-System
A Flask-based Student Result Management System for managing teachers, classes, students, and printable result cards with role-based authentication.
>>>>>>> fe726dcd84af1c6abbae56767590eabaf58a6c5d

import sqlite3
import hashlib
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, session, url_for, flash, g

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a secure key

# Database connection helper
def get_db():
    """Get database connection."""
    if 'db' not in g:
        g.db = sqlite3.connect('student.db')
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    """Close database connection at end of request."""
    if hasattr(g, 'db'):
        g.db.close()

# Simple password hashing using SHA256 with salt
def hash_password(password):
    """Hash password using SHA256 with salt."""
    salt = os.urandom(16).hex()
    combined = salt + password
    hash_value = hashlib.sha256(combined.encode()).hexdigest()
    return salt + ':' + hash_value

def verify_password(password, stored_hash):
    """Verify password against stored hash."""
    try:
        if ':' in stored_hash:
            salt, hash_value = stored_hash.split(':')
            combined = salt + password
            computed_hash = hashlib.sha256(combined.encode()).hexdigest()
            return computed_hash == hash_value
        return False
    except:
        return False

def init_database():
    """Initialize database - only create tables if they don't exist. Preserve existing data."""
    db_path = 'student.db'
    
    # Check if database already exists
    db_exists = os.path.exists(db_path)
    
    # Create connection
    db = sqlite3.connect(db_path)
    cursor = db.cursor()
    
    # Create users table (if not exists)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'teacher',
            security_answer TEXT
        )
    ''')
    
    # Create classes table (if not exists)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Create teacher_classes table (if not exists)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS teacher_classes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            teacher_id INTEGER NOT NULL,
            class_id INTEGER NOT NULL,
            FOREIGN KEY (teacher_id) REFERENCES users(id),
            FOREIGN KEY (class_id) REFERENCES classes(id),
            UNIQUE(teacher_id, class_id)
        )
    ''')
    
    # Create students table (if not exists)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            roll_number TEXT NOT NULL,
            English INTEGER DEFAULT 0,
            Math INTEGER DEFAULT 0,
            Science INTEGER DEFAULT 0,
            Total INTEGER DEFAULT 0,
            Average REAL DEFAULT 0,
            Percentage REAL DEFAULT 0,
            Grade TEXT,
            Status TEXT,
            FOREIGN KEY (class_id) REFERENCES classes(id)
        )
    ''')
    
    # Only create admin if it doesn't exist
    admin = cursor.execute(
        'SELECT id FROM users WHERE username = ?',
        ('admin',)
    ).fetchone()
    
    if not admin:
        admin_password = hash_password('admin')
        cursor.execute(
            'INSERT INTO users (username, password, role, security_answer) VALUES (?, ?, ?, ?)',
            ('admin', admin_password, 'admin', 'blue')
        )
        print("=" * 50)
        print("Admin user created!")
        print("  Username: admin")
        print("  Password: admin")
        print("=" * 50)
    
    db.commit()
    db.close()
    
    if not db_exists:
        print("=" * 50)
        print("Database initialized successfully!")
        print("=" * 50)
    else:
        print("=" * 50)
        print("Database loaded successfully!")
        print("Existing data preserved.")
        print("=" * 50)

# Initialize database when app starts (preserves existing data)
init_database()

# Helper function to calculate student results
def calculate_result(english, math, science):
    """Calculate total, average, percentage, grade, and status."""
    total = english + math + science
    average = total / 3
    percentage = (total / 300) * 100
    
    # Determine grade
    if percentage >= 90:
        grade = 'A'
    elif percentage >= 80:
        grade = 'B'
    elif percentage >= 70:
        grade = 'C'
    elif percentage >= 60:
        grade = 'D'
    else:
        grade = 'F'
    
    # Determine pass/fail (40% passing in each subject)
    status = 'Pass' if (english >= 40 and math >= 40 and science >= 40) else 'Fail'
    
    return {
        'total': total,
        'average': round(average, 2),
        'percentage': round(percentage, 2),
        'grade': grade,
        'status': status
    }

# Helper function to get class analytics (overall, not filtered)
def get_class_analytics(class_id):
    """Get overall analytics for a class (not filtered by search)."""
    db = get_db()
    
    # Get all students in the class
    all_students = db.execute('''
        SELECT * FROM students WHERE class_id = ?
    ''', (class_id,)).fetchall()
    
    total_students = len(all_students)
    passed = 0
    failed = 0
    
    for s in all_students:
        if s['Status'] == 'Pass':
            passed += 1
        else:
            failed += 1
    
    pass_percentage = round((passed / total_students * 100), 2) if total_students > 0 else 0
    fail_percentage = round((failed / total_students * 100), 2) if total_students > 0 else 0
    
    total_marks = [s['Total'] for s in all_students if s['Total'] is not None]
    avg_marks = round(sum(total_marks) / len(total_marks), 2) if total_marks else 0
    highest_marks = max(total_marks) if total_marks else 0
    lowest_marks = min(total_marks) if total_marks else 0
    
    return {
        'total_students': total_students,
        'passed': passed,
        'failed': failed,
        'pass_percentage': pass_percentage,
        'fail_percentage': fail_percentage,
        'avg_marks': avg_marks,
        'highest_marks': highest_marks,
        'lowest_marks': lowest_marks
    }

# Helper function to check if user is logged in
def is_logged_in():
    """Check if user is logged in."""
    return session.get('user_id') is not None

# Helper function to get current user role
def get_user_role():
    """Get current user role."""
    return session.get('role')

# Helper function to get user ID from session
def get_user_id():
    """Get current user ID from session."""
    return session.get('user_id')

# Helper function to check admin access
def is_admin():
    """Check if current user is admin."""
    return session.get('role') == 'admin'

# Helper function to check teacher access
def is_teacher():
    """Check if current user is teacher."""
    return session.get('role') == 'teacher'

# Authentication required decorator
def login_required(f):
    """Decorator to require login for routes."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Admin required decorator
def admin_required(f):
    """Decorator to require admin role for routes."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        if not is_admin():
            flash('Admin access required', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Teacher required decorator
def teacher_required(f):
    """Decorator to require teacher role for routes."""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_logged_in():
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        if not is_teacher():
            flash('Teacher access required', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ================================
# AUTHENTICATION ROUTES
# ================================

@app.route('/')
def index():
    """Home page - redirect based on role."""
    if not is_logged_in():
        return redirect(url_for('login'))
    
    if is_admin():
        return redirect(url_for('admin_dashboard'))
    else:
        return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication."""
    if is_logged_in():
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        db = get_db()
        
        user = db.execute(
            'SELECT * FROM users WHERE username = ?',
            (username,)
        ).fetchone()
        
        if user and verify_password(password, user['password']):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            flash(f'Welcome back, {username}!', 'success')
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register new user."""
    if is_logged_in():
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        security_answer = request.form.get('security_answer')
        
        db = get_db()
        
        # Check if username already exists
        existing = db.execute(
            'SELECT id FROM users WHERE username = ?',
            (username,)
        ).fetchone()
        
        if existing:
            flash('Username already exists', 'danger')
            return render_template('register.html')
        
        # Insert new user
        hashed_password = hash_password(password)
        db.execute(
            'INSERT INTO users (username, password, role, security_answer) VALUES (?, ?, ?, ?)',
            (username, hashed_password, 'teacher', security_answer)
        )
        db.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    """Forgot password - reset with security question."""
    if request.method == 'POST':
        username = request.form.get('username')
        security_answer = request.form.get('security_answer')
        new_password = request.form.get('new_password')
        
        db = get_db()
        user = db.execute(
            'SELECT id, security_answer FROM users WHERE username = ?',
            (username,)
        ).fetchone()
        
        if user and user['security_answer'] == security_answer:
            hashed_password = hash_password(new_password)
            db.execute(
                'UPDATE users SET password = ? WHERE id = ?',
                (hashed_password, user['id'])
            )
            db.commit()
            flash('Password reset successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Invalid username or security answer', 'danger')
    
    return render_template('forgot_password.html')

@app.route('/logout')
def logout():
    """Logout user."""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

# ================================
# ADMIN DASHBOARD
# ================================

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard showing statistics."""
    db = get_db()
    
    # Get total teachers
    total_teachers = db.execute(
        'SELECT COUNT(*) as count FROM users WHERE role = ?',
        ('teacher',)
    ).fetchone()['count']
    
    # Get total classes
    total_classes = db.execute(
        'SELECT COUNT(*) as count FROM classes'
    ).fetchone()['count']
    
    # Get total students
    total_students = db.execute(
        'SELECT COUNT(*) as count FROM students'
    ).fetchone()['count']
    
    return render_template(
        'admin_dashboard.html',
        total_teachers=total_teachers,
        total_classes=total_classes,
        total_students=total_students,
        username=session.get('username')
    )

# ================================
# TEACHER DASHBOARD
# ================================

@app.route('/dashboard')
@login_required
@teacher_required
def dashboard():
    """Teacher dashboard showing assigned classes."""
    db = get_db()
    user_id = get_user_id()
    
    # Get classes assigned to this teacher
    classes = db.execute('''
        SELECT c.id, c.class_name as name
        FROM classes c
        JOIN teacher_classes tc ON c.id = tc.class_id
        WHERE tc.teacher_id = ?
        ORDER BY c.id ASC
    ''', (user_id,)).fetchall()
    
    return render_template(
        'teacher_dashboard.html',
        classes=classes,
        username=session.get('username')
    )

# ================================
# CLASS MANAGEMENT (ADMIN)
# ================================

@app.route('/classes', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_classes():
    """Manage classes - add and view all classes."""
    db = get_db()
    
    if request.method == 'POST':
        class_name = request.form.get('class_name')
        
        if class_name:
            # Check if class already exists
            existing = db.execute(
                'SELECT id FROM classes WHERE class_name = ?',
                (class_name,)
            ).fetchone()
            
            if existing:
                flash('Class already exists!', 'warning')
            else:
                db.execute(
                    'INSERT INTO classes (class_name) VALUES (?)',
                    (class_name,)
                )
                db.commit()
                flash('Class added successfully!', 'success')
        else:
            flash('Class name is required', 'danger')
        
        return redirect(url_for('manage_classes'))
    
    # Get all classes with their assigned teachers (grouped)
    classes_data = db.execute('''
        SELECT DISTINCT c.id, c.class_name as name
        FROM classes c
        ORDER BY c.id ASC
    ''').fetchall()
    
    classes = []
    for cls in classes_data:
        # Get all teachers assigned to this class
        teachers = db.execute('''
            SELECT u.username
            FROM teacher_classes tc
            JOIN users u ON tc.teacher_id = u.id
            WHERE tc.class_id = ?
        ''', (cls['id'],)).fetchall()
        
        teacher_names = [t['username'] for t in teachers] if teachers else []
        
        classes.append({
            'id': cls['id'],
            'name': cls['name'],
            'teacher_names': teacher_names
        })
    
    return render_template('classes.html', classes=classes)

@app.route('/edit_class/<int:class_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_class(class_id):
    """Edit class name and teacher assignment."""
    db = get_db()
    
    class_data = db.execute(
        'SELECT * FROM classes WHERE id = ?',
        (class_id,)
    ).fetchone()
    
    if not class_data:
        flash('Class not found', 'danger')
        return redirect(url_for('manage_classes'))
    
    # Get all teachers for dropdown
    teachers = db.execute(
        'SELECT id, username FROM users WHERE role = ? ORDER BY username ASC',
        ('teacher',)
    ).fetchall()
    
    # Get currently assigned teacher for this class
    current_teacher = db.execute('''
        SELECT u.id FROM teacher_classes tc
        JOIN users u ON tc.teacher_id = u.id
        WHERE tc.class_id = ?
    ''', (class_id,)).fetchone()
    
    current_teacher_id = current_teacher['id'] if current_teacher else None
    
    if request.method == 'POST':
        class_name = request.form.get('class_name')
        teacher_id = request.form.get('teacher_id')
        
        if class_name:
            # Check if class name already exists (except this class)
            existing = db.execute(
                'SELECT id FROM classes WHERE class_name = ? AND id != ?',
                (class_name, class_id)
            ).fetchone()
            
            if existing:
                flash('Class name already exists!', 'warning')
            else:
                # Update class name
                db.execute(
                    'UPDATE classes SET class_name = ? WHERE id = ?',
                    (class_name, class_id)
                )
                
                # Update teacher assignment
                # Remove existing assignment
                db.execute('DELETE FROM teacher_classes WHERE class_id = ?', (class_id,))
                
                # Add new assignment if teacher_id is provided
                if teacher_id and teacher_id != '':
                    # Check if teacher is already assigned to another class
                    existing_assignment = db.execute(
                        'SELECT id FROM teacher_classes WHERE teacher_id = ?',
                        (teacher_id,)
                    ).fetchone()
                    
                    if existing_assignment:
                        # Remove existing assignment first
                        db.execute('DELETE FROM teacher_classes WHERE teacher_id = ?', (teacher_id,))
                    
                    # Add new assignment
                    db.execute(
                        'INSERT INTO teacher_classes (teacher_id, class_id) VALUES (?, ?)',
                        (teacher_id, class_id)
                    )
                
                db.commit()
                flash('Class updated successfully!', 'success')
            return redirect(url_for('manage_classes'))
        else:
            flash('Class name is required', 'danger')
    
    return render_template(
        'edit_class.html',
        class_data=class_data,
        teachers=teachers,
        current_teacher_id=current_teacher_id
    )

@app.route('/delete_class/<int:class_id>', methods=['POST'])
@login_required
@admin_required
def delete_class(class_id):
    """Delete a class and its related data."""
    db = get_db()
    
    # Delete teacher_classes related to this class
    db.execute('DELETE FROM teacher_classes WHERE class_id = ?', (class_id,))
    
    # Delete students in this class
    db.execute('DELETE FROM students WHERE class_id = ?', (class_id,))
    
    # Delete the class
    db.execute('DELETE FROM classes WHERE id = ?', (class_id,))
    db.commit()
    
    flash('Class deleted successfully!', 'success')
    return redirect(url_for('manage_classes'))

@app.route('/admin/class/<int:class_id>/students')
@login_required
@admin_required
def admin_view_class_students(class_id):
    """View students in a specific class (admin view) with search."""
    db = get_db()
    
    class_data = db.execute(
        'SELECT * FROM classes WHERE id = ?',
        (class_id,)
    ).fetchone()
    
    if not class_data:
        flash('Class not found', 'danger')
        return redirect(url_for('manage_classes'))
    
    # Get search parameter
    search = request.args.get('search', '').strip()
    
    # Get filtered students for display
    if search:
        students = db.execute('''
            SELECT * FROM students 
            WHERE class_id = ? 
            AND (LOWER(student_name) LIKE LOWER(?) OR LOWER(roll_number) LIKE LOWER(?))
            ORDER BY id ASC
        ''', (class_id, f'%{search}%', f'%{search}%')).fetchall()
    else:
        students = db.execute('''
            SELECT * FROM students WHERE class_id = ?
            ORDER BY id ASC
        ''', (class_id,)).fetchall()
    
    # Get overall analytics (not filtered by search)
    analytics = get_class_analytics(class_id)
    
    return render_template(
        'students.html',
        students=students,
        class_name=class_data['class_name'],
        class_id=class_id,
        analytics=analytics,
        username=session.get('username'),
        role=session.get('role'),
        search=search,
        page=1,
        total_pages=1
    )

# ================================
# TEACHER MANAGEMENT (ADMIN)
# ================================

@app.route('/teachers', methods=['GET', 'POST'])
@login_required
@admin_required
def manage_teachers():
    """Manage teachers - add and view all teachers."""
    db = get_db()
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username and password:
            # Check if username exists
            existing = db.execute(
                'SELECT id FROM users WHERE username = ?',
                (username,)
            ).fetchone()
            
            if existing:
                flash('Username already exists', 'danger')
                return redirect(url_for('manage_teachers'))
            
            # Add teacher with default security answer
            hashed_password = hash_password(password)
            db.execute(
                'INSERT INTO users (username, password, role, security_answer) VALUES (?, ?, ?, ?)',
                (username, hashed_password, 'teacher', 'default_answer')
            )
            db.commit()
            flash('Teacher added successfully!', 'success')
        else:
            flash('Username and password are required', 'danger')
        
        return redirect(url_for('manage_teachers'))
    
    # Get all teachers with their assigned class - ORDER BY id ASC
    teachers = db.execute('''
        SELECT u.id, u.username,
               COALESCE(c.class_name, 'Not Assigned') as class_name
        FROM users u
        LEFT JOIN teacher_classes tc ON u.id = tc.teacher_id
        LEFT JOIN classes c ON tc.class_id = c.id
        WHERE u.role = 'teacher'
        ORDER BY u.id ASC
    ''').fetchall()
    
    return render_template('teachers.html', teachers=teachers)

@app.route('/edit_teacher/<int:teacher_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_teacher(teacher_id):
    """Edit teacher details including username, password, and class assignment."""
    db = get_db()
    
    teacher = db.execute(
        'SELECT * FROM users WHERE id = ? AND role = ?',
        (teacher_id, 'teacher')
    ).fetchone()
    
    if not teacher:
        flash('Teacher not found', 'danger')
        return redirect(url_for('manage_teachers'))
    
    # Get all classes for the dropdown
    all_classes = db.execute(
        'SELECT id, class_name FROM classes ORDER BY class_name ASC'
    ).fetchall()
    
    # Get currently assigned class for this teacher
    current_assignment = db.execute('''
        SELECT class_id FROM teacher_classes WHERE teacher_id = ?
    ''', (teacher_id,)).fetchone()
    
    current_class_id = current_assignment['class_id'] if current_assignment else None
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        class_id = request.form.get('class_id')
        
        if username:
            # Check if username exists (except this teacher)
            existing = db.execute(
                'SELECT id FROM users WHERE username = ? AND id != ?',
                (username, teacher_id)
            ).fetchone()
            
            if existing:
                flash('Username already exists', 'danger')
            else:
                # Update username
                db.execute(
                    'UPDATE users SET username = ? WHERE id = ?',
                    (username, teacher_id)
                )
                
                # Update password if provided
                if password and password.strip():
                    hashed_password = hash_password(password)
                    db.execute(
                        'UPDATE users SET password = ? WHERE id = ?',
                        (hashed_password, teacher_id)
                    )
                    flash('Password updated successfully!', 'success')
                
                # Update class assignment
                # Remove existing assignment
                db.execute('DELETE FROM teacher_classes WHERE teacher_id = ?', (teacher_id,))
                
                # Add new assignment if class_id is provided
                if class_id and class_id != '':
                    db.execute(
                        'INSERT INTO teacher_classes (teacher_id, class_id) VALUES (?, ?)',
                        (teacher_id, class_id)
                    )
                
                db.commit()
                flash('Teacher updated successfully!', 'success')
                return redirect(url_for('manage_teachers'))
        else:
            flash('Username is required', 'danger')
    
    return render_template(
        'edit_teacher.html',
        teacher=teacher,
        all_classes=all_classes,
        current_class_id=current_class_id
    )

@app.route('/delete_teacher/<int:teacher_id>', methods=['POST'])
@login_required
@admin_required
def delete_teacher(teacher_id):
    """Delete a teacher."""
    db = get_db()
    
    # First check if teacher exists
    teacher = db.execute(
        'SELECT id FROM users WHERE id = ? AND role = ?',
        (teacher_id, 'teacher')
    ).fetchone()
    
    if not teacher:
        flash('Teacher not found', 'danger')
        return redirect(url_for('manage_teachers'))
    
    # Delete teacher_classes assignments
    db.execute('DELETE FROM teacher_classes WHERE teacher_id = ?', (teacher_id,))
    
    # Delete the teacher
    db.execute('DELETE FROM users WHERE id = ? AND role = ?', (teacher_id, 'teacher'))
    db.commit()
    
    flash('Teacher deleted successfully!', 'success')
    return redirect(url_for('manage_teachers'))

# ================================
# ASSIGNMENT MANAGEMENT (ADMIN)
# ================================

@app.route('/assign', methods=['GET', 'POST'])
@login_required
@admin_required
def assign_classes():
    """Assign teachers to classes."""
    db = get_db()
    
    if request.method == 'POST':
        teacher_id = request.form.get('teacher')
        class_id = request.form.get('class')
        
        if teacher_id and class_id:
            # Check if assignment already exists
            existing = db.execute(
                'SELECT id FROM teacher_classes WHERE teacher_id = ? AND class_id = ?',
                (teacher_id, class_id)
            ).fetchone()
            
            if existing:
                flash('This class is already assigned to this teacher', 'warning')
            else:
                db.execute(
                    'INSERT INTO teacher_classes (teacher_id, class_id) VALUES (?, ?)',
                    (teacher_id, class_id)
                )
                db.commit()
                flash('Class assigned successfully!', 'success')
        else:
            flash('Please select both teacher and class', 'danger')
        
        return redirect(url_for('assign_classes'))
    
    # Get all teachers - ORDER BY username
    teachers = db.execute(
        'SELECT id, username FROM users WHERE role = ? ORDER BY username ASC',
        ('teacher',)
    ).fetchall()
    
    # Get all classes - ORDER BY class_name
    classes = db.execute(
        'SELECT id, class_name as name FROM classes ORDER BY class_name ASC'
    ).fetchall()
    
    # Get current assignments
    assignments = db.execute('''
        SELECT tc.id, u.username, c.class_name as name
        FROM teacher_classes tc
        JOIN users u ON tc.teacher_id = u.id
        JOIN classes c ON tc.class_id = c.id
        ORDER BY u.username ASC
    ''').fetchall()
    
    return render_template(
        'assign.html',
        teachers=teachers,
        classes=classes,
        assignments=assignments
    )

@app.route('/delete_assignment/<int:assignment_id>', methods=['POST'])
@login_required
@admin_required
def delete_assignment(assignment_id):
    """Delete a class assignment."""
    db = get_db()
    db.execute('DELETE FROM teacher_classes WHERE id = ?', (assignment_id,))
    db.commit()
    flash('Assignment removed successfully!', 'success')
    return redirect(url_for('assign_classes'))

# ================================
# STUDENT MANAGEMENT (TEACHER)
# ================================

@app.route('/teacher/class/<int:class_id>')
@login_required
@teacher_required
def select_class(class_id):
    """View students in a class (teacher view) with search."""
    db = get_db()
    user_id = get_user_id()
    
    # Verify teacher is assigned to this class
    assignment = db.execute(
        'SELECT id FROM teacher_classes WHERE teacher_id = ? AND class_id = ?',
        (user_id, class_id)
    ).fetchone()
    
    if not assignment:
        flash('You are not authorized to view this class', 'danger')
        return redirect(url_for('dashboard'))
    
    class_data = db.execute(
        'SELECT * FROM classes WHERE id = ?',
        (class_id,)
    ).fetchone()
    
    # Get search parameter
    search = request.args.get('search', '').strip()
    
    # Get filtered students for display
    if search:
        students = db.execute('''
            SELECT * FROM students 
            WHERE class_id = ? 
            AND (LOWER(student_name) LIKE LOWER(?) OR LOWER(roll_number) LIKE LOWER(?))
            ORDER BY id ASC
        ''', (class_id, f'%{search}%', f'%{search}%')).fetchall()
    else:
        students = db.execute('''
            SELECT * FROM students WHERE class_id = ?
            ORDER BY id ASC
        ''', (class_id,)).fetchall()
    
    # Get overall analytics (not filtered by search)
    analytics = get_class_analytics(class_id)
    
    return render_template(
        'teacher_class.html',
        students=students,
        class_name=class_data['class_name'],
        class_id=class_id,
        analytics=analytics,
        username=session.get('username'),
        search=search
    )

@app.route('/teacher/class/<int:class_id>/add_student', methods=['GET', 'POST'])
@login_required
@teacher_required
def teacher_add_student(class_id):
    """Add student to a class (teacher view)."""
    db = get_db()
    user_id = get_user_id()
    
    # Verify teacher is assigned to this class
    assignment = db.execute(
        'SELECT id FROM teacher_classes WHERE teacher_id = ? AND class_id = ?',
        (user_id, class_id)
    ).fetchone()
    
    if not assignment:
        flash('You are not authorized to add students to this class', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        student_name = request.form.get('student_name')
        roll_number = request.form.get('roll_number')
        english = int(request.form.get('english', 0))
        math = int(request.form.get('math', 0))
        science = int(request.form.get('science', 0))
        
        # Calculate results
        result = calculate_result(english, math, science)
        
        db.execute('''
            INSERT INTO students 
            (class_id, student_name, roll_number, English, Math, Science, 
             Total, Average, Percentage, Grade, Status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            class_id, student_name, roll_number, english, math, science,
            result['total'], result['average'], result['percentage'],
            result['grade'], result['status']
        ))
        db.commit()
        
        flash('Student added successfully!', 'success')
        return redirect(url_for('select_class', class_id=class_id))
    
    return render_template('add_student.html', username=session.get('username'))

# ================================
# STUDENT MANAGEMENT (GENERAL)
# ================================

@app.route('/edit/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    """Edit student details."""
    db = get_db()
    
    student = db.execute(
        'SELECT * FROM students WHERE id = ?',
        (student_id,)
    ).fetchone()
    
    if not student:
        flash('Student not found', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check authorization
    if is_teacher():
        user_id = get_user_id()
        assignment = db.execute(
            'SELECT id FROM teacher_classes WHERE teacher_id = ? AND class_id = ?',
            (user_id, student['class_id'])
        ).fetchone()
        
        if not assignment:
            flash('You are not authorized to edit this student', 'danger')
            return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        student_name = request.form.get('student_name')
        roll_number = request.form.get('roll_number')
        english = int(request.form.get('english', 0))
        math = int(request.form.get('math', 0))
        science = int(request.form.get('science', 0))
        
        # Calculate results
        result = calculate_result(english, math, science)
        
        db.execute('''
            UPDATE students SET
                student_name = ?,
                roll_number = ?,
                English = ?,
                Math = ?,
                Science = ?,
                Total = ?,
                Average = ?,
                Percentage = ?,
                Grade = ?,
                Status = ?
            WHERE id = ?
        ''', (
            student_name, roll_number, english, math, science,
            result['total'], result['average'], result['percentage'],
            result['grade'], result['status'], student_id
        ))
        db.commit()
        
        flash('Student updated successfully!', 'success')
        
        # Redirect based on role
        if is_admin():
            return redirect(url_for('admin_view_class_students', class_id=student['class_id']))
        else:
            return redirect(url_for('select_class', class_id=student['class_id']))
    
    return render_template('edit.html', student=student)

@app.route('/delete/<int:student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    """Delete a student."""
    db = get_db()
    
    student = db.execute(
        'SELECT class_id FROM students WHERE id = ?',
        (student_id,)
    ).fetchone()
    
    if not student:
        flash('Student not found', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check authorization
    if is_teacher():
        user_id = get_user_id()
        assignment = db.execute(
            'SELECT id FROM teacher_classes WHERE teacher_id = ? AND class_id = ?',
            (user_id, student['class_id'])
        ).fetchone()
        
        if not assignment:
            flash('You are not authorized to delete this student', 'danger')
            return redirect(url_for('dashboard'))
    
    db.execute('DELETE FROM students WHERE id = ?', (student_id,))
    db.commit()
    
    flash('Student deleted successfully!', 'success')
    
    # Redirect based on role
    if is_admin():
        return redirect(url_for('admin_view_class_students', class_id=student['class_id']))
    else:
        return redirect(url_for('select_class', class_id=student['class_id']))

@app.route('/print_result/<int:student_id>')
@login_required
def print_result(student_id):
    """Generate printable result card."""
    db = get_db()
    
    student = db.execute(
        'SELECT * FROM students WHERE id = ?',
        (student_id,)
    ).fetchone()
    
    if not student:
        flash('Student not found', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check authorization
    if is_teacher():
        user_id = get_user_id()
        assignment = db.execute(
            'SELECT id FROM teacher_classes WHERE teacher_id = ? AND class_id = ?',
            (user_id, student['class_id'])
        ).fetchone()
        
        if not assignment:
            flash('You are not authorized to view this student', 'danger')
            return redirect(url_for('dashboard'))
    
    # Get class and teacher info
    class_data = db.execute(
        'SELECT class_name FROM classes WHERE id = ?',
        (student['class_id'],)
    ).fetchone()
    
    teacher_data = db.execute('''
        SELECT u.username 
        FROM teacher_classes tc
        JOIN users u ON tc.teacher_id = u.id
        WHERE tc.class_id = ?
    ''', (student['class_id'],)).fetchone()
    
    class_name = class_data['class_name'] if class_data else 'N/A'
    teacher_name = teacher_data['username'] if teacher_data else 'Not Assigned'
    today_date = datetime.now().strftime('%B %d, %Y')
    
    return render_template(
        'print_result.html',
        student=student,
        class_name=class_name,
        teacher_name=teacher_name,
        today_date=today_date
    )

# ================================
# STUDENT LIST (ADMIN VIEW)
# ================================

@app.route('/students')
@login_required
@admin_required
def view_all_students():
    """View all students (admin view) with search."""
    db = get_db()
    
    # Get search parameter
    search = request.args.get('search', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    offset = (page - 1) * per_page
    
    # Build query with search (case-insensitive)
    if search:
        students = db.execute('''
            SELECT s.*, c.class_name as name
            FROM students s
            JOIN classes c ON s.class_id = c.id
            WHERE LOWER(s.student_name) LIKE LOWER(?) OR LOWER(s.roll_number) LIKE LOWER(?)
            ORDER BY s.id ASC
            LIMIT ? OFFSET ?
        ''', (f'%{search}%', f'%{search}%', per_page, offset)).fetchall()
        
        total_count = db.execute('''
            SELECT COUNT(*) as count
            FROM students s
            WHERE LOWER(s.student_name) LIKE LOWER(?) OR LOWER(s.roll_number) LIKE LOWER(?)
        ''', (f'%{search}%', f'%{search}%')).fetchone()['count']
    else:
        students = db.execute('''
            SELECT s.*, c.class_name as name
            FROM students s
            JOIN classes c ON s.class_id = c.id
            ORDER BY s.id ASC
            LIMIT ? OFFSET ?
        ''', (per_page, offset)).fetchall()
        
        total_count = db.execute('SELECT COUNT(*) as count FROM students').fetchone()['count']
    
    total_pages = (total_count + per_page - 1) // per_page
    
    # Calculate analytics for all students
    all_students = db.execute('SELECT * FROM students ORDER BY id ASC').fetchall()
    total_students = len(all_students)
    passed = 0
    failed = 0
    
    for s in all_students:
        if s['Status'] == 'Pass':
            passed += 1
        else:
            failed += 1
    
    pass_percentage = round((passed / total_students * 100), 2) if total_students > 0 else 0
    fail_percentage = round((failed / total_students * 100), 2) if total_students > 0 else 0
    
    total_marks = [s['Total'] for s in all_students if s['Total'] is not None]
    avg_marks = round(sum(total_marks) / len(total_marks), 2) if total_marks else 0
    highest_marks = max(total_marks) if total_marks else 0
    lowest_marks = min(total_marks) if total_marks else 0
    
    analytics = {
        'total_students': total_students,
        'passed': passed,
        'failed': failed,
        'pass_percentage': pass_percentage,
        'fail_percentage': fail_percentage,
        'avg_marks': avg_marks,
        'highest_marks': highest_marks,
        'lowest_marks': lowest_marks
    }
    
    return render_template(
        'students.html',
        students=students,
        search=search,
        page=page,
        total_pages=total_pages,
        username=session.get('username'),
        role=session.get('role'),
        analytics=analytics,
        class_name=None,
        class_id=None
    )

# ================================
# MAIN
# ================================

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
from flask import Flask, render_template, request, redirect, url_for, session, flash
import hashlib
import os
import sqlite3
from datetime import datetime
# Load environment variables from .env file if it exists
#MYSQL Database Configuration

# Try to import MySQL, fallback to SQLite if not available
try:
    import mysql.connector
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

app = Flask(__name__)
app.secret_key = 'chandigarh_university_leave_system'

# Database Configuration
USE_MYSQL = MYSQL_AVAILABLE and os.getenv('USE_MYSQL', 'false').lower() == 'true'

if USE_MYSQL:
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'chandigarh_leave_system'),
        'port': int(os.getenv('DB_PORT', 3306))
    }

def get_db_connection():
    # Get database connection - MySQL or SQLite
    # MySQL
    # this is a MySQL connection
    # it uses the mysql.connector module
    if USE_MYSQL:
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            return conn, 'mysql'
        except mysql.connector.Error as err:
            print(f"MySQL connection error: {err}")
            print("Falling back to SQLite...")
            # Fall back to SQLite
            conn = sqlite3.connect('leave_system.db')
            return conn, 'sqlite'
    else:
        conn = sqlite3.connect('leave_system.db')
        return conn, 'sqlite'

def init_db():
    """Initialize database - works with both MySQL and SQLite"""
    conn, db_type = get_db_connection()
    if not conn:
        print("Failed to connect to any database")
        return
    
    cursor = conn.cursor()
    
    if db_type == 'mysql':
        # MySQL syntax
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL,
                role ENUM('teacher', 'student') NOT NULL,
                department VARCHAR(100),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leave_applications (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                leave_type VARCHAR(50) NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                reason TEXT NOT NULL,
                status ENUM('pending', 'approved', 'rejected') DEFAULT 'pending',
                applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reviewed_by INT,
                review_date TIMESTAMP NULL,
                comments TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
                FOREIGN KEY (reviewed_by) REFERENCES users (id) ON DELETE SET NULL
            )
        ''')
    else:
        # SQLite syntax
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('teacher', 'student')),
                department TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leave_applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                leave_type TEXT NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                reason TEXT NOT NULL,
                status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
                applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reviewed_by INTEGER,
                review_date TIMESTAMP,
                comments TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (reviewed_by) REFERENCES users (id)
            )
        ''')
    
    conn.commit()
    cursor.close()
    conn.close()
    print(f"Database initialized successfully using {db_type.upper()}")

def add_sample_users():
    """Add sample users for testing"""
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    
    # Sample users
    users = [
        ('teacher1', 'password123', 'Dr. Rajesh Kumar', 'rajesh.kumar@cu.edu.in', 'teacher', 'Computer Science'),
        ('teacher2', 'password123', 'Prof. Priya Sharma', 'priya.sharma@cu.edu.in', 'teacher', 'Electronics'),
        ('student1', 'password123', 'Amit Singh', 'amit.singh@student.cu.edu.in', 'student', 'Computer Science'),
        ('student2', 'password123', 'Neha Gupta', 'neha.gupta@student.cu.edu.in', 'student', 'Electronics'),
        ('student3', 'password123', 'Rohit Verma', 'rohit.verma@student.cu.edu.in', 'student', 'Computer Science'),
    ]
    
    placeholder = '%s' if db_type == 'mysql' else '?'
    
    for username, password, name, email, role, department in users:
        try:
            hashed_password = hash_password(password)
            cursor.execute(f'''INSERT INTO users (username, password, name, email, role, department)
                             VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})''',
                          (username, hashed_password, name, email, role, department))
        except Exception:
            pass  # User already exists
    
    conn.commit()
    cursor.close()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])
        
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        
        placeholder = '%s' if db_type == 'mysql' else '?'
        cursor.execute(f'SELECT id, name, role FROM users WHERE username = {placeholder} AND password = {placeholder}', 
                      (username, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['name'] = user[1]
            session['role'] = user[2]
            
            if user[2] == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid credentials')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])
        name = request.form['name']
        email = request.form['email']
        role = request.form['role']
        department = request.form['department']
        
        # Allow both student and teacher registration
        
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        
        placeholder = '%s' if db_type == 'mysql' else '?'
        
        try:
            cursor.execute(f'''INSERT INTO users (username, password, name, email, role, department)
                             VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})''',
                          (username, password, name, email, role, department))
            conn.commit()
            flash('Registration successful! Please login.')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Username already exists')
        finally:
            cursor.close()
            conn.close()
    
    return render_template('register.html')

@app.route('/student_dashboard')
def student_dashboard():
    if 'user_id' not in session or session['role'] != 'student':
        return redirect(url_for('login'))
    
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    
    placeholder = '%s' if db_type == 'mysql' else '?'
    cursor.execute(f'''SELECT id, leave_type, start_date, end_date, reason, status, applied_date
                     FROM leave_applications WHERE user_id = {placeholder} ORDER BY applied_date DESC''',
                  (session['user_id'],))
    applications = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('student_dashboard.html', applications=applications)

@app.route('/teacher_dashboard')
def teacher_dashboard():
    if 'user_id' not in session or session['role'] != 'teacher':
        return redirect(url_for('login'))
    
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''SELECT la.id, u.name, la.leave_type, la.start_date, la.end_date, 
                            la.reason, la.status, la.applied_date
                     FROM leave_applications la
                     JOIN users u ON la.user_id = u.id
                     WHERE u.role = 'student'
                     ORDER BY la.applied_date DESC''')
    applications = cursor.fetchall()
    cursor.close()
    conn.close()
    
    return render_template('teacher_dashboard.html', applications=applications)

@app.route('/apply_leave', methods=['GET', 'POST'])
def apply_leave():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        leave_type = request.form['leave_type']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        reason = request.form['reason']
        
        conn, db_type = get_db_connection()
        cursor = conn.cursor()
        
        placeholder = '%s' if db_type == 'mysql' else '?'
        cursor.execute(f'''INSERT INTO leave_applications (user_id, leave_type, start_date, end_date, reason)
                         VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})''',
                      (session['user_id'], leave_type, start_date, end_date, reason))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Leave application submitted successfully!')
        return redirect(url_for('student_dashboard'))
    
    return render_template('apply_leave.html')

@app.route('/review_leave/<int:leave_id>/<action>')
def review_leave(leave_id, action):
    if 'user_id' not in session or session['role'] != 'teacher':
        return redirect(url_for('login'))
    
    if action not in ['approve', 'reject']:
        flash('Invalid action')
        return redirect(url_for('teacher_dashboard'))
    
    status = 'approved' if action == 'approve' else 'rejected'
    
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    
    placeholder = '%s' if db_type == 'mysql' else '?'
    if db_type == 'mysql':
        cursor.execute(f'''UPDATE leave_applications 
                         SET status = {placeholder}, reviewed_by = {placeholder}, review_date = NOW()
                         WHERE id = {placeholder}''',
                      (status, session['user_id'], leave_id))
    else:
        cursor.execute(f'''UPDATE leave_applications 
                         SET status = {placeholder}, reviewed_by = {placeholder}, review_date = CURRENT_TIMESTAMP
                         WHERE id = {placeholder}''',
                      (status, session['user_id'], leave_id))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash(f'Leave application {status}!')
    return redirect(url_for('teacher_dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    add_sample_users()  # Add sample users for testing
    app.run(debug=True, port=5002)  # Use port 5002 to avoid conflicts
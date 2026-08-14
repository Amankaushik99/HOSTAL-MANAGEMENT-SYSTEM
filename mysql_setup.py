import mysql.connector
import hashlib
import os
from datetime import datetime
# Load environment variables from .env file if it exists

# MySQL Database Configuration
# this configuration can be set using environment variables or defaults will be used
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'chandigarh_leave_system'),
    'port': int(os.getenv('DB_PORT', 3306))
}
# Load environment variables from .env file if it exists

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()
# this function hashes the password using SHA-256 for secure storage in the database.
def create_database():
    """Create the database and tables"""
    try:
        # Connect without specifying database first
        conn = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            port=DB_CONFIG['port']
        )
        cursor = conn.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        
        # Users table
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
        
        # Leave applications table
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
        # this table will store the leave applications submitted by users (teachers and students). It includes fields for leave type, start and end dates, reason, status, and review information.
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Database and tables created successfully!")
        return True
        
    except mysql.connector.Error as err:
        print(f"❌ Database creation error: {err}")
        return False

def add_teacher(username, password, name, email, department):
    """Add a teacher to the database"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        hashed_password = hash_password(password)
        
        cursor.execute('''INSERT INTO users (username, password, name, email, role, department)
                         VALUES (%s, %s, %s, %s, 'teacher', %s)''',
                      (username, hashed_password, name, email, department))
        
        conn.commit()
        cursor.close()
        conn.close()
        print(f"✅ Teacher '{name}' added successfully!")
        return True
        
    except mysql.connector.IntegrityError:
        print(f"❌ Username '{username}' already exists!")
        return False
    except mysql.connector.Error as err:
        print(f"❌ Error adding teacher: {err}")
        return False

def add_sample_data():
    """Add sample teachers and students"""
    print("\n📝 Adding sample data...")
    
    # Sample teachers
    teachers = [
        ('teacher1', 'password123', 'Dr. Rajesh Kumar', 'rajesh.kumar@cu.edu.in', 'Computer Science'),
        ('teacher2', 'password123', 'Prof. Priya Sharma', 'priya.sharma@cu.edu.in', 'Electronics'),
        ('teacher3', 'password123', 'Dr. Amit Singh', 'amit.singh@cu.edu.in', 'Mechanical'),
    ]
    
    for username, password, name, email, department in teachers:
        add_teacher(username, password, name, email, department)
    
    # Sample students
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        students = [
            ('student1', 'password123', 'Rohit Verma', 'rohit.verma@student.cu.edu.in', 'Computer Science'),
            ('student2', 'password123', 'Neha Gupta', 'neha.gupta@student.cu.edu.in', 'Electronics'),
            ('student3', 'password123', 'Arjun Patel', 'arjun.patel@student.cu.edu.in', 'Mechanical'),
        ]
        
        for username, password, name, email, department in students:
            hashed_password = hash_password(password)
            try:
                cursor.execute('''INSERT INTO users (username, password, name, email, role, department)
                                 VALUES (%s, %s, %s, %s, 'student', %s)''',
                              (username, hashed_password, name, email, department))
                print(f"✅ Student '{name}' added successfully!")
            except mysql.connector.IntegrityError:
                print(f"❌ Student username '{username}' already exists!")
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as err:
        print(f"❌ Error adding students: {err}")

def list_users():
    """List all users in the database"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, username, name, email, role, department FROM users ORDER BY role, name')
        users = cursor.fetchall()
        
        print("\n👥 Current Users:")
        print("-" * 80)
        print(f"{'ID':<3} {'Username':<12} {'Name':<20} {'Email':<30} {'Role':<8} {'Department'}")
        print("-" * 80)
        
        for user in users:
            print(f"{user[0]:<3} {user[1]:<12} {user[2]:<20} {user[3]:<30} {user[4]:<8} {user[5]}")
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as err:
        print(f"❌ Error listing users: {err}")

def main():
    print("🏫 Chandigarh University Leave Management System - MySQL Setup")
    print("=" * 65)
    
    while True:
        print("\n📋 Options:")
        print("1. Create database and tables")
        print("2. Add a teacher")
        print("3. Add sample data (teachers and students)")
        print("4. List all users")
        print("5. Exit")
        
        choice = input("\n🔢 Enter your choice (1-5): ").strip()
        
        if choice == '1':
            create_database()
            
        elif choice == '2':
            print("\n👨‍🏫 Add New Teacher:")
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            name = input("Full Name: ").strip()
            email = input("Email: ").strip()
            
            print("\n📚 Available Departments:")
            departments = [
                "Computer Science", "Electronics", "Mechanical", "Civil",
                "Business Administration", "Arts", "Science"
            ]
            for i, dept in enumerate(departments, 1):
                print(f"{i}. {dept}")
            
            dept_choice = input("\nSelect department (1-7): ").strip()
            try:
                department = departments[int(dept_choice) - 1]
                add_teacher(username, password, name, email, department)
            except (ValueError, IndexError):
                print("❌ Invalid department selection!")
                
        elif choice == '3':
            add_sample_data()
            
        elif choice == '4':
            list_users()
            
        elif choice == '5':
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == '__main__':
    main()
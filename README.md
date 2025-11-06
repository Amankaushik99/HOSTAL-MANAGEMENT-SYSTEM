# Chandigarh University Leave Management System

A web-based leave management system built with Python Flask and MySQL for Chandigarh University teachers and students.

## 🚀 Features

### For Students:
- Register and login to the system
- Apply for different types of leave (Sick, Casual, Emergency, Medical, Personal, Study)
- View all submitted leave applications
- Track application status (Pending, Approved, Rejected)

### For Teachers:
- Login to review student leave applications (Teachers are added by administrators only)
- Approve or reject leave requests
- View all student applications with detailed information
- Track review history

## 📋 Prerequisites

- Python 3.7+
- MySQL Server 5.7+ or MySQL 8.0+
- pip (Python package manager)

## 🛠️ Installation and Setup

### 1. Install MySQL Server
Make sure MySQL is installed and running on your system.

### 2. Clone/Download the Project
```bash
# Download the project files to your local machine
```

### 3. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Database
Edit the database configuration in `config.py` or set environment variables:

```bash
# Environment Variables (Optional)
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_mysql_password
export DB_NAME=chandigarh_leave_system
export DB_PORT=3306
```

### 5. Setup Database and Add Teachers
```bash
python mysql_setup.py
```

This will:
- Create the database and tables
- Allow you to add teachers (only administrators can do this)
- Add sample data for testing

### 6. Run the Application
```bash
python app.py
```

### 7. Access the Application
Open your web browser and go to `http://localhost:5000`

## 👥 User Management

### Adding Teachers
Teachers cannot register themselves. Only administrators can add teachers using:
```bash
python mysql_setup.py
```
Then select option 2 to add a new teacher.

### Student Registration
Students can register themselves through the web interface at `/register`

## 🔐 Sample Login Credentials

After running the setup script with sample data:

**Teachers:**
- Username: `teacher1`, Password: `password123`
- Username: `teacher2`, Password: `password123`
- Username: `teacher3`, Password: `password123`

**Students:**
- Username: `student1`, Password: `password123`
- Username: `student2`, Password: `password123`
- Username: `student3`, Password: `password123`

## 🗄️ Database Schema

### Users Table
- id (Primary Key)
- username (Unique)
- password (Hashed)
- name
- email
- role (teacher/student)
- department
- created_at

### Leave Applications Table
- id (Primary Key)
- user_id (Foreign Key)
- leave_type
- start_date
- end_date
- reason
- status (pending/approved/rejected)
- applied_date
- reviewed_by (Foreign Key)
- review_date
- comments

## 🔧 Configuration

### Database Configuration
Edit `config.py` to change database settings:

```python
class Config:
    DB_HOST = 'localhost'
    DB_USER = 'root'
    DB_PASSWORD = 'your_password'
    DB_NAME = 'chandigarh_leave_system'
    DB_PORT = 3306
```

### Environment Variables
You can also use environment variables:
- `DB_HOST` - MySQL host (default: localhost)
- `DB_USER` - MySQL username (default: root)
- `DB_PASSWORD` - MySQL password (default: empty)
- `DB_NAME` - Database name (default: chandigarh_leave_system)
- `DB_PORT` - MySQL port (default: 3306)

## 📱 Usage

1. **Setup:** Run `mysql_setup.py` to create database and add teachers
2. **Student Registration:** Students register at `/register`
3. **Login:** Use credentials to access role-specific dashboards
4. **Apply for Leave:** Students fill out leave application forms
5. **Review Applications:** Teachers approve/reject student requests
6. **Track Status:** Students monitor their application status

## 🛡️ Security Features

- Password hashing using SHA-256
- Session management
- Role-based access control
- SQL injection prevention with parameterized queries
- Restricted teacher registration (admin-only)

## 🔧 Technology Stack

- **Backend:** Python Flask
- **Database:** MySQL
- **Frontend:** HTML, CSS, Bootstrap 5, Font Awesome
- **Authentication:** Session-based with password hashing

## 🚨 Important Notes

- **Teacher Registration:** Teachers cannot register themselves. They must be added by administrators using the `mysql_setup.py` script.
- **Database:** Make sure MySQL server is running before starting the application.
- **Security:** Change default passwords in production environment.
- **Backup:** Regular database backups are recommended.

## 📞 Support

For technical support or questions about the system, contact the system administrator.
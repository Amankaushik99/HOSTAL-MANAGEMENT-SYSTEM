# Database Configuration for Chandigarh University Leave Management System
# this is a configuration file for the Chandigarh University Leave Management System. It contains settings for Flask and MySQL database connection.
import os

class Config:
    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'chandigarh_university_leave_system'
    
    # MySQL Database Configuration
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'
    DB_USER = os.environ.get('DB_USER') or 'root'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or ''
    DB_NAME = os.environ.get('DB_NAME') or 'chandigarh_leave_system'
    DB_PORT = int(os.environ.get('DB_PORT') or 3306)
    
    @staticmethod
    def get_db_config():
        return {
            'host': Config.DB_HOST,
            'user': Config.DB_USER,
            'password': Config.DB_PASSWORD,
            'database': Config.DB_NAME,
            'port': Config.DB_PORT
        }
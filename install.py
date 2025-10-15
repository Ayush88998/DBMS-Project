#!/usr/bin/env python3
"""
Installation script for Smart Event Management System
This script sets up the database and installs dependencies
"""

import os
import sys
import subprocess
import mysql.connector
from mysql.connector import Error
import json

def print_banner():
    """Print installation banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║        Smart Event Management System - Installation          ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version}")

def install_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        sys.exit(1)

def get_database_config():
    """Get database configuration from user"""
    print("\n🗄️  Database Configuration")
    print("Please provide MySQL database connection details:")
    
    config = {}
    config['host'] = input("Host (default: localhost): ").strip() or "localhost"
    config['user'] = input("Username (default: root): ").strip() or "root"
    config['password'] = input("Password: ").strip()
    config['database'] = input("Database name (default: smart_event_management): ").strip() or "smart_event_management"
    
    return config

def test_database_connection(config):
    """Test database connection"""
    print("\n🔌 Testing database connection...")
    try:
        connection = mysql.connector.connect(
            host=config['host'],
            user=config['user'],
            password=config['password']
        )
        print("✅ Database connection successful")
        connection.close()
        return True
    except Error as e:
        print(f"❌ Database connection failed: {e}")
        return False

def create_database(config):
    """Create database and tables"""
    print("\n🏗️  Creating database and tables...")
    
    try:
        # Connect to MySQL server
        connection = mysql.connector.connect(
            host=config['host'],
            user=config['user'],
            password=config['password']
        )
        cursor = connection.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config['database']}")
        print(f"✅ Database '{config['database']}' created/verified")
        
        # Use the database
        cursor.execute(f"USE {config['database']}")
        
        # Read and execute schema
        with open('database/schema.sql', 'r') as f:
            schema_sql = f.read()
        
        # Split by semicolon and execute each statement
        statements = [stmt.strip() for stmt in schema_sql.split(';') if stmt.strip()]
        for statement in statements:
            if statement:
                cursor.execute(statement)
        
        print("✅ Database schema created successfully")
        
        # Read and execute triggers
        with open('database/triggers.sql', 'r') as f:
            triggers_sql = f.read()
        
        # Split by delimiter and execute
        trigger_statements = [stmt.strip() for stmt in triggers_sql.split('$$') if stmt.strip()]
        for statement in trigger_statements:
            if statement and not statement.startswith('--'):
                cursor.execute(statement)
        
        print("✅ Database triggers created successfully")
        
        # Insert sample data
        with open('database/sample_data.sql', 'r') as f:
            sample_sql = f.read()
        
        sample_statements = [stmt.strip() for stmt in sample_sql.split(';') if stmt.strip()]
        for statement in sample_statements:
            if statement and not statement.startswith('--'):
                cursor.execute(statement)
        
        print("✅ Sample data inserted successfully")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        return True
        
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_config_file(config):
    """Create configuration file"""
    print("\n⚙️  Creating configuration file...")
    
    config_data = {
        'database': {
            'host': config['host'],
            'user': config['user'],
            'password': config['password'],
            'database': config['database'],
            'charset': 'utf8mb4'
        },
        'mail': {
            'server': 'smtp.gmail.com',
            'port': 587,
            'username': 'your-email@gmail.com',
            'password': 'your-app-password'
        },
        'app': {
            'secret_key': 'your-secret-key-change-in-production',
            'debug': True,
            'host': '0.0.0.0',
            'port': 5000
        }
    }
    
    with open('config.json', 'w') as f:
        json.dump(config_data, f, indent=4)
    
    print("✅ Configuration file created: config.json")
    print("   Please update the configuration with your actual values")

def create_env_file():
    """Create .env file template"""
    print("\n📝 Creating environment file template...")
    
    env_content = """# Smart Event Management System Environment Variables
# Copy this file to .env and update with your actual values

# Database Configuration
DB_HOST=localhost
DB_NAME=smart_event_management
DB_USER=root
DB_PASSWORD=your_mysql_password

# Mail Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# SMS Configuration (Optional)
SMS_API_KEY=your_sms_api_key
SMS_SENDER_ID=your_sender_id

# AI Module Configuration
AI_MODEL_PATH=ai_module/models/
AI_PREDICTION_THRESHOLD=0.7

# Application Settings
SECRET_KEY=your-secret-key-here
DEBUG=true
HOST=0.0.0.0
PORT=5000
"""
    
    with open('.env.template', 'w') as f:
        f.write(env_content)
    
    print("✅ Environment template created: .env.template")
    print("   Copy to .env and update with your values")

def create_startup_scripts():
    """Create startup scripts"""
    print("\n🚀 Creating startup scripts...")
    
    # Windows batch file
    windows_script = """@echo off
echo Starting Smart Event Management System...
cd /d "%~dp0"
python backend/app.py
pause
"""
    
    with open('start_windows.bat', 'w') as f:
        f.write(windows_script)
    
    # Linux/Mac shell script
    unix_script = """#!/bin/bash
echo "Starting Smart Event Management System..."
cd "$(dirname "$0")"
python3 backend/app.py
"""
    
    with open('start_unix.sh', 'w') as f:
        f.write(unix_script)
    
    # Make unix script executable
    try:
        os.chmod('start_unix.sh', 0o755)
    except:
        pass
    
    print("✅ Startup scripts created:")
    print("   - start_windows.bat (for Windows)")
    print("   - start_unix.sh (for Linux/Mac)")

def print_installation_summary():
    """Print installation summary"""
    summary = """
    🎉 Installation Complete!
    ═══════════════════════════════════════════════════════════════
    
    Next Steps:
    1. Update config.json with your actual database and email settings
    2. Copy .env.template to .env and update with your values
    3. Start the application:
       - Windows: Double-click start_windows.bat
       - Linux/Mac: ./start_unix.sh
       - Or run: python backend/app.py
    
    Access the application:
    - Student Portal: http://localhost:5000
    - Admin Dashboard: http://localhost:5000/admin.html
    
    Features Available:
    ✅ Event Management
    ✅ Student Registration
    ✅ AI Recommendations
    ✅ Email Notifications
    ✅ Analytics Dashboard
    ✅ Clash Detection
    
    For support, check the README.md file or contact the development team.
    """
    print(summary)

def main():
    """Main installation function"""
    print_banner()
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Get database configuration
    db_config = get_database_config()
    
    # Test database connection
    if not test_database_connection(db_config):
        print("\n❌ Please check your database configuration and try again")
        sys.exit(1)
    
    # Create database and tables
    if not create_database(db_config):
        print("\n❌ Database setup failed. Please check the error messages above")
        sys.exit(1)
    
    # Create configuration files
    create_config_file(db_config)
    create_env_file()
    
    # Create startup scripts
    create_startup_scripts()
    
    # Print summary
    print_installation_summary()

if __name__ == "__main__":
    main()





"""
Smart Event Management System - Flask Backend
Main application file with all API endpoints
"""

from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
from flask_mail import Mail, Message
import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime, timedelta
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"], supports_credentials=True)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your-email@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your-app-password')

mail = Mail(app)

# Database configuration
# Load config.json
with open(os.path.join(os.path.dirname(__file__), '..', 'config.json')) as f:
    config = json.load(f)

DB_CONFIG = config['database']

def get_db_connection():
    """Create database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        logger.error(f"Error connecting to MySQL: {e}")
        return None

# -------------------------------
# Auth (email-only demo login)
# -------------------------------
@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    """Role-based login.
    Payload: { role: 'student'|'organizer'|'admin', idOrEmail, password }
    - student: idOrEmail can be student_id or email; password = student_id (as string), verified against SHA2 in DB
    - organizer: login via email, password checked against SHA2('organ') stored
    - admin: idOrEmail == 'root' and password == 'root'
    """
    data = request.get_json(silent=True) or {}
    role = data.get('role', 'student')
    credential = data.get('idOrEmail')
    password = data.get('password')

    if role == 'admin':
        if credential == 'root' and password == 'root':
            return jsonify({'admin': {'id': 'root', 'name': 'Administrator'}})
        return jsonify({'error': 'Invalid admin credentials'}), 401

    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = connection.cursor(dictionary=True)
        if role == 'student':
            # Accept student_id or email
            if credential is None or password is None:
                return jsonify({'error': 'idOrEmail and password required'}), 400
            # Lookup by numeric id
            if str(credential).isdigit():
                cursor.execute("SELECT student_id, student_name, email, department, year_of_study FROM Students WHERE student_id=%s AND password_hash=SHA2(%s,256)", (int(credential), str(password)))
            else:
                # lookup by email; password must equal student_id string
                cursor.execute("SELECT student_id, student_name, email, department, year_of_study FROM Students WHERE email=%s AND password_hash=SHA2(CAST(student_id AS CHAR),256)", (credential,))
            student = cursor.fetchone()
            if not student:
                return jsonify({'error': 'Invalid student credentials'}), 401
            return jsonify({'student': student})
        elif role == 'organizer':
            if credential is None or password is None:
                return jsonify({'error': 'idOrEmail and password required'}), 400
            cursor.execute("SELECT organizer_id, organizer_name, email FROM Organizers WHERE email=%s AND password_hash=SHA2(%s,256)", (credential, password))
            org = cursor.fetchone()
            if not org:
                return jsonify({'error': 'Invalid organizer credentials'}), 401
            return jsonify({'organizer': org})
        else:
            return jsonify({'error': 'Unsupported role'}), 400
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/auth/logout', methods=['POST'])
def auth_logout():
    """Logout user and clear session"""
    session.clear()
    return jsonify({'message': 'Logged out'}), 200

def send_notification_email(recipient_email, subject, message):
    """Send email notification"""
    try:
        msg = Message(
            subject=subject,
            recipients=[recipient_email],
            body=message,
            sender=app.config['MAIL_USERNAME']
        )
        mail.send(msg)
        return True
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return False

# Student APIs
@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Students ORDER BY student_name")
        students = cursor.fetchall()
        return jsonify(students)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get student by ID"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Students WHERE student_id = %s", (student_id,))
        student = cursor.fetchone()
        if student:
            return jsonify(student)
        else:
            return jsonify({'error': 'Student not found'}), 404
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/students', methods=['POST'])
def create_student():
    """Create new student"""
    data = request.get_json()
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        query = """
        INSERT INTO Students (student_name, email, phone, department, year_of_study, enrollment_date)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        values = (
            data['student_name'],
            data['email'],
            data.get('phone'),
            data.get('department'),
            data.get('year_of_study'),
            data.get('enrollment_date')
        )
        cursor.execute(query, values)
        connection.commit()
        return jsonify({'message': 'Student created successfully', 'student_id': cursor.lastrowid}), 201
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Event APIs
@app.route('/api/events', methods=['GET'])
def get_events():
    """Get all events with venue and organizer information"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
        SELECT e.*, v.venue_name, v.capacity, s.student_name as organizer_name
        FROM Events e
        LEFT JOIN Venues v ON e.venue_id = v.venue_id
        LEFT JOIN Students s ON e.organizer_id = s.student_id
        ORDER BY e.start_date, e.start_time
        """
        cursor.execute(query)
        events = cursor.fetchall()
        return jsonify(events)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/events/<int:event_id>', methods=['GET'])
def get_event(event_id):
    """Get event by ID"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
        SELECT e.*, v.venue_name, v.capacity, s.student_name as organizer_name
        FROM Events e
        LEFT JOIN Venues v ON e.venue_id = v.venue_id
        LEFT JOIN Students s ON e.organizer_id = s.student_id
        WHERE e.event_id = %s
        """
        cursor.execute(query, (event_id,))
        event = cursor.fetchone()
        if event:
            return jsonify(event)
        else:
            return jsonify({'error': 'Event not found'}), 404
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/events', methods=['POST'])
def create_event():
    """Create new event"""
    data = request.get_json()
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        query = """
        INSERT INTO Events (event_name, description, event_type, start_date, start_time, 
                          end_date, end_time, venue_id, organizer_id, max_participants, 
                          registration_deadline, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            data['event_name'],
            data.get('description'),
            data['event_type'],
            data['start_date'],
            data['start_time'],
            data['end_date'],
            data['end_time'],
            data.get('venue_id'),
            data.get('organizer_id'),
            data.get('max_participants'),
            data.get('registration_deadline'),
            data.get('status', 'draft')
        )
        cursor.execute(query, values)
        connection.commit()
        return jsonify({'message': 'Event created successfully', 'event_id': cursor.lastrowid}), 201
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/events/<int:event_id>', methods=['PUT'])
def update_event(event_id):
    """Update event"""
    data = request.get_json()
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        query = """
        UPDATE Events SET event_name=%s, description=%s, event_type=%s, start_date=%s, 
                        start_time=%s, end_date=%s, end_time=%s, venue_id=%s, 
                        organizer_id=%s, max_participants=%s, registration_deadline=%s, 
                        status=%s, updated_at=CURRENT_TIMESTAMP
        WHERE event_id=%s
        """
        values = (
            data['event_name'],
            data.get('description'),
            data['event_type'],
            data['start_date'],
            data['start_time'],
            data['end_date'],
            data['end_time'],
            data.get('venue_id'),
            data.get('organizer_id'),
            data.get('max_participants'),
            data.get('registration_deadline'),
            data.get('status'),
            event_id
        )
        cursor.execute(query, values)
        connection.commit()
        return jsonify({'message': 'Event updated successfully'}), 200
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Registration APIs
@app.route('/api/registrations', methods=['GET'])
def get_registrations():
    """Get all registrations"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
        SELECT r.*, s.student_name, e.event_name
        FROM Registrations r
        JOIN Students s ON r.student_id = s.student_id
        JOIN Events e ON r.event_id = e.event_id
        ORDER BY r.registration_date DESC
        """
        cursor.execute(query)
        registrations = cursor.fetchall()
        return jsonify(registrations)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/registrations', methods=['POST'])
def create_registration():
    """Register student for event"""
    data = request.get_json()
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        
        # Check if student is already registered
        cursor.execute("SELECT * FROM Registrations WHERE student_id=%s AND event_id=%s", 
                      (data['student_id'], data['event_id']))
        if cursor.fetchone():
            return jsonify({'error': 'Student already registered for this event'}), 400
        
        # Check if event is at capacity
        cursor.execute("SELECT max_participants FROM Events WHERE event_id=%s", (data['event_id'],))
        event = cursor.fetchone()
        if event and event[0]:
            cursor.execute("SELECT COUNT(*) FROM Registrations WHERE event_id=%s AND status='registered'", 
                          (data['event_id'],))
            current_count = cursor.fetchone()[0]
            if current_count >= event[0]:
                return jsonify({'error': 'Event is at maximum capacity'}), 400
        
        # Create registration
        query = """
        INSERT INTO Registrations (student_id, event_id, status, notes)
        VALUES (%s, %s, %s, %s)
        """
        values = (
            data['student_id'],
            data['event_id'],
            data.get('status', 'registered'),
            data.get('notes')
        )
        cursor.execute(query, values)
        connection.commit()
        
        # Send notification
        cursor.execute("SELECT email FROM Students WHERE student_id=%s", (data['student_id'],))
        student_email = cursor.fetchone()[0]
        cursor.execute("SELECT event_name FROM Events WHERE event_id=%s", (data['event_id'],))
        event_name = cursor.fetchone()[0]
        
        send_notification_email(
            student_email,
            "Event Registration Confirmation",
            f"You have successfully registered for {event_name}."
        )
        
        return jsonify({'message': 'Registration successful'}), 201
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/registrations/<int:registration_id>', methods=['DELETE'])
def cancel_registration(registration_id):
    """Cancel registration"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        cursor.execute("UPDATE Registrations SET status='cancelled' WHERE registration_id=%s", 
                      (registration_id,))
        connection.commit()
        return jsonify({'message': 'Registration cancelled successfully'}), 200
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Venue APIs
@app.route('/api/venues', methods=['GET'])
def get_venues():
    """Get all venues"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Venues ORDER BY venue_name")
        venues = cursor.fetchall()
        return jsonify(venues)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Notification APIs
@app.route('/api/notifications', methods=['GET'])
def get_notifications():
    """Get all notifications"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
        SELECT n.*, s.student_name, e.event_name
        FROM Notifications n
        LEFT JOIN Students s ON n.recipient_id = s.student_id
        LEFT JOIN Events e ON n.event_id = e.event_id
        ORDER BY n.created_at DESC
        """
        cursor.execute(query)
        notifications = cursor.fetchall()
        return jsonify(notifications)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/notifications/<int:student_id>', methods=['GET'])
def get_student_notifications(student_id):
    """Get notifications for specific student"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
        SELECT n.*, e.event_name
        FROM Notifications n
        LEFT JOIN Events e ON n.event_id = e.event_id
        WHERE n.recipient_id = %s
        ORDER BY n.created_at DESC
        """
        cursor.execute(query, (student_id,))
        notifications = cursor.fetchall()
        return jsonify(notifications)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Analytics APIs
@app.route('/api/analytics/events', methods=['GET'])
def get_event_analytics():
    """Get event analytics"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM EventStatistics")
        analytics = cursor.fetchall()
        return jsonify(analytics)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.route('/api/analytics/attendance', methods=['GET'])
def get_attendance_analytics():
    """Get attendance analytics"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
        SELECT 
            e.event_name,
            e.event_type,
            COUNT(r.registration_id) as total_registrations,
            COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) as attendance_count,
            ROUND((COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) / 
                   NULLIF(COUNT(r.registration_id), 0)) * 100, 2) as attendance_percentage
        FROM Events e
        LEFT JOIN Registrations r ON e.event_id = r.event_id AND r.status = 'registered'
        LEFT JOIN Attendance a ON e.event_id = a.event_id AND r.student_id = a.student_id
        WHERE e.status = 'completed'
        GROUP BY e.event_id, e.event_name, e.event_type
        ORDER BY attendance_percentage DESC
        """
        cursor.execute(query)
        analytics = cursor.fetchall()
        return jsonify(analytics)
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Clash detection API
@app.route('/api/events/check-clash', methods=['POST'])
def check_event_clash():
    """Check for event scheduling conflicts"""
    data = request.get_json()
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()
        cursor.callproc('CheckEventClash', [
            data['venue_id'],
            data['start_date'],
            data['start_time'],
            data['end_date'],
            data['end_time'],
            data.get('event_id')
        ])
        
        for result in cursor.stored_results():
            clash_result = result.fetchone()
            return jsonify({'has_clash': bool(clash_result[0])})
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

@app.after_request
def set_csp(response):
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "connect-src 'self' http://localhost:5000 https://cdn.jsdelivr.net; "
        "script-src 'self' https://cdn.jsdelivr.net; "
        "style-src 'self' https://cdn.jsdelivr.net;"
    )
    return response

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)





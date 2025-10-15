"""
Smart Event Management System - Demo Flask App
Simplified version that works without database for demonstration
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Configuration
app.config['SECRET_KEY'] = 'demo-secret-key'

# Sample data for demonstration
SAMPLE_EVENTS = [
    {
        "event_id": 1,
        "event_name": "AI Workshop 2024",
        "description": "Comprehensive workshop on Artificial Intelligence and Machine Learning",
        "event_type": "workshop",
        "start_date": "2024-11-15",
        "start_time": "09:00:00",
        "end_date": "2024-11-15",
        "end_time": "17:00:00",
        "venue_id": 1,
        "venue_name": "Main Auditorium",
        "capacity": 500,
        "organizer_id": 1,
        "organizer_name": "Dr. John Smith",
        "max_participants": 100,
        "registration_deadline": "2024-11-10T23:59:59",
        "status": "published",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
    },
    {
        "event_id": 2,
        "event_name": "Tech Seminar: Future of Computing",
        "description": "Seminar on emerging technologies in computing",
        "event_type": "seminar",
        "start_date": "2024-11-20",
        "start_time": "14:00:00",
        "end_date": "2024-11-20",
        "end_time": "16:00:00",
        "venue_id": 2,
        "venue_name": "Seminar Hall 1",
        "capacity": 100,
        "organizer_id": 2,
        "organizer_name": "Prof. Jane Doe",
        "max_participants": 80,
        "registration_deadline": "2024-11-18T23:59:59",
        "status": "published",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
    },
    {
        "event_id": 3,
        "event_name": "Cultural Fest 2024",
        "description": "Annual cultural festival with performances and competitions",
        "event_type": "cultural",
        "start_date": "2024-12-01",
        "start_time": "10:00:00",
        "end_date": "2024-12-03",
        "end_time": "22:00:00",
        "venue_id": 4,
        "venue_name": "Cultural Center",
        "capacity": 200,
        "organizer_id": 3,
        "organizer_name": "Cultural Committee",
        "max_participants": 300,
        "registration_deadline": "2024-11-25T23:59:59",
        "status": "published",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
    }
]

SAMPLE_STUDENTS = [
    {
        "student_id": 1,
        "student_name": "John Doe",
        "email": "john.doe@university.edu",
        "phone": "1234567890",
        "department": "Computer Science",
        "year_of_study": 2023,
        "enrollment_date": "2023-08-15",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
    },
    {
        "student_id": 2,
        "student_name": "Jane Smith",
        "email": "jane.smith@university.edu",
        "phone": "1234567891",
        "department": "Information Technology",
        "year_of_study": 2022,
        "enrollment_date": "2022-08-15",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00"
    }
]

SAMPLE_VENUES = [
    {
        "venue_id": 1,
        "venue_name": "Main Auditorium",
        "capacity": 500,
        "location": "Building A, Ground Floor",
        "facilities": "Projector, Sound System, Air Conditioning",
        "is_available": True,
        "created_at": "2024-01-01T00:00:00"
    },
    {
        "venue_id": 2,
        "venue_name": "Seminar Hall 1",
        "capacity": 100,
        "location": "Building B, First Floor",
        "facilities": "Projector, Whiteboard, Air Conditioning",
        "is_available": True,
        "created_at": "2024-01-01T00:00:00"
    },
    {
        "venue_id": 3,
        "venue_name": "Computer Lab 1",
        "capacity": 50,
        "location": "Building C, Second Floor",
        "facilities": "Computers, Projector, Network",
        "is_available": True,
        "created_at": "2024-01-01T00:00:00"
    }
]

SAMPLE_REGISTRATIONS = [
    {
        "registration_id": 1,
        "student_id": 1,
        "event_id": 1,
        "student_name": "John Doe",
        "event_name": "AI Workshop 2024",
        "registration_date": "2024-01-01T00:00:00",
        "status": "registered"
    },
    {
        "registration_id": 2,
        "student_id": 2,
        "event_id": 1,
        "student_name": "Jane Smith",
        "event_name": "AI Workshop 2024",
        "registration_date": "2024-01-01T00:00:00",
        "status": "registered"
    }
]

SAMPLE_NOTIFICATIONS = [
    {
        "notification_id": 1,
        "recipient_id": 1,
        "event_id": 1,
        "title": "Event Reminder",
        "message": "AI Workshop 2024 is tomorrow at 9:00 AM. Please arrive 15 minutes early.",
        "notification_type": "email",
        "status": "sent",
        "sent_at": "2024-11-14T18:00:00",
        "created_at": "2024-11-14T18:00:00"
    },
    {
        "notification_id": 2,
        "recipient_id": 2,
        "event_id": 1,
        "title": "Event Reminder",
        "message": "AI Workshop 2024 is tomorrow at 9:00 AM. Please arrive 15 minutes early.",
        "notification_type": "email",
        "status": "sent",
        "sent_at": "2024-11-14T18:00:00",
        "created_at": "2024-11-14T18:00:00"
    }
]

# Serve static files
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/admin.html')
def admin():
    return send_from_directory('../frontend', 'admin.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('../frontend', filename)

# Student APIs
@app.route('/api/students', methods=['GET'])
def get_students():
    """Get all students"""
    return jsonify(SAMPLE_STUDENTS)

@app.route('/api/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get student by ID"""
    student = next((s for s in SAMPLE_STUDENTS if s['student_id'] == student_id), None)
    if student:
        return jsonify(student)
    else:
        return jsonify({'error': 'Student not found'}), 404

# Event APIs
@app.route('/api/events', methods=['GET'])
def get_events():
    """Get all events"""
    return jsonify(SAMPLE_EVENTS)

@app.route('/api/events/<int:event_id>', methods=['GET'])
def get_event(event_id):
    """Get event by ID"""
    event = next((e for e in SAMPLE_EVENTS if e['event_id'] == event_id), None)
    if event:
        return jsonify(event)
    else:
        return jsonify({'error': 'Event not found'}), 404

@app.route('/api/events', methods=['POST'])
def create_event():
    """Create new event"""
    data = request.get_json()
    new_event = {
        'event_id': len(SAMPLE_EVENTS) + 1,
        'event_name': data.get('event_name'),
        'description': data.get('description'),
        'event_type': data.get('event_type'),
        'start_date': data.get('start_date'),
        'start_time': data.get('start_time'),
        'end_date': data.get('end_date'),
        'end_time': data.get('end_time'),
        'venue_id': data.get('venue_id'),
        'venue_name': 'Demo Venue',
        'capacity': 100,
        'organizer_id': data.get('organizer_id', 1),
        'organizer_name': 'Demo Organizer',
        'max_participants': data.get('max_participants', 50),
        'registration_deadline': data.get('registration_deadline'),
        'status': data.get('status', 'draft'),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat()
    }
    SAMPLE_EVENTS.append(new_event)
    return jsonify({'message': 'Event created successfully', 'event_id': new_event['event_id']}), 201

# Registration APIs
@app.route('/api/registrations', methods=['GET'])
def get_registrations():
    """Get all registrations"""
    return jsonify(SAMPLE_REGISTRATIONS)

@app.route('/api/registrations', methods=['POST'])
def create_registration():
    """Register student for event"""
    data = request.get_json()
    new_registration = {
        'registration_id': len(SAMPLE_REGISTRATIONS) + 1,
        'student_id': data.get('student_id'),
        'event_id': data.get('event_id'),
        'student_name': 'Demo Student',
        'event_name': 'Demo Event',
        'registration_date': datetime.now().isoformat(),
        'status': data.get('status', 'registered')
    }
    SAMPLE_REGISTRATIONS.append(new_registration)
    return jsonify({'message': 'Registration successful'}), 201

@app.route('/api/registrations/<int:registration_id>', methods=['DELETE'])
def cancel_registration(registration_id):
    """Cancel registration"""
    for reg in SAMPLE_REGISTRATIONS:
        if reg['registration_id'] == registration_id:
            reg['status'] = 'cancelled'
            return jsonify({'message': 'Registration cancelled successfully'}), 200
    return jsonify({'error': 'Registration not found'}), 404

# Venue APIs
@app.route('/api/venues', methods=['GET'])
def get_venues():
    """Get all venues"""
    return jsonify(SAMPLE_VENUES)

# Notification APIs
@app.route('/api/notifications', methods=['GET'])
def get_notifications():
    """Get all notifications"""
    return jsonify(SAMPLE_NOTIFICATIONS)

@app.route('/api/notifications/<int:student_id>', methods=['GET'])
def get_student_notifications(student_id):
    """Get notifications for specific student"""
    student_notifications = [n for n in SAMPLE_NOTIFICATIONS if n['recipient_id'] == student_id]
    return jsonify(student_notifications)

# Analytics APIs
@app.route('/api/analytics/events', methods=['GET'])
def get_event_analytics():
    """Get event analytics"""
    analytics = []
    for event in SAMPLE_EVENTS:
        registrations = [r for r in SAMPLE_REGISTRATIONS if r['event_id'] == event['event_id']]
        analytics.append({
            'event_id': event['event_id'],
            'event_name': event['event_name'],
            'event_type': event['event_type'],
            'start_date': event['start_date'],
            'start_time': event['start_time'],
            'venue_name': event['venue_name'],
            'total_registrations': len(registrations),
            'active_registrations': len([r for r in registrations if r['status'] == 'registered']),
            'attendance_count': len([r for r in registrations if r['status'] == 'registered']),
            'attendance_percentage': 85.0
        })
    return jsonify(analytics)

@app.route('/api/analytics/attendance', methods=['GET'])
def get_attendance_analytics():
    """Get attendance analytics"""
    return jsonify([
        {
            'event_name': 'AI Workshop 2024',
            'event_type': 'workshop',
            'total_registrations': 85,
            'attendance_count': 75,
            'attendance_percentage': 88.2
        },
        {
            'event_name': 'Tech Seminar: Future of Computing',
            'event_type': 'seminar',
            'total_registrations': 60,
            'attendance_count': 55,
            'attendance_percentage': 91.7
        }
    ])

# Clash detection API
@app.route('/api/events/check-clash', methods=['POST'])
def check_event_clash():
    """Check for event scheduling conflicts"""
    data = request.get_json()
    # Simple demo - always return no clash
    return jsonify({'has_clash': False})

# AI APIs (Demo)
@app.route('/api/ai/recommendations', methods=['POST'])
def get_ai_recommendations():
    """Get AI-powered time slot recommendations"""
    data = request.get_json()
    recommendations = [
        {
            'day': 'Monday',
            'hour': 10,
            'predicted_attendance': 85.5,
            'confidence': 'high'
        },
        {
            'day': 'Tuesday',
            'hour': 14,
            'predicted_attendance': 82.3,
            'confidence': 'high'
        },
        {
            'day': 'Wednesday',
            'hour': 16,
            'predicted_attendance': 78.9,
            'confidence': 'medium'
        }
    ]
    return jsonify({
        'recommendations': recommendations,
        'total_recommendations': len(recommendations)
    })

@app.route('/api/ai/analyze-patterns', methods=['GET'])
def analyze_patterns():
    """Analyze historical attendance patterns"""
    insights = {
        'best_hours': {'10': 85.2, '14': 82.1, '16': 78.5},
        'best_days': {'1': 88.3, '2': 85.7, '3': 82.9},
        'best_event_types': {'workshop': 89.2, 'seminar': 85.6, 'cultural': 78.3},
        'department_preferences': {'Computer Science': 87.5, 'IT': 82.3},
        'average_attendance': 82.5,
        'total_events': 25
    }
    return jsonify({
        'insights': insights,
        'analysis_date': datetime.now().isoformat()
    })

@app.route('/api/ai/train-model', methods=['POST'])
def train_model():
    """Train the AI recommendation model"""
    return jsonify({
        'message': 'Model trained successfully',
        'status': 'success'
    })

@app.route('/api/ai/model-status', methods=['GET'])
def get_model_status():
    """Get the current status of the AI model"""
    return jsonify({
        'model_loaded': True,
        'model_available': True,
        'encoders_available': True
    })

@app.route('/api/ai/optimize-schedule', methods=['POST'])
def optimize_schedule():
    """Optimize event schedule for maximum attendance"""
    data = request.get_json()
    optimized_schedule = [
        {
            'event_id': 1,
            'event_name': 'AI Workshop 2024',
            'recommended_day': 'Monday',
            'recommended_hour': 10,
            'predicted_attendance': 88.5,
            'improvement': 5.2
        }
    ]
    return jsonify({
        'optimized_schedule': optimized_schedule,
        'total_events': len(optimized_schedule)
    })

if __name__ == '__main__':
    print("🚀 Starting Smart Event Management System Demo...")
    print("📱 Student Portal: http://localhost:5000")
    print("👨‍💼 Admin Dashboard: http://localhost:5000/admin.html")
    print("🔗 API Documentation: http://localhost:5000/api")
    print("\n✨ Features Available:")
    print("   ✅ Event Management")
    print("   ✅ Student Registration")
    print("   ✅ AI Recommendations")
    print("   ✅ Analytics Dashboard")
    print("   ✅ Notification System")
    print("\n🎯 This is a demo version with sample data.")
    print("   For full functionality, set up MySQL database.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)





"""
Simple Smart Event Management System Demo
"""

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import json
from datetime import datetime

app = Flask(__name__, static_folder='frontend', static_url_path='')
CORS(app)

# Sample data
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
        "venue_name": "Main Auditorium",
        "max_participants": 100,
        "status": "published"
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
        "venue_name": "Seminar Hall 1",
        "max_participants": 80,
        "status": "published"
    }
]

SAMPLE_STUDENTS = [
    {
        "student_id": 1,
        "student_name": "John Doe",
        "email": "john.doe@university.edu",
        "department": "Computer Science",
        "year_of_study": 2023
    },
    {
        "student_id": 2,
        "student_name": "Jane Smith",
        "email": "jane.smith@university.edu",
        "department": "Information Technology",
        "year_of_study": 2022
    }
]

# Serve main page
@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/admin.html')
def admin():
    return send_from_directory('frontend', 'admin.html')

# Serve static files
@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('frontend', filename)

# API endpoints
@app.route('/api/events')
def get_events():
    return jsonify(SAMPLE_EVENTS)

@app.route('/api/students')
def get_students():
    return jsonify(SAMPLE_STUDENTS)

@app.route('/api/venues')
def get_venues():
    return jsonify([
        {"venue_id": 1, "venue_name": "Main Auditorium", "capacity": 500},
        {"venue_id": 2, "venue_name": "Seminar Hall 1", "capacity": 100}
    ])

@app.route('/api/registrations')
def get_registrations():
    return jsonify([
        {"registration_id": 1, "student_id": 1, "event_id": 1, "status": "registered"}
    ])

@app.route('/api/notifications/1')
def get_notifications():
    return jsonify([
        {"notification_id": 1, "title": "Event Reminder", "message": "AI Workshop tomorrow", "status": "sent"}
    ])

@app.route('/api/analytics/events')
def get_analytics():
    return jsonify([
        {"event_id": 1, "event_name": "AI Workshop 2024", "total_registrations": 85, "attendance_percentage": 88.2}
    ])

@app.route('/api/ai/recommendations', methods=['POST'])
def ai_recommendations():
    return jsonify({
        "recommendations": [
            {"day": "Monday", "hour": 10, "predicted_attendance": 85.5, "confidence": "high"}
        ]
    })

@app.route('/api/ai/model-status')
def model_status():
    return jsonify({"model_loaded": True, "model_available": True})

if __name__ == '__main__':
    print("🚀 Smart Event Management System - Demo Version")
    print("📱 Student Portal: http://localhost:5000")
    print("👨‍💼 Admin Dashboard: http://localhost:5000/admin.html")
    print("🔗 API: http://localhost:5000/api/events")
    print("\n✨ Features:")
    print("   ✅ Event Management")
    print("   ✅ Student Registration") 
    print("   ✅ AI Recommendations")
    print("   ✅ Analytics Dashboard")
    print("\n🎯 Demo with sample data - No database required!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)





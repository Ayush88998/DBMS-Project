"""
Smart Event Management System - Simple Demo
"""

from flask import Flask, jsonify, send_from_directory, request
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
        "venue_name": "Cultural Center",
        "max_participants": 300,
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

# In-memory registrations (mutable for demo)
REGISTRATIONS = [
    {"registration_id": 1, "student_id": 1, "event_id": 1, "status": "registered", "registration_date": "2024-11-10"},
    {"registration_id": 2, "student_id": 2, "event_id": 1, "status": "registered", "registration_date": "2024-11-10"}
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

@app.route('/api/events/<int:event_id>')
def get_event(event_id: int):
    matching = next((e for e in SAMPLE_EVENTS if e["event_id"] == event_id), None)
    if not matching:
        return jsonify({"error": "Event not found"}), 404
    return jsonify(matching)

@app.route('/api/students')
def get_students():
    return jsonify(SAMPLE_STUDENTS)

@app.route('/api/venues')
def get_venues():
    return jsonify([
        {"venue_id": 1, "venue_name": "Main Auditorium", "capacity": 500},
        {"venue_id": 2, "venue_name": "Seminar Hall 1", "capacity": 100},
        {"venue_id": 3, "venue_name": "Computer Lab 1", "capacity": 50}
    ])

@app.route('/api/registrations')
def get_registrations():
    return jsonify(REGISTRATIONS)

@app.route('/api/registrations', methods=['POST'])
def create_registration():
    data = request.get_json(silent=True) or {}
    student_id = data.get("student_id")
    event_id = data.get("event_id")

    if not student_id or not event_id:
        return jsonify({"error": "Student ID and Event ID are required"}), 400

    # Validate student
    student = next((s for s in SAMPLE_STUDENTS if s["student_id"] == student_id), None)
    if not student:
        return jsonify({"error": "Student not found"}), 404

    # Validate event
    event = next((e for e in SAMPLE_EVENTS if e["event_id"] == event_id), None)
    if not event:
        return jsonify({"error": "Event not found"}), 404

    # Duplicate check
    existing = next((r for r in REGISTRATIONS if r["student_id"] == student_id and r["event_id"] == event_id and r["status"] == "registered"), None)
    if existing:
        return jsonify({"error": "Student already registered for this event"}), 400

    # Capacity check if provided
    if event.get("max_participants"):
        current_count = sum(1 for r in REGISTRATIONS if r["event_id"] == event_id and r["status"] == "registered")
        if current_count >= int(event["max_participants"]):
            return jsonify({"error": "Event is at maximum capacity"}), 400

    new_id = (max((r["registration_id"] for r in REGISTRATIONS), default=0) + 1)
    registration = {
        "registration_id": new_id,
        "student_id": student_id,
        "event_id": event_id,
        "status": "registered",
        "registration_date": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    }
    REGISTRATIONS.append(registration)
    return jsonify({"message": "Registration successful", "registration_id": new_id}), 201

@app.route('/api/registrations/<int:registration_id>', methods=['DELETE'])
def cancel_registration(registration_id: int):
    registration = next((r for r in REGISTRATIONS if r["registration_id"] == registration_id), None)
    if not registration:
        return jsonify({"error": "Registration not found"}), 404
    registration["status"] = "cancelled"
    return jsonify({"message": "Registration cancelled successfully"}), 200

@app.route('/api/notifications/1')
def get_notifications():
    return jsonify([
        {"notification_id": 1, "title": "Event Reminder", "message": "AI Workshop tomorrow", "status": "sent"}
    ])

@app.route('/api/analytics/events')
def get_analytics():
    return jsonify([
        {"event_id": 1, "event_name": "AI Workshop 2024", "total_registrations": 85, "attendance_percentage": 88.2},
        {"event_id": 2, "event_name": "Tech Seminar", "total_registrations": 60, "attendance_percentage": 91.7}
    ])

@app.route('/api/ai/recommendations', methods=['POST'])
def ai_recommendations():
    return jsonify({
        "recommendations": [
            {"day": "Monday", "hour": 10, "predicted_attendance": 85.5, "confidence": "high"},
            {"day": "Tuesday", "hour": 14, "predicted_attendance": 82.3, "confidence": "high"},
            {"day": "Wednesday", "hour": 16, "predicted_attendance": 78.9, "confidence": "medium"}
        ]
    })

@app.route('/api/ai/model-status')
def model_status():
    return jsonify({"model_loaded": True, "model_available": True})

if __name__ == '__main__':
    print("=" * 60)
    print("Smart Event Management System - Demo Version")
    print("=" * 60)
    print("Student Portal: http://localhost:5000")
    print("Admin Dashboard: http://localhost:5000/admin.html")
    print("API Endpoint: http://localhost:5000/api/events")
    print("")
    print("Features Available:")
    print("  - Event Management")
    print("  - Student Registration") 
    print("  - AI Recommendations")
    print("  - Analytics Dashboard")
    print("  - Notification System")
    print("")
    print("Demo with sample data - No database required!")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)




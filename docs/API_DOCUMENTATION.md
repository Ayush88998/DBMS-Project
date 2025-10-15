# Smart Event Management System - API Documentation

## Overview

The Smart Event Management System provides a comprehensive REST API for managing university events, student registrations, and AI-powered recommendations.

## Base URL

```
http://localhost:5000/api
```

## Authentication

Currently, the API does not require authentication. In production, implement proper authentication mechanisms.

## Endpoints

### Students

#### GET /students
Get all students

**Response:**
```json
[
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
  }
]
```

#### GET /students/{student_id}
Get student by ID

#### POST /students
Create new student

**Request Body:**
```json
{
  "student_name": "Jane Smith",
  "email": "jane.smith@university.edu",
  "phone": "1234567891",
  "department": "Information Technology",
  "year_of_study": 2022,
  "enrollment_date": "2022-08-15"
}
```

### Events

#### GET /events
Get all events with venue and organizer information

**Response:**
```json
[
  {
    "event_id": 1,
    "event_name": "AI Workshop 2024",
    "description": "Comprehensive workshop on AI and ML",
    "event_type": "workshop",
    "start_date": "2024-11-15",
    "start_time": "09:00:00",
    "end_date": "2024-11-15",
    "end_time": "17:00:00",
    "venue_id": 1,
    "venue_name": "Main Auditorium",
    "capacity": 500,
    "organizer_id": 1,
    "organizer_name": "John Doe",
    "max_participants": 100,
    "registration_deadline": "2024-11-10T23:59:59",
    "status": "published",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

#### GET /events/{event_id}
Get event by ID

#### POST /events
Create new event

**Request Body:**
```json
{
  "event_name": "Python Workshop",
  "description": "Introduction to Python programming",
  "event_type": "workshop",
  "start_date": "2024-12-01",
  "start_time": "10:00:00",
  "end_date": "2024-12-01",
  "end_time": "16:00:00",
  "venue_id": 2,
  "organizer_id": 1,
  "max_participants": 50,
  "registration_deadline": "2024-11-25T23:59:59",
  "status": "draft"
}
```

#### PUT /events/{event_id}
Update event

### Registrations

#### GET /registrations
Get all registrations

#### POST /registrations
Register student for event

**Request Body:**
```json
{
  "student_id": 1,
  "event_id": 1,
  "status": "registered",
  "notes": "Looking forward to the event"
}
```

#### DELETE /registrations/{registration_id}
Cancel registration

### Venues

#### GET /venues
Get all venues

**Response:**
```json
[
  {
    "venue_id": 1,
    "venue_name": "Main Auditorium",
    "capacity": 500,
    "location": "Building A, Ground Floor",
    "facilities": "Projector, Sound System, Air Conditioning",
    "is_available": true,
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### Notifications

#### GET /notifications
Get all notifications

#### GET /notifications/{student_id}
Get notifications for specific student

### Analytics

#### GET /analytics/events
Get event analytics

**Response:**
```json
[
  {
    "event_id": 1,
    "event_name": "AI Workshop 2024",
    "event_type": "workshop",
    "start_date": "2024-11-15",
    "start_time": "09:00:00",
    "venue_name": "Main Auditorium",
    "total_registrations": 85,
    "active_registrations": 80,
    "attendance_count": 75,
    "attendance_percentage": 93.75
  }
]
```

#### GET /analytics/attendance
Get attendance analytics

### Clash Detection

#### POST /events/check-clash
Check for event scheduling conflicts

**Request Body:**
```json
{
  "venue_id": 1,
  "start_date": "2024-11-15",
  "start_time": "09:00:00",
  "end_date": "2024-11-15",
  "end_time": "17:00:00",
  "event_id": null
}
```

**Response:**
```json
{
  "has_clash": false
}
```

## AI Recommendations

### GET /ai/recommendations
Get AI-powered time slot recommendations

**Request Body:**
```json
{
  "event_type": "workshop",
  "venue_capacity": 100,
  "department": "Computer Science",
  "year_of_study": 3
}
```

**Response:**
```json
{
  "recommendations": [
    {
      "day": "Monday",
      "hour": 10,
      "predicted_attendance": 85.5,
      "confidence": "high"
    }
  ],
  "total_recommendations": 5
}
```

### GET /ai/analyze-patterns
Analyze historical attendance patterns

**Response:**
```json
{
  "insights": {
    "best_hours": {
      "10": 85.2,
      "14": 82.1,
      "16": 78.5
    },
    "best_days": {
      "1": 88.3,
      "2": 85.7,
      "3": 82.9
    },
    "best_event_types": {
      "workshop": 89.2,
      "seminar": 85.6,
      "cultural": 78.3
    },
    "average_attendance": 82.5,
    "total_events": 25
  }
}
```

### POST /ai/train-model
Train the AI recommendation model

### POST /ai/optimize-schedule
Optimize event schedule for maximum attendance

**Request Body:**
```json
{
  "events": [
    {
      "event_id": 1,
      "event_name": "Python Workshop",
      "event_type": "workshop",
      "venue_capacity": 100,
      "current_attendance": 75.0
    }
  ]
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "error": "Error message describing what went wrong"
}
```

Common HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error

## Rate Limiting

Currently, no rate limiting is implemented. In production, implement appropriate rate limiting.

## CORS

CORS is enabled for all origins. In production, configure CORS to allow only trusted domains.

## Examples

### Register a student for an event

```bash
curl -X POST http://localhost:5000/api/registrations \
  -H "Content-Type: application/json" \
  -d '{
    "student_id": 1,
    "event_id": 1,
    "status": "registered"
  }'
```

### Get AI recommendations

```bash
curl -X POST http://localhost:5000/api/ai/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "workshop",
    "venue_capacity": 100,
    "department": "Computer Science"
  }'
```

### Check for event clashes

```bash
curl -X POST http://localhost:5000/api/events/check-clash \
  -H "Content-Type: application/json" \
  -d '{
    "venue_id": 1,
    "start_date": "2024-11-15",
    "start_time": "09:00:00",
    "end_date": "2024-11-15",
    "end_time": "17:00:00"
  }'
```





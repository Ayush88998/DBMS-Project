# Smart Event Management System

A database-driven application designed to automate and simplify the organization of university-level events such as workshops, seminars, cultural programs, and hackathons.

## Project Overview

The Smart Event Management System centralizes event scheduling, registration, and communication processes within a single digital platform. It eliminates manual record-keeping by providing structured database storage through MySQL and integrates automation features like clash detection, notification alerts, and attendance tracking.

## Key Features

- **Event Management**: Create, schedule, and manage university events
- **Registration System**: Student registration for events with real-time updates
- **Clash Detection**: Automatic detection of scheduling conflicts
- **AI Optimization**: AI-based time optimization for maximum attendance
- **Role-based Access**: Separate modules for students, organizers, and administrators
- **Notification System**: Email and SMS alerts for events and updates
- **Analytics Dashboard**: Participation statistics and event analytics

## Architecture

The system follows a layered modular architecture:

1. **Database Layer**: MySQL with normalized tables and constraints
2. **Backend Layer**: Flask API handling business logic and data communication
3. **Frontend Layer**: Responsive web interface for all user roles
4. **AI Layer**: Machine learning module for scheduling optimization

## Project Structure

```
DBMS-Project/
├── frontend/          # React/HTML frontend interface
├── backend/           # Flask API backend
├── database/          # MySQL schema and scripts
├── ai_module/         # AI recommendation engine
├── docs/              # Documentation
└── tests/             # Test files
```

## Team Members

- Pinderpal Singh
- Ayush Rana
- Atharv Mishra
- Siddarth Rawat

## Progress Status

- Database Schema: ✅ Complete
- Backend APIs: ✅ Complete
- Frontend Interface: ✅ Complete
- Clash Detection: ✅ Complete
- AI Recommendation Engine: 🔄 In Progress
- Admin Dashboard: 🔄 In Progress
- Notification System: 🔄 In Progress

## Installation & Setup

1. Clone the repository
2. Set up MySQL database
3. Install Python dependencies
4. Configure environment variables
5. Run the application

## Technologies Used

- **Backend**: Flask, Python
- **Database**: MySQL
- **Frontend**: HTML, CSS, JavaScript, React
- **AI/ML**: Python, Pandas, NumPy
- **Notifications**: Email/SMS APIs



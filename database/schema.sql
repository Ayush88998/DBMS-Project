-- Smart Event Management System Database Schema
-- Created for DBMS Phase 2 Project

-- Create database
CREATE DATABASE IF NOT EXISTS smart_event_management;
USE smart_event_management;

-- Students table
CREATE TABLE Students (
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    student_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    department VARCHAR(50),
    year_of_study INT,
    enrollment_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Venues table
CREATE TABLE Venues (
    venue_id INT PRIMARY KEY AUTO_INCREMENT,
    venue_name VARCHAR(100) NOT NULL,
    capacity INT NOT NULL,
    location VARCHAR(200),
    facilities TEXT,
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Events table
CREATE TABLE Events (
    event_id INT PRIMARY KEY AUTO_INCREMENT,
    event_name VARCHAR(200) NOT NULL,
    description TEXT,
    event_type ENUM('workshop', 'seminar', 'cultural', 'hackathon', 'conference', 'other') NOT NULL,
    start_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_date DATE NOT NULL,
    end_time TIME NOT NULL,
    venue_id INT,
    organizer_id INT,
    max_participants INT,
    registration_deadline DATETIME,
    status ENUM('draft', 'published', 'cancelled', 'completed') DEFAULT 'draft',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (venue_id) REFERENCES Venues(venue_id) ON DELETE SET NULL,
    FOREIGN KEY (organizer_id) REFERENCES Students(student_id) ON DELETE SET NULL
);

-- Registrations table
CREATE TABLE Registrations (
    registration_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    event_id INT NOT NULL,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('registered', 'cancelled', 'attended', 'no_show') DEFAULT 'registered',
    notes TEXT,
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES Events(event_id) ON DELETE CASCADE,
    UNIQUE KEY unique_registration (student_id, event_id)
);

-- Notifications table
CREATE TABLE Notifications (
    notification_id INT PRIMARY KEY AUTO_INCREMENT,
    recipient_id INT NOT NULL,
    event_id INT,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type ENUM('email', 'sms', 'in_app') NOT NULL,
    status ENUM('pending', 'sent', 'failed') DEFAULT 'pending',
    sent_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (recipient_id) REFERENCES Students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES Events(event_id) ON DELETE SET NULL
);

-- Attendance table
CREATE TABLE Attendance (
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    event_id INT NOT NULL,
    check_in_time TIMESTAMP,
    check_out_time TIMESTAMP,
    attendance_status ENUM('present', 'absent', 'late') DEFAULT 'absent',
    notes TEXT,
    FOREIGN KEY (student_id) REFERENCES Students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES Events(event_id) ON DELETE CASCADE,
    UNIQUE KEY unique_attendance (student_id, event_id)
);

-- Create indexes for better performance
CREATE INDEX idx_events_date ON Events(start_date, start_time);
CREATE INDEX idx_events_venue ON Events(venue_id);
CREATE INDEX idx_registrations_student ON Registrations(student_id);
CREATE INDEX idx_registrations_event ON Registrations(event_id);
CREATE INDEX idx_notifications_recipient ON Notifications(recipient_id);
CREATE INDEX idx_attendance_student ON Attendance(student_id);
CREATE INDEX idx_attendance_event ON Attendance(event_id);

-- Insert sample data
INSERT INTO Students (student_name, email, phone, department, year_of_study, enrollment_date) VALUES
('John Doe', 'john.doe@university.edu', '1234567890', 'Computer Science', 2023, '2023-08-15'),
('Jane Smith', 'jane.smith@university.edu', '1234567891', 'Information Technology', 2022, '2022-08-15'),
('Mike Johnson', 'mike.johnson@university.edu', '1234567892', 'Electronics', 2024, '2024-08-15'),
('Sarah Wilson', 'sarah.wilson@university.edu', '1234567893', 'Computer Science', 2023, '2023-08-15'),
('David Brown', 'david.brown@university.edu', '1234567894', 'Information Technology', 2022, '2022-08-15');

INSERT INTO Venues (venue_name, capacity, location, facilities) VALUES
('Main Auditorium', 500, 'Building A, Ground Floor', 'Projector, Sound System, Air Conditioning'),
('Seminar Hall 1', 100, 'Building B, First Floor', 'Projector, Whiteboard, Air Conditioning'),
('Computer Lab 1', 50, 'Building C, Second Floor', 'Computers, Projector, Network'),
('Cultural Center', 200, 'Building D, Ground Floor', 'Stage, Sound System, Lighting'),
('Conference Room', 30, 'Building A, Third Floor', 'Projector, Video Conferencing');

INSERT INTO Events (event_name, description, event_type, start_date, start_time, end_date, end_time, venue_id, organizer_id, max_participants, registration_deadline, status) VALUES
('AI Workshop 2024', 'Comprehensive workshop on Artificial Intelligence and Machine Learning', 'workshop', '2024-11-15', '09:00:00', '2024-11-15', '17:00:00', 1, 1, 100, '2024-11-10 23:59:59', 'published'),
('Tech Seminar: Future of Computing', 'Seminar on emerging technologies in computing', 'seminar', '2024-11-20', '14:00:00', '2024-11-20', '16:00:00', 2, 2, 80, '2024-11-18 23:59:59', 'published'),
('Cultural Fest 2024', 'Annual cultural festival with performances and competitions', 'cultural', '2024-12-01', '10:00:00', '2024-12-03', '22:00:00', 4, 3, 300, '2024-11-25 23:59:59', 'published'),
('Hackathon 2024', '48-hour coding competition for innovative solutions', 'hackathon', '2024-12-10', '09:00:00', '2024-12-12', '18:00:00', 3, 4, 50, '2024-12-05 23:59:59', 'published');



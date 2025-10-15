-- Smart Event Management System Database Schema
-- Created for DBMS Phase 2 Project

-- Create database
CREATE DATABASE IF NOT EXISTS smart_event_management;
USE smart_event_management;

-- Organizers table
CREATE TABLE IF NOT EXISTS Organizers (
    organizer_id INT PRIMARY KEY AUTO_INCREMENT,
    organizer_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Students table
CREATE TABLE Students (
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    student_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NULL,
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
    FOREIGN KEY (organizer_id) REFERENCES Organizers(organizer_id) ON DELETE SET NULL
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

-- Seed organizer (login: organizer@university.edu / organ)
INSERT INTO Organizers (organizer_name, email, password_hash)
VALUES ('Default Organizer', 'organizer@university.edu', SHA2('organ', 256));

-- Seed approximately 100 students; password = student_id (hashed)
INSERT INTO Students (student_id, student_name, email, phone, department, year_of_study, enrollment_date) VALUES
(1, 'Student 1', 's1@university.edu', '555000001', 'Computer Science', 2023, '2023-08-15'),
(2, 'Student 2', 's2@university.edu', '555000002', 'Information Technology', 2022, '2022-08-15'),
(3, 'Student 3', 's3@university.edu', '555000003', 'Electronics', 2024, '2024-08-15'),
(4, 'Student 4', 's4@university.edu', '555000004', 'Mechanical', 2023, '2023-08-15'),
(5, 'Student 5', 's5@university.edu', '555000005', 'Civil', 2022, '2022-08-15'),
(6, 'Student 6', 's6@university.edu', '555000006', 'Computer Science', 2024, '2024-08-15'),
(7, 'Student 7', 's7@university.edu', '555000007', 'Information Technology', 2023, '2023-08-15'),
(8, 'Student 8', 's8@university.edu', '555000008', 'Electronics', 2022, '2022-08-15'),
(9, 'Student 9', 's9@university.edu', '555000009', 'Mechanical', 2024, '2024-08-15'),
(10, 'Student 10', 's10@university.edu', '555000010', 'Civil', 2023, '2023-08-15'),
(11, 'Student 11', 's11@university.edu', '555000011', 'Computer Science', 2023, '2023-08-15'),
(12, 'Student 12', 's12@university.edu', '555000012', 'Information Technology', 2022, '2022-08-15'),
(13, 'Student 13', 's13@university.edu', '555000013', 'Electronics', 2024, '2024-08-15'),
(14, 'Student 14', 's14@university.edu', '555000014', 'Mechanical', 2023, '2023-08-15'),
(15, 'Student 15', 's15@university.edu', '555000015', 'Civil', 2022, '2022-08-15'),
(16, 'Student 16', 's16@university.edu', '555000016', 'Computer Science', 2024, '2024-08-15'),
(17, 'Student 17', 's17@university.edu', '555000017', 'Information Technology', 2023, '2023-08-15'),
(18, 'Student 18', 's18@university.edu', '555000018', 'Electronics', 2022, '2022-08-15'),
(19, 'Student 19', 's19@university.edu', '555000019', 'Mechanical', 2024, '2024-08-15'),
(20, 'Student 20', 's20@university.edu', '555000020', 'Civil', 2023, '2023-08-15'),
(21, 'Student 21', 's21@university.edu', '555000021', 'Computer Science', 2023, '2023-08-15'),
(22, 'Student 22', 's22@university.edu', '555000022', 'Information Technology', 2022, '2022-08-15'),
(23, 'Student 23', 's23@university.edu', '555000023', 'Electronics', 2024, '2024-08-15'),
(24, 'Student 24', 's24@university.edu', '555000024', 'Mechanical', 2023, '2023-08-15'),
(25, 'Student 25', 's25@university.edu', '555000025', 'Civil', 2022, '2022-08-15'),
(26, 'Student 26', 's26@university.edu', '555000026', 'Computer Science', 2024, '2024-08-15'),
(27, 'Student 27', 's27@university.edu', '555000027', 'Information Technology', 2023, '2023-08-15'),
(28, 'Student 28', 's28@university.edu', '555000028', 'Electronics', 2022, '2022-08-15'),
(29, 'Student 29', 's29@university.edu', '555000029', 'Mechanical', 2024, '2024-08-15'),
(30, 'Student 30', 's30@university.edu', '555000030', 'Civil', 2023, '2023-08-15'),
(31, 'Student 31', 's31@university.edu', '555000031', 'Computer Science', 2023, '2023-08-15'),
(32, 'Student 32', 's32@university.edu', '555000032', 'Information Technology', 2022, '2022-08-15'),
(33, 'Student 33', 's33@university.edu', '555000033', 'Electronics', 2024, '2024-08-15'),
(34, 'Student 34', 's34@university.edu', '555000034', 'Mechanical', 2023, '2023-08-15'),
(35, 'Student 35', 's35@university.edu', '555000035', 'Civil', 2022, '2022-08-15'),
(36, 'Student 36', 's36@university.edu', '555000036', 'Computer Science', 2024, '2024-08-15'),
(37, 'Student 37', 's37@university.edu', '555000037', 'Information Technology', 2023, '2023-08-15'),
(38, 'Student 38', 's38@university.edu', '555000038', 'Electronics', 2022, '2022-08-15'),
(39, 'Student 39', 's39@university.edu', '555000039', 'Mechanical', 2024, '2024-08-15'),
(40, 'Student 40', 's40@university.edu', '555000040', 'Civil', 2023, '2023-08-15'),
(41, 'Student 41', 's41@university.edu', '555000041', 'Computer Science', 2023, '2023-08-15'),
(42, 'Student 42', 's42@university.edu', '555000042', 'Information Technology', 2022, '2022-08-15'),
(43, 'Student 43', 's43@university.edu', '555000043', 'Electronics', 2024, '2024-08-15'),
(44, 'Student 44', 's44@university.edu', '555000044', 'Mechanical', 2023, '2023-08-15'),
(45, 'Student 45', 's45@university.edu', '555000045', 'Civil', 2022, '2022-08-15'),
(46, 'Student 46', 's46@university.edu', '555000046', 'Computer Science', 2024, '2024-08-15'),
(47, 'Student 47', 's47@university.edu', '555000047', 'Information Technology', 2023, '2023-08-15'),
(48, 'Student 48', 's48@university.edu', '555000048', 'Electronics', 2022, '2022-08-15'),
(49, 'Student 49', 's49@university.edu', '555000049', 'Mechanical', 2024, '2024-08-15'),
(50, 'Student 50', 's50@university.edu', '555000050', 'Civil', 2023, '2023-08-15'),
(51, 'Student 51', 's51@university.edu', '555000051', 'Computer Science', 2023, '2023-08-15'),
(52, 'Student 52', 's52@university.edu', '555000052', 'Information Technology', 2022, '2022-08-15'),
(53, 'Student 53', 's53@university.edu', '555000053', 'Electronics', 2024, '2024-08-15'),
(54, 'Student 54', 's54@university.edu', '555000054', 'Mechanical', 2023, '2023-08-15'),
(55, 'Student 55', 's55@university.edu', '555000055', 'Civil', 2022, '2022-08-15'),
(56, 'Student 56', 's56@university.edu', '555000056', 'Computer Science', 2024, '2024-08-15'),
(57, 'Student 57', 's57@university.edu', '555000057', 'Information Technology', 2023, '2023-08-15'),
(58, 'Student 58', 's58@university.edu', '555000058', 'Electronics', 2022, '2022-08-15'),
(59, 'Student 59', 's59@university.edu', '555000059', 'Mechanical', 2024, '2024-08-15'),
(60, 'Student 60', 's60@university.edu', '555000060', 'Civil', 2023, '2023-08-15'),
(61, 'Student 61', 's61@university.edu', '555000061', 'Computer Science', 2023, '2023-08-15'),
(62, 'Student 62', 's62@university.edu', '555000062', 'Information Technology', 2022, '2022-08-15'),
(63, 'Student 63', 's63@university.edu', '555000063', 'Electronics', 2024, '2024-08-15'),
(64, 'Student 64', 's64@university.edu', '555000064', 'Mechanical', 2023, '2023-08-15'),
(65, 'Student 65', 's65@university.edu', '555000065', 'Civil', 2022, '2022-08-15'),
(66, 'Student 66', 's66@university.edu', '555000066', 'Computer Science', 2024, '2024-08-15'),
(67, 'Student 67', 's67@university.edu', '555000067', 'Information Technology', 2023, '2023-08-15'),
(68, 'Student 68', 's68@university.edu', '555000068', 'Electronics', 2022, '2022-08-15'),
(69, 'Student 69', 's69@university.edu', '555000069', 'Mechanical', 2024, '2024-08-15'),
(70, 'Student 70', 's70@university.edu', '555000070', 'Civil', 2023, '2023-08-15'),
(71, 'Student 71', 's71@university.edu', '555000071', 'Computer Science', 2023, '2023-08-15'),
(72, 'Student 72', 's72@university.edu', '555000072', 'Information Technology', 2022, '2022-08-15'),
(73, 'Student 73', 's73@university.edu', '555000073', 'Electronics', 2024, '2024-08-15'),
(74, 'Student 74', 's74@university.edu', '555000074', 'Mechanical', 2023, '2023-08-15'),
(75, 'Student 75', 's75@university.edu', '555000075', 'Civil', 2022, '2022-08-15'),
(76, 'Student 76', 's76@university.edu', '555000076', 'Computer Science', 2024, '2024-08-15'),
(77, 'Student 77', 's77@university.edu', '555000077', 'Information Technology', 2023, '2023-08-15'),
(78, 'Student 78', 's78@university.edu', '555000078', 'Electronics', 2022, '2022-08-15'),
(79, 'Student 79', 's79@university.edu', '555000079', 'Mechanical', 2024, '2024-08-15'),
(80, 'Student 80', 's80@university.edu', '555000080', 'Civil', 2023, '2023-08-15'),
(81, 'Student 81', 's81@university.edu', '555000081', 'Computer Science', 2023, '2023-08-15'),
(82, 'Student 82', 's82@university.edu', '555000082', 'Information Technology', 2022, '2022-08-15'),
(83, 'Student 83', 's83@university.edu', '555000083', 'Electronics', 2024, '2024-08-15'),
(84, 'Student 84', 's84@university.edu', '555000084', 'Mechanical', 2023, '2023-08-15'),
(85, 'Student 85', 's85@university.edu', '555000085', 'Civil', 2022, '2022-08-15'),
(86, 'Student 86', 's86@university.edu', '555000086', 'Computer Science', 2024, '2024-08-15'),
(87, 'Student 87', 's87@university.edu', '555000087', 'Information Technology', 2023, '2023-08-15'),
(88, 'Student 88', 's88@university.edu', '555000088', 'Electronics', 2022, '2022-08-15'),
(89, 'Student 89', 's89@university.edu', '555000089', 'Mechanical', 2024, '2024-08-15'),
(90, 'Student 90', 's90@university.edu', '555000090', 'Civil', 2023, '2023-08-15'),
(91, 'Student 91', 's91@university.edu', '555000091', 'Computer Science', 2023, '2023-08-15'),
(92, 'Student 92', 's92@university.edu', '555000092', 'Information Technology', 2022, '2022-08-15'),
(93, 'Student 93', 's93@university.edu', '555000093', 'Electronics', 2024, '2024-08-15'),
(94, 'Student 94', 's94@university.edu', '555000094', 'Mechanical', 2023, '2023-08-15'),
(95, 'Student 95', 's95@university.edu', '555000095', 'Civil', 2022, '2022-08-15'),
(96, 'Student 96', 's96@university.edu', '555000096', 'Computer Science', 2024, '2024-08-15'),
(97, 'Student 97', 's97@university.edu', '555000097', 'Information Technology', 2023, '2023-08-15'),
(98, 'Student 98', 's98@university.edu', '555000098', 'Electronics', 2022, '2022-08-15'),
(99, 'Student 99', 's99@university.edu', '555000099', 'Mechanical', 2024, '2024-08-15'),
(100, 'Student 100', 's100@university.edu', '555000100', 'Civil', 2023, '2023-08-15');

UPDATE Students SET password_hash = SHA2(CAST(student_id AS CHAR), 256) WHERE password_hash IS NULL;

INSERT INTO Venues (venue_name, capacity, location, facilities) VALUES
('Main Auditorium', 500, 'Building A, Ground Floor', 'Projector, Sound System, Air Conditioning'),
('Seminar Hall 1', 100, 'Building B, First Floor', 'Projector, Whiteboard, Air Conditioning'),
('Computer Lab 1', 50, 'Building C, Second Floor', 'Computers, Projector, Network'),
('Cultural Center', 200, 'Building D, Ground Floor', 'Stage, Sound System, Lighting'),
('Conference Room', 30, 'Building A, Third Floor', 'Projector, Video Conferencing');

INSERT INTO Events (event_name, description, event_type, start_date, start_time, end_date, end_time, venue_id, organizer_id, max_participants, registration_deadline, status) VALUES
('AI Workshop 2024', 'Comprehensive workshop on Artificial Intelligence and Machine Learning', 'workshop', '2024-11-15', '09:00:00', '2024-11-15', '17:00:00', 1, 1, 100, '2024-11-10 23:59:59', 'published'),
('Tech Seminar: Future of Computing', 'Seminar on emerging technologies in computing', 'seminar', '2024-11-20', '14:00:00', '2024-11-20', '16:00:00', 2, 1, 80, '2024-11-18 23:59:59', 'published'),
('Cultural Fest 2024', 'Annual cultural festival with performances and competitions', 'cultural', '2024-12-01', '10:00:00', '2024-12-03', '22:00:00', 4, 1, 300, '2024-11-25 23:59:59', 'published'),
('Hackathon 2024', '48-hour coding competition for innovative solutions', 'hackathon', '2024-12-10', '09:00:00', '2024-12-12', '18:00:00', 3, 1, 50, '2024-12-05 23:59:59', 'published');



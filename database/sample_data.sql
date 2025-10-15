-- Seed organizer (password: organ)
INSERT INTO Organizers (organizer_name, email, password_hash)
VALUES ('Default Organizer', 'organizer@university.edu', SHA2('organ', 256));

-- Seed ~100 students (password = student_id as plaintext hashed)
-- Note: We will first insert students, then update their password_hash = SHA2(student_id, 256)
INSERT INTO Students (student_name, email, phone, department, year_of_study, enrollment_date)
VALUES
('Student 1', 's1@university.edu', '555000001', 'Computer Science', 2023, '2023-08-15'),
('Student 2', 's2@university.edu', '555000002', 'Information Technology', 2022, '2022-08-15'),
('Student 3', 's3@university.edu', '555000003', 'Electronics', 2024, '2024-08-15'),
('Student 4', 's4@university.edu', '555000004', 'Mechanical', 2023, '2023-08-15'),
('Student 5', 's5@university.edu', '555000005', 'Civil', 2022, '2022-08-15'),
('Student 6', 's6@university.edu', '555000006', 'Computer Science', 2024, '2024-08-15'),
('Student 7', 's7@university.edu', '555000007', 'Information Technology', 2023, '2023-08-15'),
('Student 8', 's8@university.edu', '555000008', 'Electronics', 2022, '2022-08-15'),
('Student 9', 's9@university.edu', '555000009', 'Mechanical', 2024, '2024-08-15'),
('Student 10', 's10@university.edu', '555000010', 'Civil', 2023, '2023-08-15'),
('Student 11', 's11@university.edu', '555000011', 'Computer Science', 2023, '2023-08-15'),
('Student 12', 's12@university.edu', '555000012', 'Information Technology', 2022, '2022-08-15'),
('Student 13', 's13@university.edu', '555000013', 'Electronics', 2024, '2024-08-15'),
('Student 14', 's14@university.edu', '555000014', 'Mechanical', 2023, '2023-08-15'),
('Student 15', 's15@university.edu', '555000015', 'Civil', 2022, '2022-08-15'),
('Student 16', 's16@university.edu', '555000016', 'Computer Science', 2024, '2024-08-15'),
('Student 17', 's17@university.edu', '555000017', 'Information Technology', 2023, '2023-08-15'),
('Student 18', 's18@university.edu', '555000018', 'Electronics', 2022, '2022-08-15'),
('Student 19', 's19@university.edu', '555000019', 'Mechanical', 2024, '2024-08-15'),
('Student 20', 's20@university.edu', '555000020', 'Civil', 2023, '2023-08-15'),
('Student 21', 's21@university.edu', '555000021', 'Computer Science', 2023, '2023-08-15'),
('Student 22', 's22@university.edu', '555000022', 'Information Technology', 2022, '2022-08-15'),
('Student 23', 's23@university.edu', '555000023', 'Electronics', 2024, '2024-08-15'),
('Student 24', 's24@university.edu', '555000024', 'Mechanical', 2023, '2023-08-15'),
('Student 25', 's25@university.edu', '555000025', 'Civil', 2022, '2022-08-15'),
('Student 26', 's26@university.edu', '555000026', 'Computer Science', 2024, '2024-08-15'),
('Student 27', 's27@university.edu', '555000027', 'Information Technology', 2023, '2023-08-15'),
('Student 28', 's28@university.edu', '555000028', 'Electronics', 2022, '2022-08-15'),
('Student 29', 's29@university.edu', '555000029', 'Mechanical', 2024, '2024-08-15'),
('Student 30', 's30@university.edu', '555000030', 'Civil', 2023, '2023-08-15'),
('Student 31', 's31@university.edu', '555000031', 'Computer Science', 2023, '2023-08-15'),
('Student 32', 's32@university.edu', '555000032', 'Information Technology', 2022, '2022-08-15'),
('Student 33', 's33@university.edu', '555000033', 'Electronics', 2024, '2024-08-15'),
('Student 34', 's34@university.edu', '555000034', 'Mechanical', 2023, '2023-08-15'),
('Student 35', 's35@university.edu', '555000035', 'Civil', 2022, '2022-08-15'),
('Student 36', 's36@university.edu', '555000036', 'Computer Science', 2024, '2024-08-15'),
('Student 37', 's37@university.edu', '555000037', 'Information Technology', 2023, '2023-08-15'),
('Student 38', 's38@university.edu', '555000038', 'Electronics', 2022, '2022-08-15'),
('Student 39', 's39@university.edu', '555000039', 'Mechanical', 2024, '2024-08-15'),
('Student 40', 's40@university.edu', '555000040', 'Civil', 2023, '2023-08-15'),
('Student 41', 's41@university.edu', '555000041', 'Computer Science', 2023, '2023-08-15'),
('Student 42', 's42@university.edu', '555000042', 'Information Technology', 2022, '2022-08-15'),
('Student 43', 's43@university.edu', '555000043', 'Electronics', 2024, '2024-08-15'),
('Student 44', 's44@university.edu', '555000044', 'Mechanical', 2023, '2023-08-15'),
('Student 45', 's45@university.edu', '555000045', 'Civil', 2022, '2022-08-15'),
('Student 46', 's46@university.edu', '555000046', 'Computer Science', 2024, '2024-08-15'),
('Student 47', 's47@university.edu', '555000047', 'Information Technology', 2023, '2023-08-15'),
('Student 48', 's48@university.edu', '555000048', 'Electronics', 2022, '2022-08-15'),
('Student 49', 's49@university.edu', '555000049', 'Mechanical', 2024, '2024-08-15'),
('Student 50', 's50@university.edu', '555000050', 'Civil', 2023, '2023-08-15');

-- Make passwords equal to student_id (hashed)
UPDATE Students SET password_hash = SHA2(CAST(student_id AS CHAR), 256) WHERE password_hash IS NULL;

-- Admin credentials note: admin login will be static (id=root, password=root) handled in backend auth.

-- Sample data for Smart Event Management System
-- This file contains sample data to populate the database for testing

USE smart_event_management;

-- Insert sample registrations
INSERT INTO Registrations (student_id, event_id, status) VALUES
(1, 1, 'registered'),
(2, 1, 'registered'),
(3, 1, 'registered'),
(4, 1, 'registered'),
(5, 1, 'registered'),
(1, 2, 'registered'),
(2, 2, 'registered'),
(3, 2, 'registered'),
(4, 3, 'registered'),
(5, 3, 'registered'),
(1, 4, 'registered'),
(2, 4, 'registered');

-- Insert sample attendance records
INSERT INTO Attendance (student_id, event_id, check_in_time, attendance_status) VALUES
(1, 1, '2024-11-15 08:45:00', 'present'),
(2, 1, '2024-11-15 09:15:00', 'late'),
(3, 1, '2024-11-15 08:50:00', 'present'),
(4, 1, '2024-11-15 09:00:00', 'present'),
(5, 1, NULL, 'absent');

-- Insert sample notifications
INSERT INTO Notifications (recipient_id, event_id, title, message, notification_type, status, sent_at) VALUES
(1, 1, 'Event Reminder', 'AI Workshop 2024 is tomorrow at 9:00 AM. Please arrive 15 minutes early.', 'email', 'sent', '2024-11-14 18:00:00'),
(2, 1, 'Event Reminder', 'AI Workshop 2024 is tomorrow at 9:00 AM. Please arrive 15 minutes early.', 'email', 'sent', '2024-11-14 18:00:00'),
(3, 1, 'Event Reminder', 'AI Workshop 2024 is tomorrow at 9:00 AM. Please arrive 15 minutes early.', 'email', 'sent', '2024-11-14 18:00:00'),
(4, 1, 'Event Reminder', 'AI Workshop 2024 is tomorrow at 9:00 AM. Please arrive 15 minutes early.', 'email', 'sent', '2024-11-14 18:00:00'),
(5, 1, 'Event Reminder', 'AI Workshop 2024 is tomorrow at 9:00 AM. Please arrive 15 minutes early.', 'email', 'sent', '2024-11-14 18:00:00'),
(1, 2, 'New Event Notification', 'Tech Seminar: Future of Computing has been scheduled for 2024-11-20 at 2:00 PM.', 'in_app', 'sent', '2024-11-15 10:00:00'),
(2, 2, 'New Event Notification', 'Tech Seminar: Future of Computing has been scheduled for 2024-11-20 at 2:00 PM.', 'in_app', 'sent', '2024-11-15 10:00:00'),
(3, 2, 'New Event Notification', 'Tech Seminar: Future of Computing has been scheduled for 2024-11-20 at 2:00 PM.', 'in_app', 'sent', '2024-11-15 10:00:00');

-- Update some events to show different statuses
UPDATE Events SET status = 'completed' WHERE event_id = 1;
UPDATE Events SET status = 'published' WHERE event_id = 2;
UPDATE Events SET status = 'published' WHERE event_id = 3;
UPDATE Events SET status = 'published' WHERE event_id = 4;

-- Add some historical events for AI analysis
INSERT INTO Events (event_name, description, event_type, start_date, start_time, end_date, end_time, venue_id, organizer_id, max_participants, registration_deadline, status) VALUES
('Python Workshop', 'Introduction to Python programming', 'workshop', '2024-10-15', '10:00:00', '2024-10-15', '16:00:00', 2, 1, 50, '2024-10-10 23:59:59', 'completed'),
('Web Development Bootcamp', 'Full-stack web development course', 'workshop', '2024-09-20', '09:00:00', '2024-09-22', '17:00:00', 1, 2, 100, '2024-09-15 23:59:59', 'completed'),
('Data Science Seminar', 'Introduction to data science and analytics', 'seminar', '2024-08-25', '14:00:00', '2024-08-25', '17:00:00', 2, 3, 80, '2024-08-20 23:59:59', 'completed'),
('Cultural Night', 'Annual cultural performance night', 'cultural', '2024-07-15', '18:00:00', '2024-07-15', '23:00:00', 4, 4, 200, '2024-07-10 23:59:59', 'completed');

-- Add registrations for historical events
INSERT INTO Registrations (student_id, event_id, status) VALUES
(1, 5, 'attended'),
(2, 5, 'attended'),
(3, 5, 'attended'),
(4, 5, 'attended'),
(5, 5, 'no_show'),
(1, 6, 'attended'),
(2, 6, 'attended'),
(3, 6, 'attended'),
(4, 6, 'attended'),
(5, 6, 'attended'),
(1, 7, 'attended'),
(2, 7, 'attended'),
(3, 7, 'attended'),
(4, 7, 'attended'),
(5, 7, 'attended'),
(1, 8, 'attended'),
(2, 8, 'attended'),
(3, 8, 'attended'),
(4, 8, 'attended'),
(5, 8, 'attended');

-- Add attendance for historical events
INSERT INTO Attendance (student_id, event_id, check_in_time, attendance_status) VALUES
(1, 5, '2024-10-15 09:45:00', 'present'),
(2, 5, '2024-10-15 10:15:00', 'late'),
(3, 5, '2024-10-15 09:50:00', 'present'),
(4, 5, '2024-10-15 10:00:00', 'present'),
(5, 5, NULL, 'absent'),
(1, 6, '2024-09-20 08:45:00', 'present'),
(2, 6, '2024-09-20 09:00:00', 'present'),
(3, 6, '2024-09-20 08:50:00', 'present'),
(4, 6, '2024-09-20 09:00:00', 'present'),
(5, 6, '2024-09-20 09:15:00', 'late'),
(1, 7, '2024-08-25 13:45:00', 'present'),
(2, 7, '2024-08-25 14:00:00', 'present'),
(3, 7, '2024-08-25 13:50:00', 'present'),
(4, 7, '2024-08-25 14:00:00', 'present'),
(5, 7, '2024-08-25 14:00:00', 'present'),
(1, 8, '2024-07-15 17:45:00', 'present'),
(2, 8, '2024-07-15 18:00:00', 'present'),
(3, 8, '2024-07-15 17:50:00', 'present'),
(4, 8, '2024-07-15 18:00:00', 'present'),
(5, 8, '2024-07-15 18:00:00', 'present');



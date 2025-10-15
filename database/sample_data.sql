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



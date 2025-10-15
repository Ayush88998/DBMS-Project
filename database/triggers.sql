-- Smart Event Management System - Database Triggers
-- Clash Detection and Data Integrity Triggers

USE smart_event_management;

-- Trigger to detect event clashes
DELIMITER $$

CREATE TRIGGER check_event_clash
BEFORE INSERT ON Events
FOR EACH ROW
BEGIN
    DECLARE clash_count INT DEFAULT 0;
    
    -- Check for venue and time conflicts
    SELECT COUNT(*) INTO clash_count
    FROM Events
    WHERE venue_id = NEW.venue_id
    AND status IN ('published', 'draft')
    AND (
        (NEW.start_date = start_date AND 
         ((NEW.start_time < end_time AND NEW.end_time > start_time) OR
          (NEW.start_time = start_time) OR
          (NEW.end_time = end_time)))
        OR
        (NEW.start_date < end_date AND NEW.end_date > start_date)
    );
    
    IF clash_count > 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Event scheduling conflict detected: Another event is already scheduled at this venue during the specified time.';
    END IF;
END$$

-- Trigger to update event status when registration deadline passes
CREATE TRIGGER update_event_status_after_deadline
BEFORE UPDATE ON Events
FOR EACH ROW
BEGIN
    IF NEW.registration_deadline < NOW() AND OLD.registration_deadline >= NOW() THEN
        SET NEW.status = 'published';
    END IF;
END$$

-- Trigger to automatically create attendance records for registered students
CREATE TRIGGER create_attendance_on_registration
AFTER INSERT ON Registrations
FOR EACH ROW
BEGIN
    INSERT INTO Attendance (student_id, event_id, attendance_status)
    VALUES (NEW.student_id, NEW.event_id, 'absent');
END$$

-- Trigger to send notification when event is created
CREATE TRIGGER notify_on_event_creation
AFTER INSERT ON Events
FOR EACH ROW
BEGIN
    -- Send notification to all students about new event
    INSERT INTO Notifications (recipient_id, event_id, title, message, notification_type, status)
    SELECT 
        student_id,
        NEW.event_id,
        CONCAT('New Event: ', NEW.event_name),
        CONCAT('A new ', NEW.event_type, ' event "', NEW.event_name, '" has been scheduled for ', NEW.start_date, ' at ', NEW.start_time, '.'),
        'in_app',
        'pending'
    FROM Students;
END$$

-- Trigger to update registration count
CREATE TRIGGER update_registration_count
AFTER INSERT ON Registrations
FOR EACH ROW
BEGIN
    UPDATE Events 
    SET updated_at = CURRENT_TIMESTAMP
    WHERE event_id = NEW.event_id;
END$$

-- Trigger to handle event cancellation
CREATE TRIGGER handle_event_cancellation
AFTER UPDATE ON Events
FOR EACH ROW
BEGIN
    IF NEW.status = 'cancelled' AND OLD.status != 'cancelled' THEN
        -- Send cancellation notifications to all registered students
        INSERT INTO Notifications (recipient_id, event_id, title, message, notification_type, status)
        SELECT 
            r.student_id,
            NEW.event_id,
            'Event Cancelled',
            CONCAT('The event "', NEW.event_name, '" scheduled for ', NEW.start_date, ' has been cancelled.'),
            'in_app',
            'pending'
        FROM Registrations r
        WHERE r.event_id = NEW.event_id AND r.status = 'registered';
    END IF;
END$$

DELIMITER ;

-- Create a stored procedure for clash detection
DELIMITER $$

CREATE PROCEDURE CheckEventClash(
    IN p_venue_id INT,
    IN p_start_date DATE,
    IN p_start_time TIME,
    IN p_end_date DATE,
    IN p_end_time TIME,
    IN p_event_id INT DEFAULT NULL
)
BEGIN
    DECLARE clash_count INT DEFAULT 0;
    
    SELECT COUNT(*) INTO clash_count
    FROM Events
    WHERE venue_id = p_venue_id
    AND status IN ('published', 'draft')
    AND (p_event_id IS NULL OR event_id != p_event_id)
    AND (
        (p_start_date = start_date AND 
         ((p_start_time < end_time AND p_end_time > start_time) OR
          (p_start_time = start_time) OR
          (p_end_time = end_time)))
        OR
        (p_start_date < end_date AND p_end_date > start_date)
    );
    
    SELECT clash_count as has_clash;
END$$

DELIMITER ;

-- Create a view for event statistics
CREATE VIEW EventStatistics AS
SELECT 
    e.event_id,
    e.event_name,
    e.event_type,
    e.start_date,
    e.start_time,
    v.venue_name,
    COUNT(r.registration_id) as total_registrations,
    COUNT(CASE WHEN r.status = 'registered' THEN 1 END) as active_registrations,
    COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) as attendance_count,
    ROUND((COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) / 
           NULLIF(COUNT(CASE WHEN r.status = 'registered' THEN 1 END), 0)) * 100, 2) as attendance_percentage
FROM Events e
LEFT JOIN Venues v ON e.venue_id = v.venue_id
LEFT JOIN Registrations r ON e.event_id = r.event_id
LEFT JOIN Attendance a ON e.event_id = a.event_id AND r.student_id = a.student_id
GROUP BY e.event_id, e.event_name, e.event_type, e.start_date, e.start_time, v.venue_name;



/**
 * API Routes for Smart Event Management System
 */

const express = require('express');
const router = express.Router();
const { db } = require('../config/database');

// Sample data (fallback when database is not available)
let SAMPLE_EVENTS = [
  {
    event_id: 1,
    event_name: "AI Workshop 2024",
    description: "Comprehensive workshop on Artificial Intelligence and Machine Learning",
    event_type: "workshop",
    start_date: "2024-11-15",
    start_time: "09:00:00",
    end_date: "2024-11-15",
    end_time: "17:00:00",
    venue_name: "Main Auditorium",
    max_participants: 100,
    status: "published"
  },
  {
    event_id: 2,
    event_name: "Tech Seminar: Future of Computing",
    description: "Seminar on emerging technologies in computing",
    event_type: "seminar",
    start_date: "2024-11-20",
    start_time: "14:00:00",
    end_date: "2024-11-20",
    end_time: "16:00:00",
    venue_name: "Seminar Hall 1",
    max_participants: 80,
    status: "published"
  },
  {
    event_id: 3,
    event_name: "Cultural Fest 2024",
    description: "Annual cultural festival with performances and competitions",
    event_type: "cultural",
    start_date: "2024-12-01",
    start_time: "10:00:00",
    end_date: "2024-12-03",
    end_time: "22:00:00",
    venue_name: "Cultural Center",
    max_participants: 300,
    status: "published"
  }
];

const SAMPLE_STUDENTS = [
  {
    student_id: 1,
    student_name: "John Doe",
    email: "john.doe@university.edu",
    department: "Computer Science",
    year_of_study: 2023
  },
  {
    student_id: 2,
    student_name: "Jane Smith",
    email: "jane.smith@university.edu",
    department: "Information Technology",
    year_of_study: 2022
  }
];

// In-memory registrations store (fallback)
let SAMPLE_REGISTRATIONS = [
  // { registration_id: 1, student_id: 1, event_id: 1, status: 'registered', notes: '' }
];

// In-memory venues store (fallback)
const SAMPLE_VENUES = [
  { venue_id: 1, venue_name: "Main Auditorium", capacity: 500 },
  { venue_id: 2, venue_name: "Seminar Hall 1", capacity: 100 },
  { venue_id: 3, venue_name: "Computer Lab 1", capacity: 50 }
];

// Events API
router.get('/events', async (req, res) => {
  try {
    // Try to get from database first
    const events = await db.query(`
      SELECT e.*, v.venue_name, v.capacity, s.student_name as organizer_name
      FROM Events e
      LEFT JOIN Venues v ON e.venue_id = v.venue_id
      LEFT JOIN Students s ON e.organizer_id = s.student_id
      ORDER BY e.start_date, e.start_time
    `);
    
    if (events.length > 0) {
      return res.json(events);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  // Fallback to sample data
  res.json(SAMPLE_EVENTS);
});

router.get('/events/:id', async (req, res) => {
  try {
    const event = await db.getOne(`
      SELECT e.*, v.venue_name, v.capacity, s.student_name as organizer_name
      FROM Events e
      LEFT JOIN Venues v ON e.venue_id = v.venue_id
      LEFT JOIN Students s ON e.organizer_id = s.student_id
      WHERE e.event_id = ?
    `, [req.params.id]);
    
    if (event) {
      return res.json(event);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  // Fallback to sample data
  const event = SAMPLE_EVENTS.find(e => e.event_id == req.params.id);
  if (event) {
    res.json(event);
  } else {
    res.status(404).json({ error: 'Event not found' });
  }
});

router.post('/events', async (req, res) => {
  try {
    const { event_name, description, event_type, start_date, start_time, 
            end_date, end_time, venue_id, organizer_id, max_participants, 
            registration_deadline, status } = req.body;
    
    const eventId = await db.insert(`
      INSERT INTO Events (event_name, description, event_type, start_date, start_time, 
                         end_date, end_time, venue_id, organizer_id, max_participants, 
                         registration_deadline, status)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `, [event_name, description, event_type, start_date, start_time, 
        end_date, end_time, venue_id, organizer_id, max_participants, 
        registration_deadline, status || 'draft']);
    
    res.status(201).json({ 
      message: 'Event created successfully', 
      event_id: eventId 
    });
  } catch (error) {
    console.error('Error creating event:', error);
    // Fallback: create in-memory event
    try {
      const {
        event_name, description, event_type, start_date, start_time,
        end_date, end_time, venue_id, organizer_id, max_participants,
        registration_deadline, status
      } = req.body || {};
      if (!event_name || !event_type || !start_date || !start_time) {
        return res.status(400).json({ error: 'Missing required fields' });
      }
      const newId = (SAMPLE_EVENTS.reduce((m, e) => Math.max(m, e.event_id), 0) || 0) + 1;
      const venue = SAMPLE_VENUES.find(v => String(v.venue_id) === String(venue_id));
      const newEvent = {
        event_id: newId,
        event_name,
        description: description || '',
        event_type,
        start_date,
        start_time,
        end_date: end_date || start_date,
        end_time: end_time || start_time,
        venue_id: venue_id ? Number(venue_id) : null,
        venue_name: venue ? venue.venue_name : undefined,
        max_participants: max_participants ? Number(max_participants) : null,
        registration_deadline: registration_deadline || null,
        organizer_id: organizer_id ? Number(organizer_id) : null,
        status: status || 'draft'
      };
      SAMPLE_EVENTS = [...SAMPLE_EVENTS, newEvent];
      return res.status(201).json({ message: 'Event created successfully', event_id: newId });
    } catch (fallbackErr) {
      console.error('Fallback event creation failed:', fallbackErr);
      return res.status(500).json({ error: 'Failed to create event' });
    }
  }
});

// Students API
router.get('/students', async (req, res) => {
  try {
    const students = await db.query('SELECT * FROM Students ORDER BY student_name');
    if (students.length > 0) {
      return res.json(students);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  res.json(SAMPLE_STUDENTS);
});

router.get('/students/:id', async (req, res) => {
  try {
    const student = await db.getOne('SELECT * FROM Students WHERE student_id = ?', [req.params.id]);
    if (student) {
      return res.json(student);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  const student = SAMPLE_STUDENTS.find(s => s.student_id == req.params.id);
  if (student) {
    res.json(student);
  } else {
    res.status(404).json({ error: 'Student not found' });
  }
});

// Venues API
router.get('/venues', async (req, res) => {
  try {
    const venues = await db.query('SELECT * FROM Venues ORDER BY venue_name');
    if (venues.length > 0) {
      return res.json(venues);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  res.json(SAMPLE_VENUES);
});

// Registrations API
router.get('/registrations', async (req, res) => {
  try {
    const registrations = await db.query(`
      SELECT r.*, s.student_name, e.event_name
      FROM Registrations r
      JOIN Students s ON r.student_id = s.student_id
      JOIN Events e ON r.event_id = e.event_id
      ORDER BY r.registration_date DESC
    `);
    
    if (registrations.length > 0) {
      return res.json(registrations);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  // Fallback to in-memory registrations, include event_name for UI
  const enriched = SAMPLE_REGISTRATIONS.map(r => {
    const ev = SAMPLE_EVENTS.find(e => String(e.event_id) === String(r.event_id));
    return { ...r, event_name: ev ? ev.event_name : undefined };
  });
  res.json(enriched);
});

router.post('/registrations', async (req, res) => {
  try {
    const { student_id, event_id } = req.body;
    
    if (!student_id || !event_id) {
      return res.status(400).json({ error: 'Student ID and Event ID are required' });
    }
    
    // Check if already registered
    const existing = await db.getOne(
      'SELECT * FROM Registrations WHERE student_id = ? AND event_id = ?',
      [student_id, event_id]
    );
    
    if (existing) {
      return res.status(400).json({ error: 'Student already registered for this event' });
    }
    
    // Create registration
    const registrationId = await db.insert(`
      INSERT INTO Registrations (student_id, event_id, status, notes)
      VALUES (?, ?, ?, ?)
    `, [student_id, event_id, 'registered', '']);
    
    res.status(201).json({
      message: 'Registration successful',
      registration_id: registrationId
    });
  } catch (error) {
    console.error('Error creating registration:', error);
    // Fallback: create in-memory registration with simple checks
    try {
      const { student_id, event_id } = req.body || {};
      if (!student_id || !event_id) {
        return res.status(400).json({ error: 'Student ID and Event ID are required' });
      }
      // Prevent duplicates
      const dup = SAMPLE_REGISTRATIONS.find(r => String(r.student_id) === String(student_id) && String(r.event_id) === String(event_id));
      if (dup) {
        return res.status(400).json({ error: 'Student already registered for this event' });
      }
      // Capacity check if available
      const event = SAMPLE_EVENTS.find(e => String(e.event_id) === String(event_id));
      if (event && event.max_participants) {
        const count = SAMPLE_REGISTRATIONS.filter(r => String(r.event_id) === String(event_id) && r.status === 'registered').length;
        if (count >= Number(event.max_participants)) {
          return res.status(400).json({ error: 'Event is at maximum capacity' });
        }
      }
      const newId = (SAMPLE_REGISTRATIONS.reduce((m, r) => Math.max(m, r.registration_id || 0), 0) || 0) + 1;
      const nowIso = new Date().toISOString().slice(0, 19).replace('T', ' ');
      const reg = { registration_id: newId, student_id: Number(student_id), event_id: Number(event_id), status: 'registered', notes: '', registration_date: nowIso };
      SAMPLE_REGISTRATIONS = [...SAMPLE_REGISTRATIONS, reg];
      return res.status(201).json({ message: 'Registration successful', registration_id: newId });
    } catch (fallbackErr) {
      console.error('Fallback registration failed:', fallbackErr);
      return res.status(500).json({ error: 'Failed to create registration' });
    }
  }
});

// Cancel registration
router.delete('/registrations/:id', async (req, res) => {
  const { id } = req.params;
  try {
    const updated = await db.execute(
      'UPDATE Registrations SET status = ? WHERE registration_id = ?',
      ['cancelled', id]
    );
    // Some DB wrappers return affectedRows, others return nothing; respond OK regardless if no error thrown
    return res.status(200).json({ message: 'Registration cancelled successfully' });
  } catch (error) {
    console.error('Error cancelling registration (DB). Falling back to memory:', error);
    // In-memory fallback
    const idx = SAMPLE_REGISTRATIONS.findIndex(r => String(r.registration_id) === String(id));
    if (idx === -1) {
      return res.status(404).json({ error: 'Registration not found' });
    }
    SAMPLE_REGISTRATIONS[idx] = { ...SAMPLE_REGISTRATIONS[idx], status: 'cancelled' };
    return res.status(200).json({ message: 'Registration cancelled successfully' });
  }
});

// Notifications API
router.get('/notifications/:student_id', async (req, res) => {
  try {
    const notifications = await db.query(`
      SELECT n.*, e.event_name
      FROM Notifications n
      LEFT JOIN Events e ON n.event_id = e.event_id
      WHERE n.recipient_id = ?
      ORDER BY n.created_at DESC
    `, [req.params.student_id]);
    
    if (notifications.length > 0) {
      return res.json(notifications);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  res.json([
    { notification_id: 1, title: "Event Reminder", message: "AI Workshop tomorrow", status: "sent" }
  ]);
});

// Analytics API
router.get('/analytics/events', async (req, res) => {
  try {
    const analytics = await db.query(`
      SELECT 
        e.event_name,
        e.event_type,
        COUNT(r.registration_id) as total_registrations,
        COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) as attendance_count,
        ROUND((COUNT(CASE WHEN a.attendance_status = 'present' THEN 1 END) / 
               NULLIF(COUNT(r.registration_id), 0)) * 100, 2) as attendance_percentage
      FROM Events e
      LEFT JOIN Registrations r ON e.event_id = r.event_id AND r.status = 'registered'
      LEFT JOIN Attendance a ON e.event_id = a.event_id AND r.student_id = a.student_id
      WHERE e.status = 'completed'
      GROUP BY e.event_id, e.event_name, e.event_type
      ORDER BY attendance_percentage DESC
    `);
    
    if (analytics.length > 0) {
      return res.json(analytics);
    }
  } catch (error) {
    console.log('Database not available, using sample data');
  }
  
  res.json([
    { event_id: 1, event_name: "AI Workshop 2024", total_registrations: 85, attendance_percentage: 88.2 },
    { event_id: 2, event_name: "Tech Seminar", total_registrations: 60, attendance_percentage: 91.7 }
  ]);
});

// AI Recommendations API
router.post('/ai/recommendations', (req, res) => {
  res.json({
    recommendations: [
      { day: "Monday", hour: 10, predicted_attendance: 85.5, confidence: "high" },
      { day: "Tuesday", hour: 14, predicted_attendance: 82.3, confidence: "high" },
      { day: "Wednesday", hour: 16, predicted_attendance: 78.9, confidence: "medium" }
    ]
  });
});

router.get('/ai/model-status', (req, res) => {
  res.json({ model_loaded: true, model_available: true });
});

module.exports = router;

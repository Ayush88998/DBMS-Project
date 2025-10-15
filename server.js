/**
 * Smart Event Management System - Node.js/Express Server
 * Main application file with all API endpoints
 */

const express = require('express');
const cors = require('cors');
const path = require('path');
const helmet = require('helmet');
const compression = require('compression');
const rateLimit = require('express-rate-limit');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// Security middleware with relaxed CSP for our inline scripts and CDNs
app.use(
  helmet({
    contentSecurityPolicy: {
      useDefaults: true,
      directives: {
        defaultSrc: ["'self'"],
        scriptSrc: [
          "'self'",
          "'unsafe-inline'",
          'https://cdn.jsdelivr.net',
          'https://cdnjs.cloudflare.com'
        ],
        // Allow inline event handlers like onclick="..."
        scriptSrcAttr: ["'unsafe-inline'"],
        styleSrc: [
          "'self'",
          "'unsafe-inline'",
          'https://cdn.jsdelivr.net',
          'https://cdnjs.cloudflare.com'
        ],
        fontSrc: ["'self'", 'https://cdnjs.cloudflare.com', 'https://fonts.gstatic.com', 'data:'],
        imgSrc: ["'self'", 'data:'],
        // Permit API and CDN sourcemap fetches
        connectSrc: ["'self'", 'http://localhost:5000', 'https://cdn.jsdelivr.net', 'https://cdnjs.cloudflare.com'],
        objectSrc: ["'none'"]
      }
    },
    crossOriginEmbedderPolicy: false,
    crossOriginOpenerPolicy: { policy: 'same-origin' },
    crossOriginResourcePolicy: { policy: 'same-origin' }
  })
);
app.use(compression());

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100 // limit each IP to 100 requests per windowMs
});
app.use('/api/', limiter);

// CORS configuration
app.use(cors({
  origin: process.env.FRONTEND_URL || 'http://localhost:3000',
  credentials: true
}));

// Body parsing middleware
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));

// Serve static files from frontend directory, but do not auto-serve index.html on '/'
app.use(express.static(path.join(__dirname, 'frontend'), { index: false }));

// Sample data (same as Python version)
const SAMPLE_EVENTS = [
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

// Routes
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'frontend', 'login.html'));
});

app.get('/admin.html', (req, res) => {
  res.sendFile(path.join(__dirname, 'frontend', 'admin.html'));
});

// API Routes
const apiRoutes = require('./routes/api');
app.use('/api', apiRoutes);

// Error handling middleware
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ error: 'Something went wrong!' });
});

// 404 handler
app.use((req, res) => {
  res.status(404).json({ error: 'Route not found' });
});

// Start server
app.listen(PORT, () => {
  console.log('='.repeat(60));
  console.log('Smart Event Management System - Node.js Version');
  console.log('='.repeat(60));
  console.log(`Login Portal: http://localhost:${PORT}/`);
  console.log('');
  console.log('After login you will be redirected based on role.');
  console.log('');
  console.log('Demo with sample data - No database required!');
  console.log('='.repeat(60));
});

module.exports = app;

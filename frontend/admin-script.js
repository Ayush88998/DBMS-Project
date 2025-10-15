/**
 * Admin Dashboard JavaScript
 * Handles admin-specific functionality and analytics
 */

// Global variables
let events = [];
let students = [];
let analytics = [];
let venues = [];

// API Base URL
const API_BASE_URL = 'http://localhost:5000/api';

// Initialize admin dashboard
document.addEventListener('DOMContentLoaded', function() {
    initializeAdminDashboard();
    loadOverviewData();
    loadEvents();
    loadStudents();
    loadVenues();
    loadAnalytics();
    checkAIModelStatus();
});

/**
 * Initialize admin dashboard
 */
function initializeAdminDashboard() {
    // Set up event listeners
    setupAdminEventListeners();
    
    // Show overview by default
    showSection('overview');
    
    // Initialize charts
    initializeCharts();
}

/**
 * Set up admin event listeners
 */
function setupAdminEventListeners() {
    // Add any admin-specific event listeners here
}

/**
 * Show specific section
 */
function showSection(sectionName) {
    // Hide all sections
    const sections = document.querySelectorAll('.content-section');
    sections.forEach(section => {
        section.style.display = 'none';
    });
    
    // Show selected section
    const targetSection = document.getElementById(sectionName + '-section');
    if (targetSection) {
        targetSection.style.display = 'block';
        targetSection.classList.add('fade-in');
    }
    
    // Update navigation
    updateNavigation(sectionName);
    
    // Load section-specific data
    switch(sectionName) {
        case 'overview':
            loadOverviewData();
            break;
        case 'events':
            loadEvents();
            break;
        case 'students':
            loadStudents();
            break;
        case 'analytics':
            loadAnalytics();
            break;
        case 'ai-recommendations':
            loadAIRecommendations();
            break;
    }
}

/**
 * Update navigation active state
 */
function updateNavigation(activeSection) {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === '#' + activeSection) {
            link.classList.add('active');
        }
    });
}

/**
 * Load overview data
 */
async function loadOverviewData() {
    try {
        showLoading(true);
        
        // Load all data in parallel
        const [eventsResponse, studentsResponse, registrationsResponse, analyticsResponse] = await Promise.all([
            fetch(`${API_BASE_URL}/events`),
            fetch(`${API_BASE_URL}/students`),
            fetch(`${API_BASE_URL}/registrations`),
            fetch(`${API_BASE_URL}/analytics/events`)
        ]);
        
        const eventsData = await eventsResponse.json();
        const studentsData = await studentsResponse.json();
        const registrationsData = await registrationsResponse.json();
        const analyticsData = await analyticsResponse.json();
        
        // Update overview stats
        updateOverviewStats(eventsData, studentsData, registrationsData, analyticsData);
        
        // Load recent activity
        loadRecentActivity(eventsData, registrationsData);
        
        // Update charts
        updateOverviewCharts(eventsData, analyticsData);
        
    } catch (error) {
        console.error('Error loading overview data:', error);
        showAlert('Error loading overview data', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Update overview statistics
 */
function updateOverviewStats(events, students, registrations, analytics) {
    // Total events
    document.getElementById('total-events-admin').textContent = events.length;
    
    // Total students
    document.getElementById('total-students').textContent = students.length;
    
    // Total registrations
    document.getElementById('total-registrations').textContent = registrations.length;
    
    // Average attendance
    if (analytics.length > 0) {
        const avgAttendance = analytics.reduce((sum, event) => sum + (event.attendance_percentage || 0), 0) / analytics.length;
        document.getElementById('avg-attendance').textContent = avgAttendance.toFixed(1) + '%';
    }
}

/**
 * Load recent activity
 */
function loadRecentActivity(events, registrations) {
    const activityContainer = document.getElementById('recent-activity-list');
    if (!activityContainer) return;
    
    // Combine events and registrations for activity feed
    const activities = [];
    
    // Add recent events
    events.slice(0, 5).forEach(event => {
        activities.push({
            type: 'event',
            title: `Event "${event.event_name}" created`,
            time: event.created_at,
            icon: 'calendar-plus',
            color: 'primary'
        });
    });
    
    // Add recent registrations
    registrations.slice(0, 5).forEach(registration => {
        activities.push({
            type: 'registration',
            title: `New registration for event`,
            time: registration.registration_date,
            icon: 'user-plus',
            color: 'success'
        });
    });
    
    // Sort by time and take recent 10
    activities.sort((a, b) => new Date(b.time) - new Date(a.time)).slice(0, 10);
    
    if (activities.length === 0) {
        activityContainer.innerHTML = '<p class="text-muted">No recent activity</p>';
        return;
    }
    
    activityContainer.innerHTML = activities.map(activity => `
        <div class="d-flex align-items-center mb-3 p-2 border rounded">
            <div class="me-3">
                <i class="fas fa-${activity.icon} text-${activity.color}"></i>
            </div>
            <div class="flex-grow-1">
                <p class="mb-1">${activity.title}</p>
                <small class="text-muted">${formatDateTime(activity.time)}</small>
            </div>
        </div>
    `).join('');
}

/**
 * Load events for management
 */
async function loadEvents() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/events`);
        const data = await response.json();
        events = data;
        
        displayEventsTable(data);
        
    } catch (error) {
        console.error('Error loading events:', error);
        showAlert('Error loading events', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Display events in table
 */
function displayEventsTable(eventsData) {
    const tableBody = document.querySelector('#events-table tbody');
    if (!tableBody) return;
    
    if (eventsData.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="7" class="text-center text-muted">No events found</td></tr>';
        return;
    }
    
    tableBody.innerHTML = eventsData.map(event => `
        <tr>
            <td>${event.event_name}</td>
            <td><span class="badge bg-${getEventTypeColor(event.event_type)}">${event.event_type}</span></td>
            <td>${formatDate(event.start_date)}</td>
            <td>${event.venue_name || 'Not specified'}</td>
            <td>${event.total_registrations || 0}</td>
            <td><span class="badge bg-${getStatusColor(event.status)}">${event.status}</span></td>
            <td>
                <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-primary" onclick="viewEventDetails(${event.event_id})">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-outline-warning" onclick="editEvent(${event.event_id})">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="btn btn-outline-danger" onclick="deleteEvent(${event.event_id})">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </td>
        </tr>
    `).join('');
}

/**
 * Load students for management
 */
async function loadStudents() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/students`);
        const data = await response.json();
        students = data;
        
        displayStudentsTable(data);
        
    } catch (error) {
        console.error('Error loading students:', error);
        showAlert('Error loading students', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Display students in table
 */
function displayStudentsTable(studentsData) {
    const tableBody = document.querySelector('#students-table tbody');
    if (!tableBody) return;
    
    if (studentsData.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">No students found</td></tr>';
        return;
    }
    
    tableBody.innerHTML = studentsData.map(student => `
        <tr>
            <td>${student.student_name}</td>
            <td>${student.email}</td>
            <td>${student.department || 'Not specified'}</td>
            <td>${student.year_of_study || 'Not specified'}</td>
            <td>${getStudentRegistrations(student.student_id)}</td>
            <td>
                <div class="btn-group btn-group-sm">
                    <button class="btn btn-outline-primary" onclick="viewStudentDetails(${student.student_id})">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-outline-warning" onclick="editStudent(${student.student_id})">
                        <i class="fas fa-edit"></i>
                    </button>
                </div>
            </td>
        </tr>
    `).join('');
}

/**
 * Load analytics data
 */
async function loadAnalytics() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/analytics/events`);
        const data = await response.json();
        analytics = data;
        
        displayAnalyticsTable(data);
        updateAnalyticsCharts(data);
        
    } catch (error) {
        console.error('Error loading analytics:', error);
        showAlert('Error loading analytics', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Display analytics in table
 */
function displayAnalyticsTable(analyticsData) {
    const tableBody = document.querySelector('#analytics-table tbody');
    if (!tableBody) return;
    
    if (analyticsData.length === 0) {
        tableBody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">No analytics data found</td></tr>';
        return;
    }
    
    tableBody.innerHTML = analyticsData.map(event => `
        <tr>
            <td>${event.event_name}</td>
            <td><span class="badge bg-${getEventTypeColor(event.event_type)}">${event.event_type}</span></td>
            <td>${event.total_registrations || 0}</td>
            <td>${event.attendance_count || 0}</td>
            <td>${event.attendance_percentage || 0}%</td>
            <td>
                <div class="progress" style="height: 20px;">
                    <div class="progress-bar bg-${getPerformanceColor(event.attendance_percentage)}" 
                         style="width: ${event.attendance_percentage || 0}%">
                        ${event.attendance_percentage || 0}%
                    </div>
                </div>
            </td>
        </tr>
    `).join('');
}

/**
 * Load AI recommendations
 */
async function loadAIRecommendations() {
    try {
        showLoading(true);
        
        // Check AI model status
        const statusResponse = await fetch(`${API_BASE_URL}/ai/model-status`);
        const statusData = await statusResponse.json();
        
        displayAIModelStatus(statusData);
        
        // Load attendance patterns
        const patternsResponse = await fetch(`${API_BASE_URL}/ai/analyze-patterns`);
        const patternsData = await patternsResponse.json();
        
        if (patternsResponse.ok) {
            displayAIPatterns(patternsData.insights);
        }
        
    } catch (error) {
        console.error('Error loading AI recommendations:', error);
        showAlert('Error loading AI recommendations', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Display AI model status
 */
function displayAIModelStatus(statusData) {
    const statusContainer = document.getElementById('model-status');
    if (!statusContainer) return;
    
    statusContainer.innerHTML = `
        <div class="mb-3">
            <div class="d-flex justify-content-between">
                <span>Model Loaded</span>
                <span class="badge bg-${statusData.model_loaded ? 'success' : 'danger'}">
                    ${statusData.model_loaded ? 'Yes' : 'No'}
                </span>
            </div>
        </div>
        <div class="mb-3">
            <div class="d-flex justify-content-between">
                <span>Model Available</span>
                <span class="badge bg-${statusData.model_available ? 'success' : 'danger'}">
                    ${statusData.model_available ? 'Yes' : 'No'}
                </span>
            </div>
        </div>
        <div class="mb-3">
            <div class="d-flex justify-content-between">
                <span>Encoders Available</span>
                <span class="badge bg-${statusData.encoders_available ? 'success' : 'danger'}">
                    ${statusData.encoders_available ? 'Yes' : 'No'}
                </span>
            </div>
        </div>
    `;
}

/**
 * Display AI patterns
 */
function displayAIPatterns(insights) {
    const contentContainer = document.getElementById('ai-recommendations-content');
    if (!contentContainer) return;
    
    contentContainer.innerHTML = `
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">
                    <h5 class="card-title mb-0">Best Hours for Events</h5>
                </div>
                <div class="card-body">
                    ${Object.entries(insights.best_hours || {}).map(([hour, percentage]) => `
                        <div class="d-flex justify-content-between mb-2">
                            <span>${hour}:00</span>
                            <span class="badge bg-primary">${percentage.toFixed(1)}%</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        </div>
        <div class="col-md-6">
            <div class="card">
                <div class="card-header">
                    <h5 class="card-title mb-0">Best Days for Events</h5>
                </div>
                <div class="card-body">
                    ${Object.entries(insights.best_days || {}).map(([day, percentage]) => `
                        <div class="d-flex justify-content-between mb-2">
                            <span>${getDayName(day)}</span>
                            <span class="badge bg-success">${percentage.toFixed(1)}%</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        </div>
    `;
}

/**
 * Initialize charts
 */
function initializeCharts() {
    // Events by Type Chart
    const eventsByTypeCtx = document.getElementById('eventsByTypeChart');
    if (eventsByTypeCtx) {
        new Chart(eventsByTypeCtx, {
            type: 'doughnut',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    backgroundColor: [
                        '#FF6384',
                        '#36A2EB',
                        '#FFCE56',
                        '#4BC0C0',
                        '#9966FF'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
    
    // Monthly Trends Chart
    const monthlyTrendsCtx = document.getElementById('monthlyTrendsChart');
    if (monthlyTrendsCtx) {
        new Chart(monthlyTrendsCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Events',
                    data: [],
                    borderColor: '#36A2EB',
                    backgroundColor: 'rgba(54, 162, 235, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }
}

/**
 * Update overview charts
 */
function updateOverviewCharts(events, analytics) {
    // Update events by type chart
    const eventsByType = {};
    events.forEach(event => {
        eventsByType[event.event_type] = (eventsByType[event.event_type] || 0) + 1;
    });
    
    const eventsByTypeChart = Chart.getChart('eventsByTypeChart');
    if (eventsByTypeChart) {
        eventsByTypeChart.data.labels = Object.keys(eventsByType);
        eventsByTypeChart.data.datasets[0].data = Object.values(eventsByType);
        eventsByTypeChart.update();
    }
    
    // Update monthly trends chart
    const monthlyTrends = {};
    events.forEach(event => {
        const month = new Date(event.start_date).getMonth();
        monthlyTrends[month] = (monthlyTrends[month] || 0) + 1;
    });
    
    const monthlyTrendsChart = Chart.getChart('monthlyTrendsChart');
    if (monthlyTrendsChart) {
        const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
        monthlyTrendsChart.data.labels = months;
        monthlyTrendsChart.data.datasets[0].data = months.map((_, index) => monthlyTrends[index] || 0);
        monthlyTrendsChart.update();
    }
}

/**
 * Update analytics charts
 */
function updateAnalyticsCharts(analytics) {
    // Update attendance by type chart
    const attendanceByType = {};
    analytics.forEach(event => {
        if (!attendanceByType[event.event_type]) {
            attendanceByType[event.event_type] = { total: 0, count: 0 };
        }
        attendanceByType[event.event_type].total += event.attendance_percentage || 0;
        attendanceByType[event.event_type].count += 1;
    });
    
    const attendanceByTypeChart = Chart.getChart('attendanceByTypeChart');
    if (attendanceByTypeChart) {
        const labels = Object.keys(attendanceByType);
        const data = labels.map(type => attendanceByType[type].total / attendanceByType[type].count);
        
        attendanceByTypeChart.data.labels = labels;
        attendanceByTypeChart.data.datasets[0].data = data;
        attendanceByTypeChart.update();
    }
}

/**
 * AI Functions
 */
async function trainModel() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/ai/train-model`, {
            method: 'POST'
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('Model trained successfully!', 'success');
            checkAIModelStatus();
        } else {
            showAlert(result.error || 'Failed to train model', 'danger');
        }
        
    } catch (error) {
        console.error('Error training model:', error);
        showAlert('Error training model', 'danger');
    } finally {
        showLoading(false);
    }
}

async function analyzePatterns() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/ai/analyze-patterns`);
        const result = await response.json();
        
        if (response.ok) {
            showAlert('Pattern analysis completed!', 'success');
            displayAIPatterns(result.insights);
        } else {
            showAlert(result.error || 'Failed to analyze patterns', 'danger');
        }
        
    } catch (error) {
        console.error('Error analyzing patterns:', error);
        showAlert('Error analyzing patterns', 'danger');
    } finally {
        showLoading(false);
    }
}

async function optimizeSchedule() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/ai/optimize-schedule`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                events: events.map(event => ({
                    event_id: event.event_id,
                    event_name: event.event_name,
                    event_type: event.event_type,
                    venue_capacity: event.capacity,
                    current_attendance: event.attendance_percentage || 0
                }))
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('Schedule optimization completed!', 'success');
            displayOptimizationResults(result.optimized_schedule);
        } else {
            showAlert(result.error || 'Failed to optimize schedule', 'danger');
        }
        
    } catch (error) {
        console.error('Error optimizing schedule:', error);
        showAlert('Error optimizing schedule', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Event Management Functions
 */
function showCreateEventModal() {
    const modal = new bootstrap.Modal(document.getElementById('createEventModal'));
    modal.show();
}

async function createEvent() {
    try {
        const formData = {
            event_name: document.getElementById('eventName').value,
            event_type: document.getElementById('eventType').value,
            description: document.getElementById('eventDescription').value,
            start_date: document.getElementById('startDate').value,
            start_time: document.getElementById('startTime').value,
            end_date: document.getElementById('endDate').value,
            end_time: document.getElementById('endTime').value,
            venue_id: document.getElementById('venue').value,
            max_participants: document.getElementById('maxParticipants').value,
            organizer_id: 1 // Default organizer
        };
        
        const response = await fetch(`${API_BASE_URL}/events`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('Event created successfully!', 'success');
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('createEventModal'));
            modal.hide();
            
            // Refresh events
            loadEvents();
            loadOverviewData();
        } else {
            showAlert(result.error || 'Failed to create event', 'danger');
        }
        
    } catch (error) {
        console.error('Error creating event:', error);
        showAlert('Error creating event', 'danger');
    }
}

/**
 * Load venues for dropdown
 */
async function loadVenues() {
    try {
        const response = await fetch(`${API_BASE_URL}/venues`);
        const data = await response.json();
        venues = data;
        
        const venueSelect = document.getElementById('venue');
        if (venueSelect) {
            venueSelect.innerHTML = '<option value="">Select Venue</option>' +
                data.map(venue => `<option value="${venue.venue_id}">${venue.venue_name}</option>`).join('');
        }
        
    } catch (error) {
        console.error('Error loading venues:', error);
    }
}

/**
 * Check AI model status
 */
async function checkAIModelStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/ai/model-status`);
        const data = await response.json();
        
        const statusElement = document.getElementById('ai-status');
        if (statusElement) {
            statusElement.textContent = data.model_loaded ? 'Online' : 'Offline';
            statusElement.className = `badge bg-${data.model_loaded ? 'success' : 'danger'}`;
        }
        
    } catch (error) {
        console.error('Error checking AI model status:', error);
    }
}

/**
 * Utility functions
 */
function getEventTypeColor(type) {
    const colors = {
        'workshop': 'primary',
        'seminar': 'info',
        'cultural': 'warning',
        'hackathon': 'success',
        'conference': 'secondary'
    };
    return colors[type] || 'secondary';
}

function getPerformanceColor(percentage) {
    if (percentage >= 80) return 'success';
    if (percentage >= 60) return 'warning';
    return 'danger';
}

function getStudentRegistrations(studentId) {
    // This would need to be calculated from actual data
    return '0';
}

function getDayName(dayNumber) {
    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    return days[dayNumber] || 'Unknown';
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: 'numeric',
        minute: '2-digit'
    });
}

function showLoading(show) {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) {
        spinner.style.display = show ? 'block' : 'none';
    }
}

function showAlert(message, type) {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.top = '20px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.parentNode.removeChild(alertDiv);
        }
    }, 5000);
}





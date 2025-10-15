/**
 * Smart Event Management System - Frontend JavaScript
 * Handles all frontend interactions and API calls
 */

// Global variables
let currentUser = null;

let events = [];
let registrations = [];
let notifications = [];
let venues = [];

// API Base URL (same-origin to avoid CORS issues)
const API_BASE_URL = `${window.location.origin}/api`;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    loadDashboardData();
    loadEvents();
    loadVenues();
    loadRegistrations();
    loadNotifications();
});

/**
 * Initialize the application
 */
function initializeApp() {
    // Set up event listeners
    setupEventListeners();
    
    // Show dashboard by default
    showSection('dashboard');
    
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    // Restore session
    const saved = localStorage.getItem('currentUser');
    if (saved) {
        currentUser = JSON.parse(saved);
        updateAuthUI(true);
    } else {
        updateAuthUI(false);
    }
}

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // Search functionality
    const searchInput = document.getElementById('event-search');
    if (searchInput) {
        searchInput.addEventListener('input', filterEvents);
    }
    
    // Filter functionality
    const typeFilter = document.getElementById('event-type-filter');
    if (typeFilter) {
        typeFilter.addEventListener('change', filterEvents);
    }
    
    const venueFilter = document.getElementById('venue-filter');
    if (venueFilter) {
        venueFilter.addEventListener('change', filterEvents);
    }
    
    // Event filter buttons
    const filterButtons = document.querySelectorAll('input[name="event-filter"]');
    filterButtons.forEach(button => {
        button.addEventListener('change', filterEvents);
    });

    // Auth
    const loginBtn = document.getElementById('loginBtn');
    const logoutBtn = document.getElementById('logoutBtn');
    if (loginBtn) loginBtn.addEventListener('click', login);
    if (logoutBtn) logoutBtn.addEventListener('click', logout);

    const roleSelect = document.getElementById('roleSelect');
    if (roleSelect) {
        roleSelect.value = localStorage.getItem('role') || 'student';
        roleSelect.addEventListener('change', () => {
            if (currentUser) {
                // Prevent switching role while logged in
                roleSelect.value = localStorage.getItem('role') || 'student';
                showAlert('Logout to switch role.', 'warning');
                return;
            }
            setRole(roleSelect.value);
        });
        setRole(roleSelect.value, true);
    }

    document.getElementById('logoutBtn')?.addEventListener('click', function() {
        fetch('/api/auth/logout', { method: 'POST' })
          .then(res => res.json())
          .then(() => {
            window.location.href = 'login.html'; // Use 'login.html' for your login page
          });
      });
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
        case 'dashboard':
            loadDashboardData();
            break;
        case 'events':
            loadEvents();
            break;
        case 'registrations':
            loadRegistrations();
            break;
        case 'notifications':
            loadNotifications();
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
 * Load dashboard data
 */
async function loadDashboardData() {
    try {
        showLoading(true);
        
        // Load events
        const eventsResponse = await fetch(`${API_BASE_URL}/events`);
        const eventsData = await eventsResponse.json();
        events = eventsData;
        
        // Load registrations
        const registrationsResponse = await fetch(`${API_BASE_URL}/registrations`);
        const registrationsData = await registrationsResponse.json();
        registrations = registrationsData;
        
        // Load notifications (only if logged in)
        let notificationsData = [];
        if (currentUser && (currentUser.student_id || currentUser.organizer_id || currentUser.id)) {
            const userId = currentUser.student_id || currentUser.organizer_id || currentUser.id;
            const notificationsResponse = await fetch(`${API_BASE_URL}/notifications/${userId}`);
            notificationsData = await notificationsResponse.json();
            notifications = notificationsData;
        }
        
        // Update dashboard stats
        updateDashboardStats(eventsData, registrationsData, notificationsData);
        
        // Load recent events
        loadRecentEvents(eventsData);
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showAlert('Error loading dashboard data', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Update dashboard statistics
 */
function updateDashboardStats(events, registrations, notifications) {
    // Total events
    document.getElementById('total-events').textContent = events.length;
    
    // My registrations (coerce IDs to strings for reliable matching)
    const myRegistrations = currentUser ? registrations.filter(reg => String(reg.student_id) === String(currentUser.student_id)) : [];
    document.getElementById('my-registrations').textContent = myRegistrations.length;
    
    // Upcoming events
    const today = new Date();
    const upcomingEvents = events.filter(event => {
        const eventDate = new Date(event.start_date + ' ' + event.start_time);
        return eventDate > today && event.status === 'published';
    });
    document.getElementById('upcoming-events').textContent = upcomingEvents.length;
    
    // Notifications count
    const unreadNotifications = notifications.filter(notif => notif.status === 'pending');
    document.getElementById('notifications-count').textContent = unreadNotifications.length;
}

/**
 * Load recent events for dashboard
 */
function loadRecentEvents(eventsData) {
    const recentEventsContainer = document.getElementById('recent-events-list');
    if (!recentEventsContainer) return;
    
    // Get recent events (last 5)
    const recentEvents = eventsData
        .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
        .slice(0, 5);
    
    if (recentEvents.length === 0) {
        recentEventsContainer.innerHTML = '<p class="text-muted">No recent events</p>';
        return;
    }
    
    recentEventsContainer.innerHTML = recentEvents.map(event => `
        <div class="d-flex justify-content-between align-items-center mb-3 p-3 border rounded">
            <div>
                <h6 class="mb-1">${event.event_name}</h6>
                <small class="text-muted">${event.event_type} • ${event.venue_name}</small>
            </div>
            <div class="text-end">
                <span class="badge bg-${getStatusColor(event.status)}">${event.status}</span>
                <br>
                <small class="text-muted">${formatDate(event.start_date)}</small>
            </div>
        </div>
    `).join('');
}

/**
 * Load events
 */
async function loadEvents() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/events`);
        const data = await response.json();
        events = data;
        
        displayEvents(data);
        
    } catch (error) {
        console.error('Error loading events:', error);
        showAlert('Error loading events', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Display events
 */
function displayEvents(eventsData) {
    const eventsContainer = document.getElementById('events-list');
    if (!eventsContainer) return;
    
    if (eventsData.length === 0) {
        eventsContainer.innerHTML = '<div class="col-12"><p class="text-muted text-center">No events found</p></div>';
        return;
    }
    
    eventsContainer.innerHTML = eventsData.map(event => `
        <div class="col-md-6 col-lg-4 mb-4">
            <div class="card event-card h-100">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-3">
                        <span class="event-type-badge event-type-${event.event_type}">${event.event_type}</span>
                        <span class="badge bg-${getStatusColor(event.status)}">${event.status}</span>
                    </div>
                    
                    <h5 class="card-title">${event.event_name}</h5>
                    <p class="card-text text-muted">${event.description || 'No description available'}</p>
                    
                    <div class="mb-3">
                        <div class="d-flex align-items-center mb-2">
                            <i class="fas fa-calendar-alt me-2 text-primary"></i>
                            <span>${formatDate(event.start_date)}</span>
                        </div>
                        <div class="d-flex align-items-center mb-2">
                            <i class="fas fa-clock me-2 text-primary"></i>
                            <span>${formatTime(event.start_time)} - ${formatTime(event.end_time)}</span>
                        </div>
                        <div class="d-flex align-items-center mb-2">
                            <i class="fas fa-map-marker-alt me-2 text-primary"></i>
                            <span>${event.venue_name}</span>
                        </div>
                        <div class="d-flex align-items-center">
                            <i class="fas fa-users me-2 text-primary"></i>
                            <span>${event.max_participants || 'Unlimited'} participants</span>
                        </div>
                    </div>
                    
                    <div class="d-grid">
                        <button class="btn btn-primary" onclick="showEventDetails(${event.event_id})">
                            <i class="fas fa-eye me-2"></i>View Details
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

/**
 * Load venues for filter
 */
async function loadVenues() {
    try {
        const response = await fetch(`${API_BASE_URL}/venues`);
        const data = await response.json();
        venues = data;
        
        const venueFilter = document.getElementById('venue-filter');
        if (venueFilter) {
            venueFilter.innerHTML = '<option value="">All Venues</option>' +
                data.map(venue => `<option value="${venue.venue_id}">${venue.venue_name}</option>`).join('');
        }
        // Populate create-event modal select
        const createVenueSelect = document.getElementById('venue');
        if (createVenueSelect) {
            createVenueSelect.innerHTML = '<option value="">Select a venue</option>' +
                data.map(venue => `<option value="${venue.venue_id}">${venue.venue_name}</option>`).join('');
        }
        
    } catch (error) {
        console.error('Error loading venues:', error);
    }
}

/**
 * Load registrations
 */
async function loadRegistrations() {
    try {
        showLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/registrations`);
        const data = await response.json();
        registrations = data;
        
        // Filter registrations for current user (coerce IDs to strings)
        const myRegistrations = currentUser ? data.filter(reg => String(reg.student_id) === String(currentUser.student_id)) : [];
        displayRegistrations(myRegistrations);
        
    } catch (error) {
        console.error('Error loading registrations:', error);
        showAlert('Error loading registrations', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Display registrations
 */
function displayRegistrations(registrationsData) {
    const registrationsContainer = document.getElementById('registrations-list');
    if (!registrationsContainer) return;
    
    if (registrationsData.length === 0) {
        registrationsContainer.innerHTML = '<div class="col-12"><p class="text-muted text-center">No registrations found</p></div>';
        return;
    }
    
    registrationsContainer.innerHTML = registrationsData.map(registration => `
        <div class="col-md-6 col-lg-4 mb-4">
            <div class="card registration-card h-100">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-3">
                        <span class="badge bg-${getRegistrationStatusColor(registration.status)}">${registration.status}</span>
                        <small class="text-muted">${formatDate(registration.registration_date)}</small>
                    </div>
                    
                    <h5 class="card-title">${registration.event_name}</h5>
                    <p class="card-text text-muted">Registration ID: ${registration.registration_id}</p>
                    
                    <div class="d-flex justify-content-between align-items-center">
                        <small class="text-muted">Registered on ${formatDate(registration.registration_date)}</small>
                        ${registration.status === 'registered' ? 
                            `<button class="btn btn-sm btn-outline-danger" onclick="cancelRegistration(${registration.registration_id})">
                                Cancel
                            </button>` : ''
                        }
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

/**
 * Load notifications
 */
async function loadNotifications() {
    try {
        showLoading(true);
        
        if (!currentUser || !(currentUser.student_id || currentUser.organizer_id || currentUser.id)) {
            displayNotifications([]);
            return;
        }
        const userId = currentUser.student_id || currentUser.organizer_id || currentUser.id;
        const response = await fetch(`${API_BASE_URL}/notifications/${userId}`);
        const data = await response.json();
        notifications = data;
        
        displayNotifications(data);
        
    } catch (error) {
        console.error('Error loading notifications:', error);
        showAlert('Error loading notifications', 'danger');
    } finally {
        showLoading(false);
    }
}

/**
 * Display notifications
 */
function displayNotifications(notificationsData) {
    const notificationsContainer = document.getElementById('notifications-list');
    if (!notificationsContainer) return;
    
    if (notificationsData.length === 0) {
        notificationsContainer.innerHTML = '<div class="col-12"><p class="text-muted text-center">No notifications found</p></div>';
        return;
    }
    
    notificationsContainer.innerHTML = notificationsData.map(notification => `
        <div class="col-12 mb-3">
            <div class="card notification-item ${notification.status === 'pending' ? 'notification-unread' : ''}">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start">
                        <div class="flex-grow-1">
                            <h6 class="card-title mb-2">${notification.title}</h6>
                            <p class="card-text">${notification.message}</p>
                            <small class="text-muted">
                                <i class="fas fa-${getNotificationIcon(notification.notification_type)} me-1"></i>
                                ${notification.notification_type} • ${formatDate(notification.created_at)}
                            </small>
                        </div>
                        <span class="badge bg-${getNotificationStatusColor(notification.status)}">${notification.status}</span>
                    </div>
                </div>
            </div>
        </div>
    `).join('');
}

/**
 * Show event details modal
 */
async function showEventDetails(eventId) {
    try {
        const response = await fetch(`${API_BASE_URL}/events/${eventId}`);
        const event = await response.json();
        
        if (response.ok) {
            // Update modal content
            document.getElementById('eventModalTitle').textContent = event.event_name;
            
            const modalBody = document.getElementById('eventModalBody');
            modalBody.innerHTML = `
                <div class="row">
                    <div class="col-md-6">
                        <h6>Event Details</h6>
                        <p><strong>Type:</strong> ${event.event_type}</p>
                        <p><strong>Date:</strong> ${formatDate(event.start_date)}</p>
                        <p><strong>Time:</strong> ${formatTime(event.start_time)} - ${formatTime(event.end_time)}</p>
                        <p><strong>Venue:</strong> ${event.venue_name}</p>
                        <p><strong>Capacity:</strong> ${event.max_participants || 'Unlimited'}</p>
                        <p><strong>Status:</strong> <span class="badge bg-${getStatusColor(event.status)}">${event.status}</span></p>
                    </div>
                    <div class="col-md-6">
                        <h6>Description</h6>
                        <p>${event.description || 'No description available'}</p>
                        
                        <h6>Organizer</h6>
                        <p>${event.organizer_name || 'Not specified'}</p>
                    </div>
                </div>
            `;
            
            // Update register button
            const registerBtn = document.getElementById('registerBtn');
            registerBtn.textContent = 'Register';
            registerBtn.onclick = () => registerForEvent(eventId);
            
            // Show modal
            const modal = new bootstrap.Modal(document.getElementById('eventModal'));
            modal.show();
        } else {
            showAlert('Error loading event details', 'danger');
        }
        
    } catch (error) {
        console.error('Error loading event details:', error);
        showAlert('Error loading event details', 'danger');
    }
}

/**
 * Register for event
 */
async function registerForEvent(eventId) {
    try {
        if (!currentUser) {
            showAlert('Please login first (enter email top-right).', 'warning');
            return;
        }
        const response = await fetch(`${API_BASE_URL}/registrations`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                student_id: currentUser.student_id,
                event_id: eventId
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showAlert('Successfully registered for event!', 'success');
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('eventModal'));
            modal.hide();
            
            // Refresh data
            loadDashboardData();
            loadRegistrations();
        } else {
            showAlert(result.error || 'Registration failed', 'danger');
        }
        
    } catch (error) {
        console.error('Error registering for event:', error);
        showAlert('Error registering for event', 'danger');
    }
}

/**
 * Cancel registration
 */
async function cancelRegistration(registrationId) {
    if (!confirm('Are you sure you want to cancel this registration?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/registrations/${registrationId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showAlert('Registration cancelled successfully', 'success');
            loadRegistrations();
            loadDashboardData();
        } else {
            const result = await response.json();
            showAlert(result.error || 'Failed to cancel registration', 'danger');
        }
        
    } catch (error) {
        console.error('Error cancelling registration:', error);
        showAlert('Error cancelling registration', 'danger');
    }
}

/**
 * Filter events
 */
function filterEvents() {
    const searchTerm = document.getElementById('event-search').value.toLowerCase();
    const typeFilter = document.getElementById('event-type-filter').value;
    const venueFilter = document.getElementById('venue-filter').value;
    const eventFilter = document.querySelector('input[name="event-filter"]:checked').id;
    
    let filteredEvents = events;
    
    // Apply search filter
    if (searchTerm) {
        filteredEvents = filteredEvents.filter(event => 
            event.event_name.toLowerCase().includes(searchTerm) ||
            event.description.toLowerCase().includes(searchTerm)
        );
    }
    
    // Apply type filter
    if (typeFilter) {
        filteredEvents = filteredEvents.filter(event => event.event_type === typeFilter);
    }
    
    // Apply venue filter
    if (venueFilter) {
        filteredEvents = filteredEvents.filter(event => event.venue_id == venueFilter);
    }
    
    // Apply event filter
    switch(eventFilter) {
        case 'upcoming-events-filter':
            const today = new Date();
            filteredEvents = filteredEvents.filter(event => {
                const eventDate = new Date(event.start_date + ' ' + event.start_time);
                return eventDate > today && event.status === 'published';
            });
            break;
        case 'my-events-filter':
    const myEventIds = registrations
                .filter(reg => currentUser && reg.student_id === currentUser.student_id)
                .map(reg => reg.event_id);
            filteredEvents = filteredEvents.filter(event => myEventIds.includes(event.event_id));
            break;
    }
    
    displayEvents(filteredEvents);
}

/**
 * Utility functions
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function formatTime(timeString) {
    const time = new Date('2000-01-01 ' + timeString);
    return time.toLocaleTimeString('en-US', {
        hour: 'numeric',
        minute: '2-digit',
        hour12: true
    });
}

function getStatusColor(status) {
    const colors = {
        'published': 'success',
        'draft': 'warning',
        'cancelled': 'danger',
        'completed': 'info'
    };
    return colors[status] || 'secondary';
}

function getRegistrationStatusColor(status) {
    const colors = {
        'registered': 'success',
        'cancelled': 'danger',
        'attended': 'info',
        'no_show': 'warning'
    };
    return colors[status] || 'secondary';
}

function getNotificationStatusColor(status) {
    const colors = {
        'pending': 'warning',
        'sent': 'success',
        'failed': 'danger'
    };
    return colors[status] || 'secondary';
}

function getNotificationIcon(type) {
    const icons = {
        'email': 'envelope',
        'sms': 'phone',
        'in_app': 'bell'
    };
    return icons[type] || 'bell';
}

function showLoading(show) {
    const spinner = document.getElementById('loading-spinner');
    if (spinner) {
        spinner.style.display = show ? 'block' : 'none';
    }
}

// -----------------
// Auth helpers
// -----------------
async function login() {
    const emailInput = document.getElementById('loginEmail');
    const idOrEmail = (emailInput?.value || '').trim();
    const role = localStorage.getItem('role') || 'student';
    const password = idOrEmail; // per requirement: student password == student_id; organizer/admin as specified
    if (!idOrEmail) {
        showAlert('Enter student id/email (or organizer/admin email/id).', 'warning');
        return;
    }
    try {
        const res = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ role, idOrEmail, password })
        });
        const json = await res.json();
        if (!res.ok) {
            showAlert(json.error || 'Login failed', 'danger');
            return;
        }
        if (json.student) {
            currentUser = json.student;
        } else if (json.organizer) {
            currentUser = json.organizer;
        } else if (json.admin) {
            currentUser = json.admin;
        }
        localStorage.setItem('currentUser', JSON.stringify(currentUser));
        updateAuthUI(true);
        showAlert('Logged in', 'success');
        // refresh data scoped to user
        loadDashboardData();
        loadRegistrations();
        loadNotifications();
    } catch (e) {
        console.error('Login error', e);
        showAlert('Login error', 'danger');
    }
}

function logout() {
    currentUser = null;
    localStorage.removeItem('currentUser');
    updateAuthUI(false);
    showAlert('Logged out', 'info');
    loadDashboardData();
    loadRegistrations();
    loadNotifications();
}

function updateAuthUI(isLoggedIn) {
    const emailInput = document.getElementById('loginEmail');
    const loginBtn = document.getElementById('loginBtn');
    const logoutBtn = document.getElementById('logoutBtn');
    const nameSpan = document.getElementById('loggedInName');
    const roleSelect = document.getElementById('roleSelect');
    if (isLoggedIn) {
        if (emailInput) emailInput.classList.add('d-none');
        if (loginBtn) loginBtn.classList.add('d-none');
        if (logoutBtn) logoutBtn.classList.remove('d-none');
        if (nameSpan) {
            nameSpan.textContent = currentUser?.student_name || '';
            nameSpan.classList.remove('d-none');
        }
        if (roleSelect) roleSelect.classList.add('d-none');
        toggleOrganizerUI();
    } else {
        if (emailInput) {
            emailInput.classList.remove('d-none');
            emailInput.value = '';
        }
        if (loginBtn) loginBtn.classList.remove('d-none');
        if (logoutBtn) logoutBtn.classList.add('d-none');
        if (nameSpan) nameSpan.classList.add('d-none');
        if (roleSelect) roleSelect.classList.remove('d-none');
        toggleOrganizerUI();
    }
}

function setRole(role, initial=false) {
    localStorage.setItem('role', role);
    toggleOrganizerUI();
    if (!initial) {
        showAlert(`Switched role to ${role}`, 'info');
    }
}

function toggleOrganizerUI() {
    const role = localStorage.getItem('role') || 'student';
    const createBtn = document.getElementById('organizerCreateBtn');
    if (createBtn) {
        if (role === 'organizer' && currentUser) {
            createBtn.classList.remove('d-none');
        } else {
            createBtn.classList.add('d-none');
        }
    }
}

async function submitCreateEvent() {
    const role = localStorage.getItem('role') || 'student';
    if (role !== 'organizer') {
        showAlert('You must switch role to Organizer and login.', 'warning');
        return;
    }
    if (!currentUser) {
        showAlert('Please login first (enter email).', 'warning');
        return;
    }
    const payload = {
        event_name: document.getElementById('eventTitle').value,
        event_type: document.getElementById('eventType').value,
        description: document.getElementById('eventDescription').value,
        start_date: document.getElementById('startDate').value,
        start_time: document.getElementById('startTime').value,
        end_date: document.getElementById('endDate').value,
        end_time: document.getElementById('endTime').value,
        venue_id: document.getElementById('venue').value || null,
        organizer_id: currentUser.student_id,
        max_participants: document.getElementById('maxParticipants').value || null,
        status: 'draft'
    };
    try {
        const res = await fetch(`${API_BASE_URL}/events`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const json = await res.json();
        if (!res.ok) {
            showAlert(json.error || 'Failed to create event', 'danger');
            return;
        }
        showAlert('Event created (draft). Awaiting admin review.', 'success');
        const modal = bootstrap.Modal.getInstance(document.getElementById('createEventModal'));
        modal?.hide();
        loadEvents();
        loadDashboardData();
    } catch (e) {
        console.error(e);
        showAlert('Error creating event', 'danger');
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





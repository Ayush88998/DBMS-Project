# Smart Event Management System - Deployment Guide

## Prerequisites

### System Requirements
- **Operating System**: Windows 10/11, Linux (Ubuntu 18.04+), or macOS 10.14+
- **Python**: Version 3.8 or higher
- **MySQL**: Version 8.0 or higher
- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: At least 2GB free space

### Software Dependencies
- Python 3.8+
- MySQL 8.0+
- Git (for version control)
- pip (Python package manager)

## Installation Methods

### Method 1: Automated Installation (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-repo/smart-event-management.git
   cd smart-event-management
   ```

2. **Run the installation script**
   ```bash
   python install.py
   ```

3. **Follow the interactive prompts** to configure:
   - Database connection details
   - Email settings
   - Application configuration

### Method 2: Manual Installation

#### Step 1: Install Python Dependencies

```bash
# Install Python packages
pip install -r backend/requirements.txt

# Or using virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
```

#### Step 2: Set Up MySQL Database

1. **Install MySQL** (if not already installed)
   - Windows: Download from [MySQL website](https://dev.mysql.com/downloads/)
   - Linux: `sudo apt-get install mysql-server`
   - macOS: `brew install mysql`

2. **Start MySQL service**
   ```bash
   # Windows
   net start mysql
   
   # Linux/macOS
   sudo systemctl start mysql
   ```

3. **Create database and user**
   ```sql
   CREATE DATABASE smart_event_management;
   CREATE USER 'event_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON smart_event_management.* TO 'event_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

#### Step 3: Initialize Database Schema

```bash
# Run the database setup
mysql -u root -p < database/schema.sql
mysql -u root -p < database/triggers.sql
mysql -u root -p < database/sample_data.sql
```

#### Step 4: Configure Environment

1. **Copy environment template**
   ```bash
   cp backend/env_example.txt .env
   ```

2. **Update .env file** with your configuration:
   ```env
   DB_HOST=localhost
   DB_NAME=smart_event_management
   DB_USER=event_user
   DB_PASSWORD=your_password
   
   MAIL_SERVER=smtp.gmail.com
   MAIL_PORT=587
   MAIL_USERNAME=your-email@gmail.com
   MAIL_PASSWORD=your-app-password
   
   SECRET_KEY=your-secret-key-here
   DEBUG=false
   ```

## Running the Application

### Development Mode

```bash
# Start the Flask application
python backend/app.py

# Or using the startup scripts
# Windows
start_windows.bat

# Linux/macOS
./start_unix.sh
```

The application will be available at:
- **Student Portal**: http://localhost:5000
- **Admin Dashboard**: http://localhost:5000/admin.html
- **API**: http://localhost:5000/api

### Production Mode

#### Using Gunicorn (Linux/macOS)

```bash
# Install Gunicorn
pip install gunicorn

# Start the application
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

#### Using Waitress (Windows)

```bash
# Install Waitress
pip install waitress

# Start the application
waitress-serve --host=0.0.0.0 --port=5000 backend.app:app
```

#### Using Docker (Optional)

1. **Create Dockerfile**
   ```dockerfile
   FROM python:3.9-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY . .
   EXPOSE 5000
   
   CMD ["python", "backend/app.py"]
   ```

2. **Build and run**
   ```bash
   docker build -t smart-event-management .
   docker run -p 5000:5000 smart-event-management
   ```

## Configuration

### Database Configuration

Update the database settings in `backend/config.py` or use environment variables:

```python
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'database': os.environ.get('DB_NAME', 'smart_event_management'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', 'password'),
    'charset': 'utf8mb4'
}
```

### Email Configuration

Configure SMTP settings for email notifications:

```python
MAIL_CONFIG = {
    'server': os.environ.get('MAIL_SERVER', 'smtp.gmail.com'),
    'port': int(os.environ.get('MAIL_PORT', 587)),
    'username': os.environ.get('MAIL_USERNAME'),
    'password': os.environ.get('MAIL_PASSWORD')
}
```

### AI Model Configuration

Configure the AI recommendation engine:

```python
AI_CONFIG = {
    'model_path': os.environ.get('AI_MODEL_PATH', 'ai_module/models/'),
    'prediction_threshold': float(os.environ.get('AI_PREDICTION_THRESHOLD', 0.7))
}
```

## Background Services

### Scheduler Service

The system includes a background scheduler for automated tasks:

```bash
# Start the scheduler
python backend/scheduler.py

# Or run as a service
python -m backend.scheduler
```

**Scheduled Tasks:**
- Daily event reminders (9:00 AM)
- Hourly event reminders (2 hours before)
- Daily cleanup of old notifications (midnight)
- Hourly event status updates
- Daily analytics reports (6:00 PM)

### System Service (Linux/macOS)

Create a systemd service for automatic startup:

```bash
# Create service file
sudo nano /etc/systemd/system/smart-event-management.service
```

```ini
[Unit]
Description=Smart Event Management System
After=network.target mysql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/smart-event-management
ExecStart=/path/to/smart-event-management/venv/bin/python backend/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl enable smart-event-management
sudo systemctl start smart-event-management
```

## Security Considerations

### Production Security Checklist

- [ ] Change default database passwords
- [ ] Use strong secret keys
- [ ] Enable HTTPS/SSL
- [ ] Configure firewall rules
- [ ] Set up proper authentication
- [ ] Regular security updates
- [ ] Database backup strategy
- [ ] Log monitoring

### HTTPS Setup

1. **Obtain SSL certificates** (Let's Encrypt recommended)
2. **Configure reverse proxy** (Nginx/Apache)
3. **Update application settings**

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Monitoring and Maintenance

### Log Management

Configure logging in `backend/app.py`:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

### Database Backup

Create automated backup script:

```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
mysqldump -u root -p smart_event_management > backup_$DATE.sql
```

### Performance Monitoring

Monitor application performance:

```bash
# Install monitoring tools
pip install psutil

# Monitor system resources
python -c "import psutil; print(psutil.cpu_percent(), psutil.virtual_memory().percent)"
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check MySQL service status
   - Verify connection credentials
   - Ensure database exists

2. **Email Notifications Not Working**
   - Verify SMTP settings
   - Check email credentials
   - Test with a simple email

3. **AI Recommendations Not Working**
   - Ensure sufficient historical data
   - Check model training status
   - Verify data preprocessing

4. **Frontend Not Loading**
   - Check if backend is running
   - Verify CORS settings
   - Check browser console for errors

### Debug Mode

Enable debug mode for development:

```python
app.config['DEBUG'] = True
```

### Log Analysis

Check application logs:

```bash
# View recent logs
tail -f logs/app.log

# Search for errors
grep "ERROR" logs/app.log
```

## Scaling

### Horizontal Scaling

For high-traffic scenarios:

1. **Load Balancer** (Nginx/HAProxy)
2. **Multiple Application Instances**
3. **Database Replication**
4. **Caching Layer** (Redis)

### Vertical Scaling

- Increase server resources
- Optimize database queries
- Implement caching strategies
- Use CDN for static assets

## Support

For technical support:
- Check the documentation
- Review error logs
- Contact the development team
- Submit issues on GitHub

## Updates and Maintenance

### Regular Maintenance Tasks

1. **Database Optimization**
   ```sql
   OPTIMIZE TABLE Events, Registrations, Students;
   ```

2. **Log Rotation**
   ```bash
   logrotate /etc/logrotate.d/smart-event-management
   ```

3. **Security Updates**
   ```bash
   pip install --upgrade -r backend/requirements.txt
   ```

4. **Backup Verification**
   ```bash
   # Test backup restoration
   mysql -u root -p < backup_file.sql
   ```





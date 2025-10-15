"""
Scheduler for Smart Event Management System
Handles automated tasks like sending reminders and notifications
"""

import schedule
import time
import threading
from datetime import datetime, timedelta
from notification_service import NotificationService
import logging
import mysql.connector
from mysql.connector import Error

logger = logging.getLogger(__name__)

class EventScheduler:
    """Scheduler for automated event management tasks"""
    
    def __init__(self, db_config, mail_config, sms_config=None):
        self.db_config = db_config
        self.notification_service = NotificationService(db_config, mail_config, sms_config)
        self.running = False
        self.scheduler_thread = None
    
    def get_db_connection(self):
        """Create database connection"""
        try:
            connection = mysql.connector.connect(**self.db_config)
            return connection
        except Error as e:
            logger.error(f"Error connecting to database: {e}")
            return None
    
    def send_daily_reminders(self):
        """Send daily event reminders"""
        logger.info("Running daily reminder task...")
        
        try:
            connection = self.get_db_connection()
            if not connection:
                logger.error("Database connection failed")
                return
            
            cursor = connection.cursor(dictionary=True)
            
            # Get events starting tomorrow
            tomorrow = datetime.now() + timedelta(days=1)
            cursor.execute("""
                SELECT event_id, event_name, start_date, start_time
                FROM Events 
                WHERE start_date = %s AND status = 'published'
            """, (tomorrow.date(),))
            events = cursor.fetchall()
            
            for event in events:
                try:
                    result = self.notification_service.send_event_reminder(event['event_id'])
                    logger.info(f"Reminder sent for event {event['event_name']}: {result}")
                except Exception as e:
                    logger.error(f"Error sending reminder for event {event['event_id']}: {e}")
            
        except Error as e:
            logger.error(f"Error in daily reminders: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def send_hourly_reminders(self):
        """Send hourly reminders for events starting in 2 hours"""
        logger.info("Running hourly reminder task...")
        
        try:
            connection = self.get_db_connection()
            if not connection:
                logger.error("Database connection failed")
                return
            
            cursor = connection.cursor(dictionary=True)
            
            # Get events starting in 2 hours
            two_hours_later = datetime.now() + timedelta(hours=2)
            current_date = datetime.now().date()
            current_time = datetime.now().time()
            
            cursor.execute("""
                SELECT event_id, event_name, start_date, start_time
                FROM Events 
                WHERE start_date = %s AND start_time BETWEEN %s AND %s AND status = 'published'
            """, (current_date, current_time, two_hours_later.time()))
            events = cursor.fetchall()
            
            for event in events:
                try:
                    result = self.notification_service.send_event_reminder(event['event_id'], hours_before=2)
                    logger.info(f"2-hour reminder sent for event {event['event_name']}: {result}")
                except Exception as e:
                    logger.error(f"Error sending 2-hour reminder for event {event['event_id']}: {e}")
            
        except Error as e:
            logger.error(f"Error in hourly reminders: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def cleanup_old_notifications(self):
        """Clean up old notifications (older than 30 days)"""
        logger.info("Running cleanup task...")
        
        try:
            connection = self.get_db_connection()
            if not connection:
                logger.error("Database connection failed")
                return
            
            cursor = connection.cursor()
            
            # Delete notifications older than 30 days
            thirty_days_ago = datetime.now() - timedelta(days=30)
            cursor.execute("""
                DELETE FROM Notifications 
                WHERE created_at < %s AND status = 'sent'
            """, (thirty_days_ago,))
            
            deleted_count = cursor.rowcount
            connection.commit()
            
            logger.info(f"Cleaned up {deleted_count} old notifications")
            
        except Error as e:
            logger.error(f"Error in cleanup task: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def update_event_statuses(self):
        """Update event statuses based on current time"""
        logger.info("Running event status update task...")
        
        try:
            connection = self.get_db_connection()
            if not connection:
                logger.error("Database connection failed")
                return
            
            cursor = connection.cursor()
            
            # Update events that have ended to 'completed'
            current_datetime = datetime.now()
            cursor.execute("""
                UPDATE Events 
                SET status = 'completed' 
                WHERE status = 'published' 
                AND CONCAT(start_date, ' ', end_time) < %s
            """, (current_datetime.strftime('%Y-%m-%d %H:%M:%S'),))
            
            updated_count = cursor.rowcount
            connection.commit()
            
            logger.info(f"Updated {updated_count} events to completed status")
            
        except Error as e:
            logger.error(f"Error updating event statuses: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def generate_daily_report(self):
        """Generate daily activity report"""
        logger.info("Generating daily report...")
        
        try:
            connection = self.get_db_connection()
            if not connection:
                logger.error("Database connection failed")
                return
            
            cursor = connection.cursor(dictionary=True)
            
            # Get today's statistics
            today = datetime.now().date()
            
            # New events today
            cursor.execute("SELECT COUNT(*) as count FROM Events WHERE DATE(created_at) = %s", (today,))
            new_events = cursor.fetchone()['count']
            
            # New registrations today
            cursor.execute("SELECT COUNT(*) as count FROM Registrations WHERE DATE(registration_date) = %s", (today,))
            new_registrations = cursor.fetchone()['count']
            
            # Events happening today
            cursor.execute("SELECT COUNT(*) as count FROM Events WHERE start_date = %s", (today,))
            events_today = cursor.fetchone()['count']
            
            # Generate report
            report = f"""
            Daily Report - {today}
            ===================
            New Events: {new_events}
            New Registrations: {new_registrations}
            Events Today: {events_today}
            """
            
            logger.info(f"Daily report generated:\n{report}")
            
            # Store report in database (optional)
            cursor.execute("""
                INSERT INTO DailyReports (report_date, new_events, new_registrations, events_today, report_content)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                new_events = VALUES(new_events),
                new_registrations = VALUES(new_registrations),
                events_today = VALUES(events_today),
                report_content = VALUES(report_content)
            """, (today, new_events, new_registrations, events_today, report))
            
            connection.commit()
            
        except Error as e:
            logger.error(f"Error generating daily report: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def setup_schedule(self):
        """Set up the scheduled tasks"""
        # Daily reminders at 9 AM
        schedule.every().day.at("09:00").do(self.send_daily_reminders)
        
        # Hourly reminders
        schedule.every().hour.do(self.send_hourly_reminders)
        
        # Daily cleanup at midnight
        schedule.every().day.at("00:00").do(self.cleanup_old_notifications)
        
        # Update event statuses every hour
        schedule.every().hour.do(self.update_event_statuses)
        
        # Generate daily report at 6 PM
        schedule.every().day.at("18:00").do(self.generate_daily_report)
        
        logger.info("Scheduler tasks configured")
    
    def start_scheduler(self):
        """Start the scheduler in a separate thread"""
        if self.running:
            logger.warning("Scheduler is already running")
            return
        
        self.setup_schedule()
        self.running = True
        
        def run_scheduler():
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        self.scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("Scheduler started")
    
    def stop_scheduler(self):
        """Stop the scheduler"""
        self.running = False
        if self.scheduler_thread:
            self.scheduler_thread.join()
        
        logger.info("Scheduler stopped")
    
    def run_manual_task(self, task_name: str):
        """Run a specific task manually"""
        tasks = {
            'daily_reminders': self.send_daily_reminders,
            'hourly_reminders': self.send_hourly_reminders,
            'cleanup': self.cleanup_old_notifications,
            'update_statuses': self.update_event_statuses,
            'daily_report': self.generate_daily_report
        }
        
        if task_name in tasks:
            logger.info(f"Running manual task: {task_name}")
            tasks[task_name]()
        else:
            logger.error(f"Unknown task: {task_name}")

# Example usage
if __name__ == "__main__":
    # Configuration
    db_config = {
        'host': 'localhost',
        'database': 'smart_event_management',
        'user': 'root',
        'password': 'password',
        'charset': 'utf8mb4'
    }
    
    mail_config = {
        'server': 'smtp.gmail.com',
        'port': 587,
        'username': 'your-email@gmail.com',
        'password': 'your-app-password'
    }
    
    # Initialize scheduler
    scheduler = EventScheduler(db_config, mail_config)
    
    # Start scheduler
    scheduler.start_scheduler()
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Shutting down scheduler...")
        scheduler.stop_scheduler()





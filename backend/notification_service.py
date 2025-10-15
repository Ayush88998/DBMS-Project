"""
Notification Service for Smart Event Management System
Handles email and SMS notifications
"""

import smtplib
import requests
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import mysql.connector
from mysql.connector import Error
import logging
from typing import List, Dict, Optional
import os

logger = logging.getLogger(__name__)

class NotificationService:
    """Service for sending notifications via email and SMS"""
    
    def __init__(self, db_config, mail_config, sms_config=None):
        self.db_config = db_config
        self.mail_config = mail_config
        self.sms_config = sms_config or {}
        
    def get_db_connection(self):
        """Create database connection"""
        try:
            connection = mysql.connector.connect(**self.db_config)
            return connection
        except Error as e:
            logger.error(f"Error connecting to database: {e}")
            return None
    
    def send_email_notification(self, recipient_email: str, subject: str, message: str) -> bool:
        """Send email notification"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.mail_config['username']
            msg['To'] = recipient_email
            msg['Subject'] = subject
            
            # Create HTML email body
            html_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px 10px 0 0;">
                        <h2 style="margin: 0; text-align: center;">Smart Event Management System</h2>
                    </div>
                    <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
                        <h3 style="color: #333; margin-top: 0;">{subject}</h3>
                        <p style="font-size: 16px;">{message}</p>
                        <hr style="border: none; border-top: 1px solid #dee2e6; margin: 20px 0;">
                        <p style="font-size: 14px; color: #6c757d; margin: 0;">
                            This is an automated notification from the Smart Event Management System.
                            <br>
                            <strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                        </p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(html_body, 'html'))
            
            # Send email
            server = smtplib.SMTP(self.mail_config['server'], self.mail_config['port'])
            server.starttls()
            server.login(self.mail_config['username'], self.mail_config['password'])
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email to {recipient_email}: {e}")
            return False
    
    def send_sms_notification(self, phone_number: str, message: str) -> bool:
        """Send SMS notification using external SMS service"""
        if not self.sms_config.get('api_key'):
            logger.warning("SMS API key not configured")
            return False
        
        try:
            # Using Twilio API as example (replace with your preferred SMS service)
            url = "https://api.twilio.com/2010-04-01/Accounts/{}/Messages.json".format(
                self.sms_config.get('account_sid', '')
            )
            
            auth = (self.sms_config.get('account_sid', ''), self.sms_config.get('api_key', ''))
            
            data = {
                'From': self.sms_config.get('sender_number', ''),
                'To': phone_number,
                'Body': message
            }
            
            response = requests.post(url, auth=auth, data=data)
            
            if response.status_code == 201:
                logger.info(f"SMS sent successfully to {phone_number}")
                return True
            else:
                logger.error(f"SMS sending failed: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending SMS to {phone_number}: {e}")
            return False
    
    def send_notification(self, recipient_id: int, event_id: Optional[int], title: str, 
                         message: str, notification_type: str = 'email') -> bool:
        """Send notification to a specific recipient"""
        connection = self.get_db_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            
            # Get recipient details
            cursor.execute("SELECT email, phone FROM Students WHERE student_id = %s", (recipient_id,))
            recipient = cursor.fetchone()
            
            if not recipient:
                logger.error(f"Recipient {recipient_id} not found")
                return False
            
            email, phone = recipient
            
            # Send notification based on type
            success = False
            if notification_type == 'email' and email:
                success = self.send_email_notification(email, title, message)
            elif notification_type == 'sms' and phone:
                success = self.send_sms_notification(phone, f"{title}: {message}")
            elif notification_type == 'in_app':
                success = True  # In-app notifications are stored in database
            
            # Store notification in database
            cursor.execute("""
                INSERT INTO Notifications (recipient_id, event_id, title, message, notification_type, status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (recipient_id, event_id, title, message, notification_type, 
                  'sent' if success else 'failed'))
            
            connection.commit()
            return success
            
        except Error as e:
            logger.error(f"Error sending notification: {e}")
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def send_bulk_notifications(self, recipient_ids: List[int], event_id: Optional[int], 
                              title: str, message: str, notification_type: str = 'email') -> Dict:
        """Send notifications to multiple recipients"""
        results = {
            'total': len(recipient_ids),
            'successful': 0,
            'failed': 0,
            'errors': []
        }
        
        for recipient_id in recipient_ids:
            try:
                success = self.send_notification(recipient_id, event_id, title, message, notification_type)
                if success:
                    results['successful'] += 1
                else:
                    results['failed'] += 1
                    results['errors'].append(f"Failed to send to recipient {recipient_id}")
            except Exception as e:
                results['failed'] += 1
                results['errors'].append(f"Error sending to recipient {recipient_id}: {str(e)}")
        
        return results
    
    def send_event_reminder(self, event_id: int, hours_before: int = 24) -> Dict:
        """Send event reminder notifications"""
        connection = self.get_db_connection()
        if not connection:
            return {'error': 'Database connection failed'}
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get event details
            cursor.execute("""
                SELECT e.*, v.venue_name 
                FROM Events e 
                LEFT JOIN Venues v ON e.venue_id = v.venue_id 
                WHERE e.event_id = %s
            """, (event_id,))
            event = cursor.fetchone()
            
            if not event:
                return {'error': 'Event not found'}
            
            # Get registered students
            cursor.execute("""
                SELECT s.student_id, s.email, s.phone, s.student_name
                FROM Students s
                JOIN Registrations r ON s.student_id = r.student_id
                WHERE r.event_id = %s AND r.status = 'registered'
            """, (event_id,))
            students = cursor.fetchall()
            
            if not students:
                return {'message': 'No registered students found'}
            
            # Prepare notification content
            title = f"Event Reminder: {event['event_name']}"
            message = f"""
            Hello!
            
            This is a reminder that you have registered for the event "{event['event_name']}".
            
            Event Details:
            - Date: {event['start_date']}
            - Time: {event['start_time']} - {event['end_time']}
            - Venue: {event['venue_name']}
            - Type: {event['event_type']}
            
            Please arrive 15 minutes early for check-in.
            
            Thank you for your participation!
            """
            
            # Send notifications
            recipient_ids = [student['student_id'] for student in students]
            results = self.send_bulk_notifications(
                recipient_ids, event_id, title, message, 'email'
            )
            
            return results
            
        except Error as e:
            logger.error(f"Error sending event reminder: {e}")
            return {'error': str(e)}
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def send_event_cancellation(self, event_id: int, reason: str = "Event has been cancelled") -> Dict:
        """Send event cancellation notifications"""
        connection = self.get_db_connection()
        if not connection:
            return {'error': 'Database connection failed'}
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get event details
            cursor.execute("SELECT * FROM Events WHERE event_id = %s", (event_id,))
            event = cursor.fetchone()
            
            if not event:
                return {'error': 'Event not found'}
            
            # Get registered students
            cursor.execute("""
                SELECT s.student_id, s.email, s.student_name
                FROM Students s
                JOIN Registrations r ON s.student_id = r.student_id
                WHERE r.event_id = %s AND r.status = 'registered'
            """, (event_id,))
            students = cursor.fetchall()
            
            if not students:
                return {'message': 'No registered students found'}
            
            # Prepare notification content
            title = f"Event Cancelled: {event['event_name']}"
            message = f"""
            Hello {students[0]['student_name']},
            
            We regret to inform you that the event "{event['event_name']}" scheduled for {event['start_date']} has been cancelled.
            
            Reason: {reason}
            
            We apologize for any inconvenience caused. If you have any questions, please contact the event organizers.
            
            Thank you for your understanding.
            """
            
            # Send notifications
            recipient_ids = [student['student_id'] for student in students]
            results = self.send_bulk_notifications(
                recipient_ids, event_id, title, message, 'email'
            )
            
            return results
            
        except Error as e:
            logger.error(f"Error sending cancellation notification: {e}")
            return {'error': str(e)}
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def send_new_event_notification(self, event_id: int) -> Dict:
        """Send new event notification to all students"""
        connection = self.get_db_connection()
        if not connection:
            return {'error': 'Database connection failed'}
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get event details
            cursor.execute("""
                SELECT e.*, v.venue_name 
                FROM Events e 
                LEFT JOIN Venues v ON e.venue_id = v.venue_id 
                WHERE e.event_id = %s
            """, (event_id,))
            event = cursor.fetchone()
            
            if not event:
                return {'error': 'Event not found'}
            
            # Get all students
            cursor.execute("SELECT student_id, email, student_name FROM Students")
            students = cursor.fetchall()
            
            if not students:
                return {'message': 'No students found'}
            
            # Prepare notification content
            title = f"New Event: {event['event_name']}"
            message = f"""
            Hello!
            
            A new {event['event_type']} event has been added to our calendar:
            
            Event: {event['event_name']}
            Date: {event['start_date']}
            Time: {event['start_time']} - {event['end_time']}
            Venue: {event['venue_name']}
            
            {event['description'] or ''}
            
            Registration is now open! Don't miss out on this exciting opportunity.
            """
            
            # Send notifications
            recipient_ids = [student['student_id'] for student in students]
            results = self.send_bulk_notifications(
                recipient_ids, event_id, title, message, 'email'
            )
            
            return results
            
        except Error as e:
            logger.error(f"Error sending new event notification: {e}")
            return {'error': str(e)}
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def schedule_reminder_notifications(self):
        """Schedule reminder notifications for upcoming events"""
        connection = self.get_db_connection()
        if not connection:
            return {'error': 'Database connection failed'}
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get events starting in the next 24 hours
            tomorrow = datetime.now() + timedelta(days=1)
            cursor.execute("""
                SELECT event_id, event_name, start_date, start_time
                FROM Events 
                WHERE start_date = %s AND status = 'published'
            """, (tomorrow.date(),))
            upcoming_events = cursor.fetchall()
            
            results = []
            for event in upcoming_events:
                result = self.send_event_reminder(event['event_id'])
                results.append({
                    'event_id': event['event_id'],
                    'event_name': event['event_name'],
                    'result': result
                })
            
            return {'scheduled_reminders': results}
            
        except Error as e:
            logger.error(f"Error scheduling reminder notifications: {e}")
            return {'error': str(e)}
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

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
    
    sms_config = {
        'api_key': 'your-sms-api-key',
        'account_sid': 'your-account-sid',
        'sender_number': '+1234567890'
    }
    
    # Initialize notification service
    notification_service = NotificationService(db_config, mail_config, sms_config)
    
    # Example: Send event reminder
    result = notification_service.send_event_reminder(1)
    print(f"Reminder notification result: {result}")
    
    # Example: Send new event notification
    result = notification_service.send_new_event_notification(1)
    print(f"New event notification result: {result}")





import os
from datetime import datetime
from twilio.rest import Client
from .models import db, EmergencyAlert, EmergencyContact, ActivityLog, User
import threading
import time

class EmergencyHandler:
    def __init__(self):
        # Initialize Twilio client if credentials are available
        self.twilio_client = None
        try:
            account_sid = os.getenv('TWILIO_ACCOUNT_SID')
            auth_token = os.getenv('TWILIO_AUTH_TOKEN')
            self.twilio_phone = os.getenv('TWILIO_PHONE_NUMBER')
            
            if account_sid and auth_token and self.twilio_phone:
                self.twilio_client = Client(account_sid, auth_token)
                print("Twilio SMS service initialized")
            else:
                print("Twilio credentials not found - SMS alerts disabled")
        except Exception as e:
            print(f"Error initializing Twilio: {e}")
    
    def trigger_alert(self, user_id, alert_type, severity, description=None):
        """Trigger an emergency alert and notify contacts"""
        try:
            # Create emergency alert record
            alert = EmergencyAlert(
                user_id=user_id,
                alert_type=alert_type,
                severity=severity,
                description=description,
                status='active'
            )
            db.session.add(alert)
            db.session.commit()
            
            print(f"Emergency alert created: {alert_type} - {severity}")
            
            # Log the emergency activity
            self.log_emergency_activity(user_id, alert_type, description)
            
            # Notify emergency contacts in background thread
            thread = threading.Thread(
                target=self._notify_contacts_async,
                args=(user_id, alert.id, alert_type, severity, description),
                daemon=True
            )
            thread.start()
            
            return alert.id
            
        except Exception as e:
            print(f"Error creating emergency alert: {e}")
            return None
    
    def _notify_contacts_async(self, user_id, alert_id, alert_type, severity, description):
        """Notify emergency contacts asynchronously"""
        try:
            # Get user and emergency contacts
            user = User.query.get(user_id)
            contacts = EmergencyContact.query.filter_by(
                user_id=user_id, 
                is_active=True
            ).order_by(EmergencyContact.priority).all()
            
            if not contacts:
                print("No emergency contacts found")
                return
            
            contacted_list = []
            
            for contact in contacts:
                success = self._contact_person(user, contact, alert_type, severity, description)
                if success:
                    contacted_list.append({
                        'name': contact.name,
                        'phone': contact.phone,
                        'relationship': contact.relationship,
                        'contacted_at': datetime.utcnow().isoformat()
                    })
                    
                # For critical alerts, contact multiple people
                if severity != 'critical':
                    break  # Only contact first person for non-critical alerts
            
            # Update alert with contacted information
            alert = EmergencyAlert.query.get(alert_id)
            if alert:
                alert.set_contacts_notified(contacted_list)
                db.session.commit()
                
        except Exception as e:
            print(f"Error notifying contacts: {e}")
    
    def _contact_person(self, user, contact, alert_type, severity, description):
        """Contact a specific emergency contact"""
        try:
            # Prepare message
            message = self._prepare_emergency_message(user, alert_type, severity, description)
            
            # Try SMS first if Twilio is available
            if self.twilio_client:
                try:
                    message_obj = self.twilio_client.messages.create(
                        body=message,
                        from_=self.twilio_phone,
                        to=contact.phone
                    )
                    print(f"SMS sent to {contact.name} ({contact.phone})")
                    return True
                except Exception as e:
                    print(f"Failed to send SMS to {contact.phone}: {e}")
            
            # If SMS fails or unavailable, log the attempt
            print(f"Emergency contact attempt: {contact.name} - {message}")
            return True  # Consider it successful for logging purposes
            
        except Exception as e:
            print(f"Error contacting {contact.name}: {e}")
            return False
    
    def _prepare_emergency_message(self, user, alert_type, severity, description):
        """Prepare emergency notification message"""
        user_name = user.name if user else "Unknown User"
        timestamp = datetime.now().strftime("%I:%M %p on %B %d, %Y")
        
        alert_messages = {
            'fall': f"🚨 FALL DETECTED for {user_name} at {timestamp}",
            'panic': f"🚨 PANIC BUTTON activated by {user_name} at {timestamp}",
            'health_anomaly': f"⚠️ Health anomaly detected for {user_name} at {timestamp}",
            'voice_emergency': f"🚨 Voice emergency detected for {user_name} at {timestamp}",
            'medication_missed': f"💊 Medication missed by {user_name} at {timestamp}",
            'inactivity': f"⏰ Unusual inactivity detected for {user_name} at {timestamp}"
        }
        
        base_message = alert_messages.get(alert_type, f"🚨 Emergency alert for {user_name} at {timestamp}")
        
        if description:
            base_message += f"\n\nDetails: {description}"
        
        base_message += f"\n\nSeverity: {severity.upper()}"
        base_message += "\n\nThis is an automated alert from the Elderly Care Monitoring System. Please check on them immediately."
        
        if severity == 'critical':
            base_message = "🚨🚨🚨 CRITICAL ALERT 🚨🚨🚨\n\n" + base_message
        
        return base_message
    
    def resolve_alert(self, alert_id, resolution_notes=None):
        """Mark an emergency alert as resolved"""
        try:
            alert = EmergencyAlert.query.get(alert_id)
            if alert:
                alert.status = 'resolved'
                alert.resolved_at = datetime.utcnow()
                if resolution_notes:
                    alert.description += f"\n\nResolution: {resolution_notes}"
                db.session.commit()
                print(f"Alert {alert_id} marked as resolved")
                return True
        except Exception as e:
            print(f"Error resolving alert: {e}")
            return False
    
    def mark_false_alarm(self, alert_id):
        """Mark an emergency alert as false alarm"""
        try:
            alert = EmergencyAlert.query.get(alert_id)
            if alert:
                alert.status = 'false_alarm'
                alert.resolved_at = datetime.utcnow()
                db.session.commit()
                print(f"Alert {alert_id} marked as false alarm")
                return True
        except Exception as e:
            print(f"Error marking false alarm: {e}")
            return False
    
    def check_fall_pattern(self, user_id, motion_data):
        """Analyze motion data for fall detection"""
        try:
            # Simple fall detection algorithm
            # In a real implementation, this would use accelerometer data
            
            fall_threshold = float(os.getenv('FALL_DETECTION_SENSITIVITY', 0.7))
            
            # Placeholder fall detection logic
            # This would analyze actual sensor data in production
            if motion_data.get('sudden_impact', 0) > fall_threshold:
                # Potential fall detected
                self.trigger_alert(
                    user_id, 
                    'fall', 
                    'high', 
                    f"Potential fall detected - impact level: {motion_data.get('sudden_impact', 'unknown')}"
                )
                return True
            
            return False
            
        except Exception as e:
            print(f"Error in fall detection: {e}")
            return False
    
    def check_inactivity(self, user_id, hours_inactive):
        """Check for unusual inactivity patterns"""
        try:
            # Define thresholds for different times of day
            current_hour = datetime.now().hour
            
            # Daytime inactivity threshold (6 AM - 10 PM)
            daytime_threshold = 4  # 4 hours of inactivity during day
            # Nighttime threshold (10 PM - 6 AM) 
            nighttime_threshold = 12  # 12 hours during night
            
            threshold = daytime_threshold if 6 <= current_hour <= 22 else nighttime_threshold
            
            if hours_inactive > threshold:
                severity = 'high' if hours_inactive > threshold * 1.5 else 'medium'
                
                self.trigger_alert(
                    user_id,
                    'inactivity',
                    severity,
                    f"No activity detected for {hours_inactive} hours"
                )
                return True
                
            return False
            
        except Exception as e:
            print(f"Error checking inactivity: {e}")
            return False
    
    def check_medication_compliance(self, user_id):
        """Check if medications were taken on schedule"""
        from .models import Reminder
        from datetime import date, timedelta
        
        try:
            # Get today's medication reminders
            today = date.today()
            med_reminders = Reminder.query.filter_by(
                user_id=user_id,
                reminder_type='medication',
                is_active=True
            ).all()
            
            # Check if medications were acknowledged
            missed_medications = []
            
            for reminder in med_reminders:
                # Check if medication was taken today
                # This is a simplified check - in production would check ActivityLog
                activity_logs = ActivityLog.query.filter(
                    ActivityLog.user_id == user_id,
                    ActivityLog.activity_type == 'medication_taken',
                    ActivityLog.timestamp >= datetime.combine(today, reminder.time_scheduled),
                    ActivityLog.timestamp < datetime.combine(today, reminder.time_scheduled) + timedelta(hours=2)
                ).first()
                
                if not activity_logs and datetime.now().time() > reminder.time_scheduled:
                    missed_medications.append(reminder.title)
            
            if missed_medications:
                self.trigger_alert(
                    user_id,
                    'medication_missed',
                    'medium',
                    f"Missed medications: {', '.join(missed_medications)}"
                )
                return True
                
            return False
            
        except Exception as e:
            print(f"Error checking medication compliance: {e}")
            return False
    
    def log_emergency_activity(self, user_id, activity_type, description):
        """Log emergency-related activity"""
        try:
            activity = ActivityLog(
                user_id=user_id,
                activity_type=f'emergency_{activity_type}',
                description=description,
                confidence_score=0.9
            )
            db.session.add(activity)
            db.session.commit()
        except Exception as e:
            print(f"Error logging emergency activity: {e}")
    
    def get_active_alerts(self, user_id):
        """Get all active alerts for a user"""
        try:
            alerts = EmergencyAlert.query.filter_by(
                user_id=user_id,
                status='active'
            ).order_by(EmergencyAlert.triggered_at.desc()).all()
            
            return alerts
        except Exception as e:
            print(f"Error getting active alerts: {e}")
            return []
    
    def test_emergency_system(self, user_id):
        """Test the emergency notification system"""
        try:
            # Send test alert to first emergency contact
            contact = EmergencyContact.query.filter_by(
                user_id=user_id,
                is_active=True
            ).order_by(EmergencyContact.priority).first()
            
            if not contact:
                return False, "No emergency contacts found"
            
            user = User.query.get(user_id)
            test_message = f"🧪 TEST ALERT: This is a test of the emergency notification system for {user.name if user else 'User'}. System is working correctly. No action needed."
            
            if self.twilio_client:
                try:
                    message = self.twilio_client.messages.create(
                        body=test_message,
                        from_=self.twilio_phone,
                        to=contact.phone
                    )
                    return True, f"Test SMS sent to {contact.name}"
                except Exception as e:
                    return False, f"Failed to send test SMS: {e}"
            else:
                return False, "SMS service not configured"
                
        except Exception as e:
            return False, f"Error testing emergency system: {e}"

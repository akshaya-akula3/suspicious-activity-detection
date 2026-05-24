from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string

class NotificationManager:
    """Handle email and web notifications for suspicious activities"""
    
    @staticmethod
    def send_email_alert(activity):
        """
        Send email notification when suspicious activity is detected
        Args:
            activity: SuspiciousActivity instance
        """
        try:
            subject = f'⚠️ Suspicious Activity Detected - {activity.detected_by}'
            
            # Create email context
            context = {
                'activity_id': activity.id,
                'timestamp': activity.timestamp,
                'location': activity.detected_by,
                'confidence': activity.confidence_score,
                'description': activity.description,
            }
            
            # Simple text email
            message = f"""
            SUSPICIOUS ACTIVITY ALERT
            
            Activity ID: {activity.id}
            Location: {activity.detected_by}
            Time: {activity.timestamp}
            Confidence: {activity.confidence_score:.2f}%
            
            Description: {activity.description or 'No description provided'}
            
            Please review this activity in the admin panel.
            
            Visit: http://127.0.0.1:8000/admin/detection/suspiciousactivity/{activity.id}/change/
            """
            
            # Send email
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                ['admin@example.com'],  # Change this to your email
                fail_silently=True,
            )
            
            print(f"Email notification sent for activity {activity.id}")
            return True
        
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False
    
    @staticmethod
    def send_web_notification(activity):
        """
        Mark activity as notified
        Args:
            activity: SuspiciousActivity instance
        """
        try:
            activity.alert_sent = True
            activity.save()
            print(f"Web notification marked for activity {activity.id}")
            return True
        except Exception as e:
            print(f"Error in web notification: {str(e)}")
            return False
    
    @staticmethod
    def notify(activity):
        """
        Send all notifications for an activity
        Args:
            activity: SuspiciousActivity instance
        """
        # Send email alert
        NotificationManager.send_email_alert(activity)
        
        # Mark as notified
        NotificationManager.send_web_notification(activity)
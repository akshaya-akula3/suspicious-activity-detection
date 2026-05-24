from django.db import models
from django.utils import timezone

class SuspiciousActivity(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewing', 'Under Review'),
        ('confirmed', 'Confirmed'),
        ('false_alarm', 'False Alarm'),
    ]
    
    video_file = models.FileField(upload_to='videos/%Y/%m/%d/', null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    detected_by = models.CharField(max_length=100, blank=True, default='Unknown Camera')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending')
    confidence_score = models.FloatField(default=0.0)  # For model confidence
    alert_sent = models.BooleanField(default=False)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Activity at {self.timestamp}: {self.detected_by}"
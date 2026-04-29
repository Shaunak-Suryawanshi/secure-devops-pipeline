from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class FailedLoginAttempt(models.Model):
    """
    Model to track failed login attempts for security monitoring.
    This will be used in Phase 8 for threat detection.
    """
    username = models.CharField(max_length=150, db_index=True)
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(default=timezone.now)
    user_agent = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['username', 'timestamp']),
            models.Index(fields=['ip_address', 'timestamp']),
        ]
    
    def __str__(self):
        return f"Failed login for {self.username} from {self.ip_address} at {self.timestamp}"

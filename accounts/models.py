from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, blank=True, help_text="Contact number for notifications")
    address = models.CharField(max_length=255, blank=True, help_text="City or home address")
    blood_group = models.CharField(
        max_length=10,
        blank=True,
        choices=[
            ('A+', 'A+'), ('A-', 'A-'),
            ('B+', 'B+'), ('B-', 'B-'),
            ('AB+', 'AB+'), ('AB-', 'AB-'),
            ('O+', 'O+'), ('O-', 'O-'),
            ('Unknown', 'Unknown / Not Tested')
        ],
        default='Unknown'
    )
    emergency_notes = models.TextField(blank=True, help_text="Critical medical directives or allergies")
    email_notifications = models.BooleanField(default=True, help_text="Receive dose and appointment reminders by email")
    browser_reminders = models.BooleanField(default=True, help_text="Enable in-app browser reminder alerts")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()

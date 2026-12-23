from django.db import models
from django.contrib.auth.models import User
from family.models import FamilyMember
from datetime import date, datetime

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
        ('Rescheduled', 'Rescheduled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE, related_name='appointments')
    doctor_name = models.CharField(max_length=150, help_text="e.g. Dr. Rajesh Verma")
    specialty = models.CharField(max_length=100, blank=True, help_text="e.g. Cardiologist, Pediatrician, Dentist")
    clinic_or_hospital = models.CharField(max_length=200, help_text="e.g. Apollo Clinic, Fortis Hospital")
    appointment_date = models.DateField(default=date.today)
    appointment_time = models.TimeField(help_text="Format: HH:MM")
    visit_purpose = models.CharField(max_length=250, help_text="e.g. Routine BP checkup, Knee pain evaluation")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')
    notes = models.TextField(blank=True, help_text="Instructions, fasting prerequisites, question list")
    follow_up_date = models.DateField(null=True, blank=True, help_text="Optional follow up date suggested by doctor")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['appointment_date', 'appointment_time']

    def __str__(self):
        return f"{self.doctor_name} with {self.family_member.full_name} on {self.appointment_date}"

    @property
    def is_upcoming(self):
        if self.status != 'Scheduled':
            return False
        today = date.today()
        if self.appointment_date > today:
            return True
        elif self.appointment_date == today:
            now_time = datetime.now().time()
            return self.appointment_time >= now_time
        return False

    @property
    def is_past(self):
        return not self.is_upcoming

    @property
    def status_badge_class(self):
        mapping = {
            'Scheduled': 'primary',
            'Completed': 'success',
            'Cancelled': 'danger',
            'Rescheduled': 'warning',
        }
        return mapping.get(self.status, 'secondary')

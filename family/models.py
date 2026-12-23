from django.db import models
from django.contrib.auth.models import User
from datetime import date

class FamilyMember(models.Model):
    RELATIONSHIP_CHOICES = [
        ('Self', 'Self'),
        ('Spouse', 'Spouse'),
        ('Son', 'Son'),
        ('Daughter', 'Daughter'),
        ('Father', 'Father'),
        ('Mother', 'Mother'),
        ('Grandfather', 'Grandfather'),
        ('Grandmother', 'Grandmother'),
        ('Brother', 'Brother'),
        ('Sister', 'Sister'),
        ('Other', 'Other Relative / Dependent'),
    ]

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
        ('Prefer not to say', 'Prefer not to say'),
    ]

    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
        ('Unknown', 'Unknown / Not Tested'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='family_members')
    full_name = models.CharField(max_length=150)
    relationship = models.CharField(max_length=50, choices=RELATIONSHIP_CHOICES, default='Self')
    date_of_birth = models.DateField(help_text="Format: YYYY-MM-DD")
    gender = models.CharField(max_length=25, choices=GENDER_CHOICES, default='Prefer not to say', blank=True)
    blood_group = models.CharField(max_length=10, choices=BLOOD_GROUP_CHOICES, default='Unknown', blank=True)
    allergies = models.TextField(blank=True, help_text="e.g. Penicillin, Peanuts, Latex, Dust")
    medical_notes = models.TextField(blank=True, help_text="Chronic conditions, surgical history, dietary needs")
    profile_image = models.ImageField(upload_to='family_avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['full_name']

    def __str__(self):
        return f"{self.full_name} ({self.relationship})"

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    @property
    def initials(self):
        parts = self.full_name.strip().split()
        if len(parts) >= 2:
            return f"{parts[0][0]}{parts[1][0]}".upper()
        elif parts:
            return parts[0][:2].upper()
        return "FM"

    @property
    def allergy_list(self):
        if not self.allergies:
            return []
        import re
        items = [a.strip() for a in re.split(r'[,;\n]+', self.allergies) if a.strip()]
        return items


class EmergencyContact(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='emergency_contacts')
    family_member = models.ForeignKey(
        FamilyMember,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='emergency_contacts',
        help_text="Optional: link to specific family member or keep as general household contact"
    )
    contact_name = models.CharField(max_length=150)
    relationship = models.CharField(max_length=100, help_text="e.g. Primary Physician, Neighbor, Uncle")
    phone_primary = models.CharField(max_length=25)
    phone_secondary = models.CharField(max_length=25, blank=True)
    email = models.EmailField(blank=True)
    hospital_or_clinic = models.CharField(max_length=200, blank=True, help_text="e.g. City Care Hospital")
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', 'contact_name']

    def __str__(self):
        return f"{self.contact_name} ({self.relationship}) - {self.phone_primary}"

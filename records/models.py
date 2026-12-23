import os
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from family.models import FamilyMember
from datetime import date

def validate_health_record_file(file):
    valid_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.webp', '.doc', '.docx']
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in valid_extensions:
        raise ValidationError(f"Unsupported file type '{ext}'. Allowed types: PDF, JPG, PNG, WEBP, DOCX.")
    max_size = 15 * 1024 * 1024  # 15MB
    if file.size > max_size:
        raise ValidationError("File size exceeds 15 MB limit.")

class HealthRecord(models.Model):
    CATEGORY_CHOICES = [
        ('Prescription', 'Doctor Prescription'),
        ('Blood Test', 'Blood Test / Pathology Report'),
        ('Radiology Scan', 'X-Ray / MRI / CT / Ultrasound Scan'),
        ('Discharge Summary', 'Hospital Discharge Summary'),
        ('Vaccination', 'Vaccination Certificate'),
        ('Doctor Consultation Note', 'Doctor Consultation Note'),
        ('Insurance / Bill', 'Health Insurance / Hospital Bill'),
        ('Other', 'Other Medical Document'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='health_records')
    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE, related_name='health_records')
    title = models.CharField(max_length=200, help_text="e.g. Annual Blood Work 2026, Cardiology Prescription")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Prescription')
    document_date = models.DateField(default=date.today)
    doctor_or_lab = models.CharField(max_length=200, blank=True, help_text="e.g. Dr. A. Sharma / Metropolis Labs")
    file = models.FileField(upload_to='health_records/%Y/%m/', validators=[validate_health_record_file])
    notes = models.TextField(blank=True, help_text="Clinical remarks, diagnoses, findings")
    file_size = models.PositiveIntegerField(default=0, help_text="Size in bytes")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-document_date', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.family_member.full_name})"

    @property
    def file_extension(self):
        if self.file:
            return os.path.splitext(self.file.name)[1].lower()
        return ''

    @property
    def is_image(self):
        return self.file_extension in ['.jpg', '.jpeg', '.png', '.webp']

    @property
    def is_pdf(self):
        return self.file_extension == '.pdf'

    @property
    def formatted_size(self):
        if not self.file_size:
            if self.file:
                try:
                    self.file_size = self.file.size
                except Exception:
                    return "0 KB"
        kb = self.file_size / 1024
        if kb < 1024:
            return f"{kb:.1f} KB"
        mb = kb / 1024
        return f"{mb:.2f} MB"

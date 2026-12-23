from django.db import models
from django.contrib.auth.models import User
from family.models import FamilyMember
from datetime import date, timedelta
import math

class Medicine(models.Model):
    FORM_CHOICES = [
        ('Tablet', 'Tablet'),
        ('Capsule', 'Capsule'),
        ('Syrup', 'Syrup / Liquid (ml)'),
        ('Drops', 'Drops'),
        ('Inhaler', 'Inhaler (puffs)'),
        ('Injection', 'Injection'),
        ('Ointment', 'Ointment / Cream'),
        ('Patch', 'Transdermal Patch'),
        ('Other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='medicines')
    family_member = models.ForeignKey(FamilyMember, on_delete=models.CASCADE, related_name='medicines')
    name = models.CharField(max_length=200, help_text="e.g. Paracetamol, Metformin, Atorvastatin")
    dosage = models.CharField(max_length=100, help_text="e.g. 500 mg, 1 tablet, 10 ml")
    form = models.CharField(max_length=50, choices=FORM_CHOICES, default='Tablet')
    instructions = models.TextField(help_text="Prescribed directions, e.g., 'Take after meal twice a day'")
    start_date = models.DateField(default=date.today)
    end_date = models.DateField(null=True, blank=True, help_text="Leave blank if chronic/ongoing treatment")
    
    # Stock Watch Tracking
    initial_stock = models.PositiveIntegerField(default=0, help_text="Starting count/units")
    current_stock = models.IntegerField(default=0, help_text="Remaining units available in stock")
    low_stock_threshold = models.PositiveIntegerField(default=5, help_text="Alert user when stock falls to or below this level")
    daily_usage_qty = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=1.00,
        help_text="Expected daily consumption quantity (units/tablets per day)"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.family_member.full_name}"

    @property
    def is_low_stock(self):
        return self.current_stock <= self.low_stock_threshold

    @property
    def remaining_days(self):
        if self.daily_usage_qty and self.daily_usage_qty > 0 and self.current_stock > 0:
            return math.floor(float(self.current_stock) / float(self.daily_usage_qty))
        return 0

    @property
    def estimated_refill_date(self):
        days = self.remaining_days
        if days > 0:
            return date.today() + timedelta(days=days)
        elif self.current_stock <= 0:
            return date.today()
        return None

    @property
    def stock_status_badge(self):
        if self.current_stock <= 0:
            return {'text': 'Out of Stock', 'class': 'danger', 'icon': 'bi-exclamation-octagon'}
        elif self.is_low_stock:
            return {'text': 'Low Stock', 'class': 'warning', 'icon': 'bi-exclamation-triangle'}
        return {'text': 'Sufficient', 'class': 'success', 'icon': 'bi-check-circle'}


class MedicineSchedule(models.Model):
    DOSE_LABEL_CHOICES = [
        ('Morning', 'Morning (Breakfast)'),
        ('Afternoon', 'Afternoon (Lunch)'),
        ('Evening', 'Evening (Tea / Snack)'),
        ('Night', 'Night (Dinner / Bedtime)'),
        ('Custom', 'Custom Time'),
    ]

    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='schedules')
    time = models.TimeField(help_text="Time of administration (HH:MM)")
    dose_label = models.CharField(max_length=50, choices=DOSE_LABEL_CHOICES, default='Morning')
    dosage_amount = models.CharField(max_length=50, default="1 unit", help_text="e.g. 1 tablet, 5 ml")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['time']

    def __str__(self):
        return f"{self.medicine.name} @ {self.time.strftime('%I:%M %p')} ({self.dose_label})"


class DoseLog(models.Model):
    STATUS_CHOICES = [
        ('Taken', 'Taken'),
        ('Skipped', 'Skipped'),
        ('Snoozed', 'Snoozed'),
        ('Upcoming', 'Upcoming'),
    ]

    schedule = models.ForeignKey(MedicineSchedule, on_delete=models.CASCADE, related_name='logs')
    scheduled_date = models.DateField(default=date.today)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Upcoming')
    action_time = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, help_text="Reason for skipping or delay")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('schedule', 'scheduled_date')
        ordering = ['-scheduled_date', 'schedule__time']

    def __str__(self):
        return f"{self.schedule.medicine.name} on {self.scheduled_date}: {self.status}"

from django.contrib import admin
from .models import Appointment

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('doctor_name', 'family_member', 'user', 'appointment_date', 'appointment_time', 'clinic_or_hospital', 'status')
    list_filter = ('status', 'appointment_date')
    search_fields = ('doctor_name', 'clinic_or_hospital', 'family_member__full_name', 'visit_purpose')

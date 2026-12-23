from django.contrib import admin
from .models import HealthRecord

@admin.register(HealthRecord)
class HealthRecordAdmin(admin.ModelAdmin):
    list_display = ('title', 'family_member', 'user', 'category', 'document_date', 'doctor_or_lab')
    list_filter = ('category', 'document_date')
    search_fields = ('title', 'family_member__full_name', 'doctor_or_lab')

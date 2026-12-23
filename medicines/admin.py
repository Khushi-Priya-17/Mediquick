from django.contrib import admin
from .models import Medicine, MedicineSchedule, DoseLog

class MedicineScheduleInline(admin.TabularInline):
    model = MedicineSchedule
    extra = 1

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'family_member', 'user', 'form', 'dosage', 'current_stock', 'low_stock_threshold', 'is_active')
    list_filter = ('form', 'is_active')
    search_fields = ('name', 'family_member__full_name', 'user__username')
    inlines = [MedicineScheduleInline]

@admin.register(MedicineSchedule)
class MedicineScheduleAdmin(admin.ModelAdmin):
    list_display = ('medicine', 'time', 'dose_label', 'dosage_amount', 'is_active')
    list_filter = ('dose_label', 'is_active')

@admin.register(DoseLog)
class DoseLogAdmin(admin.ModelAdmin):
    list_display = ('schedule', 'scheduled_date', 'status', 'action_time')
    list_filter = ('status', 'scheduled_date')

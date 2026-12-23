from django.contrib import admin
from .models import FamilyMember, EmergencyContact

@admin.register(FamilyMember)
class FamilyMemberAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'relationship', 'gender', 'blood_group', 'date_of_birth')
    list_filter = ('relationship', 'gender', 'blood_group')
    search_fields = ('full_name', 'user__username', 'allergies')

@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):
    list_display = ('contact_name', 'user', 'relationship', 'phone_primary', 'is_primary', 'hospital_or_clinic')
    list_filter = ('is_primary', 'relationship')
    search_fields = ('contact_name', 'phone_primary', 'hospital_or_clinic')

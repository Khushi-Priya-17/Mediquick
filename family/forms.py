from django import forms
from django.core.exceptions import ValidationError
from datetime import date
from .models import FamilyMember, EmergencyContact

class FamilyMemberForm(forms.ModelForm):
    class Meta:
        model = FamilyMember
        fields = [
            'full_name',
            'relationship',
            'date_of_birth',
            'gender',
            'blood_group',
            'allergies',
            'medical_notes',
            'profile_image'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. John Doe, Sarah Smith'
            }),
            'relationship': forms.Select(attrs={
                'class': 'form-select'
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'max': date.today().isoformat()
            }),
            'gender': forms.Select(attrs={
                'class': 'form-select'
            }),
            'blood_group': forms.Select(attrs={
                'class': 'form-select'
            }),
            'allergies': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'e.g. Penicillin, Peanuts, Sulfa drugs, Latex (Leave blank if none)'
            }),
            'medical_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'e.g. Hypertension, Type 2 Diabetes, Asthmatic, knee surgery (2023)'
            }),
            'profile_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if len(full_name) < 2:
            raise ValidationError("Full name must contain at least 2 characters.")
        return full_name

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if dob and dob > date.today():
            raise ValidationError("Date of birth cannot be in the future.")
        return dob


class EmergencyContactForm(forms.ModelForm):
    class Meta:
        model = EmergencyContact
        fields = [
            'family_member',
            'contact_name',
            'relationship',
            'phone_primary',
            'phone_secondary',
            'email',
            'hospital_or_clinic',
            'is_primary'
        ]
        widgets = {
            'family_member': forms.Select(attrs={'class': 'form-select'}),
            'contact_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Dr. Rajesh Verma / Jane Doe'}),
            'relationship': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Cardiologist, Uncle, Neighbor'}),
            'phone_primary': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 98765 43210'}),
            'phone_secondary': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional secondary phone'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'doctor@hospital.com'}),
            'hospital_or_clinic': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Apollo Hospital, City Clinic'}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['family_member'].queryset = FamilyMember.objects.filter(user=user)
            self.fields['family_member'].empty_label = "General Household Contact (All Members)"

    def clean_phone_primary(self):
        phone = self.cleaned_data.get('phone_primary', '').strip()
        if len(phone) < 3:
            raise ValidationError("Please provide a valid emergency contact phone number.")
        return phone

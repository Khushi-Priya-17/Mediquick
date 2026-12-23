from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import date, timedelta
from family.models import FamilyMember, EmergencyContact
from medicines.models import Medicine
from appointments.models import Appointment
from records.models import HealthRecord
import tempfile
from django.core.files.uploadedfile import SimpleUploadedFile

class DashboardViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='Password@123')
        self.user2 = User.objects.create_user(username='user2', password='Password@123')

        # User 1 family members
        self.u1_m1 = FamilyMember.objects.create(
            user=self.user1,
            full_name="Dad One",
            relationship="Father",
            date_of_birth=date(1960, 1, 1),
            blood_group="O+"
        )
        self.u1_m2 = FamilyMember.objects.create(
            user=self.user1,
            full_name="Mom One",
            relationship="Mother",
            date_of_birth=date(1963, 5, 10),
            blood_group="A+"
        )

        # User 1 medicines
        self.u1_med1 = Medicine.objects.create(
            user=self.user1,
            family_member=self.u1_m1,
            name="Aspirin",
            dosage="75mg",
            current_stock=2, # Low stock! (threshold default is 5)
            low_stock_threshold=5,
            is_active=True
        )
        self.u1_med2 = Medicine.objects.create(
            user=self.user1,
            family_member=self.u1_m2,
            name="Vitamin C",
            dosage="500mg",
            current_stock=20, # Normal stock
            low_stock_threshold=5,
            is_active=True
        )
        self.u1_med_inactive = Medicine.objects.create(
            user=self.user1,
            family_member=self.u1_m1,
            name="Antibiotic Course",
            dosage="500mg",
            current_stock=0,
            low_stock_threshold=5,
            is_active=False # Inactive
        )

        # User 1 appointments
        today = date.today()
        self.u1_appt_upcoming = Appointment.objects.create(
            user=self.user1,
            family_member=self.u1_m1,
            doctor_name="Dr. Rao",
            clinic_or_hospital="Apollo",
            appointment_date=today + timedelta(days=2),
            appointment_time="10:00:00",
            visit_purpose="Follow up",
            status="Scheduled"
        )
        self.u1_appt_past = Appointment.objects.create(
            user=self.user1,
            family_member=self.u1_m1,
            doctor_name="Dr. Rao",
            clinic_or_hospital="Apollo",
            appointment_date=today - timedelta(days=5),
            appointment_time="10:00:00",
            visit_purpose="Old visit",
            status="Completed"
        )

        # User 2 data (should never leak to user 1)
        self.u2_m = FamilyMember.objects.create(
            user=self.user2,
            full_name="User2 Member",
            relationship="Self",
            date_of_birth=date(1988, 8, 8)
        )
        self.u2_med = Medicine.objects.create(
            user=self.user2,
            family_member=self.u2_m,
            name="User2 Med",
            dosage="10mg",
            current_stock=1,
            low_stock_threshold=5,
            is_active=True
        )

    def test_unauthenticated_dashboard_redirects_to_login(self):
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_landing_page_accessible_to_visitors(self):
        response = self.client.get(reverse('landing'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "MediQuick")

    def test_landing_page_redirects_logged_in_users(self):
        self.client.login(username='user1', password='Password@123')
        response = self.client.get(reverse('landing'))
        self.assertRedirects(response, reverse('dashboard:home'))

    def test_dashboard_dynamic_database_stats(self):
        self.client.login(username='user1', password='Password@123')
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 200)

        # User 1 has 2 family members
        self.assertEqual(response.context['total_family_members'], 2)
        # User 1 has 2 active medicines (1 is inactive)
        self.assertEqual(response.context['active_medicines_count'], 2)
        # User 1 has 1 low stock active medicine (Aspirin with current_stock=2 <= 5)
        self.assertEqual(response.context['low_stock_count'], 1)
        # User 1 has 1 upcoming scheduled appointment
        self.assertEqual(response.context['upcoming_appointments_count'], 1)
        # User 1 has 0 health records
        self.assertEqual(response.context['total_records_count'], 0)

        # Verify HTML rendered accurate data from DB
        self.assertContains(response, "Dad One")
        self.assertContains(response, "Mom One")
        self.assertNotContains(response, "User2 Member")
        self.assertContains(response, "Aspirin")
        self.assertNotContains(response, "User2 Med")

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from datetime import date, timedelta
from family.models import FamilyMember, EmergencyContact
from family.forms import FamilyMemberForm, EmergencyContactForm
from medicines.models import Medicine
from appointments.models import Appointment
from records.models import HealthRecord

class FamilyMemberModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='caregiver1', password='Password@123')

    def test_family_member_age_calculation(self):
        today = date.today()
        # Born 30 years ago yesterday
        born_date = date(today.year - 30, today.month, max(1, today.day - 1))
        member = FamilyMember.objects.create(
            user=self.user,
            full_name="Alice Smith",
            relationship="Spouse",
            date_of_birth=born_date
        )
        self.assertEqual(member.age, 30)

    def test_family_member_initials(self):
        m1 = FamilyMember.objects.create(
            user=self.user,
            full_name="John Doe",
            relationship="Self",
            date_of_birth=date(1990, 5, 12)
        )
        self.assertEqual(m1.initials, "JD")

        m2 = FamilyMember.objects.create(
            user=self.user,
            full_name="Cher",
            relationship="Other",
            date_of_birth=date(1980, 1, 1)
        )
        self.assertEqual(m2.initials, "CH")

    def test_string_representation(self):
        member = FamilyMember.objects.create(
            user=self.user,
            full_name="Bob Smith",
            relationship="Son",
            date_of_birth=date(2015, 3, 20)
        )
        self.assertEqual(str(member), "Bob Smith (Son)")


class FamilyMemberFormValidationTests(TestCase):
    def test_future_date_of_birth_rejected(self):
        future_dob = date.today() + timedelta(days=5)
        form = FamilyMemberForm(data={
            'full_name': 'Future Child',
            'relationship': 'Son',
            'date_of_birth': future_dob.isoformat(),
            'gender': 'Male',
            'blood_group': 'O+'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('date_of_birth', form.errors)
        self.assertIn("cannot be in the future", form.errors['date_of_birth'][0])

    def test_valid_form_accepted(self):
        form = FamilyMemberForm(data={
            'full_name': 'Valid Member',
            'relationship': 'Daughter',
            'date_of_birth': '2018-06-15',
            'gender': 'Female',
            'blood_group': 'B+',
            'allergies': 'Peanuts',
            'medical_notes': 'Mild asthma'
        })
        self.assertTrue(form.is_valid())

    def test_short_name_rejected(self):
        form = FamilyMemberForm(data={
            'full_name': 'A',
            'relationship': 'Mother',
            'date_of_birth': '1965-01-01',
            'gender': 'Female',
            'blood_group': 'A+'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('full_name', form.errors)


class FamilyMemberViewIsolationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='Password@123')
        self.user2 = User.objects.create_user(username='user2', password='Password@123')

        self.member1 = FamilyMember.objects.create(
            user=self.user1,
            full_name="Member One",
            relationship="Self",
            date_of_birth=date(1990, 1, 1),
            blood_group="A+"
        )
        self.member2 = FamilyMember.objects.create(
            user=self.user2,
            full_name="Member Two",
            relationship="Spouse",
            date_of_birth=date(1992, 2, 2),
            blood_group="O+"
        )

        self.contact1 = EmergencyContact.objects.create(
            user=self.user1,
            contact_name="Doctor User1",
            relationship="Pediatrician",
            phone_primary="1112223333"
        )
        self.contact2 = EmergencyContact.objects.create(
            user=self.user2,
            contact_name="Doctor User2",
            relationship="Cardiologist",
            phone_primary="9998887777"
        )

    def test_unauthenticated_redirect(self):
        response = self.client.get(reverse('family:list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_family_list_shows_only_current_user_members(self):
        self.client.login(username='user1', password='Password@123')
        response = self.client.get(reverse('family:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Member One")
        self.assertNotContains(response, "Member Two")
        self.assertContains(response, "Doctor User1")
        self.assertNotContains(response, "Doctor User2")

    def test_family_detail_cross_user_isolation(self):
        # User 1 cannot view User 2's member detail
        self.client.login(username='user1', password='Password@123')
        response = self.client.get(reverse('family:detail', kwargs={'pk': self.member2.pk}))
        self.assertEqual(response.status_code, 404)

        # User 1 CAN view their own member detail
        response = self.client.get(reverse('family:detail', kwargs={'pk': self.member1.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Member One")

    def test_family_create_operation(self):
        self.client.login(username='user1', password='Password@123')
        response = self.client.post(reverse('family:create'), {
            'full_name': 'New Child',
            'relationship': 'Son',
            'date_of_birth': '2020-04-10',
            'gender': 'Male',
            'blood_group': 'AB+',
            'allergies': 'Latex',
            'medical_notes': 'Healthy'
        })
        new_member = FamilyMember.objects.get(full_name='New Child')
        self.assertEqual(new_member.user, self.user1)
        self.assertRedirects(response, reverse('family:detail', kwargs={'pk': new_member.pk}))

    def test_family_edit_cross_user_isolation(self):
        self.client.login(username='user1', password='Password@123')
        # User 1 attempting to edit User 2's member
        response = self.client.post(reverse('family:edit', kwargs={'pk': self.member2.pk}), {
            'full_name': 'Hacked Name',
            'relationship': 'Spouse',
            'date_of_birth': '1992-02-02',
            'gender': 'Female',
            'blood_group': 'O+'
        })
        self.assertEqual(response.status_code, 404)
        self.member2.refresh_from_db()
        self.assertEqual(self.member2.full_name, "Member Two")

    def test_family_edit_success(self):
        self.client.login(username='user1', password='Password@123')
        response = self.client.post(reverse('family:edit', kwargs={'pk': self.member1.pk}), {
            'full_name': 'Member One Updated',
            'relationship': 'Self',
            'date_of_birth': '1990-01-01',
            'gender': 'Male',
            'blood_group': 'A+'
        })
        self.assertRedirects(response, reverse('family:detail', kwargs={'pk': self.member1.pk}))
        self.member1.refresh_from_db()
        self.assertEqual(self.member1.full_name, "Member One Updated")

    def test_family_delete_cross_user_isolation(self):
        self.client.login(username='user1', password='Password@123')
        # User 1 trying to delete User 2's member
        response = self.client.post(reverse('family:delete', kwargs={'pk': self.member2.pk}))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(FamilyMember.objects.filter(pk=self.member2.pk).exists())

    def test_family_delete_success(self):
        self.client.login(username='user1', password='Password@123')
        response = self.client.post(reverse('family:delete', kwargs={'pk': self.member1.pk}))
        self.assertRedirects(response, reverse('family:list'))
        self.assertFalse(FamilyMember.objects.filter(pk=self.member1.pk).exists())

    def test_emergency_contact_crud_isolation(self):
        self.client.login(username='user1', password='Password@123')

        # Create contact
        response = self.client.post(reverse('family:contact_create'), {
            'contact_name': 'Ambulance Center',
            'relationship': 'Emergency Dispatch',
            'phone_primary': '108',
            'is_primary': True
        })
        self.assertEqual(response.status_code, 302)
        contact = EmergencyContact.objects.get(contact_name='Ambulance Center')
        self.assertEqual(contact.user, self.user1)

        # Cross user edit attempt
        res_edit = self.client.post(reverse('family:contact_edit', kwargs={'pk': self.contact2.pk}), {
            'contact_name': 'Hacked Contact',
            'relationship': 'Cardiologist',
            'phone_primary': '9998887777'
        })
        self.assertEqual(res_edit.status_code, 404)

    def test_household_contact_displayed_on_member_detail(self):
        self.client.login(username='user1', password='Password@123')
        # Create general household contact (no family member linked)
        EmergencyContact.objects.create(
            user=self.user1,
            contact_name="City Ambulance 108",
            relationship="Emergency Response",
            phone_primary="108",
            family_member=None
        )
        response = self.client.get(reverse('family:detail', kwargs={'pk': self.member1.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "City Ambulance 108")
        self.assertContains(response, "Household Emergency")

    def test_allergy_conflict_detection_and_management(self):
        self.client.login(username='user1', password='Password@123')
        # Add Penicillin allergy to member1
        response = self.client.post(reverse('family:update_allergies', kwargs={'pk': self.member1.pk}), {
            'action': 'add',
            'new_allergen': 'Penicillin'
        })
        self.assertRedirects(response, reverse('family:detail', kwargs={'pk': self.member1.pk}))
        self.member1.refresh_from_db()
        self.assertIn('Penicillin', self.member1.allergy_list)

        # Prescribe Amoxicillin (cross-reactive)
        Medicine.objects.create(
            user=self.user1,
            family_member=self.member1,
            name="Amoxicillin 500mg",
            dosage="1 tab",
            instructions="Take three times a day"
        )
        detail_res = self.client.get(reverse('family:detail', kwargs={'pk': self.member1.pk}))
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, "Allergy Conflict Alert")

        # Remove Penicillin allergy
        remove_res = self.client.post(reverse('family:update_allergies', kwargs={'pk': self.member1.pk}), {
            'action': 'remove',
            'allergen': 'Penicillin'
        })
        self.member1.refresh_from_db()
        self.assertNotIn('Penicillin', self.member1.allergy_list)

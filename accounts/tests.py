from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from family.models import FamilyMember

class AccountsWorkflowTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_user_registration_creates_profile_and_default_family_member(self):
        response = self.client.post(reverse('register'), {
            'first_name': 'Khushi',
            'last_name': 'Priya',
            'username': 'khushipriya',
            'email': 'khushi@example.com',
            'password': 'SecurePassword@123',
            'confirm_password': 'SecurePassword@123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard:home'))

        # Check user created
        user = User.objects.get(username='khushipriya')
        self.assertEqual(user.email, 'khushi@example.com')

        # Check UserProfile created via signal
        self.assertTrue(hasattr(user, 'profile'))

        # Check default 'Self' FamilyMember created
        members = FamilyMember.objects.filter(user=user)
        self.assertEqual(members.count(), 1)
        self.assertEqual(members.first().relationship, 'Self')
        self.assertEqual(members.first().full_name, 'Khushi Priya')

    def test_registration_duplicate_email_rejected(self):
        User.objects.create_user(username='existing', email='duplicate@example.com', password='Password@123')
        response = self.client.post(reverse('register'), {
            'first_name': 'Test',
            'username': 'newuser',
            'email': 'duplicate@example.com',
            'password': 'Password@123',
            'confirm_password': 'Password@123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account with this email address already exists.")

    def test_login_and_logout_flow(self):
        user = User.objects.create_user(username='loginuser', password='MyPassword@123')
        
        # Valid login
        response = self.client.post(reverse('login'), {
            'username': 'loginuser',
            'password': 'MyPassword@123'
        })
        self.assertRedirects(response, reverse('dashboard:home'))

        # Logout
        response = self.client.get(reverse('logout'))
        self.assertRedirects(response, reverse('login'))

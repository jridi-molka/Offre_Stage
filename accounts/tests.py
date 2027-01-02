from django.test import TestCase
from django.urls import reverse

from .models import User


class SignupTests(TestCase):
    def test_role_admin_refuse(self):
        response = self.client.post(reverse('accounts:signup'), {
            'username': 'pirate', 'email': 'pirate@example.com', 'role': 'admin',
            'password1': 'Stage-Test-2027!', 'password2': 'Stage-Test-2027!'})
        self.assertIn('role', response.context['form'].errors)
        self.assertFalse(User.objects.filter(username='pirate').exists())
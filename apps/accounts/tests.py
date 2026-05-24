"""Базовые тесты для приложения accounts."""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class AuthTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='test@test.com',
            password='TestPass123!',
            full_name='Test User',
        )

    def test_landing_page(self):
        resp = self.client.get(reverse('landing'))
        self.assertEqual(resp.status_code, 200)

    def test_login_view_get(self):
        resp = self.client.get(reverse('login'))
        self.assertEqual(resp.status_code, 200)

    def test_login_success(self):
        resp = self.client.post(reverse('login'), {
            'login': 'test@test.com',
            'password': 'TestPass123!',
        })
        self.assertRedirects(resp, reverse('dashboard'))

    def test_login_failure(self):
        resp = self.client.post(reverse('login'), {
            'login': 'test@test.com',
            'password': 'wrongpassword',
        })
        self.assertEqual(resp.status_code, 200)

    def test_register_view_get(self):
        resp = self.client.get(reverse('register'))
        self.assertEqual(resp.status_code, 200)

    def test_dashboard_requires_login(self):
        resp = self.client.get(reverse('dashboard'))
        self.assertRedirects(resp, f"{reverse('login')}?next={reverse('dashboard')}", fetch_redirect_response=False)

    def test_profile_requires_login(self):
        resp = self.client.get(reverse('profile'))
        self.assertIn(resp.status_code, [302, 301])

    def test_questions_decrement(self):
        initial = self.user.questions_left
        self.user.decrement_questions()
        self.user.refresh_from_db()
        self.assertEqual(self.user.questions_left, initial - 1)

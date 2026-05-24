"""Базовые тесты для приложения billing."""
from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Plan, Subscription
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class PlanTests(TestCase):
    def setUp(self):
        self.plan = Plan.objects.create(
            name_ru='Стандарт', name_uz='Standart',
            plan_type='standard', price_uzs=600000,
            questions_per_month=300, order=0,
        )

    def test_plan_str(self):
        self.assertIn('Стандарт', str(self.plan))

    def test_plan_price_display(self):
        self.assertIn('600', self.plan.price_display)


class SubscriptionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='sub@test.com', password='pass123', full_name='Sub User')
        self.plan = Plan.objects.create(name_ru='Тест', name_uz='Test', plan_type='test', price_uzs=100000, questions_per_month=100)
        self.sub = Subscription.objects.create(
            user=self.user, plan=self.plan,
            expires_at=timezone.now() + timedelta(days=30),
        )

    def test_subscription_not_expired(self):
        self.assertFalse(self.sub.is_expired())

    def test_subscription_days_left(self):
        self.assertGreater(self.sub.days_left(), 28)

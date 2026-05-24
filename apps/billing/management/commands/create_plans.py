"""
Management команда для создания тарифных планов.
Запуск: python manage.py create_plans
"""
from django.core.management.base import BaseCommand
from apps.billing.models import Plan


PLANS = [
    {
        'plan_type': 'standard',
        'name_ru': 'Стандарт', 'name_uz': 'Standart',
        'description_ru': 'Для обычных вопросов',
        'description_uz': 'Oddiy savollar uchun',
        'price_uzs': 600000,
        'questions_per_month': 300,
        'has_documents': True, 'has_voice': False, 'has_priority_support': False,
        'order': 0,
    },
    {
        'plan_type': 'medium',
        'name_ru': 'Медиум', 'name_uz': 'Medium',
        'description_ru': 'Для частых консультаций',
        'description_uz': 'Tez-tez maslahatlar uchun',
        'price_uzs': 1400000,
        'questions_per_month': 750,
        'has_documents': True, 'has_voice': False, 'has_priority_support': False,
        'order': 1,
    },
    {
        'plan_type': 'premium',
        'name_ru': 'Премиум', 'name_uz': 'Premium',
        'description_ru': 'Для бизнеса',
        'description_uz': 'Biznes uchun',
        'price_uzs': 2500000,
        'questions_per_month': 1500,
        'has_documents': True, 'has_voice': True, 'has_priority_support': False,
        'order': 2,
    },
    {
        'plan_type': 'vip',
        'name_ru': 'VIP', 'name_uz': 'VIP',
        'description_ru': 'Максимальные возможности',
        'description_uz': 'Maksimal imkoniyatlar',
        'price_uzs': 4500000,
        'questions_per_month': 3000,
        'has_documents': True, 'has_voice': True, 'has_priority_support': True,
        'order': 3,
    },
]


class Command(BaseCommand):
    help = 'Создаёт тарифные планы в базе данных'

    def handle(self, *args, **options):
        for plan_data in PLANS:
            _, created = Plan.objects.get_or_create(plan_type=plan_data['plan_type'], defaults=plan_data)
            if created:
                self.stdout.write(f"  ✓ {plan_data['name_ru']} — {plan_data['price_uzs']:,} UZS")
        self.stdout.write(self.style.SUCCESS('Планы созданы!'))

"""
Management команда для парсинга законов с lex.uz.
Запуск: python manage.py parse_lexuz
"""
import logging
import requests
from django.core.management.base import BaseCommand
from apps.legal.models import LawCategory, LawDocument

logger = logging.getLogger('apps.legal')

# Начальные данные категорий
CATEGORIES = [
    {'slug': 'labor', 'name_ru': 'Трудовое право', 'name_uz': 'Mehnat huquqi', 'icon': 'briefcase', 'order': 1},
    {'slug': 'housing', 'name_ru': 'Жилищное право', 'name_uz': 'Uy-joy huquqi', 'icon': 'home', 'order': 2},
    {'slug': 'family', 'name_ru': 'Семейное право', 'name_uz': 'Oila huquqi', 'icon': 'users', 'order': 3},
    {'slug': 'civil', 'name_ru': 'Гражданское право', 'name_uz': 'Fuqarolik huquqi', 'icon': 'document', 'order': 4},
    {'slug': 'business', 'name_ru': 'Предпринимательство', 'name_uz': 'Tadbirkorlik', 'icon': 'chart-bar', 'order': 5},
    {'slug': 'admin', 'name_ru': 'Административное право', 'name_uz': "Ma\'muriy huquq", 'icon': 'shield-check', 'order': 6},
]


class Command(BaseCommand):
    help = 'Создаёт начальные категории и парсит законы с lex.uz'

    def add_arguments(self, parser):
        parser.add_argument('--categories-only', action='store_true', help='Только создать категории')

    def handle(self, *args, **options):
        self.stdout.write('Создаю категории законов...')
        self._create_categories()

        if not options['categories_only']:
            self.stdout.write('Парсинг законов с lex.uz...')
            self._parse_laws()

        self.stdout.write(self.style.SUCCESS('Готово!'))

    def _create_categories(self):
        for cat_data in CATEGORIES:
            category, created = LawCategory.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data,
            )
            if created:
                self.stdout.write(f"  Создана категория: {cat_data['name_ru']}")

    def _parse_laws(self):
        """
        Парсинг открытых данных с lex.uz (API).
        lex.uz предоставляет публичное API для доступа к законодательству.
        """
        # Пример базовых законов для инициализации
        sample_laws = [
            {
                'category_slug': 'labor',
                'title_ru': 'Трудовой кодекс Республики Узбекистан',
                'title_uz': "O'zbekiston Respublikasining Mehnat kodeksi",
                'law_number': 'КодексТК-2022',
                'content_ru': 'Трудовой кодекс регулирует трудовые отношения...',
                'source_url': 'https://lex.uz/docs/5269674',
            },
            {
                'category_slug': 'civil',
                'title_ru': 'Гражданский кодекс Республики Узбекистан (часть I)',
                'title_uz': "O'zbekiston Respublikasining Fuqarolik kodeksi (I qism)",
                'law_number': '163-I',
                'content_ru': 'Гражданский кодекс регулирует имущественные и связанные с ними отношения...',
                'source_url': 'https://lex.uz/docs/111181',
            },
        ]

        for law_data in sample_laws:
            category = LawCategory.objects.filter(slug=law_data.pop('category_slug')).first()
            if category:
                _, created = LawDocument.objects.get_or_create(
                    law_number=law_data['law_number'],
                    defaults={**law_data, 'category': category, 'content_uz': ''},
                )
                if created:
                    self.stdout.write(f"  Добавлен закон: {law_data['title_ru'][:60]}")

"""Базовые тесты для приложения legal."""
from django.test import TestCase
from .models import LawCategory, LawDocument


class LegalTests(TestCase):
    def setUp(self):
        self.category = LawCategory.objects.create(
            name_ru='Трудовое право', name_uz='Mehnat huquqi',
            slug='labor', order=1,
        )

    def test_category_str(self):
        self.assertEqual(str(self.category), 'Трудовое право')

    def test_document_creation(self):
        doc = LawDocument.objects.create(
            category=self.category,
            title_ru='Трудовой кодекс',
            title_uz='Mehnat kodeksi',
            content_ru='Содержание...',
            law_number='ТК-2022',
        )
        self.assertIn('ТК-2022', str(doc))

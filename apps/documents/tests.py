"""Базовые тесты для приложения documents."""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import DocumentTemplate, GeneratedDocument

User = get_user_model()


class DocumentTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(email='doc@test.com', password='TestPass123!', full_name='Doc User')
        self.client.login(username='doc@test.com', password='TestPass123!')
        self.template = DocumentTemplate.objects.create(
            doc_type='pretension',
            name_ru='Досудебная претензия',
            name_uz='Sudgacha da\'vo',
            required_fields=[{'name': 'istec_fio', 'label_ru': 'ФИО истца', 'label_uz': 'FIO'}],
        )

    def test_document_list_requires_auth(self):
        c = Client()
        resp = c.get(reverse('document-list'))
        self.assertEqual(resp.status_code, 302)

    def test_document_list(self):
        resp = self.client.get(reverse('document-list'))
        self.assertEqual(resp.status_code, 200)

    def test_document_create_page(self):
        resp = self.client.get(reverse('document-create-type', args=['pretension']))
        self.assertEqual(resp.status_code, 200)

    def test_template_str(self):
        self.assertIn('претензия', str(self.template).lower())

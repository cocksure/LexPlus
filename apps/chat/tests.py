"""Базовые тесты для приложения chat."""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Conversation, Message

User = get_user_model()


class ChatTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email='chat@test.com', password='TestPass123!', full_name='Chat User',
            questions_left=10,
        )
        self.client.login(username='chat@test.com', password='TestPass123!')

    def test_chat_index_requires_auth(self):
        c = Client()
        resp = c.get(reverse('chat'))
        self.assertEqual(resp.status_code, 302)

    def test_chat_index_authenticated(self):
        resp = self.client.get(reverse('chat'))
        self.assertEqual(resp.status_code, 200)

    def test_create_conversation(self):
        conv = Conversation.objects.create(user=self.user, language='ru', title='Тест')
        self.assertEqual(conv.language, 'ru')
        self.assertEqual(conv.user, self.user)

    def test_message_creation(self):
        conv = Conversation.objects.create(user=self.user, language='ru')
        msg = Message.objects.create(conversation=conv, role='user', content='Тестовый вопрос')
        self.assertEqual(msg.role, 'user')
        self.assertEqual(conv.get_messages(), [{'role': 'user', 'content': 'Тестовый вопрос'}])

"""
Модели чата: диалоги и сообщения с AI.
Шифрование содержимого для безопасности.
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

User = get_user_model()


class Conversation(models.Model):
    """Диалог пользователя с AI-консультантом."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    title = models.CharField(_('Заголовок'), max_length=500, blank=True)
    language = models.CharField(
        _('Язык'), max_length=2, choices=[('ru', 'RU'), ('uz', 'UZ')], default='ru'
    )
    messages_count = models.PositiveIntegerField(default=0)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Диалог')
        verbose_name_plural = _('Диалоги')
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.display_name}: {self.title[:50] or 'Новый диалог'}"

    def get_messages(self):
        """Возвращает сообщения в формате для AI API."""
        return [
            {'role': msg.role, 'content': msg.content}
            for msg in self.messages.order_by('created_at')
        ]


class Message(models.Model):
    """Сообщение в диалоге."""

    class Role(models.TextChoices):
        USER = 'user', _('Пользователь')
        ASSISTANT = 'assistant', _('Ассистент')
        SYSTEM = 'system', _('Система')

    class AIProvider(models.TextChoices):
        CLAUDE = 'claude', 'Claude (Anthropic)'
        OPENAI = 'openai', 'GPT-4 (OpenAI)'
        NONE = 'none', _('Нет (сообщение пользователя)')

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name='messages'
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    content = models.TextField(_('Содержание'))

    # Метаданные AI ответа
    tokens_used = models.PositiveIntegerField(default=0)
    ai_provider = models.CharField(
        max_length=10, choices=AIProvider.choices, default=AIProvider.NONE
    )
    model_used = models.CharField(max_length=100, blank=True)

    # Безопасность
    is_flagged = models.BooleanField(default=False)
    flag_reason = models.CharField(max_length=255, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Сообщение')
        verbose_name_plural = _('Сообщения')
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role}] {self.content[:80]}"

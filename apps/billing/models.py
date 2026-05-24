"""
Модели для тарифов, подписок и платежей.
Интеграция с Payme и Click.uz.
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

User = get_user_model()


class Plan(models.Model):
    """Тарифный план."""

    name_ru = models.CharField(_('Название (RU)'), max_length=100)
    name_uz = models.CharField(_('Название (UZ)'), max_length=100)
    description_ru = models.TextField(_('Описание (RU)'), blank=True)
    description_uz = models.TextField(_('Описание (UZ)'), blank=True)

    # Цена в узбекских сумах
    price_uzs = models.DecimalField(_('Цена (UZS)'), max_digits=12, decimal_places=0)

    # Лимиты
    questions_per_month = models.PositiveIntegerField(_('Вопросов в месяц'))

    # Возможности
    has_voice = models.BooleanField(_('Голосовой ввод'), default=False)
    has_documents = models.BooleanField(_('Генерация документов'), default=True)
    has_priority_support = models.BooleanField(_('Приоритетная поддержка'), default=False)
    has_api_access = models.BooleanField(_('API доступ'), default=False)

    # Порядок отображения
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(_('Активен'), default=True)

    # Тип плана (для связи с пользователем)
    plan_type = models.CharField(max_length=20, unique=True)

    class Meta:
        verbose_name = _('Тарифный план')
        verbose_name_plural = _('Тарифные планы')
        ordering = ['order']

    def __str__(self):
        return f"{self.name_ru} — {self.price_uzs:,.0f} UZS"

    @property
    def price_display(self):
        """Форматированная цена."""
        return f"{int(self.price_uzs):,}".replace(',', ' ')


class Subscription(models.Model):
    """Подписка пользователя на тарифный план."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscription_set')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)

    started_at = models.DateTimeField(_('Дата начала'), default=timezone.now)
    expires_at = models.DateTimeField(_('Дата окончания'))

    is_active = models.BooleanField(_('Активна'), default=True)
    auto_renew = models.BooleanField(_('Автопродление'), default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Подписка')
        verbose_name_plural = _('Подписки')
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.email} — {self.plan.name_ru}"

    def is_expired(self):
        return timezone.now() > self.expires_at

    def days_left(self):
        delta = self.expires_at - timezone.now()
        return max(0, delta.days)


class Payment(models.Model):
    """Запись о платеже."""

    class Status(models.TextChoices):
        PENDING = 'pending', _('Ожидает')
        PROCESSING = 'processing', _('Обрабатывается')
        COMPLETED = 'completed', _('Завершён')
        FAILED = 'failed', _('Ошибка')
        CANCELLED = 'cancelled', _('Отменён')
        REFUNDED = 'refunded', _('Возврат')

    class Provider(models.TextChoices):
        PAYME = 'payme', 'Payme'
        CLICK = 'click', 'Click'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payments')
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, null=True, blank=True)

    amount = models.DecimalField(_('Сумма'), max_digits=12, decimal_places=0)
    currency = models.CharField(max_length=3, default='UZS')

    status = models.CharField(
        _('Статус'), max_length=20, choices=Status.choices, default=Status.PENDING
    )
    provider = models.CharField(
        _('Провайдер'), max_length=10, choices=Provider.choices
    )

    # Данные транзакции (НЕ храним платёжные данные карт)
    transaction_id = models.CharField(
        _('ID транзакции'), max_length=255, blank=True
    )
    provider_data = models.JSONField(
        _('Данные провайдера'), default=dict, blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = _('Платёж')
        verbose_name_plural = _('Платежи')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} — {self.amount} {self.currency} [{self.status}]"

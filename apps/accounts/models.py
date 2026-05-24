"""
Модели приложения accounts.
Кастомная модель пользователя с поддержкой тарифов и 2FA.
"""
import uuid
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from phonenumber_field.modelfields import PhoneNumberField
from .managers import CustomUserManager


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Расширенная модель пользователя.
    Вход по email ИЛИ номеру телефона.
    """

    class SubscriptionType(models.TextChoices):
        FREE = 'free', _('Бесплатный')
        STANDARD = 'standard', _('Стандарт')
        MEDIUM = 'medium', _('Средний')
        PREMIUM = 'premium', _('Премиум')
        VIP = 'vip', _('VIP')
        PAY_PER_USE = 'pay_per_use', _('Оплата за вопрос')

    class Language(models.TextChoices):
        RU = 'ru', 'Русский'
        UZ = 'uz', "O'zbekcha"

    # Основные поля
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(_('Email'), unique=True)
    phone = PhoneNumberField(_('Телефон'), blank=True, null=True, unique=True)
    full_name = models.CharField(_('Полное имя'), max_length=255)
    avatar = models.ImageField(
        _('Аватар'), upload_to='avatars/%Y/%m/', blank=True, null=True
    )

    # Язык интерфейса
    language = models.CharField(
        _('Язык'), max_length=2, choices=Language.choices, default=Language.RU
    )

    # Тариф и лимиты
    subscription_type = models.CharField(
        _('Тип подписки'),
        max_length=20,
        choices=SubscriptionType.choices,
        default=SubscriptionType.FREE,
    )
    questions_left = models.PositiveIntegerField(_('Вопросов осталось'), default=3)
    questions_reset_date = models.DateField(
        _('Дата сброса вопросов'), default=timezone.now
    )

    # Безопасность
    is_verified = models.BooleanField(_('Email подтверждён'), default=False)
    two_factor_enabled = models.BooleanField(_('2FA включена'), default=False)
    phone_verified = models.BooleanField(_('Телефон подтверждён'), default=False)

    # Системные поля
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(_('Дата регистрации'), default=timezone.now)
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        verbose_name = _('Пользователь')
        verbose_name_plural = _('Пользователи')
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def display_name(self):
        """Краткое имя для отображения."""
        return self.full_name.split()[0] if self.full_name else self.email.split('@')[0]

    def has_questions_left(self):
        """Проверяет наличие оставшихся вопросов."""
        self._check_monthly_reset()
        return self.questions_left > 0

    def decrement_questions(self):
        """Уменьшает счётчик доступных вопросов."""
        if self.questions_left > 0:
            self.questions_left -= 1
            self.save(update_fields=['questions_left'])

    def _check_monthly_reset(self):
        """Сбрасывает счётчик вопросов в начале нового месяца."""
        today = timezone.now().date()
        if today.month != self.questions_reset_date.month or            today.year != self.questions_reset_date.year:
            from apps.billing.models import Plan, Subscription
            # Получаем лимит из активной подписки
            try:
                subscription = self.subscription_set.filter(
                    is_active=True, expires_at__gte=timezone.now()
                ).latest('started_at')
                self.questions_left = subscription.plan.questions_per_month
            except Exception:
                self.questions_left = 3  # Бесплатный лимит
            self.questions_reset_date = today
            self.save(update_fields=['questions_left', 'questions_reset_date'])


class SMSVerification(models.Model):
    """Модель для хранения SMS кодов верификации."""
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sms_codes')
    phone = PhoneNumberField(_('Телефон'))
    code = models.CharField(_('Код'), max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()

    class Meta:
        verbose_name = _('SMS верификация')
        verbose_name_plural = _('SMS верификации')

    def is_valid(self):
        """Проверяет актуальность кода."""
        return not self.is_used and timezone.now() < self.expires_at

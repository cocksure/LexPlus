"""
Сервисы для аккаунтов: SMS, 2FA, уведомления.
"""
import random
import logging
import requests
from datetime import timedelta
from django.utils import timezone
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger('apps.accounts')


class SMSService:
    """Сервис отправки SMS через Eskiz.uz."""

    TOKEN_CACHE_KEY = 'eskiz_token'
    TOKEN_TTL = 3600 * 24  # 24 часа

    @classmethod
    def get_token(cls) -> str | None:
        """Получает или обновляет токен Eskiz."""
        token = cache.get(cls.TOKEN_CACHE_KEY)
        if token:
            return token

        try:
            resp = requests.post(
                'https://notify.eskiz.uz/api/auth/login',
                data={
                    'email': settings.ESKIZ_EMAIL,
                    'password': settings.ESKIZ_PASSWORD,
                },
                timeout=10,
            )
            resp.raise_for_status()
            token = resp.json()['data']['token']
            cache.set(cls.TOKEN_CACHE_KEY, token, cls.TOKEN_TTL)
            return token
        except Exception as e:
            logger.error(f"Ошибка получения токена Eskiz: {e}")
            return None

    @classmethod
    def send_sms(cls, phone: str, message: str) -> bool:
        """Отправляет SMS через Eskiz.uz."""
        token = cls.get_token()
        if not token:
            return False

        # Нормализуем номер (убираем +)
        phone = str(phone).replace('+', '')

        try:
            resp = requests.post(
                'https://notify.eskiz.uz/api/message/sms/send',
                headers={'Authorization': f'Bearer {token}'},
                data={
                    'mobile_phone': phone,
                    'message': message,
                    'from': '4546',
                    'callback_url': '',
                },
                timeout=10,
            )
            resp.raise_for_status()
            logger.info(f"SMS отправлен на {phone}")
            return True
        except Exception as e:
            logger.error(f"Ошибка отправки SMS: {e}")
            return False

    @classmethod
    def send_verification(cls, user) -> str:
        """
        Генерирует и отправляет код верификации.
        Возвращает сгенерированный код (для тестов).
        """
        from .models import SMSVerification

        code = str(random.randint(100000, 999999))

        # Создаём запись в БД
        SMSVerification.objects.create(
            user=user,
            phone=user.phone,
            code=code,
            expires_at=timezone.now() + timedelta(minutes=5),
        )

        message = f"LexPlus: Ваш код подтверждения: {code}. Действителен 5 минут."
        cls.send_sms(str(user.phone), message)
        return code

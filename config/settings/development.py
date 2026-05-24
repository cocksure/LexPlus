"""Настройки для разработки."""
from .base import *

DEBUG = True

# localhost и 127.0.0.1 — оба нужны для Google OAuth
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '[::1]', '*']

# Google OAuth: redirect URI в Google Console должен быть:
# http://localhost:8000/accounts/google/login/callback/
# ИЛИ
# http://127.0.0.1:8000/accounts/google/login/callback/

# SQLite для быстрого старта разработки (можно переключить на PostgreSQL)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# In-memory канальный слой для разработки
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}

# Кэш в памяти для разработки
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
    }
}

# Celery выполняется синхронно в разработке
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Debug toolbar
INSTALLED_APPS += ['debug_toolbar']
MIDDLEWARE = ['debug_toolbar.middleware.DebugToolbarMiddleware'] + MIDDLEWARE
INTERNAL_IPS = ['127.0.0.1', '::1']

# Email выводится в консоль
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Логи в консоль
LOGGING['handlers']['file']['filename'] = '/tmp/django.log'
LOGGING['handlers']['payment_file']['filename'] = '/tmp/payments.log'

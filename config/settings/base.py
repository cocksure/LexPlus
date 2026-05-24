"""
Базовые настройки Django для проекта LexPlus.
Общие параметры для всех окружений.
"""
import os
from pathlib import Path
from decouple import config, Csv

# Корневая директория проекта
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Секретный ключ — ВСЕГДА берётся из .env
SECRET_KEY = config('SECRET_KEY')

# Разрешённые хосты
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())

# ─── Приложения ───────────────────────────────────────────────
DJANGO_APPS = [
    'daphne',
    'modeltranslation',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'django.contrib.humanize',
]

THIRD_PARTY_APPS = [
    # Channels (WebSocket / SSE)
    'channels',
    # REST Framework
    'rest_framework',
    'rest_framework_simplejwt',
    'drf_spectacular',
    # Auth
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    # Security
    'axes',
    'csp',
    # i18n (moved to DJANGO_APPS for ordering)
    # Forms
    'widget_tweaks',
    'crispy_forms',
    'crispy_tailwind',
    # Celery
    'django_celery_beat',
    'django_celery_results',
]

LOCAL_APPS = [
    'apps.accounts',
    'apps.billing',
    'apps.legal',
    'apps.chat',
    'apps.documents',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ─── Middleware ───────────────────────────────────────────────
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',          # i18n
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',
    'axes.middleware.AxesMiddleware',                      # брутфорс защита
    'csp.middleware.CSPMiddleware',                        # CSP заголовки
]

ROOT_URLCONF = 'config.urls'

# ─── Шаблоны ─────────────────────────────────────────────────
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'django.template.context_processors.i18n',
                # Кастомный контекст процессор для глобальных данных
                'apps.accounts.context_processors.user_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# ─── Channels ─────────────────────────────────────────────────
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [config('REDIS_URL', default='redis://127.0.0.1:6379')],
        },
    },
}

# ─── База данных ──────────────────────────────────────────────
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='lexplus'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
        'OPTIONS': {
            'options': '-c default_transaction_isolation=read committed',
        },
    }
}

# ─── Кэш (Redis) ─────────────────────────────────────────────
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': config('REDIS_URL', default='redis://127.0.0.1:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'KEY_PREFIX': 'lexplus',
    }
}

# ─── Сессии через Redis ───────────────────────────────────────
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'

# ─── Пользовательская модель ──────────────────────────────────
AUTH_USER_MODEL = 'accounts.CustomUser'

# ─── Валидация паролей ────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
     'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ─── Бэкенды аутентификации ───────────────────────────────────
AUTHENTICATION_BACKENDS = [
    'axes.backends.AxesStandaloneBackend',
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
]

# ─── Интернационализация ──────────────────────────────────────
LANGUAGE_CODE = 'ru'
LANGUAGES = [
    ('ru', 'Русский'),
    ('uz', 'Oʻzbekcha'),
]
TIME_ZONE = 'Asia/Tashkent'
USE_I18N = True
USE_L10N = True
USE_TZ = True
LOCALE_PATHS = [BASE_DIR / 'locale']

# ─── Статические файлы ───────────────────────────────────────
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# ─── Медиа файлы ─────────────────────────────────────────────
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

SITE_ID = 1

# ─── Django Allauth ───────────────────────────────────────────
# Используем email вместо username — наша CustomUser модель без username поля
ACCOUNT_LOGIN_METHODS = {'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*', 'password1*', 'password2*']
ACCOUNT_EMAIL_VERIFICATION = 'optional'
ACCOUNT_UNIQUE_EMAIL = True

# Критично: отключаем username — наша модель его не имеет
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
# ACCOUNT_USERNAME_REQUIRED убран — заменён через ACCOUNT_SIGNUP_FIELDS выше

# Перенаправления после входа/выхода
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'

# Allauth адаптер для социальных аккаунтов — создаёт юзера без username
SOCIALACCOUNT_ADAPTER = 'apps.accounts.adapters.SocialAccountAdapter'

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': ['profile', 'email'],
        'AUTH_PARAMS': {'access_type': 'online'},
        'APP': {
            'client_id': config('GOOGLE_CLIENT_ID', default=''),
            'secret': config('GOOGLE_CLIENT_SECRET', default=''),
            'key': '',
        },
    }
}

# ─── JWT токены ───────────────────────────────────────────────
from datetime import timedelta
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
}

# ─── DRF ─────────────────────────────────────────────────────
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour',
        'login': '5/15min',
        'register': '3/hour',
    },
}

# ─── API документация ─────────────────────────────────────────
SPECTACULAR_SETTINGS = {
    'TITLE': 'LexPlus API',
    'DESCRIPTION': 'AI юридический помощник для Узбекистана',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
}

# ─── Защита от брутфорса (django-axes) ───────────────────────
AXES_FAILURE_LIMIT = 5               # 5 неудачных попыток
AXES_COOLOFF_TIME = 0.25             # 15 минут блокировки
AXES_LOCK_OUT_AT_FAILURE = True
AXES_ONLY_ADMIN_SITE = False
AXES_ENABLE_ACCESS_FAILURE_LOG = True

# ─── CSP (Content Security Policy) django-csp 4.0+ формат ───
CONTENT_SECURITY_POLICY = {
    'DIRECTIVES': {
        'default-src': ("'self'",),
        'script-src': (
            "'self'", "'unsafe-inline'",
            "'unsafe-eval'",          # Alpine.js v3 требует Function() для реактивности
            "cdn.tailwindcss.com",   # Tailwind CDN
            "cdn.jsdelivr.net",       # Alpine.js, Marked.js
            "unpkg.com",              # HTMX
        ),
        'style-src': (
            "'self'", "'unsafe-inline'",
            "cdn.tailwindcss.com",    # Tailwind inject styles
            "cdn.jsdelivr.net",
            "fonts.googleapis.com",
        ),
        'font-src': ("'self'", "fonts.gstatic.com", "data:"),
        'img-src': ("'self'", "data:", "blob:", "*.googleusercontent.com"),
        'connect-src': ("'self'", "ws:", "wss:"),
        'worker-src': ("'self'", "blob:"),
    }
}

# ─── Celery ───────────────────────────────────────────────────
CELERY_BROKER_URL = config('REDIS_URL', default='redis://127.0.0.1:6379/0')
CELERY_RESULT_BACKEND = 'django-db'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

# ─── AI провайдеры ────────────────────────────────────────────
ANTHROPIC_API_KEY = config('ANTHROPIC_API_KEY', default='')
OPENAI_API_KEY = config('OPENAI_API_KEY', default='')

# ─── AI модели ───────────────────────────────────────────────
# Claude: актуальная модель (без deprecation warning)
AI_PRIMARY_MODEL = 'claude-sonnet-4-5'
# OpenAI: резервная модель
AI_FALLBACK_MODEL = 'gpt-4o'

# Порядок провайдеров: ['claude', 'openai'] или ['openai'] если нет Claude кредитов
# Система автоматически переключается при любой ошибке первого провайдера
AI_PROVIDERS_ORDER = ['claude', 'openai']

# Системный промт юридического ассистента
LEGAL_SYSTEM_PROMPT_RU = """Ты профессиональный юрист-консультант, специализирующийся 
на законодательстве Республики Узбекистан. Отвечай чётко, структурированно, 
всегда ссылайся на конкретные статьи и законы УЗ. 
Предупреждай, что консультация носит информационный характер и рекомендуй 
обратиться к практикующему юристу для серьёзных дел.
Форматируй ответы с использованием Markdown для лучшей читаемости."""

LEGAL_SYSTEM_PROMPT_UZ = """Siz O'zbekiston Respublikasi qonunchiligiga ixtisoslashgan 
professional yuridik maslahatchi siz. Aniq, tizimli javob bering, 
har doim O'zbekiston qonunlarining aniq moddalariga murojaat qiling.
Maslahat axborot xarakteriga ega ekanligini va jiddiy ishlar uchun 
amaliyotchi yuristga murojaat qilishni tavsiya qilishni unutmang."""

# ─── Платёжные системы ────────────────────────────────────────
PAYME_MERCHANT_ID = config('PAYME_MERCHANT_ID', default='')
PAYME_SECRET_KEY = config('PAYME_SECRET_KEY', default='')
PAYME_TEST_MODE = config('PAYME_TEST_MODE', default=True, cast=bool)

CLICK_SERVICE_ID = config('CLICK_SERVICE_ID', default='')
CLICK_MERCHANT_ID = config('CLICK_MERCHANT_ID', default='')
CLICK_SECRET_KEY = config('CLICK_SECRET_KEY', default='')

# ─── SMS (Eskiz.uz) ───────────────────────────────────────────
ESKIZ_EMAIL = config('ESKIZ_EMAIL', default='')
ESKIZ_PASSWORD = config('ESKIZ_PASSWORD', default='')
ESKIZ_TOKEN_CACHE_KEY = 'eskiz_token'

# ─── Sentry ───────────────────────────────────────────────────
SENTRY_DSN = config('SENTRY_DSN', default='')

# ─── Crispy Forms ─────────────────────────────────────────────
CRISPY_ALLOWED_TEMPLATE_PACKS = 'tailwind'
CRISPY_TEMPLATE_PACK = 'tailwind'

# ─── Email ────────────────────────────────────────────────────
EMAIL_BACKEND = config(
    'EMAIL_BACKEND',
    default='django.core.mail.backends.console.EmailBackend'
)
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = True
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL', default='noreply@lexplus.uz')

# ─── Логирование ─────────────────────────────────────────────
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {asctime} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'maxBytes': 1024 * 1024 * 10,  # 10 MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
        'payment_file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'payments.log',
            'maxBytes': 1024 * 1024 * 5,
            'backupCount': 3,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
        },
        'apps': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'payments': {
            'handlers': ['console', 'payment_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'security': {
            'handlers': ['console', 'file'],
            'level': 'WARNING',
            'propagate': False,
        },
    },
}

# ─── modeltranslation ─────────────────────────────────────────
MODELTRANSLATION_DEFAULT_LANGUAGE = 'ru'
MODELTRANSLATION_LANGUAGES = ('ru', 'uz')
MODELTRANSLATION_FALLBACK_LANGUAGES = ('ru', 'uz')

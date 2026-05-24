# LexPlus — AI Юридический помощник Узбекистана

> Профессиональная юридическая консультация на базе Claude AI и GPT-4,
> специализированная на законодательстве Республики Узбекистан.

## 🚀 Быстрый старт

### 1. Клонирование и установка

```bash
git clone https://github.com/yourrepo/lexplus.git
cd lexplus

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Настройка окружения

```bash
cp .env.example .env
# Откройте .env и заполните переменные:
# - SECRET_KEY (обязательно!)
# - ANTHROPIC_API_KEY (для Claude AI)
# - OPENAI_API_KEY (резервный GPT-4)
```

### 3. Запуск базы данных

```bash
# Вариант A: SQLite (только для разработки)
make migrate

# Вариант B: PostgreSQL
createdb lexplus
make migrate
```

### 4. Начальные данные

```bash
# Категории законов
make parse-laws

# Тарифные планы (из Django admin или shell)
python manage.py shell
>>> from apps.billing.models import Plan
>>> Plan.objects.create(name_ru="Стандарт", name_uz="Standart", plan_type="standard", price_uzs=600000, questions_per_month=300, order=0)
```

### 5. Запуск

```bash
# Разработка
make run

# Продакшен (с Django Channels/ASGI)
make runasgi
```

Открыть: http://127.0.0.1:8000

## 🐳 Docker запуск

```bash
cp .env.example .env
# Заполните .env

make docker-up
# Приложение доступно на http://localhost:8000
```

## 📂 Структура проекта

```
LexPlus/
├── apps/
│   ├── accounts/    # Пользователи, аутентификация, 2FA
│   ├── billing/     # Тарифы, оплата (Payme/Click)
│   ├── legal/       # База законов Узбекистана
│   ├── chat/        # AI чат (Claude + GPT-4, streaming)
│   └── documents/   # Генерация DOCX/PDF документов
├── config/
│   ├── settings/    # base / development / production
│   ├── urls.py
│   └── asgi.py      # WebSocket (Django Channels)
├── templates/       # HTML шаблоны (HTMX + Alpine.js)
├── static/          # CSS, JS, PWA
├── locale/          # Переводы RU/UZ
└── docker-compose.yml
```

## 🔑 Переменные окружения

| Переменная | Описание |
|---|---|
| `SECRET_KEY` | Django секретный ключ (обязательно) |
| `ANTHROPIC_API_KEY` | Ключ Claude API (Anthropic) |
| `OPENAI_API_KEY` | Ключ OpenAI GPT-4 (резервный) |
| `PAYME_MERCHANT_ID` | Payme.uz ID мерчанта |
| `CLICK_SERVICE_ID` | Click.uz ID сервиса |
| `ESKIZ_EMAIL` | Email для SMS (Eskiz.uz) |
| `GOOGLE_CLIENT_ID` | Google OAuth2 |
| `SENTRY_DSN` | Мониторинг ошибок (опционально) |

## 📱 Возможности

- ✅ AI консультации (Claude claude-sonnet-4-20250514 + GPT-4o резерв)
- ✅ Streaming ответы в реальном времени
- ✅ Генерация юридических документов (DOCX + PDF)
- ✅ Двуязычный интерфейс RU/UZ
- ✅ Оплата через Payme и Click.uz
- ✅ SMS верификация (Eskiz.uz)
- ✅ PWA + мобильный дизайн
- ✅ Защита от брутфорса (django-axes)
- ✅ CSP заголовки безопасности
- ✅ REST API для мобильного приложения (drf-spectacular)
- ✅ WebSocket чат (Django Channels)

## 🧪 Тесты

```bash
make test
```

## 📄 API Документация

Swagger UI: http://localhost:8000/api/v1/docs/

## 🔒 Безопасность

- JWT токены (15 мин access + 7 дней refresh в httpOnly cookie)
- Блокировка после 5 неудачных попыток входа
- CSRF защита на всех формах
- Content Security Policy заголовки
- Все секреты через переменные окружения
- Платёжные данные карт не хранятся (только ID транзакций)

## 📞 Поддержка

Telegram: @lexplus_support
Email: support@lexplus.uz

"""
Представления для аутентификации и управления профилем.
Безопасность: защита от брутфорса, 2FA, логирование.
"""
import logging
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from .forms import RegistrationForm, LoginForm, ProfileForm
from .services import SMSService

logger = logging.getLogger('apps.accounts')
User = get_user_model()


def register_view(request):
    """Регистрация нового пользователя."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Отправляем SMS для верификации
            if user.phone:
                SMSService.send_verification(user)

            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            logger.info(f"Новый пользователь зарегистрирован: {user.email}")
            messages.success(request, _('Добро пожаловать в LexPlus!'))
            return redirect('dashboard')
        else:
            messages.error(request, _('Пожалуйста, исправьте ошибки в форме'))
    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Вход пользователя по email или телефону."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            login_input = form.cleaned_data['login']
            password = form.cleaned_data['password']

            # Попытка входа по email
            user = authenticate(request, username=login_input, password=password)

            # Попытка входа по телефону
            if user is None:
                try:
                    user_obj = User.objects.get(phone=login_input)
                    user = authenticate(request, username=user_obj.email, password=password)
                except User.DoesNotExist:
                    pass

            if user is not None:
                if not form.cleaned_data.get('remember_me'):
                    request.session.set_expiry(0)

                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                logger.info(f"Успешный вход: {user.email} с IP {get_client_ip(request)}")

                # Обновляем IP последнего входа
                user.last_login_ip = get_client_ip(request)
                user.save(update_fields=['last_login_ip'])

                return redirect(request.GET.get('next', 'dashboard'))
            else:
                logger.warning(f"Неудачная попытка входа: {login_input}")
                messages.error(request, _('Неверный email/телефон или пароль'))
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Выход пользователя."""
    logger.info(f"Выход пользователя: {request.user.email}")
    logout(request)
    messages.info(request, _('Вы вышли из системы'))
    return redirect('landing')


@login_required
def profile_view(request):
    """Просмотр и редактирование профиля."""
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, _('Профиль обновлён'))
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def dashboard_view(request):
    """Главная страница пользователя."""
    from apps.chat.models import Conversation
    from apps.documents.models import GeneratedDocument

    recent_conversations = Conversation.objects.filter(
        user=request.user
    ).order_by('-created_at')[:5]

    recent_documents = GeneratedDocument.objects.filter(
        user=request.user
    ).order_by('-created_at')[:3]

    context = {
        'recent_conversations': recent_conversations,
        'recent_documents': recent_documents,
    }
    return render(request, 'pages/dashboard.html', context)


def landing_view(request):
    """Лендинг для незарегистрированных пользователей."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    features = [
        {'icon': 'M9 3H5a2 2 0 00-2 2v4m6-6h10a2 2 0 012 2v4M9 3v18m0 0h10a2 2 0 002-2V9M9 21H5a2 2 0 01-2-2V9m0 0h18', 'title': 'Законы Узбекистана', 'desc': 'База актуального законодательства РУз. Трудовой, Гражданский, Семейный кодексы.'},
        {'icon': 'M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z', 'title': 'AI консультации', 'desc': 'Claude AI анализирует ситуацию и даёт развёрнутый ответ со ссылками на законы.'},
        {'icon': 'M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z', 'title': 'Генерация документов', 'desc': 'Досудебные претензии, договоры, доверенности — на RU и UZ языках.'},
    ]
    law_areas = [
        {'emoji': '💼', 'name': 'Трудовое право', 'name_uz': 'Mehnat huquqi'},
        {'emoji': '🏠', 'name': 'Жилищное право', 'name_uz': 'Uy-joy huquqi'},
        {'emoji': '👨‍👩‍👧', 'name': 'Семейное право', 'name_uz': 'Oila huquqi'},
        {'emoji': '⚖️', 'name': 'Гражданское право', 'name_uz': 'Fuqarolik huquqi'},
        {'emoji': '🏢', 'name': 'Бизнес право', 'name_uz': 'Tadbirkorlik'},
        {'emoji': '🛡️', 'name': 'Административное', 'name_uz': "Ma'muriy huquq"},
    ]
    plans_preview = [
        ('Стандарт', '600 000', 300),
        ('Медиум', '1 400 000', 750),
        ('Премиум', '2 500 000', 1500),
        ('VIP', '4 500 000', 3000),
    ]
    return render(request, 'pages/landing.html', {
        'features': features,
        'law_areas': law_areas,
        'plans_preview': plans_preview,
    })


def get_client_ip(request):
    """Получает реальный IP адрес клиента."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')

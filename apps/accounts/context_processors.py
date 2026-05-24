"""
Контекстные процессоры для глобальных данных шаблонов.
Добавляют данные о пользователе в каждый запрос.
"""
from django.utils import timezone


def user_context(request):
    """Глобальный контекст для всех шаблонов."""
    context = {
        'current_year': timezone.now().year,
        'app_name': 'LexPlus',
    }

    if request.user.is_authenticated:
        context.update({
            'questions_left': request.user.questions_left,
            'user_language': request.user.language,
            'subscription_type': request.user.subscription_type,
        })

    return context

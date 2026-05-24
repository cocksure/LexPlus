"""
Кастомные адаптеры allauth для работы с CustomUser (email вместо username).
"""
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.adapter import DefaultAccountAdapter
from django.contrib.auth import get_user_model

User = get_user_model()


class AccountAdapter(DefaultAccountAdapter):
    """Адаптер для обычной email-аутентификации."""

    def populate_username(self, request, user):
        """Наша модель не использует username — пропускаем."""
        pass

    def save_user(self, request, user, form, commit=True):
        """Сохраняем пользователя без username."""
        data = form.cleaned_data
        user.email = data.get('email', '')
        if 'password1' in data:
            user.set_password(data['password1'])
        else:
            user.set_unusable_password()
        if commit:
            user.save()
        return user


class SocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Адаптер для OAuth входа (Google и др.).
    Создаёт CustomUser с email, без username.
    """

    def populate_user(self, request, sociallogin, data):
        """
        Заполняет поля пользователя из данных Google OAuth.
        data содержит: email, name, first_name, last_name, ...
        """
        user = super().populate_user(request, sociallogin, data)

        # Берём full_name из Google профиля
        name = data.get('name', '')
        first = data.get('first_name', '')
        last = data.get('last_name', '')

        if name:
            user.full_name = name
        elif first or last:
            user.full_name = f"{first} {last}".strip()
        else:
            # Используем email как имя если ничего нет
            user.full_name = user.email.split('@')[0]

        return user

    def save_user(self, request, sociallogin, form=None):
        """Сохраняет пользователя после Google OAuth."""
        user = super().save_user(request, sociallogin, form)

        # Помечаем email как подтверждённый (Google уже проверил)
        if not user.is_verified:
            user.is_verified = True
            user.save(update_fields=['is_verified'])

        return user

    def is_auto_signup_allowed(self, request, sociallogin):
        """Разрешаем автоматическую регистрацию через Google."""
        return True

    def is_open_for_signup(self, request, sociallogin):
        """Регистрация через Google всегда открыта."""
        return True
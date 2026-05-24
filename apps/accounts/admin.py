"""Настройки админ-панели для моделей аккаунтов."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import CustomUser, SMSVerification


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Расширенный интерфейс управления пользователями."""
    model = CustomUser
    list_display = [
        'email', 'full_name', 'phone', 'subscription_type',
        'questions_left', 'is_verified', 'is_active', 'date_joined'
    ]
    list_filter = ['subscription_type', 'is_verified', 'is_active', 'language']
    search_fields = ['email', 'full_name', 'phone']
    ordering = ['-date_joined']

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Личные данные'), {'fields': ('full_name', 'phone', 'avatar', 'language')}),
        (_('Подписка'), {'fields': ('subscription_type', 'questions_left', 'questions_reset_date')}),
        (_('Безопасность'), {'fields': ('is_verified', 'phone_verified', 'two_factor_enabled', 'last_login_ip')}),
        (_('Права'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Даты'), {'fields': ('date_joined', 'last_login')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'password1', 'password2'),
        }),
    )


@admin.register(SMSVerification)
class SMSVerificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'code', 'created_at', 'is_used', 'expires_at']
    list_filter = ['is_used']
    readonly_fields = ['created_at']

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import Plan, Subscription, Payment


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ['name_ru', 'price_uzs', 'questions_per_month', 'has_documents', 'is_active', 'order']
    list_editable = ['order', 'is_active']
    list_filter = ['is_active', 'has_voice', 'has_documents']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'started_at', 'expires_at', 'is_active', 'auto_renew']
    list_filter = ['is_active', 'auto_renew', 'plan']
    search_fields = ['user__email', 'user__full_name']
    raw_id_fields = ['user']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['user', 'amount', 'currency', 'provider', 'status', 'created_at']
    list_filter = ['status', 'provider', 'currency']
    search_fields = ['user__email', 'transaction_id']
    readonly_fields = ['id', 'created_at', 'updated_at']
    raw_id_fields = ['user']

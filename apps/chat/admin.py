from django.contrib import admin
from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'language', 'messages_count', 'created_at']
    list_filter = ['language', 'is_archived']
    search_fields = ['user__email', 'title']
    raw_id_fields = ['user']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'role', 'ai_provider', 'tokens_used', 'created_at']
    list_filter = ['role', 'ai_provider', 'is_flagged']
    search_fields = ['content']
    readonly_fields = ['id', 'created_at']

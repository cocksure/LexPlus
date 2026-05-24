from django.contrib import admin
from .models import LawCategory, LawDocument


@admin.register(LawCategory)
class LawCategoryAdmin(admin.ModelAdmin):
    list_display = ['name_ru', 'slug', 'order', 'is_active']
    list_editable = ['order', 'is_active']
    prepopulated_fields = {'slug': ('name_ru',)}


@admin.register(LawDocument)
class LawDocumentAdmin(admin.ModelAdmin):
    list_display = ['title_ru', 'category', 'document_type', 'law_number', 'published_date', 'is_active']
    list_filter = ['category', 'document_type', 'is_active']
    search_fields = ['title_ru', 'title_uz', 'law_number']
    readonly_fields = ['created_at', 'last_updated']

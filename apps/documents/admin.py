from django.contrib import admin
from .models import DocumentTemplate, GeneratedDocument


@admin.register(DocumentTemplate)
class DocumentTemplateAdmin(admin.ModelAdmin):
    list_display = ['name_ru', 'doc_type', 'is_active', 'order']
    list_editable = ['is_active', 'order']


@admin.register(GeneratedDocument)
class GeneratedDocumentAdmin(admin.ModelAdmin):
    list_display = ['user', 'template', 'language', 'download_count', 'created_at']
    list_filter = ['template', 'language']
    search_fields = ['user__email']
    raw_id_fields = ['user']
    readonly_fields = ['id', 'created_at', 'updated_at']

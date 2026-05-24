"""
Модели для генерации юридических документов.
Шаблоны на RU и UZ с переменными {{...}}.
"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class DocumentTemplate(models.Model):
    """Шаблон юридического документа."""

    class DocumentType(models.TextChoices):
        PRETENSION = 'pretension', _('Досудебная претензия')
        LAWSUIT = 'lawsuit', _('Исковое заявление')
        LABOR_CONTRACT = 'labor_contract', _('Трудовой договор')
        RENT_CONTRACT = 'rent_contract', _('Договор аренды жилья')
        POWER_OF_ATTORNEY = 'power_of_attorney', _('Доверенность')
        LOAN_AGREEMENT = 'loan_agreement', _('Договор займа')

    doc_type = models.CharField(
        max_length=30, choices=DocumentType.choices, unique=True
    )
    name_ru = models.CharField(_('Название (RU)'), max_length=200)
    name_uz = models.CharField(_('Название (UZ)'), max_length=200)
    description_ru = models.TextField(_('Описание (RU)'), blank=True)
    description_uz = models.TextField(_('Описание (UZ)'), blank=True)
    icon = models.CharField(max_length=50, default='document-text')

    # Готовый текст шаблона с {{placeholders}} — заменяются при заполнении
    template_content_ru = models.TextField(
        _('Текст шаблона (RU)'), blank=True,
        help_text='Полный текст документа с {{field_name}} плейсхолдерами'
    )
    template_content_uz = models.TextField(
        _('Текст шаблона (UZ)'), blank=True,
        help_text='To\'liq hujjat matni {{field_name}} joylashtirgichlari bilan'
    )

    # Файлы шаблонов (docx) — не обязательны если есть template_content
    template_file_ru = models.FileField(
        upload_to='templates/ru/', blank=True, null=True
    )
    template_file_uz = models.FileField(
        upload_to='templates/uz/', blank=True, null=True
    )

    # Обязательные поля в JSON формате
    required_fields = models.JSONField(
        _('Обязательные поля'),
        default=list,
        help_text='Список полей в формате [{"name": "field", "label_ru": "...", "label_uz": "..."}]'
    )

    category = models.CharField(max_length=50, default='general')
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = _('Шаблон документа')
        verbose_name_plural = _('Шаблоны документов')
        ordering = ['order']

    def __str__(self):
        return self.name_ru


class GeneratedDocument(models.Model):
    """Сгенерированный документ пользователя."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='generated_documents')
    template = models.ForeignKey(DocumentTemplate, on_delete=models.PROTECT)

    # Данные для заполнения шаблона
    filled_data = models.JSONField(_('Данные документа'), default=dict)

    # Сгенерированные файлы
    file_docx_ru = models.FileField(upload_to='documents/ru/%Y/%m/', blank=True, null=True)
    file_pdf_ru = models.FileField(upload_to='documents/ru/pdf/%Y/%m/', blank=True, null=True)
    file_docx_uz = models.FileField(upload_to='documents/uz/%Y/%m/', blank=True, null=True)
    file_pdf_uz = models.FileField(upload_to='documents/uz/pdf/%Y/%m/', blank=True, null=True)

    download_count = models.PositiveIntegerField(default=0)
    language = models.CharField(max_length=2, default='ru')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Сгенерированный документ')
        verbose_name_plural = _('Сгенерированные документы')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.display_name} — {self.template.name_ru}"

"""
Модели для правовой базы знаний Узбекистана.
Категории законов и документы с переводами.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class LawCategory(models.Model):
    """Категория правовых документов."""
    name_ru = models.CharField(_('Название (RU)'), max_length=200)
    name_uz = models.CharField(_('Название (UZ)'), max_length=200)
    icon = models.CharField(_('Иконка'), max_length=50, default='scale')
    description_ru = models.TextField(_('Описание (RU)'), blank=True)
    description_uz = models.TextField(_('Описание (UZ)'), blank=True)
    slug = models.SlugField(unique=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = _('Категория законов')
        verbose_name_plural = _('Категории законов')
        ordering = ['order']

    def __str__(self):
        return self.name_ru


class LawDocument(models.Model):
    """Правовой документ (закон, кодекс, постановление)."""

    class DocumentType(models.TextChoices):
        LAW = 'law', _('Закон')
        CODE = 'code', _('Кодекс')
        DECREE = 'decree', _('Указ')
        RESOLUTION = 'resolution', _('Постановление')
        REGULATION = 'regulation', _('Положение')

    category = models.ForeignKey(
        LawCategory, on_delete=models.CASCADE, related_name='documents'
    )
    document_type = models.CharField(
        max_length=20, choices=DocumentType.choices, default=DocumentType.LAW
    )

    title_ru = models.CharField(_('Заголовок (RU)'), max_length=500)
    title_uz = models.CharField(_('Заголовок (UZ)'), max_length=500)

    content_ru = models.TextField(_('Содержание (RU)'))
    content_uz = models.TextField(_('Содержание (UZ)'), blank=True)

    # Метаданные
    law_number = models.CharField(_('Номер закона'), max_length=100, blank=True)
    source_url = models.URLField(_('Источник'), blank=True)
    published_date = models.DateField(_('Дата публикации'), null=True, blank=True)

    is_active = models.BooleanField(default=True)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Правовой документ')
        verbose_name_plural = _('Правовые документы')
        ordering = ['-published_date', 'title_ru']

    def __str__(self):
        return f"{self.law_number}: {self.title_ru[:80]}" if self.law_number else self.title_ru[:80]

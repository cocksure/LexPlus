"""
Привязывает созданные .docx Word-шаблоны к записям DocumentTemplate в БД.
Запускать ПОСЛЕ create_docx_templates.

Запуск: python manage.py link_docx_templates
"""
from pathlib import Path
from django.core.management.base import BaseCommand
from django.core.files import File
from apps.documents.models import DocumentTemplate

TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / 'template_files'


class Command(BaseCommand):
    help = 'Привязывает .docx шаблоны к DocumentTemplate.template_file_ru'

    def handle(self, *args, **options):
        if not TEMPLATES_DIR.exists():
            self.stdout.write(self.style.ERROR(
                f'Папка {TEMPLATES_DIR} не найдена. Сначала запустите create_docx_templates.'
            ))
            return

        ok = skip = fail = 0

        for template in DocumentTemplate.objects.all():
            docx_path = TEMPLATES_DIR / f'{template.doc_type}_ru.docx'
            if not docx_path.exists():
                self.stdout.write(f'  ⚠ {template.doc_type}: файл не найден, пропуск')
                skip += 1
                continue

            try:
                with open(docx_path, 'rb') as f:
                    template.template_file_ru.save(
                        f'{template.doc_type}_ru.docx',
                        File(f),
                        save=True,
                    )
                size = docx_path.stat().st_size
                self.stdout.write(f'  ✓ {template.name_ru} ({size:,} байт)')
                ok += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  ✗ {template.doc_type}: {e}'))
                fail += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nГотово! Привязано: {ok}, пропущено: {skip}, ошибок: {fail}'
        ))
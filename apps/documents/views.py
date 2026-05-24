"""
Представления для работы с документами.
Использует готовые шаблоны с {{placeholders}} — мгновенная генерация.
AI используется как fallback если шаблон ещё не готов.
"""
import logging
from pathlib import Path
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, HttpResponse
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from .models import DocumentTemplate, GeneratedDocument
from .generators import DocxGenerator, PDFGenerator

# Папка с готовыми .docx Word-шаблонами
DOCX_TEMPLATES_DIR = Path(settings.BASE_DIR) / 'apps' / 'documents' / 'template_files'

logger = logging.getLogger('apps.documents')

# ── Конфигурация категорий ────────────────────────────────────────
CATEGORY_CONFIG = [
    {'key': 'shartnoma',   'icon': '📝', 'ru': 'Договоры',                'uz': 'Shartnomalar'},
    {'key': 'kochmas',     'icon': '🏠', 'ru': 'Недвижимость',            'uz': "Ko'chmas mulk"},
    {'key': 'avto',        'icon': '🚗', 'ru': 'Автотранспорт',           'uz': 'Avtotransport'},
    {'key': 'mehnat_sud',  'icon': '⚖️', 'ru': 'Трудовые споры',         'uz': 'Mehnat nizolari'},
    {'key': 'oila_sud',    'icon': '👨‍👩‍👧', 'ru': 'Семейные дела',        'uz': 'Oilaviy ishlar'},
    {'key': 'zarar_sud',   'icon': '💰', 'ru': 'Возмещение ущерба',       'uz': 'Zarar undirish'},
    {'key': 'sud_ariza',   'icon': '📋', 'ru': 'Заявления в суд',         'uz': 'Sud arizalari'},
    {'key': 'shikoyat',    'icon': '📤', 'ru': 'Жалобы и апелляции',      'uz': 'Shikoyat va apellyatsiya'},
    {'key': 'dalolatnoma', 'icon': '✅', 'ru': 'Акты',                    'uz': 'Dalolatnomalar'},
    {'key': 'jismoniy',    'icon': '👤', 'ru': 'Личные документы',        'uz': 'Shaxsiy hujjatlar'},
    {'key': 'ai',          'icon': '✨', 'ru': 'ИИ Документ',             'uz': 'AI Hujjat'},
]

# ── Вспомогательные функции для построения вкладок ───────────────
def _tabs_4(doc, p1, p1_uz, p2, p2_uz, cont='Условия', cont_uz='Shartlar'):
    return [
        {'key': 'doc',     'ru': 'Реквизиты', 'uz': "Ma'lumotlar"},
        {'key': 'party1',  'ru': p1,          'uz': p1_uz},
        {'key': 'party2',  'ru': p2,          'uz': p2_uz},
        {'key': 'content', 'ru': cont,        'uz': cont_uz},
    ]

def _tabs_3(doc, p1, p1_uz, cont='Содержание', cont_uz='Mazmun'):
    return [
        {'key': 'doc',     'ru': 'Реквизиты', 'uz': "Ma'lumotlar"},
        {'key': 'party1',  'ru': p1,          'uz': p1_uz},
        {'key': 'content', 'ru': cont,        'uz': cont_uz},
    ]

def _tabs_2(p1='Стороны', p1_uz='Tomonlar', cont='Условия', cont_uz='Shartlar'):
    return [
        {'key': 'party',   'ru': p1,   'uz': p1_uz},
        {'key': 'content', 'ru': cont, 'uz': cont_uz},
    ]

# ── Конфигурация вкладок (вертикальная навигация) ────────────────
TAB_CONFIG = {
    # ── Существующие шаблоны ──────────────────────────────────────
    'sale_contract':       _tabs_4('doc', 'Продавец',    'Sotuvchi',     'Покупатель',     'Xaridor'),
    'loan_agreement':      _tabs_4('doc', 'Займодавец',  'Qarz beruvchi','Заёмщик',        'Qarz oluvchi'),
    'rent_contract':       _tabs_4('doc', 'Арендодатель','Ijara beruvchi','Арендатор',     'Ijarador'),
    'labor_contract':      _tabs_4('doc', 'Работодатель','Ish beruvchi', 'Работник',       'Xodim'),
    'service_contract':    _tabs_4('doc', 'Заказчик',    'Buyurtmachi',  'Исполнитель',    'Ijrochi'),
    'power_of_attorney':   _tabs_4('doc', 'Доверитель',  'Ishonchnoma beruvchi', 'Поверенный', 'Vakil', 'Полномочия', 'Vakolat'),
    'money_receipt':       _tabs_4('doc', 'Получатель',  'Qabul qiluvchi','Передающий',   'Beruvchi', 'Сумма', 'Summa'),
    'lawsuit':             _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',       'Javobgar', 'Содержание', 'Mazmun'),
    'pretension':          _tabs_4('doc', 'Заявитель',   'Ariza beruvchi','Адресат',       'Manzildor', 'Содержание', 'Mazmun'),
    'nda':                 _tabs_2(),
    'supply_contract':     _tabs_2(),
    'work_completion_act': _tabs_2('Стороны', 'Tomonlar', 'Детали', 'Tafsilotlar'),

    # ── Shartnomalar — yangi ──────────────────────────────────────
    'construction_c':      _tabs_4('doc', 'Заказчик',    'Buyurtmachi',  'Подрядчик',     'Pudratchi'),
    'advertising_c':       _tabs_4('doc', 'Заказчик',    'Buyurtmachi',  'Исполнитель',   'Ijrochi'),
    'contracting_c':       _tabs_4('doc', 'Заготовитель','Tayyorlovchi', 'Производитель', 'Ishlab chiqaruvchi'),
    'alimony_agreement':   _tabs_4('doc', 'Плательщик',  'To\'lovchi',   'Получатель',    'Oluvchi', 'Сумма', 'Summa'),
    'debt_transfer':       _tabs_4('doc', 'Сторона 1',   '1-tomon',      'Сторона 2',     '2-tomon'),
    'purchase_sale':       _tabs_4('doc', 'Продавец',    'Sotuvchi',     'Покупатель',    'Xaridor'),
    'term_incompetent':    _tabs_4('doc', 'Работодатель','Ish beruvchi', 'Работник',      'Xodim', 'Причина', 'Sabab'),

    # ── Ko'chmas mulk — yangi ─────────────────────────────────────
    'property_lease':      _tabs_4('doc', 'Арендодатель','Ijara beruvchi','Арендатор',    'Ijarador', 'Объект', 'Mulk'),
    'real_estate_sale':    _tabs_4('doc', 'Продавец',    'Sotuvchi',     'Покупатель',    'Xaridor',  'Объект', 'Mulk'),
    'realtor_contract':    _tabs_4('doc', 'Клиент',      'Mijoz',        'Риелтор',       'Rieltор'),
    'lifetime_maint':      _tabs_4('doc', 'Получатель',  'Oluvchi',      'Плательщик',   'To\'lovchi', 'Объект', 'Mulk'),
    'share_construct':     _tabs_4('doc', 'Застройщик',  'Quruvchi',     'Дольщик',      'Ulush egasi', 'Объект', 'Mulk'),

    # ── Avtotransport — yangi ─────────────────────────────────────
    'passenger_transport': _tabs_4('doc', 'Перевозчик',  'Tashuvchi',    'Пассажир',     'Yo\'lovchi'),
    'auto_sale':           _tabs_4('doc', 'Продавец',    'Sotuvchi',     'Покупатель',   'Xaridor',   'Автомобиль', 'Avtomobil'),
    'auto_rent':           _tabs_4('doc', 'Арендодатель','Ijaraga beruvchi','Арендатор', 'Ijarakor',  'Автомобиль', 'Avtomobil'),

    # ── Mehnat nizolari ───────────────────────────────────────────
    'salary_claim':         _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'salary_employer_err':  _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'salary_unpaid':        _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'salary_delay_comp':    _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'salary_holiday':       _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'bonus_claim':          _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'vacation_comp':        _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'salary_all':           _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'workbook_delay':       _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),
    'work_injury_claim':    _tabs_4('doc', 'Работник',   'Xodim',        'Работодатель', 'Ish beruvchi', 'Предмет иска', "Da'vo predmeti"),

    # ── Oilaviy ishlar ────────────────────────────────────────────
    'alimony_penalty':     _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',     'Javobgar', 'Предмет иска', "Da'vo predmeti"),
    'child_upbringing':    _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',     'Javobgar', 'Предмет иска', "Da'vo predmeti"),
    'divorce_claim':       _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',     'Javobgar', 'Предмет иска', "Da'vo predmeti"),
    'alimony_claim':       _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',     'Javobgar', 'Предмет иска', "Da'vo predmeti"),

    # ── Zarar undirish ────────────────────────────────────────────
    'rent_debt_claim':     _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',     'Javobgar', 'Предмет иска', "Da'vo predmeti"),
    'fire_damage_claim':   _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',     'Javobgar', 'Предмет иска', "Da'vo predmeti"),
    'crime_damage_claim':  _tabs_4('doc', 'Истец',       "Da'vogar",     'Ответчик',     'Javobgar', 'Предмет иска', "Da'vo predmeti"),

    # ── Sud arizalari ─────────────────────────────────────────────
    'court_decision_cp':   _tabs_3('doc', 'Заявитель',   'Ariza beruvchi', 'Суть',     'Mohiyat'),
    'court_case_restore':  _tabs_3('doc', 'Заявитель',   'Ariza beruvchi', 'Суть',     'Mohiyat'),
    'claim_sec_change':    _tabs_3('doc', 'Заявитель',   'Ariza beruvchi', 'Суть',     'Mohiyat'),
    'proceedings_end':     _tabs_3('doc', 'Заявитель',   'Ariza beruvchi', 'Суть',     'Mohiyat'),
    'court_order_cancel':  _tabs_3('doc', 'Заявитель',   'Ariza beruvchi', 'Суть',     'Mohiyat'),
    'court_order_dup':     _tabs_3('doc', 'Заявитель',   'Ariza beruvchi', 'Суть',     'Mohiyat'),

    # ── Shikoyatlar ───────────────────────────────────────────────
    'cassation_civil':     _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'appeal_economic':     _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'cassation_economic':  _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'appeal_econ_2':       _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'appeal_fine':         _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'cassation_deadline':  _tabs_3('doc', 'Заявитель',  'Ariza beruvchi','Асос',   'Asos'),
    'cassation_obj':       _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'appeal_obj':          _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'private_ruling':      _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'admin_offence':       _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),
    'appeal_general':      _tabs_3('doc', 'Шикоятчи',   'Shikoyatchi', 'Асос',    'Asos'),

    # ── Dalolatnomalar ────────────────────────────────────────────
    'product_delivery':    _tabs_4('doc', 'Поставщик',  'Yetkazib beruvchi','Получатель','Qabul qiluvchi','Продукция','Mahsulot'),
}


def _fill_template(template_text: str, field_values: dict) -> str:
    """
    Заменяет {{field_name}} плейсхолдеры на значения.
    field_values: {field_name: value, ...}
    """
    result = template_text
    for name, value in field_values.items():
        result = result.replace('{{' + name + '}}', str(value) if value else f'[{name}]')
    return result


@login_required
def document_list(request):
    """Список моих документов."""
    documents = GeneratedDocument.objects.filter(
        user=request.user
    ).select_related('template').order_by('-created_at')
    templates = DocumentTemplate.objects.filter(is_active=True)
    return render(request, 'documents/list.html', {
        'documents': documents,
        'templates': templates,
    })


@login_required
def document_create(request, template_type=None):
    """
    Создание документа.
    Если template_type задан — показываем/обрабатываем форму.
    Иначе — страница выбора шаблона.
    """
    if template_type:
        template = get_object_or_404(DocumentTemplate, doc_type=template_type, is_active=True)
    else:
        template = None

    templates = DocumentTemplate.objects.filter(is_active=True)

    # Tahrirlash rejimi: mavjud hujjat ma'lumotlarini oldindan to'ldirish
    edit_pk = request.GET.get('edit')
    prefill_data = {}
    prefill_lang = None
    if edit_pk and template:
        try:
            import uuid as _uuid
            edit_doc = GeneratedDocument.objects.get(
                pk=_uuid.UUID(edit_pk), user=request.user, template=template
            )
            prefill_data = edit_doc.filled_data or {}
            prefill_lang = edit_doc.language
        except Exception:
            pass

    if request.method == 'POST' and template:
        language = request.POST.get('language', 'ru')

        # Собираем значения полей по их именам
        field_values = {}
        for field in template.required_fields:
            name = field['name']
            value = request.POST.get(name, '').strip()
            field_values[name] = value

        # Проверяем что ВСЕ поля заполнены
        if not all(field_values.values()):
            messages.error(request, _('Пожалуйста, заполните все поля документа'))
            return render(request, 'documents/create.html', {
                'template': template, 'templates': templates,
            })

        try:
            # 1. Получаем текст шаблона
            template_content = getattr(template, f'template_content_{language}', '') or ''
            if not template_content:
                template_content = template.template_content_ru  # fallback на RU

            if template_content:
                # ── БЫСТРЫЙ ПУТЬ: готовый шаблон + замена плейсхолдеров ──
                doc_text = _fill_template(template_content, field_values)
                logger.info(f"Документ '{template.doc_type}' создан из шаблона для {request.user.email}")
            else:
                # ── FALLBACK: AI генерация (если шаблон ещё не написан) ──
                from .ai_generator import generate_document_text
                # Для AI передаём метки + значения
                ai_fields = {}
                for field in template.required_fields:
                    label = field.get('label_ru', field['name'])
                    ai_fields[label] = field_values.get(field['name'], '')
                doc_text = generate_document_text(template.doc_type, ai_fields, language)
                logger.info(f"Документ '{template.doc_type}' создан через AI для {request.user.email}")

            title = template.name_ru if language == 'ru' else template.name_uz

            # 2. Создаём запись в БД
            generated = GeneratedDocument.objects.create(
                user=request.user,
                template=template,
                filled_data=field_values,
                language=language,
            )

            # 3. Генерируем файлы
            from django.core.files.base import ContentFile

            # DOCX — предпочитаем профессиональный Word-шаблон (docxtpl), fallback на текст
            docx_tpl_path = DOCX_TEMPLATES_DIR / f'{template.doc_type}_{language}.docx'
            if not docx_tpl_path.exists():
                # Для UZ шаблонов пока используем RU версию
                docx_tpl_path = DOCX_TEMPLATES_DIR / f'{template.doc_type}_ru.docx'

            if docx_tpl_path.exists():
                docx_bytes = DocxGenerator.generate_from_template_file(
                    str(docx_tpl_path), field_values
                )
                logger.info(f"DOCX из Word-шаблона: {docx_tpl_path.name}")
            else:
                docx_bytes = DocxGenerator.generate_from_ai_text(ai_text=doc_text, title=title)
                logger.info(f"DOCX из текста (шаблон не найден)")

            # PDF — из заполненного текста (быстро, поддерживает кириллицу)
            pdf_bytes = PDFGenerator.generate_from_ai_text(ai_text=doc_text, title=title)

            if language == 'ru':
                generated.file_docx_ru.save(f'doc_{str(generated.id)[:8]}.docx', ContentFile(docx_bytes))
                generated.file_pdf_ru.save(f'doc_{str(generated.id)[:8]}.pdf', ContentFile(pdf_bytes))
            else:
                generated.file_docx_uz.save(f'doc_{str(generated.id)[:8]}.docx', ContentFile(docx_bytes))
                generated.file_pdf_uz.save(f'doc_{str(generated.id)[:8]}.pdf', ContentFile(pdf_bytes))

            messages.success(request, _('Документ успешно создан!'))
            return redirect('document-detail', pk=generated.pk)

        except RuntimeError as e:
            logger.error(f"AI недоступен: {e}")
            messages.error(request, _('AI сервис временно недоступен. Попробуйте позже.'))
        except Exception as e:
            logger.error(f"Ошибка генерации документа: {e}", exc_info=True)
            messages.error(request, _('Ошибка при создании документа. Попробуйте ещё раз.'))

    # ── Строим контекст вкладок (если выбран шаблон) ──
    from collections import defaultdict

    tabs = TAB_CONFIG.get(template.doc_type if template else '', []) if template else []
    if template and not tabs:
        tabs = [{'key': 'content', 'ru': 'Поля', 'uz': 'Maydonlar'}]

    tab_fields_list = []
    if template and tabs:
        by_tab = defaultdict(list)
        for f in template.required_fields:
            by_tab[f.get('tab', 'content')].append(f)
        tab_fields_list = [(tab, by_tab.get(tab['key'], [])) for tab in tabs]

    # ── Строим категории для страницы выбора ──
    categories_ctx = []
    if not template:
        cat_map = defaultdict(list)
        for t in templates:
            cat_map[t.category].append(t)
        for cat in CATEGORY_CONFIG:
            tpls = cat_map.get(cat['key'], [])
            if tpls:
                categories_ctx.append({**cat, 'templates': tpls, 'count': len(tpls)})

    has_uz_template = bool(
        template and template.template_content_uz and template.template_content_uz.strip()
    )

    response = render(request, 'documents/create.html', {
        'template': template,
        'templates': templates,
        'tabs': tabs,
        'tab_fields_list': tab_fields_list,
        'categories': categories_ctx,
        'total_count': sum(c['count'] for c in categories_ctx),
        'has_uz_template': has_uz_template,
        'prefill_data': prefill_data,   # dict — json_script filtri ishlatiladi
        'prefill_lang': prefill_lang or '',
        'edit_pk': edit_pk or '',
    })
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate'
    response['Pragma'] = 'no-cache'
    return response


@login_required
def document_create_ai(request):
    """
    Ixtiyoriy hujjat — foydalanuvchi tavsiflab beradi, AI generatsiya qiladi.
    """
    if request.method == 'POST':
        language = request.POST.get('language', 'ru')
        description = request.POST.get('description', '').strip()

        if not description:
            messages.error(request, _('Пожалуйста, опишите документ который нужно создать'))
            return render(request, 'documents/create_ai.html', {'description': description})

        try:
            from .ai_generator import generate_document_text
            doc_text = generate_document_text('ai_custom', {'Описание документа': description}, language)

            template = DocumentTemplate.objects.filter(doc_type='ai_custom').first()
            title = 'Свой документ (ИИ)' if language == 'ru' else "O'z hujjatim (AI)"

            generated = GeneratedDocument.objects.create(
                user=request.user,
                template=template,
                filled_data={'description': description},
                language=language,
            )

            from django.core.files.base import ContentFile
            docx_bytes = DocxGenerator.generate_from_ai_text(ai_text=doc_text, title=title)
            pdf_bytes  = PDFGenerator.generate_from_ai_text(ai_text=doc_text, title=title)

            if language == 'ru':
                generated.file_docx_ru.save(f'doc_{str(generated.id)[:8]}.docx', ContentFile(docx_bytes))
                generated.file_pdf_ru.save(f'doc_{str(generated.id)[:8]}.pdf',  ContentFile(pdf_bytes))
            else:
                generated.file_docx_uz.save(f'doc_{str(generated.id)[:8]}.docx', ContentFile(docx_bytes))
                generated.file_pdf_uz.save(f'doc_{str(generated.id)[:8]}.pdf',  ContentFile(pdf_bytes))

            messages.success(request, _('Документ успешно создан!'))
            return redirect('document-detail', pk=generated.pk)

        except RuntimeError as e:
            logger.error(f"AI недоступен: {e}")
            messages.error(request, _('AI сервис временно недоступен. Попробуйте позже.'))
        except Exception as e:
            logger.error(f"Ошибка AI-генерации: {e}", exc_info=True)
            messages.error(request, _('Ошибка при создании документа. Попробуйте ещё раз.'))

    return render(request, 'documents/create_ai.html', {})


@login_required
def document_delete(request, pk):
    """Hujjatni o'chirish (faqat POST)."""
    document = get_object_or_404(GeneratedDocument, pk=pk, user=request.user)
    if request.method == 'POST':
        # Fayllarni diskdan ham o'chirish
        for field_name in ['file_docx_ru', 'file_pdf_ru', 'file_docx_uz', 'file_pdf_uz']:
            f = getattr(document, field_name)
            if f and f.name:
                try:
                    f.delete(save=False)
                except Exception:
                    pass
        document.delete()
        messages.success(request, _('Hujjat o\'chirildi'))
    return redirect('document-list')


@login_required
def document_detail(request, pk):
    """Детальная страница документа с кнопками скачивания."""
    document = get_object_or_404(GeneratedDocument, pk=pk, user=request.user)
    return render(request, 'documents/detail.html', {'document': document})


@login_required
def document_download(request, pk, fmt='docx', lang='ru'):
    """Скачивание документа."""
    document = get_object_or_404(GeneratedDocument, pk=pk, user=request.user)
    document.download_count += 1
    document.save(update_fields=['download_count'])

    file_field = getattr(document, f'file_{fmt}_{lang}', None)
    if not file_field or not file_field.name:
        return HttpResponse(_('Файл не найден'), status=404)

    content_types = {
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'pdf': 'application/pdf',
    }
    response = FileResponse(file_field, content_type=content_types.get(fmt, 'application/octet-stream'))
    name = f"{document.template.name_ru}_{str(document.id)[:8]}.{fmt}"
    response['Content-Disposition'] = f'attachment; filename="{name}"'
    return response
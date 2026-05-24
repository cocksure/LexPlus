"""
Создаёт профессиональные Word-шаблоны (.docx) для всех типов документов.
Шаблоны используют Jinja2-синтаксис {{ field_name }} (docxtpl).
Сохраняются в: apps/documents/template_files/

Запуск: python manage.py create_docx_templates
"""
import io
import os
from pathlib import Path
from django.core.management.base import BaseCommand

# Папка для хранения шаблонов
TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / 'template_files'


def make_doc(content_builder):
    """Создаёт Word-документ через python-docx с правильным форматированием."""
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()

    # Поля страницы (по ГОСТ для юридических документов)
    for section in doc.sections:
        section.page_width  = Cm(21)
        section.page_height = Cm(29.7)
        section.top_margin    = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin   = Cm(3.0)
        section.right_margin  = Cm(1.5)

    # Базовый стиль: Times New Roman 12
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)

    content_builder(doc)
    return doc


def set_font(run, bold=False, size=12, color=None):
    from docx.shared import Pt, RGBColor
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_title(doc, text):
    """Заголовок документа — по центру, жирный 14pt."""
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text.upper())
    set_font(run, bold=True, size=14)
    return p


def add_section_title(doc, text):
    """Заголовок раздела §1, §2 ... — жирный 12pt."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_font(run, bold=True, size=12)
    return p


def add_body(doc, text, indent=True):
    """Обычный абзац с отступом первой строки."""
    from docx.shared import Cm, Pt
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_font(run, size=12)
    return p


def add_blank(doc):
    doc.add_paragraph()


# ──────────────────────────────────────────────────────────────────────────────
# BUILDERS — по одному для каждого типа документа
# ──────────────────────────────────────────────────────────────────────────────

def build_labor_contract(doc):
    add_title(doc, 'Трудовой договор')
    add_blank(doc)

    add_body(doc, 'г. Ташкент                                                 {{ data_nachala }}', indent=False)
    add_blank(doc)
    add_body(doc, '{{ rabotodatel }}, именуемый в дальнейшем «Работодатель», с одной стороны, и гражданин(ка) {{ rabotnik }}, именуемый(ая) в дальнейшем «Работник», с другой стороны, заключили настоящий трудовой договор о нижеследующем:')

    add_section_title(doc, '§1. ПРЕДМЕТ ДОГОВОРА')
    add_body(doc, '1.1. Работодатель принимает Работника на должность «{{ dolzhnost }}» и обязуется обеспечить условия труда, предусмотренные трудовым законодательством Республики Узбекистан.')
    add_body(doc, '1.2. Место работы: {{ adres_raboti }}.')
    add_body(doc, '1.3. Дата начала работы: {{ data_nachala }}.')
    add_body(doc, '1.4. Вид договора: трудовой договор на неопределённый срок.')

    add_section_title(doc, '§2. ТРУДОВЫЕ ОБЯЗАННОСТИ')
    add_body(doc, '2.1. Работник обязан выполнять следующие трудовые функции:')
    add_body(doc, '{{ obyazannosti }}')
    add_body(doc, '2.2. Работник обязан соблюдать трудовую дисциплину, правила внутреннего распорядка, требования охраны труда.')

    add_section_title(doc, '§3. ОПЛАТА ТРУДА')
    add_body(doc, '3.1. Работнику устанавливается ежемесячный должностной оклад в размере {{ zarplata }} ({{ zarplata }}) узбекских сумов.')
    add_body(doc, '3.2. Заработная плата выплачивается не реже двух раз в месяц: 15-го и последнего числа каждого месяца.')
    add_body(doc, '3.3. Из заработной платы удерживается подоходный налог и обязательные взносы согласно законодательству Республики Узбекистан.')

    add_section_title(doc, '§4. РАБОЧЕЕ ВРЕМЯ И ОТДЫХ')
    add_body(doc, '4.1. Пятидневная рабочая неделя, 40 часов. Выходные — суббота и воскресенье.')
    add_body(doc, '4.2. Ежегодный оплачиваемый трудовой отпуск — не менее 15 (пятнадцати) рабочих дней (ст. 134 ТК РУз).')

    add_section_title(doc, '§5. ИСПЫТАТЕЛЬНЫЙ СРОК')
    add_body(doc, '5.1. При приёме устанавливается испытательный срок — {{ isp_srok }} ({{ isp_srok }}) месяца(ев).')
    add_body(doc, '5.2. В период испытания на Работника распространяются все нормы ТК РУз, включая право на заработную плату.')
    add_body(doc, '5.3. При неудовлетворительном результате Работодатель вправе расторгнуть договор, предупредив Работника письменно за 3 дня.')

    add_section_title(doc, '§6. ПРАВА И ОБЯЗАННОСТИ РАБОТОДАТЕЛЯ')
    add_body(doc, '6.1. Работодатель обязан: соблюдать трудовое законодательство; обеспечивать безопасные условия труда; своевременно выплачивать заработную плату; вести трудовую книжку Работника.')
    add_body(doc, '6.2. Работодатель вправе требовать надлежащего исполнения обязанностей и соблюдения дисциплины.')

    add_section_title(doc, '§7. ОТВЕТСТВЕННОСТЬ СТОРОН')
    add_body(doc, '7.1. Стороны несут ответственность в соответствии с Трудовым кодексом Республики Узбекистан.')
    add_body(doc, '7.2. Материальная ответственность Работника — согласно гл. 14 ТК РУз.')

    add_section_title(doc, '§8. РАСТОРЖЕНИЕ ДОГОВОРА')
    add_body(doc, '8.1. По соглашению сторон; по инициативе Работника с предупреждением за 2 недели; по инициативе Работодателя — по основаниям ст. 100 ТК РУз.')

    add_section_title(doc, '§9. ПРОЧИЕ УСЛОВИЯ')
    add_body(doc, '9.1. Договор составлен в двух экземплярах равной юридической силы.')
    add_body(doc, '9.2. Во всём, что не предусмотрено настоящим договором, стороны руководствуются Трудовым кодексом РУз.')

    add_section_title(doc, '§10. ПОДПИСИ СТОРОН')
    add_blank(doc)

    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    # Реквизиты
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    run1 = p.add_run('РАБОТОДАТЕЛЬ:                                    РАБОТНИК:')
    set_font(run1, bold=True)
    p2 = doc.add_paragraph()
    run2 = p2.add_run('{{ rabotodatel }}                                 {{ rabotnik }}')
    set_font(run2)
    add_blank(doc)
    add_body(doc, 'Подпись: ___________________________             Подпись: ___________________________', indent=False)
    add_body(doc, 'М.П.                                             Дата: {{ data_nachala }}', indent=False)


def build_pretension(doc):
    add_title(doc, 'Досудебная претензия')
    add_blank(doc)

    add_body(doc, 'Кому: {{ otvetchik_fio }}', indent=False)
    add_body(doc, 'Адрес: {{ adres }}', indent=False)
    add_blank(doc)
    add_body(doc, 'От: {{ istec_fio }}', indent=False)
    add_body(doc, 'Адрес: {{ istec_adres }}', indent=False)
    add_body(doc, 'Дата: {{ data }}', indent=False)
    add_blank(doc)

    add_section_title(doc, 'ПРЕТЕНЗИЯ')
    add_body(doc, 'Я, {{ istec_fio }}, настоящим заявляю Вам следующее.')
    add_blank(doc)
    add_body(doc, 'Суть требований:')
    add_body(doc, '{{ sut_pretenzii }}')
    add_blank(doc)
    add_body(doc, 'На основании вышеизложенного, руководствуясь статьями 14, 14-1 Гражданского кодекса Республики Узбекистан, Законом РУз «О защите прав потребителей», ТРЕБУЮ:')
    add_blank(doc)
    add_body(doc, '1. Возместить причинённый ущерб / исполнить обязательства в размере {{ summa }} ({{ summa }}) узбекских сумов.')
    add_body(doc, '2. Дать письменный ответ в течение {{ srok_otveta }} ({{ srok_otveta }}) календарных дней с момента получения настоящей претензии.')
    add_blank(doc)
    add_body(doc, 'ПРЕДУПРЕЖДЕНИЕ: В случае отказа или игнорирования претензии в указанный срок буду вынужден(а) обратиться в суд Республики Узбекистан с требованием о взыскании основного долга, неустойки, компенсации морального вреда и судебных расходов — все расходы будут отнесены на Ваш счёт.')
    add_blank(doc)
    add_body(doc, 'С уважением,', indent=False)
    add_blank(doc)
    add_body(doc, '{{ istec_fio }}', indent=False)
    add_body(doc, 'Подпись: ___________________________', indent=False)
    add_body(doc, 'Дата: {{ data }}', indent=False)


def build_rent_contract(doc):
    add_title(doc, 'Договор аренды жилого помещения')
    add_blank(doc)

    add_body(doc, 'г. Ташкент                                                 {{ data_nachala }}', indent=False)
    add_blank(doc)
    add_body(doc, '{{ arendodatel }}, именуемый(ая) «Арендодатель», и {{ arendator }}, именуемый(ая) «Арендатор», заключили настоящий договор:')

    add_section_title(doc, '§1. ПРЕДМЕТ ДОГОВОРА')
    add_body(doc, '1.1. Арендодатель передаёт, а Арендатор принимает во временное пользование жилое помещение по адресу: {{ adres_obekta }}, площадью {{ ploshad }} кв.м.')
    add_body(doc, '1.2. Арендодатель гарантирует: помещение принадлежит ему на праве собственности, не заложено и не обременено правами третьих лиц.')

    add_section_title(doc, '§2. СРОК АРЕНДЫ')
    add_body(doc, '2.1. Срок аренды: {{ srok }} ({{ srok }}) месяцев, начиная с {{ data_nachala }}.')
    add_body(doc, '2.2. При отсутствии возражений за 30 дней — договор автоматически продлевается.')

    add_section_title(doc, '§3. АРЕНДНАЯ ПЛАТА')
    add_body(doc, '3.1. Арендная плата: {{ arend_plata }} ({{ arend_plata }}) сум/месяц. Оплата — не позднее 5-го числа каждого месяца.')
    add_body(doc, '3.2. Обеспечительный депозит: {{ depozit }} ({{ depozit }}) сум — вносится при подписании. Возврат — в течение 5 дней после освобождения при отсутствии ущерба.')

    add_section_title(doc, '§4. ПРАВА И ОБЯЗАННОСТИ СТОРОН')
    add_body(doc, '4.1. Арендодатель: производит капитальный ремонт; уведомляет о посещениях за 24 часа.')
    add_body(doc, '4.2. Арендатор: использует только для проживания; текущий ремонт — за свой счёт; запрещена перепланировка без письменного согласия; при выезде возвращает в исходном состоянии.')

    add_section_title(doc, '§5. КОММУНАЛЬНЫЕ УСЛУГИ')
    add_body(doc, '5.1. Электроэнергия, газ, вода, интернет — оплачивает Арендатор по счётчикам и тарифам.')

    add_section_title(doc, '§6. ОТВЕТСТВЕННОСТЬ')
    add_body(doc, '6.1. Просрочка оплаты — неустойка 0,1% от суммы за каждый день.')
    add_body(doc, '6.2. Ущерб имуществу сверх нормального износа — полная материальная ответственность Арендатора.')

    add_section_title(doc, '§7. ДОПОЛНИТЕЛЬНЫЕ УСЛОВИЯ')
    add_body(doc, '{{ usloviya }}')

    add_section_title(doc, '§8. ПОДПИСИ СТОРОН')
    add_blank(doc)
    add_body(doc, 'АРЕНДОДАТЕЛЬ: {{ arendodatel }}                      АРЕНДАТОР: {{ arendator }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись: ___________________________             Подпись: ___________________________', indent=False)
    add_body(doc, 'Дата: {{ data_nachala }}', indent=False)


def build_loan_agreement(doc):
    add_title(doc, 'Договор займа')
    add_blank(doc)
    add_body(doc, 'г. {{ mesto }}                                              {{ data_vyachi }}', indent=False)
    add_blank(doc)
    add_body(doc, '{{ zaymovdavets }}, «Займодавец», и {{ zaemshik }}, «Заёмщик», заключили настоящий договор:')

    add_section_title(doc, '§1. ПРЕДМЕТ ДОГОВОРА')
    add_body(doc, '1.1. Займодавец передаёт Заёмщику {{ summa }} ({{ summa }}) сум, Заёмщик обязуется вернуть в срок и на условиях настоящего договора.')
    add_body(doc, '1.2. Процентная ставка: {{ procent }}% годовых. Начисление — ежемесячно.')

    add_section_title(doc, '§2. ПЕРЕДАЧА СРЕДСТВ')
    add_body(doc, '2.1. Сумма передаётся наличными в момент подписания договора, что подтверждается распиской Заёмщика.')

    add_section_title(doc, '§3. ВОЗВРАТ ЗАЙМА')
    add_body(doc, '3.1. Заёмщик возвращает всю сумму займа вместе с процентами не позднее {{ srok_vozvrata }}.')
    add_body(doc, '3.2. Досрочный возврат — с письменного согласия Займодавца; проценты начисляются за фактический срок.')

    add_section_title(doc, '§4. ОТВЕТСТВЕННОСТЬ ЗА ПРОСРОЧКУ')
    add_body(doc, '4.1. Неустойка за просрочку — 0,1% от суммы долга за каждый день.')

    add_section_title(doc, '§5. ФОРС-МАЖОР')
    add_body(doc, '5.1. Стороны освобождаются от ответственности при непреодолимой силе при условии немедленного уведомления.')

    add_section_title(doc, '§6. РАЗРЕШЕНИЕ СПОРОВ')
    add_body(doc, '6.1. Переговоры, при недостижении — суд по законодательству Республики Узбекистан.')

    add_section_title(doc, '§7. ПОДПИСИ СТОРОН')
    add_blank(doc)
    add_body(doc, 'ЗАЙМОДАВЕЦ: {{ zaymovdavets }}                       ЗАЁМЩИК: {{ zaemshik }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись: ___________________________             Подпись: ___________________________', indent=False)
    add_body(doc, 'Дата: {{ data_vyachi }}', indent=False)


def build_power_of_attorney(doc):
    add_title(doc, 'Доверенность')
    add_blank(doc)
    add_body(doc, 'г. Ташкент                                                 {{ data }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Я, {{ doveritel }}, паспорт: {{ doveritel_pasport }}, адрес: {{ doveritel_adres }},')
    add_body(doc, 'настоящей доверенностью уполномочиваю')
    add_body(doc, '{{ poverennyy }}, паспорт: {{ pasport_dannie }}, адрес: {{ poverennyy_adres }},')
    add_body(doc, 'совершать от моего имени следующие действия:')
    add_blank(doc)
    add_body(doc, '{{ polnomochiya }}')
    add_blank(doc)
    add_body(doc, 'Доверенность выдана сроком на {{ srok }} ({{ srok }}) лет.')
    add_body(doc, 'Право передоверия НЕ предоставляется.')
    add_blank(doc)
    add_body(doc, 'Подпись доверителя: ___________________________', indent=False)
    add_body(doc, '{{ doveritel }}', indent=False)
    add_body(doc, 'Дата: {{ data }}', indent=False)
    add_blank(doc)

    from docx.shared import Pt
    p = doc.add_paragraph()
    run = p.add_run('─' * 60)
    run.font.color.rgb = __import__('docx').shared.RGBColor(0xCC, 0xCC, 0xCC)

    add_section_title(doc, 'УДОСТОВЕРИТЕЛЬНАЯ НАДПИСЬ НОТАРИУСА')
    add_body(doc, 'г. Ташкент  «___» ______________ 20___ года', indent=False)
    add_blank(doc)
    add_body(doc, 'Я, __________________________________, нотариус г. Ташкента, удостоверяю подлинность подписи гражданина(ки) {{ doveritel }}. Личность установлена, дееспособность проверена.')
    add_blank(doc)
    add_body(doc, 'Зарегистрировано в реестре за № ___________', indent=False)
    add_body(doc, 'Взыскано госпошлины ________________ сум.', indent=False)
    add_blank(doc)
    add_body(doc, 'Нотариус: ______________________________        М.П.', indent=False)


def build_sale_contract(doc):
    add_title(doc, 'Договор купли-продажи')
    add_blank(doc)
    add_body(doc, 'г. {{ mesto }}                                              {{ data_peredachi }}', indent=False)
    add_blank(doc)
    add_body(doc, '{{ prodavets }}, «Продавец», и {{ pokupatel }}, «Покупатель», заключили настоящий договор:')

    add_section_title(doc, '§1. ПРЕДМЕТ ДОГОВОРА')
    add_body(doc, '1.1. Продавец передаёт в собственность Покупателя:')
    add_body(doc, '{{ predmet }}')
    add_body(doc, '1.2. Продавец гарантирует: имущество принадлежит ему, не заложено, не обременено правами третьих лиц.')

    add_section_title(doc, '§2. ЦЕНА И РАСЧЁТЫ')
    add_body(doc, '2.1. Цена: {{ cena }} ({{ cena }}) узбекских сумов.')
    add_body(doc, '2.2. Порядок оплаты: {{ poryadok_oplaty }}.')

    add_section_title(doc, '§3. ПЕРЕДАЧА ИМУЩЕСТВА')
    add_body(doc, '3.1. Передача осуществляется {{ data_peredachi }} по Акту приёма-передачи.')
    add_body(doc, '3.2. Риск случайной гибели переходит к Покупателю с момента фактической передачи.')

    add_section_title(doc, '§4. ОТВЕТСТВЕННОСТЬ')
    add_body(doc, '4.1. При уклонении любой стороны от исполнения — возмещение убытков в полном объёме.')

    add_section_title(doc, '§5. ПРОЧИЕ УСЛОВИЯ')
    add_body(doc, '5.1. Договор составлен в двух экземплярах. Применимое право — законодательство Республики Узбекистан.')

    add_section_title(doc, '§6. ПОДПИСИ СТОРОН')
    add_blank(doc)
    add_body(doc, 'ПРОДАВЕЦ: {{ prodavets }}                            ПОКУПАТЕЛЬ: {{ pokupatel }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись: ___________________________             Подпись: ___________________________', indent=False)
    add_body(doc, 'Дата: {{ data_peredachi }}', indent=False)


def build_service_contract(doc):
    add_title(doc, 'Договор возмездного оказания услуг')
    add_blank(doc)
    add_body(doc, 'г. Ташкент                                                 {{ data_nachala }}', indent=False)
    add_blank(doc)
    add_body(doc, '{{ zakazchik }}, «Заказчик», и {{ ispolnitel }}, «Исполнитель», заключили настоящий договор:')

    add_section_title(doc, '§1. ПРЕДМЕТ ДОГОВОРА')
    add_body(doc, '1.1. Исполнитель оказывает следующие услуги:')
    add_body(doc, '{{ predmet_uslug }}')

    add_section_title(doc, '§2. СРОКИ')
    add_body(doc, '2.1. Начало: {{ data_nachala }}.  Окончание: {{ data_okonchaniya }}.')

    add_section_title(doc, '§3. СТОИМОСТЬ И ОПЛАТА')
    add_body(doc, '3.1. Стоимость: {{ stoimost }} ({{ stoimost }}) сум.')
    add_body(doc, '3.2. Порядок оплаты: {{ poryadok_oplaty }}.')
    add_body(doc, '3.3. Оплата — в течение 5 рабочих дней после подписания Акта.')

    add_section_title(doc, '§4. ОБЯЗАННОСТИ СТОРОН')
    add_body(doc, '4.1. Исполнитель: оказывает качественно, в срок; по окончании — передаёт по Акту.')
    add_body(doc, '4.2. Заказчик: принимает услуги по Акту в течение 3 дней; оплачивает в срок.')

    add_section_title(doc, '§5. ОТВЕТСТВЕННОСТЬ')
    add_body(doc, '5.1. Просрочка оплаты: неустойка 0,1%/день. Просрочка услуг: неустойка 0,1%/день от стоимости.')

    add_section_title(doc, '§6. ПОДПИСИ СТОРОН')
    add_blank(doc)
    add_body(doc, 'ЗАКАЗЧИК: {{ zakazchik }}                            ИСПОЛНИТЕЛЬ: {{ ispolnitel }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись: ___________________________             Подпись: ___________________________', indent=False)
    add_body(doc, 'Дата: {{ data_nachala }}', indent=False)


def build_nda(doc):
    add_title(doc, 'Соглашение о конфиденциальности (NDA)')
    add_blank(doc)
    add_body(doc, 'г. Ташкент                                                 {{ data }}', indent=False)
    add_blank(doc)
    add_body(doc, '{{ storona1 }}, «Раскрывающая сторона», и {{ storona2 }}, «Получающая сторона», заключили настоящее соглашение:')

    add_section_title(doc, '§1. КОНФИДЕНЦИАЛЬНАЯ ИНФОРМАЦИЯ')
    add_body(doc, '1.1. К конфиденциальной информации относится:')
    add_body(doc, '{{ predmet_nda }}')
    add_body(doc, '1.2. Не является конфиденциальной: общедоступная информация; известная до раскрытия; раскрытая по требованию закона.')

    add_section_title(doc, '§2. ОБЯЗАТЕЛЬСТВА')
    add_body(doc, '2.1. Получающая сторона: не раскрывает третьим лицам без письменного согласия; использует только в целях взаимодействия; принимает меры защиты; уведомляет о несанкционированном доступе.')

    add_section_title(doc, '§3. СРОК ДЕЙСТВИЯ')
    add_body(doc, '3.1. Срок: {{ srok }} ({{ srok }}) лет с момента подписания. Обязательства — ещё 2 года после истечения.')

    add_section_title(doc, '§4. ОТВЕТСТВЕННОСТЬ')
    add_body(doc, '4.1. Нарушение — штраф {{ sankcii }} ({{ sankcii }}) сум + возмещение убытков в полном объёме.')

    add_section_title(doc, '§5. ПОДПИСИ СТОРОН')
    add_blank(doc)
    add_body(doc, 'РАСКРЫВАЮЩАЯ: {{ storona1 }}                        ПОЛУЧАЮЩАЯ: {{ storona2 }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись: ___________________________             Подпись: ___________________________', indent=False)
    add_body(doc, 'Дата: {{ data }}', indent=False)


def build_work_completion_act(doc):
    add_title(doc, 'Акт выполненных работ (оказанных услуг)')
    add_blank(doc)
    add_body(doc, 'г. Ташкент                                                 {{ data_akta }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Основание: {{ osnovaniye }}')
    add_body(doc, 'Заказчик: {{ zakazchik }}')
    add_body(doc, 'Исполнитель: {{ ispolnitel }}')
    add_blank(doc)
    add_body(doc, 'Мы, нижеподписавшиеся, составили настоящий акт о том, что Исполнитель выполнил, а Заказчик принял следующие работы (услуги):')
    add_blank(doc)
    add_body(doc, '{{ perechen_rabot }}')
    add_blank(doc)

    from docx.shared import Pt
    p = doc.add_paragraph()
    run = p.add_run('─' * 60)

    add_blank(doc)
    add_body(doc, 'Общая стоимость: {{ stoimost }} ({{ stoimost }}) узбекских сумов.')
    add_blank(doc)
    add_body(doc, 'Работы выполнены в полном объёме, в срок, надлежащего качества. Претензий к объёму, качеству и срокам НЕТ. Взаимных финансовых претензий нет.')
    add_blank(doc)
    add_body(doc, 'ЗАКАЗЧИК: {{ zakazchik }}                            ИСПОЛНИТЕЛЬ: {{ ispolnitel }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись: _______________ М.П.                    Подпись: _______________ М.П.', indent=False)
    add_body(doc, 'Дата: {{ data_akta }}', indent=False)


def build_money_receipt(doc):
    add_title(doc, 'Расписка')
    add_blank(doc)
    add_body(doc, 'г. Ташкент                                                 {{ data }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Я, {{ poluchatel }}, паспорт: {{ poluchatel_pasport }},')
    add_body(doc, 'настоящей распиской подтверждаю, что получил(а) от {{ peredavshiy }}')
    add_body(doc, 'денежную сумму в размере: {{ summa }} ({{ summa }}) узбекских сумов.')
    add_blank(doc)
    add_body(doc, 'Назначение: {{ naznachenie }}.')
    add_blank(doc)
    add_body(doc, 'Обязуюсь возвратить не позднее: {{ srok_vozvrata }}.')
    add_blank(doc)
    add_body(doc, 'Денежные средства получены в полном объёме. Претензий не имею.')
    add_blank(doc)
    add_body(doc, 'Подпись: ___________________________', indent=False)
    add_body(doc, '{{ poluchatel }}', indent=False)
    add_body(doc, 'Дата: {{ data }}', indent=False)


def build_supply_contract(doc):
    add_title(doc, 'Договор поставки товаров')
    add_blank(doc)
    add_body(doc, 'г. Ташкент                                                 {{ data_postavki }}', indent=False)
    add_blank(doc)
    add_body(doc, '{{ postavshik }}, «Поставщик», и {{ pokupatel }}, «Покупатель», заключили настоящий договор:')

    add_section_title(doc, '§1. ПРЕДМЕТ ДОГОВОРА')
    add_body(doc, '1.1. Поставщик передаёт товары:')
    add_body(doc, '{{ tovar }}')

    add_section_title(doc, '§2. ЦЕНА')
    add_body(doc, '2.1. Общая сумма: {{ obshaya_summa }} ({{ obshaya_summa }}) сум (с учётом НДС).')

    add_section_title(doc, '§3. ПОСТАВКА')
    add_body(doc, '3.1. Срок поставки: {{ data_postavki }}. Адрес: {{ adres_postavki }}.')

    add_section_title(doc, '§4. ОПЛАТА')
    add_body(doc, '4.1. Условия: {{ usloviya_oplaty }}. Форма — безналичный перевод.')

    add_section_title(doc, '§5. ПРИЁМКА ТОВАРА')
    add_body(doc, '5.1. Приёмка: по количеству — по ТТН; по качеству — при обнаружении недостатков.')
    add_body(doc, '5.2. Претензии по качеству — в течение 14 дней с получения.')

    add_section_title(doc, '§6. ОТВЕТСТВЕННОСТЬ')
    add_body(doc, '6.1. Просрочка поставки / оплаты — неустойка 0,1% в день.')

    add_section_title(doc, '§7. РЕКВИЗИТЫ И ПОДПИСИ')
    add_blank(doc)
    add_body(doc, 'ПОСТАВЩИК: {{ postavshik }}                          ПОКУПАТЕЛЬ: {{ pokupatel }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Р/с: ____________________________                Р/с: ____________________________', indent=False)
    add_body(doc, 'Банк: ___________________________                Банк: ___________________________', indent=False)
    add_body(doc, 'ИНН: ____________________________                ИНН: ____________________________', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись: _______________ М.П.                    Подпись: _______________ М.П.', indent=False)
    add_body(doc, 'Дата: {{ data_postavki }}', indent=False)


def build_lawsuit(doc):
    add_title(doc, '')  # пустой, т.к. шапка особая
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    # Удаляем пустой параграф который add_title добавил
    doc.paragraphs[-1]._element.getparent().remove(doc.paragraphs[-1]._element)

    add_body(doc, 'В {{ sud }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Истец: {{ istec }}', indent=False)
    add_body(doc, 'Адрес: {{ istec_adres }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Ответчик: {{ otvetchik }}', indent=False)
    add_body(doc, 'Адрес: {{ otvetchik_adres }}', indent=False)
    add_blank(doc)
    add_body(doc, 'Цена иска: {{ cena_iska }} сум', indent=False)
    add_blank(doc)

    add_title(doc, 'Исковое заявление')
    add_body(doc, 'о {{ predmet_iska }}')
    add_blank(doc)

    add_section_title(doc, 'Обстоятельства дела:')
    add_body(doc, '{{ obstoyatelstva }}')
    add_blank(doc)

    add_section_title(doc, 'Правовое обоснование:')
    add_body(doc, 'Действиями (бездействием) Ответчика нарушены права Истца. На основании Гражданского кодекса и ГПК Республики Узбекистан Истец имеет право на судебную защиту.')
    add_blank(doc)

    add_section_title(doc, 'ПРОШУ СУД:')
    add_body(doc, '{{ trebovaniya }}')
    add_body(doc, '— Взыскать с Ответчика государственную пошлину и судебные расходы.')
    add_blank(doc)

    add_section_title(doc, 'Приложения:')
    add_body(doc, '1. Копия настоящего заявления для Ответчика.')
    add_body(doc, '2. Квитанция об уплате государственной пошлины.')
    add_body(doc, '3. Документы, подтверждающие изложенные обстоятельства.')
    add_blank(doc)
    add_body(doc, '«___» ______________ 20___ года', indent=False)
    add_blank(doc)
    add_body(doc, 'Подпись истца: ___________________________', indent=False)
    add_body(doc, '{{ istec }}', indent=False)


# ──────────────────────────────────────────────────────────────────────────────

BUILDERS = {
    'labor_contract':    ('Трудовой_договор',            build_labor_contract),
    'pretension':        ('Досудебная_претензия',         build_pretension),
    'rent_contract':     ('Договор_аренды',               build_rent_contract),
    'loan_agreement':    ('Договор_займа',                build_loan_agreement),
    'power_of_attorney': ('Доверенность',                 build_power_of_attorney),
    'lawsuit':           ('Исковое_заявление',            build_lawsuit),
    'sale_contract':     ('Договор_купли-продажи',        build_sale_contract),
    'service_contract':  ('Договор_оказания_услуг',       build_service_contract),
    'nda':               ('Соглашение_о_конфиденциальности', build_nda),
    'work_completion_act':('Акт_выполненных_работ',       build_work_completion_act),
    'money_receipt':     ('Расписка',                     build_money_receipt),
    'supply_contract':   ('Договор_поставки',             build_supply_contract),
}


class Command(BaseCommand):
    help = 'Создаёт .docx Word-шаблоны для всех типов документов'

    def handle(self, *args, **options):
        TEMPLATES_DIR.mkdir(exist_ok=True)
        self.stdout.write(f'📁 Папка: {TEMPLATES_DIR}')

        ok = fail = 0
        for doc_type, (name_ru, builder) in BUILDERS.items():
            path = TEMPLATES_DIR / f'{doc_type}_ru.docx'
            try:
                doc = make_doc(builder)
                doc.save(str(path))
                size = path.stat().st_size
                self.stdout.write(f'  ✓ {name_ru}.docx ({size:,} байт)')
                ok += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  ✗ {doc_type}: {e}'))
                fail += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nГотово! Создано: {ok}, ошибок: {fail}'
        ))
        self.stdout.write(f'\nТеперь обновите DocumentTemplate.template_file_ru через:')
        self.stdout.write('python manage.py link_docx_templates')
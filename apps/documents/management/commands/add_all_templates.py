"""
Management command: barcha hujjat shablonlarini qo'shish va kategoriyalash.
python manage.py add_all_templates
"""
from django.core.management.base import BaseCommand
from apps.documents.models import DocumentTemplate

# ── Umumiy field to'plamlari ──────────────────────────────────────────

def LABOR_SUIT():
    return [
        {"name": "sud",          "label_ru": "Наименование суда",               "label_uz": "Sud nomi",                       "type": "court",    "tab": "doc"},
        {"name": "doc_sana",     "label_ru": "Дата составления",                "label_uz": "Tuzilgan sana",                  "type": "date",     "tab": "doc"},
        {"name": "istec_fio",    "label_ru": "ФИО работника (истца)",           "label_uz": "Xodim FIO (da'vogar)",           "tab": "party1"},
        {"name": "istec_adres",  "label_ru": "Адрес работника",                 "label_uz": "Xodim manzili",                  "tab": "party1"},
        {"name": "istec_tel",    "label_ru": "Телефон работника",               "label_uz": "Xodim telefoni",                 "tab": "party1"},
        {"name": "ish_nomi",     "label_ru": "Должность",                       "label_uz": "Lavozim",                        "tab": "party1"},
        {"name": "javobgar_fio", "label_ru": "Наименование работодателя",       "label_uz": "Ish beruvchi nomi",              "tab": "party2"},
        {"name": "javobgar_adres","label_ru": "Адрес работодателя",             "label_uz": "Ish beruvchi manzili",           "tab": "party2"},
        {"name": "ish_muddati",  "label_ru": "Период работы (с — по)",          "label_uz": "Ish davri",                      "tab": "party2"},
        {"name": "summa",        "label_ru": "Сумма иска (сум)",                "label_uz": "Da'vo summasi (so'm)",           "type": "money",    "tab": "content"},
        {"name": "voqea",        "label_ru": "Фактические обстоятельства дела", "label_uz": "Ish faktik holatlari",           "type": "textarea", "tab": "content"},
    ]

def GENERAL_SUIT():
    return [
        {"name": "sud",          "label_ru": "Наименование суда",         "label_uz": "Sud nomi",               "type": "court",    "tab": "doc"},
        {"name": "doc_sana",     "label_ru": "Дата составления",          "label_uz": "Tuzilgan sana",          "type": "date",     "tab": "doc"},
        {"name": "istec_fio",    "label_ru": "ФИО истца",                 "label_uz": "Da'vogar FIO",           "tab": "party1"},
        {"name": "istec_adres",  "label_ru": "Адрес истца",               "label_uz": "Da'vogar manzili",       "tab": "party1"},
        {"name": "istec_tel",    "label_ru": "Телефон истца",             "label_uz": "Da'vogar telefoni",      "tab": "party1"},
        {"name": "javobgar_fio", "label_ru": "ФИО / название ответчика", "label_uz": "Javobgar FIO / nomi",    "tab": "party2"},
        {"name": "javobgar_adres","label_ru": "Адрес ответчика",          "label_uz": "Javobgar manzili",       "tab": "party2"},
        {"name": "summa",        "label_ru": "Сумма иска (сум)",          "label_uz": "Da'vo summasi (so'm)",   "type": "money",    "tab": "content"},
        {"name": "voqea",        "label_ru": "Обстоятельства дела",       "label_uz": "Ish holatlari",          "type": "textarea", "tab": "content"},
    ]

def APPEAL():
    return [
        {"name": "sud",              "label_ru": "Наименование суда (апелляционного)", "label_uz": "Apellyatsiya / kassatsiya sudi",   "type": "court",    "tab": "doc"},
        {"name": "doc_sana",         "label_ru": "Дата составления",                   "label_uz": "Tuzilgan sana",                   "type": "date",     "tab": "doc"},
        {"name": "ish_nomeri",       "label_ru": "Номер дела",                         "label_uz": "Ish raqami",                      "tab": "doc"},
        {"name": "qaror_sana",       "label_ru": "Дата обжалуемого решения",           "label_uz": "Shikoyat qilinayotgan qaror sanasi", "type": "date", "tab": "doc"},
        {"name": "shikoyatchi_fio",  "label_ru": "ФИО подателя жалобы",               "label_uz": "Shikoyatchi FIO",                 "tab": "party1"},
        {"name": "shikoyatchi_adres","label_ru": "Адрес подателя жалобы",             "label_uz": "Shikoyatchi manzili",             "tab": "party1"},
        {"name": "shikoyatchi_tel",  "label_ru": "Телефон",                            "label_uz": "Telefon",                         "tab": "party1"},
        {"name": "sabab",            "label_ru": "Основания жалобы",                  "label_uz": "Shikoyat asosi",                  "type": "textarea", "tab": "content"},
        {"name": "talab",            "label_ru": "Требования",                         "label_uz": "Talablar",                        "type": "textarea", "tab": "content"},
    ]

def COURT_APP():
    return [
        {"name": "sud",        "label_ru": "Наименование суда",      "label_uz": "Sud nomi",                 "type": "court",    "tab": "doc"},
        {"name": "doc_sana",   "label_ru": "Дата составления",       "label_uz": "Tuzilgan sana",            "type": "date",     "tab": "doc"},
        {"name": "ish_nomeri", "label_ru": "Номер дела",             "label_uz": "Ish raqami",               "tab": "doc"},
        {"name": "ariza_fio",  "label_ru": "ФИО заявителя",          "label_uz": "Ariza beruvchi FIO",       "tab": "party1"},
        {"name": "ariza_adres","label_ru": "Адрес заявителя",        "label_uz": "Ariza beruvchi manzili",   "tab": "party1"},
        {"name": "ariza_tel",  "label_ru": "Телефон заявителя",      "label_uz": "Ariza beruvchi telefoni",  "tab": "party1"},
        {"name": "talab",      "label_ru": "Суть заявления",         "label_uz": "Ariza mohiyati",           "type": "textarea", "tab": "content"},
    ]

def REAL_ESTATE():
    return [
        {"name": "doc_sana",        "label_ru": "Дата договора",                           "label_uz": "Shartnoma sanasi",              "type": "date",     "tab": "doc"},
        {"name": "shahar",          "label_ru": "Город заключения",                        "label_uz": "Tuzilgan shahar",               "tab": "doc"},
        {"name": "tomon1_fio",      "label_ru": "ФИО стороны 1",                           "label_uz": "1-tomon FIO",                   "tab": "party1"},
        {"name": "tomon1_adres",    "label_ru": "Адрес стороны 1",                         "label_uz": "1-tomon manzili",               "tab": "party1"},
        {"name": "tomon1_pasport",  "label_ru": "Паспорт стороны 1",                       "label_uz": "1-tomon pasporti",              "tab": "party1"},
        {"name": "tomon2_fio",      "label_ru": "ФИО стороны 2",                           "label_uz": "2-tomon FIO",                   "tab": "party2"},
        {"name": "tomon2_adres",    "label_ru": "Адрес стороны 2",                         "label_uz": "2-tomon manzili",               "tab": "party2"},
        {"name": "tomon2_pasport",  "label_ru": "Паспорт стороны 2",                       "label_uz": "2-tomon pasporti",              "tab": "party2"},
        {"name": "mulk_manzil",     "label_ru": "Адрес объекта недвижимости",              "label_uz": "Mulk manzili",                  "tab": "content"},
        {"name": "mulk_tavsifi",    "label_ru": "Описание объекта",                        "label_uz": "Mulk tavsifi",                  "type": "textarea", "tab": "content"},
        {"name": "summa",           "label_ru": "Стоимость (сум)",                         "label_uz": "Narxi (so'm)",                  "type": "money",    "tab": "content"},
    ]

def GENERAL_CONTRACT():
    return [
        {"name": "doc_sana",       "label_ru": "Дата договора",      "label_uz": "Shartnoma sanasi", "type": "date",     "tab": "doc"},
        {"name": "shahar",         "label_ru": "Город заключения",   "label_uz": "Tuzilgan shahar",  "tab": "doc"},
        {"name": "tomon1_fio",     "label_ru": "ФИО стороны 1",      "label_uz": "1-tomon FIO",      "tab": "party1"},
        {"name": "tomon1_adres",   "label_ru": "Адрес стороны 1",    "label_uz": "1-tomon manzili",  "tab": "party1"},
        {"name": "tomon1_pasport", "label_ru": "Паспорт стороны 1",  "label_uz": "1-tomon pasporti", "tab": "party1"},
        {"name": "tomon2_fio",     "label_ru": "ФИО стороны 2",      "label_uz": "2-tomon FIO",      "tab": "party2"},
        {"name": "tomon2_adres",   "label_ru": "Адрес стороны 2",    "label_uz": "2-tomon manzili",  "tab": "party2"},
        {"name": "tomon2_pasport", "label_ru": "Паспорт стороны 2",  "label_uz": "2-tomon pasporti", "tab": "party2"},
        {"name": "summa",          "label_ru": "Сумма (сум)",         "label_uz": "Summa (so'm)",     "type": "money",    "tab": "content"},
        {"name": "shartlar",       "label_ru": "Условия договора",    "label_uz": "Shartnoma shartlari", "type": "textarea", "tab": "content"},
    ]


# ── Barcha shablonlar ro'yxati ────────────────────────────────────────

TEMPLATES = [

    # ════════════════════════════════
    # Mavjud shablonlar — kategoriya yangilash
    # ════════════════════════════════
    dict(doc_type='sale_contract',      category='shartnoma',  order=1),
    dict(doc_type='loan_agreement',     category='shartnoma',  order=2),
    dict(doc_type='labor_contract',     category='shartnoma',  order=3),
    dict(doc_type='service_contract',   category='shartnoma',  order=4),
    dict(doc_type='supply_contract',    category='shartnoma',  order=5),
    dict(doc_type='rent_contract',      category='kochmas',    order=1),
    dict(doc_type='power_of_attorney',  category='jismoniy',   order=1),
    dict(doc_type='money_receipt',      category='jismoniy',   order=2),
    dict(doc_type='pretension',         category='jismoniy',   order=3),
    dict(doc_type='lawsuit',            category='sud_ariza',  order=1),
    dict(doc_type='work_completion_act',category='dalolatnoma',order=1),
    dict(doc_type='nda',                category='shartnoma',  order=9,  is_active=False),
    dict(doc_type='ai_custom',          category='ai',         order=1),

    # ════════════════════════════════
    # SHARTNOMALAR — yangi
    # ════════════════════════════════
    dict(
        doc_type='construction_c',
        category='shartnoma', order=6,
        name_ru='Подрядный договор',
        name_uz='Pudrat shartnomasi',
        required_fields=GENERAL_CONTRACT(),
    ),
    dict(
        doc_type='advertising_c',
        category='shartnoma', order=7,
        name_ru='Договор о распространении рекламы',
        name_uz="Reklama tarqatish shartnomasi",
        required_fields=GENERAL_CONTRACT(),
    ),
    dict(
        doc_type='contracting_c',
        category='shartnoma', order=8,
        name_ru='Договор контрактации',
        name_uz='Kontraktatsiya shartnomasi',
        required_fields=GENERAL_CONTRACT(),
    ),
    dict(
        doc_type='alimony_agreement',
        category='shartnoma', order=9,
        name_ru='Соглашение об уплате алиментов',
        name_uz="Aliment to'lash kelishuvi",
        required_fields=GENERAL_CONTRACT(),
    ),
    dict(
        doc_type='debt_transfer',
        category='shartnoma', order=10,
        name_ru='Соглашение о переводе долга',
        name_uz="Qarzni o'tkazish bitimi",
        required_fields=GENERAL_CONTRACT(),
    ),
    dict(
        doc_type='purchase_sale',
        category='shartnoma', order=11,
        name_ru='Договор купли-продажи (общий)',
        name_uz='Oldi-sotdi shartnomasi (umumiy)',
        required_fields=GENERAL_CONTRACT(),
    ),
    dict(
        doc_type='term_incompetent',
        category='shartnoma', order=12,
        name_ru='Расторжение трудового договора (несоответствие)',
        name_uz="Mehnat shartnomasini bekor qilish (malakasizlik)",
        required_fields=[
            {"name": "shahar",         "label_ru": "Город",                       "label_uz": "Shahar",                 "tab": "doc"},
            {"name": "doc_sana",       "label_ru": "Дата",                        "label_uz": "Sana",                   "type": "date", "tab": "doc"},
            {"name": "tashkilot_nomi", "label_ru": "Наименование организации",    "label_uz": "Tashkilot nomi",         "tab": "party1"},
            {"name": "rahbar_fio",     "label_ru": "ФИО руководителя",            "label_uz": "Rahbar FIO",             "tab": "party1"},
            {"name": "xodim_fio",      "label_ru": "ФИО работника",              "label_uz": "Xodim FIO",              "tab": "party2"},
            {"name": "lavozim",        "label_ru": "Должность работника",        "label_uz": "Xodim lavozimi",         "tab": "party2"},
            {"name": "sabab",          "label_ru": "Причина расторжения",        "label_uz": "Bekor qilish sababi",    "type": "textarea", "tab": "content"},
        ],
    ),

    # ════════════════════════════════
    # KO'CHMAS MULK — yangi
    # ════════════════════════════════
    dict(
        doc_type='property_lease',
        category='kochmas', order=2,
        name_ru='Договор аренды имущества',
        name_uz='Mulk ijara shartnomasi',
        required_fields=REAL_ESTATE(),
    ),
    dict(
        doc_type='real_estate_sale',
        category='kochmas', order=3,
        name_ru='Договор купли-продажи недвижимости',
        name_uz="Ko'chmas mulk sotish shartnomasi",
        required_fields=REAL_ESTATE(),
    ),
    dict(
        doc_type='realtor_contract',
        category='kochmas', order=4,
        name_ru='Риелторский договор',
        name_uz='Rieltorlik shartnomasi',
        required_fields=REAL_ESTATE(),
    ),
    dict(
        doc_type='lifetime_maint',
        category='kochmas', order=5,
        name_ru='Договор пожизненного содержания (жильё)',
        name_uz="Umrbod ta'minlash shartnomasi (uy-joy)",
        required_fields=REAL_ESTATE(),
    ),
    dict(
        doc_type='share_construct',
        category='kochmas', order=6,
        name_ru='Договор долевого участия в строительстве',
        name_uz='Ulush asosida qurilishda ishtirok shartnomasi',
        required_fields=REAL_ESTATE(),
    ),

    # ════════════════════════════════
    # AVTOTRANSPORT — yangi
    # ════════════════════════════════
    dict(
        doc_type='passenger_transport',
        category='avto', order=1,
        name_ru='Договор перевозки пассажиров (авто)',
        name_uz='Avtomobil yo`lovchi tashish shartnomasi',
        required_fields=GENERAL_CONTRACT(),
    ),
    dict(
        doc_type='auto_sale',
        category='avto', order=2,
        name_ru='Договор купли-продажи автомобиля',
        name_uz='Avtomobil sotish shartnomasi',
        required_fields=[
            {"name": "doc_sana",      "label_ru": "Дата договора",           "label_uz": "Shartnoma sanasi",    "type": "date", "tab": "doc"},
            {"name": "shahar",        "label_ru": "Город",                   "label_uz": "Shahar",               "tab": "doc"},
            {"name": "sotuvchi_fio",  "label_ru": "ФИО продавца",            "label_uz": "Sotuvchi FIO",         "tab": "party1"},
            {"name": "sotuvchi_adres","label_ru": "Адрес продавца",          "label_uz": "Sotuvchi manzili",     "tab": "party1"},
            {"name": "sotuvchi_passport","label_ru": "Паспорт продавца",     "label_uz": "Sotuvchi pasporti",    "tab": "party1"},
            {"name": "xaridor_fio",   "label_ru": "ФИО покупателя",          "label_uz": "Xaridor FIO",          "tab": "party2"},
            {"name": "xaridor_adres", "label_ru": "Адрес покупателя",        "label_uz": "Xaridor manzili",      "tab": "party2"},
            {"name": "xaridor_passport","label_ru": "Паспорт покупателя",    "label_uz": "Xaridor pasporti",     "tab": "party2"},
            {"name": "avto_marka",    "label_ru": "Марка / модель авто",     "label_uz": "Avtomobil markasi",    "tab": "content"},
            {"name": "avto_raqam",    "label_ru": "Гос. номер / VIN",        "label_uz": "Davlat raqami / VIN",  "tab": "content"},
            {"name": "avto_yil",      "label_ru": "Год выпуска",             "label_uz": "Ishlab chiqarilgan yil","tab": "content"},
            {"name": "summa",         "label_ru": "Цена (сум)",              "label_uz": "Narxi (so'm)",         "type": "money", "tab": "content"},
        ],
    ),
    dict(
        doc_type='auto_rent',
        category='avto', order=3,
        name_ru='Договор аренды автомобиля',
        name_uz='Avtomobil ijarasi shartnomasi',
        required_fields=[
            {"name": "doc_sana",      "label_ru": "Дата договора",           "label_uz": "Shartnoma sanasi",    "type": "date", "tab": "doc"},
            {"name": "shahar",        "label_ru": "Город",                   "label_uz": "Shahar",               "tab": "doc"},
            {"name": "beruvchi_fio",  "label_ru": "ФИО арендодателя",        "label_uz": "Ijaraga beruvchi FIO", "tab": "party1"},
            {"name": "beruvchi_adres","label_ru": "Адрес арендодателя",      "label_uz": "Ijaraga beruvchi manzili","tab": "party1"},
            {"name": "ijarakor_fio",  "label_ru": "ФИО арендатора",          "label_uz": "Ijarakor FIO",         "tab": "party2"},
            {"name": "ijarakor_adres","label_ru": "Адрес арендатора",        "label_uz": "Ijarakor manzili",     "tab": "party2"},
            {"name": "avto_marka",    "label_ru": "Марка / модель авто",     "label_uz": "Avtomobil markasi",    "tab": "content"},
            {"name": "avto_raqam",    "label_ru": "Гос. номер",              "label_uz": "Davlat raqami",        "tab": "content"},
            {"name": "muddat",        "label_ru": "Срок аренды",             "label_uz": "Ijara muddati",        "tab": "content"},
            {"name": "summa",         "label_ru": "Арендная плата (сум/мес)","label_uz": "Ijara narxi (so'm/oy)","type": "money","tab": "content"},
        ],
    ),

    # ════════════════════════════════
    # MEHNAT NIZOLARI (Labor disputes)
    # ════════════════════════════════
    dict(
        doc_type='salary_claim',
        category='mehnat_sud', order=1,
        name_ru='Взыскание заработной платы',
        name_uz="Ish haqi undirish da'vo arizasi",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='salary_employer_err',
        category='mehnat_sud', order=2,
        name_ru='Взыскание з/п по вине работодателя',
        name_uz="Ish beruvchi xatosi sababli ish haqi undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='salary_unpaid',
        category='mehnat_sud', order=3,
        name_ru='Взыскание невыплаченной части з/п',
        name_uz="To'lanmay qolgan ish haqi qismini undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='salary_delay_comp',
        category='mehnat_sud', order=4,
        name_ru='Взыскание з/п и компенсации за просрочку',
        name_uz="Ish haqi va kechikish kompensatsiyasini undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='salary_holiday',
        category='mehnat_sud', order=5,
        name_ru='Взыскание оплаты за работу в выходные + моральный вред',
        name_uz="Dam olish kunlari ish haqi va ma'naviy zarar undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='bonus_claim',
        category='mehnat_sud', order=6,
        name_ru='Взыскание невыплаченных денежных премий',
        name_uz="To'lanmagan pul mukofotlarini undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='vacation_comp',
        category='mehnat_sud', order=7,
        name_ru='Взыскание компенсации за неиспользованный отпуск',
        name_uz="Foydalanilmagan ta'til kompensatsiyasini undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='salary_all',
        category='mehnat_sud', order=8,
        name_ru='Взыскание з/п и приравненных выплат',
        name_uz="Ish haqi va teng to'lovlarni undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='workbook_delay',
        category='mehnat_sud', order=9,
        name_ru='Взыскание з/п за задержку трудовой книжки',
        name_uz="Mehnat daftarcha kechikishi uchun ish haqi undirish",
        required_fields=LABOR_SUIT(),
    ),
    dict(
        doc_type='work_injury_claim',
        category='mehnat_sud', order=10,
        name_ru='Взыскание за производственную травму',
        name_uz="Ishlab chiqarishdagi shikast uchun to'lov undirish",
        required_fields=LABOR_SUIT(),
    ),

    # ════════════════════════════════
    # OILA VA ALIMENT
    # ════════════════════════════════
    dict(
        doc_type='alimony_penalty',
        category='oila_sud', order=1,
        name_ru='Взыскание неустойки по алиментам',
        name_uz="Aliment bo'yicha neustoyka undirish",
        required_fields=GENERAL_SUIT(),
    ),
    dict(
        doc_type='child_upbringing',
        category='oila_sud', order=2,
        name_ru='Определение порядка воспитания ребёнка',
        name_uz="Bolani tarbiyalash tartibini belgilash",
        required_fields=GENERAL_SUIT(),
    ),
    dict(
        doc_type='divorce_claim',
        category='oila_sud', order=3,
        name_ru='Исковое заявление о расторжении брака',
        name_uz="Ajrashish to'g'risida da'vo arizasi",
        required_fields=GENERAL_SUIT(),
    ),
    dict(
        doc_type='alimony_claim',
        category='oila_sud', order=4,
        name_ru='Исковое заявление о взыскании алиментов',
        name_uz="Aliment undirish to'g'risida da'vo arizasi",
        required_fields=GENERAL_SUIT(),
    ),

    # ════════════════════════════════
    # ZARAR UNDIRISH
    # ════════════════════════════════
    dict(
        doc_type='rent_debt_claim',
        category='zarar_sud', order=1,
        name_ru='Взыскание задолженности по арендным платежам',
        name_uz="Ijara to'lovlari qarzini undirish",
        required_fields=GENERAL_SUIT(),
    ),
    dict(
        doc_type='fire_damage_claim',
        category='zarar_sud', order=2,
        name_ru='Взыскание ущерба от пожара',
        name_uz="Yong'in natijasida yetkazilgan zararni undirish",
        required_fields=GENERAL_SUIT(),
    ),
    dict(
        doc_type='crime_damage_claim',
        category='zarar_sud', order=3,
        name_ru='Взыскание ущерба от преступления',
        name_uz="Jinoyat natijasida yetkazilgan zararni undirish",
        required_fields=GENERAL_SUIT(),
    ),

    # ════════════════════════════════
    # SUD ARIZALARI
    # ════════════════════════════════
    dict(
        doc_type='court_decision_cp',
        category='sud_ariza', order=2,
        name_ru='Заявление о выдаче копии решения суда',
        name_uz="Sud qarorining nusxasini berish to'g'risida ariza",
        required_fields=COURT_APP(),
    ),
    dict(
        doc_type='court_case_restore',
        category='sud_ariza', order=3,
        name_ru='Заявление о восстановлении утраченного судопроизводства',
        name_uz="Yo'qolgan sud ishini tiklash to'g'risida ariza",
        required_fields=COURT_APP(),
    ),
    dict(
        doc_type='claim_sec_change',
        category='sud_ariza', order=4,
        name_ru='Заявление об изменении меры обеспечения иска',
        name_uz="Da'voni ta'minlash chorasi o'zgartirish arizasi",
        required_fields=COURT_APP(),
    ),
    dict(
        doc_type='proceedings_end',
        category='sud_ariza', order=5,
        name_ru='Заявление о прекращении производства по делу',
        name_uz="Ish yuritishni tugatish to'g'risida ariza",
        required_fields=COURT_APP(),
    ),
    dict(
        doc_type='court_order_cancel',
        category='sud_ariza', order=6,
        name_ru='Заявление об отмене судебного приказа',
        name_uz="Sud buyrug'ini bekor qilish to'g'risida ariza",
        required_fields=COURT_APP(),
    ),
    dict(
        doc_type='court_order_dup',
        category='sud_ariza', order=7,
        name_ru='Заявление о выдаче дубликата судебного приказа',
        name_uz="Sud buyrug'i dublikatini berish to'g'risida ariza",
        required_fields=COURT_APP(),
    ),

    # ════════════════════════════════
    # SHIKOYATLAR (Appeals)
    # ════════════════════════════════
    dict(
        doc_type='cassation_civil',
        category='shikoyat', order=1,
        name_ru='Кассационная жалоба (гражданский суд)',
        name_uz="Kassatsiya shikoyati (fuqarolik sudi)",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='appeal_economic',
        category='shikoyat', order=2,
        name_ru='Апелляционная жалоба (экономический суд)',
        name_uz="Apellyatsiya shikoyati (iqtisodiy sud)",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='cassation_economic',
        category='shikoyat', order=3,
        name_ru='Кассационная жалоба (экономический суд)',
        name_uz="Kassatsiya shikoyati (iqtisodiy sud)",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='appeal_econ_2',
        category='shikoyat', order=4,
        name_ru='Апелляция на решение по экономическим делам',
        name_uz="Iqtisodiy ishlar bo'yicha qaror ustidan apellyatsiya",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='appeal_fine',
        category='shikoyat', order=5,
        name_ru='Жалоба на постановление суда о штрафе',
        name_uz="Sudning jarima tayinlash qarori ustidan shikoyat",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='cassation_deadline',
        category='shikoyat', order=6,
        name_ru='Заявление о восстановлении срока кассационной жалобы',
        name_uz="Kassatsiya shikoyati muddatini tiklash arizasi",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='cassation_obj',
        category='shikoyat', order=7,
        name_ru='Возражение на кассационную жалобу (эконом. суд)',
        name_uz="Iqtisodiy sudga kassatsiya shikoyatiga e'tiroznoma",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='appeal_obj',
        category='shikoyat', order=8,
        name_ru='Возражение на апелляционную жалобу (гражд. суд)',
        name_uz="Fuqarolik sudiga apellyatsiya shikoyatiga e'tiroznoma",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='private_ruling',
        category='shikoyat', order=9,
        name_ru='Жалоба на частное определение гражданского суда',
        name_uz="Fuqarolik sudining xususiy ajrimi ustidan shikoyat",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='admin_offence',
        category='shikoyat', order=10,
        name_ru='Апелляция на решение по административному делу',
        name_uz="Ma'muriy huquqbuzarlik qarori ustidan apellyatsiya",
        required_fields=APPEAL(),
    ),
    dict(
        doc_type='appeal_general',
        category='shikoyat', order=11,
        name_ru='Апелляционная жалоба (общая форма)',
        name_uz="Apellyatsiya shikoyati (umumiy shakl)",
        required_fields=APPEAL(),
    ),

    # ════════════════════════════════
    # DALOLATNOMALAR
    # ════════════════════════════════
    dict(
        doc_type='product_delivery',
        category='dalolatnoma', order=2,
        name_ru='Акт приёмки-передачи продукции',
        name_uz="Mahsulotlarni topshirish-qabul qilish dalolatnomasi",
        required_fields=[
            {"name": "doc_sana",      "label_ru": "Дата составления",       "label_uz": "Tuzilgan sana",        "type": "date", "tab": "doc"},
            {"name": "shahar",        "label_ru": "Город",                  "label_uz": "Shahar",                "tab": "doc"},
            {"name": "topshiruvchi",  "label_ru": "Наименование поставщика","label_uz": "Yetkazib beruvchi nomi","tab": "party1"},
            {"name": "qabul_qiluvchi","label_ru": "Наименование получателя","label_uz": "Qabul qiluvchi nomi",  "tab": "party2"},
            {"name": "mahsulot",      "label_ru": "Наименование продукции", "label_uz": "Mahsulot nomi",         "tab": "content"},
            {"name": "miqdor",        "label_ru": "Количество / ед. изм.",  "label_uz": "Miqdori / o'lchov birligi","tab": "content"},
            {"name": "summa",         "label_ru": "Общая стоимость (сум)",  "label_uz": "Umumiy qiymati (so'm)","type": "money","tab": "content"},
        ],
    ),
]


class Command(BaseCommand):
    help = 'Barcha hujjat shablonlarini DB ga qo\'shadi va kategoriyalarni yangilaydi'

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        for tpl in TEMPLATES:
            doc_type = tpl.pop('doc_type')
            # Faqat update qilinadigan maydonlar
            update_fields = {k: v for k, v in tpl.items()}

            try:
                obj = DocumentTemplate.objects.get(doc_type=doc_type)
                # Faqat mavjudlarni yangilash
                for key, val in update_fields.items():
                    setattr(obj, key, val)
                obj.save()
                updated_count += 1
                self.stdout.write(f'  ✅ Yangilandi: {doc_type}')
            except DocumentTemplate.DoesNotExist:
                # Yangi shablon — default qiymatlar
                defaults = {
                    'name_ru': update_fields.pop('name_ru', doc_type),
                    'name_uz': update_fields.pop('name_uz', doc_type),
                    'category': update_fields.pop('category', 'general'),
                    'order': update_fields.pop('order', 99),
                    'required_fields': update_fields.pop('required_fields', []),
                    'is_active': update_fields.pop('is_active', True),
                    'template_content_ru': '',
                    'template_content_uz': '',
                }
                DocumentTemplate.objects.create(doc_type=doc_type, **defaults)
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'  ➕ Qo\'shildi: {doc_type}'))

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Tugadi! Yangilandi: {updated_count}, Qo\'shildi: {created_count}'
        ))
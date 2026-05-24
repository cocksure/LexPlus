"""
Barcha 9 ta asosiy shablon uchun required_fields ni tab ma'lumotlari bilan yangilaydi.
Buyruq: python manage.py setup_tabs
"""
from django.core.management.base import BaseCommand
from apps.documents.models import DocumentTemplate

FIELDS = {
    'sale_contract': [
        {'name': 'mesto',           'label_ru': 'Город заключения',              'label_uz': 'Tuzilgan shahar',              'type': 'text',     'tab': 'doc'},
        {'name': 'data_peredachi',  'label_ru': 'Дата договора',                  'label_uz': 'Shartnoma sanasi',             'type': 'date',     'tab': 'doc'},
        {'name': 'prodavets',       'label_ru': 'ФИО продавца',                   'label_uz': 'Sotuvchi FIO',                 'type': 'text',     'tab': 'party1'},
        {'name': 'pokupatel',       'label_ru': 'ФИО покупателя',                 'label_uz': 'Xaridor FIO',                  'type': 'text',     'tab': 'party2'},
        {'name': 'predmet',         'label_ru': 'Предмет (что продаётся)',         'label_uz': 'Predmet (nima sotiladi)',       'type': 'textarea', 'tab': 'content'},
        {'name': 'cena',            'label_ru': 'Цена (UZS)',                     'label_uz': "Narx (UZS)",                   'type': 'money',    'tab': 'content'},
        {'name': 'poryadok_oplaty', 'label_ru': 'Порядок оплаты',                 'label_uz': "To'lov tartibi",               'type': 'text',     'tab': 'content'},
    ],
    'loan_agreement': [
        {'name': 'mesto',          'label_ru': 'Город',                           'label_uz': 'Shahar',                       'type': 'text',  'tab': 'doc'},
        {'name': 'data_vyachi',    'label_ru': 'Дата выдачи займа',               'label_uz': 'Qarz berilgan sana',           'type': 'date',  'tab': 'doc'},
        {'name': 'zaymovdavets',   'label_ru': 'ФИО займодавца',                  'label_uz': 'Qarz beruvchi FIO',            'type': 'text',  'tab': 'party1'},
        {'name': 'zaemshik',       'label_ru': 'ФИО заёмщика',                   'label_uz': 'Qarz oluvchi FIO',             'type': 'text',  'tab': 'party2'},
        {'name': 'summa',          'label_ru': 'Сумма займа (UZS)',               'label_uz': "Qarz summasi (UZS)",           'type': 'money', 'tab': 'content'},
        {'name': 'procent',        'label_ru': 'Процентная ставка (% годовых)',   'label_uz': 'Foiz stavkasi (% yillik)',     'type': 'number','tab': 'content'},
        {'name': 'srok_vozvrata',  'label_ru': 'Срок возврата',                  'label_uz': 'Qaytarish muddati',            'type': 'date',  'tab': 'content'},
    ],
    'rent_contract': [
        {'name': 'mesto',         'label_ru': 'Город',                            'label_uz': 'Shahar',                       'type': 'text',     'tab': 'doc'},
        {'name': 'data_nachala',  'label_ru': 'Дата начала аренды',               'label_uz': 'Ijara boshlanish sanasi',      'type': 'date',     'tab': 'doc'},
        {'name': 'arendodatel',   'label_ru': 'ФИО арендодателя',                 'label_uz': 'Ijara beruvchi FIO',           'type': 'text',     'tab': 'party1'},
        {'name': 'arendator',     'label_ru': 'ФИО арендатора',                   'label_uz': 'Ijarador FIO',                 'type': 'text',     'tab': 'party2'},
        {'name': 'adres_obekta',  'label_ru': 'Адрес объекта',                    'label_uz': "Ob'ekt manzili",               'type': 'text',     'tab': 'content'},
        {'name': 'ploshad',       'label_ru': 'Площадь (кв. м)',                  'label_uz': 'Maydoni (kv. m)',              'type': 'number',   'tab': 'content'},
        {'name': 'srok',          'label_ru': 'Срок аренды',                      'label_uz': 'Ijara muddati',                'type': 'text',     'tab': 'content'},
        {'name': 'arend_plata',   'label_ru': 'Ежемесячная арендная плата (UZS)', 'label_uz': 'Oylik ijara haqi (UZS)',       'type': 'money',    'tab': 'content'},
        {'name': 'depozit',       'label_ru': 'Депозит (UZS)',                    'label_uz': 'Depozit (UZS)',                'type': 'money',    'tab': 'content'},
        {'name': 'usloviya',      'label_ru': 'Дополнительные условия',           'label_uz': "Qo'shimcha shartlar",          'type': 'textarea', 'tab': 'content'},
    ],
    'labor_contract': [
        {'name': 'mesto',         'label_ru': 'Город',                            'label_uz': 'Shahar',                       'type': 'text',     'tab': 'doc'},
        {'name': 'data_nachala',  'label_ru': 'Дата начала работы',               'label_uz': 'Ish boshlash sanasi',          'type': 'date',     'tab': 'doc'},
        {'name': 'rabotodatel',   'label_ru': 'ФИО / Наим. работодателя',         'label_uz': 'Ish beruvchi FIO / nomi',      'type': 'text',     'tab': 'party1'},
        {'name': 'rabotnik',      'label_ru': 'ФИО работника',                    'label_uz': 'Xodim FIO',                    'type': 'text',     'tab': 'party2'},
        {'name': 'dolzhnost',     'label_ru': 'Должность',                        'label_uz': 'Lavozim',                      'type': 'text',     'tab': 'content'},
        {'name': 'zarplata',      'label_ru': 'Заработная плата (UZS/мес.)',      'label_uz': 'Oylik maosh (UZS)',            'type': 'money',    'tab': 'content'},
        {'name': 'isp_srok',      'label_ru': 'Испытательный срок',               'label_uz': 'Sinov muddati',                'type': 'text',     'tab': 'content'},
        {'name': 'adres_raboti',  'label_ru': 'Адрес места работы',               'label_uz': 'Ish joyi manzili',             'type': 'text',     'tab': 'content'},
        {'name': 'obyazannosti',  'label_ru': 'Должностные обязанности',          'label_uz': 'Lavozim vazifalari',           'type': 'textarea', 'tab': 'content'},
    ],
    'service_contract': [
        {'name': 'mesto',             'label_ru': 'Город',                        'label_uz': 'Shahar',                       'type': 'text',     'tab': 'doc'},
        {'name': 'data_nachala',      'label_ru': 'Дата начала услуг',            'label_uz': 'Xizmat boshlanish sanasi',     'type': 'date',     'tab': 'doc'},
        {'name': 'zakazchik',         'label_ru': 'ФИО / Наим. заказчика',       'label_uz': 'Buyurtmachi FIO / nomi',       'type': 'text',     'tab': 'party1'},
        {'name': 'ispolnitel',        'label_ru': 'ФИО / Наим. исполнителя',     'label_uz': 'Ijrochi FIO / nomi',           'type': 'text',     'tab': 'party2'},
        {'name': 'predmet_uslug',     'label_ru': 'Предмет услуг',               'label_uz': 'Xizmat predmeti',              'type': 'textarea', 'tab': 'content'},
        {'name': 'stoimost',          'label_ru': 'Стоимость услуг (UZS)',        'label_uz': 'Xizmat qiymati (UZS)',         'type': 'money',    'tab': 'content'},
        {'name': 'data_okonchaniya',  'label_ru': 'Дата окончания',              'label_uz': 'Tugash sanasi',                'type': 'date',     'tab': 'content'},
        {'name': 'poryadok_oplaty',   'label_ru': 'Порядок оплаты',              'label_uz': "To'lov tartibi",               'type': 'text',     'tab': 'content'},
    ],
    'power_of_attorney': [
        {'name': 'mesto',              'label_ru': 'Город',                       'label_uz': 'Shahar',                       'type': 'text',     'tab': 'doc'},
        {'name': 'data',               'label_ru': 'Дата выдачи',                 'label_uz': 'Berilgan sana',                'type': 'date',     'tab': 'doc'},
        {'name': 'doveritel',          'label_ru': 'ФИО доверителя',              'label_uz': 'Ishonchnoma beruvchi FIO',     'type': 'text',     'tab': 'party1'},
        {'name': 'doveritel_pasport',  'label_ru': 'Паспорт доверителя',          'label_uz': 'Beruvchi pasporti',            'type': 'text',     'tab': 'party1'},
        {'name': 'doveritel_adres',    'label_ru': 'Адрес доверителя',            'label_uz': 'Beruvchi manzili',             'type': 'text',     'tab': 'party1'},
        {'name': 'poverennyy',         'label_ru': 'ФИО поверенного',             'label_uz': 'Vakil FIO',                    'type': 'text',     'tab': 'party2'},
        {'name': 'pasport_dannie',     'label_ru': 'Паспорт поверенного',         'label_uz': 'Vakil pasporti',               'type': 'text',     'tab': 'party2'},
        {'name': 'poverennyy_adres',   'label_ru': 'Адрес поверенного',           'label_uz': 'Vakil manzili',                'type': 'text',     'tab': 'party2'},
        {'name': 'polnomochiya',       'label_ru': 'Полномочия (что поручается)', 'label_uz': 'Vakolat (nima topshiriladi)',  'type': 'textarea', 'tab': 'content'},
        {'name': 'srok',               'label_ru': 'Срок действия',               'label_uz': 'Amal qilish muddati',          'type': 'text',     'tab': 'content'},
    ],
    'money_receipt': [
        {'name': 'mesto',               'label_ru': 'Город',                      'label_uz': 'Shahar',                       'type': 'text',  'tab': 'doc'},
        {'name': 'data',                'label_ru': 'Дата',                        'label_uz': 'Sana',                         'type': 'date',  'tab': 'doc'},
        {'name': 'poluchatel',          'label_ru': 'ФИО получателя (кто берёт)', 'label_uz': 'Qabul qiluvchi FIO',           'type': 'text',  'tab': 'party1'},
        {'name': 'poluchatel_pasport',  'label_ru': 'Паспорт получателя',         'label_uz': 'Qabul qiluvchi pasporti',      'type': 'text',  'tab': 'party1'},
        {'name': 'peredavshiy',         'label_ru': 'ФИО передающего (кто даёт)', 'label_uz': 'Beruvchi FIO',                 'type': 'text',  'tab': 'party2'},
        {'name': 'summa',               'label_ru': 'Сумма (UZS)',                'label_uz': "Summa (UZS)",                  'type': 'money', 'tab': 'content'},
        {'name': 'naznachenie',         'label_ru': 'Назначение (за что)',         'label_uz': "Maqsad (nima uchun)",          'type': 'text',  'tab': 'content'},
        {'name': 'srok_vozvrata',       'label_ru': 'Срок возврата',              'label_uz': 'Qaytarish muddati',            'type': 'date',  'tab': 'content'},
    ],
    'lawsuit': [
        {'name': 'sud',              'label_ru': 'Наименование суда',             'label_uz': 'Sud nomi',                     'type': 'text',     'tab': 'doc'},
        {'name': 'cena_iska',        'label_ru': 'Цена иска (UZS)',               'label_uz': "Da'vo narxi (UZS)",            'type': 'money',    'tab': 'doc'},
        {'name': 'istec',            'label_ru': 'ФИО истца',                     'label_uz': "Da'vogar FIO",                 'type': 'text',     'tab': 'party1'},
        {'name': 'istec_adres',      'label_ru': 'Адрес истца',                   'label_uz': "Da'vogar manzili",             'type': 'text',     'tab': 'party1'},
        {'name': 'otvetchik',        'label_ru': 'ФИО ответчика',                 'label_uz': 'Javobgar FIO',                 'type': 'text',     'tab': 'party2'},
        {'name': 'otvetchik_adres',  'label_ru': 'Адрес ответчика',               'label_uz': 'Javobgar manzili',             'type': 'text',     'tab': 'party2'},
        {'name': 'predmet_iska',     'label_ru': 'Предмет иска',                  'label_uz': "Da'vo predmeti",               'type': 'text',     'tab': 'content'},
        {'name': 'obstoyatelstva',   'label_ru': 'Обстоятельства дела',           'label_uz': 'Ish holatlari',                'type': 'textarea', 'tab': 'content'},
        {'name': 'trebovaniya',      'label_ru': 'Исковые требования',            'label_uz': "Da'vo talablari",              'type': 'textarea', 'tab': 'content'},
    ],
    'pretension': [
        {'name': 'data',           'label_ru': 'Дата претензии',                  'label_uz': "Da'vo sanasi",                 'type': 'date',     'tab': 'doc'},
        {'name': 'istec_fio',      'label_ru': 'ФИО заявителя',                   'label_uz': 'Ariza beruvchi FIO',           'type': 'text',     'tab': 'party1'},
        {'name': 'istec_adres',    'label_ru': 'Адрес заявителя',                 'label_uz': 'Ariza beruvchi manzili',       'type': 'text',     'tab': 'party1'},
        {'name': 'otvetchik_fio',  'label_ru': 'ФИО адресата',                   'label_uz': 'Manzildor FIO',                'type': 'text',     'tab': 'party2'},
        {'name': 'adres',          'label_ru': 'Адрес адресата',                  'label_uz': 'Manzildor manzili',            'type': 'text',     'tab': 'party2'},
        {'name': 'sut_pretenzii',  'label_ru': 'Суть претензии',                  'label_uz': "Da'vo mohiyati",               'type': 'textarea', 'tab': 'content'},
        {'name': 'summa',          'label_ru': 'Сумма претензии (UZS)',           'label_uz': "Da'vo summasi (UZS)",          'type': 'money',    'tab': 'content'},
        {'name': 'srok_otveta',    'label_ru': 'Срок ответа',                     'label_uz': 'Javob muddati',                'type': 'date',     'tab': 'content'},
    ],
}


class Command(BaseCommand):
    help = "required_fields ga 'tab' qo'shadi va maydonlarni yangilaydi"

    def handle(self, *args, **options):
        ok = fail = 0
        for doc_type, fields in FIELDS.items():
            try:
                t = DocumentTemplate.objects.get(doc_type=doc_type)
                t.required_fields = fields
                t.save(update_fields=['required_fields'])
                self.stdout.write(f'  ✓ {doc_type}: {len(fields)} ta maydon')
                ok += 1
            except DocumentTemplate.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'  ✗ {doc_type}: topilmadi'))
                fail += 1
        self.stdout.write(self.style.SUCCESS(f'\nYangilandi: {ok}, xato: {fail}'))
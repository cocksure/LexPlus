"""
Пересоздаёт Word .docx шаблоны и добавляет узбекский контент в БД.

Запуск:
    python manage.py rebuild_templates
    python manage.py rebuild_templates --docx-only     # только Word
    python manage.py rebuild_templates --content-only  # только БД
"""
import re
from pathlib import Path
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile

from apps.documents.models import DocumentTemplate

TEMPLATES_DIR = Path(__file__).resolve().parent.parent.parent / 'template_files'

# ══════════════════════════════════════════════════════════════════
#  КОНТЕНТ — RU (исправленный) и UZ для 9 ключевых шаблонов
# ══════════════════════════════════════════════════════════════════

CONTENT = {}

# ── 1. КУПЛЯ-ПРОДАЖА ─────────────────────────────────────────────
CONTENT['sale_contract'] = dict(
  ru="""ДОГОВОР КУПЛИ-ПРОДАЖИ

г. {{mesto}}                                        {{data_peredachi}}

{{prodavets}}, именуемый(ая) в дальнейшем «Продавец», с одной стороны, и {{pokupatel}}, именуемый(ая) в дальнейшем «Покупатель», с другой стороны, заключили настоящий договор о нижеследующем:

1. ПРЕДМЕТ ДОГОВОРА

1.1. Продавец обязуется передать в собственность Покупателя, а Покупатель — принять и оплатить следующее имущество:

{{predmet}}

1.2. Продавец гарантирует, что имущество принадлежит ему на праве собственности, не заложено, не арестовано и свободно от прав третьих лиц.

2. ЦЕНА И ПОРЯДОК РАСЧЁТОВ

2.1. Цена имущества: {{cena}} узбекских сумов.

2.2. Порядок оплаты: {{poryadok_oplaty}}.

2.3. Обязательство по оплате считается исполненным в момент передачи денег (наличный расчёт) или зачисления на счёт (безналичный расчёт).

3. ПЕРЕДАЧА ИМУЩЕСТВА

3.1. Передача имущества осуществляется {{data_peredachi}} по Акту приёма-передачи, являющемуся неотъемлемой частью договора.

3.2. Риск случайной гибели или повреждения имущества переходит к Покупателю с момента его фактической передачи.

4. ОТВЕТСТВЕННОСТЬ И СПОРЫ

4.1. За неисполнение обязательств виновная сторона возмещает убытки в полном объёме.

4.2. Споры разрешаются путём переговоров, при недостижении соглашения — в судебном порядке по законодательству Республики Узбекистан.

5. ПРОЧИЕ УСЛОВИЯ

5.1. Договор составлен в двух экземплярах, имеющих равную юридическую силу.

ПРОДАВЕЦ:                                        ПОКУПАТЕЛЬ:

{{prodavets}}                                    {{pokupatel}}

Подпись: ___________________________             Подпись: ___________________________

Дата: {{data_peredachi}}                         Дата: {{data_peredachi}}""",

  uz="""SOTIB OLISH-SOTISH SHARTNOMASI

{{mesto}} shahri                                    {{data_peredachi}}

{{prodavets}}, keyingi o'rinlarda «Sotuvchi» deb ataluvchi, bir tomondan, va {{pokupatel}}, keyingi o'rinlarda «Xaridor» deb ataluvchi, ikkinchi tomondan, quyidagilar haqida ushbu shartnomani tuzdilar:

1. SHARTNOMA PREDMETI

1.1. Sotuvchi quyidagi mol-mulkni Xaridorning mulkiga o'tkazishga, Xaridor esa uni qabul qilib olish va to'lashga majburdir:

{{predmet}}

1.2. Sotuvchi uzatilayotgan mol-mulk uning mulki ekanligini, garov qo'yilmagan, hibsga olinmagan va uchinchi shaxslarning huquqlaridan ozod ekanligini kafolatlaydi.

2. NARX VA TO'LOV TARTIBI

2.1. Mol-mulk narxi: {{cena}} O'zbek so'mi.

2.2. To'lov tartibi: {{poryadok_oplaty}}.

2.3. To'lov majburiyati naqd pul topshirilgan yoki hisobvaraqqa o'tkazilgan vaqtdan bajarilgan hisoblanadi.

3. MOL-MULKNI TOPSHIRISH

3.1. Mol-mulk {{data_peredachi}} kuni shartnomaning ajralmas qismi bo'lgan qabul-topshirish dalolatnomasi asosida topshiriladi.

3.2. Mol-mulkni yo'qolishi yoki shikastlanishi xavfi uni amalda topshirilgan paytdan Xaridorga o'tadi.

4. JAVOBGARLIK VA NIZOLAR

4.1. Majburiyatlarni bajarmaslik uchun aybdor tomon boshqa tomonga to'liq miqdorda zarar qoplaydi.

4.2. Nizolar muzokaralar yo'li bilan hal qilinadi; kelishuv bo'lmasa — O'zbekiston Respublikasi qonunchiligiga muvofiq sud tartibida.

5. BOSHQA SHARTLAR

5.1. Shartnoma teng yuridik kuchga ega ikki nusxada tuziladi.

SOTUVCHI:                                        XARIDOR:

{{prodavets}}                                    {{pokupatel}}

Imzo: ___________________________                Imzo: ___________________________

Sana: {{data_peredachi}}                         Sana: {{data_peredachi}}""",
)

# ── 2. ЗАЙМ ──────────────────────────────────────────────────────
CONTENT['loan_agreement'] = dict(
  ru="""ДОГОВОР ЗАЙМА

г. {{mesto}}                                        {{data_vyachi}}

{{zaymovdavets}}, именуемый(ая) в дальнейшем «Займодавец», с одной стороны, и {{zaemshik}}, именуемый(ая) в дальнейшем «Заёмщик», с другой стороны, заключили настоящий договор о нижеследующем:

1. ПРЕДМЕТ ДОГОВОРА

1.1. Займодавец передаёт Заёмщику денежные средства в размере {{summa}} узбекских сумов, а Заёмщик обязуется вернуть указанную сумму в установленный срок.

1.2. Заём предоставляется под {{procent}}% годовых.

2. ПОРЯДОК ПЕРЕДАЧИ И ВОЗВРАТА

2.1. Займодавец передаёт сумму займа Заёмщику в дату подписания настоящего договора: {{data_vyachi}}.

2.2. Заёмщик обязуется вернуть сумму займа с процентами не позднее {{srok_vozvrata}}.

2.3. Досрочный возврат займа допускается с письменного согласия Займодавца.

3. ОТВЕТСТВЕННОСТЬ И СПОРЫ

3.1. В случае нарушения срока возврата Заёмщик уплачивает неустойку в размере 0,1% от просроченной суммы за каждый день просрочки.

3.2. Споры разрешаются путём переговоров, при недостижении соглашения — в судебном порядке.

4. ПРОЧИЕ УСЛОВИЯ

4.1. Договор составлен в двух экземплярах, имеющих равную юридическую силу.

ЗАЙМОДАВЕЦ:                                      ЗАЁМЩИК:

{{zaymovdavets}}                                 {{zaemshik}}

Подпись: ___________________________             Подпись: ___________________________

Дата: {{data_vyachi}}                            Дата: {{data_vyachi}}""",

  uz="""QARZ SHARTNOMASI

{{mesto}} shahri                                    {{data_vyachi}}

{{zaymovdavets}}, keyingi o'rinlarda «Qarz beruvchi» deb ataluvchi, bir tomondan, va {{zaemshik}}, keyingi o'rinlarda «Qarz oluvchi» deb ataluvchi, ikkinchi tomondan, quyidagilar haqida ushbu shartnomani tuzdilar:

1. SHARTNOMA PREDMETI

1.1. Qarz beruvchi Qarz oluvchiga {{summa}} O'zbek so'mi miqdorida pul mablag'larini beradi, Qarz oluvchi esa belgilangan muddatda ushbu summani qaytarishga majburdir.

1.2. Qarz yillik {{procent}}% miqdorida foiz bilan beriladi.

2. TOPSHIRISH VA QAYTARISH TARTIBI

2.1. Qarz beruvchi shartnoma imzolangan kuni — {{data_vyachi}} — qarz summasini beradi.

2.2. Qarz oluvchi qarz summasini foizlari bilan birga {{srok_vozvrata}} kunidan kechiktirmay qaytarishga majburdir.

2.3. Muddatidan avval qaytarish Qarz beruvchining yozma roziligi bilan amalga oshiriladi.

3. JAVOBGARLIK VA NIZOLAR

3.1. Qaytarish muddati buzilgan taqdirda Qarz oluvchi muddati o'tgan summaning har bir kuni uchun 0,1% miqdorida jarima to'laydi.

3.2. Nizolar muzokaralar yo'li bilan, kelishuv bo'lmasa — sud tartibida hal qilinadi.

4. BOSHQA SHARTLAR

4.1. Shartnoma teng yuridik kuchga ega ikki nusxada tuziladi.

QARZ BERUVCHI:                                   QARZ OLUVCHI:

{{zaymovdavets}}                                 {{zaemshik}}

Imzo: ___________________________                Imzo: ___________________________

Sana: {{data_vyachi}}                            Sana: {{data_vyachi}}""",
)

# ── 3. АРЕНДА ─────────────────────────────────────────────────────
CONTENT['rent_contract'] = dict(
  ru="""ДОГОВОР АРЕНДЫ ЖИЛОГО ПОМЕЩЕНИЯ

г. {{mesto}}                                        {{data_nachala}}

{{arendodatel}}, именуемый(ая) в дальнейшем «Арендодатель», с одной стороны, и {{arendator}}, именуемый(ая) в дальнейшем «Арендатор», с другой стороны, заключили настоящий договор:

1. ПРЕДМЕТ ДОГОВОРА

1.1. Арендодатель передаёт во временное пользование жилое помещение, расположенное по адресу: {{adres_obekta}}, общей площадью {{ploshad}} кв. м.

2. СРОК АРЕНДЫ

2.1. Срок аренды: {{srok}}, начало — {{data_nachala}}.

3. АРЕНДНАЯ ПЛАТА И ДЕПОЗИТ

3.1. Ежемесячная арендная плата составляет {{arend_plata}} узбекских сумов.

3.2. Депозит: {{depozit}} узбекских сумов, возвращается при окончании аренды при отсутствии ущерба.

4. ОБЯЗАННОСТИ СТОРОН

4.1. Арендодатель обязан передать помещение в пригодном для проживания состоянии.

4.2. Арендатор обязан поддерживать помещение в надлежащем состоянии, своевременно вносить арендную плату, не производить перепланировку без согласия Арендодателя.

4.3. Дополнительные условия: {{usloviya}}.

5. РАСТОРЖЕНИЕ И СПОРЫ

5.1. Договор может быть расторгнут по соглашению сторон или в судебном порядке.

5.2. Споры разрешаются путём переговоров, при недостижении соглашения — в суде по законодательству Республики Узбекистан.

АРЕНДОДАТЕЛЬ:                                    АРЕНДАТОР:

{{arendodatel}}                                  {{arendator}}

Подпись: ___________________________             Подпись: ___________________________

Дата: {{data_nachala}}                           Дата: {{data_nachala}}""",

  uz="""TURAR JOY IJARASI SHARTNOMASI

{{mesto}} shahri                                    {{data_nachala}}

{{arendodatel}}, keyingi o'rinlarda «Ijara beruvchi» deb ataluvchi, bir tomondan, va {{arendator}}, keyingi o'rinlarda «Ijarador» deb ataluvchi, ikkinchi tomondan, quyidagi shartnomani tuzdilar:

1. SHARTNOMA PREDMETI

1.1. Ijara beruvchi quyidagi manzilda joylashgan turar joyni vaqtincha foydalanishga beradi: {{adres_obekta}}, umumiy maydoni {{ploshad}} kv. m.

2. IJARA MUDDATI

2.1. Ijara muddati: {{srok}}, boshlanishi — {{data_nachala}}.

3. IJARA HAQI VA DEPOZIT

3.1. Oylik ijara haqi: {{arend_plata}} O'zbek so'mi.

3.2. Depozit: {{depozit}} O'zbek so'mi, ijara tugashida zarar bo'lmasa qaytariladi.

4. TOMONLARNING MAJBURIYATLARI

4.1. Ijara beruvchi turar joyni yashoqli holatda topshirishga majburdir.

4.2. Ijarador turar joyni tegishli holatda saqlashga, ijaraning o'z vaqtida to'lashga, Ijara beruvchining roziligi bilangina qayta rejalashtirish o'tkazishga majburdir.

4.3. Qo'shimcha shartlar: {{usloviya}}.

5. BEKOR QILISH VA NIZOLAR

5.1. Shartnoma tomonlar kelishuvi yoki sud tartibida bekor qilinishi mumkin.

5.2. Nizolar muzokaralar, bo'lmasa — O'zbekiston Respublikasi qonunchiligiga muvofiq sud tartibida hal qilinadi.

IJARA BERUVCHI:                                  IJARADOR:

{{arendodatel}}                                  {{arendator}}

Imzo: ___________________________                Imzo: ___________________________

Sana: {{data_nachala}}                           Sana: {{data_nachala}}""",
)

# ── 4. ТРУДОВОЙ ДОГОВОР ───────────────────────────────────────────
CONTENT['labor_contract'] = dict(
  ru="""ТРУДОВОЙ ДОГОВОР

г. {{mesto}}                                        {{data_nachala}}

{{rabotodatel}}, именуемый(ая) в дальнейшем «Работодатель», с одной стороны, и {{rabotnik}}, именуемый(ая) в дальнейшем «Работник», с другой стороны, заключили настоящий трудовой договор:

1. ПРЕДМЕТ ДОГОВОРА

1.1. Работник принимается на должность: {{dolzhnost}}, место работы: {{adres_raboti}}.

1.2. Дата начала работы: {{data_nachala}}.

1.3. Испытательный срок: {{isp_srok}}.

2. ОПЛАТА ТРУДА

2.1. Работнику устанавливается заработная плата в размере {{zarplata}} узбекских сумов в месяц.

2.2. Выплата заработной платы производится не реже двух раз в месяц.

3. ОБЯЗАННОСТИ РАБОТНИКА

3.1. {{obyazannosti}}.

3.2. Работник обязан соблюдать трудовую дисциплину, правила внутреннего распорядка и требования охраны труда.

4. ОБЯЗАННОСТИ РАБОТОДАТЕЛЯ

4.1. Работодатель обязан обеспечить Работнику безопасные условия труда, своевременно выплачивать заработную плату и предоставлять ежегодный оплачиваемый отпуск.

5. РАСТОРЖЕНИЕ И СПОРЫ

5.1. Договор может быть расторгнут по основаниям, предусмотренным Трудовым кодексом Республики Узбекистан.

5.2. Споры разрешаются в соответствии с трудовым законодательством Республики Узбекистан.

РАБОТОДАТЕЛЬ:                                    РАБОТНИК:

{{rabotodatel}}                                  {{rabotnik}}

Подпись: ___________________________             Подпись: ___________________________

Дата: {{data_nachala}}                           Дата: {{data_nachala}}""",

  uz="""MEHNAT SHARTNOMASI

{{mesto}} shahri                                    {{data_nachala}}

{{rabotodatel}}, keyingi o'rinlarda «Ish beruvchi» deb ataluvchi, bir tomondan, va {{rabotnik}}, keyingi o'rinlarda «Xodim» deb ataluvchi, ikkinchi tomondan, quyidagi mehnat shartnomasini tuzdilar:

1. SHARTNOMA PREDMETI

1.1. Xodim quyidagi lavozimga qabul qilinadi: {{dolzhnost}}, ish joyi: {{adres_raboti}}.

1.2. Ishga kirish sanasi: {{data_nachala}}.

1.3. Sinov muddati: {{isp_srok}}.

2. MEHNAT HAQI

2.1. Xodimga oylik mehnat haqi belgilanadi: {{zarplata}} O'zbek so'mi.

2.2. Mehnat haqi oyiga kamida ikki marta to'lanadi.

3. XODIMNING MAJBURIYATLARI

3.1. {{obyazannosti}}.

3.2. Xodim mehnat intizomiga, ichki tartib qoidalariga va mehnatni muhofaza qilish talablariga rioya qilishga majburdir.

4. ISH BERUVCHINING MAJBURIYATLARI

4.1. Ish beruvchi Xodimga xavfsiz mehnat sharoitini ta'minlash, mehnat haqini o'z vaqtida to'lash va yillik pullik ta'til berish majburiyatini oladi.

5. BEKOR QILISH VA NIZOLAR

5.1. Shartnoma O'zbekiston Respublikasi Mehnat kodeksida nazarda tutilgan asoslar bo'yicha bekor qilinishi mumkin.

5.2. Nizolar O'zbekiston Respublikasi mehnat qonunchiligiga muvofiq hal qilinadi.

ISH BERUVCHI:                                    XODIM:

{{rabotodatel}}                                  {{rabotnik}}

Imzo: ___________________________                Imzo: ___________________________

Sana: {{data_nachala}}                           Sana: {{data_nachala}}""",
)

# ── 5. ДОВЕРЕННОСТЬ ────────────────────────────────────────────────
CONTENT['power_of_attorney'] = dict(
  ru="""ДОВЕРЕННОСТЬ

г. {{mesto}}                                        {{data}}

Я, {{doveritel}}, паспорт: {{doveritel_pasport}}, проживающий(ая) по адресу: {{doveritel_adres}}, настоящей доверенностью уполномочиваю:

{{poverennyy}}, паспорт: {{pasport_dannie}}, проживающий(ая) по адресу: {{poverennyy_adres}},

представлять мои интересы в следующих вопросах:

{{polnomochiya}}

Доверенность выдана сроком на {{srok}}.

Подпись доверителя: ___________________________

{{doveritel}}

Дата: {{data}}""",

  uz="""ISHONCHNOMA

{{mesto}} shahri                                    {{data}}

Men, {{doveritel}}, pasport: {{doveritel_pasport}}, manzil: {{doveritel_adres}}, ushbu ishonchnoma bilan quyidagi shaxsni vakilim etib tayinlayman:

{{poverennyy}}, pasport: {{pasport_dannie}}, manzil: {{poverennyy_adres}},

quyidagi masalalarda manfaatlarimni ifodalash uchun:

{{polnomochiya}}

Ishonchnoma {{srok}} muddatga beriladi.

Ishonchnoma beruvchining imzosi: ___________________________

{{doveritel}}

Sana: {{data}}""",
)

# ── 6. РАСПИСКА ────────────────────────────────────────────────────
CONTENT['money_receipt'] = dict(
  ru="""РАСПИСКА

г. {{mesto}}                                        {{data}}

Я, {{poluchatel}}, паспорт: {{poluchatel_pasport}}, получил(а) от {{peredavshiy}} денежные средства в размере {{summa}} узбекских сумов.

Назначение: {{naznachenie}}.

Обязуюсь вернуть указанную сумму не позднее {{srok_vozvrata}}.

Настоящая расписка составлена в подтверждение получения денежных средств.

Получатель: ___________________________

{{poluchatel}}

Дата: {{data}}""",

  uz="""TILXAT

{{mesto}} shahri                                    {{data}}

Men, {{poluchatel}}, pasport: {{poluchatel_pasport}}, {{peredavshiy}} dan {{summa}} O'zbek so'mi miqdorida pul mablag'larini qabul qildim.

Maqsad: {{naznachenie}}.

Mazkur summani {{srok_vozvrata}} kunidan kechiktirmay qaytarishga majburman.

Ushbu tilxat pul mablag'larini qabul qilganligim tasdig'i sifatida tuzildi.

Qabul qiluvchi: ___________________________

{{poluchatel}}

Sana: {{data}}""",
)

# ── 7. ИСКОВОЕ ЗАЯВЛЕНИЕ ──────────────────────────────────────────
CONTENT['lawsuit'] = dict(
  ru="""В {{sud}}

Истец: {{istec}}
Адрес: {{istec_adres}}

Ответчик: {{otvetchik}}
Адрес: {{otvetchik_adres}}

Цена иска: {{cena_iska}} сумов

ИСКОВОЕ ЗАЯВЛЕНИЕ

Обстоятельства дела:

{{obstoyatelstva}}

Предмет иска: {{predmet_iska}}.

На основании изложенного, руководствуясь нормами Гражданского процессуального кодекса Республики Узбекистан,

ПРОШУ:

{{trebovaniya}}

Приложение:
— копия настоящего искового заявления;
— документы, подтверждающие обстоятельства дела.

{{istec}}

Дата подачи: ___________________________""",

  uz="""{{sud}} ga

Da'vogar: {{istec}}
Manzil: {{istec_adres}}

Javobgar: {{otvetchik}}
Manzil: {{otvetchik_adres}}

Da'vo narxi: {{cena_iska}} so'm

DA'VO ARIZASI

Ish holatlari:

{{obstoyatelstva}}

Da'vo predmeti: {{predmet_iska}}.

Yuqorida bayon etilganlarga asoslanib, O'zbekiston Respublikasi Fuqarolik protsessual kodeksi normalariga muvofiq,

SO'RAYMAN:

{{trebovaniya}}

Ilova:
— ushbu da'vo arizasining nusxasi;
— ish holatlarini tasdiqlovchi hujjatlar.

{{istec}}

Topshirilgan sana: ___________________________""",
)

# ── 8. ПРЕТЕНЗИЯ ──────────────────────────────────────────────────
CONTENT['pretension'] = dict(
  ru="""ДОСУДЕБНАЯ ПРЕТЕНЗИЯ

Кому: {{otvetchik_fio}}
Адрес: {{adres}}

От: {{istec_fio}}
Адрес: {{istec_adres}}

Дата: {{data}}

УВАЖАЕМЫЙ(АЯ) {{otvetchik_fio}},

{{sut_pretenzii}}

Сумма претензии: {{summa}} узбекских сумов.

На основании изложенного требую в срок до {{srok_otveta}} урегулировать возникшие разногласия и возместить указанную сумму.

В случае неудовлетворения настоящей претензии буду вынужден(а) обратиться в суд для защиты своих прав, что повлечёт дополнительные расходы для Вас.

С уважением,

{{istec_fio}}

Подпись: ___________________________

Дата: {{data}}""",

  uz="""SUDGACHA DA'VO ARIZASI

Kimga: {{otvetchik_fio}}
Manzil: {{adres}}

Kimdan: {{istec_fio}}
Manzil: {{istec_adres}}

Sana: {{data}}

HURMATLI {{otvetchik_fio}},

{{sut_pretenzii}}

Da'vo summasi: {{summa}} O'zbek so'mi.

Yuqoridagilarga asoslanib, {{srok_otveta}} kuniga qadar yuzaga kelgan kelishmovchiliklarni hal etishingizni va ko'rsatilgan summani to'lashingizni talab qilaman.

Ushbu da'vo qondirilmasa, huquqlarimni himoya qilish uchun sudga murojaat etishga majbur bo'laman, bu esa Siz uchun qo'shimcha xarajatlarga olib keladi.

Hurmat bilan,

{{istec_fio}}

Imzo: ___________________________

Sana: {{data}}""",
)

# ── 9. ДОГОВОР УСЛУГ ──────────────────────────────────────────────
CONTENT['service_contract'] = dict(
  ru="""ДОГОВОР ВОЗМЕЗДНОГО ОКАЗАНИЯ УСЛУГ

г. {{mesto}}                                        {{data_nachala}}

{{zakazchik}}, именуемый(ая) в дальнейшем «Заказчик», с одной стороны, и {{ispolnitel}}, именуемый(ая) в дальнейшем «Исполнитель», с другой стороны, заключили настоящий договор:

1. ПРЕДМЕТ ДОГОВОРА

1.1. Исполнитель обязуется по заданию Заказчика оказать следующие услуги:

{{predmet_uslug}}

1.2. Срок оказания услуг: с {{data_nachala}} по {{data_okonchaniya}}.

2. ЦЕНА И ПОРЯДОК ОПЛАТЫ

2.1. Стоимость услуг составляет {{stoimost}} узбекских сумов.

2.2. Порядок оплаты: {{poryadok_oplaty}}.

3. ОБЯЗАННОСТИ СТОРОН

3.1. Исполнитель обязан оказать услуги качественно и в установленные сроки.

3.2. Заказчик обязан принять оказанные услуги и своевременно произвести оплату.

4. ОТВЕТСТВЕННОСТЬ И СПОРЫ

4.1. За неисполнение обязательств виновная сторона возмещает убытки в полном объёме.

4.2. Споры разрешаются путём переговоров, при недостижении соглашения — в судебном порядке.

ЗАКАЗЧИК:                                        ИСПОЛНИТЕЛЬ:

{{zakazchik}}                                    {{ispolnitel}}

Подпись: ___________________________             Подпись: ___________________________

Дата: {{data_nachala}}                           Дата: {{data_nachala}}""",

  uz="""XIZMAT KO'RSATISH SHARTNOMASI

{{mesto}} shahri                                    {{data_nachala}}

{{zakazchik}}, keyingi o'rinlarda «Buyurtmachi» deb ataluvchi, bir tomondan, va {{ispolnitel}}, keyingi o'rinlarda «Ijrochi» deb ataluvchi, ikkinchi tomondan, quyidagi shartnomani tuzdilar:

1. SHARTNOMA PREDMETI

1.1. Ijrochi Buyurtmachining topshirig'iga ko'ra quyidagi xizmatlarni ko'rsatishga majburdir:

{{predmet_uslug}}

1.2. Xizmat ko'rsatish muddati: {{data_nachala}} dan {{data_okonchaniya}} gacha.

2. NARX VA TO'LOV TARTIBI

2.1. Xizmatlar qiymati: {{stoimost}} O'zbek so'mi.

2.2. To'lov tartibi: {{poryadok_oplaty}}.

3. TOMONLARNING MAJBURIYATLARI

3.1. Ijrochi xizmatlarni sifatli va belgilangan muddatda ko'rsatishga majburdir.

3.2. Buyurtmachi ko'rsatilgan xizmatlarni qabul qilish va o'z vaqtida to'lashga majburdir.

4. JAVOBGARLIK VA NIZOLAR

4.1. Majburiyatlarni bajarmaslik uchun aybdor tomon to'liq miqdorda zarar qoplaydi.

4.2. Nizolar muzokaralar, bo'lmasa — sud tartibida hal qilinadi.

BUYURTMACHI:                                     IJROCHI:

{{zakazchik}}                                    {{ispolnitel}}

Imzo: ___________________________                Imzo: ___________________________

Sana: {{data_nachala}}                           Sana: {{data_nachala}}""",
)


# ══════════════════════════════════════════════════════════════════
#  ГЕНЕРАТОР WORD-ФАЙЛОВ
# ══════════════════════════════════════════════════════════════════

def build_docx(content_text: str) -> bytes:
    """
    Создаёт .docx из plain-text шаблона.
    Определяет тип параграфа и применяет нужное форматирование.
    Плейсхолдеры {{ field }} передаёт docxtpl без изменений.
    """
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    import io

    doc = Document()

    # ── Поля страницы (стандарт для юр. документов Узбекистана) ──
    section = doc.sections[0]
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(1.5)
    section.top_margin    = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    # ── Базовый стиль ──
    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(12)

    def add_para(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, size=12,
                 space_before=0, space_after=6):
        p = doc.add_paragraph()
        p.alignment = align
        pf = p.paragraph_format
        pf.space_before = Pt(space_before)
        pf.space_after  = Pt(space_after)
        pf.line_spacing = Pt(14)
        run = p.add_run(text)
        run.bold = bold
        run.font.name = 'Times New Roman'
        run.font.size = Pt(size)
        return p

    paragraphs = re.split(r'\n\n+', content_text.strip())

    for idx, raw in enumerate(paragraphs):
        raw = raw.strip()
        if not raw:
            continue

        lines = raw.split('\n')
        first_line = lines[0].strip()

        # ── Заголовок документа (первый параграф) ──────────────
        if idx == 0:
            add_para(raw, align=WD_ALIGN_PARAGRAPH.CENTER,
                     bold=True, size=13, space_before=0, space_after=12)
            continue

        # ── Строка ГОРОД / ДАТА (второй параграф с пробелами) ───
        if idx == 1 and re.search(r'\s{4,}', raw):
            parts = re.split(r'\s{4,}', raw)
            if len(parts) >= 2:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after  = Pt(12)
                p.paragraph_format.line_spacing = Pt(14)
                # Левая часть
                r1 = p.add_run(parts[0].strip())
                r1.font.name = 'Times New Roman'
                r1.font.size = Pt(12)
                # Правая часть через tab с выравниванием
                from docx.oxml.ns import qn
                from docx.oxml import OxmlElement
                pPr = p._p.get_or_add_pPr()
                tabs_el = OxmlElement('w:tabs')
                tab_el = OxmlElement('w:tab')
                tab_el.set(qn('w:val'), 'right')
                tab_el.set(qn('w:pos'), '8640')  # ~15cm
                tabs_el.append(tab_el)
                pPr.append(tabs_el)
                r2 = p.add_run('\t' + parts[-1].strip())
                r2.font.name = 'Times New Roman'
                r2.font.size = Pt(12)
                continue

        # ── Блок подписей (содержит ___ или ключевые слова) ──────
        is_sign = bool(re.search(r'_{3,}', raw) or
                       re.search(r'ПРОДАВЕЦ:|ПОКУПАТЕЛЬ:|SOTUVCHI:|XARIDOR:|'
                                 r'ЗАЙМОДАВЕЦ:|ЗАЁМЩИК:|ISH BERUVCHI:|XODIM:|'
                                 r'АРЕНДОДАТЕЛЬ:|АРЕНДАТОР:|IJARA BERUVCHI:|IJARADOR:|'
                                 r'ЗАКАЗЧИК:|ИСПОЛНИТЕЛЬ:|BUYURTMACHI:|IJROCHI:|'
                                 r'QARZ BERUVCHI:|QARZ OLUVCHI:|TOMONLARNING', raw))

        if is_sign or (re.search(r'\s{4,}', raw) and idx > 2
                       and not re.match(r'^\d+\.\s', raw)):
            # Двухколоночный блок через таблицу
            rows_left, rows_right = [], []
            for line in lines:
                if re.search(r'\s{4,}', line):
                    parts = re.split(r'\s{4,}', line, 1)
                    rows_left.append(parts[0].strip())
                    rows_right.append(parts[1].strip() if len(parts) > 1 else '')
                else:
                    rows_left.append(line.strip())
                    rows_right.append('')

            # Таблица без границ
            from docx.oxml.ns import qn
            from docx.oxml import OxmlElement

            p_space = doc.add_paragraph()
            p_space.paragraph_format.space_before = Pt(10)
            p_space.paragraph_format.space_after  = Pt(0)

            table = doc.add_table(rows=len(rows_left), cols=2)
            table.style = 'Table Grid'
            # Убираем все границы
            tbl = table._tbl
            tblPr = tbl.tblPr
            tblBorders = OxmlElement('w:tblBorders')
            for border_name in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
                b = OxmlElement(f'w:{border_name}')
                b.set(qn('w:val'), 'none')
                tblBorders.append(b)
            tblPr.append(tblBorders)

            for i, (left, right) in enumerate(zip(rows_left, rows_right)):
                cell_l = table.cell(i, 0)
                cell_r = table.cell(i, 1)
                for cell, text in [(cell_l, left), (cell_r, right)]:
                    p = cell.paragraphs[0]
                    run = p.add_run(text)
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(12)
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after  = Pt(2)
                    p.paragraph_format.line_spacing = Pt(14)
            continue

        # ── Заголовок раздела (1. ПРЕДМЕТ / 2. ЦЕНА …) ───────────
        if re.match(r'^\d+\.\s+\S', first_line) and not re.match(r'^\d+\.\d', first_line):
            add_para(raw, align=WD_ALIGN_PARAGRAPH.LEFT,
                     bold=True, size=12, space_before=8, space_after=4)
            continue

        # ── Многострочный параграф (шапка иска/претензии) ─────────
        if len(lines) > 1 and idx <= 4:
            # Шапка: каждая строка отдельно
            for line in lines:
                line = line.strip()
                if line:
                    add_para(line, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                             bold=False, size=12, space_before=0, space_after=3)
            continue

        # ── Обычный текст ─────────────────────────────────────────
        add_para(raw.replace('\n', ' '), align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                 bold=False, size=12, space_before=0, space_after=6)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ══════════════════════════════════════════════════════════════════
#  MANAGEMENT COMMAND
# ══════════════════════════════════════════════════════════════════

class Command(BaseCommand):
    help = 'Обновляет UZ контент в БД и пересоздаёт Word .docx шаблоны'

    def add_arguments(self, parser):
        parser.add_argument('--docx-only',    action='store_true')
        parser.add_argument('--content-only', action='store_true')
        parser.add_argument('--doc-type',     type=str, default=None,
                            help='Обработать только один тип документа')

    def handle(self, *args, **options):
        TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

        doc_types = list(CONTENT.keys())
        if options['doc_type']:
            doc_types = [options['doc_type']]

        for doc_type in doc_types:
            data = CONTENT[doc_type]
            self.stdout.write(f'\n── {doc_type} ──')

            try:
                t = DocumentTemplate.objects.get(doc_type=doc_type)
            except DocumentTemplate.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'  НЕ НАЙДЕН в БД: {doc_type}'))
                continue

            # ── Обновляем контент в БД ──
            if not options['docx_only']:
                fields_to_save = []
                if data.get('ru'):
                    t.template_content_ru = data['ru']
                    fields_to_save.append('template_content_ru')
                if data.get('uz'):
                    t.template_content_uz = data['uz']
                    fields_to_save.append('template_content_uz')
                if fields_to_save:
                    t.save(update_fields=fields_to_save)
                    self.stdout.write(f'  ✓ БД обновлён ({", ".join(fields_to_save)})')

            # ── Пересоздаём Word файлы ──
            if not options['content_only']:
                for lang, content_text in [('ru', data.get('ru')), ('uz', data.get('uz'))]:
                    if not content_text:
                        continue
                    out_path = TEMPLATES_DIR / f'{doc_type}_{lang}.docx'
                    try:
                        docx_bytes = build_docx(content_text)
                        out_path.write_bytes(docx_bytes)
                        self.stdout.write(f'  ✓ {out_path.name} ({len(docx_bytes):,} байт)')
                    except Exception as e:
                        self.stdout.write(self.style.ERROR(f'  ✗ {out_path.name}: {e}'))
                        import traceback; traceback.print_exc()

        self.stdout.write(self.style.SUCCESS('\n✅ Готово!'))
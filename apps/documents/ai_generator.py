"""
AI-генерация юридических документов.
Использует Claude или GPT для создания полноценных правовых документов
по законодательству Республики Узбекистан.
"""
import logging
from django.conf import settings

logger = logging.getLogger('apps.documents')


# ─── Промты для каждого типа документа ────────────────────────────────────────

DOCUMENT_PROMPTS = {
    'labor_contract': {
        'ru': """Ты юрист. Создай ПОЛНЫЙ официальный Трудовой договор по законодательству Республики Узбекистан (Трудовой кодекс РУз, принятый 21 декабря 1995 года).

Данные для заполнения:
{fields}

Требования к документу:
1. Полная структура с нумерованными разделами
2. §1 Предмет договора
3. §2 Права и обязанности работника
4. §3 Права и обязанности работодателя
5. §4 Условия оплаты труда (конкретные цифры)
6. §5 Режим рабочего времени (40 часов/нед, 5-дневная рабочая неделя)
7. §6 Ежегодный оплачиваемый отпуск (не менее 15 рабочих дней по ТК РУз)
8. §7 Испытательный срок (если указан)
9. §8 Ответственность сторон
10. §9 Срок действия и основания расторжения
11. §10 Реквизиты и подписи сторон с печатью

Документ должен содержать все обязательные элементы трудового договора согласно ст. 79 ТК РУз.
Выведи ТОЛЬКО текст документа, без пояснений и комментариев. Документ должен быть готов к подписанию.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasining Mehnat kodeksiga (1995 yil 21 dekabr) muvofiq TO'LIQ rasmiy Mehnat shartnomasini tuzing.

To'ldirish uchun ma'lumotlar:
{fields}

Hujjatga qo'yiladigan talablar:
1. Raqamlangan bo'limlar bilan to'liq tuzilma
2. §1 Shartnoma predmeti
3. §2 Xodimning huquq va majburiyatlari
4. §3 Ish beruvchining huquq va majburiyatlari
5. §4 Mehnat haqi shartlari (aniq raqamlar)
6. §5 Ish vaqti tartibi (haftasiga 40 soat, 5 kunlik ish haftasi)
7. §6 Yillik to'liq haq to'lanadigan ta'til (Mehnat kodeksiga muvofiq kamida 15 ish kuni)
8. §7 Sinov muddati (ko'rsatilgan bo'lsa)
9. §8 Tomonlarning mas'uliyati
10. §9 Amal qilish muddati va bekor qilish asoslari
11. §10 Tomonlar rekvizitlari va imzolari

FAQAT hujjat matnini chiqaring, tushuntirish va izohsiz. Hujjat imzolashga tayyor bo'lishi kerak.""",
    },

    'pretension': {
        'ru': """Ты юрист. Создай официальную досудебную претензию по законодательству Республики Узбекистан.

Данные:
{fields}

Структура документа:
1. Шапка: кому (ФИО/организация, адрес), от кого (ФИО, адрес, телефон)
2. Заголовок: "ДОСУДЕБНАЯ ПРЕТЕНЗИЯ"
3. Изложение фактических обстоятельств (подробно, со ссылками на события)
4. Правовое обоснование: нормы ГК РУз, Закона РУз "О защите прав потребителей" и т.д.
5. Конкретные требования с точной суммой в UZS
6. Срок исполнения требований
7. Предупреждение: в случае игнорирования последует обращение в суд и компенсация судебных расходов
8. Дата и подпись

Выведи ТОЛЬКО текст претензии.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga muvofiq rasmiy sudgacha davo xatini tuzing.

Ma'lumotlar:
{fields}

Hujjat tuzilmasi:
1. Sarlavha: kimga (FIO/tashkilot, manzil), kimdan (FIO, manzil, telefon)
2. Nom: "SUDGACHA DAVO XATI"
3. Faktik holatlarning batafsil bayoni
4. Huquqiy asoslanish: O'zR FKning normalari, "Iste'molchilar huquqlarini himoya qilish to'g'risida"gi Qonun va h.k.
5. UZS da aniq summa ko'rsatilgan talablar
6. Talablarni bajarish muddati
7. Ogohlantirish: e'tiborsiz qoldirilsa sudga murojaat qilinadi
8. Sana va imzo

FAQAT davo xati matnini chiqaring.""",
    },

    'rent_contract': {
        'ru': """Ты юрист. Создай полный Договор аренды жилого помещения по законодательству Республики Узбекистан (ГК РУз).

Данные:
{fields}

Структура:
1. Преамбула: стороны договора, дата
2. §1 Предмет договора (описание жилья)
3. §2 Срок аренды и порядок продления
4. §3 Арендная плата и порядок расчётов
5. §4 Депозит: размер, условия возврата
6. §5 Права и обязанности арендодателя
7. §6 Права и обязанности арендатора
8. §7 Содержание и ремонт помещения
9. §8 Коммунальные платежи (кто платит)
10. §9 Ответственность сторон и возмещение ущерба
11. §10 Основания и порядок расторжения
12. §11 Прочие условия
13. §12 Реквизиты и подписи сторон

Выведи ТОЛЬКО текст договора.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga (O'zR FK) muvofiq to'liq Turar joy ijara shartnomasini tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Kirish: shartnoma tomonlari, sana
2. §1 Shartnoma predmeti (uy-joy tavsifi)
3. §2 Ijara muddati va uzaytirish tartibi
4. §3 Ijara haqi va hisob-kitob tartibi
5. §4 Depozit: miqdori, qaytarish shartlari
6. §5 Ijaraga beruvchining huquq va majburiyatlari
7. §6 Ijarachining huquq va majburiyatlari
8. §7 Xonani saqlash va ta'mirlash
9. §8 Kommunal to'lovlar (kim to'laydi)
10. §9 Tomonlarning mas'uliyati va zarar qoplash
11. §10 Bekor qilish asoslari va tartibi
12. §11 Boshqa shartlar
13. §12 Tomonlar rekvizitlari va imzolari

FAQAT shartnoma matnini chiqaring.""",
    },

    'lawsuit': {
        'ru': """Ты юрист. Создай исковое заявление в суд Республики Узбекистан (ГПК РУз).

Данные:
{fields}

Структура:
1. Шапка: наименование суда, истец (ФИО, адрес, телефон), ответчик (ФИО/организация, адрес), цена иска
2. Заголовок: "ИСКОВОЕ ЗАЯВЛЕНИЕ" + о чём (краткое)
3. Фактические обстоятельства: подробно с датами
4. Правовое обоснование: нормы ГК РУз, ГПК РУз с указанием статей
5. Просительная часть: "ПРОШУ СУД:" — конкретные требования пронумерованными пунктами
6. Цена иска: расчёт суммы
7. Перечень приложений
8. Дата, подпись, расшифровка

Выведи ТОЛЬКО текст заявления.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi sudiga (O'zR FPK) davo arizasi tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Sarlavha: sud nomi, davogar (FIO, manzil, telefon), javobgar (FIO/tashkilot, manzil), davo narxi
2. Nom: "DAVO ARIZASI" + nima haqida (qisqacha)
3. Faktik holatlar: sanalar bilan batafsil
4. Huquqiy asoslanish: O'zR FK, FPK normalari maqolalar ko'rsatilgan holda
5. So'rov qismi: "SUDDAN SO'RAYMAN:" — raqamlangan aniq talablar
6. Davo narxi: summa hisobi
7. Ilovalar ro'yxati
8. Sana, imzo

FAQAT ariza matnini chiqaring.""",
    },

    'power_of_attorney': {
        'ru': """Ты юрист. Создай генеральную доверенность по законодательству Республики Узбекистан (ст. 134-145 ГК РУз).

Данные:
{fields}

Структура:
1. Место и дата совершения
2. Заголовок: "ДОВЕРЕННОСТЬ"
3. Данные доверителя: ФИО, год рождения, паспорт, адрес
4. Данные поверенного: ФИО, год рождения, паспорт, адрес
5. Перечень полномочий (детально, каждое с новой строки):
   — управление имуществом
   — совершение сделок
   — представительство в судах, органах власти
   — право подписи документов и т.д.
6. Срок действия доверенности
7. Указание о праве/запрете передоверия
8. Место для нотариального удостоверения
9. Подпись доверителя

Выведи ТОЛЬКО текст доверенности.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga (O'zR FK 134-145-moddalar) muvofiq bosh ishonchnoma tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Tuzilgan joy va sana
2. Nom: "ISHONCHNOMA"
3. Ishonch beruvchi ma'lumotlari: FIO, tug'ilgan yil, pasport, manzil
4. Ishonch qabul qiluvchi ma'lumotlari: FIO, tug'ilgan yil, pasport, manzil
5. Vakolatlar ro'yxati (batafsil, har biri yangi qatordan):
   — mulkni boshqarish
   — bitimlar tuzish
   — sud va hokimiyat organlarida vakillik
   — hujjatlarga imzo chekish huquqi va h.k.
6. Ishonchnomaning amal qilish muddati
7. Qayta ishonch berish huquqi/taqiqi
8. Notarial tasdiqlash uchun joy
9. Ishonch beruvchi imzosi

FAQAT ishonchnoma matnini chiqaring.""",
    },

    'loan_agreement': {
        'ru': """Ты юрист. Создай договор денежного займа по законодательству Республики Узбекистан (ст. 732-750 ГК РУз).

Данные:
{fields}

Структура:
1. Преамбула: стороны, дата, место заключения
2. §1 Предмет договора (сумма прописью и цифрами)
3. §2 Порядок передачи денежных средств
4. §3 Процентная ставка и порядок начисления
5. §4 Срок и порядок возврата (график или единовременно)
6. §5 Досрочный возврат
7. §6 Ответственность за просрочку (пеня ___% за каждый день)
8. §7 Обеспечение исполнения (если есть залог/поручительство)
9. §8 Форс-мажорные обстоятельства
10. §9 Порядок разрешения споров
11. §10 Прочие условия
12. §11 Реквизиты и подписи сторон

Выведи ТОЛЬКО текст договора.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga (O'zR FK 732-750-moddalar) muvofiq pul qarz shartnomasini tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Kirish: tomonlar, sana, tuzilgan joy
2. §1 Shartnoma predmeti (summa so'z va raqamda)
3. §2 Pul o'tkazish tartibi
4. §3 Foiz stavkasi va hisoblash tartibi
5. §4 Qaytarish muddati va tartibi (jadval yoki bir martalik)
6. §5 Muddatidan avval qaytarish
7. §6 Kechikish uchun javobgarlik (har kuniga ___% jarima)
8. §7 Ijro ta'minoti (garov/kafil bo'lsa)
9. §8 Fors-major holatlari
10. §9 Nizolarni hal qilish tartibi
11. §10 Boshqa shartlar
12. §11 Tomonlar rekvizitlari va imzolari

FAQAT shartnoma matnini chiqaring.""",
    },

    'sale_contract': {
        'ru': """Ты юрист. Создай договор купли-продажи по законодательству Республики Узбекистан (ГК РУз).

Данные:
{fields}

Структура:
1. Преамбула: продавец и покупатель, дата, место
2. §1 Предмет договора (описание имущества, характеристики)
3. §2 Цена и порядок расчётов (наличные / перевод)
4. §3 Порядок передачи имущества
5. §4 Гарантии продавца (право собственности, отсутствие обременений)
6. §5 Права и обязанности продавца
7. §6 Права и обязанности покупателя
8. §7 Ответственность сторон
9. §8 Порядок разрешения споров (суд г. __)
10. §9 Прочие условия
11. §10 Реквизиты и подписи сторон

Выведи ТОЛЬКО текст договора.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga (O'zR FK) muvofiq oldi-sotdi shartnomasini tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Kirish: sotuvchi va xaridor, sana, joy
2. §1 Shartnoma predmeti (mulk tavsifi, xususiyatlari)
3. §2 Narx va hisob-kitob tartibi
4. §3 Mulkni topshirish tartibi
5. §4 Sotuvchi kafolatlari (mulk huquqi, yuklamalar yo'qligi)
6. §5 Sotuvchining huquq va majburiyatlari
7. §6 Xaridorning huquq va majburiyatlari
8. §7 Tomonlarning mas'uliyati
9. §8 Nizolarni hal qilish tartibi
10. §9 Boshqa shartlar
11. §10 Tomonlar rekvizitlari va imzolari

FAQAT shartnoma matnini chiqaring.""",
    },

    'service_contract': {
        'ru': """Ты юрист. Создай договор возмездного оказания услуг по законодательству Республики Узбекистан (ГК РУз).

Данные:
{fields}

Структура:
1. Преамбула: заказчик и исполнитель, дата
2. §1 Предмет договора (детальное описание услуг)
3. §2 Срок оказания услуг (начало и окончание)
4. §3 Стоимость услуг и порядок оплаты
5. §4 Обязанности исполнителя
6. §5 Обязанности заказчика
7. §6 Приёмка оказанных услуг (акт)
8. §7 Ответственность сторон за нарушение
9. §8 Конфиденциальность
10. §9 Форс-мажор
11. §10 Основания расторжения
12. §11 Реквизиты и подписи

Выведи ТОЛЬКО текст договора.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga muvofiq pullik xizmat ko'rsatish shartnomasini tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Kirish: buyurtmachi va ijrochi, sana
2. §1 Shartnoma predmeti (xizmatlar batafsil tavsifi)
3. §2 Xizmat ko'rsatish muddati
4. §3 Xizmatlar qiymati va to'lov tartibi
5. §4 Ijrochining majburiyatlari
6. §5 Buyurtmachining majburiyatlari
7. §6 Ko'rsatilgan xizmatlarni qabul qilish (dalolatnoma)
8. §7 Buzilishlar uchun tomonlar mas'uliyati
9. §8 Maxfiylik
10. §9 Fors-major
11. §10 Bekor qilish asoslari
12. §11 Rekvizitlar va imzolar

FAQAT shartnoma matnini chiqaring.""",
    },

    'nda': {
        'ru': """Ты юрист. Создай соглашение о конфиденциальности (NDA) по законодательству Республики Узбекистан.

Данные:
{fields}

Структура:
1. Преамбула: стороны, дата
2. §1 Определения (что такое конфиденциальная информация)
3. §2 Перечень конфиденциальной информации
4. §3 Обязательства получающей стороны:
   — не разглашать, не копировать без разрешения
   — использовать только в указанных целях
   — уведомить о несанкционированном раскрытии
5. §4 Исключения (публичная информация, требование закона)
6. §5 Срок действия соглашения
7. §6 Ответственность за нарушение (штраф + возмещение убытков)
8. §7 Возврат/уничтожение конфиденциальных материалов
9. §8 Порядок разрешения споров
10. §9 Реквизиты и подписи

Выведи ТОЛЬКО текст соглашения.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga muvofiq maxfiylik kelishuvini (NDA) tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Kirish: tomonlar, sana
2. §1 Ta'riflar (maxfiy ma'lumot nima)
3. §2 Maxfiy ma'lumotlar ro'yxati
4. §3 Qabul qiluvchi tomonning majburiyatlari:
   — oshkor qilmaslik, ruxsatsiz nusxa ko'chirmaslik
   — faqat ko'rsatilgan maqsadlarda foydalanish
5. §4 Istisnolar (ommaviy ma'lumot, qonun talabi)
6. §5 Kelishuv amal qilish muddati
7. §6 Buzilganlik uchun javobgarlik (jarima + zarar)
8. §7 Maxfiy materiallarni qaytarish/yo'q qilish
9. §8 Nizolarni hal qilish tartibi
10. §9 Rekvizitlar va imzolar

FAQAT kelishuv matnini chiqaring.""",
    },

    'work_completion_act': {
        'ru': """Ты юрист. Создай акт приёмки-сдачи выполненных работ (оказанных услуг) по законодательству Республики Узбекистан.

Данные:
{fields}

Структура:
1. Заголовок: "АКТ ВЫПОЛНЕННЫХ РАБОТ (ОКАЗАННЫХ УСЛУГ)"
2. Основание: договор № __ от ___
3. Стороны: заказчик и исполнитель
4. Дата составления акта
5. Перечень выполненных работ/услуг в таблице:
   — наименование, единица измерения, количество, цена, сумма
6. Итоговая сумма (цифрами и прописью)
7. НДС (если применимо)
8. Результат: работы выполнены в полном объёме, в установленные сроки
9. Качество: соответствует требованиям / замечания (нет)
10. Подписи заказчика и исполнителя с расшифровкой и датой

Выведи ТОЛЬКО текст акта.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga muvofiq bajarilgan ishlar (ko'rsatilgan xizmatlar) dalolatnomasini tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Sarlavha: "BAJARILGAN ISHLAR (KO'RSATILGAN XIZMATLAR) DALOLATNOMASI"
2. Asos: shartnoma № __ __ sanadan
3. Tomonlar: buyurtmachi va ijrochi
4. Dalolatnoma tuzilgan sana
5. Bajarilgan ishlar/xizmatlar ro'yxati jadvalda:
   — nomi, o'lchov birligi, miqdori, narxi, summasi
6. Jami summa (raqam va so'z bilan)
7. QQS (agar tadbiq etilsa)
8. Natija: ishlar to'liq va belgilangan muddatda bajarildi
9. Sifat: talablarga javob beradi / izohlar (yo'q)
10. Buyurtmachi va ijrochi imzolari sanasi bilan

FAQAT dalolatnoma matnini chiqaring.""",
    },

    'money_receipt': {
        'ru': """Ты юрист. Создай расписку о получении денежных средств по законодательству Республики Узбекистан.

Данные:
{fields}

Структура расписки:
1. Заголовок: "РАСПИСКА"
2. Место и дата составления
3. Я, [ФИО получателя], паспорт: [данные], адрес: [...]
4. Настоящей распиской подтверждаю, что получил(а) от [ФИО передавшего]
5. Денежную сумму в размере: [сумма цифрами] ([сумма прописью) узбекских сумов
6. В качестве/в счёт: [назначение платежа]
7. Обязуюсь вернуть: [дата, если займ] / Претензий не имею [если окончательный расчёт]
8. Подпись: [ФИО получателя], дата

Выведи ТОЛЬКО текст расписки.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga muvofiq pul olganlik haqida tilxat tuzing.

Ma'lumotlar:
{fields}

Tilxat tuzilmasi:
1. Sarlavha: "TILXAT"
2. Tuzilgan joy va sana
3. Men, [qabul qiluvchi FIO], pasport: [...], manzil: [...]
4. Ushbu tilxat bilan [beruvchi FIO] dan quyidagini olganligimni tasdiqlayman
5. Pul summasi: [raqamda] ([so'z bilan]) so'm
6. Maqsad/hisobiga: [to'lov maqsadi]
7. Qaytarish majburiyati: [sana, qarz bo'lsa] / Da'volarim yo'q [yakuniy hisob-kitob bo'lsa]
8. Imzo: [qabul qiluvchi FIO], sana

FAQAT tilxat matnini chiqaring.""",
    },

    'supply_contract': {
        'ru': """Ты юрист. Создай договор поставки товаров между организациями по законодательству Республики Узбекистан (ГК РУз).

Данные:
{fields}

Структура:
1. Преамбула: поставщик и покупатель (реквизиты организаций), дата
2. §1 Предмет договора (наименование, количество, характеристики товара)
3. §2 Цена и общая стоимость
4. §3 Порядок и сроки поставки
5. §4 Условия оплаты (предоплата/постоплата/частями)
6. §5 Качество и приёмка товара
7. §6 Переход права собственности и рисков
8. §7 Упаковка и маркировка
9. §8 Ответственность сторон (пени за просрочку)
10. §9 Форс-мажор
11. §10 Срок действия и расторжение
12. §11 Реквизиты и подписи сторон (с печатями)

Выведи ТОЛЬКО текст договора.""",

        'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga (O'zR FK) muvofiq tashkilotlar o'rtasida tovar yetkazib berish shartnomasini tuzing.

Ma'lumotlar:
{fields}

Tuzilma:
1. Kirish: yetkazib beruvchi va xaridor (tashkilotlar rekvizitlari), sana
2. §1 Shartnoma predmeti (tovar nomi, miqdori, xususiyatlari)
3. §2 Narx va umumiy qiymat
4. §3 Yetkazib berish tartibi va muddatlari
5. §4 To'lov shartlari (oldindan/keyinroq/qisman)
6. §5 Sifat va tovarni qabul qilish
7. §6 Mulk huquqi va xavf-xatarlar o'tishi
8. §7 Qadoqlash va belgilash
9. §8 Tomonlarning mas'uliyati (kechikish uchun jarima)
10. §9 Fors-major
11. §10 Amal qilish muddati va bekor qilish
12. §11 Tomonlar rekvizitlari va imzolari (muhr bilan)

FAQAT shartnoma matnini chiqaring.""",
    },
}

DEFAULT_PROMPT = {
    'ru': """Ты юрист. Создай официальный юридический документ по законодательству Республики Узбекистан.
Данные:
{fields}
Выведи ТОЛЬКО текст готового документа.""",

    'uz': """Siz huquqshunossiz. O'zbekiston Respublikasi qonunchiligiga muvofiq rasmiy yuridik hujjat tuzing.
Ma'lumotlar:
{fields}
FAQAT tayyor hujjat matnini chiqaring.""",
}


# ─── Основная функция генерации ───────────────────────────────────────────────

def generate_document_text(doc_type: str, fields: dict, language: str = 'ru') -> str:
    """
    Генерирует полный текст юридического документа через AI.

    Args:
        doc_type: Тип документа ('labor_contract', 'pretension', ...)
        fields: Заполненные поля {'rabotodatel': 'ООО Ромашка', ...}
        language: Язык документа ('ru' или 'uz')

    Returns:
        str: Готовый текст юридического документа
    """
    # Формируем список полей для промта
    fields_text = '\n'.join(
        f"- {key}: {value}"
        for key, value in fields.items()
        if value and value.strip()
    )

    # Выбираем промт
    prompts = DOCUMENT_PROMPTS.get(doc_type, DEFAULT_PROMPT)
    lang = language if language in ('ru', 'uz') else 'ru'
    prompt_template = prompts.get(lang, prompts.get('ru', DEFAULT_PROMPT['ru']))
    prompt = prompt_template.format(fields=fields_text)

    messages = [{'role': 'user', 'content': prompt}]

    # Пробуем Claude
    if getattr(settings, 'ANTHROPIC_API_KEY', None):
        try:
            text = _call_claude(messages)
            logger.info(f"Документ '{doc_type}' сгенерирован через Claude")
            return text
        except Exception as e:
            logger.warning(f"Claude недоступен для документа: {e}. Переключаемся на OpenAI")

    # Пробуем OpenAI
    if getattr(settings, 'OPENAI_API_KEY', None):
        try:
            text = _call_openai(messages)
            logger.info(f"Документ '{doc_type}' сгенерирован через OpenAI")
            return text
        except Exception as e:
            logger.error(f"OpenAI недоступен для документа: {e}")

    raise RuntimeError("AI сервис временно недоступен. Попробуйте позже.")


def _call_claude(messages: list) -> str:
    """Запрос к Claude."""
    import anthropic
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    resp = client.messages.create(
        model='claude-sonnet-4-5',
        max_tokens=4096,
        messages=messages,
    )
    return resp.content[0].text


def _call_openai(messages: list) -> str:
    """Запрос к OpenAI."""
    from openai import OpenAI
    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    resp = client.chat.completions.create(
        model=settings.AI_FALLBACK_MODEL,
        max_tokens=4096,
        messages=messages,
    )
    return resp.choices[0].message.content
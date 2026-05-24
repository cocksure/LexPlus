"""
11 ta shartnoma uchun o'zbek tilidagi shablonlar qo'shadi.
Foydalanish: python manage.py add_uz_templates
"""
from django.core.management.base import BaseCommand
from apps.documents.models import DocumentTemplate

UZ_TEMPLATES = {

    # ── 1. Tovar yetkazib berish shartnomasi ──────────────────────────
    'supply_contract': """TOVAR YETKAZIB BERISH SHARTNOMASI

Yetkazib beruvchi: {{postavshik}}, bir tomondan, va
Xaridor: {{pokupatel}}, ikkinchi tomondan, ushbu Shartnomani tuzdilar.

1. SHARTNOMA PREDMETI
1.1. Yetkazib beruvchi Xaridorga quyidagi tovarni yetkazib berishni majburiyat oladi.
Tovar: {{tovar}}
Umumiy qiymati: {{obshaya_summa}} so'm

2. YETKAZIB BERISH SHARTLARI
2.1. Yetkazib berish sanasi: {{data_postavki}}
2.2. Yetkazib berish manzili: {{adres_postavki}}

3. TO'LOV SHARTLARI
3.1. To'lov shartlari: {{usloviya_oplaty}}
3.2. To'lov O'zbekiston Respublikasi milliy valyutasida amalga oshiriladi.

4. TOMONLARNING JAVOBGARLIGI
4.1. Tovarni o'z vaqtida yetkazib bermaslik yoki to'lovni kechiktirish uchun tomonlar
     amal qiluvchi qonunchilikka muvofiq javobgar bo'ladilar.
4.2. Mojaro va kelishmovchiliklar muzokara yo'li bilan hal etiladi,
     kelishilmasa — sud tartibida.

5. YAKUNDA
Ushbu shartnoma 2 (ikki) nusxada tuzilgan, har bir nusxa teng yuridik kuchga ega.

YETKAZIB BERUVCHI:               XARIDOR:
{{postavshik}}                   {{pokupatel}}

______________________           ______________________
""",

    # ── 2. Reklama tarqatish shartnomasi ─────────────────────────────
    'advertising_c': """REKLAMA TARQATISH SHARTNOMASI

{{shahar}} shahri                                          «{{doc_sana}}»

Buyurtmachi: {{tomon1_fio}}, manzil: {{tomon1_adres}},
pasport: {{tomon1_pasport}}, bundan buyon «Buyurtmachi» deb yuritiladi, bir tomondan, va
Ijrochi: {{tomon2_fio}}, manzil: {{tomon2_adres}},
pasport: {{tomon2_pasport}}, bundan buyon «Ijrochi» deb yuritiladi, ikkinchi tomondan,
ushbu Shartnomani tuzdilar:

1. SHARTNOMA PREDMETI
1.1. Ijrochi Buyurtmachi topshirig'iga ko'ra reklama materiallarini tarqatish
     xizmatini ko'rsatadi.
1.2. Xizmat ko'rsatish shartlari: {{shartlar}}

2. NARXI VA TO'LOV
2.1. Xizmatlar uchun haq: {{summa}} so'm
2.2. To'lov taraflar kelishgan tartibda amalga oshiriladi.

3. TOMONLARNING MAJBURIYATLARI
3.1. Ijrochi: belgilangan muddat va sifatda reklama xizmatini ko'rsatadi.
3.2. Buyurtmachi: xizmatni qabul qilib oladi va haqini to'laydi.

4. JAVOBGARLIK
4.1. Majburiyatlarni buzganlik uchun tomonlar O'zbekiston Respublikasi
     qonunchiligiga muvofiq javobgar bo'ladilar.

5. YAKUNIY QOIDALAR
Shartnoma 2 nusxada tuzilgan, har biri teng yuridik kuchga ega.

BUYURTMACHI:                     IJROCHI:
{{tomon1_fio}}                   {{tomon2_fio}}
{{tomon1_adres}}                 {{tomon2_adres}}

______________________           ______________________
""",

    # ── 3. Kontraktatsiya shartnomasi ─────────────────────────────────
    'contracting_c': """KONTRAKTATSIYA SHARTNOMASI

{{shahar}} shahri                                          «{{doc_sana}}»

Tayyorlovchi: {{tomon1_fio}}, manzil: {{tomon1_adres}},
pasport: {{tomon1_pasport}}, bundan buyon «Tayyorlovchi» deb yuritiladi, bir tomondan, va
Ishlab chiqaruvchi: {{tomon2_fio}}, manzil: {{tomon2_adres}},
pasport: {{tomon2_pasport}}, bundan buyon «Ishlab chiqaruvchi» deb yuritiladi,
ikkinchi tomondan, ushbu Shartnomani tuzdilar:

1. SHARTNOMA PREDMETI
1.1. Ishlab chiqaruvchi Tayyorlovchining buyurtmasiga ko'ra qishloq xo'jaligi mahsulotlarini
     yetishtirib, topshirishni majburiyat oladi.
1.2. Mahsulot hajmi va narxi: {{shartlar}}

2. NARXI VA TO'LOV
2.1. Mahsulotlar qiymati: {{summa}} so'm
2.2. To'lov shartlari: taraflar kelishgan tartibda.

3. TOMONLARNING MAJBURIYATLARI
3.1. Ishlab chiqaruvchi: belgilangan sifat va miqdorda mahsulot yetkazib beradi.
3.2. Tayyorlovchi: mahsulotni qabul qiladi va haqini to'laydi.

4. JAVOBGARLIK
4.1. Majburiyatlarni buzganlik uchun tomonlar O'zbekiston Respublikasi
     qonunchiligiga muvofiq javobgar bo'ladilar.

5. YAKUNIY QOIDALAR
Shartnoma 2 nusxada tuzilgan, har biri teng yuridik kuchga ega.

TAYYORLOVCHI:                    ISHLAB CHIQARUVCHI:
{{tomon1_fio}}                   {{tomon2_fio}}
{{tomon1_adres}}                 {{tomon2_adres}}

______________________           ______________________
""",

    # ── 4. Qarzni o'tkazish bitimi ───────────────────────────────────
    'debt_transfer': """QARZNI O'TKAZISH BITIMI

{{shahar}} shahri                                          «{{doc_sana}}»

Dastlabki qarzdor: {{tomon1_fio}}, manzil: {{tomon1_adres}},
pasport: {{tomon1_pasport}}, bundan buyon «1-tomon» deb yuritiladi, bir tomondan, va
Yangi qarzdor: {{tomon2_fio}}, manzil: {{tomon2_adres}},
pasport: {{tomon2_pasport}}, bundan buyon «2-tomon» deb yuritiladi, ikkinchi tomondan,
ushbu Bitimni tuzdilar:

1. BITIM PREDMETI
1.1. 1-tomon o'zining qarz majburiyatlarini 2-tomonga o'tkazadi.
1.2. Qarz miqdori: {{summa}} so'm
1.3. O'tkazish shartlari va muddatlari: {{shartlar}}

2. TOMONLARNING MAJBURIYATLARI
2.1. 2-tomon kreditor oldidagi barcha majburiyatlarni to'liq o'z zimmasiga oladi.
2.2. 1-tomon zarur hujjatlarni 2-tomonga topshiradi.
2.3. Kreditor ushbu bitimga rozilik bergan.

3. JAVOBGARLIK
3.1. Qarz majburiyatini buzganlik uchun 2-tomon qonunchilikka muvofiq javobgar bo'ladi.

4. YAKUNIY QOIDALAR
Ushbu bitim 3 (uch) nusxada tuzilgan, har biri teng yuridik kuchga ega.

1-TOMON:                         2-TOMON:
{{tomon1_fio}}                   {{tomon2_fio}}
{{tomon1_adres}}                 {{tomon2_adres}}

______________________           ______________________
""",

    # ── 5. Mehnat shartnomasini bekor qilish (malakasizlik) ──────────
    'term_incompetent': """O'ZBEKISTON RESPUBLIKASI
{{tashkilot_nomi}}

B U Y R U Q
№ ___

{{shahar}} shahri                                          «{{doc_sana}}»

«Mehnat shartnomasini xodimning lavozimiga
nomuvofiqligini attestatsiya orqali aniqlanganligi sababli bekor qilish to'g'risida»

O'zbekiston Respublikasi Mehnat kodeksining 100-moddasiga muvofiq,

B U Y U R A M A N:

1. {{xodim_fio}} — {{lavozim}} lavozimidagi xodim bilan mehnat shartnomasi
   «{{doc_sana}}» sanadan boshlab bekor qilinsin.

2. Xodimni mehnat daftarchasiga tegishli yozuv bilan «{{doc_sana}}» sanagacha
   xabardor qilinsin.

3. Xodimga tegishli barcha to'lovlar (ishdan bo'shatish nafaqasi, foydalanilmagan
   ta'til kompensatsiyasi) Mehnat kodeksiga muvofiq amalga oshirilsin.

4. Ushbu buyruqning ijrosini kadrlar bo'limi zimmasiga yuklansin.

Asosi: {{sabab}}

Rahbar: {{rahbar_fio}}

_________________________
M.O.

Buyruq bilan tanishdim:
{{xodim_fio}} _________________ «{{doc_sana}}»
""",

    # ── 6. Rieltorlik shartnomasi ─────────────────────────────────────
    'realtor_contract': """RIELTORLIK XIZMATLARI SHARTNOMASI

{{shahar}} shahri                                          «{{doc_sana}}»

Mijoz: {{tomon1_fio}}, manzil: {{tomon1_adres}},
pasport: {{tomon1_pasport}}, bundan buyon «Mijoz» deb yuritiladi, bir tomondan, va
Rieltor: {{tomon2_fio}}, manzil: {{tomon2_adres}},
pasport: {{tomon2_pasport}}, bundan buyon «Rieltor» deb yuritiladi, ikkinchi tomondan,
ushbu Shartnomani tuzdilar:

1. SHARTNOMA PREDMETI
1.1. Rieltor Mijozga quyidagi ko'chmas mulkni sotish/sotib olish bo'yicha
     vositachilik xizmatlarini ko'rsatadi:
Mulk tavsifi: {{mulk_tavsifi}}
Manzil: {{mulk_manzil}}

2. XIZMAT HAQI
2.1. Rieltorlik xizmati uchun haq: {{summa}} so'm
2.2. Xizmat haqi bitim muvaffaqiyatli yakunlangandan so'ng to'lanadi.

3. TOMONLARNING MAJBURIYATLARI
3.1. Rieltor: mulkni samarali reklama qiladi, potentsial xaridorlar bilan
     muzokaralar olib boradi va barcha kerakli hujjatlarni tayyorlashda yordam beradi.
3.2. Mijoz: zarur hujjatlarni taqdim etadi, mulkni ko'rsatishga imkon beradi
     va shartnoma shartlariga rioya qiladi.

4. JAVOBGARLIK
4.1. Shartnoma shartlarini buzganlik uchun tomonlar O'zbekiston Respublikasi
     qonunchiligiga muvofiq javobgar bo'ladilar.

5. YAKUNIY QOIDALAR
Shartnoma 2 nusxada tuzilgan, har biri teng yuridik kuchga ega.

MIJOZ:                           RIELTOR:
{{tomon1_fio}}                   {{tomon2_fio}}
{{tomon1_adres}}                 {{tomon2_adres}}

______________________           ______________________
""",

    # ── 7. Umrbod ta'minlash shartnomasi ─────────────────────────────
    'lifetime_maint': """UMRBOD TA'MINLASH SHARTNOMASI

{{shahar}} shahri                                          «{{doc_sana}}»

Oluvchi: {{tomon1_fio}}, manzil: {{tomon1_adres}},
pasport: {{tomon1_pasport}}, bundan buyon «Oluvchi» deb yuritiladi, bir tomondan, va
To'lovchi: {{tomon2_fio}}, manzil: {{tomon2_adres}},
pasport: {{tomon2_pasport}}, bundan buyon «To'lovchi» deb yuritiladi, ikkinchi tomondan,
ushbu Shartnomani tuzdilar:

1. SHARTNOMA PREDMETI
1.1. Oluvchi To'lovchiga quyidagi ko'chmas mulkni beradi:
Mulk: {{mulk_tavsifi}}
Manzil: {{mulk_manzil}}
1.2. To'lovchi esa Oluvchini umrbod moddiy jihatdan ta'minlash majburiyatini oladi.

2. TA'MINLASH SHARTLARI
2.1. Oylik ta'minlash miqdori: {{summa}} so'm
2.2. Ta'minlash pul shaklida yoki natura shaklida (oziq-ovqat, dori-darmon,
     tibbiy xizmat, maishiy yordam) ko'rsatilishi mumkin.
2.3. To'lovchi Oluvchining munosib yashash sharoitlarini ta'minlashi shart.

3. MULKNI O'TKAZISH
3.1. Mulk hujjatlar rasmiylashtirilgandan so'ng To'lovchi foydasiga o'tkaziladi.
3.2. To'lovchi Oluvchining hayoti davomida mulkni uchinchi shaxslarga
     o'tkazishga haqli emas.

4. SHARTNOMANI BEKOR QILISH
4.1. Agar To'lovchi o'z majburiyatlarini bajarmasа, Oluvchi sudga murojaat etib,
     shartnomani bekor qilish va mulkni qaytarib olish huquqiga ega.

5. YAKUNIY QOIDALAR
Shartnoma 2 nusxada tuzilgan, har biri teng yuridik kuchga ega.

OLUVCHI:                         TO'LOVCHI:
{{tomon1_fio}}                   {{tomon2_fio}}
{{tomon1_adres}}                 {{tomon2_adres}}

______________________           ______________________
""",

    # ── 8. Ulush asosida qurilishda ishtirok shartnomasi ─────────────
    'share_construct': """ULUSH ASOSIDA QURILISHDA ISHTIROK SHARTNOMASI

{{shahar}} shahri                                          «{{doc_sana}}»

Quruvchi: {{tomon1_fio}}, manzil: {{tomon1_adres}},
pasport: {{tomon1_pasport}}, bundan buyon «Quruvchi» deb yuritiladi, bir tomondan, va
Ulush egasi: {{tomon2_fio}}, manzil: {{tomon2_adres}},
pasport: {{tomon2_pasport}}, bundan buyon «Ulush egasi» deb yuritiladi, ikkinchi tomondan,
ushbu Shartnomani tuzdilar:

1. SHARTNOMA PREDMETI
1.1. Ushbu shartnoma asosida Quruvchi Ulush egasini qurilish loyihasida
     ishtirok etishga jalb qiladi.
Loyiha tavsifi: {{mulk_tavsifi}}
Qurilish manzili: {{mulk_manzil}}

2. ULUSH HAQI
2.1. Ulush egasi qurilish moliyalashtirishda ishtirok etish uchun to'laydi: {{summa}} so'm
2.2. To'lov jadvali: taraflar alohida kelishadi.

3. TOMONLARNING MAJBURIYATLARI
3.1. Quruvchi: qurilishni O'zbekiston Respublikasi qonunchiligiga muvofiq
     sifatli va o'z vaqtida yakunlaydi, Ulush egasiga hissasiga mos
     ko'chmas mulkni topshiradi.
3.2. Ulush egasi: to'lovlarni belgilangan muddatda amalga oshiradi va
     qurilishga aralashuvdan tiyiladi.

4. MULKNI TOPSHIRISH
4.1. Qurilish yakunlangandan so'ng Ulush egasiga uning ulushiga mos mulk topshiriladi.
4.2. Mulk davlat ro'yxatidan o'tkaziladi va O'zbekiston Respublikasi
     qonunchiligiga muvofiq rasmiylashtiriladi.

5. YAKUNIY QOIDALAR
Shartnoma 2 nusxada tuzilgan, har biri teng yuridik kuchga ega.

QURUVCHI:                        ULUSH EGASI:
{{tomon1_fio}}                   {{tomon2_fio}}
{{tomon1_adres}}                 {{tomon2_adres}}

______________________           ______________________
""",

    # ── 9. Yo'lovchi tashish shartnomasi ─────────────────────────────
    'passenger_transport': """YO'LOVCHI TASHISH SHARTNOMASI

{{shahar}} shahri                                          «{{doc_sana}}»

Tashuvchi: {{tomon1_fio}}, manzil: {{tomon1_adres}},
pasport: {{tomon1_pasport}}, bundan buyon «Tashuvchi» deb yuritiladi, bir tomondan, va
Buyurtmachi: {{tomon2_fio}}, manzil: {{tomon2_adres}},
pasport: {{tomon2_pasport}}, bundan buyon «Buyurtmachi» deb yuritiladi, ikkinchi tomondan,
ushbu Shartnomani tuzdilar:

1. SHARTNOMA PREDMETI
1.1. Tashuvchi Buyurtmachiga yo'lovchilarni avtomobil bilan tashish
     xizmatini ko'rsatadi.
1.2. Marshrutlar va tashish shartlari: {{shartlar}}

2. XIZMAT HAQI
2.1. Tashish xizmati uchun haq: {{summa}} so'm
2.2. To'lov taraflar kelishgan tartibda amalga oshiriladi.

3. TOMONLARNING MAJBURIYATLARI
3.1. Tashuvchi: yo'lovchilarni belgilangan marshrutlar bo'yicha xavfsiz
     va o'z vaqtida yetkazib beradi; texnik jihatdan mos keladigan
     transport vositasini taqdim etadi.
3.2. Buyurtmachi: xizmat haqini o'z vaqtida to'laydi, transport tartib-qoidalariga
     rioya qiladi va yo'lovchilarga javobgar bo'ladi.

4. JAVOBGARLIK
4.1. Yo'lovchilarning xavfsizligi uchun Tashuvchi javobgar.
4.2. Kechiktirilgan to'lovlar uchun Buyurtmachi belgilangan miqdorda kechiktirish
     uchun to'lov to'laydi.

5. YAKUNIY QOIDALAR
Shartnoma 2 nusxada tuzilgan, har biri teng yuridik kuchga ega.

TASHUVCHI:                       BUYURTMACHI:
{{tomon1_fio}}                   {{tomon2_fio}}
{{tomon1_adres}}                 {{tomon2_adres}}

______________________           ______________________
""",

    # ── 10. Bajarilgan ishlar dalolatnomasi ──────────────────────────
    'work_completion_act': """BAJARILGAN ISHLAR DALOLATNOMASI

Dalolatnoma sanasi: {{data_akta}}

Buyurtmachi: {{zakazchik}}, bir tomondan, va
Pudratchi (Ijrochi): {{ispolnitel}}, ikkinchi tomondan,
ushbu Dalolatnomani tuzdilar.

Asos hujjati: {{osnovaniye}}

1. BAJARILGAN ISHLAR RO'YXATI
{{perechen_rabot}}

2. ISHLAR QIYMATI
Bajarilgan ishlarning umumiy qiymati: {{stoimost}} so'm

3. BUYURTMACHINING XULOSASI
Buyurtmachi bajarilgan ishlarni ko'rib chiqdi va quyidagilarni tasdiqlaydi:
— Ishlar belgilangan texnik talablar va shartnoma shartlariga muvofiq bajarilgan;
— Sifat bo'yicha da'vo va e'tirozlar yo'q;
— Ishlar to'liq va so'zsiz qabul qilindi.

4. TO'LOV
To'lov shartnomada kelishilgan tartib va muddatlarda amalga oshiriladi.

BUYURTMACHI:                     PUDRATCHI (IJROCHI):
{{zakazchik}}                    {{ispolnitel}}

______________________           ______________________
""",

    # ── 11. Maxfiylik shartnomasi (NDA) ──────────────────────────────
    'nda': """MAXFIYLIK SHARTNOMASI
(Konfidensiallik to'g'risidagi bitim)

«{{data}}»

{{storona1}} (bundan buyon «1-tomon»), va
{{storona2}} (bundan buyon «2-tomon»),
birga «Tomonlar» deb yuritiladi,
ushbu Maxfiylik shartnomasi (bundan buyon «Shartnoma»)ni tuzdilar.

1. SHARTNOMA PREDMETI
1.1. Tomonlar ushbu Shartnoma doirasida quyidagi ma'lumotlar maxfiy hisoblanadi:
{{predmet_nda}}
1.2. Maxfiy ma'lumotlar uchinchi shaxslarga oshkor qilinmaydi, nusxa ko'chirilmaydi
     yoki ruxsatsiz foydalanilmaydi.

2. MAXFIYLIK MUDDATI
2.1. Ushbu Shartnoma muddati: {{srok}}
2.2. Shartnoma muddati tugagandan so'ng ham maxfiy ma'lumotlar
     sirini saqlash majburiyati saqlanib qoladi.

3. ISTISNOLAR
3.1. Quyidagi hollarda ma'lumotlar maxfiy hisoblanmaydi:
— ma'lumot umumiy foydalanish uchun ochiq bo'lsa;
— tomonning aybisiz ommaga ma'lum bo'lib qolgan bo'lsa;
— davlat organlari qonuniy talabi asosida oshkor qilinsa.

4. SANKSIYALAR
4.1. Maxfiylik majburiyatini buzganlik uchun javobgarlik: {{sankcii}}
4.2. Yetkazilgan zararning to'liq miqdori talab qilinishi mumkin.

5. UMUMIY QOIDALAR
5.1. Ushbu Shartnoma O'zbekiston Respublikasi qonunchiligiga muvofiq tuzilgan.
5.2. Mojaro va kelishmovchiliklar muzokara yo'li bilan hal etiladi;
     kelishilmasa — vakolatli sud orqali.
5.3. Shartnoma 2 nusxada tuzilgan, har biri teng yuridik kuchga ega.

1-TOMON:                         2-TOMON:
{{storona1}}                     {{storona2}}

______________________           ______________________
""",
}


class Command(BaseCommand):
    help = "11 ta shartnoma uchun o'zbek tilidagi shablonlar qo'shadi"

    def handle(self, *args, **options):
        updated = 0
        skipped = 0

        for doc_type, uz_text in UZ_TEMPLATES.items():
            try:
                t = DocumentTemplate.objects.get(doc_type=doc_type)
                t.template_content_uz = uz_text.strip()
                t.save(update_fields=['template_content_uz'])
                self.stdout.write(self.style.SUCCESS(f"  ✅ {doc_type}"))
                updated += 1
            except DocumentTemplate.DoesNotExist:
                self.stdout.write(self.style.WARNING(f"  ⚠️  {doc_type} — topilmadi, o'tkazildi"))
                skipped += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"  ❌ {doc_type}: {e}"))
                skipped += 1

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            f"✅ Tugadi! Yangilandi: {updated}, O'tkazildi: {skipped}"
        ))
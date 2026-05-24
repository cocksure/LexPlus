"""
Sud hujjatlari uchun o'zbek tilidagi shablonlar (35 ta).
python manage.py add_uz_court_templates
"""
from django.core.management.base import BaseCommand
from apps.documents.models import DocumentTemplate


# ── Mehnat nizolari helper (11 ta maydon) ──────────────────────────────────
def _labor(title_uz, voqea_uz, talab_uz):
    return f"""{{{{sud}}}}

MEHNAT NIZOSI BO'YICHA DA'VO ARIZASI

«{{{{doc_sana}}}}»

Da'vogar:  {{{{istec_fio}}}}, manzil: {{{{istec_adres}}}}, tel.: {{{{istec_tel}}}}
Javobgar:  {{{{javobgar_fio}}}}, manzil: {{{{javobgar_adres}}}}
Tashkilot: {{{{ish_nomi}}}}

DA'VO PREDMETI: {title_uz}
Talab miqdori: {{{{summa}}}} so'm
Ishlagan muddat: {{{{ish_muddati}}}}

VOQEALAR BAYONI:
{{{{voqea}}}}

{voqea_uz}

HUQUQIY ASOS:
O'zbekiston Respublikasi Mehnat kodeksiga muvofiq xodimlarning mehnat huquqlari
himoyalanadi. Ish beruvchining qonun talablarini bajarmasligi me'yoriy-huquqiy
aktlarda belgilangan javobgarlikka sabab bo'ladi.

ILTIMOS:

{talab_uz}

Da'vogar: {{{{istec_fio}}}}

_______________________
«{{{{doc_sana}}}}»"""


# ── Oilaviy va zarar da'volari helper (9 ta maydon) ───────────────────────
def _general(title_uz, voqea_uz, talab_uz):
    return f"""{{{{sud}}}}

DA'VO ARIZASI

«{{{{doc_sana}}}}»

Da'vogar:  {{{{istec_fio}}}}, manzil: {{{{istec_adres}}}}, tel.: {{{{istec_tel}}}}
Javobgar:  {{{{javobgar_fio}}}}, manzil: {{{{javobgar_adres}}}}

DA'VO PREDMETI: {title_uz}
Talab miqdori: {{{{summa}}}} so'm

VOQEALAR BAYONI:
{{{{voqea}}}}

{voqea_uz}

HUQUQIY ASOS:
O'zbekiston Respublikasi Fuqarolik kodeksiga muvofiq.

ILTIMOS:

{talab_uz}

Da'vogar: {{{{istec_fio}}}}

_______________________
«{{{{doc_sana}}}}»"""


# ── Sud arizalari helper (7 ta maydon) ────────────────────────────────────
def _court_app(title_uz, mohiyat_uz):
    return f"""{{{{sud}}}}

ARIZA

Ish raqami: {{{{ish_nomeri}}}}                         «{{{{doc_sana}}}}»

Ariza beruvchi: {{{{ariza_fio}}}},
manzil: {{{{ariza_adres}}}}, tel.: {{{{ariza_tel}}}}

ARIZA PREDMETI: {title_uz}

ARIZA MOHIYATI:
{{{{talab}}}}

{mohiyat_uz}

HUQUQIY ASOS:
O'zbekiston Respublikasi Fuqarolik protsessual kodeksi va amal qiluvchi
qonunchilik normalari.

ILTIMOS:
Ariza qoniqtirilsin.

Ariza beruvchi: {{{{ariza_fio}}}}

_______________________
«{{{{doc_sana}}}}»"""


# ── Shikoyat va apellyatsiya helper (9 ta maydon) ─────────────────────────
def _appeal(title_uz, asos_uz, talab_uz):
    return f"""{{{{sud}}}}

SHIKOYAT

Ish raqami: {{{{ish_nomeri}}}}                         «{{{{doc_sana}}}}»

Shikoyatchi: {{{{shikoyatchi_fio}}}},
manzil: {{{{shikoyatchi_adres}}}}, tel.: {{{{shikoyatchi_tel}}}}

SHIKOYAT PREDMETI: {title_uz}
Shikoyat etilayotgan qaror sanasi: {{{{qaror_sana}}}}

SHIKOYAT ASOSLARI:
{{{{sabab}}}}

{asos_uz}

TALABLAR:
{{{{talab}}}}

{talab_uz}

HUQUQIY ASOS:
O'zbekiston Respublikasi Fuqarolik protsessual kodeksi.

ILTIMOS:

Shikoyatchi: {{{{shikoyatchi_fio}}}}

_______________________
«{{{{doc_sana}}}}»"""


# ═══════════════════════════════════════════════════════════════════════════
UZ_TEMPLATES = {

    # ═══ MEHNAT NIZOLARI (10 ta) ════════════════════════════════════════════

    'salary_claim': _labor(
        "Asossiz ushlab qolingan ish haqi miqdorini undirib berish.",
        "Javobgar xodimga belgilangan ish haqini to'liq yoki qisman to'lamagan. "
        "Mehnat kodeksining 153-155-moddalari bo'yicha ish haqini to'lash majburiy.",
        "1. Javobgardan {{summa}} so'm miqdoridagi ish haqini undirib berish;\n"
        "2. Kechiktirilgan har bir kun uchun Mehnat kodeksiga muvofiq kompensatsiya;"
        "\n3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'salary_employer_err': _labor(
        "Ish beruvchi hisob-kitob xatosi oqibatida yetkazilgan zararni undirib berish.",
        "Ish beruvchi hisob-kitob noto'g'ri amalga oshirilganligi sababli xodimga "
        "belgilangan summani to'lamagan yoki kam to'lagan.",
        "1. Javobgardan {{summa}} so'm miqdorida to'liq hisob-kitob qilinsin;\n"
        "2. Ish beruvchi tomonidan yo'l qo'yilgan hisob-kitob xatosi bartaraf etilsin;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'salary_unpaid': _labor(
        "To'lanmagan ish haqini (muhim sabab bo'lmagan holda) undirib berish.",
        "Ish beruvchi o'z zimmasidagi ish haqi to'lash majburiyatini asossiz ravishda "
        "bajarmoqchi emas. Mehnat kodeksining 153-moddasiga muvofiq ish haqi to'lash "
        "ish beruvchining asosiy majburiyati hisoblanadi.",
        "1. Javobgardan {{summa}} so'm miqdorida to'lanmagan ish haqini undirib berish;\n"
        "2. Kechiktirishning har kuni uchun kompensatsiya;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'salary_delay_comp': _labor(
        "Ish haqini kechiktirganlik uchun kompensatsiya undirib berish.",
        "Javobgar ish haqini belgilangan muddatda to'lamagan. Mehnat kodeksining "
        "154-moddasiga muvofiq kechiktirilgan ish haqi uchun kompensatsiya to'lanadi.",
        "1. Javobgardan {{summa}} so'm miqdoridagi ish haqini undirib berish;\n"
        "2. Kechiktirishning har kuni uchun Mehnat kodeksiga muvofiq kompensatsiya;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'salary_holiday': _labor(
        "Bayram va dam olish kunlaridagi ish haqini to'lash (oshirilgan stavka).",
        "Xodim bayram va dam olish kunlarida ishlagan, lekin javobgar oshirilgan "
        "stavkada haq to'lamagan. Mehnat kodeksining 157-moddasiga muvofiq bunday "
        "kunlar uchun kamida ikki baravar haq to'lanadi.",
        "1. Javobgardan {{summa}} so'm miqdorida bayram kuni haqini undirib berish;\n"
        "2. Mehnat kodeksiga muvofiq oshirilgan stavkada to'lash;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'bonus_claim': _labor(
        "Mukofotpul (bonus) miqdorini undirib berish.",
        "Javobgar tomonidan va'da qilingan yoki mehnat shartnomasi bilan belgilangan "
        "mukofotpul to'lanmagan. Mahkamaviy hujjatlarda va mehnat shartnomasida "
        "ko'rsatilgan mukofot to'lanishi majburiy.",
        "1. Javobgardan {{summa}} so'm miqdoridagi mukofotpulni undirib berish;\n"
        "2. Kechiktirishning har kuni uchun qonuniy kompensatsiya;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'vacation_comp': _labor(
        "Foydalanilmagan ta'til uchun pul kompensatsiyasini undirib berish.",
        "Xodim ishdan bo'shatilganda yoki ta'til davomida foydalanilmagan kunlar uchun "
        "pul kompensatsiyasi to'lanmagan. Mehnat kodeksining 138-moddasiga muvofiq "
        "foydalanilmagan ta'til uchun kompensatsiya to'lash majburiy.",
        "1. Javobgardan {{summa}} so'm miqdorida ta'til kompensatsiyasini undirib berish;\n"
        "2. Qonuniy kompensatsiya miqdorini hisoblash;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'salary_all': _labor(
        "Barcha pul talablarini (ish haqi, mukofot, kompensatsiya) undirib berish.",
        "Xodim ish beruvchidan bir qator pul talablarini taqdim etmoqda: ish haqi, "
        "mukofotpullar, kechiktirishdan kompensatsiya, foydalanilmagan ta'til uchun "
        "to'lov. Barchasi Mehnat kodeksiga muvofiq hisoblanadi.",
        "1. Javobgardan {{summa}} so'm miqdorida barcha pul talablarini undirib berish;\n"
        "2. Har bir talab bo'yicha alohida hisob-kitob amalga oshirilsin;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'workbook_delay': _labor(
        "Mehnat daftarchasini berish kechiktirilganlik uchun zararni undirib berish.",
        "Xodim ishdan bo'shatilgandan so'ng javobgar belgilangan muddatda mehnat "
        "daftarchasini bermagan. Mehnat kodeksining 105-moddasiga muvofiq ishdan "
        "bo'shash kunidan boshlab uch ish kuni ichida daftarcha berilishi shart.",
        "1. Javobgardan {{summa}} so'm miqdorida zararni undirib berish;\n"
        "2. Mehnat daftarchasini darhol topshirish majburiyatini yuklasin;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'work_injury_claim': _labor(
        "Ishlab chiqarishdagi shikast yoki kasb kasalligi sababli zararni undirib berish.",
        "Xodim ish joyida baxtsiz hodisa yoki kasb kasalligi tufayli salomatligiga "
        "zarar ko'rgan. Ish beruvchi xavfsiz mehnat sharoitlarini ta'minlamagan va "
        "Mehnat kodeksining 220-231-moddalari bo'yicha javobgar hisoblanadi.",
        "1. Javobgardan {{summa}} so'm miqdorida moddiy zararni undirib berish;\n"
        "2. Davolash, reabilitatsiya va boshqa xarajatlarni qoplash;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    # ═══ OILAVIY ISHLAR (4 ta) ══════════════════════════════════════════════

    'alimony_penalty': _general(
        "Aliment to'lashni kechiktirganligi uchun jarimani undirib berish.",
        "Javobgar sudning alimentlar to'g'risidagi qaroriga rioya qilmagan va "
        "to'lovlarni muntazam kechiktirgan. Oila kodeksining 113-moddasiga muvofiq "
        "kechiktirilgan to'lovlar uchun jarima undiriladi.",
        "1. Javobgardan {{summa}} so'm miqdorida jarima undirib berish;\n"
        "2. Aliment to'lovlarini muntazam amalga oshirishni ta'minlasin;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'child_upbringing': _general(
        "Farzand tarbiyasi masalasida qaror qabul qilinsin.",
        "Tomonlar farzand yashash joyi va tarbiyasi borasida kelisha olmasmoqda. "
        "Farzandning manfaatlari birinchi o'rinda bo'lishi lozim. Oila kodeksining "
        "tegishli moddalari asosida sud hal etishi zarur.",
        "1. Farzandning yashash joyi belgilansin;\n"
        "2. Ko'rishish tartibi belgilansin;\n"
        "3. Alimentlar to'g'risida qaror qabul qilinsin.\n"
        "4. Masala farzandning manfaatlarini ko'zlab hal etilsin."
    ),

    'divorce_claim': _general(
        "Nikohni bekor qilish to'g'risida.",
        "Tomonlar o'rtasida nikoh munosabatlarini davom ettirish imkoni yo'q. "
        "Oila kodeksining 40-moddasiga muvofiq sudda ajrashish mumkin.",
        "1. {{istec_fio}} va {{javobgar_fio}} o'rtasidagi nikoh bekor qilinsin;\n"
        "2. Agar farzandlar bo'lsa, ular yashash joyi va alimentlar masalasi hal etilsin;\n"
        "3. Mulk bo'linish masalasi ko'rib chiqilsin."
    ),

    'alimony_claim': _general(
        "Voyaga etmagan farzand uchun alimentlar undirib berish.",
        "Javobgar voyaga etmagan farzand uchun alimentlar to'lashni rad etmoqda yoki "
        "to'lamaydi. Oila kodeksining 98-110-moddalari bo'yicha alimentlar to'lash "
        "ota-onaning majburiyatidir.",
        "1. Javobgardan har oyda {{summa}} so'm miqdorida aliment undirish;\n"
        "2. To'lovlar farzand voyaga yetguncha davom etsin;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    # ═══ ZARAR UNDIRISH (3 ta) ══════════════════════════════════════════════

    'rent_debt_claim': _general(
        "Ijara qarzini va yetkazilgan zararni undirib berish.",
        "Javobgar ijara shartnomasi bo'yicha ijara haqi to'lamagan va ijaraga olingan "
        "mulkka zarar yetkazgan. Fuqarolik kodeksining 531-540-moddalari bo'yicha "
        "ijarador o'z majburiyatlarini bajarishi shart.",
        "1. Javobgardan {{summa}} so'm miqdorida ijara qarzini undirib berish;\n"
        "2. Mulkka yetkazilgan zararni qoplash;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'fire_damage_claim': _general(
        "Yong'in oqibatida yetkazilgan moddiy zararni undirib berish.",
        "Javobgarning aybli harakati (yoki harakatsizligi) natijasida yong'in sodir "
        "bo'lgan va da'vogarga moddiy zarar yetkazilgan. Fuqarolik kodeksining "
        "985-994-moddalari bo'yicha aybdor shaxs to'liq zararni qoplashi shart.",
        "1. Javobgardan {{summa}} so'm miqdorida moddiy zararni undirib berish;\n"
        "2. Ekspert baholamasiga muvofiq zarar miqdori belgilansin;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    'crime_damage_claim': _general(
        "Jinoiy harakat oqibatida yetkazilgan zararni undirib berish.",
        "Javobgar jinoiy harakati natijasida da'vogarga moddiy va ma'naviy zarar "
        "yetkazgan. O'zbekiston Respublikasi Jinoyat-protsessual kodeksiga muvofiq "
        "jinoiy ish bilan bir vaqtda fuqarolik da'vosi ham ko'rib chiqiladi.",
        "1. Javobgardan {{summa}} so'm miqdorida moddiy zararni undirib berish;\n"
        "2. Ma'naviy zararni ham qoplash;\n"
        "3. Sud xarajatlarini javobgar hisobidan qoplash."
    ),

    # ═══ SUD ARIZALARI (6 ta) ═══════════════════════════════════════════════

    'court_decision_cp': _court_app(
        "Sud qarorining nusxasini berish to'g'risida.",
        "Ish raqami: {{ish_nomeri}} bo'yicha chiqarilgan sud qarori nusxasi\n"
        "zarur bo'lib qoldi. Nusxa O'zbekiston Respublikasi qonunchiligiga\n"
        "muvofiq berilsin."
    ),

    'court_case_restore': _court_app(
        "O'tkazib yuborilgan protsessual muddatni tiklash to'g'risida.",
        "Ish raqami: {{ish_nomeri}} bo'yicha protsessual muddat ob'ektiv\n"
        "sabablarga ko'ra o'tkazib yuborilgan. Sabab uzrli bo'lganligi\n"
        "sababli muddat tiklansin."
    ),

    'claim_sec_change': _court_app(
        "Da'vo talabini o'zgartirish (qo'shimcha qilish) to'g'risida.",
        "Ish raqami: {{ish_nomeri}} bo'yicha ko'rib chiqilayotgan ishda da'vo\n"
        "talabi o'zgartirilsin yoki qo'shimcha da'vo qo'shilsin.\n"
        "O'zgartirishlar quyidagicha: {{talab}}"
    ),

    'proceedings_end': _court_app(
        "Ishni tugatish (sulh shartnomasi yoki da'vodan voz kechish) to'g'risida.",
        "Ish raqami: {{ish_nomeri}} bo'yicha da'vogar da'vodan voz kechadi\n"
        "yoki tomonlar sulh shartnomasiga kelishgan. Ish tugatilsin."
    ),

    'court_order_cancel': _court_app(
        "Sud buyrug'ini bekor qilish to'g'risida.",
        "Ish raqami: {{ish_nomeri}} bo'yicha chiqarilgan sud buyrug'i\n"
        "quyidagi asoslarda bekor qilinsin: {{talab}}"
    ),

    'court_order_dup': _court_app(
        "Sud buyrug'ining dublikatini berish to'g'risida.",
        "Ish raqami: {{ish_nomeri}} bo'yicha chiqarilgan sud buyrug'ining\n"
        "asl nusxasi yo'qolgan (shikastlangan). Dublikat berilsin."
    ),

    # ═══ SHIKOYAT VA APELLYATSIYA (11 ta) ════════════════════════════════════

    'cassation_civil': _appeal(
        "Fuqarolik ishi bo'yicha kassatsion shikoyat.",
        "Shikoyat etilayotgan qaror moddiy va protsessual huquq normalarini\n"
        "buzgan holda qabul qilingan.",
        "Shikoyat qondirilsin va {{qaror_sana}} sanali qaror bekor qilinsin."
    ),

    'appeal_economic': _appeal(
        "Iqtisodiy ish bo'yicha apellyatsion shikoyat.",
        "Birinchi instansiya sudi iqtisodiy mojaroni noto'g'ri hal etgan,\n"
        "dalillar to'liq baholanmagan.",
        "Apellyatsion shikoyat qondirilsin, birinchi instansiya qaroriga\n"
        "o'zgartirishlar kiritilsin yoki qaror bekor qilinsin."
    ),

    'cassation_economic': _appeal(
        "Iqtisodiy ish bo'yicha kassatsion shikoyat.",
        "Apellyatsion instansiya sudi ham ish holatlari va qo'llaniladigan\n"
        "qonun normalarini noto'g'ri baholagan.",
        "Kassatsion shikoyat qondirilsin va quyi instansiya qarorlari bekor qilinsin."
    ),

    'appeal_econ_2': _appeal(
        "Iqtisodiy ish bo'yicha ikkinchi apellyatsion shikoyat.",
        "Avvalgi apellyatsion qaror ham asossiz bo'lib, ish barcha holatlari\n"
        "to'liq o'rganilmagan.",
        "Shikoyat qondirilsin, ish qayta ko'rib chiqilsin."
    ),

    'appeal_fine': _appeal(
        "Ma'muriy jarima to'g'risidagi qarorga shikoyat.",
        "Jarima asossiz qo'llanilgan. Huquqbuzarlik yo'q yoki jarima\n"
        "miqdori qonun chegarasidan oshgan.",
        "Jarima to'g'risidagi qaror bekor qilinsin, jarima summasini\n"
        "qaytarib berish ko'rsatilsin."
    ),

    'cassation_deadline': _appeal(
        "Kassatsion muddatni tiklash to'g'risidagi ariza.",
        "Kassatsion shikoyat berish muddati ob'ektiv sabablarga ko'ra\n"
        "o'tkazib yuborilgan (kasallik, uzoq safar va h.k.).",
        "Kassatsion shikoyat berish muddati tiklansin va shikoyat ko'rib\n"
        "chiqilsin."
    ),

    'cassation_obj': _appeal(
        "Kassatsion shikoyatga e'tiroz.",
        "Shikoyatchi tomonidagi kassatsion shikoyat asossiz bo'lib, quyi\n"
        "instansiya sudlari qarorlari qonuniy va asosli qabul qilingan.",
        "Kassatsion shikoyat rad etilsin, quyi instansiya qarorlari o'z\n"
        "kuchida qoldirilsin."
    ),

    'appeal_obj': _appeal(
        "Apellyatsion shikoyatga e'tiroz.",
        "Apellyatsion shikoyat asossiz. Birinchi instansiya sudi ish\n"
        "barcha holatlarini to'g'ri baholagan.",
        "Apellyatsion shikoyat rad etilsin, birinchi instansiya qaroriga\n"
        "o'zgartirish kiritilmasin."
    ),

    'private_ruling': _appeal(
        "Xususiy ajrimga shikoyat.",
        "Sud chiqargan xususiy ajrim asossiz va qonunga zid bo'lib,\n"
        "shikoyatchining huquqlarini buzmoqda.",
        "Xususiy ajrim bekor qilinsin."
    ),

    'admin_offence': _appeal(
        "Ma'muriy huquqbuzarlik to'g'risidagi qarorga shikoyat.",
        "Ma'muriy huquqbuzarlik sodir etilmagan yoki huquqbuzarlik\n"
        "noto'g'ri kvalifikatsiya qilingan.",
        "Ma'muriy huquqbuzarlik to'g'risidagi qaror bekor qilinsin,\n"
        "ish tugatilsin."
    ),

    'appeal_general': _appeal(
        "Umumiy tartibda shikoyat.",
        "Shikoyat etilayotgan qaror moddiy va (yoki) protsessual qonun\n"
        "normalarini buzgan holda qabul qilingan.",
        "Shikoyat qondirilsin, shikoyat etilayotgan qaror bekor qilinsin\n"
        "yoki o'zgartirilsin."
    ),
}


class Command(BaseCommand):
    help = "Sud hujjatlari uchun o'zbek tilidagi shablonlar qo'shadi (35 ta)"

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
                self.stdout.write(self.style.WARNING(f"  ⚠️  {doc_type} — topilmadi"))
                skipped += 1
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"  ❌ {doc_type}: {e}"))
                skipped += 1

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            f"✅ Tugadi! Yangilandi: {updated}, O'tkazildi: {skipped}"
        ))
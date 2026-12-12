"""Test case ve RTM üretiminin ortak kaynağı.

Test ID'leri, girdiler, beklenen sonuçlar ve izlenen ID'ler Test_Design.md'den okunur
(build_test_id_list.parse). Bu modül yalnızca Test_Design'da olmayan bilgileri ekler:
bölüm bazında teknik/ön koşul/adım şablonları, elle yürütülen testlerin adımları,
gereksinim, kullanıcı hikayesi (US/AC) ve BR→FR eşlemeleri, regresyon seti.

build_test_cases.py ve build_rtm.py bu modülü kullanır; Excel dosyaları elle düzenlenmez.
"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

import build_risk
from build_test_id_list import SOURCE, parse

T0 = "Clock T0 = 08.12.2026 10:00 (Europe/Istanbul) sabit"
LEVEL_NAMES = {"U": "Unit", "I": "Integration", "S": "System", "N": "Fonksiyonel olmayan", "A": "UAT"}
LEVEL_DIRS = {"U": "unit", "I": "integration", "S": "system", "N": "nfr"}

# ---------------------------------------------------------------------------
# Gereksinim verisi (SRS v1.0, User Stories v1.0)
# ---------------------------------------------------------------------------
UI_REQS = [
    ("UI-01", "360 px ve 1280 px'te yatay kaydırma yok", "SRS 5.1"),
    ("UI-02", "Role göre giriş sonrası yönlendirme", "SRS 5.1"),
    ("UI-03", "Su ve Fotoğrafı Tara düğmeleri ilk ekranda", "SRS 5.1"),
    ("UI-04", "Hata mesajları alanın yanında ve Türkçe", "SRS 5.1"),
]

BR_TO_FR = {
    "BR-01": ["FR-01"],
    "BR-02": ["FR-09", "FR-10", "FR-11", "FR-12"],
    "BR-03": ["FR-12"],
    "BR-04": ["FR-11", "FR-12"],
    "BR-05": ["FR-12", "FR-13", "FR-14", "FR-15"],
    "BR-06": ["FR-12"],
    "BR-07": ["FR-09", "FR-10"],
    "BR-08": ["FR-05", "FR-06", "FR-07", "FR-16"],
    "BR-09": ["FR-09"],
    "BR-10": ["FR-17", "FR-19"],
    "BR-11": ["FR-04"],
    "BR-12": ["FR-03", "FR-07", "FR-08"],
    "BR-13": ["FR-15"],
}
BR_TEXT = {
    "BR-01": "Kayıt tarihinde 18 yaşını doldurmamış kişi kayıt olamaz",
    "BR-02": "Yalnızca APPROVED uzman listelenir, abone kabul eder, program atar",
    "BR-03": "En fazla 1 aktif diyetisyen + 1 aktif spor koçu; aynı uzmana ikinci aktif abonelik yok",
    "BR-04": "Uzman başına en fazla 20 aktif danışan; doluysa 409",
    "BR-05": "Abonelik 30 gün ACTIVE, sonra EXPIRED; ACTIVE olmayan oda salt okunur",
    "BR-06": "İlk 72 saatte iptal %100, sonra %0 iade; CANCELLED",
    "BR-07": "Ret sonrası ≥ 7 gün; en fazla 3 başvuru; PENDING varken yeni başvuru yok",
    "BR-08": "Takip kayıtları gelecek tarihe yok; en fazla 7 gün geçmiş",
    "BR-09": "Belge PDF/JPG/PNG, ≤ 5 MB, 1-3 adet",
    "BR-10": "Gönderi 1-500, yorum 1-300 karakter; yalnızca boşluk boş sayılır",
    "BR-11": "Skor < 0.40 aday gösterilmez; onaysız kayıt yok",
    "BR-12": "Hesaplama: half-up yuvarlama, MET formülü, Decimal",
    "BR-13": "Uzman erişimi yalnızca ACTIVE iken ve başlangıç−7 günden itibaren",
}

US_REQS = {
    "US-01": ("Hesap oluşturma ve giriş", ["FR-01", "FR-02", "BR-01", "NFR-04"]),
    "US-02": ("Besin adıyla kalori hesaplama", ["FR-03", "FR-05", "BR-08", "BR-12"]),
    "US-03": ("Fotoğraftan kalori tanıma", ["FR-04", "BR-11", "NFR-02", "NFR-09"]),
    "US-04": ("Tek dokunuşla su takibi", ["FR-06"]),
    "US-05": ("Egzersiz günlüğü ve enerji dengesi", ["FR-07", "FR-08", "BR-08", "BR-12"]),
    "US-06": ("Uzman kaydı ve belge yükleme", ["FR-09", "BR-07", "BR-09"]),
    "US-07": ("Başvuru onay/ret", ["FR-10", "BR-02", "NFR-05"]),
    "US-08": ("Onaylı uzmana abone olma", ["FR-11", "FR-12", "BR-02", "BR-03", "BR-04", "NFR-08"]),
    "US-09": ("Özel odada program, kayıt paylaşımı ve geri bildirim",
              ["FR-13", "FR-14", "FR-15", "FR-16", "BR-05", "BR-13", "NFR-05"]),
    "US-10": ("Aboneliği iptal etme", ["FR-12", "BR-05", "BR-06"]),
    "US-11": ("Toplulukta paylaşım ve etkileşim", ["FR-17", "FR-18", "FR-19", "BR-10"]),
}

# (AC ID, tür, kısa özet) – User Stories v1.0; 11 hikaye, 41 AC
ACS = [
    ("AC-01.1", "+", "Geçerli verilerle kayıt; 'Bugün' paneline yönlendirme"),
    ("AC-01.2", "−", "Kayıtlı e-postayla kayıt: 'Bu e-posta zaten kayıtlı'"),
    ("AC-01.3", "−", "18 yaş altı: '18 yaşından küçükler kayıt olamaz'"),
    ("AC-01.4", "−", "Yanlış şifre: 'E-posta veya şifre hatalı'"),
    ("AC-02.1", "+", "Pirinç pilavı 200 g: 260.0 kcal, P 5.4, K 56.0, Y 0.6"),
    ("AC-02.2", "+", "Öğle öğününe ekleme; günlük toplam +260.0"),
    ("AC-02.3", "−", "2001 g: 'Miktar 1-2000 g arasında olmalı'"),
    ("AC-02.4", "−", "Tek harf arama: 'En az 2 karakter girin'"),
    ("AC-03.1", "+", "Skorlar 0.82/0.55/0.20: iki aday listelenir"),
    ("AC-03.2", "+", "Aday seçip 250 g onay; onaysız kapatmada kayıt yok"),
    ("AC-03.3", "−", "Tüm skorlar < 0.40: 'Besin tanınamadı'"),
    ("AC-03.4", "−", "Servis yanıt vermiyor: ≤ 10 sn zaman aşımı; diğer işlevler çalışır"),
    ("AC-04.1", "+", "Bir dokunuş: 1500 ml, %75"),
    ("AC-04.2", "+", "Geri Al: son 250 ml silinir"),
    ("AC-04.3", "−", "Hedef 499 ml: 'Su hedefi 500-5000 ml arasında olmalı'"),
    ("AC-05.1", "+", "70 kg, 30 dk koşu: 280 kcal önerisi"),
    ("AC-05.2", "+", "Alınan 1800, yakılan 280, net 1520"),
    ("AC-05.3", "−", "601 dk: 'Süre 1-600 dakika arasında olmalı'"),
    ("AC-05.4", "−", "Yarın tarihi: 'Gelecek tarihe kayıt girilemez'"),
    ("AC-06.1", "+", "Diyetisyen başvurusu: PENDING, 'Başvurunuz incelemede'"),
    ("AC-06.2", "−", "6 MB dosya: 'Dosya en fazla 5 MB olabilir'"),
    ("AC-06.3", "−", "Ret sonrası 3 gün: başvuru yok, tarih gösterilir"),
    ("AC-07.1", "+", "Onay: APPROVED, 'Onaylı Uzman' rozeti, listede"),
    ("AC-07.2", "−", "Gerekçesiz ret: 'Gerekçe en az 10 karakter olmalı'"),
    ("AC-07.3", "−", "Kullanıcı rolüyle onay API'si: 403"),
    ("AC-08.1", "+", "Abonelik ACTIVE, bitiş +30 gün, oda açılır"),
    ("AC-08.2", "−", "20 aktif danışan: 'Abone Ol' pasif, 'Kontenjan dolu'"),
    ("AC-08.3", "−", "İkinci diyetisyen: 'Aynı anda tek diyetisyen aboneliğiniz olabilir'"),
    ("AC-08.4", "+", "Spor koçuna ikinci abonelik: iki oda"),
    ("AC-09.1", "+", "7 günlük, günde 3 maddelik program atama"),
    ("AC-09.2", "+", "Danışan kayıtları salt okunur"),
    ("AC-09.3", "+", "'Günlük özet' kartı ve uzman yanıtı"),
    ("AC-09.4", "−", "EXPIRED oda salt okunur, 'Abonelik sona erdi'"),
    ("AC-09.5", "−", "Danışan olmayanın kayıtları: 403"),
    ("AC-10.1", "+", "48 saatte iptal: CANCELLED, %100 iade"),
    ("AC-10.2", "+", "5 günde iptal: CANCELLED, iade 0"),
    ("AC-10.3", "−", "CANCELLED aboneliği tekrar iptal: 409"),
    ("AC-11.1", "+", "Metin + görsel + ilerleme kartıyla paylaşım"),
    ("AC-11.2", "−", "501 karakter: 'En fazla 500 karakter'"),
    ("AC-11.3", "+", "İki kez beğeni: +1 sonra geri alınır"),
    ("AC-11.4", "+", "'Takip Ettiklerim' filtresi"),
]

# Requirements Review: doğrudan kullanıcı hikayesine bağlı olmayan NFR'ler
NFR_WITHOUT_STORY = {"NFR-01", "NFR-03", "NFR-06", "NFR-07", "NFR-10"}

KNOWN_PREFIX = re.compile(
    r"^(FR-\d{2}|NFR-\d{2}|BR-\d{2}|AC-\d{2}\.\d|UC-0[1-6]( .+)?|UI-0[1-4]|V-\d{2}|"
    r"BG-0[1-8]|AS-0[1-5]|R-\d{2}|SRS [5-6]\.\d( K\d)?)$"
)

# ---------------------------------------------------------------------------
# Regresyon seti (STP §13.3 ile aynı olmalı)
# ---------------------------------------------------------------------------
REGRESSION = [
    ("TC-U-09", "BR-12 hesap çekirdeği; AC-02.1 değeri; R-09 (Yüksek). Hesap modülündeki her değişiklik tüm kalori/makro çıktısını etkiler."),
    ("TC-U-45", "BR-06 tam 72:00 sınırı (V-01); R-10 (Yüksek). Clock veya iade koduna dokunan değişiklikte kırılması en olası nokta."),
    ("TC-I-21", "BR-04 kontenjan reddi; R-06. Abonelik akışı CR'lerinden en çok etkilenen kural."),
    ("TC-I-28", "SRS 6.1 K5 mutlu yol: abonelik + oda; R-07 (Yüksek). M5/M6 değişikliklerinin duman testi."),
    ("TC-I-32", "AI zaman aşımı 504 (V-05); R-02. FoodRecognizer veya hata işleyicisi değişikliklerine karşı."),
    ("TC-I-37", "BR-13 yetkisiz erişim 403; R-08 (Yüksek). Yetki katmanındaki her değişiklikte zorunlu."),
    ("TC-I-43", "CANCELLED aboneliği tekrar iptal 409 (AC-10.3, V-11); durum makinesi bütünlüğü."),
    ("TC-N-08", "Oturumsuz istek 401; R-08 (Yüksek). Kimlik doğrulama ara katmanı değişikliklerine karşı."),
    ("TC-N-21", "NFR-08 transaction geri alma; R-07 (Yüksek). Veritabanı/oturum yönetimi değişikliklerine karşı."),
    ("TC-S-01", "Kayıt-giriş-çıkış uçtan uca duman testi; her sürümde ilk yürütülen test."),
]

# ---------------------------------------------------------------------------
# Bölüm şablonları: anahtar = Test_Design bölüm numarası
# (teknik, birim hedefi [unit], uç nokta [integration], dosya kökü, ek ön koşul)
# ---------------------------------------------------------------------------
SECTIONS = {
    "1.1": ("EP", "kayıt alanı doğrulaması", "POST /auth/register", "fr01_kayit",
            "Seed'de 'ali@ornek.com' kayıtlı"),
    "1.2": ("EP", "BR-09 belge türü doğrulaması", "POST /auth/register (uzman belgeleri)", "br09_belge_turu", ""),
    "1.3": ("EP", "BR-10 metin doğrulaması", "POST /posts, POST /posts/{id}/comments", "br10_metin", ""),
    "1.4": ("EP + beklenen değer", "BR-12 hesaplama fonksiyonları", "", "br12_hesaplama",
            "Ek A MET tablosu yüklü"),
    "2.1": ("BVA", "BR-01 yaş kontrolü", "POST /auth/register", "br01_yas", ""),
    "2.2": ("BVA", "FR-01 alan doğrulaması", "POST /auth/register", "fr01_alan_sinirlari", ""),
    "2.3": ("BVA", "FR-03 miktar doğrulaması", "GET /foods?q=", "fr03_arama_miktar",
            "Seed'de 'Pirinç pilavı' (100 g: 130 kcal, P 2.7, K 28.0, Y 0.3)"),
    "2.4": ("BVA", "FR-06 su hedefi/bardak doğrulaması ve ilerleme hesabı", "PUT /water-goal, POST /water-logs",
            "fr06_su", ""),
    "2.5": ("BVA", "FR-07 egzersiz doğrulaması", "POST /workouts", "fr07_egzersiz", ""),
    "2.6": ("BVA", "", "POST /subscriptions", "br04_kontenjan",
            "APPROVED diyetisyen ve belirtilen sayıda ACTIVE danışan seed'i"),
    "2.7": ("BVA", "BR-06 iade hesabı", "POST /subscriptions/{id}/cancel", "br06_iade",
            "ACTIVE abonelik, başlangıç S = 01.12.2026 10:00, ücret 750 TL"),
    "2.8": ("BVA", "BR-08 tarih penceresi kontrolü", "POST/PUT/DELETE /meal-items, POST /water-logs, POST /workouts",
            "br08_tarih", ""),
    "2.9": ("BVA", "BR-09 / FR-17 dosya boyutu ve belge sayısı doğrulaması", "", "br09_belge_boyut",
            "Belirtilen bayt boyutunda test dosyası testte üretilir (V-09)"),
    "2.10": ("BVA", "BR-10 metin uzunluğu doğrulaması", "", "br10_uzunluk", ""),
    "2.11": ("BVA", "BR-11 aday filtreleme ve eşleme", "", "br11_aday", "FoodRecognizer mock belirtilen adayları döner"),
    "2.12": ("BVA", "FR-04 fotoğraf doğrulaması", "", "fr04_fotograf_boyut",
             "Belirtilen bayt boyutunda JPG testte üretilir (V-09); FoodRecognizer mock"),
    "2.13": ("BVA", "FR-13 mesaj doğrulaması", "", "fr13_mesaj", ""),
    "2.14": ("BVA", "FR-09 uzman alanları doğrulaması", "", "fr09_uzman_alanlari", ""),
    "2.15": ("BVA", "FR-10 ret gerekçesi doğrulaması", "", "fr10_gerekce", ""),
    "3.1": ("Karar tablosu (SRS 6.1)", "", "POST /subscriptions", "srs61_abonelik",
            "Kuralın koşullarını sağlayan uzman/abonelik seed'i"),
    "3.2": ("Karar tablosu (SRS 6.2)", "", "POST /food-recognition", "srs62_fotograf",
            "FoodRecognizer mock kurala göre yapılandırılmış; çağrı sayacı açık"),
    "3.3": ("Karar tablosu (BR-07)", "BR-07 yeniden başvuru uygunluk kontrolü", "", "br07_yeniden_basvuru",
            "Belirtilen başvuru geçmişi"),
    "3.4": ("Karar tablosu (BR-13)", "", "GET /rooms/{id}/client-logs", "br13_erisim",
            "Abonelik başlangıcı S = 01.12.2026 10:00; danışanın belirtilen tarihlerde kayıtları"),
    "3.5": ("Karar tablosu (FR-20)", "admin kullanıcı yönetimi doğrulaması",
            "GET|POST /admin/users, GET|PUT|DELETE /admin/users/{id}, PUT /admin/users/{id}/password",
            "fr20_admin_kullanici", "Admin seed hesabıyla oturum açık; belirtilen hesaplar ve abonelikler"),
    "3.6": ("Karar tablosu (FR-21)", "veri indirme (CSV) servis fonksiyonları", "GET /me/data-export",
            "fr21_veri_indir", "Kullanıcı rolüyle oturum açık; belirtilen öğün, su ve egzersiz kayıtları"),
    "4.1": ("Durum geçişi (abonelik)", "abonelik zamanlayıcısı", "POST /subscriptions/{id}/cancel, POST /rooms/{id}/messages",
            "durum_abonelik", "Abonelik belirtilen durumda"),
    "4.2": ("Durum geçişi (uzman başvurusu)", "başvuru durum makinesi",
            "POST /auth/register, POST /auth/login, POST /admin/applications/{id}/approve|reject",
            "durum_basvuru", "Başvuru belirtilen durumda; admin seed hesabı"),
    "4.3": ("Durum geçişi (program maddesi)", "program maddesi durum makinesi", "PUT /program-items/{id}/status",
            "durum_program_maddesi", "ACTIVE abonelik ve atanmış program"),
    "5": ("Use case / senaryo", "", "", "akis", ""),
    "6": ("Error guessing", "", "", "hata_tahmini", ""),
    "7": ("NFR ölçümü", "", "", "", ""),
    "10": ("UAT senaryosu", "", "", "uat", ""),
}

# Error guessing ve NFR testlerine özel bilgiler: (teknik/ek ön koşul, uç nokta veya yöntem)
OVERRIDES = {
    "TC-I-54": ("", "POST /posts, POST /posts/{id}/comments, POST /rooms/{id}/messages + akışı GET ile okuma"),
    "TC-I-55": ("", "GET /foods?q=, POST /auth/register"),
    "TC-I-56": ("", "POST /posts/{id}/like (iki eşzamanlı istek)"),
    "TC-I-57": ("Uzmanın 19 ACTIVE danışanı; iki ayrı kullanıcı oturumu", "POST /subscriptions (iki eşzamanlı istek, thread havuzu)"),
    "TC-I-58": ("", "POST /food-recognition, POST /auth/register, POST /posts"),
}

# Kısmen otomatikleştirilmiş TC'ler: kalan kısım ve modülü (Yurutme_Kaydi "Not" sütunu)
PARTIAL: dict[str, str] = {
    # M7 ile kısmi TC kalmadı (TC-I-54, TC-I-58, TC-N-08, TC-N-18, TC-N-23 tamamlandı; §0.5).
}

MANUAL_S = {"TC-S-15", "TC-S-16", "TC-S-17", "TC-S-18", "TC-S-19"}

# PR #9 onay notu 3: test, planlanan adla (``automation_for``) değil başka bir dosya/fonksiyon
# adıyla yazıldıysa "Planlanan test" sütunu gerçek konumu gösterir. Birden çok TC'yi kapsayan
# test (ör. TC-U-52/53) her TC'de; bir TC birden çok testle doğrulanıyorsa hepsi yazılır.
# Yollar 03_Application/ köküne görelidir; validate() her yolun var olduğunu denetler.
_U = "tests/unit/"
_I = "tests/integration/"
_BELGE = _U + "test_br09_belge.py::"
_ALAN = _U + "test_fr09_uzman_alanlari.py::"
_BR07 = _U + "test_br07_yeniden_basvuru.py::"
_UZMAN = _I + "test_fr09_fr10_uzman_basvurusu.py::"
_ABONE = _I + "test_fr11_fr12_abonelik.py::"
_FR20U = _U + "test_fr20_admin_kullanici.py::"
_FR20I = _I + "test_fr20_admin_kullanici.py::"
_FR21U = _U + "test_fr21_veri_indir.py::"
_FR21I = _I + "test_fr21_veri_indir.py::"
_FR21UI = _I + "test_ui_veri_indir.py::"
_ISSUE22 = _I + "test_issue22_turkce_arama.py::"
ACTUAL_TESTS: dict[str, list[str]] = {
    # Issue #22 (BUG-010, V-55): regresyon testleri FR-20 dosyalarında / ayrı dosyada.
    "TC-U-120": [_FR20U + "test_v55_issue22_arama_anahtari_turkce_kucultme"],
    "TC-I-72": [_ISSUE22 + "test_fr20_issue22_buyuk_turkce_harfli_ad_bulunur",
                _ISSUE22 + "test_fr20_issue22_diger_turkce_harfler_katlanmaz",
                _ISSUE22 + "test_fr20_issue22_http_aramasi"],
    # FR-21 (CR-01, V-56..V-60): testler girdi özetinden farklı adla yazıldı.
    "TC-U-117": [_FR21U + "test_tc_u_117_hucre_bicimi_tarih_saat_ondalik_virgul",
                 _FR21U + "test_tc_u_117_csv_bom_noktali_virgul_crlf_baslik_ve_tirnak",
                 _FR21U + "test_tc_u_117_dosya_adi_bugunun_tarihi"],
    "TC-U-118": [_FR21U + "test_tc_u_118_formul_ile_baslayan_metin_kacislanir",
                 _FR21U + "test_tc_u_118_kacis_yalniz_metin_sutunlarinda"],
    "TC-U-119": [_FR21U + "test_tc_u_119_gecerli_aralik",
                 _FR21U + "test_tc_u_119_baslangic_bitisten_sonra_400"],
    "TC-I-67": [_FR21I + "test_tc_i_67_tum_kayitlar_tek_csv_sirali_eski_kayit_dahil"],
    "TC-I-68": [_FR21I + "test_tc_i_68_tarih_araligi_sinirlar_dahil"],
    "TC-I-69": [_FR21I + "test_tc_i_69_yalniz_kendi_verisi_kimlik_parametresi_yok_sayilir"],
    "TC-I-70": [_FR21I + "test_tc_i_70_kayit_yoksa_404_no_records",
                _FR21I + "test_tc_i_70_aralikta_kayit_yoksa_404",
                _FR21I + "test_tc_i_70_gecersiz_aralik_veya_tarih_400"],
    "TC-I-71": [_FR21UI + "test_tc_i_71_profil_sayfasinda_bolum_ve_betik_kimlikleri",
                _FR21UI + "test_tc_i_71_nfr06_betik_html_islemez",
                _FR21UI + "test_tc_i_71_danisan_tum_verisini_indirir",
                _FR21UI + "test_tc_i_71_v56_tarih_araligi_sorguya_eklenir",
                _FR21UI + "test_tc_i_71_ui04_gecersiz_aralik_alanin_yaninda",
                _FR21UI + "test_tc_i_71_v60_kayit_yoksa_bos_durum_mesaji",
                _FR21UI + "test_tc_i_71_nfr05_oturum_bitince_girise_yonlenir",
                _FR21UI + "test_tc_i_71_uzman_profilinde_bolum_gorunmez"],
    "TC-S-20": ["tests/system/test_akis_fr21.py::test_tc_s_20_kayit_takip_ve_veri_indirme"],
    "TC-N-28": ["tests/nfr/test_nfr05.py::test_tc_n_28_veri_indirme_oturumsuz_401",
                "tests/nfr/test_nfr05.py::test_tc_n_28_kullanici_disi_roller_403"],
    "TC-N-29": ["tests/nfr/test_nfr06.py::test_tc_n_29_csv_injection_formul_hucreleri_kacislanir"],
    # FR-20 (V-49, V-50): testler girdi özetinden farklı adla yazıldı.
    "TC-U-114": [_FR20U + "test_tc_u_114_arama_rol_durum_filtresi_admin_listede_yok"],
    "TC-U-115": [_FR20U + "test_tc_u_115_imlecli_sayfalama_20_20_5_tekrar_yok"],
    "TC-U-116": [_FR20U + "test_tc_u_116_duzenleme_govdesi_dogrulamasi",
                 _FR20U + "test_tc_u_116_gecerli_govde_kirpilir_ve_uzman_alanlari_zorunlu"],
    "TC-I-59": [_FR20I + "test_tc_i_59_admin_danisan_ekler_kayit_kurallariyla"],
    "TC-I-60": [_FR20I + "test_tc_i_60_admin_uzman_ekler_belgesiz_approved"],
    "TC-I-61": [_FR20I + "test_tc_i_61_ekle_gecersiz_alan_400_kayit_yok",
                _FR20I + "test_tc_i_61_uzman_alanlari_ve_kayitli_eposta"],
    "TC-I-62": [_FR20I + "test_tc_i_62_duzenle_alanlar_guncellenir_rol_degismez"],
    "TC-I-63": [_FR20I + "test_tc_i_63_sifre_ata_eski_oturumlar_kapanir"],
    "TC-I-64": [_FR20I + "test_tc_i_64_aktif_aboneligi_olan_hesap_silinemez_409"],
    "TC-I-65": [_FR20I + "test_tc_i_65_pasife_alinan_hesap_oturumu_silinir_giris_401"],
    "TC-I-66": [_FR20I + "test_tc_i_66_admin_kendini_silemez_admin_hesabi_yonetilemez"],
    "TC-N-26": ["tests/nfr/test_nfr05.py::test_tc_n_26_admin_disi_roller_kullanici_yonetimi_403"],
    "TC-N-27": ["tests/nfr/test_nfr05.py::test_tc_n_27_pasif_hesap_girisi_ayni_401_ve_ayni_dogrulama_yolu"],
    # Planlanan teste ek olarak yazılan testler (M2, M4)
    "TC-U-74": [_U + "test_fr04_fotograf_boyut.py::test_tc_u_74_jpg_10_485_761_bayt",
                _U + "test_fr04_fotograf_boyut.py::"
                "test_tc_u_74_kontrol_gecerli_fotografta_kaydeden_sahte_cagriyi_gorur"],
    "TC-I-58": [_I + "test_hata_tahmini_nfr06.py::test_tc_i_58_jpg_uzantili_ama_icerigi_pdf",
                _I + "test_hata_tahmini_nfr06.py::test_tc_i_58_gonderi_gorseli_jpg_uzantili_pdf_exe",
                _UZMAN + "test_tc_i_58_jpg_uzantili_pdf_exe_icerikli_belge_ret_ve_saklanmaz",
                _BELGE + "test_tc_i_58_uzanti_icerikle_uyusmazsa_ret"],
    "TC-N-18": ["tests/nfr/test_nfr06.py::test_tc_n_18_api_ye_dogrudan_istek_tum",
                "tests/nfr/test_nfr06.py::test_tc_n_18_m4_uzman_girdileri",
                "tests/nfr/test_nfr06.py::test_tc_n_18_m5_abonelik_girdileri",
                "tests/nfr/test_nfr06.py::test_tc_n_18_m6_oda_girdileri",
                "tests/nfr/test_nfr06.py::test_tc_n_18_m7_topluluk_girdileri"],
    # M4
    "TC-I-02": [_I + "test_fr01_kayit.py::test_tc_i_02_uzman_roluyle_kayit_pending_basvuru"],
    "TC-U-01": [_BELGE + "test_tc_u_01_pdf_jpg_png_belge_kabul"],
    "TC-U-02": [_BELGE + "test_tc_u_02_docx_belge_reddedilir"],
    "TC-U-03": [_BELGE + "test_tc_u_03_gif_belge_reddedilir"],
    "TC-U-52": [_BELGE + "test_tc_u_52_53_belge_5_mb_eksi_1_ve_tam_5_mb_kabul"],
    "TC-U-53": [_BELGE + "test_tc_u_52_53_belge_5_mb_eksi_1_ve_tam_5_mb_kabul"],
    "TC-U-54": [_BELGE + "test_tc_u_54_belge_5_mb_arti_1_bayt_413"],
    "TC-U-55": [_BELGE + "test_tc_u_55_58_belge_sayisi_0_ve_4_ret"],
    "TC-U-56": [_BELGE + "test_tc_u_56_57_belge_sayisi_1_ve_3_kabul"],
    "TC-U-57": [_BELGE + "test_tc_u_56_57_belge_sayisi_1_ve_3_kabul"],
    "TC-U-58": [_BELGE + "test_tc_u_55_58_belge_sayisi_0_ve_4_ret"],
    "TC-U-78": [_ALAN + "test_tc_u_78_ozgecmis_49_karakter_ret"],
    "TC-U-79": [_ALAN + "test_tc_u_79_ozgecmis_50_ve_1000_karakter_kabul"],
    "TC-U-80": [_ALAN + "test_tc_u_80_ozgecmis_1001_karakter_ret"],
    "TC-U-81": [_ALAN + "test_tc_u_81_ucret_99_tl_ret"],
    "TC-U-82": [_ALAN + "test_tc_u_82_v28_ucret_100_ve_10000_tl_kabul"],
    "TC-U-83": [_ALAN + "test_tc_u_83_ucret_10001_tl_ret"],
    "TC-U-84": [_BR07 + "test_tc_u_84_85_v29_gerekce_kisa_ret_islenmez",
                _UZMAN + "test_tc_u_84_85_v29_kisa_gerekceyle_ret_islenmez"],
    "TC-U-85": [_BR07 + "test_tc_u_84_85_v29_gerekce_kisa_ret_islenmez",
                _UZMAN + "test_tc_u_84_85_v29_kisa_gerekceyle_ret_islenmez"],
    "TC-U-86": [_BR07 + "test_tc_u_86_gerekce_10_karakter_kabul_ve_kirpilmis_saklanir",
                _UZMAN + "test_tc_u_86_v29_gerekce_kirpilmis_saklanir"],
    "TC-U-87": [_BR07 + "test_tc_u_87_r1_pending_varken_yeni_basvuru_409"],
    "TC-U-88": [_BR07 + "test_tc_u_88_r2_approved_hesap_yeniden_basvuramaz_409"],
    "TC-U-89": [_BR07 + "test_tc_u_89_r3_uc_basvuru_sonrasi_hak_bitti_409"],
    "TC-U-90": [_BR07 + "test_tc_u_90_r4_ret_sonrasi_3_gun_tarih_gosterilir"],
    "TC-U-91": [_BR07 + "test_tc_u_91_r4_siniri_6_takvim_gunu_409"],
    "TC-U-92": [_BR07 + "test_tc_u_92_r5_siniri_7_takvim_gunu_yeni_basvuru"],
    "TC-U-93": [_BR07 + "test_tc_u_93_r5_iki_ret_son_ret_arti_10_gun_ucuncu_basvuru"],
    "TC-I-48": [_UZMAN + "test_tc_i_48_uzman_kaydi_pending_ve_basvurunuz_incelemede",
                _ABONE + "test_fr11_bekleyen_uzman_onaylaninca_listede_gorunur"],
    "TC-I-49": [_UZMAN + "test_tc_i_49_admin_onaylar_approved_ve_onayli_uzman",
                _ABONE + "test_fr11_bekleyen_uzman_onaylaninca_listede_gorunur"],
    "TC-I-50": [_UZMAN + "test_tc_i_50_admin_reddeder_uzman_gerekce_ve_tarih_gorur"],
    "TC-U-96": [_UZMAN + "test_tc_u_96_approved_basvuru_reddedilemez_ve_tekrar_onaylanamaz"],
    "TC-U-97": [_UZMAN + "test_tc_u_97_rejected_basvuru_dogrudan_onaylanamaz"],
    "TC-N-10": ["tests/nfr/test_nfr05.py::test_tc_n_10_kullanici_rolu_ile_post_admin_applications_id_approve"],
    "TC-N-11": ["tests/nfr/test_nfr05.py::test_tc_n_11_uzman_rolu_ile_get_admin_applications"],
    # M5: planlanan teste ek olarak yazılan testler
    "TC-U-47": [_U + "test_br06_iade.py::test_tc_u_47_uzman_ucreti_sonradan_900_tl",
                _ABONE + "test_v26_ucret_degisikligi_aktif_aboneligi_etkilemez"],
    # M7: planlanan teste ek olarak yazılan testler
    "TC-I-54": [_I + "test_hata_tahmini_nfr06.py::test_tc_i_54_gonderi_yorum_mesaj_metni_script",
                _I + "test_ui_topluluk_sayfasi.py::test_tc_i_54_nfr06_gonderi_ve_yorum_metin_olarak_gosterilir"],
    "TC-N-23": ["tests/nfr/test_nfr09.py::test_tc_n_23_ai_servisi_kapali_mock_erisilemez",
                "tests/nfr/test_nfr09.py::test_tc_n_23_v46_dort_rol_topluluk_erisim_matrisi"],
}

# Elle yazılmış adımlar ve yürütme yöntemi: NFR ve UAT testleri
NFR_PLAN = {
    "TC-N-01": ("Otomatik", "python scripts/nfr01_yuk_testi.py (tests/nfr/locustfile.py: AnaYuk ve OdaYoklama, -u 20 -r 5 -t 5m; çıktı 05_Dynamic_Testing/NFR01_Yuk_Testi/)",
                "Geçici yük veritabanı: 1000 gönderi, 50 onaylı uzman, 285 besin (V-54), 20 yük kullanıcısı ve ACTIVE odaları; uygulama tek süreçte (uvicorn) çalışıyor",
                ["Yük seed script'ini çalıştır.", "Uygulamayı başlat.", "Locust'u 20 kullanıcı, 5 dk ile başlat (akış, uzman listesi, besin arama; 1–3 sn bekleme, V-51, V-53).", "V-35 oda yoklamasını ayrı koşuda 20 kullanıcı, 10 sn aralık, 5 dk ile çalıştır (V-52).",
                 "CSV çıktısından her uç nokta için p95 ve hata oranını al.", "p95 ≤ 2 sn ve hata ≤ %1 ile karşılaştır; raporla."]),
    "TC-N-02": ("Otomatik", "python tests/nfr/olc_ai_sure.py --set 02_Test_Planning/Test_Data/ai_50 (nfr02_secili = evet olan 30 fotoğraf)",
                "Seçilen gerçek AI servisi yapılandırılmış; set scripts/nfr_etiket_dogrula.py ile doğrulanmış (30 seçili fotoğraf)",
                ["Ölçüm script'ini 30 fotoğrafla ardışık çalıştır.", "Her istek için yükleme → aday listesi süresini kaydet.",
                 "Servis hatası (503/504) alan isteği tekrar deneme; Test_Design §7.1 kuralıyla hedefi karşılamayan say ve ayrıca raporla.", "5 sn altındaki isteklerin oranını hesapla.", "%90 hedefiyle karşılaştır; raporla."]),
    "TC-N-03": ("Otomatik", "tests/nfr/test_nfr02_zaman_asimi.py::test_tc_n_03_mock_15_sn",
                "FoodRecognizer mock 15 sn gecikmeli", ["Mock gecikmesini 15 sn ayarla.", "POST /food-recognition gönder ve süreyi ölç.",
                                                       "Yanıtın ≤ 10 sn'de 504 ve zaman aşımı mesajıyla döndüğünü doğrula."]),
    "TC-N-04": ("Otomatik", "python scripts/nfr03_on_deneme.py --kosu N (set: 02_Test_Planning/Test_Data/nfr03_on_deneme)",
                "Seçilen gerçek AI servisi; 10 etiketli fotoğraf",
                ["10 fotoğrafı servise gönder.", "Doğru besinin ilk 3 aday içinde olup olmadığını kaydet.",
                 "Servis hatası (503/504) alan isteği tekrar deneme; Test_Design §7.1 kuralıyla isabetsiz say ve ayrıca raporla.", "İsabet oranını hesapla; %70 altındaysa Change Request aç."]),
    "TC-N-05": ("Otomatik", "python tests/nfr/olc_ai_dogruluk.py --set 02_Test_Planning/Test_Data/ai_50",
                "50 etiketli fotoğraf (≥ 20 farklı besin, adlar veritabanındakiyle birebir, lisans bilgisi kayıtlı); scripts/nfr_etiket_dogrula.py geçti",
                ["50 fotoğrafı servise gönder.", "Her fotoğraf için ilk 3 adayı ve etiketi kaydet.",
                 "Servis hatası (503/504) alan isteği tekrar deneme; Test_Design §7.1 kuralıyla isabetsiz say ve ayrıca raporla.", "İsabet oranını hesapla ve %70 ile karşılaştır; raporla."]),
    "TC-N-06": ("Otomatik", "tests/nfr/test_nfr04_sifre.py::test_tc_n_06_hash_veritabani", "Kayıt yapılmış test kullanıcısı",
                ["Test kullanıcısını kaydet.", "users tablosundaki şifre alanını oku.",
                 "Değerin düz metin olmadığını ve bcrypt (cost ≥ 10) veya Argon2 biçiminde olduğunu doğrula."]),
    "TC-N-07": ("Manuel", "Kod incelemesi (PR kontrol listesi); kayıt 04_Static_Verification/", "Şifre saklama kodu main'de",
                ["Şifre hash'leme kodunu ve parametrelerini incele.", "Log çağrılarında şifre/token yazılmadığını kontrol et.",
                 "Bulguları inceleme kaydına yaz."]),
    "TC-N-19": ("Manuel", "Görev tabanlı kullanılabilirlik oturumu; kayıt formu 06_Validation/", "5 katılımcı (UAT grubundan 2, ekip dışından 3); v1.0; seed",
                ["Katılımcıya kısa bilgilendirme yap, yardım etmeden izle.", "Görev 1: metinle öğün ekle; süreyi ve hataları kaydet.",
                 "Görev 2: uzmana abone ol; süre ve hatalar.", "Görev 3: gönderi paylaş; süre ve hatalar.",
                 "Geri bildirimi al; V-34 katı kuralıyla karşılaştır (her görev yardımsız ve ≤ 3:00 → katılımcı başarılı; ≥ 4/5 → Pass); görev başına medyan ve en uzun süreyi ek bilgi olarak yaz."]),
    "TC-N-20": ("Otomatik", "python scripts/nfr08_yeniden_baslatma.py (gerçek uvicorn süreci sonlandırılıp aynı veritabanıyla yeniden başlatılır; çıktı 05_Dynamic_Testing/NFR08_Yeniden_Baslatma/)", "Uygulama dosya tabanlı SQLite ile çalışıyor (geçici ölçüm veritabanı)",
                ["Kullanıcı, öğün, abonelik, oda ve gönderi kaydı oluştur.", "Sunucu sürecini durdur.", "Sunucuyu yeniden başlat.",
                 "Kayıtların API'den aynen okunduğunu doğrula."]),
    "TC-N-24": ("Otomatik", "pytest --cov=03_Application/src --cov-branch --cov-report=html --cov-report=term-missing", "v1.0 etiketi; .coveragerc",
                ["Tüm otomatik testleri kapsam ölçümüyle çalıştır.", "Statement ve branch yüzdelerini terminal özetinden al.",
                 "HTML raporu 05_Dynamic_Testing/Coverage_Report/ altına koy; hedeflerle karşılaştır."]),
    "TC-N-25": ("Otomatik", "radon cc -s -a 03_Application/src && ruff check 03_Application", "v1.0 etiketi",
                ["Radon ile fonksiyon bazında CC raporu al.", "CC > 10 olan fonksiyon olmadığını doğrula.", "Ruff'u çalıştır; hata olmadığını doğrula."]),
}
UAT_STEPS = {
    "TC-A-01": ["Kayıt formunu doldurup kaydol.", "'Bugün' panelinde 'Besin Ekle'ye bas.", "Bir besin ara, miktar gir, öğün seç ve ekle.",
                "Günlük toplamı kontrol et; süreyi not al."],
    "TC-A-02": ["'Fotoğrafı Tara'ya bas.", "Örnek yemek fotoğrafını yükle.", "Listeden bir aday seç, miktarı onayla.",
                "Öğün listesinde kaydı kontrol et."],
    "TC-A-03": ["Su düğmesine dokun.", "Bir egzersiz ekle.", "Enerji dengesi ekranını aç.", "Değerleri senaryo kartındaki elle hesapla karşılaştır."],
    "TC-A-04": ["Uzman rolüyle belge yükleyerek başvur.", "Uzman listesinde görünmediğini kontrol et.", "Admin olarak başvuruyu incele ve onayla.",
                "Kullanıcı olarak uzman listesinde rozetli uzmanı bul."],
    "TC-A-05": ["Kullanıcı olarak uzmana abone ol.", "Uzman olarak odada program ata ve danışan kayıtlarını aç.",
                "Danışan olarak günlük özet gönder.", "Uzman olarak özete yanıt yaz."],
    "TC-A-06": ["Danışan olarak aboneliği iptal et.", "Ekranda iade tutarını ve durumu kontrol et.", "Odaya mesaj yazmayı dene."],
    "TC-A-07": ["Bir gönderi paylaş.", "Başka bir kullanıcıyı takip et.", "Gönderiyi beğen ve yorum yap.", "Akışı 'Takip Ettiklerim' ile filtrele."],
    "TC-A-08": ["Adres çubuğunda başka kullanıcının kayıt/oda ID'sini dene.", "Sonucu ve gösterilen mesajı not al."],
}


# ---------------------------------------------------------------------------
# Yardımcılar
# ---------------------------------------------------------------------------
def _ascii(text: str) -> str:
    table = str.maketrans("ıİşŞğĞüÜöÖçÇ", "iIsSgGuUoOcC")
    text = unicodedata.normalize("NFKD", text.translate(table))
    return text.encode("ascii", "ignore").decode()


def slug(text: str, words: int = 5) -> str:
    tokens = re.findall(r"[a-z0-9]+", _ascii(text).lower())
    return "_".join(tokens[:words])[:40].rstrip("_")


def trace_ids(trace: str) -> list[str]:
    return [t.strip() for t in trace.split(",") if t.strip()]


def section_key(section: str) -> str:
    return section.split()[0].rstrip(".")


@lru_cache(maxsize=1)
def requirement_levels() -> dict[str, tuple[int, str]]:
    scores = {rid: p * i for rid, _k, _d, _r, p, i, _a, _o in build_risk.RISKS}
    return {req: (max(scores[r] for r in risks), build_risk.level_of(max(scores[r] for r in risks)))
            for req, _t, _p, risks in build_risk.REQUIREMENTS}


def priority(reqs: list[str]) -> str:
    levels = requirement_levels()
    frs = [r for r in reqs if r in levels]
    if not frs:
        frs = [fr for br in reqs if br in BR_TO_FR for fr in BR_TO_FR[br]]
    if not frs:
        return "P3 (risk bağlantısı yok)"
    best = min(frs, key=lambda r: build_risk.LEVEL_RANK[levels[r][1]])
    lvl = levels[best][1]
    return {"Yüksek": "P1 (Yüksek)", "Orta": "P2 (Orta)", "Düşük": "P3 (Düşük)"}[lvl]


def primary_file_stem(row: dict, key: str) -> str:
    stem = SECTIONS[key][3]
    if key in ("5", "6", "7", "10"):
        first = next((t for t in trace_ids(row["trace"]) if re.match(r"(FR|NFR|BR|UI)-", t)), "genel")
        first = first.lower().replace("-", "")
        return f"{stem}_{first}" if stem else first
    return stem


def steps_for(row: dict, key: str) -> list[str]:
    tc, level = row["id"], row["level"]
    tech, unit_target, endpoint, _stem, _pre = SECTIONS[key]
    if tc in NFR_PLAN:
        return NFR_PLAN[tc][3]
    if tc in UAT_STEPS:
        return UAT_STEPS[tc]
    if level == "U":
        target = unit_target or "ilgili iş kuralı fonksiyonu"
        return ["Clock'u T0'a sabitle; gerekli nesneleri test verisinden oluştur.",
                f"{target[0].upper() + target[1:]} için birimi test verisiyle çağır.",
                "Dönen değeri, durumu veya hata (alan, mesaj) bilgisini beklenen sonuçla karşılaştır."]
    if level in ("I", "N"):
        ep = OVERRIDES.get(tc, ("", ""))[1] or endpoint or "ilgili uç nokta(lar)"
        return ["Geçici SQLite veritabanını migration + seed ile hazırla; ön koşuldaki kayıtları oluştur.",
                f"İstek(ler)i gönder: {ep} – test verisiyle.",
                "HTTP kodunu ve gövdeyi ({code, message, fieldErrors}) beklenen sonuçla karşılaştır.",
                "Veritabanında kaydın oluştuğunu / değişmediğini doğrula."]
    # System
    parts = [p.strip() for p in re.split(r";|→", row["input"]) if p.strip()]
    if tc in MANUAL_S:
        parts = ["Chrome'u istenen görünüm boyutuyla aç (DevTools cihaz modu)."] + parts
    return parts + ["Beklenen sonucu her adımdan sonra kontrol et; kanıt olarak ekran görüntüsü/yanıt kaydet."]


def precondition_for(row: dict, key: str) -> str:
    tc, level = row["id"], row["level"]
    extra = SECTIONS[key][4]
    if tc in NFR_PLAN:
        return NFR_PLAN[tc][2]
    if tc in OVERRIDES and OVERRIDES[tc][0]:
        extra = OVERRIDES[tc][0]
    if level == "U":
        base = f"{T0}; veritabanı ve HTTP yok"
    elif level in ("I", "N"):
        base = f"Geçici SQLite (migration + seed); FastAPI TestClient; FoodRecognizer mock; {T0}; ilgili rolde oturum açık"
    elif level == "S":
        base = ("Uygulama çalışıyor; seed yüklü; AI mock; Chrome (1280 px masaüstü / 360 px mobil)"
                if tc in MANUAL_S else "Uygulama TestClient ile ayağa kalkmış; seed yüklü; AI mock; clock sabit")
    else:
        base = "v1.0 UAT ortamı; seed verisi; katılımcıya senaryo kartı verilmiş; ekip yardım etmez"
    return f"{base}. {extra}".strip().rstrip(".") + "." if extra else base + "."


def automation_for(row: dict, key: str) -> tuple[str, str]:
    tc, level = row["id"], row["level"]
    if tc in NFR_PLAN:
        return NFR_PLAN[tc][0], NFR_PLAN[tc][1]
    if level == "A":
        return "Manuel", "UAT oturumu; sonuç ve gözlem 06_Validation/ UAT kayıt formuna"
    if tc in MANUAL_S:
        return "Manuel", "Chrome (masaüstü 1280 px ve DevTools 360 px); ekran görüntüsü kanıt"
    if tc in ACTUAL_TESTS:
        return "Otomatik", "\n".join(ACTUAL_TESTS[tc])
    return "Otomatik", planned_test(row, key)


def planned_test(row: dict, key: str) -> str:
    """Planlanan ad: ``tests/<seviye>/test_<bölüm>.py::test_<tc>_<girdi özeti>``."""
    stem = primary_file_stem(row, key)
    func = f"test_{row['id'].lower().replace('-', '_')}_{slug(row['input'])}"
    return f"tests/{LEVEL_DIRS[row['level']]}/test_{stem}.py::{func}"


def purpose_for(row: dict, key: str) -> str:
    reqs = ", ".join(t for t in trace_ids(row["trace"]) if re.match(r"(FR|NFR|BR|UI)-", t)) or row["trace"]
    tech = SECTIONS[key][0]
    kind = {"+": "kabul edildiğini / doğru çalıştığını", "−": "reddedildiğini ve kaydın oluşmadığını",
            "+/−": "geçerli değerlerin kabul, geçersizlerin ret edildiğini"}.get(row["sign"], "davranışını")
    return f"{reqs}: '{row['input']}' durumunda sistemin {kind} doğrulamak ({tech})."


def story_ac(trace: list[str]) -> str:
    acs = [t for t in trace if t.startswith("AC-")]
    if not acs:
        return "N/A"
    return "; ".join(f"US-{ac[3:5]} / {ac}" for ac in acs)


@lru_cache(maxsize=1)
def test_cases() -> list[dict]:
    rows = parse(SOURCE.read_text(encoding="utf-8"))
    cases = []
    for row in rows:
        key = section_key(row["section"])
        if key not in SECTIONS:
            raise ValueError(f"{row['id']}: bölüm şablonu yok: {row['section']}")
        trace = trace_ids(row["trace"])
        auto, planned = automation_for(row, key)
        technique = SECTIONS[key][0]
        if key == "7":
            technique = {"NFR-01": "Yük testi", "NFR-02": "Performans ölçümü", "NFR-03": "Doğruluk ölçümü",
                         "NFR-04": "Veritabanı incelemesi / kod incelemesi", "NFR-05": "Yetkisiz erişim senaryosu",
                         "NFR-06": "Geçersiz sınıf (API'ye doğrudan istek)", "NFR-07": "Kullanılabilirlik görev testi",
                         "NFR-08": "Yeniden başlatma / hata enjeksiyonu", "NFR-09": "Hata enjeksiyonu",
                         "NFR-10": "Statik analiz / kapsam ölçümü"}[next(t for t in trace if t.startswith("NFR-"))]
        cases.append({
            "id": row["id"], "level": row["level"], "level_name": LEVEL_NAMES[row["level"]],
            "section": row["section"], "trace": trace,
            "reqs": [t for t in trace if re.match(r"(FR|NFR)-\d{2}$", t)],
            "brs": [t for t in trace if t.startswith("BR-")],
            "uis": [t for t in trace if t.startswith("UI-")],
            "acs": [t for t in trace if t.startswith("AC-")],
            "assumptions": [t for t in trace if t.startswith("V-")],
            "story_ac": story_ac(trace),
            "purpose": purpose_for(row, key),
            "technique": technique,
            "type": {"+": "Pozitif", "−": "Negatif", "+/−": "Pozitif + Negatif"}[row["sign"]],
            "priority": priority(trace),
            "precondition": precondition_for(row, key),
            "data": row["input"],
            "steps": "\n".join(f"{i}. {s}" for i, s in enumerate(steps_for(row, key), start=1)),
            "expected": row["expected"],
            "automation": auto,
            "planned": planned,
            "note": PARTIAL.get(row["id"], ""),
        })
    return cases


def all_reqs() -> list[tuple[str, str, str, str]]:
    """(ID, tür, kısa açıklama, SRS önceliği) – FR, NFR ve UI."""
    out = [(req, req.split("-")[0], title, prio) for req, title, prio, _r in build_risk.REQUIREMENTS]
    out += [(ui, "UI", title, "-") for ui, title, _src in UI_REQS]
    return out


def tests_for_req(req: str) -> list[str]:
    """Gereksinimi doğrudan veya ilgili BR üzerinden izleyen testler."""
    via_br = {br for br, frs in BR_TO_FR.items() if req in frs}
    return [c["id"] for c in test_cases() if req in c["trace"] or via_br & set(c["brs"])]


def validate() -> list[str]:
    """RTM ve Test_Cases için ortak kontroller; hata listesi döner."""
    errors = []
    cases = test_cases()
    for req, _kind, _t, _p in all_reqs():
        if req.startswith(("FR", "NFR")) and not [c for c in cases if req in c["trace"]]:
            errors.append(f"{req}: doğrudan testi yok")
    for ac, _s, _t in ACS:
        if not [c for c in cases if ac in c["acs"]]:
            errors.append(f"{ac}: testi yok")
    for br in BR_TO_FR:
        if not [c for c in cases if br in c["brs"]]:
            errors.append(f"{br}: testi yok")
    known_acs = {a for a, _s, _t in ACS}
    known_reqs = {r for r, *_ in all_reqs()} | set(BR_TO_FR)
    for c in cases:
        for t in c["trace"]:
            if not KNOWN_PREFIX.match(t):
                errors.append(f"{c['id']}: tanınmayan ID '{t}'")
            elif t.startswith("AC-") and t not in known_acs:
                errors.append(f"{c['id']}: var olmayan AC '{t}'")
            elif re.match(r"(FR|NFR|BR|UI)-", t) and t not in known_reqs:
                errors.append(f"{c['id']}: var olmayan gereksinim '{t}'")
        if not (c["reqs"] or c["brs"] or c["uis"]):
            errors.append(f"{c['id']}: hiçbir FR/NFR/BR/UI'ye bağlı değil")
    ids = {c["id"] for c in cases}
    for tc in PARTIAL:
        if tc not in ids:
            errors.append(f"Kısmi işaretli {tc} yok")
    errors += check_partial_marks(cases)
    for tc, _why in REGRESSION:
        if tc not in ids:
            errors.append(f"Regresyon setindeki {tc} yok")
    errors += check_test_locations(cases)
    return errors


_PARTIAL_MARK = re.compile(r"\(kısmi – (kalan kısım [^)]+)\)", re.IGNORECASE)


def check_partial_marks(cases: list[dict]) -> list[str]:
    """Test_Design tablosundaki "(kısmi – kalan kısım …)" işareti ``PARTIAL`` ile aynı olmalı.

    PR #12 incelemesi: v1.13'te §0.5 ve ``PARTIAL`` güncellenmiş, tablo satırları eski kalmıştı
    (TC-I-48/49 hâlâ kısmi, TC-I-42/TC-S-09/TC-S-11 işaretsiz). Tablo satırı Test_Cases'teki
    "Beklenen sonuç" sütununa aynen geçtiği için iki kaynak birbirini tutmalı.
    """
    errors = []
    for c in cases:
        marks = _PARTIAL_MARK.findall(c["expected"])
        note = PARTIAL.get(c["id"])
        if note is None:
            if marks:
                errors.append(f"{c['id']}: tabloda kısmi işaretli ama PARTIAL'da yok")
            continue
        expected = note.split(":", 1)[0].removeprefix("Kısmi – ")
        if marks != [expected]:
            errors.append(f"{c['id']}: tablodaki işaret {marks}, PARTIAL '{expected}' diyor")
    return errors


APP_DIR = SOURCE.resolve().parents[2] / "03_Application"
_TC_TEST = re.compile(r"test_tc_([uisn])_(\d+)_")


def written_tests() -> set[str]:
    """03_Application/tests altındaki test fonksiyonları (``yol::ad``)."""
    import ast

    found = set()
    for path in (APP_DIR / "tests").rglob("test_*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
                found.add(f"{path.relative_to(APP_DIR).as_posix()}::{node.name}")
    return found


def check_test_locations(cases: list[dict]) -> list[str]:
    """PR #9 onay notu 3: "Planlanan test" sütunu gerçek testleri gösterir.

    * ``ACTUAL_TESTS``'teki her yol vardır.
    * ``test_tc_<seviye>_<no>_`` ile başlayan her test, o TC'nin sütununda yazılıdır (testin adı
      veya yeri plandan ayrıldıysa ``ACTUAL_TESTS``'e eklenmelidir).
    """
    written = written_tests()
    errors = [f"{tc}: '{path}' yok" for tc, paths in ACTUAL_TESTS.items()
              for path in paths if path not in written]
    column = {c["id"]: set(c["planned"].split("\n")) for c in cases}
    for test in sorted(written):
        match = _TC_TEST.search(test.split("::")[1])
        if not match:
            continue
        tc = f"TC-{match.group(1).upper()}-{int(match.group(2)):02d}"
        if tc in column and test not in column[tc]:
            errors.append(f"{tc}: '{test}' Planlanan test sütununda yok")
    return errors

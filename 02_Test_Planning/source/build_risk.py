"""02_Test_Planning/Risk_Analysis.xlsx dosyasını üretir (openpyxl).

Kullanım (depo kökünden, .venv etkinken):
    python 02_Test_Planning/source/build_risk.py

Skor, Seviye ve Test önceliği hücreleri Excel formülüdür; olasılık veya etki
Excel'de değiştirildiğinde kendiliğinden güncellenir. "Gereksinim_Önceliği"
sayfasındaki skor/seviye de Riskler sayfasına formülle bağlıdır; yalnızca
"Test sırası" bu script çalıştırıldığında hesaplanır (değişiklikten sonra
script yeniden çalıştırılır).
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # openpyxl yalnızca yazarken yüklenir; tc_source verisi CI testinde okunur
    from openpyxl import Workbook

TARGET = Path(__file__).resolve().parents[1] / "Risk_Analysis.xlsx"
ESRA, HULYA, EKIP = "Esra Torun", "Hülya Cerit", "Esra Torun, Hülya Cerit"
VISION = "Kaynak: Project Vision v1.0 Bölüm 7. "

# (ID, Tür, Açıklama, İlgili gereksinim, Olasılık, Etki, Önlem, Sorumlu)
RISKS = [
    ("R-01", "Ürün", VISION + "Fotoğraftan tanıma doğruluğunun düşük kalması.",
     "FR-04, NFR-03, BR-11", 4, 3,
     "Sonuç kullanıcı onayı olmadan kaydedilmez; metinle arama her zaman alternatif. "
     "10 fotoğraflık ön deneme (TC-N), gerekirse Change Request.", ESRA),
    ("R-02", "Ürün", VISION + "AI servisinin erişilemez olması veya ücret/kota sınırı.",
     "FR-04, NFR-02, NFR-09", 3, 3,
     "Zaman aşımı ve hata mesajı (V-05); uygulamanın geri kalanı etkilenmez. "
     "FoodRecognizer mock ile servis kapalı testleri.", ESRA),
    ("R-03", "Ürün", VISION + "Sahte belgeyle uzman onaylanması.",
     "FR-09, FR-10, BR-02, BR-09", 2, 5,
     "Admin kontrol listesi, gerekçeli ret; belge türü içerikle kontrol (NFR-06).", ESRA),
    ("R-04", "Ürün", VISION + "Sağlık verisinin yetkisiz kişilerce görülmesi.",
     "NFR-05, BR-13, FR-15", 2, 5,
     "Rol bazlı erişim; uzman yalnızca aktif danışanının verisini görür. "
     "Teknik uygulama riski R-08'de ayrıca değerlendirilir.", ESRA),
    ("R-05", "Proje", VISION + "Kapsamın süreye sığmaması.",
     "Tümü", 3, 4,
     "Kapsam dışı liste ve önceliklendirme (Yüksek önce); risk tabanlı test sırası.", EKIP),
    ("R-06", "Ürün", "Son kontenjana eşzamanlı iki abonelik isteğinde kontenjanın 20'yi aşması "
     "(sayım ve ekleme ayrı adımlarsa yarış durumu).",
     "BR-04, FR-12, NFR-08", 3, 4,
     "Kontenjan kontrolü ve ekleme tek transaction'da, kilitli/koşullu yazma; "
     "eşzamanlı istek testi (error guessing).", ESRA),
    ("R-07", "Ürün", "Abonelik oluşturma ile özel oda açmanın tek transaction olmaması; "
     "hata durumunda yarım kayıt kalması.",
     "NFR-08, FR-12, FR-13", 3, 5,
     "Tek transaction; oda adımına hata enjekte eden entegrasyon testi; "
     "yeniden başlatma testi.", ESRA),
    ("R-08", "Ürün", "Bir uç noktada yetki kontrolünün eksik kalması veya BR-13 durum/pencere "
     "kontrolünün yanlış uygulanması sonucu sağlık verisine yetkisiz erişim "
     "(R-04'ün uygulama düzeyindeki karşılığı).",
     "BR-13, NFR-05, FR-02, FR-15, FR-20, FR-21", 3, 5,
     "Merkezi yetki bağımlılığı; her korumalı uç nokta için 401/403 testi; "
     "en az 10 yetkisiz erişim senaryosu, hedef %100 ret.", ESRA),
    ("R-09", "Ürün", "Kalori/makro/net kalori hesabında yuvarlama hatası "
     "(float kullanımı, half-up yerine banker's rounding; 4.05 gibi sınırlar).",
     "BR-12, FR-03, FR-07, FR-08", 4, 4,
     "Decimal + ROUND_HALF_UP zorunlu; AC değerleriyle beklenen değer testleri; "
     "x.x5 sınır testleri; kodda float taraması.", ESRA),
    ("R-10", "Ürün", "Zamana bağlı kuralların yanlış çalışması: BR-05 30 gün bitişi, "
     "BR-06 72 saat sınırı, BR-08 7 gün penceresi; saat dilimi ve gece yarısı kayması.",
     "BR-05, BR-06, BR-08, FR-12, FR-05, FR-06, FR-07", 4, 4,
     "Tek clock bağımlılığı, testlerde sabit saat; Europe/Istanbul; 71:59/72:00/72:01 "
     "ve bugün±sınır testleri; V-01, V-02 varsayımları; CI süreç saat dilimi UTC "
     "(sunucu UTC iken kayma denenir).", ESRA),
    ("R-11", "Ürün", "BR-01 yaş sınırının yanlış hesaplanması (doğum günü bugün/yarın, "
     "saat dilimi).",
     "BR-01, FR-01", 3, 4,
     "Yaş fonksiyonu clock'tan İstanbul tarihini okur; dün/bugün/yarın BVA; "
     "uzmanlar için de aynı kontrol (V-06).", ESRA),
    ("R-12", "Ürün", "Dosya türünün yalnızca uzantıyla kontrol edilmesi ve HTML/script "
     "içeren metinlerin işlenerek gösterilmesi (XSS).",
     "NFR-06, FR-04, FR-09, FR-17, FR-19, BR-09", 3, 4,
     "İçerik (magic byte) kontrolü; çıktıda HTML kaçışı; error guessing testleri; "
     "yalnızca kendi test ortamında güvenlik testi (CO-05).", ESRA),
    ("R-13", "Ürün", "AI yanıt süresi (%90'da ≤ 5 sn) ve doğruluk (≥ %70) hedeflerinin "
     "seçilen serviste karşılanamaması.",
     "NFR-02, NFR-03, FR-04", 4, 3,
     "Servis seçimi ilk hafta 10 fotoğraflık ön denemeyle; 10 sn zaman aşımı; "
     "hedef tutmazsa Change Request (NFR-03 ölçüm yöntemi).", HULYA),
    ("R-14", "Ürün", "20 eşzamanlı kullanıcıda akış, uzman listesi ve besin aramasının "
     "p95 ≤ 2 sn / hata ≤ %1 hedefini aşması (SQLite, indeks eksikliği).",
     "NFR-01, FR-03, FR-11, FR-17", 2, 3,
     "Sayfalama ve indeksler; Locust ile 5 dk yük testi; yük verisi 1000/50/200.", HULYA),
    ("R-15", "Ürün", "BR-07 yeniden başvuru kurallarının (7 gün, 3 hak, PENDING varken) "
     "yanlış uygulanması.",
     "BR-07, FR-09, FR-10", 2, 3,
     "Karar tablosu testleri (R1–R5) ve durum geçişi testleri.", ESRA),
    ("R-16", "Proje", "10 günlük takvimin (03.12–12.12) yetmemesi; test ve raporların "
     "geliştirmeye sıkışması.",
     "Tümü", 4, 4,
     "Risk tabanlı sıra; günlük ILERLEME.md takibi; kapsam dışı listeye bağlılık; "
     "testler geliştirmeyle birlikte yazılır.", EKIP),
    ("R-17", "Proje", "Sıralı çalışma ve M3 sonrası devirde bilgi kaybı "
     "(yarım iş, belgelenmemiş karar).",
     "Tümü", 3, 4,
     "ILERLEME.md devir notları; PR açıklamaları; devir öncesi tüm testler yeşil; "
     "karşılıklı PR incelemesi.", EKIP),
    ("R-18", "Proje", "Bağımsız UAT grubuna bağımlılık: eşleştirme gecikmesi veya grubun "
     "08–09.12 penceresinde müsait olmaması.",
     "NFR-07, BG-08", 3, 4,
     "Eşleştirmeyi erken netleştirme; UAT senaryolarını v1.0'dan önce paylaşma; "
     "yedek zaman aralığı.", HULYA),
    ("R-19", "Proje", "NFR-07 için ekip dışından 3 gönüllü bulunamaması.",
     "NFR-07", 3, 3,
     "Gönüllüleri planlama aşamasında belirleme; kısa (≤ 15 dk) oturum; "
     "uzaktan ekran paylaşımlı seçenek.", HULYA),
    ("R-20", "Proje", "SRS belirsizliklerine dayalı varsayımların (V-01..V-16: iade sınırı, "
     "abonelik bitişi, AI aday eşleme, uzman başvuru ekranı, AI hata kodları, uzman yaş/KVKK, "
     "hata mesajı metinleri, takvim günü, MB tanımı, 400/413, 409 çakışmaları, yüzde "
     "yuvarlama, boy/kilo hassasiyeti, tam sayı miktar ve yakılan kalori, uzmanlık alanı = "
     "uzman türü, e-posta harf duyarsızlığı) işveren beklentisinden farklı çıkması; yeniden çalışma.",
     "BR-06, BR-05, AS-03, BR-11, UI-02, FR-09, SRS 5.3, FR-01, BR-01, UI-04, SRS 5.2, "
     "BR-07, BR-08, BR-13, FR-04, FR-17, BR-09, SRS 6.2, AC-10.3, BR-04, SRS 6.1, FR-06, "
     "FR-16, FR-03, FR-07, FR-11, BR-03", 3, 3,
     "Varsayımlar dayanaklarıyla STP §15, Test_Design §8 ve ILERLEME.md'de kayıtlı; testlerde "
     "V-xx ile izlenir; farklı yanıtta Change Request + retest + regresyon.", EKIP),
    ("R-21", "Ürün", "Topluluk etkileşim kurallarının delinmesi: çift beğeni, kendini takip, "
     "başkasının gönderisini silme.",
     "FR-17, FR-18, FR-19", 3, 2,
     "Benzersizlik kısıtı (kullanıcı-gönderi beğenisi); sahiplik kontrolü; "
     "error guessing testleri.", ESRA),
    ("R-22", "Proje", "Tek geliştiricide iş yükü ve araç kullanım sınırları nedeniyle takvim "
     "kayması (görev dağılımı 05.12.2026: M1–M7 geliştirmesi tek kişide, R-17'nin yerine).",
     "Tümü", 4, 4,
     "Modül başına küçük PR'lar; günlük ILERLEME takibi.", ESRA),
    # v1.1 – CR-01 (FR-21 Verilerimi indir) ile eklenen riskler (Change_Request.pdf §5).
    ("R-23", "Ürün", "Veri indirmede (FR-21) başka kullanıcının öğün/su/egzersiz kaydının CSV'ye "
     "girmesi: sorguda kullanıcı filtresinin eksik kalması veya kimlik parametresiyle başkasının "
     "verisinin istenebilmesi (sağlık verisi sızıntısı).",
     "FR-21, NFR-05", 2, 5,
     "Uç noktada kimlik parametresi yok (V-56), her sorgu oturum sahibine filtreli; yalnızca USER "
     "rolü; TC-I-69 (iki kullanıcı, userId/user_id/id yok sayılır), TC-N-28 (401/403).", ESRA),
    ("R-24", "Ürün", "CSV injection: indirilen dosyada formülle başlayan metnin Excel'de "
     "çalışması (ör. =HYPERLINK ile veri sızdırma).",
     "FR-21, NFR-06", 2, 4,
     "Metin hücresi = + - @ ile başlıyorsa başına ' öneki eklenir (V-59); TC-U-118, TC-N-29. Kalan: sekme/CR ile "
     "başlayan hücre kaçışlanmaz (talepte yok); metin hücreleri bugün seed ve sabit etiketlerden gelir.",
     ESRA),
    ("R-25", "Ürün", "CSV'nin Excel'de yanlış açılması: Türkçe karakter bozulması, sütunların "
     "ayrılmaması veya ondalık/tarih yanlış yorumlanması (Türkçe dışı yerel ayar dahil).",
     "FR-21", 3, 2,
     "UTF-8 BOM, ';' ayraç, ondalık virgül, GG.AA.YYYY (V-57); TC-U-117, TC-I-67, TC-S-20. Kalan: "
     "İngilizce yerel ayarlı Excel'de ';' ayrılmayabilir (Veri > Metni Sütunlara ile açılır).", ESRA),
    ("R-26", "Ürün", "Çok kayıtlı kullanıcıda indirmenin yavaşlaması veya belleği zorlaması "
     "(tüm kayıtlar tek yanıtta, bellekte üretilir).",
     "FR-21, NFR-01", 2, 2,
     "Tarih aralığı ile daraltma (V-56); kayıt sayısı kullanıcı başına sınırlı (günde birkaç kayıt). "
     "NFR-01 yük profilinde yok; v1.1'de ölçülmedi (kalan risk).", ESRA),
    # Adım 8-B – NFR-02/NFR-03 resmi ölçümü (v1.1 kodu 2aa8350; System_Test_Report "Adım 8-B").
    ("R-27", "Ürün", "Fotoğraftan tanıma hedeflerinin v1.1'de karşılanmaması (R-13 gerçekleşti): "
     "Adım 8-B resmi ölçümünde NFR-03 isabeti %60,00 (hedef ≥ %70), NFR-02'de ≤ 5 sn oranı %43,33 "
     "(hedef ≥ %90); isteklerin bir kısmı 10 sn zaman aşımına (504) veya servis hatasına (503) düştü. "
     "Fotoğraflar servise küçültülmeden gönderiliyor (ai_50 fotoğraflarının çoğu yüksek çözünürlüklü; "
     "boyutlar System_Test_Report \"Adım 8-B\").",
     "NFR-02, NFR-03, FR-04", 5, 3,
     "Kullanıcı onayı olmadan kayıt yok, metinle arama her zaman alternatif (V-05). Önerilen aksiyonlar: "
     "SRS NFR-03 gereği Change Request (işleniş kararı ekipte bekliyor); görseli servise göndermeden "
     "önce küçültme, model/zaman aşımı ayarlarının incelenmesi (ayrı Issue kararı ekipte); düzeltmeden "
     "sonra TC-N-02 ve TC-N-05 aynı setle ve aynı kuralla (§7.1) yeniden koşulur. Uygulandı "
     "(12.12.2026): görsel küçültme ve süre aşımında arka plan işinin iptali BUG-011 (Issue #27, PR #28, "
     "V-62) ile yapıldı; TC-N-02 ve TC-N-05 yeniden koşuldu ve Pass; Change Request gerekmedi.", ESRA),
    # BUG-011 (Issue #27) düzeltmesi sonrası ölçüm (main 1a32241; System_Test_Report
    # "Düzeltme sonrası ölçüm"): kalan servis dalgalanması ayrı risk olarak izlenir.
    ("R-28", "Ürün", "Gemini kota / servis dalgalanması: düzeltme sonrası NFR-03 ölçümünde 50 isteğin "
     "8'i servis hatasıyla (504: 5, 503: 3) sonuçlandı ve §7.1 gereği isabetsiz sayıldı; ücretsiz katman "
     "kotası ve servis yükü sonucu koşudan koşuya değiştirebilir, NFR-03 marjı (hedef %70) bu hatalara "
     "duyarlıdır.",
     "NFR-02, NFR-03, FR-04", 3, 2,
     "Hata kullanıcıya anlaşılır mesajla döner, metinle arama her zaman kullanılabilir (V-05); 10 sn "
     "toplam süre ve arka plan işinin iptali (V-62). Ölçümde hatalar tekrar denenmez (§7.1); teslim "
     "öncesi ölçüm koşulları (katman, saat) kayda geçirilir. Kanıt: "
     "05_Dynamic_Testing/NFR03_Olcum_v1_1_duzeltme/.", ESRA),
]

# Varsayılan durum "Açık"; burada yalnızca farklı olanlar.
STATUS = {
    "R-17": "Kapandı – devir yapılmadı (05.12.2026 görev dağılımı; yerine R-22)",
    "R-13": "Gerçekleşti – Adım 8-B ölçümü (12.12.2026); izleme R-27. Düzeltme sonrası ölçümde "
            "(BUG-011, 1a32241) hedefler karşılandı; Change Request gerekmedi",
    "R-27": "Kapandı – BUG-011 düzeltmesi (PR #28, main 1a32241) sonrası tek koşuda NFR-03 "
            "41/50 = %82,00, NFR-02 28/30 = %93,33 (p90 4,30 sn); kanıt 05_Dynamic_Testing/"
            "NFR03_Olcum_v1_1_duzeltme/, NFR02_Olcum_v1_1_duzeltme/. BUG-011 retest Pass (Hülya Cerit, "
            "Issue #27 yorumu 12.12.2026 19:37; PR #29 onayı), BUG-011 Closed (12.12.2026); kalan "
            "dalgalanma R-28",
}

# (ID, kısa başlık, SRS önceliği, ilgili risk ID'leri)
REQUIREMENTS = [
    ("FR-01", "Kayıt, KVKK onayı, profil", "Yüksek", ["R-11", "R-12"]),
    ("FR-02", "Giriş / çıkış", "Yüksek", ["R-08"]),
    ("FR-03", "Besin arama ve hesaplama", "Yüksek", ["R-09", "R-14"]),
    ("FR-04", "Fotoğraftan tanıma", "Yüksek", ["R-01", "R-02", "R-12", "R-13", "R-27", "R-28"]),
    ("FR-05", "Öğün ekleme/düzenleme/silme", "Yüksek", ["R-09", "R-10"]),
    ("FR-06", "Su hedefi ve kaydı", "Orta", ["R-10"]),
    ("FR-07", "Egzersiz kaydı", "Yüksek", ["R-09", "R-10"]),
    ("FR-08", "Enerji dengesi", "Orta", ["R-09", "R-10"]),
    ("FR-09", "Uzman kaydı ve belge", "Yüksek", ["R-03", "R-12", "R-15"]),
    ("FR-10", "Admin onay/ret", "Yüksek", ["R-03", "R-08", "R-15"]),
    ("FR-11", "Uzman listeleme", "Yüksek", ["R-06", "R-14"]),
    ("FR-12", "Abonelik ve iptal", "Yüksek", ["R-06", "R-07", "R-10"]),
    ("FR-13", "Özel oda mesajlaşma", "Yüksek", ["R-07", "R-08", "R-10"]),
    ("FR-14", "Program atama", "Yüksek", ["R-08", "R-10"]),
    ("FR-15", "Danışan kayıtlarını görme, günlük özet", "Yüksek", ["R-04", "R-08"]),
    ("FR-16", "Program maddesi işaretleme", "Düşük", ["R-10"]),
    ("FR-17", "Gönderi paylaşma ve akış", "Orta", ["R-12", "R-14", "R-21"]),
    ("FR-18", "Takip etme", "Düşük", ["R-21"]),
    ("FR-19", "Beğeni ve yorum", "Orta", ["R-12", "R-21"]),
    ("FR-20", "Admin kullanıcı yönetimi (SRS eki, V-49, V-50)", "Yüksek", ["R-04", "R-08"]),
    ("FR-21", "Verilerimi indir (CR-01, SRS eki, V-56..V-61)", "Yüksek",
     ["R-04", "R-08", "R-23", "R-24", "R-25", "R-26"]),
    ("NFR-01", "Performans", "Orta", ["R-14"]),
    ("NFR-02", "AI yanıt süresi", "Orta", ["R-02", "R-13", "R-27", "R-28"]),
    ("NFR-03", "AI doğruluğu", "Orta", ["R-01", "R-13", "R-27", "R-28"]),
    ("NFR-04", "Şifre saklama", "Yüksek", ["R-04"]),
    ("NFR-05", "Erişim kontrolü", "Yüksek", ["R-04", "R-08"]),
    ("NFR-06", "Girdi doğrulama", "Yüksek", ["R-12"]),
    ("NFR-07", "Kullanılabilirlik", "Orta", ["R-18", "R-19"]),
    ("NFR-08", "Kalıcılık ve transaction", "Yüksek", ["R-07", "R-06"]),
    ("NFR-09", "Hata yönetimi", "Yüksek", ["R-02"]),
    ("NFR-10", "Bakım yapılabilirlik (kapsam, CC)", "Orta", ["R-16"]),
]

PROB_SCALE = [
    (1, "Çok düşük", "Gerçekleşmesi beklenmiyor; benzer projede görülmedi."),
    (2, "Düşük", "Nadiren; yalnızca olağan dışı koşulda."),
    (3, "Orta", "Projede gerçekleşmesi makul; benzer işlerde görülür."),
    (4, "Yüksek", "Önlem alınmazsa büyük olasılıkla gerçekleşir."),
    (5, "Çok yüksek", "Neredeyse kesin; belirtileri şimdiden var."),
]
IMPACT_SCALE = [
    (1, "Önemsiz", "Görünür etkisi yok; kozmetik."),
    (2, "Küçük", "Geçici çözümü olan küçük işlev kaybı; takvime etkisi < yarım gün."),
    (3, "Orta", "Bir işlev hatalı/eksik; bir AC veya NFR hedefi tutmayabilir; ≈ 1 gün kayıp."),
    (4, "Büyük", "Bir BR/FR ihlali veya yanlış hesap; birden fazla AC başarısız; teslim tarihi riske girer."),
    (5, "Kritik", "Sağlık verisi sızıntısı, veri kaybı/tutarsızlığı veya teslimin yapılamaması; Critical hata."),
]
LEVEL_SCALE = [
    ("Yüksek", "Skor ≥ 15", "P1 – ilk test edilir; çıkışta açık Critical hata kalamaz"),
    ("Orta", "8 ≤ Skor ≤ 14", "P2 – Yüksek sonrası"),
    ("Düşük", "Skor ≤ 7", "P3 – en son; süre kalırsa genişletilir"),
]
LEVEL_RANK = {"Yüksek": 0, "Orta": 1, "Düşük": 2}

def style_sheet(ws, widths: list[int]) -> None:
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def level_of(score: int) -> str:
    if score >= 15:
        return "Yüksek"
    return "Orta" if score >= 8 else "Düşük"


def priority_of(level: str) -> str:
    return {"Yüksek": "P1", "Orta": "P2"}.get(level, "P3")


def cached_values(risk_rows: dict[str, int]) -> dict[str, dict[str, object]]:
    """Formül hücrelerinin hesaplanmış değeri (Riskler G/H/J, Gereksinim_Önceliği E/F); formüllerle
    aynı kural (level_of, priority_of). Hücre içeriği/biçimi değişmez, yalnızca önbellek yazılır."""
    scores = {rid: p * i for rid, _, _, _, p, i, _, _ in RISKS}
    risks: dict[str, object] = {}
    for rid, r in risk_rows.items():
        level = level_of(scores[rid])
        risks.update({f"G{r}": scores[rid], f"H{r}": level, f"J{r}": priority_of(level)})
    reqs: dict[str, object] = {}
    for n, (_req, _t, _p, rids) in enumerate(REQUIREMENTS, start=2):
        top = max(scores[x] for x in rids)
        reqs.update({f"E{n}": top, f"F{n}": level_of(top)})
    return {"Riskler": risks, "Gereksinim_Önceliği": reqs}


def build_risks(wb: Workbook) -> dict[str, int]:
    ws = wb.active
    ws.title = "Riskler"
    ws.append([
        "Risk ID", "Tür (Ürün/Proje)", "Risk açıklaması", "İlgili gereksinim",
        "Olasılık (1-5)", "Etki (1-5)", "Skor", "Seviye", "Önlem",
        "Test önceliği", "Sorumlu", "Durum",
    ])
    rows = {}
    for rid, kind, desc, reqs, prob, impact, action, owner in RISKS:
        r = ws.max_row + 1
        rows[rid] = r
        ws.append([
            rid, kind, desc, reqs, prob, impact,
            f"=E{r}*F{r}",
            f'=IF(G{r}>=15,"Yüksek",IF(G{r}>=8,"Orta","Düşük"))',
            action,
            f'=IF(H{r}="Yüksek","P1",IF(H{r}="Orta","P2","P3"))',
            owner, STATUS.get(rid, "Açık"),
        ])
    style_sheet(ws, [9, 11, 60, 26, 11, 9, 8, 10, 60, 11, 22, 24])
    return rows


def build_scale(wb: Workbook) -> None:
    from openpyxl.styles import Font

    ws = wb.create_sheet("Ölçek")
    ws.append(["Değer", "Olasılık", "Olasılık tanımı", "Etki", "Etki tanımı"])
    for (val, p_name, p_def), (_, i_name, i_def) in zip(PROB_SCALE, IMPACT_SCALE):
        ws.append([val, p_name, p_def, i_name, i_def])
    ws.append([])
    ws.append(["Seviye", "Skor aralığı (Olasılık × Etki)", "Test önceliği"])
    ws.cell(ws.max_row, 1).font = Font(bold=True)
    ws.cell(ws.max_row, 2).font = Font(bold=True)
    ws.cell(ws.max_row, 3).font = Font(bold=True)
    for row in LEVEL_SCALE:
        ws.append(list(row))
    style_sheet(ws, [10, 28, 55, 14, 70])
    ws.auto_filter.ref = "A1:E6"


def build_requirements(wb: Workbook, risk_rows: dict[str, int]) -> None:
    ws = wb.create_sheet("Gereksinim_Önceliği")
    ws.append([
        "Gereksinim", "Kısa başlık", "SRS önceliği", "İlgili riskler",
        "En yüksek risk skoru", "Risk seviyesi", "Test sırası",
    ])
    scores = {rid: p * i for rid, _, _, _, p, i, _, _ in RISKS}
    srs_rank = {"Yüksek": 0, "Orta": 1, "Düşük": 2}
    ordered = sorted(
        REQUIREMENTS,
        key=lambda q: (
            LEVEL_RANK[level_of(max(scores[r] for r in q[3]))],
            -max(scores[r] for r in q[3]),
            srs_rank[q[2]],
            q[0].startswith("NFR"),
            q[0],
        ),
    )
    order = {q[0]: n for n, q in enumerate(ordered, start=1)}
    for req, title, prio, risks in REQUIREMENTS:
        r = ws.max_row + 1
        refs = ",".join(f"Riskler!G{risk_rows[x]}" for x in risks)
        ws.append([
            req, title, prio, ", ".join(risks),
            f"=MAX({refs})",
            f'=IF(E{r}>=15,"Yüksek",IF(E{r}>=8,"Orta","Düşük"))',
            order[req],
        ])
    style_sheet(ws, [12, 36, 12, 24, 14, 12, 10])
    note_row = ws.max_row + 2
    ws.cell(note_row, 1, (
        "Test sırası: önce risk seviyesi, sonra en yüksek skor, sonra SRS önceliği. "
        "Skor ve seviye formüldür; sıra build_risk.py çalıştırıldığında hesaplanır."
    ))


def main() -> None:
    from openpyxl import Workbook

    wb = Workbook()
    risk_rows = build_risks(wb)
    build_scale(wb)
    build_requirements(wb, risk_rows)
    wb.calculation.fullCalcOnLoad = True
    wb.save(TARGET)
    import xlsx_onbellek

    xlsx_onbellek.onbellek_yaz(TARGET, cached_values(risk_rows))
    highs = [rid for rid, *_, p, i, _a, _o in RISKS if p * i >= 15]
    print(f"{TARGET.name} yazıldı: {len(RISKS)} risk, Yüksek: {', '.join(highs)}; "
          "formül önbelleği dolu")


if __name__ == "__main__":
    main()

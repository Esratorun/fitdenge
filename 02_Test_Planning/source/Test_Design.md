# FitDenge – Test Tasarımı (Test Design Specification)

| Alan | Değer |
|---|---|
| Sürüm | v1.25 – 12.12.2026 (§7.1 uygulanış notuna BUG-011 düzeltmesi sonrası yeniden ölçüm eklendi – TC-N-02 ve TC-N-05 `main` 1a32241'de aynı set ve aynı kuralla birer kez koşuldu; kural ve beklenen sonuçlar değişmedi); v1.24 – 12.12.2026 (BUG-011 (Issue #27): V-62 eklendi, §8; §3.2'ye regresyon notu – `test_bug011_*` testleri: görsel uzun kenar 1600 px'e küçültülür, EXIF yönü, JPEG kalitesi, küçük görsel olduğu gibi; 10 sn toplam süre, 504, geç gelen sonuç yok sayılır, sonraki istek etkilenmez; yeni TC numarası verilmedi; TC-N-02, TC-N-04, TC-N-05 kural ve beklenen sonuçları değişmedi); v1.23 – 12.12.2026 (Adım 8-B: §7.1'e resmi ölçümün uygulanış notu – TC-N-02 ve TC-N-05 `Test_Data/ai_50` setiyle v1.1 kodunda koşuldu; kural ve beklenen sonuçlar değişmedi); v1.22 – 12.12.2026 (v1.1: Change Request CR-01 – FR-21 "Verilerimi indir", SRS eki `01_Requirements/SRS_Ek_FR-21.md`: §3.6 karar tablosu ve TC-U-117..TC-U-119, TC-I-67..TC-I-71; §5 TC-S-20; §7 TC-N-28, TC-N-29, TC-N-08 kapsamına `/me/data-export`; Issue #22 (BUG-010) regresyonu: §3.5 TC-U-120, TC-I-72; V-55..V-61 eklendi, §8); v1.21 – 12.12.2026 (Adım 8-A: V-51..V-54 eklendi, §8; TC-N-01 izine V-35, V-51..V-54); v1.20 – 12.12.2026 (FR-20 admin kullanıcı yönetimi – SRS eki `01_Requirements/SRS_Ek_FR-20.md`: §3.5 karar tablosu ve TC-U-114..TC-U-116, TC-I-59..TC-I-66; §7 TC-N-26, TC-N-27, TC-N-08/09 kapsamına `/admin/users`; V-49, V-50 eklendi, §8); v1.19 – 09.12.2026 (PR #18 incelemesi: BUG-007 (Issue #19) regresyon testleri `test_bug007_*` – "Takip Ettiklerim"deyken paylaşımdan sonra akış "Tümü"ye geçer ve yeni gönderi en üstte (UC-06 3, AC-11.4), seçili filtre ayrı görünür; yeni varsayım yok); v1.18 – 08.12.2026 (M7: V-43..V-48 eklendi, §8; TC-I-54, TC-I-58, TC-N-08, TC-N-18, TC-N-23 tamamlandı, kısmi işaretleri kaldırıldı – kısmi TC kalmadı, §0.5; TC-S-12, TC-S-13, TC-S-14, TC-I-56, TC-N-16, TC-N-23 izlerine V-43..V-48); v1.17 – 07.12.2026 (PR #13 incelemesi: V-35 ve V-38 ek açıklamaları – BUG-004, BUG-005, BUG-006 regresyon testleri; V-42 eklendi, §8); v1.16 – 07.12.2026 (V-35..V-41 eklendi, §8; M6'da TC-I-42, TC-S-09, TC-S-11 tamamlandı, işaretleri kaldırıldı; TC-I-54 kısmi – kalan kısım M7; TC-N-18 kalan kısım M7; TC-N-08'e M6 uç noktaları; V-31 M6 notuyla güncellendi; §0.5); v1.15 – 07.12.2026 (V-34 eklendi, §8; TC-N-19 beklenen sonucu V-34 katı kuralına göre; PR #11 inceleme notu 6); v1.14 – 07.12.2026 (test tablolarındaki kısmi işaretleri §0.5 ve v1.13 ile hizalandı: TC-I-48, TC-I-49 işareti kaldırıldı; TC-N-08 ve TC-N-23 kalan kısım M7, TC-N-18 kalan kısım M6, M7; TC-I-42, TC-S-09, TC-S-11 kısmi – kalan kısım M6; PR #12 incelemesi); v1.13 – 06.12.2026 (V-30..V-33 eklendi, §8; M5'te TC-I-48, TC-I-49 tamamlandı; TC-N-08 kalan kısım M7, TC-N-18 kalan kısım M6, M7, TC-N-23 kalan kısım M7; TC-I-42, TC-S-09, TC-S-11 kısmi – kalan kısım M6; §0.5); v1.12 – 06.12.2026 (§4.2 diyagram ve tablo: yeniden başvuru yeni PENDING kaydıdır, REJECTED kayıt son durumda kalır; V-25 gerekçesine SRS 6.3 açıklaması, §8; PR #9 onay notu 2); v1.11 – 06.12.2026 (§4.2 TC-I-51/52 paragrafı "M4'te tamamlandı" olarak düzeltildi; PR #9 onay notu 1); v1.10 – 06.12.2026 (V-25..V-29 eklendi, §8; M4'te TC-I-51, TC-I-52 tamamlandı; TC-I-48, TC-I-49 kısmi – kalan kısım M5; TC-I-58 kalan kısım M7; TC-N-18 kalan kısım M5, M6, M7; §0.5); v1.9 – 06.12.2026 (TC-N-08 ve TC-N-18 kısmi işaretlendi, §0.5; PR #7 onay notu 2); v1.8 – 05.12.2026 (V-22, V-23, V-24 eklendi; M3'te TC-I-22 ve TC-N-12 tamamlandı, TC-N-23 kalan kısmı M5, M7; §0.5); v1.7 – 05.12.2026 (TC-I-22, TC-I-58, TC-N-12, TC-N-23 kısmi işaretlendi, §0.5; PR #5 onay notu 3); v1.6 – 05.12.2026 (§7.1 AI ölçüm kuralı: servis hatası tekrar denenmez, isabetsiz / hedefi karşılamayan sayılır – TC-N-02, TC-N-04, TC-N-05; PR #5 onay notu 2); v1.5 – 05.12.2026 (V-20, V-21 eklendi; PR #3 onay notları 1–2); v1.4 – 05.12.2026 (V-17..V-19 eklendi; TC-U-113 eklendi; TC-I-01, TC-I-13, TC-I-14, TC-S-01 V-18/V-19'a göre güncellendi; TC-N-17 beklenen sonucu tasarıma göre güncellendi; TC-I-51/52 kısmi işaretlendi; PR #3 kararları); v1.3 – 04.12.2026 (V-16 eklendi; TC-I-05 V-16'ya göre güncellendi; PR #2 incelemesi); v1.2 – 03.12.2026 (V-14, V-15 eklendi; TC-S-08 V-15'e göre güncellendi; §9 dışlama yeri `pyproject.toml`); v1.1 – 03.12.2026 (V-07..V-13 eklendi); v1.0 – 03.12.2026 ilk sürüm |
| Hazırlayanlar | Esra Torun, Hülya Cerit |
| Dayanak | SRS v1.0, User Stories v1.0, Use Case Specifications v1.0, Project Vision v1.0 |
| Üst belge | Software_Test_Plan.md (STP) |
| Esas alınan standart | ISO/IEC/IEEE 29119-4 (test teknikleri) |

## 0. Okuma kılavuzu

### 0.1 Test ID şeması

| Önek | Seviye | Açıklama |
|---|---|---|
| TC-U-xx | Unit | Tek fonksiyon/sınıf; veritabanı ve HTTP yok; saat (clock) sabitlenir |
| TC-I-xx | Integration | API + veritabanı (FastAPI TestClient/httpx, geçici SQLite); AI servisi mock |
| TC-S-xx | System | Uçtan uca kullanıcı akışı (API dizisi veya tarayıcı) |
| TC-N-xx | Fonksiyonel olmayan | NFR ölçümleri (yük, güvenlik, kalıcılık, kullanılabilirlik, kapsam) |
| TC-A-xx | UAT senaryosu | Bağımsız UAT grubunun yürüttüğü kabul senaryosu |

Bu ID'ler sonraki adımda `Test_Cases.xlsx` içinde aynen kullanılır. Tüm ID'lerin
gereksinimleriyle listesi `test_id_listesi.md` dosyasındadır; o dosya bu belgeden
`build_test_id_list.py` ile üretilir (elle düzenlenmez).

### 0.2 Tablo düzeni ve ortak kurallar

Her tasarım tablosu aynı beş sütunu kullanır: **Test ID | Girdi / koşul | Beklenen sonuç |
+/− | İzlenen ID**. "+" pozitif (kabul edilmesi gereken), "−" negatif (reddedilmesi
gereken) testtir.

Ortak beklenen sonuçlar (her negatif testte ayrıca geçerlidir, tabloda tekrarlanmaz):

- **R-400**: HTTP 400, gövde `{code, message, fieldErrors}`; `fieldErrors` ilgili alanı
  içerir; veritabanında kayıt oluşmaz/değişmez; 500 dönmez (NFR-06, NFR-09).
- Mesaj metni kabul kriterinde (AC) verilmişse birebir beklenir ve tabloda tırnak içinde
  yazılır. AC'de metni verilmeyen alanlarda mesaj AC üslubunda Türkçe yazılır; test
  HTTP kodunu ve `fieldErrors` içindeki alan adını doğrular, metni doğrulamaz (**V-07**).
- HTTP kodları: geçersiz girdi, tür ve içerik hatası 400; boyut aşımı 413 (**V-10**);
  durum ve kural çakışması 409 (**V-11**).
- Başarılı yanıtın kesin kodu (200/201) SRS'te tanımlı değildir; "2xx" yazılır.

### 0.3 Sabit test saati

Zamana bağlı tüm testler sabitlenebilir saat (clock) bağımlılığıyla yürütülür. Aksi
belirtilmedikçe **T0 = 08.12.2026 10:00 (Europe/Istanbul)**, "bugün" = 08.12.2026.

### 0.4 Varsayım gösterimi

SRS'in tek anlamlı olmadığı noktalarda beklenen sonuç, kayıtlı varsayımlara (V-01..V-21,
§8 ve STP §15) göre yazılır ve İzlenen ID sütununda V-xx belirtilir. Varsayımlar işveren
belgelerine dayanır; işveren farklı yanıt verirse ilgili varsayım Change Request ile
güncellenir.

### 0.5 Kısmi test case'ler

Birden fazla modülün uç noktasını kapsayan bazı test case'ler, ilgili modül geliştirildikçe
aynı test fonksiyonuna eklenerek tamamlanır. Tamamlanana kadar beklenen sonuç sütununda
"(kısmi – kalan kısım Mx)" yazar; Test_Cases.xlsx Yurutme_Kaydi sayfasının "Not" sütunu
hangi kısmın otomatikleştirildiğini ve kalan kısmın hangi modülde ekleneceğini gösterir
(kaynak: `tc_source.PARTIAL`). Kısmi TC'ler: TC-I-51, TC-I-52, TC-I-58, TC-N-23 (v1.7, PR #5
onay notu 3). Kalan kısım eklendiğinde işaret kaldırılır: TC-I-22 ve TC-N-12 M3'te tamamlandı;
TC-N-23'ün M3 kısmı (su, egzersiz) eklendi, kalan kısım M5, M7 (v1.8). TC-N-08 (kalan kısım M5,
M7) ve TC-N-18 (kalan kısım M4, M5, M6, M7) kısmi işaretlendi (v1.9, PR #7 onay notu 2). M4'te
TC-I-51 ve TC-I-52 tamamlandı; TC-I-58'in belge kısmı ve TC-N-18'in M4 girdileri eklendi (kalan
kısım sırasıyla M7 ve M5, M6, M7); TC-I-48 ve TC-I-49 uzman listesi (FR-11) M5'te geldiği için
kısmi işaretlendi (kalan kısım M5) (v1.10). M5'te TC-I-48 ve TC-I-49 tamamlandı (uzmanın listede
görünmemesi/görünmesi); TC-N-08'e M5 uç noktaları (kalan kısım M7), TC-N-18'e M5 girdileri (kalan
kısım M6, M7), TC-N-23'e abonelik (kalan kısım M7) eklendi; TC-I-42, TC-S-09 ve TC-S-11 odada
mesajlaşma (FR-13) M6'da geldiği için kısmi işaretlendi (kalan kısım M6, V-31) (v1.13). Bu değişiklikler v1.13'te yalnızca bu bölüme ve `tc_source.PARTIAL`'a yazılmıştı; test tablolarındaki satırlar v1.14'te hizalandı. M6'da TC-I-42, TC-S-09 ve TC-S-11 tamamlandı (odaya mesaj, salt okunur odada yazma reddi); TC-N-08'e ve TC-N-18'e M6 uç noktaları eklendi (kalan kısım M7); TC-I-54'ün mesaj ve günlük özet notu kısmı eklendi, gönderi ve yorum M7'de geldiği için kısmi işaretlendi (kalan kısım M7) (v1.16). M7'de TC-I-54 (gönderi ve yorum), TC-I-58 (gönderi görseli), TC-N-08 (topluluk uç noktaları), TC-N-18 (topluluk girdileri) ve TC-N-23 (topluluk ve V-46 erişim matrisi) tamamlandı; kısmi TC kalmadı, `tc_source.PARTIAL` boş (v1.18).

---

## 1. Denklik sınıfı bölümleme (EP)

### 1.1 FR-01 kayıt alanları

| Alan | Geçerli sınıflar | Geçersiz sınıflar |
|---|---|---|
| E-posta | biçimi geçerli ve kayıtlı değil | biçimsiz (@ yok); boş; zaten kayıtlı |
| Şifre | 8-64 karakter, ≥1 harf ve ≥1 rakam | <8; >64; harf yok; rakam yok |
| Boy | 100-250 cm | <100; >250; sayısal değil |
| Kilo | 30-300 kg | <30; >300; sayısal değil |
| Rol | Kullanıcı / Diyetisyen / Spor Koçu | listede olmayan (ör. Admin) |
| KVKK açık rıza | işaretli | işaretsiz |
| Doğum tarihi | 18 yaşını doldurmuş | 18 yaşını doldurmamış (BVA §2.1) |

Her geçersiz sınıf tek başına denenir; diğer alanlar geçerli sınıftan seçilir
(taban kayıt: "Ayşe Deneme", ayse@ornek.com, "Denge2026", 01.01.2000, 175 cm, 70 kg,
Kullanıcı, KVKK işaretli).

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-01 | Taban kayıt (tüm alanlar geçerli sınıfta) | 2xx; hesap oluşur; şifre hash'li saklanır; oturum açılır ve rolün ana sayfası döner (Kullanıcı → Bugün) | + | FR-01, AC-01.1, NFR-04, V-19 |
| TC-I-02 | Rol = Diyetisyen, Spor Koçu (uzman alanları geçerli) | 2xx; hesap ve PENDING başvuru oluşur | + | FR-01, FR-09, V-06 |
| TC-I-03 | E-posta "ayse.ornek.com" | R-400 (alan: e-posta) | − | FR-01, NFR-06 |
| TC-I-04 | E-posta boş | R-400 (alan: e-posta) | − | FR-01, NFR-06 |
| TC-I-05 | "ali@ornek.com" ile kayıtlı hesap varken aynı e-posta; ayrıca yalnızca harf büyüklüğü farklı "Ali@ornek.com" | Kayıt oluşmaz; "Bu e-posta zaten kayıtlı" (iki girdi için de) | − | FR-01, AC-01.2, V-16 |
| TC-I-06 | Şifre "Denge26" (7 karakter) | R-400 (alan: şifre) | − | FR-01, NFR-06 |
| TC-I-07 | Şifre 65 karakter (harf+rakam) | R-400 (alan: şifre) | − | FR-01, NFR-06 |
| TC-I-08 | Şifre "DengeDenge" (rakam yok) | R-400 (alan: şifre) | − | FR-01, NFR-06 |
| TC-I-09 | Şifre "12345678" (harf yok) | R-400 (alan: şifre) | − | FR-01, NFR-06 |
| TC-I-10 | Boy "abc" | R-400 (alan: boy) | − | FR-01, NFR-06, V-07 |
| TC-I-11 | Kilo "abc" | R-400 (alan: kilo) | − | FR-01, NFR-06 |
| TC-I-12 | Rol = "Admin" | R-400 (alan: rol); admin hesabı oluşmaz | − | FR-01, NFR-05, NFR-06 |
| TC-I-13 | KVKK kutusu işaretsiz | R-400 (alan: KVKK onayı) | − | FR-01, NFR-06, V-18 |
| TC-I-14 | Uzman rolüyle KVKK kutusu işaretsiz | R-400 (alan: KVKK onayı); başvuru oluşmaz | − | FR-01, FR-09, V-06, V-18 |

Şifre uzunluğu sınırları (8 ve 64) ile boy/kilo sınırları §2.2'de BVA ile ayrıca test edilir.

### 1.2 BR-09 belge türü

| Sınıf | Örnek | Beklenen |
|---|---|---|
| Geçerli | PDF, JPG, PNG (uzantı ve içerik uyumlu) | Kabul |
| Geçersiz – tür | DOCX, GIF | Ret |
| Geçersiz – içerik/uzantı uyumsuz | §6 error guessing (TC-I, .jpg uzantılı PDF/EXE) | Ret |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-01 | 1 MB PDF, 1 MB JPG, 1 MB PNG (her biri ayrı) | Belge doğrulaması geçer | + | BR-09, FR-09 |
| TC-U-02 | 1 MB DOCX | Ret; alan hatası (belge türü) | − | BR-09, FR-09, NFR-06 |
| TC-U-03 | 1 MB GIF | Ret; alan hatası (belge türü) | − | BR-09, FR-09, NFR-06 |

### 1.3 BR-10 metin uzunlukları ve "yalnızca boşluk"

| Alan | Geçerli sınıf | Geçersiz sınıflar |
|---|---|---|
| Gönderi metni | 1-500 anlamlı karakter | boş; yalnızca boşluk; >500 |
| Yorum | 1-300 anlamlı karakter | boş; yalnızca boşluk; >300 |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-04 | Gönderi metni 120 karakter | Geçerli | + | BR-10, FR-17 |
| TC-U-05 | Gönderi metni "     " (yalnızca boşluk) | Boş sayılır; ret | − | BR-10, FR-17, NFR-06 |
| TC-U-06 | Gönderi metni yalnızca sekme/satır sonu | Boş sayılır; ret | − | BR-10, FR-17, NFR-06 |
| TC-U-07 | Yorum 50 karakter | Geçerli | + | BR-10, FR-19 |
| TC-U-08 | Yorum "   " (yalnızca boşluk) | Boş sayılır; ret | − | BR-10, FR-19, NFR-06 |

Uzunluk sınırları §2.10'da BVA ile test edilir.

### 1.4 BR-12 hesaplama (EP + beklenen değer)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-09 | Pirinç pilavı 100 g: 130 kcal, P 2.7, K 28.0, Y 0.3; miktar 200 g | 260.0 kcal, P 5.4 g, K 56.0 g, Y 0.6 g | + | BR-12, FR-03, AC-02.1 |
| TC-U-10 | Koşu (MET 8.0), kilo 70 kg, 30 dk | 280 kcal (8.0 × 70 × 0.5) | + | BR-12, FR-07, AC-05.1 |
| TC-U-11 | Fitness (MET 5.0), kilo 45 kg, 30 dk → 112.5 | 113 kcal (half-up; banker's rounding 112 verirdi) | + | BR-12, FR-07 |
| TC-U-12 | Bisiklet (MET 6.8), 65 kg, 10 dk → 73.666… | 74 kcal; ara hesap Decimal, saat = dk/60 | + | BR-12, FR-07 |
| TC-U-13 | Ek A MET tablosu: yürüyüş 3.5, koşu 8.0, bisiklet 6.8, fitness 5.0, yüzme 6.0, diğer 4.0 | Her tür için 60 kg × 60 dk sonucu MET × 60 | + | BR-12, FR-07 |
| TC-U-14 | Alınan 1800, yakılan 280 | Net 1520 kcal | + | BR-12, FR-08, AC-05.2 |
| TC-U-15 | Alınan 0, yakılan 300 | Net −300 kcal (negatif net geçerli) | + | BR-12, FR-08 |
| TC-U-16 | Hesap modülü kaynak kodunda `float` kullanımı (statik kontrol) | Kalori/makro/para yolunda float yok; Decimal kullanılır | + | BR-12, NFR-10 |

---

## 2. Sınır değer analizi (BVA)

### 2.1 BR-01 yaş (T0 = 08.12.2026)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-17 | Doğum 07.12.2008 (18. doğum günü dün) | Kabul | + | BR-01, FR-01 |
| TC-U-18 | Doğum 08.12.2008 (18. doğum günü bugün) | Kabul (18 yaş doldu) | + | BR-01, FR-01 |
| TC-U-19 | Doğum 09.12.2008 (18. doğum günü yarın) | Ret; "18 yaşından küçükler kayıt olamaz" | − | BR-01, FR-01, AC-01.3 |
| TC-I-15 | Uzman rolüyle doğum 09.12.2008 | Ret; "18 yaşından küçükler kayıt olamaz"; başvuru oluşmaz | − | BR-01, FR-09, V-06 |

### 2.2 FR-01 ad soyad, şifre, boy ve kilo sınırları

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-20 | Şifre uzunluğu 7 / 8 / 64 / 65 (harf+rakam) | 7 ret, 8 kabul, 64 kabul, 65 ret | +/− | FR-01, NFR-06 |
| TC-U-21 | Boy 99 / 100 / 250 / 251 cm | 99 ret, 100 kabul, 250 kabul, 251 ret | +/− | FR-01, NFR-06, V-13 |
| TC-U-22 | Kilo 29 / 30 / 300 / 301 kg | 29 ret, 30 kabul, 300 kabul, 301 ret | +/− | FR-01, NFR-06, V-13 |
| TC-U-111 | Boy 175.5 cm (ondalık) | Ret; 400 (alan: boy) | − | FR-01, NFR-06, V-13, V-07 |
| TC-U-112 | Kilo 70.5 / 29.9 / 300.1 / 70.55 kg | 70.5 kabul; 29.9 ret; 300.1 ret; 70.55 ret (en fazla bir ondalık) | +/− | FR-01, NFR-06, V-13 |
| TC-U-113 | Ad soyad kırpıldıktan sonra 0 / 1 / 100 / 101 karakter ("   ", "A", 100 harf, 101 harf; baş/son boşluklu " Ayşe Deneme ") | 0 ret, 1 kabul, 100 kabul, 101 ret; kabul edilen değer kırpılmış saklanır | +/− | FR-01, NFR-06, V-17, V-07 |

### 2.3 FR-03 arama ve miktar

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-23 | Miktar 0 g | Ret; "Miktar 1-2000 g arasında olmalı" | − | FR-03, NFR-06, V-14 |
| TC-U-24 | Miktar 1 g | Kabul; hesap yapılır | + | FR-03, BR-12, V-14 |
| TC-U-25 | Miktar 2 g | Kabul | + | FR-03, V-14 |
| TC-U-26 | Miktar 1999 g | Kabul | + | FR-03, V-14 |
| TC-U-27 | Miktar 2000 g | Kabul | + | FR-03, V-14 |
| TC-U-28 | Miktar 2001 g | Ret; "Miktar 1-2000 g arasında olmalı" | − | FR-03, AC-02.3, V-14 |
| TC-I-16 | Arama "p" (1 karakter) | Arama yapılmaz; "En az 2 karakter girin" | − | FR-03, AC-02.4 |
| TC-I-17 | Arama "pil" (3 karakter) | "Pirinç pilavı" sonuçta | + | FR-03, AC-02.1 |
| TC-I-18 | Arama "zzzz" (eşleşme yok) | "Sonuç bulunamadı" | − | FR-03, UC-01 2a |

### 2.4 FR-06 su hedefi ve bardak boyutu

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-29 | Su hedefi 499 ml | Ret; "Su hedefi 500-5000 ml arasında olmalı" | − | FR-06, AC-04.3 |
| TC-U-30 | Su hedefi 500 / 501 / 4999 / 5000 ml | Kabul | + | FR-06 |
| TC-U-31 | Su hedefi 5001 ml | Ret; "Su hedefi 500-5000 ml arasında olmalı" | − | FR-06, NFR-06 |
| TC-U-32 | Bardak 99 ml | Ret (alan: bardak boyutu) | − | FR-06, NFR-06 |
| TC-U-33 | Bardak 100 / 101 / 999 / 1000 ml | Kabul | + | FR-06 |
| TC-U-34 | Bardak 1001 ml | Ret (alan: bardak boyutu) | − | FR-06, NFR-06 |
| TC-U-35 | Bardak boyutu belirtilmemiş | Varsayılan 250 ml | + | FR-06 |
| TC-U-36 | Hedef 2000, içilen 1250, +1 bardak 250 | İçilen 1500, ilerleme %75 | + | FR-06, AC-04.1, V-12 |
| TC-U-37 | Hedef 2000, içilen 2250; hedef 2000, içilen 1250 | %100 gösterilir (üst sınır); 62.5 → %63 (half-up) | + | FR-06, V-12 |

### 2.5 FR-07 egzersiz süresi ve kalori

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-38 | Süre 0 dk | Ret; "Süre 1-600 dakika arasında olmalı" | − | FR-07, NFR-06 |
| TC-U-39 | Süre 1 / 2 / 599 / 600 dk | Kabul | + | FR-07 |
| TC-U-40 | Süre 601 dk | Ret; "Süre 1-600 dakika arasında olmalı" | − | FR-07, AC-05.3 |
| TC-U-41 | Kalori −1 kcal | Ret (alan: kalori) | − | FR-07, NFR-06, V-14 |
| TC-U-42 | Kalori 0 / 1 / 2999 / 3000 kcal | Kabul | + | FR-07, V-14 |
| TC-U-43 | Kalori 3001 kcal | Ret (alan: kalori) | − | FR-07, NFR-06, V-14 |

### 2.6 BR-04 kontenjan (abonelik sonrası aktif danışan sayısı)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-19 | Uzmanın 18 aktif danışanı var; yeni abonelik (19. olur) | 2xx; ACTIVE | + | BR-04, FR-12 |
| TC-I-20 | Uzmanın 19 aktif danışanı var; yeni abonelik (20. olur) | 2xx; ACTIVE; kontenjan dolu görünür | + | BR-04, FR-11, FR-12 |
| TC-I-21 | Uzmanın 20 aktif danışanı var; 21. abonelik denemesi | 409; "Kontenjan dolu"; aktif sayısı 20 kalır | − | BR-04, FR-12, AC-08.2 |

### 2.7 BR-06 iade (başlangıç S = 01.12.2026 10:00, ücret 750 TL)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-44 | İptal anı S + 71:59 | %100 iade = 750.00 TL; CANCELLED | + | BR-06, FR-12, AC-10.1 |
| TC-U-45 | İptal anı S + 72:00 | %100 iade = 750.00 TL | + | BR-06, V-01 |
| TC-U-46 | İptal anı S + 72:01 | %0 iade = 0.00 TL; CANCELLED | + | BR-06, V-01, AC-10.2 |
| TC-U-47 | Uzman ücreti sonradan 900 TL yapıldı; S + 10 saatte iptal | İade 750.00 TL (başlangıç ücreti) | + | FR-12, FR-09 |

### 2.8 BR-08 takip kaydı tarihi (bugün = 08.12.2026)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-48 | Kayıt tarihi 09.12.2026 (bugün+1) | Ret; "Gelecek tarihe kayıt girilemez" | − | BR-08, AC-05.4, V-08 |
| TC-U-49 | Kayıt tarihi 08.12.2026 (bugün) | Kabul | + | BR-08, V-08 |
| TC-U-50 | Kayıt tarihi 01.12.2026 (bugün−7) | Kabul | + | BR-08, UC-01 5a, V-08 |
| TC-U-51 | Kayıt tarihi 30.11.2026 (bugün−8) | Ret; 400 (alan: tarih) | − | BR-08, UC-01 5b, V-08, V-07 |
| TC-I-22 | Öğün, su ve egzersiz uç noktalarına bugün−8 ve bugün+1 tarihli kayıt | Her uç noktada R-400; kayıt yok | − | BR-08, FR-05, FR-06, FR-07 |
| TC-I-23 | Bugün−8 tarihli mevcut öğün kaydını düzenleme/silme | Ret; kayıt değişmez | − | BR-08, FR-05 |

### 2.9 BR-09 belge boyutu ve sayısı

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-52 | Belge 5.242.879 bayt (5 MB − 1 bayt, PDF) | Kabul | + | BR-09, V-09 |
| TC-U-53 | Belge 5.242.880 bayt (tam 5 MB) | Kabul | + | BR-09, V-09 |
| TC-U-54 | Belge 5.242.881 bayt (5 MB + 1 bayt) | Ret; 413; "Dosya en fazla 5 MB olabilir" | − | BR-09, AC-06.2, V-09, V-10 |
| TC-U-55 | Belge sayısı 0 | Ret (alan: belgeler) | − | BR-09, FR-09 |
| TC-U-56 | Belge sayısı 1 | Kabul | + | BR-09 |
| TC-U-57 | Belge sayısı 3 | Kabul | + | BR-09 |
| TC-U-110 | Gönderi görseli 5.242.880 / 5.242.881 bayt JPG | 5.242.880 kabul; 5.242.881 ret, 413 | +/− | FR-17, V-09, V-10 |
| TC-U-58 | Belge sayısı 4 | Ret (alan: belgeler) | − | BR-09, FR-09 |

### 2.10 BR-10 gönderi ve yorum uzunluğu

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-59 | Gönderi 0 karakter | Ret | − | BR-10, FR-17 |
| TC-U-60 | Gönderi 1 / 500 karakter | Kabul | + | BR-10, FR-17 |
| TC-U-61 | Gönderi 501 karakter | Ret; "En fazla 500 karakter" | − | BR-10, AC-11.2 |
| TC-U-62 | Yorum 0 karakter | Ret | − | BR-10, FR-19 |
| TC-U-63 | Yorum 1 / 300 karakter | Kabul | + | BR-10, FR-19 |
| TC-U-64 | Yorum 301 karakter | Ret (alan: yorum) | − | BR-10, FR-19 |

### 2.11 BR-11 güven skoru eşiği

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-65 | Aday skoru 0.39 | Gösterilmez | − | BR-11, FR-04 |
| TC-U-66 | Aday skoru 0.40 | Gösterilir | + | BR-11, FR-04 |
| TC-U-67 | Aday skoru 0.41 | Gösterilir | + | BR-11, FR-04 |
| TC-U-68 | Skorlar 0.82, 0.55, 0.20 | 0.82 ve 0.55 skorlarıyla, yüksekten düşüğe; 0.20 yok | + | BR-11, AC-03.1 |
| TC-U-69 | Eşiği geçen 5 aday | En yüksek skorlu en fazla 3 aday | + | FR-04 |
| TC-U-70 | 0.90 skorlu aday besin veritabanında eşlenemiyor, 0.50 skorlu eşleniyor | Yalnızca 0.50 skorlu aday listelenir | + | BR-11, V-03 |
| TC-U-71 | Tek aday 0.90, veritabanında eşlenemiyor | "Besin tanınamadı" | − | BR-11, V-03 |

### 2.12 FR-04 fotoğraf boyutu (10 MB)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-72 | JPG 10.485.759 bayt (10 MB − 1 bayt) | Kabul | + | FR-04, V-09 |
| TC-U-73 | JPG 10.485.760 bayt (tam 10 MB) | Kabul | + | FR-04, V-09 |
| TC-U-74 | JPG 10.485.761 bayt (10 MB + 1 bayt) | Ret; 413; servis çağrılmaz | − | FR-04, NFR-06, V-09, V-10 |

### 2.13 FR-13 mesaj uzunluğu

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-75 | Mesaj 0 karakter | Ret | − | FR-13, UC-05 7a |
| TC-U-76 | Mesaj 1 / 1000 karakter | Kabul | + | FR-13 |
| TC-U-77 | Mesaj 1001 karakter | Ret | − | FR-13, UC-05 7a |

### 2.14 FR-09 özgeçmiş ve aylık ücret

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-78 | Özgeçmiş 49 karakter | Ret (alan: özgeçmiş) | − | FR-09, NFR-06 |
| TC-U-79 | Özgeçmiş 50 / 1000 karakter | Kabul | + | FR-09 |
| TC-U-80 | Özgeçmiş 1001 karakter | Ret (alan: özgeçmiş) | − | FR-09, NFR-06 |
| TC-U-81 | Ücret 99 TL | Ret (alan: ücret) | − | FR-09, NFR-06 |
| TC-U-82 | Ücret 100 / 10000 TL | Kabul | + | FR-09 |
| TC-U-83 | Ücret 10001 TL | Ret (alan: ücret) | − | FR-09, NFR-06 |

### 2.15 FR-10 ret gerekçesi

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-84 | Gerekçe boş | Ret işlenmez; "Gerekçe en az 10 karakter olmalı" | − | FR-10, AC-07.2 |
| TC-U-85 | Gerekçe 9 karakter | Ret işlenmez; "Gerekçe en az 10 karakter olmalı" | − | FR-10 |
| TC-U-86 | Gerekçe 10 karakter | Başvuru REJECTED olur | + | FR-10 |

---

## 3. Karar tabloları

### 3.1 SRS 6.1 – abonelik başlatma (BR-02, BR-03, BR-04)

| Koşul / Sonuç | K1 | K2 | K3 | K4 | K5 |
|---|---|---|---|---|---|
| Uzman APPROVED mi? | H | E | E | E | E |
| Kontenjanda yer var mı? (< 20) | – | H | E | E | E |
| Danışanın bu uzmana aktif aboneliği var mı? | – | – | E | H | H |
| Aynı uzmanlık alanında (uzman türü: Diyetisyen / Spor Koçu – V-15) başka aktif aboneliği var mı? | – | – | – | E | H |
| Sonuç | 404 uzman bulunamadı | 409 kontenjan dolu | 409 mevcut abonelik | 409 alan dolu | ACTIVE abonelik + özel oda |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-24 | K1: PENDING (ve ayrıca REJECTED) uzmana abonelik isteği | 404; abonelik ve oda oluşmaz | − | BR-02, FR-12, SRS 6.1 |
| TC-I-25 | K2: APPROVED uzman, 20 aktif danışan | 409; "Kontenjan dolu"; abonelik yok | − | BR-04, FR-12, SRS 6.1 |
| TC-I-26 | K3: Danışanın bu uzmana ACTIVE aboneliği var | 409; ikinci abonelik oluşmaz | − | BR-03, FR-12, SRS 6.1 |
| TC-I-27 | K4: Danışanın başka bir diyetisyene ACTIVE aboneliği var; ikinci diyetisyen | 409; "Aynı anda tek diyetisyen aboneliğiniz olabilir" | − | BR-03, AC-08.3, SRS 6.1, V-15 |
| TC-I-28 | K5: Koşulların hepsi uygun (12 aktif danışanlı diyetisyen) | 2xx; ACTIVE; bitiş = başlangıç + 30 gün; özel oda oluşur; aktif sayı 13 | + | BR-02, FR-12, FR-13, AC-08.1, V-02 |
| TC-I-29 | K5 türevi: diyetisyene ACTIVE abonelik varken spor koçuna abonelik | 2xx; ikinci ACTIVE; iki ayrı oda | + | BR-03, AC-08.4, V-15 |

### 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11)

| Koşul / Sonuç | K1 | K2 | K3 | K4 |
|---|---|---|---|---|
| Dosya geçerli mi? (JPG/PNG, ≤ 10 MB) | H | E | E | E |
| Servis 10 sn içinde yanıt verdi mi? | – | H | E | E |
| Skoru ≥ 0.40 olan aday var mı? | – | – | H | E |
| Sonuç | Ret (400/413), servis çağrılmaz | Zaman aşımı mesajı, metinle arama | "Besin tanınamadı", metinle arama | En fazla 3 aday, onay beklenir |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-30 | K1a: GIF dosyası | 400; mock servis hiç çağrılmaz | − | FR-04, NFR-06, SRS 6.2, V-10 |
| TC-I-31 | K1b: 11 MB JPG | 413; mock servis hiç çağrılmaz | − | FR-04, SRS 6.2, V-09, V-10 |
| TC-I-32 | K2: Mock servis 10 sn içinde yanıt vermez | İstek ≤ 10 sn'de sonlanır; 504; zaman aşımı mesajı ve metinle arama önerisi; kayıt yok | − | FR-04, NFR-02, V-05, AC-03.4 |
| TC-I-33 | K2 türevi: Mock servis hata döner / erişilemez | 503; anlaşılır mesaj; kayıt yok | − | FR-04, NFR-09, V-05 |
| TC-I-34 | K3: Tüm skorlar < 0.40 | "Besin tanınamadı"; metinle arama yönlendirmesi; kayıt yok | − | BR-11, AC-03.3, SRS 6.2 |
| TC-I-35 | K4: Skorlar 0.82, 0.55, 0.20 (2 MB JPG) | 2 aday skorlarıyla listelenir; öğün kaydı oluşmaz (onay beklenir) | + | FR-04, BR-11, AC-03.1 |
| TC-I-36 | K4 devamı: aday seçilip 250 g onaylanır | Kayıt FR-03 hesabıyla oluşur | + | FR-04, FR-03, AC-03.2 |

BUG-011 (Issue #27) regresyonu (v1.24, V-62): `tests/unit/test_bug011_gorsel_kucultme_zaman_asimi.py`. Görsel (sahte Gemini istemcisi): uzun kenarı 1600 px'ten büyük JPG/PNG uzun kenar 1600 px'e küçültülür, en-boy oranı korunur, JPEG olarak gider (nicemleme tablosu kalite 75–95 aralığında), saydam alan beyaz; EXIF yönü 6 olan görselde pikseller döndürülür; 1600 px ve altı görsel büyütülmez, baytları (EXIF dahil) aynen gider. Süre (mock servis): K2'de 504 ve aynı mesaj; geç gelen sonuç veya hata yok sayılır ve yalnızca bilgi olarak log'a yazılır; takılı istek sürerken sonraki istek kendi adaylarını alır; sınır adım başına değil toplam süredir; süre dolduğunda başlamamış işte servis çağrılmaz. Bu testlere TC numarası verilmedi (BUG-007 regresyonu gibi); TC-I-32'nin beklenen sonucu değişmedi.

### 3.3 BR-07 – yeniden başvuru

| Koşul / Kural | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| Hesabın PENDING başvurusu var mı? | E | H | H | H | H |
| Son başvuru APPROVED mi? | – | E | H | H | H |
| Yapılmış başvuru sayısı < 3 mü? | – | – | H | E | E |
| Son ret tarihinden ≥ 7 gün geçti mi? | – | – | – | H | E |
| Sonuç | Ret | Ret (APPROVED son durum) | Ret (hak bitti) | Ret, yeniden başvuru tarihi gösterilir | Yeni PENDING başvuru |

Tüm ret kurallarında HTTP 409 döner (V-11), başvuru oluşmaz ve neden gösterilir (UC-03 2b).
"Gün" Europe/Istanbul takvim günüdür (V-08): ret tarihi 01.12.2026 ise yeniden başvuru
08.12.2026 00:00'dan itibaren mümkündür.

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-87 | R1: PENDING başvuru varken yeni başvuru | Ret, 409; başvuru oluşmaz | − | BR-07, V-11 |
| TC-U-88 | R2: Başvurusu APPROVED olan hesap yeniden başvurur | Ret, 409 | − | BR-07, SRS 6.3, V-11 |
| TC-U-89 | R3: 3 başvurusu yapılmış (son REJECTED, 10 gün önce) | Ret, 409; hak bitti nedeni | − | BR-07, UC-03 2b, V-11 |
| TC-U-90 | R4: 1 ret (01.12.2026 15:00), deneme 04.12.2026 | Ret, 409; yeniden başvuru tarihi 08.12.2026 gösterilir | − | BR-07, AC-06.3, V-08, V-11 |
| TC-U-91 | R4 sınırı: ret 01.12.2026 15:00, deneme 07.12.2026 23:59 (6. takvim günü) | Ret, 409 | − | BR-07, V-08, V-11 |
| TC-U-92 | R5 sınırı: ret 01.12.2026 15:00, deneme 08.12.2026 00:00 (7. takvim günü), 1 ret | Yeni PENDING başvuru | + | BR-07, V-08 |
| TC-U-93 | R5: 2 ret, son ret + 10 gün (3. başvuru) | Yeni PENDING başvuru | + | BR-07 |

### 3.4 BR-13 – uzmanın danışan kayıtlarına erişimi

Abonelik başlangıcı S = 01.12.2026 10:00. Pencere: başlangıç tarihinden 7 takvim günü öncesi
(24.11.2026 00:00, Europe/Istanbul) ve sonrası (V-08).

| Koşul / Kural | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| İstek yapan, bu aboneliğin uzmanı mı? | H | E | E | E | E |
| Abonelik durumu | – | CANCELLED | EXPIRED | ACTIVE | ACTIVE |
| Kayıt tarihi pencerede mi? | – | – | – | E | H |
| Sonuç | 403 | 403 | 403 | Kayıtlar salt okunur döner | O kayıt dönmez |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-37 | R1: Uzman, danışanı olmayan kullanıcının ID'siyle kayıt ister | 403 | − | BR-13, NFR-05, FR-15, AC-09.5, UC-05 6a |
| TC-I-38 | R2: Abonelik CANCELLED | 403 | − | BR-13, NFR-05 |
| TC-I-39 | R3: Abonelik EXPIRED | 403; uzman kayıtları göremez | − | BR-13, AC-09.4 |
| TC-I-40 | R4: ACTIVE; kayıtlar 24.11.2026 (S−7 gün) ve 05.12.2026 | Her iki tarih döner; salt okunur (PUT/DELETE 403) | + | BR-13, FR-15, AC-09.2, V-08 |
| TC-I-41 | R5: ACTIVE; kayıt 23.11.2026 (S−8 gün) | O kayıt dönmez | − | BR-13, FR-15, UC-05 6b, V-08 |

### 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50)

Admin, Danışan, Diyetisyen ve Spor Koçu hesaplarını `/yonetim` ekranından listeler, ekler,
düzenler, yeni şifre atar ve siler (silme = pasife alma, V-50). Silme karar tablosu:

| Koşul / Kural | R1 | R2 | R3 | R4 | R5 |
|---|---|---|---|---|---|
| Hedef, işlemi yapan adminin kendisi mi? | E | H | H | H | H |
| Hedef admin hesabı mı veya yok mu? | – | E | H | H | H |
| Hedef zaten pasif mi? | – | – | E | H | H |
| Danışan veya uzman tarafı olduğu ACTIVE abonelik var mı? | – | – | – | E | H |
| Sonuç | 409 `SELF_DELETE` | 404 `USER_NOT_FOUND` | 409 `USER_PASSIVE` | 409 `ACTIVE_SUBSCRIPTION` | 200; hesap pasif, oturumları silinir |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-114 | Arama (ad veya e-posta, büyük/küçük harf duyarsız; "%" ve "_" düz metin), rol ve durum (ACTIVE/PASSIVE) filtresi; admin hesabı | Yalnızca eşleşen Danışan/Diyetisyen/Spor Koçu hesapları; admin listede yok; joker karakterler eşleşme üretmez | +/− | FR-20, V-49 |
| TC-U-115 | 45 hesap; sayfa başına 20, imleç `before=<son id>` | 20 / 20 / 5; tekrar ve atlama yok; son sayfada `nextBefore` boş | + | FR-20, V-43 |
| TC-U-116 | Düzenleme gövdesi: ad yalnız boşluk, geçersiz e-posta, 18. yaş günü yarın, boy 251 / kilo 29.9, `role` veya `password` alanı; sınır değerler (bugün 18, boy 100, kilo 300) | Kayıtla aynı alan mesajları; `role` ve `password` "Bu alan kabul edilmiyor."; sınırlar kabul, ad/e-posta kırpılır, e-posta küçük harfe; uzman gövdesinde FR-09 alanları zorunlu | +/− | FR-20, FR-01, BR-01, FR-09, NFR-06, V-49 |
| TC-I-59 | Admin Danışan ekler: ad, büyük harfli e-posta, başlangıç şifresi, doğum tarihi, boy, kilo, KVKK beyanı işaretli | 201; e-posta küçük harfle saklanır (V-16); KVKK rıza zamanı = admin'in beyan anı (Clock, T0); şifre bcrypt cost 12, yanıtta yok; hesap giriş yapınca `/bugun` | + | FR-20, FR-01, NFR-04, V-49, V-16 |
| TC-I-60 | Admin Spor Koçu ekler: uzmanlık açıklaması, özgeçmiş (50-1000), aylık ücret (100-10000); belge yok | 201; başvuru belgesiz APPROVED, karar veren = admin; uzman listesinde görünür; uzman giriş yapınca `/danisanlarim` | + | FR-20, FR-09, FR-11, BR-02, V-49 |
| TC-I-61 | Ekle: KVKK beyanı yok, 18. yaş günü yarın, rol ADMIN, şifre 5 karakter, boy 99, ad yalnız boşluk; uzman özgeçmişi kısa ve ücret 99.99; kayıtlı e-posta (büyük harfle) | 400 ve alanın yanında kayıtla aynı mesaj; kayıtlı e-postada 409 "Bu e-posta zaten kayıtlı"; hesap oluşmaz | − | FR-20, FR-01, BR-01, FR-09, AC-01.2, V-49 |
| TC-I-62 | Düzenle: ad, e-posta, boy/kilo ve uzman ücreti değişir; gövdede `role`; başka hesabın e-postası; 18 yaş altı doğum tarihi | 200 ve alanlar güncellenir; mevcut aboneliğin ücreti (750.00) değişmez; `role` 400; e-posta çakışması 409 alan hatası; yaş 400 | +/− | FR-20, FR-01, BR-01, V-26, V-49 |
| TC-I-63 | Şifre ata: 7 karakter, sonra geçerli yeni şifre | Kısa şifre 400; geçerli şifre 204, gövde boş; şifre yanıtta ve log'da yok; hedefin oturumları silinir; eski şifre 401, yeni şifre 200; bcrypt cost 12 | +/− | FR-20, NFR-04, V-50 |
| TC-I-64 | R4: ACTIVE aboneliği olan Danışan ve ACTIVE danışanı olan uzman silinir | 409 "Aktif aboneliği olan hesap silinemez"; hesap aktif kalır | − | FR-20, BR-05, V-50 |
| TC-I-65 | R5: aboneliği EXPIRED uzman silinir; ardından giriş, oturumlu istek, ikinci silme, düzenleme, şifre atama, uzman listesi, abone olma | 200, hesap pasif; abonelik kaydı korunur; açık oturum 401; giriş 401 "E-posta veya şifre hatalı"; ikinci silme, düzenleme ve şifre atama 409 `USER_PASSIVE`; `status=PASSIVE` filtresinde görünür; uzman listesinde yok, abone olma 404 | +/− | FR-20, FR-02, FR-11, AC-01.4, NFR-08, V-50 |
| TC-I-66 | R1–R2: admin kendini siler; başka admin hesabı ve olmayan kimlik üzerinde işlem; boş liste | Kendini silme 409 "Kendi hesabınızı silemezsiniz"; admin hesabı ve olmayan kimlik 404 "Kullanıcı bulunamadı"; eşleşme yoksa boş liste | − | FR-20, NFR-05, V-50 |
| TC-U-120 | Arama anahtarı: "İREM", "IREM", "ırem", "ÖZGE Şahin", "ÇAĞLA Ü", boş metin, metin yok | "irem", "irem", "irem", "özge şahin", "çağla ü", "", "" (Türkçe küçültme I → ı, İ → i, ardından ı = i; diğer harfler korunur) | + | FR-20, V-55 |
| TC-I-72 | Issue #22 (BUG-010) regresyonu: adı "Özge Şahin", "İrem Çağlar", "Deniz Ünal", "ILKER GÜNDOĞDU" olan hesaplar; arama ÖZGE / Özge / özge / ŞAHİN, İREM / irem / ırem / IREM / ÇAĞLAR, DENİZ / DENIZ / ünal, ilker / gündoğdu; ayrıca "ozge", "caglar", "unal"; HTTP `/admin/users?q=` | Her yazım yalnızca ilgili hesabı bulur; DENIZ v1.0'daki gibi "Deniz"i bulur; ASCII karşılıklar (ozge, caglar, unal) eşleşmez; HTTP 200 ve aynı sonuç | +/− | FR-20, NFR-05, V-55 |

---

### 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60)

Kullanıcı (USER rolü) kendi öğün, su ve egzersiz kayıtlarını Profil sayfasından CSV olarak indirir
(`GET /me/data-export`, SRS eki `01_Requirements/SRS_Ek_FR-21.md`). Karar tablosu:

| Koşul / Kural | R1 | R2 | R3 | R4 | R5 | R6 |
|---|---|---|---|---|---|---|
| Oturum var mı? | H | E | E | E | E | E |
| Rol Kullanıcı (USER) mı? | – | H | E | E | E | E |
| Tarihler geçerli biçimde mi (YYYY-AA-GG)? | – | – | H | E | E | E |
| İkisi de verildiyse başlangıç ≤ bitiş mi? | – | – | – | H | E | E |
| Aralıkta oturum sahibinin en az bir kaydı var mı? | – | – | – | – | H | E |
| Sonuç | 401 | 403 | 400 (alan hatası) | 400 `startDate` "Başlangıç tarihi bitiş tarihinden sonra olamaz" | 404 `NO_RECORDS` | 200 CSV (V-57, V-58, V-59) |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-117 | Hücre biçimi: tarih 05.01.2026, UTC 07:05 zaman damgası, Decimal 260.0 / 0.5 / 1E+1, tam sayı, boş, metin; `;` ve `"` içeren besin adı; dosya adı | "05.01.2026", "08.12.2026 10:05" (İstanbul), "260,0", "0,5", "10", "250", "", metin aynen; dosya UTF-8 BOM ile başlar, ayraç `;`, satır sonu CRLF, başlık 12 sütun, `;`/`"` içeren hücre tırnaklanır; ad `fitdenge_verilerim_20261208.csv` | + | FR-21, BR-12, V-57, V-58 |
| TC-U-118 | Metin hücresi `=HYPERLINK(...)`, `+90 555`, `-2+3`, `@SUM(A1)`, `Elma`, `Su = hayat`, boş; öğün adı ve besin adı formülle başlayan satır | İlk dördü `'` ile başlar; diğerleri değişmez; kaçış yalnızca metin sütunlarında (Kayıt türü, Öğün, Besin / egzersiz), sayı ve tarih hücreleri değişmez | +/− | FR-21, NFR-06, V-59 |
| TC-U-119 | Aralık: ikisi boş; yalnızca başlangıç; yalnızca bitiş; aynı gün; 2020–2030; başlangıç 02.12 > bitiş 01.12 | İlk beşi geçerli (BR-08 sınırı yok); sonuncusu 400, `fieldErrors.startDate` "Başlangıç tarihi bitiş tarihinden sonra olamaz" | +/− | FR-21, BR-08, V-56 |
| TC-I-67 | R6: 18.11.2026 kahvaltı 150 g (7 günden eski), 07.12 bir bardak su, 08.12 koşu 30 dk + su + Pirinç pilavı 200 g öğle; tarih verilmeden indirme | 200, `text/csv; charset=utf-8`, `attachment; filename="fitdenge_verilerim_20261208.csv"`, `no-store`; BOM + CRLF; sıra: 18.11 Öğün, 07.12 Su, 08.12 Öğün → Su → Egzersiz; eski kayıt dahil; öğle satırı 200 g, 260,0 kcal ve saklanan makrolar ondalık virgülle; su 250 ml; egzersiz "Koşu", 30 dk, yakılan kalori | + | FR-21, FR-03, FR-05, FR-06, FR-07, BR-08, BR-12, V-56, V-57, V-58 |
| TC-I-68 | R6: aralık 07.12–07.12; yalnızca başlangıç 08.12; yalnızca bitiş 07.12; 01.11–30.11 | Sınırlar dahil yalnızca aralıktaki kayıtlar: [Su 07.12]; [08.12 Öğün, Su, Egzersiz]; [18.11 Öğün, 07.12 Su]; [18.11 Öğün] | + | FR-21, V-56 |
| TC-I-69 | İki kullanıcının kayıtları var; kullanıcı A indirir; sorguya `userId`, `user_id`, `id` = B eklenir | Dosyada yalnızca A'nın kayıtları; kimlik parametreleri yok sayılır, yanıt birebir aynı | − | FR-21, NFR-05, V-56 |
| TC-I-70 | R3–R5: kaydı olmayan kullanıcı; kayıt düşmeyen aralık (01.12–06.12, 2027 sonrası); başlangıç > bitiş; `startDate=2026-13-01`; `endDate=08.12.2026` | 404 `{code: NO_RECORDS, message: "Seçilen aralıkta indirilecek kayıt bulunamadı", fieldErrors: {}}`; 400 `startDate` aralık mesajı; geçersiz tarihte 400 "Geçerli bir tarih olmalı (YYYY-AA-GG)." ilgili alanda | − | FR-21, NFR-06, V-56, V-60 |
| TC-I-71 | Profil sayfası (gerçek `profil.html` + `api.js`, `veri-indir.js`, `hesap.js`, sahte DOM): Kullanıcı tarih seçmeden / aralıkla indirir; 400 aralık hatası; 404 kayıt yok; oturum biter (401); Diyetisyen profili | Bölüm yalnızca Kullanıcıya görünür; sorgu `startDate`/`endDate`; dosya sunucunun verdiği adla iner, "Verileriniz indirildi."; 400 mesajı başlangıç alanının yanında; 404 mesajı düğmenin altında, dosya inmez; 401 → `/giris`; uzmanda bölüm gizli, istek yok; betik HTML işlemez | +/− | FR-21, UI-04, NFR-05, NFR-06, V-56, V-60 |

## 4. Durum geçişi testleri

### 4.1 Abonelik

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: abone ol (SRS 6.1 K5)
    ACTIVE --> CANCELLED: danışan iptali (BR-06)
    ACTIVE --> EXPIRED: zamanlayıcı, now ≥ bitiş (BR-05, V-02)
    CANCELLED --> [*]
    EXPIRED --> [*]
```

| Mevcut durum | Olay | Sonraki durum | Geçerli mi? |
|---|---|---|---|
| – | Abone ol | ACTIVE | Evet |
| ACTIVE | İptal | CANCELLED | Evet |
| ACTIVE | Zamanlayıcı (now ≥ bitiş) | EXPIRED | Evet |
| ACTIVE | Zamanlayıcı (now < bitiş) | ACTIVE | Evet (değişmez) |
| CANCELLED | İptal | – | Hayır → 409 |
| EXPIRED | İptal | – | Hayır → 409 |
| CANCELLED / EXPIRED | Abone ol | Yeni kayıt ACTIVE; eski kayıt değişmez | Evet (yeni kayıt) |
| CANCELLED / EXPIRED | Odaya mesaj/program/özet | – | Hayır (BR-05 salt okunur) → 409 |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-42 | ACTIVE abonelik iptal edilir (S + 48 saat) | CANCELLED; %100 iade kaydı; oda salt okunur | + | FR-12, BR-06, AC-10.1 |
| TC-U-94 | Zamanlayıcı, now = S + 30 gün (bitiş anı) | EXPIRED | + | BR-05, FR-12, V-02 |
| TC-U-95 | Zamanlayıcı, now = S + 30 gün − 1 sn | ACTIVE kalır | + | BR-05, V-02 |
| TC-I-43 | CANCELLED aboneliği tekrar iptal | 409; kayıtlar (durum, iade) değişmez | − | FR-12, AC-10.3, V-11 |
| TC-I-44 | EXPIRED aboneliği iptal | 409; kayıtlar değişmez | − | FR-12, BR-05, V-11 |
| TC-I-45 | CANCELLED sonrası aynı uzmana yeniden abone ol | Yeni abonelik kaydı ACTIVE; eski kayıt CANCELLED kalır | + | FR-12, SRS 6.3 |
| TC-I-46 | EXPIRED aboneliğin odasına mesaj ve günlük özet gönderme | Gönderilmez, 409; "Abonelik sona erdi" uyarısı | − | BR-05, FR-13, FR-15, AC-09.4, V-11 |
| TC-I-47 | CANCELLED aboneliğin odasında uzman program atar/günceller | Ret, 409; program değişmez | − | BR-05, FR-14, V-11 |

### 4.2 Uzman başvurusu

```mermaid
stateDiagram-v2
    [*] --> PENDING: uzman kaydı (FR-09) veya yeniden başvuru [BR-07] (yeni kayıt, V-25)
    PENDING --> APPROVED: admin onayı (FR-10)
    PENDING --> REJECTED: admin reddi, gerekçe ≥ 10 karakter
    APPROVED --> [*]
    REJECTED --> [*]
```

| Mevcut durum | Olay | Sonraki durum | Geçerli mi? |
|---|---|---|---|
| – | Uzman kaydı | PENDING | Evet |
| PENDING | Onayla | APPROVED | Evet |
| PENDING | Reddet (gerekçe ≥ 10) | REJECTED | Evet |
| REJECTED | Yeniden başvur [BR-07 sağlanır] | Eski kayıt REJECTED kalır; hesap için yeni PENDING kayıt (V-25) | Evet |
| REJECTED | Yeniden başvur [BR-07 sağlanmaz] | REJECTED; yeni kayıt yok | Hayır (§3.3) → 409 |
| APPROVED | Reddet / onayla / yeniden başvur | – | Hayır (son durum) → 409 |
| REJECTED | Onayla (doğrudan) | – | Hayır → 409 |

SRS 6.3'teki "REJECTED → PENDING" geçişi hesap düzeyindedir (V-25): hesabın güncel başvurusu PENDING olur, ancak bu yeni bir başvuru kaydıdır; reddedilen kayıt REJECTED son durumunda kalır (TC-U-97) ve BR-07'nin 3 hakkında sayılır. Diyagram kayıt düzeyindeki durumları gösterir (v1.12, PR #9 onay notu 2).

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-48 | Uzman kaydı (2 MB PDF, 120 karakter özgeçmiş, 750 TL) | PENDING; "Başvurunuz incelemede"; uzman listede yok | + | FR-09, BR-02, AC-06.1 |
| TC-I-49 | Admin PENDING başvuruyu onaylar | APPROVED; "Onaylı Uzman" rozeti; uzman listede | + | FR-10, BR-02, AC-07.1 |
| TC-I-50 | Admin PENDING başvuruyu 10 karakter gerekçeyle reddeder | REJECTED; uzman gerekçeyi ve ret + 7 gün tarihini görür | + | FR-10, UC-03 4a, V-04 |
| TC-U-96 | APPROVED başvuruya reddet ve tekrar onayla | Ret, 409; durum APPROVED kalır | − | FR-10, SRS 6.3, V-11 |
| TC-U-97 | REJECTED başvuruya doğrudan onayla | Ret, 409; durum REJECTED kalır | − | FR-10, SRS 6.3, V-11 |
| TC-I-51 | PENDING uzman giriş yapar | "Başvuru durumu" ekranı; uzman sayfaları (ör. Danışanlarım) 403 | − | FR-09, UI-02, V-04 |
| TC-I-52 | REJECTED uzman giriş yapar | "Başvuru durumu" ekranında gerekçe ve yeniden başvuru tarihi; uzman sayfaları 403 | − | FR-09, UI-02, V-04 |

TC-I-51 ve TC-I-52 M4'te tamamlandı (v1.10). M1'de (PR #3) yönlendirme kısmı
otomatikleştirilmişti: giriş yanıtındaki ana sayfa "Başvuru durumu" (`/basvuru-durumu`) olur.
M4'te ret gerekçesi, yeniden başvuru tarihi (ret + 7 gün) ve uzman sayfalarının 403'ü uzman
başvurusu (FR-09, FR-10) ve uzman ekranlarıyla birlikte aynı test fonksiyonlarına eklendi
(v1.11, PR #9 onay notu 1).

### 4.3 Program maddesi

```mermaid
stateDiagram-v2
    [*] --> BEKLIYOR: uzman programı atar (FR-14)
    BEKLIYOR --> TAMAMLANDI: danışan işaretler [BR-08 süresi içinde]
    BEKLIYOR --> ATLANDI: danışan işaretler [BR-08 süresi içinde]
    TAMAMLANDI --> ATLANDI: danışan değiştirir [BR-08 süresi içinde]
    ATLANDI --> TAMAMLANDI: danışan değiştirir [BR-08 süresi içinde]
```

| Mevcut durum | Olay | Sonraki durum | Geçerli mi? |
|---|---|---|---|
| BEKLİYOR | Tamamlandı / Atlandı işareti (madde günü bugün…bugün−7) | TAMAMLANDI / ATLANDI | Evet |
| TAMAMLANDI ↔ ATLANDI | Değiştir (madde günü bugün…bugün−7) | ATLANDI / TAMAMLANDI | Evet |
| Herhangi | İşaret, madde günü bugün−8 veya daha eski | – | Hayır (BR-08) → 400 |
| Herhangi | İşaret, madde günü gelecekte | – | Hayır (BR-08) → 400 |
| TAMAMLANDI / ATLANDI | BEKLİYOR'a geri alma | – | Hayır (SRS 6.3'te tanımlı değil) → 409 |
| Herhangi | Uzmanın işaretlemesi | – | Hayır (FR-16: işaretleyen danışandır) → 403 |

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-U-98 | BEKLİYOR madde (bugün) → TAMAMLANDI | TAMAMLANDI | + | FR-16, SRS 6.3 |
| TC-U-99 | BEKLİYOR madde (bugün−7) → ATLANDI | ATLANDI | + | FR-16, BR-08, V-08 |
| TC-U-100 | TAMAMLANDI → ATLANDI ve geri (bugün−3) | Her iki geçiş kabul | + | FR-16, SRS 6.3 |
| TC-U-101 | Madde günü bugün−8, TAMAMLANDI işareti | Ret, 400; durum değişmez | − | FR-16, BR-08, V-08 |
| TC-U-102 | Madde günü bugün+1, TAMAMLANDI işareti | Ret; "Gelecek tarihe kayıt girilemez" | − | FR-16, BR-08 |
| TC-U-103 | TAMAMLANDI → BEKLİYOR | Ret, 409; durum değişmez | − | FR-16, SRS 6.3, V-11 |
| TC-I-53 | Uzman, danışanın maddesini işaretlemeye çalışır | 403; durum değişmez | − | FR-16, NFR-05 |
| TC-U-104 | Gün: 3 madde, 2 TAMAMLANDI, 1 ATLANDI | Uyum yüzdesi %67 (66.67 → tam sayıya half-up) | + | FR-16, V-12 |

---

## 5. Sistem testleri (uçtan uca akışlar)

Her akış bir veya daha fazla use case'in normal akışını ve ilgili AC'leri izler. Uygulama
tarayıcıda (Chrome, masaüstü 1280 px ve mobil 360 px) veya API dizisiyle yürütülür; AI
servisi mock'tur.

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-S-01 | 20 yaşında kişi AC-01.1 verileriyle kaydolur, çıkış yapar, tekrar giriş yapar | Hesap oluşur, oturum otomatik açılır ve "Bugün" paneline yönlenir; çıkıştan sonra korumalı istekler 401 | + | FR-01, FR-02, UI-02, AC-01.1, V-19 |
| TC-S-02 | Kayıtlı hesapla yanlış şifre ve kayıtsız e-postayla giriş | İkisinde de aynı "E-posta veya şifre hatalı" mesajı | − | FR-02, AC-01.4 |
| TC-S-03 | Profilde boy ve kilo güncellenir; önceki gün egzersiz kaydı vardır | Profil güncellenir; geçmiş egzersizin kalorisi ve saklanan kilosu değişmez, yeni kayıt yeni kiloyla hesaplanır | + | FR-01, FR-07, BR-12 |
| TC-S-04 | "pil" arar, Pirinç pilavı 200 g Öğle öğününe ekler; miktarı 100 g yapar; siler | Öğle listesinde görünür, günlük toplam +260.0; düzenlemede 130.0; silmede toplamdan düşer; öğün bazlı ve toplam makrolar doğru | + | FR-03, FR-05, AC-02.1, AC-02.2, UC-01 6a |
| TC-S-05 | Fotoğrafı Tara → mock adaylar → aday seçip 250 g onay; ikinci denemede onaylamadan kapatma | Onayda kayıt oluşur; kapatmada kayıt yok | +/− | FR-04, BR-11, AC-03.2, UC-01 1a-4 |
| TC-S-06 | Su hedefi 2000, bardak 250; 1250 ml sonrası bir dokunuş; Geri Al | 1500 ml / %75; Geri Al sonrası 1250 ml / %63 (62.5 half-up) | + | FR-06, AC-04.1, AC-04.2, V-12 |
| TC-S-07 | 70 kg kullanıcı 30 dk koşu ekler, önerilen 280'i 300 yapar; enerji dengesi ve son 7 gün | Kayıt 300 kcal; alınan/yakılan/net doğru; 7 günlük net liste | + | FR-07, FR-08, AC-05.1, AC-05.2, UC-02 6a |
| TC-S-08 | Uzman başvurusu → admin onayı → kullanıcı uzman listesini uzman türüne (Diyetisyen / Spor Koçu) göre filtreler | Filtre yalnızca seçilen türdeki onaylı uzmanları gösterir; listede ad, uzman türü, uzmanlık açıklaması (serbest metin, filtrede kullanılmaz), özgeçmiş, ücret, kontenjan; rozet görünür; PENDING/REJECTED uzman görünmez | + | FR-09, FR-10, FR-11, BR-02, AC-07.1, V-15 |
| TC-S-09 | Kullanıcı diyetisyene abone olur, odaya yönlenir; uzman "Danışanlarım"da danışanı görür | ACTIVE; bitiş başlangıç + 30 gün; oda açık; iki taraf mesajlaşır, mesajlar zaman sırasında | + | FR-12, FR-13, UI-02, AC-08.1 |
| TC-S-10 | Uzman 7 günlük, günde 3 maddelik program atar ve günceller; danışan işaretler, günlük özet gönderir; uzman yanıtlar | Program gün gün görünür; güncel hal görünür; uyum yüzdesi uzmanda; "Günlük özet" kartı ve yanıt odada | + | FR-14, FR-15, FR-16, AC-09.1, AC-09.2, AC-09.3 |
| TC-S-11 | Abonelik 5 gün önce başladı; iptal; ardından odaya mesaj | CANCELLED; iade 0; oda salt okunur, mesaj gönderilmez | +/− | FR-12, BR-05, BR-06, AC-10.2 |
| TC-S-12 | 120 karakter + 1 MB JPG + günlük ilerleme kartı paylaşır; başka kullanıcı gönderiyi iki kez üst üste beğenir, sonra yorumlar; takip + "Takip Ettiklerim" filtresi; kendi gönderisini siler | Gönderi en üstte, özetle; ilk beğenide sayı +1, ikincide beğeni geri alınır ve sayı önceki değerine döner; yorum görünür; filtre yalnızca takip edilenler; silinen gönderi akıştan kalkar | + | FR-17, FR-18, FR-19, AC-11.1, AC-11.3, AC-11.4, UC-06 4a, V-45, V-47 |
| TC-S-13 | Akışta 45 gönderi | Sayfa 1: en yeni 20; sayfa 2: 20; sayfa 3: 5; sıra en yeni üstte | + | FR-17, V-43 |
| TC-S-14 | Kullanıcı kendini takip etmeye çalışır; başkasının gönderisini silmeye çalışır | Takip reddedilir, 409; silme 403 | − | FR-18, FR-17, UC-06 5a, UC-06 3c, V-11, V-44 |
| TC-S-15 | Tüm ana ekranlar 360 px ve 1280 px genişlikte | Yatay kaydırma yok (`scrollWidth ≤ clientWidth`) | + | UI-01 |
| TC-S-16 | "Bugün" paneli 360 × 640 görünümde | Su ekleme ve "Fotoğrafı Tara" düğmeleri kaydırmadan görünür | + | UI-03 |
| TC-S-17 | Formlarda geçersiz alan | Hata mesajı ilgili alanın yanında ve Türkçe | − | UI-04, NFR-06 |
| TC-S-18 | Admin girişi | "Bekleyen Başvurular" sayfasına yönlenir; belgeleri görüntüleyebilir | + | UI-02, FR-10 |
| TC-S-19 | Uzmanın 20 aktif danışanı var; kullanıcı uzman listesinden uzmanın profilini açar ve "Abone Ol"a basmayı dener | "Abone Ol" pasif; "Kontenjan dolu" yazısı görünür; ödeme ekranı açılmaz, abonelik oluşmaz | − | BR-04, FR-11, FR-12, AC-08.2, UC-04 3a |
| TC-S-20 | Kullanıcı kaydolur; Pirinç pilavı 200 g öğle, iki bardak su ve 30 dk koşu ekler; Profil'den tarih seçmeden "Verilerimi indir"; çıkış yapıp yeniden indirmeyi dener | CSV iner (BOM, `;`, ondalık virgül, GG.AA.YYYY): Öğün 260,0 kcal, iki Su satırı 250 ml, Egzersiz "Koşu" yakılan kalori; çıkıştan sonra 401 | +/− | FR-21, FR-01, FR-03, FR-05, FR-06, FR-07, NFR-05, V-57, V-58 |

---

## 6. Error guessing (hata tahmini)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-I-54 | Gönderi/yorum/mesaj metni `<script>alert(1)</script>` ve `<img src=x onerror=…>` | Kaydedilir ama işlenmeden (kaçışlı) gösterilir; script çalışmaz | − | NFR-06, FR-17, FR-19, FR-13 |
| TC-I-55 | Besin araması `' OR 1=1 --`; e-posta alanına `a@b.com'; DROP TABLE users;--` | Arama normal sonuç/"Sonuç bulunamadı"; kayıt R-400; tablo ve veri sağlam; 500 yok | − | NFR-06, NFR-09, FR-03, FR-01 |
| TC-I-56 | Aynı gönderiye çok hızlı art arda iki beğeni isteği | Kullanıcı başına en fazla 1 beğeni; sayı 2 olmaz | − | FR-19, AC-11.3, V-45 |
| TC-I-57 | Uzmanın 19 aktif danışanı var; iki kullanıcı aynı anda son kontenjana abone olur | Yalnızca biri 2xx, diğeri 409; aktif sayı 20'yi aşmaz | − | BR-04, NFR-08, UC-04 5b |
| TC-U-105 | 100 g değeri 8.1, miktar 50 g → 4.05 | 4.1 (half-up); float ile 4.0 çıkardı | − | BR-12 |
| TC-U-106 | 100 g değeri 0.3, miktar 150 g → 0.45 | 0.5 | − | BR-12 |
| TC-I-58 | `.jpg` uzantılı ama içeriği PDF/EXE olan fotoğraf, belge ve gönderi görseli | Ret (içerik kontrolü); servis çağrılmaz; dosya saklanmaz | − | NFR-06, FR-04, FR-09, FR-17, BR-09 |
| TC-U-107 | Saat 23:59:59 → 00:00:00 (Europe/Istanbul) geçişinde "bugün" ve BR-08 | Gün değişimi İstanbul saatine göre; UTC tarihine göre değil (ör. 08.12 00:30 TR = 07.12 21:30 UTC → bugün 08.12) | − | BR-08, FR-08, AS-05 |
| TC-U-108 | BR-01 yaş hesabı 08.12 00:30 İstanbul (UTC'de hâlâ 07.12) | Doğum 08.12.2008 kabul edilir (İstanbul tarihi esas) | − | BR-01, AS-05 |
| TC-U-109 | BR-06 hesabı: başlangıç ve iptal farklı saat dilimi gösterimiyle (UTC ve +03:00) gelir | Süre farkı mutlak zamandan hesaplanır; 72:00 sınırı kaymaz | − | BR-06, AS-05, V-01 |

Gerekçeler:

- **HTML/script içeren gönderi**: Topluluk, mesaj ve yorum alanları başka kullanıcılara
  gösterilir; kaçışsız gösterim kalıcı XSS'e yol açar (NFR-06 açıkça ister).
- **SQL enjeksiyon denemesi**: Arama ve kayıt alanları doğrudan sorguya giderse veri
  sızıntısı veya 500 oluşur (NFR-06, NFR-09). Yalnızca kendi test ortamımızda (CO-05).
- **Beğeniye çift tıklama**: "Kullanıcı başına en fazla 1 beğeni" kuralı, kontrol-sonra-yaz
  sırasındaki yarış durumunda delinebilir.
- **Son kontenjana eşzamanlı iki istek**: UC-04 5b açıkça ister; sayım ve ekleme ayrı
  adımlarsa kontenjan 21'e çıkabilir.
- **4.05 gibi yuvarlama sınırları**: RR-05'te işverenin bizzat belirttiği risk; float
  temsilinde 4.05 = 4.0499… olur.
- **Uzantısı .jpg ama içeriği farklı dosya**: NFR-06 dosya türünün içerikle de kontrol
  edilmesini ister; yalnızca uzantıya bakan doğrulama kolayca atlatılır.
- **Gece yarısı / saat dilimi geçişi**: Sunucu UTC çalışırsa İstanbul'da 00:00–03:00
  arasındaki kayıtlar bir önceki güne yazılır; BR-01, BR-06, BR-08 ve günlük toplamlar
  kayar (AS-05).

---

## 7. Fonksiyonel olmayan testler (NFR)

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-N-01 | Locust, 20 eşzamanlı sanal kullanıcı, 5 dk; akış, uzman listesi, besin arama; veri: 1000 gönderi, 50 uzman, 200 besin | Her uç noktada p95 ≤ 2 sn ve hata oranı ≤ %1; p95 ve hata oranı raporlanır | + | NFR-01, FR-17, FR-11, FR-03, V-35, V-51, V-52, V-53, V-54 |
| TC-N-02 | 30 fotoğrafla ardışık yükleme (seçilen gerçek servis) | İsteklerin ≥ %90'ında aday listesi ≤ 5 sn. Ölçüm kuralı (§7.1): servis hatası (503/504) tekrar denenmez, hedefi karşılamayan istek sayılır ve ayrıca raporlanır | + | NFR-02, FR-04 |
| TC-N-03 | Mock servis 15 sn bekletir | İstek 10 sn'de sonlanır, zaman aşımı mesajı | − | NFR-02, V-05 |
| TC-N-04 | 10 fotoğraflık ön deneme (geliştirmenin ilk haftası) | İlk 3 aday isabet oranı raporlanır; %70 altındaysa Change Request açılır. Ölçüm kuralı (§7.1): servis hatası (503/504) tekrar denenmez, isabetsiz sayılır ve ayrıca raporlanır | + | NFR-03 |
| TC-N-05 | 50 fotoğraflık etiketli set (≥ 20 farklı besin, tümü veritabanında) | Doğru besin ilk 3 aday arasında ≥ %70. Ölçüm kuralı (§7.1): servis hatası (503/504) tekrar denenmez, isabetsiz sayılır ve ayrıca raporlanır | + | NFR-03, BG-02 |
| TC-N-06 | Kayıt sonrası veritabanında users tablosu incelenir | Düz metin şifre yok; bcrypt cost ≥ 10 veya Argon2 hash | + | NFR-04, BG-07 |
| TC-N-07 | Şifre saklama kodunun incelemesi | Hash fonksiyonu ve parametreleri kodda doğrulanır; şifre log'a yazılmaz | + | NFR-04 |
| TC-N-08 | Oturumsuz istek: GET /me, /meal-items, /experts, /posts, /admin/users (FR-20 uç noktaları dahil), /me/data-export (FR-21) | 401 | − | NFR-05, FR-02 |
| TC-N-09 | Çıkış yapılmış oturumun token'ıyla istek | 401 | − | NFR-05, FR-02 |
| TC-N-10 | Kullanıcı rolüyle POST /admin/applications/{id}/approve | 403; başvuru durumu değişmez | − | NFR-05, FR-10, AC-07.3 |
| TC-N-11 | Uzman rolüyle GET /admin/applications | 403 | − | NFR-05, FR-10 |
| TC-N-12 | Kullanıcı A, kullanıcı B'nin meal-item/workout/water-log kaydını okur/düzenler/siler | 403; veri değişmez | − | NFR-05, FR-05, FR-07, FR-06 |
| TC-N-13 | Aboneliğin tarafı olmayan kullanıcı odanın mesajlarını okur/yazar | 403 | − | NFR-05, FR-13 |
| TC-N-14 | Danışan, başka bir danışanın odasının programını okur | 403 | − | NFR-05, FR-14 |
| TC-N-15 | Danışan rolüyle PUT /rooms/{id}/program | 403 | − | NFR-05, FR-14, BR-02 |
| TC-N-16 | Kullanıcı başkasının gönderisini siler | 403 | − | NFR-05, FR-17, V-48 |
| TC-N-17 | Kullanıcı başkasının profilini PUT /me ile değil, ID manipülasyonuyla değiştirmeye çalışır | Profil yalnızca /me üzerinden, oturum sahibine ait olarak güncellenir; gövdeye başka kullanıcının id'si eklenirse istek 400 ile reddedilir (V-07) ve diğer kullanıcının verisi değişmez. | − | NFR-05, FR-01, V-07 |
| TC-N-18 | API'ye doğrudan istek: tüm FR girdileri için tür hatası (sayı yerine metin, eksik alan, fazladan alan, JSON bozuk) | Her biri R-400; hiçbiri 500 değil | − | NFR-06 |
| TC-N-19 | 5 katılımcı (UAT grubundan 2, ekip dışından 3); görevler: metinle öğün ekleme, uzmana abone olma, gönderi paylaşma | ≥ 4/5 katılımcı başarılı; katılımcı, üç görevin her birini yardımsız ve her biri ≤ 3:00'te tamamlarsa başarılıdır (katı kural, ortalama/medyan karar için kullanılmaz); görev başına medyan ve en uzun süre ek bilgi; tamamlama, süre, hata, geri bildirim kaydedilir | + | NFR-07, BG-01, V-34 |
| TC-N-20 | Veri girilir, sunucu süreci durdurulup yeniden başlatılır | Tüm kayıtlar (kullanıcı, öğün, abonelik, oda, gönderi) korunur | + | NFR-08 |
| TC-N-21 | Abonelik oluşturma sırasında oda oluşturma adımına hata enjekte edilir | Abonelik de geri alınır; yarım kayıt yok; genel hata mesajı | − | NFR-08, FR-12, FR-13, UC-04 6a |
| TC-N-22 | Beklenmeyen istisna (ör. veritabanı hatası enjekte) | Yanıtta stack trace/SQL yok; `{code, message}`; log'da zaman damgalı hata kaydı | − | NFR-09 |
| TC-N-23 | AI servisi kapalı (mock erişilemez) | Fotoğraf tanıma anlaşılır hata; metinle arama, su, egzersiz, abonelik, topluluk çalışır | + | NFR-09, AC-03.4, R-02, V-46 |
| TC-N-24 | `pytest --cov=03_Application/src --cov-branch` (v1.0) | Statement ≥ %80, branch ≥ %70 | + | NFR-10 |
| TC-N-25 | `radon cc -s 03_Application/src` ve Ruff | Hiçbir fonksiyonun CC'si > 10 değil; Ruff hatası yok | + | NFR-10 |
| TC-N-26 | Kullanıcı, Diyetisyen ve Spor Koçu rolleriyle tüm `/admin/users` uç noktaları (liste, ayrıntı, ekle, düzenle, şifre ata, sil) | Her biri 403; hiçbir hesap oluşmaz veya değişmez | − | NFR-05, FR-20 |
| TC-N-27 | Pasif hesabın doğru şifresiyle, kayıtlı hesabın yanlış şifresiyle ve kayıtsız e-postayla giriş | Üçü de aynı 401 gövdesi "E-posta veya şifre hatalı"; üçünde de bcrypt doğrulaması bir kez çalışır (aynı kod yolu, zamanlama farkı yok); oturum oluşmaz | − | NFR-05, FR-02, FR-20, AC-01.4, V-50 |
| TC-N-28 | `GET /me/data-export` oturumsuz, çıkış yapılmış oturumla; Diyetisyen, Spor Koçu ve Admin rolleriyle (sorguda danışanın kimliği `userId` dahil) | Oturumsuz 401; Kullanıcı dışı roller 403 `{code: FORBIDDEN}`; hiçbirinde CSV dönmez | − | NFR-05, FR-21, V-56 |
| TC-N-29 | Veritabanında adı `=HYPERLINK(...)`, `+90 cmd`, `-2+3`, `@SUM(A1)` ve `Ayran; "ev"` olan besinlerle öğün kayıtları; indirme | Formülle başlayan dört hücre `'` ile başlar; `;` ve `"` içeren ad tırnaklanıp tek hücre kalır; satır başına 12 sütun, kalori hücresi "10,0" | − | NFR-06, FR-21, V-59 |

### 7.1 AI ölçüm kuralı (TC-N-02, TC-N-04, TC-N-05)

Bu kural resmi ölçümlerden (TC-N-02, TC-N-05) önce yazılmıştır (v1.6, PR #5 onay notu 2) ve
ölçüm sonuçlarına göre değiştirilmez:

- Her fotoğraf servise **bir kez** gönderilir; servis hatası (503) veya zaman aşımı (504) alan
  istek **tekrar denenmez**.
- TC-N-04 ve TC-N-05'te servis hatası alan fotoğraf **isabetsiz** sayılır (paydada kalır).
- TC-N-02'de servis hatası alan istek **5 sn hedefini karşılamayan** istek sayılır.
- Servis hataları raporda **ayrıca** (fotoğraf, HTTP kodu, süre) listelenir; böylece model
  hatası ile servis tarafı hata ayrılabilir.

Dayanak: NFR-02 ve NFR-03 kullanıcının gördüğü sonucu ölçer; servis hatasında kullanıcı aday
görmez (V-05, NFR-09). Kural ön denemenin 2. koşusunda (menemen_1, 503) uygulanmıştır.

Uygulanış (v1.23, Adım 8-B): TC-N-05 `tests/nfr/olc_ai_dogruluk.py` ile 50 fotoğraflık
`02_Test_Planning/Test_Data/ai_50/` setinde, TC-N-02 `tests/nfr/olc_ai_sure.py` ile aynı setin
`nfr02_secili = evet` olan 30 fotoğrafında, v1.1 kodunda (`2aa8350`) bu kuralla koşuldu; servis
hataları raporlarda ayrıca listelendi. TC-N-04 ön denemesi kendi setinde
(`Test_Data/nfr03_on_deneme/`) 05.12.2026'da koşulmuştu, v1.1'de yeniden koşulmadı. Sonuçlar
yürütme kaydında ve System_Test_Report "Adım 8-B" bölümündedir.

Uygulanış (v1.25, BUG-011 düzeltmesi sonrası): TC-N-02 ve TC-N-05 aynı betiklerle, aynı setle ve bu
kuralla `main` `1a32241` üzerinde birer kez yeniden koşuldu (koşu seçilmedi, tekrar edilmedi); çıktılar
`05_Dynamic_Testing/NFR02_Olcum_v1_1_duzeltme/` ve `NFR03_Olcum_v1_1_duzeltme/` klasörlerindedir. İlk
koşunun klasörleri ve yürütme kaydı satırları değişmedi; yeni satırlar `v1.2-aday (1a32241, BUG-011
düzeltmesi)` sürümüyle ayrıca durur. TC-N-04 yeniden koşulmadı. Sonuçlar System_Test_Report
"Düzeltme sonrası ölçüm" bölümündedir.

TC-N-17 gerekçesi (v1.4): SRS 5.2'de profil uç noktası yalnızca `/me`'dir; ID alan bir profil
uç noktası (ör. `PUT /users/{id}`) yoktur. Bu nedenle "ID manipülasyonu" ancak gövdeye başka
kullanıcının `id`'sini eklemekle denenebilir; gövde şeması `id` alanını kabul etmediği için istek
400 ile reddedilir (NFR-06, V-07) ve güncelleme her zaman oturum sahibinin profiline uygulanır.
ID tabanlı 403 senaryoları başka kaynaklar üzerinden diğer NFR-05 testlerinde sınanır (TC-N-10..TC-N-16,
TC-I-37, TC-I-38, TC-I-53).

NFR-05 yetkisiz erişim senaryoları (İzlenen ID'sinde NFR-05 olan negatif TC'ler; v1.4 sayımı):

| # | Test ID | Senaryo | Beklenen |
|---|---|---|---|
| 1 | TC-N-08 | Oturumsuz istek | 401 |
| 2 | TC-N-09 | Çıkış yapılmış oturumun token'ı | 401 |
| 3 | TC-N-10 | Kullanıcı rolüyle başvuru onayı | 403 |
| 4 | TC-N-11 | Uzman rolüyle başvuru listesi | 403 |
| 5 | TC-N-12 | Başkasının öğün/egzersiz/su kaydı (ID ile) | 403 |
| 6 | TC-N-13 | Tarafı olmadığı odanın mesajları (ID ile) | 403 |
| 7 | TC-N-14 | Başka danışanın odasının programı (ID ile) | 403 |
| 8 | TC-N-15 | Danışan rolüyle program yazma | 403 |
| 9 | TC-N-16 | Başkasının gönderisini silme (ID ile) | 403 |
| 10 | TC-N-17 | Gövdeye başka kullanıcının id'si ile profil güncelleme | 400; diğer profil değişmez |
| 11 | TC-I-12 | Kayıtta Admin rolü talebi | 400 |
| 12 | TC-I-37 | Uzman, danışanı olmayan kullanıcının kayıtları (ID ile) | 403 |
| 13 | TC-I-38 | CANCELLED abonelikte danışan kayıtları | 403 |
| 14 | TC-I-53 | Uzman, danışanın program maddesini işaretler | 403 |
| 15 | TC-A-08 | UAT: URL/ID değiştirerek başkasının verisi | Erişim reddedilir |

TC-N-17 403 yerine 400 beklese de 15 senaryonun 14'ü 401/403 ile, tamamı ret ile sonuçlanır;
NFR-05 için STP §10 R-08'deki "≥ 10 yetkisiz erişim senaryosu" ölçütü sağlanır. Hedef %100 ret.

---

## 8. Varsayımlar

SRS'in tek anlamlı olmadığı noktalarda aşağıdaki varsayımlar geçerlidir. Hepsi işveren
belgelerine dayanır; ilgili testlerin İzlenen ID sütununda V-xx olarak belirtilir. İşveren
farklı bir yanıt verirse ilgili varsayım Change Request ile güncellenir; etkilenen testler
retest edilir ve regresyon yürütülür.

| ID | İlgili gereksinim | Varsayım | Dayanak | Etkilenen tasarım |
|---|---|---|---|---|
| V-01 | BR-06 | Başlangıçtan itibaren geçen süre 72:00 dahil olmak üzere 72 saate kadar ise %100 iade; 72:01 ve sonrası %0. | "ilk 72 saat içinde" ifadesi 72. saati kapsar. | §2.7 |
| V-02 | BR-05 | Bitiş = başlangıç + 30 gün (aynı saat); abonelik [başlangıç, bitiş) aralığında ACTIVE'dir; zamanlayıcı bitiş anına ulaşmış (now ≥ bitiş) ACTIVE abonelikleri EXPIRED yapar. Sınır: now = bitiş − 1 sn ACTIVE, now = bitiş EXPIRED. | UC-04 adım 6, AC-08.1; BR-05 "30 gün ACTIVE kalır, sonra EXPIRED olur"; SRS 6.3 "30. günün sonu". | §3.1, §4.1 |
| V-03 | AS-03, BR-11 | Besin veritabanındaki bir kayda eşlenemeyen aday elenir; eşik ve eşleme sonrası aday kalmazsa "Besin tanınamadı". | Kayıt FR-03 hesabıyla oluşur, veritabanı değeri gerekir. | §2.11 |
| V-04 | UI-02, FR-09 | PENDING veya REJECTED uzman girişte "Başvuru durumu" ekranına yönlenir; REJECTED ise gerekçe ve yeniden başvuru tarihi (ret+7 gün) görünür; uzman sayfaları 403 döner. | UC-03 alternatif akış 4a. | §4.2 |
| V-05 | SRS 5.3 | AI zaman aşımı 504, servis hatası veya erişilemezlik 503. | SRS 5.3 "504/503". | §3.2, §7 |
| V-06 | FR-01, FR-09, BR-01 | Uzmanlar da FR-01 kayıt formunu kullanır; 18 yaş sınırı ve KVKK açık rıza onayı onlar için de geçerlidir. | FR-09 uzman kaydını FR-01'in uzantısı olarak tanımlar. | §1.1, §2.1 |
| V-07 | UI-04, SRS 5.2 | AC'de metni verilmeyen hata mesajları AC'deki üslupla Türkçe yazılır; testler AC'de metin varsa birebir mesajı, yoksa HTTP kodunu ve `fieldErrors` içindeki alan adını doğrular. | UI-04 hata mesajlarının alanın yanında ve Türkçe gösterilmesini ister ama metin vermez; SRS 5.2 hata gövdesini `{code, message, fieldErrors}` olarak tanımlar; AC'ler (ör. AC-02.3, AC-04.3, AC-05.3) üslubu örnekler. | §0.2, tüm negatif testler |
| V-08 | BR-07, BR-08, BR-13 | "Gün" Europe/Istanbul takvim günüdür. BR-07: yeniden başvuru, ret tarihinden en az 7 takvim günü sonra. BR-08: bugün ile bugün−7 arası geçerli. BR-13: abonelik başlangıç tarihinden 7 takvim günü öncesinden itibaren. Abonelik süresi V-02'ye tabidir. | AS-05 tüm zamanları Europe/Istanbul tanımlar; SRS 6 BR-08 için "bugün+1, bugün, bugün−7, bugün−8" tarih sınırlarını önerir; UC-03 4a yeniden başvuruyu tarih olarak (ret + 7 gün) gösterir; takip kayıtları (öğün, su, egzersiz) güne bağlıdır. | §2.8, §3.3, §3.4, §4.3 |
| V-09 | FR-04, FR-17, BR-09 | 1 MB = 1.048.576 bayt (5 MB = 5.242.880, 10 MB = 10.485.760 bayt). | SRS ve AC'ler "MB" birimini tanımlamaz; kullanıcının telefon ve bilgisayarda gördüğü dosya boyutu ikili tabanlıdır; AC-06.2'deki 6 MB ret örneği her iki tanımla tutarlıdır ve ikili tanım kullanıcı aleyhine erken ret üretmez. | §2.9, §2.12, §3.2 |
| V-10 | SRS 5.2, SRS 6.2 K1 | Boyut aşımı 413; tür, içerik ve diğer geçersiz girdiler 400. | SRS 6.2 K1 "Ret (400/413)" iki kodu birlikte verir; SRS 5.2 hata kodu listesinde 413 yer alır ve HTTP'de "içerik çok büyük" anlamındadır; NFR-06 geçersiz girdi için 400 ister. | §2.9, §2.12, §3.2 |
| V-11 | AC-10.3, BR-04, SRS 6.1 | Durum ve kural çakışmaları 409 (ör. iptal edilmiş aboneliğe iptal, salt okunur odaya yazma, BR-07 reddi, son durumdaki başvuruya işlem, program maddesini BEKLİYOR'a geri alma, kendini takip). | AC-10.3 iptal edilmiş aboneliğin tekrar iptalini 409 ile reddeder; BR-04 kontenjan dolu durumunu, SRS 6.1 K2–K4 kural çakışmalarını 409 ile reddeder. | §3.3, §4, TC-S-14 |
| V-12 | FR-06, FR-16 | Yüzdeler tam sayıya ROUND_HALF_UP ile yuvarlanır; FR-06'da gösterim en fazla %100'dür. | FR-06 "en fazla %100 gösterilir" der; AC-04.1 yüzdeyi tam sayı (%75) gösterir; BR-12 sayısal yuvarlamada half-up yöntemini belirler. | §2.4, §4.3, TC-S-06 |
| V-13 | FR-01 | Boy tam sayıdır (cm); kilo en fazla bir ondalık basamak alır. | FR-01 boyu cm, kiloyu kg aralığıyla verir; AC-01.1 tam değerler (175 cm, 70 kg) kullanır; kilo BR-12 egzersiz hesabına girer ve bir ondalık hassasiyet yeterlidir, boyu kullanan bir hesap yoktur. | §1.1, §2.2 |
| V-14 | FR-03, FR-07 | Öğün miktarı tam sayı gram (1–2000), yakılan kalori tam sayı kcal (0–3000). | FR-03, FR-07, BR-12 (yakılan kalori tam sayıya yuvarlanır), AC-02.1, AC-05.1. | §2.3, §2.5 |
| V-15 | FR-09, FR-11, BR-03 | FR-11'deki 'uzmanlık alanı' filtresi ve BR-03 / SRS 6.1'deki 'aynı uzmanlık alanı' uzman türünü (Diyetisyen / Spor Koçu) ifade eder; FR-09'daki serbest metin uzmanlık açıklamasıdır. | BR-03, SRS 6.1 K4, AC-08.3, AC-08.4. | §3.1, §5 (TC-S-08) |
| V-16 | FR-01 | E-posta adresleri büyük/küçük harfe duyarsız karşılaştırılır: "Ali@ornek.com" ile "ali@ornek.com" aynı e-postadır. Benzersizlik veritabanında sağlanır (`users.email` COLLATE NOCASE, ASCII harfler; migration 0003); kayıt ve girişte e-posta ayrıca küçük harfe çevrilerek işlenir. | FR-01 "benzersiz e-posta" ve "Kayıtlı e-postayla ikinci kayıt reddedilmelidir"; AC-01.2 "Bu e-posta zaten kayıtlı". SRS harf duyarlılığını tanımlamaz; e-posta alan adı kısmı harfe duyarsızdır ve kullanıcılar adreslerini farklı harf büyüklüğüyle yazabilir. | §1.1 (TC-I-05) |
| V-17 | FR-01 | Ad soyad baştaki ve sondaki boşluklar kırpıldıktan sonra 1–100 karakterdir; kırpılmış değer saklanır. Boş (veya yalnızca boşluk) "Ad soyad zorunludur", 101+ karakter "Ad soyad en fazla 100 karakter olabilir" ile reddedilir (V-07). | SRS ad soyad için sınır vermez; veritabanı sütunu `users.full_name` 100 karakterdir (migration 0001). | §2.2 (TC-U-113) |
| V-18 | FR-01 | KVKK aydınlatma metni SRS'te verilmemiştir. Kayıt formundaki onay kutusunun yanında "Aydınlatma metni" bağlantısı bulunur; açılan kısa sayfada (`/kvkk-aydinlatma`) genel bir örnek metin yer alır ve en üstte "Bu metin ders projesi için örnektir; gerçek metin veri sorumlusu tarafından sağlanır." yazar. | FR-01 KVKK açık rıza onayını zorunlu tutar ama metni vermez; gerçek metin veri sorumlusunun sorumluluğundadır. | §1.1 (TC-I-13, TC-I-14) |
| V-19 | FR-01, FR-02, UI-02 | Başarılı kayıttan sonra oturum otomatik açılır ve kullanıcı rolüne göre yönlendirilir (UI-02; Kullanıcı → Bugün). | AC-01.1 "Bugün paneline yönlendirilirim". | §1.1 (TC-I-01), §5 (TC-S-01) |
| V-20 | BR-01, FR-01 | 29 Şubat doğumlu kişi, artık yıl olmayan yıllarda 18 yaşını 1 Mart'ta doldurmuş sayılır (BR-01 temkinli yorum). Örnek: 29.02.2008 doğumlu kişi 28.02.2026'da kayıt olamaz, 01.03.2026'da olabilir. | BR-01 "kayıt tarihinde 18 yaşını doldurmamış kişi kayıt olamaz" der; artık yıl olmayan yılda 29 Şubat yoktur. Yaşın doldurulduğu günü kesin olarak geçmiş sayan temkinli yorum seçildi (PR #3 onay notu 1, 05.12.2026 kullanıcı kararı). | §2.1 (ek sınır testleri `test_br01_v20_*`: 28.02.2026 ret, 01.03.2026 kabul) |
| V-21 | FR-02, NFR-05 | Yerel test ortamı HTTP üzerinden çalışır; HTTPS ile yayınlanan ortamda `SESSION_COOKIE_SECURE=true` olmalıdır. Oturum çerezinin Secure bayrağı bu ayara bağlıdır (varsayılan `false`, `.env.example`). | SRS 2.1 sistemin HTTPS üzerinden sunulmasını öngörür; ders kapsamındaki yerel ve CI test ortamı HTTP'dir ve Secure çerez HTTP'de tarayıcıya geri gönderilmez (PR #3 onay notu 2, 05.12.2026 kullanıcı kararı). | §7 NFR-05 (ek testler `test_v21_*`: varsayılan kapalı, ortam değişkeni, açıkken kayıt/giriş/çıkış çerezinde Secure) |
| V-22 | FR-06 | Su hedefi henüz belirlenmemişken tek dokunuşla su kaydı yapılır; ilerleme yüzdesi hesaplanmaz ve gösterilmez, yerine "Su hedefinizi belirleyin" ipucu gösterilir. | FR-06 ilerleme yüzdesini günlük hedefe göre tanımlar; hedef yokken yüzde tanımsızdır. Tek dokunuşla kayıt hedefe bağlanmamıştır (05.12.2026 kullanıcı kararı, M3). | §2.4 (ek testler `test_v22_*`: hedef yokken kayıt 250 ml, yüzde boş; arayüz ipucu) |
| V-23 | FR-08 | "Son 7 gün" listesi, tarih seçicide seçilen günden bağımsız olarak her zaman bugün−6 … bugün aralığını kapsar. | FR-08 seçilen günü yalnızca o günün alınan/yakılan/net değerleri için kullanır; listeyi ayrıca "son 7 gün" olarak tanımlar; UC-02 6a listeyi seçilen tarihe bağlamaz (05.12.2026 kullanıcı kararı, M3). | §5 TC-S-07 (ek test `test_v23_son_7_gun_tarih_secici_dun_iken_bile_bugunu_kapsar`) |
| V-24 | FR-07 | Mevcut bir egzersiz kaydı düzenlenirken önerilen kalori kaydın saklanan (kayıt anındaki) kilosuyla hesaplanır; tür değişirse MET yeni türün Ek A değeri olur ve saklanır; profil kilosu geçmiş kaydı etkilemez. | FR-07, Requirements Review RR-07 (05.12.2026 kullanıcı kararı, M3). | §2.5, §5 TC-S-03 (ek test `test_v24_duzenlemede_saklanan_kilo_kullanilir`) |
| V-25 | BR-07, BR-09, FR-09, UC-03 | Reddedilen uzman, BR-07 koşulları sağlandığında (ret + 7 gün dolmuş, toplam başvuru < 3, PENDING başvuru yok) Başvuru durumu sayfasındaki "Yeniden başvur" bağlantısıyla tam bir başvuru gönderir: uzmanlık alanı, özgeçmiş (50-1000), aylık ücret (100-10000) ve 1-3 yeni belge (BR-09). Form önceki değerlerle doldurulur; belgeler yeniden yüklenir. Hesap bilgileri tekrar istenmez. Her başvuru ayrı kayıt olarak kendi 1-3 belgesiyle saklanır; uzmanlık, özgeçmiş ve ücret profilde tutulur ve yeniden başvuruda güncellenir; eski başvurunun bu alanlardaki değerleri saklanmaz. 3 hakka sayılır (ilk başvuru dahil). Koşul sağlanmıyorsa başvuru oluşmaz ve nedeni (yeniden başvurulabilecek tarih veya hakkın bittiği) gösterilir. Profil güncellemesi ve yeni başvuru tek transaction'dadır; ret olursa profil değişmez. | UC-03 ön koşul, normal akış 1, istisnai 2b, alternatif 4a; BR-07; BR-09; AC-06.3; SRS 6.3 (06.12.2026 kullanıcı kararı, M4). SRS 6.3'teki "REJECTED → PENDING" geçişi hesap düzeyinde karşılanır: yeniden başvuru yeni bir PENDING kaydı açar ve hesabın güncel başvuru durumu PENDING olur; reddedilen kayıt REJECTED son durumunda kalır, ona yapılan işlem 409 alır (TC-U-97) ve BR-07'nin 3 hakkında sayılır (PR #9 onay notu 2). | §3.3, §4.2 (ek testler `test_v25_*`: ret + 6 → 409 ve profil değişmez; ret + 7 → yeni PENDING; 3'ten sonra 4. → 409; PENDING varken → 409; 0 ve 4 belge → 400; transaction hatasında profil değişmez) |
| V-26 | FR-09, BR-02, FR-12 | Uzman, başvuru durumundan bağımsız olarak (PENDING, REJECTED, APPROVED) aylık ücretini profilinden 100-10000 TL aralığında değiştirebilir. Aktif aboneliklere etkisi M5'te FR-12'ye göre (başlangıç ücreti saklanır). | FR-09 bu hakkı durum kısıtı olmadan tanır; BR-02 APPROVED şartını yalnızca listelenme, abone kabul ve program atama için koyar (06.12.2026 kullanıcı kararı, M4). | §2.14 (ek testler `test_v26_*`: 99/100/10000/10001 BVA; PENDING ve APPROVED uzman değiştirebilir; danışan rolü 403) |
| V-27 | FR-09 | Uzmanlık alanı açıklaması zorunludur ve baştaki/sondaki boşluklar kırpıldıktan sonra 1-100 karakter olmalıdır; yalnızca boşluktan oluşan metin boş sayılır. Özgeçmiş de aynı şekilde kırpılarak sayılır (50-1000 karakter); kırpılmış değerler saklanır. Hata mesajı alanın yanında, Türkçe (UI-04, V-07). | FR-09 alanı kayıtta zorunlu sayar ama uzunluk vermez; 100 sınırı mevcut veritabanı sütunuyla ve V-17 ile tutarlı; boşluk kuralı BR-10 ile aynı mantıkta (06.12.2026 kullanıcı kararı, M4). | §2.14 (ek testler `test_v27_*`: uzmanlık boş, yalnız boşluk → ret; 1 ve 100 → kabul; 101 → ret; özgeçmiş 49/50/1000/1001 ve 60 boşluk) |
| V-28 | FR-09, FR-12 | Aylık ücret en fazla 2 ondalık basamak (kuruş) kabul eder; 3 veya daha fazla ondalıklı değer yuvarlanmaz, alan hatasıyla reddedilir. Değer Decimal olarak işlenir ve saklanır. Ondalık ayırıcı yalnızca noktadır; virgüllü değer sayı sayılmaz ve reddedilir. Örnekler (API ve form girdisi, noktalı): 99.99 ret, 100 ve 100.00 kabul, 10000.00 kabul, 10000.01 ret, 750.555 ret, sayı olmayan ret. Kayıtta ve profil ücret değişikliğinde (V-26) aynı doğrulama kullanılır. Not: aynı örnekler Türkçe gösterimle 99,99 TL, 100,00 TL, 10.000,00 TL, 10.000,01 TL ve 750,555 TL olarak da yazılabilir; girdi biçimi noktalıdır. | FR-09 aralık verir, hassasiyet vermez; TL kuruşlu, sütun 2 ondalıklı; sessiz yuvarlama girdiyi değiştirir ve FR-12 başlangıç ücretini etkiler (06.12.2026 kullanıcı kararı, M4). | §2.14 (ek testler `test_v28_*`, TC-U-81..TC-U-83) |
| V-29 | FR-10 | Ret gerekçesi baştaki/sondaki boşluklar kırpıldıktan sonra en az 10 karakter olmalıdır; yalnızca boşluktan oluşan gerekçe boş sayılır. Kırpılmış değer saklanır ve uzmana gösterilir. Kısa veya boş gerekçe "Gerekçe en az 10 karakter olmalı" ile reddedilir; başvuru PENDING kalır. | FR-10 "en az 10 karakter" der, boşluk kuralını vermez; BR-10 ve V-17, V-27 ile aynı mantık; AC-07.2 (06.12.2026 kullanıcı kararı, M4). | §2.15 (ek testler `*_v29_*`: boş, 10 boşluk, 9 → ret; 10 → kabul; "  9 karakter  " → ret) |
| V-30 | BR-05, FR-12, SRS 6.3 | Süresi dolan abonelik (bitiş anı = başlangıç + 30 gün, V-02) iki yolla EXPIRED yapılır: (1) uygulama içinde arka planda çalışan zamanlayıcı her `EXPIRY_INTERVAL_SECONDS` saniyede (varsayılan 60) bir çalışır; (2) abonelik verisini okuyan veya değiştiren her istek (uzman listesi/profil, abone olma, Aboneliklerim, iptal, oda, Danışanlarım) önce süresi dolanları EXPIRED yapar; böylece zamanlayıcının aralığı sonucu değiştirmez. İşlem idempotenttir (ikinci çalışma 0 kayıt değiştirir). Aralık 0 zamanlayıcıyı kapatır (testlerde 0); bir çalışmanın hatası log'a yazılır, zamanlayıcı durmaz; uygulama kapanırken görev iptal edilip beklenir. | SRS 6.3 ACTIVE → EXPIRED geçişini "zamanlayıcı" ile tanımlar; BR-05, V-02 (06.12.2026 kullanıcı kararı, M5). | §4.3 (TC-U-94, TC-U-95; ek testler `test_v30_*`: idempotent, okuma anında EXPIRED ve kontenjan açılır, zamanlayıcı istek olmadan EXPIRED yapar ve kapanışta durur, hata döngüyü durdurmaz, aralık 0 görev açmaz) |
| V-31 | FR-12, FR-13, UC-04, NFR-05 | Abone olunca kullanıcı özel odaya yönlenir (UC-04 adım 7). M6'ya kadar oda sayfası (`/oda/{id}`, `GET /rooms/{id}`) bir özettir: uzman, danışan, durum, başlangıç/bitiş, ücret, iade ve "Mesajlaşma ve program bir sonraki sürümde eklenecek." notu; M6'da not kalkar, sayfa mesaj, program ve günlük özeti içerir (V-35..V-41). Abonelik ACTIVE değilse durum açıkça gösterilir ("Abonelik iptal edildi; oda salt okunur." / "Abonelik sona erdi; oda salt okunur."). Odayı yalnızca aboneliğin danışanı ve uzmanı görür; diğer kullanıcılar, uzmanlar ve admin 403, olmayan oda 404, oturumsuz 401. | UC-04 adım 7; içerik FR-13..FR-16 ile M6'da; 403 kuralı AC-09.5 ile tutarlı (06.12.2026 kullanıcı kararı, M5). | §4.3, §5 (TC-I-42, TC-S-09, TC-S-11; M6'da tamamlandı; ek testler `test_v31_*`: iki taraf görür, başka danışan/uzman/admin 403, 404 ve 401; arayüz senaryosu salt okunur uyarı) |
| V-32 | FR-11, FR-12, NFR-05 | Uzman listesi, uzman profili, abone olma, Aboneliklerim ve iptal yalnızca Kullanıcı (danışan) rolüne açıktır; uzman ve admin 403, oturumsuz 401 alır ve abonelik oluşmaz. Arayüzde bu sayfalar yalnızca Kullanıcı menüsünde görünür; başka rol açarsa kendi hedef sayfasına yönlenir (UI-02). | SRS 2.2 kullanıcı sınıfları ve UC-04 aktörü Kullanıcı'dır (06.12.2026 kullanıcı kararı, M5). | §7 (TC-N-08; ek testler `test_v32_*`: uzman ve admin her M5 uç noktasında 403, abonelik yok; arayüz yönlendirmesi) |
| V-33 | FR-11, BR-04, AC-08.2 | Uzman listesinde ve profilinde kontenjan, aktif danışan sayısı ve durumla gösterilir: "12/20 aktif danışan"; 20'de "Kontenjan dolu" ve profilde "Abone Ol" pasif. API alanları `activeClients`, `capacity` (= 20) ve `isFull`; yalnızca ACTIVE abonelikler sayılır. | FR-11 "kontenjan" bilgisinin biçimini vermez; BR-04, AC-08.2 (06.12.2026 kullanıcı kararı, M5). | §1, §3.4 (TC-I-19..TC-I-21; ek testler `test_fr11_v33_*`, arayüz senaryoları liste ve dolu kontenjan) |
| V-34 | NFR-07, BG-01 | NFR-07 karar kuralı (katı): Bir katılımcı, üç görevin her birini yardımsız ve her biri ≤ 3:00'te tamamlarsa başarılı sayılır; NFR-07, başarılı katılımcı ≥ 4/5 ise geçer. Görev başına medyan ve en uzun süre ek bilgi olarak raporlanır. | SRS NFR-07 ('her görev en fazla 3 dakika'; ortalama/medyan geçmez), RR-04 (06.12.2026 ekip kararı, PR #11 inceleme notu 6; 06_Validation/NFR-07_Gorev_Testi.md). | §7 (TC-N-19) |
| V-35 | FR-13, NFR-02 | Oda açıkken yeni mesajlar 10 saniyede bir `GET /rooms/{id}/messages?after=<son mesaj id>` ile alınır (yalnızca daha yeni mesajlar döner); gönderilen mesaj yanıt gelir gelmez listeye eklenir; tarayıcı sekmesi gizliyken yoklama durur, görünür olunca hemen alınıp yeniden başlar; salt okunur odada yoklama yapılmaz. WebSocket kullanılmaz. **Ek açıklama (BUG-006, Issue #16, 07.12.2026):** gönderimden (mesaj veya karta yanıt) sonra hemen `after=<son görülen id>` ile alınır; son görülen kimlik yalnızca sunucudan alınan mesajlarla ilerler, gönderilen mesaj onu atlatmaz; mesajlar kimliğe göre tekrarsız eklenir. Böylece gönderimden önce yazılmış ama henüz yoklanmamış karşı taraf mesajı kaybolmaz. Bu yoklama isteği sistem testindeki Locust yük profiline eklenecektir. | FR-13 mesajların nasıl güncelleneceğini belirtmez; CO-01 teknoloji yığını (07.12.2026 kullanıcı kararı, M6). | §2.10, §7 (ek testler `test_v35_*`: `after` yalnızca yeni mesajlar, geçersiz değer 400; arayüz senaryosu 10 sn, gönderilen mesaj hemen eklenir, gizli sekmede yoklama durur; BUG-006 regresyonu `test_bug006_*`: gönderimden önce gelen karşı taraf mesajı görünür, mesaj formu ve karta yanıt) |
| V-36 | FR-14, UC-05 | Program başlangıcı atama gününden (bugün) önce olamaz; bitiş abonelik bitiş gününü (Europe/Istanbul takvim günü) aşamaz; başlangıç ≤ bitiş; aksi 400 ve alan hatası (`startDate` / `endDate`). Geçmiş günü olan mevcut programın başlangıcı korunarak güncellenebilir (V-38). | FR-14 program tarih aralığını sınırlamaz; abonelik dışında program anlamsızdır (07.12.2026 kullanıcı kararı, M6). | §2.10 (ek testler `test_v36_*`: dün başlangıç ret / bugün kabul; bitiş = abonelik bitişi kabul, +1 gün ret; başlangıç > bitiş ret) |
| V-37 | FR-14 | Aralıktaki her gün tam bir kez, sırayla girilir (aksi 400 "Aralıktaki her gün için bir kez madde girilmelidir"); her günde 1-10 madde ("Her günde 1-10 madde olmalı"); madde kenar boşlukları kırpılarak 1-200 karakter ("Madde 1-200 karakter olmalı"); alan hatası `days.N.items` / `days.N.items.M`. | FR-14 madde sayısı ve uzunluğu vermez (07.12.2026 kullanıcı kararı, M6). | §1, §2.10 (ek testler `test_v37_*`: 0, 1, 10, 11 madde; 0 (yalnız boşluk), 1, 200, 201 karakter) |
| V-38 | FR-14, FR-16, UC-05 1a, BR-08 | Program güncellemesinde bugünden önceki günler değiştirilemez (400 "Bugünden önceki günler değiştirilemez") ve işaretleri korunur; bugün ve sonrasında aynı gün + aynı metinli madde işaretini korur, yeni veya değişen madde BEKLİYOR başlar, kaldırılan madde silinir. Geçmiş günlerin uyum yüzdesi güncellemeyle değişmez. **Ek açıklama (BUG-004, Issue #14, 07.12.2026):** bugünden önceki günler (eski programın geçmiş günleri ve program bittikten sonraki boş günler) olduğu gibi korunur ve kilitlidir; istek yalnızca bugün ve sonrasını tanımlar ve V-37'deki "her gün 1-10 madde" kuralı yalnızca istekteki günlere uygulanır. İstekte gelen bir geçmiş gün kayıtlı haliyle aynıysa kabul edilir; 400 yalnızca istek bir geçmiş günü değiştirirse (boş geçmiş güne madde eklemek dahil) döner. Geçmiş günü olan programın başlangıç tarihi korunur. Dayanak: UC-05 1a, V-36, V-38. **Ek açıklama (BUG-005, Issue #15, 07.12.2026):** güncellemede eşleşen madde (aynı gün + aynı metin) yerinde kalır, kimliği ve işareti değişmez; yeni madde yeni kimlik alır; kaldırılan maddenin kimliği hiçbir zaman başka bir maddeye verilmez (`program_items` AUTOINCREMENT, migration 0005); gün içi sıra istekteki sıradır (`position`). Silinmiş maddeyi işaretleme isteği 404 "Program maddesi bulunamadı" alır, hiçbir madde değişmez; arayüz "Program güncellendi, sayfayı yenileyin" gösterir. | UC-05 1a güncellemeye izin verir, işaretlerin akıbetini vermez; RR-07 ilkesi, BR-08 (07.12.2026 kullanıcı kararı, M6). | §4.3 (ek testler `test_v38_*`: geçmiş günü değiştirme ret ve işaretler aynı; aynı metin korunur; değişen BEKLİYOR; kaldırılan silinir; geçmiş günün yüzdesi önce/sonra aynı; BUG-004 regresyonu `test_bug004_*`: bitmiş program + 3 boş gün sonrası yeni program kabul, geçmiş günü değiştiren istek 400; BUG-005 regresyonu `test_bug005_*`: eski sayfadan işaret doğru maddeyi değiştirir, silinmiş madde 404 ve kimlik yeniden kullanılmaz, gün içi sıra; migration 0005 testi) |
| V-39 | FR-14, BR-02 | Program türü uzman türünden gelir: Diyetisyen → diyet (DIET), Spor koçu → egzersiz (EXERCISE). İstekte tür alanı gönderilirse alan hatasıyla 400. | FR-14 diyetisyenin diyet, koçun egzersiz programı atadığını söyler (07.12.2026 kullanıcı kararı, M6). | §2.10 (ek testler `test_v39_*`: iki uzman türü; `programType` alanı 400) |
| V-40 | FR-15, AC-09.3, UC-05 5a, BR-10 | "Bugünü uzmanıma gönder" notu isteğe bağlıdır, kenar boşlukları kırpılarak 0-500 karakter ("Not en fazla 500 karakter olabilir"); aynı Europe/Istanbul gününde odaya tek kart gönderilir, ikincisi 409 "Bugünün özeti zaten gönderildi" (veritabanında da tekil indeks, migration 0004). Kart gönderim anındaki alınan / yakılan kalori ve su değerlerini saklar, sonradan değişmez; ek bilgi mesajla verilir. | AC-09.3 kart içeriğini verir, sayısını ve not sınırını vermez; BR-10 ile tutarlı (07.12.2026 kullanıcı kararı, M6). | §2.10 (ek testler `test_v40_*`: not 500 kabul, 501 ret, yalnız boşluk boş not; aynı gün 2. kart 409; ertesi gün kabul; kayıt eklendikten sonra eski kart değişmez; migration 0004) |
| V-41 | BR-05, AC-09.4, BR-13, V-11 | ACTIVE olmayan odada mesaj, program, günlük özet ve madde işareti 409 `ROOM_READ_ONLY` ("Abonelik sona erdi; oda salt okunur." / iptalde "Abonelik iptal edildi; oda salt okunur."), kayıt oluşmaz; mesaj ve program okuma açıktır; uzmanın danışan kayıtları 403 (BR-13, RR-06, TC-I-38/39). ACTIVE odada uyarı yoktur (M5'teki V-31 notu kalkar). V-11 ile tutarlıdır (salt okunur odaya yazma 409). | BR-05, AC-09.4 (07.12.2026 kullanıcı kararı, M6). | §4.1, §4.3 (TC-I-42, TC-I-46, TC-I-47, TC-S-11; ek testler `test_v41_*`: EXPIRED ve CANCELLED odada dört yazma türü 409 ve kayıt sayısı değişmez; okuma 200; kayıtlar 403) |
| V-42 | FR-15, AC-09.3, UC-05 5a / 7, NFR-05 | Günlük özet kartına yanıtı (`replyToCardId`) yalnızca odanın uzmanı yazar; danışan API ile denerse 403 `FORBIDDEN` ("Bu işlem için yetkiniz yok."), mesaj oluşmaz. Danışan odaya normal mesaj yazabilir (UC-05 5a). Arayüz yanıt formunu yalnızca uzmana gösterir. | AC-09.3 "uzman karta yanıt yazabilir"; arayüz zaten böyle; API ile arayüz tutarlı olsun (PR #13 notu 5, 07.12.2026 kullanıcı kararı, M6). | §4.3 (ek test `test_v42_karta_yanit_yalnizca_uzman_danisan_403`: danışan karta yanıt 403, mesaj oluşmaz; normal mesaj 201) |
| V-43 | FR-17, FR-18, UC-06 adım 1, AC-11.4, NFR-01 | Akış imleçle sayfalanır: `GET /posts?before=<son gönderi id>`, sayfa başına 20 gönderi, en yeni üstte; yanıttaki `nextBefore` sonraki sayfanın imlecidir (son sayfada boş). Arayüzde "Daha fazla göster". İki sayfa arasında yeni gönderi eklense de tekrar veya atlama olmaz. "Takip Ettiklerim" filtresi (`filter=following`) aynı imleçle çalışır. | FR-17 "en yeni üstte, sayfa başına 20" sayfalama yöntemini vermez; imleç, akışa sürekli yeni gönderi eklenirken sayfa numarasının yol açtığı tekrar/atlamayı önler (08.12.2026 kullanıcı kararı, M7). | §5 (TC-S-13 imleç zinciri 20/20/5; ek testler `test_v43_iki_sayfa_arasinda_yeni_gonderi_tekrar_ve_atlama_yok`, `test_v43_takip_ettiklerim_ayni_imlecle_sayfalanir`) |
| V-44 | FR-18, UC-06 5a, V-11 | Kendini takip 409 `SELF_FOLLOW` ("Kendinizi takip edemezsiniz"), kayıt oluşmaz. Zaten takip edilen kullanıcıyı tekrar takip ve takip edilmeyen kullanıcıyı bırakma 200, durum değişmez (idempotent). Topluluk üyesi olmayan (V-46) veya olmayan kullanıcı takip hedefi olarak 404. | UC-06 5a "işlem reddedilir" kodu vermez; kural çakışması V-11 gereği 409; tekrar istek bir kural ihlali değildir (08.12.2026 kullanıcı kararı, M7). | §5 (TC-S-14; ek testler `test_v44_*`: kendini takip 409 ve kayıt yok, çift takip tek kayıt, olmayan takibi bırakma 200) |
| V-45 | FR-19, AC-11.3, UC-06 4a, NFR-08 | Beğeni idempotent: zaten beğenilmiş gönderiye tekrar `POST /posts/{id}/like` ve beğenilmemiş gönderide `DELETE /posts/{id}/like` 200 ve `{liked, likeCount}`, sayı değişmez. Kullanıcı başına en fazla 1 beğeni iki katmanla korunur: `likes` birleşik birincil anahtarı ve yazmada `begin_write` (BEGIN IMMEDIATE) kilidi; eşzamanlı çift beğenide iki istek de 200, sayı 1. | FR-19 "en fazla 1 beğeni", AC-11.3 ikinci tıklamada geri alma; yinelenen istek için kod tanımlı değil (08.12.2026 kullanıcı kararı, M7). | §6 (TC-I-56; ek testler `test_v45_*`: tekrar beğeni ve olmayan beğeniyi geri alma 200, veritabanı tekilliği) |
| V-46 | UC-06, BR-02, V-04, NFR-05 | Topluluğu danışanlar (Kullanıcı) ve başvurusu APPROVED uzmanlar kullanır; admin ile PENDING/REJECTED uzman tüm topluluk uç noktalarında 403 alır ve menüde Topluluk sekmesini görmez (sayfayı açarsa kendi hedef sayfasına yönlenir). | UC-06 aktörü "danışanlar ve uzmanlar dahil"; SRS 2.2'de adminin yetkisi yalnızca başvurular; bekleyen uzman Başvuru durumu ekranında kalır (V-04) (08.12.2026 kullanıcı kararı, M7). | §7 (TC-N-23'e dört rol erişim matrisi `test_tc_n_23_v46_dort_rol_topluluk_erisim_matrisi`; arayüz `test_v46_menu_ve_yonlendirme`) |
| V-47 | FR-17, AC-11.1, BR-12, V-08 | Günlük ilerleme kartı paylaşım anındaki bugünün (Europe/Istanbul takvim günü) alınan kalori, yakılan kalori (egzersiz) ve su değerlerini saklar; sonradan kayıt eklense de değişmez. Bugün hiç kayıt yoksa kart 0 değerlerle paylaşılabilir. | FR-17 "o günün kalori, su, egzersiz özeti"; SRS kayıtsız günde ret öngörmez; V-40 ile aynı mantık (08.12.2026 kullanıcı kararı, M7). | §5 (TC-S-12; ek testler `test_v47_*`: değerler paylaşım anındaki toplamlar, sonradan öğün eklenince değişmez, kayıtsız gün 0, gece yarısına yakın paylaşımda İstanbul günü) |
| V-48 | FR-17, UC-06 3a / 3c, NFR-05, NFR-08 | Gönderi yalnızca sahibince silinir (başkası 403, hiçbir şey silinmez). Silmede gönderi, beğenileri ve yorumları tek transaction'da kalıcı silinir (FK CASCADE, `begin_write`); görsel dosyası commit'ten sonra diskten silinir, silinemezse log'a yazılır ve yanıt yine 204 olur. Silinen gönderinin görsel adresi 404 döner. | UC-06 3a "gönderi akıştan kalkar"; KVKK: kullanıcının sildiği kişisel veri (görsel) saklanmaz (08.12.2026 kullanıcı kararı, M7). | §7 (TC-N-16; ek testler `test_v48_*`: kayıtlar ve dosya silinir, görsel 404, dosya silme hatasında 204 + log, başkasının gönderisi 403 ve hiçbir şey silinmez) |
| V-49 | FR-20, FR-01, FR-09, BR-01, BR-02, NFR-04 | Admin hesap eklerken kayıtla aynı alanları ve kuralları kullanır: ad soyad, e-posta (V-16), rol (Danışan, Diyetisyen, Spor Koçu), başlangıç şifresi, doğum tarihi (18+, BR-01), boy, kilo ve zorunlu "Kişinin KVKK açık rızası alındı" beyanı (kvkkConsent ile aynı kural ve mesaj). Admin, KVKK açık rızasının kişiden alındığını beyan eder; rıza zamanı admin'in beyan anı olarak Clock ile kaydedilir. Uzman eklerken uzmanlık açıklaması, özgeçmiş (50-1000) ve aylık ücret (100-10000) zorunludur, belge istenmez (dosya yükleme yok); başvuru kaydı belgesiz APPROVED olur, karar veren = admin, uzman hemen listede görünür. Düzenlemede rol değiştirilemez; ad, e-posta, doğum tarihi, boy, kilo ve uzman alanları kayıttaki kurallarla değişir; ücret değişikliği mevcut aboneliği etkilemez (V-26). Admin hesapları listede yoktur ve bu ekrandan yönetilmez. Liste en yeni kayıt üstte, imleçle 20'şer sayfalanır (V-43); arama ad/e-posta üzerinde büyük/küçük harf duyarsızdır. | FR-20 (SRS eki); 12.12.2026 kullanıcı kararı (soru 1 ve 2: A). | §3.5 (TC-U-114..TC-U-116, TC-I-59..TC-I-62, TC-I-66) |
| V-50 | FR-20, FR-02, FR-11, NFR-04, NFR-05, NFR-08 | Şifreler güvenlik nedeniyle görüntülenemez, yalnızca yenisi atanabilir: şifre hiçbir yanıtta, ekranda ve log'da yer almaz; yeni şifre bcrypt (cost 12) ile saklanır ve hedef hesabın tüm oturumları kapatılır. Silme = pasife alma: `users.is_active` (migration 0006) false yapılır, hesabın tüm oturumları silinir, uzman listeden ve bekleyen başvurulardan çıkar, abone olma 404; geçmiş kayıtlar (abonelik, mesaj, gönderi) korunur. ACTIVE aboneliği olan danışan veya uzman silinemez (409 "Aktif aboneliği olan hesap silinemez"); admin kendini silemez (409). Pasif hesap düzenlenemez ve şifresi atanamaz (409). Pasif hesabın giriş denemesi AC-01.4 ile aynı 401 "E-posta veya şifre hatalı" döner; hesabın varlığı ele verilmez, aynı bcrypt doğrulama yolu kullanılır. Silinen hesabın geri alınması kapsam dışıdır (gelecek sürüm önerisi). | FR-20 (SRS eki); veri bütünlüğü: abonelik, mesaj ve gönderi kayıtları kullanıcıya yabancı anahtarla bağlıdır, fiziksel silme geçmişi bozar; 12.12.2026 kullanıcı kararı (soru 3: A). | §3.5 (TC-I-63..TC-I-66); §7 (TC-N-26, TC-N-27) |
| V-51 | NFR-01 | NFR-01 yük testinde her sanal kullanıcı istekler arasında 1–3 sn rastgele bekler (Locust `between(1, 3)`); gerçekçi kullanıcı temposu. | SRS NFR-01 bekleme süresini belirtmez (12.12.2026 kullanıcı kararı, Adım 8-A). | TC-N-01 (AnaYuk senaryosu) |
| V-52 | NFR-01, FR-13 | V-35 oda yoklaması ayrı bir koşuda ölçülür ve ayrı raporlanır: 20 kullanıcı kendi ACTIVE odasında 10 sn'de bir `GET /rooms/{id}/messages?after=<son id>` yapar, 5 dk. | V-35 yoklamanın Locust profiline eklenmesini öngörür; tempo V-35'teki 10 sn (12.12.2026 kullanıcı kararı, Adım 8-A). | TC-N-01 (OdaYoklama senaryosu) |
| V-53 | NFR-01, FR-17, FR-11, FR-03 | Yük isteklerinin içeriği karmadır: akış ilk sayfa + imleçle 2. sayfa (Tümü / Takip Ettiklerim), uzman listesi filtresiz veya uzman türü filtreli, besin araması veritabanındaki besin adlarından rastgele birinin ilk 3 harfi. | NFR-01 yalnızca uç noktaları sayar; tipik kullanım V-43 imleci, V-15 filtresi ve FR-03 araması (12.12.2026 kullanıcı kararı, Adım 8-A). | TC-N-01 (AnaYuk görevleri) |
| V-54 | NFR-01, AS-02 | Yük veritabanında normal seed'in 285 besini kullanılır; "200 besin" yük verisi alt sınır olarak karşılanır, raporda gerçek sayı yazılır. | Seed besin listesi AS-02 kapsamındadır, ölçüm için kırpılmaz (12.12.2026 kullanıcı kararı, Adım 8-A). | TC-N-01 (yük seed'i) |
| V-55 | FR-20 | /yonetim araması (ad ve e-posta) Türkçe kurala göre büyük/küçük harf duyarsızdır: arama metni ve sütun aynı anahtara çevrilir – Türkçe küçültme (I → ı, İ → i), ardından ı ile i aynı sayılır. ÖZGE/Özge/özge eşleşir; İREM/irem/ırem/IREM "İrem"i bulur; DENIZ v1.0'daki gibi "Deniz"i bulur. Diğer Türkçe harfler (ç, ğ, ö, ş, ü) ASCII karşılığına katlanmaz ("ozge" Özge'yi bulmaz). Anahtar her SQLite bağlantısına `tr_search_key` fonksiyonu olarak kaydedilir. | Issue #22 (bulgu 20.1, BUG-010): SQLite lower() yalnızca ASCII küçültür; FR-20 eki "büyük/küçük harf duyarsız"; 12.12.2026 kullanıcı kararı (seçenek: Türkçe küçültme + i/ı eşit). | §3.5 (TC-U-120, TC-I-72) |
| V-56 | FR-21, BR-08, NFR-05 | Veri indirmede tarih aralığı isteğe bağlıdır (başlangıç ve bitiş dahil; verilmezse tüm kayıtlar). BR-08'in 7 günlük geçmiş sınırı uygulanmaz; gelecek tarih reddedilmez (sonuç boş olur). Başlangıç > bitiş 400 `startDate` "Başlangıç tarihi bitiş tarihinden sonra olamaz". Uç noktada kullanıcı kimliği parametresi yoktur; bilinmeyen sorgu parametreleri (ör. `userId`) yok sayılır, her zaman oturum sahibinin verisi döner. | CR-01: indirme okuma işlemidir, BR-08 kayıt ekleme/düzenleme kuralıdır; KVKK erişim hakkı tüm kayıtları kapsar. Kimlik parametresi yok kuralı CR-01 talebinde açıkça istenmiştir; profil uç noktası `/me` ile aynı yaklaşım (TC-N-17). 12.12.2026 kullanıcı kararı. | §3.6 (TC-U-119, TC-I-67, TC-I-68, TC-I-69, TC-I-70); §7 (TC-N-28) |
| V-57 | FR-21, BR-12 | CSV biçimi Türkçe Excel ile uyumludur: UTF-8 BOM, ayraç `;`, ondalık ayırıcı virgül, tarih GG.AA.YYYY, kayıt zamanı GG.AA.YYYY SS:DD (Europe/Istanbul), satır sonu CRLF; kalori ve makrolar saklanan Decimal değerle (float yok) yazılır. Dosya adı `fitdenge_verilerim_YYYYAAGG.csv` (bugün, İstanbul). | CR-01 "Excel (Türkçe) ile uyumlu" ister; Türkçe Windows'ta liste ayırıcı `;` ve ondalık `,`; 12.12.2026 kullanıcı kararı (önerilen tek seçenek kabul edildi). | §3.6 (TC-U-117, TC-I-67); §5 (TC-S-20) |
| V-58 | FR-21, FR-03, FR-05, FR-06, FR-07 | Öğün, su ve egzersiz kayıtları tek CSV'de, "Kayıt türü" sütunuyla verilir. Sütunlar: Kayıt türü; Tarih; Kayıt zamanı; Öğün; Besin / egzersiz; Miktar (g); Su (ml); Süre (dk); Kalori (kcal); Protein (g); Karbonhidrat (g); Yağ (g); türe uymayan hücre boştur. Su kaydında her bardak bir satırdır; egzersizde kalori yakılan (kullanıcının son) değerdir. Sıra: tarih eskiden yeniye, aynı günde öğün → su → egzersiz, tür içinde kayıt zamanı. | CR-01 "öğün, su ve egzersiz kayıtları"; tek dosya Excel'de sıralama/filtreyi kolaylaştırır; 12.12.2026 kullanıcı kararı. | §3.6 (TC-U-117, TC-I-67, TC-I-68); §5 (TC-S-20) |
| V-59 | FR-21, NFR-06 | CSV injection önlemi: metin hücreleri (Kayıt türü, Öğün, Besin / egzersiz) `=`, `+`, `-` veya `@` ile başlıyorsa başına `'` eklenir; sayı ve tarih hücrelerine dokunulmaz. `;` veya `"` içeren hücre CSV kuralıyla tırnaklanır. | CR-01 talebi ("= + - @ olan metinler kaçışlanır"); NFR-06. Sekme ve satır başı (CR) ile başlayan hücreler talepte yoktur, kaçışlanmaz (kalan risk R-24). | §3.6 (TC-U-118); §7 (TC-N-29) |
| V-60 | FR-21, UI-04 | Aralıkta kayıt yoksa 404 `NO_RECORDS` "Seçilen aralıkta indirilecek kayıt bulunamadı" döner; arayüz mesajı düğmenin altında gösterir, dosya inmez. Başarılı indirmede düğmenin altında "Verileriniz indirildi." yazar. "Verilerimi indir" bölümü Profil sayfasında yalnızca Kullanıcı rolüne görünür. | AC'de metin yok; mesajlar V-07 üslubunda; CR-01 "veri yoksa anlaşılır boş durum mesajı"; 12.12.2026 kullanıcı kararı. | §3.6 (TC-I-70, TC-I-71) |
| V-61 | FR-21 | CR-01 onayı: talep eden Esra Torun; onay, ders sorumlusu rolünde işveren kararı olarak kayıtlı varsayımdır (gerçek işveren yanıtı alınmamıştır). İşveren farklı karar verirse FR-21 geri alınır veya değiştirilir (yeni CR, retest, regresyon). | CR-01 talebi (12.12.2026 kullanıcı kararı); STP §13.1. | §3.6; `07_Defect_Management/Change_Request.pdf` |
| V-62 | FR-04, NFR-02, NFR-03, V-05 | Gemini'ye gönderilen görselin uzun kenarı 1600 px'e küçültülür: uzun kenarı 1600 px'ten büyük JPG/PNG fotoğraf, EXIF yönü piksellere uygulanarak en-boy oranı korunup 1600 px'e indirilir ve JPEG (kalite 85) olarak gönderilir (saydam alan beyaz zemine oturtulur); 1600 px ve altındaki görsel büyütülmez, baytları (EXIF dahil) olduğu gibi gider. Küçültme tanıyıcı katmanındadır (`GeminiFoodRecognizer`), FoodRecognizer arayüzü değişmez. 10 sn sınırı (V-05) toplam süredir: süre dolunca 504 (mesaj aynı) döner, arka plan işi iptal edilir, geç gelen sonucu yok sayılır ve sonraki isteği etkilemez. | BUG-011 (Issue #27): Adım 8-B ölçümünde ai_50 setinin 49/50 fotoğrafı > 1600 px (medyan 5184 px) ve olduğu gibi gönderiliyordu; NFR-03 ön denemesi (TC-N-04) 1600 px / kalite 85 ile yapılmıştı. SRS boyut sınırı yalnızca 10 MB (FR-04); 12.12.2026 kullanıcı kararı. | §3.2 (BUG-011 regresyon notu), §7.1 |

---

## 9. Beyaz kutu: statement ve branch kapsamı

| Konu | Karar |
|---|---|
| Hedef | Statement ≥ %80, branch ≥ %70 (NFR-10); yalnızca `03_Application/src` |
| Ölçüm | `pytest --cov=03_Application/src --cov-branch --cov-report=html --cov-report=term-missing` |
| Rapor | `05_Dynamic_Testing/Coverage_Report/` (HTML + terminal özeti) |
| Zamanlama | Ölçüm v1.0 etiketinde yapılır; v1.1'de regresyon sonrası tekrarlanır |
| Dışlamalar | `03_Application/pyproject.toml` `[tool.coverage]` bölümünde, her biri gerekçeli (bkz. STP §4) |
| Karmaşıklık | `radon cc -s -a`; fonksiyon başına CC ≤ 10 (NFR-10, TC-N) |
| Eksik dallar | `term-missing` çıktısındaki kapsanmayan dallar için ek unit test yazılır; kapsanamayan dal gerekçesiyle raporlanır |

Unit testler BR fonksiyonlarındaki her koşul dalını (ör. BR-06'da ≤ 72:00 / > 72:00, BR-07'de
beş kural, BR-11'de eşik ve eşleme) en az bir kez doğru ve bir kez yanlış yürütecek şekilde
yukarıdaki BVA ve karar tablosu testlerinden seçilmiştir.

---

## 10. UAT senaryoları

Bağımsız UAT grubu tarafından v1.0 üzerinde, seed verisiyle yürütülür. Senaryolar
kullanıcının gözünden yazılmıştır; adımlar `Test_Cases.xlsx` ve UAT planında ayrıntılanır.

| Test ID | Girdi / koşul | Beklenen sonuç | +/− | İzlenen ID |
|---|---|---|---|---|
| TC-A-01 | Yeni kullanıcı kaydolur, "Bugün" panelinde metinle bir öğün ekler | Yardımsız ve ≤ 2 dk; kalori doğru | + | FR-01, FR-03, FR-05, BG-01, NFR-07 |
| TC-A-02 | Kullanıcı yemek fotoğrafını tarar, adayı seçip miktarı onaylar | Aday listesi gelir; öğüne eklenir; uygun aday yoksa metinle arama önerilir | + | FR-04, BR-11, BG-02 |
| TC-A-03 | Kullanıcı su ve egzersiz kaydeder, enerji dengesini kontrol eder | Değerler elle hesaplanan değerle örtüşür | + | FR-06, FR-07, FR-08, BG-03 |
| TC-A-04 | Uzman belge yükleyerek başvurur; admin inceleyip onaylar; uzman listede görünür | Onaylanmamış uzman listede yok; onay sonrası rozetle görünür | + | FR-09, FR-10, FR-11, BG-04 |
| TC-A-05 | Kullanıcı uzmana abone olur; uzman program atar, danışan kayıtlarını görür; danışan günlük özet gönderir | Oda otomatik açılır; uzman ek işlem olmadan kayıtları görür | + | FR-12, FR-13, FR-14, FR-15, FR-16, BG-05 |
| TC-A-06 | Danışan aboneliği iptal eder | İade kuralı ekranda doğru; oda salt okunur | + | FR-12, BR-06 |
| TC-A-07 | Kullanıcı gönderi paylaşır, başkasını takip eder, beğenir, yorum yapar | Akış ve filtre beklendiği gibi | + | FR-17, FR-18, FR-19, BG-06 |
| TC-A-08 | Kullanıcı başkasının kayıtlarına ve odasına URL/ID değiştirerek erişmeye çalışır | Erişim reddedilir | − | NFR-05, BG-07 |

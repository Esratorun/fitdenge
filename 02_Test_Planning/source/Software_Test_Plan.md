# FitDenge – Yazılım Test Planı (STP)

ISO/IEC/IEEE 29119-3 "Test Plan" yapısı, ders yönergesine uyarlanmıştır.

## 1. Doküman bilgisi

| Alan | Değer |
|---|---|
| Proje | FitDenge (Yazılım Doğrulama ve Geçerleme, 2026-2027 Güz final projesi) |
| Belge | Yazılım Test Planı (Software Test Plan, STP) |
| Hazırlayanlar | Esra Torun, Hülya Cerit (geliştirici / QA ekibi) |
| Gereksinim sahibi | Alper Serin, Rabia Kayıkcı (işveren ekip) |
| Dayanak belgeler | SRS v1.0 (tek doğruluk kaynağı), User Stories v1.0, Use Case Specifications v1.0, Project Vision v1.0, Requirements Review raporu |
| Bağlı belgeler | `Test_Design.md`, `test_id_listesi.md`, `../Risk_Analysis.xlsx`, `../Test_Cases.xlsx`, `../Traceability_Matrix.xlsx` |

### Sürüm tablosu

| Sürüm | Tarih | Açıklama | Hazırlayan |
|---|---|---|---|
| v1.0 | 03.12.2026 | İlk sürüm: kapsam, strateji, risk analizi, test tasarımı, varsayımlar | Esra Torun, Hülya Cerit |
| v1.1 | 03.12.2026 | V-07..V-13 varsayımları; rol dağılımı; Test_Cases ve RTM; test sayıları güncellendi | Esra Torun, Hülya Cerit |
| v1.3 | 03.12.2026 | V-14 (tam sayı miktar ve yakılan kalori) ve V-15 (uzmanlık alanı = uzman türü) eklendi (§15) | Esra Torun |
| v1.2 | 03.12.2026 | 3. Altyapı adımı: §6 araç sürümleri kurulu sürümlerle dolduruldu; §4 kapsam/karmaşıklık komutları ve dışlama yeri (`pyproject.toml`) uygulamayla hizalandı | Esra Torun |
| v1.4 | 04.12.2026 | PR #2 incelemesi: §6 parola özeti (SHA-256 ön özet); §4 kapsam kapısı (`check_coverage.py`); §6, §10 R-10: CI `TZ: UTC`; V-16 (e-posta harf duyarsız) eklendi (§15) | Esra Torun |
| v1.5 | 05.12.2026 | PR #2 onay notu 2: §6 kilit dosyası `constraints.txt` (dolaylı bağımlılıklar dahil tüm sürümler), kurulum `-c constraints.txt` ile, CI'da `check_constraints.py` denetimi | Esra Torun |
| v1.6 | 05.12.2026 | PR #3 kararları: V-17 (ad soyad 1–100), V-18 (KVKK aydınlatma metni örnek sayfası), V-19 (kayıt sonrası otomatik oturum ve yönlendirme) eklendi (§15); §4 Unit planlanan 113 (TC-U-113) | Esra Torun |
| v1.7 | 05.12.2026 | PR #3 onay notları: V-20 (29 Şubat doğumluların 18 yaş günü) ve V-21 (oturum çerezinin Secure bayrağı, `SESSION_COOKIE_SECURE`) eklendi (§15) | Esra Torun |
| v1.8 | 05.12.2026 | M2: §6 AI servisi (Gemini `gemini-3.8-flash`, google-genai 3.7.0, ücretsiz katman günlük 20 istek kotası) ve Pillow; kilit dosyası 81 paket | Esra Torun |
| v1.9 | 05.12.2026 | §6 model kararı: NFR-03 ön denemesi 2. koşusundan önce varsayılan model `gemini-3.5-flash-lite` (yedek `gemini-3.1-flash-lite`), düşünme düzeyi `minimal`; gerekçe kota ve gecikme (NFR-02), karar ölçüm sonucundan önce | Esra Torun |
| v1.10 | 05.12.2026 | Görev dağılımı güncellendi: devir yok; M1–M7 geliştirme Esra Torun; tüm PR incelemeleri, sistem/NFR test kodları ve resmi ölçümler, UAT ve hata yönetimi Hülya Cerit (kendi PR'larıyla, Esra inceler) (§8, §9); §10 R-17 kapandı, R-22 eklendi (22 risk, Yüksek 6) | Esra Torun |
| v1.11 | 05.12.2026 | PR #5 onay notu 5: §6 `gercek_ai` testinin ne zaman ve nasıl çalıştırılacağı (adaptör/şema/model değişen PR'da birleştirmeden önce, sonuç PR açıklamasına) | Esra Torun |
| v1.12 | 05.12.2026 | PR #5 onay notu 7: §12 Issue etiket adları (severity, priority, modül); BUG-001 (#4) etiketlendi | Esra Torun |
| v1.13 | 05.12.2026 | M3: V-22 (hedefsiz su kaydı, yüzde gösterilmez), V-23 (son 7 gün her zaman bugün−6 … bugün) ve V-24 (egzersiz düzenlemesinde saklanan kilo) eklendi (§15) | Esra Torun |
| v1.14 | 06.12.2026 | M4: V-25 (yeniden başvuru), V-26 (ücret her durumda değiştirilebilir), V-27 (uzmanlık ve özgeçmiş kırpılarak sayılır), V-28 (ücret en fazla iki ondalık, ayırıcı nokta) ve V-29 (ret gerekçesi kırpılarak en az 10 karakter) eklendi (§15) | Esra Torun |
| v1.15 | 06.12.2026 | PR #9 onay notu 2: V-25 gerekçesine SRS 6.3 "REJECTED → PENDING" geçişinin hesap düzeyinde yeni PENDING kaydıyla karşılandığı eklendi (§15) | Esra Torun |
| v1.16 | 06.12.2026 | M5: V-30 (zamanlayıcı ve okuma anında EXPIRED, idempotent, aralık ayarlanabilir), V-31 (M6'ya kadar oda özeti; yalnızca iki taraf, diğerleri 403), V-32 (uzman listesi ve abonelik yalnızca Kullanıcı rolüne) ve V-33 (kontenjan "12/20 aktif danışan" / "Kontenjan dolu") eklendi (§15) | Esra Torun |
| v1.17 | 07.12.2026 | V-34 (NFR-07 karar kuralı, katı: her görev yardımsız ve ≤ 3:00; ≥ 4/5 başarılı katılımcı; medyan ve en uzun süre ek bilgi) eklendi (§15); TC-N-19 (PR #11 inceleme notu 6) | Esra Torun |
| v1.18 | 07.12.2026 | M6: V-35 (10 sn yoklama, `after`, gizli sekmede durur; Locust profiline eklenecek), V-36 (program tarih aralığı), V-37 (günde 1-10 madde, madde 1-200 karakter), V-38 (güncellemede geçmiş günler kilitli, işaret taşıma), V-39 (tür uzman türünden), V-40 (not 0-500, günde tek özet kartı), V-41 (ACTIVE olmayan odada yazma 409, okuma açık) eklendi (§15); V-31 M6 notuyla güncellendi | Esra Torun |
| v1.19 | 07.12.2026 | PR #13 incelemesi: V-38 ek açıklamaları (BUG-004: geçmiş günler ve aradaki boş günler korunur, istek bugün ve sonrasını tanımlar; BUG-005: eşleşen madde kimliği korunur, silinen kimlik yeniden verilmez, migration 0005), V-35 ek açıklaması (BUG-006: gönderimden sonra `after=<son görülen id>`), V-42 (karta yanıt yalnızca uzman, danışan 403) eklendi (§15) | Esra Torun |
| v1.20 | 08.12.2026 | M7: V-43 (imleçle sayfalama), V-44 (takip kodları), V-45 (idempotent beğeni), V-46 (topluluk erişimi), V-47 (ilerleme kartı paylaşım anında), V-48 (gönderi silme ve görsel dosyası) eklendi (§15); M7 ile kısmi TC kalmadı | Esra Torun |
| v1.21 | 09.12.2026 | PR #18 incelemesi: §15 V-44 satırına Test_Design §8'deki 404 kuralı (topluluk üyesi olmayan veya olmayan takip hedefi 404 "Kullanıcı bulunamadı") eklendi; kural değişmedi | Esra Torun |
| v1.22 | 12.12.2026 | FR-20 admin kullanıcı yönetimi (SRS eki `01_Requirements/SRS_Ek_FR-20.md`): §2, §3.1, §4 (Unit 116, Integration 66, NFR 27), §11.2; V-49 (admin hesap ekleme kayıtla aynı, KVKK beyanı, belgesiz APPROVED uzman) ve V-50 (şifre görüntülenmez; silme = pasife alma, pasif girişte genel 401) eklendi (§15); §3.3 Gelecek sürüm önerileri | Esra Torun |
| v1.23 | 12.12.2026 | Adım 8-A (sistem/NFR testleri, fotoğrafsız kısım): V-51..V-54 (NFR-01 yük testi bekleme süresi, ayrı oda yoklaması koşusu, istek içerikleri, 285 besin) eklendi (§15); §8 ve §9'a Adım 8-A rol notu; test yürütme kaydı `build_yurutme_kaydi.py` ile araç çıktısından üretilir | Esra Torun |
| v1.24 | 12.12.2026 | PR #24 inceleme bulgusu 24.1: §8 takvim (sistem/NFR satırı, çalışma sırası) ve §9 rol tablosu gerçek dağılıma uyarlandı (sistem/NFR test kodu, yürütme ve ölçümler Esra Torun; inceleme ve bağımsız doğrulama Hülya Cerit). Test_Cases Ozet sayımı her TC'nin en son yürütmesini sayar | Esra Torun |
| v1.25 | 12.12.2026 | v1.1: Change Request CR-01 – FR-21 "Verilerimi indir" (SRS eki `01_Requirements/SRS_Ek_FR-21.md`, `07_Defect_Management/Change_Request.pdf`): §2, §3.1, §3.3, §4 (Unit 120, Integration 72, System 20, NFR 29), §11.2, §13.1, §13.3 (v1.1 regresyon tablosu), §14; Issue #22 düzeltmesi (BUG-010); V-55..V-61 eklendi (§15) | Esra Torun |
| v1.26 | 12.12.2026 | Adım 8-B (NFR-02/NFR-03 resmi ölçümü, v1.1 kodu 2aa8350, set `Test_Data/ai_50`): §10'a R-27 ve "kalan risk / önerilen aksiyon" notu; ölçüm kuralı (Test_Design §7.1) değişmedi. TC-N-02 ve TC-N-05 Fail, TC-N-04 v1.1'de Not Run (son yürütme 05.12.2026 ön deneme) | Esra Torun |
| v1.27 | 12.12.2026 | BUG-011 (Issue #27) düzeltmesi: V-62 eklendi (§15: Gemini'ye giden görsel uzun kenar 1600 px'e küçültülür, 10 sn toplam süre, geç gelen sonuç yok sayılır). NFR-02/NFR-03 resmi ölçümü bu sürümde yeniden koşulmadı; ilk koşu sonuçları korunur. Regresyon testleri `test_bug011_*` (Test_Design §3.2 notu); TC sayıları değişmedi | Esra Torun |
| v1.28 | 12.12.2026 | BUG-011 düzeltmesi sonrası NFR-02/NFR-03 yeniden ölçümü (`main` 1a32241, aynı set `Test_Data/ai_50`, aynı kural Test_Design §7.1, tek koşu): §10'a düzeltme sonrası not; R-27 azaldı / kapatılabilir, R-28 (Gemini kota / servis dalgalanması) eklendi, toplam 28 risk; Change Request gerekmedi. Yürütme kaydında kısmi yeniden yürütme sürümü `v1.2-aday (1a32241, BUG-011 düzeltmesi)`; ilk koşu (v1.1) satırları korunur | Esra Torun |
| v1.29 | 12.12.2026 | BUG-011 (Issue #27) Closed: Hülya Cerit Issue #27'de Retest Pass yazdı (12.12.2026 19:37) ve PR #29'u onayladı; Issue PR #29 merge'üyle (018f2c2) kapandı. §10'da R-27 **Kapandı**; RTM'de BUG-011 Closed. İşveren UAT gözleminden BUG-012 (Issue #33, Low/P3, açık – kalan hata) açıldı; RTM FR-03, FR-07, UI-04. §14'e `08_Final_Assessment/` Quality_Metrics_Report ve VV_Summary_Report, `05_Dynamic_Testing/Coverage_Report/v1.2/` (v1.2-aday tam test koşusu) eklendi | Esra Torun |
| v1.30 | 12.12.2026 | §14 `06_Validation/` satırı: işveren UAT raporu `UAT_Report_FitDenge.pdf` (PR #32; karar KABUL) işveren belgesi olarak yazıldı; "UAT planı, senaryo sonuçları" ifadesi TC-A senaryolarının yeri (`Test_Design.md` §10) ve VV_Summary_Report UAT özetiyle değiştirildi ([PR #34 incelemesi](https://github.com/Esratorun/fitdenge/pull/34#pullrequestreview-6314791232) madde 5) | Esra Torun |
| v1.31 | 12.12.2026 | §9 UAT grubu satırı: işveren UAT'si yürütüldü (KABUL); NFR-07 katılımcı sapması. §14 `06_Validation/` satırına `NFR-07_Sonuc_Raporu` ve `UAT_Report_Ek` eklendi. Yürütme kaydına TC-N-19 (v1.1 `1f5abe0`) ve TC-A-01..08 (işveren UAT, `1a32241`) kısmi yürütme olarak işlendi | Esra Torun |

## 2. Amaçlar

1. SRS v1.0'daki 19 fonksiyonel (FR-01..FR-19) ve SRS eklerindeki FR-20 ile FR-21 (CR-01, v1.1), 10 fonksiyonel olmayan (NFR-01..NFR-10)
   gereksinimin ve 13 iş kuralının (BR-01..BR-13) karşılandığını **doğrulamak**
   (verification): her gereksinim en az bir testle izlenir, gereksinim kapsamı %100.
2. Ürünün kullanıcı ihtiyacını karşıladığını bağımsız UAT grubuyla **geçerlemek**
   (validation): Project Vision'daki başarı ölçütleri BG-01..BG-08.
3. Yüksek riskli alanlarda (hesaplama, zamana bağlı kurallar, yetki, transaction) hataları
   erken bulmak; risk tabanlı sıralama ile sınırlı süreyi en çok riske harcamak.
4. Test sonuçlarını, kapsam ve metrikleri yalnızca gerçek araç çıktısından raporlamak;
   başarısız sonuçları gizlememek.
5. v1.0 → v1.1 arasında hata düzeltmeleri ve Change Request'lerin mevcut işlevleri
   bozmadığını retest ve regresyonla göstermek.

## 3. Kapsam ve kapsam dışı

### 3.1 Test edilecek modüller (SRS 2.1)

| Modül | İçerik | Gereksinimler |
|---|---|---|
| M1 Hesap ve kimlik | Kayıt, KVKK açık rıza, giriş/çıkış, profil, rol | FR-01, FR-02, BR-01, NFR-04, NFR-05 |
| M2 Kalori hesaplama | Besin arama, hesaplama, fotoğraftan tanıma, öğün | FR-03, FR-04, FR-05, BR-11, BR-12, NFR-02, NFR-03 |
| M3 Su ve egzersiz günlüğü | Su hedefi/kaydı, egzersiz, enerji dengesi | FR-06, FR-07, FR-08, BR-08, BR-12 |
| M4 Uzman doğrulama | Uzman kaydı, belge, admin onay/ret, rozet | FR-09, FR-10, BR-02, BR-07, BR-09 |
| M5 Abonelik | Uzman listesi, abone olma, iptal, süre sonu | FR-11, FR-12, BR-03, BR-04, BR-05, BR-06, NFR-08 |
| M6 Özel oda | Mesaj, program, danışan kayıtları, günlük özet, işaretleme | FR-13..FR-16, BR-05, BR-13 |
| M7 Topluluk | Gönderi, takip, beğeni, yorum, akış | FR-17, FR-18, FR-19, BR-10 |
| Admin kullanıcı yönetimi (SRS eki) | Hesap listeleme, arama, ekleme, düzenleme, şifre atama, silme (pasife alma) | FR-20, NFR-04, NFR-05, V-49, V-50 |
| Verilerimi indir (CR-01, SRS eki, v1.1) | Kullanıcının kendi öğün, su ve egzersiz kayıtlarını CSV olarak indirmesi (Profil sayfası) | FR-21, NFR-05, NFR-06, V-56..V-61 |

Ayrıca: kullanıcı arayüzü gereksinimleri UI-01..UI-04, REST hata biçimi (SRS 5.2), AI
arabirimi (SRS 5.3), tüm NFR'ler.

### 3.2 Kapsam dışı (Project Vision v1.0 Bölüm 5)

- Yapay zekâ modelinin sıfırdan eğitilmesi; tabakta birden fazla besinin porsiyon miktarının
  otomatik tahmini
- Native iOS/Android uygulaması; barkod okuma ve paketli ürün veritabanı
- Gerçek ödeme entegrasyonu, fatura ve vergi işlemleri (ödeme simüle edilir)
- Akıllı saat ve sağlık uygulamaları entegrasyonu, otomatik adım sayma
- Görüntülü/sesli görüşme, push bildirim
- Tıbbi teşhis, ilaç önerisi, hastalığa özel klinik takip
- Belgelerin resmi kurumlar üzerinden otomatik doğrulanması
- Topluluk içeriği için moderasyon ve şikayet sistemi

Ek test kısıtları:

- Güvenlik testleri (yetkisiz erişim, SQL enjeksiyon, XSS, dosya içeriği) **yalnızca
  ekibin kendi test ortamında** yapılır (CO-05); dış sistemlere ve AI servis sağlayıcısına
  saldırı niteliğinde test yapılmaz.
- Gerçek AI servisinin kendisi test nesnesi değildir; yalnızca FoodRecognizer arabirimi
  üzerinden entegrasyonu ve NFR-02/NFR-03 ölçümleri yapılır.
- Test ortamı tarayıcısı Google Chrome'dur (Android ve masaüstü, SRS 1.2); diğer
  tarayıcılar test edilmez.

### 3.3 Gelecek sürüm önerileri

FR-20 (admin kullanıcı yönetimi) kapsamında bilinçli olarak yapılmayanlar; bu sürümde test
edilmez:

- Kullanıcı profil fotoğrafı
- Toplu işlem (birden çok hesabı birlikte pasife alma, rol veya durum değiştirme)
- E-posta ile şifre sıfırlama (bu sürümde yalnızca admin yeni şifre atar, V-50)
- Silinen (pasife alınan) hesapların geri alınması

FR-21 (Verilerimi indir, CR-01) kapsamında bilinçli olarak yapılmayanlar:

- Profil, abonelik, oda mesajları ve topluluk gönderilerinin indirilmesi
- JSON/PDF gibi başka biçimler; e-postayla gönderim
- KVKK md. 11'in diğer hakları (ör. hesap silme talebi)

## 4. Test seviyeleri ve hedefler

| Seviye | Amaç | Hedef (en az) | Planlanan (Test_Design v1.4) | Ortam |
|---|---|---|---|---|
| Unit | BR ve doğrulama fonksiyonları, durum makineleri | ≥ 15 otomatik test | 120 (TC-U) | pytest, sabit clock |
| Integration | API + veritabanı + mock AI; transaction, yetki, eşzamanlılık | ≥ 6 | 72 (TC-I) | pytest + TestClient/httpx, geçici SQLite |
| System | Uçtan uca use case akışları ve UI gereksinimleri | ≥ 8 fonksiyonel | 20 (TC-S) | Çalışan uygulama, Chrome 360/1280 px |
| Fonksiyonel olmayan | NFR-01..NFR-10 ölçümleri | Her NFR ≥ 1 | 29 (TC-N) | Locust, veritabanı incelemesi, pytest-cov, Radon |
| UAT | Bağımsız grup tarafından kabul | ≥ 5 bağımsız senaryo | 8 (TC-A) | v1.0, seed verisi |
| Regression | v1.1 değişikliklerinden sonra mevcut testlerin yeniden yürütülmesi | ≥ 5 yeniden yürütülen test | Tam otomatik suite + §13.3 temel seti | GitHub Actions + yerel |

Sayılar `test_id_listesi.md`'den alınmıştır; seviye bazında ayrıntı orada ve
`Test_Design.md` §0.1'dedir.

**Kapsam hedefleri**

| Ölçüt | Hedef | Ölçüm |
|---|---|---|
| Statement coverage | ≥ %80 | `03_Application/` içinde `python -m pytest` (`--cov=src/fitdenge --cov-branch`, `pyproject.toml`); kapı: `python scripts/check_coverage.py` (CI'da hedef altı başarısız) |
| Branch coverage | ≥ %70 | aynı komut (branch açık); aynı kapı, statement'tan ayrı denetlenir (`fail_under` birleşik yüzde verdiği için kullanılmaz) |
| Cyclomatic complexity | Fonksiyon başına ≤ 10 | `radon cc -s -a src/fitdenge` ve `python scripts/check_complexity.py` (CC > 10 ise başarısız) |
| Gereksinim kapsamı | %100 (FR + NFR; BR de izlenir) | RTM; `build_test_id_list.py` kontrolü |

Kod kapsamı yalnızca `03_Application/src/fitdenge` üzerinden ölçülür; test kodu, seed,
script'ler, Alembic migration'ları ve 01/02/04-08 klasörleri ölçüme girmez. Dışlanacak
dosyalar `03_Application/pyproject.toml` içindeki `[tool.coverage]` bölümünde her biri
gerekçeli yazılır. Aday dışlamalar ve gerekçeleri:

| Aday dışlama | Gerekçe |
|---|---|
| Alembic migration dosyaları (`03_Application/alembic/versions/*`; `src/fitdenge` dışında olduğu için zaten ölçülmez) | Araçla üretilen şema betikleri; doğruluğu migration'ın boş veritabanına uygulanmasıyla (integration) kanıtlanır |
| Uygulamayı başlatan giriş noktası (uvicorn `__main__` bloğu) | Yalnızca süreç başlatır; iş mantığı içermez |
| Gerçek AI servis adaptörünün ağ çağrısı yapan kısmı | Testlerde FoodRecognizer mock'u kullanılır (CO-04); gerçek çağrı NFR-02/NFR-03 ölçümlerinde ayrıca yürütülür |

Kesin dışlama listesi v1.0 ölçümünden önce belirlenir; listede olmayan hiçbir dosya
ölçümden çıkarılmaz ve dışlamalar kapsam raporunda açıkça gösterilir.

**Not:** Yukarıdaki sayısal hedefler (seviye başına test sayıları, %80/%70 kapsam,
%100 gereksinim kapsamı) **bu dersin ve SRS NFR-10'un hedefleridir**; evrensel bir
kalite eşiği değildir. Yüksek kapsam tek başına hatasızlık göstermez; bu nedenle
kapsam, risk tabanlı kara kutu tasarımıyla birlikte kullanılır.

## 5. Test stratejisi

### 5.1 Risk tabanlı önceliklendirme

Riskler `Risk_Analysis.xlsx` içinde Olasılık × Etki ile skorlanır (≥ 15 Yüksek, 8–14 Orta,
≤ 7 Düşük). Her FR/NFR, ilişkili risklerin en yüksek skoruna göre sıralanır
("Gereksinim_Önceliği" sayfası). Uygulama sırası:

1. **Yüksek** riskli gereksinimlerin testleri, ilgili kodla aynı PR'da yazılır ve ilk
   yürütülür: BR-12 hesaplama, BR-05/BR-06/BR-08 zamana bağlı kurallar, BR-13/NFR-05 yetki,
   NFR-08 transaction.
2. **Orta** riskliler: yaş, kontenjan, dosya/XSS, AI süre ve doğruluk, uzman başvurusu.
3. **Düşük** riskliler: performans, topluluk etkileşimleri, BR-07.

Süre daraldığında önce Düşük seviyedeki ayrıntı testleri ertelenir; Yüksek seviye
testlerden ödün verilmez. Ertelenen her test raporda gösterilir.

### 5.2 Teknikler

- **Kara kutu** (ISO/IEC/IEEE 29119-4): denklik sınıfı bölümleme (EP), sınır değer analizi
  (BVA), karar tablosu, durum geçişi, error guessing.
- **Beyaz kutu**: statement ve branch kapsamı (pytest-cov); kapsanmayan dallar için ek
  unit test.
- **Statik**: kod incelemesi (PR), Ruff, Radon (NFR-10), NFR-04 kod incelemesi.
- **Deneyim tabanlı**: UAT ve NFR-07 görev testi.

| Teknik | Uygulandığı gereksinimler | Test_Design bölümü |
|---|---|---|
| EP | FR-01 kayıt alanları (e-posta, şifre, boy, kilo, rol, KVKK); BR-09 belge türü; BR-10 metin ve "yalnızca boşluk"; BR-12 hesap sınıfları ve beklenen değer | §1 |
| BVA | BR-01 yaş; FR-01 şifre/boy/kilo; FR-03 miktar; FR-06 su hedefi ve bardak; FR-07 süre ve kalori; BR-04 kontenjan; BR-06 72 saat; BR-08 tarih penceresi; BR-09 boyut ve sayı; BR-10 uzunluk; BR-11 skor eşiği; FR-04 10 MB; FR-13 mesaj; FR-09 özgeçmiş ve ücret; FR-10 gerekçe | §2 |
| Karar tablosu | SRS 6.1 abonelik (BR-02, BR-03, BR-04); SRS 6.2 fotoğraf tanıma (FR-04, BR-11); BR-07 yeniden başvuru; BR-13 uzman erişimi | §3 |
| Durum geçişi | Abonelik (FR-12, BR-05, BR-06); uzman başvurusu (FR-09, FR-10, BR-07); program maddesi (FR-16, BR-08) | §4 |
| Error guessing | NFR-06 (XSS, SQL enjeksiyon, dosya içeriği); FR-19 çift beğeni; BR-04 eşzamanlı son kontenjan; BR-12 yuvarlama sınırları; BR-01/BR-06/BR-08 gece yarısı ve saat dilimi | §6 |
| Statement / branch | Tüm `03_Application/src`; özellikle BR fonksiyonlarının her dalı | §9 |
| Use case / senaryo | UC-01..UC-06 normal, alternatif ve istisnai akışlar; UI-01..UI-04 | §5 (TC-S), §10 (TC-A) |
| NFR ölçümü | NFR-01..NFR-10 | §7 (TC-N) |

### 5.3 Test otomasyonu ve izlenebilirlik

- Unit ve integration testleri pytest ile otomatiktir ve her PR'da GitHub Actions'ta
  koşar. Test fonksiyon adı veya docstring'i ilgili ID'yi içerir
  (ör. `test_br12_kalori_half_up`, docstring'de `TC-U-09`).
- Zaman tek bir clock bağımlılığından okunur; testlerde sabitlenir (T0 = 08.12.2026 10:00
  Europe/Istanbul). AI servisi FoodRecognizer arabirimi üzerinden mock'lanır.
- İzlenebilirlik: gereksinim → test ID (`test_id_listesi.md`) → test kodu → sonuç
  (`Test_Cases.xlsx`, RTM) → hata kaydı.

## 6. Araçlar, ortam ve sürümler

| Bileşen | Seçim | Sürüm |
|---|---|---|
| Geliştirme makinesi | Windows 11 | Home 10.0.26300 |
| CI | GitHub Actions, `ubuntu-latest`; süreç saat dilimi `TZ: UTC` (R-10) | – |
| Dil | Python | 3.12 (yerel 3.12.9) |
| Web çatısı | FastAPI (Starlette), Uvicorn | 0.165.1 (Starlette 1.10.0), 0.55.0 |
| ORM / migration | SQLAlchemy 2, Alembic | 2.1.9, 1.20.1 |
| Veritabanı | SQLite (Python `sqlite3` modülü) | yerel 3.45.3; CI'da `ubuntu-latest` Python 3.12 ile gelen sürüm (CI günlüğünde yazılır) |
| Doğrulama ve ayarlar | Pydantic v2, pydantic-settings | 2.14.4, 2.16.4 |
| Parola özeti (NFR-04) | bcrypt (cost 12); girdi SHA-256 + base64 ön özeti (FR-01'in 64 karakterlik çok baytlı parolası bcrypt'in 72 bayt sınırını aşabildiği için) | 5.1.0 |
| Saat dilimi verisi | tzdata (Windows'ta `zoneinfo` için) | 2026.6 |
| Test | pytest, pytest-cov (branch açık), coverage, FastAPI TestClient / httpx | 9.2.0, 7.1.0, 7.18.0, 0.29.0 |
| Statik analiz | Ruff, Radon | 0.17.6, 6.0.1 |
| Yük testi | Locust | 2.48.0 |
| AI görüntü tanıma (FR-04, CO-04) | Google Gemini API, model `gemini-3.5-flash-lite` (`AI_MODEL`; kararlı, görüntü girişi, ücretsiz katman; yedek `gemini-3.1-flash-lite`), düşünme düzeyi `minimal`, google-genai SDK; anahtar yalnızca `.env` → `AI_SERVICE_API_KEY` | SDK 3.7.0 |
| Fotoğraf hazırlama (TC-N-04, geliştirme aracı) | Pillow: NFR-03 setini 1600 px / JPEG kalite 85'e küçültme | 13.0.0 |
| Tarayıcı | Google Chrome – Android ve masaüstü (SRS 1.2) | test anında kaydedilir |
| Belge araçları | openpyxl, markdown (`source/requirements-docs.txt`) | 3.1.5, 3.11.4 |

Sürümler 3. Altyapı adımında kurulan ve `03_Application/requirements.txt` ile
`requirements-dev.txt` dosyalarında `==` ile sabitlenen sürümlerdir (v1.2). Dolaylı
bağımlılıklar dahil kurulan tüm paketlerin (68 paket; M2'de google-genai ve Pillow ile 81) sürümleri `03_Application/constraints.txt`
kilit dosyasında sabittir (v1.5, PR #2 onay notu 2). Yerelde ve CI'da kurulum
`python -m pip install -r requirements-dev.txt -c constraints.txt` komutuyla yapılır; CI
kurulumdan sonra `python scripts/check_constraints.py` ile kurulu her paketin kilitte aynı
sürümle bulunduğunu denetler, eksik veya farklı sürüm varsa iş başarısız olur. Gerekçe:
04.12.2026'da sabitlenmemiş dolaylı bağımlılık `opentelemetry-api`'nin yeni sürümü CI'da her
isteği 500'e çevirdi (run 47400207393); yerel ortam eski sürümle bu hatayı gizledi. Satır sonları `.gitattributes` ile LF'ye
sabitlenmiştir (CI Linux'ta çalışır).

AI servisi (v1.8): Gemini model adı `AI_MODEL` ayarından gelir; v1.8'de varsayılan `gemini-3.8-flash` idi (v1.9'da değişti, aşağıda);
05.12.2026'da SDK model listesinde ve Gemini API model/fiyat sayfalarında kararlı ve ücretsiz
katmanda görünen tek güncel Flash modelidir (3.5 ve 3.7 Flash kullanımdan kalkmış; ücretli
fiyatlar 01.01.2027'de değişiyor). Ücretsiz katman model başına **günde 20 istek** ile
sınırlıdır (429 RESOURCE_EXHAUSTED ile gözlendi); NFR-02/NFR-03 ölçümleri (TC-N-02, TC-N-04,
TC-N-05) bu kotaya göre günlere bölünerek planlanır. CI'da gerçek servis çağrılmaz
(`gercek_ai` işaretli testler varsayılan koşudan çıkarılır, anahtar yoksa atlanır).

Model kararı (v1.9, 05.12.2026): NFR-03 ön denemesinin 1. koşusu `gemini-3.8-flash` ile yapıldı ve adaptör hatası (BUG-001, https://github.com/Esratorun/fitdenge/issues/4) nedeniyle ölçüm yapılamadı. 2. koşudan önce, günlük 20 istek kotası (kalan ölçümler yaklaşık 90 istek gerektiriyor: TC-N-04 10, TC-N-02 30, TC-N-05 50) ve ölçülen 16–86 sn gecikme (NFR-02 riski) gerekçesiyle varsayılan model **Gemini 3.5 Flash Lite** (`gemini-3.5-flash-lite`) oldu; yedek **Gemini 3.1 Flash Lite** (`gemini-3.1-flash-lite`). **Karar ölçüm sonucundan önce alınmıştır.**

- Model kimliği SDK model listesinden (`models.list`, kota harcamaz) ve Gemini API model sayfasından doğrulandı: kararlı (stable), kapatma tarihi duyurulmamış; giriş metin, **görüntü**, video, ses, PDF; yapılandırılmış çıktı destekli. Yedek `gemini-3.1-flash-lite` kararlı, en erken kapatma 07.05.2027 (deprecations sayfası).
- Ücretsiz katman kotaları: `gemini-3.5-flash-lite` dakikada 15, günde 500 istek; `gemini-3.8-flash` dakikada 5, günde 20 istek (ekibin Google AI Studio kota görünümünden aldığı değerler; resmi rate-limits sayfası model bazında sayı vermiyor; 3.8 Flash'ın 20 istek sınırı 429 yanıtındaki `quotaValue: 20` ile de gözlendi).
- Düşünme: Gemini belgesine göre bu modelde varsayılan düzey `minimal` ("neredeyse kapalı, en düşük gecikme"); tamamen kapatma belgede tanımlı değil. Sınıflandırma görevi için adaptörde `thinking_level=MINIMAL` açıkça verilir (önceden `LOW`). `gemini-3.8-flash` `minimal` düzeyini desteklemediği için `AI_MODEL` yalnızca bu düzeyi destekleyen bir modele (3.5 / 3.1 Flash Lite) ayarlanmalıdır.

Gerçek servis testi (`gercek_ai`, v1.11, PR #5 onay notu 5): Mock (`MockFoodRecognizer`) gerçek
servisin şema ve istek kurallarını uygulamaz; BUG-001 bu yüzden mock testlerden geçip yalnızca gerçek
serviste görüldü. Bu nedenle `services/gemini_recognizer.py` (yanıt şeması, yönerge, model veya
düşünme ayarı), `services/food_recognizer.py` arayüzü, `google-genai` sürümü ya da `AI_MODEL`
varsayılanı değişen her PR'da, **birleştirmeden önce** geliştirici `03_Application` içinde
`python -m pytest -m gercek_ai --no-cov` komutunu (`.env`'de `AI_SERVICE_API_KEY` tanımlıyken) bir
kez çalıştırır ve sonucu (geçti/kaldı, model, tarih) PR açıklamasına yazar; "skipped" çalıştırılmış
sayılmaz. Test 1 istek harcar. İnceleyen bu satırı PR kontrol listesinde arar. CI'da gerçek servis
çağrılmadığı için bu kural CI'ı tamamlar, yerine geçmez.

## 7. Test verisi yönetimi

| Veri | İçerik | Konum / yöntem |
|---|---|---|
| Seed | En az 200 besin (100 g başına kalori ve makro, AS-02), en az bir admin (AS-05), örnek uzmanlar (PENDING, APPROVED, REJECTED), örnek kullanıcılar | Seed script'i (her zaman güncel tutulur); veritabanı dosyası commit edilmez |
| Test verileri | Sınır değer girdileri, örnek dosyalar (5 MB ± 1 bayt belge, 10 MB ± 1 bayt fotoğraf, uzantısı/içeriği uyumsuz dosyalar) | `02_Test_Planning/Test_Data/` (büyük dosyalar testte üretilir) |
| NFR-01 yük verisi | 1000 gönderi, 50 uzman, 200 besin | Ayrı yük seed script'i; Locust senaryosu |
| NFR-03 doğruluk seti | 50 etiketli fotoğraf, ≥ 20 farklı besin, tümü veritabanında; ekipçe çekilmiş veya serbest lisanslı; depoda sürümlenir | `02_Test_Planning/Test_Data/` (lisans bilgisiyle) |
| NFR-03 ön deneme | 10 fotoğraf, geliştirmenin ilk haftası | Aynı klasör; sonuç raporlanır |
| Zaman | Sabitlenebilir clock; T0 = 08.12.2026 10:00 Europe/Istanbul | Test fixture'ı |
| AI servisi | FoodRecognizer mock: belirli skorlar, gecikme (15 sn), hata, erişilemezlik | Test fixture'ı (CO-04) |

**Gerçek kişisel veri kullanılmaz.** Ad, e-posta ve doğum tarihleri uydurmadır
(`@ornek.com` alan adı); gerçek parola, token veya API anahtarı depoya eklenmez
(`.env` git dışıdır, `.env.example` yalnızca anahtar adlarını içerir).

## 8. Takvim

| Tarih | İş | Sorumlu | Kilometre taşı |
|---|---|---|---|
| 03.12.2026 | Test planlama (STP, risk analizi, test tasarımı) | Esra Torun, Hülya Cerit | STP v1.0 |
| 04–07.12.2026 | Geliştirme + unit/integration testleri (altyapı, M1–M7); her PR'ın kod incelemesi | Esra Torun (geliştirme), Hülya Cerit (inceleme) | – |
| 07–08.12.2026 | System ve NFR testleri (NFR-01 Locust, NFR-02/NFR-03 resmi ölçümleri dahil); v1.0 etiketi | Esra Torun (test kodu, yürütme ve ölçümler), Hülya Cerit (inceleme ve sonuçların bağımsız doğrulanması) | **v1.0** |
| 08–09.12.2026 | UAT (bağımsız grup) | Hülya Cerit | UAT kararı |
| 09–10.12.2026 | Hata düzeltme, Change Request, retest ve regresyon; v1.1 etiketi | Hülya Cerit (hata yönetimi, retest), Esra Torun (düzeltme) | **v1.1** |
| 10–12.12.2026 | Raporlar (statik, dinamik, kapsam, UAT, hata yönetimi, final) | Her üye kendi bölümü | – |
| 12.12.2026 | Teslim | Esra Torun, Hülya Cerit | Teslim |
| 17.12.2026 | Sunum | Esra Torun, Hülya Cerit | Sunum |

**Çalışma sırası (v1.10, 05.12.2026'da güncellendi).** İlk planda M3'ten sonra bir devir
noktası vardı; görev dağılımı değiştiği için **devir yapılmaz**. Sıra: hazırlık → test planlama
→ altyapı → M1+M2 → M3 → M4+M5 → M6+M7 (geliştirme ve unit/integration testleri: Esra Torun)
→ sistem/NFR testleri ve v1.0 (test kodu, yürütme ve ölçümler: Esra Torun; inceleme ve bağımsız
doğrulama: Hülya Cerit) → UAT, hatalar, CR, v1.1
(UAT ve hata yönetimi: Hülya Cerit; düzeltmeler: Esra Torun) → raporlar. Geliştirme modül
başına küçük PR'larla ilerler; her PR'ı diğer üye inceler. Sistem/NFR test kodları ve ölçüm
script'leri geliştirme sürerken, ilgili modül `main`'e girdikçe hazırlanabilir.

**Adım 8-A notu (v1.23, 12.12.2026; v1.24'te tabloya işlendi).** Adım 8-A (fotoğrafsız kısım) Esra Torun tarafından yürütüldü; Hülya Cerit inceler. NFR-02/03 ölçümleri Esra tarafından yürütülür, Hülya sonuçları bağımsız olarak doğrular. v1.24'te §8 takvim satırı ve §9 tablosu bu gerçek dağılıma uyarlandı (PR #24, inceleme bulgusu 24.1).

## 9. Roller ve sorumluluklar

| Kişi / grup | Rol | Sorumluluklar |
|---|---|---|
| Esra Torun | Geliştirici / QA | Test planlama; altyapı; M1–M7 geliştirme, unit ve integration testleri (BR-01, BR-08, BR-12, BR-13/NFR-05 yetki, NFR-08 transaction, eşzamanlılık dahil); sistem testleri (TC-S) ve NFR test kodları, yürütülmesi ve ölçümleri (NFR-01 Locust yük testi, NFR-02/NFR-03 resmi ölçümleri); hata düzeltmeleri; Hülya Cerit'in PR'larının incelemesi |
| Hülya Cerit | QA / inceleyici | Tüm geliştirme ve test PR'larının kod incelemesi; sistem (TC-S) ve NFR test kodlarının, yürütme kayıtlarının ve ölçümlerin (NFR-01, NFR-02/NFR-03) incelenmesi ve sonuçların bağımsız doğrulanması; UAT yürütme ve koordinasyonu; hata yönetimi (hata kayıtları, retest/regresyon takibi). Kendi işlerini kendi GitHub hesabından açtığı PR'larla gönderir |
| Esra Torun, Hülya Cerit | Ortak | Karşılıklı PR incelemesi (yönerge 4.3: her öğrenci diğerinin en az bir PR'ını inceler); Change Request'ler; raporlarda her üye kendi bölümünü yazar |
| Alper Serin, Rabia Kayıkcı | İşveren ekip (gereksinim sahibi) | Gereksinim soruları ve varsayımların teyidi, Change Request onayı, kabul kararına girdi |
| Bağımsız UAT grubu | Kabul testi | TC-A senaryolarını yürütme, NFR-07 için 2 katılımcı, kabul kararı (BG-08). UAT'yi işveren ekip (Alper Serin, Rabia Kayıkcı) 12.12.2026'da yürüttü, karar KABUL (`06_Validation/UAT_Report_FitDenge.pdf`, ekip eki `UAT_Report_Ek.md`). NFR-07 görev testinde UAT grubundan katılımcı olmadı; 5 ekip dışı gönüllü katıldı (sapma, `NFR-07_Sonuc_Raporu.md` §6) |

Her PR diğer ekip üyesi tarafından incelenir ve onaylanmadan `main`'e girmez
(karşılıklı PR incelemesi; `main`'e doğrudan push yok).

Görev dağılımı v1.10'da (05.12.2026) güncellendi: ilk plandaki M3 sonrası devir yapılmaz.
Planlama, altyapı, M1–M7 geliştirmesi ve sistem/NFR testlerinin kodu, yürütülmesi ve ölçümleri
Esra Torun; kod incelemesi, sistem/NFR sonuçlarının bağımsız doğrulanması, UAT ve hata yönetimi
Hülya Cerit (v1.24). Esra Torun'un PR'larını Hülya Cerit, Hülya
Cerit'in PR'larını Esra Torun inceler; raporlarda her üye kendi bölümünü yazar.

**Adım 8-A notu (v1.23, 12.12.2026; v1.24'te tabloya işlendi).** Adım 8-A (fotoğrafsız kısım) Esra Torun tarafından yürütüldü; Hülya Cerit inceler. NFR-02/03 ölçümleri Esra tarafından yürütülür, Hülya sonuçları bağımsız olarak doğrular. v1.24'te §8 takvim satırı ve §9 tablosu bu gerçek dağılıma uyarlandı (PR #24, inceleme bulgusu 24.1).

## 10. Riskler

Tüm riskler, ölçek tanımları ve gereksinim bazında test sırası `../Risk_Analysis.xlsx`
dosyasındadır (üreten script: `build_risk.py`). Vision'daki R-01..R-05 kaynak gösterilerek
alınmış, R-06..R-21 ürün ve proje riskleri olarak eklenmiştir (toplam 21 risk:
Yüksek 5, Orta 13, Düşük 3 – v1.0 değerlendirmesi).

v1.10 (05.12.2026, görev dağılımı güncellendi): R-17 (M3 sonrası devirde bilgi kaybı) **Kapandı –
devir yapılmadı**; yerine R-22 eklendi. Toplam 22 risk: Yüksek 6, Orta 13 (biri kapalı: R-17),
Düşük 3. Risk sorumluları yeni dağılıma göre güncellendi (Sorumlu sütunu).

v1.26 (12.12.2026, Adım 8-B): NFR-02/NFR-03 resmi ölçümü v1.1 kodunda (`2aa8350`) gerçek AI
servisiyle, `02_Test_Planning/Test_Data/ai_50/` setiyle ve Test_Design §7.1 kuralıyla yapıldı.
Hedefler **karşılanmadı**: NFR-03 ilk 3 aday isabeti 30/50 = %60,00 (hedef ≥ %70; 19 servis
hatası isabetsiz sayıldı: 17 × 504, 2 × 503), NFR-02'de ≤ 5 sn ve servis hatasız istek 13/30 =
%43,33 (hedef ≥ %90; p90 10,03 sn). Kanıt: `05_Dynamic_Testing/NFR03_Olcum/`,
`05_Dynamic_Testing/NFR02_Olcum/`; ayrıntı System_Test_Report "Adım 8-B". R-13 gerçekleşti;
yeni risk **R-27** eklendi (O 5 × E 3 = 15, Yüksek). Toplam 27 risk.

**Kalan risk / önerilen aksiyon (Adım 8-B):**

- Kalan risk: v1.1'de fotoğraftan tanıma (FR-04) NFR-02 ve NFR-03 hedeflerinin altında çalışır;
  aday listesi geç gelebilir veya hiç gelmeyebilir. Kullanıcı onayı olmadan kayıt yapılmaz, metinle
  arama her zaman kullanılabilir (V-05).
- Önerilen aksiyon 1: SRS NFR-03 hedef tutmazsa Change Request öngörür (§13.1). Nasıl işleneceği
  ekip kararıdır; bu sürümde karar verilmedi.
- Önerilen aksiyon 2: inceleme bulgusu (kod değiştirilmedi) – fotoğraf servise küçültülmeden
  gönderiliyor; zaman aşımı sunucuda 10 sn (`AI_TIMEOUT_SECONDS`) ve SDK isteğinde 10 000 ms;
  model `gemini-3.5-flash-lite`, düşünme düzeyi `minimal`. Issue açılıp açılmayacağı ekip kararıdır.
- Önerilen aksiyon 3: düzeltme yapılırsa TC-N-02 ve TC-N-05 aynı setle ve aynı kuralla yeniden
  koşulur; sonuçlar yürütme kaydında ayrı satır olarak kalır. Başarısız sonuçlar gizlenmez (§11.2).

v1.28 (12.12.2026, BUG-011 düzeltmesi sonrası): önerilen aksiyon 2 BUG-011 (Issue #27, PR #28, V-62)
ile uygulandı; aksiyon 3 gereği TC-N-02 ve TC-N-05 `main` `1a32241` üzerinde aynı setle ve aynı kuralla
birer kez yeniden koşuldu. Sonuç: NFR-03 41/50 = %82,00 (hedef ≥ %70; servis hatası 8: 5 × 504,
3 × 503), NFR-02'de ≤ 5 sn ve servis hatasız istek 28/30 = %93,33 (hedef ≥ %90; p90 4,30 sn, en
yüksek 7,44 sn, servis hatası 0) – iki hedef de **karşılandı**. Kanıt:
`05_Dynamic_Testing/NFR03_Olcum_v1_1_duzeltme/`, `05_Dynamic_Testing/NFR02_Olcum_v1_1_duzeltme/`;
yan yana tablo System_Test_Report "Düzeltme sonrası ölçüm". İlk koşunun klasörleri ve Fail satırları
değişmedi. Change Request (aksiyon 1) gerekmedi. R-27 **azaldı / kapatılabilir** (kapanış BUG-011
retestinden sonra); kalan servis dalgalanması için **R-28** eklendi (O 3 × E 2 = 6, Düşük). Toplam
28 risk. Sınırlar: her ölçüm tek koşu; ilk koşudaki 291,72 sn'lik isteğin nedeni doğrulanamadı.

v1.29 (12.12.2026, BUG-011 kapanışı): Hülya Cerit BUG-011 retestini yaptı (Issue #27 yorumu, 12.12.2026 19:37: kapanış ölçütleri (a)–(c) Pass, NFR-02 ve NFR-03 hedefleri Pass; sayılar `sonuclar.csv`'den yeniden hesaplandı) ve PR #29'u onayladı; BUG-011 **Closed**, R-27 **Kapandı**. Kalan servis dalgalanması R-28 ile izlenmeye devam eder (her ölçüm tek koşu).

En yüksek skorlu 6 risk (tümü Yüksek seviye):

| Risk | Tür | Özet | O × E = Skor | Önlem özeti |
|---|---|---|---|---|
| R-09 | Ürün | BR-12 kalori/makro yuvarlama hatası (float, banker's rounding, 4.05 sınırı) | 4 × 4 = 16 | Decimal + ROUND_HALF_UP; AC beklenen değerleri; x.x5 sınır testleri |
| R-10 | Ürün | BR-05/BR-06/BR-08 zamana bağlı kurallar; saat dilimi ve gece yarısı kayması | 4 × 4 = 16 | Tek clock, sabit saat; Europe/Istanbul; 72:00 ve bugün±sınır testleri; CI `TZ: UTC` ile çalışır (sunucu UTC iken kayma denenir) |
| R-16 | Proje | 10 günlük takvimin yetmemesi | 4 × 4 = 16 | Risk tabanlı sıra; testler kodla birlikte; günlük takip |
| R-22 | Proje | Tek geliştiricide iş yükü ve araç kullanım sınırları nedeniyle takvim kayması | 4 × 4 = 16 | Modül başına küçük PR'lar; günlük ILERLEME takibi |
| R-07 | Ürün | NFR-08 abonelik + oda tek transaction olmaması, yarım kayıt | 3 × 5 = 15 | Tek transaction; hata enjeksiyonlu integration testi |
| R-08 | Ürün | BR-13/NFR-05 sağlık verisine yetkisiz erişim (eksik yetki kontrolü) | 3 × 5 = 15 | Merkezi yetki; ≥ 10 yetkisiz erişim senaryosu, %100 ret |

## 11. Giriş, çıkış, durdurma ve yeniden başlama kriterleri

### 11.1 Giriş kriterleri

| Seviye | Giriş kriteri |
|---|---|
| Unit | İlgili modülün kodu bir dalda derlenir/çalışır; test tasarımı (Test_Design) mevcut; clock ve FoodRecognizer arabirimleri tanımlı |
| Integration | İlgili unit testler geçer; migration boş veritabanına uygulanır; seed çalışır; mock AI hazır |
| System | Tüm modüller `main`'de birleşik; CI yeşil; seed verisi yüklü; uygulama Chrome'da açılır |
| NFR | System testlerinde açık Critical hata yok; yük verisi ve etiketli fotoğraf seti hazır |
| UAT | v1.0 etiketi atılmış; system testlerinin ≥ %95'i Pass; UAT senaryoları ve ortam erişimi UAT grubuna iletilmiş; eşleştirme tamamlanmış |
| Regression | v1.1 aday değişiklikleri (hata düzeltmesi, CR) PR ile `main`'de; retest planı hazır |

### 11.2 Çıkış kriterleri

1. Tüm gereksinimler (FR-01..FR-21, NFR-01..NFR-10) en az bir testle yürütülmüştür
   (gereksinim kapsamı %100).
2. Açık **Critical** hata yoktur.
3. Yürütülen testlerin **≥ %95'i Pass**'tir.
4. Kapsam hedefleri karşılanmıştır: statement ≥ %80, branch ≥ %70, CC ≤ 10.
5. UAT grubu en az "koşullu kabul" kararı vermiştir (BG-08).

Bir kriter karşılanmazsa: kalan riskler, etkilenen gereksinimler ve teslim kararı
gerekçesiyle Final Assessment raporunda yazılır. **Başarısız sonuçlar gizlenmez**;
Fail/Blocked testler, açık hatalar ve ölçülen (hedefin altındaki) değerler oldukları gibi
raporlanır.

### 11.3 Durdurma (askıya alma) kriterleri

- Bir Critical hata, ilgili seviyedeki testlerin %20'sinden fazlasını engelliyorsa
  (Blocked).
- Test ortamı (CI, veritabanı, seed) çalışmıyorsa veya sonuçlar güvenilir değilse.
- Gereksinimde test sonucunu değiştirecek bir belirsizlik ortaya çıkar ve kayıtlı bir
  varsayımla karşılanmıyorsa (ilgili testler askıya alınır, işverene sorulur).

### 11.4 Yeniden başlama kriterleri

- Engelleyen hata düzeltilmiş ve retest'i Pass olmuştur.
- Ortam yeniden kurulmuş ve duman testi (TC-S-01) geçmiştir.
- Belirsizlik işveren yanıtı veya Change Request ile kapanmıştır.
- Askıya alınan seviyedeki testler baştan yürütülür.

## 12. Hata yönetimi

Hatalar **GitHub Issues** üzerinde kaydedilir (etiketler: `bug`, severity, priority,
modül); özet ve kanıtlar `07_Defect_Management/` altında raporlanır.

Etiket adları (v1.12, PR #5 onay notu 7): `severity: Critical|High|Medium|Low` (§12.2),
`priority: P1|P2|P3|P4` (§12.2), `modül: M1`..`modül: M7` (§3.1). Her hata Issue'sunda `bug` ile
birlikte birer severity, priority ve modül etiketi bulunur. İlk uygulama: BUG-001
(https://github.com/Esratorun/fitdenge/issues/4) → `severity: High`, `priority: P1`, `modül: M2`.

### 12.1 Kayıt alanları

| Alan | Açıklama |
|---|---|
| Bug ID | BUG-xxx (Issue numarasıyla eşlenir) |
| İlgili gereksinim / test | FR/NFR/BR ID ve TC ID |
| Başlık | Kısa, gözlemlenen davranış |
| Tespit sürümü | Commit / etiket (ör. v1.0) |
| Ortam | Yerel Windows 11 / CI ubuntu-latest; tarayıcı ve sürüm |
| Yeniden üretim adımları | Numaralı, veriyle |
| Beklenen sonuç | Gereksinim/AC'ye dayalı |
| Gerçek sonuç | Gözlenen |
| Severity | Critical / High / Medium / Low |
| Priority | P1–P4 |
| Sorumlu | Düzeltecek kişi |
| Durum | Akıştaki durum (§12.3) |
| Kanıt | Ekran görüntüsü, log, test çıktısı |
| Kök neden | Düzeltme sonrası doldurulur |
| Düzeltme commit'i | Commit/PR bağlantısı |
| Düzeltilen sürüm | ör. v1.1 |
| Retest sonucu | Pass / Fail, tarih, test ID |

### 12.2 Severity ve priority

| Severity | Tanım |
|---|---|
| Critical | Güvenlik/gizlilik ihlali (yetkisiz sağlık verisi erişimi, düz metin şifre), veri kaybı veya tutarsızlık (yarım abonelik), uygulamanın veya ana akışın çalışmaması |
| High | Bir FR/BR yanlış çalışıyor (yanlış hesap, yanlış iade, kural ihlali), geçici çözüm yok |
| Medium | İşlev kısmen hatalı veya geçici çözüm var; NFR hedefi sınırda kaçırılıyor |
| Low | Kozmetik, metin/hizalama, kullanımı engellemeyen sorun |

| Priority | Tanım |
|---|---|
| P1 | Hemen; sürüm (v1.0/v1.1) bu hata kapanmadan çıkmaz |
| P2 | Mevcut sürümde düzeltilmeli |
| P3 | Süre kalırsa bu sürümde; yoksa kalan risk olarak raporlanır |
| P4 | Sonraki sürüme bırakılabilir |

### 12.3 Hata akışı

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Assigned
    Assigned --> InProgress: In Progress
    InProgress --> Resolved
    Resolved --> Retest
    Retest --> Closed: retest Pass
    Retest --> Reopened: retest Fail
    Reopened --> Assigned
    Closed --> [*]
```

New → Assigned → In Progress → Resolved → Retest → Closed; retest başarısızsa
**Reopened** olur ve yeniden atanır.

## 13. Değişiklik ve regresyon yaklaşımı

### 13.1 Change Request

- Her gereksinim değişikliği (işveren talebi, NFR-03 hedef güncellemesi, varsayımın
  işveren tarafından farklı yanıtlanması) **Change Request** (CR-xx) olarak
  `07_Defect_Management/` altında kaydedilir: ID, talep eden, gerekçe, etkilenen
  gereksinim/test/kod, etki analizi, karar, uygulanma sürümü.
- Onaylanan CR için önce test tasarımı ve test durumları güncellenir, sonra kod; değişiklik
  ayrı dalda ve PR ile yapılır.
- v1.1 CR kaydı: **CR-01** "Verilerimi indir" (FR-21; gerekçe KVKK erişim hakkı) –
  `07_Defect_Management/Change_Request.pdf`; onay V-61.

### 13.2 Retest ve regresyon ayrımı

| | Retest (confirmation) | Regresyon |
|---|---|---|
| Amaç | Düzeltilen hatanın/CR'nin gerçekten giderildiğini doğrulamak | Değişikliğin mevcut, değişmemiş işlevleri bozmadığını göstermek |
| Kapsam | Hatayı bulan test + CR için yeni/değişen testler | Değişen alanla ilişkili ve Yüksek riskli mevcut testler |
| Raporlama | Hata kaydında "Retest sonucu" | Ayrı regresyon tablosunda (önceki ve yeni sonuç yan yana) |

Raporlarda retest ve regresyon ayrı tablolarda gösterilir; bir test her iki tabloda
sayılmaz.

### 13.3 Regresyon seti

v1.1'de **en az 5 mevcut test** yeniden yürütülür. Tam otomatik suite (unit + integration)
CI'da her PR'da yeniden koşar; raporlanan temel regresyon seti, Yüksek riskli alanları
kapsayacak şekilde şunlardan oluşur (CR'lere göre genişletilir):

| Test ID | Alan | Risk |
|---|---|---|
| TC-U-09 | BR-12 kalori/makro hesabı (AC-02.1) | R-09 |
| TC-U-45 | BR-06 iade, tam 72:00 (V-01) | R-10 |
| TC-I-21 | BR-04 kontenjan, 21. abonelik reddi | R-06 |
| TC-I-28 | SRS 6.1 K5, abonelik + özel oda | R-07 |
| TC-I-32 | AI zaman aşımı 504 (V-05) | R-02 |
| TC-I-37 | BR-13 danışan olmayanın kayıtlarına erişim 403 | R-08 |
| TC-I-43 | CANCELLED aboneliği tekrar iptal 409 | R-10 |
| TC-N-08 | Oturumsuz istek 401 | R-08 |
| TC-N-21 | Transaction: oda adımında hata, yarım kayıt yok | R-07 |
| TC-S-01 | Kayıt, giriş, çıkış duman testi | – |

v1.1 (CR-01 ve Issue #22) için retest ve regresyon ayrı tablolarla
`07_Defect_Management/Regression_Test_Report.pdf` içinde raporlanır: retest Issue #22 testleri;
regresyon, değişiklikten etkilenebilecek mevcut testlerin (öğün/su/egzersiz listeleme ve düzenleme,
giriş, yetkilendirme, `/yonetim` diğer aramaları, profil sayfası ve yukarıdaki temel set) v1.0-aday
ve v1.1 sonuçları yan yana.

## 14. Teslim çıktıları

| Klasör / dosya | İçerik | Aşama |
|---|---|---|
| `README.md` | Proje özeti, ekip, kurulum, çalıştırma, belge bağlantıları | Sürekli |
| `.gitattributes` | Satır sonu (LF) ve ikili dosya kuralları | Test planlama |
| `01_Requirements/` | İşveren belgeleri (değiştirilmez) | Girdi |
| `02_Test_Planning/source/Software_Test_Plan.md` | Bu belge | Test planlama |
| `02_Test_Planning/source/Test_Design.md` | Test tasarım tabloları | Test planlama |
| `02_Test_Planning/source/test_id_listesi.md` | Test ID listesi (üretilir) | Test planlama |
| `02_Test_Planning/source/build_*.py`, `tc_source.py` | Belge üreten script'ler (risk, test ID listesi, test case, RTM, PDF) | Test planlama |
| `02_Test_Planning/source/requirements-docs.txt` | Belge araçları ve sürümleri | Test planlama |
| `02_Test_Planning/Risk_Analysis.xlsx` | Risk analizi (üretilir) | Test planlama |
| `02_Test_Planning/Test_Cases.xlsx` | Test tanımları, yürütme kaydı, regresyon seti, özet (üretilir) | Test planlama; yürütmede güncellenir |
| `02_Test_Planning/Traceability_Matrix.xlsx` | RTM: ileri/geri izlenebilirlik, BR izlenebilirliği, kapsam özeti (üretilir) | Test planlama; yürütmede güncellenir |
| `02_Test_Planning/Software_Test_Plan.pdf`, `Test_Design.pdf` | Markdown kaynaklardan üretilen PDF'ler | Test planlama |
| `02_Test_Planning/Test_Data/` | Test verileri, etiketli fotoğraf seti | Geliştirme |
| `03_Application/src/`, `03_Application/tests/` | Uygulama ve otomatik testler | Geliştirme |
| `.github/workflows/` | CI (pytest, kapsam, Ruff, Radon) | Altyapı |
| `04_Static_Verification/` | Kod inceleme kayıtları, Ruff ve Radon raporları | v1.0 |
| `05_Dynamic_Testing/` | Test yürütme sonuçları, NFR ölçümleri, regresyon tablosu | v1.0 / v1.1 |
| `05_Dynamic_Testing/Coverage_Report/` | Kapsam raporu (kök: v1.0-aday anlık görüntüsü; `v1.1/`, `v1.2/` sürüm koşuları; pytest, Ruff, Radon çıktıları) | v1.0 / v1.1 / v1.2-aday |
| `06_Validation/` | `UAT_Report_FitDenge.pdf`: işveren ekibin kabul testi raporu (41 AC sonucu, gözlemler, kabul kararı; işveren belgesi, ekip değiştirmez); NFR-07 görev testi planı (`NFR-07_Gorev_Testi.md` + PDF) ve sonucu (`NFR-07_Sonuc_Raporu.md` + PDF, TC-N-19); ekibin UAT eki `UAT_Report_Ek.md` + PDF (test edilen sürüm, elle denenen kriterlerin kayıt karşılaştırması, gözlem kararları). UAT senaryoları (TC-A) `Test_Design.md` §10'da; UAT özeti `08_Final_Assessment/VV_Summary_Report` | UAT |
| `07_Defect_Management/` | Hata kayıtları özeti (`Bug_Report.xlsx`), Change Request (`Change_Request.pdf`), v1.1 regresyon raporu (`Regression_Test_Report.pdf`) | v1.0–v1.1 |
| `01_Requirements/SRS_Ek_FR-20.md`, `SRS_Ek_FR-21.md` (+ PDF) | SRS v1.0 ekleri (FR-20; FR-21 CR-01) | v1.0 / v1.1 |
| `08_Final_Assessment/` | Final değerlendirme: Quality_Metrics_Report, VV_Summary_Report, Individual_Contributions, AI_Usage_Declaration (md + pdf) | Teslim |
| Git etiketleri `v1.0`, `v1.1` | Sürümler (CO-01) | v1.0 / v1.1 |

## 15. Varsayımlar

SRS'in tek anlamlı olmadığı noktalarda aşağıdaki varsayımlar geçerlidir; ilgili testlerde
V-xx olarak belirtilir.

| ID | İlgili gereksinim | Varsayım | Dayanak |
|---|---|---|---|
| V-01 | BR-06 | Başlangıçtan itibaren geçen süre 72:00 dahil olmak üzere 72 saate kadar ise %100 iade; 72:01 ve sonrası %0. | "ilk 72 saat içinde" ifadesi 72. saati kapsar. |
| V-02 | BR-05 | Bitiş = başlangıç + 30 gün (aynı saat); abonelik [başlangıç, bitiş) aralığında ACTIVE'dir; zamanlayıcı bitiş anına ulaşmış (now ≥ bitiş) ACTIVE abonelikleri EXPIRED yapar. Sınır: now = bitiş − 1 sn ACTIVE, now = bitiş EXPIRED. | UC-04 adım 6, AC-08.1; BR-05 "30 gün ACTIVE kalır, sonra EXPIRED olur"; SRS 6.3 "30. günün sonu". |
| V-03 | AS-03, BR-11 | Besin veritabanındaki bir kayda eşlenemeyen aday elenir; eşik ve eşleme sonrası aday kalmazsa "Besin tanınamadı". | Kayıt FR-03 hesabıyla oluşur, veritabanı değeri gerekir. |
| V-04 | UI-02, FR-09 | PENDING veya REJECTED uzman girişte "Başvuru durumu" ekranına yönlenir; REJECTED ise gerekçe ve yeniden başvuru tarihi (ret+7 gün) görünür; uzman sayfaları 403 döner. | UC-03 alternatif akış 4a. |
| V-05 | SRS 5.3 | AI zaman aşımı 504, servis hatası veya erişilemezlik 503. | SRS 5.3 "504/503". |
| V-06 | FR-01, FR-09, BR-01 | Uzmanlar da FR-01 kayıt formunu kullanır; 18 yaş sınırı ve KVKK açık rıza onayı onlar için de geçerlidir. | FR-09 uzman kaydını FR-01'in uzantısı olarak tanımlar. |
| V-07 | UI-04, SRS 5.2 | AC'de metni verilmeyen hata mesajları AC'deki üslupla Türkçe yazılır; testler AC'de metin varsa birebir mesajı, yoksa HTTP kodunu ve `fieldErrors` içindeki alan adını doğrular. | UI-04 hata mesajlarının alanın yanında ve Türkçe gösterilmesini ister ama metin vermez; SRS 5.2 hata gövdesini `{code, message, fieldErrors}` olarak tanımlar; AC'ler (ör. AC-02.3, AC-04.3, AC-05.3) üslubu örnekler. |
| V-08 | BR-07, BR-08, BR-13 | "Gün" Europe/Istanbul takvim günüdür. BR-07: yeniden başvuru, ret tarihinden en az 7 takvim günü sonra. BR-08: bugün ile bugün−7 arası geçerli. BR-13: abonelik başlangıç tarihinden 7 takvim günü öncesinden itibaren. Abonelik süresi V-02'ye tabidir. | AS-05 tüm zamanları Europe/Istanbul tanımlar; SRS 6 BR-08 için "bugün+1, bugün, bugün−7, bugün−8" tarih sınırlarını önerir; UC-03 4a yeniden başvuruyu tarih olarak (ret + 7 gün) gösterir; takip kayıtları (öğün, su, egzersiz) güne bağlıdır. |
| V-09 | FR-04, FR-17, BR-09 | 1 MB = 1.048.576 bayt (5 MB = 5.242.880, 10 MB = 10.485.760 bayt). | SRS ve AC'ler "MB" birimini tanımlamaz; kullanıcının telefon ve bilgisayarda gördüğü dosya boyutu ikili tabanlıdır; AC-06.2'deki 6 MB ret örneği her iki tanımla tutarlıdır ve ikili tanım kullanıcı aleyhine erken ret üretmez. |
| V-10 | SRS 5.2, SRS 6.2 K1 | Boyut aşımı 413; tür, içerik ve diğer geçersiz girdiler 400. | SRS 6.2 K1 "Ret (400/413)" iki kodu birlikte verir; SRS 5.2 hata kodu listesinde 413 yer alır ve HTTP'de "içerik çok büyük" anlamındadır; NFR-06 geçersiz girdi için 400 ister. |
| V-11 | AC-10.3, BR-04, SRS 6.1 | Durum ve kural çakışmaları 409 (ör. iptal edilmiş aboneliğe iptal, salt okunur odaya yazma, BR-07 reddi, son durumdaki başvuruya işlem, program maddesini BEKLİYOR'a geri alma, kendini takip). | AC-10.3 iptal edilmiş aboneliğin tekrar iptalini 409 ile reddeder; BR-04 kontenjan dolu durumunu, SRS 6.1 K2–K4 kural çakışmalarını 409 ile reddeder. |
| V-12 | FR-06, FR-16 | Yüzdeler tam sayıya ROUND_HALF_UP ile yuvarlanır; FR-06'da gösterim en fazla %100'dür. | FR-06 "en fazla %100 gösterilir" der; AC-04.1 yüzdeyi tam sayı (%75) gösterir; BR-12 sayısal yuvarlamada half-up yöntemini belirler. |
| V-13 | FR-01 | Boy tam sayıdır (cm); kilo en fazla bir ondalık basamak alır. | FR-01 boyu cm, kiloyu kg aralığıyla verir; AC-01.1 tam değerler (175 cm, 70 kg) kullanır; kilo BR-12 egzersiz hesabına girer ve bir ondalık hassasiyet yeterlidir, boyu kullanan bir hesap yoktur. |
| V-14 | FR-03, FR-07 | Öğün miktarı tam sayı gram (1–2000), yakılan kalori tam sayı kcal (0–3000). | FR-03, FR-07, BR-12 (yakılan kalori tam sayıya yuvarlanır), AC-02.1, AC-05.1. |
| V-15 | FR-09, FR-11, BR-03 | FR-11'deki 'uzmanlık alanı' filtresi ve BR-03 / SRS 6.1'deki 'aynı uzmanlık alanı' uzman türünü (Diyetisyen / Spor Koçu) ifade eder; FR-09'daki serbest metin uzmanlık açıklamasıdır. | BR-03, SRS 6.1 K4, AC-08.3, AC-08.4. |
| V-16 | FR-01 | E-posta adresleri büyük/küçük harfe duyarsız karşılaştırılır: "Ali@ornek.com" ile "ali@ornek.com" aynı e-postadır. Benzersizlik veritabanında sağlanır (`users.email` COLLATE NOCASE, ASCII harfler; migration 0003); kayıt ve girişte e-posta ayrıca küçük harfe çevrilerek işlenir. | FR-01 "benzersiz e-posta" ve "Kayıtlı e-postayla ikinci kayıt reddedilmelidir"; AC-01.2 "Bu e-posta zaten kayıtlı". SRS harf duyarlılığını tanımlamaz; e-posta alan adı kısmı harfe duyarsızdır ve kullanıcılar adreslerini farklı harf büyüklüğüyle yazabilir. |
| V-17 | FR-01 | Ad soyad baştaki ve sondaki boşluklar kırpıldıktan sonra 1–100 karakterdir; kırpılmış değer saklanır. Boş (veya yalnızca boşluk) "Ad soyad zorunludur", 101+ karakter "Ad soyad en fazla 100 karakter olabilir" ile reddedilir (V-07). | SRS ad soyad için sınır vermez; veritabanı sütunu `users.full_name` 100 karakterdir (migration 0001). |
| V-18 | FR-01 | KVKK aydınlatma metni SRS'te verilmemiştir. Kayıt formundaki onay kutusunun yanında "Aydınlatma metni" bağlantısı bulunur; açılan kısa sayfada (`/kvkk-aydinlatma`) genel bir örnek metin yer alır ve en üstte "Bu metin ders projesi için örnektir; gerçek metin veri sorumlusu tarafından sağlanır." yazar. | FR-01 KVKK açık rıza onayını zorunlu tutar ama metni vermez; gerçek metin veri sorumlusunun sorumluluğundadır. |
| V-19 | FR-01, FR-02, UI-02 | Başarılı kayıttan sonra oturum otomatik açılır ve kullanıcı rolüne göre yönlendirilir (UI-02; Kullanıcı → Bugün). | AC-01.1 "Bugün paneline yönlendirilirim". |
| V-20 | BR-01, FR-01 | 29 Şubat doğumlu kişi, artık yıl olmayan yıllarda 18 yaşını 1 Mart'ta doldurmuş sayılır (BR-01 temkinli yorum). Örnek: 29.02.2008 doğumlu kişi 28.02.2026'da kayıt olamaz, 01.03.2026'da olabilir. | BR-01 "kayıt tarihinde 18 yaşını doldurmamış kişi kayıt olamaz" der; artık yıl olmayan yılda 29 Şubat yoktur. Yaşın doldurulduğu günü kesin olarak geçmiş sayan temkinli yorum seçildi (PR #3 onay notu 1, 05.12.2026 kullanıcı kararı). |
| V-21 | FR-02, NFR-05 | Yerel test ortamı HTTP üzerinden çalışır; HTTPS ile yayınlanan ortamda `SESSION_COOKIE_SECURE=true` olmalıdır. Oturum çerezinin Secure bayrağı bu ayara bağlıdır (varsayılan `false`, `.env.example`). | SRS 2.1 sistemin HTTPS üzerinden sunulmasını öngörür; ders kapsamındaki yerel ve CI test ortamı HTTP'dir ve Secure çerez HTTP'de tarayıcıya geri gönderilmez (PR #3 onay notu 2, 05.12.2026 kullanıcı kararı). |
| V-22 | FR-06 | Su hedefi henüz belirlenmemişken tek dokunuşla su kaydı yapılır; ilerleme yüzdesi hesaplanmaz ve gösterilmez, yerine "Su hedefinizi belirleyin" ipucu gösterilir. | FR-06 ilerleme yüzdesini günlük hedefe göre tanımlar; hedef yokken yüzde tanımsızdır. Tek dokunuşla kayıt hedefe bağlanmamıştır (05.12.2026 kullanıcı kararı, M3). |
| V-23 | FR-08 | "Son 7 gün" listesi, tarih seçicide seçilen günden bağımsız olarak her zaman bugün−6 … bugün aralığını kapsar. | FR-08 seçilen günü yalnızca o günün alınan/yakılan/net değerleri için kullanır; listeyi ayrıca "son 7 gün" olarak tanımlar; UC-02 6a listeyi seçilen tarihe bağlamaz (05.12.2026 kullanıcı kararı, M3). |
| V-24 | FR-07 | Mevcut bir egzersiz kaydı düzenlenirken önerilen kalori kaydın saklanan (kayıt anındaki) kilosuyla hesaplanır; tür değişirse MET yeni türün Ek A değeri olur ve saklanır; profil kilosu geçmiş kaydı etkilemez. | FR-07, Requirements Review RR-07 (05.12.2026 kullanıcı kararı, M3). |
| V-25 | BR-07, BR-09, FR-09, UC-03 | Reddedilen uzman, BR-07 koşulları sağlandığında (ret + 7 gün dolmuş, toplam başvuru < 3, PENDING başvuru yok) Başvuru durumu sayfasındaki "Yeniden başvur" bağlantısıyla tam bir başvuru gönderir: uzmanlık alanı, özgeçmiş (50-1000), aylık ücret (100-10000) ve 1-3 yeni belge (BR-09). Form önceki değerlerle doldurulur; belgeler yeniden yüklenir. Hesap bilgileri tekrar istenmez. Her başvuru ayrı kayıt olarak kendi 1-3 belgesiyle saklanır; uzmanlık, özgeçmiş ve ücret profilde tutulur ve yeniden başvuruda güncellenir; eski başvurunun bu alanlardaki değerleri saklanmaz. 3 hakka sayılır (ilk başvuru dahil). Koşul sağlanmıyorsa başvuru oluşmaz ve nedeni (yeniden başvurulabilecek tarih veya hakkın bittiği) gösterilir. Profil güncellemesi ve yeni başvuru tek transaction'dadır; ret olursa profil değişmez. | UC-03 ön koşul, normal akış 1, istisnai 2b, alternatif 4a; BR-07; BR-09; AC-06.3; SRS 6.3 (06.12.2026 kullanıcı kararı, M4). SRS 6.3'teki "REJECTED → PENDING" geçişi hesap düzeyinde karşılanır: yeniden başvuru yeni bir PENDING kaydı açar ve hesabın güncel başvuru durumu PENDING olur; reddedilen kayıt REJECTED son durumunda kalır, ona yapılan işlem 409 alır (TC-U-97) ve BR-07'nin 3 hakkında sayılır (PR #9 onay notu 2). |
| V-26 | FR-09, BR-02, FR-12 | Uzman, başvuru durumundan bağımsız olarak (PENDING, REJECTED, APPROVED) aylık ücretini profilinden 100-10000 TL aralığında değiştirebilir. Aktif aboneliklere etkisi M5'te FR-12'ye göre (başlangıç ücreti saklanır). | FR-09 bu hakkı durum kısıtı olmadan tanır; BR-02 APPROVED şartını yalnızca listelenme, abone kabul ve program atama için koyar (06.12.2026 kullanıcı kararı, M4). |
| V-27 | FR-09 | Uzmanlık alanı açıklaması zorunludur ve baştaki/sondaki boşluklar kırpıldıktan sonra 1-100 karakter olmalıdır; yalnızca boşluktan oluşan metin boş sayılır. Özgeçmiş de aynı şekilde kırpılarak sayılır (50-1000 karakter); kırpılmış değerler saklanır. Hata mesajı alanın yanında, Türkçe (UI-04, V-07). | FR-09 alanı kayıtta zorunlu sayar ama uzunluk vermez; 100 sınırı mevcut veritabanı sütunuyla ve V-17 ile tutarlı; boşluk kuralı BR-10 ile aynı mantıkta (06.12.2026 kullanıcı kararı, M4). |
| V-28 | FR-09, FR-12 | Aylık ücret en fazla 2 ondalık basamak (kuruş) kabul eder; 3 veya daha fazla ondalıklı değer yuvarlanmaz, alan hatasıyla reddedilir. Değer Decimal olarak işlenir ve saklanır. Ondalık ayırıcı yalnızca noktadır; virgüllü değer sayı sayılmaz ve reddedilir. Örnekler (API ve form girdisi, noktalı): 99.99 ret, 100 ve 100.00 kabul, 10000.00 kabul, 10000.01 ret, 750.555 ret, sayı olmayan ret. Kayıtta ve profil ücret değişikliğinde (V-26) aynı doğrulama kullanılır. Not: aynı örnekler Türkçe gösterimle 99,99 TL, 100,00 TL, 10.000,00 TL, 10.000,01 TL ve 750,555 TL olarak da yazılabilir; girdi biçimi noktalıdır. | FR-09 aralık verir, hassasiyet vermez; TL kuruşlu, sütun 2 ondalıklı; sessiz yuvarlama girdiyi değiştirir ve FR-12 başlangıç ücretini etkiler (06.12.2026 kullanıcı kararı, M4). |
| V-29 | FR-10 | Ret gerekçesi baştaki/sondaki boşluklar kırpıldıktan sonra en az 10 karakter olmalıdır; yalnızca boşluktan oluşan gerekçe boş sayılır. Kırpılmış değer saklanır ve uzmana gösterilir. Kısa veya boş gerekçe "Gerekçe en az 10 karakter olmalı" ile reddedilir; başvuru PENDING kalır. | FR-10 "en az 10 karakter" der, boşluk kuralını vermez; BR-10 ve V-17, V-27 ile aynı mantık; AC-07.2 (06.12.2026 kullanıcı kararı, M4). |
| V-30 | BR-05, FR-12, SRS 6.3 | Süresi dolan abonelik (bitiş anı = başlangıç + 30 gün, V-02) iki yolla EXPIRED yapılır: (1) uygulama içinde arka planda çalışan zamanlayıcı her `EXPIRY_INTERVAL_SECONDS` saniyede (varsayılan 60) bir çalışır; (2) abonelik verisini okuyan veya değiştiren her istek (uzman listesi/profil, abone olma, Aboneliklerim, iptal, oda, Danışanlarım) önce süresi dolanları EXPIRED yapar; böylece zamanlayıcının aralığı sonucu değiştirmez. İşlem idempotenttir (ikinci çalışma 0 kayıt değiştirir). Aralık 0 zamanlayıcıyı kapatır (testlerde 0); bir çalışmanın hatası log'a yazılır, zamanlayıcı durmaz; uygulama kapanırken görev iptal edilip beklenir. | SRS 6.3 ACTIVE → EXPIRED geçişini "zamanlayıcı" ile tanımlar; BR-05, V-02 (06.12.2026 kullanıcı kararı, M5). |
| V-31 | FR-12, FR-13, UC-04, NFR-05 | Abone olunca kullanıcı özel odaya yönlenir (UC-04 adım 7). M6'ya kadar oda sayfası (`/oda/{id}`, `GET /rooms/{id}`) bir özettir: uzman, danışan, durum, başlangıç/bitiş, ücret, iade ve "Mesajlaşma ve program bir sonraki sürümde eklenecek." notu; M6'da not kalkar, sayfa mesaj, program ve günlük özeti içerir (V-35..V-41). Abonelik ACTIVE değilse durum açıkça gösterilir ("Abonelik iptal edildi; oda salt okunur." / "Abonelik sona erdi; oda salt okunur."). Odayı yalnızca aboneliğin danışanı ve uzmanı görür; diğer kullanıcılar, uzmanlar ve admin 403, olmayan oda 404, oturumsuz 401. | UC-04 adım 7; içerik FR-13..FR-16 ile M6'da; 403 kuralı AC-09.5 ile tutarlı (06.12.2026 kullanıcı kararı, M5). |
| V-32 | FR-11, FR-12, NFR-05 | Uzman listesi, uzman profili, abone olma, Aboneliklerim ve iptal yalnızca Kullanıcı (danışan) rolüne açıktır; uzman ve admin 403, oturumsuz 401 alır ve abonelik oluşmaz. Arayüzde bu sayfalar yalnızca Kullanıcı menüsünde görünür; başka rol açarsa kendi hedef sayfasına yönlenir (UI-02). | SRS 2.2 kullanıcı sınıfları ve UC-04 aktörü Kullanıcı'dır (06.12.2026 kullanıcı kararı, M5). |
| V-33 | FR-11, BR-04, AC-08.2 | Uzman listesinde ve profilinde kontenjan, aktif danışan sayısı ve durumla gösterilir: "12/20 aktif danışan"; 20'de "Kontenjan dolu" ve profilde "Abone Ol" pasif. API alanları `activeClients`, `capacity` (= 20) ve `isFull`; yalnızca ACTIVE abonelikler sayılır. | FR-11 "kontenjan" bilgisinin biçimini vermez; BR-04, AC-08.2 (06.12.2026 kullanıcı kararı, M5). |
| V-34 | NFR-07, BG-01 | NFR-07 karar kuralı (katı): Bir katılımcı, üç görevin her birini yardımsız ve her biri ≤ 3:00'te tamamlarsa başarılı sayılır; NFR-07, başarılı katılımcı ≥ 4/5 ise geçer. Görev başına medyan ve en uzun süre ek bilgi olarak raporlanır. | SRS NFR-07 ('her görev en fazla 3 dakika'; ortalama/medyan geçmez), RR-04 (06.12.2026 ekip kararı, PR #11 inceleme notu 6; 06_Validation/NFR-07_Gorev_Testi.md). |
| V-35 | FR-13, NFR-02 | Oda açıkken yeni mesajlar 10 saniyede bir `GET /rooms/{id}/messages?after=<son mesaj id>` ile alınır (yalnızca daha yeni mesajlar döner); gönderilen mesaj yanıt gelir gelmez listeye eklenir; tarayıcı sekmesi gizliyken yoklama durur, görünür olunca hemen alınıp yeniden başlar; salt okunur odada yoklama yapılmaz. WebSocket kullanılmaz. **Ek açıklama (BUG-006, Issue #16, 07.12.2026):** gönderimden (mesaj veya karta yanıt) sonra hemen `after=<son görülen id>` ile alınır; son görülen kimlik yalnızca sunucudan alınan mesajlarla ilerler, gönderilen mesaj onu atlatmaz; mesajlar kimliğe göre tekrarsız eklenir. Böylece gönderimden önce yazılmış ama henüz yoklanmamış karşı taraf mesajı kaybolmaz. Bu yoklama isteği sistem testindeki Locust yük profiline eklenecektir. | FR-13 mesajların nasıl güncelleneceğini belirtmez; CO-01 teknoloji yığını (07.12.2026 kullanıcı kararı, M6). |
| V-36 | FR-14, UC-05 | Program başlangıcı atama gününden (bugün) önce olamaz; bitiş abonelik bitiş gününü (Europe/Istanbul takvim günü) aşamaz; başlangıç ≤ bitiş; aksi 400 ve alan hatası (`startDate` / `endDate`). Geçmiş günü olan mevcut programın başlangıcı korunarak güncellenebilir (V-38). | FR-14 program tarih aralığını sınırlamaz; abonelik dışında program anlamsızdır (07.12.2026 kullanıcı kararı, M6). |
| V-37 | FR-14 | Aralıktaki her gün tam bir kez, sırayla girilir (aksi 400 "Aralıktaki her gün için bir kez madde girilmelidir"); her günde 1-10 madde ("Her günde 1-10 madde olmalı"); madde kenar boşlukları kırpılarak 1-200 karakter ("Madde 1-200 karakter olmalı"); alan hatası `days.N.items` / `days.N.items.M`. | FR-14 madde sayısı ve uzunluğu vermez (07.12.2026 kullanıcı kararı, M6). |
| V-38 | FR-14, FR-16, UC-05 1a, BR-08 | Program güncellemesinde bugünden önceki günler değiştirilemez (400 "Bugünden önceki günler değiştirilemez") ve işaretleri korunur; bugün ve sonrasında aynı gün + aynı metinli madde işaretini korur, yeni veya değişen madde BEKLİYOR başlar, kaldırılan madde silinir. Geçmiş günlerin uyum yüzdesi güncellemeyle değişmez. **Ek açıklama (BUG-004, Issue #14, 07.12.2026):** bugünden önceki günler (eski programın geçmiş günleri ve program bittikten sonraki boş günler) olduğu gibi korunur ve kilitlidir; istek yalnızca bugün ve sonrasını tanımlar ve V-37'deki "her gün 1-10 madde" kuralı yalnızca istekteki günlere uygulanır. İstekte gelen bir geçmiş gün kayıtlı haliyle aynıysa kabul edilir; 400 yalnızca istek bir geçmiş günü değiştirirse (boş geçmiş güne madde eklemek dahil) döner. Geçmiş günü olan programın başlangıç tarihi korunur. Dayanak: UC-05 1a, V-36, V-38. **Ek açıklama (BUG-005, Issue #15, 07.12.2026):** güncellemede eşleşen madde (aynı gün + aynı metin) yerinde kalır, kimliği ve işareti değişmez; yeni madde yeni kimlik alır; kaldırılan maddenin kimliği hiçbir zaman başka bir maddeye verilmez (`program_items` AUTOINCREMENT, migration 0005); gün içi sıra istekteki sıradır (`position`). Silinmiş maddeyi işaretleme isteği 404 "Program maddesi bulunamadı" alır, hiçbir madde değişmez; arayüz "Program güncellendi, sayfayı yenileyin" gösterir. | UC-05 1a güncellemeye izin verir, işaretlerin akıbetini vermez; RR-07 ilkesi, BR-08 (07.12.2026 kullanıcı kararı, M6). |
| V-39 | FR-14, BR-02 | Program türü uzman türünden gelir: Diyetisyen → diyet (DIET), Spor koçu → egzersiz (EXERCISE). İstekte tür alanı gönderilirse alan hatasıyla 400. | FR-14 diyetisyenin diyet, koçun egzersiz programı atadığını söyler (07.12.2026 kullanıcı kararı, M6). |
| V-40 | FR-15, AC-09.3, UC-05 5a, BR-10 | "Bugünü uzmanıma gönder" notu isteğe bağlıdır, kenar boşlukları kırpılarak 0-500 karakter ("Not en fazla 500 karakter olabilir"); aynı Europe/Istanbul gününde odaya tek kart gönderilir, ikincisi 409 "Bugünün özeti zaten gönderildi" (veritabanında da tekil indeks, migration 0004). Kart gönderim anındaki alınan / yakılan kalori ve su değerlerini saklar, sonradan değişmez; ek bilgi mesajla verilir. | AC-09.3 kart içeriğini verir, sayısını ve not sınırını vermez; BR-10 ile tutarlı (07.12.2026 kullanıcı kararı, M6). |
| V-41 | BR-05, AC-09.4, BR-13, V-11 | ACTIVE olmayan odada mesaj, program, günlük özet ve madde işareti 409 `ROOM_READ_ONLY` ("Abonelik sona erdi; oda salt okunur." / iptalde "Abonelik iptal edildi; oda salt okunur."), kayıt oluşmaz; mesaj ve program okuma açıktır; uzmanın danışan kayıtları 403 (BR-13, RR-06, TC-I-38/39). ACTIVE odada uyarı yoktur (M5'teki V-31 notu kalkar). V-11 ile tutarlıdır (salt okunur odaya yazma 409). | BR-05, AC-09.4 (07.12.2026 kullanıcı kararı, M6). |
| V-42 | FR-15, AC-09.3, UC-05 5a / 7, NFR-05 | Günlük özet kartına yanıtı (`replyToCardId`) yalnızca odanın uzmanı yazar; danışan API ile denerse 403 `FORBIDDEN` ("Bu işlem için yetkiniz yok."), mesaj oluşmaz. Danışan odaya normal mesaj yazabilir (UC-05 5a). Arayüz yanıt formunu yalnızca uzmana gösterir. | AC-09.3 "uzman karta yanıt yazabilir"; arayüz zaten böyle; API ile arayüz tutarlı olsun (PR #13 notu 5, 07.12.2026 kullanıcı kararı, M6). |
| V-43 | FR-17, FR-18, UC-06 adım 1 | Akış imleçle sayfalanır: `GET /posts?before=<son gönderi id>`, sayfa başına 20, en yeni üstte; arayüzde "Daha fazla göster"; arada yeni gönderi eklense de tekrar/atlama olmaz; "Takip Ettiklerim" aynı imleçle. | FR-17 sayfalama yöntemini vermez (08.12.2026 kullanıcı kararı, M7). |
| V-44 | FR-18, UC-06 5a, V-11, V-46 | Kendini takip 409 `SELF_FOLLOW` ("Kendinizi takip edemezsiniz"), kayıt oluşmaz; tekrar takip ve takip edilmeyeni bırakma 200, durum değişmez (idempotent). Topluluk üyesi olmayan (V-46) veya olmayan kullanıcı takip hedefi olarak 404 `NOT_FOUND` ("Kullanıcı bulunamadı"). | UC-06 5a kod vermez; V-11; 404 kuralı V-46'dan türetildi (08.12.2026 kullanıcı kararı, M7; STP'ye PR #18 notu 1 ile eklendi, Test_Design §8 ile aynı). |
| V-45 | FR-19, AC-11.3 | Beğeni idempotent: tekrar `POST /like` ve beğenilmemişte `DELETE /like` 200 `{liked, likeCount}`, sayı değişmez; eşzamanlı çift beğenide iki istek 200, sayı 1 (birleşik birincil anahtar + `begin_write`). | FR-19 "en fazla 1 beğeni" (08.12.2026 kullanıcı kararı, M7). |
| V-46 | UC-06, BR-02, V-04 | Topluluğu danışanlar ve APPROVED uzmanlar kullanır; admin ve PENDING/REJECTED uzman tüm topluluk uç noktalarında 403, menüde Topluluk sekmesi yok. | UC-06 aktörü "danışanlar ve uzmanlar dahil"; admin yetkisi yalnızca başvurular (08.12.2026 kullanıcı kararı, M7). |
| V-47 | FR-17, AC-11.1 | Günlük ilerleme kartı paylaşım anındaki bugünün (İstanbul) alınan kalori, yakılan kalori ve su değerlerini saklar, sonradan değişmez; kayıt yoksa 0 değerli kart paylaşılabilir. | FR-17 "o günün özeti"; V-40 ile aynı mantık (08.12.2026 kullanıcı kararı, M7). |
| V-48 | FR-17, UC-06 3a | Gönderi silinince gönderi, beğeniler ve yorumlar tek transaction'da kalıcı silinir (CASCADE, `begin_write`); görsel dosyası commit'ten sonra diskten silinir, silinemezse log + yine 204; silinen gönderinin görsel adresi 404. | UC-06 3a; KVKK – silinen kişisel veri saklanmaz (08.12.2026 kullanıcı kararı, M7). |
| V-49 | FR-20, FR-01, FR-09, BR-01 | Admin hesap eklerken kayıtla aynı alanlar ve kurallar: ad, e-posta, rol, başlangıç şifresi, doğum tarihi (18+), boy, kilo ve zorunlu "Kişinin KVKK açık rızası alındı" beyanı (kvkkConsent ile aynı kural ve mesaj). Admin, KVKK açık rızasının kişiden alındığını beyan eder; rıza zamanı admin'in beyan anı olarak Clock ile kaydedilir. Uzman için uzmanlık açıklaması, özgeçmiş (50-1000) ve aylık ücret (100-10000) zorunlu, belge istenmez; başvuru kaydı belgesiz APPROVED olur, karar veren = admin. Rol düzenlenemez; admin hesapları bu ekrandan yönetilmez. | FR-20 (SRS eki); 12.12.2026 kullanıcı kararı. |
| V-50 | FR-20, NFR-04, NFR-05 | Şifreler güvenlik nedeniyle görüntülenemez, yalnızca yenisi atanabilir; şifre yanıtta, ekranda ve log'da yer almaz, yeni şifrede hedefin oturumları kapanır. Silme = pasife alma (`users.is_active`, migration 0006): oturumlar silinir, uzman listeden çıkar, geçmiş kayıtlar korunur; aktif aboneliği olan hesap ve admin'in kendisi silinemez (409). Pasif hesabın girişi AC-01.4 ile aynı 401 "E-posta veya şifre hatalı" (aynı bcrypt doğrulama yolu; hesabın varlığı ele verilmez). | FR-20 (SRS eki); veri bütünlüğü (abonelik, mesaj, gönderi kayıtları); 12.12.2026 kullanıcı kararı. |
| V-51 | NFR-01 | NFR-01 yük testinde her sanal kullanıcı istekler arasında 1–3 sn rastgele bekler (Locust `between(1, 3)`); gerçekçi kullanıcı temposu. | SRS NFR-01 bekleme süresini belirtmez (12.12.2026 kullanıcı kararı, Adım 8-A). |
| V-52 | NFR-01, FR-13 | V-35 oda yoklaması ayrı bir koşuda ölçülür ve ayrı raporlanır: 20 kullanıcı kendi ACTIVE odasında 10 sn'de bir `GET /rooms/{id}/messages?after=<son id>` yapar, 5 dk. | V-35 yoklamanın Locust profiline eklenmesini öngörür; tempo V-35'teki 10 sn (12.12.2026 kullanıcı kararı, Adım 8-A). |
| V-53 | NFR-01, FR-17, FR-11, FR-03 | Yük isteklerinin içeriği karmadır: akış ilk sayfa + imleçle 2. sayfa (Tümü / Takip Ettiklerim), uzman listesi filtresiz veya uzman türü filtreli, besin araması veritabanındaki besin adlarından rastgele birinin ilk 3 harfi. | NFR-01 yalnızca uç noktaları sayar; tipik kullanım V-43 imleci, V-15 filtresi ve FR-03 araması (12.12.2026 kullanıcı kararı, Adım 8-A). |
| V-54 | NFR-01, AS-02 | Yük veritabanında normal seed'in 285 besini kullanılır; "200 besin" yük verisi alt sınır olarak karşılanır, raporda gerçek sayı yazılır. | Seed besin listesi AS-02 kapsamındadır, ölçüm için kırpılmaz (12.12.2026 kullanıcı kararı, Adım 8-A). |
| V-55 | FR-20 | /yonetim araması (ad ve e-posta) Türkçe kurala göre büyük/küçük harf duyarsızdır: arama metni ve sütun aynı anahtara çevrilir – Türkçe küçültme (I → ı, İ → i), ardından ı ile i aynı sayılır. ÖZGE/Özge/özge eşleşir; İREM/irem/ırem/IREM "İrem"i bulur; DENIZ v1.0'daki gibi "Deniz"i bulur. Diğer Türkçe harfler (ç, ğ, ö, ş, ü) ASCII karşılığına katlanmaz ("ozge" Özge'yi bulmaz). Anahtar her SQLite bağlantısına `tr_search_key` fonksiyonu olarak kaydedilir. | Issue #22 (bulgu 20.1, BUG-010): SQLite lower() yalnızca ASCII küçültür; FR-20 eki "büyük/küçük harf duyarsız"; 12.12.2026 kullanıcı kararı (seçenek: Türkçe küçültme + i/ı eşit). |
| V-56 | FR-21, BR-08, NFR-05 | Veri indirmede tarih aralığı isteğe bağlıdır (başlangıç ve bitiş dahil; verilmezse tüm kayıtlar). BR-08'in 7 günlük geçmiş sınırı uygulanmaz; gelecek tarih reddedilmez (sonuç boş olur). Başlangıç > bitiş 400 `startDate` "Başlangıç tarihi bitiş tarihinden sonra olamaz". Uç noktada kullanıcı kimliği parametresi yoktur; bilinmeyen sorgu parametreleri (ör. `userId`) yok sayılır, her zaman oturum sahibinin verisi döner. | CR-01: indirme okuma işlemidir, BR-08 kayıt ekleme/düzenleme kuralıdır; KVKK erişim hakkı tüm kayıtları kapsar. Kimlik parametresi yok kuralı CR-01 talebinde açıkça istenmiştir; profil uç noktası `/me` ile aynı yaklaşım (TC-N-17). 12.12.2026 kullanıcı kararı. |
| V-57 | FR-21, BR-12 | CSV biçimi Türkçe Excel ile uyumludur: UTF-8 BOM, ayraç `;`, ondalık ayırıcı virgül, tarih GG.AA.YYYY, kayıt zamanı GG.AA.YYYY SS:DD (Europe/Istanbul), satır sonu CRLF; kalori ve makrolar saklanan Decimal değerle (float yok) yazılır. Dosya adı `fitdenge_verilerim_YYYYAAGG.csv` (bugün, İstanbul). | CR-01 "Excel (Türkçe) ile uyumlu" ister; Türkçe Windows'ta liste ayırıcı `;` ve ondalık `,`; 12.12.2026 kullanıcı kararı (önerilen tek seçenek kabul edildi). |
| V-58 | FR-21, FR-03, FR-05, FR-06, FR-07 | Öğün, su ve egzersiz kayıtları tek CSV'de, "Kayıt türü" sütunuyla verilir. Sütunlar: Kayıt türü; Tarih; Kayıt zamanı; Öğün; Besin / egzersiz; Miktar (g); Su (ml); Süre (dk); Kalori (kcal); Protein (g); Karbonhidrat (g); Yağ (g); türe uymayan hücre boştur. Su kaydında her bardak bir satırdır; egzersizde kalori yakılan (kullanıcının son) değerdir. Sıra: tarih eskiden yeniye, aynı günde öğün → su → egzersiz, tür içinde kayıt zamanı. | CR-01 "öğün, su ve egzersiz kayıtları"; tek dosya Excel'de sıralama/filtreyi kolaylaştırır; 12.12.2026 kullanıcı kararı. |
| V-59 | FR-21, NFR-06 | CSV injection önlemi: metin hücreleri (Kayıt türü, Öğün, Besin / egzersiz) `=`, `+`, `-` veya `@` ile başlıyorsa başına `'` eklenir; sayı ve tarih hücrelerine dokunulmaz. `;` veya `"` içeren hücre CSV kuralıyla tırnaklanır. | CR-01 talebi ("= + - @ olan metinler kaçışlanır"); NFR-06. Sekme ve satır başı (CR) ile başlayan hücreler talepte yoktur, kaçışlanmaz (kalan risk R-24). |
| V-60 | FR-21, UI-04 | Aralıkta kayıt yoksa 404 `NO_RECORDS` "Seçilen aralıkta indirilecek kayıt bulunamadı" döner; arayüz mesajı düğmenin altında gösterir, dosya inmez. Başarılı indirmede düğmenin altında "Verileriniz indirildi." yazar. "Verilerimi indir" bölümü Profil sayfasında yalnızca Kullanıcı rolüne görünür. | AC'de metin yok; mesajlar V-07 üslubunda; CR-01 "veri yoksa anlaşılır boş durum mesajı"; 12.12.2026 kullanıcı kararı. |
| V-61 | FR-21 | CR-01 onayı: talep eden Esra Torun; onay, ders sorumlusu rolünde işveren kararı olarak kayıtlı varsayımdır (gerçek işveren yanıtı alınmamıştır). İşveren farklı karar verirse FR-21 geri alınır veya değiştirilir (yeni CR, retest, regresyon). | CR-01 talebi (12.12.2026 kullanıcı kararı); STP §13.1. |
| V-62 | FR-04, NFR-02, NFR-03, V-05 | Gemini'ye gönderilen görselin uzun kenarı 1600 px'e küçültülür: uzun kenarı 1600 px'ten büyük JPG/PNG fotoğraf, EXIF yönü piksellere uygulanarak en-boy oranı korunup 1600 px'e indirilir ve JPEG (kalite 85) olarak gönderilir (saydam alan beyaz zemine oturtulur); 1600 px ve altındaki görsel büyütülmez, baytları (EXIF dahil) olduğu gibi gider. Küçültme tanıyıcı katmanındadır (`GeminiFoodRecognizer`), FoodRecognizer arayüzü değişmez. 10 sn sınırı (V-05) toplam süredir: süre dolunca 504 (mesaj aynı) döner, arka plan işi iptal edilir, geç gelen sonucu yok sayılır ve sonraki isteği etkilemez. | BUG-011 (Issue #27): Adım 8-B ölçümünde ai_50 setinin 49/50 fotoğrafı > 1600 px (medyan 5184 px) ve olduğu gibi gönderiliyordu; NFR-03 ön denemesi (TC-N-04) 1600 px / kalite 85 ile yapılmıştı. SRS boyut sınırı yalnızca 10 MB (FR-04); 12.12.2026 kullanıcı kararı. |

İşveren ileride farklı bir yanıt verirse ilgili varsayım **Change Request** ile
güncellenir; etkilenen testler retest edilir ve regresyon yürütülür.

Varsayımların her birinin test tasarımına etkisi `Test_Design.md` §8'de gösterilmiştir.
Açık (yanıt bekleyen) nokta yoktur.

## 16. Esas alınan standartlar

| Standart | Kullanım |
|---|---|
| ISO/IEC/IEEE 29119-2 | Test süreçleri (planlama, izleme, tamamlama) |
| ISO/IEC/IEEE 29119-3 | Test belgeleri (bu STP'nin yapısı, test tasarımı, test durumları, raporlar) |
| ISO/IEC/IEEE 29119-4 | Test teknikleri (EP, BVA, karar tablosu, durum geçişi, error guessing, statement/branch) |
| ISO/IEC/IEEE 29148 | Gereksinim mühendisliği (SRS yapısı, izlenebilirlik) |
| ISO/IEC 25010 | Ürün kalite modeli (NFR karakteristikleri) |
| IEEE 1012 | Doğrulama ve geçerleme (V&V) faaliyetleri ve bağımsızlık |

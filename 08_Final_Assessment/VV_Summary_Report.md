# FitDenge – Doğrulama ve Geçerleme Özet Raporu (V&V Summary Report)

## 1. Belge bilgisi

| Alan | Değer |
|---|---|
| Proje | FitDenge – "Yazılım Doğrulama ve Geçerleme" dersi final projesi |
| Depo | https://github.com/Esratorun/fitdenge |
| Sürüm | v1.2 – 12.12.2026: NFR-07 görev testi sonucu (TC-N-19, v1.1 `1f5abe0`) ve işveren UAT sonuçlarının TC-A eşlemesi yürütme kaydına ve RTM'ye işlendi; UAT eki (`06_Validation/UAT_Report_Ek.md`) ile elle denenen kriterlerin kayıt karşılaştırması, gözlem kararları ve tünel bilgisi eklendi (Bölüm 2, 4.2, 5, 8, 9, 10, 12); v1.1 – 12.12.2026 ([PR #34 incelemesi](https://github.com/Esratorun/fitdenge/pull/34#pullrequestreview-6314791232): UAT bölümleri depodaki işveren raporuna (`06_Validation/UAT_Report_FitDenge.pdf`, PR #32) göre güncellendi; kod incelemesinde 24.1 ve 25.2 için kapanış kanıtı notu); v1.0 – 12.12.2026 ilk sürüm. |
| Kapsanan sürümler | v1.0 (`626ffea`), v1.1 (`1f5abe0`), v1.2-aday (`main` bdd0cbf; uygulama kodu `1a32241`) |
| Hazırlayan | Esra Torun (rapor metni Claude Code ile; sayılar Quality_Metrics_Report ve oradaki araç çıktılarından) |
| Dayanak | SRS v1.0 (+ FR-20, FR-21 ekleri), STP v1.31, Test_Design, Risk_Analysis.xlsx, Test_Cases.xlsx, Traceability_Matrix.xlsx, Bug_Report.xlsx |
| Klasör | `08_Final_Assessment/` |
| Tarih/saat | Europe/Istanbul |

## 2. Yönetici özeti

- **Doğrulama:** Üç sürümün tam otomatik koşularında başarısız test yok (v1.0-aday 1311, v1.1 1389, v1.2-aday 1406 geçti;
  her birinde 1 atlandı). Statement kapsamı her sürümde %100, branch %99,79–%99,80; Ruff temiz; en yüksek CC 9 (hedef ≤ 10).
  12 PR'da 52 kod inceleme bulgusu çıktı; hepsi Kod İnceleme Raporu'nda "Kapandı" (24.1 ve 25.2 için inceleyenin ayrı
  kapanış kanıtı kayıtlı değil); 8'i hataya dönüştü.
- **Hatalar:** 12 kayıt (BUG-001..012). 11'i Closed; tek açık kayıt **BUG-012** (Low/P3, kozmetik, kalan hata). Açık Critical,
  High veya Medium hata yok. Defect Closure Rate: v1.0 %90,00, v1.1 %100,00, v1.2-aday %91,67.
- **NFR:** NFR-02 ve NFR-03 v1.1 ilk resmi ölçümünde **Fail** oldu (BUG-011); düzeltmeden sonra aynı setle yapılan **tek koşuda
  Pass** (NFR-03 %60,00 → %82,00; NFR-02 %43,33 → %93,33). Tek koşu olduğu ve Gemini servis hataları sürdüğü için kalan
  risk R-28 izlenir. **NFR-07** görev testi (TC-N-19, test edilen sürüm **v1.1 `1f5abe0`**, v1.2-aday değil): 5 gönüllünün
  4'ü başarılı, **Pass**; sapmalarla birlikte okunmalıdır (Bölüm 9.2).
- **Geçerleme (UAT):** İşveren UAT raporu (`06_Validation/UAT_Report_FitDenge.pdf`, 12.12.2026, kod `1a32241`): 41 kabul
  kriterinden 39 Pass, 2 Partial (AC-08.3, AC-09.1), 0 Fail; karar **KABUL**. Adımların bir kısmını Claude tarayıcı
  otomasyonuyla yürüttü, kalanını değerlendiriciler elle denedi; elle denenen maddeler geliştirici ekip tarafından izlenmedi
  ve ayrıca teyit edilmedi (raporun notu). Ekip, elle denenen 18 kriteri UAT sunucusunun erişim log'u ve veritabanı
  kopyasıyla karşılaştırdı: 2'si kayıtta var, 1'i kısmen, 15'i yok. Kayıtlar bu maddeleri ne doğruluyor ne çürütüyor;
  işverenin önerdiği geliştirici teyidi **karşılanamadı** (`06_Validation/UAT_Report_FitDenge.pdf` eki
  `06_Validation/UAT_Report_Ek.md`). Yürütme kaydında TC-A-01..04, 06..08 Pass, TC-A-05 Blocked (Partial Pass sayılmadı).

## 3. Sürümler ve test edilen kod

| Sürüm | Etiket / commit | İçerik | Test edilen commit |
|---|---|---|---|
| v1.0 | `626ffea` (PR #24 merge'ü) | FR-01..FR-20; sistem ve NFR testleri (Adım 8-A); BUG-009 düzeltmesi | `aa14c2c` / `eae05ea` (uygulama kodu etiketle aynı) |
| v1.1 | `1f5abe0` (PR #25 merge'ü) | Issue #22 düzeltmesi (BUG-010), CR-01 FR-21 "Verilerimi indir" | `2aa8350` (uygulama kodu etiketle aynı); Adım 8-B AI ölçümü aynı kodla |
| v1.2-aday | `main` bdd0cbf (etiketlenmedi) | BUG-011 düzeltmesi (`5fd15af`, PR #28 merge `1a32241`; V-62) ve sonrası belgeler | `1a32241` (TC-N-02/TC-N-05 yeniden ölçümü), bdd0cbf (tam otomatik koşu; uygulama kodu `1a32241` ile aynı) |

## 4. Doğrulama (verification) sonuçları

### 4.1 Statik doğrulama

| Etkinlik | Sonuç | Kaynak |
|---|---|---|
| Kod incelemesi | 12 PR, 52 bulgu (13'ü birleştirme öncesi düzeltme istendi); kabul 48/52 = %92,3; açık bulgu 0 (24.1 ve 25.2: kapanış kanıtı kayıtlı değil – CRR Bölüm 8); 8 bulgu hataya dönüştü | `04_Static_Verification/Code_Review_Report.md` |
| Ruff lint / biçim | Her üç sürümde `All checks passed!`; v1.2-aday 209 dosya biçimli | Static_Analysis_Report §4–§5, `Coverage_Report/v1.2/ruff_v1.2.txt` |
| Radon karmaşıklık | v1.2-aday 571 blok, ortalama 1.86; fonksiyon/metot ortalaması 2.09, en yüksek 9 (`reapply_block`), CC > 10 yok | `Coverage_Report/v1.2/radon_cc_v1.2.txt`, `scripts/check_complexity.py` |
| NFR-04 şifre saklama kod incelemesi (TC-N-07) | Bulgu yok (bcrypt cost 12, SHA-256 ön özet, log'da şifre/token yok) | `04_Static_Verification/NFR-04_Sifre_Kod_Incelemesi.pdf` |

### 4.2 Dinamik doğrulama

| Sürüm | TC (son yürütme) Pass / Fail / Blocked / Not Run | Otomatik koşu | Statement / Branch |
|---|---|---|---|
| v1.0-aday | 224 / 0 / 0 / 12 (236 TC) | 1311 geçti, 1 atlandı, 0 başarısız | %100,00 / %99,79 |
| v1.1 | 228 / 2 / 0 / 19 (249 TC) | 1389 geçti, 1 atlandı, 0 başarısız | %100,00 / %99,80 |
| v1.1 (NFR-07 görev testi, `1f5abe0`) | Kısmi yürütme: TC-N-19 Pass (1 TC) | – | – |
| v1.2-aday (işveren UAT, `1a32241`) | Kısmi yürütme: TC-A 7 Pass, 1 Blocked (TC-A-05) | – | – |
| v1.2-aday | Kısmi yeniden yürütme: TC-N-02, TC-N-05 Pass (2 TC) | 1406 geçti, 1 atlandı, 0 başarısız (589,3 sn); 227 pytest tabanlı otomatik TC'nin 227'si Pass | %100,00 (3753/3753) / %99,80 (505/506) |

- **İlk koşu Fail → düzeltme sonrası Pass:** TC-S-16 (v1.0-aday, BUG-009: düğme adı); TC-N-02 ve TC-N-05 (v1.1 → v1.2-aday,
  BUG-011). NFR-03 ön denemesinde de (TC-N-04, 05.12.2026) koşu 1'in 10/10 hatası BUG-001 ile düzeltildi, koşu 2 Pass.
  Fail satırları yürütme kaydında korunur (STP §11.2: başarısız sonuçlar gizlenmez).
- v1.2-aday tam otomatik koşusu yürütme kaydına işlenmedi; ayrıntı Quality_Metrics_Report §3.1.

## 5. NFR sonuçları

| NFR | TC | v1.0-aday | v1.1 | v1.2-aday | Değerlendirme |
|---|---|---|---|---|---|
| NFR-01 Performans | TC-N-01 | Pass (Locust 20 kullanıcı, 5 dk; p95 en yüksek 32,7 ms, hata %0) | Not Run | – | v1.0-aday'da karşılandı; v1.1 ve sonrasında yeniden koşulmadı |
| NFR-02 AI yanıt süresi | TC-N-02, TC-N-03 | TC-N-02 Not Run; TC-N-03 Pass (mock) | TC-N-02 **Fail**: ≤ 5 sn 13/30 = %43,33, p90 10,03 sn | TC-N-02 **Pass**: 28/30 = %93,33, p90 4,30 sn, en yüksek 7,44 sn | İlk koşu Fail → düzeltme sonrası Pass (tek koşu) |
| NFR-03 AI doğruluğu | TC-N-04, TC-N-05 | Not Run | TC-N-05 **Fail**: 30/50 = %60,00 (504: 17, 503: 2) | TC-N-05 **Pass**: 41/50 = %82,00 (504: 5, 503: 3) | İlk koşu Fail → düzeltme sonrası Pass (tek koşu); TC-N-04 kayıtta Not Run (ön deneme koşu 2, 05.12.2026, Pass) – RTM "Kısmi" |
| NFR-04 Şifre saklama | TC-N-06, TC-N-07 | Pass, Pass | TC-N-06 Pass; TC-N-07 Not Run (yeniden yapılmadı) | – | Karşılandı |
| NFR-05 Erişim kontrolü | TC-N-08..17, 26..28 | Pass (12/12) | Pass (13/13, TC-N-28 dahil) | – | Karşılandı |
| NFR-06 Girdi doğrulama | TC-N-18, TC-N-29 | Pass | Pass (TC-N-29 dahil) | – | Karşılandı |
| NFR-07 Kullanılabilirlik | TC-N-19 | Not Run | **Pass** (kısmi yürütme, `1f5abe0`): 4/5 katılımcı başarılı (ölçüt ≥ 4/5) | – | Karşılandı, sapmalarla (Bölüm 9.2); test edilen sürüm v1.1 |
| NFR-08 Kalıcılık | TC-N-20, TC-N-21 | Pass (gerçek yeniden başlatma 10/10), Pass | TC-N-20 Not Run; TC-N-21 Pass | – | v1.0-aday'da karşılandı |
| NFR-09 Hata yönetimi | TC-N-22, TC-N-23 | Pass | Pass | – | Karşılandı (gözlem: AI anahtarı yokken 503 log'a yazılmıyor – Bölüm 8) |
| NFR-10 Bakım yapılabilirlik | TC-N-24, TC-N-25 | Pass | Not Run (koşu çıktısında statement %100, branch %99,80, CC ≤ 9) | Ölçüldü: statement %100, branch %99,80, en yüksek CC 9 | Karşılandı |

**Tek koşu uyarısı:** NFR-02 ve NFR-03'ün düzeltme sonrası sonuçları tek bilgisayardan, Gemini ücretsiz katmanında, birer kez
yapılan ölçüme dayanır (Test_Design §7.1: servis hatası isabetsiz sayılır, tekrar denenmez). NFR-03 koşusunda 50 isteğin 8'i
servis hatası aldı; hedef marjı (%82,00'ye karşı %70) bu dalgalanmaya duyarlıdır (R-28). Hülya Cerit sayıları CSV'lerden
yeniden hesapladı (Issue #27 yorumu, 12.12.2026).

## 6. Hata yönetimi özeti

| Bug ID | Issue | Özet | Severity / Priority | Durum | Düzeltilen sürüm |
|---|---|---|---|---|---|
| BUG-001 | #4 | Gemini yanıt şemasını reddediyor (NFR-03 ön deneme) | High / P1 | Closed | `405fba9` (v1.0 öncesi) |
| BUG-002 | #8 | Gecikmeli tahmin isteği gönderim hatalarını siliyor | Medium / P2 | Closed | `e29de97` |
| BUG-003 | #10 | Eşzamanlı yeniden başvuruda 409 yerine 500 | Medium / P2 | Closed | `a9fb661` |
| BUG-004 | #14 | Program bitip boş gün kalınca yeni program atanamıyor | High / P2 | Closed | `e479bef` |
| BUG-005 | #15 | Program güncellenince işaret başka maddeye gidiyor | High / P2 | Closed | `e479bef` |
| BUG-006 | #16 | Kendi mesajından sonra karşı tarafın mesajı görünmüyor | Medium / P2 | Closed | `e479bef` |
| BUG-007 | #19 | "Takip Ettiklerim"de paylaşılan gönderi görünmüyor | Low / P2 | Closed | `ad734e8` |
| BUG-008 | #21 | Oda yoklaması karta yanıt taslağını siliyor | Medium / P2 | Closed | `18dacdd` |
| BUG-009 | #23 | Düğme adı "Fotoğrafı Tara" değil | Low / P2 | Closed | `626ffea` (v1.0) |
| BUG-010 | #22 | /yonetim araması Türkçe büyük harfte bulamıyor | Medium / P2 | Closed | `1f5abe0` (v1.1) |
| BUG-011 | #27 | Görsel küçültülmüyor, zaman aşımı toplam değil; NFR-02/03 tutmuyor | High / P1 | **Closed** (retest Pass – Hülya Cerit, Issue #27 yorumu 12.12.2026 19:37; PR #29 onayı) | `1a32241` (PR #28; kapanış PR #29 merge `018f2c2`) |
| BUG-012 | #33 | Besin Ekle (miktar) ve Egzersiz Ekle (süre) alan hatası iki kez görünüyor | Low / P3 | **New** – açık, kalan hata | – |

- **Defect Closure Rate:** v1.0 9/10 = %90,00; v1.1 10/10 = %100,00; v1.2-aday 11/12 = %91,67 (tanım: Quality_Metrics_Report §7.2).
- **BUG-012 (Issue #33):** işveren UAT'sinde (12.12.2026, kod `1a32241`) AC-02.3 ve AC-05.3'te gözlendi; iki kriter de Pass
  sayıldı. Olası neden (kod incelemesi, yeniden üretim testi yazılmadı): `static/js/kalori.js` önizleme ve `static/js/takip.js`
  tahmin isteği 300 ms gecikmeli çalışır ve hata dönünce alana mesaj ekler; gönderim hatası da aynı alana yazılır;
  `static/js/api.js` `showFieldError` mevcut mesajı kaldırmadan yenisini ekler. Kullanıcı yazıp hemen gönderirse iki mesaj kalır.
- **Gözlem Issue'ları:** UAT'nin diğer üç gözlemi için Issue açılmadı; Bölüm 8'de kalan risk / gözlem olarak yazıldı.
- Akış: STP §12.3 (New → Assigned → In Progress → Resolved → Retest → Closed). Tüm kayıtlar `07_Defect_Management/Bug_Report.xlsx`.

## 7. CI geçmişi

GitHub Actions'ta 114 iş akışı koşusu (Static_Analysis_Report v1.1 §5.3, 12.12.2026): **95 success, 2 failure, 1 startup_failure,
16 cancelled**. Ruff, Ruff format veya Radon adımında başarısız koşu yoktur.

- **Doğal başarısız koşu (yönerge 5.3):** 47400221705 ve 47400207393 – `feat/altyapi` `a09e2a6` (PR #2, 04.12.2026), adım
  "Testler ve kapsam (pytest + pytest-cov, branch açık)": 15 failed, 146 passed (`assert 500 == 200`). Neden: dolaylı bağımlılık
  `opentelemetry-api` 1.46.0'ın `get_logger` imzası FastAPI 0.165.1 telemetrisini kırıyordu (her istek 500). Düzeltme `2ddff8a`:
  1.45.3'e sabitlendi (`requirements.txt` yorumu); ardından kilit dosyası `constraints.txt` eklendi (Code_Review_Report 2.10).
  CI, yerelde görünmeyen bir hatayı birleştirmeden önce yakaladı.
- **startup_failure (1):** 47900661741 (PR #11, `39450a6`); iş başlamadı, kesin neden kayıtta yok.
- **cancelled (16):** `cancel-in-progress: true` nedeniyle aynı dala yeni commit gelince önceki koşu iptal edildi.

## 8. Kalan riskler ve gözlemler

| # | Risk / gözlem | Etki | Durum ve öneri |
|---|---|---|---|
| 1 | **BUG-003 busy_timeout riski** (BR-07, NFR-08): SQLite yazma kilidi `busy_timeout` 5000 ms. Ölçümde kilit kısa (Code_Review_Report §8: en uzun kilit tutma 42,9 ms; `scripts/bug003_olcum.py`), ancak kilit yaklaşık 5 sn'yi aşarsa (çok yavaş disk, çok büyük belge) eşzamanlı ikinci istek 409 yerine 500 alabilir | Düşük olasılık; tek istek etkilenir, veri bozulmaz | Hata değil, SQLite'ın genel sınırı; kalan risk olarak izlenir |
| 2 | **R-28 – Gemini 503/504 dalgalanması:** düzeltme sonrası NFR-03 koşusunda 8 servis hatası (504: 5, 503: 3); ücretsiz katman kotası ve servis yükü sonucu koşudan koşuya değiştirebilir | NFR-03 marjı hatalara duyarlı | Açık (Risk_Analysis R-28, 3 × 2). Öneri: teslim öncesi ölçüm koşullarının (katman, saat) kaydı; birden çok koşu |
| 3 | **AI anahtarı yokken 503 log'a yazılmıyor** (NFR-09): kullanıcıya doğru 503 + `{code, message, fieldErrors}` dönüyor, ancak yapılandırma eksikliği log'a düşmüyor; log yalnızca servis çağrısı başarısız olunca yazılıyor | Yapılandırma hatası sunucu log'undan fark edilmeyebilir | Gözlem (System_Test_Report Adım 8-A); hata kaydı açılmadı |
| 4 | **Tünel kaynaklı kesinti hipotezi:** UAT sırasında Besin Ekle'de "Sunucuya ulaşılamadı" uyarısı görüldü; yaklaşık 2 dakika "Beklenmeyen bir hata oluştu" görüldü ve kendiliğinden düzeldi. Uygulama geçici Cloudflare tüneliyle erişime açılmıştı | Tek seferlik erişim kesintisi | **Olası tünel kaynaklı; kayıtla doğrulanamadı.** Sunucu erişim log'unda 5xx ve Traceback yok; 20:08–20:09'da veritabanı yazması yok (önceki 20:02:42, sonraki 20:12:42); tünel (cloudflared) çıktısı elde yok (UAT_Report_Ek §2–§3). Issue açılmadı |
| 5 | **750 / 500 TL ücret farkı (gözlem):** UAT'de Selin Örnek aboneliğinde "Ödenen ücret 750 TL", uzman profilinde aylık ücret 500 TL görüldü. Seed'de bu uzmanın ücreti 750,00 TL'dir ve demo abonelik o ücretle oluşturulur (`seed/run.py`); abonelik başlangıçtaki ücreti saklar (FR-12, RR-08), uzman ücretini sonradan değiştirebilir (`api/experts.py` `update_monthly_fee`) | Beklenen davranış olabilir | Issue açılmadı. Test sırasında ücretin değiştirilip değiştirilmediği doğrulanmadı |
| 6 | **Tarih alanının geç dolması (gözlem):** Besin/Egzersiz sayfalarında tarih alanı ilk yüklemede boş görünüp sonra doluyor | Kısa görsel gecikme; işlev etkilenmiyor | Tasarım gereği: tarih sunucudan alınan Europe/Istanbul "bugün" değeriyle doldurulur (V-08). Issue açılmadı; UAT raporunda da "kesin kusur değil" notuyla |
| 7 | **BUG-012** (Issue #33, Low/P3): alan hatası iki kez görünüyor | Kozmetik | Açık – kalan hata; düzeltme sonraki sürüme önerilir (Bölüm 11) |
| 8 | **Yeniden koşulmayan NFR testleri:** NFR-01 (TC-N-01), NFR-08 gerçek yeniden başlatma (TC-N-20) ve manuel tarayıcı testleri (TC-S-16..19) yalnızca v1.0-aday'da yürütüldü | v1.1 / v1.2-aday değişikliklerinin bu NFR'lere etkisi ölçülmedi | v1.1 ve v1.2'deki değişiklikler (FR-21, arama, görsel küçültme) yük profilinde değil; kalan risk |
| 9 | **TC-N-04 (NFR-03 ön deneme)** yürütme kaydında Not Run; NFR-03 RTM'de "Kısmi" | – | Son yürütme 05.12.2026 koşu 2 (Pass) kayda alınmadı |

## 9. Geçerleme (validation)

### 9.1 UAT özeti (işveren UAT raporu)

| Alan | Değer |
|---|---|
| Değerlendiriciler | Alper Serin, Rabia Kayıkcı (işveren ekip) |
| Tarih | 12.12.2026 |
| Uygulama kodu | `1a32241` (BUG-011 düzeltmesi; v1.2-aday). Raporda: geliştirici ekip tarafından sunucu başlangıç saati ve git geçmişine göre belirlendi |
| Dayanak | User Stories ve Acceptance Criteria v1.0 (41 AC), Project Vision (BG-08) |
| Yöntem | Raporda: tarayıcıdan manuel senaryo yürütme; bu turun adımlarını Claude (yapay zekâ asistanı) tarayıcı otomasyonuyla yürüttü, giriş şifrelerini değerlendiriciler kendileri yazdı. Claude ile koşulamayan maddeler değerlendiriciler tarafından elle denendi: kayıt/giriş (US-01), fotoğraftan tanıma (US-03), uzman kaydı ve belge yükleme (US-06), API yetki testleri (403/409), süresi dolmuş / 48 saatlik abonelik senaryoları ve görsel yükleme (AC-11.1). Uygulama demo veriyle geçici Cloudflare tüneli üzerinden erişime açıldı |
| Sonuç | 41 AC: **39 Pass, 2 Partial, 0 Fail**, 0 Yapılamadı |
| Karar | **KABUL** (raporun 4. bölümü; değerlendirici onayı Alper Serin ve Rabia Kayıkcı, 12.12.2026) |
| Partial | AC-08.3: diyetisyen için kriter doğrudan denenemedi; ikinci diyetisyen (Can Örnek) kontenjan dolu olduğu için "tek diyetisyen" mesajına ulaşılamadı; koç için eşdeğer kural ("Aynı anda tek spor koçu aboneliğiniz olabilir") görüldü. AC-09.1: 7 günlük diyet programı (09.12–15.12.2026) danışan odasında gün gün görüldü; hazır demo verisi bozulmasın diye yeni program ataması yapılmadı, "Programı güncelle" denenmedi |
| Gözlemler | Çift hata mesajı (→ BUG-012), geçici "Sunucuya ulaşılamadı" kesintisi, 750/500 TL ücret farkı, tarih alanının geç dolması (Bölüm 8) |

- UAT raporu `06_Validation/UAT_Report_FitDenge.pdf`'tedir (işveren belgesi; PR #32 ile main'e girdi, `3cf5a6a`). Bu
  bölüm main'deki son sürüme göre yazılmıştır (raporda sürüm numarası yoktur). Test edilen kodun `1a32241` olduğu doğrudan bir
  kayıt değil, sunucu başlangıç saati (19:36:50) ve git geçmişinden çıkarımdır (UAT_Report_Ek §1).
- **TC-A eşlemesi (yürütme kaydı, sürüm "v1.2-aday (1a32241, işveren UAT)"):** Test_Design §10'da AC → TC-A eşlemesi
  olmadığından 41 AC, kullanıcı kararıyla hikâye/FR üzerinden eşlendi: TC-A-01 (AC-01.1..01.3, 02.1..02.4), TC-A-02 (AC-03.x),
  TC-A-03 (AC-04.x, 05.x), TC-A-04 (AC-06.x, 07.1..07.3), TC-A-05 (AC-08.x, 09.1..09.4), TC-A-06 (AC-10.x), TC-A-07 (AC-11.x),
  TC-A-08 (AC-09.5). AC-01.4 (giriş, FR-02) hiçbir TC-A'ya eşlenmedi. Sonuç: TC-A-01..04, 06..08 **Pass**; TC-A-05 **Blocked**
  (AC-08.3, AC-09.1 Partial; Partial Pass sayılmadı, Fail görülmedi). TC-A-01'in "≤ 2 dk, yardımsız" kısmı UAT'ta ölçülmedi
  (NFR-07'de ölçüldü). RTM'de FR-12..FR-16 TC-A-05 nedeniyle "Kısmi"; FR-04, NFR-05 ve NFR-07 Pass.
- Raporun notu: Claude ile yürütülen maddeler dışında, değerlendiricilerin elle denediği maddeler geliştirici ekip tarafından
  izlenmemiş ve ayrıca teyit edilmemiştir; bu maddeler değerlendiricilerin kendi sonucu olarak raporlanmıştır.
- **UAT teyit sonucu:** Elle denenen 18 kriter UAT sunucusunun erişim log'u (425 istek; 5xx ve Traceback yok) ve veritabanı
  kopyasıyla karşılaştırıldı: **Var 2** (AC-01.1, AC-01.4), **Kısmen 1** (AC-10.1), **Yok 15**. Kayıtlar bu maddeleri ne
  doğruluyor ne çürütüyor; elle denemeler başka bir sunucu/veritabanı oturumunda yapılmış olabilir. İşverenin önerdiği
  "geliştirici teyidi" koşulu **karşılanamadı**; maddeler değerlendiricilerin kendi sonucu olarak geçerlidir. Ham log ve
  veritabanı depoda yoktur. Ayrıntı ve gözlem kararları: `06_Validation/UAT_Report_Ek.md`.

### 9.2 NFR-07 kullanılabilirlik görev testi

**Pass – sapmalarla.** Plan `06_Validation/NFR-07_Gorev_Testi.md`, sonuç `06_Validation/NFR-07_Sonuc_Raporu.md` (+ PDF;
gözlemci Hülya Cerit, 12.12.2026 18:36–19:02). Test edilen sürüm **v1.1 (`1f5abe0`)**, ayrı test veritabanı (seed --demo);
v1.2-aday üzerinde koşulmadı.

| Alan | Sonuç |
|---|---|
| Karar kuralı (V-34) | Katılımcı üç görevi (G1 metinle öğün, G2 diyetisyene abonelik, G3 gönderi) tamamlar, yardımsız yapar ve her birini ≤ 3:00'te bitirirse başarılı; en az 4/5 başarılıysa Pass |
| Sonuç | **4/5 katılımcı başarılı**; G1 4/5, G2 5/5, G3 5/5. K5 G1'de öğünü 11.12.2026'ya kaydetti, görev tamamlanmadı sayıldı |
| Süreler (üst sınır) | En kısa ≤ 0:10, en uzun ≤ 2:18; hata 0, yardım gerekmedi; kolaylık puanı ortalaması 4,6 |
| Yürütme kaydı / RTM | TC-N-19 Pass (sürüm "v1.1 (1f5abe0, NFR-07 görev testi)"); RTM NFR-07 Pass, Kanıt sütununda sapma notu |

Sapmalar (sonuç raporu §6, aynen özet):

1. Planda iki katılımcının UAT grubundan olması öngörülmüştü; **UAT grubundan katılımcı yok**, beşi de ekip dışı gönüllü.
2. Süreler kronometre ölçümü değildir; elle yazılan saatler veritabanıyla uyuşmadığı için **kayıt saatlerinden üst sınır**
   olarak hesaplandı; görevin başlama anı kayıtlı değil. Süreler ilk kez kullanan biri için kısadır (10 sn – 2:18).
3. **Tamamlanma koşullarının içeriği** (200 g pirinç pilavı, diyetisyen aboneliği) **veritabanından ayrıca kontrol edilmedi**,
   gözlemci işaretine dayanır; K5'in öğün tarihi kayıtlardan görüldü.
4. Ekran genişliği kaydedilmedi.
5. **K5 başarısız** (G1: öğün dünün tarihine kaydedildi).

## 10. Bekleyen maddeler

| Madde | Durum | Sorumlu |
|---|---|---|
| NFR-07 sonucu (TC-N-19) | **Tamamlandı:** Pass (4/5, v1.1 `1f5abe0`), sapmalarla – Bölüm 9.2 | Hülya Cerit |
| UAT teyit sonucu (elle denenen senaryolar) | **Tamamlandı:** Var 2, Kısmen 1, Yok 15; geliştirici teyidi karşılanamadı – Bölüm 9.1, UAT_Report_Ek | Ekip |
| TC-A-01..08 ve TC-N-19 yürütme kaydı, RTM NFR-07 | **Tamamlandı:** üretici betiklerle (`build_yurutme_kaydi.py --kismi`, `build_test_cases.py`, `build_rtm.py`) | Ekip |
| v1.2 etiketi | Etiketlenmedi; aday `main` | Ekip kararı |

## 11. Gelecek sürüm önerileri

1. **BUG-012 düzeltmesi:** `showFieldError` aynı alanın önceki mesajını kaldırsın veya gecikmeli istek gönderim sırasında iptal
   edilsin; "yazıp hemen gönderme" senaryosu için regresyon testi (BUG-002 davranışı korunarak).
2. **NFR-02/NFR-03 ölçümünün tekrarı:** birden çok koşu ve farklı saatlerde; servis katmanı ve kota bilgisinin kaydı (R-28).
3. **Yapılandırma hatalarının loglanması:** AI anahtarı yokken 503'ün log'a yazılması (NFR-09 gözlemi).
4. **v1.1/v1.2 değişiklikleri sonrası NFR-01 yük testi ve NFR-08 gerçek yeniden başlatmanın yeniden koşulması.**
5. **Erişim kesintisinin incelenmesi:** UAT'deki geçici kesinti sunucu kaydıyla doğrulanamadı (5xx yok, tünel çıktısı yok).
   Sonraki dış erişimli testte tünel çıktısının saklanması ve elle denemelerin aynı sunucu oturumunda yapılması.
6. STP §3.3'te FR-20 ve FR-21 için bilinçli olarak yapılmayanlar (profil fotoğrafı, toplu işlem, e-postayla şifre sıfırlama,
   pasife alınan hesabın geri alınması; abonelik, mesaj ve gönderilerin indirilmesi, başka biçimler, KVKK md. 11'in diğer hakları).

## 12. Çıkış kriterleri (STP §11.2) değerlendirmesi

| # | Kriter | Durum |
|---|---|---|
| 1 | Tüm gereksinimler en az bir testle yürütülmüş | **Karşılandı:** NFR-07 TC-N-19 ile v1.1'de yürütüldü (Pass, sapmalarla). RTM'de son yürütmeye göre Not Run görünen NFR-01 ve UI-03 v1.0-aday'da Pass'ti (v1.1'de yeniden koşulmadı); RTM Kapsam_Ozeti: değerlendirilen FR 21/21, NFR 9/10 (NFR-01 son yürütmede Not Run) |
| 2 | Açık Critical hata yok | Karşılandı (açık tek hata BUG-012, Low) |
| 3 | Yürütülen testlerin ≥ %95'i Pass | Karşılandı: v1.0-aday %100,00, v1.1 %99,13 (2 Fail sonradan v1.2-aday'da Pass) |
| 4 | Statement ≥ %80, branch ≥ %70, CC ≤ 10 | Karşılandı (v1.2-aday %100,00 / %99,80 / en yüksek 9) |
| 5 | UAT en az "koşullu kabul" | Karşılandı: işveren UAT raporunun kararı **KABUL** (12.12.2026, kod `1a32241`; 39 Pass, 2 Partial, 0 Fail). Elle denenen 18 maddenin geliştirici kayıtlarıyla teyidi karşılanamadı (Var 2, Kısmen 1, Yok 15; Bölüm 9.1); bu maddeler değerlendiricilerin sonucudur |

## 13. Kaynaklar

| Kaynak | İçerik |
|---|---|
| `08_Final_Assessment/Quality_Metrics_Report.md` | Sayısal metrikler ve hesaplama yöntemleri |
| `05_Dynamic_Testing/System_Test_Report.md` (+ Unit, Integration) | TC-S/TC-N sonuçları, Adım 8-B ve düzeltme sonrası ölçüm |
| `05_Dynamic_Testing/Coverage_Report/v1.2/` | v1.2-aday tam koşu: pytest çıktısı, kapsam, Ruff, Radon |
| `04_Static_Verification/` | Code_Review_Report v1.7, Static_Analysis_Report v1.1, NFR-04 kod incelemesi |
| `07_Defect_Management/Bug_Report.xlsx`, Issue #4–#33 | Hata kayıtları |
| `02_Test_Planning/Risk_Analysis.xlsx` | R-27 Kapandı, R-28 Açık (28 risk) |
| `02_Test_Planning/Traceability_Matrix.xlsx` | Gereksinim bazında sonuç, Bug ID, Retest |
| `06_Validation/UAT_Report_FitDenge.pdf` (işveren UAT raporu, 12.12.2026) | 41 AC sonucu, gözlemler ve kabul kararı (KABUL) |

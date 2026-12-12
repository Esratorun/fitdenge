# FitDenge – Kalite Metrikleri Raporu (Quality Metrics Report)

## 1. Belge bilgisi

| Alan | Değer |
|---|---|
| Proje | FitDenge – "Yazılım Doğrulama ve Geçerleme" dersi final projesi |
| Depo | https://github.com/Esratorun/fitdenge |
| Sürüm | v1.1 – 12.12.2026 (NFR-07 görev testi – TC-N-19, v1.1 `1f5abe0` – ve işveren UAT'si – TC-A-01..08, kod `1a32241` – kısmi yürütme olarak eklendi: §2, §3.1, §3.2, §9); v1.0 – 12.12.2026 ilk sürüm |
| Ölçülen sürümler | v1.0 (etiket `626ffea`), v1.1 (etiket `1f5abe0`), v1.2-aday (`main` bdd0cbf; uygulama kodu BUG-011 düzeltmesi `1a32241` ile aynı) |
| Hazırlayan | Esra Torun (araç koşuları ve rapor metni Claude Code ile; sayıların tamamı Bölüm 9'daki araç çıktılarından ve kayıtlardan alınmıştır) |
| Klasör | `08_Final_Assessment/` |
| İlgili gereksinim | NFR-10 (statement ≥ %80, branch ≥ %70, fonksiyon başına CC ≤ 10), STP §11.2 çıkış kriterleri |
| Tarih/saat | Europe/Istanbul |

Bu rapor yalnızca sayısal kalite göstergelerini verir. Sonuçların yorumu, NFR değerlendirmesi, UAT özeti,
kalan riskler ve öneriler `VV_Summary_Report.md` içindedir.

## 2. Ölçülen sürümler ve yöntem

| Sürüm | Etiket / commit | Test edilen commit | Uygulama kodu farkı | Kayıt |
|---|---|---|---|---|
| v1.0 | `v1.0` = `626ffea` (PR #24 merge'ü, 12.12.2026 11:47) | `aa14c2c` (tam koşu), `eae05ea` (NFR-01, NFR-08, TC-S-15..19) | `git diff aa14c2c 626ffea -- 03_Application` boş | Yürütme kaydı sürümü `v1.0-aday` |
| v1.1 | `v1.1` = `1f5abe0` (PR #25 merge'ü, 12.12.2026 14:44) | `2aa8350` (tam koşu), Adım 8-B ölçümü aynı kod | `git diff 2aa8350 1f5abe0 -- 03_Application` boş | Yürütme kaydı sürümü `v1.1` |
| v1.2-aday | Etiket yok; `main` bdd0cbf | `1a32241` (TC-N-02/TC-N-05 kısmi yeniden yürütme; işveren UAT'si), bdd0cbf (tam otomatik koşu, 12.12.2026) | `git diff 1a32241 bdd0cbf -- 03_Application` boş | Yürütme kaydı sürümleri `v1.2-aday (1a32241, BUG-011 düzeltmesi)`, `v1.2-aday (1a32241, işveren UAT)` |
| v1.1 (NFR-07) | `1f5abe0` | `1f5abe0` (TC-N-19 görev testi, ayrı test veritabanı) | – | Yürütme kaydı sürümü `v1.1 (1f5abe0, NFR-07 görev testi)` |

- **TC sayıları** `02_Test_Planning/source/yurutme_kaydi.csv`'den (Test_Cases.xlsx › Yurutme_Kaydi) sayıldı: her TC'nin o
  sürümdeki **en son** yürütmesi sayılır (Test_Cases Ozet kuralı, STP v1.24). Durum değerleri: Pass, Fail, Blocked, Not Run.
- **Otomatik test, kapsam, Ruff, Radon** sayıları sürüm koşularının ham çıktılarından kopyalandı (Bölüm 9).
- **Hata sayıları** `07_Defect_Management/Bug_Report.xlsx`'ten (12 kayıt, 12.12.2026) ve GitHub Issue açılış/kapanış zamanlarından.

## 3. Test durumu (TC bazında)

### 3.1 Sürüm özeti

| Sürüm | Toplam TC | Pass | Fail | Blocked | Not Run | Yürütülen | Pass oranı (yürütülen) |
|---|---|---|---|---|---|---|---|
| v1.0-aday | 236 | 224 | 0 | 0 | 12 | 224 | %100,00 |
| v1.1 | 249 | 228 | 2 | 0 | 19 | 230 | %99,13 |
| v1.2-aday (kısmi yeniden yürütme, BUG-011) | 2 | 2 | 0 | 0 | 0 | 2 | %100,00 |
| v1.1 (1f5abe0, NFR-07 görev testi; kısmi) | 1 | 1 | 0 | 0 | 0 | 1 | %100,00 |
| v1.2-aday (1a32241, işveren UAT; kısmi) | 8 | 7 | 0 | 1 | 0 | 8 | %87,50 |
| **Tüm sürümler – her TC'nin son yürütmesi** | 249 | 238 | 0 | 1 | 10 | 239 | %99,58 |

- **v1.0-aday:** TC-S-16 ilk koşuda (`eae05ea`) **Fail** (BUG-009, Issue #23); düzeltme `d761c95` sonrası aynı sürümde
  yeniden koşuldu, **Pass**. Kayıtta iki satır da durur; tabloda son yürütme sayılır. Not Run (12): TC-A-01..08 (UAT),
  TC-N-02, TC-N-04, TC-N-05 (fotoğraf seti bekleniyordu), TC-N-19 (NFR-07).
- **v1.1:** Fail (2): TC-N-02 (NFR-02, ≤ 5 sn oranı 13/30 = %43,33) ve TC-N-05 (NFR-03, 30/50 = %60,00) – Adım 8-B resmi
  ölçümü; BUG-011. Not Run (19): TC-A-01..08, TC-N-01, TC-N-04, TC-N-07, TC-N-19, TC-N-20, TC-N-24, TC-N-25,
  TC-S-16..19 (yük testi, gerçek yeniden başlatma, manuel tarayıcı ve UAT testleri v1.1'de yeniden koşulmadı).
- **v1.2-aday:** Kısmi yeniden yürütme – yalnızca BUG-011'in etkilediği TC-N-02 (28/30 = %93,33) ve TC-N-05
  (41/50 = %82,00) **Pass**; diğer TC'lerin kayıtlı son sonucu v1.1'dir. v1.1'deki Fail satırları korunur.
- **NFR-07 (kısmi):** TC-N-19 **Pass** – 5 gönüllü katılımcının 4'ü başarılı (ölçüt en az 4/5); test edilen sürüm **v1.1
  (`1f5abe0`)**, v1.2-aday değil (`06_Validation/NFR-07_Sonuc_Raporu.md`). Sapmalar VV_Summary_Report §9.2'de.
- **İşveren UAT (kısmi):** 41 AC (Pass 39, Partial 2, Fail 0) kullanıcı kararıyla hikâye/FR üzerinden TC-A'lara eşlendi
  (AC-01.4 hiçbir TC-A'ya eşlenmedi; AC-07.3 → TC-A-04, AC-09.5 → TC-A-08). TC-A-01..04, 06..08 **Pass**; TC-A-05 **Blocked**
  (AC-08.3 ve AC-09.1 Partial; Partial Pass sayılmadı, Fail görülmedi). Kaynak: işveren UAT raporu 12.12.2026, kod `1a32241`.
- **Son yürütme (tüm sürümler):** 249 TC'nin son yürütmesi 238 Pass, 0 Fail, 1 Blocked (TC-A-05), 10 Not Run (TC-N-01,
  TC-N-04, TC-N-07, TC-N-20, TC-N-24, TC-N-25, TC-S-16..19); pass oranı yürütülenlerin 238/239'u = %99,58. Test_Cases Ozet
  sayfası tam koşu sürümünü (v1.1) sayar; kısmi satırlar orada "Özette sayılır: Hayır" olarak görünür.
- v1.2-aday tam otomatik test koşusu (Bölüm 4) **yürütme kaydına işlenmedi**; JUnit çıktısı
  `05_Dynamic_Testing/Test_Results/junit_v1.2-aday.xml` olarak saklandı. Bu koşuda Test_Cases'teki otomatik TC'lerin
  planlanan testleri şöyle eşlendi (`build_yurutme_kaydi.otomatik_satir` ile bellekte; kayıt yazılmadı): pytest testi olan **227 otomatik TC'nin 227'si Pass** (0 Fail, 0 Blocked). JUnit'te testi olmayan 7 otomatik TC (TC-N-01, TC-N-02, TC-N-04, TC-N-05, TC-N-20, TC-N-24, TC-N-25) komut/betikle yürütülür; bu koşuda yürütme kaydı satırı yoktur (TC-N-24 ve TC-N-25'in ölçtüğü kapsam ve CC Bölüm 5 ve 6'da bu koşudan verilmiştir). Aynı eşleme v1.1 JUnit'inde de 227 Pass / 7 yok sonucunu verir.

### 3.2 Seviye dağılımı (son yürütme)

| Seviye | v1.0-aday (Pass / Fail / Not Run) | v1.1 (Pass / Fail / Not Run) | Tüm sürümler, son yürütme (Pass / Fail / Blocked / Not Run) |
|---|---|---|---|
| Unit (TC-U) | 116 / 0 / 0 | 120 / 0 / 0 | 120 / 0 / 0 / 0 |
| Integration (TC-I) | 66 / 0 / 0 | 72 / 0 / 0 | 72 / 0 / 0 / 0 |
| System (TC-S) | 19 / 0 / 0 | 16 / 0 / 4 | 16 / 0 / 0 / 4 |
| NFR (TC-N) | 23 / 0 / 4 | 20 / 2 / 7 | 23 / 0 / 0 / 6 |
| UAT (TC-A) | 0 / 0 / 8 | 0 / 0 / 8 | 7 / 0 / 1 / 0 |
| **Toplam** | **224 / 0 / 12** | **228 / 2 / 19** | **238 / 0 / 1 / 10** |

Blocked: tam koşu sürümlerinde (v1.0-aday, v1.1) 0; işveren UAT kısmi yürütmesinde 1 (TC-A-05).

## 4. Otomatik test koşuları (pytest, tam koşu)

| Sürüm | Commit | Geçti | Atlandı | Başarısız | Seçilmeyen | Süre | Kanıt |
|---|---|---|---|---|---|---|---|
| v1.0-aday | `aa14c2c` | 1311 | 1 | 0 | `gercek_ai` | 541,7 sn | `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml` |
| v1.1 | `2aa8350` | 1389 | 1 | 0 | 1 (`gercek_ai`) | 779,7 sn (0:12:59) | `05_Dynamic_Testing/Coverage_Report/v1.1/pytest_cikti_v1.1.txt`, `junit_v1.1.xml` |
| v1.2-aday | bdd0cbf (kod `1a32241`) | 1406 | 1 | 0 | 1 (`gercek_ai`) | 589,3 sn (0:09:49) | `05_Dynamic_Testing/Coverage_Report/v1.2/pytest_cikti_v1.2.txt`, `junit_v1.2-aday.xml` |

- Atlanan test her sürümde aynıdır: `tests/unit/test_clock.py` – `time.tzset` yalnızca POSIX'te (CI Linux'ta koşar).
- Seçilmeyen test: `gercek_ai` işaretli gerçek Gemini testi (`-m "not gercek_ai"`, `pyproject.toml`); CI'da anahtar yoktur.
- v1.2-aday koşusu Windows 11, Python 3.12.9, proje ayarlarıyla (`python -m pytest`; yalnızca rapor çıktı yolları
  `--cov-report` / `--junitxml` ile `v1.2/` ve `junit_v1.2-aday.xml`'e yönlendirildi); testler kendi geçici SQLite
  veritabanını kullanır (`tests/conftest.py`, `tmp_path`).

## 5. Kod kapsamı (NFR-10, TC-N-24)

| Sürüm | Statement (kapsanan / toplam) | Branch (kapsanan / toplam) | Hedef | Kanıt |
|---|---|---|---|---|
| v1.0-aday | 3589 / 3589 = **%100,00** | 473 / 474 = **%99,79** | Karşılandı | `05_Dynamic_Testing/Coverage_Report/coverage.xml`, `html/` |
| v1.1 | 3700 / 3700 = **%100,00** | 495 / 496 = **%99,80** | Karşılandı | `05_Dynamic_Testing/Coverage_Report/v1.1/coverage.xml`, `html/` |
| v1.2-aday | 3753 / 3753 = **%100,00** | 505 / 506 = **%99,80** | Karşılandı (`scripts/check_coverage.py` exit 0) | `05_Dynamic_Testing/Coverage_Report/v1.2/coverage.xml`, `html/` |

Kapsam yalnızca `src/fitdenge` üzerinden ölçülür, branch açık; dışlanan dosya yoktur (`pyproject.toml` `[tool.coverage]`).
Hedef: statement ≥ %80, branch ≥ %70 (ayrı ayrı, `scripts/check_coverage.py`).

**v1.2-aday kanıt notu:** Koşudaki `ruff format --check` (209 dosya biçimli) ve `scripts/check_coverage.py` (exit 0)
çıktıları ayrı dosya olarak kaydedilmedi; sonuçları bu raporda (Bölüm 5 ve 6) özetlenmiştir. `Coverage_Report/v1.2/`
altındaki `coverage.xml`, `pytest_cikti_v1.2.txt`, `radon_cc_v1.2.txt` ve `Test_Results/junit_v1.2-aday.xml` koşunun
yapıldığı bilgisayardaki yerel kullanıcı klasörü yolunu içerir (gizli bilgi değildir).

## 6. Statik analiz (Ruff, Radon; NFR-10, TC-N-25)

| Sürüm | Ruff lint | Ruff biçim | Radon blok / ortalama CC | Fonksiyon/metot / ortalama / en yüksek CC | CC > 10 | Kanıt |
|---|---|---|---|---|---|---|
| v1.0 (`626ffea`) | `All checks passed!` | 200 dosya, fark yok | 549 / 1.84 | 396 / 2.08 / 9 | 0 | `Coverage_Report/ruff.txt`, `radon_cc.txt`; Static_Analysis_Report §5.1 |
| v1.1 (`1f5abe0`) | `All checks passed!` | 208 dosya, fark yok | 564 / 1.85 | 410 / 2.09 / 9 | 0 | `Coverage_Report/v1.1/`; Static_Analysis_Report §5.1 |
| v1.2-aday (bdd0cbf) | `All checks passed!` | 209 dosya, fark yok | 571 / 1.86 (1.8581436077057794) | 416 (Static_Analysis_Report §4) / 2.09 / 9 (`services/experts.py:252` `reapply_block`) | 0 | `Coverage_Report/v1.2/ruff_v1.2.txt`, `radon_cc_v1.2.txt` |

- Araç sürümleri: Ruff 0.17.6, Radon 6.0.1 (`constraints.txt`). v1.2-aday koşusu `--no-cache` ile, proje ayarlarıyla.
- v1.2-aday'da `scripts/check_complexity.py`: "Ortalama CC: 2.09 (A); En yüksek CC: 9 – experts.py:252 reapply_block;
  hiçbir fonksiyonun CC'si 10'u aşmıyor". Radon cc'de B (6–10) dereceli 17 blok, C ve üstü 0.
- Static_Analysis_Report (`main` 018f2c2) ile aynı uygulama kodu: 571 blok / 1.858 ve en yüksek CC 9 bu koşuda da aynı çıktı.

## 7. Hata metrikleri

### 7.1 Dağılım (Bug_Report.xlsx, 12.12.2026)

| Severity | Sayı | | Priority | Sayı | | Durum | Sayı |
|---|---|---|---|---|---|---|---|
| Critical | 0 | | P1 | 2 | | New | 1 |
| High | 4 | | P2 | 9 | | Assigned / In Progress / Resolved / Retest / Reopened | 0 |
| Medium | 5 | | P3 | 1 | | Closed | 11 |
| Low | 3 | | P4 | 0 | | **Toplam** | **12** |

- High (4): BUG-001, BUG-004, BUG-005, BUG-011 – hepsi Closed. Medium (5): BUG-002, BUG-003, BUG-006, BUG-008, BUG-010 –
  hepsi Closed. Low (3): BUG-007, BUG-009 Closed; **BUG-012 açık** (New, P3, kalan hata).
- Açık Critical / High / Medium hata yoktur.

### 7.2 Defect Closure Rate (kapanma oranı)

Tanım: sürüm etiketi anında düzeltmesi o sürüme girmiş ve kapanmış hata sayısı / o ana kadar kaydedilmiş (Issue açılmış)
hata sayısı. v1.2-aday için 12.12.2026 itibarıyla Bug_Report durumları kullanıldı.

| Sürüm | Kayıtlı hata | Kapalı | Açık | Defect Closure Rate | Açıklama |
|---|---|---|---|---|---|
| v1.0 (12.12.2026 11:47) | 10 (BUG-001..010) | 9 | 1 – BUG-010 (#22, Medium) | 9/10 = **%90,00** | #22 v1.0'dan önce açıldı (12.12.2026 02:34), düzeltmesi v1.1'de |
| v1.1 (12.12.2026 14:44) | 10 | 10 | 0 | 10/10 = **%100,00** | #22 v1.1 merge'üyle kapandı (14:44). BUG-011 v1.1 kodunda vardı, ancak v1.1'den sonra (16:02) kaydedildi |
| v1.2-aday (12.12.2026) | 12 | 11 | 1 – BUG-012 (#33, Low) | 11/12 = **%91,67** | BUG-011 Closed (retest Pass 19:37); BUG-012 UAT gözleminden açıldı (21:34) |

### 7.3 Hatanın bulunduğu etkinlik

| Etkinlik | Hatalar | Sayı |
|---|---|---|
| Kod incelemesi (PR incelemesi) | BUG-002 (PR #7), BUG-003 (PR #9), BUG-004..006 (PR #13), BUG-007 (PR #18), BUG-010 (PR #20, 20.1), BUG-011 (PR #26, 26.4) | 8 |
| NFR-03 ön denemesi (gerçek AI servisi) | BUG-001 | 1 |
| Ekip içi kullanım denemesi | BUG-008 | 1 |
| Sistem testi (Adım 8-A, TC-S-16) | BUG-009 | 1 |
| İşveren kabul testi (UAT) | BUG-012 | 1 |

### 7.4 Hata yoğunluğu

12 hata / 5,619 KSLOC (`radon raw` toplam SLOC 5619, `src/fitdenge`, `main` 018f2c2 – Static_Analysis_Report §4; v1.2-aday
uygulama kodu aynı) = **2,14 hata / KSLOC**. Kapalı olmayan: 1 / 5,619 = 0,18 / KSLOC.

## 8. Süreç metrikleri

### 8.1 Kod incelemesi (Code_Review_Report v1.7)

| Gösterge | Değer |
|---|---|
| İncelenen PR | 12 (#2, #3, #5, #7, #9, #12, #13, #18, #20, #24, #25, #26) |
| Bulgu | 52 (Birleştirme öncesi düzeltme istendi 13, Düşük 6, Öneri 15, Nit 10, Soru 5, diğer 3) |
| Kabul oranı | 48/52 = %92,3; kısmen kabul dahil 49/52 = %94,2 |
| Hataya dönüşen bulgu | 8 (BUG-002..007, BUG-010, BUG-011) |
| Açık bulgu | 0 (24.1 ve 25.2: kapanış kanıtı kayıtlı değil – Code_Review_Report Bölüm 8) |

### 8.2 CI geçmişi (Static_Analysis_Report v1.1 §5.3)

| Gösterge | Değer |
|---|---|
| İş akışı koşusu (`gh run list --limit 200`, 12.12.2026, PR #30 `c02d563` koşuları dahil) | 114 |
| success / failure / startup_failure / cancelled | 95 / 2 / 1 / 16 |
| Başarı oranı (tüm koşular) | 95/114 = %83,33 |
| Başarı oranı (iptal edilenler hariç) | 95/98 = %96,94 |
| Statik analiz adımında başarısız koşu | 0 |

- **failure (2):** 47400221705, 47400207393 – `feat/altyapi` a09e2a6 (PR #2), adım "Testler ve kapsam": 15 failed, 146 passed
  (`assert 500 == 200`); neden `opentelemetry-api` 1.46.0'ın FastAPI 0.165.1 telemetrisini kırması, düzeltme `2ddff8a`
  (`requirements.txt` yorumu, Code_Review_Report 2.10). Yönerge 5.3'teki doğal başarısız koşu örneğidir.
- **startup_failure (1):** 47900661741 (`docs/raporlar-hulya` 39450a6, PR #11); iş başlamadı, kesin neden kayıtta yok.
- **cancelled (16):** `concurrency` `cancel-in-progress: true` – aynı dala yeni commit gelince önceki koşu iptal edildi.

## 9. Kaynaklar (araç çıktıları ve kayıtlar)

| Kaynak | İçerik |
|---|---|
| `02_Test_Planning/source/yurutme_kaydi.csv` (Test_Cases.xlsx › Yurutme_Kaydi) | TC yürütme satırları (497 satır: v1.0-aday 237, v1.1 249, v1.2-aday BUG-011 2, v1.1 NFR-07 görev testi 1, v1.2-aday işveren UAT 8) |
| `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml`, `junit_v1.1.xml`, `junit_v1.2-aday.xml` | Tam otomatik koşuların JUnit çıktıları |
| `05_Dynamic_Testing/Coverage_Report/` (kök: v1.0-aday), `v1.1/`, `v1.2/` | Kapsam XML/HTML, pytest çıktısı, Ruff ve Radon çıktıları |
| `04_Static_Verification/Static_Analysis_Report.md` ve `Static_Analysis/` | Ruff/Radon anlık görüntüleri (§5.1), CI geçmişi (§5.3, `ci_kosulari.txt`) |
| `04_Static_Verification/Code_Review_Report.md` | Kod inceleme bulguları ve karar dağılımı |
| `07_Defect_Management/Bug_Report.xlsx` | Hata kayıtları (BUG-001..012) |
| `06_Validation/NFR-07_Sonuc_Raporu.md`, `06_Validation/UAT_Report_FitDenge.pdf`, `06_Validation/UAT_Report_Ek.md` | NFR-07 görev testi sonucu (TC-N-19); işveren UAT raporu ve ekibin eki (TC-A-01..08) |

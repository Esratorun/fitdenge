# FitDenge – Regression Test Report (v1.0-aday → v1.1)

| Alan | Değer |
|---|---|
| Kapsam | Issue #22 (BUG-010) düzeltmesinin retest'i; CR-01 / FR-21 "Verilerimi indir" ve #22 düzeltmesinden sonra regresyon |
| Karşılaştırılan sürümler | **v1.0-aday** – commit `aa14c2c` (tam koşu, `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml`) · **v1.1** – commit `2aa8350`, dal `feat/v1.1-cr-veri-indir` (tam koşu, `05_Dynamic_Testing/Test_Results/junit_v1.1.xml`) |
| Tarih | 12.12.2026 |
| Yürüten | Esra Torun (Claude Code); #22 bağımsız retest'i ve PR #25 incelemesi Hülya Cerit (12.12.2026, Pass – §1.1) |
| Plan | STP §13.3 (regresyon seti), §12.3 (hata yaşam döngüsü) |
| Kaynak | Bu rapordaki her sayı pytest JUnit XML, pytest-cov `coverage.xml`, `radon`, `ruff` ve `02_Test_Planning/source/yurutme_kaydi.csv` çıktılarından alınmıştır; elle sayı yazılmamıştır |

## 0. Tam koşu özeti

Komut (`03_Application/` içinde): `python -m pytest -o addopts="" -m "not gercek_ai" --cov=src/fitdenge
--cov-branch --junitxml=...` (`gercek_ai` işaretli testler gerçek Gemini anahtarı ister; v1.0'da da
koşu dışıydı).

| Ölçüt | v1.0-aday (`aa14c2c`) | v1.1 (`2aa8350`) | Kaynak |
|---|---|---|---|
| Test (pytest örneği) | 1312 | 1390 | JUnit `tests` |
| Geçen / kalan / hatalı | 1311 / 0 / 0 | 1389 / 0 / 0 | JUnit |
| Atlanan | 1 (`test_clock.py:110`, `time.tzset` yalnızca POSIX) | 1 (aynı test) | JUnit `skipped` |
| Statement coverage | 3589 / 3589 = %100,00 | 3700 / 3700 = %100,00 | `coverage.xml` (v1.1: `Coverage_Report/v1.1/`) |
| Branch coverage | 473 / 474 = %99,79 | 495 / 496 = %99,80 | `coverage.xml`; tek kısmi dal her iki sürümde `db.py` 43→45 |
| Kapsam kapısı (`check_coverage.py`) | Geçti | Geçti (Statement %100,00 ≥ %80; Branch %99,80 ≥ %70) | script çıktısı |
| Cyclomatic complexity | 549 blok, ort. A (1,84), en yüksek 9 | 564 blok, ort. A (1,85), en yüksek 9 (`experts.py` `reapply_block`); yeni kodda en yüksek 6 (`admin_users._conditions`) | `Coverage_Report/v1.1/radon_cc_v1.1.txt`, `check_complexity.py` |
| Ruff | All checks passed! | All checks passed! | `Coverage_Report/v1.1/ruff_v1.1.txt` |
| Süre | 541,7 sn | 779,4 sn | JUnit `time` |

TC düzeyinde (Test_Cases › Yurutme_Kaydi, v1.1 satırları ayrı; v1.0-aday satırları korunmuştur):
v1.1'de 249 TC'nin **228'i Pass, 0 Fail, 0 Blocked, 21 Not Run**. Not Run olanlar v1.1'de yeniden
yürütülmeyen ölçüm/elle yürütülen TC'lerdir: yük testi ve AI doğruluk ölçümü (TC-N-01, TC-N-02,
TC-N-04, TC-N-05, TC-N-20, TC-N-24, TC-N-25; gerçek servis/Locust gerektirir), kod incelemesi ve
yeniden başlatma kanıtları (TC-N-07, TC-N-19), tarayıcı TC'leri TC-S-16..TC-S-19 ve UAT senaryoları
TC-A-01..TC-A-08. Bu TC'lerin dokunduğu kod v1.1'de değişmedi; v1.0-aday sonuçları kayıtta durur
(kalan risk §4).

> **Not (12.12.2026, Adım 8-B ölçümünden sonra güncel sayılar):** Yukarıdaki sayılar v1.1 tam koşusu
> (`2aa8350`) anına aittir ve değiştirilmemiştir. Adım 8-B NFR-02/NFR-03 resmi ölçümünden sonra v1.1'de
> 249 TC'nin **228'i Pass, 2 Fail (TC-N-02, TC-N-05), 0 Blocked, 19 Not Run**. TC-N-04 Not Run olarak
> kalmıştır. Kaynak: `02_Test_Planning/source/yurutme_kaydi.csv` (Test_Cases › Yurutme_Kaydi, her TC'nin
> en son v1.1 satırı); ölçüm ayrıntısı System_Test_Report, Adım 8-B bölümü.

## 1. Retest – Issue #22 (BUG-010)

**Hata:** `/yonetim` kullanıcı aramasında büyük Türkçe harfli adlar (Ö, İ, I …) küçük harfle
aranınca bulunamıyordu; SQLite `lower()`/`LIKE` yalnızca ASCII harfleri küçültür.
**Düzeltme:** `4bb2450` – arama, veritabanı bağlantısına kayıtlı `tr_search_key` fonksiyonuyla
Türkçe duyarlı küçültme (İ→i, I→ı) ve i/ı eşitliğiyle yapılır (V-55). Kırmızı test önce ayrı
commit'te eklendi (`8c5498f`).

| TC | Test | Düzeltme öncesi (`8c5498f`, kırmızı) | v1.1 (`2aa8350`) |
|---|---|---|---|
| TC-I-72 | `test_issue22_turkce_arama.py` – ÖZGE/Özge/özge, İREM/irem/ırem, ILKER/ılker/ilker … (14 parametre), diğer Türkçe harfler katlanmaz (3), HTTP `/admin/users?q=` (1) | 18 örnekten **13 Fail, 5 Pass** | **18 / 18 Pass** |
| TC-U-120 | `test_v55_issue22_arama_anahtari_turkce_kucultme` – `search_key` birim testi | – (düzeltmeyle eklendi) | **7 / 7 Pass** |
| TC-U-114, TC-I-59..TC-I-66 | FR-20 mevcut arama/filtre testleri (aynı dosyalar) | Pass | Pass (53 örnek: issue22 + FR-20 unit + FR-20 integration) |

Tarayıcı kanıtı (v1.1 sunucusu, geçici demo veritabanı, admin oturumu): "Örnek", "ÖRNEK", "örnek"
aramalarının üçü de aynı ilk sayfayı (20 kayıt) getirdi; "DENİZ", "DENIZ", "deniz" üçü de 1 kayıt
getirdi.

**Durum:** BUG-010 **Closed** – bağımsız retest Pass (Hülya Cerit, 12.12.2026; §1.1). STP §12.3
akışı: Resolved (düzeltme `4bb2450`) → Retest (Pass) → Closed. Kapanış PR #25'tir; PR açıklamasında
"Closes #22" vardır, GitHub Issue #22 PR #25 merge'üyle kapanır.

### 1.1 Bağımsız retest ve PR #25 incelemesi (Hülya Cerit, 12.12.2026)

Kaynak: [PR #25 incelemesi](https://github.com/Esratorun/fitdenge/pull/25#pullrequestreview-6312575745) (Approved; inceleme anında PR'ın baş commit'i `0065c85`).
Sonuç: **Pass, yeni hata yok.**

| Kontrol | Sonuç |
|---|---|
| Issue #22 / BUG-010 retest (Issue'daki retest koşulu) | Pass |
| FR-21 "Verilerimi indir" – boş durum | Pass |
| FR-21 – CSV içeriği | Pass |
| FR-21 – başka kullanıcının verisi gelmiyor | Pass |
| FR-21 – oturumsuz istek 401 | Pass |
| FR-21 – admin ve diyetisyen 403 | Pass |
| Belgeler ve gerileme (regresyon) kontrolü | Pass |

**Denenmeyenler (açıkça):**

- `=1+1` kaçışı (CSV injection, V-59) arayüzden **denenmedi**: arayüzde serbest metin girilebilen
  bir alan yok. Kaçış yalnızca otomatik testlerle doğrulanmıştır (TC-U-118, TC-N-29; v1.1 Pass).
- Spor koçu hesabı tarayıcıda **denenmedi**. Otomatik TC-N-28'in `COACH` örneği (403) v1.1'de
  Pass'tir; elle yapılan kontrol yalnızca admin ve diyetisyen hesaplarıyla yapıldı.

**Excel notu (Hülya Cerit):**

> 12.12.2026'da fitdenge_verilerim_20261212.csv dosyasını Microsoft Office Professional Plus 2024,
> Excel Sürüm 2611 (Derleme 20625.20206) ile çift tıklayarak açtım. Sütunlar ayrı geldi, Türkçe
> karakterler (Kayıt türü, Öğün, Kahvaltı, Şehriye çorbası, Egzersiz, Koşu) bozulmadı, sayılar
> okunuyordu. Tarih ve Kayıt zamanı sütunları dar oldukları için ilk açılışta ######## göründü;
> sütunlar genişletilince tarihler doğru okundu (12.12.2026, 12.12.2026 14:04).

İlk açılıştaki `########` görünümü sütun genişliğinden kaynaklanır (CSV sütun genişliği taşımaz);
genişletilince değerler doğru okunduğu için hata kaydı açılmadı.

## 2. Regresyon – v1.0-aday ve v1.1 yan yana

Seçim: değişiklikten etkilenebilecek alanlar (FR-21 öğün/su/egzersiz kayıtlarını okur; profil
sayfasına bölüm eklendi; yetki tablosuna yeni uç nokta eklendi; `/yonetim` araması değişti) ve STP
§13.3 temel seti. Sonuçlar `yurutme_kaydi.csv`'deki iki sürüm satırından alınmıştır.

| # | TC | Alan | v1.0-aday (`aa14c2c`) | v1.1 (`2aa8350`) |
|---|---|---|---|---|
| 1 | TC-S-04 | Öğün: "pil" ara, 200 g ekle, 100 g'a düzenle, sil (FR-03, FR-05) | Pass (1/1) | Pass (1/1) |
| 2 | TC-I-22 | Öğün/su/egzersiz uçlarına bugün−8 ve bugün+1 kaydı (BR-08) | Pass (1/1) | Pass (1/1) |
| 3 | TC-I-23 | Bugün−8 tarihli öğünü düzenleme/silme (BR-08, FR-05) | Pass (1/1) | Pass (1/1) |
| 4 | TC-S-06 | Su: hedef 2000, bardak 250, ekle, Geri Al (FR-06) | Pass (1/1) | Pass (1/1) |
| 5 | TC-S-07 | Egzersiz: 30 dk koşu, kaloriyi düzenle, enerji dengesi (FR-07, FR-08) | Pass (1/1) | Pass (1/1) |
| 6 | TC-U-09 | BR-12 kalori/makro hesabı (§13.3) | Pass (1/1) | Pass (1/1) |
| 7 | TC-S-01 | Kayıt, çıkış, tekrar giriş (§13.3 duman testi) | Pass (1/1) | Pass (1/1) |
| 8 | TC-S-02 | Yanlış şifre / kayıtsız e-postayla giriş (FR-02) | Pass (1/1) | Pass (1/1) |
| 9 | TC-I-05 | Aynı e-posta, harf büyüklüğü farklı e-posta (FR-01) | Pass (1/1) | Pass (1/1) |
| 10 | TC-N-08 | Oturumsuz istek 401 (§13.3) – v1.1'de `/me/data-export` eklendi | Pass (63/63) | Pass (65/65) |
| 11 | TC-N-12 | Kullanıcı A, B'nin öğün/su/egzersiz kaydına erişemez (NFR-05) | Pass (1/1) | Pass (1/1) |
| 12 | TC-N-17 | Başkasının profilini ID ile değiştirme (NFR-05) | Pass (1/1) | Pass (1/1) |
| 13 | TC-I-37 | BR-13 danışan olmayanın kayıtları 403 (§13.3) | Pass (1/1) | Pass (1/1) |
| 14 | TC-U-114 | `/yonetim` arama, rol ve durum filtresi; `%`/`_` düz metin (FR-20) | Pass (1/1) | Pass (1/1) |
| 15 | TC-U-115 | `/yonetim` imleçli sayfalama, 20'şer (FR-20) | Pass (1/1) | Pass (1/1) |
| 16 | TC-I-66 | Admin kendini silemez, boş liste (FR-20) | Pass (1/1) | Pass (1/1) |
| 17 | TC-S-03 | Profilde boy/kilo güncelleme (FR-01) | Pass (1/1) | Pass (1/1) |
| 18 | TC-S-15 | Ana ekranlar 360/1280 px'te yatay kaydırma yok (UI-01) | Pass (50/50 ölçüm, tüm ekranlar) | Pass – yalnızca değişen ekran (Profil, yeni bölüm) ölçüldü: 360/360, 1265/1265 |
| 19 | TC-U-45 | BR-06 iade, tam 72:00 (§13.3) | Pass (1/1) | Pass (1/1) |
| 20 | TC-I-21 | BR-04 kontenjan, 21. abonelik (§13.3) | Pass (1/1) | Pass (1/1) |
| 21 | TC-I-28 | SRS 6.1 K5 abonelik + oda (§13.3) | Pass (1/1) | Pass (1/1) |
| 22 | TC-I-32 | AI zaman aşımı 504 (§13.3) | Pass (1/1) | Pass (1/1) |
| 23 | TC-I-43 | CANCELLED aboneliği tekrar iptal 409 (§13.3) | Pass (1/1) | Pass (1/1) |
| 24 | TC-N-21 | Transaction: oda adımında hata, yarım kayıt yok (§13.3) | Pass (1/1) | Pass (1/1) |

24 regresyon TC'sinin 24'ü her iki sürümde Pass. Parantez içi: planlanan pytest örneklerinden
geçen / toplam. Tam otomatik suite'in tamamı da (§0) v1.1'de kalan/hatalı test olmadan geçti.

**Yeni FR-21 TC'leri (v1.1, ilk yürütme):** TC-U-117..TC-U-119, TC-I-67..TC-I-71, TC-S-20, TC-N-28,
TC-N-29 – 11 TC'nin 11'i Pass. Tarayıcıda ayrıca: danışan 360 px'te boş durum mesajı ("Seçilen
aralıkta indirilecek kayıt bulunamadı"), 1280 px'te başlangıç > bitiş alan hatası, geçerli aralıkla
indirme ve "Verileriniz indirildi."; dosya UTF-8 BOM ile başlar, `text/csv; charset=utf-8`,
`fitdenge_verilerim_20261212.csv`; diyetisyen ve admin 403, oturumsuz 401. Ekran görüntüleri:
`05_Dynamic_Testing/TC-S_Manuel/tc_s_15_profil_veri_indir_360_bos_durum_v1.1.jpg`,
`tc_s_15_profil_veri_indir_1280_indirildi_v1.1.jpg`.

## 3. Yeni hatalar

v1.1 retest ve regresyonu sırasında ve Hülya Cerit'in PR #25 incelemesinde (§1.1) **yeni hata
bulunmadı**; yeni Issue açılmadı, Bug_Report'a yeni satır eklenmedi. Bug_Report'a bu sürümde
yalnızca Issue #22 **BUG-010** olarak eklendi (Closed, retest Pass – Hülya Cerit, 12.12.2026;
kapanış PR #25).

Not: Issue #19 (BUG-007) Bug_Report.xlsx'te yer almıyor (numara boşluğu v1.0 döneminden kalma).
Bu oturumda bilerek değiştirilmedi; ayrı bir düzeltme olarak ele alınmalıdır.

## 4. Kalan riskler

| Risk | Açıklama | Durum / önlem |
|---|---|---|
| #22 bağımsız retest | Hülya Cerit 12.12.2026'da retest etti: Pass (§1.1) | Kapandı – BUG-010 Closed; GitHub Issue #22 PR #25 merge'üyle kapanır |
| R-24 CSV injection kalıntısı | Yalnızca `=`, `+`, `-`, `@` ile başlayan metin hücreleri kaçışlanır (V-59); sekme/CR ile başlayan hücre kaçışlanmaz. `=1+1` kaçışı arayüzden denenmedi (serbest metin alanı yok), yalnızca otomatik testlerle doğrulandı | Orta (2×4); metin hücreleri bugün seed besin adlarından ve sabit etiketlerden gelir |
| R-25 Excel yerel ayarı | `;` ayırıcı ve ondalık virgül Türkçe Excel için seçildi (V-57); Türkçe dışı yerel ayarda sütunlar/ondalıklar farklı yorumlanabilir | Düşük (3×2); Hülya Cerit dosyayı Excel 2024 (Sürüm 2611) ile açtı: sütunlar ayrı, Türkçe karakterler ve sayılar doğru, dar Tarih/Kayıt zamanı sütunları ilk açılışta `########` (§1.1). Türkçe dışı yerel ayarlı Excel'de denenmedi |
| R-26 Büyük veri performansı | İndirme tüm kayıtları belleğe alır; uzun süreli kullanıcıda süre/bellek ölçülmedi | Düşük (2×2); NFR-01 yük testi v1.1'de yeniden koşulmadı |
| R-23 Başkasının verisi | Uç noktada kimlik parametresi yok, sorgular oturum sahibine sabit; TC-I-69 ve TC-N-28 ile doğrulandı | Önlem uygulandı |
| Yeniden yürütülmeyen TC'ler | v1.1'de 21 TC Not Run (yük, AI doğruluk, tarayıcı TC-S-16..19, UAT); dokundukları kod değişmedi | v1.0-aday sonuçları geçerli kabul edildi; v1.1 etiketi öncesi gerekirse yeniden koşulur |
| Sınırlı TC-S-15 | v1.1'de yalnızca değişen Profil ekranı 360/1280 px ölçüldü | Diğer ekranların HTML/CSS'i değişmedi |
| Spor koçu hesabı | FR-21 403 kontrolü tarayıcıda spor koçu hesabıyla denenmedi | Otomatik TC-N-28 `COACH` örneği v1.1'de Pass |

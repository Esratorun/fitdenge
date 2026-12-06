# FitDenge – Kod İnceleme Raporu (Code Review Report)

## 1. Belge bilgisi

| Alan | Değer |
|---|---|
| Proje | FitDenge – "Yazılım Doğrulama ve Geçerleme" dersi final projesi |
| Depo | https://github.com/Esratorun/fitdenge |
| Hazırlayan / inceleyen | Hülya Cerit (tester / reviewer) |
| Geliştirici | Esra Torun |
| Sürüm | v1.1 – 07.12.2026 (PR #11 incelemesine göre: PR #9 bulguları PR #12'de kapandı, BUG-003 Closed, 2.9/2.10 PR #2 yanıtları); v1.0 – 06.12.2026 ilk sürüm |
| Klasör | `04_Static_Verification/` (yönerge 4.3) |
| Kaynak | GitHub PR satır yorumları, inceleme özetleri, geliştirici yanıtları, commit'ler ve Issue kayıtları (07.12.2026 itibarıyla). Tüm tarih/saatler Europe/Istanbul. |

## 2. Amaç

Bu rapor, FitDenge geliştirme sürecinde yapılan kod incelemelerini (statik doğrulama) kayıt altına alır: her PR'da hangi bulguların çıktığını, geliştiricinin bunlara verdiği kararı ve gerekçeyi, düzeltmenin hangi commit'te yapıldığını ve düzeltmenin nasıl doğrulandığını gösterir. Amaç; hataları test aşamasından önce yakalamak, kararları izlenebilir kılmak ve inceleme sürecinin etkisini ölçmektir.

## 3. Kapsam

| PR | Başlık | Modül | İnceleme (commit) | Sonuç | Birleştirme (merge) |
|---|---|---|---|---|---|
| [#2](https://github.com/Esratorun/fitdenge/pull/2) | Altyapı: proje yapısı, veri modeli, seed, test ve CI | Altyapı | [İnceleme 04.12.2026 21:04](https://github.com/Esratorun/fitdenge/pull/2#pullrequestreview-6194040622) (`22cf3f7`) | Değişiklik istendi → yeniden inceleme sonrası onay ([04.12.2026 23:40](https://github.com/Esratorun/fitdenge/pull/2#pullrequestreview-6196477218)) | 04.12.2026 23:50 (`62a7dcb`) |
| [#3](https://github.com/Esratorun/fitdenge/pull/3) | M1 Hesap ve kimlik: kayıt, giriş, profil, yetki | M1 | [İnceleme 05.12.2026 11:14](https://github.com/Esratorun/fitdenge/pull/3#pullrequestreview-6201594386) (`fd9ebe0`) | Onay (öneriler engelleyici değil) | 05.12.2026 13:24 (`daec153`) |
| [#5](https://github.com/Esratorun/fitdenge/pull/5) | M2 Kalori hesaplama: besin arama, öğün, fotoğraftan tanıma ve NFR-03 ön denemesi | M2 | [İnceleme 05.12.2026 17:10](https://github.com/Esratorun/fitdenge/pull/5#pullrequestreview-6203520247) (`38d9f59`) | Onay (bulgular sonraki PR'da düzeltilmek üzere) | 05.12.2026 17:16 (`405fba9`) |
| [#7](https://github.com/Esratorun/fitdenge/pull/7) | M3 Su, egzersiz ve enerji dengesi | M3 | [İnceleme 05.12.2026 22:18](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921) (`7894bd2`) | Onay (2 düzeltme istendi; sonraki PR'da yapıldı) | 05.12.2026 22:21 (`2387012`) |
| [#9](https://github.com/Esratorun/fitdenge/pull/9) | M4 Uzman kaydı ve admin onayı | M4 | [İnceleme 06.12.2026 15:57](https://github.com/Esratorun/fitdenge/pull/9#pullrequestreview-6210728485) (`6875fc8`) | Onay (3 düzeltme istendi, 1 nit, 1 soru); beşi de M5 PR'ında ([#12](https://github.com/Esratorun/fitdenge/pull/12)) düzeltildi ve doğrulandı | 06.12.2026 16:05 (`e29de97`) |

Kapsam dışı: PR #1 (test planlama belgeleri) ve PR #6 (görev dağılımı belgesi) uygulama kodu içermediği için bu raporda yer almaz. Geliştiricinin geliştirme ve kendi denemeleri sırasında bulup aynı PR'da düzelttiği hatalar inceleme bulgusu olmadığından bu rapora alınmamıştır; bunlar V&V raporunda anlatılacaktır. PR [#12](https://github.com/Esratorun/fitdenge/pull/12) (M5) bu sürümde yalnızca PR #9 bulgularının kapanış kanıtı olarak kullanıldı; PR #12 incelemesinin kendi bulguları ([inceleme](https://github.com/Esratorun/fitdenge/pull/12#pullrequestreview-6213097350)) M6 PR'ındaki yanıtlarla birlikte raporun sonraki sürümüne eklenecek.

## 4. İnceleme yöntemi

1. **Hazırlık:** PR açıklaması, kapsam tablosu ve (varsa) geliştiricinin "İnceleyen için kontrol listesi" okundu; ilgili SRS, User Stories, STP ve Test_Design maddeleri açıldı.
2. **Kod okuma:** "Files changed" sekmesinde değişen dosyalar, aşağıdaki kontrol listesiyle (Bölüm 5) satır satır incelendi.
3. **Çalıştırarak doğrulama:** Dal yerelde çalıştırıldı (PR #2: Python 3.12.4, 141 test, kapsam %99; PR #7: 612 passed / 1 skipped; PR #9: 797 passed / 1 skipped, statement %100, branch %99,62). Arayüz değişiklikleri tarayıcıda (360 px dahil) denendi; şüpheli durumlar mümkün olduğunda yeniden üretildi.
4. **Bulgu kaydı:** Her bulgu ilgili satıra yorum olarak yazıldı; genel değerlendirme inceleme özetine eklendi. Her bulguya önem etiketi verildi (Tablo 4.1).
5. **Geliştirici yanıtı:** Geliştirici her bulguya "Karar (Kabul / Kısmen kabul / Ret) – Gerekçe – Düzeltme commit'i – Test" biçiminde yanıt verdi; her düzeltme ayrı commit'te yapıldı.
6. **Yeniden inceleme ve kapanış:** Düzeltme commit'i ve testi kontrol edildi; uygunsa bulgu kapatıldı ve PR onaylandı. Onay sonrası bırakılan notlar bir sonraki PR'da "onay notu" olarak düzeltildi ve o PR'ın incelemesinde doğrulandı.
7. **Hata kaydı:** Hata niteliğindeki bulgular GitHub Issue olarak açıldı ve `07_Defect_Management/Bug_Report.xlsx`'e aktarıldı (BUG-002, BUG-003).

**Tablo 4.1 – Önem etiketleri (incelemelerde kullanılan)**

| Etiket | Anlamı |
|---|---|
| Birleştirme öncesi düzeltme istendi | İnceleyen, PR birleşmeden önce düzeltilmesini istedi |
| Düşük | Gerçek bir kusur, ancak etkisi sınırlı |
| Öneri | İyileştirme önerisi; PR'ı engellemez |
| Nit | Küçük ayrıntı; engellemez |
| Soru | İnceleyenin açıklama istediği nokta; yanıtı bulguya dönüşebilir |

## 5. Kontrol listesi

Her PR'da yönerge 4.3'teki altı ölçüt kullanıldı:

| Ölçüt | Kontrol edilen sorular |
|---|---|
| Algoritmik doğruluk | İş kuralları (BR) ve hesaplar SRS'e uygun mu? Sınır değerler ve özel durumlar (ör. 29 Şubat, saat dilimi) doğru mu? Test gerçekten iddia ettiği şeyi doğruluyor mu? |
| Okunabilirlik | Test adları TC ID'leriyle ve Test_Cases "Planlanan test" sütunuyla eşleşiyor mu? Docstring'lerde FR/BR/NFR/V atıfları doğru ve depoda var mı? Belgeler kodla tutarlı mı? |
| Modülerlik | Servis ve API katmanları ayrı mı? Ortak yardımcılar (ör. `require_role`, `tracking_date`) yeniden kullanılmış mı? Saat (Clock) enjekte mi? |
| Tekrar | Aynı doğrulama veya iş kuralı birden fazla yerde kopyalanmış mı? |
| Hata yönetimi | Hatalar `{code, message, fieldErrors}` biçiminde ve doğru kodla (400/403/404/409/413) mi dönüyor? 500'e düşen girdi var mı? Hata mesajı ilgili alanın yanında mı (UI-04)? Transaction hatasında geri alma var mı? |
| Güvenlik | Yetki (401/403) ve sahiplik denetimi var mı? Parola, oturum çerezi, dosya yükleme güvenli mi? Arayüz metinleri `textContent` ile mi yazılıyor? Fazladan alan reddediliyor mu? |

## 6. Bulgular

Sütunlar: **#** = PR no.bulgu no; **Yer** = dosya:satır (bağlantı satır yorumuna gider); **Karar** = geliştirici yanıtı; **Düzeltme** = düzeltme commit'i (farklı PR'daysa belirtildi); **Kapanış kanıtı** = yeniden inceleme / yeniden test.

### 6.1 PR [#2](https://github.com/Esratorun/fitdenge/pull/2) – Altyapı: proje yapısı, veri modeli, seed, test ve CI (10 bulgu)

| # | Yer | Bulgu özeti | Kategori | Önem | Karar ve gerekçe | Düzeltme | Kapanış kanıtı | Durum |
|---|---|---|---|---|---|---|---|---|
| 2.1 | `core/errors.py:152–156` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803706206)) | Bozuk JSON gövdesinde `fieldErrors` anahtarı alan adı yerine karakter konumu (`"1"`) oluyor; ilgili birim test gerçekte oluşmayan bir girdiyle yazılmış (NFR-06, UI-04). | Hata yönetimi | Düşük | **Kabul** – Yerelde yeniden üretildi; `json_invalid` hatası `"body"` anahtarına bağlandı, testler gerçek konumla yeniden yazıldı ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804349941)). | [`92b4c68`](https://github.com/Esratorun/fitdenge/commit/92b4c6807cd75c6130834d77938c8ab2720e5bb0) | Yeniden inceleme: düzeltildi ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805646521)). Test: `test_nfr06_bozuk_json_400`, `test_nfr06_bozuk_json_hatasi_karakter_konumu_yerine_body_anahtarina_baglanir` (düzeltmeden önce kırmızı). | Kapandı |
| 2.2 | `tests/integration/test_db_types_and_constraints.py:322–329` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803716053)) | Geçersiz rol testi, satır enum kısıtına ulaşmadan `ck_users_profile_required` kısıtına takıldığı için enum kısıtını gerçekte doğrulamıyor. | Algoritmik doğruluk | Düşük | **Kabul** – Doğrulandı; profil alanları eklendi, beklenen kısıt adıyla (`ck_users_user_role`) kontrol ediliyor ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804350587)). | [`9388b41`](https://github.com/Esratorun/fitdenge/commit/9388b4121e2c71a692961b9469502a5bcd14dd54) | Yeniden inceleme: enum kısıtı kaldırılırsa test kırmızıya dönüyor ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805652013)). Test: `test_co02_gecersiz_enum_degeri_reddedilir`. | Kapandı |
| 2.3 | `core/security.py:16–19` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803723137)) | bcrypt'in 72 bayt sınırı, FR-01'e göre geçerli olan 64 karakterlik Türkçe harfli bazı parolaları reddediyor; varsayımlarda yok. | Güvenlik | Öneri | **Kabul (önerilenden farklı çözüm)** – FR-01'den sapma olduğu için sınır kaldırıldı: SHA-256 + base64 ön özet, ardından bcrypt cost 12 (NFR-04) ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804351626)). | [`6ac2a16`](https://github.com/Esratorun/fitdenge/commit/6ac2a16cd4dd765d1f97d8d0d8100c6e3140d6ac) | Yeniden inceleme: NFR-04 ve FR-01 karşılanıyor ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805656325)). Test: `test_fr01_nfr04_64_karakterlik_turkce_parola_72_bayti_assa_da_ozetlenir`, `test_nfr04_72_bayttan_sonraki_fark_kesilmez`. | Kapandı |
| 2.4 | `core/clock.py:1` (+15 yer, 7 test adı) ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803728130)) | Kod ve testlerdeki "kural N" atıfları depoda olmayan bir kural dosyasını gösteriyor; okuyan kuralı kontrol edemiyor. | Okunabilirlik | Öneri | **Kabul** – 16 atıf SRS/STP maddeleriyle değiştirildi, 7 test yeniden adlandırıldı, tekrarı önleyen statik test eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804352399)). | [`e20bbe1`](https://github.com/Esratorun/fitdenge/commit/e20bbe16abeac7c95e4ff3a1065b8ccdf00ba84a) | Yeniden inceleme: atıf kalmadı ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805659671)). Test: `test_nfr10_atiflar_depoda_olmayan_yerel_notlara_yapilmaz`. | Kapandı |
| 2.5 | `alembic/env.py:41–43` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803733813)) | Migration'lar SQLite'ta yabancı anahtar denetimi açıkken çalışıyor; batch migration'da CASCADE ile bağlı satırlar silinebilir (veri kaybı riski). | Hata yönetimi | Öneri | **Kabul** – Gerçek Alembic ile yeniden üretildi; `migration_connection` FK'yı kapatıp sonunda `foreign_key_check` yapıyor ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804353013)). | [`cbe3c46`](https://github.com/Esratorun/fitdenge/commit/cbe3c4626263d7f1fd7d5331e735bbd1d3acfa4c) | Yeniden inceleme: düzeltildi ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805663420)). Test: `tests/integration/test_migration_foreign_keys.py` (4 test). | Kapandı |
| 2.6 | `pyproject.toml:57–59` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803739135)) | CI'da karmaşıklık kapısı var ama kapsam kapısı yok; kapsam NFR-10 hedefinin altına düşse de CI yeşil kalır. | Modülerlik | Öneri | **Kısmen kabul** – Kapı eklendi; ancak `fail_under` birleşik yüzdeye uygulandığı için NFR-10'un iki ayrı hedefi (statement ≥ %80, branch ≥ %70) `scripts/check_coverage.py` ile ayrı denetleniyor ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804353626)). | [`2e7a122`](https://github.com/Esratorun/fitdenge/commit/2e7a122a06e1c56127b20a0a40da2959d5c4ef64) | Yeniden inceleme: kısmen kabul gerekçesi uygun bulundu ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805667256)). Test: `tests/nfr/test_coverage_gate.py` (9 test). | Kapandı |
| 2.7 | `.github/workflows/ci.yml:26` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803743630)) | CI ve geliştirici bilgisayarları İstanbul saatinde; R-10 (sunucu UTC çalışırsa gün kayması) hiçbir ortamda denenmiyor. | Algoritmik doğruluk | Öneri | **Kabul** – CI `TZ: UTC` ile çalışıyor; süreç saat dilimini UTC yapan birim test eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804354151)). | [`7cc8f1a`](https://github.com/Esratorun/fitdenge/commit/7cc8f1ab4097b4343b60683ea05a6e9a1ec16014) | Yeniden inceleme: düzeltildi ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805669632)). Test: `test_r10_sunucu_utc_calisirken_saat_ve_gun_istanbula_gore`. | Kapandı |
| 2.8 | `models/account.py:45` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4803748085)) | SQLite'ta UNIQUE harfe duyarlı; `Ali@ornek.com` ile ikinci hesap açılabilir (FR-01, AC-01.2). E-posta normalizasyonu yapılacak mı? | Algoritmik doğruluk | Soru | **Kabul (yeni varsayım V-16)** – E-posta harfe duyarsız karşılaştırılır (V-16); `users.email` `COLLATE NOCASE`, migration 0003 ([yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4804354611)). | [`a09e2a6`](https://github.com/Esratorun/fitdenge/commit/a09e2a6b31c842e50955f98c3f51f81baabc78bd) | Yeniden inceleme: düzeltildi ([kontrol](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805672796)). Test: `test_v16_*` (3 test). | Kapandı |
| 2.9 | `tests/nfr/test_traceability_refs.py:19` ([yorum](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4805659671)) | Yeniden inceleme notu: yasak atıf desenindeki `\b`, alt çizgi kelime karakteri olduğu için `test_kural9_` gibi test adlarını yakalamıyor. | Algoritmik doğruluk | Öneri (engel değil) | **Kabul** – Desende `\b` yerine `(?<![a-z])` kullanıldı; eski desenle kırmızı olan test eklendi (karar PR #3 açıklamasında kayıtlı, onay notu 1; PR #2 yanıtı 06.12.2026'da eklendi: [yanıt](https://github.com/Esratorun/fitdenge/pull/2#discussion_r4817836773)). | [`9f6b0b2`](https://github.com/Esratorun/fitdenge/commit/9f6b0b2f73cff4c61b2a207196bc202391369f29) (PR #3) | PR #3 incelemesinde doğrulandı: regex artık test adlarını da yakalıyor ([inceleme](https://github.com/Esratorun/fitdenge/pull/3#pullrequestreview-6201594386)). | Kapandı |
| 2.10 | `requirements.txt:5–8` ([onay notu](https://github.com/Esratorun/fitdenge/pull/2#pullrequestreview-6196477218)) | Yeniden inceleme notu: dolaylı bağımlılıklar sabit değil; `opentelemetry-api` kırılmasına benzer bir sorun başka pakette de yaşanabilir, kilit dosyası önerildi. | Hata yönetimi | Öneri (engel değil) | **Kabul** – `constraints.txt` (dolaylı dahil 68 paket) eklendi; CI'da `scripts/check_constraints.py` ile denetleniyor (karar PR #3 açıklamasında kayıtlı, onay notu 2; PR #2 yanıtı 06.12.2026'da eklendi: [yanıt](https://github.com/Esratorun/fitdenge/pull/2#issuecomment-7461318403)). | [`499e14e`](https://github.com/Esratorun/fitdenge/commit/499e14e1055840b46fecf9871d3730c617be882f) (PR #3) | PR #3 incelemesinde doğrulandı: kilit dosyası tutarlı, CI'da denetim var ([inceleme](https://github.com/Esratorun/fitdenge/pull/3#pullrequestreview-6201594386)); CI: `Kilitli paket: 68; sorun: 0`. | Kapandı |

### 6.2 PR [#3](https://github.com/Esratorun/fitdenge/pull/3) – M1 Hesap ve kimlik: kayıt, giriş, profil, yetki (4 bulgu)

| # | Yer | Bulgu özeti | Kategori | Önem | Karar ve gerekçe | Düzeltme | Kapanış kanıtı | Durum |
|---|---|---|---|---|---|---|---|---|
| 3.1 | `services/registration.py:146–149` ([yorum](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4809947991)) | 29 Şubat doğumlular artık yıl olmayan yıllarda 18 yaşını 1 Mart'ta doldurmuş sayılıyor; SRS'te ve varsayımlarda tanımlı değil, sınır testi yok (BR-01). | Algoritmik doğruluk | Öneri (engel değil) | **Kabul (yeni varsayım V-20)** – Mevcut davranış V-20 olarak yazıldı; 28 Şubat (ret) / 1 Mart (kabul) sınır testleri eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4810977374)). | [`8fe6a71`](https://github.com/Esratorun/fitdenge/commit/8fe6a71b771b1c55aba7b431255f2052984bfbd4), [`ea9ed52`](https://github.com/Esratorun/fitdenge/commit/ea9ed524060b668d6c4c6e5d366abc77044a49b5) (PR #5) | PR #5 incelemesinde doğrulandı: "V-20 ve V-21 istendiği şekilde düzeltilmiş ve test edilmiş" ([inceleme](https://github.com/Esratorun/fitdenge/pull/5#pullrequestreview-6203520247)). Test: `test_br01_v20_29_subat_dogumlu_*` (2 test). | Kapandı |
| 3.2 | `api/auth.py:49` ([yorum](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4809950093)) | Oturum çerezinde `Secure` bayrağı yok; SRS 2.1 HTTPS iletişim öngörüyor. | Güvenlik | Öneri (engel değil) | **Kabul (yeni varsayım V-21)** – Bayrak `SESSION_COOKIE_SECURE` ayarına bağlandı (varsayılan false, HTTPS'te true) ([yanıt](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4810977473)). | [`29b170c`](https://github.com/Esratorun/fitdenge/commit/29b170c3abebaf814948c87084fb2330071f4dcf), [`ea9ed52`](https://github.com/Esratorun/fitdenge/commit/ea9ed524060b668d6c4c6e5d366abc77044a49b5) (PR #5) | PR #5 incelemesinde doğrulandı ([inceleme](https://github.com/Esratorun/fitdenge/pull/5#pullrequestreview-6203520247)). Test: `test_v21_secure_ayari_*` (3 test). | Kapandı |
| 3.3 | `services/auth.py:52–56` ([yorum](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4809952816)) | Sunucu tarafı oturum kayıtlarının süre sınırı yok; çıkış yapılmadan kapatılan her tarayıcı geçerli bir kayıt bırakıyor. | Güvenlik | Öneri (engel değil) | **Ret – kapsam dışı** – SRS oturum süre sınırı istemiyor; gereksinim dışı özellik eklenmiyor. İşveren isterse Change Request ile ele alınacak ([yanıt](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4810977569)). | – (kod değişikliği yok) | Ret gerekçesi kayıtlı; PR #5 açıklamasında "Ret – kapsam dışı" olarak listelendi. | Kapandı (ret) |
| 3.4 | `static/js/hesap.js:154–163` ([yorum](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4809954425)) | Korumalı sayfalarda yalnızca oturuma bakılıyor; bekleyen uzman veya kullanıcı başka rolün hedef sayfasını adres yazarak açabiliyor (veri sızmıyor; V-04, UI-02 ile tutarsız). | Güvenlik | Öneri (engel değil) | **Kabul – M4'e ertelendi** – Tutarsızlık gerçek; yönlendirme M4'te TC-I-51/52 ile birlikte yapılacak ([yanıt](https://github.com/Esratorun/fitdenge/pull/3#discussion_r4810977642)). | [`44b02fb`](https://github.com/Esratorun/fitdenge/commit/44b02fbaaedf07fd2748888efe3e5213fa3272c2) (PR #9) | PR #9 açıklaması: başka role ait hedef sayfa açılınca kendi hedef sayfasına yönlendirme (PR #3 onay notu 4); tarayıcı denemesi ve Node/sahte DOM testi (rol yönlendirmesi 12 durum, `test_ui_uzman_sayfalari.py`). | Kapandı |

### 6.3 PR [#5](https://github.com/Esratorun/fitdenge/pull/5) – M2 Kalori hesaplama: besin arama, öğün, fotoğraftan tanıma ve NFR-03 ön denemesi (7 bulgu)

| # | Yer | Bulgu özeti | Kategori | Önem | Karar ve gerekçe | Düzeltme | Kapanış kanıtı | Durum |
|---|---|---|---|---|---|---|---|---|
| 5.1 | `05_Dynamic_Testing/NFR03_On_Deneme/rapor.md:156` ([yorum](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4811344724)) | Koşu 1 ile koşu 2 arasında şema, model ve düşünme düzeyi birlikte değişti; retest'in düzeltmeyi eski ve yedek modelle göstermediği raporda yazmıyor. | Okunabilirlik | Düşük | **Kabul** – Retest sınırı cümlesi rapora eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4812238404)). | [`2c1c0ab`](https://github.com/Esratorun/fitdenge/commit/2c1c0ab330d2510808cc1e33ff82b2e629534060) (PR #7) | PR #7 incelemesinde doğrulandı: "PR #5 notlarının hepsi doğrulandı" ([inceleme](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921)). | Kapandı |
| 5.2 | `05_Dynamic_Testing/NFR03_On_Deneme/rapor.md:145` ([yorum](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4811346199)) | Servis hatasının (503/504) isabetsiz sayılması kuralı planlama belgelerinde yazılı değil; resmi ölçümlerden (TC-N-02/04/05) önce Test_Design'a eklenmeli. | Algoritmik doğruluk | Düşük | **Kabul** – AI ölçüm kuralı Test_Design v1.6 §7.1'e yazıldı ([yanıt](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4812238705)). | [`be7c45f`](https://github.com/Esratorun/fitdenge/commit/be7c45f0dfb796c7adf6c9ed89d8480b019fa1ca) (PR #7) | PR #7 incelemesinde doğrulandı ([inceleme](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921)). | Kapandı |
| 5.3 | `tests/integration/test_br08_tarih.py:3` ([yorum](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4811352227)) | Kodda "kısmi" denen TC-I-22, TC-I-58, TC-N-12, TC-N-23 Test_Design ve Test_Cases'te tam görünüyor; kısmi testler tamamlanmış gibi kaydedilebilir. | Okunabilirlik | Düşük | **Kabul** – Kısmi işaretleri Test_Design v1.7 §0.5 ve `tc_source.PARTIAL` ile eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4812240006)). | [`5627453`](https://github.com/Esratorun/fitdenge/commit/5627453d849d70f97507e4dd164de080062d52e8) (PR #7) | PR #7 incelemesinde doğrulandı ([inceleme](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921)). | Kapandı |
| 5.4 | `tests/unit/test_fr04_fotograf_boyut.py:42` ([yorum](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4811343437)) | TC-U-74'teki `mock.calls == []` kontrolü uygulama ne yaparsa yapsın doğru çıkıyor; "servis çağrılmaz" iddiasını kanıtlamıyor. | Algoritmik doğruluk | Öneri | **Kabul** – Test üretim akışı (`recognize_photo`) üzerinden, çağrıyı kaydeden sahte tanıyıcıyla yeniden yazıldı ([yanıt](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4812237924)). | [`5fbcf75`](https://github.com/Esratorun/fitdenge/commit/5fbcf7549e4c72ac93d39b791c0341ce4a3a55bb) (PR #7) | Mutant kanıtı (PR #7 açıklaması): eski test hatayı kaçırdı (1 passed), yeni test yakaladı (1 failed). PR #7 incelemesinde doğrulandı. | Kapandı |
| 5.5 | `pyproject.toml:31` ([yorum](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4811349612)) | BUG-001 mock testlerden geçip gerçek serviste çıktı; aynı türü yakalayabilecek `gercek_ai` testinin ne zaman çalıştırılacağı yazılı değil. | Hata yönetimi | Öneri | **Kabul** – Kural README, STP v1.11 §6 ve `pyproject.toml`'a yazıldı ([yanıt](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4812239089)). | [`42f1c5e`](https://github.com/Esratorun/fitdenge/commit/42f1c5e7fbd9030ff81bf73342773d5c81952126) (PR #7) | PR #7 incelemesinde doğrulandı ([inceleme](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921)). | Kapandı |
| 5.6 | `static/js/kalori.js:122` ([yorum](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4811351044)) | Fotoğrafı Tara'da aday seçmeden onaylayınca "Önce bir besin seçin" mesajı ilk adayın satırının içinde, düğme ile ad arasında çıkıyor (UI-04). | Hata yönetimi | Öneri | **Kabul** – Mesaj formun başındaki genel uyarı alanına, aday listesinin üstüne taşındı; testi eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/5#discussion_r4812239687)). | [`41f2c92`](https://github.com/Esratorun/fitdenge/commit/41f2c924e984284dfbdee8e3f66133c31b983f4d) (PR #7) | PR #7 incelemesinde doğrulandı ([inceleme](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921)). | Kapandı |
| 5.7 | Issue #4 (genel inceleme notu) ([inceleme](https://github.com/Esratorun/fitdenge/pull/5#pullrequestreview-6203520247)) | BUG-001 Issue'sunda yalnızca `bug` etiketi var; STP §12'deki severity, priority ve modül etiketleri eksik. | Okunabilirlik | Öneri | **Kabul** – Etiket adları STP v1.12 §12'ye yazıldı; Issue #4'e `severity: High`, `priority: P1`, `modül: M2` eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/5#issuecomment-7442116875)). | [`f375ccd`](https://github.com/Esratorun/fitdenge/commit/f375ccd09844d5daf93b86fc5f5c72fc0b7938dd) (PR #7) | Issue #4 etiketleri GitHub'da mevcut; PR #7 incelemesinde doğrulandı. | Kapandı |

### 6.4 PR [#7](https://github.com/Esratorun/fitdenge/pull/7) – M3 Su, egzersiz ve enerji dengesi (2 bulgu)

| # | Yer | Bulgu özeti | Kategori | Önem | Karar ve gerekçe | Düzeltme | Kapanış kanıtı | Durum |
|---|---|---|---|---|---|---|---|---|
| 7.1 | `static/js/takip.js:239` ([inceleme](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921)) | Egzersiz formunda gecikmeli (debounce) kalori tahmini isteği, gönderimden gelen alan hatalarını siliyor (UI-04). → **BUG-002** (Issue #8) | Hata yönetimi | Birleştirme öncesi düzeltme istendi | **Kabul** – UI-04; Issue #8 olarak kaydedildi, aynı kalıp Besin Ekle önizlemesinde de bulundu ve kayda eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/7#issuecomment-7456531745)). | [`bfdb548`](https://github.com/Esratorun/fitdenge/commit/bfdb5484c9c87306149c843bb41bf653d0eb6fd4) (PR #9, Closes #8) | Retest Pass, 06.12.2026, Egzersiz Ekle ve Besin Ekle ([Issue #8 yorumu](https://github.com/Esratorun/fitdenge/issues/8#issuecomment-7457786290)). Regresyon testi `test_bug002_form_hatalari.py`: düzeltme öncesi 2 failed, sonrası 2 passed. | Kapandı |
| 7.2 | Test_Design / Test_Cases (TC-N-08, TC-N-18) ([inceleme](https://github.com/Esratorun/fitdenge/pull/7#pullrequestreview-6205413921)) | TC-N-08 ve TC-N-18 yalnızca M1–M3 uç noktalarını kapsıyor ama planda "kısmi" olarak işaretli değil. | Okunabilirlik | Birleştirme öncesi düzeltme istendi | **Kabul** – Test_Design §0.5 kısmi TC kuralı uygulandı; M4 kısımları da eklendi ([yanıt](https://github.com/Esratorun/fitdenge/pull/7#issuecomment-7456532080)). | [`20d05ac`](https://github.com/Esratorun/fitdenge/commit/20d05ac2abb35b785349414c51eee3763ec6b6d0) (PR #9) | PR #9 incelemesinde PR #7'deki iki notun yanıtları incelendi ([inceleme](https://github.com/Esratorun/fitdenge/pull/9#pullrequestreview-6210728485)). | Kapandı |

Not: PR #7 onay yorumunda "diğer yorumlar nit ya da soru, engelleyici değil" ifadesi geçiyor; ancak bu yorumlar GitHub'a gönderilmediği (PR'da satır yorumu ve bekleyen inceleme yok, 06.12.2026'da kontrol edildi) için kayıt dışıdır ve bu rapora alınmamıştır. PR #7 için yalnızca GitHub'da kayıtlı iki bulgu raporlanmıştır.

### 6.5 PR [#9](https://github.com/Esratorun/fitdenge/pull/9) – M4 Uzman kaydı ve admin onayı (5 bulgu)

| # | Yer | Bulgu özeti | Kategori | Önem | Karar ve gerekçe | Düzeltme | Kapanış kanıtı | Durum |
|---|---|---|---|---|---|---|---|---|
| 9.1 | `02_Test_Planning/source/Test_Design.md:469` ([yorum](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4816843129)) | TC-I-51/52 paragrafı hâlâ "kısmi – kalan kısım M4" diyor; aynı dosyadaki tablo, §0.5 ve sürüm notu M4'te tamamlandığını söylüyor. | Okunabilirlik | Birleştirme öncesi düzeltme istendi | **Kabul** – Belge tutarlılığı: TC-I-51/52 M4'te tamamlandığı hâlde §4.2 paragrafı eski durumu yazıyordu ([yanıt](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4817681626)). | [`374ed21`](https://github.com/Esratorun/fitdenge/commit/374ed212dc49289857c615e25428b9d859eedb87) (PR #12; Test_Design v1.11) | PR #12 [inceleme 06.12.2026 23:40](https://github.com/Esratorun/fitdenge/pull/12#pullrequestreview-6213097350): paragraf "M4'te tamamlandı" diyor; tablo, §0.5 ve sürüm notuyla tutarlı. | Kapandı |
| 9.2 | `02_Test_Planning/source/Test_Design.md:682` ([yorum](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4816844598)) | V-25 her başvuruyu ayrı kayıt sayıyor (kod da öyle); §4.2 durum diyagramı ve SRS 6.3 ise REJECTED → PENDING geçişini aynı başvuru gibi gösteriyor; tasarım ile kod çelişkili görünüyor. | Algoritmik doğruluk | Birleştirme öncesi düzeltme istendi | **Kabul** – SRS 6.3'teki REJECTED → PENDING geçişi hesap düzeyinde yeni PENDING kaydıyla karşılanır; reddedilen kayıt son durumda kalır (V-25, TC-U-97) ([yanıt](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4817681785)). | [`42a042a`](https://github.com/Esratorun/fitdenge/commit/42a042ab3c93edd8adba70bb56fb62c18113b01e) (PR #12; §4.2 diyagram ve tablo, V-25 gerekçesi; Test_Design v1.12, STP v1.15) | PR #12 [inceleme 06.12.2026 23:40](https://github.com/Esratorun/fitdenge/pull/12#pullrequestreview-6213097350): diyagram kayıt düzeyini gösteriyor, V-25 gerekçesi SRS 6.3'ü açıklıyor; kod ile çelişki kalmadı. | Kapandı |
| 9.3 | `02_Test_Planning/source/tc_source.py:213` ([yorum](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4816846046)) | Test_Cases "Planlanan test" sütunu M4'te yazılan yaklaşık 30 TC'de gerçek test dosyası/fonksiyonunu göstermiyor (izlenebilirlik). | Okunabilirlik | Birleştirme öncesi düzeltme istendi | **Kabul** – "Planlanan test" sütunu gerçek test konumlarını göstermeli ([yanıt](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4817681986)). | [`eefef8c`](https://github.com/Esratorun/fitdenge/commit/eefef8cc713d6a53a32b7ba3b43540348c033525) (PR #12; `tc_source.ACTUAL_TESTS`, `validate()`, CI testi `test_tc_konumlari.py`, Test_Cases.xlsx yeniden üretildi) | PR #12 [inceleme 06.12.2026 23:40](https://github.com/Esratorun/fitdenge/pull/12#pullrequestreview-6213097350): Test_Cases konumları ve kısmi işaretleri doğru. Not: CI yalnızca yolların varlığını denetliyor; ters yön `validate()`'te (PR #12 incelemesinde ayrı not). | Kapandı |
| 9.4 | `static/js/uzman.js:141` ([yorum](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4816847531)) | Bekleyen ya da onaylı uzman `/yeniden-basvuru`'da engel mesajıyla birlikte formu da görüyor; form doldurulup gönderilince 409 alınıyor. API'de alan hataları (400) BR-07'den (409) önce denetleniyor. | Hata yönetimi | Nit | **Kabul** – BR-07 ve SRS 6.3: bekleyen ve onaylı uzman yeniden başvuru yapamaz ([yanıt](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4817682211)). | [`0c5f0e7`](https://github.com/Esratorun/fitdenge/commit/0c5f0e78116cd6a4a307d339aeaf95cbe21ca49e), [`40dccd2`](https://github.com/Esratorun/fitdenge/commit/40dccd226c6be75fb1e31573e8a8458e7c3159dd), [`1e99151`](https://github.com/Esratorun/fitdenge/commit/1e99151efbbd241b5b25f1b841ba99e0ceb6d683) (PR #12) | PR #12 [inceleme 06.12.2026 23:40](https://github.com/Esratorun/fitdenge/pull/12#pullrequestreview-6213097350): form gösterilmiyor, Başvuru durumu sayfasına yönleniyor; API BR-07 engelini alan hatalarından önce 409 ile döndürüyor (API, Node senaryosu ve statik testler). | Kapandı |
| 9.5 | `api/experts.py:138` ([yorum](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4816848874)) | Eşzamanlı iki yeniden başvuruda tekil indeks ikinci kaydı durduruyor ama `IntegrityError` yakalanmıyor; yanıt 409 mu 500 mü? → **BUG-003** (Issue #10: 500 olduğu doğrulandı) | Hata yönetimi | Soru | **Kabul – hata olarak kaydedildi (BUG-003)** – BR-07 ve V-11: eşzamanlı ikinci istek 500 değil 409 almalı, tek PENDING başvuru oluşmalı ([yanıt](https://github.com/Esratorun/fitdenge/pull/9#discussion_r4817682430)). | [`9755b3e`](https://github.com/Esratorun/fitdenge/commit/9755b3e33fa4aae877759ef5992e47f73af4ad1a) (PR #12; yazma kilidi `BEGIN IMMEDIATE` sonrası BR-07 yeniden denetlenir) | Regresyon testi `test_bug003_eszamanli_yeniden_basvuru.py`: düzeltme öncesi `[201, 500]`, sonrası `[201, 409]`; mutant 4/4 kırmızı ([Issue #10](https://github.com/Esratorun/fitdenge/issues/10) Kanıt). Retest (PR #12 [inceleme 06.12.2026 23:40](https://github.com/Esratorun/fitdenge/pull/12#pullrequestreview-6213097350)): 2 passed, 10 tekrarın 10'unda geçti; düzeltme geri alınınca `[201, 500]` ile kırmızı – **Pass**. BUG-003 Closed (Bug_Report); Issue #10 PR #12 birleşince kapanır. | Kapandı |

## 7. Özet

### 7.1 PR başına bulgu sayısı

| PR | Birleştirme öncesi düzeltme istendi | Düşük | Öneri | Nit | Soru | Toplam |
|---|---|---|---|---|---|---|
| #2 | 0 | 2 | 7 | 0 | 1 | 10 |
| #3 | 0 | 0 | 4 | 0 | 0 | 4 |
| #5 | 0 | 3 | 4 | 0 | 0 | 7 |
| #7 | 2 | 0 | 0 | 0 | 0 | 2 |
| #9 | 3 | 0 | 0 | 1 | 1 | 5 |
| **Toplam** | **5** | **5** | **15** | **1** | **2** | **28** |

PR #2'deki 2.9 ve 2.10, yeniden incelemede (onay) bırakılan notlardır ve PR #3'te düzeltilmiştir.

### 7.2 Kategori dağılımı

| Kategori | #2 | #3 | #5 | #7 | #9 | Toplam | Oran |
|---|---|---|---|---|---|---|---|
| Algoritmik doğruluk | 4 | 1 | 2 | 0 | 1 | 8 | %28,6 |
| Okunabilirlik | 1 | 0 | 3 | 1 | 2 | 7 | %25,0 |
| Modülerlik | 1 | 0 | 0 | 0 | 0 | 1 | %3,6 |
| Tekrar | 0 | 0 | 0 | 0 | 0 | 0 | %0,0 |
| Hata yönetimi | 3 | 0 | 2 | 1 | 2 | 8 | %28,6 |
| Güvenlik | 1 | 3 | 0 | 0 | 0 | 4 | %14,3 |
| **Toplam** | 10 | 4 | 7 | 2 | 5 | **28** | %100 |

### 7.3 Karar dağılımı ve kabul oranı

| Karar | Sayı | Oran |
|---|---|---|
| Kabul | 26 | %92,9 |
| Kısmen kabul | 1 | %3,6 |
| Ret | 1 | %3,6 |
| **Toplam** | **28** | %100 |

- **Kabul oranı:** 26/28 = %92,9; kısmen kabul dahil 27/28 = %96,4.
- **Durum:** 28 bulgunun 28'i kapandı (biri ret kararıyla, kod değişikliği olmadan). PR #9'un 5 bulgusu PR #12'de (M5) düzeltildi ve PR #12 incelemesinde doğrulandı.
- **Hataya dönüşen bulgular:** 2 – PR #7 bulgu 1 → BUG-002 ([Issue #8](https://github.com/Esratorun/fitdenge/issues/8), kapandı, retest Pass); PR #9 bulgu 5 → BUG-003 ([Issue #10](https://github.com/Esratorun/fitdenge/issues/10); düzeltme PR #12'de, retest Pass, Bug_Report'ta Closed; Issue PR #12 birleşince kapanır).
- **Ertelenen bulgu:** 1 – PR #3 bulgu 4, M4'e ertelendi ve PR #9'da (`44b02fb`) yapıldı.

### 7.4 Değerlendirme

- İnceleme, 5 PR'da toplam 28 bulgu üretti. Bulguların büyük kısmı algoritmik doğruluk, okunabilirlik (özellikle test–belge izlenebilirliği) ve hata yönetimi ölçütlerinde toplandı; tekrar ölçütünde bulgu çıkmadı.
- İki bulgu gerçek hataya dönüştü (BUG-002, BUG-003). İkisi de otomatik testlerin yakalamadığı durumlardı: biri tarayıcıda gecikmeli istek sırası, diğeri eşzamanlı istek. Bu, kod incelemesinin ve tarayıcıda denemenin otomatik testleri tamamladığını gösteriyor.
- Birkaç bulgu testin kendisinin yanlış güven verdiğini gösterdi (2.2 enum testi, 5.4 her zaman doğru çıkan kontrol, 2.9 regex). Düzeltmelerde geliştirici, testin düzeltme öncesi kodda kırmızı olduğunu (mutant kanıtı dahil) göstererek kapattı.
- Geliştirici her bulguya gerekçeli karar yazdı ve her düzeltmeyi ayrı commit'te yaptı; bu sayede her bulgudan commit'e ve teste iz sürülebiliyor. Tek ret (3.3, oturum süre sınırı) SRS kapsamı gerekçesiyle verildi.
- PR #9'un 5 bulgusu M5 PR'ında (#12) ayrı commit'lerle düzeltildi ve PR #12 incelemesinde doğrulandı; böylece raporlanan 28 bulgunun hepsi kapandı.

## 8. Açık maddeler

Bu raporda kayıtlı 28 bulgunun açık maddesi yoktur. İzlenecek işler:

| Madde | Yapılacak | Hedef |
|---|---|---|
| BUG-003 – [Issue #10](https://github.com/Esratorun/fitdenge/issues/10) | PR #12 birleşince Issue `Closes #10` ile kapanır; Bug_Report'ta "Düzeltilen sürüm" alanı merge commit'iyle doldurulur. | PR #12 merge |
| PR #12 incelemesinin bulguları ([inceleme](https://github.com/Esratorun/fitdenge/pull/12#pullrequestreview-6213097350)) | Geliştirici yanıtları (Karar – Düzeltme – Test) M6 PR'ında; bulgular raporun sonraki sürümüne eklenir. | M6 PR'ı |


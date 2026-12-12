# FitDenge – Sistem Testi Raporu (System Test Report, NFR dahil)

| Alan | Değer |
|---|---|
| Sürüm | v1.0-aday (uygulama kodu: `main` 18dacdd + BUG-009 düzeltmesi d761c95; Adım 8-A test/ölçüm araçları) |
| Commit | `aa14c2c` (dal `test/adim8-sistem`) |
| Tarih | 12.12.2026 |
| Yürüten | Esra Torun (Claude Code) |
| Komut | `cd 03_Application; ..\.venv\Scripts\python -m pytest` (pyproject.toml addopts: `-m "not gercek_ai"`, `--cov=src/fitdenge --cov-branch`, JUnit XML) |
| JUnit | `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml` – 1312 test, 0 failure, 0 error, 1 skipped, 541.7 sn |
| Ortam | Windows 11, Python 3.12.9, pytest 9.2.0, pytest-cov 7.1.0, SQLite 3.45.3 (geçici dosya/bellek veritabanı), FoodRecognizer mock, Clock T0 = 08.12.2026 10:00 |

## Özet

- TC-S: Pass 19, Fail 0, Blocked 0, Not Run 0 (toplam 19).
- TC-N: Pass 23, Fail 0, Blocked 0, Not Run 4 (toplam 27).
- pytest `tests/system/`: 16 geçti, 0 kaldı; `tests/nfr/`: 315 geçti, 0 kaldı.

## Gözlemler ve açık noktalar (Adım 8-A)

* **BUG-009 (Issue #23, Low/P2):** TC-S-16 ilk koşusunda (`eae05ea`) "Bugün" panelindeki fotoğraf
  düğmesi ve `/fotograf-tara` başlığı SRS UI-03 / UC-01'deki "Fotoğrafı Tara" yerine "Fotoğrafla
  Besin Ekle" idi (PR #20'deki görsel iyileştirmede değişmiş; iki eski arayüz testi yeni adı
  doğruluyordu). Önce kırmızı regresyon testi (`tests/integration/test_bug009_fotografi_tara_adi.py`,
  `ede45e6`), sonra düzeltme (`d761c95`). Yeniden test: TC-S-16 geçti. Durum: Resolved (Hülya
  Cerit'in incelemesi ve Closed onayı bekleniyor).
* **Issue #22 (FR-20, 20.1) açık – bilinen hata:** `/yonetim` araması adında büyük Türkçe harf
  olan kullanıcıları bulamıyor. Bu koşuda düzeltilmedi; RTM'de FR-20 satırında "açık" olarak
  gösterilir, Resolved/Closed sayılmaz.
* **NFR-09 gözlemi (hata değil):** AI anahtarı tanımlı değilken `POST /meals/recognize` doğru
  biçimde 503 + `{code, message, fieldErrors}` döndürüyor, ancak bu durum log'a yazılmıyor;
  log kaydı yalnızca servis çağrısı gerçekten başarısız olduğunda düşüyor
  (`food_recognition.py`). Gereksinim (NFR-09: kullanıcıya stack trace gitmez, hata log'a yazılır)
  servis hatası için karşılanıyor; yapılandırma eksikliğinin de loglanması inceleme notu olarak
  bırakıldı.
* **NFR-02 / NFR-03 (TC-N-02, TC-N-04, TC-N-05): v1.0-aday koşusunda Not Run – fotoğraf
  bekleniyordu.** Ölçüm script'leri (`tests/nfr/olc_ai_sure.py`, `tests/nfr/olc_ai_dogruluk.py`) ve
  etiket doğrulayıcı (`scripts/nfr_etiket_dogrula.py`) birim testleriyle
  (`tests/nfr/test_nfr_ai_set_dogrulama.py`) denetlendi. NFR-02'nin 10 sn zaman aşımı (TC-N-03) mock
  ile otomatik test edildi. Resmi ölçüm Adım 8-B'de v1.1 kodunda yapıldı: TC-N-02 ve TC-N-05
  **Fail** (hedefler karşılanmadı); sonuçlar, kalan riskler ve görsel kaynakları aşağıdaki
  "Adım 8-B" bölümlerindedir.
* **NFR-07 (TC-N-19) ve UAT (TC-A-*): Not Run** – manuel oturumlar kabul aşamasında yürütülecek.
* **TC-S-15..19** test planında "Manuel" (tarayıcı) olarak tanımlıdır; uygulama içi tarayıcıda
  yürütüldü ve aynı kontroller `scripts/ui_manuel_kanit.py` ile Chrome headless'ta tekrarlanıp
  ekran görüntüsü ve ölçümler `05_Dynamic_Testing/TC-S_Manuel/` altına yazıldı. Sunucu, seed
  `--demo` verisiyle kurulmuş geçici bir veritabanında çalıştı (demo veritabanı kullanılmadı).


## TC-S sonuçları

| TC ID | İzlenen ID | Beklenen (özet) | Durum | Gerçek sonuç | Bug ID |
|---|---|---|---|---|---|
| TC-S-01 | FR-01, FR-02, UI-02, AC-01.1, V-19 | Hesap oluşur, oturum otomatik açılır ve "Bugün" paneline yönlenir; çıkıştan sonra korumalı istekler 401 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-02 | FR-02, AC-01.4 | İkisinde de aynı "E-posta veya şifre hatalı" mesajı | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-03 | FR-01, FR-07, BR-12 | Profil güncellenir; geçmiş egzersizin kalorisi ve saklanan kilosu değişmez, yeni kayıt yeni kiloyla hesaplanır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-04 | FR-03, FR-05, AC-02.1, AC-02.2, UC-01 6a | Öğle listesinde görünür, günlük toplam +260.0; düzenlemede 130.0; silmede toplamdan düşer; öğün bazlı ve toplam makrolar doğru | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-05 | FR-04, BR-11, AC-03.2, UC-01 1a-4 | Onayda kayıt oluşur; kapatmada kayıt yok | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-06 | FR-06, AC-04.1, AC-04.2, V-12 | 1500 ml / %75; Geri Al sonrası 1250 ml / %63 (62.5 half-up) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-07 | FR-07, FR-08, AC-05.1, AC-05.2, UC-02 6a | Kayıt 300 kcal; alınan/yakılan/net doğru; 7 günlük net liste | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-08 | FR-09, FR-10, FR-11, BR-02, AC-07.1, V-15 | Filtre yalnızca seçilen türdeki onaylı uzmanları gösterir; listede ad, uzman türü, uzmanlık açıklaması (serbest metin, filtrede kullanılm… | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-09 | FR-12, FR-13, UI-02, AC-08.1 | ACTIVE; bitiş başlangıç + 30 gün; oda açık; iki taraf mesajlaşır, mesajlar zaman sırasında | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-10 | FR-14, FR-15, FR-16, AC-09.1, AC-09.2, AC-09.3 | Program gün gün görünür; güncel hal görünür; uyum yüzdesi uzmanda; "Günlük özet" kartı ve yanıt odada | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-11 | FR-12, BR-05, BR-06, AC-10.2 | CANCELLED; iade 0; oda salt okunur, mesaj gönderilmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-12 | FR-17, FR-18, FR-19, AC-11.1, AC-11.3, AC-11.4, UC-06 4a, V-45, V-47 | Gönderi en üstte, özetle; ilk beğenide sayı +1, ikincide beğeni geri alınır ve sayı önceki değerine döner; yorum görünür; filtre yalnızca… | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-13 | FR-17, V-43 | Sayfa 1: en yeni 20; sayfa 2: 20; sayfa 3: 5; sıra en yeni üstte | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-14 | FR-18, FR-17, UC-06 5a, UC-06 3c, V-11, V-44 | Takip reddedilir, 409; silme 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-S-15 | UI-01 | Yatay kaydırma yok (`scrollWidth ≤ clientWidth`) | **Pass** | 50/50 ölçüm (oturumsuz, danışan, uzman, admin ekranları; 360 ve 1280 px) scrollWidth ≤ clientWidth | - |
| TC-S-16 | UI-03 | Su ekleme ve "Fotoğrafı Tara" düğmeleri kaydırmadan görünür | **Pass** | Yeniden test (BUG-009 düzeltmesi d761c95 sonrası): 360×640'ta '+ Su (250 ml)' ve 'Fotoğrafı Tara' düğmeleri kaydırmadan görünür (top 81, bottom 141 px, scrollY 0) | - |
| TC-S-17 | UI-04, NFR-06 | Hata mesajı ilgili alanın yanında ve Türkçe | **Pass** | Kayıt (7 alan) ve profil (2 alan) geçersiz girdilerinde Türkçe mesaj ilgili alanın kapsayıcısında, aria-describedby bağlı | - |
| TC-S-18 | UI-02, FR-10 | "Bekleyen Başvurular" sayfasına yönlenir; belgeleri görüntüleyebilir | **Pass** | Admin girişi → /bekleyen-basvurular ('Bekleyen Başvurular'); belge bağlantısı 200 application/pdf | - |
| TC-S-19 | BR-04, FR-11, FR-12, AC-08.2, UC-04 3a | "Abone Ol" pasif; "Kontenjan dolu" yazısı görünür; ödeme ekranı açılmaz, abonelik oluşmaz | **Pass** | Kontenjanı dolu uzman (20/20): 'Abone Ol' pasif, 'Kontenjan dolu' görünür; tıklamada ödeme ekranı açılmadı, abonelik sayısı değişmedi (360 ve 1280 px) | - |

## NFR sonuçları

| NFR | Teknik | TC | Durum |
|---|---|---|---|
| NFR-01 | Yük testi (Locust) | TC-N-01 | TC-N-01: Pass |
| NFR-02 | Performans ölçümü + zaman aşımı mock | TC-N-02, TC-N-03 | TC-N-02: Not Run, TC-N-03: Pass |
| NFR-03 | Doğruluk ölçümü | TC-N-04, TC-N-05 | TC-N-04: Not Run, TC-N-05: Not Run |
| NFR-04 | Veritabanı kaydı + kod incelemesi | TC-N-06, TC-N-07 | TC-N-06: Pass, TC-N-07: Pass |
| NFR-05 | Yetkisiz erişim | TC-N-08, TC-N-09, TC-N-10, TC-N-11, TC-N-12, TC-N-13, TC-N-14, TC-N-15, TC-N-16, TC-N-17, TC-N-26, TC-N-27 | TC-N-08: Pass, TC-N-09: Pass, TC-N-10: Pass, TC-N-11: Pass, TC-N-12: Pass, TC-N-13: Pass, TC-N-14: Pass, TC-N-15: Pass, TC-N-16: Pass, TC-N-17: Pass, TC-N-26: Pass, TC-N-27: Pass |
| NFR-06 | Girdi doğrulama (API'ye doğrudan istek) | TC-N-18 | TC-N-18: Pass |
| NFR-07 | Kullanılabilirlik görev testi (manuel) | TC-N-19 | TC-N-19: Not Run |
| NFR-08 | Gerçek yeniden başlatma + transaction | TC-N-20, TC-N-21 | TC-N-20: Pass, TC-N-21: Pass |
| NFR-09 | Hata enjeksiyonu, AI kapalı, log | TC-N-22, TC-N-23 | TC-N-22: Pass, TC-N-23: Pass |
| NFR-10 | Kapsam + karmaşıklık | TC-N-24, TC-N-25 | TC-N-24: Pass, TC-N-25: Pass |

### NFR-01 – Yük testi (Locust)

- **TC-N-01** – Pass: Locust 20 kullanıcı, 5 dk (veri: 1000 gönderi, 50 onaylı uzman, 285 besin). p95: akış 11.8 ms (1956 istek), uzman listeleme 32.7 ms (995), besin arama 11.7 ms (1002), oda yoklaması V-35 22.1 ms (600); hata %0; hedef p95 ≤ 2 s, hata ≤ %1 karşılandı Kanıt: `05_Dynamic_Testing/NFR01_Yuk_Testi/rapor.md`.

Araç: Locust 2.48.0, `scripts/nfr01_yuk_testi.py` (commit eae05ea); 2026-12-12T03:10:50+03:00 – 2026-12-12T03:21:00+03:00. Test verisi (geçici yük veritabanı, demo veritabanı değil): `{"gonderi": 1000, "onayli_uzman": 50, "besin": 285, "yuk_kullanicisi": 20, "takip": 200, "aktif_abonelik": 20, "mesaj": 120}`. Sunucu: uvicorn tek süreç, 127.0.0.1. Parametreler: {'kullanici': 20, 'hiz': 5, 'sure': '5m'} (V-51..V-54). Ham sayılar: `05_Dynamic_Testing/NFR01_Yuk_Testi/` (`*_ham.csv` her istek, `*_stats.csv` Locust, `ozet.json`).

| Senaryo | Uç nokta | İstek | Hatalı | Hata % | p50 ms | p95 ms | Maks ms | Beklenen | Gerçek |
|---|---|---|---|---|---|---|---|---|---|
| AnaYuk | akis_listeleme | 1956 | 0 | 0.0 | 7.4 | 11.8 | 85.0 | p95 ≤ 2000 ms, hata ≤ %1 | Hedef tuttu |
| AnaYuk | uzman_listeleme | 995 | 0 | 0.0 | 17.1 | 32.7 | 145.0 | p95 ≤ 2000 ms, hata ≤ %1 | Hedef tuttu |
| AnaYuk | besin_arama | 1002 | 0 | 0.0 | 6.7 | 11.7 | 143.2 | p95 ≤ 2000 ms, hata ≤ %1 | Hedef tuttu |
| OdaYoklama | oda_yoklama | 600 | 0 | 0.0 | 17.4 | 22.1 | 63.8 | p95 ≤ 2000 ms, hata ≤ %1 | Hedef tuttu |

### NFR-02 – Performans ölçümü + zaman aşımı mock

- **TC-N-02** – Not Run: Fotoğraf seti (ai_50) bekleniyor; ölçüm script'i hazır, çalıştırılmadı
- **TC-N-03** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_03_mock_15_sn)`.

- v1.1 resmi ölçüm (Adım 8-B): TC-N-02 **Fail**; TC-N-04 **Not Run**; TC-N-05 **Fail** – ayrıntı "Adım 8-B" bölümünde.
- Düzeltme sonrası ölçüm (v1.2-aday (1a32241, BUG-011 düzeltmesi)): TC-N-02 **Pass**; TC-N-05 **Pass** – ayrıntı "Düzeltme sonrası ölçüm" bölümünde.

### NFR-03 – Doğruluk ölçümü

- **TC-N-04** – Not Run: Bu koşuda yürütülmedi; NFR-03 ön denemesi fotoğraf setine bağlı
- **TC-N-05** – Not Run: Fotoğraf seti (ai_50) bekleniyor; ölçüm script'i hazır, çalıştırılmadı

- v1.1 resmi ölçüm (Adım 8-B): TC-N-02 **Fail**; TC-N-04 **Not Run**; TC-N-05 **Fail** – ayrıntı "Adım 8-B" bölümünde.
- Düzeltme sonrası ölçüm (v1.2-aday (1a32241, BUG-011 düzeltmesi)): TC-N-02 **Pass**; TC-N-05 **Pass** – ayrıntı "Düzeltme sonrası ölçüm" bölümünde.

### NFR-04 – Veritabanı kaydı + kod incelemesi

- **TC-N-06** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_06_hash_veritabani)`.
- **TC-N-07** – Pass: Kod incelemesi: bcrypt cost 12 (security.py:18, 28), SHA-256 ön özet, sabit doğrulama yolu; 14 log çağrısının hiçbirinde şifre/token/anahtar yok; bulgu yok Kanıt: `04_Static_Verification/NFR-04_Sifre_Kod_Incelemesi.md`.

### NFR-05 – Yetkisiz erişim

- **TC-N-08** – Pass: 1 test fonksiyonu, 63 örnek: 63 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_08_oturumsuz_istek_get_me_meal)`.
- **TC-N-09** – Pass: 1 test fonksiyonu, 63 örnek: 63 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_09_cikis_yapilmis_oturumun_token_iyla)`.
- **TC-N-10** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_10_kullanici_rolu_ile_post_admin_applications_id_approve)`.
- **TC-N-11** – Pass: 1 test fonksiyonu, 4 örnek: 4 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_11_uzman_rolu_ile_get_admin_applications)`.
- **TC-N-12** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_12_kullanici_a_kullanici_b_nin)`.
- **TC-N-13** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_13_aboneligin_tarafi_olmayan_kullanici_odan)`.
- **TC-N-14** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_14_danisan_baska_bir_danisanin_odasinin)`.
- **TC-N-15** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_15_danisan_roluyle_put_rooms_id)`.
- **TC-N-16** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_16_kullanici_baskasinin_gonderisini_siler)`.
- **TC-N-17** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_17_kullanici_baskasinin_profilini_put_me)`.
- **TC-N-26** – Pass: 1 test fonksiyonu, 3 örnek: 3 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_26_admin_disi_roller_kullanici_yonetimi_403)`.
- **TC-N-27** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_27_pasif_hesap_girisi_ayni_401_ve_ayni_dogrulama_yolu)`.

### NFR-06 – Girdi doğrulama (API'ye doğrudan istek)

- **TC-N-18** – Pass: 5 test fonksiyonu, 125 örnek: 125 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_18_api_ye_dogrudan_istek_tum, test_tc_n_18_m4_uzman_girdileri, test_tc_n_18_m5_abonelik_girdileri, test_tc_n_18_m6_oda_girdileri, test_tc_n_18_m7_topluluk_girdileri)`.

### NFR-07 – Kullanılabilirlik görev testi (manuel)

- **TC-N-19** – Not Run: Kullanılabilirlik oturumu (NFR-07) manuel; yürütülmedi

### NFR-08 – Gerçek yeniden başlatma + transaction

- **TC-N-20** – Pass: Gerçek uvicorn süreci A (pid 24152) sonlandırıldı, port kapandı; B aynı DB ile açıldı; profil, öğün, su, egzersiz, abonelik, oda, mesaj, gönderi aynı (eski çerez ve yeni giriş); 10/10 kontrol geçti Kanıt: `05_Dynamic_Testing/NFR08_Yeniden_Baslatma/rapor.md`.
- **TC-N-21** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_21_abonelik_olusturma_sirasinda_oda_olustur)`.

Araç: `scripts/nfr08_yeniden_baslatma.py` (commit eae05ea); 2026-12-12T04:32:01+03:00 – 2026-12-12T04:32:10+03:00. Süreç A pid 24152 → durdurma (Popen.terminate (Windows TerminateProcess / POSIX SIGTERM), çıkış kodu 1, port kapalı: True) → süreç B pid 18868, aynı SQLite dosyası. Karşılaştırılan kayıt grupları: kullanici, ogun, su, egzersiz, abonelik, oda, mesajlar, gonderiler.

| Kontrol | Sonuç |
|---|---|
| TC-N-20 süreç gerçekten durdu | Geçti |
| TC-N-20 kayıtlar korunur (eski oturum) | Geçti |
| TC-N-20 kayıtlar korunur (yeni giriş) | Geçti |
| TC-N-06 tüm parolalar bcrypt, cost ≥ 10 | Geçti |
| TC-N-06 düz metin parola yok | Geçti |
| NFR-09 hata kodları | Geçti |
| NFR-09 {code, message, fieldErrors} | Geçti |
| NFR-09 yanıtta stack trace/SQL yok | Geçti |
| TC-N-23 AI kapalıyken diğer işlevler | Geçti |
| NFR-09 log zaman damgalı | Geçti |

NFR-04 veritabanı kaydı: `{"kullanici": 3, "bcrypt_bicimli": 3, "en_dusuk_cost": 12, "duz_metin_parola_bulundu": false}`.

NFR-09 hata yanıtları (gerçek sunucu, AI anahtarı yok):

| Senaryo | HTTP | Gövde anahtarları | Stack trace / SQL |
|---|---|---|---|
| tanima_ai_kapali | 503 | code, fieldErrors, message | yok |
| olmayan_kaynak_404 | 404 | code, fieldErrors, message | yok |
| gecersiz_govde_400 | 400 | code, fieldErrors, message | yok |
| bozuk_json_400 | 400 | code, fieldErrors, message | yok |
| oturumsuz_401 | 401 | code, fieldErrors, message | yok |

AI kapalıyken çalışan işlevler (HTTP kodu): `{'metinle_arama': 200, 'su': 201, 'egzersiz_tahmin': 200, 'abonelikler': 200, 'topluluk': 200}`.
Log: 1 zaman damgalı kayıt; ilk: `2026-12-12T04:32:04.629+03:00 INFO fitdenge.admin FR-20: admin 1, 2 numaralı hesabı ekledi (DIETITIAN)`.

### NFR-09 – Hata enjeksiyonu, AI kapalı, log

- **TC-N-22** – Pass: 1 test fonksiyonu, 1 örnek: 1 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_22_beklenmeyen_istisna_or_veritabani_hatasi)`.
- **TC-N-23** – Pass: 2 test fonksiyonu, 2 örnek: 2 geçti Kanıt: `05_Dynamic_Testing/Test_Results/junit_v1.0-aday.xml (test_tc_n_23_ai_servisi_kapali_mock_erisilemez, test_tc_n_23_v46_dort_rol_topluluk_erisim_matrisi)`.

### NFR-10 – Kapsam + karmaşıklık

- **TC-N-24** – Pass: Tam pytest koşusu: 1311 geçti, 1 atlandı, 0 hata; statement %100.00 (3589/3589), branch %99.79 (474 dal, 1 kısmi); hedef ≥ %80 / ≥ %70 Kanıt: `05_Dynamic_Testing/Coverage_Report/html/index.html; 05_Dynamic_Testing/Coverage_Report/coverage.xml`.
- **TC-N-25** – Pass: Radon: 549 blok, ortalama CC A (1.84); en yüksek fonksiyon CC 9 (experts.py:252 reapply_block), hiçbiri 10'u aşmıyor; Ruff: All checks passed! Kanıt: `05_Dynamic_Testing/Coverage_Report/radon_cc.txt; 05_Dynamic_Testing/Coverage_Report/ruff.txt`.

Radon 6.0.1 (`radon cc -s -a src`, çıktı `05_Dynamic_Testing/Coverage_Report/radon_cc.txt`): 549 blok, ortalama A (1.837887067395264); CC > 10 olan fonksiyon sayısı **0**. En yüksek beş: reapply_block (9), read_body (8), feed_context (8), _rewrite_from_today (8), validate_post (7).
Ruff (`ruff check .`, çıktı `Coverage_Report/ruff.txt`): `All checks passed!`.

## Adım 8-B – AI ölçümleri (NFR-02, NFR-03; v1.1 kodu)

Yukarıdaki tablolar v1.0-aday koşusudur ve değişmedi. NFR-02/NFR-03 resmi ölçümü v1.1 kodunda (`2aa8350`) gerçek AI servisiyle yapıldı; ölçüm kuralı Test_Design §7.1 (her fotoğraf bir kez gönderilir, 503/504 tekrar denenmez; NFR-03'te isabetsiz, NFR-02'de hedefi karşılamayan sayılır). Sonuçlar seçilmeden, betik çıktısı olduğu gibi raporlanır.

- Set: `02_Test_Planning/Test_Data/ai_50/` – 50 fotoğraf, 31 farklı besin, NFR-02 için seçili 30 fotoğraf (`etiketler.csv`, `nfr02_secili`); `scripts/nfr_etiket_dogrula.py` ile doğrulandı. Hazırlayan: Hülya Cerit. Fotoğraf boyutları: 50 fotoğrafın 49 tanesinde uzun kenar 1600 px'ten büyük, uzun kenar medyanı 5184 px (Pillow ile okundu).

| Ölçüm | Değer | Hedef | Sonuç |
|---|---|---|---|
| NFR-03 – doğru besin ilk 3 aday arasında (TC-N-05) | 30/50 = %60,00 | ≥ %70 | **Karşılanmadı** |
| NFR-03 – servis hatası (isabetsiz sayıldı) | 19 (504: 17, 503: 2) | – | – |
| NFR-03 – servis hatası almayan fotoğraflarda isabet | 30/31 | – (bilgi) | – |
| NFR-02 – ≤ 5 sn ve servis hatasız istek (TC-N-02) | 13/30 = %43,33 | ≥ %90 | **Karşılanmadı** |
| NFR-02 – süre p50 / p90 / en yüksek (nearest-rank) | 5,44 / 10,03 / 291,72 sn | p90 ≤ 5 sn | **Karşılanmadı** |
| NFR-02 – servis hatası | 6 (504: 5, 503: 1) | – | – |

- **TC-N-02** – Fail: 30 istek (etiketler.csv nfr02_secili = evet), tek deneme (§7.1): ≤ 5 sn ve servis hatasız 13/30 = %43,33 (hedef ≥ %90: karşılanmadı); p50 5,44 sn, p90 10,03 sn (nearest-rank), en yüksek 291,72 sn; servis hatası 6 (504: 5, 503: 1). Kanıt: `05_Dynamic_Testing/NFR02_Olcum/rapor.md; 05_Dynamic_Testing/NFR02_Olcum/sonuclar.csv`.
- **TC-N-04** – Not Run: v1.1'de yürütülmedi: ön deneme geliştirmenin ilk haftasına aittir. Son yürütme 05.12.2026 koşu 2 (38d9f59, gemini-3.5-flash-lite, set nfr03_on_deneme): 8/10 = %80, Pass; resmi ölçüm TC-N-05. Kanıt: `05_Dynamic_Testing/NFR03_On_Deneme/rapor.md`.
- **TC-N-05** – Fail: 50 fotoğraf (ai_50), tek deneme (§7.1): doğru besin ilk 3 aday arasında 30/50 = %60,00 (hedef ≥ %70: karşılanmadı); servis hatası 19 (504: 17, 503: 2) isabetsiz sayıldı; servis hatası almayan 31 fotoğrafın 30'unda isabet. Kanıt: `05_Dynamic_Testing/NFR03_Olcum/rapor.md; 05_Dynamic_Testing/NFR03_Olcum/sonuclar.csv`.

- En yüksek süre (291,72 sn, `pexels-garley-gibson-447183984-15481458.jpg`) uygulamanın 504 yanıtıdır; betik çıktısındaki servis hatası: `Gemini isteği başarısız: WriteTimeout (None)`. Uygulama 10 sn'de yanıt beklemeyi bırakmasına rağmen ölçülen sürenin bu kadar uzun olmasının nedeni doğrulanmadı (kalan risk listesinde).

## Düzeltme sonrası ölçüm (BUG-011, Issue #27)

NFR-02 ve NFR-03, BUG-011 düzeltmesinden sonra (`main` `1a32241`, PR #28) aynı setle (`ai_50`), aynı betiklerle ve aynı kuralla (Test_Design §7.1: her fotoğraf bir kez, 503/504 tekrar denenmez ve başarısız sayılır) yeniden ölçüldü. Her ölçüm **tek koşudur**; koşu seçilmedi, tekrar edilmedi. İlk koşunun klasörleri ve yürütme kaydı satırları değiştirilmedi; düzeltme sonrası satırlar yürütme kaydında `v1.2-aday (1a32241, BUG-011 düzeltmesi)` sürümüyle ayrıca durur (kısmi yeniden yürütme; Test_Cases Ozet'i son tam koşuyu, v1.1'i sayar).

| Ölçüm | İlk koşu (v1.1, `2aa8350`) | Düzeltme sonrası (`1a32241`) | Hedef | Sonuç (düzeltme sonrası) |
|---|---|---|---|---|
| NFR-03 – doğru besin ilk 3 aday arasında (TC-N-05) | 30/50 = %60,00 | 41/50 = %82,00 | ≥ %70 | Karşılandı |
| NFR-03 – servis hatası (isabetsiz sayıldı) | 19 (504: 17, 503: 2) | 8 (504: 5, 503: 3) | – | – |
| NFR-03 – servis hatası almayan fotoğraflarda isabet | 30/31 | 41/42 | – (bilgi) | – |
| NFR-03 – en yüksek istek süresi | 10,03 sn | 10,02 sn | – (bilgi) | – |
| NFR-02 – ≤ 5 sn ve servis hatasız istek (TC-N-02) | 13/30 = %43,33 | 28/30 = %93,33 | ≥ %90 | Karşılandı |
| NFR-02 – süre p50 / p90 (nearest-rank) | 5,44 / 10,03 sn | 2,23 / 4,30 sn | p90 ≤ 5 sn | Karşılandı |
| NFR-02 – en düşük / en yüksek süre | 2,40 / 291,72 sn | 1,42 / 7,44 sn | – (bilgi) | – |
| NFR-02 – servis hatası | 6 (504: 5, 503: 1) | 0 (504: 0, 503: 0) | – | – |

- **TC-N-02** (v1.2-aday (1a32241, BUG-011 düzeltmesi)) – Pass: 30 istek (etiketler.csv nfr02_secili = evet), tek deneme (§7.1): ≤ 5 sn ve servis hatasız 28/30 = %93,33 (hedef ≥ %90: karşılandı); p50 2,23 sn, p90 4,30 sn (nearest-rank), en düşük 1,42 sn, en yüksek 7,44 sn; servis hatası 0 (504: 0, 503: 0). Kanıt: `05_Dynamic_Testing/NFR02_Olcum_v1_1_duzeltme/rapor.md; 05_Dynamic_Testing/NFR02_Olcum_v1_1_duzeltme/sonuclar.csv`.
- **TC-N-05** (v1.2-aday (1a32241, BUG-011 düzeltmesi)) – Pass: 50 fotoğraf (ai_50), tek deneme (§7.1): doğru besin ilk 3 aday arasında 41/50 = %82,00 (hedef ≥ %70: karşılandı); servis hatası 8 (504: 5, 503: 3) isabetsiz sayıldı; servis hatası almayan 42 fotoğrafın 41'inde isabet. Kanıt: `05_Dynamic_Testing/NFR03_Olcum_v1_1_duzeltme/rapor.md; 05_Dynamic_Testing/NFR03_Olcum_v1_1_duzeltme/sonuclar.csv`.

**Düzeltmede değişenler (BUG-011, PR #28):**

- Görsel küçültme (V-62): uzun kenarı 1600 px'ten büyük fotoğraf Gemini'ye gitmeden önce 1600 px'e küçültülür (EXIF yönü uygulanır, JPEG kalite 85). Sette 50 fotoğrafın 49 tanesi 1600 px'ten büyük (uzun kenar medyanı 5184 px); ilk koşuda bunlar olduğu gibi gönderiliyordu.
- Süre aşımında arka plan işinin iptali: 10 sn toplam süre dolunca 504 döner (değer ve mesaj aynı), arka plandaki işin geç gelen sonucu yok sayılır ve sonraki isteği etkilemez.
- İyileşmenin bu iki değişiklikten hangisinden ne kadar geldiği ayrı ayrı ölçülmedi.

**Dürüst uyarılar:**

- Her ölçüm tek koşudur; servis tarafı yük ve ağ koşulları farklı bir koşuda sonucu değiştirebilir. Ölçüm Esra Torun'un bilgisayarında, ücretsiz katmanda yapıldı.
- Gemini servis dalgalanması sürüyor: NFR-03 koşusunda 8 (504: 5, 503: 3) servis hatası oldu ve isabetsiz sayıldı; 504'ler 10 sn sınırında kesildi.
- İlk koşudaki 291,72 sn'lik isteğin (`pexels-garley-gibson-447183984-15481458.jpg`) kesin nedeni doğrulanamadı; yeni koşularda en yüksek süre NFR-02'de 7,44 sn, NFR-03'te 10,02 sn (504 sınırı).
- Kapsam ve set aynı (`ai_50`, 50 fotoğraf / NFR-02 için 30 seçili fotoğraf); set dışı fotoğraflar için genelleme yapılmaz. NFR-03'ün ikinci testi TC-N-04 (ön deneme) bu sürümde yeniden koşulmadı; RTM'de NFR-03 bu yüzden "Kısmi" görünür.
- BUG-011 yeniden testi (Hülya Cerit) ve kapanış koşulları değerlendirmesi bekleniyor (Bug_Report BUG-011, durum Retest).

**SRS NFR-03 notu:** SRS, NFR-03 hedefi tutmazsa Change Request öngörür. Düzeltme sonrası ölçümde hedef karşılandığı için Change Request açılmadı; ilk koşunun Fail sonucu yürütme kaydında ve bu raporda kalır.

## Kalan riskler ve önerilen aksiyonlar (Adım 8-B, düzeltme sonrası güncel)

* **R-27 (Risk_Analysis.xlsx; R-13 gerçekleşti) – kapandı:** NFR-02 ve NFR-03 hedefleri v1.1 ilk koşusunda karşılanmadı; BUG-011 düzeltmesinden sonra aynı setle yapılan tek koşuda karşılandı ("Düzeltme sonrası ölçüm" bölümü). Hülya Cerit BUG-011 retestini yaptı (Issue #27 yorumu, 12.12.2026 19:37: Retest Pass; PR #29 onayı); BUG-011 Closed, R-27 Kapandı. Kullanıcı etkisi değişmedi: kullanıcı onayı olmadan kayıt yapılmaz, metinle arama her zaman kullanılabilir (V-05).
* **R-28 – Gemini kota / servis dalgalanması (503/504):** düzeltme sonrası NFR-03 koşusunda 8 (504: 5, 503: 3) servis hatası oldu (NFR-02 koşusunda 0 (504: 0, 503: 0)). Ücretsiz katman kotası ve servis yükü sonucu koşudan koşuya değiştirebilir; NFR-03 marjı (hedef %70) bu hatalara duyarlıdır. Önerilen aksiyon: teslim öncesi ölçüm koşullarının (katman, saat) kayda geçirilmesi; hatalar §7.1 gereği tekrar denenmez.
* **Önerilen aksiyon – Change Request:** gerekmedi; NFR-03 hedefi düzeltme sonrası ölçümde karşılandı (SRS NFR-03 notu yukarıda).
* **İnceleme bulgusu (Adım 8-B) – düzeltildi:** fotoğrafın küçültülmeden gönderilmesi ve süre aşımı sonrası arka plan işi BUG-011 (Issue #27, PR #28) ile düzeltildi; 10 sn değeri ve 504 mesajı değişmedi. Retest Pass (Hülya Cerit, 12.12.2026); BUG-011 Closed.
* **Uzun süren istek (NFR-02, ilk koşu, `pexels-garley-gibson-447183984-15481458.jpg`):** Bir istek 10 sn zaman aşımına rağmen 291,72 sn sürdü (WriteTimeout ile biten 504); nedeni doğrulanamadı. Düzeltme sonrası koşularda tekrarlanmadı (en yüksek 7,44 sn NFR-02, 10,02 sn NFR-03); tek koşuya dayandığı için risk listesinde izlenir.
* **Ölçüm sınırı:** her ölçüm tek bilgisayardan, ücretsiz katmanda, tek seferde yapıldı; NFR-02 süresi tanıyıcı çağrısının süresidir (HTTP yükleme süresi dahil değildir).

## Kapsam (NFR-10, TC-N-24)

Statement 3589/3589 = **%100,00** (hedef ≥ %80); branch 473/474 = **%99,79** (hedef ≥ %70). Ölçüm tüm otomatik testlerin tek koşusundan (unit + integration + system + NFR) alınmıştır; HTML rapor `05_Dynamic_Testing/Coverage_Report/html/index.html`.

| Paket | Statement % | Branch % |
|---|---|---|
| . | 100.00 | 87.50 |
| api | 100.00 | 100.00 |
| core | 100.00 | 100.00 |
| models | 100.00 | 100.00 |
| services | 100.00 | 100.00 |

## TC-N sonuçları (tam tablo)

| TC ID | İzlenen ID | Beklenen (özet) | Durum | Gerçek sonuç | Bug ID |
|---|---|---|---|---|---|
| TC-N-01 | NFR-01, FR-17, FR-11, FR-03, V-35, V-51, V-52, V-53, V-54 | Her uç noktada p95 ≤ 2 sn ve hata oranı ≤ %1; p95 ve hata oranı raporlanır | **Pass** | Locust 20 kullanıcı, 5 dk (veri: 1000 gönderi, 50 onaylı uzman, 285 besin). p95: akış 11.8 ms (1956 istek), uzman listeleme 32.7 ms (995), besin arama 11.7 ms (1002), oda yoklaması V-35 22.1 ms (600); hata %0; hedef p95 ≤ 2 s, hata ≤ %1 karşılandı | - |
| TC-N-02 | NFR-02, FR-04 | İsteklerin ≥ %90'ında aday listesi ≤ 5 sn. Ölçüm kuralı (§7.1): servis hatası (503/504) tekrar denenmez, hedefi karşılamayan istek sayılı… | **Not Run** | Fotoğraf seti (ai_50) bekleniyor; ölçüm script'i hazır, çalıştırılmadı | - |
| TC-N-03 | NFR-02, V-05 | İstek 10 sn'de sonlanır, zaman aşımı mesajı | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-04 | NFR-03 | İlk 3 aday isabet oranı raporlanır; %70 altındaysa Change Request açılır. Ölçüm kuralı (§7.1): servis hatası (503/504) tekrar denenmez, i… | **Not Run** | Bu koşuda yürütülmedi; NFR-03 ön denemesi fotoğraf setine bağlı | - |
| TC-N-05 | NFR-03, BG-02 | Doğru besin ilk 3 aday arasında ≥ %70. Ölçüm kuralı (§7.1): servis hatası (503/504) tekrar denenmez, isabetsiz sayılır ve ayrıca raporlanır | **Not Run** | Fotoğraf seti (ai_50) bekleniyor; ölçüm script'i hazır, çalıştırılmadı | - |
| TC-N-06 | NFR-04, BG-07 | Düz metin şifre yok; bcrypt cost ≥ 10 veya Argon2 hash | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-07 | NFR-04 | Hash fonksiyonu ve parametreleri kodda doğrulanır; şifre log'a yazılmaz | **Pass** | Kod incelemesi: bcrypt cost 12 (security.py:18, 28), SHA-256 ön özet, sabit doğrulama yolu; 14 log çağrısının hiçbirinde şifre/token/anahtar yok; bulgu yok | - |
| TC-N-08 | NFR-05, FR-02 | 401 | **Pass** | 1 test fonksiyonu, 63 örnek: 63 geçti | - |
| TC-N-09 | NFR-05, FR-02 | 401 | **Pass** | 1 test fonksiyonu, 63 örnek: 63 geçti | - |
| TC-N-10 | NFR-05, FR-10, AC-07.3 | 403; başvuru durumu değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-11 | NFR-05, FR-10 | 403 | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-N-12 | NFR-05, FR-05, FR-07, FR-06 | 403; veri değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-13 | NFR-05, FR-13 | 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-14 | NFR-05, FR-14 | 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-15 | NFR-05, FR-14, BR-02 | 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-16 | NFR-05, FR-17, V-48 | 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-17 | NFR-05, FR-01, V-07 | Profil yalnızca /me üzerinden, oturum sahibine ait olarak güncellenir; gövdeye başka kullanıcının id'si eklenirse istek 400 ile reddedili… | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-18 | NFR-06 | Her biri R-400; hiçbiri 500 değil | **Pass** | 5 test fonksiyonu, 125 örnek: 125 geçti | - |
| TC-N-19 | NFR-07, BG-01, V-34 | ≥ 4/5 katılımcı başarılı; katılımcı, üç görevin her birini yardımsız ve her biri ≤ 3:00'te tamamlarsa başarılıdır (katı kural, ortalama/m… | **Not Run** | Kullanılabilirlik oturumu (NFR-07) manuel; yürütülmedi | - |
| TC-N-20 | NFR-08 | Tüm kayıtlar (kullanıcı, öğün, abonelik, oda, gönderi) korunur | **Pass** | Gerçek uvicorn süreci A (pid 24152) sonlandırıldı, port kapandı; B aynı DB ile açıldı; profil, öğün, su, egzersiz, abonelik, oda, mesaj, gönderi aynı (eski çerez ve yeni giriş); 10/10 kontrol geçti | - |
| TC-N-21 | NFR-08, FR-12, FR-13, UC-04 6a | Abonelik de geri alınır; yarım kayıt yok; genel hata mesajı | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-22 | NFR-09 | Yanıtta stack trace/SQL yok; `{code, message}`; log'da zaman damgalı hata kaydı | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-N-23 | NFR-09, AC-03.4, R-02, V-46 | Fotoğraf tanıma anlaşılır hata; metinle arama, su, egzersiz, abonelik, topluluk çalışır | **Pass** | 2 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-N-24 | NFR-10 | Statement ≥ %80, branch ≥ %70 | **Pass** | Tam pytest koşusu: 1311 geçti, 1 atlandı, 0 hata; statement %100.00 (3589/3589), branch %99.79 (474 dal, 1 kısmi); hedef ≥ %80 / ≥ %70 | - |
| TC-N-25 | NFR-10 | Hiçbir fonksiyonun CC'si > 10 değil; Ruff hatası yok | **Pass** | Radon: 549 blok, ortalama CC A (1.84); en yüksek fonksiyon CC 9 (experts.py:252 reapply_block), hiçbiri 10'u aşmıyor; Ruff: All checks passed! | - |
| TC-N-26 | NFR-05, FR-20 | Her biri 403; hiçbir hesap oluşmaz veya değişmez | **Pass** | 1 test fonksiyonu, 3 örnek: 3 geçti | - |
| TC-N-27 | NFR-05, FR-02, FR-20, AC-01.4, V-50 | Üçü de aynı 401 gövdesi "E-posta veya şifre hatalı"; üçünde de bcrypt doğrulaması bir kez çalışır (aynı kod yolu, zamanlama farkı yok); o… | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |

## Önceki koşular ve yeniden test

Aşağıdaki satırlar aynı sürümün önceki commit'lerinde yürütüldü; son koşunun (`aa14c2c`) sonucu yukarıdaki tablolardadır (yeniden test).

| TC ID | Commit | Durum | Gerçek sonuç | Bug ID | Kanıt |
|---|---|---|---|---|---|
| TC-S-16 | `eae05ea` | **Fail** | eae05ea: '+ Su' ve fotoğraf düğmesi 360×640'ta kaydırmadan görünür, ancak düğme adı SRS'teki 'Fotoğrafı Tara' değil 'Fotoğrafla Besin Ekle' | BUG-009 (#23) | `05_Dynamic_Testing/TC-S_Manuel/tc_s_16_bugun_360x640_BUG-009_duzeltme_oncesi_eae05ea.png` |

## Kaynaklar – AI test seti görselleri (ai_50)

Set `02_Test_Planning/Test_Data/ai_50/` (50 fotoğraf); dosya başına kaynak ve lisans `etiketler.csv` ve `kaynaklar.txt` dosyalarındadır.

| Dosya | Yazar | Lisans | Kaynak |
|---|---|---|---|
| hamsi_tava_01.jpg | Wiki leylek | CC BY 4.0 | https://commons.wikimedia.org/wiki/File:Pan-fried_anchovies_(Hamsi_Tava)_in_Turkey.jpg |
| hamsi_tava_02.jpg | E4024 | CC BY-SA 4.0 | https://commons.wikimedia.org/wiki/File:Hamsi_tava.jpg |
| pirinc_pilavi_01.jpg | Maderibeyza | CC BY-SA 3.0 | https://commons.wikimedia.org/wiki/File:Pilav.JPG |
| su_boregi_01.jpg | Samizambak | CC BY-SA 4.0 | https://commons.wikimedia.org/wiki/File:Su_b%C3%B6re%C4%9Fi_2025.jpg |

- Diğer 46 fotoğraf Pexels'tendir; lisans: Pexels License (https://www.pexels.com/license/). Her fotoğrafın Pexels sayfası `etiketler.csv` `kaynak_url` sütunundadır.

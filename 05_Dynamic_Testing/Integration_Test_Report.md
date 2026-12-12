# FitDenge – Entegrasyon Testi Raporu (Integration Test Report)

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

- `tests/integration/` altındaki pytest örnekleri: **590 geçti, 0 kaldı, 0 atlandı** (toplam süre 349.5 sn).
- Test_Design TC-I sonuçları (yürütme kaydı): Pass 66, Fail 0, Blocked 0, Not Run 0 – toplam 66.
- Bir TC, "Planlanan test" sütunundaki tüm pytest testleri (parametreli örnekleriyle) geçtiyse Pass sayılır (build_yurutme_kaydi.py).
- Başarısız test: yok.

## Kapsam (NFR-10, TC-N-24)

Statement 3589/3589 = **%100,00** (hedef ≥ %80); branch 473/474 = **%99,79** (hedef ≥ %70). Ölçüm tüm otomatik testlerin tek koşusundan (unit + integration + system + NFR) alınmıştır; HTML rapor `05_Dynamic_Testing/Coverage_Report/html/index.html`.

| Paket | Statement % | Branch % |
|---|---|---|
| . | 100.00 | 87.50 |
| api | 100.00 | 100.00 |
| core | 100.00 | 100.00 |
| models | 100.00 | 100.00 |
| services | 100.00 | 100.00 |

## TC-I sonuçları

| TC ID | İzlenen ID | Beklenen (özet) | Durum | Gerçek sonuç | Bug ID |
|---|---|---|---|---|---|
| TC-I-01 | FR-01, AC-01.1, NFR-04, V-19 | 2xx; hesap oluşur; şifre hash'li saklanır; oturum açılır ve rolün ana sayfası döner (Kullanıcı → Bugün) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-02 | FR-01, FR-09, V-06 | 2xx; hesap ve PENDING başvuru oluşur | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-03 | FR-01, NFR-06 | R-400 (alan: e-posta) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-04 | FR-01, NFR-06 | R-400 (alan: e-posta) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-05 | FR-01, AC-01.2, V-16 | Kayıt oluşmaz; "Bu e-posta zaten kayıtlı" (iki girdi için de) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-06 | FR-01, NFR-06 | R-400 (alan: şifre) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-07 | FR-01, NFR-06 | R-400 (alan: şifre) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-08 | FR-01, NFR-06 | R-400 (alan: şifre) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-09 | FR-01, NFR-06 | R-400 (alan: şifre) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-10 | FR-01, NFR-06, V-07 | R-400 (alan: boy) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-11 | FR-01, NFR-06 | R-400 (alan: kilo) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-12 | FR-01, NFR-05, NFR-06 | R-400 (alan: rol); admin hesabı oluşmaz | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-13 | FR-01, NFR-06, V-18 | R-400 (alan: KVKK onayı) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-14 | FR-01, FR-09, V-06, V-18 | R-400 (alan: KVKK onayı); başvuru oluşmaz | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-15 | BR-01, FR-09, V-06 | Ret; "18 yaşından küçükler kayıt olamaz"; başvuru oluşmaz | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-16 | FR-03, AC-02.4 | Arama yapılmaz; "En az 2 karakter girin" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-17 | FR-03, AC-02.1 | "Pirinç pilavı" sonuçta | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-18 | FR-03, UC-01 2a | "Sonuç bulunamadı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-19 | BR-04, FR-12 | 2xx; ACTIVE | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-20 | BR-04, FR-11, FR-12 | 2xx; ACTIVE; kontenjan dolu görünür | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-21 | BR-04, FR-12, AC-08.2 | 409; "Kontenjan dolu"; aktif sayısı 20 kalır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-22 | BR-08, FR-05, FR-06, FR-07 | Her uç noktada R-400; kayıt yok | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-23 | BR-08, FR-05 | Ret; kayıt değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-24 | BR-02, FR-12, SRS 6.1 | 404; abonelik ve oda oluşmaz | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-25 | BR-04, FR-12, SRS 6.1 | 409; "Kontenjan dolu"; abonelik yok | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-26 | BR-03, FR-12, SRS 6.1 | 409; ikinci abonelik oluşmaz | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-27 | BR-03, AC-08.3, SRS 6.1, V-15 | 409; "Aynı anda tek diyetisyen aboneliğiniz olabilir" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-28 | BR-02, FR-12, FR-13, AC-08.1, V-02 | 2xx; ACTIVE; bitiş = başlangıç + 30 gün; özel oda oluşur; aktif sayı 13 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-29 | BR-03, AC-08.4, V-15 | 2xx; ikinci ACTIVE; iki ayrı oda | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-30 | FR-04, NFR-06, SRS 6.2, V-10 | 400; mock servis hiç çağrılmaz | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-31 | FR-04, SRS 6.2, V-09, V-10 | 413; mock servis hiç çağrılmaz | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-32 | FR-04, NFR-02, V-05, AC-03.4 | İstek ≤ 10 sn'de sonlanır; 504; zaman aşımı mesajı ve metinle arama önerisi; kayıt yok | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-33 | FR-04, NFR-09, V-05 | 503; anlaşılır mesaj; kayıt yok | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-34 | BR-11, AC-03.3, SRS 6.2 | "Besin tanınamadı"; metinle arama yönlendirmesi; kayıt yok | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-35 | FR-04, BR-11, AC-03.1 | 2 aday skorlarıyla listelenir; öğün kaydı oluşmaz (onay beklenir) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-36 | FR-04, FR-03, AC-03.2 | Kayıt FR-03 hesabıyla oluşur | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-37 | BR-13, NFR-05, FR-15, AC-09.5, UC-05 6a | 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-38 | BR-13, NFR-05 | 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-39 | BR-13, AC-09.4 | 403; uzman kayıtları göremez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-40 | BR-13, FR-15, AC-09.2, V-08 | Her iki tarih döner; salt okunur (PUT/DELETE 403) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-41 | BR-13, FR-15, UC-05 6b, V-08 | O kayıt dönmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-59 | FR-20, FR-01, NFR-04, V-49, V-16 | 201; e-posta küçük harfle saklanır (V-16); KVKK rıza zamanı = admin'in beyan anı (Clock, T0); şifre bcrypt cost 12, yanıtta yok; hesap gi… | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-60 | FR-20, FR-09, FR-11, BR-02, V-49 | 201; başvuru belgesiz APPROVED, karar veren = admin; uzman listesinde görünür; uzman giriş yapınca `/danisanlarim` | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-61 | FR-20, FR-01, BR-01, FR-09, AC-01.2, V-49 | 400 ve alanın yanında kayıtla aynı mesaj; kayıtlı e-postada 409 "Bu e-posta zaten kayıtlı"; hesap oluşmaz | **Pass** | 2 test fonksiyonu, 7 örnek: 7 geçti | - |
| TC-I-62 | FR-20, FR-01, BR-01, V-26, V-49 | 200 ve alanlar güncellenir; mevcut aboneliğin ücreti (750.00) değişmez; `role` 400; e-posta çakışması 409 alan hatası; yaş 400 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-63 | FR-20, NFR-04, V-50 | Kısa şifre 400; geçerli şifre 204, gövde boş; şifre yanıtta ve log'da yok; hedefin oturumları silinir; eski şifre 401, yeni şifre 200; bc… | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-64 | FR-20, BR-05, V-50 | 409 "Aktif aboneliği olan hesap silinemez"; hesap aktif kalır | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-65 | FR-20, FR-02, FR-11, AC-01.4, NFR-08, V-50 | 200, hesap pasif; abonelik kaydı korunur; açık oturum 401; giriş 401 "E-posta veya şifre hatalı"; ikinci silme, düzenleme ve şifre atama … | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-66 | FR-20, NFR-05, V-50 | Kendini silme 409 "Kendi hesabınızı silemezsiniz"; admin hesabı ve olmayan kimlik 404 "Kullanıcı bulunamadı"; eşleşme yoksa boş liste | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-42 | FR-12, BR-06, AC-10.1 | CANCELLED; %100 iade kaydı; oda salt okunur | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-43 | FR-12, AC-10.3, V-11 | 409; kayıtlar (durum, iade) değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-44 | FR-12, BR-05, V-11 | 409; kayıtlar değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-45 | FR-12, SRS 6.3 | Yeni abonelik kaydı ACTIVE; eski kayıt CANCELLED kalır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-46 | BR-05, FR-13, FR-15, AC-09.4, V-11 | Gönderilmez, 409; "Abonelik sona erdi" uyarısı | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-47 | BR-05, FR-14, V-11 | Ret, 409; program değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-48 | FR-09, BR-02, AC-06.1 | PENDING; "Başvurunuz incelemede"; uzman listede yok | **Pass** | 2 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-49 | FR-10, BR-02, AC-07.1 | APPROVED; "Onaylı Uzman" rozeti; uzman listede | **Pass** | 2 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-I-50 | FR-10, UC-03 4a, V-04 | REJECTED; uzman gerekçeyi ve ret + 7 gün tarihini görür | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-51 | FR-09, UI-02, V-04 | "Başvuru durumu" ekranı; uzman sayfaları (ör. Danışanlarım) 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-52 | FR-09, UI-02, V-04 | "Başvuru durumu" ekranında gerekçe ve yeniden başvuru tarihi; uzman sayfaları 403 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-53 | FR-16, NFR-05 | 403; durum değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-54 | NFR-06, FR-17, FR-19, FR-13 | Kaydedilir ama işlenmeden (kaçışlı) gösterilir; script çalışmaz | **Pass** | 2 test fonksiyonu, 3 örnek: 3 geçti | - |
| TC-I-55 | NFR-06, NFR-09, FR-03, FR-01 | Arama normal sonuç/"Sonuç bulunamadı"; kayıt R-400; tablo ve veri sağlam; 500 yok | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-56 | FR-19, AC-11.3, V-45 | Kullanıcı başına en fazla 1 beğeni; sayı 2 olmaz | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-57 | BR-04, NFR-08, UC-04 5b | Yalnızca biri 2xx, diğeri 409; aktif sayı 20'yi aşmaz | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-I-58 | NFR-06, FR-04, FR-09, FR-17, BR-09 | Ret (içerik kontrolü); servis çağrılmaz; dosya saklanmaz | **Pass** | 4 test fonksiyonu, 8 örnek: 8 geçti | - |

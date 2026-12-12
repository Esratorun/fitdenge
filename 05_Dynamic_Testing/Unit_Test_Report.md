# FitDenge – Birim Testi Raporu (Unit Test Report)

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

- `tests/unit/` altındaki pytest örnekleri: **390 geçti, 0 kaldı, 1 atlandı** (toplam süre 16.4 sn).
- Test_Design TC-U sonuçları (yürütme kaydı): Pass 116, Fail 0, Blocked 0, Not Run 0 – toplam 116.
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

## TC-U sonuçları

| TC ID | İzlenen ID | Beklenen (özet) | Durum | Gerçek sonuç | Bug ID |
|---|---|---|---|---|---|
| TC-U-01 | BR-09, FR-09 | Belge doğrulaması geçer | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-02 | BR-09, FR-09, NFR-06 | Ret; alan hatası (belge türü) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-03 | BR-09, FR-09, NFR-06 | Ret; alan hatası (belge türü) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-04 | BR-10, FR-17 | Geçerli | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-05 | BR-10, FR-17, NFR-06 | Boş sayılır; ret | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-06 | BR-10, FR-17, NFR-06 | Boş sayılır; ret | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-07 | BR-10, FR-19 | Geçerli | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-08 | BR-10, FR-19, NFR-06 | Boş sayılır; ret | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-09 | BR-12, FR-03, AC-02.1 | 260.0 kcal, P 5.4 g, K 56.0 g, Y 0.6 g | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-10 | BR-12, FR-07, AC-05.1 | 280 kcal (8.0 × 70 × 0.5) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-11 | BR-12, FR-07 | 113 kcal (half-up; banker's rounding 112 verirdi) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-12 | BR-12, FR-07 | 74 kcal; ara hesap Decimal, saat = dk/60 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-13 | BR-12, FR-07 | Her tür için 60 kg × 60 dk sonucu MET × 60 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-14 | BR-12, FR-08, AC-05.2 | Net 1520 kcal | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-15 | BR-12, FR-08 | Net −300 kcal (negatif net geçerli) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-16 | BR-12, NFR-10 | Kalori/makro/para yolunda float yok; Decimal kullanılır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-17 | BR-01, FR-01 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-18 | BR-01, FR-01 | Kabul (18 yaş doldu) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-19 | BR-01, FR-01, AC-01.3 | Ret; "18 yaşından küçükler kayıt olamaz" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-20 | FR-01, NFR-06 | 7 ret, 8 kabul, 64 kabul, 65 ret | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-21 | FR-01, NFR-06, V-13 | 99 ret, 100 kabul, 250 kabul, 251 ret | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-22 | FR-01, NFR-06, V-13 | 29 ret, 30 kabul, 300 kabul, 301 ret | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-111 | FR-01, NFR-06, V-13, V-07 | Ret; 400 (alan: boy) | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-112 | FR-01, NFR-06, V-13 | 70.5 kabul; 29.9 ret; 300.1 ret; 70.55 ret (en fazla bir ondalık) | **Pass** | 1 test fonksiyonu, 8 örnek: 8 geçti | - |
| TC-U-113 | FR-01, NFR-06, V-17, V-07 | 0 ret, 1 kabul, 100 kabul, 101 ret; kabul edilen değer kırpılmış saklanır | **Pass** | 1 test fonksiyonu, 8 örnek: 8 geçti | - |
| TC-U-23 | FR-03, NFR-06, V-14 | Ret; "Miktar 1-2000 g arasında olmalı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-24 | FR-03, BR-12, V-14 | Kabul; hesap yapılır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-25 | FR-03, V-14 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-26 | FR-03, V-14 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-27 | FR-03, V-14 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-28 | FR-03, AC-02.3, V-14 | Ret; "Miktar 1-2000 g arasında olmalı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-29 | FR-06, AC-04.3 | Ret; "Su hedefi 500-5000 ml arasında olmalı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-30 | FR-06 | Kabul | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-31 | FR-06, NFR-06 | Ret; "Su hedefi 500-5000 ml arasında olmalı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-32 | FR-06, NFR-06 | Ret (alan: bardak boyutu) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-33 | FR-06 | Kabul | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-34 | FR-06, NFR-06 | Ret (alan: bardak boyutu) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-35 | FR-06 | Varsayılan 250 ml | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-36 | FR-06, AC-04.1, V-12 | İçilen 1500, ilerleme %75 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-37 | FR-06, V-12 | %100 gösterilir (üst sınır); 62.5 → %63 (half-up) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-38 | FR-07, NFR-06 | Ret; "Süre 1-600 dakika arasında olmalı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-39 | FR-07 | Kabul | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-40 | FR-07, AC-05.3 | Ret; "Süre 1-600 dakika arasında olmalı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-41 | FR-07, NFR-06, V-14 | Ret (alan: kalori) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-42 | FR-07, V-14 | Kabul | **Pass** | 1 test fonksiyonu, 4 örnek: 4 geçti | - |
| TC-U-43 | FR-07, NFR-06, V-14 | Ret (alan: kalori) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-44 | BR-06, FR-12, AC-10.1 | %100 iade = 750.00 TL; CANCELLED | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-45 | BR-06, V-01 | %100 iade = 750.00 TL | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-46 | BR-06, V-01, AC-10.2 | %0 iade = 0.00 TL; CANCELLED | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-47 | FR-12, FR-09 | İade 750.00 TL (başlangıç ücreti) | **Pass** | 2 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-48 | BR-08, AC-05.4, V-08 | Ret; "Gelecek tarihe kayıt girilemez" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-49 | BR-08, V-08 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-50 | BR-08, UC-01 5a, V-08 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-51 | BR-08, UC-01 5b, V-08, V-07 | Ret; 400 (alan: tarih) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-52 | BR-09, V-09 | Kabul | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-53 | BR-09, V-09 | Kabul | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-54 | BR-09, AC-06.2, V-09, V-10 | Ret; 413; "Dosya en fazla 5 MB olabilir" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-55 | BR-09, FR-09 | Ret (alan: belgeler) | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-56 | BR-09 | Kabul | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-57 | BR-09 | Kabul | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-110 | FR-17, V-09, V-10 | 5.242.880 kabul; 5.242.881 ret, 413 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-58 | BR-09, FR-09 | Ret (alan: belgeler) | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-59 | BR-10, FR-17 | Ret | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-60 | BR-10, FR-17 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-61 | BR-10, AC-11.2 | Ret; "En fazla 500 karakter" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-62 | BR-10, FR-19 | Ret | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-63 | BR-10, FR-19 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-64 | BR-10, FR-19 | Ret (alan: yorum) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-65 | BR-11, FR-04 | Gösterilmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-66 | BR-11, FR-04 | Gösterilir | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-67 | BR-11, FR-04 | Gösterilir | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-68 | BR-11, AC-03.1 | 0.82 ve 0.55 skorlarıyla, yüksekten düşüğe; 0.20 yok | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-69 | FR-04 | En yüksek skorlu en fazla 3 aday | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-70 | BR-11, V-03 | Yalnızca 0.50 skorlu aday listelenir | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-71 | BR-11, V-03 | "Besin tanınamadı" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-72 | FR-04, V-09 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-73 | FR-04, V-09 | Kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-74 | FR-04, NFR-06, V-09, V-10 | Ret; 413; servis çağrılmaz | **Pass** | 2 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-75 | FR-13, UC-05 7a | Ret | **Pass** | 1 test fonksiyonu, 3 örnek: 3 geçti | - |
| TC-U-76 | FR-13 | Kabul | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-77 | FR-13, UC-05 7a | Ret | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-78 | FR-09, NFR-06 | Ret (alan: özgeçmiş) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-79 | FR-09 | Kabul | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-80 | FR-09, NFR-06 | Ret (alan: özgeçmiş) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-81 | FR-09, NFR-06 | Ret (alan: ücret) | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-82 | FR-09 | Kabul | **Pass** | 1 test fonksiyonu, 5 örnek: 5 geçti | - |
| TC-U-83 | FR-09, NFR-06 | Ret (alan: ücret) | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-84 | FR-10, AC-07.2 | Ret işlenmez; "Gerekçe en az 10 karakter olmalı" | **Pass** | 2 test fonksiyonu, 10 örnek: 10 geçti | - |
| TC-U-85 | FR-10 | Ret işlenmez; "Gerekçe en az 10 karakter olmalı" | **Pass** | 2 test fonksiyonu, 10 örnek: 10 geçti | - |
| TC-U-86 | FR-10 | Başvuru REJECTED olur | **Pass** | 2 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-87 | BR-07, V-11 | Ret, 409; başvuru oluşmaz | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-88 | BR-07, SRS 6.3, V-11 | Ret, 409 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-89 | BR-07, UC-03 2b, V-11 | Ret, 409; hak bitti nedeni | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-90 | BR-07, AC-06.3, V-08, V-11 | Ret, 409; yeniden başvuru tarihi 08.12.2026 gösterilir | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-91 | BR-07, V-08, V-11 | Ret, 409 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-92 | BR-07, V-08 | Yeni PENDING başvuru | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-93 | BR-07 | Yeni PENDING başvuru | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-114 | FR-20, V-49 | Yalnızca eşleşen Danışan/Diyetisyen/Spor Koçu hesapları; admin listede yok; joker karakterler eşleşme üretmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-115 | FR-20, V-43 | 20 / 20 / 5; tekrar ve atlama yok; son sayfada `nextBefore` boş | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-116 | FR-20, FR-01, BR-01, FR-09, NFR-06, V-49 | Kayıtla aynı alan mesajları; `role` ve `password` "Bu alan kabul edilmiyor."; sınırlar kabul, ad/e-posta kırpılır, e-posta küçük harfe; u… | **Pass** | 2 test fonksiyonu, 7 örnek: 7 geçti | - |
| TC-U-94 | BR-05, FR-12, V-02 | EXPIRED | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-95 | BR-05, V-02 | ACTIVE kalır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-96 | FR-10, SRS 6.3, V-11 | Ret, 409; durum APPROVED kalır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-97 | FR-10, SRS 6.3, V-11 | Ret, 409; durum REJECTED kalır | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-98 | FR-16, SRS 6.3 | TAMAMLANDI | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-99 | FR-16, BR-08, V-08 | ATLANDI | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-100 | FR-16, SRS 6.3 | Her iki geçiş kabul | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-101 | FR-16, BR-08, V-08 | Ret, 400; durum değişmez | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-102 | FR-16, BR-08 | Ret; "Gelecek tarihe kayıt girilemez" | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-103 | FR-16, SRS 6.3, V-11 | Ret, 409; durum değişmez | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |
| TC-U-104 | FR-16, V-12 | Uyum yüzdesi %67 (66.67 → tam sayıya half-up) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-105 | BR-12 | 4.1 (half-up); float ile 4.0 çıkardı | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-106 | BR-12 | 0.5 | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-107 | BR-08, FR-08, AS-05 | Gün değişimi İstanbul saatine göre; UTC tarihine göre değil (ör. 08.12 00:30 TR = 07.12 21:30 UTC → bugün 08.12) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-108 | BR-01, AS-05 | Doğum 08.12.2008 kabul edilir (İstanbul tarihi esas) | **Pass** | 1 test fonksiyonu, 1 örnek: 1 geçti | - |
| TC-U-109 | BR-06, AS-05, V-01 | Süre farkı mutlak zamandan hesaplanır; 72:00 sınırı kaymaz | **Pass** | 1 test fonksiyonu, 2 örnek: 2 geçti | - |

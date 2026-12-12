# FitDenge – Test ID listesi

Bu dosya `build_test_id_list.py` ile `Test_Design.md`'den üretilir; elle düzenlenmez.
Aynı ID'ler `Test_Cases.xlsx` içinde aynen kullanılır.

## Seviye bazında sayılar

| Seviye | Önek | Pozitif (+) | Negatif (−) | Karma (+/−) | Toplam |
|---|---|---|---|---|---|
| Unit | TC-U | 58 | 52 | 10 | 120 |
| Integration | TC-I | 19 | 48 | 5 | 72 |
| System | TC-S | 13 | 4 | 3 | 20 |
| Fonksiyonel olmayan | TC-N | 11 | 18 | 0 | 29 |
| UAT senaryosu | TC-A | 7 | 1 | 0 | 8 |
| **Toplam** | | | | | **249** |

## Unit (TC-U)

| Test ID | Girdi / koşul | +/− | İzlenen ID | Test_Design bölümü |
|---|---|---|---|---|
| TC-U-01 | 1 MB PDF, 1 MB JPG, 1 MB PNG (her biri ayrı) | + | BR-09, FR-09 | 1.2 BR-09 belge türü |
| TC-U-02 | 1 MB DOCX | − | BR-09, FR-09, NFR-06 | 1.2 BR-09 belge türü |
| TC-U-03 | 1 MB GIF | − | BR-09, FR-09, NFR-06 | 1.2 BR-09 belge türü |
| TC-U-04 | Gönderi metni 120 karakter | + | BR-10, FR-17 | 1.3 BR-10 metin uzunlukları ve "yalnızca boşluk" |
| TC-U-05 | Gönderi metni "     " (yalnızca boşluk) | − | BR-10, FR-17, NFR-06 | 1.3 BR-10 metin uzunlukları ve "yalnızca boşluk" |
| TC-U-06 | Gönderi metni yalnızca sekme/satır sonu | − | BR-10, FR-17, NFR-06 | 1.3 BR-10 metin uzunlukları ve "yalnızca boşluk" |
| TC-U-07 | Yorum 50 karakter | + | BR-10, FR-19 | 1.3 BR-10 metin uzunlukları ve "yalnızca boşluk" |
| TC-U-08 | Yorum "   " (yalnızca boşluk) | − | BR-10, FR-19, NFR-06 | 1.3 BR-10 metin uzunlukları ve "yalnızca boşluk" |
| TC-U-09 | Pirinç pilavı 100 g: 130 kcal, P 2.7, K 28.0, Y 0.3; miktar 200 g | + | BR-12, FR-03, AC-02.1 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-10 | Koşu (MET 8.0), kilo 70 kg, 30 dk | + | BR-12, FR-07, AC-05.1 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-11 | Fitness (MET 5.0), kilo 45 kg, 30 dk → 112.5 | + | BR-12, FR-07 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-12 | Bisiklet (MET 6.8), 65 kg, 10 dk → 73.666… | + | BR-12, FR-07 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-13 | Ek A MET tablosu: yürüyüş 3.5, koşu 8.0, bisiklet 6.8, fitness 5.0, yüzme 6.0, diğer 4.0 | + | BR-12, FR-07 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-14 | Alınan 1800, yakılan 280 | + | BR-12, FR-08, AC-05.2 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-15 | Alınan 0, yakılan 300 | + | BR-12, FR-08 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-16 | Hesap modülü kaynak kodunda `float` kullanımı (statik kontrol) | + | BR-12, NFR-10 | 1.4 BR-12 hesaplama (EP + beklenen değer) |
| TC-U-17 | Doğum 07.12.2008 (18. doğum günü dün) | + | BR-01, FR-01 | 2.1 BR-01 yaş (T0 = 08.12.2026) |
| TC-U-18 | Doğum 08.12.2008 (18. doğum günü bugün) | + | BR-01, FR-01 | 2.1 BR-01 yaş (T0 = 08.12.2026) |
| TC-U-19 | Doğum 09.12.2008 (18. doğum günü yarın) | − | BR-01, FR-01, AC-01.3 | 2.1 BR-01 yaş (T0 = 08.12.2026) |
| TC-U-20 | Şifre uzunluğu 7 / 8 / 64 / 65 (harf+rakam) | +/− | FR-01, NFR-06 | 2.2 FR-01 ad soyad, şifre, boy ve kilo sınırları |
| TC-U-21 | Boy 99 / 100 / 250 / 251 cm | +/− | FR-01, NFR-06, V-13 | 2.2 FR-01 ad soyad, şifre, boy ve kilo sınırları |
| TC-U-22 | Kilo 29 / 30 / 300 / 301 kg | +/− | FR-01, NFR-06, V-13 | 2.2 FR-01 ad soyad, şifre, boy ve kilo sınırları |
| TC-U-111 | Boy 175.5 cm (ondalık) | − | FR-01, NFR-06, V-13, V-07 | 2.2 FR-01 ad soyad, şifre, boy ve kilo sınırları |
| TC-U-112 | Kilo 70.5 / 29.9 / 300.1 / 70.55 kg | +/− | FR-01, NFR-06, V-13 | 2.2 FR-01 ad soyad, şifre, boy ve kilo sınırları |
| TC-U-113 | Ad soyad kırpıldıktan sonra 0 / 1 / 100 / 101 karakter ("   ", "A", 100 harf, 101 harf; baş/son boşluklu " Ayşe Deneme ") | +/− | FR-01, NFR-06, V-17, V-07 | 2.2 FR-01 ad soyad, şifre, boy ve kilo sınırları |
| TC-U-23 | Miktar 0 g | − | FR-03, NFR-06, V-14 | 2.3 FR-03 arama ve miktar |
| TC-U-24 | Miktar 1 g | + | FR-03, BR-12, V-14 | 2.3 FR-03 arama ve miktar |
| TC-U-25 | Miktar 2 g | + | FR-03, V-14 | 2.3 FR-03 arama ve miktar |
| TC-U-26 | Miktar 1999 g | + | FR-03, V-14 | 2.3 FR-03 arama ve miktar |
| TC-U-27 | Miktar 2000 g | + | FR-03, V-14 | 2.3 FR-03 arama ve miktar |
| TC-U-28 | Miktar 2001 g | − | FR-03, AC-02.3, V-14 | 2.3 FR-03 arama ve miktar |
| TC-U-29 | Su hedefi 499 ml | − | FR-06, AC-04.3 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-30 | Su hedefi 500 / 501 / 4999 / 5000 ml | + | FR-06 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-31 | Su hedefi 5001 ml | − | FR-06, NFR-06 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-32 | Bardak 99 ml | − | FR-06, NFR-06 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-33 | Bardak 100 / 101 / 999 / 1000 ml | + | FR-06 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-34 | Bardak 1001 ml | − | FR-06, NFR-06 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-35 | Bardak boyutu belirtilmemiş | + | FR-06 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-36 | Hedef 2000, içilen 1250, +1 bardak 250 | + | FR-06, AC-04.1, V-12 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-37 | Hedef 2000, içilen 2250; hedef 2000, içilen 1250 | + | FR-06, V-12 | 2.4 FR-06 su hedefi ve bardak boyutu |
| TC-U-38 | Süre 0 dk | − | FR-07, NFR-06 | 2.5 FR-07 egzersiz süresi ve kalori |
| TC-U-39 | Süre 1 / 2 / 599 / 600 dk | + | FR-07 | 2.5 FR-07 egzersiz süresi ve kalori |
| TC-U-40 | Süre 601 dk | − | FR-07, AC-05.3 | 2.5 FR-07 egzersiz süresi ve kalori |
| TC-U-41 | Kalori −1 kcal | − | FR-07, NFR-06, V-14 | 2.5 FR-07 egzersiz süresi ve kalori |
| TC-U-42 | Kalori 0 / 1 / 2999 / 3000 kcal | + | FR-07, V-14 | 2.5 FR-07 egzersiz süresi ve kalori |
| TC-U-43 | Kalori 3001 kcal | − | FR-07, NFR-06, V-14 | 2.5 FR-07 egzersiz süresi ve kalori |
| TC-U-44 | İptal anı S + 71:59 | + | BR-06, FR-12, AC-10.1 | 2.7 BR-06 iade (başlangıç S = 01.12.2026 10:00, ücret 750 TL) |
| TC-U-45 | İptal anı S + 72:00 | + | BR-06, V-01 | 2.7 BR-06 iade (başlangıç S = 01.12.2026 10:00, ücret 750 TL) |
| TC-U-46 | İptal anı S + 72:01 | + | BR-06, V-01, AC-10.2 | 2.7 BR-06 iade (başlangıç S = 01.12.2026 10:00, ücret 750 TL) |
| TC-U-47 | Uzman ücreti sonradan 900 TL yapıldı; S + 10 saatte iptal | + | FR-12, FR-09 | 2.7 BR-06 iade (başlangıç S = 01.12.2026 10:00, ücret 750 TL) |
| TC-U-48 | Kayıt tarihi 09.12.2026 (bugün+1) | − | BR-08, AC-05.4, V-08 | 2.8 BR-08 takip kaydı tarihi (bugün = 08.12.2026) |
| TC-U-49 | Kayıt tarihi 08.12.2026 (bugün) | + | BR-08, V-08 | 2.8 BR-08 takip kaydı tarihi (bugün = 08.12.2026) |
| TC-U-50 | Kayıt tarihi 01.12.2026 (bugün−7) | + | BR-08, UC-01 5a, V-08 | 2.8 BR-08 takip kaydı tarihi (bugün = 08.12.2026) |
| TC-U-51 | Kayıt tarihi 30.11.2026 (bugün−8) | − | BR-08, UC-01 5b, V-08, V-07 | 2.8 BR-08 takip kaydı tarihi (bugün = 08.12.2026) |
| TC-U-52 | Belge 5.242.879 bayt (5 MB − 1 bayt, PDF) | + | BR-09, V-09 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-53 | Belge 5.242.880 bayt (tam 5 MB) | + | BR-09, V-09 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-54 | Belge 5.242.881 bayt (5 MB + 1 bayt) | − | BR-09, AC-06.2, V-09, V-10 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-55 | Belge sayısı 0 | − | BR-09, FR-09 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-56 | Belge sayısı 1 | + | BR-09 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-57 | Belge sayısı 3 | + | BR-09 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-110 | Gönderi görseli 5.242.880 / 5.242.881 bayt JPG | +/− | FR-17, V-09, V-10 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-58 | Belge sayısı 4 | − | BR-09, FR-09 | 2.9 BR-09 belge boyutu ve sayısı |
| TC-U-59 | Gönderi 0 karakter | − | BR-10, FR-17 | 2.10 BR-10 gönderi ve yorum uzunluğu |
| TC-U-60 | Gönderi 1 / 500 karakter | + | BR-10, FR-17 | 2.10 BR-10 gönderi ve yorum uzunluğu |
| TC-U-61 | Gönderi 501 karakter | − | BR-10, AC-11.2 | 2.10 BR-10 gönderi ve yorum uzunluğu |
| TC-U-62 | Yorum 0 karakter | − | BR-10, FR-19 | 2.10 BR-10 gönderi ve yorum uzunluğu |
| TC-U-63 | Yorum 1 / 300 karakter | + | BR-10, FR-19 | 2.10 BR-10 gönderi ve yorum uzunluğu |
| TC-U-64 | Yorum 301 karakter | − | BR-10, FR-19 | 2.10 BR-10 gönderi ve yorum uzunluğu |
| TC-U-65 | Aday skoru 0.39 | − | BR-11, FR-04 | 2.11 BR-11 güven skoru eşiği |
| TC-U-66 | Aday skoru 0.40 | + | BR-11, FR-04 | 2.11 BR-11 güven skoru eşiği |
| TC-U-67 | Aday skoru 0.41 | + | BR-11, FR-04 | 2.11 BR-11 güven skoru eşiği |
| TC-U-68 | Skorlar 0.82, 0.55, 0.20 | + | BR-11, AC-03.1 | 2.11 BR-11 güven skoru eşiği |
| TC-U-69 | Eşiği geçen 5 aday | + | FR-04 | 2.11 BR-11 güven skoru eşiği |
| TC-U-70 | 0.90 skorlu aday besin veritabanında eşlenemiyor, 0.50 skorlu eşleniyor | + | BR-11, V-03 | 2.11 BR-11 güven skoru eşiği |
| TC-U-71 | Tek aday 0.90, veritabanında eşlenemiyor | − | BR-11, V-03 | 2.11 BR-11 güven skoru eşiği |
| TC-U-72 | JPG 10.485.759 bayt (10 MB − 1 bayt) | + | FR-04, V-09 | 2.12 FR-04 fotoğraf boyutu (10 MB) |
| TC-U-73 | JPG 10.485.760 bayt (tam 10 MB) | + | FR-04, V-09 | 2.12 FR-04 fotoğraf boyutu (10 MB) |
| TC-U-74 | JPG 10.485.761 bayt (10 MB + 1 bayt) | − | FR-04, NFR-06, V-09, V-10 | 2.12 FR-04 fotoğraf boyutu (10 MB) |
| TC-U-75 | Mesaj 0 karakter | − | FR-13, UC-05 7a | 2.13 FR-13 mesaj uzunluğu |
| TC-U-76 | Mesaj 1 / 1000 karakter | + | FR-13 | 2.13 FR-13 mesaj uzunluğu |
| TC-U-77 | Mesaj 1001 karakter | − | FR-13, UC-05 7a | 2.13 FR-13 mesaj uzunluğu |
| TC-U-78 | Özgeçmiş 49 karakter | − | FR-09, NFR-06 | 2.14 FR-09 özgeçmiş ve aylık ücret |
| TC-U-79 | Özgeçmiş 50 / 1000 karakter | + | FR-09 | 2.14 FR-09 özgeçmiş ve aylık ücret |
| TC-U-80 | Özgeçmiş 1001 karakter | − | FR-09, NFR-06 | 2.14 FR-09 özgeçmiş ve aylık ücret |
| TC-U-81 | Ücret 99 TL | − | FR-09, NFR-06 | 2.14 FR-09 özgeçmiş ve aylık ücret |
| TC-U-82 | Ücret 100 / 10000 TL | + | FR-09 | 2.14 FR-09 özgeçmiş ve aylık ücret |
| TC-U-83 | Ücret 10001 TL | − | FR-09, NFR-06 | 2.14 FR-09 özgeçmiş ve aylık ücret |
| TC-U-84 | Gerekçe boş | − | FR-10, AC-07.2 | 2.15 FR-10 ret gerekçesi |
| TC-U-85 | Gerekçe 9 karakter | − | FR-10 | 2.15 FR-10 ret gerekçesi |
| TC-U-86 | Gerekçe 10 karakter | + | FR-10 | 2.15 FR-10 ret gerekçesi |
| TC-U-87 | R1: PENDING başvuru varken yeni başvuru | − | BR-07, V-11 | 3.3 BR-07 – yeniden başvuru |
| TC-U-88 | R2: Başvurusu APPROVED olan hesap yeniden başvurur | − | BR-07, SRS 6.3, V-11 | 3.3 BR-07 – yeniden başvuru |
| TC-U-89 | R3: 3 başvurusu yapılmış (son REJECTED, 10 gün önce) | − | BR-07, UC-03 2b, V-11 | 3.3 BR-07 – yeniden başvuru |
| TC-U-90 | R4: 1 ret (01.12.2026 15:00), deneme 04.12.2026 | − | BR-07, AC-06.3, V-08, V-11 | 3.3 BR-07 – yeniden başvuru |
| TC-U-91 | R4 sınırı: ret 01.12.2026 15:00, deneme 07.12.2026 23:59 (6. takvim günü) | − | BR-07, V-08, V-11 | 3.3 BR-07 – yeniden başvuru |
| TC-U-92 | R5 sınırı: ret 01.12.2026 15:00, deneme 08.12.2026 00:00 (7. takvim günü), 1 ret | + | BR-07, V-08 | 3.3 BR-07 – yeniden başvuru |
| TC-U-93 | R5: 2 ret, son ret + 10 gün (3. başvuru) | + | BR-07 | 3.3 BR-07 – yeniden başvuru |
| TC-U-114 | Arama (ad veya e-posta, büyük/küçük harf duyarsız; "%" ve "_" düz metin), rol ve durum (ACTIVE/PASSIVE) filtresi; admin hesabı | +/− | FR-20, V-49 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-U-115 | 45 hesap; sayfa başına 20, imleç `before=<son id>` | + | FR-20, V-43 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-U-116 | Düzenleme gövdesi: ad yalnız boşluk, geçersiz e-posta, 18. yaş günü yarın, boy 251 / kilo 29.9, `role` veya `password` alanı; sınır değerler (bugün 18, boy 100, kilo 300) | +/− | FR-20, FR-01, BR-01, FR-09, NFR-06, V-49 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-U-120 | Arama anahtarı: "İREM", "IREM", "ırem", "ÖZGE Şahin", "ÇAĞLA Ü", boş metin, metin yok | + | FR-20, V-55 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-U-117 | Hücre biçimi: tarih 05.01.2026, UTC 07:05 zaman damgası, Decimal 260.0 / 0.5 / 1E+1, tam sayı, boş, metin; `;` ve `"` içeren besin adı; dosya adı | + | FR-21, BR-12, V-57, V-58 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-U-118 | Metin hücresi `=HYPERLINK(...)`, `+90 555`, `-2+3`, `@SUM(A1)`, `Elma`, `Su = hayat`, boş; öğün adı ve besin adı formülle başlayan satır | +/− | FR-21, NFR-06, V-59 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-U-119 | Aralık: ikisi boş; yalnızca başlangıç; yalnızca bitiş; aynı gün; 2020–2030; başlangıç 02.12 > bitiş 01.12 | +/− | FR-21, BR-08, V-56 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-U-94 | Zamanlayıcı, now = S + 30 gün (bitiş anı) | + | BR-05, FR-12, V-02 | 4.1 Abonelik |
| TC-U-95 | Zamanlayıcı, now = S + 30 gün − 1 sn | + | BR-05, V-02 | 4.1 Abonelik |
| TC-U-96 | APPROVED başvuruya reddet ve tekrar onayla | − | FR-10, SRS 6.3, V-11 | 4.2 Uzman başvurusu |
| TC-U-97 | REJECTED başvuruya doğrudan onayla | − | FR-10, SRS 6.3, V-11 | 4.2 Uzman başvurusu |
| TC-U-98 | BEKLİYOR madde (bugün) → TAMAMLANDI | + | FR-16, SRS 6.3 | 4.3 Program maddesi |
| TC-U-99 | BEKLİYOR madde (bugün−7) → ATLANDI | + | FR-16, BR-08, V-08 | 4.3 Program maddesi |
| TC-U-100 | TAMAMLANDI → ATLANDI ve geri (bugün−3) | + | FR-16, SRS 6.3 | 4.3 Program maddesi |
| TC-U-101 | Madde günü bugün−8, TAMAMLANDI işareti | − | FR-16, BR-08, V-08 | 4.3 Program maddesi |
| TC-U-102 | Madde günü bugün+1, TAMAMLANDI işareti | − | FR-16, BR-08 | 4.3 Program maddesi |
| TC-U-103 | TAMAMLANDI → BEKLİYOR | − | FR-16, SRS 6.3, V-11 | 4.3 Program maddesi |
| TC-U-104 | Gün: 3 madde, 2 TAMAMLANDI, 1 ATLANDI | + | FR-16, V-12 | 4.3 Program maddesi |
| TC-U-105 | 100 g değeri 8.1, miktar 50 g → 4.05 | − | BR-12 | 6. Error guessing (hata tahmini) |
| TC-U-106 | 100 g değeri 0.3, miktar 150 g → 0.45 | − | BR-12 | 6. Error guessing (hata tahmini) |
| TC-U-107 | Saat 23:59:59 → 00:00:00 (Europe/Istanbul) geçişinde "bugün" ve BR-08 | − | BR-08, FR-08, AS-05 | 6. Error guessing (hata tahmini) |
| TC-U-108 | BR-01 yaş hesabı 08.12 00:30 İstanbul (UTC'de hâlâ 07.12) | − | BR-01, AS-05 | 6. Error guessing (hata tahmini) |
| TC-U-109 | BR-06 hesabı: başlangıç ve iptal farklı saat dilimi gösterimiyle (UTC ve +03:00) gelir | − | BR-06, AS-05, V-01 | 6. Error guessing (hata tahmini) |

## Integration (TC-I)

| Test ID | Girdi / koşul | +/− | İzlenen ID | Test_Design bölümü |
|---|---|---|---|---|
| TC-I-01 | Taban kayıt (tüm alanlar geçerli sınıfta) | + | FR-01, AC-01.1, NFR-04, V-19 | 1.1 FR-01 kayıt alanları |
| TC-I-02 | Rol = Diyetisyen, Spor Koçu (uzman alanları geçerli) | + | FR-01, FR-09, V-06 | 1.1 FR-01 kayıt alanları |
| TC-I-03 | E-posta "ayse.ornek.com" | − | FR-01, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-04 | E-posta boş | − | FR-01, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-05 | "ali@ornek.com" ile kayıtlı hesap varken aynı e-posta; ayrıca yalnızca harf büyüklüğü farklı "Ali@ornek.com" | − | FR-01, AC-01.2, V-16 | 1.1 FR-01 kayıt alanları |
| TC-I-06 | Şifre "Denge26" (7 karakter) | − | FR-01, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-07 | Şifre 65 karakter (harf+rakam) | − | FR-01, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-08 | Şifre "DengeDenge" (rakam yok) | − | FR-01, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-09 | Şifre "12345678" (harf yok) | − | FR-01, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-10 | Boy "abc" | − | FR-01, NFR-06, V-07 | 1.1 FR-01 kayıt alanları |
| TC-I-11 | Kilo "abc" | − | FR-01, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-12 | Rol = "Admin" | − | FR-01, NFR-05, NFR-06 | 1.1 FR-01 kayıt alanları |
| TC-I-13 | KVKK kutusu işaretsiz | − | FR-01, NFR-06, V-18 | 1.1 FR-01 kayıt alanları |
| TC-I-14 | Uzman rolüyle KVKK kutusu işaretsiz | − | FR-01, FR-09, V-06, V-18 | 1.1 FR-01 kayıt alanları |
| TC-I-15 | Uzman rolüyle doğum 09.12.2008 | − | BR-01, FR-09, V-06 | 2.1 BR-01 yaş (T0 = 08.12.2026) |
| TC-I-16 | Arama "p" (1 karakter) | − | FR-03, AC-02.4 | 2.3 FR-03 arama ve miktar |
| TC-I-17 | Arama "pil" (3 karakter) | + | FR-03, AC-02.1 | 2.3 FR-03 arama ve miktar |
| TC-I-18 | Arama "zzzz" (eşleşme yok) | − | FR-03, UC-01 2a | 2.3 FR-03 arama ve miktar |
| TC-I-19 | Uzmanın 18 aktif danışanı var; yeni abonelik (19. olur) | + | BR-04, FR-12 | 2.6 BR-04 kontenjan (abonelik sonrası aktif danışan sayısı) |
| TC-I-20 | Uzmanın 19 aktif danışanı var; yeni abonelik (20. olur) | + | BR-04, FR-11, FR-12 | 2.6 BR-04 kontenjan (abonelik sonrası aktif danışan sayısı) |
| TC-I-21 | Uzmanın 20 aktif danışanı var; 21. abonelik denemesi | − | BR-04, FR-12, AC-08.2 | 2.6 BR-04 kontenjan (abonelik sonrası aktif danışan sayısı) |
| TC-I-22 | Öğün, su ve egzersiz uç noktalarına bugün−8 ve bugün+1 tarihli kayıt | − | BR-08, FR-05, FR-06, FR-07 | 2.8 BR-08 takip kaydı tarihi (bugün = 08.12.2026) |
| TC-I-23 | Bugün−8 tarihli mevcut öğün kaydını düzenleme/silme | − | BR-08, FR-05 | 2.8 BR-08 takip kaydı tarihi (bugün = 08.12.2026) |
| TC-I-24 | K1: PENDING (ve ayrıca REJECTED) uzmana abonelik isteği | − | BR-02, FR-12, SRS 6.1 | 3.1 SRS 6.1 – abonelik başlatma (BR-02, BR-03, BR-04) |
| TC-I-25 | K2: APPROVED uzman, 20 aktif danışan | − | BR-04, FR-12, SRS 6.1 | 3.1 SRS 6.1 – abonelik başlatma (BR-02, BR-03, BR-04) |
| TC-I-26 | K3: Danışanın bu uzmana ACTIVE aboneliği var | − | BR-03, FR-12, SRS 6.1 | 3.1 SRS 6.1 – abonelik başlatma (BR-02, BR-03, BR-04) |
| TC-I-27 | K4: Danışanın başka bir diyetisyene ACTIVE aboneliği var; ikinci diyetisyen | − | BR-03, AC-08.3, SRS 6.1, V-15 | 3.1 SRS 6.1 – abonelik başlatma (BR-02, BR-03, BR-04) |
| TC-I-28 | K5: Koşulların hepsi uygun (12 aktif danışanlı diyetisyen) | + | BR-02, FR-12, FR-13, AC-08.1, V-02 | 3.1 SRS 6.1 – abonelik başlatma (BR-02, BR-03, BR-04) |
| TC-I-29 | K5 türevi: diyetisyene ACTIVE abonelik varken spor koçuna abonelik | + | BR-03, AC-08.4, V-15 | 3.1 SRS 6.1 – abonelik başlatma (BR-02, BR-03, BR-04) |
| TC-I-30 | K1a: GIF dosyası | − | FR-04, NFR-06, SRS 6.2, V-10 | 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11) |
| TC-I-31 | K1b: 11 MB JPG | − | FR-04, SRS 6.2, V-09, V-10 | 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11) |
| TC-I-32 | K2: Mock servis 10 sn içinde yanıt vermez | − | FR-04, NFR-02, V-05, AC-03.4 | 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11) |
| TC-I-33 | K2 türevi: Mock servis hata döner / erişilemez | − | FR-04, NFR-09, V-05 | 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11) |
| TC-I-34 | K3: Tüm skorlar < 0.40 | − | BR-11, AC-03.3, SRS 6.2 | 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11) |
| TC-I-35 | K4: Skorlar 0.82, 0.55, 0.20 (2 MB JPG) | + | FR-04, BR-11, AC-03.1 | 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11) |
| TC-I-36 | K4 devamı: aday seçilip 250 g onaylanır | + | FR-04, FR-03, AC-03.2 | 3.2 SRS 6.2 – fotoğraftan tanıma (FR-04, BR-11) |
| TC-I-37 | R1: Uzman, danışanı olmayan kullanıcının ID'siyle kayıt ister | − | BR-13, NFR-05, FR-15, AC-09.5, UC-05 6a | 3.4 BR-13 – uzmanın danışan kayıtlarına erişimi |
| TC-I-38 | R2: Abonelik CANCELLED | − | BR-13, NFR-05 | 3.4 BR-13 – uzmanın danışan kayıtlarına erişimi |
| TC-I-39 | R3: Abonelik EXPIRED | − | BR-13, AC-09.4 | 3.4 BR-13 – uzmanın danışan kayıtlarına erişimi |
| TC-I-40 | R4: ACTIVE; kayıtlar 24.11.2026 (S−7 gün) ve 05.12.2026 | + | BR-13, FR-15, AC-09.2, V-08 | 3.4 BR-13 – uzmanın danışan kayıtlarına erişimi |
| TC-I-41 | R5: ACTIVE; kayıt 23.11.2026 (S−8 gün) | − | BR-13, FR-15, UC-05 6b, V-08 | 3.4 BR-13 – uzmanın danışan kayıtlarına erişimi |
| TC-I-59 | Admin Danışan ekler: ad, büyük harfli e-posta, başlangıç şifresi, doğum tarihi, boy, kilo, KVKK beyanı işaretli | + | FR-20, FR-01, NFR-04, V-49, V-16 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-60 | Admin Spor Koçu ekler: uzmanlık açıklaması, özgeçmiş (50-1000), aylık ücret (100-10000); belge yok | + | FR-20, FR-09, FR-11, BR-02, V-49 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-61 | Ekle: KVKK beyanı yok, 18. yaş günü yarın, rol ADMIN, şifre 5 karakter, boy 99, ad yalnız boşluk; uzman özgeçmişi kısa ve ücret 99.99; kayıtlı e-posta (büyük harfle) | − | FR-20, FR-01, BR-01, FR-09, AC-01.2, V-49 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-62 | Düzenle: ad, e-posta, boy/kilo ve uzman ücreti değişir; gövdede `role`; başka hesabın e-postası; 18 yaş altı doğum tarihi | +/− | FR-20, FR-01, BR-01, V-26, V-49 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-63 | Şifre ata: 7 karakter, sonra geçerli yeni şifre | +/− | FR-20, NFR-04, V-50 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-64 | R4: ACTIVE aboneliği olan Danışan ve ACTIVE danışanı olan uzman silinir | − | FR-20, BR-05, V-50 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-65 | R5: aboneliği EXPIRED uzman silinir; ardından giriş, oturumlu istek, ikinci silme, düzenleme, şifre atama, uzman listesi, abone olma | +/− | FR-20, FR-02, FR-11, AC-01.4, NFR-08, V-50 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-66 | R1–R2: admin kendini siler; başka admin hesabı ve olmayan kimlik üzerinde işlem; boş liste | − | FR-20, NFR-05, V-50 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-72 | Issue #22 (BUG-010) regresyonu: adı "Özge Şahin", "İrem Çağlar", "Deniz Ünal", "ILKER GÜNDOĞDU" olan hesaplar; arama ÖZGE / Özge / özge / ŞAHİN, İREM / irem / ırem / IREM / ÇAĞLAR, DENİZ / DENIZ / ünal, ilker / gündoğdu; ayrıca "ozge", "caglar", "unal"; HTTP `/admin/users?q=` | +/− | FR-20, NFR-05, V-55 | 3.5 FR-20 – admin kullanıcı yönetimi (SRS eki, V-49, V-50) |
| TC-I-67 | R6: 18.11.2026 kahvaltı 150 g (7 günden eski), 07.12 bir bardak su, 08.12 koşu 30 dk + su + Pirinç pilavı 200 g öğle; tarih verilmeden indirme | + | FR-21, FR-03, FR-05, FR-06, FR-07, BR-08, BR-12, V-56, V-57, V-58 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-I-68 | R6: aralık 07.12–07.12; yalnızca başlangıç 08.12; yalnızca bitiş 07.12; 01.11–30.11 | + | FR-21, V-56 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-I-69 | İki kullanıcının kayıtları var; kullanıcı A indirir; sorguya `userId`, `user_id`, `id` = B eklenir | − | FR-21, NFR-05, V-56 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-I-70 | R3–R5: kaydı olmayan kullanıcı; kayıt düşmeyen aralık (01.12–06.12, 2027 sonrası); başlangıç > bitiş; `startDate=2026-13-01`; `endDate=08.12.2026` | − | FR-21, NFR-06, V-56, V-60 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-I-71 | Profil sayfası (gerçek `profil.html` + `api.js`, `veri-indir.js`, `hesap.js`, sahte DOM): Kullanıcı tarih seçmeden / aralıkla indirir; 400 aralık hatası; 404 kayıt yok; oturum biter (401); Diyetisyen profili | +/− | FR-21, UI-04, NFR-05, NFR-06, V-56, V-60 | 3.6 FR-21 – Verilerimi indir (CR-01, SRS eki, V-56..V-60) |
| TC-I-42 | ACTIVE abonelik iptal edilir (S + 48 saat) | + | FR-12, BR-06, AC-10.1 | 4.1 Abonelik |
| TC-I-43 | CANCELLED aboneliği tekrar iptal | − | FR-12, AC-10.3, V-11 | 4.1 Abonelik |
| TC-I-44 | EXPIRED aboneliği iptal | − | FR-12, BR-05, V-11 | 4.1 Abonelik |
| TC-I-45 | CANCELLED sonrası aynı uzmana yeniden abone ol | + | FR-12, SRS 6.3 | 4.1 Abonelik |
| TC-I-46 | EXPIRED aboneliğin odasına mesaj ve günlük özet gönderme | − | BR-05, FR-13, FR-15, AC-09.4, V-11 | 4.1 Abonelik |
| TC-I-47 | CANCELLED aboneliğin odasında uzman program atar/günceller | − | BR-05, FR-14, V-11 | 4.1 Abonelik |
| TC-I-48 | Uzman kaydı (2 MB PDF, 120 karakter özgeçmiş, 750 TL) | + | FR-09, BR-02, AC-06.1 | 4.2 Uzman başvurusu |
| TC-I-49 | Admin PENDING başvuruyu onaylar | + | FR-10, BR-02, AC-07.1 | 4.2 Uzman başvurusu |
| TC-I-50 | Admin PENDING başvuruyu 10 karakter gerekçeyle reddeder | + | FR-10, UC-03 4a, V-04 | 4.2 Uzman başvurusu |
| TC-I-51 | PENDING uzman giriş yapar | − | FR-09, UI-02, V-04 | 4.2 Uzman başvurusu |
| TC-I-52 | REJECTED uzman giriş yapar | − | FR-09, UI-02, V-04 | 4.2 Uzman başvurusu |
| TC-I-53 | Uzman, danışanın maddesini işaretlemeye çalışır | − | FR-16, NFR-05 | 4.3 Program maddesi |
| TC-I-54 | Gönderi/yorum/mesaj metni `<script>alert(1)</script>` ve `<img src=x onerror=…>` | − | NFR-06, FR-17, FR-19, FR-13 | 6. Error guessing (hata tahmini) |
| TC-I-55 | Besin araması `' OR 1=1 --`; e-posta alanına `a@b.com'; DROP TABLE users;--` | − | NFR-06, NFR-09, FR-03, FR-01 | 6. Error guessing (hata tahmini) |
| TC-I-56 | Aynı gönderiye çok hızlı art arda iki beğeni isteği | − | FR-19, AC-11.3, V-45 | 6. Error guessing (hata tahmini) |
| TC-I-57 | Uzmanın 19 aktif danışanı var; iki kullanıcı aynı anda son kontenjana abone olur | − | BR-04, NFR-08, UC-04 5b | 6. Error guessing (hata tahmini) |
| TC-I-58 | `.jpg` uzantılı ama içeriği PDF/EXE olan fotoğraf, belge ve gönderi görseli | − | NFR-06, FR-04, FR-09, FR-17, BR-09 | 6. Error guessing (hata tahmini) |

## System (TC-S)

| Test ID | Girdi / koşul | +/− | İzlenen ID | Test_Design bölümü |
|---|---|---|---|---|
| TC-S-01 | 20 yaşında kişi AC-01.1 verileriyle kaydolur, çıkış yapar, tekrar giriş yapar | + | FR-01, FR-02, UI-02, AC-01.1, V-19 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-02 | Kayıtlı hesapla yanlış şifre ve kayıtsız e-postayla giriş | − | FR-02, AC-01.4 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-03 | Profilde boy ve kilo güncellenir; önceki gün egzersiz kaydı vardır | + | FR-01, FR-07, BR-12 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-04 | "pil" arar, Pirinç pilavı 200 g Öğle öğününe ekler; miktarı 100 g yapar; siler | + | FR-03, FR-05, AC-02.1, AC-02.2, UC-01 6a | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-05 | Fotoğrafı Tara → mock adaylar → aday seçip 250 g onay; ikinci denemede onaylamadan kapatma | +/− | FR-04, BR-11, AC-03.2, UC-01 1a-4 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-06 | Su hedefi 2000, bardak 250; 1250 ml sonrası bir dokunuş; Geri Al | + | FR-06, AC-04.1, AC-04.2, V-12 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-07 | 70 kg kullanıcı 30 dk koşu ekler, önerilen 280'i 300 yapar; enerji dengesi ve son 7 gün | + | FR-07, FR-08, AC-05.1, AC-05.2, UC-02 6a | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-08 | Uzman başvurusu → admin onayı → kullanıcı uzman listesini uzman türüne (Diyetisyen / Spor Koçu) göre filtreler | + | FR-09, FR-10, FR-11, BR-02, AC-07.1, V-15 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-09 | Kullanıcı diyetisyene abone olur, odaya yönlenir; uzman "Danışanlarım"da danışanı görür | + | FR-12, FR-13, UI-02, AC-08.1 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-10 | Uzman 7 günlük, günde 3 maddelik program atar ve günceller; danışan işaretler, günlük özet gönderir; uzman yanıtlar | + | FR-14, FR-15, FR-16, AC-09.1, AC-09.2, AC-09.3 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-11 | Abonelik 5 gün önce başladı; iptal; ardından odaya mesaj | +/− | FR-12, BR-05, BR-06, AC-10.2 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-12 | 120 karakter + 1 MB JPG + günlük ilerleme kartı paylaşır; başka kullanıcı gönderiyi iki kez üst üste beğenir, sonra yorumlar; takip + "Takip Ettiklerim" filtresi; kendi gönderisini siler | + | FR-17, FR-18, FR-19, AC-11.1, AC-11.3, AC-11.4, UC-06 4a, V-45, V-47 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-13 | Akışta 45 gönderi | + | FR-17, V-43 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-14 | Kullanıcı kendini takip etmeye çalışır; başkasının gönderisini silmeye çalışır | − | FR-18, FR-17, UC-06 5a, UC-06 3c, V-11, V-44 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-15 | Tüm ana ekranlar 360 px ve 1280 px genişlikte | + | UI-01 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-16 | "Bugün" paneli 360 × 640 görünümde | + | UI-03 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-17 | Formlarda geçersiz alan | − | UI-04, NFR-06 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-18 | Admin girişi | + | UI-02, FR-10 | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-19 | Uzmanın 20 aktif danışanı var; kullanıcı uzman listesinden uzmanın profilini açar ve "Abone Ol"a basmayı dener | − | BR-04, FR-11, FR-12, AC-08.2, UC-04 3a | 5. Sistem testleri (uçtan uca akışlar) |
| TC-S-20 | Kullanıcı kaydolur; Pirinç pilavı 200 g öğle, iki bardak su ve 30 dk koşu ekler; Profil'den tarih seçmeden "Verilerimi indir"; çıkış yapıp yeniden indirmeyi dener | +/− | FR-21, FR-01, FR-03, FR-05, FR-06, FR-07, NFR-05, V-57, V-58 | 5. Sistem testleri (uçtan uca akışlar) |

## Fonksiyonel olmayan (TC-N)

| Test ID | Girdi / koşul | +/− | İzlenen ID | Test_Design bölümü |
|---|---|---|---|---|
| TC-N-01 | Locust, 20 eşzamanlı sanal kullanıcı, 5 dk; akış, uzman listesi, besin arama; veri: 1000 gönderi, 50 uzman, 200 besin | + | NFR-01, FR-17, FR-11, FR-03, V-35, V-51, V-52, V-53, V-54 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-02 | 30 fotoğrafla ardışık yükleme (seçilen gerçek servis) | + | NFR-02, FR-04 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-03 | Mock servis 15 sn bekletir | − | NFR-02, V-05 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-04 | 10 fotoğraflık ön deneme (geliştirmenin ilk haftası) | + | NFR-03 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-05 | 50 fotoğraflık etiketli set (≥ 20 farklı besin, tümü veritabanında) | + | NFR-03, BG-02 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-06 | Kayıt sonrası veritabanında users tablosu incelenir | + | NFR-04, BG-07 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-07 | Şifre saklama kodunun incelemesi | + | NFR-04 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-08 | Oturumsuz istek: GET /me, /meal-items, /experts, /posts, /admin/users (FR-20 uç noktaları dahil), /me/data-export (FR-21) | − | NFR-05, FR-02 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-09 | Çıkış yapılmış oturumun token'ıyla istek | − | NFR-05, FR-02 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-10 | Kullanıcı rolüyle POST /admin/applications/{id}/approve | − | NFR-05, FR-10, AC-07.3 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-11 | Uzman rolüyle GET /admin/applications | − | NFR-05, FR-10 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-12 | Kullanıcı A, kullanıcı B'nin meal-item/workout/water-log kaydını okur/düzenler/siler | − | NFR-05, FR-05, FR-07, FR-06 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-13 | Aboneliğin tarafı olmayan kullanıcı odanın mesajlarını okur/yazar | − | NFR-05, FR-13 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-14 | Danışan, başka bir danışanın odasının programını okur | − | NFR-05, FR-14 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-15 | Danışan rolüyle PUT /rooms/{id}/program | − | NFR-05, FR-14, BR-02 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-16 | Kullanıcı başkasının gönderisini siler | − | NFR-05, FR-17, V-48 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-17 | Kullanıcı başkasının profilini PUT /me ile değil, ID manipülasyonuyla değiştirmeye çalışır | − | NFR-05, FR-01, V-07 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-18 | API'ye doğrudan istek: tüm FR girdileri için tür hatası (sayı yerine metin, eksik alan, fazladan alan, JSON bozuk) | − | NFR-06 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-19 | 5 katılımcı (UAT grubundan 2, ekip dışından 3); görevler: metinle öğün ekleme, uzmana abone olma, gönderi paylaşma | + | NFR-07, BG-01, V-34 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-20 | Veri girilir, sunucu süreci durdurulup yeniden başlatılır | + | NFR-08 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-21 | Abonelik oluşturma sırasında oda oluşturma adımına hata enjekte edilir | − | NFR-08, FR-12, FR-13, UC-04 6a | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-22 | Beklenmeyen istisna (ör. veritabanı hatası enjekte) | − | NFR-09 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-23 | AI servisi kapalı (mock erişilemez) | + | NFR-09, AC-03.4, R-02, V-46 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-24 | `pytest --cov=03_Application/src --cov-branch` (v1.0) | + | NFR-10 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-25 | `radon cc -s 03_Application/src` ve Ruff | + | NFR-10 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-26 | Kullanıcı, Diyetisyen ve Spor Koçu rolleriyle tüm `/admin/users` uç noktaları (liste, ayrıntı, ekle, düzenle, şifre ata, sil) | − | NFR-05, FR-20 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-27 | Pasif hesabın doğru şifresiyle, kayıtlı hesabın yanlış şifresiyle ve kayıtsız e-postayla giriş | − | NFR-05, FR-02, FR-20, AC-01.4, V-50 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-28 | `GET /me/data-export` oturumsuz, çıkış yapılmış oturumla; Diyetisyen, Spor Koçu ve Admin rolleriyle (sorguda danışanın kimliği `userId` dahil) | − | NFR-05, FR-21, V-56 | 7. Fonksiyonel olmayan testler (NFR) |
| TC-N-29 | Veritabanında adı `=HYPERLINK(...)`, `+90 cmd`, `-2+3`, `@SUM(A1)` ve `Ayran; "ev"` olan besinlerle öğün kayıtları; indirme | − | NFR-06, FR-21, V-59 | 7. Fonksiyonel olmayan testler (NFR) |

## UAT senaryosu (TC-A)

| Test ID | Girdi / koşul | +/− | İzlenen ID | Test_Design bölümü |
|---|---|---|---|---|
| TC-A-01 | Yeni kullanıcı kaydolur, "Bugün" panelinde metinle bir öğün ekler | + | FR-01, FR-03, FR-05, BG-01, NFR-07 | 10. UAT senaryoları |
| TC-A-02 | Kullanıcı yemek fotoğrafını tarar, adayı seçip miktarı onaylar | + | FR-04, BR-11, BG-02 | 10. UAT senaryoları |
| TC-A-03 | Kullanıcı su ve egzersiz kaydeder, enerji dengesini kontrol eder | + | FR-06, FR-07, FR-08, BG-03 | 10. UAT senaryoları |
| TC-A-04 | Uzman belge yükleyerek başvurur; admin inceleyip onaylar; uzman listede görünür | + | FR-09, FR-10, FR-11, BG-04 | 10. UAT senaryoları |
| TC-A-05 | Kullanıcı uzmana abone olur; uzman program atar, danışan kayıtlarını görür; danışan günlük özet gönderir | + | FR-12, FR-13, FR-14, FR-15, FR-16, BG-05 | 10. UAT senaryoları |
| TC-A-06 | Danışan aboneliği iptal eder | + | FR-12, BR-06 | 10. UAT senaryoları |
| TC-A-07 | Kullanıcı gönderi paylaşır, başkasını takip eder, beğenir, yorum yapar | + | FR-17, FR-18, FR-19, BG-06 | 10. UAT senaryoları |
| TC-A-08 | Kullanıcı başkasının kayıtlarına ve odasına URL/ID değiştirerek erişmeye çalışır | − | NFR-05, BG-07 | 10. UAT senaryoları |

## Gereksinim → test eşlemesi (FR, NFR, BR)

| Gereksinim | Test sayısı | Test ID'leri |
|---|---|---|
| FR-01 | 33 | TC-I-01, TC-I-02, TC-I-03, TC-I-04, TC-I-05, TC-I-06, TC-I-07, TC-I-08, TC-I-09, TC-I-10, TC-I-11, TC-I-12, TC-I-13, TC-I-14, TC-U-17, TC-U-18, TC-U-19, TC-U-20, TC-U-21, TC-U-22, TC-U-111, TC-U-112, TC-U-113, TC-U-116, TC-I-59, TC-I-61, TC-I-62, TC-S-01, TC-S-03, TC-S-20, TC-I-55, TC-N-17, TC-A-01 |
| FR-02 | 6 | TC-I-65, TC-S-01, TC-S-02, TC-N-08, TC-N-09, TC-N-27 |
| FR-03 | 17 | TC-U-09, TC-U-23, TC-U-24, TC-U-25, TC-U-26, TC-U-27, TC-U-28, TC-I-16, TC-I-17, TC-I-18, TC-I-36, TC-I-67, TC-S-04, TC-S-20, TC-I-55, TC-N-01, TC-A-01 |
| FR-04 | 17 | TC-U-65, TC-U-66, TC-U-67, TC-U-69, TC-U-72, TC-U-73, TC-U-74, TC-I-30, TC-I-31, TC-I-32, TC-I-33, TC-I-35, TC-I-36, TC-S-05, TC-I-58, TC-N-02, TC-A-02 |
| FR-05 | 7 | TC-I-22, TC-I-23, TC-I-67, TC-S-04, TC-S-20, TC-N-12, TC-A-01 |
| FR-06 | 15 | TC-U-29, TC-U-30, TC-U-31, TC-U-32, TC-U-33, TC-U-34, TC-U-35, TC-U-36, TC-U-37, TC-I-22, TC-I-67, TC-S-06, TC-S-20, TC-N-12, TC-A-03 |
| FR-07 | 17 | TC-U-10, TC-U-11, TC-U-12, TC-U-13, TC-U-38, TC-U-39, TC-U-40, TC-U-41, TC-U-42, TC-U-43, TC-I-22, TC-I-67, TC-S-03, TC-S-07, TC-S-20, TC-N-12, TC-A-03 |
| FR-08 | 5 | TC-U-14, TC-U-15, TC-S-07, TC-U-107, TC-A-03 |
| FR-09 | 24 | TC-I-02, TC-I-14, TC-U-01, TC-U-02, TC-U-03, TC-I-15, TC-U-47, TC-U-55, TC-U-58, TC-U-78, TC-U-79, TC-U-80, TC-U-81, TC-U-82, TC-U-83, TC-U-116, TC-I-60, TC-I-61, TC-I-48, TC-I-51, TC-I-52, TC-S-08, TC-I-58, TC-A-04 |
| FR-10 | 12 | TC-U-84, TC-U-85, TC-U-86, TC-I-49, TC-I-50, TC-U-96, TC-U-97, TC-S-08, TC-S-18, TC-N-10, TC-N-11, TC-A-04 |
| FR-11 | 7 | TC-I-20, TC-I-60, TC-I-65, TC-S-08, TC-S-19, TC-N-01, TC-A-04 |
| FR-12 | 20 | TC-I-19, TC-I-20, TC-I-21, TC-U-44, TC-U-47, TC-I-24, TC-I-25, TC-I-26, TC-I-28, TC-I-42, TC-U-94, TC-I-43, TC-I-44, TC-I-45, TC-S-09, TC-S-11, TC-S-19, TC-N-21, TC-A-05, TC-A-06 |
| FR-13 | 10 | TC-U-75, TC-U-76, TC-U-77, TC-I-28, TC-I-46, TC-S-09, TC-I-54, TC-N-13, TC-N-21, TC-A-05 |
| FR-14 | 5 | TC-I-47, TC-S-10, TC-N-14, TC-N-15, TC-A-05 |
| FR-15 | 6 | TC-I-37, TC-I-40, TC-I-41, TC-I-46, TC-S-10, TC-A-05 |
| FR-16 | 10 | TC-U-98, TC-U-99, TC-U-100, TC-U-101, TC-U-102, TC-U-103, TC-I-53, TC-U-104, TC-S-10, TC-A-05 |
| FR-17 | 14 | TC-U-04, TC-U-05, TC-U-06, TC-U-110, TC-U-59, TC-U-60, TC-S-12, TC-S-13, TC-S-14, TC-I-54, TC-I-58, TC-N-01, TC-N-16, TC-A-07 |
| FR-18 | 3 | TC-S-12, TC-S-14, TC-A-07 |
| FR-19 | 9 | TC-U-07, TC-U-08, TC-U-62, TC-U-63, TC-U-64, TC-S-12, TC-I-54, TC-I-56, TC-A-07 |
| FR-20 | 15 | TC-U-114, TC-U-115, TC-U-116, TC-I-59, TC-I-60, TC-I-61, TC-I-62, TC-I-63, TC-I-64, TC-I-65, TC-I-66, TC-U-120, TC-I-72, TC-N-26, TC-N-27 |
| FR-21 | 11 | TC-U-117, TC-U-118, TC-U-119, TC-I-67, TC-I-68, TC-I-69, TC-I-70, TC-I-71, TC-S-20, TC-N-28, TC-N-29 |
| NFR-01 | 1 | TC-N-01 |
| NFR-02 | 3 | TC-I-32, TC-N-02, TC-N-03 |
| NFR-03 | 2 | TC-N-04, TC-N-05 |
| NFR-04 | 5 | TC-I-01, TC-I-59, TC-I-63, TC-N-06, TC-N-07 |
| NFR-05 | 23 | TC-I-12, TC-I-37, TC-I-38, TC-I-66, TC-I-72, TC-I-69, TC-I-71, TC-I-53, TC-S-20, TC-N-08, TC-N-09, TC-N-10, TC-N-11, TC-N-12, TC-N-13, TC-N-14, TC-N-15, TC-N-16, TC-N-17, TC-N-26, TC-N-27, TC-N-28, TC-A-08 |
| NFR-06 | 44 | TC-I-03, TC-I-04, TC-I-06, TC-I-07, TC-I-08, TC-I-09, TC-I-10, TC-I-11, TC-I-12, TC-I-13, TC-U-02, TC-U-03, TC-U-05, TC-U-06, TC-U-08, TC-U-20, TC-U-21, TC-U-22, TC-U-111, TC-U-112, TC-U-113, TC-U-23, TC-U-31, TC-U-32, TC-U-34, TC-U-38, TC-U-41, TC-U-43, TC-U-74, TC-U-78, TC-U-80, TC-U-81, TC-U-83, TC-I-30, TC-U-116, TC-U-118, TC-I-70, TC-I-71, TC-S-17, TC-I-54, TC-I-55, TC-I-58, TC-N-18, TC-N-29 |
| NFR-07 | 2 | TC-N-19, TC-A-01 |
| NFR-08 | 4 | TC-I-65, TC-I-57, TC-N-20, TC-N-21 |
| NFR-09 | 4 | TC-I-33, TC-I-55, TC-N-22, TC-N-23 |
| NFR-10 | 3 | TC-U-16, TC-N-24, TC-N-25 |
| BR-01 | 8 | TC-U-17, TC-U-18, TC-U-19, TC-I-15, TC-U-116, TC-I-61, TC-I-62, TC-U-108 |
| BR-02 | 7 | TC-I-24, TC-I-28, TC-I-60, TC-I-48, TC-I-49, TC-S-08, TC-N-15 |
| BR-03 | 3 | TC-I-26, TC-I-27, TC-I-29 |
| BR-04 | 6 | TC-I-19, TC-I-20, TC-I-21, TC-I-25, TC-S-19, TC-I-57 |
| BR-05 | 7 | TC-I-64, TC-U-94, TC-U-95, TC-I-44, TC-I-46, TC-I-47, TC-S-11 |
| BR-06 | 7 | TC-U-44, TC-U-45, TC-U-46, TC-I-42, TC-S-11, TC-U-109, TC-A-06 |
| BR-07 | 7 | TC-U-87, TC-U-88, TC-U-89, TC-U-90, TC-U-91, TC-U-92, TC-U-93 |
| BR-08 | 12 | TC-U-48, TC-U-49, TC-U-50, TC-U-51, TC-I-22, TC-I-23, TC-U-119, TC-I-67, TC-U-99, TC-U-101, TC-U-102, TC-U-107 |
| BR-09 | 11 | TC-U-01, TC-U-02, TC-U-03, TC-U-52, TC-U-53, TC-U-54, TC-U-55, TC-U-56, TC-U-57, TC-U-58, TC-I-58 |
| BR-10 | 11 | TC-U-04, TC-U-05, TC-U-06, TC-U-07, TC-U-08, TC-U-59, TC-U-60, TC-U-61, TC-U-62, TC-U-63, TC-U-64 |
| BR-11 | 10 | TC-U-65, TC-U-66, TC-U-67, TC-U-68, TC-U-70, TC-U-71, TC-I-34, TC-I-35, TC-S-05, TC-A-02 |
| BR-12 | 14 | TC-U-09, TC-U-10, TC-U-11, TC-U-12, TC-U-13, TC-U-14, TC-U-15, TC-U-16, TC-U-24, TC-U-117, TC-I-67, TC-S-03, TC-U-105, TC-U-106 |
| BR-13 | 5 | TC-I-37, TC-I-38, TC-I-39, TC-I-40, TC-I-41 |

# FitDenge – Change Request CR-01: "Verilerimi indir" (FR-21)

| Alan | Değer |
|---|---|
| CR ID | CR-01 |
| Başlık | Kullanıcının kendi öğün, su ve egzersiz kayıtlarını CSV olarak indirmesi ("Verilerimi indir") |
| Talep eden | Esra Torun (geliştirici / QA ekibi) |
| Talep tarihi | 12.12.2026 |
| Onay | Ders sorumlusu rolünde işveren kararı olarak **kayıtlı varsayım** (V-61); gerçek işveren yanıtı alınmamıştır |
| Karar | Kabul – v1.1'de uygulanır |
| Uygulanma sürümü | v1.1 (dal `feat/v1.1-cr-veri-indir`, v1.0 etiketli commit `626ffea` üzerinden) |
| Yeni gereksinim | FR-21 – SRS eki `01_Requirements/SRS_Ek_FR-21.md` (+ PDF) |
| Varsayımlar | V-56..V-61 (STP §15, Test_Design §8) |
| Süreç | STP §13.1: önce test tasarımı ve test durumları, sonra kod; ayrı dal ve PR |

## 1. Gerekçe

KVKK (6698 sayılı Kanun) md. 11, veri sahibine kendisiyle ilgili kişisel verilerin işlenip
işlenmediğini öğrenme ve işlenmişse bilgi talep etme hakkı tanır. FitDenge'de kullanıcının öğün,
su ve egzersiz kayıtları sağlıkla ilgili kişisel veridir; v1.0'da kullanıcı bu kayıtları yalnızca
gün gün ekranda görebilir, toplu olarak alamaz. CR-01, kullanıcının kendi verisini Excel ile
açılabilen tek bir dosya olarak indirebilmesini sağlar. SRS v1.0'da karşılığı yoktur (yeni FR).

## 2. Değişiklik tanımı

| Konu | Karar |
|---|---|
| Kim | Yalnızca Kullanıcı (USER rolü), yalnızca kendi verisi. Diyetisyen, Spor Koçu, Admin 403; oturumsuz 401 (NFR-05) |
| Uç nokta | `GET /me/data-export?startDate=&endDate=`; kullanıcı kimliği parametresi yok, bilinmeyen parametreler yok sayılır (V-56) |
| Tarih aralığı | İsteğe bağlı, sınırlar dahil; BR-08 geçmiş sınırı uygulanmaz (okuma işlemi); başlangıç > bitiş 400 (V-56) |
| Biçim | UTF-8 BOM, `;` ayraç, ondalık virgül, GG.AA.YYYY, SS:DD (Europe/Istanbul), CRLF (V-57) |
| Yapı | Tek CSV, "Kayıt türü" sütunu, 12 sütun; tarih ↑, aynı günde öğün → su → egzersiz (V-58) |
| Güvenlik | `=`, `+`, `-`, `@` ile başlayan metin hücresine `'` öneki (CSV injection, NFR-06, V-59) |
| Boş durum | 404 `NO_RECORDS` "Seçilen aralıkta indirilecek kayıt bulunamadı"; arayüzde düğmenin altında (V-60) |
| Arayüz | Profil sayfasında "Verilerimi indir" bölümü (yalnızca Kullanıcı); mevcut kart/form tasarımı; 360/1280 px'te taşma yok (UI-01); mesajlar Türkçe (UI-04) |

## 3. Etkilenen gereksinimler

| Gereksinim | Etki |
|---|---|
| **FR-21** (yeni) | Verilerimi indir – SRS eki |
| FR-03, FR-05 | Veri kaynağı: öğün kalemleri (besin adı, miktar, kalori ve makrolar – BR-12 Decimal) okunur; kayıt kuralları değişmez |
| FR-06 | Veri kaynağı: su kayıtları (her bardak bir satır); değişmez |
| FR-07 | Veri kaynağı: egzersiz kayıtları (tür, süre, yakılan kalori); değişmez |
| BR-08 | Kayıt ekleme/düzenlemede geçerli kalır; indirmede uygulanmaz (V-56) |
| NFR-05 | Yeni korumalı uç nokta: 401/403, yalnızca kendi verisi |
| NFR-06 | Yeni girdi (tarih parametreleri) doğrulaması; CSV injection önlemi |
| UI-01, UI-04 | Profil sayfasına yeni bölüm |

## 4. Etkilenen modüller ve dosyalar

| Modül | Etki | Dosyalar |
|---|---|---|
| M1 Hesap ve kimlik | Yeni uç nokta ve Profil sayfası bölümü | `api/data_export.py`, `main.py`, `static/pages/profil.html`, `static/js/veri-indir.js`, `static/js/hesap.js` |
| M2 Kalori hesaplama | Öğün kayıtları okunur (değişiklik yok) | `services/data_export.py` (`MealItem`, `Food`, `MEAL_LABELS`) |
| M3 Su ve egzersiz | Su ve egzersiz kayıtları okunur (değişiklik yok) | `services/data_export.py` (`WaterLog`, `Workout`, `WORKOUT_LABELS`) |

Şema değişikliği yok (yeni migration gerekmedi); yeni bağımlılık yok (Python `csv` modülü).

## 5. Risk analizi

Yeni riskler `02_Test_Planning/Risk_Analysis.xlsx`'e eklendi (skor = olasılık × etki):

| Risk | Açıklama | O | E | Skor / seviye | Önlem ve test |
|---|---|---|---|---|---|
| R-23 | Başka kullanıcının kaydının CSV'ye girmesi (sağlık verisi sızıntısı) | 2 | 5 | 10 Orta | Kimlik parametresi yok, sorgular oturum sahibine filtreli, yalnızca USER; TC-I-69, TC-N-28 |
| R-24 | CSV injection: formülün Excel'de çalışması | 2 | 4 | 8 Orta | `'` öneki (V-59); TC-U-118, TC-N-29. Kalan: sekme/CR ile başlayan hücre kaçışlanmaz |
| R-25 | Excel'de yanlış açılma (karakter, ayraç, ondalık/tarih) | 3 | 2 | 6 Düşük | BOM, `;`, ondalık virgül (V-57); TC-U-117, TC-I-67, TC-S-20. Kalan: Türkçe dışı yerel ayar |
| R-26 | Çok kayıtlı kullanıcıda yavaşlık / bellek | 2 | 2 | 4 Düşük | Tarih aralığı; NFR-01 profilinde yok, ölçülmedi (kalan risk) |

Mevcut riskler: R-04 ve R-08 (yetki) FR-21'i de kapsar; R-08'in ilgili gereksinim alanına FR-21
eklendi. FR-21'in gereksinim önceliği **Yüksek** (KVKK yasal gereklilik, sağlık verisi).

## 6. Etkilenen testler

**Yeni testler (Test_Design v1.22):**

| Seviye | TC | Kapsam |
|---|---|---|
| Unit | TC-U-117, TC-U-118, TC-U-119 | CSV biçimi (V-57/58), CSV injection kaçışı (V-59), tarih aralığı (V-56) |
| Integration | TC-I-67..TC-I-70 | Tüm kayıtlar ve sıra, tarih aralığı, yalnızca kendi verisi, 404/400 |
| Integration (arayüz) | TC-I-71 | Profil sayfası: görünürlük, indirme, alan hatası, boş durum, 401 (sahte DOM, Node) |
| System | TC-S-20 | Kayıt → öğün/su/egzersiz → indirme → çıkış sonrası 401 |
| NFR | TC-N-28 (NFR-05), TC-N-29 (NFR-06) | Yetkisiz erişim; CSV injection |
| Kapsam genişletme | TC-N-08 | Oturumsuz istek listesine `/me/data-export` eklendi |

**Regresyon (değişmeyen, yeniden yürütülen):** veri kaynağı ve ortak katmanlara dokunan mevcut
testler – öğün/su/egzersiz akışları (TC-S-04, TC-S-06, TC-S-07), BR-08 (TC-I-22, TC-I-23), giriş
(TC-S-01, TC-S-02), yetkilendirme (TC-N-08, TC-N-12, TC-N-17), profil (TC-S-03) ve STP §13.3 temel
seti. Sonuçlar v1.0-aday ile yan yana: `07_Defect_Management/Regression_Test_Report.pdf`.

## 7. Onay kaydı

| Rol | Kişi | Karar | Tarih |
|---|---|---|---|
| Talep eden | Esra Torun | Talep | 12.12.2026 |
| Onaylayan | Ders sorumlusu rolünde işveren (kayıtlı varsayım V-61) | Kabul | 12.12.2026 |
| İnceleme (PR #25) | Hülya Cerit | Onaylandı – testler Pass, yeni hata yok ([PR #25 incelemesi](https://github.com/Esratorun/fitdenge/pull/25#pullrequestreview-6312575745); ayrıntı `07_Defect_Management/Regression_Test_Report.pdf` §1.1) | 12.12.2026 |

İşveren farklı karar verirse FR-21 yeni bir CR ile değiştirilir veya geri alınır; etkilenen testler
retest edilir, regresyon yürütülür (STP §13.1, §13.2).

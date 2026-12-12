# FitDenge – SRS v1.0 Eki: FR-21 Verilerimi indir (CR-01)

| Alan | Değer |
|---|---|
| Belge | SRS v1.0 eki (`SRS.pdf` değişmeden kalır; bu ek onunla birlikte okunur) |
| Tarih | 12.12.2026 |
| Talep | Change Request CR-01 (`07_Defect_Management/Change_Request.pdf`), talep eden Esra Torun |
| Gerekçe | KVKK (6698 sayılı Kanun) md. 11: veri sahibinin kişisel verilerine erişim hakkı |
| Onay | Ders sorumlusu rolünde işveren kararı olarak kayıtlı varsayım (V-61) |
| Hazırlayan | Esra Torun |
| Sürüm | v1.1 |
| İlgili varsayımlar | V-56..V-61 (STP §15, Test_Design §8) |
| İlgili testler | Test_Design §3.6 (TC-U-117..TC-U-119, TC-I-67..TC-I-71), §5 (TC-S-20), §7 (TC-N-28, TC-N-29) |

## 1. Gereksinim

| ID | Modül | Gereksinim | Öncelik |
|---|---|---|---|
| FR-21 | M1 Hesap ve kimlik (veri kaynağı M2, M3) | Kullanıcı (USER rolü) kendi öğün (FR-03, FR-05), su (FR-06) ve egzersiz (FR-07) kayıtlarını Profil sayfasındaki "Verilerimi indir" düğmesiyle, isteğe bağlı tarih aralığında, tek bir CSV dosyası olarak indirir. | Yüksek |

## 2. Ayrıntı

1. **Uç nokta:** `GET /me/data-export?startDate=YYYY-AA-GG&endDate=YYYY-AA-GG`. Yalnızca oturumdaki
   kullanıcının verisi döner; kullanıcı kimliği parametresi yoktur (bilinmeyen sorgu parametreleri
   yok sayılır). Oturumsuz istek 401, Kullanıcı dışı roller (Diyetisyen, Spor Koçu, Admin) 403
   (NFR-05).
2. **Tarih aralığı (V-56):** başlangıç ve bitiş isteğe bağlıdır, ikisi de dahildir; verilmezse tüm
   kayıtlar. BR-08'in 7 günlük geçmiş sınırı uygulanmaz (indirme okuma işlemidir). Başlangıç > bitiş
   400 "Başlangıç tarihi bitiş tarihinden sonra olamaz"; geçersiz tarih 400 (alan yanında, UI-04).
3. **Biçim (V-57):** UTF-8 BOM; ayraç `;`; ondalık ayırıcı virgül (`260,0`); tarih GG.AA.YYYY;
   kayıt zamanı GG.AA.YYYY SS:DD (Europe/Istanbul); satır sonu CRLF. Kalori ve makrolar saklanan
   Decimal değerle yazılır (BR-12). Dosya adı `fitdenge_verilerim_YYYYAAGG.csv`.
4. **Yapı (V-58):** tek dosya; sütunlar: Kayıt türü; Tarih; Kayıt zamanı; Öğün; Besin / egzersiz;
   Miktar (g); Su (ml); Süre (dk); Kalori (kcal); Protein (g); Karbonhidrat (g); Yağ (g). Türe uymayan
   hücre boştur. Su kaydında her bardak bir satırdır; egzersizde kalori yakılan (kullanıcının son)
   değerdir. Sıra: tarih eskiden yeniye, aynı günde öğün → su → egzersiz, tür içinde kayıt zamanı.
5. **CSV injection (NFR-06, V-59):** `=`, `+`, `-` veya `@` ile başlayan metin hücresinin başına `'`
   eklenir; `;` veya `"` içeren hücre tırnaklanır.
6. **Boş durum (V-60):** aralıkta kayıt yoksa 404 `NO_RECORDS` "Seçilen aralıkta indirilecek kayıt
   bulunamadı"; arayüz mesajı düğmenin altında gösterir, dosya inmez. Başarıda "Verileriniz indirildi."

## 3. Kabul kriterleri

| ID | Kriter |
|---|---|
| FR-21.1 | Kullanıcı tarih seçmeden "Verilerimi indir"e basınca tüm öğün, su ve egzersiz kayıtlarını içeren CSV iner; dosya Türkçe Excel'de çift tıkla sütunlara ayrılmış ve Türkçe karakterler doğru açılır. |
| FR-21.2 | Tarih aralığı verilince yalnızca aralıktaki (sınırlar dahil) kayıtlar iner; 7 günden eski kayıtlar da indirilebilir. |
| FR-21.3 | Başka kullanıcının hiçbir kaydı dosyada yer almaz; oturumsuz istek 401, Kullanıcı dışı rol 403 alır (NFR-05). |
| FR-21.4 | `=`, `+`, `-`, `@` ile başlayan metin hücresi `'` ile kaçışlanır (NFR-06). |
| FR-21.5 | Aralıkta kayıt yoksa "Seçilen aralıkta indirilecek kayıt bulunamadı" görünür; başlangıç > bitiş ise "Başlangıç tarihi bitiş tarihinden sonra olamaz" başlangıç alanının yanında görünür. |
| FR-21.6 | Profil sayfası 360 px ve 1280 px'te yatay kaydırma olmadan görünür (UI-01); bölüm yalnızca Kullanıcı rolüne gösterilir. |

## 4. Kapsam dışı (gelecek sürüm önerileri)

Profil, abonelik, oda mesajları ve topluluk gönderilerinin indirilmesi; JSON/PDF gibi başka biçimler;
e-postayla gönderim; hesap silme talebi (KVKK md. 11'in diğer hakları).

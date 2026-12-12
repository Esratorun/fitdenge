---
title: "FitDenge – NFR-07 Kullanılabilirlik Görev Testi Sonuç Raporu"
---

| Alan | Değer |
|:--|:----------|
| Test ID | TC-N-19 (NFR-07, BG-01) |
| Tarih ve saat | 12.12.2026, 18:36–19:02 (Türkiye saati) |
| Gözlemci | Hülya Cerit |
| Sürüm | v1.1 (1f5abe0), ayrı test veritabanı (seed --demo) |
| Cihaz / tarayıcı | Dizüstü bilgisayar (Windows), Google Chrome 158.0.8127.109 |
| **Sonuç** | **Pass: 4/5 katılımcı başarılı (ölçüt: en az 4/5). Aşağıdaki sınırlamalarla birlikte okunmalıdır.** |

# 1. Karar kuralı (V-34)

Bir katılımcı, üç görevin her birini tamamlar, yardımsız yapar ve her birini en fazla 3:00'te bitirirse başarılıdır. En az 4 katılımcı başarılıysa NFR-07 Pass sayılır.

Görevler: G1 metinle öğün ekleme (200 g pirinç pilavı, "Bugün" panelinde görünmeli), G2 diyetisyene abone olma, G3 toplulukta gönderi paylaşma.

# 2. Katılımcılar

| Kod | Grup | Daha önce FitDenge kullandı mı? | Onam | Oturum başlangıcı |
|:---|:-------|:---|:---|:---|
| K1 | Gönüllü (ekip dışı) | H | E | 18:36 |
| K2 | Gönüllü (ekip dışı) | H | E | 18:44 |
| K3 | Gönüllü (ekip dışı) | H | E | 18:50 |
| K4 | Gönüllü (ekip dışı) | H | E | 18:56 |
| K5 | Gönüllü (ekip dışı) | H | E | 19:01 |

Katılımcılar birbirini izlememiştir (gözlemci beyanı).

# 3. Görev sonuçları

Süre, önceki veritabanı kaydından görevin kaydına kadar geçen zamandır (üst sınır). G1 için başlangıç, hesabın açıldığı andır.

| Kod | Görev | Kayıt saati | Süre (üst sınır) | Tamam | Yardımsız | Hata | Başarılı |
|:-------|:-------|:-----------|:-----------|:---------|:-------------|:--------|:----------|
| K1 | G1 | 18:36:55 | ≤ 0:31 | E | E | 0 | E |
| K1 | G2 | 18:37:17 | ≤ 0:22 | E | E | 0 | E |
| K1 | G3 | 18:37:50 | ≤ 0:33 | E | E | 0 | E |
| K2 | G1 | 18:45:10 | ≤ 0:22 | E | E | 0 | E |
| K2 | G2 | 18:45:46 | ≤ 0:36 | E | E | 0 | E |
| K2 | G3 | 18:46:06 | ≤ 0:20 | E | E | 0 | E |
| K3 | G1 | 18:50:42 | ≤ 0:14 | E | E | 0 | E |
| K3 | G2 | 18:50:55 | ≤ 0:13 | E | E | 0 | E |
| K3 | G3 | 18:53:13 | ≤ 2:18 | E | E | 0 | E |
| K4 | G1 | 18:57:11 | ≤ 0:13 | E | E | 0 | E |
| K4 | G2 | 18:57:21 | ≤ 0:10 | E | E | 0 | E |
| K4 | G3 | 18:57:38 | ≤ 0:17 | E | E | 0 | E |
| K5 | G1 | 19:01:24 | ≤ 0:19 | **H** | E | 0 | **H** |
| K5 | G2 | 19:01:37 | ≤ 0:13 | E | E | 0 | E |
| K5 | G3 | 19:02:03 | ≤ 0:26 | E | E | 0 | E |

K5, G1: öğün 11.12.2026 tarihine kaydedilmiştir. Gözlemciye göre katılımcı dün yediği yemeği eklemek istemiştir. Görev "bugün" dediği ve tamamlanma koşulu "Bugün" panelinde görünmesi olduğu için görev tamamlanmamış sayılmıştır.

K5, G2: veritabanında iki abonelik kaydı vardır (19:01:37 ve 19:01:48); süre ilk kayda göre yazılmıştır.

| Katılımcı | G1 | G2 | G3 | Katılımcı başarılı |
|:--|:--|:--|:--|:--|
| K1 | E | E | E | E |
| K2 | E | E | E | E |
| K3 | E | E | E | E |
| K4 | E | E | E | E |
| K5 | H | E | E | H |
| **Toplam** | 4/5 | 5/5 | 5/5 | **4/5** |

# 4. Ek bilgiler

| Görev | Medyan süre | Ortalama süre | En uzun süre | Toplam hata |
|:---|:---|:---|:---|:---|
| G1 | ≤ 0:19 | ≤ 0:20 | ≤ 0:31 | 0 |
| G2 | ≤ 0:13 | ≤ 0:19 | ≤ 0:36 | 0 |
| G3 | ≤ 0:26 | ≤ 0:47 | ≤ 2:18 | 0 |

Kolaylık puanı (1–5): K1 5, K2 4, K3 5, K4 4, K5 5; ortalama 4,6.

# 5. Katılımcı geri bildirimleri

- K1: Besin eklerken arama önerilerinde klavyenin yukarı/aşağı tuşlarıyla seçim yapmayı beklemiş, çalışmaması zor gelmiş.
- K2: Toplulukta yazılan mesajın daha görsel olmasını beklemiş.
- K3: Kontenjanı dolu uzmanda (Can Örnek) yer açılınca bildirim gelmesini istemiş.
- K4: Uzmana abone olurken ana ekranda doğrudan "Abone Ol" düğmesi görmek istemiş.
- K5: Zorlanmadığını belirtmiştir.

# 6. Sapmalar ve sınırlamalar

1. Planda iki katılımcının UAT grubundan olması öngörülmüştü; beş katılımcının tamamı ekip dışı gönüllüdür.
2. Süreler kronometre ölçümü olarak kullanılmamıştır. Elle yazılan ilk saatler veritabanı kayıtlarıyla uyuşmadığı için kayıt saatleri esas alınmıştır. Görevin başlama anı kayıtlı değildir.
3. Süreler ilk kez kullanan biri için kısadır (10 saniyeden 2 dakika 18 saniyeye).
4. Tamamlanma koşullarının içeriği (200 g pirinç pilavı, diyetisyen aboneliği) veritabanından ayrıca kontrol edilmemiş, gözlemci işaretine dayanılmıştır. K5'in öğün tarihi kayıtlardan görülmüştür.
5. Ekran genişliği kaydedilmemiştir.

# 7. Hazırlama notu

Tablo ve metin, gözlemcinin formu ve veritabanı kayıt saatlerinden Claude yardımıyla hazırlanmıştır. Katılımcı adı ve e-postası yazılmamıştır.

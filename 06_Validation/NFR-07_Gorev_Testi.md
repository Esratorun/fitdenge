# FitDenge – NFR-07 Kullanılabilirlik Görev Testi (Taslak)

| Alan | Değer |
|---|---|
| Belge | NFR-07 kullanılabilirlik görev testi: görev kağıdı, gözlemci formu, hesaplama yöntemi |
| Sürüm | Taslak v0.2 – 07.12.2026 (süre koşulu ekip kararıyla kesinleşti: V-34; medyan süre ek bilgi); Taslak v0.1 – 06.12.2026 |
| Hazırlayan | Hülya Cerit (UAT ve NFR testleri) |
| Test ID | TC-N-19 (NFR-07, BG-01) |
| Klasör | `06_Validation/` (STP §14: "NFR-07 görev testi") |
| Durum | Taslak – test henüz yapılmadı; sonuç alanları boştur |

## 1. Dayanak ve ölçüt

**SRS v1.0, NFR-07 (Kullanılabilirlik, öncelik Orta):** İlk kez kullanan 5 katılımcıdan en az 4'ü (%80)
üç görevi (metinle öğün ekleme, uzmana abone olma, gönderi paylaşma) yardımsız tamamlamalı; her görev
en fazla 3 dakika sürmelidir. **Doğrulama yöntemi:** 5 katılımcıyla (UAT grubunun 2 üyesi ve ekip
dışından 3 gönüllü) görev testi; tamamlama, süre, hata sayısı ve geri bildirim kaydedilir.

**Test_Design, TC-N-19 beklenen sonuç:** ≥ 4/5 katılımcı üç görevi yardımsız tamamlar; her görev ≤ 3 dk;
tamamlama, süre, hata, geri bildirim kaydedilir.

**Bu testte kullanılan karar kuralı:**

1. Bir **görev başarılıdır**: katılımcı görevi *tamamlamışsa* (Bölüm 4'teki tamamlanma koşulu ekranda
   görülüyorsa), *yardımsız* yapmışsa ve süre **≤ 3:00** ise.
2. Bir **katılımcı başarılıdır**: üç görevin üçü de başarılıysa.
3. **NFR-07 Pass**: başarılı katılımcı sayısı **≥ 4** (5 katılımcıdan; %80). Aksi hâlde **Fail**.

> **Ekip kararı – V-34 (06.12.2026, [PR #11 yorumu](https://github.com/Esratorun/fitdenge/pull/11#discussion_r4817843826)):**
> SRS'teki "her görev en fazla 3 dakika" ifadesi her katılımcının her görevi için ayrı ayrı aranan bir
> koşuldur (katı yorum). Bir görev 3:00'ı aşarsa o görev başarısız sayılır; dolayısıyla o katılımcı da
> başarısız sayılır. Karar için ortalama veya medyan süre kullanılmaz; SRS bunlardan söz etmez.
> Gerekçe: belirsiz bir kabul ölçütünde katı yorum doğrulama açısından daha savunulabilirdir; test
> başarısız çıkarsa sonuç olduğu gibi raporlanır. Görev başına medyan ve en uzun süre yalnızca ek bilgi
> olarak raporlanır (Bölüm 8). İşverene sorulmadı; proje başında belgelere dayanarak varsayım kaydetme
> kararı alınmıştı. V-34, M6 PR'ında STP §15'e ve Test_Design'daki TC-N-19 satırına eklenecek.

## 2. Tanımlar

| Terim | Tanım |
|---|---|
| İlk kez kullanan | Katılımcı FitDenge'yi daha önce hiç kullanmamış, ekranlarını görmemiştir (katılımcı formunda sorulur). |
| Yardımsız | Görev sırasında gözlemci yol gösteren hiçbir şey söylemez, göstermez, işaret etmez. Katılımcı soru sorarsa gözlemci yalnızca "Size nasıl uygun geliyorsa öyle deneyin" der. Gözlemci başka bir şey söylerse ya da katılımcı vazgeçerse görev **yardımlı** sayılır. |
| Tamamlandı | Görevin tamamlanma koşulu (Bölüm 4) ekranda görülür. Katılımcı "bitti" dese de koşul görülmüyorsa görev tamamlanmamıştır. |
| Başlangıç | Katılımcı görev metnini okuyup "başlıyorum" dediği an. |
| Bitiş | Tamamlanma koşulunun ekranda ilk göründüğü an. |
| Hata | Görevi ilerletmeyen her ayrı eylem: yanlış sayfaya gitme ve geri dönme, yanlış düğmeye basma, form hata mesajı alma, yanlış besin/uzman seçip değiştirme. Her olay bir kez sayılır. |
| Süre sınırı | 3:00 aşılınca gözlemci "süre aşıldı" diye not alır ama katılımcıyı durdurmaz; görev en fazla 5:00'te sonlandırılır (geri bildirim için). |

## 3. Katılımcılar

| Kod | Grup | Daha önce FitDenge kullandı mı? | Cihaz / tarayıcı | Tarih ve saat | Gözlemci | Onam alındı mı? |
|---|---|---|---|---|---|---|
| K1 | UAT grubu | | | | | |
| K2 | UAT grubu | | | | | |
| K3 | Gönüllü (ekip dışı) | | | | | |
| K4 | Gönüllü (ekip dışı) | | | | | |
| K5 | Gönüllü (ekip dışı) | | | | | |

Katılımcıların adı raporda yazılmaz; yalnızca K1–K5 kodu kullanılır.

## 4. Görevler ve tamamlanma koşulları (yalnızca gözlemci için)

| Görev | Gereksinim | Tamamlanma koşulu (ekranda görülmeli) |
|---|---|---|
| G1 – Metinle öğün ekleme | FR-03, FR-05 | "Bugün" panelinde 200 g Pirinç pilavı kaydı görünür. |
| G2 – Uzmana abone olma | FR-11, FR-12 | Onaylı bir diyetisyene ACTIVE abonelik görünür (abonelik / özel oda ekranı). |
| G3 – Gönderi paylaşma | FR-17 | Toplulukta, görev metnindeki yazıyı içeren gönderi akışın en üstünde görünür. |

Görevler her katılımcıya aynı sırayla (G1 → G2 → G3) verilir. Her katılımcı kendi hesabıyla, oturumu
açık ve "Bugün" ekranında başlar.

<div style="page-break-before: always"></div>

## 5. Katılımcıya verilecek görev kağıdı

*(Bu sayfa yazdırılıp katılımcıya verilir. Her görev ayrı bir kartta da verilebilir.)*

**FitDenge – Görev Kağıdı**

Merhaba, katılımınız için teşekkür ederiz. Bugün sizi değil, uygulamayı test ediyoruz; yanlış yapmanız
diye bir şey yok. Aşağıdaki üç işi sırayla, kendi başınıza yapmanızı rica ediyoruz. Her görevi okuduktan
sonra "başlıyorum" deyin, bitirdiğinizi düşündüğünüzde "bitti" deyin. Görev sırasında soru sorabilirsiniz
ama size yol gösteremeyeceğiz. Düşündüklerinizi sesli söylemeniz bize çok yardımcı olur.

**Görev 1.** Bugün öğle yemeğinde 200 gram pirinç pilavı yediniz. Bunu uygulamaya kaydedin. Fotoğraf kullanmayın.

**Görev 2.** Beslenmeniz için bir diyetisyenden destek almak istiyorsunuz. Uygulamadaki onaylı diyetisyenlerden birine abone olun. (Ödeme gerçek değildir.)

**Görev 3.** Diğer kullanıcılarla bir paylaşım yapmak istiyorsunuz. Toplulukta şu yazıyı paylaşın: *Bugün sağlıklı bir öğle yemeği yedim!*

<div style="page-break-before: always"></div>

## 6. Gözlemci formu

Her katılımcı için bir form doldurulur. Süre kronometreyle ölçülür (dk:sn).

**Katılımcı:** K…… **Tarih:** …………… **Gözlemci:** ……………

| Katılımcı | Görev | Başlangıç | Bitiş | Süre (dk:sn) | Tamamlandı mı? (E/H) | Yardımsız mı? (E/H) | Hata sayısı | Not (nerede zorlandı, ne dedi) |
|---|---|---|---|---|---|---|---|---|
| K…… | G1 – Metinle öğün ekleme | | | | | | | |
| K…… | G2 – Uzmana abone olma | | | | | | | |
| K…… | G3 – Gönderi paylaşma | | | | | | | |

"Tamamlandı mı?" sütunu SRS'in "tamamlama kaydedilir" koşulu için eklendi.

## 7. Görev sonrası geri bildirim soruları

Üç görev bittikten sonra katılımcıya sözlü sorulur, yanıtlar kısaca yazılır.

1. Üç görevden hangisi size en zor geldi? Neden?
2. Bir şeyi ararken bulamadığınız ya da kararsız kaldığınız bir an oldu mu? Ne arıyordunuz?
3. Bu üç işi yapmak genel olarak ne kadar kolaydı? (1 = çok zor … 5 = çok kolay)

| Katılımcı | Soru 1 | Soru 2 | Soru 3 (1–5) |
|---|---|---|---|
| K1 | | | |
| K2 | | | |
| K3 | | | |
| K4 | | | |
| K5 | | | |

## 8. Sonuç hesaplama yöntemi

1. Her satır için **görev başarılı mı?** = Tamamlandı = E **ve** Yardımsız = E **ve** Süre ≤ 3:00.
2. Her katılımcı için **katılımcı başarılı mı?** = G1, G2 ve G3'ün üçü de başarılı.
3. **Başarılı katılımcı sayısı** (0–5) sayılır. **≥ 4 ise NFR-07 Pass, < 4 ise Fail.**
4. Ek olarak her görev için raporlanır: kaç katılımcının başardığı (x/5), medyan, ortalama ve en uzun
   süre, toplam hata sayısı, Soru 3'ün ortalaması ve geri bildirimlerdeki ortak sorunlar. Bu değerler
   ek bilgidir; Pass/Fail kararını değiştirmez (V-34).

**Sonuç tablosu (test sonrası doldurulur)**

| Katılımcı | G1 başarılı | G2 başarılı | G3 başarılı | Katılımcı başarılı |
|---|---|---|---|---|
| K1 | | | | |
| K2 | | | | |
| K3 | | | | |
| K4 | | | | |
| K5 | | | | |
| **Başarılı / 5** | | | | **NFR-07: Pass / Fail** |

Fail durumunda ya da bir görevde ortak bir zorluk görülürse bulgu GitHub Issue olarak açılır
(STP §12; `bug`, severity, priority, modül etiketleri) ve `07_Defect_Management/Bug_Report.xlsx`'e eklenir.

## 9. Test öncesi hazırlık listesi

| # | Hazırlık | Kontrol |
|---|---|---|
| 1 | Test, M5 (abonelik) ve M7 (topluluk) `main`'e girdikten sonra, etiketli sürümde (v1.0) yapılır; sürüm/commit not edilir. | ☐ |
| 2 | Temiz test veritabanı: `alembic upgrade head`, `python -m seed --demo` (285 besin – "Pirinç pilavı" dahil; onaylı diyetisyenler). | ☐ |
| 3 | 5 katılımcı hesabı (Kullanıcı rolü, `@ornek.com`, profil dolu), her biri kullanılmamış: öğün kaydı, abonelik ve gönderi yok. Şifreler test kağıdına yazılmaz; oturum gözlemci tarafından önceden açılır. | ☐ |
| 4 | En az bir onaylı diyetisyenin kontenjanında yer var (BR-04) ve katılımcı hesaplarında aktif diyetisyen aboneliği yok (AC-08.3). | ☐ |
| 5 | Tarayıcı: masaüstünde Google Chrome (SRS: test ortamı masaüstünde ve Android'de Chrome), ekran 1280 px; sürüm not edilir. Uzantılar ve otomatik doldurma kapalı, önceki oturum/sekme yok. | ☐ |
| 6 | Kronometre (telefon) ve gözlemci formları (K1–K5 için birer kopya), görev kağıdı çıktıları. | ☐ |
| 7 | Katılımcı onamı: test amacı, sürenin ölçüleceği, adın kullanılmayacağı; ekran kaydı yapılacaksa ayrıca izin. | ☐ |
| 8 | Her katılımcıdan sonra tarayıcı "Bugün" ekranına döndürülür ve sıradaki katılımcının hesabıyla oturum açılır. | ☐ |
| 9 | Bir deneme koşusu (ekipten biriyle) yapılır; görev metinleri ve tamamlanma koşulları ekranla uyuşuyor mu kontrol edilir. Deneme koşusunun sonucu NFR-07 sonucuna sayılmaz. | ☐ |

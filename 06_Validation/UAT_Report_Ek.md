# FitDenge – UAT Raporu Eki (geliştirici ekip)

| Alan | Değer |
|---|---|
| Ek olduğu belge | `06_Validation/UAT_Report_FitDenge.pdf` – işveren UAT raporu, 12.12.2026, karar **KABUL** (41 AC: Pass 39, Partial 2, Fail 0). İşveren belgesidir; ekip değiştirmez |
| Bu ekin amacı | Raporda ekibe bırakılan noktaları kayıt altına almak: test edilen sürüm, elle denenen kriterlerin geliştirici kayıtlarıyla karşılaştırılması, gözlemlere karar, Partial kriterler, tünel bilgisi |
| Hazırlayan | Esra Torun (metin Claude Code ile; sayılar sunucu erişim log'u ve veritabanı kopyasının incelemesinden) |
| Tarih | 12.12.2026 |
| İlgili kayıtlar | Yürütme kaydı TC-A-01..08, sürüm "v1.2-aday (1a32241, işveren UAT)" (`Test_Cases.xlsx` › Yurutme_Kaydi); BUG-012 (Issue #33) |

## 1. Test edilen sürüm: `1a32241`

UAT raporundaki "main, commit 1a32241 (v1.2-aday)" ifadesi **doğrudan bir kayıt değil, çıkarımdır**. Dayanağı:

- UAT sunucusu 12.12.2026 **19:36:50** (Türkiye saati) başlatıldı; sunucu `main` dalından çalıştırıldı.
- `main` dalının ilk ebeveyn geçmişine göre o saatte `main` = `1a32241` idi (PR #28 merge'ü 18:30:37; sonraki merge PR #29, 20:01:16).
- `03_Application/` klasörü `1a32241`'den bu yana değişmedi (`git diff 1a32241 origin/main -- 03_Application` boş; klasöre dokunan son commit `365f36c`, `1a32241`'in içinde). Sonraki merge'ler yalnızca belge ve ölçüm dosyalarıdır; bu nedenle test sırasında `main` ilerlemiş olsa bile çalışan uygulama kodu aynıdır.

Sunucunun hangi commit'ten başlatıldığını gösteren bir log satırı yoktur; sürüm, başlangıç saati ile git geçmişinin birleştirilmesinden çıkarılmıştır.

## 2. Elle denenen kriterlerin geliştirici kayıtlarıyla karşılaştırılması

UAT raporu (Bölüm 1 ve 4), 18 kriterin değerlendiriciler tarafından elle denendiğini ve geliştirici ekip tarafından izlenmediğini söyler. İşveren bu maddeler için "geliştirici teyidi" önermişti. Ekip, UAT sunucusunun erişim log'u ve veritabanı kopyasında her kriterin iz bırakması beklenen isteği aradı.

### 2.1 İncelenen kayıtlar

| Kayıt | Özet |
|---|---|
| Sunucu erişim log'u (uvicorn) | 425 istek, tek süreç. Durum kodları: 200: 304, 201: 11, 204: 8, 304: 3, 400: 8 (beklenen doğrulama hataları), 401: 30, 404: 58 (54'ü favicon), 409: 3. **5xx yok, Traceback yok.** İlk eşlenebilen istek 19:39:16, son istek 20:41:34 |
| Veritabanı kopyası | Son yazma 20:41:34 (log'daki son istekle aynı an) |
| Tünel (cloudflared) çıktısı | **Elde yok** (bkz. 2.3) |

Ham log ve veritabanı dosyaları IP adresleri ve test hesabı verisi içerdiği için depoya konmamıştır; bu bölümdeki sayılar o dosyaların incelemesinden aktarılmıştır.

### 2.2 Sonuç tablosu

"Var": kriterin beklediği istek ve yanıt kayıtta görülüyor. "Kısmen": ilgili bir iz var ama kriterin tam koşulu değil. "Yok": kayıtta ilgili istek yok.

| AC | Kayıtta | Ayrıntı |
|---|---|---|
| AC-01.1 | **Var** | 19:39'da kayıt: `POST /auth/register` 201, ardından `/bugun` 200 |
| AC-01.2 | Yok | |
| AC-01.3 | Yok | |
| AC-01.4 | **Var** | `POST /auth/login` önce 401, sonra 200 |
| AC-03.1 | Yok | Log'da `/food-recognition` isteği yok |
| AC-03.2 | Yok | Log'da `/food-recognition` isteği yok |
| AC-03.3 | Yok | Log'da `/food-recognition` isteği yok |
| AC-03.4 | Yok | Log'da `/food-recognition` isteği yok |
| AC-06.1 | Yok | `/expert-applications` isteği yok |
| AC-06.2 | Yok | `/expert-applications` isteği yok |
| AC-06.3 | Yok | `/expert-applications` isteği yok |
| AC-07.3 | Yok | Log'da hiç 403 yok |
| AC-08.1 | Yok | `POST /subscriptions` 201 yok (3 adet 409 var) |
| AC-09.4 | Yok | EXPIRED abonelikte mesaj isteği yok |
| AC-09.5 | Yok | 403 yok |
| AC-10.1 | **Kısmen** | Log'daki tek iptal AC-10.2'ye ait (iade 0.00, 20:41:34); %100 iadeli iptal kaydı veritabanında yalnızca 10.12 tarihli |
| AC-10.3 | Yok | |
| AC-11.1 | Yok | `POST /posts` 201 yok |

**Toplam (18 AC):** Var 2 (AC-01.1, AC-01.4), Kısmen 1 (AC-10.1), Yok 15.

### 2.3 Yorum

- Bu kayıtlarla 18 kriterin çoğu **ne doğrulanabiliyor ne de çürütülüyor.** "Yok", kriterin denenmediği anlamına gelmez: elle denemeler başka bir sunucu veya veritabanı oturumunda (ör. değerlendiricilerin kendi ortamında ya da ekiple ayarlanan test hesaplarıyla ayrı bir oturumda) yapılmış olabilir. Ekip bunu bilemez.
- İşverenin önerdiği "geliştirici teyidi" koşulu bu kayıtlarla **karşılanamadı**. Bu maddeler, raporun Bölüm 4 notunda yazdığı gibi, değerlendiricilerin kendi sonucu olarak geçerlidir.
- Kayıt dosyalarının adları içerikleriyle yer değiştirmişti: `uvicorn_…` adlı dosya NFR ölçüm çıktısını, `cloudflared_…` adlı dosya ise uvicorn erişim log'unu içeriyordu. İnceleme içeriğe göre yapıldı. Gerçek cloudflared (tünel) çıktısı elde yoktur.
- Yürütme kaydında bu kriterlerin düştüğü TC-A satırlarında (TC-A-01, 02, 04, 05, 06, 07, 08) "değerlendiricilerin elle denediği (ekip izlemedi)" notu vardır; sonuç işveren raporundan alınmıştır.

## 3. Gözlemlere karar (UAT raporu Bölüm 3)

| Gözlem | Karar | Gerekçe |
|---|---|---|
| Doğrulama hata mesajları (Miktar, Süre) iki kez görünüyor (AC-02.3, AC-05.3) | **Hata: BUG-012** (Issue #33, Low/P3, New) – teslimde **kalan hata** | Arayüz kusuru; iki kriter de Pass (mesaj doğru, kayıt oluşmuyor). Düzeltme yapılmadı |
| Selin Örnek aboneliğinde "Ödenen ücret 750 TL", uzman profilinde aylık ücret 500 TL | **Gözlem** (hata değil) | Abonelik, başladığı andaki aylık ücreti kendi kaydında saklar (seed `--demo`: Selin Örnek'in ücreti ve demo aboneliği 750,00 TL). Profildeki 500 TL, uzmanın aylık ücretinin abonelik başladıktan sonra güncellendiğini gösterir (uzman ücret güncelleme işlevi); başlamış aboneliğin ücreti bundan etkilenmez. Ücretin ne zaman, hangi hesapla değiştirildiği bu ekte incelenmedi |
| Besin Ekle sayfasında "Sunucuya ulaşılamadı" ve yaklaşık 2 dakika "Beklenmeyen bir hata oluştu" | **Olası tünel kaynaklı; kayıtla doğrulanamadı** | Sunucu log'unda 5xx ve Traceback yok; 20:08–20:09 arasında veritabanına yazma yok (önceki yazma 20:02:42, sonraki 20:12:42); tünel çıktısı elde olmadığı için tünel tarafı kontrol edilemedi. Uygulama hatası olduğuna dair kanıt yok, olmadığı da kesin değil |
| Besin/Egzersiz sayfalarında tarih alanı ilk yüklemede boş görünüp sonra doluyor | **Gözlem – tasarım gereği** | Tarih, sunucudan alınan Europe/Istanbul "bugün" değeriyle doldurulur (V-08; `kalori.js` ve `takip.js` sayfa açılınca sunucuya istek atar); yanıt gelene kadar alan kısa süre boş kalır |

## 4. Partial kriterler: AC-08.3 ve AC-09.1

| AC | Raporda neden Partial | Kalan risk |
|---|---|---|
| AC-08.3 (ikinci diyetisyene abonelik → "Aynı anda tek diyetisyen aboneliğiniz olabilir") | Diyetisyen için kriter doğrudan denenemedi: ikinci diyetisyen (Can Örnek) kontenjanı dolu olduğu için "tek diyetisyen" mesajına ulaşılamadı. Koç için eşdeğer kural ("Aynı anda tek spor koçu aboneliğiniz olabilir") görüldü | Diyetisyen mesajı işveren tarafından ekranda görülmedi. Kural otomatik testle doğrulanıyor (TC-I-27; v1.2-aday tam koşu 0 başarısız); kullanıcı arayüzünde diyetisyen yolunun kabul kanıtı yok. Düşük |
| AC-09.1 (uzman 7 günlük, günde 3 maddelik program atar) | 7 günlük diyet programı (09.12–15.12.2026) danışan odasında gün gün görüldü; hazır demo verisi bozulmasın diye yeni program ataması yapılmadı, "Programı güncelle" denenmedi | Program atama/güncelleme adımı işveren tarafından denenmedi; gösterim görüldü. Atama ve güncelleme otomatik testlerle doğrulanıyor (BUG-004/BUG-005 regresyonları dahil; v1.2-aday tam koşu 0 başarısız). Düşük |

Yürütme kaydında iki kriteri içeren TC-A-05 **Blocked** yazıldı (Partial Pass sayılmadı; Fail görülmedi). Bu yüzden RTM'de FR-12..FR-16 "Kısmi"dir.

## 5. Tünel

| Alan | Değer |
|---|---|
| Tür | Hesapsız Cloudflare quick tunnel (geçici `trycloudflare.com` adresi) |
| Açan | Esra Torun |
| Başlangıç | 12.12.2026, 19:37 (Türkiye saati) |
| Bitiş | 12.12.2026, yaklaşık 22:10 (Türkiye saati; Esra'nın beyanı) |
| Veri | Demo veri (`seed --demo`); gerçek kişisel veri yok |
| Kayıt | Tünel (cloudflared) çıktısı elde değil; depoda yok |

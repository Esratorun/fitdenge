# NFR-03 ön denemesi (TC-N-04) – rapor

| | |
|---|---|
| Gereksinim | NFR-03 (doğru besin ilk 3 aday arasında ≥ %70), NFR-02 (p90 ≤ 5 sn, ön gösterge) |
| Test | TC-N-04 – 10 fotoğraflık ön deneme; %70 altında Change Request (RR-09) |
| Set | `02_Test_Planning/Test_Data/nfr03_on_deneme/` – 10 fotoğraf, `etiketler.csv` (lisans kaynaklı) |
| Fotoğraf hazırlığı | Uzun kenar 1600 px, JPEG kalite 85 (Pillow, yerinde küçültme) |
| Yol | Gerçek `GeminiFoodRecognizer` → 10 sn zaman aşımı (NFR-02, V-05) → V-03 eşlemesi → BR-11 (eşik 0.40, en fazla 3 aday) |
| Model | Koşu 1: `gemini-3.8-flash`; koşu 2: `gemini-3.5-flash-lite` (google-genai 3.7.0, ücretsiz katman) – bkz. "Model değişikliği" |
| Betik | `03_Application/scripts/nfr03_on_deneme.py --kosu N` |
| Hata kaydı | BUG-001 – https://github.com/Esratorun/fitdenge/issues/4 |

## Gerçekçi örnek seçimi gerekçesi

Ön deneme seti bilerek gerçekçi ve kısmen zorlayıcı örneklerden seçilmiştir (ör. koyu kıvamlı
cacık ile haydari/süzme yoğurt, bütün yumurtalı menemen ile sahanda yumurta benzerliği,
mercimek çorbası ile ezogelin benzerliği); kolay örnekler başarıyı olduğundan yüksek gösterirdi.
Fotoğraflar serbest lisanslı kaynaklardandır (`etiketler.csv`, `kaynaklar.txt`); set ve
etiketler koşu 1'den önce sabitlendi ve koşu 2 için değiştirilmedi.

## Durum (05.12.2026)

- **Koşu 1 geçersiz bir ölçümdür** (10/10 istek hata, isabet 0/10): kök neden uygulamadaki bir
  kusurdu (BUG-001), model doğruluğu ölçülemedi.
- **Koşu 2 (geçerli ölçüm): isabet 8/10 = %80 – NFR-03 hedefi (≥ %70) ön denemede
  karşılandı.** p90 3,73 sn – NFR-02 ön göstergesi (≤ 5 sn) karşılandı. Change Request
  gerekmez. Resmi ölçümler: TC-N-05 (50 fotoğraf, NFR-03), TC-N-02 (30 fotoğraf, NFR-02).

## Koşu 1 – 05.12.2026 14:49:46 (Europe/Istanbul) – `gemini-3.8-flash`

Ayrıntılar: `kosu1_rapor.md`, `kosu1_sonuclar.csv` (betik çıktısı, rakamlar değiştirilmedi).

- İsabet: **0/10 = %0.00** – hedef ≥ %70: **karşılanmadı**
- Hata veren istek: **10/10** (2 × 504 zaman aşımı, 8 × 503 servis hatası)
- Süre (sn): min 2.77, ortalama 6.83, maks 10.01
- p90 (nearest-rank): **10.01 sn** – hedef ≤ 5 sn: **karşılanmadı** (≤ 5 sn: 3/10)
- Süreler hata yanıtlarının süreleridir; başarılı bir tanımanın süresi ölçülemediği için
  NFR-02 ön göstergesi olarak da kullanılamaz.

| Fotoğraf | Beklenen | Gösterilen ilk 3 aday | Uygulama yanıtı | Gemini hatası (konsol log'u) |
|---|---|---|---|---|
| mercimek_corbasi_1.jpg | Mercimek çorbası | – | 504 (10.01 sn) | zaman aşımından sonra ClientError (400) |
| menemen_1.jpg | Menemen | – | 504 (10.01 sn) | zaman aşımından sonra ClientError (400) |
| makarna_domates_soslu_1.jpg | Makarna (domates soslu) | – | 503 (2.77 sn) | ServerError (503) |
| simit_1.jpg | Simit | – | 503 (7.74 sn) | ClientError (400) |
| elma_1.jpg | Elma | – | 503 (3.49 sn) | ClientError (400) |
| muz_1.jpg | Muz | – | 503 (9.04 sn) | ClientError (400) |
| cacik_1.jpg | Cacık | – | 503 (4.33 sn) | ClientError (400) |
| lahmacun_1.jpg | Lahmacun | – | 503 (9.02 sn) | ClientError (400) |
| baklava_fistikli_1.jpg | Baklava (fıstıklı) | – | 503 (6.35 sn) | ClientError (400) |
| manti_yogurtlu_1.jpg | Mantı (yoğurtlu) | – | 503 (5.58 sn) | ClientError (400) |

Son sütun koşunun konsol log'undaki sıraya göre eşlenmiştir (koşu 1'de CSV'de bu sütun
yoktu; koşu 2'den itibaren `servis_hatasi` sütunu betik tarafından yazılır). İlk iki satırdaki
400'ler, uygulama 10 sn'de isteği kestikten sonra arka plandaki çağrının döndüğü hatadır.
Özetle Gemini tarafında 9 istek 400, 1 istek 503 döndü.

### Kök neden (BUG-001, https://github.com/Esratorun/fitdenge/issues/4)

Hiçbir fotoğraf modele ulaşıp değerlendirilmedi; başarısızlık fotoğraflardan bağımsızdır.
Koşudan sonra yapılan tek tanı isteği (elma_1.jpg) Gemini'nin 400 yanıtının gerekçesini verdi:

> INVALID_ARGUMENT – "The specified schema produces a constraint that has too many states for
> serving."

Yapılandırılmış çıktı şemasında besin adı, veritabanındaki **285 adın tamamını içeren bir
`enum`** ile, skor da `minimum`/`maximum` sınırlarıyla tanımlanmıştı. Gemini bu şemayı sunum
için fazla karmaşık bulup reddetti. **Mock testleri bu hatayı yakalayamadı:** birim testleri
sahte istemciyle çalışır ve mock gerçek servisin şema kurallarını uygulamaz (CO-04 gereği CI'da
gerçek servis çağrılmaz). Hatayı gerçek servisle yapılan bu ön deneme yakaladı.

**Düzeltme (`c340f79`):** Şemadan `enum` ve sayı sınırları çıkarıldı (`services/gemini_recognizer.py`).
Ad listesi yönergede verilmeye devam eder; adın veritabanında olması V-03 eşlemesiyle, skorun
0–1 aralığı `parse_candidates` ile, eşik BR-11 ile zaten sunucuda denetleniyordu. Yönerge metni
ve etiketler değiştirilmedi; değişiklik fotoğraflara göre yapılmış bir ayar değildir. Regresyon
testi `test_fr04_sema_gemini_durum_sinirini_asan_kisit_icermez` aynı kısıtın geri gelmesini
engeller.

### Koşu 1 sırasındaki ek gözlemler

1. **Ücretsiz katman günlük kotası (`gemini-3.8-flash`): günde 20 istek.** Tanı isteğinden
   sonraki istekler 429 RESOURCE_EXHAUSTED döndü (`quotaValue: 20`).
2. **Gecikme.** Koşu 1'den önce setin dışındaki girdilerle yapılan yoklamalar: yapay düz renkli
   görüntü → ServerError 504 (8.73 sn) ve 503 (7.77 sn); kısa metin istekleri 86.22, 65.13,
   15.87 ve 55.68 sn sürdü.
3. **Sete ait fotoğrafla yapılan diğer gerçek istekler** (sonuç seçmek için değil, doğrulama
   amaçlı): görüntü girişini doğrulayan şemasız bir istek (elma_1 → "Elma", 43.37 sn);
   tarayıcıda uçtan uca fotoğraf akışı denemesi (elma_1 → 504, 10.1 sn); koşu 1 sonrası tanı
   isteği (elma_1 → 400 ayrıntısı) ve `gercek_ai` işaretli entegrasyon testi (elma_1 → 429).

## Model değişikliği (koşu 2'den önce) – gerekçe

1. koşu Gemini 3.8 Flash ile yapıldı ve adaptör hatası nedeniyle ölçüm yapılamadı. 2. koşudan
önce, günlük 20 istek kotası (kalan ölçümler yaklaşık 90 istek gerektiriyor: TC-N-04 10,
TC-N-02 30, TC-N-05 50) ve ölçülen 16–86 sn gecikme (NFR-02 riski) gerekçesiyle Gemini 3.5
Flash Lite'a (`gemini-3.5-flash-lite`; yedek `gemini-3.1-flash-lite`) geçildi. **Karar ölçüm
sonucundan önce alınmıştır** (commit `f7e1019`, STP v1.9 §6). Model kimliği SDK model
listesinden ve resmi model sayfasından doğrulandı (kararlı; görüntü girişi ve yapılandırılmış
çıktı destekli). Düşünme düzeyi `minimal` (belgede bu modelin varsayılanı, "neredeyse kapalı");
önceki ayar `low` idi. Yönerge, şema, eşik ve etiketler değişmedi.

Koşu 2'den önce yeni modelin çalıştığını görmek için tek deneme isteği yapıldı (05.12.2026,
uygulama yolu): elma_1.jpg → "Elma (0.99)", **2.92 sn**, hata yok. Bu istek koşu 2'nin
sonuçlarına katılmadı.

## Koşu 2 – 05.12.2026 15:34:08 (Europe/Istanbul) – `gemini-3.5-flash-lite`

Ayrıntılar: `kosu2_rapor.md`, `kosu2_sonuclar.csv` (betik çıktısı, rakamlar değiştirilmedi).
Koşu bir kez yapıldı; tekrar edilmedi.

- İsabet: **8/10 = %80.00** – hedef ≥ %70: **karşılandı** (ön deneme; resmi ölçüm TC-N-05)
- Hata veren istek: **1/10** (menemen_1.jpg: Gemini `ServerError` 503 → uygulama 503).
  Hiçbir istekte BUG-001'in 400 şema hatası görülmedi.
- Süre (sn): min **1.78**, ortalama **2.62**, maks **3.94**
- p90 (nearest-rank): **3.73 sn** – hedef ≤ 5 sn: **karşılandı** (≤ 5 sn: 10/10). Bu yalnızca bir
  **ön göstergedir**: 10 örnekle, tek oturumda ve istemci tarafında ölçülmüştür; NFR-02'nin
  resmi ölçümü 30 fotoğrafla TC-N-02'dir.

| Fotoğraf | Beklenen | Gösterilen ilk 3 aday (skor) | Modelin ham adayları (skor) | İsabet | Süre (sn) |
|---|---|---|---|---|---|
| mercimek_corbasi_1.jpg | Mercimek çorbası | Ezogelin çorbası (0.95); Mercimek çorbası (0.85) | aynı | evet (2. sırada) | 1.90 |
| menemen_1.jpg | Menemen | – (503) | – (ServerError 503) | hayır | 2.03 |
| makarna_domates_soslu_1.jpg | Makarna (domates soslu) | Makarna (domates soslu) (0.98) | + Makarna (haşlanmış) (0.35) | evet | 1.78 |
| simit_1.jpg | Simit | Simit (0.99) | aynı | evet | 3.94 |
| elma_1.jpg | Elma | Elma (0.99) | aynı | evet | 2.89 |
| muz_1.jpg | Muz | Muz (0.99) | aynı | evet | 1.85 |
| cacik_1.jpg | Cacık | Haydari (0.95) | + Cacık (0.35) | hayır | 3.04 |
| lahmacun_1.jpg | Lahmacun | Lahmacun (0.98); Kıymalı pide (0.45) | + Lavaş (0.2) | evet | 2.76 |
| baklava_fistikli_1.jpg | Baklava (fıstıklı) | Baklava (fıstıklı) (0.99) | aynı | evet | 3.73 |
| manti_yogurtlu_1.jpg | Mantı (yoğurtlu) | Mantı (yoğurtlu) (0.99) | aynı | evet | 2.30 |

"Gösterilen" sütunu kullanıcının göreceği listedir (BR-11: skor ≥ 0.40, en fazla 3); 0.40
altındaki ham adaylar gösterilmez.

### Başarısız örneklerin analizi

- **cacik_1.jpg (model hatası):** Model fotoğrafı yüksek güvenle "Haydari" (0.95) olarak
  tanıdı; doğru besin "Cacık" ham adaylarda 0.35 skorla vardı ama BR-11 eşiğinin (0.40) altında
  kaldığı için gösterilmedi. Fotoğraftaki kıvamı koyu, üstü yağlı/otlu sunum haydari ve süzme
  yoğurda çok benzer; bu, seti seçerken öngörülen zorlayıcı durumdur. Eşik veya yönerge bu
  sonuca göre değiştirilmedi (BR-11 sabit 0.40).
- **menemen_1.jpg (servis hatası):** İstek Gemini'den `ServerError` 503 aldı (2.03 sn); model
  fotoğrafı değerlendirmedi, uygulama NFR-09'a uygun olarak 503 ve metinle arama yönlendirmesi
  verdi. Ölçüm kuralı gereği (Test_Design §7.1: servis hatası tekrar denenmez, isabetsiz sayılır,
  ayrıca raporlanır) isabetsiz sayıldı ve tekrar denenmedi. Bu, koşu 1'deki makarna
  örneğinde de görülen geçici servis tarafı hatadır; BUG-001 ile ilgisi yoktur. Resmi
  ölçümlerde servis hatalarının ayrıca raporlanması gerekir.
- **mercimek_corbasi_1.jpg (isabet, ama 2. sırada):** Model önce "Ezogelin çorbası" (0.95)
  dedi; doğru besin 2. sırada (0.85). NFR-03 ilk 3 adayı ölçtüğü için isabettir; ancak iki
  kırmızı mercimekli çorbanın görsel benzerliği resmi ölçümde de benzer karışıklıklar
  beklenmesi gerektiğini gösterir.

### Sonuç

Ön denemede NFR-03 ve NFR-02 ön göstergeleri karşılandı; RR-09 gereği Change Request
gerekmez. BUG-001'in retest'i bu koşudur: 10 isteğin hiçbiri 400 şema hatası vermedi, 9'u
hatasız yanıt döndü, 1'i servis tarafı 503 aldı. Retest yalnızca `gemini-3.5-flash-lite` ile
(düşünme düzeyi `minimal`, düzeltilmiş şema) yapılmıştır; koşu 1 ile koşu 2 arasında şema, model ve
düşünme düzeyi birlikte değiştiği için düzeltmenin `gemini-3.8-flash` ve yedek model
`gemini-3.1-flash-lite` ile çalıştığı bu retest'le gösterilmemiştir (bu iki modelle tekrarlanmadı). Kota: `gemini-3.5-flash-lite` ile günde 500
istek, TC-N-02 ve TC-N-05'in tek günde yapılmasına yetiyor.

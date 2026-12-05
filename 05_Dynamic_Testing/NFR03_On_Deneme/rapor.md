# NFR-03 ön denemesi (TC-N-04) – rapor

| | |
|---|---|
| Gereksinim | NFR-03 (doğru besin ilk 3 aday arasında ≥ %70), NFR-02 (p90 ≤ 5 sn, ön gösterge) |
| Test | TC-N-04 – 10 fotoğraflık ön deneme; %70 altında Change Request (RR-09) |
| Set | `02_Test_Planning/Test_Data/nfr03_on_deneme/` – 10 fotoğraf, `etiketler.csv` (lisans kaynaklı) |
| Fotoğraf hazırlığı | Uzun kenar 1600 px, JPEG kalite 85 (Pillow, yerinde küçültme) |
| Yol | Gerçek `GeminiFoodRecognizer` → 10 sn zaman aşımı (NFR-02, V-05) → V-03 eşlemesi → BR-11 (eşik 0.40, en fazla 3 aday) |
| Model | `gemini-3.8-flash` (google-genai 3.7.0), ücretsiz katman |
| Betik | `03_Application/scripts/nfr03_on_deneme.py --kosu N` |

Ön deneme seti bilerek gerçekçi ve kısmen zorlayıcı örneklerden seçilmiştir (ör. koyu kıvamlı cacık ile haydari/süzme yoğurt, bütün yumurtalı menemen ile sahanda yumurta benzerliği); kolay örnekler başarıyı olduğundan yüksek gösterirdi.

## Durum (05.12.2026)

**Koşu 1 geçersiz bir ölçümdür: 10 isteğin 10'u da hata verdi, isabet 0/10.** Kök neden
uygulamadaki bir kusurdur (aşağıda), model doğruluğu ölçülememiştir. Kusur düzeltildi; **koşu 2,
Gemini ücretsiz katmanının günlük istek kotası yenilenince (06.12.2026) yapılacaktır.** NFR-03
hakkında karar koşu 2'nin sonucuna göre verilecek; iki koşunun sonuçları da bu klasörde kalır.

## Koşu 1 – 05.12.2026 14:49:46 (Europe/Istanbul)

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

### Başarısız örneklerin analizi – kök neden

Hiçbir fotoğraf modele ulaşıp değerlendirilmedi; başarısızlık fotoğraflardan bağımsızdır.
Koşudan sonra yapılan tek tanı isteği (elma_1.jpg) Gemini'nin 400 yanıtının gerekçesini verdi:

> INVALID_ARGUMENT – "The specified schema produces a constraint that has too many states for
> serving."

Yapılandırılmış çıktı şemasında besin adı, veritabanındaki **285 adın tamamını içeren bir
`enum`** ile, skor da `minimum`/`maximum` sınırlarıyla tanımlanmıştı. Gemini bu şemayı sunum
için fazla karmaşık bulup reddetti. Birim testleri sahte istemciyle çalıştığı için bu kısıt
yakalanamamıştı (CO-04 gereği CI'da gerçek servis çağrılmaz).

**Düzeltme:** Şemadan `enum` ve sayı sınırları çıkarıldı (`services/gemini_recognizer.py`).
Ad listesi yönergede verilmeye devam eder; adın veritabanında olması V-03 eşlemesiyle, skorun
0–1 aralığı `parse_candidates` ile, eşik BR-11 ile zaten sunucuda denetleniyordu. Yönerge metni
ve etiketler değiştirilmedi; değişiklik fotoğraflara göre yapılmış bir ayar değildir. Yeni birim
testi `test_fr04_sema_gemini_durum_sinirini_asan_kisit_icermez` aynı kısıtın geri gelmesini
engeller.

Makarna fotoğrafındaki ServerError (503) servis tarafındadır. Gün içinde gecikme yoklamalarında
da 503/504 ve 16–86 sn süren yanıtlar gözlendi (aşağıda).

## Ön denemeyi etkileyen ek gözlemler

1. **Ücretsiz katman günlük kotası: model başına günde 20 istek.** Tanı isteğinden sonraki
   istekler 429 RESOURCE_EXHAUSTED döndü ("Generate content requests per day limit exceeded
   on Free Tier", `quotaValue: 20`, `gemini-3.8-flash`). Bu nedenle düzeltilmiş adaptörle koşu
   2 aynı gün yapılamadı. Resmi ölçümler (TC-N-02: 30 fotoğraf, TC-N-05: 50 fotoğraf) bu
   kotayla tek günde yapılamaz; ölçüm planı birden çok güne bölünmeli veya ücretli katman
   kullanılmalıdır (karar: ekip).
2. **Gecikme.** Koşu 1'den önce, setin dışındaki girdilerle yapılan yoklamalar: yapay düz
   renkli görüntü → ServerError 504 (8.73 sn) ve 503 (7.77 sn); kısa metin istekleri 86.22,
   65.13, 15.87 ve 55.68 sn sürdü. Aynı anda `gemini-3.5-flash` (kullanımdan kalkmış, 3.6'ya
   yönlendiriliyor) 3.68 sn'de yanıt verdi; kullanımdan kalkmış `gemini-3.7-flash` ise
   istekleri 3.8'e yönlendirdiği için 503 verdi. Model sayfalarına göre ücretsiz katmanda olan
   tek kararlı Flash modeli 3.8 olduğundan varsayılan model değiştirilmedi.
3. **Bu oturumda sete ait fotoğrafla yapılan diğer gerçek istekler** (sonuç seçmek için
   değil, doğrulama amaçlı): model seçiminde görüntü girişini doğrulayan bir istek (elma_1,
   küçültülmeden önce; şemasız, "hangi meyve var?" sorusu → "Elma", 43.37 sn; bu istek
   uygulamanın şemasını kullanmadığı için 400 kusurunu ortaya çıkaramazdı); tarayıcıda uçtan uca fotoğraf akışı denemesi
   (elma_1 → 504, 10.1 sn); koşu 1 sonrası tanı isteği (elma_1 → 400 ayrıntısı) ve
   `gercek_ai` işaretli entegrasyon testi (elma_1 → 429).

## Koşu 2 (bekliyor)

Kota yenilendiğinde (06.12.2026) aynı set, aynı etiketler ve aynı yönergeyle **bir kez**:

```
python scripts/nfr03_on_deneme.py --kosu 2
```

Sonuç ne olursa olsun `kosu2_rapor.md` / `kosu2_sonuclar.csv` olarak eklenecek, bu rapora
özet ve başarısız örneklerin analizi yazılacak; isabet %70'in altındaysa RR-09 gereği Change
Request açılacaktır.

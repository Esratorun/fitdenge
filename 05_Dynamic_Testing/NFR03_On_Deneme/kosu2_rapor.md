# NFR-03 ön denemesi (TC-N-04) – koşu 2

- Tarih-saat (Europe/Istanbul): 05.12.2026 15:34:08
- Model: `gemini-3.5-flash-lite` (google-genai SDK); zaman aşımı 10 sn (NFR-02, V-05)
- Set: 10 fotoğraf, `02_Test_Planning/Test_Data/nfr03_on_deneme/`; istekler arası bekleme 7 sn
- Yol: GeminiFoodRecognizer → V-03 eşlemesi → BR-11 (eşik 0.40, en fazla 3 aday)
- Süre: istemci tarafında tanıma çağrısının başından yanıt/hata anına kadar

## Özet

- İsabet (doğru besin ilk 3 aday arasında): **8/10 = %80.00** – hedef ≥ %70: **karşılandı**
- Hata veren istek: 1/10
- Süre (sn): min 1.78, ortalama 2.62, maks 3.94
- p90 (nearest-rank): **3.73 sn** – hedef ≤ 5 sn: **karşılandı** (≤ 5 sn: 10/10)

p90 ön göstergedir; resmi ölçüm 30 fotoğrafla yapılır (TC-N-02).

Ön deneme seti bilerek gerçekçi ve kısmen zorlayıcı örneklerden seçilmiştir (ör. koyu kıvamlı cacık ile haydari/süzme yoğurt, bütün yumurtalı menemen ile sahanda yumurta benzerliği); kolay örnekler başarıyı olduğundan yüksek gösterirdi.

## Fotoğraf başına sonuç

| Dosya | Beklenen | Gösterilen adaylar (skor) | İsabet | Süre (sn) | Hata | Servis |
|---|---|---|---|---|---|---|
| mercimek_corbasi_1.jpg | Mercimek çorbası | Ezogelin çorbası (0.95)<br>Mercimek çorbası (0.85) | evet | 1.90 | – | – |
| menemen_1.jpg | Menemen | – | hayır | 2.03 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. | Gemini isteği başarısız: ServerError (503) |
| makarna_domates_soslu_1.jpg | Makarna (domates soslu) | Makarna (domates soslu) (0.98) | evet | 1.78 | – | – |
| simit_1.jpg | Simit | Simit (0.99) | evet | 3.94 | – | – |
| elma_1.jpg | Elma | Elma (0.99) | evet | 2.89 | – | – |
| muz_1.jpg | Muz | Muz (0.99) | evet | 1.85 | – | – |
| cacik_1.jpg | Cacık | Haydari (0.95) | hayır | 3.04 | – | – |
| lahmacun_1.jpg | Lahmacun | Lahmacun (0.98)<br>Kıymalı pide (0.45) | evet | 2.76 | – | – |
| baklava_fistikli_1.jpg | Baklava (fıstıklı) | Baklava (fıstıklı) (0.99) | evet | 3.73 | – | – |
| manti_yogurtlu_1.jpg | Mantı (yoğurtlu) | Mantı (yoğurtlu) (0.99) | evet | 2.30 | – | – |

Başarısız örneklerin analizi: `rapor.md`.

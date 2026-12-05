# NFR-03 ön denemesi (TC-N-04) – koşu 1

> Betik çıktısıdır (`scripts/nfr03_on_deneme.py`, `--kosu` seçeneği eklenmeden önceki sürüm); dosya adları sonradan `kosu1_` önekiyle değiştirildi, başlık ve son bölüm bu nota göre düzeltildi. Rakamlara dokunulmadı.

- Tarih-saat (Europe/Istanbul): 05.12.2026 14:49:46
- Model: `gemini-3.8-flash` (google-genai SDK); zaman aşımı 10 sn (NFR-02, V-05)
- Set: 10 fotoğraf, `02_Test_Planning/Test_Data/nfr03_on_deneme/`; istekler arası bekleme 7 sn
- Yol: GeminiFoodRecognizer → V-03 eşlemesi → BR-11 (eşik 0.40, en fazla 3 aday)
- Süre: istemci tarafında tanıma çağrısının başından yanıt/hata anına kadar

## Özet

- İsabet (doğru besin ilk 3 aday arasında): **0/10 = %0.00** – hedef ≥ %70: **KARŞILANMADI**
- Hata veren istek: 10/10
- Süre (sn): min 2.77, ortalama 6.83, maks 10.01
- p90 (nearest-rank): **10.01 sn** – hedef ≤ 5 sn: **KARŞILANMADI** (≤ 5 sn: 3/10)

p90 ön göstergedir; resmi ölçüm 30 fotoğrafla yapılır (TC-N-02).

Ön deneme seti bilerek gerçekçi ve kısmen zorlayıcı örneklerden seçilmiştir (ör. koyu kıvamlı cacık ile haydari/süzme yoğurt, bütün yumurtalı menemen ile sahanda yumurta benzerliği); kolay örnekler başarıyı olduğundan yüksek gösterirdi.

## Fotoğraf başına sonuç

| Dosya | Beklenen | Gösterilen adaylar (skor) | İsabet | Süre (sn) | Hata |
|---|---|---|---|---|---|
| mercimek_corbasi_1.jpg | Mercimek çorbası | – | hayır | 10.01 | 504 Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın. |
| menemen_1.jpg | Menemen | – | hayır | 10.01 | 504 Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın. |
| makarna_domates_soslu_1.jpg | Makarna (domates soslu) | – | hayır | 2.77 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |
| simit_1.jpg | Simit | – | hayır | 7.74 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |
| elma_1.jpg | Elma | – | hayır | 3.49 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |
| muz_1.jpg | Muz | – | hayır | 9.04 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |
| cacik_1.jpg | Cacık | – | hayır | 4.33 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |
| lahmacun_1.jpg | Lahmacun | – | hayır | 9.02 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |
| baklava_fistikli_1.jpg | Baklava (fıstıklı) | – | hayır | 6.35 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |
| manti_yogurtlu_1.jpg | Mantı (yoğurtlu) | – | hayır | 5.58 | 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. |

Başarısız örneklerin analizi ve kök neden: `rapor.md`.

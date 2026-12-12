# NFR-02 resmi ölçümü (TC-N-02)

- Tarih-saat (Europe/Istanbul): 12.12.2026 14:02:40
- Model: `gemini-3.5-flash-lite`; zaman aşımı 10 sn (V-05); istekler arası 7 sn
- Kural: Test_Design §7.1 (tek deneme; 503/504 tekrar yok, başarısız sayılır)

## Özet

- ≤ 5 sn ve servis hatasız: **13/30 = %43.33** – hedef ≥ %90: **KARŞILANMADI**
- p90 (nearest-rank): 10.03 sn; min 2.40, maks 291.72
- Servis hatası (503/504): 6

## Servis hataları (§7.1, ayrıca)

- pexels-enginakyurt-8272622.jpg: 504 Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın. (10.03 sn)
- pexels-furkan-tumer-1560109-7439809.jpg: 504 Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın. (10.02 sn)
- pexels-garley-gibson-447183984-15481449.jpg: 504 Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın. (10.03 sn)
- pexels-garley-gibson-447183984-15481458.jpg: 504 Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın. (291.72 sn)
- pexels-kubra-dogu-80605500-8881989.jpg: 503 Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın. (9.48 sn)
- pexels-mikegz-400576129-14941252.jpg: 504 Besin tanıma servisi 10 saniye içinde yanıt vermedi. Lütfen metinle arama yapın. (10.03 sn)

Fotoğraf başına sonuç: `sonuclar.csv`.

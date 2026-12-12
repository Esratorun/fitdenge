# NFR-01 yük testi – ham sonuç özeti (TC-N-01)

Üretim: `scripts/nfr01_yuk_testi.py`, 2026-12-12T03:21:00+03:00. Sayılar araç çıktısıdır; elle değiştirilmez.

| Alan | Değer |
|---|---|
| commit | eae05ea |
| dal | test/adim8-sistem |
| python | 3.12.9 |
| locust | 2.48.0 |
| sqlite | 3.45.3 |
| isletim_sistemi | Windows-11-10.0.26300-SP0 |
| islemci | AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD |
| yük verisi | {"gonderi": 1000, "onayli_uzman": 50, "besin": 285, "yuk_kullanicisi": 20, "takip": 200, "aktif_abonelik": 20, "mesaj": 120} |
| sunucu | uvicorn tek süreç, 127.0.0.1, açılış 3.1 sn |
| sunucu log | {"satir": 0, "ERROR": 0, "Traceback": 0} |

## AnaYuk (2026-12-12T03:10:57+03:00 – 2026-12-12T03:15:58+03:00)

Komut: `-m locust -f tests/nfr/locustfile.py --headless -u 20 -r 5 -t 5m --host <host> --csv <cikti>\ana --only-summary --stop-timeout 15 AnaYuk` · Locust çıkış kodu 0

| Uç nokta | İstek | Hatalı | Hata % | Ort. ms | p50 ms | p95 ms | Maks ms | Locust %95 | p95 ≤ 2000 | Hata ≤ %1 |
|---|---|---|---|---|---|---|---|---|---|---|
| akis_listeleme | 1956 | 0 | 0.0 | 8.3 | 7.4 | 11.8 | 85.0 | 12 | Evet | Evet |
| uzman_listeleme | 995 | 0 | 0.0 | 21.0 | 17.1 | 32.7 | 145.0 | 33 | Evet | Evet |
| besin_arama | 1002 | 0 | 0.0 | 8.4 | 6.7 | 11.7 | 143.2 | 12 | Evet | Evet |

## OdaYoklama (2026-12-12T03:15:58+03:00 – 2026-12-12T03:21:00+03:00)

Komut: `-m locust -f tests/nfr/locustfile.py --headless -u 20 -r 5 -t 5m --host <host> --csv <cikti>\oda --only-summary --stop-timeout 15 OdaYoklama` · Locust çıkış kodu 0

| Uç nokta | İstek | Hatalı | Hata % | Ort. ms | p50 ms | p95 ms | Maks ms | Locust %95 | p95 ≤ 2000 | Hata ≤ %1 |
|---|---|---|---|---|---|---|---|---|---|---|
| oda_yoklama | 600 | 0 | 0.0 | 17.3 | 17.4 | 22.1 | 63.8 | 22 | Evet | Evet |

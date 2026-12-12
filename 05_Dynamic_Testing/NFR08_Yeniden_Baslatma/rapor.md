# NFR-08 gerçek yeniden başlatma + NFR-04 / NFR-09 kontrolleri – ham sonuç

Üretim: `scripts/nfr08_yeniden_baslatma.py`, 2026-12-12T04:32:10+03:00; commit eae05ea (test/adim8-sistem). Sayılar araç çıktısıdır.

Süreç A pid 24152 (açılış 1.86 sn) → durdurma {'yontem': 'Popen.terminate (Windows TerminateProcess / POSIX SIGTERM)', 'cikis_kodu': 1, 'port_kapali': True, 'zaman': '2026-12-12T04:32:07+03:00'} → süreç B pid 18868 (açılış 1.79 sn).

| Kontrol | Sonuç |
|---|---|
| TC-N-20 süreç gerçekten durdu | Geçti |
| TC-N-20 kayıtlar korunur (eski oturum) | Geçti |
| TC-N-20 kayıtlar korunur (yeni giriş) | Geçti |
| TC-N-06 tüm parolalar bcrypt, cost ≥ 10 | Geçti |
| TC-N-06 düz metin parola yok | Geçti |
| NFR-09 hata kodları | Geçti |
| NFR-09 {code, message, fieldErrors} | Geçti |
| NFR-09 yanıtta stack trace/SQL yok | Geçti |
| TC-N-23 AI kapalıyken diğer işlevler | Geçti |
| NFR-09 log zaman damgalı | Geçti |

Karşılaştırılan kayıt grupları: kullanici, ogun, su, egzersiz, abonelik, oda, mesajlar, gonderiler

NFR-04 veritabanı: `{"kullanici": 3, "bcrypt_bicimli": 3, "en_dusuk_cost": 12, "duz_metin_parola_bulundu": false}`

NFR-09 hata yanıtları:

| Senaryo | Kod | Anahtarlar | Sızıntı |
|---|---|---|---|
| tanima_ai_kapali | 503 | ['code', 'fieldErrors', 'message'] | - |
| olmayan_kaynak_404 | 404 | ['code', 'fieldErrors', 'message'] | - |
| gecersiz_govde_400 | 400 | ['code', 'fieldErrors', 'message'] | - |
| bozuk_json_400 | 400 | ['code', 'fieldErrors', 'message'] | - |
| oturumsuz_401 | 401 | ['code', 'fieldErrors', 'message'] | - |

AI kapalıyken çalışan işlevler: `{'metinle_arama': 200, 'su': 201, 'egzersiz_tahmin': 200, 'abonelikler': 200, 'topluluk': 200}`

Log: `{"satir": 1, "zaman_damgali_kayit": 1, "ilk_kayit": "2026-12-12T04:32:04.629+03:00 INFO fitdenge.admin FR-20: admin 1, 2 numaralı hesabı ekledi (DIETITIAN)", "zaman_damgasiz_kayit_basi": []}`

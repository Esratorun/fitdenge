# NFR-04 şifre saklama kod incelemesi (TC-N-07)

| Alan | Değer |
|---|---|
| TC | TC-N-07 (NFR-04, Test_Design §7) – manuel kod incelemesi |
| Sürüm / commit | v1.0-aday; uygulama kodu `main` 18dacdd (dal `test/adim8-sistem`) |
| Tarih | 12.12.2026 |
| İnceleyen | Esra Torun (Claude Code) |
| Yöntem | Kaynak okuma + `grep` ile tüm log çağrılarının listesi (`src/fitdenge` altında `logger.` / `logging.`) |

## Kontrol listesi

| # | Kontrol | Kanıt (dosya:satır) | Sonuç |
|---|---|---|---|
| 1 | Hash fonksiyonu bcrypt, cost ≥ 10 | `src/fitdenge/core/security.py:18` `BCRYPT_COST = 12`; `:26-28` `bcrypt.hashpw(..., bcrypt.gensalt(rounds=BCRYPT_COST))` | Uygun (cost 12) |
| 2 | Tuz her özette yeni (gensalt) | `security.py:28` | Uygun |
| 3 | 72 bayt sınırı FR-01 parolalarını kesmiyor | `security.py:21-23` SHA-256 + base64 ön özet (44 bayt) – PR #2 bulgusu 3 | Uygun |
| 4 | Doğrulama sabit kod yolu (kullanıcı yoksa da bcrypt) | `src/fitdenge/services/auth.py:70-78` `_dummy_hash()` – V-50, TC-N-27 | Uygun |
| 5 | Veritabanında yalnızca özet | `src/fitdenge/models/account.py:48-49` `password_hash String(60)`; düz metin sütun yok | Uygun |
| 6 | Oturum token'ı düz saklanmıyor | `services/auth.py:3-5, 34-36, 67` – tarayıcıda rastgele token, veritabanında özeti | Uygun |
| 7 | Log çağrılarında şifre/token yok | 14 log çağrısı incelendi: `core/errors.py:224` (yalnızca yöntem + yol + istisna), `services/admin_users.py:215/247/262/306` (yalnızca admin ve hesap id'si; şifre atamada şifre yazılmıyor – V-50), `services/food_recognition.py:107/111/114`, `gemini_recognizer.py:157` (yalnızca hata türü/kodu; API anahtarı yok), `community.py:194`, `subscriptions.py:78`, `health.py:27`, `main.py:62` | Uygun – hiçbirinde istek gövdesi, şifre, token veya anahtar yok |
| 8 | Gerçek sunucu log'unda şifre yok | `05_Dynamic_Testing/NFR08_Yeniden_Baslatma/` – ölçümde kullanılan rastgele parolalar veritabanı dosyasında düz metin olarak aranır (kanit.json `nfr04_db`) | Bkz. NFR-08 kanıtı |

## Sonuç

Bulgu yok. Şifre saklama NFR-04'e uygun (bcrypt cost 12 ≥ 10); şifre ve token log'a yazılmıyor.
Veritabanı kaydı denetimi otomatik olarak TC-N-06'da (pytest) ve gerçek sunucu verisinde
(`scripts/nfr08_yeniden_baslatma.py`) yapılır.

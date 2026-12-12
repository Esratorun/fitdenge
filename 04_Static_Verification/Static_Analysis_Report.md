# FitDenge – Statik Analiz Raporu (Static Analysis Report)

## 1. Belge bilgisi

| Alan | Değer |
|---|---|
| Proje | FitDenge – "Yazılım Doğrulama ve Geçerleme" dersi final projesi |
| Depo | https://github.com/Esratorun/fitdenge |
| Sürüm | v1.1 – 12.12.2026 (§5.3 CI özeti: startup_failure ve cancelled koşular eklendi, PR #30 incelemesi 30.8; ölçülen kod ve araç sonuçları değişmedi); v1.0 – 12.12.2026 (ilk sürüm) |
| Ölçülen kod | `main` 018f2c2 (PR #29 merge'ü; v1.1 etiketi 1f5abe0 + BUG-011 düzeltmesi PR #28 ve ölçüm belgeleri PR #29) |
| Hazırlayan | Esra Torun (araç koşuları ve rapor metni Claude Code ile; sayıların tamamı aşağıdaki araç çıktılarından kopyalanmıştır) |
| Klasör | `04_Static_Verification/` (yönerge 4.3); ham çıktılar `04_Static_Verification/Static_Analysis/` |
| İlgili gereksinim | NFR-10 (fonksiyon başına cyclomatic complexity ≤ 10; statik analiz hatası yok), TC-N-25; CLAUDE.md kural 8 |
| Tarih/saat | Europe/Istanbul |

## 2. Amaç ve kapsam

Bu rapor FitDenge uygulama kodunun statik analiz sonuçlarını (Ruff lint ve biçim denetimi, Radon karmaşıklık ve bakım yapılabilirlik ölçümleri) ve bu sonuçların proje boyunca nasıl değiştiğini kayıt altına alır. Kod incelemesi bulguları ayrı belgededir (`Code_Review_Report.md`).

**Kapsam:** `03_Application/` – CI ile aynı (`.github/workflows`, "Ruff lint", "Ruff format kontrolü", "Radon karmaşıklık kontrolü" adımları).

| Araç | Kapsam | Ayar kaynağı |
|---|---|---|
| Ruff lint / format | `03_Application/` altındaki tüm `.py` dosyaları (`src`, `tests`, `scripts`, `seed`, `alembic/env.py`); `alembic/versions` hariç (`extend-exclude`) | `03_Application/pyproject.toml` `[tool.ruff]` |
| Radon cc / mi / raw | `src/fitdenge` (uygulama kodu) | CI komutu `radon cc -s -a src/fitdenge` |
| `scripts/check_complexity.py` | `src/fitdenge` – yalnızca fonksiyon ve metotlar (sınıf toplamı çift sayılmaz); CC > 10 varsa çıkış kodu 1 | Betikteki `MAX_COMPLEXITY = 10` |

Kapsam dışı: `02_Test_Planning/source/` altındaki belge üretici betikler CI'da denetlenmez; bilgi amaçlı koşu Bölüm 6.3'te.

## 3. Araçlar, sürümler ve ayarlar

| Araç | Sürüm | Not |
|---|---|---|
| Ruff | 0.17.6 | `requirements-dev.txt` ve `constraints.txt`'de sabit (1977538'den beri aynı sürüm) |
| Radon | 6.0.1 | `requirements-dev.txt` ve `constraints.txt`'de sabit |
| Python | 3.12.9 (yerel `.venv`) | CI Python 3.12 |

Ruff kural seçimi (`[tool.ruff.lint]`): `E`, `W` (pycodestyle), `F` (pyflakes), `I` (isort), `B` (bugbear), `UP` (pyupgrade), `N` (adlandırma), `SIM` (sadeleştirme), `C90` (McCabe, `max-complexity = 10`). Satır uzunluğu 100, hedef `py312`. Dosya bazlı istisna: `src/fitdenge/api/*.py` için `B008` (FastAPI `Depends()` varsayılan argümanı).

Komutlar (`03_Application/` içinde, salt okunur; Ruff önbelleği yazılmasın diye `--no-cache`):

```
ruff check . --no-cache
ruff format --check . --no-cache
radon cc -s -a src/fitdenge
radon cc -s -n C src/fitdenge
radon mi -s src/fitdenge
radon raw -s src/fitdenge
python scripts/check_complexity.py
```

## 4. Güncel sonuç (main 018f2c2, 12.12.2026)

| Ölçüt | Sonuç | Kanıt |
|---|---|---|
| Ruff lint | `All checks passed!` (0 bulgu) | `Static_Analysis/ruff_check.txt` |
| Ruff biçim | `209 files already formatted` (0 dosya yeniden biçimlenecek) | `Static_Analysis/ruff_format_check.txt` |
| Radon cc (tüm bloklar) | 571 blok (sınıf, fonksiyon, metot); ortalama A (1.8581436077057794) | `Static_Analysis/radon_cc.txt` |
| Fonksiyon/metot CC | 416 fonksiyon/metot; ortalama 2.09 (A); en yüksek 9 – `services/experts.py:252` `reapply_block`; CC > 10 olan **0** | `Static_Analysis/check_complexity.txt` |
| CC sıra dağılımı (fonksiyon/metot) | A (1–5): 399; B (6–10): 17; C ve üstü (≥ 11): 0 | `radon cc -s -n C` çıktısı boş |
| Bakım yapılabilirlik (MI) | 67 dosyanın 67'si A; en düşük üç: `services/experts.py` 39.49, `services/community.py` 40.22, `services/rooms.py` 42.38 | `Static_Analysis/radon_mi.txt` |
| Boyut (`radon raw`, toplam) | LOC 8506, LLOC 4832, SLOC 5619, yorum satırı 260, tek satırlık yorum 508, çok satırlı metin 705, boş 1674 | `Static_Analysis/radon_raw.txt` |

**Sonuç: temiz.** Kapsam içinde kalan Ruff bulgusu, biçim farkı veya CC > 10 fonksiyon yoktur (NFR-10, TC-N-25 hedefi karşılanıyor).

### 4.1 En yüksek karmaşıklığa sahip fonksiyonlar (CC ≥ 7)

| CC | Dosya:satır | Fonksiyon |
|---|---|---|
| 9 | `services/experts.py:252` | `reapply_block` |
| 8 | `api/auth.py:76` | `read_body` |
| 8 | `services/community.py:307` | `feed_context` |
| 8 | `services/rooms.py:306` | `_rewrite_from_today` |
| 7 | `api/rooms.py:214` | `get_client_logs` |
| 7 | `services/community.py:161` | `validate_post` |
| 7 | `services/food_recognition.py:171` | `select_candidates` |
| 7 | `services/gemini_recognizer.py:90` | `parse_candidates` |

BUG-011 düzeltmesiyle (PR #28) eklenen/değişen fonksiyonlar: `_RecognitionJob.run` 5, `recognize_with_timeout` 4, `prepare_image` 3, `_RecognitionJob.finish` 2, `_rgb` 2, `_shrink` 1, `_RecognitionJob.__init__` 1 (kaynak: `check_complexity.measure` ölçümü, 018f2c2).

## 5. Önce–sonra karşılaştırması

### 5.1 Anlık görüntüler (aynı araç sürümleriyle yeniden koşu)

Her satır, ilgili commit'in `03_Application/` klasörü `git archive` ile geçici bir klasöre çıkarılıp **o commit'in** `pyproject.toml` ayarlarıyla koşulmuştur (çalışma ağacına ve veritabanına dokunulmadı). Ham çıktı: `Static_Analysis/gecmis_kosular.txt`.

| Commit (tarih) | Bağlam | Ruff lint | Ruff biçim | Radon blok / ort. | Fonksiyon/metot / ort. / en yüksek CC | CC > 10 |
|---|---|---|---|---|---|---|
| 1977538 (03.12) | CI iş akışı eklendi (altyapı) | Temiz | 44 dosya, fark yok | 103 / 1.67 | 53 / 1.94 / 6 (`to_decimal`) | 0 |
| 9755b3e (06.12) | PR #12 dalı, biçim düzeltmesinden önce | Temiz | **1 dosya yeniden biçimlenecek** (`tests/integration/test_ui_uzman_sayfalari.py:208`), 137 dosya fark yok | 353 / 1.78 | 248 / 2.00 / 9 (`reapply_block`) | 0 |
| 40dccd2 (06.12) | Biçim düzeltmesi (PR #12) | Temiz | 138 dosya, fark yok | 353 / 1.78 | 248 / 2.00 / 9 | 0 |
| 626ffea (12.12) | **v1.0** etiketi (PR #24 merge'ü) | Temiz | 200 dosya, fark yok | 549 / 1.84 | 396 / 2.08 / 9 | 0 |
| 1f5abe0 (12.12) | **v1.1** etiketi (PR #25 merge'ü) | Temiz | 208 dosya, fark yok | 564 / 1.85 | 410 / 2.09 / 9 | 0 |
| efb4df5 (12.12) | BUG-011 düzeltmesinden önce (PR #28'in temeli) | Temiz | 208 dosya, fark yok | 564 / 1.85 | 410 / 2.09 / 9 | 0 |
| 018f2c2 (12.12) | Güncel main (PR #29 merge'ü) | Temiz | 209 dosya, fark yok | 571 / 1.86 | 416 / 2.09 / 9 | 0 |

Ortalamalar Radon çıktısındaki değerin iki basamağa yuvarlanmış hâlidir (ör. 1.8581436… → 1.86); tam değerler ham çıktıda.

### 5.2 Depodaki önceki kayıtlarla tutarlılık

| Kayıt | Depodaki değer | Bu raporun yeniden koşusu |
|---|---|---|
| v1.0 – `05_Dynamic_Testing/Coverage_Report/radon_cc.txt`, `ruff.txt` (0504061; System_Test_Report TC-N-25) | 549 blok, ortalama A (1.837887067395264); en yüksek 9 `reapply_block`; Ruff `All checks passed!` | 626ffea: aynı (549 / 1.837887067395264 / 9; temiz) |
| v1.1 – `05_Dynamic_Testing/Coverage_Report/v1.1/radon_cc_v1.1.txt`, `ruff_v1.1.txt` (Regression_Test_Report §1) | 564 blok, ort. A (1,85), en yüksek 9; Ruff `All checks passed!` | 1f5abe0: aynı (564 / 1.849290780141844 / 9; temiz) |

### 5.3 CI geçmişi

GitHub Actions'ta listelenen 114 iş akışı koşusu (`gh run list --limit 200`, 12.12.2026, PR #30'un `c02d563` koşuları dahil; döküm `Static_Analysis/ci_kosulari.txt`): **95 success, 2 failure, 1 startup_failure, 16 cancelled** (v1.0'da 112 koşu ve yalnızca 2 başarısız yazılmıştı; startup_failure ve cancelled sayıları [PR #30 incelemesi 30.8](https://github.com/Esratorun/fitdenge/pull/30#pullrequestreview-6314447828) üzerine eklendi).

- **failure (2):** 47400221705 ve 47400207393, ikisi de `feat/altyapi` a09e2a6 (PR #2) ve başarısız adım **"Testler ve kapsam (pytest + pytest-cov, branch açık)"**.
- **startup_failure (1):** 47900661741, `docs/raporlar-hulya` 39450a6 (PR #11, pull_request olayı, 07.12.2026 22:28). Hiçbir iş (job) başlamadı (`jobs` toplamı 0); `gh run view` çıktısı "workflow file issue" olasılığını belirtiyor, kesin neden kayıtta yok. Aynı dalda sonraki koşu yok (dal 07.12.2026'da silindi).
- **cancelled (16):** 8 commit'in push + pull_request koşu çiftleri (`5a2304c`; `c276ea0`, `411eeed`, `45a6127`; `32b071a`, `12c14c7`; `95b4d13`; `53e70e2`). İş akışındaki `concurrency` ayarı (`cancel-in-progress: true`, grup `ci-<workflow>-<ref>`) nedeniyle aynı dala yeni commit gelince önceki koşu iptal edildi: her iptal, aynı dalda yeni koşu başladıktan 12–20 sn sonradır. `5a2304c` koşuları PR #11'deki force push'la (00:09) iptal edildi (Individual_Contributions §1).

Ruff lint, Ruff format veya Radon karmaşıklık adımında başarısız koşu yoktur.

## 6. Bulgular

### 6.1 Düzeltilen bulgular

| # | Araç / kural | Yer | Bulgu | Düzeltme | Kanıt |
|---|---|---|---|---|---|
| SA-1 | Ruff format (`ruff format --check`) | `03_Application/tests/integration/test_ui_uzman_sayfalari.py:208` ve `:226` (`parametrize` listesi ve uzun `assert`) | 0c5f0e7'de (PR #9 notu 4 düzeltmesi, PR #12 dalı) eklenen test kodu Ruff biçimine uymuyordu; 9755b3e anlık görüntüsünde "1 file would be reformatted" | 40dccd2 – "test(m4): PR #9 notu 4 arayüz testinin Ruff biçimi (BR-07)"; davranış değişmedi | `gecmis_kosular.txt` 9755b3e ve 40dccd2 bölümleri. Bu iki commit için CI koşusu yok (`gh run list`'te bulunmadı): bulgu push'tan önce yerel denetimde yakalandı, main'e hiç girmedi |

Başka düzeltilmiş statik analiz bulgusu depoda kayıtlı değildir: commit mesajlarında Ruff/Radon düzeltmesine ait başka kayıt yok (`git log --grep` ile "ruff", "radon", "karmaşıklık", "complexity", "C901", "lint", "noqa", "I001", "format" arandı) ve CI'da statik analiz adımı hiç başarısız olmadı (5.3). Ruff ve Radon kapıları 1977538'den (03.12.2026, altyapı) beri CI'da zorunlu olduğu için kurallara uymayan kod birleştirilmedi; bu nedenle "önce" sütununda main'de bulgu görünmüyor.

İlgili kod incelemesi bulgusu: PR #2 bulgu 2.6 (karmaşıklık kapısı vardı, kapsam kapısı yoktu) – kapsam kapısı eklendi (`Code_Review_Report.md` 6.1).

### 6.2 Kalan bulgular (kapsam içi)

Yok – **temiz** (Bölüm 4).

### 6.3 Bilgi amaçlı: kapsam dışı belge üretici betikler

`02_Test_Planning/source/` (belge üretici betikler; uygulama kodu değil, CI'da denetlenmez) `03_Application/pyproject.toml` ayarlarıyla bilgi amaçlı denetlendi: 181 bulgu – E501 satır uzunluğu 173, I001 import sırası 3, B905 `zip()` `strict` yok 3, C901 karmaşıklık 1 (`tc_source.py:591` `validate`, 17 > 10), F541 1 (`Static_Analysis/kapsam_disi_belge_betikleri_ruff.txt`). Bu betikler NFR-10 kapsamında değildir ve bu raporda düzeltilmemiştir; teslimden önce düzeltilip düzeltilmeyeceği ekip kararıdır.

## 7. Değerlendirme

- NFR-10'un statik analiz kısmı (CC ≤ 10, Ruff hatası yok) projenin her ölçülen anlık görüntüsünde sağlandı; en yüksek fonksiyon karmaşıklığı M4'ten (06.12) beri 9'da (`reapply_block`) kaldı.
- Kod 53 fonksiyon/metottan (1977538) 416'ya büyürken fonksiyon başına ortalama CC 1.94 → 2.09 aralığında kaldı; v1.1 (CR-01, FR-21) ve BUG-011 düzeltmesi en yüksek CC'yi artırmadı.
- Bakım yapılabilirlik indeksinde en düşük dosyalar en büyük servis modülleridir (`experts.py`, `community.py`, `rooms.py`); üçü de A sınıfındadır.
- Sınırlamalar: Statik analiz yalnızca Ruff ve Radon ile yapıldı; güvenlik odaklı statik tarayıcı (ör. Bandit) proje araç listesinde yoktur ve kullanılmadı – parola/oturum güvenliği NFR-04 kod incelemesiyle değerlendirildi (`NFR-04_Sifre_Kod_Incelemesi.md`). JavaScript dosyaları (`static/js`) Ruff/Radon kapsamında değildir; arayüz kodu testler ve kod incelemesiyle doğrulandı.

## 8. Kanıt dosyaları (`04_Static_Verification/Static_Analysis/`)

| Dosya | İçerik |
|---|---|
| `ruff_check.txt` | `ruff check . --no-cache` (018f2c2) |
| `ruff_format_check.txt` | `ruff format --check . --no-cache` (018f2c2) |
| `radon_cc.txt` | `radon cc -s -a src/fitdenge` (018f2c2) |
| `radon_mi.txt` | `radon mi -s src/fitdenge` (018f2c2) |
| `radon_raw.txt` | `radon raw -s src/fitdenge` (018f2c2) |
| `check_complexity.txt` | `python scripts/check_complexity.py` (018f2c2) |
| `gecmis_kosular.txt` | Bölüm 5.1'deki yedi anlık görüntünün koşuları |
| `ci_kosulari.txt` | Bölüm 5.3: `gh run list --limit 200` dökümü (114 koşu, sonuç özeti) |
| `kapsam_disi_belge_betikleri_ruff.txt` | Bölüm 6.3 bilgi amaçlı koşu |

# FitDenge

"Yazılım Doğrulama ve Geçerleme" dersi final projesi.

## Proje özeti

FitDenge; kullanıcıların kalori, su ve egzersiz takibini yapabildiği, onaylı
uzmanlara abone olup onlarla özel odada görüşebildiği ve bir topluluk alanında
etkileşime girebildiği bir sağlıklı yaşam uygulamasıdır. Gereksinimlerin tek
doğruluk kaynağı `01_Requirements/SRS.pdf` (SRS v1.0) belgesidir.

## Ekip ve roller

| Rol | Kişiler |
|---|---|
| Geliştirici / QA ekibi | Esra Torun, Hülya Cerit |
| İşveren ekip (gereksinim sahibi) | Alper Serin, Rabia Kayıkcı |

## Teknoloji ve sürümler

Doğrudan bağımlılıklar `03_Application/requirements.txt` ve `requirements-dev.txt`
dosyalarında `==` ile sabitlenmiştir. Dolaylı bağımlılıklar dahil kurulan **tüm** paketlerin
sürümleri `03_Application/constraints.txt` kilit dosyasındadır; kurulum her zaman bu dosyayla
yapılır (STP §6).

| Bileşen | Araç | Sürüm |
|---|---|---|
| Dil | Python | 3.12 (yerel 3.12.9) |
| Web çatısı | FastAPI (Starlette), Uvicorn | 0.165.1 (1.10.0), 0.55.0 |
| ORM / migration | SQLAlchemy, Alembic | 2.1.9, 1.20.1 |
| Veritabanı | SQLite | yerel 3.45.3 |
| Doğrulama / ayarlar | Pydantic, pydantic-settings | 2.14.4, 2.16.4 |
| Parola özeti (NFR-04) | bcrypt (cost 12, SHA-256 ön özetle) | 5.1.0 |
| Saat dilimi verisi | tzdata | 2026.6 |
| Test / kapsam | pytest, pytest-cov, coverage, httpx | 9.2.0, 7.1.0, 7.18.0, 0.29.0 |
| Statik analiz | Ruff, Radon | 0.17.6, 6.0.1 |
| Yük testi | Locust | 2.48.0 |
| AI görüntü tanıma | Google Gemini (`gemini-3.5-flash-lite`), google-genai | 3.7.0 |
| Görsel küçültme (FR-04, V-62; uygulama bağımlılığı, `requirements.txt`) | Pillow | 13.0.0 |
| CI | GitHub Actions (`ubuntu-latest`, Python 3.12) | – |

[![CI](https://github.com/Esratorun/fitdenge/actions/workflows/ci.yml/badge.svg)](https://github.com/Esratorun/fitdenge/actions/workflows/ci.yml)

## Kurulum

Tüm uygulama komutları `03_Application/` klasöründe çalıştırılır. Sanal ortam depo
kökündeki `.venv` klasörüdür.

**Windows (PowerShell):**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
cd 03_Application
python -m pip install -r requirements-dev.txt -c constraints.txt
```

**Linux / macOS:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
cd 03_Application
python -m pip install -r requirements-dev.txt -c constraints.txt
```

`requirements-dev.txt` uygulama bağımlılıklarını (`requirements.txt`) ve uygulama
paketinin kendisini (`pip install -e .`) da kurar. Yalnızca çalıştırmak için
`python -m pip install -r requirements.txt -c constraints.txt` yeterlidir.

**Kilit dosyası (`constraints.txt`):** `requirements*.txt` neyin kurulacağını,
`constraints.txt` hangi sürümün kurulacağını söyler; FastAPI'nin dolaylı bağımlılığı gibi
sabitlenmemiş bir paketin CI'da yeni sürümle gelip yerelde görünmeyen bir hataya yol açması
böylece önlenir. `python scripts/check_constraints.py` kurulu her paketin kilitte aynı
sürümle bulunduğunu denetler (CI'da kurulumdan hemen sonra çalışır; yerel ortamda belge
araçları – `02_Test_Planning/source/requirements-docs.txt` – kuruluysa onları "kilitte yok"
diye listeler, bu beklenen durumdur). Bir doğrudan bağımlılık değiştiğinde kilit, temiz bir
Python 3.12 sanal ortamında `python -m pip install -r requirements-dev.txt` ve
`python -m pip freeze --exclude-editable` ile yeniden üretilir; platforma özgü paketler
(`colorama`, `pywin32`) `; sys_platform == "win32"` işaretçisiyle yazılır.

### .env hazırlama

Depo kökündeki `.env.example` dosyasını `.env` olarak kopyalayın ve değerleri doldurun.
`.env` git dışıdır; gerçek parola, token veya anahtar depoya eklenmez.

| Değişken | Açıklama |
|---|---|
| `DATABASE_URL` | Boşsa `03_Application/fitdenge.db` (SQLite) |
| `LOG_DIR`, `LOG_LEVEL` | Boşsa `03_Application/logs`, `INFO` |
| `UPLOAD_DIR` | Uzman belgelerinin saklandığı klasör (FR-09); boşsa `03_Application/uploads` (git dışı) |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_FULL_NAME` | Seed ile oluşturulan admin hesabı (AS-05) |
| `DEMO_PASSWORD` | `--demo` ile oluşturulan uydurma hesapların parolası |
| `AI_SERVICE_API_KEY`, `AI_TIMEOUT_SECONDS`, `AI_MODEL` | Gemini görüntü tanıma (FR-04): anahtar, zaman aşımı (10 sn), model (`gemini-3.5-flash-lite`; yedek `gemini-3.1-flash-lite`) |
| `SESSION_COOKIE_SECURE` | Oturum çerezinin Secure bayrağı; HTTPS ile yayınlanan ortamda `true` (V-21) |
| `EXPIRY_INTERVAL_SECONDS` | Süresi dolan abonelikleri EXPIRED yapan zamanlayıcının aralığı (V-30, BR-05); varsayılan 60 sn, `0` zamanlayıcıyı kapatır (testlerde 0). Okuma anında da kontrol edilir |

#### AI servisi kurulumu (FR-04)

1. Google AI Studio'da bir Gemini API anahtarı oluşturun.
2. Anahtarı **yalnızca** `.env` dosyasındaki `AI_SERVICE_API_KEY=` satırına yazın. Anahtar
   koda, belgeye, commit'e, log'a veya ekran görüntüsüne girmez; uygulama onu hiçbir yere
   yazdırmaz.
3. İsteğe bağlı: `AI_MODEL` (varsayılan `gemini-3.5-flash-lite`; yedek `gemini-3.1-flash-lite`).

Anahtar yoksa uygulama çalışır; fotoğraftan tanıma 503 döner ve kullanıcı metinle aramaya
yönlendirilir (NFR-09). Ücretsiz katman model başına günde 20 istekle sınırlıdır (STP §6).
Otomatik testler gerçek servisi çağırmaz (`MockFoodRecognizer`); gerçek servis testi
`python -m pytest -m gercek_ai` ile ayrıca çalıştırılır (anahtar yoksa atlanır).

**`gercek_ai` testi ne zaman çalıştırılır (STP §6):** Mock, gerçek servisin şema ve istek
kurallarını uygulamaz (BUG-001 mock testlerden geçip yalnızca gerçek serviste görüldü). Bu yüzden
gerçek servisle konuşan adaptöre dokunan her PR'da **birleştirmeden önce** geliştirici bu testi
yerelde bir kez çalıştırır:

- tetikleyici: `03_Application/src/fitdenge/services/gemini_recognizer.py` (yanıt şeması, yönerge,
  model / düşünme ayarı), `food_recognizer.py` arayüzü, `google-genai` sürümü veya `.env.example`
  içindeki `AI_MODEL` varsayılanı değiştiğinde;
- komut (03_Application içinde, `.env`'de `AI_SERVICE_API_KEY` tanımlı):
  `python -m pytest -m gercek_ai --no-cov`
- kayıt: sonuç (geçti/kaldı, model adı, tarih) PR açıklamasına yazılır; "atlandı" (skipped) sonucu
  çalıştırılmış sayılmaz. Test 1 istek harcar (günlük kota, STP §6). CI'da anahtar olmadığı için
  çalışmaz; bu kural CI'ın yerine geçmez, onu tamamlar.

## Veritabanı: migration ve seed

```bash
alembic upgrade head        # şemayı oluşturur / günceller
alembic downgrade base      # tüm tabloları kaldırır
python -m seed              # besinler, MET tablosu, admin
python -m seed --demo       # + uydurma demo uzman ve kullanıcılar
```

Seed tekrar çalıştırıldığında kayıt çoğaltmaz (besin adı, egzersiz türü ve e-posta
tekil anahtardır). Şema değişikliği her zaman yeni bir Alembic migration'ıdır;
veritabanı dosyası commit edilmez.

### Örnek veri (seed) içeriği

- **285 besin**, 100 g başına kalori, protein, karbonhidrat ve yağ (AS-02); Türk
  mutfağı ağırlıklı. "Pirinç pilavı" değerleri AC-02.1 ile birebir aynıdır
  (130 kcal, 2.7 / 28.0 / 0.3 g).
- **MET tablosu** (SRS Ek A): Yürüyüş 3.5, Koşu 8.0, Bisiklet 6.8, Fitness 5.0,
  Yüzme 6.0, Diğer 4.0.
- **Admin** hesabı (`.env`'den).
- `--demo`: 3 onaylı, 1 bekleyen, 1 reddedilmiş uzman ve 2 kullanıcı; tümü uydurma,
  `@ornek.com` adresli. Her demo başvurusunda küçük bir örnek PDF belge (`demo-belge.pdf`)
  `UPLOAD_DIR` altına yazılır (FR-10'da admin görüntüleyebilsin diye).
  M5 abonelikleri: `demo.kullanici1` onaylı diyetisyene (1 gün önce, iptalde %100 iade) ve
  onaylı spor koçuna (5 gün önce, iptalde %0 iade) aboneli; `demo.kullanici2` diyetisyene
  aboneli; `demo.diyetisyen2` 20 uydurma danışanla (`demo.kontenjan01..20`) kontenjanı dolu
  (AC-08.2). Abonelikler seed çalıştığı andan geriye doğru tarihlenir.
  M6 odaları: `demo.kullanici1` ↔ `demo.diyetisyen1` odasında dünden başlayan 7 günlük, günde 3
  maddelik program (dün 2 Tamamlandı + 1 Atlandı → %67, bugünün ilk maddesi Tamamlandı), dört
  mesaj, dünün "Günlük özet" kartı ve uzmanın yanıtı; `demo.kullanici2` ↔ `demo.koc1` aboneliği
  40 gün önce başladığı için EXPIRED, odası iki mesajla salt okunur (AC-09.4).
  M7 topluluğu: `demo.kullanici1`, `demo.kullanici2`, `demo.diyetisyen1` ve `demo.koc1`'in 3 saat
  arayla 24 gönderisi (en yenisi seed anında; akışta 20 + "Daha fazla göster" ile 4), bunlardan biri
  görselli (küçük düz renk PNG), biri paylaşım günündeki değerlerle ilerleme kartlı; 9 beğeni, 5 yorum
  ve 3 takip (`demo.kullanici1` → diyetisyen ve koç, `demo.kullanici2` → `demo.kullanici1`).

**Demo hesapları (`python -m seed --demo`):** Tüm demo hesapların şifresi `.env` dosyasındaki
`DEMO_PASSWORD` değeridir (depoda yazılmaz). Admin hesabı `.env`'deki `ADMIN_EMAIL` /
`ADMIN_PASSWORD` ile oluşturulur. Tüm adlar ve adresler uydurmadır.

| E-posta | Ad | Rol | Durum / not |
|---|---|---|---|
| `demo.kullanici1@ornek.com` | Deniz Örnek | Kullanıcı (danışan) | Diyetisyen (Selin Örnek) ve spor koçu (Ada Örnek) aboneliği; aktif oda, program, topluluk gönderileri |
| `demo.kullanici2@ornek.com` | Ege Örnek | Kullanıcı (danışan) | Diyetisyen aboneliği; spor koçu aboneliği EXPIRED (salt okunur oda) |
| `demo.diyetisyen1@ornek.com` | Selin Örnek | Diyetisyen | Onaylı (APPROVED), aylık ücret 750,00 TL |
| `demo.diyetisyen2@ornek.com` | Can Örnek | Diyetisyen | Onaylı, kontenjanı dolu (20 danışan, AC-08.2) |
| `demo.koc1@ornek.com` | Ada Örnek | Spor koçu | Onaylı |
| `demo.koc2@ornek.com` | Mert Örnek | Spor koçu | Başvurusu bekliyor (PENDING) |
| `demo.diyetisyen3@ornek.com` | Ece Örnek | Diyetisyen | Başvurusu reddedildi (REJECTED) |
| `demo.kontenjan01@ornek.com` … `demo.kontenjan20@ornek.com` | Kontenjan Örnek 01–20 | Kullanıcı (danışan) | `demo.diyetisyen2`'nin kontenjanını dolduran danışanlar |

> **Yaklaşık değerler notu:** Besin değerleri yaklaşıktır. `seed/foods.py` içinde
> `USDA` ile işaretli kayıtlar USDA FoodData Central genel kayıtlarındaki yaklaşık
> değerlerdir (tek tek FDC kimliği verilmemiştir); `TARIF` ile işaretli Türk yemekleri
> ve hazır ürünler tipik tarif bileşimine göre yaklaşık değerlerdir ve TÜRKOMP ile
> karşılaştırılarak doğrulanmalıdır. Tarife ve ürüne göre gerçek değer değişebilir.

## Çalıştırma

```bash
uvicorn fitdenge.main:create_app --factory --reload
```

Uygulama <http://127.0.0.1:8000> adresinde açılır. Sağlık kontrolü: `GET /health`
(veritabanı bağlantısını da kontrol eder). Arayüz FastAPI'nin sunduğu statik
HTML/CSS/JS'dir (`src/fitdenge/static/`).

### M1 Hesap ve kimlik (FR-01, FR-02, NFR-05, UI-02)

| Ekran | Adres | API |
|---|---|---|
| Kayıt | `/kayit` | `POST /auth/register` |
| Giriş | `/giris` | `POST /auth/login` |
| Profil (boy, kilo) | `/profil` | `GET /me`, `PUT /me` |
| Çıkış | menüdeki "Çıkış" | `POST /auth/logout` |

Oturum sunucu tarafında (`user_sessions`) tutulur; tarayıcıya HttpOnly + SameSite=Lax
çerez (`fitdenge_session`) verilir, çıkışta oturum kaydı silinir. Girişten sonra
yönlendirme (UI-02): Kullanıcı → `/bugun`, onaylı uzman → `/danisanlarim`, PENDING/REJECTED
uzman → `/basvuru-durumu` (V-04), Admin → `/bekleyen-basvurular`. `/bugun` M2'de, diğer üç
sayfa M4'te dolduruldu. Başka bir role ait hedef sayfa açılırsa kullanıcı kendi hedef sayfasına
yönlendirilir (yetki denetimi yine API'dedir). Korumalı uç noktalar için
`fitdenge.api.deps` içindeki `current_user`, `require_role(...)` ve
`require_approved_expert` bağımlılıkları kullanılır (oturum yoksa 401, rol yetkisizse 403).

### M2 Kalori hesaplama (FR-03, FR-04, FR-05, BR-08, BR-11, BR-12)

| Ekran | Adres | API |
|---|---|---|
| Bugün paneli (öğünler, günlük toplam, tarih seçici) | `/bugun` | `GET /meal-items?date=` |
| Besin Ekle (metinle arama, önizleme) | `/besin-ekle` | `GET /foods?q=`, `GET /foods/{id}/nutrition?quantityG=`, `POST /meal-items` |
| Fotoğrafla Besin Ekle (aday seçimi ve onay) | `/fotograf-tara` | `POST /food-recognition`, `POST /meal-items` |
| Öğün kaydı düzenleme / silme | `/bugun` | `PUT /meal-items/{id}`, `DELETE /meal-items/{id}` |

Kalori ve makrolar sunucuda `Decimal` + ROUND_HALF_UP ile hesaplanır (BR-12). Kayıt
tarihi bugün..bugün-7 (BR-08, V-08). Fotoğraf JPG/PNG, en fazla 10 MB; tür içerikten
belirlenir. Tanıma 10 sn'de yanıt vermezse 504, servis hatasında 503 döner. Skoru 0.40'ın
altındaki aday gösterilmez, en fazla 3 aday gösterilir (BR-11). Kullanıcı onaylamadan
kayıt oluşmaz.

**BUG-011 / V-62 (Issue #27, PR #28, `main` 1a32241):** Gemini'ye gönderilen fotoğrafın uzun kenarı
1600 px'ten büyükse EXIF yönü uygulanarak 1600 px'e küçültülür ve JPEG (kalite 85) olarak gönderilir;
küçük görsel olduğu gibi gider (`GeminiFoodRecognizer`, Pillow). 10 sn sınırı toplam süredir: süre
dolunca 504 döner, arka plandaki iş iptal edilir ve geç gelen sonuç yok sayılır. Düzeltme sonrası
NFR-03 41/50 = %82,00, NFR-02 28/30 = %93,33 (tek koşu; `05_Dynamic_Testing/NFR03_Olcum_v1_1_duzeltme/`,
`NFR02_Olcum_v1_1_duzeltme/`). BUG-011 Closed (retest Pass, Hülya Cerit, 12.12.2026).

NFR-03 ön denemesi (TC-N-04; gerçek Gemini, 10 fotoğraf, bir kez çalıştırılır):

```bash
python scripts/nfr03_on_deneme.py --kosu 2   # çıktı: 05_Dynamic_Testing/NFR03_On_Deneme/
```

### Görsel iyileştirme (v1.0 öncesi; işlev, API ve iş kuralları değişmedi)

Tek ortak stil dosyası (`static/css/app.css`) tüm sayfalarda kullanılır. Oturum açıkken menü
masaüstünde (≥ 900 px) sol kenar çubuğu, dar ekranda hamburger panelidir; bağlantılar rol bazlıdır.
Silme ve abonelik iptali onayları `window.confirm` yerine sayfa içi onay penceresindedir (Esc ve
odak desteği). Sıralama, "Kontenjanı dolu olanları gizle", "Tümü / Aktif" filtresi ve yönetici
özet sayıları yalnızca istemci tarafındadır; yeni uç nokta veya veri alanı yoktur.

| Ekran | Adres | Görünüm |
|---|---|---|
| Tanıtım (giriş öncesi) | `/` | Kısa tanıtım, Giriş / Kayıt, "Destek: destek@fitdenge.test" |
| Nasıl kullanılır | `/nasil-kullanilir` | Üç ana görevin kısa adımları (herkese açık) |
| Bugün | `/bugun` | Alınan / yakılan / net kalori ve su büyük rakamlarla, su ilerleme çubuğu |
| Besin Ekle, Fotoğrafla Besin Ekle | `/besin-ekle`, `/fotograf-tara` | Öğün seçimi üstte; "Öğüne ekle" aday listesinin üstünde |
| Su hedefi | `/su-hedefi` | Kaydedince başarı mesajıyla `/bugun` |
| Uzmanlar | `/uzmanlar` | Avatar, rozet, kontenjan çubuğu; ücrete göre sıralama |
| Özel oda | `/oda/{id}` | "Mesajlar" / "Program" sekmeleri, sohbet balonları, belirgin günlük özet |
| Aboneliklerim | `/aboneliklerim` | Durum rozetli kartlar, "Tümü / Aktif" filtresi |
| Topluluk | `/topluluk` | X benzeri akış: sekmeler, kompakt paylaşım kutusu, avatarlı kartlar |
| Bekleyen Başvurular | `/bekleyen-basvurular` | Üstte bekleyen / onaylanan / reddedilen sayıları |
| Kayıt | `/kayit` | "Şifre (tekrar)" istemci tarafında denetlenir |

### M3 Su, egzersiz ve enerji dengesi (FR-06, FR-07, FR-08, BR-08, BR-12)

| Ekran | Adres | API |
|---|---|---|
| Bugün paneli: su kartı (tek dokunuş, Geri Al) | `/bugun` | `GET /water-logs?date=`, `POST /water-logs`, `DELETE /water-logs/{id}` |
| Bugün paneli: egzersiz listesi ve enerji dengesi | `/bugun` | `GET /workouts?date=`, `DELETE /workouts/{id}`, `GET /energy-balance?date=` |
| Su hedefi ve bardak boyutu | `/su-hedefi` | `GET /water-goal`, `PUT /water-goal` |
| Egzersiz Ekle / Düzenle (önerilen kalori) | `/egzersiz`, `/egzersiz?id=` | `GET /workouts/estimate?workoutType=&durationMin=[&workoutId=]`, `POST /workouts`, `GET /workouts/{id}`, `PUT /workouts/{id}` |
| Son 7 gün (alınan, yakılan, net) | `/son-7-gun` | `GET /energy-balance` (`lastDays`) |

Su hedefi 500–5000 ml, bardak 100–1000 ml (varsayılan 250); ilerleme yüzdesi tam sayıya
half-up ve en fazla %100. Hedef belirlenmemişse dokunuş kaydedilir, yüzde gösterilmez (V-22).
Egzersiz süresi 1–600 dk; önerilen kalori = MET × kilo × süre/60 (BR-12, MET'ler seed'deki
SRS Ek A tablosundan), kullanıcı 0–3000 kcal arasında değiştirebilir. Kayıt anındaki kilo ve
MET saklanır; profil kilosu değişince geçmiş kayıt yeniden hesaplanmaz, düzenlemede saklanan
kilo kullanılır (V-24). "Son 7 gün" her zaman bugün−6 … bugün'dür (V-23). Tüm kayıtlar
yalnızca sahibine açıktır (NFR-05) ve tarih bugün..bugün−7 olmalıdır (BR-08).

### M4 Uzman kaydı ve admin onayı (FR-09, FR-10, BR-02, BR-07, BR-09)

| Ekran | Adres | API | Rol |
|---|---|---|---|
| Kayıt: Diyetisyen / Spor Koçu seçilince uzmanlık alanı, özgeçmiş, aylık ücret, 1-3 belge | `/kayit` | `POST /auth/register` (`multipart/form-data`, belgeler `documents`) | herkes |
| Başvuru durumu ("Başvurunuz incelemede", ret gerekçesi, yeniden başvuru tarihi, başvuru hakkı) | `/basvuru-durumu` | `GET /me/application` | PENDING / REJECTED uzman |
| Yeniden başvuru (önceki değerlerle dolu form, yeni belgeler) | `/yeniden-basvuru` | `GET /me/application`, `POST /expert-applications` (`multipart/form-data`) | uzman (BR-07 sağlanınca) |
| Bekleyen Başvurular (başvuran, uzman bilgileri, belgeler yeni sekmede, Onayla / Reddet) | `/bekleyen-basvurular` | `GET /admin/applications`, `GET /admin/applications/{id}/documents/{belgeId}`, `POST /admin/applications/{id}/approve`, `POST /admin/applications/{id}/reject` (`{"reason": ...}`) | Admin |
| Danışanlarım ("Onaylı Uzman" rozeti, aktif danışanlar) | `/danisanlarim` | `GET /experts/me/clients` | onaylı uzman |
| Profil: uzman bilgileri, rozet, aylık ücret değişikliği | `/profil` | `GET /me/application`, `PUT /me/monthly-fee` | uzman |

Belgeler PDF, JPG veya PNG; her biri en fazla 5 MB (5.242.880 bayt, V-09), başvuru başına
1-3 adet (BR-09). Tür içerikten belirlenir ve uzantıyla uyuşmalıdır; boyut aşımı 413
("Dosya en fazla 5 MB olabilir", AC-06.2), diğer hatalar 400. Belgeler `UPLOAD_DIR` altında
saklanır ve yalnızca admin görüntüler. Uzmanlık alanı kırpılarak 1-100, özgeçmiş 50-1000
karakter (V-27); aylık ücret 100-10000 TL, en fazla iki ondalık, ayırıcı nokta (V-28); uzman
ücretini başvuru durumundan bağımsız değiştirebilir (V-26). Ret gerekçesi kırpılarak en az 10
karakter (V-29). Yeniden başvuru (V-25, BR-07): ret tarihinden 7 takvim günü sonra, toplam en
fazla 3 başvuru, PENDING başvuru yokken; koşul sağlanmazsa 409 ve neden gösterilir, profil
değişmez. Son durumdaki başvuruya onay/ret 409 (SRS 6.3). Danışanlarım ACTIVE abonelerle
dolar (M5).

### M5 Uzman listesi ve abonelik (FR-11, FR-12, BR-02..BR-06, NFR-08)

| Ekran | Adres | API | Rol |
|---|---|---|---|
| Uzmanlar: onaylı uzmanlar, uzman türü filtresi (Diyetisyen / Spor Koçu), ad, "Onaylı Uzman" rozeti, uzmanlık, özgeçmiş, ücret, kontenjan ("12/20 aktif danışan" / "Kontenjan dolu") | `/uzmanlar` | `GET /experts?type=DIETITIAN\|COACH` | Kullanıcı |
| Uzman profili: "Abone Ol" → simüle ödeme ekranı (tutar onayı, Vazgeç); kontenjan doluysa "Abone Ol" pasif | `/uzmanlar/{id}` | `GET /experts/{id}`, `POST /subscriptions` (`{"expertId": ...}`) | Kullanıcı |
| Aboneliklerim: durum, başlangıç/bitiş, ödenen ücret, iade; ACTIVE abonelikte onaylı "İptal et" | `/aboneliklerim` | `GET /me/subscriptions`, `POST /subscriptions/{id}/cancel` | Kullanıcı |
| Özel oda (özet): abonelik bilgileri; ACTIVE değilse salt okunur uyarısı; mesajlaşma ve program M6 tablosunda | `/oda/{id}` | `GET /rooms/{id}` | aboneliğin danışanı ve uzmanı |
| Danışanlarım: ACTIVE aboneler ve odalarına bağlantı | `/danisanlarim` | `GET /experts/me/clients` | onaylı uzman |

Abone olma SRS 6.1 karar tablosunu uygular: onaylı olmayan uzman 404 (K1), kontenjan dolu 409
"Kontenjan dolu" (K2, BR-04), aynı uzmana aktif abonelik 409 (K3), aynı türde başka aktif
abonelik 409 "Aynı anda tek diyetisyen aboneliğiniz olabilir" (K4, AC-08.3); diyetisyen ve
spor koçu aboneliği birlikte olabilir (AC-08.4). Abonelik ve oda tek transaction'da oluşur;
oda oluşmazsa abonelik de geri alınır (NFR-08). Eşzamanlı son kontenjan isteklerinde yazma
kilidi (SQLite `BEGIN IMMEDIATE`) 20'nin aşılmasını önler. Ücret başlangıçtaki ücrettir;
uzmanın sonraki ücret değişikliği mevcut aboneliği etkilemez (V-26). Bitiş başlangıç + 30
gündür (V-02); süresi dolanlar zamanlayıcıyla ve okuma anında EXPIRED olur (V-30). İptalde ilk
72 saat (72:00 dahil) %100, sonrasında %0 iade (BR-06, V-01); CANCELLED/EXPIRED abonelik 409.
Uzman listesi ve abonelik yalnızca Kullanıcı rolüne açıktır (V-32); oda yalnızca iki tarafa
(V-31), diğerleri 403. Zamanlar UTC saklanır, Europe/Istanbul gösterilir.

### M6 Özel oda: mesaj, program ve günlük özet (FR-13..FR-16, BR-05, BR-08, BR-13)

Tümü `/oda/{id}` sayfasındadır; oda yalnızca aboneliğin danışanına ve uzmanına açıktır (diğerleri
403, olmayan oda 404).

| Bölüm | API | Rol |
|---|---|---|
| Mesajlar: zaman sırasıyla; 1-1000 karakter (kırpılarak); oda açıkken 10 sn'de bir yalnızca yeni mesajlar alınır, sekme gizliyken yoklama durur (V-35) | `GET /rooms/{id}/messages?after=<son id>`, `POST /rooms/{id}/messages` | iki taraf |
| Program: gün gün maddeler ve günlük uyum yüzdesi (tamamlanan / toplam, half-up); "Program Ata" / "Programı güncelle" formu, her satır bir madde | `GET /rooms/{id}/program`, `PUT /rooms/{id}/program` | okuma iki taraf; atama/güncelleme uzman |
| Madde işareti: Tamamlandı / Atlandı (ikisi arasında değişebilir, Bekliyor'a dönülemez); yalnızca bugün..bugün−7 günlerinin maddeleri | `PUT /program-items/{id}/status` | danışan |
| "Bugünü uzmanıma gönder": günün alınan / yakılan kalori ve su değerleriyle "Günlük özet" kartı, isteğe bağlı not (0-500); uzman kartın altına yanıt yazar | `POST /rooms/{id}/daily-summary`, `POST /rooms/{id}/messages` (`replyToCardId`) | kart danışan; yanıt yalnızca uzman (danışan 403, V-42) |
| Danışan kayıtları: seçilen günün öğün, su, egzersiz, enerji dengesi ve uyum yüzdesi (salt okunur) | `GET /rooms/{id}/client-logs?date=` | odanın uzmanı |

Program kuralları: başlangıç atama gününden önce, bitiş abonelik bitiş gününden sonra olamaz;
her günde 1-10 madde, madde 1-200 karakter (V-36, V-37). Tür uzman türünden gelir (diyetisyen →
diyet, spor koçu → egzersiz; V-39). Güncellemede bugünden önceki günler (eski programın günleri
ve program bittikten sonraki boş günler) olduğu gibi korunur ve kilitlidir; istek bugün ve sonrasını
tanımlar, 400 "Bugünden önceki günler değiştirilemez" yalnızca bir geçmiş gün değiştirilirse döner
(BUG-004). Bugün ve sonrasında aynı gün + aynı metinli madde yerinde kalır (kimliği ve işareti
değişmez), yeni ya da değişen madde yeni kimlikle Bekliyor başlar, kaldırılan silinir ve kimliği
başka maddeye verilmez (migration 0005); silinmiş maddeye işaret 404, arayüzde "Program
güncellendi, sayfayı yenileyin" (BUG-005, V-38). Gönderimden sonra mesajlar `after=<son görülen
id>` ile alınır; karşı tarafın henüz alınmamış mesajı kaybolmaz (BUG-006, V-35). Aynı gün ikinci özet kartı 409
"Bugünün özeti zaten gönderildi"; kart gönderim anındaki değerleri saklar (V-40). Uzman danışan
kayıtlarını yalnızca ACTIVE abonelikte ve abonelik başlangıcından en fazla 7 gün öncesinden
itibaren görür (BR-13, RR-06): abonelik ACTIVE değilse ya da isteyen odanın uzmanı değilse (danışan
dahil) 403; pencereden önceki bir tarih için 403 değil 200 döner ama kayıt dönmez (`inWindow:
false`, UC-05 6b). Abonelik ACTIVE değilse oda salt okunurdur:
mesaj, program, özet ve işaret 409 "Abonelik sona erdi; oda salt okunur." / "Abonelik iptal
edildi; oda salt okunur.", okuma açık (BR-05, V-41).

### M7 Topluluk: gönderi, takip, beğeni ve yorum (FR-17, FR-18, FR-19, BR-10)

Tümü `/topluluk` sayfasındadır. Topluluğu danışanlar ve onaylı (APPROVED) uzmanlar kullanır; admin ve
bekleyen/reddedilmiş uzman tüm uç noktalarda 403 alır ve menüde Topluluk sekmesini görmez (V-46).

| Bölüm | API | Rol |
|---|---|---|
| Akış: en yeni üstte, sayfa başına 20, "Daha fazla göster" imleçle (`before=<son gönderi id>`, arada yeni gönderi eklense de tekrar/atlama yok); "Tümü" / "Takip Ettiklerim" filtresi aynı imleçle (V-43) | `GET /posts?filter=all\|following&before=` | üye |
| Gönderi paylaşma: metin 1-500 karakter (kırpılarak), isteğe bağlı tek JPG/PNG görsel (≤ 5 MB, içerik imzasıyla denetlenir) ve "Günlük ilerleme kartı" (paylaşım anındaki bugünün alınan / yakılan kalori ve su değeri; sonradan değişmez, kayıt yoksa 0; V-47) | `POST /posts` (multipart veya JSON) | üye |
| Gönderi görseli: `nosniff`, `Cache-Control: private` | `GET /posts/{id}/image` | üye |
| Gönderi silme: gönderi, beğenileri ve yorumları tek transaction'da kalıcı silinir, görsel dosyası commit'ten sonra diskten (silinemezse log, yanıt yine 204; V-48) | `DELETE /posts/{id}` | yalnızca gönderinin sahibi (diğerleri 403) |
| Beğeni / geri alma: kullanıcı başına en fazla 1, idempotent, yanıt `{liked, likeCount}` (V-45) | `POST`, `DELETE /posts/{id}/like` | üye |
| Yorum: 1-300 karakter (kırpılarak), eskiden yeniye | `POST /posts/{id}/comments` | üye |
| Takip / bırakma: idempotent; kendini takip 409 `SELF_FOLLOW` "Kendinizi takip edemezsiniz"; olmayan ya da topluluk dışı kullanıcı 404 (V-44) | `POST`, `DELETE /users/{id}/follow` | üye |

Hata mesajları (BR-10, AC-11.2, alanın yanında): "En fazla 500 karakter", "Gönderi metni boş olamaz",
"Yorum 1-300 karakter olmalı", "Görsel en fazla 5 MB olabilir" (413), "Görsel JPG veya PNG olmalı"
(uzantısı .jpg olsa da içeriği görsel olmayan dosya dahil), "En fazla bir görsel eklenebilir".
Gönderi ve yorum metni HTML olarak yorumlanmaz, düz metin gösterilir (NFR-06). Takip edilmeyen
kullanıcıların gönderileri de "Tümü" akışında görünür; "Takip Ettiklerim" yalnızca takip edilenleri
listeler.

### Admin kullanıcı yönetimi (FR-20, SRS eki; V-49, V-50)

Tümü `/yonetim` sayfasındadır ve yalnızca Admin'e açıktır (diğer roller 403, oturumsuz 401;
menüde yalnızca Admin "Kullanıcı yönetimi"ni görür).

| Bölüm | API |
|---|---|
| Liste: ad, e-posta, rol, durum (Aktif / Pasif; uzmanda başvuru durumu), kayıt tarihi; ad/e-posta araması, rol ve durum filtresi, 20'şer sayfa (`before=<son id>`); admin hesapları listede yok | `GET /admin/users?q=&role=USER\|DIETITIAN\|COACH&status=ACTIVE\|PASSIVE&before=` |
| Ekle: kayıtla aynı alan ve kurallar, başlangıç şifresi ve zorunlu "Kişinin KVKK açık rızası alındı" beyanı; uzmanda uzmanlık, özgeçmiş, ücret (belge yok, başvuru doğrudan APPROVED, karar veren admin) (V-49) | `POST /admin/users` |
| Ayrıntı / düzenle: rol dışındaki alanlar | `GET`, `PUT /admin/users/{id}` |
| Yeni şifre ata: şifre hiçbir yerde gösterilmez ve log'a yazılmaz; hedefin oturumları kapanır (V-50) | `PUT /admin/users/{id}/password` (204) |
| Sil = pasife al (onay penceresiyle): oturumlar silinir, uzman listeden çıkar, geçmiş kayıtlar korunur; aktif aboneliği olan hesap 409 "Aktif aboneliği olan hesap silinemez", admin kendini silemez (V-50) | `DELETE /admin/users/{id}` |

Pasif hesabın giriş denemesi yanlış şifreyle aynı 401 "E-posta veya şifre hatalı" yanıtını alır
(AC-01.4). Şema: `users.is_active` (migration 0006).

Arama ad ve e-postada Türkçe kurala göre büyük/küçük harf duyarsızdır (v1.1, Issue #22, V-55):
`ÖZGE`, `Özge`, `özge` aynı kişiyi; `İREM`, `irem`, `ırem` "İrem"i bulur.

### Verilerimi indir (FR-21, CR-01, SRS eki; V-56..V-61) – v1.1

Profil sayfasında yalnızca Kullanıcı (danışan) rolüne görünen "Verilerimi indir" bölümü; KVKK veri
sahibinin erişim hakkı. Öğün, su ve egzersiz kayıtları tek CSV dosyası olarak iner (UTF-8 BOM,
`;` ayraç, ondalık virgül, GG.AA.YYYY – Türkçe Excel'de çift tıkla açılır). Tarih aralığı isteğe
bağlıdır (7 gün geçmiş sınırı yok). `=`, `+`, `-`, `@` ile başlayan metin hücreleri `'` ile kaçışlanır.

| Ekran | API |
|---|---|
| Profil → "Verilerimi indir" (başlangıç / bitiş tarihi isteğe bağlı) | `GET /me/data-export?startDate=&endDate=` – kimlik parametresi yok; oturumsuz 401, Kullanıcı dışı rol 403, başlangıç > bitiş 400, kayıt yoksa 404 `NO_RECORDS` "Seçilen aralıkta indirilecek kayıt bulunamadı" |

## Testler ve kapsam

```bash
python -m pytest                    # tüm testler + kapsam (branch açık)
python -m pytest -m unit            # tek seviye: unit, integration, system veya nfr
python scripts/check_coverage.py    # statement < %80 veya branch < %70 ise başarısız (NFR-10)
```

`pyproject.toml` ayarlarıyla her çalıştırmada şunlar üretilir:

| Çıktı | Konum |
|---|---|
| Terminal kapsam özeti (`term-missing`) | konsol |
| HTML kapsam raporu | `05_Dynamic_Testing/Coverage_Report/html/index.html` |
| XML kapsam raporu (Cobertura) | `05_Dynamic_Testing/Coverage_Report/coverage.xml` |
| JUnit XML test sonuçları | `05_Dynamic_Testing/Test_Results/junit.xml` |

Kapsam yalnızca `src/fitdenge` üzerinden ölçülür; dışlamalar `pyproject.toml`
`[tool.coverage]` bölümünde gerekçesiyle yazılır (NFR-10: statement ≥ %80,
branch ≥ %70; iki hedef `scripts/check_coverage.py` ile ayrı ayrı denetlenir, CI'da
karşılanmazsa iş başarısız olur). Varsayılan konuma (`Coverage_Report/html/`, `coverage.xml`,
`Test_Results/junit.xml`) her koşuda yazılan raporlar `.gitignore`'dadır ve geliştirme dallarında commit
edilmez; CI'da artifact olarak yüklenir. Sürüm koşularının çıktıları ise kanıt olarak bilerek
(`git add -f`) commit edilmiştir:

| Sürüm koşusu | Kapsam (HTML/XML), pytest, Ruff, Radon | JUnit XML |
|---|---|---|
| v1.0-aday (`aa14c2c`; kod `v1.0` = 626ffea ile aynı) | `05_Dynamic_Testing/Coverage_Report/` kökü: `html/`, `coverage.xml`, `ruff.txt`, `radon_cc.txt` | `Test_Results/junit_v1.0-aday.xml` |
| v1.1 (`2aa8350`; kod `v1.1` = 1f5abe0 ile aynı) | `05_Dynamic_Testing/Coverage_Report/v1.1/` | `Test_Results/junit_v1.1.xml` |
| v1.2-aday (`main` bdd0cbf; uygulama kodu 1a32241 ile aynı) | `05_Dynamic_Testing/Coverage_Report/v1.2/` | `Test_Results/junit_v1.2-aday.xml` |

v1.2-aday koşusundaki `ruff format --check` (209 dosya) ve `scripts/check_coverage.py` çıktıları ayrı dosya
olarak kaydedilmedi; sonuçlar `08_Final_Assessment/Quality_Metrics_Report` içinde özetlenmiştir. `v1.2/` altındaki XML ve
txt çıktılarında koşunun yapıldığı bilgisayarın yerel kullanıcı klasörü yolu geçer (gizli bilgi değildir).

`Coverage_Report/` kökündeki `ruff.txt` ve `radon_cc.txt` v1.0-aday koşusuna aittir (System_Test_Report
TC-N-25 bu yolları kanıt gösterdiği için taşınmadı). Güncel statik analiz ham çıktıları
`04_Static_Verification/Static_Analysis/` altındadır.

Test klasörleri: `tests/unit` (TC-U), `tests/integration` (TC-I), `tests/system`
(TC-S), `tests/nfr` (TC-N). Testlerde saat sabittir (T0 = 08.12.2026 10:00
Europe/Istanbul) ve AI servisi `MockFoodRecognizer` ile taklit edilir (CO-04).

## Statik analiz

```bash
ruff check .                        # lint
ruff format --check .               # biçim kontrolü
radon cc -s -a src/fitdenge         # fonksiyon başına cyclomatic complexity
python scripts/check_complexity.py  # CC > 10 varsa başarısız olur (NFR-10)
```

## Sürekli entegrasyon (CI)

`.github/workflows/ci.yml` her push ve pull request'te `ubuntu-latest` üzerinde
Python 3.12 ile çalışır: bağımlılık kurulumu → Ruff (lint + format) → Radon kontrolü →
Alembic `upgrade` / `downgrade` / `upgrade` / `check` → pytest + kapsam → kapsam kapısı (`scripts/check_coverage.py`). Kapsam
HTML/XML ve JUnit XML raporları `kapsam-ve-test-raporlari` adlı artifact olarak
yüklenir. Çalışmalar: <https://github.com/Esratorun/fitdenge/actions/workflows/ci.yml>

## Klasör yapısı

| Klasör | Açıklama |
|---|---|
| `01_Requirements/` | İşveren ekipten gelen gereksinim belgeleri (içerikleri değiştirilmez) |
| `02_Test_Planning/` | Test planı (STP) ve test tasarım belgeleri |
| `02_Test_Planning/source/` | Belge kaynakları (Markdown) ve Excel/PDF üreten script'ler |
| `02_Test_Planning/Test_Data/` | Test verileri |
| `03_Application/src/fitdenge/` | Uygulama kaynak kodu (FastAPI; `core/`, `models/`, `services/`, `api/`, `static/`) |
| `03_Application/tests/` | Otomatik testler (`unit/`, `integration/`, `system/`, `nfr/`) |
| `03_Application/alembic/` | Veritabanı migration'ları |
| `03_Application/seed/` | Seed verisi ve komutu |
| `03_Application/scripts/` | Yardımcı script'ler (karmaşıklık, kapsam, kilit denetimi; NFR-03 ön denemesi; BUG-003 kilit ölçümü `bug003_olcum.py`) |
| `04_Static_Verification/` | Statik doğrulama: kod inceleme raporu, statik analiz raporu (ham çıktılar `Static_Analysis/`), NFR-04 şifre kod incelemesi |
| `05_Dynamic_Testing/` | Dinamik test sonuçları |
| `05_Dynamic_Testing/Coverage_Report/` | Kod kapsam raporları (HTML, XML) ve sürüm koşularının pytest/Ruff/Radon çıktıları (kök: v1.0-aday; `v1.1/`, `v1.2/`) |
| `05_Dynamic_Testing/Test_Results/` | JUnit XML test sonuçları |
| `06_Validation/` | Geçerleme: işveren ekibin kabul testi raporu [UAT_Report_FitDenge.pdf](06_Validation/UAT_Report_FitDenge.pdf) (12.12.2026, karar KABUL; işveren belgesi), NFR-07 görev testi planı ve sonuç raporu (TC-N-19); ekibin UAT eki `UAT_Report_Ek` (test edilen sürüm, kayıt karşılaştırması, gözlem kararları); UAT özeti `08_Final_Assessment/VV_Summary_Report.pdf` içinde |
| `07_Defect_Management/` | Hata kayıtları ve değişiklik talepleri (CR) |
| `08_Final_Assessment/` | Final değerlendirme: kalite metrikleri, V&V özeti, bireysel katkılar, yapay zekâ kullanım beyanı |
| `.github/workflows/` | GitHub Actions CI tanımı (`ci.yml`) |

## Doküman bağlantıları

| Doküman | Konum |
|---|---|
| Project Vision Document | [01_Requirements/Project_Vision.pdf](01_Requirements/Project_Vision.pdf) |
| SRS – Yazılım Gereksinimleri Belirtimi | [01_Requirements/SRS.pdf](01_Requirements/SRS.pdf) |
| SRS eki: FR-20 admin kullanıcı yönetimi | [01_Requirements/SRS_Ek_FR-20.pdf](01_Requirements/SRS_Ek_FR-20.pdf) (kaynak: [SRS_Ek_FR-20.md](01_Requirements/SRS_Ek_FR-20.md)) |
| SRS eki: FR-21 Verilerimi indir (CR-01, v1.1) | [01_Requirements/SRS_Ek_FR-21.pdf](01_Requirements/SRS_Ek_FR-21.pdf) (kaynak: [SRS_Ek_FR-21.md](01_Requirements/SRS_Ek_FR-21.md)) |
| User Stories ve Acceptance Criteria | [01_Requirements/User_Stories.pdf](01_Requirements/User_Stories.pdf) |
| Use Case Specifications | [01_Requirements/Use_Case_Specs.pdf](01_Requirements/Use_Case_Specs.pdf) |
| Requirements Review Raporu | [01_Requirements/Requirements_Review.pdf](01_Requirements/Requirements_Review.pdf) |
| Yazılım Test Planı (STP) | [02_Test_Planning/Software_Test_Plan.pdf](02_Test_Planning/Software_Test_Plan.pdf) (kaynak: [Software_Test_Plan.md](02_Test_Planning/source/Software_Test_Plan.md)) |
| Test tasarımı | [02_Test_Planning/Test_Design.pdf](02_Test_Planning/Test_Design.pdf) (kaynak: [Test_Design.md](02_Test_Planning/source/Test_Design.md)) |
| Test ID listesi | [02_Test_Planning/source/test_id_listesi.md](02_Test_Planning/source/test_id_listesi.md) |
| Risk analizi | [02_Test_Planning/Risk_Analysis.xlsx](02_Test_Planning/Risk_Analysis.xlsx) |
| Test durumları | [02_Test_Planning/Test_Cases.xlsx](02_Test_Planning/Test_Cases.xlsx) |
| İzlenebilirlik matrisi (RTM) | [02_Test_Planning/Traceability_Matrix.xlsx](02_Test_Planning/Traceability_Matrix.xlsx) |
| Test verileri | `02_Test_Planning/Test_Data/` (NFR-03 ön deneme fotoğrafları, `ai_50` AI test seti ve etiketleri) |
| Kod inceleme raporu | [04_Static_Verification/Code_Review_Report.pdf](04_Static_Verification/Code_Review_Report.pdf) (kaynak: [Code_Review_Report.md](04_Static_Verification/Code_Review_Report.md)) |
| Statik analiz raporu (Ruff, Radon) | [04_Static_Verification/Static_Analysis_Report.pdf](04_Static_Verification/Static_Analysis_Report.pdf) (kaynak: [Static_Analysis_Report.md](04_Static_Verification/Static_Analysis_Report.md)); ham çıktılar `04_Static_Verification/Static_Analysis/` |
| NFR-04 şifre saklama kod incelemesi (TC-N-07) | [04_Static_Verification/NFR-04_Sifre_Kod_Incelemesi.pdf](04_Static_Verification/NFR-04_Sifre_Kod_Incelemesi.pdf) (kaynak: [NFR-04_Sifre_Kod_Incelemesi.md](04_Static_Verification/NFR-04_Sifre_Kod_Incelemesi.md)) |
| Birim testi raporu | [05_Dynamic_Testing/Unit_Test_Report.pdf](05_Dynamic_Testing/Unit_Test_Report.pdf) |
| Entegrasyon testi raporu | [05_Dynamic_Testing/Integration_Test_Report.pdf](05_Dynamic_Testing/Integration_Test_Report.pdf) |
| Sistem testi raporu (NFR dahil) | [05_Dynamic_Testing/System_Test_Report.pdf](05_Dynamic_Testing/System_Test_Report.pdf) |
| Kapsam raporu | `05_Dynamic_Testing/Coverage_Report/` – sürüm koşuları kök (v1.0-aday), `v1.1/`, `v1.2/` (`html/index.html`, `coverage.xml`, `pytest_cikti_*.txt`); yerel koşuda varsayılan konuma üretilir; CI artifact'ı |
| Test sonuçları (JUnit XML) | `05_Dynamic_Testing/Test_Results/` (`junit_v1.0-aday.xml`, `junit_v1.1.xml`, `junit_v1.2-aday.xml`) |
| NFR-07 kullanılabilirlik görev testi | [06_Validation/NFR-07_Gorev_Testi.pdf](06_Validation/NFR-07_Gorev_Testi.pdf) (kaynak: [NFR-07_Gorev_Testi.md](06_Validation/NFR-07_Gorev_Testi.md)) |
| NFR-07 görev testi sonucu (TC-N-19; v1.1 `1f5abe0`, 4/5 Pass) | [06_Validation/NFR-07_Sonuc_Raporu.pdf](06_Validation/NFR-07_Sonuc_Raporu.pdf) (kaynak: [NFR-07_Sonuc_Raporu.md](06_Validation/NFR-07_Sonuc_Raporu.md)) |
| İşveren UAT raporu ve ekip eki | [06_Validation/UAT_Report_FitDenge.pdf](06_Validation/UAT_Report_FitDenge.pdf) (işveren belgesi, karar KABUL); ek: [06_Validation/UAT_Report_Ek.pdf](06_Validation/UAT_Report_Ek.pdf) (kaynak: [UAT_Report_Ek.md](06_Validation/UAT_Report_Ek.md)) |
| Hata yönetimi kayıtları | [07_Defect_Management/Bug_Report.xlsx](07_Defect_Management/Bug_Report.xlsx), [Change_Request.pdf](07_Defect_Management/Change_Request.pdf) (CR-01), [Regression_Test_Report.pdf](07_Defect_Management/Regression_Test_Report.pdf) (v1.1) |
| Kalite metrikleri raporu | [08_Final_Assessment/Quality_Metrics_Report.pdf](08_Final_Assessment/Quality_Metrics_Report.pdf) (kaynak: [Quality_Metrics_Report.md](08_Final_Assessment/Quality_Metrics_Report.md)) |
| V&V özet raporu (UAT özeti dahil) | [08_Final_Assessment/VV_Summary_Report.pdf](08_Final_Assessment/VV_Summary_Report.pdf) (kaynak: [VV_Summary_Report.md](08_Final_Assessment/VV_Summary_Report.md)) |
| Bireysel katkılar | [08_Final_Assessment/Individual_Contributions.pdf](08_Final_Assessment/Individual_Contributions.pdf) (kaynak: [Individual_Contributions.md](08_Final_Assessment/Individual_Contributions.md)) |
| Yapay zekâ kullanım beyanı | [08_Final_Assessment/AI_Usage_Declaration.pdf](08_Final_Assessment/AI_Usage_Declaration.pdf) (kaynak: [AI_Usage_Declaration.md](08_Final_Assessment/AI_Usage_Declaration.md)) |

## Sürümler

| Sürüm | Açıklama | Durum |
|---|---|---|
| v1.0 | Gereksinimleri karşılayan ilk sürüm (sistem ve NFR testleri sonrası; BUG-009 düzeltmesi) | Etiket `v1.0` = `626ffea` (PR #24 merge'ü, 12.12.2026) |
| v1.1 | Issue #22 düzeltmesi (BUG-010) ve CR-01 FR-21 "Verilerimi indir" | Etiket `v1.1` = `1f5abe0` (PR #25 merge'ü, 12.12.2026) |
| v1.2 (plan) | BUG-011 düzeltmesi (görsel küçültme ve toplam zaman aşımı, V-62) ve sonrası; aday `main` (uygulama kodu `1a32241`) | Etiketlenmedi; v1.2-aday olarak test edildi (Quality_Metrics_Report, VV_Summary_Report). Açık: BUG-012 (Low, kalan hata), NFR-07 ve UAT teyit sonucu |

## Çalışma akışı

- Her iş ayrı bir dalda (branch) yapılır.
- Değişiklikler Pull Request ile ve diğer ekip üyesinin onayıyla `main`'e girer.
- `main` dalına doğrudan push yapılmaz.
- Commit mesajları Türkçe yazılır ve ilgili gereksinim ID'sini (FR/NFR/BR) içerir.

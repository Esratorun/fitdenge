## Gözlemler ve açık noktalar (Adım 8-A)

* **BUG-009 (Issue #23, Low/P2):** TC-S-16 ilk koşusunda (`eae05ea`) "Bugün" panelindeki fotoğraf
  düğmesi ve `/fotograf-tara` başlığı SRS UI-03 / UC-01'deki "Fotoğrafı Tara" yerine "Fotoğrafla
  Besin Ekle" idi (PR #20'deki görsel iyileştirmede değişmiş; iki eski arayüz testi yeni adı
  doğruluyordu). Önce kırmızı regresyon testi (`tests/integration/test_bug009_fotografi_tara_adi.py`,
  `ede45e6`), sonra düzeltme (`d761c95`). Yeniden test: TC-S-16 geçti. Durum: Resolved (Hülya
  Cerit'in incelemesi ve Closed onayı bekleniyor).
* **Issue #22 (FR-20, 20.1) açık – bilinen hata:** `/yonetim` araması adında büyük Türkçe harf
  olan kullanıcıları bulamıyor. Bu koşuda düzeltilmedi; RTM'de FR-20 satırında "açık" olarak
  gösterilir, Resolved/Closed sayılmaz.
* **NFR-09 gözlemi (hata değil):** AI anahtarı tanımlı değilken `POST /meals/recognize` doğru
  biçimde 503 + `{code, message, fieldErrors}` döndürüyor, ancak bu durum log'a yazılmıyor;
  log kaydı yalnızca servis çağrısı gerçekten başarısız olduğunda düşüyor
  (`food_recognition.py`). Gereksinim (NFR-09: kullanıcıya stack trace gitmez, hata log'a yazılır)
  servis hatası için karşılanıyor; yapılandırma eksikliğinin de loglanması inceleme notu olarak
  bırakıldı.
* **NFR-02 / NFR-03 (TC-N-02, TC-N-04, TC-N-05): v1.0-aday koşusunda Not Run – fotoğraf
  bekleniyordu.** Ölçüm script'leri (`tests/nfr/olc_ai_sure.py`, `tests/nfr/olc_ai_dogruluk.py`) ve
  etiket doğrulayıcı (`scripts/nfr_etiket_dogrula.py`) birim testleriyle
  (`tests/nfr/test_nfr_ai_set_dogrulama.py`) denetlendi. NFR-02'nin 10 sn zaman aşımı (TC-N-03) mock
  ile otomatik test edildi. Resmi ölçüm Adım 8-B'de v1.1 kodunda yapıldı: TC-N-02 ve TC-N-05
  **Fail** (hedefler karşılanmadı); sonuçlar, kalan riskler ve görsel kaynakları aşağıdaki
  "Adım 8-B" bölümlerindedir.
* **NFR-07 (TC-N-19) ve UAT (TC-A-*): Not Run** – manuel oturumlar kabul aşamasında yürütülecek.
* **TC-S-15..19** test planında "Manuel" (tarayıcı) olarak tanımlıdır; uygulama içi tarayıcıda
  yürütüldü ve aynı kontroller `scripts/ui_manuel_kanit.py` ile Chrome headless'ta tekrarlanıp
  ekran görüntüsü ve ölçümler `05_Dynamic_Testing/TC-S_Manuel/` altına yazıldı. Sunucu, seed
  `--demo` verisiyle kurulmuş geçici bir veritabanında çalıştı (demo veritabanı kullanılmadı).

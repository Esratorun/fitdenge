# Bireysel Katkılar – FitDenge V&V Final Projesi

Grup: Esra Torun, Hülya Cerit. Ders: Yazılım Doğrulama ve Geçerleme, 2026–2027 Güz.
Depo: github.com/Esratorun/fitdenge. Sürümler: v1.0 etiketi (commit 626ffea, PR #24 merge'ü) ve v1.1 etiketi (commit 1f5abe0, PR #25 merge'ü). Bu belgedeki durum: main 4f37a44 (PR #31 merge'ü) ve docs/final-raporlar-3 dalı, 12.12.2026.

> Not: Commit sayısı tek başına katkı ölçütü değildir. Aşağıda her öğrencinin rolü, ürettiği çıktılar ve bağlantıları verilmiştir. Köşeli parantezli `[DOĞRULA]` satırları teslimden önce öğrenciler tarafından kontrol edilip tamamlanacaktır.

## 0. Girdi belgeleri (işveren ekibi)
İlk aşama belgeleri (Project Vision, SRS, User Stories ve Acceptance Criteria, Use Case Specifications, Requirements Review) işveren ekibi olarak Rabia Kayıkçı ve Alper Serin tarafından hazırlanıp grubumuza gönderilmiştir. Bu belgeler grubumuzun geliştirme ve test çalışmalarının girdisidir; yazarlığı bize ait değildir. Belgelerde net olmayan noktalar için işverene soru sorulmamış, varsayım olarak kaydedilmiştir (V-01..V-62, STP §15). Tek Change Request (CR-01, FR-21 "Verilerimi indir") v1.1'de uygulanmıştır (`07_Defect_Management/Change_Request.pdf`).

## 1. Esra Torun – Geliştirici

**Rol:** Uygulamanın geliştirilmesi, test otomasyonu, sistem ve NFR testlerinin yürütülmesi ve ölçümleri, hata düzeltmeleri, değişiklik talebi ve v1.1.

**Doküman katkıları**
- Software Test Plan (v1.28), Test Design (v1.25), Risk Analysis (28 risk), Test_Cases.xlsx (249 TC), Traceability_Matrix.xlsx; varsayımlar V-01..V-62 (STP §15).
- Unit, Integration ve System test raporları ile Coverage_Report (05_Dynamic_Testing/); test yürütme kaydı (Test_Cases.xlsx › Yurutme_Kaydi; v1.0-aday, v1.1 ve BUG-011 sonrası kısmi yürütme v1.2-aday; NFR-07 görev testi sonucu TC-N-19 ve işveren UAT sonuçlarının TC-A-01..08'e işlenmesi – kaynakları Hülya'nın sonuç raporu ve işveren UAT raporu).
- SRS ekleri FR-20 ve FR-21, Change_Request.pdf (CR-01), Regression_Test_Report.pdf (v1.1).
- Bug_Report.xlsx satırları BUG-007..BUG-012 (BUG-012: işveren UAT gözlemi, Issue #33; BUG-007 ve BUG-008'in kapanışı 12.12.2026'da Issue #19 ve #21 kayıtlarından aktarıldı).
- Static_Analysis_Report.pdf (Ruff/Radon; 04_Static_Verification/). Code_Review_Report v1.4: PR #18, #20, #24, #25, #26 bulgularının (18.1–26.4) PR kayıtlarından rapora aktarılması (bulguların kendisi Hülya'nın incelemelerine aittir).
- Quality_Metrics_Report.pdf ve VV_Summary_Report.pdf (08_Final_Assessment/; PR #34 ve docs/final-raporlar-3), UAT_Report_Ek.pdf (06_Validation/: test edilen sürümün çıkarımı, elle denenen kriterlerin sunucu kaydıyla karşılaştırılması, gözlem kararları).

**Kod ve test katkıları**
- M1–M7 modülleri ve FR-01..FR-19 (kod, veritabanı geçişleri, API, arayüz); FR-20 admin kullanıcı yönetimi (PR #20, migration 0006); FR-21 Verilerimi indir (CR-01, PR #25).
- Otomatik testler: v1.0 tam koşu (aa14c2c) 1311 passed, 1 skipped, statement %100, branch %99,79; v1.1 tam koşu (2aa8350) 1389 passed, 1 skipped, statement 3700/3700 = %100, branch 495/496 = %99,80. GitHub Actions CI her push ve PR'da.
- NFR-01 Locust yük testi, NFR-08 yeniden başlatma testi, NFR-02/03 ölçüm betikleri ve ölçümlerin koşulması (05_Dynamic_Testing/).
- **Adım 8-B ölçümleri (NFR-02, NFR-03; ai_50 seti):** ilk resmi koşu 12.12.2026 (v1.1 kodu): NFR-03 isabet 30/50 = %60,00 (hedef ≥ %70) **Fail**, NFR-02 ≤ 5 sn 13/30 = %43,33 (hedef ≥ %90) **Fail**; TC-N-02 ve TC-N-05 Fail olarak kaydedildi (PR #26). Kök neden incelemesi → BUG-011 (Issue #27). Düzeltmeden sonra aynı setle tek koşu: NFR-03 41/50 = %82,00 **Pass**, NFR-02 28/30 = %93,33 **Pass** (PR #29); ilk koşunun Fail kayıtları değiştirilmeden korundu.
- Hata düzeltmeleri (önce kırmızı regresyon testi, sonra düzeltme): BUG-007 (#19, c440a87, PR #18), BUG-008 (#21, f0e9c6d, PR #20), BUG-009 (#23, d761c95, PR #24), BUG-010 (#22, 4bb2450, PR #25), BUG-011 (#27, 5fd15af, PR #28; V-62 – görsel uzun kenarı 1600 px'e küçültülür, 10 sn toplam süre, geç gelen sonuç yok sayılır).
- GitHub'da Esra'nın hesabıyla açılan ve merge edilen 18 PR (hepsi Hülya'nın onayıyla, Esra'nın hesabından merge edildi; #30 ve #34 final raporlar 1–2, aşağıdaki listeye ek): #1 test planlama (STP, risk, test tasarımı, test case'ler, RTM), #2 altyapı (proje yapısı, veri modeli, seed, test ve CI), #3 M1, #5 M2, #6 görev dağılımı güncellemesi (STP v1.10), #7 M3, #9 M4, #12 M5, #13 M6, #18 M7, #20 görsel iyileştirme + BUG-008 + FR-20, #24 Adım 8-A sistem/NFR testleri ve BUG-009 (merge'ü v1.0), #25 v1.1: BUG-010 ve CR-01 FR-21 (merge'ü v1.1), #26 Adım 8-B NFR-02/03 resmi ölçümü (Fail), #28 BUG-011 düzeltmesi (V-62), #29 BUG-011 düzeltme sonrası ölçüm (Pass).
- Çalışma biçimi: kod, test ve belge üretiminde Claude Code kullanıldı (bkz. AI_Usage_Declaration); bütün çıktılar PR üzerinden Hülya tarafından incelendi, bulgulara "Karar – Gerekçe – Düzeltme – Test" biçiminde yanıt verildi.

**İnceleme ve QA katkıları**
- Hülya'nın hesabıyla açılan PR #11 (kod inceleme raporu, Bug_Report, NFR-07 görev testi taslağı) ve PR #17 (Code_Review_Report v1.3, Bug_Report) Esra tarafından incelenip merge edildi. PR #11'de Esra önce değişiklik istedi (6 madde: rapor durumları, Bug_Report alanları, NFR-07 süre kuralı V-34), düzeltmelerden sonra onaylayıp merge etti (48089c5). GitHub etkinlik kaydına göre (`gh api "repos/Esratorun/fitdenge/activity?ref=refs/heads/docs/raporlar-hulya"`) 07.12.2026 00:05'te Esra'nın hesabından, yazarı "Claude" olan 3 commit gönderildi (`a61dff2`, `37e3d9b`, `5a2304c`); 00:09'da yine Esra'nın hesabından force push ile bunların yerine yazarı Hülya Cerit olan 3 commit konuldu (`5328d12`, `b344d56`, `7f2adc5`). İki sürüm arasındaki içerik farkı: Code_Review_Report.md'de 1 satır, Bug_Report.xlsx'te 1 hücre ve Code_Review_Report.pdf'in yeniden üretimi. PR'ın son geçmişindeki 9 commit'in yazarı Hülya'dır. Force push'un nedeni hatırlanmıyor (Hülya: [PR #30 incelemesi 30.6](https://github.com/Esratorun/fitdenge/pull/30#pullrequestreview-6314447828); Esra: 12.12.2026). Kayıt: 07.12 00:05 Esra'nın hesabından yazarı Claude olan 3 commit, 00:09 force push ile yazarı Hülya olan 3 commit.
- Tarayıcıda geliştirici denemeleri: yerel olarak yakalanan, Issue açılmayan hata (topluluk sayfasında oturumsuz uyarısı, commit bed6f35).
- Hata yönetimi: BUG-008 (Issue #21, ekip içi kullanım denemesi), BUG-009 (Issue #23, sistem testi TC-S-16), BUG-010 (Issue #22, Hülya'nın 20.1 bulgusu), BUG-011 (Issue #27, Hülya'nın 26.4 sorusu üzerine kök neden incelemesi) Issue'larının açılması ve düzeltilmesi; kırmızı regresyon testi önce, düzeltme sonra.
- İşveren testi için uygulamanın geçici olarak Cloudflare Tunnel ile erişime açılması: hesapsız Cloudflare quick tunnel, Esra açtı; 12.12.2026, başlangıç 19:37, bitiş yaklaşık 22:10 (Türkiye saati); demo veriyle (bkz. AI_Usage_Declaration §1, 06_Validation/UAT_Report_Ek §5).

**Bağlantılar**
- Pull Request'ler: https://github.com/Esratorun/fitdenge/pulls?q=is%3Apr+author%3AEsratorun
- Issue'lar: https://github.com/Esratorun/fitdenge/issues?q=author%3AEsratorun

## 2. Hülya Cerit – Test ve inceleme sorumlusu

**Rol:** Pull Request kod incelemeleri, hata doğrulama ve yeniden test, kullanılabilirlik/UAT çalışmalarının yönetimi, NFR-02/NFR-03 fotoğraf setinin (ai_50) hazırlanması ve ölçüm sonuçlarının bağımsız kontrolü.

**Doküman katkıları**
- Code_Review_Report (v1.0–v1.3; PR #2, #3, #5, #7, #9, #12, #13 bulguları). v1.4'te eklenen PR #18, #20, #24, #25, #26 bulguları (18.1–26.4) Hülya'nın PR incelemelerinden alınmıştır; rapora aktarımı Esra yapmıştır. Hülya, v1.4 eklemelerinin tamamını kontrol ettiğini hatırlamıyor ([PR #34 incelemesi](https://github.com/Esratorun/fitdenge/pull/34#pullrequestreview-6314791232)).
- Bug_Report.xlsx: BUG-001..006 satırları (PR #11 ve #17); BUG-007..011 için yeniden test sonuçları ve Issue kanıtları.
- NFR-07 görev testi planı ve kâğıdı (06_Validation/NFR-07_Gorev_Testi).
- NFR-07 görev testinin yürütülmesi (gözlemci; 12.12.2026 18:36–19:02, 5 ekip dışı gönüllü, v1.1 `1f5abe0`) ve sonuç raporu: 4/5 katılımcı başarılı, **Pass**; sapmalar raporun §6'sında ([06_Validation/NFR-07_Sonuc_Raporu.md](../06_Validation/NFR-07_Sonuc_Raporu.md), PR #31).
- İşveren UAT raporunun depoya eklenmesi ([06_Validation/UAT_Report_FitDenge.pdf](../06_Validation/UAT_Report_FitDenge.pdf), PR #32).
- İlk aşama belgeleri işveren ekibinden geldiği için bu aşamada belge yazarlığı yoktur (bkz. Bölüm 0).

**Test ve inceleme katkıları**
- Her PR'ın tarayıcı ve belge incelemesi; bulgular kendisi tarafından doğrulanmıştır (uydurma bulgu yazılmamıştır).
- BUG-001..010 için yeniden test: Pass. BUG-011 için retest Pass ([Issue #27 yorumu](https://github.com/Esratorun/fitdenge/issues/27), 12.12.2026 19:37) ve PR #29 onayı; Bug_Report'ta **Closed**.
- PR #18 (M7): Request changes → BUG-007 (Issue #19), retest Pass; 18.2 ve 18.3 notları.
- PR #20: görsel iyileştirme, BUG-008 retest (Issue #21) ve FR-20 /yonetim tarayıcı incelemesi; 20.1 bulgusu (/yonetim aramasında büyük Türkçe harfler) → Issue #22 (BUG-010).
- PR #24: BUG-009 retest Pass ([Issue #23](https://github.com/Esratorun/fitdenge/issues/23)) ve 24.1 bulgusu (Test_Cases Ozet sayımı; özgün metin bulunamadı; bulgu geliştiricinin yanıtından aktarıldı. Önem etiketi Düşük, inceleyen onayladı – [PR #30 incelemesi](https://github.com/Esratorun/fitdenge/pull/30#pullrequestreview-6314447828)).
- PR #25: BUG-010 retest Pass, FR-21 tarayıcı ve Excel kontrolleri, V-55 sorusu (25.1), merge öncesi belge güncellemesi isteği (25.2).
- PR #26: NFR-02/03 sayılarının CSV'lerden yeniden hesaplanması; 26.1–26.3 düzeltme istekleri ve 26.4 sorusu (291,72 sn) → BUG-011 (Issue #27).
- PR #28: BUG-011 1. aşama kontrolleri (kod) ve "Closes #27" yerine "Refs #27" önerisi; PR #29: iki ölçüm koşusunun CSV ve rapor sayılarının kontrolü, BUG-011 retest Pass.
- NFR-02/NFR-03 test seti ai_50 (50 fotoğraf, 31 farklı besin, NFR-02 için seçili 30 fotoğraf; `02_Test_Planning/Test_Data/ai_50/`, hazırlayan Hülya Cerit – System_Test_Report). Fotoğrafların kaynağı ve lisansı (kendi çekimi / serbest lisanslı) `[tamamlanınca doğrula]`.

**Bağlantılar**
- İncelediği PR'lar: https://github.com/Esratorun/fitdenge/pulls?q=is%3Apr+reviewed-by%3AHulyacerit
- Kendi hesabıyla açtığı PR'lar: #11, #17, #31 (NFR-07 sonuç raporu) ve #32 (UAT raporu) (https://github.com/Esratorun/fitdenge/pulls?q=is%3Apr+author%3AHulyacerit).
- Issue'lar: Hülya'nın hesabıyla açılanlar #14, #15, #16 (BUG-004..006, PR #13 incelemesi) ve #19 (BUG-007, PR #18 incelemesi); Esra'nın hesabıyla açılanlar #4, #8, #10, #21, #22, #23, #27. Esra'nın açtığı Issue'lardan #22 (20.1) ve #27 (26.4) Hülya'nın inceleme bulgularına dayanır; yeniden test sonuçlarını Hülya yazmıştır (örn. Issue #19, #21, #23, #27 yorumları).

## 3. Ortak çalışmalar
- Çapraz inceleme: Esra'nın 18 PR'ı Hülya tarafından, Hülya'nın 2 PR'ı (#11, #17; doküman ve rapor) Esra tarafından incelenmiştir. Hülya'nın #31 ve #32 PR'ları Esra'nın hesabından merge edildi; GitHub'da bu ikisine inceleme kaydı yoktur.
- İşveren testi: uygulama, işveren ekibinin denemesi için demo veriyle geçici olarak dışarıya açılmıştır (Cloudflare Tunnel; bkz. AI_Usage_Declaration §1). Sonuç: işveren UAT raporu ([06_Validation/UAT_Report_FitDenge.pdf](../06_Validation/UAT_Report_FitDenge.pdf)) kararı **KABUL** (12.12.2026, sürüm `1a32241`; 39 Pass, 2 Partial, 0 Fail).
- UAT (işveren ekip: Alper Serin, Rabia Kayıkçı): karar **KABUL**; 41 AC'den 39 Pass, 2 Partial (AC-08.3, AC-09.1), 0 Fail. Yürütme kaydında TC-A-01..04, 06..08 Pass, TC-A-05 Blocked. Elle denenen 18 kriterin geliştirici kayıtlarıyla teyidi karşılanamadı (Var 2, Kısmen 1, Yok 15; 06_Validation/UAT_Report_Ek).
- NFR-07 (5 ekip dışı gönüllü, v1.1 `1f5abe0`): 4/5 Pass – sapmalarla (UAT grubundan katılımcı yok, süreler kayıt saatlerinden üst sınır, tamamlanma koşulunun içeriği veritabanından ayrıca kontrol edilmedi, K5 başarısız).
- Sunuma her iki öğrenci de hazırlanır; her öğrenci kendi alanındaki soruları yanıtlar.

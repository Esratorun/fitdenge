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

## Teknoloji

- Python
- FastAPI

Kullanılacak araçlar ve sürümleri Yazılım Test Planı'nda (STP) netleşecektir.

## Kurulum

_Hazırlanıyor._

## Çalıştırma

_Hazırlanıyor._

## Testler ve kapsam

_Hazırlanıyor._

## Örnek veri / seed

_Hazırlanıyor._

## Klasör yapısı

| Klasör | Açıklama |
|---|---|
| `01_Requirements/` | İşveren ekipten gelen gereksinim belgeleri (içerikleri değiştirilmez) |
| `02_Test_Planning/` | Test planı (STP) ve test tasarım belgeleri |
| `02_Test_Planning/source/` | Belge kaynakları (Markdown) ve Excel/PDF üreten script'ler |
| `02_Test_Planning/Test_Data/` | Test verileri |
| `03_Application/src/` | Uygulama kaynak kodu |
| `03_Application/tests/` | Otomatik testler |
| `04_Static_Verification/` | Statik doğrulama: kod gözden geçirme, lint ve karmaşıklık raporları |
| `05_Dynamic_Testing/` | Dinamik test sonuçları |
| `05_Dynamic_Testing/Coverage_Report/` | Kod kapsam raporu |
| `06_Validation/` | Geçerleme: kabul testleri (UAT) |
| `07_Defect_Management/` | Hata kayıtları ve değişiklik talepleri (CR) |
| `08_Final_Assessment/` | Final değerlendirme raporu |
| `.github/workflows/` | GitHub Actions CI tanımları |

## Doküman bağlantıları

| Doküman | Konum |
|---|---|
| Project Vision Document | [01_Requirements/Project_Vision.pdf](01_Requirements/Project_Vision.pdf) |
| SRS – Yazılım Gereksinimleri Belirtimi | [01_Requirements/SRS.pdf](01_Requirements/SRS.pdf) |
| User Stories ve Acceptance Criteria | [01_Requirements/User_Stories.pdf](01_Requirements/User_Stories.pdf) |
| Use Case Specifications | [01_Requirements/Use_Case_Specs.pdf](01_Requirements/Use_Case_Specs.pdf) |
| Requirements Review Raporu | [01_Requirements/Requirements_Review.pdf](01_Requirements/Requirements_Review.pdf) |
| Yazılım Test Planı (STP) | [02_Test_Planning/Software_Test_Plan.pdf](02_Test_Planning/Software_Test_Plan.pdf) (kaynak: [Software_Test_Plan.md](02_Test_Planning/source/Software_Test_Plan.md)) |
| Test tasarımı | [02_Test_Planning/Test_Design.pdf](02_Test_Planning/Test_Design.pdf) (kaynak: [Test_Design.md](02_Test_Planning/source/Test_Design.md)) |
| Test ID listesi | [02_Test_Planning/source/test_id_listesi.md](02_Test_Planning/source/test_id_listesi.md) |
| Risk analizi | [02_Test_Planning/Risk_Analysis.xlsx](02_Test_Planning/Risk_Analysis.xlsx) |
| Test durumları | [02_Test_Planning/Test_Cases.xlsx](02_Test_Planning/Test_Cases.xlsx) |
| İzlenebilirlik matrisi (RTM) | [02_Test_Planning/Traceability_Matrix.xlsx](02_Test_Planning/Traceability_Matrix.xlsx) |
| Test verileri | `02_Test_Planning/Test_Data/` – hazırlanıyor |
| Statik doğrulama raporu | `04_Static_Verification/` – hazırlanıyor |
| Dinamik test raporu | `05_Dynamic_Testing/` – hazırlanıyor |
| Kapsam raporu | `05_Dynamic_Testing/Coverage_Report/` – hazırlanıyor |
| Geçerleme / UAT raporu | `06_Validation/` – hazırlanıyor |
| Hata yönetimi kayıtları | `07_Defect_Management/` – hazırlanıyor |
| Final değerlendirme raporu | `08_Final_Assessment/` – hazırlanıyor |

## Sürümler

| Sürüm | Açıklama | Durum |
|---|---|---|
| v1.0 | Gereksinimleri karşılayan ilk sürüm (sistem ve NFR testleri sonrası) | Hazırlanıyor |
| v1.1 | UAT bulguları, hata düzeltmeleri ve değişiklik talepleri sonrası sürüm | Hazırlanıyor |

## Çalışma akışı

- Her iş ayrı bir dalda (branch) yapılır.
- Değişiklikler Pull Request ile ve diğer ekip üyesinin onayıyla `main`'e girer.
- `main` dalına doğrudan push yapılmaz.
- Commit mesajları Türkçe yazılır ve ilgili gereksinim ID'sini (FR/NFR/BR) içerir.

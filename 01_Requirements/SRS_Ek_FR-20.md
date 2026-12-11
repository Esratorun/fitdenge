# FitDenge – SRS v1.0 Eki: FR-20 Admin kullanıcı yönetimi

| Alan | Değer |
|---|---|
| Belge | SRS v1.0 eki (`SRS.pdf` değişmeden kalır; bu ek onunla birlikte okunur) |
| Tarih | 12.12.2026 |
| Talep | Kullanıcı (ekip) talebi, 12.12.2026; PR #20 |
| Hazırlayan | Esra Torun |
| İlgili varsayımlar | V-49, V-50 (STP §15, Test_Design §8) |
| İlgili testler | Test_Design §3.5 (TC-U-114..TC-U-116, TC-I-59..TC-I-66), §7 (TC-N-26, TC-N-27) |

## 1. Gereksinim

| ID | Modül | Gereksinim | Öncelik |
|---|---|---|---|
| FR-20 | M1 Hesap ve kimlik / M4 | Admin, Danışan (Kullanıcı), Diyetisyen ve Spor Koçu hesaplarını tek ekrandan (`/yonetim`) listeler, arar ve filtreler; yeni hesap ekler; hesap bilgilerini düzenler; hesaba yeni şifre atar; hesabı siler (pasife alır). Yalnızca Admin rolü erişir. | Yüksek |

## 2. Ayrıntı

1. **Liste:** ad soyad, e-posta, rol, durum (Aktif / Pasif; uzmanlarda başvuru durumu) ve
   kayıt tarihi. Arama ad veya e-posta üzerinde, büyük/küçük harf duyarsız; rol ve durum
   filtresi; en yeni üstte, imleçle 20'şer sayfa ("Daha fazla göster", V-43 ile aynı yöntem).
   Admin hesapları listede yer almaz.
2. **Ekle:** kayıtla (FR-01) aynı alanlar ve kurallar: ad soyad, e-posta (benzersiz, V-16), rol,
   başlangıç şifresi, doğum tarihi (18+, BR-01), boy, kilo ve zorunlu "Kişinin KVKK açık rızası
   alındı" beyanı. Uzman için uzmanlık açıklaması, özgeçmiş (50-1000) ve aylık ücret
   (100-10000) zorunludur; belge istenmez. Admin'in eklediği uzman doğrudan onaylıdır (V-49).
3. **Düzenle:** rol dışındaki alanlar (ad soyad, e-posta, doğum tarihi, boy, kilo; uzmanda
   uzmanlık, özgeçmiş, ücret) kayıttaki doğrulamalarla değişir.
4. **Şifre:** şifreler güvenlik nedeniyle görüntülenemez, yalnızca yenisi atanabilir (V-50);
   yeni şifre bcrypt ile saklanır (NFR-04), hedef hesabın oturumları kapanır.
5. **Sil:** onay penceresiyle; silme hesabı pasife alır (V-50). Aktif aboneliği olan danışan
   veya uzman silinemez; admin kendi hesabını silemez.

## 3. Kabul kriterleri

| ID | Kriter |
|---|---|
| FR-20.1 | Admin dışı roller `/admin/users` uç noktalarında 403, oturumsuz istek 401 alır; hiçbir hesap değişmez (NFR-05). |
| FR-20.2 | Ekleme ve düzenlemede geçersiz alan 400 ile alanın yanında kayıttaki Türkçe mesajı gösterir; kayıtlı e-posta 409 "Bu e-posta zaten kayıtlı" (AC-01.2). |
| FR-20.3 | Admin'in eklediği uzman belgesiz APPROVED olur, karar veren admin'dir ve uzman listesinde hemen görünür. |
| FR-20.4 | Şifre hiçbir yanıtta, ekranda ve log'da yer almaz; ekranda "Şifreler güvenlik nedeniyle görüntülenemez, yalnızca yenisi atanabilir." notu bulunur. |
| FR-20.5 | Aktif aboneliği olan hesap silinmek istenirse 409 "Aktif aboneliği olan hesap silinemez"; admin kendini silmek isterse 409 "Kendi hesabınızı silemezsiniz". |
| FR-20.6 | Silinen (pasif) hesap giriş yapamaz; yanıt AC-01.4 ile aynı 401 "E-posta veya şifre hatalı"dır; açık oturumları geçersizdir; uzman listede görünmez; geçmiş kayıtları korunur. |

## 4. Kapsam dışı (gelecek sürüm önerileri)

Kullanıcı profil fotoğrafı, toplu işlem, e-posta ile şifre sıfırlama, silinen hesapların geri
alınması.

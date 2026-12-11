"""Arayüz sayfaları – UI-01, UI-02, UI-03, UI-04, V-18, FR-03, FR-04, FR-05.

Sayfalar statik HTML'dir; veriyi ``/auth`` ve ``/me`` uç noktalarından alır. Yetki
denetimi API'dedir (NFR-05); oturumu olmayan kullanıcıyı sayfa betiği giriş ekranına
gönderir. UI-02 hedef sayfaları (Bugün, Danışanlarım, Başvuru durumu, Bekleyen
Başvurular) M1'de yer tutucuydu; içerikleri ilgili modüllerde eklenir.
KVKK aydınlatma metni sayfası (V-18) oturumdan bağımsız herkese açıktır ve örnek metindir.
M2: "Bugün" panelinde öğünler ve günlük toplamlar; "Besin Ekle" (metinle arama, FR-03/FR-05)
ve "Fotoğrafı Tara" (FR-04) ekranları.
M3: "Bugün" paneline su kartı, egzersiz listesi ve enerji dengesi; "Su Hedefi" ayarı (FR-06),
"Egzersiz Ekle/Düzenle" (FR-07) ve "Son 7 gün" (FR-08) ekranları.
M4: kayıtta uzman alanları ve belgeler (FR-09); "Başvuru durumu" ve "Yeniden başvuru" (V-04,
V-25, BR-07), "Bekleyen Başvurular" (FR-10), "Danışanlarım" (V-04) ve profilde uzman bölümü (V-26).
M5: "Uzmanlar" (FR-11), uzman profili ve simüle ödeme (FR-12, UC-04), "Aboneliklerim" (BR-06) ve
oda özeti (V-31). Profil ve oda adresleri kimlik içerir; sayfa betiği kimliği adresten okur.
Görsel iyileştirme: herkese açık "Nasıl kullanılır" sayfası (UI-02, UI-03).
M7: "Topluluk" akışı, paylaşım, beğeni, yorum ve takip (FR-17..FR-19, V-43..V-48).
FR-20: admin "Kullanıcı yönetimi" (/yonetim; V-49, V-50).
"""

from collections.abc import Callable
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

PAGES_DIR = Path(__file__).resolve().parents[1] / "static" / "pages"

# Adres → sayfa dosyası.
PAGES = {
    "/kayit": "kayit.html",
    "/giris": "giris.html",
    "/profil": "profil.html",
    "/bugun": "bugun.html",
    "/danisanlarim": "danisanlarim.html",
    "/basvuru-durumu": "basvuru-durumu.html",
    "/bekleyen-basvurular": "bekleyen-basvurular.html",
    "/kvkk-aydinlatma": "kvkk-aydinlatma.html",
    "/besin-ekle": "besin-ekle.html",
    "/fotograf-tara": "fotograf-tara.html",
    "/su-hedefi": "su-hedefi.html",
    "/egzersiz": "egzersiz.html",
    "/son-7-gun": "son-7-gun.html",
    "/yeniden-basvuru": "yeniden-basvuru.html",
    "/uzmanlar": "uzmanlar.html",
    "/aboneliklerim": "aboneliklerim.html",
    "/topluluk": "topluluk.html",
    "/yonetim": "yonetim.html",  # FR-20: yalnızca admin (yetki API'de)
    "/nasil-kullanilir": "nasil-kullanilir.html",
    # Görsel iyileştirme: role göre kullanım rehberi (statik sayfa; V-18 gibi herkese açık).
    "/nasil-kullanilir/danisan": "nasil-kullanilir-danisan.html",
    "/nasil-kullanilir/uzman": "nasil-kullanilir-uzman.html",
    "/nasil-kullanilir/admin": "nasil-kullanilir-admin.html",
}
# Kimlikli adresler (M5): /uzmanlar/{id}, /oda/{id}.
ID_PAGES = {
    "/uzmanlar/{item_id}": "uzman-profili.html",
    "/oda/{item_id}": "oda.html",
}

router = APIRouter(include_in_schema=False)


def _page_endpoint(file_name: str) -> Callable[[], FileResponse]:
    def endpoint() -> FileResponse:
        return FileResponse(PAGES_DIR / file_name)

    return endpoint


def _id_page_endpoint(file_name: str) -> Callable[[int], FileResponse]:
    def endpoint(item_id: int) -> FileResponse:
        return FileResponse(PAGES_DIR / file_name)

    return endpoint


for _path, _file in PAGES.items():
    router.add_api_route(_path, _page_endpoint(_file), methods=["GET"], name=_file)
for _path, _file in ID_PAGES.items():
    router.add_api_route(_path, _id_page_endpoint(_file), methods=["GET"], name=_file)

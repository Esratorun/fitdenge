"""Arayüz sayfaları – UI-01, UI-02, UI-04, V-18.

Sayfalar statik HTML'dir; veriyi ``/auth`` ve ``/me`` uç noktalarından alır. Yetki
denetimi API'dedir (NFR-05); oturumu olmayan kullanıcıyı sayfa betiği giriş ekranına
gönderir. UI-02 hedef sayfaları (Bugün, Danışanlarım, Başvuru durumu, Bekleyen
Başvurular) bu adımda yer tutucudur; içerikleri ilgili modüllerde eklenir.
KVKK aydınlatma metni sayfası (V-18) oturumdan bağımsız herkese açıktır ve örnek metindir.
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
}

router = APIRouter(include_in_schema=False)


def _page_endpoint(file_name: str) -> Callable[[], FileResponse]:
    def endpoint() -> FileResponse:
        return FileResponse(PAGES_DIR / file_name)

    return endpoint


for _path, _file in PAGES.items():
    router.add_api_route(_path, _page_endpoint(_file), methods=["GET"], name=_file)

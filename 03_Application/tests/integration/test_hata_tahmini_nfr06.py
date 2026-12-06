"""Hata tahmini – TC-I-55, TC-I-58; NFR-06, NFR-09, FR-01, FR-03, FR-04 (Test_Design §6).

Yalnızca kendi test ortamımızda (CO-05).

* TC-I-55 SQL enjeksiyon denemesi: kayıt/giriş e-posta alanı (FR-01, M1) ve besin araması
  (``GET /foods?q=``, FR-03, M2). TC-I-55 bu adımla tamamlandı.
* TC-I-58 ``.jpg`` uzantılı ama içeriği PDF/EXE olan dosya: fotoğraf tanıma (FR-04, M2) burada;
  uzman belgesi (FR-09, M4) ``test_fr09_fr10_uzman_basvurusu.py`` ve ``unit/test_br09_belge.py``
  içinde; gönderi görseli (FR-17, M7) kendi modülünde eklenecek.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, inspect, text
from sqlalchemy.orm import Session

from fitdenge.services.food_recognizer import MockFoodRecognizer
from tests.factories import login, make_user, meal_item_count, register, upload, user_count

pytestmark = pytest.mark.integration

INJECTION_EMAIL = "a@b.com'; DROP TABLE users;--"


def test_tc_i_55_besin_aramasi_or_1_1(
    client: TestClient, db_session: Session, engine: Engine, foods: None
) -> None:
    make_user(db_session, "ali@ornek.com")
    # Kayıt: R-400 (alan: e-posta); tablo ve veri sağlam; 500 yok.
    response = register(client, email=INJECTION_EMAIL)
    assert response.status_code == 400
    assert "email" in response.json()["fieldErrors"]
    # Giriş: `' OR 1=1 --` sorguyu değiştirmez; genel 401, 500 yok.
    for email in ("' OR 1=1 --", INJECTION_EMAIL):
        response = login(client, email, "' OR 1=1 --")
        assert response.status_code == 401
        assert response.json()["message"] == "E-posta veya şifre hatalı"
    assert "users" in inspect(engine).get_table_names()
    assert user_count(db_session) == 1
    with engine.connect() as connection:
        emails = connection.execute(text("SELECT email FROM users")).scalars().all()
    assert emails == ["ali@ornek.com"]
    # Besin araması (FR-03): enjeksiyon metni sıradan arama metnidir → "Sonuç bulunamadı";
    # tablo ve veri sağlam; 500 yok.
    assert login(client, "ali@ornek.com").status_code == 200
    for query in ("' OR 1=1 --", "%%", "__", "pil' OR '1'='1", "'; DROP TABLE foods;--"):
        response = client.get("/foods", params={"q": query})
        assert response.status_code == 200, query
        assert response.json() == {"items": [], "message": "Sonuç bulunamadı"}
    assert len(client.get("/foods", params={"q": "pil"}).json()["items"]) >= 1
    with engine.connect() as connection:
        assert connection.execute(text("SELECT COUNT(*) FROM foods")).scalar_one() == 285


PDF_AS_JPG = b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n" + bytes(1024)
EXE_AS_JPG = b"MZ\x90\x00\x03" + bytes(1024)


def test_tc_i_58_jpg_uzantili_ama_icerigi_pdf(
    client: TestClient, db_session: Session, foods: None, recognizer: MockFoodRecognizer, tmp_path
) -> None:
    """Fotoğraf tanıma: uzantı ve bildirilen tür JPG olsa da içerik PDF/EXE → 400 (içerik
    kontrolü, NFR-06); servis çağrılmaz; dosya saklanmaz, kayıt oluşmaz.
    Kısmi – kalan kısım M7 (gönderi görseli); Test_Design §0.5."""
    assert register(client).status_code == 201
    for content in (PDF_AS_JPG, EXE_AS_JPG):
        response = upload(client, content, "yemek.jpg", "image/jpeg")
        assert response.status_code == 400
        assert response.json()["fieldErrors"] == {
            "photo": "Yalnızca JPG veya PNG fotoğraf yüklenebilir"
        }
    assert recognizer.calls == []
    assert meal_item_count(db_session) == 0
    assert not (tmp_path / "uploads").exists()

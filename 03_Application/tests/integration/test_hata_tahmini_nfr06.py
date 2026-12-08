"""Hata tahmini – TC-I-54, TC-I-55, TC-I-58; NFR-06, NFR-09, FR-01, FR-03, FR-04, FR-13, FR-15,
FR-17, FR-19 (Test_Design §6).

Yalnızca kendi test ortamımızda (CO-05).

* TC-I-55 SQL enjeksiyon denemesi: kayıt/giriş e-posta alanı (FR-01, M1) ve besin araması
  (``GET /foods?q=``, FR-03, M2). TC-I-55 bu adımla tamamlandı.
* TC-I-58 ``.jpg`` uzantılı ama içeriği PDF/EXE olan dosya: fotoğraf tanıma (FR-04, M2) burada;
  uzman belgesi (FR-09, M4) ``test_fr09_fr10_uzman_basvurusu.py`` ve ``unit/test_br09_belge.py``
  içinde; gönderi görseli (FR-17, M7) burada. TC-I-58 M7 ile tamamlandı.
* TC-I-54 script / olay işleyicili metin: oda mesajı ve günlük özet notu (FR-13, FR-15, M6)
  olduğu gibi kaydedilir ve JSON metni olarak döner; oda betiği metni ``textContent`` ile yazar
  (davranışı ``test_ui_oda_sayfasi.py``). M7: gönderi ve yorum (FR-17, FR-19) aynı biçimde;
  topluluk betiği de HTML işlemez (davranışı ``test_ui_topluluk_sayfasi.py``). TC-I-54 M7 ile
  tamamlandı.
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
    kontrolü, NFR-06); servis çağrılmaz; dosya saklanmaz, kayıt oluşmaz."""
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


XSS_PAYLOADS = ["<script>alert(1)</script>", '<img src=x onerror="alert(1)">']


@pytest.mark.parametrize("payload", XSS_PAYLOADS)
def test_tc_i_54_gonderi_yorum_mesaj_metni_script(
    client: TestClient, db_session: Session, payload: str
) -> None:
    """NFR-06 (M6, M7): mesaj, özet notu, gönderi ve yorum kaydedilir, okunurken metin olarak
    aynen döner (HTML'e çevrilmez, temizlenmez); oda ve topluluk betikleri HTML işlemez."""
    from pathlib import Path

    from tests.factories import CLIENT_EMAIL, EXPERT_EMAIL, login_as, room_setup

    room = room_setup(db_session)
    login_as(client, CLIENT_EMAIL)
    sent = client.post(f"/rooms/{room.room_id}/messages", json={"body": payload})
    assert (sent.status_code, sent.json()["body"]) == (201, payload)
    card = client.post(f"/rooms/{room.room_id}/daily-summary", json={"note": payload})
    assert (card.status_code, card.json()["note"]) == (201, payload)
    login_as(client, EXPERT_EMAIL)
    response = client.get(f"/rooms/{room.room_id}/messages")
    assert response.headers["content-type"].startswith("application/json")
    body = response.json()
    assert [m["body"] for m in body["messages"]] == [payload]
    assert [c["note"] for c in body["cards"]] == [payload]
    # M7: gönderi ve yorum (FR-17, FR-19).
    post = client.post("/posts", json={"body": payload})
    assert (post.status_code, post.json()["body"]) == (201, payload)
    comment = client.post(f"/posts/{post.json()['id']}/comments", json={"body": payload})
    assert (comment.status_code, comment.json()["body"]) == (201, payload)
    login_as(client, CLIENT_EMAIL)
    listed = client.get("/posts")
    assert listed.headers["content-type"].startswith("application/json")
    [item] = listed.json()["posts"]
    assert (item["body"], [c["body"] for c in item["comments"]]) == (payload, [payload])
    js_dir = Path(__file__).resolve().parents[2] / "src" / "fitdenge" / "static" / "js"
    for name in ("oda.js", "topluluk.js"):
        script = (js_dir / name).read_text(encoding="utf-8")
        assert "innerHTML" not in script and "insertAdjacentHTML" not in script, name


def test_tc_i_58_gonderi_gorseli_jpg_uzantili_pdf_exe(
    client: TestClient, db_session: Session, tmp_path
) -> None:
    """FR-17 (M7): gönderi görselinin uzantısı ve bildirilen türü JPG, içeriği PDF/EXE → 400
    "Görsel JPG veya PNG olmalı"; gönderi oluşmaz, dosya saklanmaz."""
    from tests.factories import community_rows, share, stored_files

    assert register(client).status_code == 201
    for content in (PDF_AS_JPG, EXE_AS_JPG):
        response = share(client, image=content, name="ogun.jpg", mime="image/jpeg")
        assert response.status_code == 400
        assert response.json()["fieldErrors"] == {"image": "Görsel JPG veya PNG olmalı"}
    assert community_rows(db_session)["posts"] == 0
    assert stored_files(tmp_path / "uploads") == []

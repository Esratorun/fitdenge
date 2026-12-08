"""NFR-09 hata dayanıklılığı – TC-N-22, TC-N-23 (Test_Design §7); AC-03.4, V-05, R-02.

TC-N-22: M2 uç noktasında veritabanı hatası enjekte edilir; yanıtta stack trace/SQL yok, log'da
zaman damgalı kayıt var (altyapı testi: integration/test_error_responses.py).
TC-N-23: AI servisi kapalıyken fotoğraf tanıma anlaşılır hata verir; metinle arama, öğün kaydı,
su ve egzersiz (M3) ile uzman listesi, abone olma ve iptal (M5) ve topluluk (M7: paylaşım, akış,
beğeni, yorum, takip) çalışmaya devam eder. Ayrıca V-46 erişim matrisi: topluluğu danışan ve
APPROVED uzman kullanır; admin ve PENDING/REJECTED uzman her topluluk uç noktasında 403.
"""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from fitdenge.api import meals
from fitdenge.config import Settings
from fitdenge.core.errors import GENERIC_ERROR_MESSAGE
from fitdenge.core.logging import LOG_FILE_NAME
from fitdenge.services.food_recognizer import MockFoodRecognizer
from tests.factories import (
    add_meal,
    add_water,
    add_workout,
    approved_expert,
    jpeg_bytes,
    meal_item_count,
    register,
    subscribe,
    upload,
)

pytestmark = pytest.mark.nfr


def test_tc_n_22_beklenmeyen_istisna_or_veritabani_hatasi(
    client: TestClient, foods: None, settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(*args: object, **kwargs: object) -> None:
        raise OperationalError(
            "SELECT meal_items.kcal FROM meal_items WHERE user_id = ?", (1,), Exception("disk")
        )

    assert register(client).status_code == 201
    monkeypatch.setattr(meals, "day_summary", broken)
    response = client.get("/meal-items")
    assert response.status_code == 500
    assert response.json() == {
        "code": "INTERNAL_ERROR",
        "message": GENERIC_ERROR_MESSAGE,
        "fieldErrors": {},
    }
    for forbidden in ("Traceback", "SELECT", "meal_items", "OperationalError", ".py"):
        assert forbidden not in response.text
    log_text = Path(settings.log_dir, LOG_FILE_NAME).read_text(encoding="utf-8")
    assert re.search(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}\+03:00 ERROR fitdenge\.errors "
        r"Beklenmeyen hata: GET /meal-items",
        log_text,
    )
    assert "OperationalError" in log_text


def test_tc_n_23_ai_servisi_kapali_mock_erisilemez(
    client: TestClient,
    db_session: Session,
    foods: None,
    mets: None,
    recognizer: MockFoodRecognizer,
) -> None:
    recognizer.error = ConnectionError("servis erişilemiyor")
    assert register(client).status_code == 201
    response = upload(client, jpeg_bytes())
    assert response.status_code == 503
    assert response.json()["message"] == (
        "Besin tanıma servisi şu anda kullanılamıyor. Lütfen metinle arama yapın."
    )
    # Metinle arama ve öğün kaydı çalışmaya devam eder (AC-03.4, NFR-09).
    search = client.get("/foods", params={"q": "pil"})
    assert search.status_code == 200
    assert "Pirinç pilavı" in [item["name"] for item in search.json()["items"]]
    assert add_meal(client, db_session).status_code == 201
    assert client.get("/meal-items").json()["totals"]["kcal"] == "260.0"
    assert meal_item_count(db_session) == 1
    # Su ve egzersiz (M3) AI servisinden bağımsızdır.
    assert add_water(client).status_code == 201
    assert client.get("/water-logs").json()["consumedMl"] == 250
    assert add_workout(client).json()["burnedKcal"] == 280
    assert client.get("/energy-balance").json()["netKcal"] == "-20.0"
    # Uzman listesi, abone olma ve iptal (M5, FR-11, FR-12) AI servisinden bağımsızdır.
    expert = approved_expert(db_session)
    assert [e["id"] for e in client.get("/experts").json()["experts"]] == [expert.id]
    created = subscribe(client, expert.id)
    assert created.status_code == 201
    cancelled = client.post(f"/subscriptions/{created.json()['id']}/cancel")
    assert cancelled.json()["status"] == "CANCELLED"
    # Topluluk (M7, FR-17..FR-19) AI servisinden bağımsızdır.
    post = client.post("/posts", json={"body": "Servis kapalıyken paylaşım", "progressCard": True})
    assert post.status_code == 201
    assert post.json()["progressCard"]["kcalIn"] == "260.0"
    post_id = post.json()["id"]
    assert client.post(f"/posts/{post_id}/like").json()["likeCount"] == 1
    assert client.post(f"/posts/{post_id}/comments", json={"body": "Ok"}).status_code == 201
    assert client.post(f"/users/{expert.id}/follow").json()["following"] is True
    assert [p["id"] for p in client.get("/posts").json()["posts"]] == [post_id]
    # Servis kapalıyken yeni istekler de hızlıca anlaşılır hata alır; uygulama çökmez.
    assert upload(client, jpeg_bytes()).status_code == 503
    assert client.get("/health").status_code == 200


COMMUNITY_REQUESTS = [
    ("GET", "/posts", None),
    ("POST", "/posts", {"body": "Merhaba"}),
    ("DELETE", "/posts/{post}", None),
    ("GET", "/posts/{post}/image", None),
    ("POST", "/posts/{post}/like", None),
    ("DELETE", "/posts/{post}/like", None),
    ("POST", "/posts/{post}/comments", {"body": "Harika"}),
    ("POST", "/users/{author}/follow", None),
    ("DELETE", "/users/{author}/follow", None),
]


def test_tc_n_23_v46_dort_rol_topluluk_erisim_matrisi(
    client: TestClient, db_session: Session
) -> None:
    """V-46 (UC-06 aktörü, BR-02, V-04): danışan ve APPROVED uzman → izinli; admin, PENDING ve
    REJECTED uzman → her uç noktada 403 FORBIDDEN, kayıt oluşmaz / silinmez."""
    from fitdenge.models import ApplicationStatus, UserRole
    from tests.factories import (
        add_application,
        community_rows,
        jpeg_bytes,
        login_as,
        make_user,
        share,
    )

    author = make_user(db_session, "yazar@ornek.com")
    login_as(client, "yazar@ornek.com")
    post_id = share(client, image=jpeg_bytes(1024)).json()["id"]
    approved = approved_expert(db_session, email="onayli@ornek.com")
    admin = make_user(db_session, "yonetici@ornek.com", role=UserRole.ADMIN)
    pending = make_user(db_session, "bekleyen@ornek.com", role=UserRole.DIETITIAN)
    add_application(db_session, pending, ApplicationStatus.PENDING)
    rejected = make_user(db_session, "reddedilen@ornek.com", role=UserRole.COACH)
    add_application(db_session, rejected, ApplicationStatus.REJECTED)
    before = community_rows(db_session)
    for user in (admin, pending, rejected):
        login_as(client, user.email)
        for method, path, body in COMMUNITY_REQUESTS:
            url = path.format(post=post_id, author=author.id)
            response = client.request(method, url, json=body)
            assert response.status_code == 403, (user.email, method, url)
            assert response.json()["code"] == "FORBIDDEN"
        assert community_rows(db_session) == before
    # İzinli roller: danışan (yazar) ve APPROVED uzman okur, beğenir, yorum yapar, takip eder.
    login_as(client, approved.email)
    assert client.get("/posts").status_code == 200
    assert client.get(f"/posts/{post_id}/image").status_code == 200
    assert client.post(f"/posts/{post_id}/like").status_code == 200
    assert client.post(f"/posts/{post_id}/comments", json={"body": "Ok"}).status_code == 201
    assert client.post(f"/users/{author.id}/follow").status_code == 200
    assert share(client, "Uzmanın paylaşımı").status_code == 201
    login_as(client, author.email)
    assert client.post(f"/users/{approved.id}/follow").status_code == 200
    assert client.delete(f"/posts/{post_id}").status_code == 204

"""Sistem akışı: topluluk negatif senaryoları – TC-S-14; FR-17, FR-18, UC-06 3c, UC-06 5a, V-11,
V-44 (Test_Design §5).

Kullanıcı kendini takip etmeye çalışır (409, kayıt oluşmaz) ve başkasının gönderisini silmeye
çalışır (403, gönderi yerinde kalır).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import community_rows, feed, login_as, make_user, register, share

pytestmark = pytest.mark.system


def test_tc_s_14_kullanici_kendini_takip_etmeye_calisir(
    client: TestClient, db_session: Session
) -> None:
    assert register(client).status_code == 201
    me = client.get("/me").json()["id"]
    response = client.post(f"/users/{me}/follow")
    assert response.status_code == 409
    assert response.json() == {
        "code": "SELF_FOLLOW",
        "message": "Kendinizi takip edemezsiniz",
        "fieldErrors": {},
    }
    assert community_rows(db_session)["follows"] == 0
    make_user(db_session, "burak@ornek.com")
    login_as(client, "burak@ornek.com")
    post_id = share(client, "Benim gönderim").json()["id"]
    login_as(client, "ayse@ornek.com")
    deleted = client.delete(f"/posts/{post_id}")
    assert deleted.status_code == 403
    assert [p["id"] for p in feed(client)["posts"]] == [post_id]

"""Sistem akışı: topluluk – TC-S-12, TC-S-13; FR-17, FR-18, FR-19, AC-11.1, AC-11.3, AC-11.4,
UC-06, V-43, V-45, V-47 (Test_Design §5).

TC-S-12: A metin + 1 MB JPG + günlük ilerleme kartıyla paylaşır; B gönderiyi iki kez üst üste
beğenir (ikinci tıklama geri alır), yorum yazar, A'yı takip eder ve "Takip Ettiklerim"e geçer;
A kendi gönderisini siler.
TC-S-13 (V-43): 45 gönderi imleç zinciriyle 20 / 20 / 5; ayrıca iki sayfa arasında yeni gönderi
eklenince tekrar ve atlama olmaz; "Takip Ettiklerim" de aynı imleçle sayfalanır.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import User
from tests.factories import (
    BASE_REGISTRATION,
    MB,
    add_meal,
    add_posts,
    add_water,
    add_workout,
    community_rows,
    feed,
    jpeg_bytes,
    login_as,
    make_user,
    register,
    share,
)

pytestmark = pytest.mark.system

A_EMAIL = BASE_REGISTRATION["email"]
B_EMAIL = "burak@ornek.com"
C_EMAIL = "cem@ornek.com"


def _ids(page: dict) -> list[int]:
    return [p["id"] for p in page["posts"]]


def test_tc_s_12_120_karakter_1_mb_jpg(
    client: TestClient, db_session: Session, foods: None, mets: None
) -> None:
    assert register(client).status_code == 201
    a_id = client.get("/me").json()["id"]
    make_user(db_session, B_EMAIL)
    other = make_user(db_session, C_EMAIL)
    login_as(client, C_EMAIL)
    share(client, "C'nin gönderisi")  # takip edilmeyen kullanıcının gönderisi
    # 1. AC-11.1: A'nın bugün kayıtları var; metin + 1 MB JPG + kart.
    login_as(client, A_EMAIL)
    assert add_meal(client, db_session).status_code == 201
    assert add_water(client).status_code == 201
    assert add_workout(client).status_code == 201
    created = share(client, "a" * 120, image=jpeg_bytes(MB), card=True)
    assert created.status_code == 201
    post_id = created.json()["id"]
    top = feed(client)["posts"][0]
    assert top["id"] == post_id
    assert top["progressCard"] == {
        "date": "2026-12-08",
        "kcalIn": "260.0",
        "kcalBurned": 280,
        "waterMl": 250,
    }
    # 2. AC-11.3: B iki kez üst üste beğenir; ilkinde +1, ikincide geri alınır.
    login_as(client, B_EMAIL)
    assert client.post(f"/posts/{post_id}/like").json()["likeCount"] == 1
    assert feed(client)["posts"][0]["liked"] is True
    assert client.delete(f"/posts/{post_id}/like").json()["likeCount"] == 0
    assert feed(client)["posts"][0]["likeCount"] == 0
    # 3. FR-19: yorum görünür.
    assert client.post(f"/posts/{post_id}/comments", json={"body": "Tebrikler!"}).status_code == 201
    assert [m["body"] for m in feed(client)["posts"][0]["comments"]] == ["Tebrikler!"]
    # 4. AC-11.4: B, A'yı takip eder; "Takip Ettiklerim" yalnızca A'nın gönderileri.
    assert len(feed(client)["posts"]) == 2
    assert client.post(f"/users/{a_id}/follow").json()["following"] is True
    following = feed(client, filter="following")["posts"]
    assert [p["author"]["id"] for p in following] == [a_id]
    assert other.id not in {p["author"]["id"] for p in following}
    # 5. UC-06 3a: A kendi gönderisini siler; akıştan kalkar.
    login_as(client, A_EMAIL)
    assert client.delete(f"/posts/{post_id}").status_code == 204
    assert post_id not in _ids(feed(client))
    login_as(client, B_EMAIL)
    assert feed(client, filter="following")["posts"] == []


def test_tc_s_13_akista_45_gonderi(client: TestClient, db_session: Session) -> None:
    """V-43: imleç zinciri 20 / 20 / 5; en yeni üstte; son sayfada nextBefore null."""
    assert register(client).status_code == 201
    author = make_user(db_session, B_EMAIL)
    ids = add_posts(db_session, author, 45)
    newest_first = list(reversed(ids))
    first = feed(client)
    second = feed(client, before=first["nextBefore"])
    third = feed(client, before=second["nextBefore"])
    assert [len(p["posts"]) for p in (first, second, third)] == [20, 20, 5]
    assert _ids(first) + _ids(second) + _ids(third) == newest_first
    assert first["posts"][0]["body"] == "Gönderi 45"
    assert third["nextBefore"] is None


def test_v43_iki_sayfa_arasinda_yeni_gonderi_tekrar_ve_atlama_yok(
    client: TestClient, db_session: Session
) -> None:
    """V-43: 1. sayfa okunduktan sonra 3 yeni gönderi gelir; 2. sayfa kaldığı yerden devam eder."""
    assert register(client).status_code == 201
    author = make_user(db_session, B_EMAIL)
    old = add_posts(db_session, author, 25)
    first = feed(client)
    add_posts(db_session, author, 3, prefix="Yeni")
    second = feed(client, before=first["nextBefore"])
    seen = _ids(first) + _ids(second)
    assert len(seen) == len(set(seen)) == 25
    assert sorted(seen) == sorted(old)
    assert second["nextBefore"] is None
    assert [p["body"] for p in feed(client)["posts"][:3]] == ["Yeni 3", "Yeni 2", "Yeni 1"]


def test_v43_takip_ettiklerim_ayni_imlecle_sayfalanir(
    client: TestClient, db_session: Session
) -> None:
    """V-43, AC-11.4: takip edilen 25 gönderi, takip edilmeyen 30 gönderi arasında; 20 / 5."""
    assert register(client).status_code == 201
    followed: User = make_user(db_session, B_EMAIL)
    other = make_user(db_session, C_EMAIL)
    mine = []
    for _ in range(5):
        mine += add_posts(db_session, followed, 5)
        add_posts(db_session, other, 6)
    assert client.post(f"/users/{followed.id}/follow").status_code == 200
    first = feed(client, filter="following")
    second = feed(client, filter="following", before=first["nextBefore"])
    assert [len(first["posts"]), len(second["posts"])] == [20, 5]
    assert _ids(first) + _ids(second) == sorted(mine, reverse=True)
    assert second["nextBefore"] is None
    assert community_rows(db_session)["posts"] == 55

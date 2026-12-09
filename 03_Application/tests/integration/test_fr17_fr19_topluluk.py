"""Topluluk uç noktaları – FR-17, FR-18, FR-19, BR-10, NFR-06, UC-06, AC-11.1..AC-11.3,
V-09, V-10, V-44, V-45, V-47, V-48 (Test_Design §2.10, §8; SRS 5.2).

Ön koşul: T0 = 08.12.2026 10:00 (Europe/Istanbul). A = taban kayıt (Ayşe, 70 kg), B = ikinci
danışan. Görseller ``upload_dir/posts`` altında saklanır.
"""

import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.config import Settings
from fitdenge.core.clock import ISTANBUL, FixedClock
from fitdenge.core.logging import LOG_FILE_NAME
from fitdenge.models import Post, User, UserRole
from fitdenge.services import community
from tests.conftest import T0
from tests.factories import (
    BASE_REGISTRATION,
    MB,
    PDF_MAGIC,
    PNG_MAGIC,
    add_meal,
    add_water,
    add_workout,
    community_rows,
    feed,
    jpeg_bytes,
    login_as,
    make_user,
    png_bytes,
    register,
    share,
    stored_files,
)

pytestmark = pytest.mark.integration

A_EMAIL = BASE_REGISTRATION["email"]
B_EMAIL = "burak@ornek.com"
EMPTY = {"posts": 0, "likes": 0, "comments": 0, "follows": 0}


@pytest.fixture
def two_users(client: TestClient, db_session: Session) -> tuple[User, User]:
    """A (kayıtla, oturum açık) ve B (veritabanına)."""
    assert register(client).status_code == 201
    a = db_session.scalars(select(User).where(User.email == A_EMAIL)).one()
    b = make_user(db_session, B_EMAIL)
    b.full_name = "Burak Deneme"
    db_session.commit()
    return a, b


def _image_dir(settings: Settings) -> Path:
    return Path(settings.upload_dir) / "posts"


def _error(response: Any) -> tuple[int, str, dict[str, str]]:
    body = response.json()
    return response.status_code, body["code"], body["fieldErrors"]


# --- FR-17 gönderi, AC-11.1, V-47 -------------------------------------------------------------
def test_ac11_1_metin_gorsel_ve_ilerleme_karti_ile_paylasim(
    client: TestClient, db_session: Session, foods: None, mets: None, settings: Settings
) -> None:
    """AC-11.1: 120 karakter + 1 MB JPG + kart; gönderi akışın en üstünde, özetiyle (V-47)."""
    assert register(client).status_code == 201
    assert add_meal(client, db_session).status_code == 201  # 260.0 kcal
    assert add_water(client).status_code == 201  # 250 ml
    assert add_workout(client).status_code == 201  # 280 kcal
    text = "s" * 120
    created = share(client, text, image=jpeg_bytes(MB), card=True)
    assert created.status_code == 201, created.text
    post = created.json()
    assert post["body"] == text
    assert post["progressCard"] == {
        "date": "2026-12-08",
        "kcalIn": "260.0",
        "kcalBurned": 280,
        "waterMl": 250,
    }
    assert post["imageUrl"] == f"/posts/{post['id']}/image"
    assert (post["likeCount"], post["liked"], post["comments"], post["own"]) == (0, False, [], True)
    assert post["createdAt"] == "2026-12-08T10:00:00+03:00"
    assert feed(client)["posts"][0]["id"] == post["id"]
    image = client.get(post["imageUrl"])
    assert image.status_code == 200
    assert image.headers["content-type"] == "image/jpeg"
    assert image.headers["x-content-type-options"] == "nosniff"
    assert image.content == jpeg_bytes(MB)
    assert len(stored_files(_image_dir(settings))) == 1


def test_v47_kart_paylasim_anindaki_degerleri_saklar(
    client: TestClient, db_session: Session, foods: None
) -> None:
    """V-47: paylaşımdan sonra öğün eklenince karttaki değer değişmez."""
    assert register(client).status_code == 201
    assert add_meal(client, db_session).status_code == 201
    post_id = share(client, card=True).json()["id"]
    assert add_meal(client, db_session).status_code == 201
    card = feed(client)["posts"][0]
    assert card["id"] == post_id
    assert card["progressCard"]["kcalIn"] == "260.0"


def test_v47_kayit_yokken_sifir_degerli_kart(client: TestClient) -> None:
    """V-47: bugün hiç kayıt yoksa kart 0 değerlerle paylaşılır; kartsız gönderide kart yok."""
    assert register(client).status_code == 201
    card = share(client, card=True).json()["progressCard"]
    assert card == {"date": "2026-12-08", "kcalIn": "0.0", "kcalBurned": 0, "waterMl": 0}
    assert share(client).json()["progressCard"] is None


def test_v47_gece_yarisina_yakin_paylasimda_istanbul_gunu(
    client: TestClient, db_session: Session, foods: None, fixed_clock: FixedClock
) -> None:
    """V-47, V-08: 23:59 (İstanbul; UTC 20:59) kartı o günün; 00:01 kartı ertesi günün."""
    assert register(client).status_code == 201
    fixed_clock.set(datetime(2026, 12, 8, 23, 59, tzinfo=ISTANBUL))
    assert add_meal(client, db_session).status_code == 201
    late = share(client, card=True).json()["progressCard"]
    assert (late["date"], late["kcalIn"]) == ("2026-12-08", "260.0")
    fixed_clock.set(datetime(2026, 12, 9, 0, 1, tzinfo=ISTANBUL))
    early = share(client, card=True).json()["progressCard"]
    assert (early["date"], early["kcalIn"]) == ("2026-12-09", "0.0")


def test_fr17_json_govdesiyle_gorselsiz_gonderi_kirpilir(client: TestClient) -> None:
    assert register(client).status_code == 201
    response = client.post("/posts", json={"body": "  Merhaba  ", "progressCard": False})
    assert (response.status_code, response.json()["body"]) == (201, "Merhaba")
    assert response.json()["imageUrl"] is None


def test_ac11_2_501_karakter_gonderi_olusmaz(client: TestClient, db_session: Session) -> None:
    """AC-11.2, UC-06 3b: "En fazla 500 karakter" alanın yanında; kayıt yok."""
    assert register(client).status_code == 201
    response = share(client, "x" * 501)
    assert _error(response) == (400, "VALIDATION_ERROR", {"body": "En fazla 500 karakter"})
    assert share(client, " \t\n").json()["fieldErrors"] == {"body": "Gönderi metni boş olamaz"}
    assert community_rows(db_session) == EMPTY


@pytest.mark.parametrize(
    ("image", "name", "status", "message"),
    [
        (jpeg_bytes(6 * MB), "buyuk.jpg", 413, "Görsel en fazla 5 MB olabilir"),
        (PDF_MAGIC + bytes(1024), "belge.jpg", 400, "Görsel JPG veya PNG olmalı"),
        (b"not an image", "metin.jpg", 400, "Görsel JPG veya PNG olmalı"),
        (PNG_MAGIC + bytes(1024), "kart.jpg", 400, "Görsel JPG veya PNG olmalı"),
    ],
)
def test_fr17_gecersiz_gorsel_gonderi_olusturmaz(
    client: TestClient,
    db_session: Session,
    settings: Settings,
    image: bytes,
    name: str,
    status: int,
    message: str,
) -> None:
    """FR-17, NFR-06, V-09, V-10, UC-06 3b: 6 MB 413; içerik resim değilse 400; dosya saklanmaz."""
    assert register(client).status_code == 201
    response = share(client, image=image, name=name)
    assert response.status_code == status
    assert response.json()["fieldErrors"] == {"image": message}
    assert community_rows(db_session) == EMPTY
    assert stored_files(_image_dir(settings)) == []


def test_fr17_metin_ve_gorsel_hatalari_tek_yanitta(client: TestClient) -> None:
    """UI-04: metin ve görsel hatası birlikte; görsel boyutu aşıldıysa 413 (V-10)."""
    assert register(client).status_code == 201
    too_large = share(client, "x" * 501, image=jpeg_bytes(6 * MB))
    assert too_large.status_code == 413
    assert set(too_large.json()["fieldErrors"]) == {"body", "image"}
    wrong_type = share(client, "", image=b"abc", name="a.png")
    assert wrong_type.status_code == 400
    assert set(wrong_type.json()["fieldErrors"]) == {"body", "image"}


def test_fr17_iki_gorsel_ve_baska_dosya_alani_reddedilir(
    client: TestClient, db_session: Session
) -> None:
    assert register(client).status_code == 201
    two = client.post(
        "/posts",
        data={"body": "iki görsel"},
        files=[
            ("image", ("a.jpg", jpeg_bytes(1024), "image/jpeg")),
            ("image", ("b.jpg", jpeg_bytes(1024), "image/jpeg")),
        ],
    )
    assert _error(two) == (400, "VALIDATION_ERROR", {"image": "En fazla bir görsel eklenebilir"})
    other = client.post(
        "/posts", data={"body": "x"}, files={"photo": ("a.jpg", jpeg_bytes(1024), "image/jpeg")}
    )
    assert _error(other) == (400, "VALIDATION_ERROR", {"photo": "Bu alan kabul edilmiyor."})
    assert community_rows(db_session) == EMPTY


def test_fr17_png_gorsel_png_turuyle_sunulur(client: TestClient) -> None:
    assert register(client).status_code == 201
    post = share(client, image=png_bytes(), name="kart.png", mime="image/png").json()
    response = client.get(post["imageUrl"])
    assert (response.status_code, response.headers["content-type"]) == (200, "image/png")


def test_fr17_gorseli_olmayan_veya_olmayan_gonderinin_gorseli_404(client: TestClient) -> None:
    assert register(client).status_code == 201
    post_id = share(client).json()["id"]
    for path in (f"/posts/{post_id}/image", "/posts/999/image"):
        response = client.get(path)
        assert response.status_code == 404
    assert client.get(f"/posts/{post_id}/image").json()["message"] == "Görsel bulunamadı"
    assert client.get("/posts/999/image").json()["message"] == "Gönderi bulunamadı"


def test_fr17_gorsel_dosyasi_diskte_yoksa_404(client: TestClient, settings: Settings) -> None:
    assert register(client).status_code == 201
    post = share(client, image=jpeg_bytes(1024)).json()
    for path in stored_files(_image_dir(settings)):
        path.unlink()
    response = client.get(post["imageUrl"])
    assert (response.status_code, response.json()["message"]) == (404, "Görsel bulunamadı")


def test_nfr08_gonderi_kaydi_basarisizsa_gorsel_dosyasi_silinir(
    client: TestClient,
    db_session: Session,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """NFR-08: commit başarısızsa yarım kayıt ve dosya kalmaz; 500 genel mesaj."""
    assert register(client).status_code == 201

    def broken(*args: object, **kwargs: object) -> None:
        raise RuntimeError("disk dolu")

    monkeypatch.setattr(community, "water_day", broken)
    response = share(client, image=jpeg_bytes(1024), card=True)
    assert response.status_code == 500
    assert community_rows(db_session) == EMPTY
    assert stored_files(_image_dir(settings)) == []


# --- V-48 silme ---------------------------------------------------------------------------------
def test_v48_gonderi_begeni_yorum_ve_gorsel_birlikte_silinir(
    client: TestClient, db_session: Session, two_users: tuple[User, User], settings: Settings
) -> None:
    """UC-06 3a, V-48: kayıtlar tek transaction'da; dosya diskten; görsel adresi 404."""
    post = share(client, image=jpeg_bytes(1024)).json()
    login_as(client, B_EMAIL)
    assert client.post(f"/posts/{post['id']}/like").status_code == 200
    assert client.post(f"/posts/{post['id']}/comments", json={"body": "Süper"}).status_code == 201
    assert client.post(f"/users/{two_users[0].id}/follow").status_code == 200
    login_as(client, A_EMAIL)
    assert community_rows(db_session) == {"posts": 1, "likes": 1, "comments": 1, "follows": 1}
    response = client.delete(f"/posts/{post['id']}")
    assert (response.status_code, response.content) == (204, b"")
    assert community_rows(db_session) == {"posts": 0, "likes": 0, "comments": 0, "follows": 1}
    assert stored_files(_image_dir(settings)) == []
    assert client.get(post["imageUrl"]).status_code == 404
    assert feed(client)["posts"] == []
    assert client.delete(f"/posts/{post['id']}").status_code == 404


def test_v48_gorselsiz_gonderi_silinir_baska_dosyaya_dokunulmaz(
    client: TestClient, db_session: Session, two_users: tuple[User, User], settings: Settings
) -> None:
    """UC-06 3a, V-48: görseli olmayan gönderi silinir; diğer gönderinin görseli yerinde kalır."""
    text_only = share(client).json()
    with_image = share(client, image=jpeg_bytes(1024)).json()
    assert client.delete(f"/posts/{text_only['id']}").status_code == 204
    assert community_rows(db_session)["posts"] == 1
    assert len(stored_files(_image_dir(settings))) == 1
    assert client.get(with_image["imageUrl"]).status_code == 200


def test_v48_dosya_silinemezse_log_ve_yine_204(
    client: TestClient,
    db_session: Session,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """V-48: dosya silme hatası enjekte edilir; yanıt 204, kayıt silinir, hata log'da."""
    assert register(client).status_code == 201
    post_id = share(client, image=jpeg_bytes(1024)).json()["id"]

    def fail(self: Path, missing_ok: bool = False) -> None:
        raise PermissionError("dosya kilitli")

    monkeypatch.setattr(Path, "unlink", fail)
    response = client.delete(f"/posts/{post_id}")
    monkeypatch.undo()
    assert response.status_code == 204
    assert community_rows(db_session)["posts"] == 0
    assert len(stored_files(_image_dir(settings))) == 1
    for handler in logging.getLogger("fitdenge").handlers:
        handler.flush()
    log_text = Path(settings.log_dir, LOG_FILE_NAME).read_text(encoding="utf-8")
    assert "ERROR fitdenge.community Gönderi görseli silinemedi" in log_text
    assert "PermissionError" in log_text


def test_v48_baskasinin_gonderisini_silme_403_hicbir_sey_silinmez(
    client: TestClient, db_session: Session, two_users: tuple[User, User], settings: Settings
) -> None:
    """UC-06 3c, V-48: 403; gönderi, beğeni, yorum ve dosya yerinde."""
    post = share(client, image=jpeg_bytes(1024)).json()
    assert client.post(f"/posts/{post['id']}/like").status_code == 200
    assert client.post(f"/posts/{post['id']}/comments", json={"body": "Not"}).status_code == 201
    login_as(client, B_EMAIL)
    response = client.delete(f"/posts/{post['id']}")
    assert _error(response) == (403, "FORBIDDEN", {})
    assert response.json()["message"] == "Yalnızca kendi gönderinizi silebilirsiniz"
    assert community_rows(db_session) == {"posts": 1, "likes": 1, "comments": 1, "follows": 0}
    assert len(stored_files(_image_dir(settings))) == 1
    assert client.get(post["imageUrl"]).status_code == 200


# --- FR-19 beğeni (V-45) ve yorum ---------------------------------------------------------------
def test_ac11_3_ilk_begeni_artirir_ikincisi_geri_alir(
    client: TestClient, two_users: tuple[User, User]
) -> None:
    """AC-11.3, UC-06 4a: arayüz ikinci tıklamada DELETE gönderir; sayı önceki değerine döner."""
    post_id = share(client).json()["id"]
    login_as(client, B_EMAIL)
    first = client.post(f"/posts/{post_id}/like")
    assert (first.status_code, first.json()) == (200, {"liked": True, "likeCount": 1})
    assert feed(client)["posts"][0]["liked"] is True
    second = client.delete(f"/posts/{post_id}/like")
    assert (second.status_code, second.json()) == (200, {"liked": False, "likeCount": 0})


def test_v45_tekrar_begeni_ve_begenilmemisi_geri_alma_idempotent(
    client: TestClient, db_session: Session, two_users: tuple[User, User]
) -> None:
    """V-45: tekrar POST ve beğenilmemişte DELETE 200; sayı değişmez."""
    post_id = share(client).json()["id"]
    assert client.delete(f"/posts/{post_id}/like").json() == {"liked": False, "likeCount": 0}
    for _ in range(2):
        response = client.post(f"/posts/{post_id}/like")
        assert (response.status_code, response.json()) == (200, {"liked": True, "likeCount": 1})
    assert community_rows(db_session)["likes"] == 1
    login_as(client, B_EMAIL)
    assert client.post(f"/posts/{post_id}/like").json() == {"liked": True, "likeCount": 2}
    assert client.delete(f"/posts/{post_id}/like").json() == {"liked": False, "likeCount": 1}
    assert client.delete(f"/posts/{post_id}/like").json() == {"liked": False, "likeCount": 1}


def test_fr19_olmayan_gonderi_begeni_ve_yorum_404(client: TestClient, db_session: Session) -> None:
    assert register(client).status_code == 201
    for response in (
        client.post("/posts/999/like"),
        client.delete("/posts/999/like"),
        client.post("/posts/999/comments", json={"body": "Merhaba"}),
    ):
        assert (response.status_code, response.json()["message"]) == (404, "Gönderi bulunamadı")
    assert community_rows(db_session) == EMPTY


@pytest.mark.parametrize(("length", "status"), [(0, 400), (1, 201), (300, 201), (301, 400)])
def test_fr19_br10_yorum_0_1_300_301(
    client: TestClient, db_session: Session, length: int, status: int
) -> None:
    """BR-10, UC-06 4b: yorum 1-300; dışı alan hatasıyla 400 ve kayıt yok."""
    assert register(client).status_code == 201
    post_id = share(client).json()["id"]
    response = client.post(f"/posts/{post_id}/comments", json={"body": "y" * length})
    assert response.status_code == status
    if status == 400:
        assert response.json()["fieldErrors"] == {"body": "Yorum 1-300 karakter olmalı"}
    assert community_rows(db_session)["comments"] == (1 if status == 201 else 0)


def test_fr19_yorum_akista_yazariyla_eskiden_yeniye(
    client: TestClient, two_users: tuple[User, User], fixed_clock: FixedClock
) -> None:
    post_id = share(client).json()["id"]
    first = client.post(f"/posts/{post_id}/comments", json={"body": "  İlk yorum "})
    assert first.status_code == 201
    assert first.json()["author"]["fullName"] == "Ayşe Deneme"
    login_as(client, B_EMAIL)
    fixed_clock.advance(timedelta(minutes=5))
    client.post(f"/posts/{post_id}/comments", json={"body": "İkinci"})
    comments = feed(client)["posts"][0]["comments"]
    assert [(c["body"], c["author"]["fullName"]) for c in comments] == [
        ("İlk yorum", "Ayşe Deneme"),
        ("İkinci", "Burak Deneme"),
    ]
    assert comments[1]["createdAt"] == "2026-12-08T10:05:00+03:00"


# --- FR-18 takip (V-44) -------------------------------------------------------------------------
def test_v44_kendini_takip_409_kayit_olusmaz(
    client: TestClient, db_session: Session, two_users: tuple[User, User]
) -> None:
    """UC-06 5a, V-11, V-44: 409 SELF_FOLLOW; takip kaydı oluşmaz."""
    me = two_users[0]
    for method in ("POST", "DELETE"):
        response = client.request(method, f"/users/{me.id}/follow")
        assert _error(response) == (409, "SELF_FOLLOW", {})
        assert response.json()["message"] == "Kendinizi takip edemezsiniz"
    assert community_rows(db_session)["follows"] == 0


def test_v44_cift_takip_tek_kayit_olmayan_takibi_birakma_200(
    client: TestClient, db_session: Session, two_users: tuple[User, User]
) -> None:
    """V-44: tekrar takip ve takip edilmeyeni bırakma 200, durum değişmez."""
    other = two_users[1]
    path = f"/users/{other.id}/follow"
    assert client.delete(path).json() == {"userId": other.id, "following": False}
    for _ in range(2):
        response = client.post(path)
        assert (response.status_code, response.json()) == (
            200,
            {"userId": other.id, "following": True},
        )
    assert community_rows(db_session)["follows"] == 1
    assert client.delete(path).json()["following"] is False
    assert client.delete(path).status_code == 200
    assert community_rows(db_session)["follows"] == 0


def test_v44_v46_olmayan_veya_topluluk_disi_kullaniciyi_takip_404(
    client: TestClient, db_session: Session
) -> None:
    """V-46: admin ve onaylanmamış uzman toplulukta yoktur; takip hedefi olarak bulunamaz."""
    assert register(client).status_code == 201
    admin = make_user(db_session, "yonetici@ornek.com", role=UserRole.ADMIN)
    pending = make_user(db_session, "bekleyen@ornek.com", role=UserRole.COACH)
    for target in (999, admin.id, pending.id):
        response = client.post(f"/users/{target}/follow")
        assert (response.status_code, response.json()["message"]) == (404, "Kullanıcı bulunamadı")
    assert community_rows(db_session)["follows"] == 0


def test_fr18_akista_yazar_takip_durumu(
    client: TestClient, db_session: Session, two_users: tuple[User, User]
) -> None:
    a, b = two_users
    login_as(client, B_EMAIL)
    share(client, "B'nin gönderisi")
    login_as(client, A_EMAIL)
    item = feed(client)["posts"][0]
    assert (item["author"]["id"], item["authorFollowed"], item["own"]) == (b.id, False, False)
    client.post(f"/users/{b.id}/follow")
    assert feed(client)["posts"][0]["authorFollowed"] is True


def test_fr17_gonderi_veritabaninda_kirpilmis_saklanir(
    client: TestClient, db_session: Session
) -> None:
    assert register(client).status_code == 201
    share(client, "  boşluklu metin  ")
    db_session.expire_all()
    stored = db_session.scalars(select(Post)).one()
    assert (stored.body, stored.created_at) == ("boşluklu metin", T0)

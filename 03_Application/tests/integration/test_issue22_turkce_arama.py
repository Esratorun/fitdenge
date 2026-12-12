"""Issue #22 (bulgu 20.1) regresyonu – FR-20 /yonetim araması, Türkçe büyük harf (V-55).

Hata: arama SQLite ``lower()`` ile yapılıyordu; SQLite yalnızca ASCII harfleri küçültür, adında
büyük Türkçe harf (Ö, İ, Ç, Ş, Ü, Ğ) bulunan kullanıcı hiçbir yazımla bulunamıyordu. Beklenen
(V-55): arama metni ve ad/e-posta Türkçe kurala göre küçültülür (I → ı, İ → i), ardından ı ile i
aynı sayılır; diğer Türkçe harfler korunur.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.models import User, UserRole
from fitdenge.services.admin_users import UserFilter, list_users
from tests.factories import login_admin, make_user

pytestmark = pytest.mark.integration

PEOPLE = {
    "k1@ornek.com": "Özge Şahin",
    "k2@ornek.com": "İrem Çağlar",
    "k3@ornek.com": "Deniz Ünal",
    "k4@ornek.com": "ILKER GÜNDOĞDU",
}


def _seed(db: Session) -> None:
    for email, name in PEOPLE.items():
        user: User = make_user(db, email, role=UserRole.USER)
        user.full_name = name
    db.commit()


def _found(db: Session, q: str) -> set[str]:
    users, _next = list_users(db, UserFilter(q=q))
    return {item.user.email for item in users}


@pytest.mark.parametrize(
    ("q", "email"),
    [
        ("ÖZGE", "k1@ornek.com"),
        ("Özge", "k1@ornek.com"),
        ("özge", "k1@ornek.com"),
        ("ŞAHİN", "k1@ornek.com"),
        ("İREM", "k2@ornek.com"),
        ("irem", "k2@ornek.com"),
        ("ırem", "k2@ornek.com"),
        ("IREM", "k2@ornek.com"),
        ("ÇAĞLAR", "k2@ornek.com"),
        ("DENİZ", "k3@ornek.com"),
        ("DENIZ", "k3@ornek.com"),  # v1.0 davranışı korunur (ı = i)
        ("ünal", "k3@ornek.com"),
        ("ilker", "k4@ornek.com"),
        ("gündoğdu", "k4@ornek.com"),
    ],
)
def test_fr20_issue22_buyuk_turkce_harfli_ad_bulunur(
    db_session: Session, q: str, email: str
) -> None:
    """FR-20, V-55: büyük/küçük harf ve I/İ yazımından bağımsız eşleşme."""
    _seed(db_session)
    assert _found(db_session, q) == {email}


@pytest.mark.parametrize("q", ["ozge", "caglar", "unal"])
def test_fr20_issue22_diger_turkce_harfler_katlanmaz(db_session: Session, q: str) -> None:
    """V-55: yalnızca I/İ/ı/i eşitlenir; Ö, Ç, Ü gibi harfler ASCII karşılığına katlanmaz."""
    _seed(db_session)
    assert _found(db_session, q) == set()


def test_fr20_issue22_http_aramasi(client: TestClient, db_session: Session) -> None:
    """FR-20, NFR-05: /admin/users?q= uç noktası aynı kuralla arar (retest koşulu)."""
    _seed(db_session)
    login_admin(client, db_session)
    for q in ("ÖZGE", "Özge", "özge", "İREM", "irem"):
        response = client.get("/admin/users", params={"q": q})
        assert response.status_code == 200
        emails = {u["email"] for u in response.json()["users"]}
        expected = {"k1@ornek.com"} if "z" in q.lower() else {"k2@ornek.com"}
        assert emails == expected

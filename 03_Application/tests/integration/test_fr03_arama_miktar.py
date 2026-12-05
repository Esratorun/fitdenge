"""FR-03 besin arama ve hesap önizlemesi – TC-I-16..18; AC-02.1, AC-02.3, AC-02.4, UC-01 2a,
BR-12, V-14 (Test_Design §2.3)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import food_id, meal_item_count, register

pytestmark = pytest.mark.integration


@pytest.fixture
def oturum(client: TestClient, foods: None) -> TestClient:
    assert register(client).status_code == 201
    return client


def test_tc_i_16_arama_p_1_karakter(oturum: TestClient) -> None:
    """AC-02.4: arama yapılmaz; "En az 2 karakter girin"."""
    for query in ("p", " p ", ""):
        response = oturum.get("/foods", params={"q": query})
        assert response.status_code == 400
        assert response.json() == {
            "code": "VALIDATION_ERROR",
            "message": "En az 2 karakter girin",
            "fieldErrors": {"q": "En az 2 karakter girin"},
        }
    assert oturum.get("/foods").status_code == 400


def test_tc_i_17_arama_pil_3_karakter(oturum: TestClient) -> None:
    """AC-02.1: "pil" → "Pirinç pilavı" sonuçta (100 g değerleriyle)."""
    response = oturum.get("/foods", params={"q": "pil"})
    assert response.status_code == 200
    body = response.json()
    assert body["message"] is None
    pilav = next(item for item in body["items"] if item["name"] == "Pirinç pilavı")
    assert pilav["kcalPer100g"] == "130.0"
    assert (pilav["proteinPer100g"], pilav["carbPer100g"], pilav["fatPer100g"]) == (
        "2.7",
        "28.0",
        "0.3",
    )
    assert all("pil" in item["name"].lower() for item in body["items"])


def test_tc_i_18_arama_zzzz_eslesme_yok(oturum: TestClient) -> None:
    """UC-01 2a: "Sonuç bulunamadı"."""
    response = oturum.get("/foods", params={"q": "zzzz"})
    assert response.status_code == 200
    assert response.json() == {"items": [], "message": "Sonuç bulunamadı"}


def test_fr03_arama_harf_ve_turkce_karakter_duyarsiz_once_baslayanlar(oturum: TestClient) -> None:
    names = [i["name"] for i in oturum.get("/foods", params={"q": "CACIK"}).json()["items"]]
    assert names == ["Cacık"]
    names = [i["name"] for i in oturum.get("/foods", params={"q": "mercimek"}).json()["items"]]
    assert names[0].lower().startswith("mercimek")
    assert "Mercimek çorbası" in names


def test_fr03_arama_metni_uzunluk_siniri(oturum: TestClient) -> None:
    response = oturum.get("/foods", params={"q": "a" * 101})
    assert response.status_code == 400
    assert "q" in response.json()["fieldErrors"]


def test_fr03_ac_02_1_hesap_kaydetmeden_once_sunucuda_gosterilir(
    oturum: TestClient, db_session: Session
) -> None:
    """AC-02.1: 200 g → 260.0 kcal, P 5.4, K 56.0, Y 0.6; önizleme kayıt oluşturmaz."""
    pilav = food_id(db_session, "Pirinç pilavı")
    response = oturum.get(f"/foods/{pilav}/nutrition", params={"quantityG": 200})
    assert response.status_code == 200
    assert response.json() == {
        "foodId": pilav,
        "name": "Pirinç pilavı",
        "quantityG": 200,
        "kcal": "260.0",
        "proteinG": "5.4",
        "carbG": "56.0",
        "fatG": "0.6",
    }
    assert meal_item_count(db_session) == 0


@pytest.mark.parametrize("quantity", ["0", "2001", "abc", "200.5"])
def test_fr03_ac_02_3_onizlemede_gecersiz_miktar_hesaplanmaz(
    oturum: TestClient, db_session: Session, quantity: str
) -> None:
    """UC-01 4a: miktar 1-2000 g dışında → hesaplama yapılmaz, alan hatası."""
    pilav = food_id(db_session, "Pirinç pilavı")
    response = oturum.get(f"/foods/{pilav}/nutrition", params={"quantityG": quantity})
    assert response.status_code == 400
    assert "quantityG" in response.json()["fieldErrors"]
    if quantity in ("0", "2001"):
        assert response.json()["fieldErrors"]["quantityG"] == "Miktar 1-2000 g arasında olmalı"


def test_fr03_olmayan_besinin_onizlemesi_404(oturum: TestClient) -> None:
    response = oturum.get("/foods/999999/nutrition", params={"quantityG": 100})
    assert response.status_code == 404
    assert response.json()["message"] == "Besin bulunamadı"


def test_nfr05_besin_aramasi_oturum_ister(client: TestClient, foods: None) -> None:
    assert client.get("/foods", params={"q": "pil"}).status_code == 401
    assert client.get("/foods/1/nutrition", params={"quantityG": 100}).status_code == 401

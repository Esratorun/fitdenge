"""Sistem akışı: uzman başvurusu → admin onayı → uzman listesi – TC-S-08; FR-09, FR-10, FR-11,
BR-02, AC-07.1, V-15, V-33 (Test_Design §5).
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from tests.factories import login, login_admin, register, register_expert

pytestmark = pytest.mark.system

REASON = {"reason": "Belge okunaklı değil."}


def test_tc_s_08_uzman_basvurusu_admin_onayi_kullanici(
    client: TestClient, db_session: Session
) -> None:
    # 1. Üç uzman belgeyle başvurur (FR-09): diyetisyen, spor koçu, ikinci diyetisyen.
    assert register_expert(client, fullName="Ayla Diyetisyen").status_code == 201
    client.cookies.clear()
    coach = register_expert(client, "COACH", email="koc@ornek.com", fullName="Berk Koç")
    assert coach.status_code == 201
    client.cookies.clear()
    third = register_expert(client, email="ucuncu@ornek.com", fullName="Cem Bekleyen")
    assert third.status_code == 201
    # 2. Kullanıcı kaydolur; henüz onaylı uzman yok (BR-02).
    client.cookies.clear()
    assert register(client).status_code == 201
    assert client.get("/experts").json()["experts"] == []
    # 3. Admin ilk ikisini onaylar (AC-07.1), üçüncüyü reddeder.
    login_admin(client, db_session)
    pending = client.get("/admin/applications").json()["applications"]
    ids = {a["applicant"]["fullName"]: a["id"] for a in pending}
    assert client.post(f"/admin/applications/{ids['Ayla Diyetisyen']}/approve").status_code == 200
    assert client.post(f"/admin/applications/{ids['Berk Koç']}/approve").status_code == 200
    reject = client.post(f"/admin/applications/{ids['Cem Bekleyen']}/reject", json=REASON)
    assert reject.status_code == 200
    # 4. Kullanıcı uzman listesini türe göre filtreler (FR-11, V-15).
    client.cookies.clear()
    assert login(client, "ayse@ornek.com").status_code == 200
    every = client.get("/experts").json()["experts"]
    assert [e["fullName"] for e in every] == ["Ayla Diyetisyen", "Berk Koç"]
    dietitians = client.get("/experts", params={"type": "DIETITIAN"}).json()["experts"]
    assert [e["fullName"] for e in dietitians] == ["Ayla Diyetisyen"]
    coaches = client.get("/experts", params={"type": "COACH"}).json()["experts"]
    assert [e["fullName"] for e in coaches] == ["Berk Koç"]
    # 5. Listede ad, tür, uzmanlık açıklaması, özgeçmiş, ücret, kontenjan ve rozet (V-33).
    card = coaches[0]
    assert card["role"] == "COACH"
    assert card["specialtyDescription"] == "Klinik beslenme"
    assert len(card["bio"]) == 120
    assert (card["monthlyFee"], card["activeClients"], card["capacity"]) == ("750.00", 0, 20)
    assert (card["isFull"], card["approvedBadge"]) == (False, True)
    # 6. Liste ve profil sayfaları sunulur (UI-02).
    assert client.get("/uzmanlar").status_code == 200
    assert client.get(f"/uzmanlar/{card['id']}").status_code == 200

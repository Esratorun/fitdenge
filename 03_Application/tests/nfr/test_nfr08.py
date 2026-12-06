"""NFR-08 güvenilirlik – FR-12, FR-13, UC-04 6a (Test_Design §7).

Abonelik oluşturma ve özel oda açma tek işlemdir: oda adımında hata olursa abonelik de geri
alınır, yarım kayıt kalmaz; kullanıcıya genel hata mesajı gösterilir, ayrıntı log'a yazılır.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import fitdenge.services.subscriptions as service
from tests.factories import (
    active_total,
    approved_expert,
    login_client,
    room_count,
    subscribe,
    subscription_rows,
)

pytestmark = pytest.mark.nfr


def test_tc_n_21_abonelik_olusturma_sirasinda_oda_olustur(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    expert = approved_expert(db_session)
    login_client(client, db_session)

    def failing_room(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("benzetilmiş oda hatası")

    monkeypatch.setattr(service, "create_room", failing_room)
    response = subscribe(client, expert.id)
    assert response.status_code == 500
    assert response.json() == {
        "code": "INTERNAL_ERROR",
        "message": "Beklenmeyen bir hata oluştu. Lütfen daha sonra tekrar deneyin.",
        "fieldErrors": {},
    }
    assert "benzetilmiş" not in response.text  # NFR-09: ayrıntı gösterilmez
    assert subscription_rows(db_session) == [] and room_count(db_session) == 0
    assert active_total(db_session, expert) == 0
    # Hata geçince aynı istek başarılı olur (kilit bırakılmıştır).
    monkeypatch.undo()
    assert subscribe(client, expert.id).status_code == 201


def test_nfr08_iptal_sirasinda_hata_olursa_abonelik_degismez(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    """NFR-08, NFR-09, BR-06: iade hesabında beklenmeyen hata → işlem geri alınır, abonelik
    ACTIVE kalır, iade yazılmaz; genel hata mesajı; kilit bırakılır, sonraki iptal başarılı."""
    expert = approved_expert(db_session)
    login_client(client, db_session)
    created = subscribe(client, expert.id).json()

    def failing_refund(*args: Any, **kwargs: Any) -> Any:
        raise RuntimeError("benzetilmiş iade hatası")

    monkeypatch.setattr(service, "refund_for", failing_refund)
    response = client.post(f"/subscriptions/{created['id']}/cancel")
    assert response.status_code == 500
    assert response.json()["code"] == "INTERNAL_ERROR"
    assert "benzetilmiş" not in response.text
    row = subscription_rows(db_session)[0]
    assert (row.status.value, row.cancelled_at, row.refund_amount) == ("ACTIVE", None, None)
    monkeypatch.undo()
    cancelled = client.post(f"/subscriptions/{created['id']}/cancel")
    assert cancelled.json()["status"] == "CANCELLED"

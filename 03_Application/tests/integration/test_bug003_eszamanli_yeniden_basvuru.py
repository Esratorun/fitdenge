"""BUG-003 – eşzamanlı yeniden başvuru (PR #9 notu 5): BR-07, V-11, V-25, NFR-06.

Aynı reddedilmiş uzmandan iki yeniden başvuru aynı anda gelir. İkisi de BR-07 ön denetimini
geçer ve bir engelde (``threading.Barrier``) buluşur; ardından ikisi birlikte yazmaya geçer.
Beklenen: biri 201, diğeri 409 ``APPLICATION_PENDING`` (500 değil); tek PENDING başvuru oluşur,
profil ve belge deposu yalnızca kazanan isteğin değerlerini taşır.

İstekler iki ayrı ``TestClient`` (iki oturum) ile iki iş parçacığından gerçekten eşzamanlı
gönderilir; uygulama her isteği kendi veritabanı bağlantısıyla işler (dosya tabanlı SQLite).
"""

import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

import fitdenge.api.experts as api
from fitdenge.config import Settings
from fitdenge.core.clock import ISTANBUL, FixedClock
from fitdenge.models import ApplicationStatus, ExpertApplication
from tests.factories import (
    EXPERT_EMAIL,
    latest_application,
    login,
    login_admin,
    pdf_document,
    reapply,
    register_expert,
    stored_files,
)

pytestmark = pytest.mark.integration


def _barrier_before(
    monkeypatch: pytest.MonkeyPatch, name: str, parties: int = 2
) -> threading.Barrier:
    """``api.<name>`` çağrısından önce ``parties`` istek birbirini bekler (eşzamanlılık)."""
    barrier = threading.Barrier(parties, timeout=10)
    real: Callable[..., Any] = getattr(api, name)

    def waiting(*args: Any, **kwargs: Any) -> Any:
        barrier.wait()
        return real(*args, **kwargs)

    monkeypatch.setattr(api, name, waiting)
    return barrier


def _in_parallel(*calls: Callable[[], Response]) -> list[Response]:
    with ThreadPoolExecutor(max_workers=len(calls)) as pool:
        futures = [pool.submit(call) for call in calls]
        return [future.result(timeout=30) for future in futures]


def test_bug003_eszamanli_yeniden_basvuruda_biri_201_digeri_409_tek_pending(
    app: FastAPI,
    client: TestClient,
    db_session: Session,
    fixed_clock: FixedClock,
    settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert register_expert(client).status_code == 201
    application_id = latest_application(db_session).id
    login_admin(client, db_session)
    reason = {"reason": "Belge okunaklı değil."}
    assert client.post(f"/admin/applications/{application_id}/reject", json=reason).is_success
    client.cookies.clear()
    fixed_clock.set(datetime(2026, 12, 15, 10, 0, tzinfo=ISTANBUL))  # ret + 7 gün (BR-07)

    with TestClient(app, raise_server_exceptions=False) as second:
        assert login(client, EXPERT_EMAIL).status_code == 200
        assert login(second, EXPERT_EMAIL).status_code == 200
        _barrier_before(monkeypatch, "validate_application")
        responses = _in_parallel(
            lambda: reapply(client, [pdf_document(1024, "a.pdf")], monthlyFee="800"),
            lambda: reapply(second, [pdf_document(1024, "b.pdf")], monthlyFee="900"),
        )

    codes = sorted(r.status_code for r in responses)
    assert codes == [201, 409], [r.text for r in responses]
    conflict = next(r for r in responses if r.status_code == 409)
    assert conflict.json() == {
        "code": "APPLICATION_PENDING",
        "message": "İncelemede bir başvurunuz var; yeni başvuru yapılamaz",
        "fieldErrors": {},
    }
    db_session.expire_all()
    pending = db_session.scalar(
        select(func.count())
        .select_from(ExpertApplication)
        .where(ExpertApplication.status == ApplicationStatus.PENDING)
    )
    assert pending == 1
    winner = next(r for r in responses if r.status_code == 201).json()
    assert winner["profile"]["monthlyFee"] in {"800.00", "900.00"}
    # İlk başvurunun belgesi + kazananın belgesi; kaybeden isteğin dosyası kalmaz (NFR-08).
    assert len(stored_files(settings.upload_dir)) == 2


def test_bug003_begin_write_sqlite_disinda_kilit_komutu_gondermez() -> None:
    """``begin_write`` yalnızca SQLite'ta ``BEGIN IMMEDIATE`` gönderir (CO-02: SQLite)."""
    from types import SimpleNamespace

    from fitdenge.db import begin_write

    executed: list[object] = []
    bind = SimpleNamespace(dialect=SimpleNamespace(name="postgresql"))
    session = SimpleNamespace(get_bind=lambda: bind, execute=executed.append)
    begin_write(session)  # type: ignore[arg-type]
    assert executed == []

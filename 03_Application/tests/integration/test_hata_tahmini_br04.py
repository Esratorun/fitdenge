"""Hata tahmini – BR-04, NFR-08, UC-04 5b (Test_Design §6): son kontenjana eşzamanlı abonelik.

Uzmanın 19 ACTIVE danışanı var; iki ayrı danışan aynı anda abone olur. İstekler iki
``TestClient`` ile iki iş parçacığından gönderilir ve kilit adımından hemen önce bir engelde
buluşturulur (gerçek eşzamanlılık). Beklenen: yalnızca biri 201, diğeri 409 "Kontenjan dolu";
aktif sayı 20'yi aşmaz, kaybeden için oda oluşmaz.
"""

import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy.orm import Session

import fitdenge.services.subscriptions as service
from tests.factories import (
    active_total,
    approved_expert,
    fill_clients,
    login,
    make_user,
    room_count,
    subscribe,
)

pytestmark = pytest.mark.integration


def test_tc_i_57_uzmanin_19_aktif_danisani_var(
    app: FastAPI, client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    expert = approved_expert(db_session)
    fill_clients(db_session, expert, 19)
    make_user(db_session, "a@ornek.com")
    make_user(db_session, "b@ornek.com")
    barrier = threading.Barrier(2, timeout=10)
    real: Callable[..., Any] = service.begin_write

    def together(*args: Any, **kwargs: Any) -> Any:
        barrier.wait()  # iki istek de kilitten hemen önce buluşur
        return real(*args, **kwargs)

    with TestClient(app, raise_server_exceptions=False) as second:
        assert login(client, "a@ornek.com").status_code == 200
        assert login(second, "b@ornek.com").status_code == 200
        monkeypatch.setattr(service, "begin_write", together)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(subscribe, c, expert.id) for c in (client, second)]
            responses: list[Response] = [f.result(timeout=30) for f in futures]

    assert sorted(r.status_code for r in responses) == [201, 409], [r.text for r in responses]
    loser = next(r for r in responses if r.status_code == 409)
    assert loser.json()["message"] == "Kontenjan dolu"
    assert active_total(db_session, expert) == 20
    assert room_count(db_session) == 20

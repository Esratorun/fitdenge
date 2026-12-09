"""Hata tahmini – FR-19, AC-11.3, V-45, NFR-08 (Test_Design §6): eşzamanlı çift beğeni.

Aynı kullanıcı iki sekmeden (iki ``TestClient``, iki oturum) aynı gönderiyi aynı anda beğenir.
İstekler iki iş parçacığından gönderilir ve "mevcut beğeni var mı" okumasından (``Session.get``
ile ``Like``) hemen sonra en çok 1 sn bekleyen bir engelde buluşturulur. Kilit varsa ikinci istek
``BEGIN IMMEDIATE``'te beklediğinden engel zaman aşımıyla açılır ve istekler sırayla işlenir; kilit
yoksa iki istek de okumayı aynı anda yapar ve biri tekillik ihlaliyle 500 alır (mutasyon kanıtı).
Beklenen (V-45): iki istek de 200, beğeni sayısı 1 (kullanıcı başına en fazla 1).
Koruma iki katmanlıdır: ``BEGIN IMMEDIATE`` kilidi (denetim güncel veriyle) ve ``likes`` birleşik
birincil anahtarı (veritabanı tekilliği).
"""

import contextlib
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fitdenge.models import Like
from tests.conftest import T0
from tests.factories import add_posts, community_rows, login, make_user

pytestmark = pytest.mark.integration


def test_tc_i_56_ayni_gonderiye_cok_hizli_art(
    app: FastAPI, client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    author = make_user(db_session, "yazar@ornek.com")
    make_user(db_session, "begenen@ornek.com")
    [post_id] = add_posts(db_session, author, 1)
    barrier = threading.Barrier(2)
    real: Callable[..., Any] = Session.get

    def together(self: Session, entity: Any, *args: Any, **kwargs: Any) -> Any:
        found = real(self, entity, *args, **kwargs)
        if entity is Like:
            # Kilit varsa diğer istek BEGIN IMMEDIATE'te bekler, engel zaman aşımıyla açılır.
            with contextlib.suppress(threading.BrokenBarrierError):
                barrier.wait(timeout=1)  # kilit yoksa iki istek de okumayı yapmış olarak buluşur
        return found

    with TestClient(app, raise_server_exceptions=False) as second:
        assert login(client, "begenen@ornek.com").status_code == 200
        assert login(second, "begenen@ornek.com").status_code == 200
        monkeypatch.setattr(Session, "get", together)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(c.post, f"/posts/{post_id}/like") for c in (client, second)]
            responses: list[Response] = [f.result(timeout=30) for f in futures]

    assert [r.status_code for r in responses] == [200, 200], [r.text for r in responses]
    assert {r.json()["likeCount"] for r in responses} == {1}
    assert community_rows(db_session)["likes"] == 1


def test_v45_begeni_tekilligi_veritabaninda_korunur(db_session: Session) -> None:
    """V-45: aynı (kullanıcı, gönderi) için ikinci satır birleşik birincil anahtarla reddedilir."""
    author = make_user(db_session, "yazar@ornek.com")
    [post_id] = add_posts(db_session, author, 1)
    db_session.add(Like(user_id=author.id, post_id=post_id, created_at=T0))
    db_session.commit()
    db_session.add(Like(user_id=author.id, post_id=post_id, created_at=T0))
    with pytest.raises(IntegrityError, match="UNIQUE constraint failed: likes"):
        db_session.commit()
    db_session.rollback()
    assert community_rows(db_session)["likes"] == 1

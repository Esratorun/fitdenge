"""NFR-04 şifre saklama – TC-N-06 (Test_Design §7)."""

import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, text

from fitdenge.core.security import verify_password
from tests.factories import BASE_PASSWORD, register

pytestmark = pytest.mark.nfr

BCRYPT = re.compile(r"^\$2[aby]\$(\d{2})\$[./A-Za-z0-9]{53}$")


def test_tc_n_06_hash_veritabani(client: TestClient, engine: Engine) -> None:
    """Kayıt sonrası users tablosu: düz metin şifre yok; bcrypt cost ≥ 10."""
    assert register(client).status_code == 201
    with engine.connect() as connection:
        rows = connection.execute(text("SELECT * FROM users")).mappings().all()
    assert len(rows) == 1
    row = dict(rows[0])
    stored = row["password_hash"]
    match = BCRYPT.match(stored)
    assert match is not None
    assert int(match.group(1)) >= 10
    # Şifre hiçbir sütunda düz metin olarak geçmez.
    assert all(BASE_PASSWORD not in str(value) for value in row.values())
    assert verify_password(BASE_PASSWORD, stored)

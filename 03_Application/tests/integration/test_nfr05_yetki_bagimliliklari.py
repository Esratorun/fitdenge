"""Yetki bağımlılıkları – NFR-05 (401/403), BR-02, V-04.

``current_user``, ``require_role`` ve ``require_approved_expert`` sonraki modüllerin
uç noktalarında kullanılacağı için burada test rotalarıyla doğrulanır.
"""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from fitdenge.api.deps import current_user, require_approved_expert, require_role
from fitdenge.models import ApplicationStatus, User, UserRole
from fitdenge.services.auth import SESSION_COOKIE
from tests.factories import add_application, login, make_user

pytestmark = pytest.mark.integration


@pytest.fixture
def guarded(app: FastAPI) -> FastAPI:
    @app.get("/_test/oturum")
    def any_user(user: User = Depends(current_user)) -> dict[str, int]:  # noqa: B008
        return {"id": user.id}

    @app.get("/_test/admin")
    def admin_only(user: User = Depends(require_role(UserRole.ADMIN))) -> dict[str, int]:  # noqa: B008
        return {"id": user.id}

    @app.get("/_test/uzman")
    def expert_only(user: User = Depends(require_approved_expert)) -> dict[str, int]:  # noqa: B008
        return {"id": user.id}

    return app


def test_nfr05_oturumsuz_istek_401(guarded: FastAPI, client: TestClient) -> None:
    for path in ("/_test/oturum", "/_test/admin", "/_test/uzman"):
        response = client.get(path)
        assert response.status_code == 401
        assert response.json() == {
            "code": "UNAUTHORIZED",
            "message": "Bu işlem için giriş yapmalısınız.",
            "fieldErrors": {},
        }


def test_nfr05_uydurma_token_401(guarded: FastAPI, client: TestClient) -> None:
    client.cookies.set(SESSION_COOKIE, "uydurma-token")
    assert client.get("/_test/oturum").status_code == 401


def test_nfr05_silinen_kullanicinin_oturumu_401(
    guarded: FastAPI, client: TestClient, db_session: Session
) -> None:
    user = make_user(db_session, "ali@ornek.com")
    login(client, "ali@ornek.com")
    db_session.delete(user)
    db_session.commit()
    assert client.get("/_test/oturum").status_code == 401


def test_nfr05_rol_yetkisiz_403_yetkili_200(
    guarded: FastAPI, client: TestClient, db_session: Session
) -> None:
    make_user(db_session, "ali@ornek.com")
    admin = make_user(db_session, "admin@ornek.com", role=UserRole.ADMIN)
    login(client, "ali@ornek.com")
    assert client.get("/_test/oturum").status_code == 200
    response = client.get("/_test/admin")
    assert response.status_code == 403
    assert response.json()["code"] == "FORBIDDEN"
    login(client, "admin@ornek.com")
    assert client.get("/_test/admin").json() == {"id": admin.id}


@pytest.mark.parametrize(
    ("role", "status", "expected"),
    [
        (UserRole.DIETITIAN, ApplicationStatus.APPROVED, 200),
        (UserRole.COACH, ApplicationStatus.APPROVED, 200),
        (UserRole.DIETITIAN, ApplicationStatus.PENDING, 403),
        (UserRole.COACH, ApplicationStatus.REJECTED, 403),
        (UserRole.DIETITIAN, None, 403),
        (UserRole.USER, None, 403),
        (UserRole.ADMIN, None, 403),
    ],
)
def test_nfr05_v04_uzman_sayfalari_yalnizca_onayli_uzmana(
    guarded: FastAPI,
    client: TestClient,
    db_session: Session,
    role: UserRole,
    status: ApplicationStatus | None,
    expected: int,
) -> None:
    user = make_user(db_session, "kisi@ornek.com", role=role)
    if status is not None:
        add_application(db_session, user, status)
    login(client, "kisi@ornek.com")
    assert client.get("/_test/uzman").status_code == expected

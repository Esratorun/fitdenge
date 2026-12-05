"""M1 test verisi ve yardımcıları – FR-01, FR-02, UI-02 (Test_Design §1.1 taban kayıt).

Tüm kişi verileri uydurmadır; parolalar yalnızca testte kullanılan örnek değerlerdir.
"""

from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any

from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from fitdenge.core.security import hash_password
from fitdenge.models import ApplicationStatus, ExpertApplication, User, UserRole, UserSession
from tests.conftest import T0

# Test_Design §1.1 taban kayıt: "Ayşe Deneme", ayse@ornek.com, "Denge2026", 01.01.2000,
# 175 cm, 70 kg, Kullanıcı, KVKK işaretli.
BASE_PASSWORD = "Denge2026"
BASE_REGISTRATION: dict[str, Any] = {
    "fullName": "Ayşe Deneme",
    "email": "ayse@ornek.com",
    "password": BASE_PASSWORD,
    "birthDate": "2000-01-01",
    "heightCm": 175,
    "weightKg": 70,
    "role": "USER",
    "kvkkConsent": True,
}


def registration(**changes: Any) -> dict[str, Any]:
    """Taban kayıt; verilen alanlar değiştirilir (EP: her geçersiz sınıf tek başına)."""
    return {**BASE_REGISTRATION, **changes}


def register(client: TestClient, **changes: Any) -> Response:
    return client.post("/auth/register", json=registration(**changes))


def login(client: TestClient, email: str, password: str = BASE_PASSWORD) -> Response:
    return client.post("/auth/login", json={"email": email, "password": password})


def user_count(db: Session) -> int:
    db.expire_all()
    return db.scalar(select(func.count()).select_from(User)) or 0


def session_count(db: Session) -> int:
    db.expire_all()
    return db.scalar(select(func.count()).select_from(UserSession)) or 0


def application_count(db: Session) -> int:
    db.expire_all()
    return db.scalar(select(func.count()).select_from(ExpertApplication)) or 0


def make_user(
    db: Session,
    email: str,
    role: UserRole = UserRole.USER,
    password: str = BASE_PASSWORD,
) -> User:
    """Doğrudan veritabanına kullanıcı (uzman ve admin kaydı API'de henüz yok: M4, AS-05)."""
    profile: dict[str, Any] = {}
    if role != UserRole.ADMIN:
        profile = {
            "birth_date": date(1990, 1, 1),
            "height_cm": 170,
            "weight_kg": Decimal("65.0"),
            "kvkk_consent_at": T0,
        }
    user = User(
        full_name="Test Kişi",
        email=email,
        password_hash=hash_password(password),
        role=role,
        created_at=T0,
        **profile,
    )
    db.add(user)
    db.commit()
    return user


def add_application(
    db: Session, user: User, status: ApplicationStatus, submitted_at: datetime = T0
) -> ExpertApplication:
    """Uzman başvurusu (SRS 6.3 durumları); REJECTED için gerekçe zorunludur."""
    application = ExpertApplication(
        user_id=user.id,
        status=status,
        submitted_at=submitted_at,
        decided_at=None if status == ApplicationStatus.PENDING else submitted_at + timedelta(1),
        rejection_reason="Belge okunaklı değil." if status == ApplicationStatus.REJECTED else None,
    )
    db.add(application)
    db.commit()
    return application

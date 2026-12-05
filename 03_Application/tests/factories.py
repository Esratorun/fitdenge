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


# ---------------------------------------------------------------------------
# M2 Kalori hesaplama – FR-03, FR-04, FR-05 (Test_Design §2.3, §2.8, §2.11, §2.12, §3.2)
# ---------------------------------------------------------------------------
JPEG_MAGIC = b"\xff\xd8\xff\xe0"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MB = 1_048_576  # V-09


def jpeg_bytes(size: int = 2 * MB) -> bytes:
    """İçeriği JPG imzasıyla başlayan ``size`` baytlık sahte fotoğraf (AC-03.1: 2 MB)."""
    return JPEG_MAGIC + b"\0" * (size - len(JPEG_MAGIC))


def png_bytes(size: int = 1024) -> bytes:
    return PNG_MAGIC + b"\0" * (size - len(PNG_MAGIC))


def upload(client: TestClient, data: bytes, name: str = "yemek.jpg", mime: str = "image/jpeg"):
    """POST /food-recognition (multipart, alan adı ``photo``)."""
    return client.post("/food-recognition", files={"photo": (name, data, mime)})


def food_id(db: Session, name: str) -> int:
    from fitdenge.models import Food

    return db.scalars(select(Food.id).where(Food.name == name)).one()


def add_meal(client: TestClient, db: Session, name: str = "Pirinç pilavı", **changes: Any):
    """POST /meal-items; varsayılan AC-02.2: Pirinç pilavı 200 g, Öğle, bugün (T0)."""
    body = {
        "foodId": food_id(db, name),
        "quantityG": 200,
        "mealType": "LUNCH",
        "entryDate": T0.date().isoformat(),
        **changes,
    }
    return client.post("/meal-items", json=body)


def meal_item_count(db: Session) -> int:
    from fitdenge.models import MealItem

    db.expire_all()
    return db.scalar(select(func.count()).select_from(MealItem)) or 0


# ---------------------------------------------------------------------------
# M3 Su, egzersiz, enerji dengesi – FR-06, FR-07, FR-08 (Test_Design §2.4, §2.5, §5)
# ---------------------------------------------------------------------------
def add_workout(client: TestClient, **changes: Any) -> Response:
    """POST /workouts; varsayılan AC-05.1: koşu 30 dk, bugün (T0), kalori önerilen."""
    body = {"workoutType": "RUNNING", "durationMin": 30, "entryDate": T0.date().isoformat()}
    return client.post("/workouts", json={**body, **changes})


def add_water(client: TestClient, entry_date: str | None = None) -> Response:
    """POST /water-logs: tek dokunuş, bir bardak (AC-04.1)."""
    return client.post("/water-logs", json={} if entry_date is None else {"entryDate": entry_date})


def workout_count(db: Session) -> int:
    from fitdenge.models import Workout

    db.expire_all()
    return db.scalar(select(func.count()).select_from(Workout)) or 0


def water_log_count(db: Session) -> int:
    from fitdenge.models import WaterLog

    db.expire_all()
    return db.scalar(select(func.count()).select_from(WaterLog)) or 0

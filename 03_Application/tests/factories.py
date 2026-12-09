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
    """Doğrudan veritabanına kullanıcı (admin yalnızca seed ile oluşur: AS-05)."""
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


# ---------------------------------------------------------------------------
# M4 Uzman doğrulama – FR-09, FR-10, BR-07, BR-09 (Test_Design §1.2, §2.9, §2.14, §3.3, §4.2)
# ---------------------------------------------------------------------------
PDF_MAGIC = b"%PDF-1.4\n"
EXPERT_EMAIL = "uzman@ornek.com"
ADMIN_EMAIL = "yonetici@ornek.com"
# AC-06.1: 120 karakterlik özgeçmiş, 750 TL; uzmanlık açıklaması V-15 serbest metin.
BASE_EXPERT_FIELDS: dict[str, Any] = {
    "specialtyDescription": "Klinik beslenme",
    "bio": ("Klinik beslenme alanında on yıllık deneyime sahip diyetisyenim. " * 2)[:119] + ".",
    "monthlyFee": "750",
}
assert len(BASE_EXPERT_FIELDS["bio"]) == 120 == len(BASE_EXPERT_FIELDS["bio"].strip())


def pdf_bytes(size: int = 2 * MB) -> bytes:
    """İçeriği PDF imzasıyla başlayan ``size`` baytlık sahte belge (AC-06.1: 2 MB)."""
    return PDF_MAGIC + b"\0" * (size - len(PDF_MAGIC))


Document = tuple[str, bytes, str]


def pdf_document(size: int = 2 * MB, name: str = "diploma.pdf") -> Document:
    return (name, pdf_bytes(size), "application/pdf")


def _form(values: dict[str, Any]) -> dict[str, str]:
    """Form alanları metin olarak; ``None`` verilen alan gönderilmez (eksik alan)."""
    out = {}
    for key, value in values.items():
        if value is None:
            continue
        out[key] = ("true" if value else "false") if isinstance(value, bool) else str(value)
    return out


def expert_registration(role: str = "DIETITIAN", **changes: Any) -> dict[str, str]:
    """Uzman kaydı form alanları: taban kayıt + AC-06.1 uzman alanları."""
    values = {**BASE_REGISTRATION, "email": EXPERT_EMAIL, "role": role, **BASE_EXPERT_FIELDS}
    return _form({**values, **changes})


def register_expert(
    client: TestClient,
    role: str = "DIETITIAN",
    documents: list[Document] | None = None,
    **changes: Any,
) -> Response:
    """POST /auth/register (multipart; ``documents`` 1-3 dosya, varsayılan 2 MB PDF)."""
    files = [("documents", d) for d in (documents if documents is not None else [pdf_document()])]
    return client.post(
        "/auth/register", data=expert_registration(role, **changes), files=files or None
    )


def expert_fields(**changes: Any) -> dict[str, str]:
    return _form({**BASE_EXPERT_FIELDS, **changes})


def reapply(
    client: TestClient, documents: list[Document] | None = None, **changes: Any
) -> Response:
    """POST /expert-applications (V-25 yeniden başvuru, multipart)."""
    files = [("documents", d) for d in (documents if documents is not None else [pdf_document()])]
    return client.post("/expert-applications", data=expert_fields(**changes), files=files or None)


def login_admin(client: TestClient, db: Session) -> User:
    """AS-05 admin (testte doğrudan veritabanına) ile giriş."""
    admin = make_user(db, ADMIN_EMAIL, role=UserRole.ADMIN)
    client.cookies.clear()
    assert login(client, ADMIN_EMAIL).status_code == 200
    return admin


def latest_application(db: Session, email: str = EXPERT_EMAIL) -> ExpertApplication:
    db.expire_all()
    user = db.scalars(select(User).where(User.email == email)).one()
    return db.scalars(
        select(ExpertApplication)
        .where(ExpertApplication.user_id == user.id)
        .order_by(ExpertApplication.id.desc())
    ).first()


def document_count(db: Session) -> int:
    from fitdenge.models import ApplicationDocument

    db.expire_all()
    return db.scalar(select(func.count()).select_from(ApplicationDocument)) or 0


def stored_files(root: Any) -> list[Any]:
    """Belge deposundaki dosyalar (yarım kayıt kalmadığını doğrulamak için)."""
    from pathlib import Path

    base = Path(root)
    return sorted(p for p in base.rglob("*") if p.is_file()) if base.exists() else []


# ---------------------------------------------------------------------------
# M5 Abonelik – FR-11, FR-12, BR-02..BR-06 (Test_Design §2.6, §2.7, §3.1, §4.1)
# ---------------------------------------------------------------------------
CLIENT_EMAIL = "danisan@ornek.com"


def approved_expert(
    db: Session,
    email: str = EXPERT_EMAIL,
    role: UserRole = UserRole.DIETITIAN,
    fee: str = "750.00",
    full_name: str = "Deniz Uzman",
) -> User:
    """Onaylı uzman (BR-02): profil + APPROVED başvuru, doğrudan veritabanına."""
    from fitdenge.models import ExpertProfile

    expert = make_user(db, email, role=role)
    expert.full_name = full_name
    db.add(
        ExpertProfile(
            user_id=expert.id,
            specialty_description="Klinik beslenme",
            bio=BASE_EXPERT_FIELDS["bio"],
            monthly_fee=Decimal(fee),
        )
    )
    db.commit()
    add_application(db, expert, ApplicationStatus.APPROVED, T0 - timedelta(days=10))
    return expert


def add_subscription(
    db: Session,
    client: User,
    expert: User,
    status: str = "ACTIVE",
    started_at: datetime = T0,
    fee: str = "750.00",
) -> Any:
    """Abonelik ve odası doğrudan veritabanına (kontenjan ve durum ön koşulları için)."""
    from fitdenge.models import Room, Subscription, SubscriptionStatus

    state = SubscriptionStatus(status)
    subscription = Subscription(
        client_id=client.id,
        expert_id=expert.id,
        expert_role=expert.role,
        status=state,
        monthly_fee=Decimal(fee),
        started_at=started_at,
        ends_at=started_at + timedelta(days=30),
        cancelled_at=started_at + timedelta(hours=1)
        if state == SubscriptionStatus.CANCELLED
        else None,
        refund_amount=Decimal(fee) if state == SubscriptionStatus.CANCELLED else None,
    )
    db.add(subscription)
    db.flush()
    db.add(Room(subscription_id=subscription.id, created_at=started_at))
    db.commit()
    return subscription


def fill_clients(db: Session, expert: User, count: int) -> list[User]:
    """Uzmana ``count`` ACTIVE danışan (BR-04 kontenjan ön koşulu); parola özeti tek kez."""
    password_hash = hash_password(BASE_PASSWORD)
    clients = []
    for index in range(count):
        client = User(
            full_name=f"Danışan {index + 1}",
            email=f"kontenjan{expert.id}_{index}@ornek.com",
            password_hash=password_hash,
            role=UserRole.USER,
            created_at=T0,
            birth_date=date(1990, 1, 1),
            height_cm=170,
            weight_kg=Decimal("65.0"),
            kvkk_consent_at=T0,
        )
        db.add(client)
        db.flush()
        clients.append(client)
    db.commit()
    for client in clients:
        add_subscription(db, client, expert)
    return clients


def login_client(client: TestClient, db: Session, email: str = CLIENT_EMAIL) -> User:
    """Danışan (Kullanıcı rolü) hesabı ve oturumu."""
    user = make_user(db, email)
    client.cookies.clear()
    assert login(client, email).status_code == 200
    return user


def subscribe(client: TestClient, expert_id: int) -> Response:
    """POST /subscriptions (simüle ödeme onayı, UC-04 adım 4)."""
    return client.post("/subscriptions", json={"expertId": expert_id})


def subscription_rows(db: Session) -> list[Any]:
    from fitdenge.models import Subscription

    db.expire_all()
    return list(db.scalars(select(Subscription).order_by(Subscription.id)))


def room_count(db: Session) -> int:
    from fitdenge.models import Room

    db.expire_all()
    return db.scalar(select(func.count()).select_from(Room)) or 0


def active_total(db: Session, expert: User) -> int:
    from fitdenge.models import Subscription, SubscriptionStatus

    db.expire_all()
    return (
        db.scalar(
            select(func.count())
            .select_from(Subscription)
            .where(
                Subscription.expert_id == expert.id,
                Subscription.status == SubscriptionStatus.ACTIVE,
            )
        )
        or 0
    )


# ---------------------------------------------------------------------------
# M6 Özel oda – FR-13..FR-16, BR-05, BR-08, BR-13 (Test_Design §2.10, §3.4, §4.3, §5, §7)
# ---------------------------------------------------------------------------
ROOM_START = T0 - timedelta(days=7)  # S = 01.12.2026 10:00 (Test_Design BR-13 ön koşulu)


class RoomSetup:
    """Danışan, uzman, abonelik ve oda kimliği (oda testlerinin ön koşulu)."""

    def __init__(self, client: User, expert: User, subscription: Any, room_id: int) -> None:
        self.client, self.expert, self.subscription, self.room_id = (
            client,
            expert,
            subscription,
            room_id,
        )


def room_setup(
    db: Session,
    status: str = "ACTIVE",
    started_at: datetime = ROOM_START,
    role: UserRole = UserRole.DIETITIAN,
    client_email: str = CLIENT_EMAIL,
    expert_email: str = EXPERT_EMAIL,
) -> RoomSetup:
    """Onaylı uzman + danışan + abonelik (``status``) + oda, doğrudan veritabanına."""
    from fitdenge.models import Room

    expert = approved_expert(db, email=expert_email, role=role)
    user = make_user(db, client_email)
    user.full_name = "Ali Danışan"
    db.commit()
    subscription = add_subscription(db, user, expert, status=status, started_at=started_at)
    room_id = db.scalars(select(Room.id).where(Room.subscription_id == subscription.id)).one()
    return RoomSetup(user, expert, subscription, room_id)


def login_as(client: TestClient, email: str) -> None:
    """Oturumu verilen kullanıcıya geçirir (danışan / uzman)."""
    client.cookies.clear()
    assert login(client, email).status_code == 200


def program_days(start: date, end: date, per_day: int = 3) -> list[dict[str, Any]]:
    """Aralıktaki her gün için ``per_day`` madde (V-37)."""
    days = []
    day = start
    while day <= end:
        items = [f"{day:%d.%m} madde {n + 1}" for n in range(per_day)]
        days.append({"date": day.isoformat(), "items": items})
        day += timedelta(days=1)
    return days


def program_body(start: date, end: date, per_day: int = 3) -> dict[str, Any]:
    return {
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "days": program_days(start, end, per_day),
    }


def put_program(client: TestClient, room_id: int, body: dict[str, Any]) -> Response:
    return client.put(f"/rooms/{room_id}/program", json=body)


def item_ids(client: TestClient, room_id: int, day: date) -> list[int]:
    """GET program'dan bir günün madde kimlikleri."""
    program = client.get(f"/rooms/{room_id}/program").json()["program"]
    [found] = [d for d in program["days"] if d["date"] == day.isoformat()]
    return [item["id"] for item in found["items"]]


def room_rows(db: Session) -> dict[str, int]:
    """Odaya yazılan kayıt sayıları (V-41: salt okunur odada değişmez)."""
    from fitdenge.models import DailySummaryCard, Message, Program, ProgramItem

    db.expire_all()
    models = {
        "messages": Message,
        "cards": DailySummaryCard,
        "programs": Program,
        "items": ProgramItem,
    }
    return {
        name: db.scalar(select(func.count()).select_from(model)) or 0
        for name, model in models.items()
    }


def item_statuses(db: Session) -> list[tuple[int, str, Any]]:
    """Program maddelerinin (kimlik, durum, işaret zamanı) listesi."""
    from fitdenge.models import ProgramItem

    db.expire_all()
    rows = db.scalars(select(ProgramItem).order_by(ProgramItem.id))
    return [(i.id, i.status.value, i.status_updated_at) for i in rows]


# ---------------------------------------------------------------------------
# M7 Topluluk – FR-17, FR-18, FR-19, BR-10 (Test_Design §1.3, §2.10, §5, §7; V-43..V-48)
# ---------------------------------------------------------------------------
def share(
    client: TestClient,
    body: str = "Bugün 5 km yürüdüm",
    *,
    image: bytes | None = None,
    card: bool = False,
    name: str = "ogun.jpg",
    mime: str = "image/jpeg",
) -> Response:
    """POST /posts (multipart: ``body``, ``progressCard``, isteğe bağlı ``image``)."""
    data = {"body": body, "progressCard": "true" if card else "false"}
    files = {"image": (name, image, mime)} if image is not None else None
    return client.post("/posts", data=data, files=files)


def add_posts(db: Session, author: User, count: int, prefix: str = "Gönderi") -> list[int]:
    """``author`` adına ``count`` gönderi, doğrudan veritabanına (sıra: eskiden yeniye)."""
    from fitdenge.models import Post

    posts = [
        Post(
            author_id=author.id,
            body=f"{prefix} {i + 1}",
            created_at=T0 - timedelta(minutes=count - i),
        )
        for i in range(count)
    ]
    db.add_all(posts)
    db.commit()
    return [p.id for p in posts]


def community_rows(db: Session) -> dict[str, int]:
    """Gönderi, beğeni, yorum ve takip satır sayıları (kayıt oluşmadığını doğrulamak için)."""
    from fitdenge.models import Comment, Follow, Like, Post

    db.expire_all()
    return {
        model.__tablename__: db.scalar(select(func.count()).select_from(model)) or 0
        for model in (Post, Like, Comment, Follow)
    }


def feed(client: TestClient, **params: Any) -> Any:
    response = client.get("/posts", params=params)
    assert response.status_code == 200, response.text
    return response.json()

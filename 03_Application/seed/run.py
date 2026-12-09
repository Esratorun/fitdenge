"""Seed çalıştırıcısı – AS-02, AS-05, SRS Ek A, STP §7.

Kullanım (03_Application klasöründe, migration uygulandıktan sonra)::

    python -m seed            # besinler, MET tablosu, admin
    python -m seed --demo     # + uydurma demo uzman, kullanıcı, abonelik (M5), oda (M6) ve
                              #   topluluk (M7)

Tekrar çalıştırıldığında kayıt çoğaltmaz: besin adı, egzersiz türü ve e-posta
tekil anahtar olarak kullanılır; mevcut kayıt güncellenir.
Admin ve demo parolaları koda gömülmez; .env'den okunur (ADMIN_PASSWORD,
DEMO_PASSWORD). Demo veriler gerçek kişilere ait değildir (@ornek.com).
"""

import argparse
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import inspect, select
from sqlalchemy.orm import Session

from fitdenge.config import Settings, get_settings
from fitdenge.core.clock import Clock, SystemClock
from fitdenge.core.decimal_type import to_decimal
from fitdenge.core.security import hash_password, verify_password
from fitdenge.db import create_db_engine, create_session_factory
from fitdenge.models import (
    ApplicationDocument,
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
    Food,
    MetValue,
    Subscription,
    SubscriptionStatus,
    User,
    UserRole,
)
from fitdenge.services.experts import DocumentStore, DocumentUpload
from fitdenge.services.subscriptions import CAPACITY, DURATION, create_room
from seed.foods import FOODS
from seed.met import MET_VALUES
from seed.oda_demo import seed_demo_rooms
from seed.topluluk_demo import seed_demo_community

# Yalnızca ilk oluşturmada yazılan alanlar; tekrar çalıştırmada değiştirilmez.
_CREATE_ONLY_FIELDS = frozenset({"created_at", "kvkk_consent_at"})

REQUIRED_TABLES = (
    "foods",
    "met_values",
    "users",
    "expert_profiles",
    "expert_applications",
    "application_documents",
    "subscriptions",
    "rooms",
    "messages",
    "daily_summary_cards",
    "programs",
    "program_items",
    "posts",
    "likes",
    "comments",
    "follows",
)


class SeedError(Exception):
    """Seed çalıştırılamadı (eksik ayar veya uygulanmamış migration)."""


@dataclass
class SeedResult:
    """Eklenen ve güncellenen kayıt sayıları."""

    created: dict[str, int] = field(default_factory=dict)
    updated: dict[str, int] = field(default_factory=dict)

    def count(self, kind: str, created: bool) -> None:
        target = self.created if created else self.updated
        target[kind] = target.get(kind, 0) + 1


def seed_foods(session: Session, result: SeedResult) -> None:
    """AS-02: en az 200 besin, 100 g başına değerler (BR-12, Decimal)."""
    existing = {food.name: food for food in session.scalars(select(Food))}
    for name, kcal, protein, carb, fat, _source in FOODS:
        values = {
            "kcal_per_100g": to_decimal(kcal),
            "protein_per_100g": to_decimal(protein),
            "carb_per_100g": to_decimal(carb),
            "fat_per_100g": to_decimal(fat),
        }
        food = existing.get(name)
        if food is None:
            session.add(Food(name=name, **values))
            result.count("besin", created=True)
            continue
        if any(getattr(food, key) != value for key, value in values.items()):
            for key, value in values.items():
                setattr(food, key, value)
            result.count("besin", created=False)


def seed_met_values(session: Session, result: SeedResult) -> None:
    """SRS Ek A MET tablosu (BR-12)."""
    for workout_type, label, met in MET_VALUES:
        row = session.get(MetValue, workout_type)
        if row is None:
            session.add(MetValue(workout_type=workout_type, label=label, met=to_decimal(met)))
            result.count("met", created=True)
        elif row.label != label or row.met != to_decimal(met):
            row.label, row.met = label, to_decimal(met)
            result.count("met", created=False)


def _upsert_user(
    session: Session, result: SeedResult, email: str, password: str, **fields: object
) -> User:
    user = session.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(email=email, password_hash=hash_password(password), **fields)
        session.add(user)
        session.flush()
        result.count("kullanıcı", created=True)
        return user
    changed = False
    for key, value in fields.items():
        if key not in _CREATE_ONLY_FIELDS and getattr(user, key) != value:
            setattr(user, key, value)
            changed = True
    if not verify_password(password, user.password_hash):
        user.password_hash = hash_password(password)
        changed = True
    if changed:
        result.count("kullanıcı", created=False)
    return user


def seed_admin(session: Session, settings: Settings, clock: Clock, result: SeedResult) -> User:
    """AS-05: en az bir admin hesabı. E-posta ve parola .env'den okunur."""
    if not settings.admin_email or settings.admin_password is None:
        raise SeedError("ADMIN_EMAIL ve ADMIN_PASSWORD .env dosyasında tanımlanmalı.")
    return _upsert_user(
        session,
        result,
        settings.admin_email,
        settings.admin_password.get_secret_value(),
        full_name=settings.admin_full_name,
        role=UserRole.ADMIN,
        created_at=clock.now(),
    )


# Uydurma demo hesaplar (gerçek kişi değildir).
_DEMO_USERS: tuple[tuple[str, str, UserRole, date, int, str], ...] = (
    ("demo.kullanici1@ornek.com", "Deniz Örnek", UserRole.USER, date(1995, 4, 12), 172, "68.5"),
    ("demo.kullanici2@ornek.com", "Ege Örnek", UserRole.USER, date(1990, 9, 3), 180, "82.0"),
    (
        "demo.diyetisyen1@ornek.com",
        "Selin Örnek",
        UserRole.DIETITIAN,
        date(1988, 1, 20),
        165,
        "58.0",
    ),
    ("demo.diyetisyen2@ornek.com", "Can Örnek", UserRole.DIETITIAN, date(1985, 6, 8), 178, "75.0"),
    ("demo.koc1@ornek.com", "Ada Örnek", UserRole.COACH, date(1992, 11, 30), 170, "63.0"),
    ("demo.koc2@ornek.com", "Mert Örnek", UserRole.COACH, date(1991, 2, 14), 183, "85.0"),
    ("demo.diyetisyen3@ornek.com", "Ece Örnek", UserRole.DIETITIAN, date(1993, 7, 5), 160, "55.0"),
)

# e-posta → (uzmanlık açıklaması – V-15, aylık ücret TL, başvuru durumu, ret gerekçesi)
_DEMO_EXPERTS: dict[str, tuple[str, str, ApplicationStatus, str | None]] = {
    "demo.diyetisyen1@ornek.com": ("Klinik beslenme", "750.00", ApplicationStatus.APPROVED, None),
    "demo.diyetisyen2@ornek.com": ("Sporcu beslenmesi", "900.00", ApplicationStatus.APPROVED, None),
    "demo.koc1@ornek.com": ("Fitness", "600.00", ApplicationStatus.APPROVED, None),
    "demo.koc2@ornek.com": ("Koşu", "500.00", ApplicationStatus.PENDING, None),
    "demo.diyetisyen3@ornek.com": (
        "Çocuk beslenmesi",
        "650.00",
        ApplicationStatus.REJECTED,
        "Yüklenen belge okunaklı değil; diploma yeniden yüklenmeli.",
    ),
}


def demo_pdf() -> bytes:
    """BR-09: demo başvuru belgesi – tek sayfalık, gerçek olmadığını yazan küçük PDF."""
    text = b"FitDenge demo belgesi - gercek bir diploma veya sertifika degildir."
    stream = b"BT /F1 14 Tf 40 780 Td (" + text + b") Tj ET"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1,
        xref,
    )
    return bytes(out)


_DEMO_BIO = (
    "Bu bir demo uzman profilidir; gerçek bir kişiye ait değildir ve yalnızca "
    "uygulamanın denenmesi için oluşturulmuştur."
)


def _seed_expert(
    session: Session,
    user: User,
    admin: User,
    now: datetime,
    result: SeedResult,
    store: DocumentStore,
) -> None:
    description, fee, status, reason = _DEMO_EXPERTS[user.email]
    if session.get(ExpertProfile, user.id) is None:
        session.add(
            ExpertProfile(
                user_id=user.id,
                specialty_description=description,
                bio=_DEMO_BIO,
                monthly_fee=Decimal(fee),
            )
        )
        result.count("uzman profili", created=True)
    has_application = session.scalar(
        select(ExpertApplication.id).where(ExpertApplication.user_id == user.id)
    )
    if has_application is None:
        decided = status != ApplicationStatus.PENDING
        session.add(
            ExpertApplication(
                user_id=user.id,
                status=status,
                submitted_at=now - timedelta(days=3),
                decided_at=now - timedelta(days=1) if decided else None,
                decided_by_id=admin.id if decided else None,
                rejection_reason=reason,
            )
        )
        session.flush()
        _seed_document(session, user, now, store)
        result.count("uzman başvurusu", created=True)


def _seed_document(session: Session, user: User, now: datetime, store: DocumentStore) -> None:
    """BR-09: her demo başvurusuna bir örnek PDF belge (upload_dir altında)."""
    application = session.scalars(
        select(ExpertApplication).where(ExpertApplication.user_id == user.id)
    ).one()
    document = DocumentUpload(
        filename="demo-belge.pdf", content_type="application/pdf", data=demo_pdf()
    )
    session.add(
        ApplicationDocument(
            application_id=application.id,
            original_filename=document.filename,
            stored_path=store.save(application.id, document),
            content_type=document.content_type,
            size_bytes=len(document.data),
            uploaded_at=now,
        )
    )


def seed_demo(
    session: Session, settings: Settings, clock: Clock, admin: User, result: SeedResult
) -> None:
    """İsteğe bağlı demo veri: onaylı, bekleyen ve reddedilmiş uzmanlar, kullanıcılar ve
    abonelikler (M5); özel oda programı, mesajları ve günlük özet kartı (M6); topluluk gönderileri,
    beğeniler, yorumlar ve takipler (M7)."""
    if settings.demo_password is None:
        raise SeedError("--demo için DEMO_PASSWORD .env dosyasında tanımlanmalı.")
    password = settings.demo_password.get_secret_value()
    now = clock.now()
    store = DocumentStore(settings.upload_dir)
    for email, name, role, birth, height, weight in _DEMO_USERS:
        user = _upsert_user(
            session,
            result,
            email,
            password,
            full_name=name,
            role=role,
            birth_date=birth,
            height_cm=height,
            weight_kg=Decimal(weight),
            kvkk_consent_at=now,
            created_at=now,
        )
        if email in _DEMO_EXPERTS:
            _seed_expert(session, user, admin, now, result, store)
    seed_demo_subscriptions(session, password, now, result)
    created = seed_demo_rooms(session)
    created.update(seed_demo_community(session, settings.upload_dir, now))
    for kind, count in created.items():
        for _ in range(count):
            result.count(kind, created=True)


# M5 demo abonelikleri (FR-11, FR-12, BR-04): (danışan, uzman, kaç gün önce başladı).
# demo.diyetisyen1: Danışanlarım dolu, kullanici1 iptalde %100 iade alır (1 gün, BR-06);
# demo.koc1: kullanici1 iptalde %0 iade alır (5 gün); demo.diyetisyen2: kontenjan dolu (20/20).
# M6: kullanici2 ↔ koc1 40 gün önce başladı → EXPIRED, salt okunur oda (BR-05, V-41).
_DEMO_SUBSCRIPTIONS: tuple[tuple[str, str, int], ...] = (
    ("demo.kullanici1@ornek.com", "demo.diyetisyen1@ornek.com", 1),
    ("demo.kullanici1@ornek.com", "demo.koc1@ornek.com", 5),
    ("demo.kullanici2@ornek.com", "demo.diyetisyen1@ornek.com", 2),
    ("demo.kullanici2@ornek.com", "demo.koc1@ornek.com", 40),
)
_FULL_EXPERT = "demo.diyetisyen2@ornek.com"


def _capacity_emails() -> list[str]:
    return [f"demo.kontenjan{index:02d}@ornek.com" for index in range(1, CAPACITY + 1)]


def _seed_capacity_clients(session: Session, password: str, now: datetime) -> None:
    """BR-04 demo: dolu kontenjan için 20 uydurma danışan; parola özeti tek kez hesaplanır."""
    existing = set(session.scalars(select(User.email).where(User.email.in_(_capacity_emails()))))
    missing = [email for email in _capacity_emails() if email not in existing]
    password_hash = hash_password(password) if missing else ""
    for email in missing:
        number = email.removeprefix("demo.kontenjan").removesuffix("@ornek.com")
        session.add(
            User(
                email=email,
                password_hash=password_hash,
                full_name=f"Kontenjan Örnek {number}",
                role=UserRole.USER,
                birth_date=date(1990, 1, 1),
                height_cm=170,
                weight_kg=Decimal("65.0"),
                kvkk_consent_at=now,
                created_at=now,
            )
        )
    session.flush()


def _seed_subscription(
    session: Session, client_email: str, expert_email: str, days_ago: int, now: datetime
) -> bool:
    """Abonelik + oda (FR-12, V-02, V-26); bitişi geçmişse EXPIRED (BR-05). Aynı çift için
    kayıt varsa eklemez."""
    client = session.scalars(select(User).where(User.email == client_email)).one()
    expert = session.scalars(select(User).where(User.email == expert_email)).one()
    exists = session.scalar(
        select(Subscription.id).where(
            Subscription.client_id == client.id, Subscription.expert_id == expert.id
        )
    )
    if exists is not None:
        return False
    fee = session.scalars(
        select(ExpertProfile.monthly_fee).where(ExpertProfile.user_id == expert.id)
    ).one()
    started = now - timedelta(days=days_ago)
    subscription = Subscription(
        client_id=client.id,
        expert_id=expert.id,
        expert_role=expert.role,
        status=SubscriptionStatus.EXPIRED
        if started + DURATION <= now
        else SubscriptionStatus.ACTIVE,
        monthly_fee=fee,
        started_at=started,
        ends_at=started + DURATION,
    )
    session.add(subscription)
    session.flush()
    create_room(session, subscription, started)
    return True


def seed_demo_subscriptions(
    session: Session, password: str, now: datetime, result: SeedResult
) -> None:
    """M5 demo: Aboneliklerim, Danışanlarım ve dolu kontenjan (AC-08.2) denenebilsin."""
    _seed_capacity_clients(session, password, now)
    pairs = list(_DEMO_SUBSCRIPTIONS)
    pairs += [(email, _FULL_EXPERT, 3) for email in _capacity_emails()]
    for client_email, expert_email, days_ago in pairs:
        if _seed_subscription(session, client_email, expert_email, days_ago, now):
            result.count("abonelik", created=True)


def _ensure_schema(session: Session) -> None:
    tables = set(inspect(session.get_bind()).get_table_names())
    missing = [name for name in REQUIRED_TABLES if name not in tables]
    if missing:
        raise SeedError("Veritabanı şeması eksik; önce 'alembic upgrade head' çalıştırın.")


def run_seed(
    session: Session, settings: Settings, clock: Clock, *, demo: bool = False
) -> SeedResult:
    """Tüm seed adımlarını tek transaction'da uygular."""
    _ensure_schema(session)
    result = SeedResult()
    seed_foods(session, result)
    seed_met_values(session, result)
    admin = seed_admin(session, settings, clock, result)
    if demo:
        seed_demo(session, settings, clock, admin, result)
    session.commit()
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="FitDenge seed verisini yükler.")
    parser.add_argument("--demo", action="store_true", help="uydurma demo uzman ve kullanıcılar")
    args = parser.parse_args(argv)

    settings = get_settings()
    engine = create_db_engine(settings.database_url)
    try:
        with create_session_factory(engine)() as session:
            result = run_seed(session, settings, SystemClock(), demo=args.demo)
    except SeedError as exc:
        print(f"HATA: {exc}")
        return 1
    finally:
        engine.dispose()
    print(f"Eklenen: {result.created or '-'}")
    print(f"Güncellenen: {result.updated or '-'}")
    return 0

"""Veritabanı tipleri ve kısıtları – R-09, BR-12, AS-05, FR-01, FR-18, FR-19, BR-03, BR-07."""

from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError, StatementError
from sqlalchemy.orm import Session

from fitdenge.models import (
    ApplicationStatus,
    ExpertApplication,
    Follow,
    Food,
    Like,
    MealItem,
    MealType,
    Post,
    Subscription,
    SubscriptionStatus,
    User,
    UserRole,
)
from tests.conftest import T0

pytestmark = pytest.mark.integration

FAKE_HASH = "$2b$12$" + "x" * 53


@pytest.fixture
def make_user(db_session: Session) -> Callable[..., User]:
    counter = {"n": 0}

    def _make(role: UserRole = UserRole.USER) -> User:
        counter["n"] += 1
        user = User(
            full_name=f"Test Kullanıcı {counter['n']}",
            email=f"kullanici{counter['n']}@ornek.com",
            password_hash=FAKE_HASH,
            role=role,
            birth_date=date(2000, 1, 1),
            height_cm=175,
            weight_kg=Decimal("70.0"),
            kvkk_consent_at=T0,
            created_at=T0,
        )
        db_session.add(user)
        db_session.flush()
        return user

    return _make


def _subscription(client: User, expert: User, status: SubscriptionStatus) -> Subscription:
    return Subscription(
        client_id=client.id,
        expert_id=expert.id,
        expert_role=expert.role,
        status=status,
        monthly_fee=Decimal("750.00"),
        started_at=T0,
        ends_at=T0 + timedelta(days=30),
        cancelled_at=T0 if status == SubscriptionStatus.CANCELLED else None,
        refund_amount=Decimal("750.00") if status == SubscriptionStatus.CANCELLED else None,
    )


def test_r09_decimal_degerler_text_olarak_saklanir_decimal_doner(db_session: Session) -> None:
    db_session.add(
        Food(
            name="Pirinç pilavı",
            kcal_per_100g=Decimal("130"),
            protein_per_100g=Decimal("2.7"),
            carb_per_100g=Decimal("28.0"),
            fat_per_100g=Decimal("0.3"),
        )
    )
    db_session.commit()
    raw = db_session.execute(
        text(
            "SELECT typeof(kcal_per_100g), kcal_per_100g, typeof(fat_per_100g), fat_per_100g "
            "FROM foods"
        )
    ).one()
    assert tuple(raw) == ("text", "130.0", "text", "0.3")

    db_session.expire_all()
    food = db_session.scalars(select(Food)).one()
    assert food.kcal_per_100g == Decimal("130.0")
    assert isinstance(food.protein_per_100g, Decimal)
    # BR-12: 200 g hesabı float olmadan birebir (AC-02.1).
    assert food.protein_per_100g * 200 / 100 == Decimal("5.4")


def test_r09_veritabanina_float_yazilamaz(db_session: Session) -> None:
    db_session.add(
        Food(
            name="Float",
            kcal_per_100g=130.5,  # type: ignore[arg-type]
            protein_per_100g=Decimal("1"),
            carb_per_100g=Decimal("1"),
            fat_per_100g=Decimal("1"),
        )
    )
    with pytest.raises(StatementError):
        db_session.flush()


def test_as05_zaman_utc_saklanir_istanbula_cevrilerek_okunur(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    user = make_user()
    db_session.commit()
    raw = db_session.execute(text("SELECT created_at FROM users WHERE id = :id"), {"id": user.id})
    assert raw.scalar_one().startswith("2026-12-08 07:00:00")
    db_session.expire_all()
    loaded = db_session.get(User, user.id)
    assert loaded is not None
    assert loaded.created_at == datetime(2026, 12, 8, 7, 0, tzinfo=UTC)
    assert loaded.created_at.tzinfo == UTC
    assert loaded.created_at == T0


def test_as05_saat_dilimsiz_zaman_veritabanina_yazilamaz(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    user = make_user()
    user.created_at = datetime(2026, 12, 8, 10, 0)
    with pytest.raises(StatementError):
        db_session.flush()


def test_co02_sqlite_foreign_keys_acik(db_session: Session) -> None:
    assert db_session.execute(text("PRAGMA foreign_keys")).scalar_one() == 1
    db_session.add(
        MealItem(
            user_id=999,
            food_id=999,
            meal_type=MealType.LUNCH,
            entry_date=date(2026, 12, 8),
            quantity_g=200,
            kcal=Decimal("260.0"),
            protein_g=Decimal("5.4"),
            carb_g=Decimal("56.0"),
            fat_g=Decimal("0.6"),
            created_at=T0,
        )
    )
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_fr01_admin_disinda_profil_alanlari_zorunlu(db_session: Session) -> None:
    db_session.add(
        User(
            full_name="Eksik",
            email="eksik@ornek.com",
            password_hash=FAKE_HASH,
            role=UserRole.USER,
            created_at=T0,
        )
    )
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_as05_admin_profil_alanlari_olmadan_kaydedilebilir(db_session: Session) -> None:
    db_session.add(
        User(
            full_name="Admin",
            email="admin@ornek.com",
            password_hash=FAKE_HASH,
            role=UserRole.ADMIN,
            created_at=T0,
        )
    )
    db_session.flush()


def test_fr01_eposta_tekil(db_session: Session, make_user: Callable[..., User]) -> None:
    user = make_user()
    db_session.add(
        User(
            full_name="Kopya",
            email=user.email,
            password_hash=FAKE_HASH,
            role=UserRole.ADMIN,
            created_at=T0,
        )
    )
    with pytest.raises(IntegrityError):
        db_session.flush()


def _post(db_session: Session, author: User) -> Post:
    post = Post(author_id=author.id, body="Merhaba", created_at=T0)
    db_session.add(post)
    db_session.flush()
    return post


def test_fr19_ayni_kullanici_ayni_gonderiyi_iki_kez_begenemez(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    author, liker = make_user(), make_user()
    post = _post(db_session, author)
    db_session.add(Like(user_id=liker.id, post_id=post.id, created_at=T0))
    db_session.flush()
    db_session.add(Like(user_id=liker.id, post_id=post.id, created_at=T0))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_fr18_takip_tekil(db_session: Session, make_user: Callable[..., User]) -> None:
    a, b = make_user(), make_user()
    db_session.add(Follow(follower_id=a.id, followee_id=b.id, created_at=T0))
    db_session.add(Follow(follower_id=b.id, followee_id=a.id, created_at=T0))
    db_session.flush()
    db_session.add(Follow(follower_id=a.id, followee_id=b.id, created_at=T0))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_fr18_kendini_takip_yasak(db_session: Session, make_user: Callable[..., User]) -> None:
    a = make_user()
    db_session.add(Follow(follower_id=a.id, followee_id=a.id, created_at=T0))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_fr17_ilerleme_karti_alanlari_ya_hepsi_ya_hicbiri(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    author = make_user()
    db_session.add(
        Post(
            author_id=author.id,
            body="Kart",
            progress_date=date(2026, 12, 8),
            progress_kcal_in=Decimal("1800.0"),
            created_at=T0,
        )
    )
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_br03_ayni_danisan_uzman_icin_tek_active_abonelik(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    client, expert = make_user(), make_user(UserRole.DIETITIAN)
    db_session.add(_subscription(client, expert, SubscriptionStatus.CANCELLED))
    db_session.add(_subscription(client, expert, SubscriptionStatus.EXPIRED))
    db_session.add(_subscription(client, expert, SubscriptionStatus.ACTIVE))
    db_session.flush()  # ACTIVE olmayanlar kısıta girmez
    db_session.add(_subscription(client, expert, SubscriptionStatus.ACTIVE))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_br03_ayni_uzmanlik_rolunde_tek_active_abonelik(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    client = make_user()
    dietitian1, dietitian2 = make_user(UserRole.DIETITIAN), make_user(UserRole.DIETITIAN)
    coach = make_user(UserRole.COACH)
    db_session.add(_subscription(client, dietitian1, SubscriptionStatus.ACTIVE))
    db_session.add(_subscription(client, coach, SubscriptionStatus.ACTIVE))  # AC-08.4
    db_session.flush()
    db_session.add(_subscription(client, dietitian2, SubscriptionStatus.ACTIVE))  # AC-08.3
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_fr12_iptal_edilen_abonelikte_iade_ve_iptal_ani_zorunlu(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    sub = _subscription(make_user(), make_user(UserRole.COACH), SubscriptionStatus.ACTIVE)
    sub.status = SubscriptionStatus.CANCELLED
    db_session.add(sub)
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_br07_ayni_anda_tek_pending_basvuru(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    expert = make_user(UserRole.DIETITIAN)
    db_session.add(
        ExpertApplication(
            user_id=expert.id,
            status=ApplicationStatus.REJECTED,
            submitted_at=T0,
            rejection_reason="Belge okunaklı değil.",
        )
    )
    db_session.add(
        ExpertApplication(user_id=expert.id, status=ApplicationStatus.PENDING, submitted_at=T0)
    )
    db_session.flush()
    db_session.add(
        ExpertApplication(user_id=expert.id, status=ApplicationStatus.PENDING, submitted_at=T0)
    )
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_fr10_reddedilen_basvuruda_gerekce_zorunlu(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    expert = make_user(UserRole.COACH)
    db_session.add(
        ExpertApplication(user_id=expert.id, status=ApplicationStatus.REJECTED, submitted_at=T0)
    )
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_co02_gecersiz_enum_degeri_reddedilir(db_session: Session) -> None:
    """PR#2 inceleme bulgusu 2: profil alanları dolu olduğu için satır yalnızca
    rol enum kısıtına (ck_users_user_role) takılır; kısıt adıyla doğrulanır."""
    insert = text(
        "INSERT INTO users (full_name, email, password_hash, role, birth_date, height_cm, "
        "weight_kg, kvkk_consent_at, created_at) VALUES ('x', :email, 'h', :role, "
        "'2000-01-01', 175, '70.0', '2026-12-08 07:00:00', '2026-12-08 07:00:00')"
    )
    # Kontrol: aynı satır geçerli rolle kabul edilir (başka bir kısıta takılmaz).
    db_session.execute(insert, {"email": "gecerli@ornek.com", "role": "USER"})
    with pytest.raises(IntegrityError, match="ck_users_user_role"):
        db_session.execute(insert, {"email": "x@ornek.com", "role": "SUPERUSER"})


def test_v15_abonelikteki_uzman_turu_yalnizca_diyetisyen_veya_spor_kocu(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    """V-15: BR-03'teki "uzmanlık alanı" uzman türüdür (DIETITIAN / COACH)."""
    sub = _subscription(make_user(), make_user(UserRole.DIETITIAN), SubscriptionStatus.ACTIVE)
    sub.expert_role = UserRole.USER
    db_session.add(sub)
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_v16_eposta_buyuk_kucuk_harf_farkiyla_ikinci_kez_kaydedilemez(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    """V-16, FR-01, AC-01.2: "Ali@ornek.com", "ali@ornek.com" ile aynı e-postadır
    (PR#2 inceleme sorusu 8). Benzersizlik veritabanında COLLATE NOCASE ile sağlanır."""
    first = make_user()
    first.email = "ali@ornek.com"
    db_session.flush()
    second = make_user()
    second.email = "Ali@ORNEK.com"
    with pytest.raises(IntegrityError, match="users.email"):
        db_session.flush()


def test_v16_eposta_aramasi_buyuk_kucuk_harfe_duyarsiz(
    db_session: Session, make_user: Callable[..., User]
) -> None:
    user = make_user()
    user.email = "ali@ornek.com"
    db_session.flush()
    found = db_session.scalars(select(User).where(User.email == "ALI@ornek.com")).one()
    assert found.id == user.id

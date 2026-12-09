"""Seed verisi – AS-02, AS-05, AC-02.1, SRS Ek A, NFR-04, STP §7."""

from datetime import timedelta
from decimal import Decimal

import pytest
from pydantic import SecretStr
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from fitdenge.config import Settings
from fitdenge.core.clock import FixedClock
from fitdenge.db import create_db_engine, create_session_factory
from fitdenge.models import (
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
    Food,
    MetValue,
    User,
    UserRole,
    WorkoutType,
)
from seed import run as seed_run
from seed.foods import FOODS
from seed.run import SeedError, run_seed
from tests.conftest import T0, TEST_ADMIN_EMAIL, TEST_ADMIN_PASSWORD, sqlite_url

pytestmark = pytest.mark.integration


def _counts(session: Session) -> dict[str, int]:
    return {
        model.__tablename__: session.scalar(select(func.count()).select_from(model)) or 0
        for model in (Food, MetValue, User, ExpertProfile, ExpertApplication)
    }


def test_as02_en_az_200_besin_yuklenir(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    result = run_seed(db_session, settings, fixed_clock)
    count = db_session.scalar(select(func.count()).select_from(Food))
    assert count == len(FOODS)
    assert count is not None and count >= 200
    assert result.created["besin"] == len(FOODS)


def test_ac021_pirinc_pilavi_degerleri_birebir(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    run_seed(db_session, settings, fixed_clock)
    db_session.expire_all()
    food = db_session.scalar(select(Food).where(Food.name == "Pirinç pilavı"))
    assert food is not None
    assert (food.kcal_per_100g, food.protein_per_100g, food.carb_per_100g, food.fat_per_100g) == (
        Decimal("130"),
        Decimal("2.7"),
        Decimal("28.0"),
        Decimal("0.3"),
    )
    assert db_session.scalar(select(Food).where(Food.name == "Mercimek çorbası")) is not None


def test_as02_besin_listesi_gecerli() -> None:
    names = [item[0] for item in FOODS]
    assert len(names) == len(set(names))
    for name, *values, source in FOODS:
        assert 2 <= len(name) <= 100
        assert source in {"USDA", "TARIF"}
        numbers = [Decimal(value) for value in values]
        assert all(number >= 0 for number in numbers), name
        assert all(number == number.quantize(Decimal("0.1")) for number in numbers), name
        # Makro toplamı 100 g'ı aşamaz.
        assert sum(numbers[1:]) <= 100, name


def test_br12_met_tablosu_ek_a_ile_ayni(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    run_seed(db_session, settings, fixed_clock)
    mets = {row.workout_type: row.met for row in db_session.scalars(select(MetValue))}
    assert mets == {
        WorkoutType.WALKING: Decimal("3.5"),
        WorkoutType.RUNNING: Decimal("8.0"),
        WorkoutType.CYCLING: Decimal("6.8"),
        WorkoutType.FITNESS: Decimal("5.0"),
        WorkoutType.SWIMMING: Decimal("6.0"),
        WorkoutType.OTHER: Decimal("4.0"),
    }


def test_as05_admin_hesabi_envden_bcrypt_ile_olusur(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    run_seed(db_session, settings, fixed_clock)
    admin = db_session.scalar(select(User).where(User.email == TEST_ADMIN_EMAIL))
    assert admin is not None
    assert admin.role == UserRole.ADMIN
    assert TEST_ADMIN_PASSWORD not in admin.password_hash  # NFR-04
    assert admin.password_hash.startswith("$2b$12$")


def test_as02_seed_tekrar_calisinca_cogaltmaz(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    run_seed(db_session, settings, fixed_clock, demo=True)
    first = _counts(db_session)
    second_result = run_seed(db_session, settings, fixed_clock, demo=True)
    assert _counts(db_session) == first
    assert second_result.created == {}
    assert second_result.updated == {}


def test_as02_seed_degisen_degeri_gunceller(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    run_seed(db_session, settings, fixed_clock)
    food = db_session.scalar(select(Food).where(Food.name == "Pirinç pilavı"))
    met = db_session.get(MetValue, WorkoutType.RUNNING)
    assert food is not None and met is not None
    food.kcal_per_100g = Decimal("999")
    met.met = Decimal("1.0")
    db_session.commit()
    changed_name = settings.model_copy(update={"admin_full_name": "Yeni Ad"})
    result = run_seed(db_session, changed_name, fixed_clock)
    assert result.updated == {"besin": 1, "met": 1, "kullanıcı": 1}
    assert food.kcal_per_100g == Decimal("130")
    assert met.met == Decimal("8.0")


def test_as05_admin_parolasi_degisirse_ozet_guncellenir(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    run_seed(db_session, settings, fixed_clock)
    new_settings = settings.model_copy(update={"admin_password": SecretStr("Yeni-Test-2026")})
    result = run_seed(db_session, new_settings, fixed_clock)
    assert result.updated == {"kullanıcı": 1}


def test_stp7_demo_veri_onayli_bekleyen_reddedilmis_uzman_icerir(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    run_seed(db_session, settings, fixed_clock, demo=True)
    statuses = list(db_session.scalars(select(ExpertApplication.status)))
    assert statuses.count(ApplicationStatus.APPROVED) == 3
    assert statuses.count(ApplicationStatus.PENDING) == 1
    assert statuses.count(ApplicationStatus.REJECTED) == 1
    emails = list(db_session.scalars(select(User.email)))
    assert all(email.endswith("@ornek.com") for email in emails)  # gerçek kişi verisi yok
    fees = list(db_session.scalars(select(ExpertProfile.monthly_fee)))
    assert all(isinstance(fee, Decimal) for fee in fees)


def test_fr11_fr12_demo_abonelikler_ve_dolu_kontenjan(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    """M5 demo: demo.diyetisyen2 20/20 (AC-08.2), demo.kullanici1'in diyetisyen ve koç
    aboneliği (AC-08.4), demo.diyetisyen1'in iki danışanı; ücret başlangıç ücretidir (V-26)."""
    from fitdenge.models import Room, Subscription, SubscriptionStatus
    from fitdenge.services.subscriptions import approved_experts

    result = run_seed(db_session, settings, fixed_clock, demo=True)
    assert result.created["abonelik"] == 24
    cards = {c.user.email: c for c in approved_experts(db_session, None)}
    assert (
        cards["demo.diyetisyen2@ornek.com"].active_clients,
        cards["demo.diyetisyen2@ornek.com"].is_full,
    ) == (20, True)
    assert cards["demo.diyetisyen1@ornek.com"].active_clients == 2
    assert cards["demo.koc1@ornek.com"].active_clients == 1
    subscriptions = list(db_session.scalars(select(Subscription)))
    statuses = [s.status for s in subscriptions]
    assert statuses.count(SubscriptionStatus.ACTIVE) == 23
    assert statuses.count(SubscriptionStatus.EXPIRED) == 1  # M6 salt okunur oda (V-41)
    assert all(s.ends_at - s.started_at == timedelta(days=30) for s in subscriptions)
    assert db_session.scalar(select(func.count()).select_from(Room)) == 24
    fees = {s.monthly_fee for s in subscriptions if s.expert_role == UserRole.COACH}
    assert fees == {Decimal("600.00")}


def test_fr13_fr16_demo_oda_program_mesaj_ve_salt_okunur_oda(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    """M6 demo: aktif odada 7 günlük program, dünün uyumu %67, bugünün ilk maddesi işaretli,
    mesajlar, günlük özet kartı ve yanıtı; EXPIRED odada iki mesaj. Tekrar çalıştırmada
    çoğalmaz."""
    from fitdenge.models import DailySummaryCard, Message, Program, ProgramItem
    from fitdenge.services.rooms import adherence

    result = run_seed(db_session, settings, fixed_clock, demo=True)
    assert {k: result.created[k] for k in ("program", "mesaj", "özet kartı")} == {
        "program": 1,
        "mesaj": 2,
        "özet kartı": 1,
    }
    [program] = db_session.scalars(select(Program))
    yesterday, today = T0.date() - timedelta(days=1), T0.date()
    assert (program.start_date, program.end_date) == (yesterday, yesterday + timedelta(days=6))
    items = list(db_session.scalars(select(ProgramItem).order_by(ProgramItem.id)))
    assert len(items) == 21
    assert adherence([i for i in items if i.item_date == yesterday]) == 67
    assert adherence([i for i in items if i.item_date == today]) == 33
    assert all(i.status_updated_at is None or i.status_updated_at <= T0 for i in items)
    counts = (
        db_session.scalar(select(func.count()).select_from(Message)),
        db_session.scalar(select(func.count()).select_from(DailySummaryCard)),
    )
    assert counts == (6, 1)
    run_seed(db_session, settings, fixed_clock, demo=True)
    assert (
        db_session.scalar(select(func.count()).select_from(Message)),
        db_session.scalar(select(func.count()).select_from(DailySummaryCard)),
        db_session.scalar(select(func.count()).select_from(ProgramItem)),
    ) == (6, 1, 21)


@pytest.mark.parametrize("hour", [10, 14, 23])
def test_v40_demo_karti_kendi_gununde_gonderilmis(
    db_session: Session, settings: Settings, hour: int
) -> None:
    """V-40 (PR #13 notu 6): demo kartı "Günlük özet – <gün>" o gün içinde gönderilmiş görünür
    (API yalnızca bugünün özetini kabul eder); seed hangi saatte çalışırsa çalışsın kart abonelik
    başlangıcından sonra, uzmanın yanıtı karttan sonra ve şimdiden önce."""
    from fitdenge.core.clock import local_date
    from fitdenge.models import DailySummaryCard, Message

    now = T0.replace(hour=hour, minute=59)
    run_seed(db_session, settings, FixedClock(now), demo=True)
    [card] = db_session.scalars(select(DailySummaryCard))
    [reply] = db_session.scalars(select(Message).where(Message.reply_to_card_id == card.id))
    assert local_date(card.created_at) == card.summary_date == (now - timedelta(days=1)).date()
    assert now - timedelta(days=1) <= card.created_at < reply.created_at <= now


def test_fr10_demo_basvurularinin_her_birinde_acilabilir_belge_var(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    """BR-09, FR-10: demo başvurusu 1 belgeyle (geçerli küçük PDF) seed edilir; tekrar çalışınca
    belge çoğalmaz."""
    from fitdenge.models import ApplicationDocument
    from fitdenge.services.experts import DocumentStore

    run_seed(db_session, settings, fixed_clock, demo=True)
    run_seed(db_session, settings, fixed_clock, demo=True)
    applications = list(db_session.scalars(select(ExpertApplication)))
    documents = list(db_session.scalars(select(ApplicationDocument)))
    assert len(documents) == len(applications) == 5
    assert {d.application_id for d in documents} == {a.id for a in applications}
    store = DocumentStore(settings.upload_dir)
    for document in documents:
        assert document.content_type == "application/pdf"
        data = store.resolve(document.stored_path).read_bytes()
        assert data.startswith(b"%PDF-") and len(data) == document.size_bytes


@pytest.mark.parametrize(
    ("update", "demo"),
    [
        ({"admin_email": None}, False),
        ({"admin_password": None}, False),
        ({"demo_password": None}, True),
    ],
)
def test_stp7_parola_envde_yoksa_seed_durur(
    db_session: Session, settings: Settings, fixed_clock: FixedClock, update: dict, demo: bool
) -> None:
    with pytest.raises(SeedError):
        run_seed(db_session, settings.model_copy(update=update), fixed_clock, demo=demo)


def test_co02_sema_yoksa_seed_migration_ister(settings: Settings, tmp_path) -> None:
    engine = create_db_engine(sqlite_url(tmp_path / "bos.db"))
    try:
        with create_session_factory(engine)() as session, pytest.raises(SeedError):
            run_seed(session, settings, FixedClock(T0))
    finally:
        engine.dispose()


def test_as02_seed_komutu_calisir(
    engine, settings: Settings, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    monkeypatch.setattr(seed_run, "get_settings", lambda: settings)
    assert seed_run.main([]) == 0
    assert "Eklenen" in capsys.readouterr().out
    monkeypatch.setattr(
        seed_run, "get_settings", lambda: settings.model_copy(update={"admin_email": None})
    )
    assert seed_run.main([]) == 1
    assert "ADMIN_EMAIL" in capsys.readouterr().out


def test_fr17_fr19_demo_topluluk_verisi(
    db_session: Session, settings: Settings, fixed_clock: FixedClock
) -> None:
    """M7 demo (NFR-07, UAT): 24 gönderi (20'den fazla, V-43), biri görselli (geçerli PNG dosyası),
    biri kartlı (V-47); beğeni, yorum ve takip; yalnızca topluluk üyeleri (V-46). Tekrar
    çalıştırmada çoğalmaz."""
    from pathlib import Path

    from fitdenge.models import Comment, Follow, Like, Post
    from fitdenge.services.community import is_member

    result = run_seed(db_session, settings, fixed_clock, demo=True)
    assert {k: result.created[k] for k in ("gönderi", "beğeni", "yorum", "takip")} == {
        "gönderi": 24,
        "beğeni": 9,
        "yorum": 5,
        "takip": 3,
    }
    posts = list(db_session.scalars(select(Post).order_by(Post.id.desc())))
    assert len(posts) == 24
    newest = posts[0]
    assert newest.created_at == T0 and all(p.created_at <= T0 for p in posts)
    stored = Path(settings.upload_dir) / "posts" / str(newest.image_path)
    assert stored.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    [card] = [p for p in posts if p.progress_date is not None]
    assert (card.progress_date, card.progress_water_ml) == (T0.date(), 2000)
    authors = {db_session.get_one(User, p.author_id) for p in posts}
    assert all(is_member(db_session, user) for user in authors)
    comments = list(db_session.scalars(select(Comment)))
    assert all(c.created_at <= T0 for c in comments)
    run_seed(db_session, settings, fixed_clock, demo=True)
    assert [
        db_session.scalar(select(func.count()).select_from(m))
        for m in (Post, Like, Comment, Follow)
    ] == [24, 9, 5, 3]

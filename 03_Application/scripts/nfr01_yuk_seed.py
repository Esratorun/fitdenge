"""NFR-01 yük seed'i – TC-N-01, STP §11 "NFR-01 yük verisi", V-35, V-52, V-54.

Yalnızca ``olcum_ortami`` ile kurulan GEÇİCİ ölçüm veritabanına yazar (demo veritabanı değişmez).
Normal seed (285 besin – V-54, MET, admin) üzerine eklenenler:

* 50 onaylı uzman (25 Diyetisyen, 25 Spor Koçu; APPROVED başvuru, profil, ücret) – FR-11,
* 20 yük kullanıcısı (``yuk.kullanici01..20@ornek.com``, rol Kullanıcı),
* 1000 gönderi (yük kullanıcıları ve uzmanlar arasında dağıtılmış, son 30 güne yayılmış) – FR-17,
* her yük kullanıcısı 10 topluluk üyesini takip eder ("Takip Ettiklerim" filtresi dolu) – FR-18,
* her yük kullanıcısının ayrı bir uzmanla ACTIVE aboneliği ve odası, odada 6 mesaj (V-35 yoklaması,
  V-52) – FR-12, FR-13.

Rastgelelik sabit tohumla (``random.Random(2026)``) – her koşuda aynı veri.
Tüm kullanıcıların parolası çağırana verilen tek kullanımlık paroladır (bcrypt bir kez hesaplanır).
"""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from fitdenge.core.security import hash_password
from fitdenge.models import (
    ApplicationStatus,
    ExpertApplication,
    ExpertProfile,
    Follow,
    Food,
    Message,
    Post,
    Subscription,
    SubscriptionStatus,
    User,
    UserRole,
)
from fitdenge.services.subscriptions import DURATION, create_room

UZMAN_SAYISI = 50
KULLANICI_SAYISI = 20
GONDERI_SAYISI = 1000
TAKIP_SAYISI = 10
ODA_MESAJ_SAYISI = 6
TOHUM = 2026

_BIO = (
    "Bu bir yük testi uzman profilidir; gerçek bir kişiye ait değildir ve yalnızca "
    "NFR-01 ölçümü için oluşturulmuştur."
)
_METINLER = (
    "Bugün 8 bardak su hedefimi tamamladım.",
    "Akşam yürüyüşü 45 dakika sürdü, hava güzeldi.",
    "Kahvaltıda yulaf ve meyve; öğlene kadar tok kaldım.",
    "Haftalık hedef: her gün en az 30 dakika hareket.",
    "Sebze ağırlıklı bir öğle yemeği denedim.",
    "Antrenman sonrası esneme hareketlerini unutmayın.",
)


def kullanici_epostasi(sira: int) -> str:
    """Yük kullanıcısının e-postası (1..20)."""
    return f"yuk.kullanici{sira:02d}@ornek.com"


def _kisi(email: str, ad: str, rol: UserRole, parola_ozeti: str, now: datetime) -> User:
    return User(
        email=email,
        password_hash=parola_ozeti,
        full_name=ad,
        role=rol,
        birth_date=date(1990, 5, 5),
        height_cm=170,
        weight_kg=Decimal("70.0"),
        kvkk_consent_at=now,
        created_at=now,
    )


def _uzmanlar(session: Session, admin_id: int, ozet: str, now: datetime) -> list[User]:
    uzmanlar = []
    for sira in range(1, UZMAN_SAYISI + 1):
        rol = UserRole.DIETITIAN if sira % 2 else UserRole.COACH
        user = _kisi(f"yuk.uzman{sira:02d}@ornek.com", f"Yük Uzman {sira:02d}", rol, ozet, now)
        session.add(user)
        session.flush()
        session.add(
            ExpertProfile(
                user_id=user.id,
                specialty_description=f"Alan {sira:02d}",
                bio=_BIO,
                monthly_fee=Decimal(500 + 10 * sira),
            )
        )
        session.add(
            ExpertApplication(
                user_id=user.id,
                status=ApplicationStatus.APPROVED,
                submitted_at=now - timedelta(days=5),
                decided_at=now - timedelta(days=4),
                decided_by_id=admin_id,
            )
        )
        uzmanlar.append(user)
    return uzmanlar


def _abonelik_ve_oda(session: Session, kullanici: User, uzman: User, now: datetime) -> None:
    started = now - timedelta(days=2)
    abonelik = Subscription(
        client_id=kullanici.id,
        expert_id=uzman.id,
        expert_role=uzman.role,
        status=SubscriptionStatus.ACTIVE,
        monthly_fee=Decimal("600.00"),
        started_at=started,
        ends_at=started + DURATION,
    )
    session.add(abonelik)
    session.flush()
    oda = create_room(session, abonelik, started)
    for sira in range(ODA_MESAJ_SAYISI):
        gonderen = kullanici if sira % 2 else uzman
        session.add(
            Message(
                room_id=oda.id,
                sender_id=gonderen.id,
                body=f"Yük mesajı {sira + 1}",
                created_at=started + timedelta(hours=sira + 1),
            )
        )


def yuk_verisi_yukle(session: Session, parola: str, now: datetime) -> dict[str, int]:
    """Yük verisini ekler, commit eder ve tablolardaki gerçek sayıları döner."""
    rng = random.Random(TOHUM)
    ozet = hash_password(parola)
    admin_id = session.scalars(select(User.id).where(User.role == UserRole.ADMIN)).first()
    uzmanlar = _uzmanlar(session, admin_id, ozet, now)
    kullanicilar = []
    for sira in range(1, KULLANICI_SAYISI + 1):
        user = _kisi(
            kullanici_epostasi(sira), f"Yük Kullanıcı {sira:02d}", UserRole.USER, ozet, now
        )
        session.add(user)
        kullanicilar.append(user)
    session.flush()
    uyeler = kullanicilar + uzmanlar
    for sira in range(GONDERI_SAYISI):
        session.add(
            Post(
                author_id=rng.choice(uyeler).id,
                body=f"{rng.choice(_METINLER)} #{sira + 1}",
                created_at=now - timedelta(minutes=43 * (GONDERI_SAYISI - sira)),
            )
        )
    for kullanici in kullanicilar:
        adaylar = [u for u in uyeler if u.id != kullanici.id]
        for hedef in rng.sample(adaylar, TAKIP_SAYISI):
            session.add(Follow(follower_id=kullanici.id, followee_id=hedef.id, created_at=now))
    for kullanici, uzman in zip(kullanicilar, uzmanlar, strict=False):
        _abonelik_ve_oda(session, kullanici, uzman, now)
    session.commit()
    return sayimlar(session)


def sayimlar(session: Session) -> dict[str, int]:
    """Rapor için gerçek tablo sayıları."""
    onayli = (
        select(func.count())
        .select_from(ExpertApplication)
        .where(ExpertApplication.status == ApplicationStatus.APPROVED)
    )
    return {
        "gonderi": session.scalar(select(func.count()).select_from(Post)),
        "onayli_uzman": session.scalar(onayli),
        "besin": session.scalar(select(func.count()).select_from(Food)),
        "yuk_kullanicisi": session.scalar(
            select(func.count()).select_from(User).where(User.email.like("yuk.kullanici%"))
        ),
        "takip": session.scalar(select(func.count()).select_from(Follow)),
        "aktif_abonelik": session.scalar(
            select(func.count())
            .select_from(Subscription)
            .where(Subscription.status == SubscriptionStatus.ACTIVE)
        ),
        "mesaj": session.scalar(select(func.count()).select_from(Message)),
    }

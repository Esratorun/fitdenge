"""M5 istek ve yanıt gövdeleri – FR-11, FR-12, BR-04, BR-06, V-02, V-15, V-31, V-33.

Alan adları camelCase'dir; fazladan alan 400 ile reddedilir (NFR-06). Para alanları JSON'da
metindir ("750.00"; Decimal, V-28). Zamanlar Europe/Istanbul ofsetiyle döner (V-08).
"""

from datetime import date
from decimal import Decimal
from enum import StrEnum

from fitdenge.api.expert_schemas import IstanbulDateTime
from fitdenge.api.nutrition_schemas import Out
from fitdenge.models import SubscriptionStatus, UserRole
from fitdenge.services.registration import ApiModel
from fitdenge.services.subscriptions import CAPACITY, ExpertCard, SubscriptionView


class ExpertType(StrEnum):
    """FR-11 filtresi: uzman türü (V-15)."""

    DIETITIAN = "DIETITIAN"
    COACH = "COACH"


class ExpertCardOut(Out):
    """FR-11: ad, uzman türü, uzmanlık açıklaması, özgeçmiş, aylık ücret ve kontenjan durumu
    (V-33: "12/20 aktif danışan"; 20'de ``isFull`` ve "Kontenjan dolu", AC-08.2). Listede yalnızca
    onaylı uzman bulunduğu için ``approvedBadge`` her zaman doğrudur ("Onaylı Uzman", FR-10)."""

    id: int
    full_name: str
    role: UserRole
    specialty_description: str
    bio: str
    monthly_fee: Decimal
    active_clients: int
    capacity: int
    is_full: bool
    approved_badge: bool


class ExpertListOut(Out):
    experts: list[ExpertCardOut]


def expert_card_out(card: ExpertCard) -> ExpertCardOut:
    return ExpertCardOut(
        id=card.user.id,
        full_name=card.user.full_name,
        role=card.user.role,
        specialty_description=card.profile.specialty_description,
        bio=card.profile.bio,
        monthly_fee=card.profile.monthly_fee,
        active_clients=card.active_clients,
        capacity=CAPACITY,
        is_full=card.is_full,
        approved_badge=True,
    )


class SubscriptionCreate(ApiModel):
    """FR-12: simüle ödeme onayında gönderilen uzman (UC-04 adım 4)."""

    expert_id: int


class PartyOut(Out):
    id: int
    full_name: str
    role: UserRole


class SubscriptionOut(Out):
    """Aboneliklerim satırı / oda özeti (V-31): durum, tarihler, ödenen ücret, iade.

    ``monthlyFee`` başlangıçtaki ücrettir (FR-12, RR-08); ``refundAmount`` yalnızca iptalde
    (BR-06). ``readOnly``: ACTIVE değilse oda salt okunur (BR-05).
    """

    id: int
    status: SubscriptionStatus
    expert: PartyOut
    client: PartyOut
    monthly_fee: Decimal
    started_at: IstanbulDateTime
    ends_at: IstanbulDateTime
    cancelled_at: IstanbulDateTime | None
    refund_amount: Decimal | None
    room_id: int | None
    read_only: bool


class SubscriptionListOut(Out):
    subscriptions: list[SubscriptionOut]


def _party(user: object) -> PartyOut:
    return PartyOut.model_validate(user, from_attributes=True)


def subscription_out(view: SubscriptionView) -> SubscriptionOut:
    s = view.subscription
    return SubscriptionOut(
        id=s.id,
        status=s.status,
        expert=_party(view.expert),
        client=_party(view.client),
        monthly_fee=s.monthly_fee,
        started_at=s.started_at,
        ends_at=s.ends_at,
        cancelled_at=s.cancelled_at,
        refund_amount=s.refund_amount,
        room_id=view.room.id if view.room is not None else None,
        read_only=s.status != SubscriptionStatus.ACTIVE,
    )


class RoomOut(Out):
    """V-31 oda özeti; M6: ``viewerRole`` (CLIENT / EXPERT) arayüzün hangi bölümleri
    göstereceğini, ``today`` (Europe/Istanbul) BR-08 ve V-36 sınırlarını, ``subscriptionEndDate``
    V-36 program bitiş sınırını verir. ``notice`` yalnızca salt okunur odada doludur
    (BR-05, V-41, AC-09.4)."""

    id: int
    subscription: SubscriptionOut
    notice: str | None
    viewer_role: str
    today: date
    subscription_end_date: date

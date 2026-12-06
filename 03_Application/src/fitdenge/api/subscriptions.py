"""Uzman listesi ve abonelik uç noktaları – FR-11, FR-12, BR-02..BR-06, NFR-05, NFR-08, UC-04,
SRS 6.1, 6.3, V-30, V-31, V-32.

* ``GET /experts?type=DIETITIAN|COACH``: onaylı uzmanlar (BR-02), uzman türü filtresi (V-15).
* ``GET /experts/{id}``: uzman profili (UC-04 adım 3); onaylı değilse 404 (SRS 6.1 K1).
* ``POST /subscriptions``: simüle ödeme onayı (UC-04 adım 4-6); SRS 6.1 K1-K5; 201'de abonelik ve
  oda kimliği (UC-04 adım 7: odaya yönlendirme).
* ``GET /me/subscriptions``: Aboneliklerim.
* ``POST /subscriptions/{id}/cancel``: BR-06 iptal; ACTIVE değilse 409 (AC-10.3).
* ``GET /rooms/{id}``: oda özeti (V-31); yalnızca aboneliğin iki tarafı, diğerleri 403.

V-32: uzman listesi, profil, abone olma, Aboneliklerim ve iptal yalnızca Kullanıcı (danışan)
rolüne açıktır (SRS 2.2, UC-04 aktörü); diğer roller 403, oturumsuz 401 (NFR-05).
V-30: her uç nokta abonelik verisini okumadan önce süresi dolanları EXPIRED yapar.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from fitdenge.api.deps import current_user, require_role
from fitdenge.api.subscription_schemas import (
    ExpertCardOut,
    ExpertListOut,
    ExpertType,
    RoomOut,
    SubscriptionCreate,
    SubscriptionListOut,
    SubscriptionOut,
    expert_card_out,
    subscription_out,
)
from fitdenge.core.clock import Clock, get_clock
from fitdenge.db import get_db
from fitdenge.models import SubscriptionStatus, User, UserRole
from fitdenge.services.subscriptions import (
    approved_expert,
    approved_experts,
    cancel,
    expire_and_commit,
    room_view,
    subscribe,
    subscriptions_of,
    view_of,
)

router = APIRouter(tags=["abonelik"])

require_client = require_role(UserRole.USER)

# V-31: M6'ya kadar oda özeti; içerik FR-13..FR-16 ile M6'da gelir.
ROOM_NOTICE_ACTIVE = "Mesajlaşma ve program bir sonraki sürümde eklenecek."
ROOM_NOTICE = {
    SubscriptionStatus.ACTIVE: ROOM_NOTICE_ACTIVE,
    SubscriptionStatus.CANCELLED: "Abonelik iptal edildi; oda salt okunur.",
    SubscriptionStatus.EXPIRED: "Abonelik sona erdi; oda salt okunur.",
}


@router.get("/experts")
def list_experts(
    expert_type: ExpertType | None = Query(default=None, alias="type"),
    user: User = Depends(require_client),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ExpertListOut:
    """FR-11: onaylı uzmanlar; ``type`` ile uzman türüne göre filtre (V-15)."""
    expire_and_commit(db, clock.now())
    role = UserRole(expert_type) if expert_type is not None else None
    return ExpertListOut(experts=[expert_card_out(c) for c in approved_experts(db, role)])


@router.get("/experts/{expert_id}")
def get_expert(
    expert_id: int,
    user: User = Depends(require_client),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ExpertCardOut:
    """UC-04 adım 3: profil, ücret ve kontenjan; onaylı değilse 404 (BR-02)."""
    expire_and_commit(db, clock.now())
    return expert_card_out(approved_expert(db, expert_id))


@router.post("/subscriptions", status_code=status.HTTP_201_CREATED)
def create_subscription(
    data: SubscriptionCreate,
    user: User = Depends(require_client),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> SubscriptionOut:
    """FR-12, UC-04: ACTIVE abonelik + özel oda tek işlemde (NFR-08)."""
    subscription, _room = subscribe(db, user, data.expert_id, clock.now())
    return subscription_out(view_of(db, subscription))


@router.get("/me/subscriptions")
def my_subscriptions(
    user: User = Depends(require_client),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> SubscriptionListOut:
    """Aboneliklerim: durum, başlangıç/bitiş, ödenen ücret ve iade (BR-06)."""
    expire_and_commit(db, clock.now())
    return SubscriptionListOut(
        subscriptions=[subscription_out(v) for v in subscriptions_of(db, user)]
    )


@router.post("/subscriptions/{subscription_id}/cancel")
def cancel_subscription(
    subscription_id: int,
    user: User = Depends(require_client),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> SubscriptionOut:
    """BR-06: ilk 72 saatte %100, sonra %0 iade; ACTIVE değilse 409 (AC-10.3)."""
    return subscription_out(view_of(db, cancel(db, user, subscription_id, clock.now())))


@router.get("/rooms/{room_id}")
def get_room(
    room_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> RoomOut:
    """V-31: oda özeti; yalnızca aboneliğin danışanı ve uzmanı (NFR-05, AC-09.5)."""
    expire_and_commit(db, clock.now())
    view = room_view(db, user, room_id)
    return RoomOut(
        id=room_id,
        subscription=subscription_out(view),
        notice=ROOM_NOTICE[view.subscription.status],
    )

"""Profil – FR-01 (boy ve kilo güncelleme), NFR-05, NFR-06.

``GET /me`` ve ``PUT /me`` yalnızca oturumdaki kullanıcının kendi kaydına erişir; uç
noktada kullanıcı kimliği (ID) parametresi yoktur, gövdede fazladan alan (ör. ``id``,
``email``, ``role``) 400 ile reddedilir (NFR-06).

Profildeki kilo değişikliği geçmiş egzersiz kayıtlarını değiştirmez; egzersiz kaydı
kayıt anındaki kiloyu kendisi saklar (FR-07, M3).
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from fitdenge.api.deps import current_user, require_role
from fitdenge.api.schemas import MeResponse, ProfileUpdate, me_response
from fitdenge.db import get_db
from fitdenge.models import User, UserRole

router = APIRouter(tags=["profil"])

# FR-01 "Kullanıcı boy ve kilosunu profilinden güncelleyebilmelidir": kayıt formuyla
# oluşan roller. Admin'in profil alanı yoktur (AS-05) ve güncelleyemez (403).
PROFILE_ROLES = (UserRole.USER, UserRole.DIETITIAN, UserRole.COACH)


@router.get("/me")
def get_me(user: User = Depends(current_user), db: Session = Depends(get_db)) -> MeResponse:
    """Oturumdaki kullanıcının profili ve UI-02 hedef sayfası."""
    return me_response(db, user)


@router.put("/me")
def update_me(
    data: ProfileUpdate,
    user: User = Depends(require_role(*PROFILE_ROLES)),
    db: Session = Depends(get_db),
) -> MeResponse:
    """FR-01: boy ve kilo güncellenir (V-13 sınırları)."""
    user.height_cm = data.height_cm
    user.weight_kg = data.weight_kg
    db.commit()
    return me_response(db, user)

"""Admin kullanıcı yönetimi uç noktaları – FR-20, NFR-05, NFR-06, V-49, V-50.

* ``GET /admin/users?q=&role=&status=&before=``: arama, filtre, sayfa başına 20 (V-43 kalıbı).
* ``GET /admin/users/{id}``: düzenleme formu için ayrıntı.
* ``POST /admin/users``: hesap ekle (V-49; kayıt kuralları, uzman doğrudan APPROVED).
* ``PUT /admin/users/{id}``: rol ve şifre dışındaki alanları güncelle (fieldErrors).
* ``PUT /admin/users/{id}/password``: yeni şifre ata (V-50; yanıt gövdesiz, şifre dönmez).
* ``DELETE /admin/users/{id}``: pasife al (V-50); aktif abonelik veya kendi hesabı 409.

Tüm uç noktalar yalnızca admin'e açıktır: oturumsuz 401, diğer roller 403 (NFR-05).
"""

from typing import Any

from fastapi import APIRouter, Body, Depends, Query, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session

from fitdenge.api.admin import require_admin
from fitdenge.api.admin_user_schemas import (
    AccountStatus,
    ManagedRole,
    ManagedUserDetailOut,
    ManagedUserOut,
    UserListOut,
)
from fitdenge.api.experts import profile_out
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.db import get_db
from fitdenge.models import User, UserRole
from fitdenge.services.admin_users import (
    SEARCH_MAX,
    ManagedUser,
    PasswordReset,
    UserFilter,
    create_account,
    deactivate,
    list_users,
    managed_user,
    reset_password,
    update_account,
    view,
)

router = APIRouter(prefix="/admin/users", tags=["admin"])


def item_out(item: ManagedUser) -> ManagedUserOut:
    user = item.user
    return ManagedUserOut(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        active=user.is_active,
        application_status=item.application_status,
        created_at=user.created_at,
    )


def detail_out(item: ManagedUser) -> ManagedUserDetailOut:
    user = item.user
    return ManagedUserDetailOut(
        **item_out(item).model_dump(),
        birth_date=user.birth_date,
        height_cm=user.height_cm,
        weight_kg=user.weight_kg,
        profile=profile_out(item.profile),
    )


@router.get("")
def list_accounts(
    q: str | None = Query(default=None, max_length=SEARCH_MAX),
    role: ManagedRole | None = None,
    account_status: AccountStatus | None = Query(default=None, alias="status"),
    before: int | None = Query(default=None, ge=1),
    _admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> UserListOut:
    """FR-20: ad / e-posta araması, rol ve durum filtresi; en yeni üstte 20 hesap."""
    filters = UserFilter(
        q=q,
        role=UserRole(role) if role is not None else None,
        active=None if account_status is None else account_status == AccountStatus.ACTIVE,
        before=before,
    )
    items, next_before = list_users(db, filters)
    return UserListOut(users=[item_out(i) for i in items], next_before=next_before)


@router.get("/{user_id}")
def get_account(
    user_id: int, _admin: User = Depends(require_admin), db: Session = Depends(get_db)
) -> ManagedUserDetailOut:
    """FR-20: düzenleme formu; admin hesabı veya olmayan kimlik 404."""
    return detail_out(view(db, managed_user(db, user_id)))


@router.post("", status_code=status.HTTP_201_CREATED)
async def create(
    payload: Any = Body(default=None),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ManagedUserDetailOut:
    """FR-20, V-49: kayıt kurallarıyla hesap (400 fieldErrors, kayıtlı e-posta 409)."""

    def run() -> ManagedUserDetailOut:  # bcrypt olay döngüsünü bloklamasın
        user = create_account(db, admin, payload, today=today(clock), now=clock.now())
        return detail_out(view(db, user))

    return await run_in_threadpool(run)


@router.put("/{user_id}")
def update(
    user_id: int,
    payload: Any = Body(default=None),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ManagedUserDetailOut:
    """FR-20: rol ve şifre dışındaki alanlar; fazladan alan (ör. ``role``) 400 (NFR-06)."""
    user = update_account(db, admin, user_id, payload, today=today(clock))
    return detail_out(view(db, user))


@router.put("/{user_id}/password", status_code=status.HTTP_204_NO_CONTENT)
def set_password(
    user_id: int,
    data: PasswordReset,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> None:
    """V-50: yeni şifre atanır; şifre yanıtta dönmez, kişinin oturumları kapanır."""
    reset_password(db, admin, user_id, data)


@router.delete("/{user_id}")
def delete_account(
    user_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> ManagedUserOut:
    """V-50: Sil = pasife al. Aktif abonelik 409 ACTIVE_SUBSCRIPTION, kendi hesabı 409."""
    user = deactivate(db, admin, user_id, now=clock.now())
    return item_out(view(db, user))

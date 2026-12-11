"""FR-20 admin kullanıcı yönetimi yanıt gövdeleri – NFR-04, NFR-06, V-49, V-50.

Alan adları camelCase'dir (UI-04). Şifre ve şifre özeti hiçbir yanıtta yer almaz (V-50).
Zamanlar Europe/Istanbul ofsetiyle döner (V-08); aylık ücret ve kilo metin olarak (Decimal).
"""

import enum
from datetime import date
from decimal import Decimal

from fitdenge.api.expert_schemas import ExpertProfileOut, IstanbulDateTime
from fitdenge.api.nutrition_schemas import Out
from fitdenge.models import ApplicationStatus, UserRole


class ManagedRole(enum.StrEnum):
    """FR-20 liste filtresi: yalnızca yönetilen üç rol (ADMIN 400)."""

    USER = "USER"
    DIETITIAN = "DIETITIAN"
    COACH = "COACH"


class AccountStatus(enum.StrEnum):
    """FR-20 liste filtresi: aktif / pasif (V-50)."""

    ACTIVE = "ACTIVE"
    PASSIVE = "PASSIVE"


class ManagedUserOut(Out):
    """Liste satırı: ad, e-posta, rol, durum, uzmanda son başvuru durumu, kayıt tarihi."""

    id: int
    full_name: str
    email: str
    role: UserRole
    active: bool
    application_status: ApplicationStatus | None
    created_at: IstanbulDateTime


class ManagedUserDetailOut(ManagedUserOut):
    """Düzenleme formu: kayıt alanları ve uzman profili (uzman değilse null)."""

    birth_date: date | None
    height_cm: int | None
    weight_kg: Decimal | None
    profile: ExpertProfileOut | None


class UserListOut(Out):
    """V-43 kalıbı: ``nextBefore`` sonraki sayfanın imleci; son sayfada null."""

    users: list[ManagedUserOut]
    next_before: int | None

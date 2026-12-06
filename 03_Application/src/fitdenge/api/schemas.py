"""M1 istek ve yanıt gövdeleri – FR-01, FR-02, UI-02, NFR-06.

Alan adları camelCase'dir; ``fieldErrors`` anahtarları ve arayüzdeki form alanlarının
``name`` nitelikleri aynı adları kullanır (UI-04). Kilo JSON'da metin olarak döner
("70.5"): Decimal değer kayan noktaya çevrilmez (BR-12, V-13).
"""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from sqlalchemy.orm import Session

from fitdenge.models import User, UserRole
from fitdenge.services.auth import home_path, is_approved_expert
from fitdenge.services.registration import ApiModel, HeightCm, WeightKg


class LoginData(ApiModel):
    """FR-02 giriş gövdesi. Biçim denetimi yapılmaz; yanlış bilgi genel 401 alır (AC-01.4)."""

    email: str = Field(min_length=1, max_length=320)
    password: str = Field(min_length=1, max_length=1024)


class ProfileUpdate(ApiModel):
    """FR-01: kullanıcı profilinden boy ve kilosunu günceller (V-13 kuralları)."""

    height_cm: HeightCm
    weight_kg: WeightKg


class MeResponse(BaseModel):
    """Oturumdaki kullanıcının profili, UI-02 hedef sayfası (``homePath``) ve onaylı uzman
    rozeti (``approvedExpert``, FR-10)."""

    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_name=True, serialize_by_alias=True
    )

    id: int
    full_name: str
    email: str
    role: UserRole
    birth_date: date | None
    height_cm: int | None
    weight_kg: Decimal | None
    home_path: str
    # FR-10, AC-07.1: "Onaylı Uzman" rozeti (BR-02: rol uzman ve son başvuru APPROVED).
    approved_expert: bool


def me_response(session: Session, user: User) -> MeResponse:
    """Kullanıcı kaydından yanıt gövdesi."""
    return MeResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        birth_date=user.birth_date,
        height_cm=user.height_cm,
        weight_kg=user.weight_kg,
        home_path=home_path(session, user),
        approved_expert=is_approved_expert(session, user),
    )

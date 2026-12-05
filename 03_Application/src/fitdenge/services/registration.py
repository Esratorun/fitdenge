"""Ortak kayıt kuralları – FR-01, BR-01, NFR-04, NFR-06, V-06, V-13, V-16.

Kullanıcı kaydı (M1) ve uzman kaydı (M4, FR-09) aynı kuralları bu modülden kullanır
(V-06: 18 yaş ve KVKK açık rızası uzmanlar için de geçerlidir):

* ``RegistrationData``: FR-01 alanları ve doğrulayıcıları. M4 uzman alanlarını bu
  modelden türeterek ekler.
* ``validate_registration``: gövdeyi doğrular; BR-01 için "bugün" saat (clock)
  bağımlılığından gelen Istanbul tarihidir (AS-05, TC-U-108). Tüm alan hataları tek
  seferde ``ValidationAppError`` (400, fieldErrors) olarak döner (NFR-06, UI-04).
* ``ensure_email_available`` ve ``create_user``: AC-01.2 (409, V-11) ve hesabın
  oluşturulması (NFR-04: yalnızca parola özeti saklanır).

Profil güncellemesi (``PUT /me``) boy ve kilo için aynı tipleri kullanır
(``HeightCm``, ``WeightKg``).
"""

import re
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    ValidationError,
    ValidationInfo,
    field_validator,
)
from pydantic.alias_generators import to_camel
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.core.decimal_type import ONE_DECIMAL
from fitdenge.core.errors import ConflictError, ValidationAppError, field_errors_from_validation
from fitdenge.core.security import hash_password
from fitdenge.models import User, UserRole

# AC'lerdeki mesajlar birebir (UI-04).
UNDERAGE_MESSAGE = "18 yaşından küçükler kayıt olamaz"  # AC-01.3
EMAIL_TAKEN_MESSAGE = "Bu e-posta zaten kayıtlı"  # AC-01.2

# AC'de metni olmayan mesajlar AC üslubunda Türkçe (V-07).
FULL_NAME_REQUIRED = "Ad soyad zorunludur"
FULL_NAME_TOO_LONG = "Ad soyad en fazla 100 karakter olabilir"
EMAIL_REQUIRED = "E-posta zorunludur"
EMAIL_INVALID = "Geçerli bir e-posta adresi girin"
PASSWORD_LENGTH = "Şifre 8-64 karakter olmalı"
PASSWORD_CHARACTERS = "Şifre en az bir harf ve bir rakam içermeli"
HEIGHT_RANGE = "Boy 100-250 cm arasında olmalı"
WEIGHT_RANGE = "Kilo 30-300 kg arasında olmalı"
WEIGHT_PLACES = "Kilo en fazla bir ondalık basamak içermeli"
ROLE_INVALID = "Rol Kullanıcı, Diyetisyen veya Spor Koçu olmalı"
KVKK_REQUIRED = (
    "KVKK aydınlatma metnini okuduğunuzu ve sağlık verilerinizin işlenmesine "
    "açık rıza verdiğinizi onaylamalısınız"
)

ADULT_AGE = 18  # BR-01
PASSWORD_MIN, PASSWORD_MAX = 8, 64  # FR-01
HEIGHT_MIN, HEIGHT_MAX = 100, 250  # FR-01, V-13 (tam sayı cm)
WEIGHT_MIN, WEIGHT_MAX = Decimal(30), Decimal(300)  # FR-01, V-13 (en fazla bir ondalık)
FULL_NAME_MAX = 100  # V-17: kırpıldıktan sonra 1–100; users.full_name sütunu (migration 0001)
EMAIL_MAX = 254  # users.email sütun uzunluğu (migration 0001)

# FR-01: kayıtla seçilebilen roller; ADMIN yalnızca seed ile oluşur (AS-05, TC-I-12).
REGISTRATION_ROLES = (UserRole.USER, UserRole.DIETITIAN, UserRole.COACH)

# Yerel kısım RFC 5322 "dot-atom" karakterleri; alan adı en az bir nokta ve harf uzantısı.
_EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
    r"@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)*"
    r"\.[A-Za-z]{2,}$"
)


def normalize_email(value: str) -> str:
    """E-postayı kırpıp küçük harfe çevirir (V-16)."""
    return value.strip().lower()


def check_email(value: str) -> str:
    """Normalize edilmiş, biçimi geçerli e-posta (FR-01, V-16)."""
    email = normalize_email(value)
    if not email:
        raise ValueError(EMAIL_REQUIRED)
    if len(email) > EMAIL_MAX or not _EMAIL_PATTERN.match(email):
        raise ValueError(EMAIL_INVALID)
    return email


def check_password(value: str) -> str:
    """FR-01: 8-64 karakter, en az bir harf ve bir rakam. Parola kırpılmaz."""
    if not PASSWORD_MIN <= len(value) <= PASSWORD_MAX:
        raise ValueError(PASSWORD_LENGTH)
    has_letter = any(char.isalpha() for char in value)
    has_digit = any(char.isdecimal() for char in value)
    if not (has_letter and has_digit):
        raise ValueError(PASSWORD_CHARACTERS)
    return value


def check_full_name(value: str) -> str:
    """FR-01, V-17: ad soyad kırpılır; kırpılmış hali 1–100 karakter olmalıdır."""
    name = value.strip()
    if not name:
        raise ValueError(FULL_NAME_REQUIRED)
    if len(name) > FULL_NAME_MAX:
        raise ValueError(FULL_NAME_TOO_LONG)
    return name


def check_height(value: int) -> int:
    """FR-01, V-13: boy 100-250 cm, tam sayı (tam sayı olmayan değeri tip reddeder)."""
    if not HEIGHT_MIN <= value <= HEIGHT_MAX:
        raise ValueError(HEIGHT_RANGE)
    return value


def check_weight(value: Decimal) -> Decimal:
    """FR-01, V-13: kilo 30-300 kg, en fazla bir ondalık basamak (Decimal, float yok)."""
    if not WEIGHT_MIN <= value <= WEIGHT_MAX:
        raise ValueError(WEIGHT_RANGE)
    rounded = value.quantize(ONE_DECIMAL)
    if rounded != value:
        raise ValueError(WEIGHT_PLACES)
    return rounded


def check_role(value: Any) -> UserRole:
    """FR-01 rolleri; ADMIN ve listede olmayan değerler reddedilir (TC-I-12)."""
    for role in REGISTRATION_ROLES:
        if value == role.value:
            return role
    raise ValueError(ROLE_INVALID)


def check_kvkk(value: bool) -> bool:
    """FR-01: KVKK aydınlatma ve açık rıza kutusu işaretli olmalı."""
    if value is not True:
        raise ValueError(KVKK_REQUIRED)
    return value


def age_on(birth_date: date, today: date) -> int:
    """``today`` tarihinde tamamlanmış yaş (yıl). Doğum günü bugünse yaş dolmuştur (BR-01).

    V-20: 29 Şubat doğumlu kişi, artık yıl olmayan yıllarda yaşını 1 Mart'ta doldurmuş sayılır
    (BR-01 temkinli yorum): (2, 28) < (2, 29) olduğu için 28 Şubat'ta doğum günü henüz gelmemiştir.
    """
    had_birthday = (today.month, today.day) >= (birth_date.month, birth_date.day)
    return today.year - birth_date.year - (0 if had_birthday else 1)


def is_adult(birth_date: date, today: date) -> bool:
    """BR-01: kayıt tarihinde 18 yaşını doldurmuş mu (TC-U-17..19)."""
    return age_on(birth_date, today) >= ADULT_AGE


def check_adult(birth_date: date, today: date) -> date:
    """BR-01, AC-01.3: 18 yaşını doldurmamış kişi kayıt olamaz."""
    if not is_adult(birth_date, today):
        raise ValueError(UNDERAGE_MESSAGE)
    return birth_date


HeightCm = Annotated[int, AfterValidator(check_height)]
WeightKg = Annotated[Decimal, AfterValidator(check_weight)]


class ApiModel(BaseModel):
    """API gövdeleri: alan adları camelCase (fieldErrors anahtarlarıyla aynı), fazladan
    alan kabul edilmez (NFR-06)."""

    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_name=False, validate_by_alias=True, extra="forbid"
    )


class RegistrationData(ApiModel):
    """FR-01 kayıt alanları. Doğrulama bağlamında ``today`` (Istanbul tarihi) zorunludur."""

    full_name: Annotated[str, AfterValidator(check_full_name)]
    email: Annotated[str, AfterValidator(check_email)]
    password: Annotated[str, AfterValidator(check_password)]
    birth_date: date
    height_cm: HeightCm
    weight_kg: WeightKg
    role: UserRole
    kvkk_consent: Annotated[bool, AfterValidator(check_kvkk)]

    # "plain": tip doğrulaması yerine yalnızca check_role çalışır (ADMIN reddedilir).
    @field_validator("role", mode="plain")
    @classmethod
    def _role(cls, value: Any) -> UserRole:
        return check_role(value)

    @field_validator("birth_date", mode="after")
    @classmethod
    def _adult(cls, value: date, info: ValidationInfo) -> date:
        context = info.context or {}
        return check_adult(value, context["today"])


def validate_registration[T: RegistrationData](
    payload: Any, *, today: date, model: type[T] = RegistrationData
) -> T:
    """Kayıt gövdesini doğrular; hatalar 400 + fieldErrors (NFR-06, UI-04)."""
    try:
        return model.model_validate(payload, context={"today": today})
    except ValidationError as exc:
        field_errors = field_errors_from_validation(list(exc.errors()))
        message = _single_message(field_errors)
        raise ValidationAppError(message, field_errors=field_errors) from None


def _single_message(field_errors: dict[str, str]) -> str | None:
    # Yalnızca BR-01 reddi varsa AC-01.3 mesajı genel mesaj olarak da gösterilir.
    if list(field_errors.values()) == [UNDERAGE_MESSAGE]:
        return UNDERAGE_MESSAGE
    return None


def ensure_email_available(session: Session, email: str) -> None:
    """AC-01.2: kayıtlı e-postayla ikinci kayıt 409 ile reddedilir (V-11, V-16)."""
    exists = session.scalar(select(User.id).where(User.email == normalize_email(email)))
    if exists is not None:
        raise email_taken_error()


def email_taken_error() -> ConflictError:
    """AC-01.2 hata yanıtı; mesaj e-posta alanının yanında da gösterilir (UI-04)."""
    return ConflictError(
        EMAIL_TAKEN_MESSAGE, code="EMAIL_TAKEN", field_errors={"email": EMAIL_TAKEN_MESSAGE}
    )


def create_user(session: Session, data: RegistrationData, *, now: datetime) -> User:
    """Hesabı oluşturur (flush eder, commit etmez). Parola yalnızca özetiyle saklanır
    (NFR-04); KVKK onayı ve kayıt anı saatten (clock) alınır (AS-05)."""
    user = User(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role,
        birth_date=data.birth_date,
        height_cm=data.height_cm,
        weight_kg=data.weight_kg,
        kvkk_consent_at=now,
        created_at=now,
    )
    session.add(user)
    session.flush()
    return user

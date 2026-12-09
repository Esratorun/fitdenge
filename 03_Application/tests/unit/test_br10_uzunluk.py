"""BR-10 gönderi ve yorum uzunluğu (BVA) – TC-U-59..TC-U-64; FR-17, FR-19, AC-11.2
(Test_Design §2.10).

Gönderi 1-500, yorum 1-300 karakter (kırpıldıktan sonra). 501 karakterde AC-11.2 mesajı birebir:
"En fazla 500 karakter".
"""

import pytest
from pydantic import ValidationError

from fitdenge.core.errors import field_errors_from_validation
from fitdenge.services.community import (
    COMMENT_LENGTH,
    POST_EMPTY,
    CommentCreate,
    PostFields,
    check_comment_body,
    check_post_body,
)

pytestmark = pytest.mark.unit


def _post_errors(body: str) -> dict[str, str]:
    with pytest.raises(ValidationError) as exc:
        PostFields.model_validate({"body": body})
    return field_errors_from_validation(list(exc.value.errors()))


def test_tc_u_59_gonderi_0_karakter() -> None:
    assert _post_errors("") == {"body": POST_EMPTY}


def test_tc_u_60_gonderi_1_500_karakter() -> None:
    for length in (1, 500):
        assert check_post_body("g" * length) == "g" * length
    # Kırpma sonrası 500: kenar boşlukları sayılmaz.
    assert len(check_post_body(" " + "g" * 500 + " ")) == 500


def test_tc_u_61_gonderi_501_karakter() -> None:
    """AC-11.2: mesaj birebir "En fazla 500 karakter"."""
    assert _post_errors("g" * 501) == {"body": "En fazla 500 karakter"}


def test_tc_u_62_yorum_0_karakter() -> None:
    with pytest.raises(ValueError, match=f"^{COMMENT_LENGTH}$"):
        check_comment_body("")


def test_tc_u_63_yorum_1_300_karakter() -> None:
    for length in (1, 300):
        assert CommentCreate.model_validate({"body": "y" * length}).body == "y" * length


def test_tc_u_64_yorum_301_karakter() -> None:
    with pytest.raises(ValidationError) as exc:
        CommentCreate.model_validate({"body": "y" * 301})
    assert field_errors_from_validation(list(exc.value.errors())) == {"body": COMMENT_LENGTH}

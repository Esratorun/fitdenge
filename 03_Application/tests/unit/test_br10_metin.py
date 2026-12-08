"""BR-10 metin doğrulaması (EP) – TC-U-04..TC-U-08; FR-17, FR-19, NFR-06 (Test_Design §1.3).

Gönderi ve yorum metni kırpılarak sayılır; yalnızca boşluk, sekme veya satır sonundan oluşan metin
boş sayılır ve reddedilir. Kırpılmış değer saklanır.
"""

import pytest

from fitdenge.services.community import (
    COMMENT_LENGTH,
    POST_EMPTY,
    check_comment_body,
    check_post_body,
)

pytestmark = pytest.mark.unit


def test_tc_u_04_gonderi_metni_120_karakter() -> None:
    text = "a" * 120
    assert check_post_body(text) == text


def test_tc_u_05_gonderi_metni_yalnizca_bosluk() -> None:
    with pytest.raises(ValueError, match=f"^{POST_EMPTY}$"):
        check_post_body("     ")


def test_tc_u_06_gonderi_metni_yalnizca_sekme_satir() -> None:
    for blank in ("\t\t", "\n\r\n", " \t\n "):
        with pytest.raises(ValueError, match=f"^{POST_EMPTY}$"):
            check_post_body(blank)


def test_tc_u_07_yorum_50_karakter() -> None:
    text = "y" * 50
    assert check_comment_body(text) == text


def test_tc_u_08_yorum_yalnizca_bosluk() -> None:
    with pytest.raises(ValueError, match=f"^{COMMENT_LENGTH}$"):
        check_comment_body("   ")


def test_br10_kirpilmis_metin_saklanir() -> None:
    """BR-10: baştaki/sondaki boşluklar kırpılır; ortadaki boşluk korunur."""
    assert check_post_body("  Merhaba  dünya \n") == "Merhaba  dünya"
    assert check_comment_body("\tHarika! ") == "Harika!"

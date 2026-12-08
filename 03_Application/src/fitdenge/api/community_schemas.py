"""M7 yanıt gövdeleri – FR-17, FR-18, FR-19, AC-11.1, NFR-06, V-43, V-45, V-47.

Alan adları camelCase; zamanlar Europe/Istanbul ofsetiyle (V-08); kalori JSON'da metin (Decimal,
BR-12). Kullanıcı metinleri olduğu gibi döner; arayüz HTML olarak işlemez (NFR-06).
"""

from datetime import date
from decimal import Decimal

from fitdenge.api.expert_schemas import IstanbulDateTime
from fitdenge.api.nutrition_schemas import Out
from fitdenge.api.subscription_schemas import PartyOut


class ProgressCardOut(Out):
    """AC-11.1, V-47: paylaşım anındaki bugünün alınan / yakılan kalori ve su değerleri."""

    date: date
    kcal_in: Decimal
    kcal_burned: int
    water_ml: int


class CommentOut(Out):
    id: int
    author: PartyOut
    body: str
    created_at: IstanbulDateTime


class PostOut(Out):
    """FR-17 gönderi; ``imageUrl`` görsel varsa oturumlu uç nokta (NFR-06)."""

    id: int
    author: PartyOut
    body: str
    image_url: str | None
    progress_card: ProgressCardOut | None
    like_count: int
    liked: bool
    comments: list[CommentOut]
    own: bool
    author_followed: bool
    created_at: IstanbulDateTime


class FeedOut(Out):
    """V-43: ``nextBefore`` sonraki sayfanın imleci; son sayfada null."""

    posts: list[PostOut]
    next_before: int | None


class LikeOut(Out):
    """V-45: son durum ve beğeni sayısı."""

    liked: bool
    like_count: int


class FollowOut(Out):
    """V-44: son durum."""

    user_id: int
    following: bool

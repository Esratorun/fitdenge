"""M7 Topluluk – FR-17, FR-18, FR-19, BR-10, NFR-05, NFR-06, UC-06, AC-11.1..AC-11.4,
V-09, V-10, V-11, V-43..V-48.

* Gönderi (FR-17, BR-10): metin kırpılarak 1-500 karakter, yalnızca boşluk boş sayılır; 501+ için
  AC-11.2 mesajı "En fazla 500 karakter". İsteğe bağlı tek görsel JPG/PNG, en fazla 5 MB
  (5.242.880 bayt, V-09); tür içerikten (magic byte) belirlenir ve uzantıyla uyuşmalıdır
  (NFR-06); boyut aşımı 413, tür 400 (V-10). İsteğe bağlı günlük ilerleme kartı paylaşım
  anındaki bugünün (Europe/Istanbul) alınan kalori, yakılan kalori ve su değerlerini saklar
  (V-47; kayıt yoksa 0).
* Akış (FR-17, FR-18, V-43): en yeni üstte, sayfa başına 20; imleç ``before=<gönderi id>``;
  "Takip Ettiklerim" yalnızca takip edilen kullanıcıların gönderileri (AC-11.4).
* Silme (UC-06 3a/3c, V-48): yalnızca sahibi; gönderi, beğeni ve yorumlar tek transaction'da
  (FK CASCADE), görsel dosyası commit'ten sonra; başkasının gönderisi 403.
* Takip (FR-18, V-44): kendini takip 409 SELF_FOLLOW; tekrar takip / takip edilmeyeni bırakma
  200, durum değişmez.
* Beğeni (FR-19, V-45): kullanıcı başına en fazla 1 (birleşik PK); tekrar beğeni ve beğenilmemişi
  geri alma 200, sayı değişmez; yazmalar ``begin_write`` kilidi altında.
* Yorum (FR-19, BR-10): kırpılarak 1-300 karakter.
* Erişim (V-46): danışanlar ve APPROVED uzmanlar; admin ve PENDING/REJECTED uzman 403. Topluluk
  dışındaki kullanıcı takip hedefi olarak bulunamaz (404).
"""

import logging
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any

from pydantic import AfterValidator, ValidationError
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from fitdenge.core.errors import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    PayloadTooLargeError,
    ValidationAppError,
    field_errors_from_validation,
)
from fitdenge.db import begin_write
from fitdenge.models import Comment, Follow, Like, Post, User, UserRole
from fitdenge.services.auth import is_approved_expert
from fitdenge.services.energy import day_balance
from fitdenge.services.experts import DocumentStore, DocumentUpload, UploadLike, document_mime
from fitdenge.services.registration import ApiModel
from fitdenge.services.water import water_day

logger = logging.getLogger("fitdenge.community")

POST_MAX = 500  # FR-17, BR-10
COMMENT_MAX = 300  # FR-19, BR-10
PAGE_SIZE = 20  # FR-17, UC-06 adım 1
MEGABYTE = 1_048_576  # V-09
MAX_IMAGE_BYTES = 5 * MEGABYTE  # FR-17: 5.242.880 bayt
IMAGE_FIELD = "image"
IMAGE_MIMES = ("image/jpeg", "image/png")

# AC mesajı birebir (UI-04); diğerleri AC üslubunda (V-07).
POST_TOO_LONG = "En fazla 500 karakter"  # AC-11.2
POST_EMPTY = "Gönderi metni boş olamaz"
COMMENT_LENGTH = "Yorum 1-300 karakter olmalı"
IMAGE_TOO_LARGE = "Görsel en fazla 5 MB olabilir"
IMAGE_TYPE = "Görsel JPG veya PNG olmalı"
IMAGE_COUNT = "En fazla bir görsel eklenebilir"
POST_NOT_FOUND = "Gönderi bulunamadı"
IMAGE_NOT_FOUND = "Görsel bulunamadı"
USER_NOT_FOUND = "Kullanıcı bulunamadı"
SELF_FOLLOW = "Kendinizi takip edemezsiniz"  # UC-06 5a, V-44
NOT_OWNER = "Yalnızca kendi gönderinizi silebilirsiniz"  # UC-06 3c


# --- V-46 erişim ----------------------------------------------------------------------------
def is_member(session: Session, user: User) -> bool:
    """V-46: danışan veya APPROVED uzman."""
    return user.role == UserRole.USER or is_approved_expert(session, user)


def ensure_member(session: Session, user: User) -> None:
    """V-46: admin ve PENDING/REJECTED uzman 403 (NFR-05)."""
    if not is_member(session, user):
        raise ForbiddenError()


# --- BR-10 metinler -----------------------------------------------------------------------------
def check_post_body(value: str) -> str:
    """FR-17, BR-10: kırpılarak 1-500 karakter; yalnızca boşluk boş sayılır (AC-11.2)."""
    text = value.strip()
    if not text:
        raise ValueError(POST_EMPTY)
    if len(text) > POST_MAX:
        raise ValueError(POST_TOO_LONG)
    return text


def check_comment_body(value: str) -> str:
    """FR-19, BR-10, UC-06 4b: kırpılarak 1-300 karakter."""
    text = value.strip()
    if not 1 <= len(text) <= COMMENT_MAX:
        raise ValueError(COMMENT_LENGTH)
    return text


class PostFields(ApiModel):
    """FR-17 gönderi alanları: metin ve isteğe bağlı günlük ilerleme kartı (AC-11.1)."""

    body: Annotated[str, AfterValidator(check_post_body)]
    progress_card: bool = False


class CommentCreate(ApiModel):
    """FR-19 yorum."""

    body: Annotated[str, AfterValidator(check_comment_body)]


# --- FR-17 görsel (NFR-06, V-09, V-10) ----------------------------------------------------------
def image_mime(data: bytes, filename: str) -> str | None:
    """İçerik JPG/PNG ve uzantı içerikle uyuşuyorsa MIME türü; değilse None (NFR-06, TC-I-58)."""
    mime = document_mime(data, filename)
    return mime if mime in IMAGE_MIMES else None


def read_image(upload: UploadLike) -> DocumentUpload:
    """Tek görsel: boyut (413) ve tür (400). Sınırın bir bayt fazlası okunur."""
    data = upload.file.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise PayloadTooLargeError(IMAGE_TOO_LARGE, field_errors={IMAGE_FIELD: IMAGE_TOO_LARGE})
    filename = Path(upload.filename or "").name
    mime = image_mime(data, filename)
    if mime is None:
        raise ValidationAppError(IMAGE_TYPE, field_errors={IMAGE_FIELD: IMAGE_TYPE})
    return DocumentUpload(filename=filename[:255], content_type=mime, data=data)


def read_images(uploads: list[UploadLike]) -> DocumentUpload | None:
    """FR-17: en fazla tek görsel."""
    if len(uploads) > 1:
        raise ValidationAppError(field_errors={IMAGE_FIELD: IMAGE_COUNT})
    return read_image(uploads[0]) if uploads else None


def _post_fields(payload: Any) -> PostFields:
    try:
        return PostFields.model_validate(payload)
    except ValidationError as exc:
        field_errors = field_errors_from_validation(list(exc.errors()))
        raise ValidationAppError(field_errors=field_errors) from None


def _capture[T](action: Callable[[], T]) -> tuple[T | None, AppError | None]:
    try:
        return action(), None
    except (ValidationAppError, PayloadTooLargeError) as exc:
        return None, exc


def validate_post(
    payload: Any, uploads: list[UploadLike]
) -> tuple[PostFields, DocumentUpload | None]:
    """Metin, kart ve görsel birlikte doğrulanır; hatalar tek yanıtta (UI-04). Görsel boyutu
    aşıldıysa 413 (V-10), diğer hatalarda 400."""
    fields, fields_error = _capture(lambda: _post_fields(payload))
    image, image_error = _capture(lambda: read_images(uploads))
    errors = [e for e in (fields_error, image_error) if e is not None]
    if errors:
        field_errors: dict[str, str] = {}
        for error in errors:
            field_errors.update(error.field_errors)
        if isinstance(image_error, PayloadTooLargeError):
            raise PayloadTooLargeError(image_error.message, field_errors=field_errors)
        raise ValidationAppError(field_errors=field_errors)
    assert fields is not None
    return fields, image


class ImageStore(DocumentStore):
    """Gönderi görselleri ``upload_dir/posts/<yazar id>/<rastgele ad>`` altında (V-48)."""

    def resolve(self, stored_path: str) -> Path:
        try:
            return super().resolve(stored_path)
        except NotFoundError:
            raise NotFoundError(IMAGE_NOT_FOUND) from None

    def remove(self, stored_path: str) -> None:
        """V-48: dosya commit'ten sonra silinir; silinemezse log'a yazılır, işlem sürer."""
        try:
            (self.root / stored_path).unlink(missing_ok=True)
        except OSError:
            logger.exception("Gönderi görseli silinemedi: %s", stored_path)


def image_store(upload_dir: Path) -> ImageStore:
    return ImageStore(upload_dir / "posts")


# --- Yazma kalıbı ------------------------------------------------------------------------------
def write[T](session: Session, action: Callable[[], T]) -> T:
    """Yazma kilidi altında işlem + commit (NFR-08, ``begin_write``); hata olursa geri alınır."""
    session.rollback()
    begin_write(session)
    try:
        result = action()
        session.commit()
    except Exception:
        session.rollback()
        raise
    return result


# --- FR-17 gönderi -------------------------------------------------------------------------------
def create_post(
    session: Session,
    user: User,
    fields: PostFields,
    image: DocumentUpload | None,
    store: ImageStore,
    *,
    today: date,
    now: datetime,
) -> Post:
    """FR-17, AC-11.1, V-47: kart değerleri paylaşım anında saklanır; dosya transaction geri
    alınırsa silinir."""

    def action() -> Post:
        post = Post(author_id=user.id, body=fields.body, created_at=now)
        if fields.progress_card:
            balance = day_balance(session, user, today)
            post.progress_date = today
            post.progress_kcal_in = balance.intake_kcal
            post.progress_kcal_burned = balance.burned_kcal
            post.progress_water_ml = water_day(session, user, today).consumed_ml
        if image is not None:
            post.image_path = store.save(user.id, image)
        session.add(post)
        session.flush()
        return post

    try:
        return write(session, action)
    except Exception:
        store.discard()
        raise


def get_post(session: Session, post_id: int) -> Post:
    post = session.get(Post, post_id)
    if post is None:
        raise NotFoundError(POST_NOT_FOUND)
    return post


def delete_post(session: Session, user: User, post_id: int, store: ImageStore) -> None:
    """UC-06 3a/3c, V-48: yalnızca sahibi siler (403); beğeni ve yorumlar CASCADE ile aynı
    transaction'da; görsel dosyası commit'ten sonra."""

    def action() -> str | None:
        post = get_post(session, post_id)
        if post.author_id != user.id:
            raise ForbiddenError(NOT_OWNER)
        image_path = post.image_path
        session.execute(delete(Post).where(Post.id == post.id))
        return image_path

    image_path = write(session, action)
    if image_path is not None:
        store.remove(image_path)


# --- FR-17 / FR-18 akış (V-43) ----------------------------------------------------------------
def feed_page(
    session: Session, user: User, *, following: bool, before: int | None
) -> tuple[list[Post], int | None]:
    """En yeni üstte 20 gönderi ve sonraki sayfanın imleci (yoksa None)."""
    query = select(Post).order_by(Post.id.desc()).limit(PAGE_SIZE + 1)
    if before is not None:
        query = query.where(Post.id < before)
    if following:
        followees = select(Follow.followee_id).where(Follow.follower_id == user.id)
        query = query.where(Post.author_id.in_(followees))
    posts = list(session.scalars(query))
    if len(posts) > PAGE_SIZE:
        posts = posts[:PAGE_SIZE]
        return posts, posts[-1].id
    return posts, None


@dataclass
class FeedContext:
    """Akış sayfasındaki gönderilerin yazarları, beğeni sayıları, yorumları ve takip durumu."""

    authors: dict[int, User] = field(default_factory=dict)
    like_counts: dict[int, int] = field(default_factory=dict)
    liked: set[int] = field(default_factory=set)
    comments: dict[int, list[Comment]] = field(default_factory=dict)
    followed: set[int] = field(default_factory=set)


def _users(session: Session, ids: Iterable[int]) -> dict[int, User]:
    return {u.id: u for u in session.scalars(select(User).where(User.id.in_(set(ids))))}


def feed_context(session: Session, user: User, posts: list[Post]) -> FeedContext:
    """Toplu sorgularla (gönderi başına sorgu yok; NFR-01) akış bağlamı."""
    post_ids = [p.id for p in posts]
    context = FeedContext()
    if not post_ids:
        return context
    counts = session.execute(
        select(Like.post_id, func.count()).where(Like.post_id.in_(post_ids)).group_by(Like.post_id)
    )
    context.like_counts = {post_id: count for post_id, count in counts}
    context.liked = set(
        session.scalars(
            select(Like.post_id).where(Like.user_id == user.id, Like.post_id.in_(post_ids))
        )
    )
    comments = session.scalars(
        select(Comment).where(Comment.post_id.in_(post_ids)).order_by(Comment.id)
    )
    for comment in comments:
        context.comments.setdefault(comment.post_id, []).append(comment)
    author_ids = {p.author_id for p in posts}
    commenter_ids = {c.author_id for items in context.comments.values() for c in items}
    context.authors = _users(session, author_ids | commenter_ids)
    context.followed = set(
        session.scalars(
            select(Follow.followee_id).where(
                Follow.follower_id == user.id, Follow.followee_id.in_(author_ids)
            )
        )
    )
    return context


# --- FR-19 beğeni (V-45) ------------------------------------------------------------------------
@dataclass(frozen=True)
class LikeState:
    liked: bool
    like_count: int


def like_state(session: Session, user: User, post_id: int) -> LikeState:
    count = session.scalar(select(func.count()).where(Like.post_id == post_id)) or 0
    liked = session.get(Like, (user.id, post_id)) is not None
    return LikeState(liked=liked, like_count=count)


def set_like(
    session: Session, user: User, post_id: int, *, liked: bool, now: datetime
) -> LikeState:
    """V-45: beğeni / geri alma idempotent; kullanıcı başına en fazla 1 (PK + kilit)."""

    def action() -> None:
        get_post(session, post_id)
        existing = session.get(Like, (user.id, post_id))
        if liked and existing is None:
            session.add(Like(user_id=user.id, post_id=post_id, created_at=now))
            session.flush()
        elif not liked and existing is not None:
            session.delete(existing)
            session.flush()

    write(session, action)
    return like_state(session, user, post_id)


# --- FR-19 yorum --------------------------------------------------------------------------------
def add_comment(session: Session, user: User, post_id: int, body: str, now: datetime) -> Comment:
    """FR-19, UC-06 4b: ``body`` şemada 1-300 doğrulanmıştır."""

    def action() -> Comment:
        get_post(session, post_id)
        comment = Comment(post_id=post_id, author_id=user.id, body=body, created_at=now)
        session.add(comment)
        session.flush()
        return comment

    return write(session, action)


# --- FR-18 takip (V-44) -----------------------------------------------------------------------
def _followee(session: Session, user: User, target_id: int) -> User:
    if target_id == user.id:
        raise ConflictError(SELF_FOLLOW, code="SELF_FOLLOW")  # UC-06 5a, V-11, V-44
    target = session.get(User, target_id)
    if target is None or not is_member(session, target):
        raise NotFoundError(USER_NOT_FOUND)
    return target


def set_follow(
    session: Session, user: User, target_id: int, *, follow: bool, now: datetime
) -> bool:
    """V-44: takip / takipten çıkma idempotent; kendini takip 409. Son durumu döner."""

    def action() -> bool:
        target = _followee(session, user, target_id)
        existing = session.get(Follow, (user.id, target.id))
        if follow and existing is None:
            session.add(Follow(follower_id=user.id, followee_id=target.id, created_at=now))
            session.flush()
        elif not follow and existing is not None:
            session.delete(existing)
            session.flush()
        return follow

    return write(session, action)


def progress_values(post: Post) -> tuple[date, Decimal, int, int] | None:
    """AC-11.1: kart alanları ya hepsi dolu ya hepsi boştur (şema kısıtı)."""
    if post.progress_date is None:
        return None
    assert post.progress_kcal_in is not None
    assert post.progress_kcal_burned is not None and post.progress_water_ml is not None
    return (
        post.progress_date,
        post.progress_kcal_in,
        post.progress_kcal_burned,
        post.progress_water_ml,
    )

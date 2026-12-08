"""Topluluk uç noktaları – FR-17, FR-18, FR-19, BR-10, NFR-05, NFR-06, UC-06, AC-11.1..AC-11.4,
V-43..V-48 (SRS 5.2).

* ``GET /posts?filter=all|following&before=<id>``: akış, en yeni üstte, sayfa başına 20 (V-43).
* ``POST /posts``: metin + isteğe bağlı tek görsel (``image``) + ``progressCard`` (multipart veya
  JSON); 201. Görsel boyutu 413, diğer geçersiz girdiler 400 (V-10).
* ``DELETE /posts/{id}``: yalnızca sahibi (204), başkası 403 (UC-06 3c, V-48).
* ``GET /posts/{id}/image``: görsel, doğru türle ve ``nosniff`` (NFR-06); yoksa 404.
* ``POST/DELETE /posts/{id}/like``: beğeni / geri alma, idempotent (V-45).
* ``POST /posts/{id}/comments``: yorum 1-300 (BR-10); 201.
* ``POST/DELETE /users/{id}/follow``: takip / takipten çıkma, idempotent; kendini takip 409 (V-44).

Erişim (V-46): yalnızca danışan ve APPROVED uzman; admin ve PENDING/REJECTED uzman 403,
oturumsuz 401 (NFR-05).
"""

import json
from enum import StrEnum
from typing import Any

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from starlette.datastructures import UploadFile

from fitdenge.api.community_schemas import (
    CommentOut,
    FeedOut,
    FollowOut,
    LikeOut,
    PostOut,
    ProgressCardOut,
)
from fitdenge.api.deps import current_user
from fitdenge.api.subscription_schemas import PartyOut
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.core.errors import NotFoundError, ValidationAppError
from fitdenge.db import get_db
from fitdenge.models import Comment, Post, User
from fitdenge.services.community import (
    IMAGE_FIELD,
    IMAGE_NOT_FOUND,
    CommentCreate,
    FeedContext,
    ImageStore,
    add_comment,
    create_post,
    delete_post,
    ensure_member,
    feed_context,
    feed_page,
    get_post,
    image_store,
    progress_values,
    set_follow,
    set_like,
    validate_post,
)
from fitdenge.services.experts import UploadLike

router = APIRouter(tags=["topluluk"])

FORM_CONTENT_TYPES = ("multipart/form-data", "application/x-www-form-urlencoded")
INVALID_JSON_MESSAGE = "Geçersiz JSON gövdesi."
FIELD_NOT_ACCEPTED = "Bu alan kabul edilmiyor."


class FeedFilter(StrEnum):
    """FR-18, AC-11.4: "Tümü" / "Takip Ettiklerim"."""

    ALL = "all"
    FOLLOWING = "following"


def community_member(user: User = Depends(current_user), db: Session = Depends(get_db)) -> User:
    """V-46: danışan ve APPROVED uzman; diğerleri 403 (NFR-05)."""
    ensure_member(db, user)
    return user


def _store(request: Request) -> ImageStore:
    return image_store(request.app.state.settings.upload_dir)


def _party(user: User) -> PartyOut:
    return PartyOut.model_validate(user, from_attributes=True)


def comment_out(comment: Comment, author: User) -> CommentOut:
    return CommentOut(
        id=comment.id, author=_party(author), body=comment.body, created_at=comment.created_at
    )


def _card(post: Post) -> ProgressCardOut | None:
    values = progress_values(post)
    if values is None:
        return None
    day, kcal_in, kcal_burned, water_ml = values
    return ProgressCardOut(date=day, kcal_in=kcal_in, kcal_burned=kcal_burned, water_ml=water_ml)


def post_out(post: Post, user: User, context: FeedContext) -> PostOut:
    return PostOut(
        id=post.id,
        author=_party(context.authors[post.author_id]),
        body=post.body,
        image_url=f"/posts/{post.id}/image" if post.image_path else None,
        progress_card=_card(post),
        like_count=context.like_counts.get(post.id, 0),
        liked=post.id in context.liked,
        comments=[
            comment_out(c, context.authors[c.author_id]) for c in context.comments.get(post.id, [])
        ],
        own=post.author_id == user.id,
        author_followed=post.author_id in context.followed,
        created_at=post.created_at,
    )


# --- FR-17 akış (V-43) --------------------------------------------------------------------------
@router.get("/posts")
def list_posts(
    filter: FeedFilter = Query(default=FeedFilter.ALL),
    before: int | None = Query(default=None, ge=1),
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
) -> FeedOut:
    """FR-17, FR-18, AC-11.4, V-43: en yeni üstte 20 gönderi; ``nextBefore`` sonraki imleç."""
    posts, next_before = feed_page(
        db, user, following=filter == FeedFilter.FOLLOWING, before=before
    )
    context = feed_context(db, user, posts)
    return FeedOut(posts=[post_out(p, user, context) for p in posts], next_before=next_before)


# --- FR-17 gönderi ------------------------------------------------------------------------------
async def read_post_body(request: Request) -> tuple[Any, list[UploadLike]]:
    """Form (alanlar + ``image`` dosyası) veya JSON. Başka addaki dosya 400 (NFR-06)."""
    if request.headers.get("content-type", "").startswith(FORM_CONTENT_TYPES):
        form = await request.form()
        fields: dict[str, Any] = {}
        files: list[UploadLike] = []
        for key, value in form.multi_items():
            if not isinstance(value, UploadFile):
                fields[key] = value
            elif key == IMAGE_FIELD:
                files.append(value)
            else:
                raise ValidationAppError(field_errors={key: FIELD_NOT_ACCEPTED})
        return fields, files
    try:
        return await request.json(), []
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValidationAppError(field_errors={"body": INVALID_JSON_MESSAGE}) from None


def _create_sync(
    request: Request, payload: Any, files: list[UploadLike], user: User, db: Session, clock: Clock
) -> PostOut:
    fields, image = validate_post(payload, files)
    post = create_post(
        db, user, fields, image, _store(request), today=today(clock), now=clock.now()
    )
    return post_out(post, user, feed_context(db, user, [post]))


@router.post("/posts", status_code=status.HTTP_201_CREATED)
async def create(
    request: Request,
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> PostOut:
    """FR-17, AC-11.1, AC-11.2, UC-06 3/3b, V-47: gönderi akışın en üstüne eklenir."""
    payload, files = await read_post_body(request)
    return await run_in_threadpool(_create_sync, request, payload, files, user, db, clock)


@router.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove(
    post_id: int,
    request: Request,
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
) -> Response:
    """UC-06 3a/3c, V-48: yalnızca sahibi; beğeni, yorum ve görsel de silinir."""
    delete_post(db, user, post_id, _store(request))
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/posts/{post_id}/image")
def post_image(
    post_id: int,
    request: Request,
    _user: User = Depends(community_member),
    db: Session = Depends(get_db),
) -> FileResponse:
    """FR-17, NFR-06: görsel saklanan türle, ``nosniff`` ile ve satır içi sunulur."""
    post = get_post(db, post_id)
    if post.image_path is None:
        raise NotFoundError(IMAGE_NOT_FOUND)
    path = _store(request).resolve(post.image_path)
    media_type = "image/png" if path.suffix == ".png" else "image/jpeg"
    return FileResponse(
        path,
        media_type=media_type,
        content_disposition_type="inline",
        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "private"},
    )


# --- FR-19 beğeni ve yorum ----------------------------------------------------------------------
@router.post("/posts/{post_id}/like")
def like(
    post_id: int,
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> LikeOut:
    """FR-19, AC-11.3, V-45: beğeni; zaten beğenilmişse sayı değişmez."""
    state = set_like(db, user, post_id, liked=True, now=clock.now())
    return LikeOut(liked=state.liked, like_count=state.like_count)


@router.delete("/posts/{post_id}/like")
def unlike(
    post_id: int,
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> LikeOut:
    """FR-19, AC-11.3, UC-06 4a, V-45: beğeniyi geri alma; beğeni yoksa sayı değişmez."""
    state = set_like(db, user, post_id, liked=False, now=clock.now())
    return LikeOut(liked=state.liked, like_count=state.like_count)


@router.post("/posts/{post_id}/comments", status_code=status.HTTP_201_CREATED)
def comment(
    post_id: int,
    data: CommentCreate,
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> CommentOut:
    """FR-19, BR-10, UC-06 4/4b: yorum 1-300 karakter."""
    return comment_out(add_comment(db, user, post_id, data.body, clock.now()), user)


# --- FR-18 takip --------------------------------------------------------------------------------
@router.post("/users/{user_id}/follow")
def follow(
    user_id: int,
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> FollowOut:
    """FR-18, UC-06 5/5a, V-44: takip; kendini takip 409, tekrar takip 200."""
    return FollowOut(
        user_id=user_id, following=set_follow(db, user, user_id, follow=True, now=clock.now())
    )


@router.delete("/users/{user_id}/follow")
def unfollow(
    user_id: int,
    user: User = Depends(community_member),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> FollowOut:
    """FR-18, V-44: takipten çıkma; takip yoksa 200, durum değişmez."""
    return FollowOut(
        user_id=user_id, following=set_follow(db, user, user_id, follow=False, now=clock.now())
    )

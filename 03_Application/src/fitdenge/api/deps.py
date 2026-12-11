"""Yetki bağımlılıkları – NFR-05, FR-02, BR-02, V-04.

Sonraki modüller korumalı uç noktalarda bu bağımlılıkları kullanır:

* ``current_user``: geçerli oturum yoksa 401 (NFR-05: oturumsuz istek).
* ``require_role(*roller)``: oturum var ama rol yetkisizse 403.
* ``require_approved_expert``: uzman sayfaları; PENDING/REJECTED uzman ve diğer roller 403
  (BR-02, V-04).

Örnek: ``user: User = Depends(require_role(UserRole.ADMIN))``.
"""

from collections.abc import Callable

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from fitdenge.core.errors import ForbiddenError, UnauthorizedError
from fitdenge.db import get_db
from fitdenge.models import User, UserRole, UserSession
from fitdenge.services.auth import SESSION_COOKIE, find_session, is_approved_expert


def current_session(request: Request, db: Session = Depends(get_db)) -> UserSession:
    """Çerezdeki token'a ait sunucu oturumu; yoksa veya silinmişse 401 (FR-02, NFR-05)."""
    user_session = find_session(db, request.cookies.get(SESSION_COOKIE))
    if user_session is None:
        raise UnauthorizedError()
    return user_session


def current_user(
    user_session: UserSession = Depends(current_session), db: Session = Depends(get_db)
) -> User:
    """Oturumdaki kullanıcı (NFR-05). Kullanıcı silinirse oturumu da silinir (ON DELETE
    CASCADE); bu yüzden geçerli oturumun kullanıcısı her zaman vardır. Pasife alınan hesabın
    oturumları silinir (FR-20, V-50); yine de pasif hesap 401 alır."""
    user = db.get_one(User, user_session.user_id)
    if not user.is_active:
        raise UnauthorizedError()
    return user


def require_role(*roles: UserRole) -> Callable[..., User]:
    """Yalnızca verilen rollere izin veren bağımlılık; diğer roller 403 (NFR-05)."""
    allowed = frozenset(roles)

    def dependency(user: User = Depends(current_user)) -> User:
        if user.role not in allowed:
            raise ForbiddenError()
        return user

    return dependency


def require_approved_expert(
    user: User = Depends(current_user), db: Session = Depends(get_db)
) -> User:
    """Uzman sayfaları yalnızca APPROVED uzmana açıktır (BR-02, V-04); diğerleri 403."""
    if not is_approved_expert(db, user):
        raise ForbiddenError()
    return user

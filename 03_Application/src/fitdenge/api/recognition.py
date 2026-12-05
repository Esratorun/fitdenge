"""Fotoğraftan besin tanıma – FR-04, BR-11, NFR-02, NFR-06, NFR-09, SRS 5.3, SRS 6.2, V-03, V-05,
V-09, V-10 (SRS 5.2 ``POST /food-recognition``).

Gövde ``multipart/form-data``, alan adı ``photo`` (JPG/PNG, en fazla 10 MB). Geçersiz dosyada
servis çağrılmaz (400/413). Yanıt yalnızca aday listesidir; öğün kaydı kullanıcı adayı seçip
miktarı onaylayınca ``POST /meal-items`` ile oluşur (BR-11, AC-03.2). Fotoğraf saklanmaz.
"""

from fastapi import APIRouter, Depends, File, Request, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from fitdenge.api.deps import require_role
from fitdenge.api.nutrition_schemas import RecognitionOut, candidate_out
from fitdenge.db import get_db
from fitdenge.models import Food, User, UserRole
from fitdenge.services.food_recognition import (
    NOT_RECOGNIZED_MESSAGE,
    read_photo,
    recognize_with_timeout,
    select_candidates,
)
from fitdenge.services.food_recognizer import FoodRecognizer, get_food_recognizer

router = APIRouter(tags=["fotoğraftan tanıma"])


@router.post("/food-recognition")
def recognize(
    request: Request,
    photo: UploadFile = File(...),
    _user: User = Depends(require_role(UserRole.USER)),
    db: Session = Depends(get_db),
) -> RecognitionOut:
    """SRS 6.2 K1–K4. Dosya geçerliyse servis çağrılır; kayıt oluşmaz (BR-11)."""
    data = read_photo(photo.file)  # K1: 413 / 400, servis çağrılmaz.
    recognizer: FoodRecognizer = get_food_recognizer(request)  # Yoksa 503 (V-05, NFR-09).
    timeout = request.app.state.settings.ai_timeout_seconds
    raw = recognize_with_timeout(recognizer, data, timeout)  # K2: 504 / 503.
    candidates = select_candidates(raw, db.scalars(select(Food)))  # V-03, BR-11.
    if not candidates:  # K3
        return RecognitionOut(
            candidates=[], message=NOT_RECOGNIZED_MESSAGE, text_search_suggested=True
        )
    return RecognitionOut(candidates=[candidate_out(c) for c in candidates])  # K4

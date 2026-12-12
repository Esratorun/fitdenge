"""Verilerimi indir – FR-21 (CR-01, SRS eki), NFR-05, NFR-06, V-56..V-60.

``GET /me/data-export?startDate=&endDate=``: oturumdaki Kullanıcı'nın öğün, su ve egzersiz
kayıtları CSV olarak döner. Uç noktada kullanıcı kimliği parametresi yoktur; her zaman oturum
sahibinin verisi okunur (bilinmeyen sorgu parametreleri yok sayılır, V-56). Oturumsuz istek 401,
Kullanıcı dışı roller 403 (NFR-05). Geçersiz tarih 400 (NFR-06); başlangıç > bitiş 400 (V-56);
kayıt yoksa 404 NO_RECORDS (V-60).
"""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from fitdenge.api.deps import require_role
from fitdenge.core.clock import Clock, get_clock, today
from fitdenge.db import get_db
from fitdenge.models import User, UserRole
from fitdenge.services.data_export import collect_rows, file_name, to_csv

router = APIRouter(tags=["veri indirme"])
export_user = require_role(UserRole.USER)

CSV_MEDIA_TYPE = "text/csv; charset=utf-8"


@router.get("/me/data-export", response_class=Response)
def export_my_data(
    start: date | None = Query(default=None, alias="startDate"),
    end: date | None = Query(default=None, alias="endDate"),
    user: User = Depends(export_user),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
) -> Response:
    """FR-21: kendi kayıtlarının CSV dosyası (V-57 biçimi, V-58 yapısı, V-59 kaçışı)."""
    content = to_csv(collect_rows(db, user, start, end))
    return Response(
        content=content,
        media_type=CSV_MEDIA_TYPE,
        headers={
            "Content-Disposition": f'attachment; filename="{file_name(today(clock))}"',
            "Cache-Control": "no-store",
        },
    )

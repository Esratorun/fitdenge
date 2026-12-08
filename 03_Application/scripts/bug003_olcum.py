"""BUG-003 ölçümü – PR #12 notu 7, PR #13 genel yorumu (Hülya Cerit): BR-07, BR-09, V-11, NFR-08.

Amaç: ``POST /expert-applications`` (V-25 yeniden başvuru) yazma kilidini (``begin_write`` →
``BEGIN IMMEDIATE``) belgeler diske yazılırken de tutar. Soru: aynı uzmandan eşzamanlı gelen
yeniden başvurularda kilit, SQLite busy timeout'unu (pysqlite varsayılanı 5 sn) aşacak kadar uzun
tutulup ikinci isteğe 409 yerine 500 ("database is locked") verdirir mi?

Koşul (soruyla aynı): her istekte BR-09 üst sınırında 3 belge (her biri 5 MB = 5.242.880 bayt,
PDF imzalı). Her tekrarda aynı reddedilmiş uzmandan ``--eszamanli`` adet (varsayılan 3) yeniden
başvuru gerçekten eşzamanlı gönderilir: istekler ayrı oturumlarla (ayrı ``TestClient``) ayrı iş
parçacıklarından gider, belge doğrulamasını geçtikten sonra bir engelde (``threading.Barrier``)
buluşur ve kilit için birlikte yarışır. Tekrar sayısı ``--tekrar`` (varsayılan 10); her tekrar ayrı
geçici SQLite dosyası ve belge klasörüyle başlar (BR-07: uzman başına 3 başvuru hakkı).
Toplam istek = tekrar × eşzamanlı (varsayılan 10 × 3 = 30 istek; aynı anda en fazla 3).

Ölçülenler (her istek için, ``time.perf_counter``):
* kilit bekleme: ``begin_write`` çağrısından kilit alınana kadar,
* kilit tutma: kilit alındıktan ``commit`` / ``rollback`` bitene kadar (belge yazma dahil),
* belge kaydı: ``create_application`` süresi (3 dosya + kayıtlar; yalnızca kazanan istek),
* toplam: isteğin istemciden gönderilip yanıtın alınmasına kadar.
Çıktı: tekrar başına yanıt kodları, tüm yanıt kodlarının dağılımı, en uzun kilit tutma / bekleme /
toplam süre, SQLite sürümü ve busy timeout. Uygulama kodu değişmez; ölçüm noktaları yalnızca bu
süreçte sarılır.

Kullanım (03_Application klasöründe, geliştirme bağımlılıkları kurulu sanal ortamla):

Windows PowerShell::

    cd 03_Application
    ..\\.venv\\Scripts\\python.exe scripts\\bug003_olcum.py --tekrar 10 --eszamanli 3

Linux / macOS::

    cd 03_Application
    python scripts/bug003_olcum.py --tekrar 10 --eszamanli 3
"""

import argparse
import sqlite3
import sys
import tempfile
import threading
import time
from collections import Counter
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import event, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

import fitdenge.api.experts as api  # noqa: E402
from fitdenge.config import Settings  # noqa: E402
from fitdenge.core.clock import FixedClock  # noqa: E402
from fitdenge.db import create_db_engine, create_session_factory  # noqa: E402
from fitdenge.main import create_app  # noqa: E402
from fitdenge.models import Base  # noqa: E402
from fitdenge.services.experts import MAX_DOCUMENT_BYTES  # noqa: E402
from fitdenge.services.food_recognizer import MockFoodRecognizer  # noqa: E402
from tests.conftest import T0  # noqa: E402
from tests.factories import (  # noqa: E402
    EXPERT_EMAIL,
    latest_application,
    login,
    login_admin,
    pdf_document,
    reapply,
    register_expert,
)

DOCUMENTS_PER_REQUEST = 3  # BR-09 üst sınırı
MS = 1000.0


@dataclass
class Probe:
    """İş parçacığı başına ölçüm noktaları (kilit alma, bırakma, belge kaydı)."""

    local: threading.local = field(default_factory=threading.local)
    lock_wait: list[float] = field(default_factory=list)
    lock_hold: list[float] = field(default_factory=list)
    save: list[float] = field(default_factory=list)
    guard: threading.Lock = field(default_factory=threading.Lock)

    def add(self, values: list[float], seconds: float) -> None:
        with self.guard:
            values.append(seconds * MS)

    def released(self, *_: Any) -> None:
        acquired = getattr(self.local, "acquired", None)
        if acquired is not None:
            self.local.acquired = None
            self.add(self.lock_hold, time.perf_counter() - acquired)


@contextmanager
def instrumented(probe: Probe, parties: int) -> Iterator[None]:
    """``api`` modülündeki çağrıları geçici olarak sarar; çıkışta özgün hallerine döner."""
    barrier = threading.Barrier(parties, timeout=30)
    real = {
        name: getattr(api, name)
        for name in ("validate_application", "begin_write", "create_application")
    }

    def validate(*args: Any, **kwargs: Any) -> Any:
        result = real["validate_application"](*args, **kwargs)
        barrier.wait()  # hepsi belgeleri doğruladı; kilit için birlikte yarışır
        return result

    def begin(session: Session) -> None:
        start = time.perf_counter()
        real["begin_write"](session)
        probe.local.acquired = time.perf_counter()
        probe.add(probe.lock_wait, probe.local.acquired - start)

    def create(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return real["create_application"](*args, **kwargs)
        finally:
            probe.add(probe.save, time.perf_counter() - start)

    replacements = {"validate_application": validate, "begin_write": begin}
    replacements["create_application"] = create
    for name, wrapper in replacements.items():
        setattr(api, name, wrapper)
    event.listen(Session, "after_commit", probe.released)
    event.listen(Session, "after_rollback", probe.released)
    try:
        yield
    finally:
        event.remove(Session, "after_commit", probe.released)
        event.remove(Session, "after_rollback", probe.released)
        for name, original in real.items():
            setattr(api, name, original)


def _settings(folder: Path) -> Settings:
    return Settings(
        _env_file=None,
        database_url=f"sqlite:///{(folder / 'olcum.db').as_posix()}",
        log_dir=folder / "logs",
        upload_dir=folder / "uploads",
        admin_email="admin@ornek.com",
        admin_password="Olcum-Admin-2026",  # uydurma, yalnızca geçici veritabanında
        expiry_interval_seconds=0,
    )


def _rejected_expert(app: Any, clock: FixedClock, settings: Settings) -> None:
    """Uzman kaydı → admin reddi → saat ret + 7 gün (BR-07: yeniden başvuru açık)."""
    engine = create_db_engine(settings.database_url)
    try:
        with TestClient(app) as client, create_session_factory(engine)() as db:
            assert register_expert(client).status_code == 201
            application_id = latest_application(db).id
            login_admin(client, db)
            reason = {"reason": "Belge okunaklı değil."}
            response = client.post(f"/admin/applications/{application_id}/reject", json=reason)
            assert response.is_success, response.text
    finally:
        engine.dispose()
    clock.set(T0 + timedelta(days=7))


def _timed(call: Callable[[], Any]) -> tuple[int, float]:
    start = time.perf_counter()
    response = call()
    return response.status_code, (time.perf_counter() - start) * MS


def one_round(parties: int, documents: list[Any], probe: Probe) -> tuple[list[int], list[float]]:
    """Bir tekrar: yeni veritabanı, reddedilmiş uzman, ``parties`` eşzamanlı yeniden başvuru."""
    # Windows: uygulama log dosyası açık kalabilir; geçici klasör silinemezse ölçüm etkilenmez.
    with tempfile.TemporaryDirectory(prefix="bug003_", ignore_cleanup_errors=True) as tmp:
        settings = _settings(Path(tmp))
        engine = create_db_engine(settings.database_url)
        Base.metadata.create_all(engine)
        engine.dispose()
        clock = FixedClock(T0)
        app = create_app(settings, clock=clock, food_recognizer=MockFoodRecognizer())
        try:
            _rejected_expert(app, clock, settings)
            clients = [TestClient(app, raise_server_exceptions=False) for _ in range(parties)]
            for client in clients:
                client.__enter__()
                assert login(client, EXPERT_EMAIL).status_code == 200
            calls = [lambda c=c: reapply(c, documents, monthlyFee="800") for c in clients]
            with instrumented(probe, parties), ThreadPoolExecutor(max_workers=parties) as pool:
                results = list(pool.map(_timed, calls))
            for client in clients:
                client.__exit__(None, None, None)
        finally:
            app.state.engine.dispose()
    return [code for code, _ in results], [ms for _, ms in results]


def busy_timeout_ms() -> int:
    engine = create_db_engine("sqlite://")
    try:
        with engine.connect() as connection:
            return int(connection.execute(text("PRAGMA busy_timeout")).scalar() or 0)
    finally:
        engine.dispose()


def _fmt(values: list[float]) -> str:
    if not values:
        return "–"
    return f"en kısa {min(values):.1f} ms, en uzun {max(values):.1f} ms"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tekrar", type=int, default=10, help="tekrar sayısı (varsayılan 10)")
    parser.add_argument("--eszamanli", type=int, default=3, help="eşzamanlı istek (varsayılan 3)")
    args = parser.parse_args(argv)
    documents = [
        pdf_document(MAX_DOCUMENT_BYTES, f"belge{i}.pdf") for i in range(DOCUMENTS_PER_REQUEST)
    ]
    probe = Probe()
    codes: Counter[int] = Counter()
    totals: list[float] = []
    mb = MAX_DOCUMENT_BYTES / 1024 / 1024
    print(f"BUG-003 ölçümü: {args.tekrar} tekrar × {args.eszamanli} eşzamanlı yeniden başvuru")
    print(f"Her istekte {DOCUMENTS_PER_REQUEST} belge × {MAX_DOCUMENT_BYTES} bayt ({mb:.0f} MB)")
    print(f"Python {sys.version.split()[0]}, SQLite {sqlite3.sqlite_version}, ", end="")
    print(f"busy timeout {busy_timeout_ms()} ms")
    for round_no in range(1, args.tekrar + 1):
        round_codes, round_ms = one_round(args.eszamanli, documents, probe)
        codes.update(round_codes)
        totals.extend(round_ms)
        print(
            f"  tekrar {round_no:2d}: {sorted(round_codes)}  en uzun istek {max(round_ms):.1f} ms"
        )
    total = sum(codes.values())
    dist = ", ".join(f"{code}: {count}" for code, count in sorted(codes.items()))
    print(f"Toplam istek: {total} ({args.tekrar} × {args.eszamanli}); yanıt kodları: {dist}")
    print(f"Kilit tutma (belge yazma dahil): {_fmt(probe.lock_hold)} ({len(probe.lock_hold)})")
    print(f"Kilit bekleme: {_fmt(probe.lock_wait)}")
    print(f"Belge kaydı (create_application, 3 dosya): {_fmt(probe.save)}")
    print(f"Toplam istek süresi: {_fmt(totals)}")
    return 0 if set(codes) <= {201, 409} else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Sistem/NFR ölçümleri için yalıtılmış ortam – NFR-01, NFR-08, NFR-09 (Adım 8-A).

Ölçümler geliştiricinin demo veritabanına (``03_Application/fitdenge.db``) ve ``.env`` dosyasına
dokunmaz:

* Her ölçüm kendi geçici klasöründe yeni bir SQLite dosyası, log ve yükleme klasörü kullanır.
* Ayarlar ``.env`` okunmadan (``_env_file=None``) yalnızca bu modülün verdiği değerlerle kurulur;
  böylece ``.env``'deki AI anahtarı ölçüm sunucusuna geçmez (AI servisi kapalı, NFR-09).
* Admin ve yük kullanıcılarının parolası her koşuda ``secrets`` ile üretilir, hiçbir dosyaya
  yazılmaz (STP §7: parola depoya eklenmez).

Sunucu gerçek bir işletim sistemi sürecidir (``python scripts/olcum_ortami.py sunucu ...`` →
uvicorn, tek süreç). ``Sunucu.durdur()`` süreci sonlandırır (Windows'ta TerminateProcess, POSIX'te
SIGTERM); NFR-08 testi verinin bu durdurmadan sonra korunduğunu ölçer.
"""

from __future__ import annotations

import argparse
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

import httpx

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:  # ``seed`` paketi 03_Application altında
    sys.path.insert(0, str(APP_DIR))

ADMIN_EMAIL = "olcum.admin@ornek.com"
ENV_DB = "OLCUM_DB"
ENV_DIR = "OLCUM_DIR"
ENV_ADMIN_PAROLA = "OLCUM_ADMIN_PAROLA"


def rastgele_parola() -> str:
    """FR-01'e uygun (8-64 karakter, harf + rakam) tek kullanımlık parola."""
    return "Olc" + secrets.token_urlsafe(12) + "7"


def ayarlar(klasor: Path, db_yolu: Path, admin_parola: str):  # noqa: ANN201 – Settings
    """``.env`` okunmadan ölçüm ayarları (AI anahtarı yok → tanıma 503, NFR-09, V-05)."""
    from fitdenge.config import Settings

    return Settings(
        _env_file=None,
        database_url=f"sqlite:///{db_yolu.as_posix()}",
        log_dir=klasor / "logs",
        upload_dir=klasor / "uploads",
        admin_email=ADMIN_EMAIL,
        admin_password=admin_parola,
        ai_service_api_key=None,
    )


def veritabani_kur(db_yolu: Path) -> None:
    """Boş SQLite dosyasına tüm migration'lar (alembic upgrade head)."""
    from alembic import command
    from alembic.config import Config

    config = Config(str(APP_DIR / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", f"sqlite:///{db_yolu.as_posix()}")
    command.upgrade(config, "head")


def temel_seed(settings) -> None:  # noqa: ANN001 – Settings
    """Normal seed: 285 besin, MET tablosu, admin (AS-02, AS-05); demo verisi yok."""
    from fitdenge.core.clock import SystemClock
    from fitdenge.db import create_db_engine, create_session_factory
    from seed.run import run_seed

    engine = create_db_engine(settings.database_url)
    try:
        with create_session_factory(engine)() as session:
            run_seed(session, settings, SystemClock(), demo=False)
    finally:
        engine.dispose()


class Sunucu:
    """Ölçüm DB'si üzerinde gerçek uvicorn süreci (tek süreç, --reload yok)."""

    def __init__(self, klasor: Path, db_yolu: Path, admin_parola: str, port: int) -> None:
        self.klasor, self.db_yolu, self.admin_parola, self.port = (
            klasor,
            db_yolu,
            admin_parola,
            port,
        )
        self.url = f"http://127.0.0.1:{port}"
        self.surec: subprocess.Popen[bytes] | None = None
        self.cikti = klasor / f"sunucu_{port}.out"

    def baslat(self, bekleme: float = 60.0) -> float:
        """Süreci başlatır, ``GET /health`` 200 olana kadar bekler; geçen süreyi döner."""
        env = dict(os.environ)
        env.update(
            {
                ENV_DB: str(self.db_yolu),
                ENV_DIR: str(self.klasor),
                ENV_ADMIN_PAROLA: self.admin_parola,
                "PYTHONIOENCODING": "utf-8",
            }
        )
        basla = time.perf_counter()
        with self.cikti.open("ab") as out:
            self.surec = subprocess.Popen(
                [sys.executable, str(Path(__file__).resolve()), "sunucu", "--port", str(self.port)],
                cwd=APP_DIR,
                env=env,
                stdout=out,
                stderr=subprocess.STDOUT,
            )
        while time.perf_counter() - basla < bekleme:
            if self.surec.poll() is not None:
                raise RuntimeError(
                    f"Sunucu başlamadan çıktı (kod {self.surec.returncode}); {self.cikti}"
                )
            try:
                if httpx.get(self.url + "/health", timeout=2).status_code == 200:
                    return time.perf_counter() - basla
            except httpx.HTTPError:
                pass
            time.sleep(0.3)
        self.durdur()
        raise RuntimeError("Sunucu süresinde hazır olmadı")

    def durdur(self) -> int | None:
        """Süreci sonlandırır ve çıkış kodunu döner."""
        if self.surec is None or self.surec.poll() is not None:
            return None if self.surec is None else self.surec.returncode
        self.surec.terminate()
        try:
            return self.surec.wait(timeout=15)
        except subprocess.TimeoutExpired:
            self.surec.kill()
            return self.surec.wait(timeout=15)

    @property
    def pid(self) -> int | None:
        return None if self.surec is None else self.surec.pid

    def __enter__(self) -> Sunucu:
        self.baslat()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.durdur()


def _sunucu_main(port: int) -> int:
    """Alt süreç: ortam değişkenlerindeki ölçüm ayarlarıyla uvicorn çalıştırır."""
    import uvicorn

    from fitdenge.main import create_app

    klasor = Path(os.environ[ENV_DIR])
    settings = ayarlar(klasor, Path(os.environ[ENV_DB]), os.environ[ENV_ADMIN_PAROLA])
    uvicorn.run(
        create_app(settings), host="127.0.0.1", port=port, log_level="warning", access_log=False
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ölçüm sunucusu (iç kullanım).")
    sub = parser.add_subparsers(dest="komut", required=True)
    srv = sub.add_parser("sunucu")
    srv.add_argument("--port", type=int, required=True)
    args = parser.parse_args(argv)
    return _sunucu_main(args.port)


if __name__ == "__main__":
    sys.exit(main())

"""Uygulama ayarları (pydantic-settings, .env dosyasından).

Gizli değerler (SECRET_KEY, ADMIN_PASSWORD, AI_SERVICE_API_KEY) koda gömülmez;
.env dosyasından veya ortam değişkenlerinden okunur (STP §7: parola, token ve
anahtar depoya eklenmez).
.env.example yalnızca değişken adlarını içerir.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

APP_DIR = Path(__file__).resolve().parents[2]  # 03_Application/
REPO_DIR = APP_DIR.parent

# Önce depo kökündeki, sonra çalışma dizinindeki .env okunur (sonraki öncelikli).
_ENV_FILES = (REPO_DIR / ".env", Path(".env"))


class Settings(BaseSettings):
    """Ortamdan okunan ayarlar. Boş bırakılan değişkenler varsayılanı kullanır."""

    model_config = SettingsConfigDict(
        env_file=_ENV_FILES,
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    database_url: str = f"sqlite:///{(APP_DIR / 'fitdenge.db').as_posix()}"
    secret_key: SecretStr | None = None
    # V-21 (SRS 2.1; PR #3 onay notu 2): oturum çerezinin Secure bayrağı. Yerel test ortamı
    # HTTP üzerinden çalıştığı için varsayılan false; HTTPS ile yayınlanan ortamda true olmalı.
    session_cookie_secure: bool = False
    # SRS 5.3 / NFR-02: AI servisi zaman aşımı 10 saniyedir.
    ai_service_api_key: SecretStr | None = None
    ai_timeout_seconds: int = Field(default=10, ge=1)
    # FR-04: Gemini model adı (google-genai SDK). Varsayılan Gemini 3.5 Flash Lite: kararlı,
    # görüntü girişi ve yapılandırılmış çıktı destekli; NFR-03 ön denemesi 2. koşusundan önce
    # kota ve gecikme (NFR-02) gerekçesiyle seçildi (STP §6). Yedek: gemini-3.1-flash-lite.
    # Model "minimal" düşünme düzeyini desteklemelidir (gemini_recognizer.config).
    ai_model: str = "gemini-3.5-flash-lite"
    log_dir: Path = APP_DIR / "logs"
    # FR-09, BR-09: uzman belgelerinin dosya deposu (SRS 2.1). Klasör depoya eklenmez (.gitignore).
    upload_dir: Path = APP_DIR / "uploads"
    log_level: str = "INFO"
    # V-30 (SRS 6.3 "zamanlayıcı", BR-05, V-02): süresi dolan ACTIVE abonelikleri EXPIRED yapan
    # periyodik görevin aralığı (saniye). 0 zamanlayıcıyı kapatır (testler); süre dolumu her
    # durumda abonelikle ilgili okuma/yazmadan önce de uygulanır.
    expiry_interval_seconds: float = Field(default=60, ge=0)
    # AS-05: seed ile oluşturulan admin hesabı.
    admin_email: str | None = None
    admin_password: SecretStr | None = None
    admin_full_name: str = "Sistem Yöneticisi"
    # Seed --demo bayrağıyla oluşturulan uydurma hesapların ortak parolası.
    demo_password: SecretStr | None = None


@lru_cache
def get_settings() -> Settings:
    """Uygulama genelinde tek Settings örneği."""
    return Settings()
